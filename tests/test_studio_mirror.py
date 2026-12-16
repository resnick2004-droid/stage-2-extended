"""Q-305 (#14, #15): the Campaign Studio mirror spec (`extended/studio_mirror.py`, `scripts/studio_mirror_spec.py`)
on a synthetic export only (the audit tests' toy, `test_checkpoint_audit.toy`); no bar is read.

What is held:
* **every value comes from the engine's settings**: each spec field has a row naming its engine source; the five
  fields the hand-built spec had wrong are the engine's -- one trade a day on every trading leaf, the paid phase the
  registered table's paid branch (`survey_runner.paid_node`), `seat_frees`, `decision_inputs_cents` and
  `no_trade_standard_path_only` the vendored engine's defaults **read from its source** (a planted source with
  another default moves the value: it is not typed);
* **planted defects are problems**: a policy leaf off one trade a day, a paid phase that is not the registered one, and
  an export without the per-R columns while the engine runs need-aware exits and the holds;
* **the Studio accepts the mirror** (#14's test and #15's check): a private Studio (its own process, a temporary
  store, an ephemeral port; `tests/studio_server_child.py`) imports the toy log carrying the per-R columns, reads
  them as outcomes at every R of the grid, and its `/api/validate` finds no problem with the mirror -- need-aware
  exits on; the same spec on the same log **without** the columns is refused (the positive control);
* the script writes the spec and its check beside the export, refuses to write over them, passes the licence guard,
  and exits 0 / 1 / 2.
Skipped where the Campaign Studio repository is absent.
"""
from __future__ import annotations

import dataclasses
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import checkpoint_audit as CA  # noqa: E402
from extended import studio_export as SE  # noqa: E402
from extended import studio_mirror as SM  # noqa: E402
from extended import survey_runner as RN  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_checkpoint_audit import toy  # noqa: E402

STUDIO_REPO = Path(os.environ.get("CAMPAIGN_STUDIO_REPO",
                                  str(Path.home() / "OneDrive" / "Desktop" / "Stage 2C - Campaign Studio")))
GRID = (0.75, 1.0, 1.5, 2.0, 3.0)
SPEC_FIELDS_NOT_ROWS = {"name", "log"}


def with_per_r(log: pd.DataFrame) -> pd.DataFrame:
    """The toy log with synthetic per-R columns (#14's form): a winner wins R less its cost at every R, a loser loses
    one R and its cost; the excursion the full stop's loss for a loser, none for a winner; the exit the log's own."""
    out = log.copy()
    cost = (out["pnl_gross"] - out["pnl_net"]) / out["dollars_risked"]
    win = out["h4_exit_code"] == 1
    for r in GRID:
        lab = SE.rr_label(r)
        out[f"r_net_{lab}"] = (r - cost).where(win, -1.0 - cost)
        out[f"mae_r_{lab}"] = (0.0 * cost).where(win, 1.0 + cost)
        out[f"t_out_{lab}"] = out["timestamp_out"]
        out[f"exit_kind_{lab}"] = pd.Series("target", index=out.index).where(win, "stop")
    SE.check_columns(list(out.columns))
    return out


def _export(folder: Path, per_r: bool) -> dict:
    info = toy(folder)
    if per_r:
        log = with_per_r(info["log"])
        (folder / f"{info['name']}.csv").write_text(log.to_csv(index=False, lineterminator="\n"), encoding="utf-8")
        info["log"] = log
    return info


@pytest.fixture(scope="module")
def exports(tmp_path_factory):
    base = tmp_path_factory.mktemp("mirror")
    return {k: (base / k, _export(base / k, k == "per_r")) for k in ("per_r", "plain")}


