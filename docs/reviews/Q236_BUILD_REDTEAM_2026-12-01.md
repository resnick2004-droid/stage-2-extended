# Red team: Q-236, the tiered pre-commit (wt/wt-hook, staged on 95e08e0), 2026-12-01

Read: the staged diff `git diff --cached 95e08e0` (17 files), the hooks as staged (`scripts/pre-commit`,
`pre-merge-commit`, `commit-msg`, `post-commit`), `scripts/check_verdicts.py`, `scripts/run_lock.py`, the merge
checklist (`.claude/skills/merge-checklist/SKILL.md`), E-326 (4), E-280 (1) and `docs/reviews/BUILD_Q209_2026-11-22.md`
(F1, F2, F5) on master. The worker's commit was still waiting in its hook (the fast-tier lock queue) during this read;
the worktree and its index were not touched. Mutants were run against a `git checkout-index` copy of the index in the
scratchpad, never against the worktree. The real hook was not run. No bars, no run lock, no heavy run.

**The configuration judged** is the lead's: T2 on every master commit and at every merge on master, T1 on wt/*
commits, T0 off, PER_WORKER_GB 1.0, reserve 1.0 / 1.5 by run.lock. The safeguard in question is that no code defect
reaches master without the full fast tier having run on it.

## Verdict: **BLOCK**

T1 is new: worker commits now record **scoped** verdicts. The build makes the master merge the only full test of
worker code. Two older mechanisms still treat any verdict line as a full one, and one master route runs no hook at all:

- **B1.** A merge whose hook is killed is let through by commit-msg, because the merge's tree already carries the
  worker's T1 verdict.
- **B2.** A plain `git merge` fast-forwards master onto a T1-only tree, and no hook runs.
- **B3** is older than this build, but the build now depends on it: the full tier tests the work tree while the
  verdict names the index tree.

None of the three depends on T0. Switching T0 off (section 4) does not close them.

---

## Blocking

### B1. The killed-hook gate and every verdict reader accept a scoped verdict as a full one

**Where:**
- `scripts/commit-msg:34`: `grep -q "^$tree$tab"`, so any line for the tree passes.
- `scripts/post-commit:26-28` (`has_verdict`).
- `scripts/check_verdicts.py:42-51` (`verdict_trees`).
- What feeds them: `scripts/pre-commit:375-376` now writes `tier=T1 base=...` (and `tier=T0`) lines into the same
  `fasttier-verdicts.log` under the tree's hash.
- Only the new selector tells the two apart (`fasttier_select.full_verdicts`, `:582-595`). None of these three files
  is in the diff.

**Evidence:**
1. **commit-msg, in a synthetic repository.** With `fasttier-pending` naming the index tree:
   - no verdict line: commit-msg exits 1 ("REFUSED -- ... killed before the fast tier returned");
   - only a line `<tree>\t...\ttier=T1 base=abc 12 passed`: it exits 0.
2. **A --no-ff merge commits the worker's own tree.** With master an ancestor of `wt/x`, `git merge --no-ff wt/x`
   gives a merge commit whose tree is byte-identical to wt/x's tip tree (shown in the same repository). The checklist
   makes this the normal case: "A worker merges master once, just before its single commit" (SKILL.md section 6).
   Under T1, that single commit records a `tier=T1` line for exactly the tree the merge will carry.

**Failure it allows:**
1. A worker's T1 commit passes with a defect the import graph cannot see. This is the build's own planted miss: a
   module loaded by a computed name (`tests/test_fasttier_select.py:338`).
2. The lead runs `git merge --no-ff wt/x` on master. `pre-merge-commit` execs `pre-commit`, which writes `pending`
   and starts T2.
3. The hook is killed before T2 returns. A SIGKILL, or the `timeout ... git commit` case of 3451a10 that Q-161 was
   built for: Git for Windows reads the dead hook as exit 0.
4. git runs commit-msg, which finds `pending` equal to the tree and the worker's T1 line for that tree, and exits 0.
5. The merge commit is written and post-commit pushes it. The defect is on master with no T2.

The same holds for a squash merge committed on master, for `git checkout wt/x -- .` then commit, and for a conflict
resolved to the worker's tree. In each case the committed tree equals a T1-verdict tree.

`check_verdicts.py master..` and post-commit also count the T1 line. So the after-the-fact check (the checklist's
"every commit ... has a fast-tier verdict") cannot tell a T1-only tree on master from a tested one.

**Remedy:**
- commit-msg on master accepts only a full verdict for the tree: field 4 not beginning `tier=`, the selector's own
  rule. Stronger: bind the verdict to the attempt. `pending` holds a nonce, the verdict line carries it, and commit-msg
  requires that nonce.
