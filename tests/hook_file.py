"""A git hook file a test installs, made executable (Q-266, E-376 (3)).

Git runs a hook only when its file is executable; off Windows a file written by `shutil.copyfile`, `write_bytes` or
`write_text` is not (`0o644` from the umask), so git skips it with "hint: The '.git/hooks/pre-commit' hook was ignored
because it's not set as executable" and the test sees a commit no hook checked. On Windows git for Windows runs a hook
whatever its mode, which is why the hook tests passed on the PC and failed on the Mac's first parity run
(mac-q266a-parity-1). `scripts/install_hooks.py` already sets the bits on the real hooks (`install_bytes`); this does
the same for the hooks the tests install into their throwaway repositories. `tests/test_hook_file.py` holds every
test's hook write to this helper.
"""
from __future__ import annotations

import os
import shutil
import stat
from pathlib import Path

#: the execute bits added, as `scripts/install_hooks.py`'s `install_bytes` adds them
EXEC_BITS = stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH


def make_executable(dst: Path | str) -> Path:
    """`chmod +x` on `dst` (a no-op on Windows, needed elsewhere)."""
    p = Path(dst)
    os.chmod(p, stat.S_IMODE(p.stat().st_mode) | EXEC_BITS)
    return p


def install_hook(dst: Path | str, *, src: Path | str | None = None, data: bytes | None = None,
                 text: str | None = None) -> Path:
    """Write the hook `dst` from exactly one of `src` (a file copied), `data` (bytes) or `text` (written UTF-8 with
    LF line ends), then make it executable."""
    if sum(x is not None for x in (src, data, text)) != 1:
        raise TypeError("install_hook takes exactly one of src, data, text")
    p = Path(dst)
    if src is not None:
        shutil.copyfile(src, p)
    elif data is not None:
        p.write_bytes(data)
    else:
        p.write_text(text, encoding="utf-8", newline="\n")
    return make_executable(p)
