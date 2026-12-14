"""Q-297b item 14 (E-411 (4), E-411 (5); the combined survey's draft, sections 1 and 6): **the matched baselines and
the named control** -- P-14e and P-16e, P-14 and P-16 with the daily loss limit's election and nothing else changed,
in the firm path's baseline mode; the job-diff test; the control cell's reproduction check against P-14's job.

    from extended import combined_baselines as CB
    p14e = CB.elect(world.baselines["p14"])     # the registered job with the election (`dll_election`), named p14e
    CB.unelect(p14e)                            # the election removed: the registered job again, key for key
    CB.six_jobs(world)                          # the registered four and the two matched, in section 1's order
    CB.survey_jobs(world, rule=rule, m3=m3)     # the six as the survey reads them: the cap, the calendar and M3 set
    CB.job_diff(a_args, b_args)                 # every dotted argument key where two jobs differ
    CB.baseline_diff_problems("p14e", reg, job) # a survey baseline's job against its registered one (empty: it holds)
    CB.control_check(control_args, p14_args)    # the named control's reproduction check (section 6)

**The election on a baseline** (`elect`): exactly `survey_runner.job_args`' four changes for A14 `elected` -- the
verified terms (`dll_election.election_terms` on the job's own rules), both payout caps doubled
(`dll_election.elected_rules`), the evaluation and funded classes elected at the limit (`dll_election.elected_class`
over the job's own classes, the engine's defaults where the job names none), and the job's `dll_election` key -- so
`survey_replay.simulate` wraps every account's draw in `dll_election.ElectedDraw` (its `check_election` refuses a job
carrying only part of it). Only P-14 and P-16 are elected, under the names `p14e` and `p16e`; a job already elected or
carrying A17's state rule refuses. **The baseline mode admits the election for exactly these two**
(`survey_reading.baseline_arm`): a registered name with the election refuses, a matched name without it refuses; each
matched arm reads its registered baseline's latency and causal threshold. **`unelect`** removes the election (the caps
halved back, the classes their bases, the key dropped), and a test holds it equal to the registered job key for key
and its arm equal to the registered arm byte for byte.

**The job diff** (`job_diff`): both jobs' arguments flattened to dotted keys -- a mapping by key, a dataclass by field,
the risk policy by its `as_dict`, the calendar's key and M3's spec each whole (`LEAVES`) -- every key where the two
differ or one lacks it. **Section 1's named keys** (`NAMED`, Q-297b part 2b: one list with the news rule's build,
`combined_news.NAMED_KEYS`, a test holding the two equal): the shared cap of five live accounts (`path.
max_total_accounts`, the one path key `combined_news.with_keys` sets), the news calendar (`news_rule`) and M3 (`m3`),
and, for P-14e and P-16e, the election (`ELECTION_KEYS`). **The survey's jobs** (`survey_jobs`): the six with the
three named keys set by `combined_news.survey_baseline_job` (its own job-diff test against the job it starts from),
each then held to `baseline_diff_problems` against its registered job. `baseline_diff_problems` admits exactly those:
any other difference, or a matched job without every election key, is a problem. **The control** (`control_check`):
the control cell's job against P-14's registered job -- reproducing exactly when every difference is a named key but
the election (then it is never promoted, section 6); else an ordinary cell, its differing keys printed.
Nothing here reads a bar, an outcome or a result file.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Mapping

TASK = "Q-297b"
#: the matched baselines and the registered baseline each is elected from (section 1)
MATCHED = {"p14e": "p14", "p16e": "p16"}
ELECTED_FROM = {v: k for k, v in MATCHED.items()}
REGISTERED = ("naive_coin", "p14", "p15", "p16")
SIX = REGISTERED + tuple(MATCHED)
#: the election's argument keys (`survey_runner.job_args` for A14 `elected`)
ELECTION_KEYS = ("dll_election", "path.rules.std_cap", "path.rules.cons_cap", "path.combine_account_cls",
                 "path.funded_account_cls")
#: section 1's three named keys, each by the argument key it changes -- one list with the news rule's build's
#: (`combined_news.NAMED_KEYS`: the shared cap `path.max_total_accounts`, the calendar `news_rule`, M3 `m3`; Q-297b part
#: 2b reconciled the cap to that one path key, the seats and evaluations at once staying each baseline's registered)
NAMED = {"cap": ("path.max_total_accounts",), "calendar": ("news_rule",), "M3": ("m3",)}


class BaselineRefused(ValueError):
    """A baseline job this module cannot elect, or a diff it cannot stand behind."""


def _engine_classes() -> tuple[type, type]:
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import CombineAccount, FundedAccount

    return CombineAccount, FundedAccount


def elect(job: Any) -> Any:
    """P-14 or P-16's registered job with the election (the module docstring), named `p14e` or `p16e`."""
    from extended import dll_election as DE
    from extended import survey_reading as RD

    if not isinstance(job, RD.BaselineJob):
        raise BaselineRefused(f"REFUSED (Q-297b item 14): a matched baseline is elected from a BaselineJob, got "
                              f"{type(job).__name__}")
    if job.name not in ELECTED_FROM:
        raise BaselineRefused(f"REFUSED (Q-297b item 14): only {sorted(ELECTED_FROM)} take the election, got "
                              f"{job.name!r}")
    args = job.args
    if args.get("dll_election") is not None or args.get("state_sizing") is not None:
        raise BaselineRefused(f"REFUSED (Q-297b item 14): {job.name}'s job carries the election or a state rule "
                              "already")
    cc, fc = _engine_classes()
    path = dict(args["path"])
    if DE.is_elected(path.get("combine_account_cls")) or DE.is_elected(path.get("funded_account_cls")):
        raise BaselineRefused(f"REFUSED (Q-297b item 14): {job.name}'s accounts are elected already")
    e = DE.election_terms(path["rules"])
    path["rules"] = DE.elected_rules(path["rules"], e)
    path["combine_account_cls"] = DE.elected_class(path.get("combine_account_cls") or cc, e.dll)
    path["funded_account_cls"] = DE.elected_class(path.get("funded_account_cls") or fc, e.dll)
    new = {**dict(args), "path": path, "dll_election": e}
    return RD.BaselineJob(ELECTED_FROM[job.name], tuple(job.dates), job.blocks, new, job.facts)