- `check_verdicts.py` and `post-commit` report a scoped-only tree as "scoped verdict" when it is on master's
  first-parent line.
- Tests:
  - on master, `pending` plus only a `tier=T1` line for the tree is refused;
  - an end-to-end merge whose pre-commit is made to exit by the kill path, with the T1 line present, writes no
    commit.

### B2. Master advances to a T1-only tree with no hook: fast-forward and the other ref moves

**Where:**
- `scripts/install_hooks.py:37` installs `pre-merge-commit`, but nothing sets `merge.ff`. In the main repository,
  `git config --show-origin --get-regexp "merge\."` returns nothing, and no `branch.master.mergeoptions` is set.
- E-280 (1) listed `merge.ff=false` among what was kept from Q-208. It is not installed.
- `--no-ff` appears only in SKILL.md:123, which is procedure, not a gate.
- `scripts/pre-merge-commit:8-11` and `fasttier_select.py:43-45` say the full tier at the merge on master "catches"
  T1's misses. That holds only for a merge that writes a merge commit.

**Evidence (synthetic repository; `pre-merge-commit` and `pre-commit` both set to refuse everything):**
- Plain `git merge wt/x` on master, with master an ancestor of wt/x (the checklist's normal case, B1): "Fast-forward",
  exit 0, no hook ran, master's tree equals wt/x's tip tree.
- The same command under `-c merge.ff=false` ran `pre-merge-commit`, which refused it.
- A `reference-transaction` hook on this machine's git (2.56) aborted, in its `prepared` phase, the update of
  `refs/heads/master` by the fast-forward `git merge`, `git reset --hard wt/x` and `git update-ref`.

**Failure it allows:** the planted T1 miss of B1 reaches master by `git merge wt/x` without `--no-ff`. Other routes:
- `git pull . wt/x` and `git reset --hard wt/x`;
- `git branch -f master wt/x` and `git update-ref`;
- `git push . wt/x:master`.

Before Q-236 such a tip carried a T2 verdict, since every worker commit ran the full tier. After it, the tip carries
T1 only, and B1 hides the difference from `check_verdicts`. A cherry-pick, rebase or `git am` onto master also runs no
pre-commit. That gap is older (a new tree, untested before as now), but it is the same hole and has the same fix.

**Remedy:**
- (a) `install_hooks.py` sets `merge.ff false` in the common config, and a test asserts it. This closes the common
  accident.
- (b) Install a `reference-transaction` hook. It refuses, in the `prepared` phase, any update of `refs/heads/master`
  whose new commit's tree has no **full** verdict line, and it refuses a deletion. Ordering:
  - for a commit or merge, pre-commit writes the verdict before git updates the ref, so a normal commit or merge
    passes;
  - a fast-forward, reset, update-ref, cherry-pick, rebase or am fails;
  - a killed hook writes no verdict, so it fails too. This is the deeper fix for B1.

  An explicit, logged override variable can cover the rare legitimate case.
- (c) Correct the two "catches it" claims to name the routes that do catch it.

### B3. The full tier tests the work tree; the verdict keys the index tree (pre-existing; now load-bearing)

**Where:**
- `scripts/pre-commit:345-360` runs pytest on the work tree. The verdict at `:382` is keyed by `$TREE`, the index
  tree.
- No check compares the two. Grep for `diff-files`, `stash` and `unstaged` in `pre-commit`: none.
- E-306's `check_index` (`:147-158`) only checks that the index did not change.
- Q-209's F5 named this gap. E-280 (1) listed "a commit tested on its index, not a differing working tree" as kept.
  It is not implemented.
- The new selector computes exactly the needed set (`fasttier_select.work_tree_extra`, `:603-607`), but only uses it
  to choose a scope, and never on master's T2.

**Failure it allows (on master):**
- `git commit extended/a.py` with a pathspec stages into a temporary index. If `a.py` needs a change to `extended/b.py`
  that is still unstaged, T2 passes on a+b, master records a without b, and a **full** verdict is written for the broken
  tree.
- Untracked files in the lead's tree (a helper, a fixture, a config file) mask a defect the same way, including at a
  merge.
- That false full verdict then serves as a T1 base (`pick_base`, `:622-633`).

Before Q-236 a worker's code was full-tested twice: at the worker's commit and again at master. Now it is full-tested
once, at master. The gap is older than this build, but the build is the reason it now matters.

**Remedy:** on master (at least), when the tier is T2, refuse before the fast tier if `work_tree_extra` (the commit's
index against the work tree, plus untracked, not-ignored files) names any path that is not a record. Records-only
extras can be allowed. A test: a pathspec commit on master with a needed change left unstaged is refused.

---

## Minor (notes; no round)

**m1. The T0 switch does not exist; the exact lines, and what goes dead.**

The build has no switch. As staged, a records-only master commit is T0 whenever its base has a records set. The traced
T2 writes that set after every full pass (`pre-commit:351-354`, `:377-379`; `fasttier_select.py:521-525`).

Recommended single line: in `scripts/pre-commit`, right after the `case ... esac` at `:335-339`:

```sh
if [ "$BRANCH" = master ]; then TIER=T2; TIER_WHY="master: the full fast tier (T0 off, E-326 adoption)"; fi
```

This sits in the **installed** hook, so the merged tree's own selector can no longer narrow master (m5). `BRANCH` is
set at `:228`, and a detached HEAD is "(detached)", which is already T2. The selector-only alternative is a first
statement under `fasttier_select.py:515`, `return Decision("T2", "master: ...")`. It leaves master's choice to the
tree's selector.

To make master's T2 exactly "as today", also delete:
- the trace export at `pre-commit:351-354`;
- the `collect` call at `:377-379`.

What then goes dead:
- **Paths that can no longer narrow master:**
  - `fasttier_select.py:516-525`, master's T0 branch;
  - `:613-621`, master's `pick_base`, which still runs but only feeds the printed base;
  - `:649-650`, `load_set`'s same-root rule.
- **Paths that go dead once no new records sets are written:**
  - the worker's T0 (`:537-540`) and T1's records-set addition (`:555-556`). `load_set` returns None, so a worker's
    records commit goes by the graph (T1), and master's T2 still follows;
  - `collect`, `read_trace`, `records_set`, `SETS_DIR` and `extended/records_trace.py` with its `sitecustomize.py`;
  - conftest's conditional plugin, which is inert while the variable is unset;
  - `scripts/records_scope.py`, which is already "not used by the hook";
  - their tests, which still run in every fast tier.
- **Leftovers:** records-set files already in `<common>/records-sets/` are only read on a worker's T0, so they are
  harmless. Removing them is tidier.

No dead path can narrow master once the hook line forces T2. If the trace is kept instead, master's only full check
runs traced. Its effects are listed in m2.

**m2. The trace changes the T2 process, not the outcomes seen so far.**

With `S2X_RECORDS_TRACE` set, the trace changes the test process:
- it adds an audit hook and wraps `os.stat`, `os.lstat` and `os.path.exists`, `isfile`, `isdir`, `lexists`,
  `islink`;
- it sets `S2X_RECORDS_TRACE`, `S2X_RECORDS_OWNER` and a `PYTHONPATH` entry (the site folder) in `os.environ` for
  every child;
- the module docstring says so (`records_trace.py:22-23`).

The worker's traced full tier on 701c96c (scratchpad `run1/pytest.log`) passed every test but one,
`test_marker_alone_is_not_a_clean_run`. Its scratch folder name says it ran in a checkout under the runs folder; I did
not confirm that. Q-193's and Q-211's memory records were untraced, so PER_WORKER_GB does not cover the traced run.
With T0 off, nothing uses the trace (m1).

**m3. Memory (E-326 (4)), and the lock check.**
- **A stale or unreadable run.lock counts as held.** `run_lock.read()` returns a dict for an unreadable file, any
  exception in `run_lock_held` gives True (`fasttier_xdist.py:139-146`; mutant R1 killed), and only a missing file is
  "free".
- **What is unseen:** a heavy job not under run.lock, and a heavy run that takes run.lock after the tier chose n.
  `run_lock`'s take checks only available memory against the job's need, not the slots' growth. That heavy run now has
  0.5 GB less cushion than before.
- **PER_WORKER_GB 1.0** is 4 % above the largest recorded worker peak, measured untraced.
- **Why this is a note:** none of this is in a material class. An out-of-memory test fails and is rerun serially, or a
  heavy job dies loudly; neither gives a false pass. Keeping 1.5 GB as the reserve whenever a fast-tier slot could
  overlap a heavy job's start would remove the gap.

**m4. Mutants.**

The worker's mutants:
- M1 to M12, M14 and M15 are killed.
- M13 survives its named `-k "planted_miss or records_alone"`. It is the same edit as M15, which the concluded-merge
  test kills, so the file kills it; correct M13's `-k`.

Mine:

| Mutant | Edit | Result |
|---|---|---|
| R1 | an unreadable lock counted as free | killed |
| R2 | the reserves swapped | killed |
| R4 | master T0 without a set | killed |
| R5 | trace plugin always loaded | killed |
| R6 | scoped verdict without its mark | killed |
| R7 | scoped pytest outside the lock | killed |
| R9 | `decide`'s merge override removed | killed |
| R10 | worker fallback globs emptied | killed |
| R3 | `pre-commit:330-333`'s non-zero-exit fallback removed | survives |
| R8 | `fasttier_xdist --select` ignored | survives |

- R3 is near-equivalent. `main()` catches every exception and exits 0, and a crash prints no tier, so the hook takes
  `*)` and runs T2. It is untested; add a stub selector that prints `T1` and exits 1.
- R8 runs more tests, not fewer.
- No mutant targets B1 to B3; each needs the test named in its remedy.

**m5. The merged tree's selector decides master's tier.**

`pre-commit:320-334` runs the tree's own `scripts/fasttier_select.py`. At a merge, that is the merged result, so a
branch's selector edit is judged by itself at its own merge. This is mitigated: such an edit is a worker fallback to T2
(`FALLBACK_GLOBS`), whose end-to-end tests kill M13 to M15. m1's hook line removes the dependence entirely.

**m6. Wording.**
- `check_verdicts.py:8` ("A tree with such a line passed the fast tier") and `commit-msg:12-14` need the scoped/full
  distinction (B1).
- `pre-merge-commit:8-11` needs the fast-forward caveat (B2).
- The `test_fasttier_lock.py:340-344` assertion line is over-long and has a stray run of spaces.

---

## What I tried that found nothing

**Merge routes:**
- **`git merge --no-commit`, then `git commit` on master:** MERGE_HEAD is present, so the selector returns T2
  (`hook_decision`, `:746-747`). Killed by M13/M15's test.
- **A conflicted merge concluded by commit:** T2 (`tests/test_fasttier_select.py:657`).
- **`git merge --squash`, then commit:** no MERGE_HEAD, but master is T2 with T0 off. As built, it is T2 too, because
  the change from the last full base holds code.
- **`git pull` that merges:** `pre-merge-commit` runs. A fast-forward pull is B2.
- **`pre-merge-commit`'s branch test and its `exec`:** a non-master merge exits 0, as documented. On master the exec'd
  pre-commit holds its traps and index guard. `S2X_MERGE_COMMIT` can only force T2 (`:739-740`; M14 killed).

**Commits on master:**
- **Amend on master:** T2 with T0 off. As built, the base is the first full verdict on HEAD's first-parent line from
  this work tree, so an amended pick that holds code is T2 (Q-209 F1 closed; M3 killed).
- **A commit in a worktree on master:** only one worktree can hold master. The selector classes by branch wherever it
  runs; a detached HEAD is T2.

**Path classing:**
- **A record renamed to code:** `--no-renames`, so both paths count and code is T2.
- **`.md` under `scripts/`:** not a record (`is_record` takes only the four files and Markdown under `docs/` and
  `prereg/`), so T2 on master.
- **Selector failure modes:** an exception, an empty selection, an unknown first line, or a missing selector all give
  T2 (`pre-commit:335-339`, `fasttier_select.py:784-787`).
- **A stale verdict for a different tree:** verdicts are keyed by the tree's hash, which is content-addressed. The only
  reuse holes found are B1 (a scoped line for the same tree) and B3 (tested tree differs from keyed tree).

**Q4, the trace with `S2X_RECORDS_TRACE` unset:**
- conftest adds `import os` and a conditional `pytest_plugins`;
- the site folder reaches `PYTHONPATH` only through the trace itself;
- `test_records_trace.py` starts every trace in a child, and no test starts one in-process;
- no outcome change is possible that I could find. R5, the plugin forced on, is killed.

**The new tests, run one file at a time on the worktree:**

| File | Result |
|---|---|
| `test_fasttier_select.py` | 48 passed |
| `test_records_trace.py` | 7 passed |
| `test_records_scope.py` | 2 passed |
| `test_fasttier_xdist.py` | 109 passed |
| `test_fasttier_lock.py` | 63 passed |
| `test_git_hook_verdicts.py` | 29 passed |

The same six files pass on the index copy.

**Installation:** `install_hooks.py` chmods `+x` (`:102-112`), so `pre-merge-commit`'s 100644 mode is no problem on
the Mac. `.gitattributes` pins it to LF.

## What I could not check

- A real SIGKILL of the hook during a master merge on Windows. B1 rests on Q-161's own record (3451a10) and the
  commit-msg demonstration, not on a killed merge.
- The real hook end to end on this repository. It needs the fast-tier lock, and a T2 run is heavy.
- Whether the one failure in the worker's traced run is the run's location or the trace.
- Peak memory of a traced T2.
- Commits made on the Mac and then pulled onto master here (a fast-forward of a tree with no verdict here; B2's
  reference-transaction hook would cover it).
