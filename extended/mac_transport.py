"""How a Mac run's result files travel (Q-258): each output CSV goes on its `mac/<run>` branch as
`results/<file>.csv.gz`, a deterministic gzip of the CSV's bytes -- GitHub refuses any file over 100 MB (GH001, its
pre-receive hook), and some of H4-B's trades files on the Mac are larger.

    from extended import mac_transport as MT
    info = MT.gzip_file(csv, csv_gz)       # {"path", "raw_sha256", "raw_bytes", "gz_sha256", "gz_bytes"}
    raw_sha, raw_bytes = MT.gunzip_file(csv_gz, csv)

**The form** (`FORM`, recorded in the agent's `run.json`): gzip level `GZ_LEVEL`, the header's modification time 0,
no file name, the OS byte as Python writes it -- the same CSV gives the same bytes on the same machine (zlib's output
may differ between zlib builds, so the `gz_sha256` recorded in `run.json` is the one checked, never one recomputed
elsewhere). The sidecar manifests are unchanged: their `sha256` is the raw CSV's, and the lead's collect step
(`scripts/mac_collect.py`) decompresses each file and checks the raw bytes against the manifest and `run.json`, and the
compressed bytes against `run.json`, before anything is copied.

**The limit** (`GZ_LIMIT_BYTES`, declared here): below GitHub's 100 MB refusal with room to spare. A compressed file
over it is refused by the agent with its reason and never pushed (splitting such a file would be its own item; Q-258's
hand-back says whether any known file needs it).

Light: the standard library only.
"""
from __future__ import annotations

import gzip
import hashlib
import zlib
from pathlib import Path

GZ_SUFFIX = ".gz"
GZ_LEVEL = 9
#: the largest compressed file the agent pushes (bytes): below GitHub's 100 MB refusal (GH001)
GZ_LIMIT_BYTES = 95_000_000
#: what `run.json` records of the form
FORM = {"format": "gzip", "level": GZ_LEVEL, "mtime": 0, "name": None, "limit_bytes": GZ_LIMIT_BYTES}
BLOCK = 1 << 20


class TransportError(ValueError):
    """A compressed file that cannot be read back."""


class _Hashing:
    """A write-only file that hashes and counts what is written, then passes it on."""

    def __init__(self, f):
        self.f, self.h, self.n = f, hashlib.sha256(), 0

    def write(self, b) -> int:
        self.h.update(b)
        self.n += len(b)
        return self.f.write(b)

    def flush(self) -> None:
        self.f.flush()


def gzip_file(src: Path | str, dst: Path | str, level: int = GZ_LEVEL) -> dict:
    """`src` compressed into `dst` in the declared form (mtime 0, no name, `level`); the sha256 and size of both."""
    src, dst = Path(src), Path(dst)
    raw_h, raw_n = hashlib.sha256(), 0
    with open(dst, "wb") as out:
        sink = _Hashing(out)
        with open(src, "rb") as f, gzip.GzipFile(filename="", mode="wb", compresslevel=level, fileobj=sink,
                                                 mtime=0) as gz:
            for block in iter(lambda: f.read(BLOCK), b""):
                raw_h.update(block)
                raw_n += len(block)
                gz.write(block)
    return {"path": dst.name, "raw_sha256": raw_h.hexdigest(), "raw_bytes": raw_n, "gz_sha256": sink.h.hexdigest(),
            "gz_bytes": sink.n}


def gunzip_stream(fileobj, dst: Path | str) -> tuple[str, int]:
    """The gzip stream `fileobj` decompressed into `dst`; (the raw sha256, the raw size). TransportError when it is
    not a whole gzip stream."""
    h, n = hashlib.sha256(), 0
    try:
        with gzip.GzipFile(fileobj=fileobj, mode="rb") as gz, open(dst, "wb") as out:
            for block in iter(lambda: gz.read(BLOCK), b""):
                h.update(block)
                n += len(block)
                out.write(block)
    except (OSError, EOFError, zlib.error) as exc:
        raise TransportError(f"not a whole gzip file ({type(exc).__name__}: {exc})") from None
    return h.hexdigest(), n


def gunzip_file(src: Path | str, dst: Path | str) -> tuple[str, int]:
    """`src` (a gzip file) decompressed into `dst`; (the raw sha256, the raw size)."""
    with open(src, "rb") as f:
        return gunzip_stream(f, dst)


def sha256_file(p: Path | str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


__all__ = ["GZ_SUFFIX", "GZ_LEVEL", "GZ_LIMIT_BYTES", "FORM", "TransportError", "gzip_file", "gunzip_file",
           "gunzip_stream", "sha256_file"]
