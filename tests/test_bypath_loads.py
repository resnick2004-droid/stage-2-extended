"""Q-247 fix round: a script loaded by its path is registered in `sys.modules` before it runs.

The pilot's clean run (928de47) found `survey_reading.load_world` loading `scripts/h4_rebaseline.py` unregistered:
Python 3.12's `dataclasses` reads `sys.modules[cls.__module__]` while a `@dataclass` is built, so the load raised at
import and `load_world` had never run on the bars. Light, no bar read:

* **the exact helper `load_world` uses** (`survey_reading.h4_runner`) loads H4's runner -- its dataclasses built, its
  `build_bundle` and stop-band reader present, the stop band read -- in a process of its own (the vendored tree on its
  path); the unregistered load of the same file raises (the positive control: the defect this test would catch);
* `survey._w42_apply` (W42-R2's application script, dataclasses too) loads the same way;
* `survey_reading.load_script`: the same file twice is one module; a name registered from another file refuses; a
  failed load leaves no registration;
* **the static guard**: every `exec_module` on the deciding path (`extended/`, `identity/`, the pilot, the survey's
  entry script, and every `.py` file on the draft's deciding-files line, read from the draft -- Q-263, the fix
  check's f-4) follows a `sys.modules[...]` registration, or is `load_script`'s own; its positive control flags an
  unregistered load.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

CHILD = r'''
import json, sys, importlib.util
sys.path.insert(0, sys.argv[1])
from pathlib import Path
from extended import survey_reading as RD
from extended import survey as SV
out = {}
h4 = RD.h4_runner(Path(sys.argv[1]))
out["registered"] = sys.modules.get(RD.H4_RUNNER_MODULE) is h4
out["again"] = RD.h4_runner(Path(sys.argv[1])) is h4
out["has"] = [n for n in ("build_bundle", "_load_nq_stop_band") if callable(getattr(h4, n, None))]
sb = h4._load_nq_stop_band(Path(sys.argv[1]))
out["band"] = sorted(k for k in ("combine_lo", "combine_hi") if k in sb)
w = SV._w42_apply()
out["w42"] = callable(getattr(w, "commit_problem", None)) and sys.modules.get("_survey_wave42_r2_apply") is w
spec = importlib.util.spec_from_file_location("_unregistered_h4_control", Path(sys.argv[1]) / "scripts" / "h4_rebaseline.py")
mod = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(mod)
    out["control"] = "loaded"
except AttributeError as e:
    out["control"] = "AttributeError"
print(json.dumps(out))
'''


def test_h4s_runner_loads_through_load_worlds_own_helper():
    p = subprocess.run([sys.executable, "-c", CHILD, str(ROOT)], capture_output=True, text=True, timeout=600,
                       cwd=str(ROOT))
    assert p.returncode == 0, p.stderr[-3000:]
    got = json.loads(p.stdout.strip().splitlines()[-1])
    assert got["registered"] and got["again"], got
    assert got["has"] == ["build_bundle", "_load_nq_stop_band"] and got["band"] == ["combine_hi", "combine_lo"], got
    assert got["w42"], got
    assert got["control"] == "AttributeError", got      # the defect, unregistered: the check can fail


def test_load_script_is_one_module_refuses_another_file_and_cleans_a_failed_load(tmp_path):
    from extended import survey_reading as RD

    a, b, bad = tmp_path / "a.py", tmp_path / "b.py", tmp_path / "bad.py"
    a.write_text("from __future__ import annotations\nfrom dataclasses import dataclass\n\n@dataclass\nclass X:\n"
                 "    v: int = 1\n", encoding="utf-8")
    b.write_text("Y = 2\n", encoding="utf-8")
    bad.write_text("raise RuntimeError('boom')\n", encoding="utf-8")
    name = "_s2x_test_bypath_a"
    try:
        m = RD.load_script(a, name)
        assert m.X().v == 1 and RD.load_script(a, name) is m
        with pytest.raises(RD.ReadingRefused):
            RD.load_script(b, name)
        with pytest.raises(RuntimeError):
            RD.load_script(bad, "_s2x_test_bypath_bad")
        assert "_s2x_test_bypath_bad" not in sys.modules
    finally:
        sys.modules.pop(name, None)


DECIDING = ("extended", "identity")
EXTRA = ("scripts/f13_pilot.py", "scripts/survey_run.py")
#: Q-263 (the Q-247 fix check's f-4): the draft's own deciding-files line, read from it, is scanned too
DRAFT = "prereg/DRAFT_F-13_topstep_survey.md"
DECIDING_LINE = "- **The deciding files:**"


def deciding_line_files(text: str) -> list[str]:
    """The `.py` files the draft's deciding-files line names (section 1), in its order."""
    line = next((ln for ln in text.splitlines() if ln.startswith(DECIDING_LINE)), None)
    if line is None:
        raise AssertionError(f"the draft has no line beginning {DECIDING_LINE!r}")
    return [m for m in re.findall(r"`([^`]+)`", line) if m.endswith(".py")]
#: files that name `exec_module` only in text (a scanner's vocabulary), never a load
TEXT_ONLY = {"extended/identity_cover.py"}


def unregistered(files: dict[str, str]) -> list[str]:
    """Every `exec_module(` call not preceded, within its 8 lines, by a `sys.modules[...] =` registration (the
    helper `load_script` registers on its own line before it)."""
    out = []
    for rel, body in sorted(files.items()):
        lines = body.splitlines()
        for i, ln in enumerate(lines):
            if ".exec_module(" not in ln or ln.lstrip().startswith("#"):
                continue
            back = "\n".join(lines[max(0, i - 8):i])
            if not re.search(r"sys\.modules\[[^\]]+\]\s*=", back):
                out.append(f"{rel}:{i + 1}")
    return out


def test_every_by_path_load_on_the_deciding_path_is_registered():
    files = {}
    for d in DECIDING:
        for p in sorted((ROOT / d).glob("*.py")):
            rel = p.relative_to(ROOT).as_posix()
            if rel not in TEXT_ONLY:
                files[rel] = p.read_text(encoding="utf-8")
    line = deciding_line_files((ROOT / DRAFT).read_text(encoding="utf-8"))
    assert {"scripts/wave42_r2_apply.py", "scripts/wave42_apply.py", "scripts/h4_rebaseline.py",
            "scripts/run_clean.py"} <= set(line), line             # f-4: the scripts the earlier scan missed
    missing = [rel for rel in line if not (ROOT / rel).is_file()]
    assert missing == [], f"the deciding-files line names files absent here: {missing}"
    for rel in tuple(EXTRA) + tuple(line):
        if (ROOT / rel).is_file() and rel not in TEXT_ONLY:
            files[rel] = (ROOT / rel).read_text(encoding="utf-8")
    assert unregistered(files) == []
    control = {"x.py": "spec = importlib.util.spec_from_file_location(n, p)\nmod = importlib.util.module_from_spec(spec)"
                       "\nspec.loader.exec_module(mod)\n"}
    assert unregistered(control) == ["x.py:3"]
