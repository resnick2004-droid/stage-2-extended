"""Q-223's synthetic world for the exact-bound screen (`extended/survey_screen.py`): the survey world of
`tests/survey_world.py` (its W42-R2 fixture, its space, its latent journeys), with a runner and a gate that **offer the
screen's capabilities** -- the runner's `table_keys`, `design_run` and `baseline_arms`, the gate's `table` -- beside the
plain call every runner has (`__call__`, the identity's reference arm). No bar, no result file, no held-out day.

**The table** of a design is one number, its `supply`, the same on every unit (the table keys' form): 0.0 in the
**gated region** (`k == "b"`, `x < X_EDGE` and `y >= Y_GATED`), exactly the gate's floor (`FLOOR`, which passes: the
gate refuses below it) in the **near band** below it (`k == "b"`, `x < X_EDGE` and `Y_NEAR <= y < Y_GATED`), 1.0
elsewhere. The band touches the planted bump's edge, so a candidate's plateau reaches into the gated region by its
`y` step, after neighbours it reads first (saving 2 fires, with stand-ins), while the bump's centre stays clear (a
finalist stands). The plain call reports it broadcast over
every unit, computed per unit by its own code (`_unit_supply`), so a design the screen drops is refused by the full
gate on every unit (S-I3, read by the tests).

**The arms**: `__call__` is `survey_world.make_runner`'s run (every arm, the real path eager) with the supply above and
the table's sha256; `design_run` the same run's design arm alone and its real path `Deferred`; `baseline_arms` the
world's baselines on the protocol's starts and seeds (`survey_world.unit_values`, which read no design). `LOG` counts
what each method ran, in units (start by seed paths), for the savings' measurement.

**Planted defects** (`defect=`): `hash` reports another table sha256 on the run (S-I1), `unit` one unit's supply off
the table's (S-I2), `baseline` baselines that move with the design (the shared arms' proof broken).

The seeds here are small literals of these tests' own; none is a declared block.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
from typing import Any, Mapping

import numpy as np

import survey_world as W

FLOOR = 0.5
X_EDGE = 0.65                                   # between the lattice's x points (steps of 0.1)
Y_NEAR = 10
Y_GATED = 14
LOG: list[tuple[str, str, int]] = []


def supply_of(design: Mapping[str, Any]) -> float:
    """The design's table key (the module docstring)."""
    if design["k"] != "b" or float(design["x"]) >= X_EDGE or int(design["y"]) < Y_NEAR:
        return 1.0
    return 0.0 if int(design["y"]) >= Y_GATED else FLOOR


def trades_hash(design: Mapping[str, Any]) -> str:
    return hashlib.sha256(("table:" + json.dumps(dict(design), sort_keys=True)).encode("utf-8")).hexdigest()


def _unit_supply(design: Mapping[str, Any], n: int, j: int, defect: str | None) -> np.ndarray:
    """The run's per-unit supply, unit by unit (the full campaign's report of a table key)."""
    out = np.empty((n, j))
    for s in range(n):
        for c in range(j):
            out[s, c] = supply_of(design)
    if defect == "unit" and n and j:
        out[0, 0] = out[0, 0] + 0.25
    return out


def _units(arms: Mapping[str, Mapping[str, Any]]) -> int:
    from extended import survey_screen as SCR

    return SCR.units_of(arms)


