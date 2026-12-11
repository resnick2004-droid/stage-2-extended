"""F-15's seed guard, written at the pin by the gatekeeper in F-14's form (`tests/test_ts_draft.py`'s never lines).

The block of `prereg/F-15_trigger_screen_w1.md` section 14 is held here by arithmetic, with no literal of it in this
file: it is the text's only seed-shaped literal, section 14's one row in the form `ts_screen._block_from` reads, and no
other declaration holds it; it is neither F-14's block nor a block of the three-way seed module. The build round's
draft test of F-15 (its section 17a item 9) takes this guard over.

Text only: no bar, no engine, no outcome.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parents[1]
DECLARATION = ROOT / "prereg" / "F-15_trigger_screen_w1.md"
F14 = ROOT / "prereg" / "F-14_trigger_screen.md"

#: the seed block the gatekeeper wrote at the pin (section 14), by arithmetic: no literal of it in this file
_PREFIX = 2026 * 1000 + 227
SEED_BLOCK = (_PREFIX * 10 + 5,)
#: the files besides the declaration that may hold a literal of the block (none yet)
DECLARED_USES: tuple[str, ...] = ()

_ROW = r"^\|\s*(\d{8})\s*\|\s*the screen's one block"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")   # universal newlines, as tests/test_ts_draft.py reads F-14 (a CRLF checkout reads as LF)


def _section_14(t: str) -> str:
    return t.split("## 14. Seeds", 1)[1].split("\n## ", 1)[0]


def test_the_block_is_the_texts_one_seed_literal_and_no_other_declaration_holds_it():
    t = _text(DECLARATION)
    assert "\r\n" not in t
    assert set(re.findall(r"\b20\d{6}\b", t)) == {str(s) for s in SEED_BLOCK}
    lit = re.compile(r"\b(?:" + "|".join(str(s) for s in SEED_BLOCK) + r")\b")
    others = [f.relative_to(ROOT).as_posix() for f in sorted((ROOT / "prereg").glob("*.md"))
              if f != DECLARATION and lit.search(_text(f))]
    assert others == [], others


def test_the_block_is_section_14s_one_row_in_the_form_the_screen_reads():
    rows = re.findall(_ROW, _section_14(_text(DECLARATION)), flags=re.M)
    assert rows == [str(SEED_BLOCK[0])]
    assert len(rows[0]) == 8


def test_the_block_is_not_f14s_nor_a_three_way_block():
    from extended import three_way_seeds as TWS

    f14 = re.findall(_ROW, _section_14(_text(F14)), flags=re.M)
    assert len(f14) == 1 and int(f14[0]) not in SEED_BLOCK
    assert not any(TWS.in_block(s) for s in SEED_BLOCK)


def test_a_planted_second_literal_is_found():
    """A positive control: the literal check refuses a text holding a second seed-shaped literal."""
    t = _text(DECLARATION) + "\nA planted 20991234.\n"
    assert set(re.findall(r"\b20\d{6}\b", t)) != {str(s) for s in SEED_BLOCK}
