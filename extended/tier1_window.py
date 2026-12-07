"""Topstep's Tier 1 news window, read from the record by field (Q-284; the red team's m-1 on Q-279, 2026-12-07).

    from extended import tier1_window as TW
    w = TW.load()                       # the structured `tier1_news_window_bounds`, checked against its quote
    for ev in w.events:                 # CPI, the FOMC decision and press conference, NFP, PPI, in the page's order
        ev.announcement_ct, ev.start_min, ev.end_min      # CT clock; minutes after CT midnight
    # the surveys' window on the trading-day clock (`extended.triggers.Window`):
    #   T.release_window(DC.slot_of(ev.announcement_ct), w.before_min, w.after_min, TW.KEY)

**The record** (`config/rules_extended.yaml`, key `tier1_news_window_bounds`; articles 13613539 and 18515544, read
2026-12-06 by the rules-verifier, merged under E-373 (1)). Its value is a mapping of named fields, each what the quote
states or the literal `"unstated"` (`UNSTATED`), never a default: each end's inclusion, whether the table is the whole
list ("for example"), whether the window itself reaches a Live account. A caller that needs an unstated field declares
its own reading of the gap (the record's convention for `unstated`); this module supplies none.

**The status.** The entry is `changed` by the file's own convention: read on the official page on its date, and
different from Stage 2's reading (CPI only, RULES_LEDGER section C; Stage 2's `rules.yaml` has no key). The generic
loaders (`firm_terms.record_value`, `levers_terms.record_value`) refuse every status but `verified`, and still do. This
loader accepts `verified`, and `changed` only for a key in `ADOPTED_CHANGED`, which names the lead's rows that use the
reading (E-372 (6): no entry inside "the verified Tier 1 window (Topstep, articles 13613539 and 18515544, read
2026-12-06)"; E-373 (1): the entry merged). Any other status refuses (`firm_terms.UnverifiedTerm`).

**Fail-loud** (`MalformedWindow`, a `firm_terms.TermParseError`): a field missing, unknown, of the wrong type or out of
range; and every stated field checked against the entry's verbatim `quote` -- the minutes against "(5 minutes before, 5
minutes after)" and "10-minute window", each event's row as `"<name> | <announcement> | <window>"`, its 24-hour
`announcement_ct` against the 12-hour cell, its window against announcement minus `before_min` to plus `after_min`, the
products against "Minis (...)", the held-position, pending-order and Live sentences -- and `applies_to` against the
verifier's note on the page's two tables. A record that changes shape stops the build; nothing is guessed.

**Not Topstep's: the flatten.** Topstep lets a position opened before the window be kept and managed through it
(`positions_may_be_held`). The flatten at a window's start that the designs apply is the operator's rule (E-202 (2)(a),
under E-200 R-1), not this rule; and "never within 5 minutes of any scheduled release" beyond this table is the lead's
default (E-372 (6)), not Topstep's. Neither is read here.

Pure Python: the record is read as YAML through `firm_terms.record_entry`; nothing here imports the engine.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Mapping

from extended import firm_terms as FT

KEY = "tier1_news_window_bounds"
UNSTATED = "unstated"
#: the `changed` keys this loader accepts, each with the lead's rows that adopt the reading for use
ADOPTED_CHANGED: dict[str, str] = {KEY: "E-372 (6); E-373 (1)"}

#: the value's fields: each required, none other allowed
REQUIRED = frozenset({"before_min", "after_min", "start_inclusive", "end_inclusive", "events", "events_complete",
                      "products", "applies_in", "applies_to", "live", "positions_may_be_held",
                      "held_if_open_before_min", "pending_orders_fill", "new_pending_orders_placeable", "text"})
EVENT_FIELDS = frozenset({"name", "announcement_ct", "announcement_as_stated", "window_as_stated"})
LIVE_FIELDS = frozenset({"window", "balance_below_usd", "max_contracts"})
#: the flags that may be a boolean or `UNSTATED`
FLAGS = ("start_inclusive", "end_inclusive", "events_complete", "positions_may_be_held", "pending_orders_fill",
         "new_pending_orders_placeable")

_HHMM = re.compile(r"([01]\d|2[0-3]):([0-5]\d)")
_CLOCK12 = re.compile(r"(1[0-2]|[1-9]):([0-5]\d) (AM|PM)")
_WINDOW12 = re.compile(r"(1[0-2]|[1-9]):([0-5]\d) to (1[0-2]|[1-9]):([0-5]\d) (AM|PM)")


class MalformedWindow(FT.TermParseError):
    """The record's Tier 1 window is not of the shape this loader reads, or disagrees with its own quote."""


@dataclass(frozen=True)
class Tier1Event:
    """One row of the article's schedule table. Minutes are after CT midnight; `start_min` .. `end_min` the window's
    stated bounds (whether each end is inside is the window's `start_inclusive` / `end_inclusive`)."""

    name: str
    announcement_ct: str
    announcement_min: int
    start_min: int
    end_min: int
    announcement_as_stated: str
    window_as_stated: str


