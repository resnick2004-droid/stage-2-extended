"""Wave 3.4 (the restart plan 4.3 e; CHARTER 3.3 (e), 3.9 "the finalist order rule and the plateau rule"): the plateau
check -- a finalist must sit on a plateau, not a spike. Its neighbours, in declared lever steps, are read on a fresh
declared seed set beside **a re-read of the finalist on those same seeds**, and each paired difference must stay within
a declared number of its own standard errors; a finalist that fails is refused, with the reason.

    from extended import plateau as PL
    n = len(ledger.plateau.seeds)                # the plateau's seeds (the re-read seeds unless declared apart)
    rule = PL.PlateauRule(steps=..., radius=1, tolerance_se=PL.critical_value(0.05, 10, n), margin=0.0,
                          side="worse", min_share=1.0, min_neighbours=4, min_per_lever=1)
    verdict = PL.check(finalist, space, rule, evaluate, ledger=ledger, ledger_seed=S3)
    verdict.accepted, verdict.reason

**The finalist** is a `search_space.Reading` that passes the one door on **the ledger's declared protocol** and is a
counted survey or round cell of the ledger (`search_space.admit`, the red team's B-1 and RB-2). No caller hands the
check a protocol: the selection protocol and the re-read seeds are the ones the survey declared to the ledger. A
surrogate's prediction is never a finalist. The composite is minimised. **The finalist order rule** (which counted cells
are finalists, in what order) is the search declaration's (Wave 5, the red team's m-9); this check takes one finalist.

**The comparison (the red team's B-2, the lead's ruling).** The finalist's own selection reading is the luckiest of
many, so a neighbour compared with it is worse on average even on an exactly flat surface (the winner's curse). So:
- the finalist is **re-read on the fresh seed set the survey declared** (`CellLedger.reread`: the protocol on other
  seeds, disjoint from the selection seeds), and never compared through its selection reading;
- every neighbour is read on the same re-read protocol, so each comparison is paired over the same seeds;
- d = neighbour - re-read, its standard error se from the per-seed paired differences (sd / sqrt(seeds)), and
  z = (d - margin) / se (`side="worse"`: only a worse neighbour counts against the finalist) or (|d| - margin) / se
  (`"two_sided"`). A neighbour **holds** when z <= `tolerance_se`.
The tolerance is in standard-error units of that comparison. **The margin** is the composite's material difference
in its own units (declared; zero allowed): stepping every lever, a categorical's cells included, would otherwise refuse
any finalist whose neighbours differ at all once the re-read has seeds enough to see it. A natural margin is the size
that matters (O-3, the lead's in Wave 4.2).

**The plateau's own seeds** (Q-247 item 2; E-339 (4)): when the survey declares them (`CellLedger.plateau`: a subset
of the re-read seeds, so fresh -- disjoint from the selection and screen seeds), the finalist's paired base and every
neighbour, tested or beside, are read on them, and n below is their count; the finalist's limits stay on the full
re-read seeds (F-3), where the survey decides them. Undeclared, the plateau reads the re-read seeds, as before.

**The critical value** (the red team's rm-3, the lead's ruling). `critical_value(size, k, n)` is the tolerance at which
a true plateau with k neighbours (each difference at most the margin) is accepted with probability at least 1 - size
under `"worse"` and `min_share=1` -- exactly 1 - size when every difference equals the margin -- for **the statistic as
computed here**: each z a t-statistic on n - 1 degrees of freedom (n the re-read seeds), its se estimated from its own
paired differences, all k sharing the one re-read (so equicorrelated at one half; a seed effect common to the designs
cancels in each pair). Conditional on the re-read's per-seed vector the k statistics are independent; each is (Z +
delta) / sqrt(X / (n - 1)) with delta ~ N(0, 1) from the re-read's mean and X noncentral chi-square on n - 1 degrees of
freedom whose noncentrality is chi-square on n - 1, so P(all hold) = E[G^k] is a quadrature, exact under exchangeable
Gaussian seed noise (`p_all_hold(c, k, n)`; `_QM` = 1024 probability midpoints a level, the red team's rm3-b, where 128
under-accepted at small n and large k). The textbook multivariate t, with one shared denominator, under-covers here
(it does not see k separate se's), and a normal value much more so at small n. `critical_z(size, k)` is the normal limit
(n infinite), kept for reference only. The verdict records the size its tolerance implies at the neighbours actually
read (`size_at`). **The exchangeability assumption and its bound** (the red team's rm3-a, the lead's ruling: the exact
quadrature is kept as declared). "Exact" assumes every pair of designs' seed noise has equal variance and equal
correlation. Common coin seeds across designs (a seed-keyed redraw) make the noise a field that decays with lever
distance, so two neighbours on opposite sides of the finalist correlate below one half; the size then rises, at most to
**k x P(t_{n-1} > c)** (Bonferroni, valid under any dependence: `size_bound`), which the verdict records beside
`size_at` (`size_bound`, with `size_label` naming both). The read's figures: at n = 16 and k = 10, c is about 2.80
(2.796 in the read) and the bound about 0.068 against the exact 0.05 (`tests/test_search_followups.py` computes both;
the read's simulated field is in `docs/reviews/BUILD_W34_v3_2026-11-20.md`, rm3-a). The error is a true plateau refused
too often (power lost), never a spike accepted. **The re-read seeds have a floor** of `search_space.MIN_REREAD_SEEDS`
(5), refused at the survey's declaration (`TooFewRereadSeeds`); `critical_value` refuses, never raises a bare
ValueError, when no tolerance in [-10, 60] standard errors reaches 1 - size. **The re-read's seed count is part of the
rule: it decides the power.** Take a spike twice the selection readings' sd deep, k = 10 and size 0.05. With as
many re-read seeds as the selection used, the power is about one half; with four times as many it is above nine in ten
(`tests/test_plateau.py`'s size-and-power test declares its own setup). A design-specific effect that does not change
with the coin seeds (a fixed history's luck) is not removed by a re-read: that is the history null's to bound (CHARTER
3.7).

**The neighbourhood** (`neighbours`), every step a declared number of the lever's own units (`PlateauRule.steps`):
- **every lever active in the finalist is stepped** (the red team's m-1) -- or, under `categoricals="beside"`, a
  categorical read beside (below) -- and a rule that leaves one out is refused. A
  categorical takes the step ``"cells"``: each of its other cells. A lever whose cells depend on the stepped lever (a
  source's latency and entry cells), or whose activity it sets (a slot's on/off), is repaired to its centre
  (`Space.repair`), never left invalid;
- ``axes``: each lever moved by -radius .. +radius steps alone (0 excepted); ``box``: `draws` points, each lever moved
  by a whole number of steps drawn uniformly in -radius .. +radius, all at once (the all-zero draw redrawn), from the
  seed's plateau stream (the template's seed `S3`).
The verdict reports three kinds of neighbour that are not read:
- a neighbour outside its lever's bounds is not a design (`outside`);
- a neighbour the space refuses is recorded in the ledger as a refused cell and **reported** (`refused`);
- a lever with no possible step (one cell, a zero-width range) is reported as `unsteppable`.
Every neighbour proposed is a cell of the role ``plateau:<finalist id>``, whose rule sha256 the ledger records (the red
team's m-2), and **a second check of one finalist in one ledger is refused**, under any rule.

**A lever unsteppable for this candidate** (E-325 (3), remedy (a) of the red team's B-1 on F-13's draft): a lever with
at least one neighbour generated, of which none is both admitted by the space and live -- **every step from it is
outside the range or refused by the space, or every neighbour it reaches is inert** (the caller's `inert`) -- is
unsteppable for this candidate. It is recorded beside the verdict (`unsteppable`, with its reason in
`unsteppable_why`), asks no reads and is never counted toward `min_per_lever`. The inert half is exact (an inert
neighbour's reading equals the candidate's); the refused half reads the candidate on fewer directions, so a direction
the space forbids is tested by no plateau, and the held-out test, not the plateau, bounds the verdict (the fix check's
m-1, E-332 (2)). Every other lever keeps its full test. (`lever_reads` does the counting. In a drawn box a lever
that no draw moved is not unsteppable: it reads zero and is thin, as before.)

**Categoricals read beside** (Q-246; the operator's directive E-339 (2); `PlateauRule.categoricals`). Under
``"tested"`` (Wave 3.4's rule, the default) a categorical's other cells are neighbours like any step. Under
``"beside"`` the plateau **steps continuous and integer levers only**: a categorical lever, an on/off toggle included,
is not part of the test -- its other cells (``"cells"``, as above, repaired the same way) are proposed as cells of the
plateau role, read on the same re-read protocol **after** every tested neighbour, and **reported beside the verdict**
(`PlateauVerdict.beside`: each one's d, se and z, whether it would have held, inert or not, or why it was not read --
refused by the space, or by the caller's own refusal of a design, `beside_refused`, such as its book or its gate).
A beside reading is **never a refusal and never counted**: not toward `min_neighbours`, `min_per_lever`, the share,
the unsteppable or unreadable rules, or the size figures; the verdict's accepted flag and reason are fixed before any
beside neighbour is read, so no beside reading can change them. The reason: a categorical's other cell (another
payout path, price path, latency cell, source or a slot switched on or off) is another design, not a nearby one; its
reading differs by the real effect of that choice, which a plateau rule would read as a spike, refusing a true
optimum. A history peak along a categorical direction is therefore not tested here; the held-out test, not the
plateau, bounds the verdict.

**The verdict.** The finalist is **accepted** when all four hold:
- at least one steppable lever has `min_per_lever` read neighbours (otherwise it is **unreadable**: refused, never
  carried);
- at least `min_neighbours` neighbours were read;
- every steppable lever has at least `min_per_lever` read neighbours;
- the share holding is at least `min_share`.
Otherwise it is **refused**, and the reason names what failed. The verdict records the form (`FORM`), the rule's
sha256, the re-read seeds, **the full declared protocol and its sha256** (the ledger's, the red team's rb2-a: a verdict
from a second ledger on a weaker protocol shows it), **every declared limit of the finalist read on the re-read seeds**
(`reread_limits`, BUILD_SURVEY_v2 F-3: the unselected point estimate a limit is decided on, where the selection
reading is the luckiest), the size figures, and every neighbour's d, se and z. The plateau
role is the check's alone: its cells are recorded by its pen and the role closes when the check returns (n-2).
"""
from __future__ import annotations

