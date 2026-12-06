"""Q-273 part 2: the pre-flight made cheap without changing any output (E-365: `f13_pilot.preflight` took 155-199 s of
CPU in a tree holding S1, almost all of it `search_space.from_lever_space` built once a candidate and, under it,
`firm_terms.parse` and `modes_terms.s2_note` flattening the same few record texts millions of times).

Two changes, each exact by an argument written beside it, and each tested here byte for byte against the build without
it -- on the real lever space (the Topstep $50K table, no S1 needed) and on synthetic inputs -- with a mutant keyed too
coarsely that the test kills:

- **`firm_terms._flat` memoised for an exact `str`** (`_flat_str`, an `lru_cache` keyed by the text itself): a pure
  function of an immutable argument (it reads no global and no record; its value is a new, immutable `str`), so the
  memo's value is the value computed. Never a reader of the records (`rule`, `trading_day`, `bounds`): the tests
  monkeypatch the records (`firm_terms._record`, `_stage2`), and a reader's memo would serve a stale value.
- **the route space built once a slot set** (`f13_pilot.route_spaces`, tested in `tests/test_f13_pilot.py`): here on
  the real lever space, each design's served space equal to a fresh build of its own.

**The digest** (`space_digest`): a space's every field in canonical JSON -- each dimension's fields and its dependent
cells and bounds evaluated on probe designs, the fixed, refused and held levers, the slots, each constraint's verdict on
the probes, the space's own check on them, and its session starts on every day it holds -- hashed.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from extended import firm_terms as FT  # noqa: E402
from extended import modes_terms as M  # noqa: E402
from extended import search_space as SS  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: builds the lever space from the rule records (conservative)

#: the slot sets the real-space tests build (the draft's section 6 slots among them)
SLOTS = ({"ny_am": 1, "ny_pm": 1}, {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1}, {"ny_am": 2})


def _uncached(text: str) -> str:
    """`_flat_str` as it was before the memo: the same expression, computed every call."""
    return " ".join(text.split())


def _value(x: Any) -> Any:
    try:
        json.dumps(x)
        return x
    except TypeError:
        return repr(x)


def _try(fn, *a) -> Any:
    try:
        return _value(fn(*a))
    except Exception as e:                                  # noqa: BLE001 -- a refusal is part of the behaviour
        return f"raised {type(e).__name__}: {e}"


def _probes(space: SS.Space) -> list[dict[str, Any]]:
    """Designs to evaluate the space's callables on: every dimension at its first cell or low end; then each static
    categorical at each of its cells, and each numeric dimension at its high end, one at a time."""
    base: dict[str, Any] = {}
    for d in space.dims:
        base[d.name] = (d.every_value() or (None,))[0] if d.kind == SS.CAT else d.lo
    out = [dict(base)]
    for d in space.dims:
        if d.kind == SS.CAT and d.cells is None:
            out += [{**base, d.name: v} for v in d.values[1:]]
        elif d.kind != SS.CAT:
            out.append({**base, d.name: d.hi})
    return out


def space_digest(space: SS.Space) -> str:
    """The sha256 of the space's canonical JSON (the module docstring)."""
    probes = _probes(space)
    dims = []
    for d in space.dims:
        dims.append({"name": d.name, "kind": d.kind, "lo": d.lo, "hi": d.hi, "step": d.step,
                     "values": [_value(v) for v in d.values], "labels": [_value(v) for v in d.labels],
                     "after": d.after, "active_if": _value(d.active_if), "lever": d.lever, "slot": d.slot,
                     "bound_on": list(d.bound_on),
                     "cells": None if d.cells is None else [_try(d.cells_of, p) for p in probes],
                     "lo_of": None if d.lo_of is None else [_try(d.lo_of, p) for p in probes],
                     "hi_of": None if d.hi_of is None else [_try(d.hi_of, p) for p in probes]})
    body = {"dims": dims,
            "fixed": {k: _value(v) for k, v in sorted(dict(space.fixed).items())},
            "refused": dict(sorted(dict(space.refused).items())),
            "held": dict(sorted(dict(space.held).items())),
            "slots": [[s.name, s.session, s.lo, s.hi, s.step] for s in space.slots],
            "constraints": [[c.name, c.cls, [_try(c.fn, p) for p in probes]] for c in space.constraints],
            "check": [_try(space.check, p) for p in probes],
            "lever_checks": space.lever_checks, "firm": space.firm,
            "days": [d.isoformat() for d in space.days],
            "starts": None if space.starts is None else [sorted(space.starts(d).items()) for d in space.days]}
    raw = json.dumps(body, sort_keys=True, default=repr).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def test_the_flatten_memo_is_the_flatten_on_synthetic_texts(monkeypatch):
    """Synthetic: on texts with every kind of whitespace run, `_flat` (memoised) equals the expression it replaced,
    on the first call and on a served one; a non-`str` (whose `str` may change) is flattened afresh each call; `parse`
    and `s2_note` read the same. The mutant memo keyed too coarsely (by the text's length) serves one text's
    flattening to another of the same length: killed."""
    texts = ["a  b\tc\n d", "a\u00a0 b", "", "   ", "x" * 50, "reopen_17:00_ct  flat_by_15:10_ct",
             "abc def", "abc\tdef", "ab cd ef", "ab\ncd\tef"]
    for t in texts:
        assert FT._flat(t) == _uncached(t) == FT._flat(t)            # computed, then served
    assert FT._flat_str.cache_info().hits > 0

    class Changing:
        def __init__(self):
            self.n = 0

        def __str__(self):
            self.n += 1
            return f"v{self.n}  x"

    c = Changing()
    assert FT._flat(c) == "v1 x" and FT._flat(c) == "v2 x"           # never served from the memo
    assert FT.parse(r"flat_by_(\d\d:\d\d)_ct", "reopen_17:00_ct \t flat_by_15:10_ct", "t").group(1) == "15:10"
    memo: dict[int, str] = {}

    def coarse(text: str) -> str:                                     # the mutant: keyed by the length alone
        return memo.setdefault(len(text), _uncached(text))

    monkeypatch.setattr(FT, "_flat_str", coarse)
    assert FT._flat("abc def") == "abc def"
    assert FT._flat("abc\tdef") == "abc def"                          # same length, served a flattening that fits
    assert FT._flat("ab cd ef") == "ab cd ef" and FT._flat("xy\nzw\tuv") != "xy zw uv"   # served another's: killed