@dataclass(frozen=True)
class LiveRule:
    """The article's Live sentence: below `balance_below_usd`, at most `max_contracts` during Tier 1 News Events;
    `window` whether the no-new-opening window itself reaches a Live account (unstated)."""

    window: bool | str
    balance_below_usd: float
    max_contracts: int


@dataclass(frozen=True)
class Tier1Window:
    key: str
    status: str
    adopted_by: str | None
    article_id: str
    date_read: str
    before_min: int
    after_min: int
    start_inclusive: bool | str
    end_inclusive: bool | str
    events: tuple[Tier1Event, ...]
    events_complete: bool | str
    products: tuple[str, ...]
    applies_in: str
    applies_to: tuple[str, ...]
    live: LiveRule
    positions_may_be_held: bool | str
    held_if_open_before_min: int | str
    pending_orders_fill: bool | str
    new_pending_orders_placeable: bool | str
    text: str


# ------------------------------------------------------------------------------------------------ helpers


def _flat(s: Any) -> str:
    return " ".join(str(s).split())


def _fail(msg: str) -> MalformedWindow:
    return MalformedWindow(f"{KEY}: {msg}")


def _whole(v: Any, name: str, *, positive: bool = True) -> int:
    if isinstance(v, bool) or not isinstance(v, int) or (positive and v <= 0):
        raise _fail(f"`{name}` must be a {'positive ' if positive else ''}whole number, got {v!r}")
    return int(v)


def _flag(v: Any, name: str) -> bool | str:
    if isinstance(v, bool) or v == UNSTATED:
        return v
    raise _fail(f"`{name}` must be true, false or {UNSTATED!r}, got {v!r}")