import functools
import hashlib
import itertools
import json
import math
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Mapping

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr
from scipy.stats import chi2, ncx2, norm, t as student_t

from extended import search_space as SS

TASK = "Wave 3.4"
SIDES = ("worse", "two_sided")
NEIGHBOURHOODS = ("axes", "box")
CELLS = "cells"
FORM = "reread-paired-se"
#: E-325 (3): the reasons a lever is unsteppable (`PlateauVerdict.unsteppable_why`)
NO_STEP = "no step generated: one cell, or every step outside the range"
ALL_REFUSED = "every step outside the range or refused by the space"
ALL_INERT = "every neighbour reached is inert"
UNREADABLE = "unreadable"
#: Q-246 (E-339 (2)): how a rule treats a categorical lever -- `tested` (its other cells neighbours like any step,
#: Wave 3.4's rule) or `beside` (read and reported beside the verdict, never counted, never a refusal)
TESTED, BESIDE = "tested", "beside"
CATEGORICAL_MODES = (TESTED, BESIDE)
#: the correlation between two neighbours' differences from one shared re-read, equal variances (exactly one half)
RHO = 0.5
_GH = np.polynomial.hermite_e.hermegauss(96)
#: probability midpoints a level of the exact law's quadrature (checked against a simulation of the statistic): 1024
#: by the red team's rm3-b (the lead's ruling), where 128 cut off enough of X's tails to under-accept at small n and
#: large k
_QM = 1024
#: the coarse grid that only brackets `critical_value`'s root for the fine one (never a tolerance itself)
_QM_BRACKET = 128
#: Gauss-Hermite nodes for delta (64); a node whose normalised weight is below this is skipped -- the skipped weight is
#: under 1e-15 in all, a bound on what it could add to a probability (`tests/test_search_followups.py`)
_GH_FLOOR = 1e-17