def unelect(job: Any, registered: Any | None = None) -> Any:
    """The election removed from a matched job: the caps halved back, each class its base (dropped where the base is
    the engine's default and the registered job names none), the key dropped, the registered name. `registered`
    (optional) says which class keys the registered job named."""
    from extended import dll_election as DE
    from extended import survey_reading as RD

    if job.name not in MATCHED:
        raise BaselineRefused(f"REFUSED (Q-297b item 14): unelect reads a matched baseline, got {job.name!r}")
    args = dict(job.args)
    e = args.pop("dll_election", None)
    if e is None:
        raise BaselineRefused(f"REFUSED (Q-297b item 14): {job.name} carries no election")
    path = dict(args["path"])
    r = path["rules"]
    path["rules"] = dataclasses.replace(r, std_cap=float(r.std_cap) / DE.DOUBLES, cons_cap=float(r.cons_cap) / DE.DOUBLES)
    reg_path = {} if registered is None else dict(registered.args["path"])
    cc, fc = _engine_classes()
    for key, default in (("combine_account_cls", cc), ("funded_account_cls", fc)):
        cls = path.get(key)
        if not DE.is_elected(cls):
            raise BaselineRefused(f"REFUSED (Q-297b item 14): {job.name}'s {key} is not elected")
        base = cls.__mro__[1]
        if base is default and key not in reg_path:
            path.pop(key)
        else:
            path[key] = base
    args["path"] = path
    return RD.BaselineJob(MATCHED[job.name], tuple(job.dates), job.blocks, args, job.facts)


