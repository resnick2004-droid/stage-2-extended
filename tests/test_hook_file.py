"""Q-266 (E-376 (3)): every git hook a test installs is executable (`tests/hook_file.py`).

The Mac's first parity run (mac-q266a-parity-1) failed every test that ran a hook the test had installed with
`shutil.copyfile`, `write_bytes` or `write_text`: off Windows such a file is not executable, so git skips the hook
("hint: ... was ignored because it's not set as executable") and the test sees a commit or a push no hook checked. Git
for Windows runs a hook whatever its mode, so the PC cannot show the failure; these tests hold the cause instead:

- `install_hook` sets the execute bits on what it writes, from a file, bytes or text (`os.chmod` recorded, so the
  check runs on Windows too; on a POSIX system the file's own mode is read as well);
- no test file writes into a hooks folder except through it (an AST scan of `tests/*.py`), the installer's own tests
  excepted; planted writes are found (the positive control), and a write through the helper is not.
"""
from __future__ import annotations

import ast
import os
import re
import stat
import sys
from pathlib import Path

import pytest

import hook_file as HF

TESTS = Path(__file__).resolve().parent
#: files that write hook files on purpose without running them as hooks: the installer's own tests (the installer
#: sets the bits itself, `scripts/install_hooks.py` `install_bytes`) and the helper
EXEMPT = {"test_install_hooks.py": "tests the installer, which sets the execute bits itself",
          "hook_file.py": "the helper"}
#: a destination that names a hooks folder or a hook file git runs
HOOK_DEST = re.compile(r"\bhooks?\b|\bhk\b|pre-receive|post-index-change|pre-commit|commit-msg|post-commit", re.I)
WRITERS = {"write_bytes", "write_text"}
COPIERS = {"copyfile", "copy", "copy2"}


def hook_writes(source: str) -> list[tuple[int, str]]:
    """(line, destination) of every copy or write whose destination names a hook, in `source`."""
    tree = ast.parse(source)
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        name = node.func.attr
        if name in WRITERS:
            dest = node.func.value
        elif name in COPIERS and isinstance(node.func.value, ast.Name) and node.func.value.id == "shutil" \
                and len(node.args) >= 2:
            dest = node.args[1]
        else:
            continue
        text = ast.get_source_segment(source, dest) or ""
        if HOOK_DEST.search(text):
            out.append((node.lineno, text))
    return out


def test_install_hook_sets_the_execute_bits_from_each_source(tmp_path, monkeypatch):
    seen: list[tuple[str, int]] = []
    real = os.chmod

    def record(p, mode, *a, **kw):
        seen.append((Path(p).name, mode))
        return real(p, mode, *a, **kw)

    monkeypatch.setattr(HF.os, "chmod", record)
    src = tmp_path / "src"
    src.write_bytes(b"#!/bin/sh\nexit 0\n")
    if os.name != "nt":
        os.chmod(src, 0o644)
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    HF.install_hook(hooks / "pre-commit", src=src)
    HF.install_hook(hooks / "pre-receive", data=b"#!/bin/sh\nexit 1\n")
    HF.install_hook(hooks / "post-index-change", text="#!/bin/sh\nexit 0\n")
    assert [n for n, _ in seen] == ["pre-commit", "pre-receive", "post-index-change"]
    assert all(m & HF.EXEC_BITS == HF.EXEC_BITS for _, m in seen), seen
    assert (hooks / "pre-commit").read_bytes() == src.read_bytes()
    assert (hooks / "pre-receive").read_bytes() == b"#!/bin/sh\nexit 1\n"
    assert (hooks / "post-index-change").read_bytes() == b"#!/bin/sh\nexit 0\n"      # LF, whatever the platform
    if os.name != "nt":                                   # the file's own mode, where the platform keeps one
        for n in ("pre-commit", "pre-receive", "post-index-change"):
            assert stat.S_IMODE((hooks / n).stat().st_mode) & HF.EXEC_BITS == HF.EXEC_BITS, n
        assert stat.S_IMODE(src.stat().st_mode) & stat.S_IXUSR == 0     # the control: a plain file is not
    with pytest.raises(TypeError):
        HF.install_hook(hooks / "x", data=b"a", text="a")
    with pytest.raises(TypeError):
        HF.install_hook(hooks / "x")


def test_the_scan_finds_planted_hook_writes_and_passes_the_helper():
    planted = (
        "import shutil\n"
        "def a(src, hooks, name):\n    shutil.copyfile(src, hooks / name)\n"
        "def b(hk, name, src):\n    shutil.copyfile(src / name, hk / name)\n"
        "def c(origin, X):\n    (origin / 'hooks' / 'pre-receive').write_bytes(X)\n"
        "def d(hooks, t):\n    (hooks / 'post-index-change').write_text(t, encoding='utf-8')\n"
        "def e(hook, X):\n    hook.write_bytes(X)\n"
    )
    assert [ln for ln, _ in hook_writes(planted)] == [3, 5, 7, 9, 11]
    fine = (
        "import shutil\nfrom hook_file import install_hook\n"
        "def a(src, hooks, name):\n    install_hook(hooks / name, src=src)\n"
        "def b(r, src):\n    shutil.copyfile(src, r / 'scripts' / 'hook_preflight.py')\n"
        "def c(dest, name, t):\n    (dest / name).write_bytes(t)\n"
    )
    assert hook_writes(fine) == []


def test_no_test_writes_a_hook_except_through_the_helper():
    found = []
    for p in sorted(TESTS.glob("*.py")):
        if p.name in EXEMPT or p.name == Path(__file__).name:
            continue
        for ln, dest in hook_writes(p.read_text(encoding="utf-8")):
            found.append(f"{p.name}:{ln}: {dest}")
    assert found == [], "a hook written without the execute bits (use tests/hook_file.py's install_hook):\n" + \
        "\n".join(found)


@pytest.mark.skipif(sys.platform == "win32", reason="git for Windows runs a hook whatever its mode")
def test_git_runs_a_hook_the_helper_installs_and_skips_a_plain_copy(tmp_path):
    """Off Windows, git itself: a pre-commit hook that refuses, installed by the helper, refuses the commit; the same
    file written plainly is skipped with git's hint (the defect the Mac's parity run showed)."""
    import subprocess

    def git(r, *a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a],
                              cwd=r, capture_output=True, text=True, timeout=120)

    out = {}
    for how in ("helper", "plain"):
        r = tmp_path / how
        r.mkdir()
        git(r, "init", "-q")
        hook = r / ".git" / "hooks" / "pre-commit"
        hook.parent.mkdir(exist_ok=True)
        body = "#!/bin/sh\necho refused-by-hook >&2\nexit 1\n"
        if how == "helper":
            HF.install_hook(hook, text=body)
        else:
            hook.write_text(body, encoding="utf-8", newline="\n")
            os.chmod(hook, 0o644)
        out[how] = git(r, "commit", "-q", "--allow-empty", "-m", "x")
    assert out["helper"].returncode != 0 and "refused-by-hook" in out["helper"].stderr
    assert out["plain"].returncode == 0 and "not set as executable" in out["plain"].stderr