class PlateauRefused(ValueError):
    """A rule, a finalist or a neighbour's reading this module cannot stand behind (not a verdict: an error)."""


def _gh_nodes() -> tuple[np.ndarray, np.ndarray, float]:
    """The 64 Gauss-Hermite nodes and normalised weights for delta above `_GH_FLOOR`, and the weight skipped."""
    d, w = np.polynomial.hermite_e.hermegauss(64)
    w = w / w.sum()
    keep = w >= _GH_FLOOR
    return d[keep], w[keep], float(w[~keep].sum())


@functools.lru_cache(maxsize=8)
def _t_grid(n: int, qm: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The quadrature of the exact law (the module docstring): Gauss-Hermite nodes for delta, and `qm` probability
    midpoints of the noncentrality (chi-square, n - 1) and of X given it (noncentral chi-square, n - 1), as
    sqrt(X / (n - 1))."""
    nu = int(n) - 1
    d, w, _ = _gh_nodes()
    q = (np.arange(int(qm)) + 0.5) / int(qm)
    lam = chi2.ppf(q, nu)
    x = ncx2.ppf(q[None, :], nu, lam[:, None])
    return d, w, np.sqrt(x / nu)


def p_all_hold(c: float, k: int, n: int | None = None, shift: float = 0.0) -> float:
    """P(every one of k neighbours holds at tolerance c) on a true plateau at the margin: with `n` re-read seeds, the
    exact law of the paired t-statistics (the module docstring); with `n` None, the normal limit (k equicorrelated
    standard normals, shifted by `shift`)."""
    if n is None:
        z, w = _GH
        w = w / w.sum()
        return float(np.sum(w * norm.cdf((c - shift - math.sqrt(RHO) * z) / math.sqrt(1 - RHO)) ** int(k)))
    if shift:
        raise PlateauRefused("the exact law is the plateau's (shift 0); a shifted rate is the normal limit's")
    if int(n) < 2:
        raise PlateauRefused("a paired se needs at least two re-read seeds")
    return _p_exact(float(c), int(k), int(n), int(_QM))


@functools.lru_cache(maxsize=4096)
def _p_exact(c: float, k: int, n: int, qm: int) -> float:
    d, w, sx = _t_grid(n, qm)
    g = np.empty((len(d), sx.shape[0]))
    for i, di in enumerate(d):                      # one delta node at a time: a qm x qm slab, never qm x qm x 64
        g[i] = ndtr(c * sx - di).mean(axis=1)
    return float(np.sum(w * (g ** k).mean(axis=1)))


def _root(f: Callable[[float], float], lo: float, hi: float) -> float | None:
    try:
        return float(brentq(f, lo, hi))
    except ValueError:
        return None


def critical_value(size: float, k: int, n: int) -> float:
    """The tolerance in standard errors at which a true plateau with k neighbours, compared on n re-read seeds, is
    accepted with probability 1 - size (side 'worse', min_share 1; the module docstring's exact law at `_QM`). The root
    is bracketed from the coarse grid's and found on the fine one; no root in [-10, 60] standard errors is refused
    (`PlateauRefused`, rm3-b), never a bare ValueError."""
    if not 0.0 < size < 1.0 or int(k) < 1:
        raise PlateauRefused("a size in (0, 1) and at least one neighbour")
    if int(n) < 2:
        raise PlateauRefused("a paired se needs at least two re-read seeds")
    k, n = int(k), int(n)

    def fine(c: float) -> float:
        return p_all_hold(c, k, n) - (1.0 - size)

    c0 = _root(lambda c: _p_exact(float(c), k, n, int(_QM_BRACKET)) - (1.0 - size), -10.0, 60.0)
    if c0 is not None:
        for h in (0.02, 0.1, 0.5):
            lo, hi = max(-10.0, c0 - h * max(1.0, abs(c0))), min(60.0, c0 + h * max(1.0, abs(c0)))
            if fine(lo) < 0.0 < fine(hi):
                got = _root(fine, lo, hi)
                if got is not None:
                    return got
    got = _root(fine, -10.0, 60.0)
    if got is None:
        raise PlateauRefused(f"no tolerance in [-10, 60] standard errors accepts a plateau of {k} neighbours on {n} "
                             f"re-read seeds at 1 - {size} (rm3-b): declare more re-read seeds or fewer neighbours")
    return got


def size_bound(c: float, k: int, n: int) -> float:
    """The size bound under any dependence between the neighbours' differences (the red team's rm3-a): k times the
    chance one paired t-statistic on n - 1 degrees of freedom exceeds c (Bonferroni), at most one."""
    if int(n) < 2 or int(k) < 1:
        raise PlateauRefused("a paired se needs at least two re-read seeds, and a bound at least one neighbour")
    return float(min(1.0, int(k) * student_t.sf(float(c), int(n) - 1)))


def critical_z(size: float, k: int) -> float:
    """The normal limit of `critical_value` (n infinite): for reference, never a rule's tolerance at a finite n."""
    if not 0.0 < size < 1.0 or int(k) < 1:
        raise PlateauRefused("a size in (0, 1) and at least one neighbour")
    return float(brentq(lambda c: p_all_hold(c, k) - (1.0 - size), -10.0, 20.0))


@dataclass(frozen=True)
class PlateauRule:
    """The plateau rule's metric and radius (CHARTER 3.3 (e)); every field declared, none defaulted but the shape."""

    steps: Mapping[str, Any]
    radius: int
    tolerance_se: float
    margin: float
    side: str
    min_share: float
    min_neighbours: int
    min_per_lever: int
    neighbourhood: str = "axes"
    draws: int = 0
    #: Q-246: `tested` (Wave 3.4's rule) or `beside` (categoricals read and reported beside, never counted)
    categoricals: str = TESTED

    def __post_init__(self) -> None:
        if self.side not in SIDES:
            raise PlateauRefused(f"side is one of {SIDES}")
        if self.categoricals not in CATEGORICAL_MODES:
            raise PlateauRefused(f"categoricals is one of {CATEGORICAL_MODES}")
        if self.neighbourhood not in NEIGHBOURHOODS:
            raise PlateauRefused(f"neighbourhood is one of {NEIGHBOURHOODS}")
        if int(self.radius) < 1 or not self.steps:
            raise PlateauRefused("a radius of at least one step, and at least one stepped lever")
        if not (math.isfinite(self.tolerance_se) and self.tolerance_se >= 0):
            raise PlateauRefused("the tolerance (in standard errors) is finite and non-negative")
        if not (math.isfinite(self.margin) and self.margin >= 0):
            raise PlateauRefused("the margin (in the composite's units) is finite and non-negative")
        if not 0.0 < self.min_share <= 1.0 or int(self.min_neighbours) < 1 or int(self.min_per_lever) < 1:
            raise PlateauRefused("min_share in (0, 1], and at least one neighbour in all and a lever")
        if self.neighbourhood == "box" and int(self.draws) < 1:
            raise PlateauRefused("a box neighbourhood draws at least one point")
        object.__setattr__(self, "steps", dict(self.steps))

    def sha256(self) -> str:
        d = asdict(self)
        d["steps"] = sorted((k, v) for k, v in self.steps.items())
        if self.categoricals == TESTED:
            del d["categoricals"]              # Q-246: Wave 3.4's rule keeps its sha; `beside` is a different rule
        return hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode("utf-8")).hexdigest()

    def validate(self, space: SS.Space, design: Mapping[str, Any] | None = None) -> None:
        for name, step in self.steps.items():
            d = space.dim(name)
            if d.kind == SS.CAT:
                if step != CELLS:
                    raise PlateauRefused(f"{name}: a categorical's step is {CELLS!r}")
                continue
            if isinstance(step, bool) or not isinstance(step, (int, float)) or not step > 0:
                raise PlateauRefused(f"{name}: a positive step in the lever's units")
            if d.step is not None:
                k = float(step) / float(d.step)
                if abs(k - round(k)) > 1e-9:
                    raise PlateauRefused(f"{name}: the step {step} is not a whole number of its lattice step {d.step}")
        if design is not None:
            missing = [d.name for d in space.dims if space.active(d, design) and d.name not in self.steps]
            if missing:
                raise PlateauRefused(f"the rule leaves levers active in the finalist unstepped: {missing} (m-1: every "
                                     "active lever is stepped)")


