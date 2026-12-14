"""Q-297b item 17 (E-411 (1); the combined survey's draft, sections 3 (T1), 4 (the component table) and 6 (the probe
rule)): **the `rl3` probe** -- a finalist read with NY AM's component replaced by `rl3`, the other components
unchanged, paired on the finalist's re-read keys.

    from extended import combined_probe as CP
    probe = CP.rl3_probe(finalist)        # the finalist's design with NY AM's T1 `rl3`, T4 none, T5 the ticket
    CP.job_diff(job_f, job_p)             # where the two jobs differ: NY AM's component's source, latency, entry alone
    CP.reading_keys(f2=False)             # the seed indices and start stride the probe reads (the finalist's re-read)

**The probe's design** (`rl3_probe`): NY AM's slot (`NY_AM`) on and trading `p14` in the finalist, its T1 set to
`rl3`, its T4 to none (`rl3` latency-free, E-204) and its T5 to the resting pair (`search_space.TICKET`); every other
key of the design unchanged -- NY AM's window and S1 (the session's one k, section 3's S1 row) included, so the probe
is the finalist with one trigger replaced. `rl3`'s kind `pd`, rule `fade` and cutoff 14:30 CT are the runner's source
parameters and side rules (F-13's central setting), the same for every design. **Its keys** (`reading_keys`): the
finalist's re-read -- `combined_seeds`' re-read indices, every 5th start; under F2 (section 6) the deciding size's
indices on every 5th start in place of them. Nothing here reads a bar, an outcome or a result file.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Mapping

from extended import combined_seeds as CSS
from extended import search_space as SS

TASK = "Q-297b"
NY_AM = "ny_am.0"
#: the probe's NY AM component: `rl3`, latency-free, the resting pair
RL3_SLOT = {"T1": "rl3", "T4": None, "T5": SS.TICKET}
#: the SlotRoute fields the replacement may move (its source, its latency, its entry and the source's side rule and
#: parameters, which follow the source); every other field of every component, and every other component, unchanged
MOVED_FIELDS = ("source", "latency", "entry", "side_rule", "params")


class ProbeRefused(ValueError):
    """A finalist the probe cannot be read on."""


def rl3_probe(finalist: Mapping[str, Any]) -> dict[str, Any]:
    """The finalist's design with NY AM's component `rl3` (the module docstring)."""
    if finalist.get(SS.slot_dim(NY_AM, "on")) != SS.ON:
        raise ProbeRefused(f"REFUSED (Q-297b item 17): the finalist's NY AM component ({NY_AM}) is off")
    if finalist.get(SS.slot_dim(NY_AM, "T1")) != "p14":
        raise ProbeRefused(f"REFUSED (Q-297b item 17): the finalist's NY AM component trades "
                           f"{finalist.get(SS.slot_dim(NY_AM, 'T1'))!r}, not p14")
    out = dict(finalist)
    for k, v in RL3_SLOT.items():
        out[SS.slot_dim(NY_AM, k)] = v
    return out


def _slots(job: Any) -> dict[str, Any]:
    return {sl.name: sl for sl in job.route.slots}


def job_diff(finalist_job: Any, probe_job: Any) -> list[str]:
    """Every difference between the two jobs (empty but NY AM's moved fields when the probe is right): the components
    by name and field, the firm levers, the job's arguments (the policy by its `as_dict`), the levers and the
    provenance (NY AM's own rows and the route's id rows aside)."""
    out: list[str] = []
    a, b = _slots(finalist_job), _slots(probe_job)
    if set(a) != set(b):
        out.append(f"components {sorted(a)} vs {sorted(b)}")
    for name in sorted(set(a) & set(b)):
        for f in dataclasses.fields(a[name]):
            if getattr(a[name], f.name) != getattr(b[name], f.name):
                out.append(f"{name}.{f.name}")
    if dict(finalist_job.route.firm_levers) != dict(probe_job.route.firm_levers):
        out.append("firm_levers")

    def norm(args: Mapping[str, Any]) -> dict:
        path = {k: (v.as_dict() if k == "risk_policy" else v) for k, v in args["path"].items()}
        return {**{k: v for k, v in args.items() if k != "path"}, "path": path}

    if norm(finalist_job.args) != norm(probe_job.args):
        out.append("args")
    if finalist_job.levers != probe_job.levers:
        out.append("levers")
    if float(finalist_job.min_rpc) != float(probe_job.min_rpc):
        out.append("min_rpc")
    own = (f"{NY_AM}.", "route.side_rules", "route.source_params")
    pa = {k: v for k, v in finalist_job.provenance.items() if not k.startswith(own)}
    pb = {k: v for k, v in probe_job.provenance.items() if not k.startswith(own)}
    if pa != pb:
        out.append("provenance")
    return out


def diff_problems(diff: list[str]) -> list[str]:
    """The differences the probe may show: NY AM's moved fields, its source at least."""
    allowed = {f"{NY_AM}.{f}" for f in MOVED_FIELDS}
    bad = [d for d in diff if d not in allowed]
    if f"{NY_AM}.source" not in diff:
        bad.append("NY AM's source did not move")
    return bad


def reading_keys(f2: bool = False) -> tuple[tuple[int, ...], int]:
    """(the seed indices, the start stride) the probe reads: the finalist's re-read, or under F2 the deciding size's
    (section 6)."""
    role = "deciding" if f2 else "reread"
    return CSS.index_range(role), int(CSS.START_STRIDE[role])


__all__ = ["TASK", "NY_AM", "RL3_SLOT", "MOVED_FIELDS", "ProbeRefused", "rl3_probe", "job_diff", "diff_problems",
           "reading_keys"]
