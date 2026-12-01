"""Q-236: scripts/records_scope.py, the study's static records scan, on a synthetic tree -- what it catches (a named
path, an import chain, a data file, a git read, a walk) and the blind spot it states (a path built from character codes),
which is why the hook's records set is measured instead (tests/test_records_trace.py, tests/test_fasttier_select.py)."""
from __future__ import annotations

import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import records_scope as R  # noqa: E402

FILES = {
    "extended/__init__.py": "",
    "extended/paths.py": 'from pathlib import Path\nLOG = Path(__file__).parent.parent / "DECISIONS.md"\n',
    "extended/pure.py": "def f():\n    return 1\n",
    "extended/gitread.py": 'import subprocess\n\n\ndef head():\n    return subprocess.run(["git", "log", "-1"])\n',
    "extended/gitinert.py": 'import subprocess\n\n\ndef top():\n    return subprocess.run(["git", "rev-parse", '
                            '"--show-toplevel"])\n',
    "tests/test_direct.py": 'def test_x():\n    assert open("prereg/F-01_x.md")\n',
    "tests/test_chain.py": "from extended import paths\n\n\ndef test_x():\n    assert paths.LOG\n",
    "tests/test_pure.py": "from extended import pure\n\n\ndef test_x():\n    assert pure.f() == 1\n",
    "tests/test_git.py": "from extended import gitread\n\n\ndef test_x():\n    assert gitread\n",
    "tests/test_inert.py": "from extended import gitinert\n\n\ndef test_x():\n    assert gitinert\n",
    "tests/test_walk.py": "import os\n\n\ndef test_x():\n    assert list(os.walk('.'))\n",
    "tests/data/golden.json": '{"source": "docs/plans/LEVER_TABLE.md"}\n',
    "tests/test_golden.py": 'import json\n\n\ndef test_x():\n    assert json.load(open("tests/data/golden.json"))\n',
    "tests/test_codes.py": textwrap.dedent('''\
        from pathlib import Path


        def test_x():
            name = "".join(chr(c) for c in (83, 84, 65, 84, 85, 83)) + "." + "md"
            assert Path(name).read_text()
        '''),
    "tests/test_message.py": 'def test_x():\n    """Reads DECISIONS.md (a docstring is not a path)."""\n'
                             '    assert "see docs/MEASURES.md for why" \n',
}


def test_the_static_scan_catches_named_chained_data_git_and_walk_reads_and_misses_character_codes(tmp_path):
    for rel, text in FILES.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    sc = R.scan(tmp_path)
    got = set(sc.targets)
    assert {"tests/test_direct.py", "tests/test_chain.py", "tests/test_git.py", "tests/test_walk.py",
            "tests/test_golden.py"} <= got, sc.why
    assert sc.why["tests/test_chain.py"] == ["tests/test_chain.py", "extended/paths.py"]
    assert not got & {"tests/test_pure.py", "tests/test_inert.py", "tests/test_message.py"}, got
    assert "tests/test_codes.py" not in got                     # the stated blind spot (positive control of the claim)


def test_record_paths_and_names():
    assert R.is_record_path("DECISIONS.md") and R.is_record_path("docs/a/b.md") and R.is_record_path("prereg/x.md")
    assert not R.is_record_path("docs/a.py") and not R.is_record_path("CHARTER.md")
    assert R.names_record("prereg/F-*.md") and R.names_record("docs") and R.names_record("HEAD:DECISIONS.md")
    assert not R.names_record("see docs/MEASURES.md") and not R.names_record("extended/x.py")