@dataclass
class PlateauVerdict:
    accepted: bool
    reason: str
    finalist: str
    selection_value: float
    reread_value: float
    form: str
    rule: str
    reread_seeds: tuple[int, ...]
    #: the full declared protocol the check read on (the ledger's `protocol_record`) and its sha256 (rb2-a)
    protocol: dict[str, Any]
    protocol_sha256: str
    #: every declared limit measure of the finalist read on the re-read seeds, {measure: {"value", "se"}} (F-3): the
    #: unselected point estimate a limit is decided on; the selection reading is left as it is
    reread_limits: dict[str, dict[str, float | None]]
    #: the size the tolerance implies at the neighbours read, exact under exchangeable Gaussian seed noise across
    #: designs
    size_at: float
    #: the size bound under any dependence, k x P(t_{n-1} > tolerance) (rm3-a), and what the two figures are
    size_bound: float
    size_label: str
    evaluated: int
    held: int
    share: float
    neighbours: list[dict[str, Any]] = field(default_factory=list)
    refused: list[dict[str, Any]] = field(default_factory=list)
    outside: list[str] = field(default_factory=list)
    per_lever: dict[str, int] = field(default_factory=dict)
    unsteppable: list[str] = field(default_factory=list)
    libs: tuple[tuple[str, str], ...] = SS.LIBS
    #: E-323 m2-4: the neighbours read and found inert (the caller's `inert`: its journey equal to the finalist's on
    #: every replay), recorded beside the verdict and never counted toward the minimum neighbours, the share or a lever
    inert: list[dict[str, Any]] = field(default_factory=list)
    #: E-325 (3): why each lever in `unsteppable` is so -- no step generated (`NO_STEP`), or, for this candidate, every
    #: step outside or refused (`ALL_REFUSED`), or every neighbour reached inert (`ALL_INERT`)
    unsteppable_why: dict[str, str] = field(default_factory=dict)
    #: Q-246: the rule's categorical mode, and under `beside` every categorical neighbour, read after the verdict was
    #: fixed and reported here only: {"moved", "levers", "read", ...} -- read: its id, value, d, se, z, `holds_beside`
    #: (whether it would have held) and `inert`; not read: `refused` (the space's class and reason, or the caller's)
    categoricals: str = TESTED
    beside: list[dict[str, Any]] = field(default_factory=list)

    @property
    def steppable(self) -> list[str]:
        """Q-264 round 6 (n-3): the levers steppable for this candidate -- those counting live reads (`per_lever`),
        in the space's order; every other stepped lever is in `unsteppable` with its reason."""
        return list(self.per_lever)


