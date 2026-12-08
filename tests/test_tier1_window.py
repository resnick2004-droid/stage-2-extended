"""Q-284: Topstep's Tier 1 news window (`tier1_news_window_bounds`) in a structured, loadable form.

The red team's m-1 on Q-279 (2026-12-07): the key was free text, so "read from the key alone, never typed" could not be
met, and a loader requiring `verified` refused it. The record now carries structured fields (`before_min`,
`after_min`, `events`, `applies_to`, `positions_may_be_held`, ...), every one tied to the verbatim quote, and
`extended.tier1_window.load()` is the loader the surveys use. These tests hold that:

- **the value** -- `load()` returns the structured window, and every event equals the article's schedule table as this
  test parses it from the entry's verbatim `quote` (an oracle computed from the quote, not from the fields it checks);
  the window's minutes equal the quote's "(5 minutes before, 5 minutes after)" by this test's own parse;
- **unstated stays unstated** -- what the quote does not state (each end's inclusion, whether the table is the whole
  list, whether the window reaches a Live account) is the literal "unstated", never a default;
- **the status** -- the entry stays `changed` (the file's own convention: read on the official page, differs from Stage
  2's CPI-only reading); `load()` accepts `changed` only for a key in `ADOPTED_CHANGED`; the generic
  `firm_terms.record_value` still refuses it (the safeguard is not loosened);
- **planted defects** -- a missing, misspelt, mistyped or out-of-range field, an event whose table row, announcement
  or window disagrees with the quote, an empty or duplicated event list, an unadopted status: each refuses.
- **the prose and its citations kept** -- the old free-text value (`text`), the quote, the article ids, the date read.

Synthetic: no bar, no result, no record file (DECISIONS / STATUS / docs) is read; the record entry is deep-copied
before any planted defect.
"""
from __future__ import annotations

import copy
import re

import pytest

from extended import firm_terms as FT
from extended import tier1_window as TW

KEY = "tier1_news_window_bounds"


def _entry() -> dict:
    return copy.deepcopy(FT.record_entry(KEY))


def _flat(s: object) -> str:
    return " ".join(str(s).split())


def _quote_table(quote: str) -> list[tuple[str, str, str]]:
    """The schedule table's rows as the quote holds them: (event, announcement, window), this test's own parse."""
    rows = re.findall(r'"([^"|]+?) \| (\d{1,2}:\d{2} [AP]M) \| (\d{1,2}:\d{2} to \d{1,2}:\d{2} [AP]M)"', quote)
    assert rows, "the oracle found no table row in the quote"
    return rows


def _to_min(hm: str, mer: str) -> int:
    h, m = (int(x) for x in hm.split(":"))
    return (h % 12 + (12 if mer == "PM" else 0)) * 60 + m


# ------------------------------------------------------------------------------------------------ the value


def test_the_loader_returns_the_structured_window():
    w = TW.load()
    e = FT.record_entry(KEY)
    q = _flat(e["quote"])
    m = re.search(r"\((\d+) minutes before, (\d+) minutes after\)", q)
    assert m is not None
    assert (w.before_min, w.after_min) == (int(m.group(1)), int(m.group(2)))
    rows = _quote_table(q)
    assert [ev.name for ev in w.events] == [r[0] for r in rows]
    for ev, (name, ann, win) in zip(w.events, rows):
        hm, mer = ann.split(" ")
        assert ev.announcement_min == _to_min(hm, mer), name
        a, b, mer2 = re.fullmatch(r"(\S+) to (\S+) ([AP]M)", win).groups()
        end = _to_min(b, mer2)
        assert ev.end_min == end and ev.start_min == end - (w.before_min + w.after_min), name
        assert ev.start_min % 720 == _to_min(a, "AM") % 720, name
        assert ev.announcement_ct == f"{ev.announcement_min // 60:02d}:{ev.announcement_min % 60:02d}"
    assert w.applies_to == ("Trading Combine", "Express Funded Account") and w.applies_in == "SIM"
    assert w.positions_may_be_held is True and w.held_if_open_before_min == w.before_min
    assert w.pending_orders_fill is False and w.new_pending_orders_placeable is False
    assert "NQ" in w.products
    assert w.key == KEY and w.status == "changed" and w.adopted_by == TW.ADOPTED_CHANGED[KEY]
    assert w.article_id == "13613539; 18515544" and w.date_read == "2026-12-06"


def test_unstated_fields_stay_unstated():
    w = TW.load()
    assert w.start_inclusive == TW.UNSTATED and w.end_inclusive == TW.UNSTATED
    assert w.events_complete == TW.UNSTATED
    assert w.live.window == TW.UNSTATED
    assert (w.live.balance_below_usd, w.live.max_contracts) == (3000.0, 1)


def test_the_entry_stays_changed_and_the_generic_loader_still_refuses_it():
    assert FT.record_entry(KEY)["status"] == "changed"
    with pytest.raises(FT.UnverifiedTerm):
        FT.record_value(KEY)