def test_the_flatten_memo_changes_no_byte_of_the_real_lever_space(monkeypatch):
    """The real lever space (`from_lever_space` at each of `SLOTS`, no S1 needed), its digest with the memo equal to
    its digest with `_flat_str` uncached; the mutant memo keyed by the text's length alone (one entry a length) gives
    another space or a refusal: killed. `s2_note` reads the same note with and without."""
    with_memo = [space_digest(SS.from_lever_space(slots=dict(s))) for s in SLOTS]
    note = M.s2_note("trading_hours")
    monkeypatch.setattr(FT, "_flat_str", _uncached)
    assert [space_digest(SS.from_lever_space(slots=dict(s))) for s in SLOTS] == with_memo
    assert M.s2_note("trading_hours") == note
    memo: dict[int, str] = {}
    monkeypatch.setattr(FT, "_flat_str", lambda text: memo.setdefault(len(text) // 64, _uncached(text)))
    try:
        mutant = space_digest(SS.from_lever_space(slots=dict(SLOTS[0])))
    except Exception as e:                                  # noqa: BLE001 -- a refusal kills it too
        mutant = f"raised {type(e).__name__}"
    assert mutant != with_memo[0]


def test_the_route_spaces_served_are_each_designs_own_build_on_the_real_lever_space():
    """`f13_pilot.route_spaces` on the real lever space: designs naming the slot sets of `SLOTS` (one of them twice),
    each served space's digest equal to a fresh `survey_parts.route_space` of the design's own slots; one build a slot
    set."""
    import importlib.util

    import extended.survey_parts as SP

    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("f13_pilot_speed_test", root / "scripts" / "f13_pilot.py")
    PI = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = PI
    spec.loader.exec_module(PI)

    def design(slots):
        return {f"{n}.{i}.on": "on" for n, c in slots.items() for i in range(c)}

    designs = [design(SLOTS[0]), design(SLOTS[1]), design(SLOTS[0]), design(SLOTS[2])]
    built = []

    def build(slots):
        built.append(dict(slots))
        return SP.route_space(slots)

    served = PI.route_spaces(designs, build)
    assert built == [dict(SLOTS[0]), dict(SLOTS[1]), dict(SLOTS[2])] and served[0] is served[2]
    assert [space_digest(x) for x in served] == [space_digest(SP.route_space(SP.slots_of(d))) for d in designs]
