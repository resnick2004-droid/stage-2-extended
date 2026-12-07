"""Q-266a: the pytest plugin `extended.fasttier_parity` loads -- what a fast-tier run collected, each test's outcome,
and the first line of each non-pass's reason.

    python -m pytest -o addopts= -q -m "not slow and not heavy" -p extended.fasttier_parity_plugin \
        --s2x-parity-report r.json

It selects and deselects nothing, and without its option it does nothing. The outcome rule is
`extended.fasttier_report.outcome_of` (the hook's parallel runner's, Q-193), imported, never copied; this plugin adds
the reasons, which that one does not keep. JSON at the session's end, only in the main process (an xdist worker loads
the plugin and does nothing; the controller records every worker's reports):

- `collected`: the node ids the session selected (under xdist, the first worker's list; `workers_agree`);
- `outcomes`: node id -> one of `fasttier_report.OUTCOMES`;
- `reasons`: node id -> the reason of a test whose outcome is not `passed`: a skip's message, an expected failure's
  reason (`xfail: ...`), a failure's crash message, its first line;
- `collect_errors`, `exitstatus`.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from extended.fasttier_report import outcome_of

OPTION = "--s2x-parity-report"


def reason_of(report) -> str:
    """The first line of why `report` (one phase's) is not a plain pass; "" for a plain pass."""
    lr = getattr(report, "longrepr", None)
    wasx = getattr(report, "wasxfail", None)
    if report.skipped:
        if wasx is not None:
            return "xfail: " + str(wasx)
        msg = lr[2] if isinstance(lr, (tuple, list)) and len(lr) == 3 else str(lr or "")   # xdist: a list
        msg = str(msg)
        return msg[len("Skipped: "):] if msg.startswith("Skipped: ") else msg
    if report.failed:
        crash = getattr(lr, "reprcrash", None)
        msg = getattr(crash, "message", None)
        return f"{report.when}: " + str(msg if msg is not None else (getattr(report, "longreprtext", "") or ""))
    if report.passed and wasx is not None:
        return "xpass: " + str(wasx)
    return ""


def _first(text: str) -> str:
    lines = [x.strip() for x in str(text).splitlines() if x.strip()]
    return lines[0] if lines else ""


class ParityRecorder:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.collected: list[str] | None = None
        self.worker_ids: dict[str, list[str]] = {}
        self.reports: dict[str, list[tuple[str, str, bool]]] = {}
        self.reasons: dict[str, str] = {}
        self.order: list[str] = []
        self.collect_errors: list[str] = []

    def pytest_collection_finish(self, session) -> None:
        self.collected = [item.nodeid for item in session.items]

    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(self, node, ids) -> None:
        wid = getattr(getattr(node, "gateway", None), "id", None) or str(node)
        self.worker_ids[str(wid)] = list(ids)

    def pytest_collectreport(self, report) -> None:
        if report.failed:
            self.collect_errors.append(report.nodeid)

    def pytest_runtest_logreport(self, report) -> None:
        nid = report.nodeid
        if nid not in self.reports:
            self.reports[nid] = []
            self.order.append(nid)
        self.reports[nid].append((report.when, report.outcome, getattr(report, "wasxfail", None) is not None))
        why = _first(reason_of(report))
        if why and (nid not in self.reasons or report.failed):
            self.reasons[nid] = why

    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self, session, exitstatus) -> None:
        lists = list(self.worker_ids.values())
        collected = self.collected if self.collected else (lists[0] if lists else [])
        outcomes = {nid: outcome_of(self.reports[nid]) for nid in self.order}
        rec = {"collected": collected,
               "workers_agree": all(v == lists[0] for v in lists) if lists else None,
               "outcomes": outcomes,
               "reasons": {nid: self.reasons.get(nid, "") for nid, o in outcomes.items() if o != "passed"},
               "collect_errors": self.collect_errors, "exitstatus": int(exitstatus)}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(rec, indent=1), encoding="utf-8")


def pytest_addoption(parser) -> None:
    parser.addoption(OPTION, dest="s2x_parity_report", default=None,
                     help="Q-266a: write the collected node ids, each outcome and each non-pass's reason here")


def pytest_configure(config) -> None:
    path = config.getoption("s2x_parity_report", None)
    if path and not hasattr(config, "workerinput"):
        config.pluginmanager.register(ParityRecorder(Path(path)), "s2x-parity-recorder")