def _moved(space: SS.Space, design: Mapping[str, Any], name: str, k: int, step: Any) -> dict[str, Any] | None:
    d = space.dim(name)
    out = dict(design)
    x = float(design[name]) + k * float(step)
    lo = float(design[d.after]) if d.after else float(d.lo)
    if not lo - 1e-9 <= x <= float(d.hi) + 1e-9:
        return None
    out[name] = int(round(x)) if d.kind == SS.INT else x
    return out


def _stepped(space: SS.Space, rule: PlateauRule, design: Mapping[str, Any]) -> list[str]:
    """The stepped levers active in `design`, in the space's order (only an active lever is stepped)."""
    return [d.name for d in space.dims if d.name in rule.steps and space.active(d, design)]


def _is_beside(space: SS.Space, rule: PlateauRule, name: str) -> bool:
    return rule.categoricals == BESIDE and space.dim(name).kind == SS.CAT


def _tested(space: SS.Space, rule: PlateauRule, design: Mapping[str, Any]) -> list[str]:
    """Q-246: the stepped levers the test reads -- every one under `tested`; under `beside` the continuous and integer
    ones only."""
    return [n for n in _stepped(space, rule, design) if not _is_beside(space, rule, n)]


def neighbours(space: SS.Space, design: Mapping[str, Any], rule: PlateauRule, *, seed: int | None = None
               ) -> tuple[list[tuple[dict[str, Any], str, tuple[str, ...]]], list[str], list[str]]:
    """([(neighbour, what moved, the levers moved)], [outside], [unsteppable levers]) of `design` under `rule`: the
    tested neighbours only (under `categoricals="beside"` no categorical moves; `beside_neighbours` gives those)."""
    rule.validate(space)
    act = _tested(space, rule, design)
    out: list[tuple[dict[str, Any], str, tuple[str, ...]]] = []
    outside: list[str] = []
    unsteppable: list[str] = []
    if rule.neighbourhood == "axes":
        for name in act:
            d = space.dim(name)
            found = False
            if d.kind == SS.CAT:
                for c in d.cells_of(design):
                    if c != design[name]:
                        nb = dict(design)
                        nb[name] = c
                        out.append((space.repair(nb, [name]), f"{name} -> {c!r}", (name,)))
                        found = True
            else:
                for k in itertools.chain(range(-int(rule.radius), 0), range(1, int(rule.radius) + 1)):
                    nb = _moved(space, design, name, k, rule.steps[name])
                    if nb is None:
                        outside.append(f"{name} {k:+d} step")
                    else:
                        out.append((space.repair(nb, [name]), f"{name} {k:+d} step", (name,)))
                        found = True
            if not found:
                unsteppable.append(name)
        return out, outside, unsteppable
    if seed is None:
        raise PlateauRefused("a box neighbourhood is drawn: give the plateau seed")
    rng = SS.child_rng(seed, SS.STREAM_PLATEAU)
    for name in act:
        d = space.dim(name)
        if d.kind == SS.CAT and len(d.cells_of(design)) < 2:
            unsteppable.append(name)
    for _ in range(int(rule.draws)):
        while True:
            ks = rng.integers(-int(rule.radius), int(rule.radius) + 1, size=len(act))
            if np.any(ks != 0):
                break
        nb: dict[str, Any] | None = dict(design)
        moved, levers = [], []
        for name, k in zip(act, ks):
            if k == 0 or nb is None:
                continue
            d = space.dim(name)
            if d.kind == SS.CAT:
                others = [c for c in d.cells_of(nb) if c != design[name]]
                if others:
                    nb[name] = others[int(rng.integers(len(others)))]
                    moved.append(f"{name} -> {nb[name]!r}")
                    levers.append(name)
                continue
            nb = _moved(space, nb, name, int(k), rule.steps[name])
            if nb is not None:
                moved.append(f"{name} {int(k):+d}")
                levers.append(name)
        if nb is None:
            outside.append("box draw outside the bounds")
        elif moved:
            out.append((space.repair(nb, levers), ", ".join(moved), tuple(levers)))
    return out, outside, unsteppable