def test_the_prose_and_its_citations_are_kept():
    e = FT.record_entry(KEY)
    assert "whether 7:35:00 itself is inside the window is unstated" in _flat(e["value"]["text"])
    assert str(e["article_id"]) == "13613539; 18515544" and str(e["date_read"]) == "2026-12-06"
    assert str(e["url"]).startswith("https://help.topstep.com/en/articles/13613539")
    assert "Consumer Price Index (CPI) | 7:30 AM | 7:25 to 7:35 AM" in e["quote"]


def test_a_window_built_from_an_event_is_the_triggers_window():
    """The callers' path: `triggers.release_window` at the release's slot with the loaded minutes."""
    from extended import day_calendar as DC
    from extended import triggers as T

    w = TW.load()
    ev = w.events[0]
    win = T.release_window(DC.slot_of(ev.announcement_ct), w.before_min, w.after_min, KEY)
    assert DC.label(win.first) == f"{ev.start_min // 60:02d}:{ev.start_min % 60:02d}"
    assert DC.label(win.last) == f"{ev.end_min // 60:02d}:{ev.end_min % 60:02d}"


# ------------------------------------------------------------------------------------------------ planted defects


def _refuses(entry: dict, exc: type[Exception] = TW.MalformedWindow) -> str:
    with pytest.raises(exc) as info:
        TW.load(entry=entry)
    return str(info.value)


def test_the_unmutated_copy_loads():
    """The control: the copy the plants start from loads (so each refusal below is the plant's)."""
    assert TW.load(entry=_entry()) == TW.load()


@pytest.mark.parametrize("field", sorted(TW.REQUIRED))
def test_a_missing_field_refuses(field):
    e = _entry()
    del e["value"][field]
    assert field in _refuses(e)


def test_an_unknown_field_refuses():
    e = _entry()
    e["value"]["befor_min"] = 5
    assert "befor_min" in _refuses(e)


def test_the_old_prose_value_refuses():
    e = _entry()
    e["value"] = e["value"]["text"]
    _refuses(e)


@pytest.mark.parametrize("bad", ["five", -5, 0, True, 2.5, "unstated", None])
def test_a_malformed_minute_count_refuses(bad):
    e = _entry()
    e["value"]["before_min"] = bad
    _refuses(e)


def test_minutes_that_disagree_with_the_quote_refuse():
    e = _entry()
    e["value"]["before_min"] = 4
    _refuses(e)


@pytest.mark.parametrize("field,bad", [("start_inclusive", "no"), ("end_inclusive", 0), ("events_complete", None),
                                       ("positions_may_be_held", "yes"), ("pending_orders_fill", 1),
                                       ("new_pending_orders_placeable", "unknown")])
def test_a_flag_that_is_neither_a_boolean_nor_unstated_refuses(field, bad):
    e = _entry()
    e["value"][field] = bad
    assert field in _refuses(e)


@pytest.mark.parametrize("field,bad", [("announcement_ct", "7:30"), ("announcement_ct", "25:00"),
                                       ("announcement_ct", "07:31"), ("announcement_as_stated", "7:30 PM"),
                                       ("window_as_stated", "7:20 to 7:35 AM"), ("window_as_stated", "7:25 to 7:40 AM"),
                                       ("name", "Consumer Price Index")])
def test_an_event_that_disagrees_with_its_table_row_refuses(field, bad):
    e = _entry()
    e["value"]["events"][0][field] = bad
    _refuses(e)


def test_an_event_missing_a_field_refuses():
    e = _entry()
    del e["value"]["events"][1]["announcement_ct"]
    assert "announcement_ct" in _refuses(e)


def test_an_empty_or_duplicated_event_list_refuses():
    e = _entry()
    e["value"]["events"] = []
    _refuses(e)
    e = _entry()
    e["value"]["events"].append(copy.deepcopy(e["value"]["events"][0]))
    _refuses(e)


def test_a_flag_the_quote_does_not_support_refuses():
    e = _entry()
    e["value"]["held_if_open_before_min"] = 10
    _refuses(e)
    e = _entry()
    e["value"]["products"] = ["NQ"]
    _refuses(e)
    e = _entry()
    e["value"]["applies_to"] = ["Trading Combine", "Live Funded Account"]
    _refuses(e)
    e = _entry()
    e["value"]["live"]["max_contracts"] = 2
    _refuses(e)


@pytest.mark.parametrize("status", ["unverified", "unstated", "proposed", None])
def test_a_status_other_than_verified_or_adopted_changed_refuses(status):
    e = _entry()
    e["status"] = status
    _refuses(e, FT.UnverifiedTerm)


def test_changed_is_accepted_only_for_an_adopted_key(monkeypatch):
    monkeypatch.setattr(TW, "ADOPTED_CHANGED", {})
    with pytest.raises(FT.UnverifiedTerm):
        TW.load(entry=_entry())


def test_a_verified_entry_of_the_same_shape_loads():
    e = _entry()
    e["status"] = "verified"
    w = TW.load(entry=e)
    assert w.status == "verified" and w.adopted_by is None


def test_another_key_refuses():
    e = _entry()
    e["key"] = "tier1_news_events_restriction"
    _refuses(e)