def test_every_field_is_read_from_the_engine(exports):
    folder, _ = exports["per_r"]
    m = SM.build(folder)
    assert m.problems == []
    rows = {r["field"]: r for r in m.fields}
    for k in set(m.spec) - SPEC_FIELDS_NOT_ROWS:
        assert k in rows and rows[k]["source"].strip(), k
    _, args, base = SM.design_job(SM.export_cell(folder))
    proto, path, draws = args["draws"]["protocol"], args["path"], args["draws"]
    root = m.spec["risk_policy"]["root"]
    assert m.spec["risk_policy"] == path["risk_policy"].as_dict()
    trading = [lf for lf in SM._leaves(root) if lf.get("max_trades") != 0]
    assert trading and all(lf.get("max_trades") == 1 for lf in trading)      # one trade per account per day
    assert root["paid"] == RN.paid_node(float(proto.funded_rr), 1).as_dict()  # the registered paid branch
    for k in SM.PARAM_DEFAULTS:                                               # the vendored engine's defaults
        assert m.spec[k] == SM.param_default(k) and "vendored default" in rows[k]["source"]
    assert m.spec["seat_frees"] == "next_session"
    assert m.spec["no_trade_standard_path_only"] is False and m.spec["decision_inputs_cents"] is False
    # Q-304 #7 (merge): the family's A3 is `cap`, so D-313's consistency cap is on (`policy_for`), as the engine's job
    from extended import combined_space as CSP

    assert m.spec["need_aware_exits"] is True and m.spec["consistency_cap_exits"] is (CSP.A3_FIXED == "cap")
    assert m.spec["one_at_a_time"] == draws["one_at_a_time"] and m.spec["hold_to_own_exit"] is True
    assert m.spec["purchase_budget"] == list(path["purchase_budget"])
    assert m.spec["max_concurrent_combines"] == path["max_concurrent_combines"]
    assert m.spec["max_total_accounts"] == path["max_total_accounts"]
    assert m.spec["room_cap"] == list(draws["sizing"].room_cap)
    assert m.spec["headroom"] == draws["sizing"].headroom_frac
    assert m.spec["combine_rr"] == proto.combine_rr and m.spec["funded_risk"] == proto.funded_risk
    assert m.spec["rtp"] is False and m.spec["enforcement_p"] == 0.0
    assert [d["what"] for d in m.differences] == [a for a, _ in SM.DIFFERENCES]


def test_a_vendored_default_is_read_not_typed(tmp_path, monkeypatch):
    src = (SM.ROOT / SM.LOCKSTEP_REL).read_text(encoding="utf-8")
    planted = src.replace('.get("seat_frees", "next_session")', '.get("seat_frees", "same_evening")')
    assert planted != src
    fake = tmp_path / SM.LOCKSTEP_REL
    fake.parent.mkdir(parents=True)
    fake.write_text(planted, encoding="utf-8")
    monkeypatch.setattr(SM, "ROOT", tmp_path)
    assert SM.param_default("seat_frees") == "same_evening"
    with pytest.raises(SM.MirrorRefused):
        SM.param_default("no_such_parameter")


def _planted(monkeypatch, fn) -> None:
    orig = SM.design_job

    def job(cell, declaration=SM.DRAFT):
        design, args, base = orig(cell, declaration)
        pol = args["path"]["risk_policy"]
        args = {**args, "path": {**args["path"], "risk_policy": dataclasses.replace(pol, root=fn(pol.root))}}
        return design, args, base

    monkeypatch.setattr(SM, "design_job", job)


def test_a_leaf_off_one_trade_a_day_is_a_problem(exports, monkeypatch):
    _planted(monkeypatch, lambda root: dataclasses.replace(
        root, combine=dataclasses.replace(root.combine, max_trades=None)))
    m = SM.build(exports["per_r"][0])
    assert any("one trade a day" in p for p in m.problems)


def test_a_paid_phase_off_the_registered_table_is_a_problem(exports, monkeypatch):
    _planted(monkeypatch, lambda root: dataclasses.replace(root, paid=root.combine))
    m = SM.build(exports["per_r"][0])
    assert any("registered table's paid branch" in p for p in m.problems)