def six_jobs(world: Any) -> dict[str, Any]:
    """The six baselines' jobs of section 1, in its order: the registered four from the world, P-14e and P-16e elected
    from its P-14 and P-16."""
    jobs = {b: world.baselines[b] for b in REGISTERED}
    for m, reg in MATCHED.items():
        jobs[m] = elect(world.baselines[reg])
    return jobs


# ------------------------------------------------------------------------------------------------ the job diff


#: argument keys read whole (a leaf), never field by field: the election, the calendar's key and M3's spec
LEAVES = ("dll_election", "news_rule", "m3")


def named_keys() -> tuple[tuple[str, ...], ...]:
    """`NAMED` as `combined_news.NAMED_KEYS`' paths (a test holds the two lists equal)."""
    return tuple(tuple(k.split(".")) for v in NAMED.values() for k in v)


def survey_jobs(world: Any, *, rule: Any, m3: Any, cap: int | None = None, bundles: Mapping[str, Any] | None = None,
                stress: bool = False) -> dict[str, Any]:
    """The six baselines' jobs as the survey reads them (section 1), each with the shared cap of five live accounts,
    the news rule's calendar key and M3, each held to the job-diff test against its registered job
    (`baseline_diff_problems`); refused on any problem. `rule` the deciding news rule (mode `hold`; the flatten stress's
    only with `stress` and its bundles), `m3` its `M3Spec`.

    **The calendar-aware baselines** (Q-297b part 3b, `bundles`): the registered four's bundles built under `rule`
    (`scripts/h4_rebaseline.py` `build_rule_bundle(name, news_rule=rule)`: the registered tables less the rule's
    removals, the blocks and facts rebuilt on what is left; the naive coin's offers under the rule's day context) --
    each job `combined_news.rule_baseline_job(bundle, rule=, m3=)` (refused on a bundle built under another rule), and
    P-14e and P-16e elected from those (`elect`). Without `bundles`: the registered jobs with the three keys
    (`combined_news.survey_baseline_job`, `six_jobs`) -- a test's stand-in runner's path, never the combined runner's
    (`combined_engine.CombinedRunner.rule_bundles`)."""
    from extended import combined_news as CN

    mode = getattr(rule, "mode", None)
    if mode != CN.HOLD and not (stress and mode == CN.FLATTEN and bundles is not None):
        raise BaselineRefused("REFUSED (Q-297b part 2b): the survey's baselines read the deciding news rule (mode "
                              "'hold'; the flatten stress only on its own bundles), got "
                              f"{getattr(rule, 'mode', rule)!r}")
    c = CN.SHARED_CAP if cap is None else int(cap)
    out: dict[str, Any] = {}
    try:
        if bundles is None:
            jobs = {name: CN.survey_baseline_job(job, rule=rule, m3=m3, cap=c) for name, job in six_jobs(world).items()}
        else:
            if tuple(sorted(bundles)) != tuple(sorted(REGISTERED)):
                raise BaselineRefused(f"REFUSED (Q-297b part 3b): the rule's bundles are {sorted(bundles)}, not the "
                                      f"registered four {sorted(REGISTERED)}")
            off = [b for b in REGISTERED if tuple(str(d) for d in bundles[b].dates) != tuple(str(d) for d in world.dates)]
            if off:                                      # the red team's m-2: a start's index is the world's day
                raise BaselineRefused(f"REFUSED (m-2): the bundles {off}' session dates are not the world's")
            reg = {b: CN.rule_baseline_job(bundles[b], rule=rule, m3=m3, cap=c) for b in REGISTERED}
            jobs = {**reg, **{m: elect(reg[r]) for m, r in MATCHED.items()}}
    except CN.NewsRuleRefused as e:
        raise BaselineRefused(f"REFUSED (Q-297b part 2b): {e}") from e
    for name in SIX:
        sj = jobs[name]
        bad = baseline_diff_problems(name, world.baselines[MATCHED.get(name, name)], sj)
        if bad:
            raise BaselineRefused(f"REFUSED (section 1's job-diff test): {bad}")
        out[name] = sj
    return out