def beside_neighbours(space: SS.Space, design: Mapping[str, Any], rule: PlateauRule
                      ) -> list[tuple[dict[str, Any], str, tuple[str, ...]]]:
    """Q-246: [(neighbour, what moved, the lever moved)] read beside the verdict -- under `categoricals="beside"`, each
    other cell of each categorical lever active in `design`, alone (axes-wise, whatever the rule's neighbourhood),
    repaired as a tested neighbour is; none under `tested`."""
    rule.validate(space)
    out: list[tuple[dict[str, Any], str, tuple[str, ...]]] = []
    for name in _stepped(space, rule, design):
        if not _is_beside(space, rule, name):
            continue
        for c in space.dim(name).cells_of(design):
            if c != design[name]:
                nb = dict(design)
                nb[name] = c
                out.append((space.repair(nb, [name]), f"{name} -> {c!r}", (name,)))
    return out


def lever_reads(stepped: list[str], structural: list[str], generated: list[tuple[str, ...]],
                rows: list[dict[str, Any]]) -> tuple[dict[str, int], dict[str, str]]:
    """E-325 (3), remedy (a): ({steppable lever: live neighbours read}, {lever unsteppable for this candidate: why}).

    `stepped` are the levers active in the candidate, `structural` those with no step generated (`neighbours`),
    `generated` the levers each generated neighbour moved (refused ones included), `rows` every neighbour read with its
    `inert` flag (inert ones included). A lever with a neighbour generated but none read live -- every step outside or
    refused (`ALL_REFUSED`), or every neighbour reached inert (`ALL_INERT`) -- is unsteppable for this candidate and
    asks no reads; every other lever not structural counts its live reads."""
    per_lever: dict[str, int] = {}
    why: dict[str, str] = {}
    for name in stepped:
        if name in structural:
            continue
        gen = sum(name in lv for lv in generated)
        reached = [r for r in rows if name in r["levers"]]
        live = sum(not r["inert"] for r in reached)
        if gen and not live:
            why[name] = ALL_INERT if reached else ALL_REFUSED
            continue
        per_lever[name] = live
    return per_lever, why


def steppable(space: SS.Space, design: Mapping[str, Any], rule: PlateauRule, *, seed: int | None = None
              ) -> dict[str, Any]:
    """Q-264 round 6 (the fix check's n-3): which tested levers of `design` are steppable under `rule` **by the space
    alone**, before any read -- {"steppable": [lever, ...], "unsteppable": {lever: why}} with `check`'s own reasons:
    `NO_STEP` (no step generated), `ALL_REFUSED` (every step outside the bounds or refused by the space, e.g. S1 under
    the resolution region). The same `neighbours`, `space.check` and `lever_reads` as `check`, every admitted neighbour
    taken as read and live: a lever steppable here may still prove `ALL_INERT` once read; one unsteppable here is so in
    `check` too. Reads nothing, draws nothing under the axes neighbourhood."""
    nbs, _, structural = neighbours(space, design, rule, seed=seed)
    rows = [{"levers": list(lv), "inert": False} for nb, _, lv in nbs if space.check(nb) is None]
    per_lever, why = lever_reads(_tested(space, rule, design), list(structural), [lv for _, _, lv in nbs], rows)
    return {"steppable": list(per_lever), "unsteppable": {**{n: NO_STEP for n in structural}, **why}}


def holds(z: float, rule: PlateauRule) -> bool:
    """`z` is (d - margin) / se for 'worse', (|d| - margin) / se for 'two_sided' (`zscore`)."""
    return z <= rule.tolerance_se


def zscore(d: float, se: float, rule: PlateauRule) -> float:
    """The neighbour's distance past the margin, in standard errors of the paired difference."""
    x = (d if rule.side == "worse" else abs(d)) - rule.margin
    return x / se if se > 0 else (0.0 if x == 0 else math.copysign(math.inf, x))


def echoes(got: SS.Reading, design: Mapping[str, Any], protocol: SS.Protocol) -> bool:
    """A reading is of that design, on that protocol's measure, blocks and seeds."""
    return (got.id == SS.design_id(design) and got.measure == protocol.measure and got.blocks == protocol.blocks
            and got.seeds == protocol.seeds)


def _per_seed(r: SS.Reading) -> np.ndarray:
    if r.per_seed is None:
        raise PlateauRefused("the paired comparison needs each reading's per-seed values")
    v = np.asarray(r.per_seed, dtype=float)
    if abs(float(v.mean()) - float(r.value)) > 1e-9 * max(1.0, abs(float(r.value))):
        raise PlateauRefused("a reading's value is the mean of its per-seed values, for the paired comparison")
    return v


def paired(got: SS.Reading, base: SS.Reading) -> tuple[float, float]:
    """(d, se) of `got` against `base`, paired over their common seeds."""
    diff = _per_seed(got) - _per_seed(base)
    d = float(diff.mean())
    se = float(diff.std(ddof=1) / math.sqrt(len(diff))) if len(diff) > 1 else 0.0
    return d, se