def _text(v: Any, name: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise _fail(f"`{name}` must be non-empty text, got {v!r}")
    return v


def _need(quote: str, phrase: str, what: str) -> None:
    if _flat(phrase) not in quote:
        raise _fail(f"{what}: {phrase!r} is not in the entry's quote")


def _min12(h: str, m: str, mer: str) -> int:
    return (int(h) % 12 + (12 if mer == "PM" else 0)) * 60 + int(m)


def _event(raw: Any, i: int, before: int, after: int, quote: str) -> Tier1Event:
    if not isinstance(raw, Mapping):
        raise _fail(f"event {i} must be a mapping, got {raw!r}")
    missing, extra = EVENT_FIELDS - set(raw), set(raw) - EVENT_FIELDS
    if missing or extra:
        raise _fail(f"event {i}: missing {sorted(missing)}, unknown {sorted(extra)}")
    name = _text(raw["name"], f"events[{i}].name")
    ann_ct = _text(raw["announcement_ct"], f"events[{i}].announcement_ct")
    ann12 = _text(raw["announcement_as_stated"], f"events[{i}].announcement_as_stated")
    win12 = _text(raw["window_as_stated"], f"events[{i}].window_as_stated")
    m = _HHMM.fullmatch(ann_ct)
    if m is None:
        raise _fail(f"events[{i}].announcement_ct must be HH:MM on the 24-hour clock, got {ann_ct!r}")
    ann = int(m.group(1)) * 60 + int(m.group(2))
    c = _CLOCK12.fullmatch(ann12)
    if c is None or _min12(*c.groups()) != ann:
        raise _fail(f"events[{i}] ({name}): announcement_ct {ann_ct!r} is not the stated {ann12!r}")
    w = _WINDOW12.fullmatch(win12)
    if w is None:
        raise _fail(f"events[{i}] ({name}): window_as_stated {win12!r} is not 'H:MM to H:MM AM|PM'")
    sh, sm, eh, em, mer = w.groups()
    end = _min12(eh, em, mer)
    start = end - (before + after)
    if end != ann + after or (int(sh) % 12) * 60 + int(sm) != start % 720:
        raise _fail(f"events[{i}] ({name}): the stated window {win12!r} is not {before} minutes before to {after} "
                    f"after the announcement {ann12!r}")
    _need(quote, f'"{name} | {ann12} | {win12}"', f"events[{i}]'s table row")
    return Tier1Event(name, ann_ct, ann, start, end, ann12, win12)


# ------------------------------------------------------------------------------------------------ the loader


def load(entry: Mapping[str, Any] | None = None) -> Tier1Window:
    """The structured Tier 1 window from the record (or from `entry`, a record entry of the same shape: the tests'
    planted defects). Refuses (`firm_terms.UnverifiedTerm`) a status other than `verified` or an adopted `changed`;
    refuses (`MalformedWindow`) any field missing, unknown, mistyped or in disagreement with the quote."""
    e = FT.record_entry(KEY) if entry is None else entry
    if e.get("key") != KEY:
        raise _fail(f"this loader reads {KEY!r} only, got the entry {e.get('key')!r}")
    status = e.get("status")
    if status == "verified":
        adopted = None
    elif status == "changed" and KEY in ADOPTED_CHANGED:
        adopted = ADOPTED_CHANGED[KEY]
    else:
        raise FT.UnverifiedTerm(f"{KEY}: status {status!r} -- loaded only when 'verified', or 'changed' under a lead's "
                                f"row adopting it (ADOPTED_CHANGED: {sorted(ADOPTED_CHANGED)})")
    v = e.get("value")
    if not isinstance(v, Mapping):
        raise _fail(f"the value must be the structured mapping (Q-284), got {type(v).__name__}")
    missing, extra = REQUIRED - set(v), set(v) - REQUIRED
    if missing or extra:
        raise _fail(f"the value: missing {sorted(missing)}, unknown {sorted(extra)}")
    quote = _flat(_text(e.get("quote"), "quote"))
    note = _flat(e.get("note") or "")

    before = _whole(v["before_min"], "before_min")
    after = _whole(v["after_min"], "after_min")
    _need(quote, f"({before} minutes before, {after} minutes after)", "before_min / after_min")
    _need(quote, f"the {before + after}-minute window", "the window's length")
    flags = {f: _flag(v[f], f) for f in FLAGS}

    raw = v["events"]
    if not isinstance(raw, list) or not raw:
        raise _fail(f"`events` must be a non-empty list, got {raw!r}")
    events = tuple(_event(r, i, before, after, quote) for i, r in enumerate(raw))
    names = [ev.name for ev in events]
    if len(set(names)) != len(names):
        raise _fail(f"an event is listed twice: {names}")

    products = v["products"]
    if not isinstance(products, list) or not products or not all(isinstance(p, str) and p for p in products):
        raise _fail(f"`products` must be a non-empty list of symbols, got {products!r}")
    _need(quote, f"Minis ({', '.join(products)})", "products")

    applies_in = _text(v["applies_in"], "applies_in")
    _need(quote, f"in {applies_in}", "applies_in")
    applies_to = v["applies_to"]
    if not isinstance(applies_to, list) or not applies_to or not all(isinstance(a, str) and a for a in applies_to):
        raise _fail(f"`applies_to` must be a non-empty list of account types, got {applies_to!r}")
    for a in applies_to:
        if f'"{a}s"' not in note:
            raise _fail(f"applies_to {a!r}: the note names no {a + 's'!r} table")

    live = v["live"]
    if not isinstance(live, Mapping) or set(live) != LIVE_FIELDS:
        raise _fail(f"`live` must have exactly {sorted(LIVE_FIELDS)}, got {live!r}")
    bal = _whole(live["balance_below_usd"], "live.balance_below_usd")
    cap = _whole(live["max_contracts"], "live.max_contracts")
    _need(quote, f"Live traders with a balance below ${bal:,} will be limited to {cap} contract"
                 f"{'' if cap == 1 else 's'} during Tier 1 News Events", "live")
    live_rule = LiveRule(_flag(live["window"], "live.window"), float(bal), cap)

    held = v["held_if_open_before_min"]
    if flags["positions_may_be_held"] is True:
        held = _whole(held, "held_if_open_before_min")
        _need(quote, f"prior to {held} minutes before the news event", "held_if_open_before_min")
        _need(quote, "may keep them open and manage them through", "positions_may_be_held")
    elif held != UNSTATED:
        raise _fail(f"held_if_open_before_min must be {UNSTATED!r} unless positions_may_be_held is true, got {held!r}")
    if flags["pending_orders_fill"] is False:
        _need(quote, f"They will not fill during the {before + after}-minute window", "pending_orders_fill")
    if flags["new_pending_orders_placeable"] is False:
        _need(quote, "new pending orders intended to execute during this timeframe", "new_pending_orders_placeable")
        _need(quote, "cannot be placed.", "new_pending_orders_placeable")

    return Tier1Window(key=KEY, status=str(status), adopted_by=adopted, article_id=str(e.get("article_id")),
                       date_read=str(e.get("date_read")), before_min=before, after_min=after,
                       start_inclusive=flags["start_inclusive"], end_inclusive=flags["end_inclusive"], events=events,
                       events_complete=flags["events_complete"], products=tuple(products), applies_in=applies_in,
                       applies_to=tuple(applies_to), live=live_rule,
                       positions_may_be_held=flags["positions_may_be_held"], held_if_open_before_min=held,
                       pending_orders_fill=flags["pending_orders_fill"],
                       new_pending_orders_placeable=flags["new_pending_orders_placeable"],
                       text=_text(v["text"], "text"))


__all__ = ["KEY", "UNSTATED", "ADOPTED_CHANGED", "REQUIRED", "MalformedWindow", "Tier1Event", "LiveRule",
           "Tier1Window", "load"]