def test_an_export_without_the_per_r_columns_is_a_problem(exports):
    m = SM.build(exports["plain"][0])
    assert any("several R" in p for p in m.problems)
    assert not SM.carries_per_r(exports["plain"][0]) and SM.carries_per_r(exports["per_r"][0])


# ------------------------------------------------------------------------------------- the Studio's own validation


@pytest.fixture(scope="module")
def studio(exports, tmp_path_factory):
    if not (STUDIO_REPO / "studio" / "api.py").is_file():
        pytest.skip(f"the Campaign Studio repository is not at {STUDIO_REPO}")
    store = tmp_path_factory.mktemp("studio_store")
    argv = [sys.executable, str(Path(__file__).resolve().parent / "studio_server_child.py"), str(STUDIO_REPO),
            str(store)]
    for k, (folder, info) in exports.items():
        argv += [str(folder / f"{info['name']}.csv"), f"toy_{k}", str(folder / f"{info['name']}_days.csv")]
    env = {**os.environ, "OMP_NUM_THREADS": "1", "STUDIO_STORE": str(store)}
    proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            env=env)
    try:
        line = proc.stdout.readline()
        if not line:
            raise AssertionError(f"the private Studio did not start: {proc.stderr.read()[-2000:]}")
        hello = json.loads(line)
        yield {"url": f"http://127.0.0.1:{hello['port']}", "logs": hello["logs"]}
    finally:
        try:
            proc.stdin.close()
            proc.wait(timeout=30)
        except Exception:
            proc.kill()


def test_the_studio_reads_the_per_r_columns_and_accepts_the_mirror(exports, studio):
    assert studio["logs"]["toy_per_r"]["ok"], studio["logs"]["toy_per_r"]
    assert [float(x) for x in studio["logs"]["toy_per_r"]["rr_carried"]] == list(GRID)
    m = SM.build(exports["per_r"][0])
    probs, why = SM.validate({**m.spec, "log": "toy_per_r"}, studio["url"])
    assert why == "" and probs == [], probs
    assert m.spec["need_aware_exits"] is True


def test_the_studio_refuses_the_mirror_on_a_log_without_the_columns(exports, studio):
    assert studio["logs"]["toy_plain"]["ok"], studio["logs"]["toy_plain"]
    assert not studio["logs"]["toy_plain"]["rr_carried"]
    m = SM.build(exports["per_r"][0])
    probs, why = SM.validate({**m.spec, "log": "toy_plain"}, studio["url"])
    assert why == "" and any("several R" in p for p in probs), probs
    only = {**m.spec, "log": "toy_plain", "one_at_a_time": None, "hold_to_own_exit": False}
    probs, _ = SM.validate(only, studio["url"])                   # need-aware exits alone: still refused
    assert any("Combine exit rules" in p for p in probs), probs


def test_the_script_writes_checks_and_refuses(exports, studio, tmp_path):
    from scripts import studio_mirror_spec as SMS

    folder = exports["per_r"][0]
    assert SMS.main([str(folder), "--log", "toy_per_r", "--studio-url", studio["url"]]) == 0
    spec = json.loads((folder / SMS.SPEC_NAME).read_text(encoding="utf-8"))
    chk = json.loads((folder / SMS.CHECK_NAMES[1]).read_text(encoding="utf-8"))
    assert chk["ok"] is True and chk["studio"] == {"toy_per_r": []} and spec["log"] == ""
    md = (folder / SMS.CHECK_NAMES[0]).read_text(encoding="utf-8")
    assert CA.price_findings(md) == []
    assert SMS.main([str(folder), "--log", "toy_per_r", "--studio-url", studio["url"]]) == 2   # no overwrite
    assert SMS.main([str(folder), "--log", "toy_plain", "--studio-url", studio["url"], "--replace"]) == 1
    plain = exports["plain"][0]
    assert SMS.main([str(plain), "--no-studio"]) == 1                                         # the export's problem
    assert SMS.main([str(tmp_path / "nowhere"), "--no-studio"]) == 2