class Runner:
    """The screen-capable runner (the module docstring)."""

    def __init__(self, kind: str = "plateau", defect: str | None = None, base_q: float = 0.0):
        self.kind, self.defect, self.base_q = kind, defect, float(base_q)
        self._run = W.make_runner(kind=kind, base_q=base_q)

    # -- the reference: every arm with the design, eagerly
    def __call__(self, schedule, protocol):
        from extended import survey as SV

        design = json.loads(schedule[1])
        out = self._run(schedule, protocol)
        arm = dict(out.arms[SV.DESIGN_ARM])
        n, j = np.asarray(arm["taken_mean"]).shape
        arm["supply"] = _unit_supply(design, n, j, self.defect)
        arms = dict(out.arms)
        arms[SV.DESIGN_ARM] = arm
        if self.defect == "baseline":
            arms = {b: ({k: np.asarray(v) + 0.01 * float(design["x"]) for k, v in a.items()}
                        if b != SV.DESIGN_ARM else a) for b, a in arms.items()}
        h = trades_hash(design) if self.defect != "hash" else "0" * 64
        LOG.append(("call", W.CALLS[-1], _units(arms) + _units(out.real_path)))
        return dataclasses.replace(out, arms=arms, trades_hash=h)

    # -- the screen's capabilities
    def table_keys(self, schedule, protocol):
        from extended import survey_screen as SCR

        design = json.loads(schedule[1])
        LOG.append(("table", "", 0))
        return SCR.TableReport({"supply": supply_of(design)}, tuple(tuple(b) for b in protocol.blocks),
                               trades_hash(design))

    def design_run(self, schedule, protocol):
        from extended import survey as SV
        from extended import survey_screen as SCR

        full = self(schedule, protocol)
        LOG.pop()                                             # the reference's own entry: this run is the design's
        did = W.CALLS[-1]
        real = dict(full.real_path)
        LOG.append(("design", did, _units({SV.DESIGN_ARM: full.arms[SV.DESIGN_ARM]})))

        def thunk():
            LOG.append(("real", did, _units(real)))
            return real

        return dataclasses.replace(full, arms={SV.DESIGN_ARM: full.arms[SV.DESIGN_ARM]}, real_path=SCR.Deferred(thunk))

    def baseline_arms(self, protocol):
        from extended import survey as SV

        stride, off = getattr(protocol, "starts", (1, 0))
        idx = list(range(len(W.STARTS)))[off::stride]
        n = len(idx)
        arms = {b: W.unit_values(b, ((W.A + 1.0) if (self.kind == "strong" and b == "p16") else 0.0) + self.base_q,
                                 protocol.seeds, n) for b in SV.BASELINES}
        LOG.append(("baselines", "", _units(arms)))
        return tuple(W.STARTS[i] for i in idx), arms


def make_runner(kind: str = "plateau", defect: str | None = None, base_q: float = 0.0) -> Runner:
    return Runner(kind=kind, defect=defect, base_q=base_q)


def make_gate(floor: float = FLOOR, table: bool = True):
    """`survey_world.make_gate`'s gate on `supply` (refused below the floor), with its table stage (`table` False:
    none, the plain gate)."""
    def gate(view):
        s = float(np.mean(view["supply"]))
        return f"supply {s:.2f} below {floor}" if s < floor else None

    if table:
        gate.table = gate                                     # type: ignore[attr-defined]
        gate.table_keys = ("supply",)                         # type: ignore[attr-defined]
    return gate


def unit_refused(gate, arm: Mapping[str, Any]) -> bool:
    """S-I3's reading of a full run: the gate refuses on **every** unit's own view."""
    x = np.asarray(arm["supply"], float)
    return all(gate({"supply": np.array([x[s, c]])}) for s in range(x.shape[0]) for c in range(x.shape[1]))


def parts_of(kind: str = "plateau", *, defect: str | None = None, table: bool = True) -> dict[str, Any]:
    runner = {"kind": kind} if defect is None else {"kind": kind, "defect": defect}
    return {"space": {"id": "survey_world:make_space", "params": {}},
            "gate": {"id": "survey_screen_world:make_gate", "params": {"floor": FLOOR, "table": table},
                     "keys": ["supply"]},
            "schedule_builder": {"id": "survey_world:make_schedule", "params": {}},
            "runner": {"id": "survey_screen_world:make_runner", "params": runner},
            "playbook": {"id": "survey_world:make_playbook", "params": {}}}