def _flat(x: Any, prefix: str, out: dict[str, Any]) -> None:
    if prefix in LEAVES:
        out[prefix] = x
    elif isinstance(x, Mapping):
        for k in x:
            _flat(x[k], f"{prefix}.{k}" if prefix else str(k), out)
        if not x and prefix:
            out[prefix] = {}
    elif hasattr(x, "as_dict") and callable(x.as_dict) and prefix.endswith("risk_policy"):
        out[prefix] = x.as_dict()
    elif dataclasses.is_dataclass(x) and not isinstance(x, type):
        for f in dataclasses.fields(x):
            _flat(getattr(x, f.name), f"{prefix}.{f.name}", out)
    else:
        out[prefix] = x


def flat(args: Mapping[str, Any]) -> dict[str, Any]:
    """A job's arguments as dotted keys (the module docstring)."""
    out: dict[str, Any] = {}
    _flat(args, "", out)
    return out


def _same(a: Any, b: Any) -> bool:
    try:
        eq = a == b
        return bool(eq) if not hasattr(eq, "all") else bool(eq.all())
    except Exception:                                    # an incomparable pair is a difference
        return a is b


def job_diff(a: Mapping[str, Any], b: Mapping[str, Any]) -> list[str]:
    """Every dotted key where two jobs' arguments differ, or one lacks it, sorted."""
    fa, fb = flat(a), flat(b)
    return sorted(k for k in set(fa) | set(fb) if k not in fa or k not in fb or not _same(fa[k], fb[k]))


def named_of(keys: Any, *, election: bool) -> tuple[dict[str, list[str]], list[str]]:
    """({named key: its differing argument keys}, the differences no admitted named key covers)."""
    allowed = {n: set(v) for n, v in NAMED.items()}
    if election:
        allowed["election"] = set(ELECTION_KEYS)
    named: dict[str, list[str]] = {}
    other: list[str] = []
    for k in keys:
        hit = [n for n, ks in allowed.items() if k in ks]
        if hit:
            named.setdefault(hit[0], []).append(k)
        else:
            other.append(k)
    return named, other


def baseline_diff_problems(name: str, registered: Any, survey_job: Any) -> list[str]:
    """Section 1's job-diff test: the survey's baseline arm's job against its registered job -- the differences
    admitted are the three named keys, and for P-14e and P-16e the election, every one of whose keys must differ."""
    if name not in SIX:
        return [f"{name!r} is not one of section 1's baselines"]
    want = MATCHED.get(name, name)
    if registered.name != want:
        return [f"{name}'s registered job is {registered.name!r}, not {want!r}"]
    diff = job_diff(registered.args, survey_job.args)
    named, other = named_of(diff, election=name in MATCHED)
    bad = [f"{name}: {k} differs from the registered job (no named key)" for k in other]
    if name in MATCHED:
        missing = [k for k in ELECTION_KEYS if k not in named.get("election", [])]
        bad += [f"{name}: the election's {k} is not set" for k in missing]
    return bad


def control_check(control_args: Mapping[str, Any], p14_args: Mapping[str, Any]) -> dict[str, Any]:
    """Section 6's named control: its job against P-14's registered job, key for key (the module docstring)."""
    diff = job_diff(p14_args, control_args)
    named, other = named_of(diff, election=False)
    return {"reproduces": not other, "named": named, "other": other,
            "named_keys": sorted(named)}


__all__ = ["TASK", "MATCHED", "ELECTED_FROM", "REGISTERED", "SIX", "ELECTION_KEYS", "NAMED", "LEAVES", "BaselineRefused", "elect",
           "unelect", "six_jobs", "named_keys", "survey_jobs", "flat", "job_diff", "named_of", "baseline_diff_problems",
           "control_check"]