def check(finalist: Any, space: SS.Space, rule: PlateauRule, evaluate: Callable[..., Any], *,
          ledger: SS.CellLedger, ledger_seed: int, seed: int | None = None,
          inert: Callable[[Mapping[str, Any], Mapping[str, Any]], bool] | None = None,
          beside_refused: tuple[type[BaseException], ...] = ()) -> PlateauVerdict:
    """The plateau check (the module docstring). `evaluate(design, protocol=...)` is the caller's runner, handed the
    ledger's re-read protocol; `ledger_seed` the plateau role's seed; `seed` the box stream's. The selection protocol
    and the re-read seeds are the ledger's (declared by the survey), never the caller's. `inert(neighbour, finalist)`
    (E-323 m2-4), read after both are evaluated: True marks a neighbour whose journey equals the finalist's on every
    replay -- recorded beside (`PlateauVerdict.inert`), never counted toward `min_neighbours`, `min_per_lever` or the
    share; a lever whose every neighbour is inert, or whose every step is refused, is unsteppable for this candidate
    (E-325 (3), `lever_reads`), and a candidate left with no steppable lever holding `min_per_lever` reads is refused
    as unreadable. **Q-246:** under `rule.categoricals == "beside"` the categorical neighbours (`beside_neighbours`)
    are read after the verdict is fixed and reported in `PlateauVerdict.beside` only; `beside_refused` names the
    caller's own refusals of a design (its book or its gate) that a beside neighbour may raise -- recorded beside, never
    a refusal of the candidate. Any other exception, from a tested or a beside neighbour, propagates as before."""
    if not isinstance(beside_refused, tuple) or not all(isinstance(x, type) and issubclass(x, BaseException)
                                                        for x in beside_refused):
        raise PlateauRefused("beside_refused is a tuple of exception classes")
    f = SS.admit_one(finalist, ledger=ledger, roles=SS.searched)
    reread = ledger.plateau            # Q-247 item 2: the plateau's own seeds when declared, else the re-read seeds
    why = space.check(f.design)
    if why is not None:
        raise PlateauRefused(f"the finalist is a design the space refuses ({why[0]}: {why[1]})")
    rule.validate(space, f.design)
    role = f"plateau:{f.id}"
    pen = ledger.begin(role, int(ledger_seed), rule=rule.sha256(), reread=tuple(reread.seeds))
    try:
        keep: dict[str, Any] = {}
        v = _check(f, space, rule, evaluate, ledger, reread, pen, seed, inert, keep)
        v.categoricals = rule.categoricals
        v.beside = _read_beside(f, keep["base"], space, rule, evaluate, ledger, reread, pen, inert, beside_refused)
        return v
    finally:
        pen.close()                            # n-2: no neighbour enters the role after the check returns


def _read_beside(f: SS.Reading, base: SS.Reading, space: SS.Space, rule: PlateauRule, evaluate: Callable[..., Any],
                 ledger: SS.CellLedger, reread: SS.Protocol, pen: SS.RolePen, inert: Any,
                 refusals: tuple[type[BaseException], ...]) -> list[dict[str, Any]]:
    """Q-246: the categorical neighbours (`beside_neighbours`), each recorded in the plateau role and read on the
    re-read protocol after the verdict is fixed, paired with the finalist's one re-read `base`; reported only (the
    module docstring)."""
    nbs = beside_neighbours(space, f.design, rule)
    role = pen.role
    rows: list[dict[str, Any]] = []
    for nb, moved, levers in nbs:
        r = space.check(nb)
        pen.record(space, nb, refusal=r)
        if r is not None:
            rows.append({"moved": moved, "levers": list(levers), "read": False, "refused": f"{r[0]}: {r[1]}"})
            continue
        try:
            raw = evaluate(nb, protocol=reread)
        except refusals as e:                  # the caller's refusal of a design: beside, never the candidate's
            rows.append({"moved": moved, "levers": list(levers), "read": False,
                         "refused": f"{getattr(e, 'cls', type(e).__name__)}: {getattr(e, 'reason', e)}"})
            continue
        got = SS.admit_one(raw, ledger=ledger, plateau=True, roles=lambda x: x == role)
        if not echoes(got, nb, reread):
            raise PlateauRefused(f"the beside neighbour ({moved}) was not read as asked: its design on the re-read "
                                 "protocol")
        d, se = paired(got, base)
        z = zscore(d, se, rule)
        rows.append({"id": got.id, "moved": moved, "levers": list(levers), "read": True, "value": float(got.value),
                     "delta": d, "se": se, "z": z, "holds_beside": holds(z, rule),
                     "inert": bool(inert(nb, dict(f.design))) if inert is not None else False})
    return rows


def _check(f: SS.Reading, space: SS.Space, rule: PlateauRule, evaluate: Callable[..., Any], ledger: SS.CellLedger,
           reread: SS.Protocol, pen: SS.RolePen, seed: int | None, inert: Any = None,
           keep: dict[str, Any] | None = None) -> PlateauVerdict:
    role = pen.role
    base = SS.admit_one(evaluate(dict(f.design), protocol=reread), ledger=ledger, plateau=True, roles=SS.searched)
    if not echoes(base, f.design, reread):
        raise PlateauRefused("the finalist's re-read was not read as asked: its design on the re-read protocol")
    if keep is not None:
        keep["base"] = base                    # Q-246: the beside neighbours are paired with this same re-read
    limits: dict[str, dict[str, float | None]] = {}
    for m in ledger.measures:                  # F-3: every declared limit, on the same fresh seeds
        lp = ledger.protocol_for(m, reread=True)
        got = SS.admit_one(evaluate(dict(f.design), protocol=lp), ledger=ledger, measure=m, reread=True,
                           roles=SS.searched)
        if not echoes(got, f.design, lp):
            raise PlateauRefused(f"the finalist's re-read of the limit {m!r} was not read as asked")
        limits[m] = {"value": float(got.value), "se": None if got.se is None else float(got.se)}
    nbs, outside, unsteppable = neighbours(space, f.design, rule, seed=seed)
    rows: list[dict[str, Any]] = []
    refused: list[dict[str, Any]] = []
    for nb, moved, levers in nbs:
        r = space.check(nb)
        pen.record(space, nb, refusal=r)
        if r is not None:
            refused.append({"moved": moved, "levers": list(levers), "class": r[0], "reason": r[1]})
            continue
        got = SS.admit_one(evaluate(nb, protocol=reread), ledger=ledger, plateau=True, roles=lambda x: x == role)
        if not echoes(got, nb, reread):
            raise PlateauRefused(f"the neighbour ({moved}) was not read as asked: its design on the re-read protocol")
        d, se = paired(got, base)
        z = zscore(d, se, rule)
        rows.append({"id": got.id, "moved": moved, "levers": list(levers), "value": float(got.value), "delta": d,
                     "se": se, "z": z, "holds": holds(z, rule),
                     "inert": bool(inert(nb, dict(f.design))) if inert is not None else False})
    read_all = list(rows)
    dead = [r for r in rows if r["inert"]]
    rows = [r for r in rows if not r["inert"]]                # E-323 m2-4: an inert neighbour counts for nothing
    # E-325 (3): a lever whose every step is refused or whose every neighbour is inert is unsteppable for this
    # candidate -- recorded beside, asking no reads
    per_lever, why = lever_reads(_tested(space, rule, f.design), list(unsteppable), [lv for _, _, lv in nbs],
                                 read_all)
    why_all = {**{name: NO_STEP for name in unsteppable}, **why}
    unsteppable = list(unsteppable) + [name for name in why if name not in unsteppable]
    n = len(rows)
    held = sum(r["holds"] for r in rows)
    share = held / n if n else 0.0
    m = len(reread.seeds)
    if n and rule.side == "worse":
        size_at = 1.0 - p_all_hold(rule.tolerance_se, n, m)
        bound = size_bound(rule.tolerance_se, n, m)
        label = (f"size_at {size_at:.4g}: exact for {n} neighbours on {m} re-read seeds at tolerance "
                 f"{rule.tolerance_se:.6g} under exchangeable Gaussian seed noise across designs; size_bound "
                 f"{bound:.4g} = {n} x P(t_{m - 1} > {rule.tolerance_se:.6g}), under any dependence (rm3-a: "
                 "common coin seeds across designs break exchangeability, and the true size lies at most at the "
                 "bound)")
    else:
        size_at = bound = float("nan")
        label = "no size figure: the exact law and its bound are the side 'worse''s, with at least one neighbour read"
    out = dict(finalist=f.id, selection_value=float(f.value), reread_value=float(base.value), form=FORM,
               rule=rule.sha256(), reread_seeds=tuple(reread.seeds), protocol=SS.thaw(ledger.declared),
               protocol_sha256=ledger.protocol_sha256, reread_limits=limits, size_at=size_at, size_bound=bound,
               size_label=label,
               evaluated=n, held=held, share=share,
               neighbours=rows, refused=refused, outside=outside, per_lever=per_lever, unsteppable=unsteppable,
               inert=dead, unsteppable_why=why_all)
    if not any(v >= int(rule.min_per_lever) for v in per_lever.values()):
        reason = (f"refused: {UNREADABLE} -- no steppable lever holds {rule.min_per_lever} read neighbour(s) "
                  f"({n} read in all); unsteppable for this candidate: {sorted(why)}; {len(outside)} outside the "
                  f"bounds, {len(refused)} refused by the space, {len(dead)} inert")
        return PlateauVerdict(False, reason, **out)
    thin = {k: v for k, v in per_lever.items() if v < int(rule.min_per_lever)}
    if n < int(rule.min_neighbours) or thin:
        reason = (f"refused: {n} neighbour(s) read (the rule's minimum {rule.min_neighbours}); levers with fewer than "
                  f"{rule.min_per_lever} read: {sorted(thin)}; {len(outside)} outside the bounds, {len(refused)} "
                  "refused by the space")
        return PlateauVerdict(False, reason, **out)
    worst = max(rows, key=lambda r: r["z"])
    if share + 1e-12 < rule.min_share:
        reason = (f"refused: a spike, not a plateau -- {held} of {n} neighbours hold within {rule.tolerance_se} "
                  f"standard errors of the finalist's re-read ({rule.side}; share {share:.3f} below "
                  f"{rule.min_share}); the worst, {worst['moved']}, at z {worst['z']:+.3g}")
        return PlateauVerdict(False, reason, **out)
    reason = (f"accepted: {held} of {n} neighbours hold within {rule.tolerance_se} standard errors of the finalist's "
              f"re-read ({rule.side}); the worst, {worst['moved']}, at z {worst['z']:+.3g}")
    return PlateauVerdict(True, reason, **out)


__all__ = ["TASK", "SIDES", "NEIGHBOURHOODS", "CELLS", "FORM", "RHO", "PlateauRefused", "p_all_hold",
           "critical_value", "critical_z", "size_bound",
           "PlateauRule", "PlateauVerdict", "neighbours", "beside_neighbours", "lever_reads", "steppable", "holds", "zscore",
           "echoes", "paired", "check", "NO_STEP", "ALL_REFUSED", "ALL_INERT", "UNREADABLE", "TESTED", "BESIDE",
           "CATEGORICAL_MODES"]
