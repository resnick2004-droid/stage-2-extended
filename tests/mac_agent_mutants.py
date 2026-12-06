"""Mutation probes of the Mac run agent (Q-229 part 2; its guard recheck and the guard's declared schema, Q-243) against
`tests/test_mac_agent.py` (and `tests/test_price_level_schema.py` for the P mutants; `tests/test_mac_watch.py` for the
W mutants; `tests/test_mac_supply.py` for Q-265's supply rebuilt at its pin and its check runs; `tests/test_mac_packages.py`
for Q-269's K mutants and W12, W13: the agent's own pinned packages). Not collected by pytest; run
by hand when the agent, its schema, its collect step or their tests change:

    python tests/mac_agent_mutants.py            # prints KILLED / SURVIVED per mutant and the count
    python tests/mac_agent_mutants.py A17 C15    # only the mutants with these ids

Each mutant replaces exact texts (each found exactly once) in one file, runs the tests its refusal is guarded by (a
`-k` selection of `tests/test_mac_agent.py`, `-x`), and restores the file in a `finally` -- the file's sha256 is checked
after every mutant and at the end. A mutant is KILLED when the selected tests fail.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MA_ = "extended/mac_assignments.py"
AG_ = "scripts/mac_agent.py"
CO_ = "scripts/mac_collect.py"
WA_ = "scripts/mac_watch.py"
WT = "tests/test_mac_watch.py"
RL_ = "scripts/run_lock.py"
RC_ = "scripts/run_clean.py"

GUARD_PUBLISH = ('''        bad = self.guard(run, pkg.guard_idx)
        if bad:
            return self.fail(run, GUARD_REFUSED + "; ".join(bad),
                             extra={"files": record["files"], "log_sha256": record["log_sha256"]})
        if pkg.problems:
''',
                 '''        if pkg.problems:
''')
PUSH_THEN_GUARD = (GUARD_PUBLISH[0], '''        rc = self.commit_and_push(run, pkg)
        bad = self.guard(run, pkg.guard_idx)
        if bad:
            return self.fail(run, GUARD_REFUSED + "; ".join(bad))
        if rc != OK:
            return rc
        if pkg.problems:
''')
PS_ = "extended/price_levels.py"
PST = "tests/test_price_level_schema.py"
MC_ = "extended/mac_checks.py"
ST = "tests/test_mac_supply.py"
PK = "tests/test_mac_packages.py"
RW_ = "scripts/run_with_linesep.py"
MS_ = "extended/mac_supply.py"

#: (id, file, [(old, new), ...], -k selection[, test file (default tests/test_mac_agent.py)])
MUTANTS = [
    # the schema
    ("S1 a missing field accepted", MA_, [('        if k not in r:\n            bad.append(f"{who}: the field {k!r} is missing")',
                                          '        if False:\n            bad.append(f"{who}: the field {k!r} is missing")')], "missing_field"),
    ("S2 a short sha accepted", MA_, [('SHA = re.compile(r"[0-9a-f]{40}")', 'SHA = re.compile(r"[0-9a-f]{7,40}")')], "sha"),
    ("S3 a duplicate name accepted", MA_, [('for n in sorted({n for n in names if isinstance(n, str) and names.count(n) > 1}):', 'for n in []:')], "duplicate"),
    ("S4 any command accepted", MA_, [('        if not isinstance(cmd, str) or not COMMAND.fullmatch(cmd):', '        if not isinstance(cmd, str):')], "command_outside"),
    ("S5 shell syntax accepted", MA_, [('unsafe = not isinstance(cmd, str) or not SAFE.fullmatch(cmd) or "  " in cmd or cmd != cmd.strip()', 'unsafe = False')], "shell_syntax"),
    ("S6 dates unchecked", MA_, [("        if day is not None and day >= SEAL_START:", "        if False:")], "markers"),
    ("S7 only the confirmation window's dates", MA_, [("        if day is not None and day >= SEAL_START:", "        if day is not None and day >= CONFIRMATION_START:")], "markers"),
    ("S8 marker words unchecked", MA_, [("    for m in MARKER_WORDS.finditer(text):", "    for m in []:")], "markers"),
    ("S9 a block option unchecked", MA_, [('        if "block" in parts and val.lower() not in BLOCK_OK:', '        if False:')], "markers"),
    ("S10 a year option unchecked", MA_, [("        if parts & DATE_OPTION_WORDS and YEAR.fullmatch(val) and int(val) > SEAL_START.year:", "        if False:")], "markers"),
    ("S11 names and outputs unscanned", MA_, [("    texts = [v for v in (name, cmd, t, note) if isinstance(v, str)]", "    texts = [v for v in (cmd,) if isinstance(v, str)]")], "markers_in_names"),
    ("S12 an unknown field accepted", MA_, [("        if k not in FIELDS and k not in OPTIONAL:", "        if False:")], "malformed"),
    ("S13 the agent's own scripts accepted", MA_, [("            if script_key(script) in FORBIDDEN_KEYS:", "            if False:")], "own_scripts"),
    # the lock's TAKEN line
    ("L1 TAKEN without the memory", RL_, [('          f"{memory_words(lock)}")', '          "")')], "taken_line"),
    ("L2 the memory words not from the record", RL_, [('    have, need = lock.get("mem_gb_available_at_start"), lock.get("mem_gb_needed")', '    have, need = None, lock.get("mem_gb_needed")')], "taken_line or memory_words"),
    # the agent
    ("A1 a held lock not looked at", AG_, [("        if held is not None:\n            self.say(f\"the run lock is held", "        if False:\n            self.say(f\"the run lock is held")], "held_lock"),
    ("A2 unreadable memory not looked at", AG_, [('        if gb is None:\n            self.say("this machine', '        if False:\n            self.say("this machine')], "unreadable_memory_starts"),
    ("A3 short memory not looked at", AG_, [("        if gb < run.mem_gb:", "        if False:")], "short_memory"),
    ("A4 a refused take read as a failure", AG_, [("            if rc in (HELD, MEMORY) and any(line.startswith(LOCK_REFUSED) for line in tail):", "            if False:")], "at_run_cleans_take"),
    ("A5 the push before the guard", AG_, [PUSH_THEN_GUARD], "guard"),
    ("A6 the guard skipped", AG_, [GUARD_PUBLISH], "guard"),
    ("A7 the guard's refusals ignored", AG_, [('        bad = [f"REFUSED {f}" for f in rep.refused]', "        bad = []")], "guard"),
    ("A8 any ref pushed", AG_, [("        if not MAC_REF.fullmatch(ref) or ref == STATUS_REF or self.remote != REMOTE:", "        if False:")], "push_to"),
    ("A9 the mac ref pattern loosened", AG_, [('MAC_REF = re.compile(r"refs/heads/mac/" + MA.NAME.pattern)', 'MAC_REF = re.compile(r"refs/heads/mac/.+")')], "push_to"),
    ("A10 a non-zero exit read as success", AG_, [("        if rc != 0 or m is None or int(m.group(1)) != 0:", "        if m is None:")], "non_zero"),
    ("A11 a failed run re-run", AG_, [('            if self.marker(r.name, "done").exists() or self.marker(r.name, "failed").exists():\n                continue',
                                       '            if self.marker(r.name, "done").exists():\n                continue')], "non_zero"),
    ("A12 an unacknowledged failure not blocking", AG_, [("        if blocking:", "        if False:")], "non_zero"),
    ("A13 a wrong or dirty manifest accepted", AG_, [('            if m.get("git_commit") != run.commit or m.get("git_dirty") is not False:', "            if False:")], "wrong_manifest"),
    ("A14 a file not assigned accepted", AG_, [('        bad = [f"missing: {p}" for p in sorted(want - got)] + [f"not assigned: {p}" for p in sorted(got - want)]',
                                               '        bad = [f"missing: {p}" for p in sorted(want - got)]')], "wrong_manifest"),
    ("A15 the assignments read from the local HEAD", AG_, [('        out = self.git("show", f"{self.remote}/master:{MA.CONFIG_REL}", check=False)',
                                                            '        out = self.git("show", f"HEAD:{MA.CONFIG_REL}", check=False)')], "origin_master"),
    ("A16 an interrupted run re-run", AG_, [("        if wt.exists() or log.exists():", "        if False:")], "interrupted"),
    ("A17 the allow-list read from the local tree", AG_, [("        allow_file.write_bytes(out.stdout)", "        allow_file.write_bytes((self.repo / PL.ALLOWLIST_REL).read_bytes())")], "allow_list"),
    ("A18 STOP ignored", AG_, [('        if (self.state / "STOP").exists():', "        if False:")], "stop_file"),
    ("A19 two agents at once", AG_, [("            if not alone:", "            if False:")], "second_agent"),
    ("A20 the sha256 of a file unchecked", AG_, [('            if m.get("sha256") != _sha256(wt / o):', "            if False:")], "wrong_manifest"),
    ("A21 a branch on origin not skipped", AG_, [("            if pushed:\n                self.done(r, pushed)", "            if False:\n                self.done(r, pushed)")], "already_on_origin"),
    ("A22 a failed push not retried", AG_, [('            if self.marker(r.name, "done").exists() or not self.local(r):', "            if True:")], "failed_push"),
    # run_clean's log and the manifest's host
    ("R1 the log does not name the host", RC_, [('        f.write(host + "\\n")', "        pass")], "pushed_to_its_mac_branch"),
    # the collect
    ("C1 the commit unchecked", CO_, [('        if m.get("git_commit") != run.commit:', "        if False:")], "collect_refuses_a_mismatch"),
    ("C2 dirty accepted", CO_, [('        if m.get("git_dirty") is not False:', "        if False:")], "collect_refuses_a_mismatch"),
    ("C3 the files unchecked", CO_, [("    if set(entries) != want:", "    if False:")], "collect_refuses_a_mismatch"),
    ("C4 verify skipped", CO_, [("            if not ok:\n                raise CollectRefused", "            if False:\n                raise CollectRefused")], "collect_refuses_a_mismatch or vendored_verify"),
    ("C6 the record unmatched", CO_, [('    if not isinstance(record, dict) or not MA.same_identity(record.get("assignment") or {}, run.as_dict()):', "    if not isinstance(record, dict):")], "collect_refuses_a_mismatch"),
    ("C7 the log's exit unchecked", CO_, [('    if not log_lines or log_lines[-1].strip() != "EXIT 0":', "    if not log_lines:")], "collect_refuses_a_mismatch"),
    ("C9 any checkout path", CO_, [('        if not (c.startswith("/") and parts[-2:] == ("stage2-extended-runs", run.name)):', "        if False:")], "posix_runs_path"),
    ("C10 a held folder overwritten", CO_, [('    if dest.exists():\n        raise CollectRefused', "    if False:\n        raise CollectRefused")], "copies_a_good_run"),
    ("C11 a results folder accepted", CO_, [('        if q.name.lower() == "results":', "        if False:")], "holding_folder"),
    ("C12 the clean run's name unchecked", CO_, [('        if clean.get("name") != run.name:', "        if False:")], "collect_refuses_a_mismatch"),
    ("C13 the log's host unchecked", CO_, [('    if not (first.startswith(f"host: {host} (") and first.endswith(")")):', "    if False:")], "logs_host or records_host"),
    ("C14 a run not assigned collected", CO_, [("    if run is None:\n        raise CollectRefused", "    if False:\n        raise CollectRefused")], "not_assigned"),
    ("C16 a record without a host accepted", CO_, [('    if not isinstance(host, str) or not host:', "    if False:")], "without_a_host"),
    ("A23 git may prompt", AG_, [('        env = {**(env if env is not None else os.environ), "GIT_TERMINAL_PROMPT": "0"}', "        env = env")], "never_prompts"),
    # the Mac self-report: the agent reports its own state
    ("A24 the dead-run check ignores the holder", AG_, [('        if lock.get("holder") != self.own_holder:\n            return None', "        if False:\n            return None")], "not_its_own_dead_run"),
    ("A25 a live pid ignored", AG_, [("        if pid is not None and pid_alive(pid):\n            return None", "        if False:\n            return None")], "not_its_own_dead_run"),
    ("A26 a growing log ignored", AG_, [("        if age is not None and age < DEAD_LOG_S:\n            return None", "        if False:\n            return None")], "not_its_own_dead_run"),
    ("A27 a dead run not marked failed", AG_, [('        if self.marker(job, "failed").exists():', "        if True:")], "own_dead_run_is_diagnosed"),
    ("A28 any held lock buried", AG_, [("            if why is not None:\n                return self.bury(held, why)", '            if True:\n                return self.bury(held, why or "planted")')], "not_its_own_dead_run"),
    ("A29 the status pushed to master", AG_, [('STATUS_REF = "refs/heads/mac/status"', 'STATUS_REF = "refs/heads/master"')], "status"),
    ("A30 a run pushed to mac/status", AG_, [("        if not MAC_REF.fullmatch(ref) or ref == STATUS_REF or self.remote != REMOTE:", "        if not MAC_REF.fullmatch(ref) or self.remote != REMOTE:")], "push_to"),
    ("A31 a self-update on a dirty tree", AG_, [("        if dirty:", "        if False:")], "self_update_refuses"),
    ("A32 a self-update during a run", AG_, [("        if held is None:                    # never while a run holds the lock", "        if True:")], "never_runs_during_a_run"),
    ("A33 new agent code run at once", AG_, [("        if changed:", "        if False:")], "code_changed"),
    ("A34 long numbers kept", AG_, [('    return _LONG_INT.sub("<n>", text)', "    return text")], "personal_detail or scrub"),
    ("A35 user folders kept", AG_, [('    text = _POSIX_HOME.sub(lambda m: f"/{m.group(1)}/<user>", text)', "    pass")], "personal_detail or scrub"),
    ("A36 the run dies with its agent", AG_, [('        "AbandonProcessGroup": True,\n', "")], "plist"),
    ("A37 no heartbeat during a run", AG_, [("                    if time.monotonic() - last >= self.heartbeat_s:", "                    if False:")], "heartbeat"),
    ("A38 the peak RSS not recorded", AG_, [('            m["peak_rss_gb"] = g if m["peak_rss_gb"] is None else max(m["peak_rss_gb"], g)', "            pass")], "heartbeat"),
    ("A39 a failed status push stops the wake", AG_, [("        except Exception as exc:                               # noqa: BLE001 -- the heartbeat never stops a wake", "        except AgentRefused as exc:")], "never_stops_the_wake"),
    ("A40 the free-memory low not recorded", AG_, [('            m["free_low_gb"] = f if m["free_low_gb"] is None else min(m["free_low_gb"], f)', "            pass")], "heartbeat or done_marker"),
    ("S14 a run named status accepted", MA_, [("    if isinstance(name, str) and name in RESERVED_NAMES:", "    if False:")], "named_status"),
    # the Mac self-report: the lead's watch
    ("W1 a failure fires every check", WA_, [('        if new:\n            events.append((f"failure|{new[0]}"', '        if names:\n            events.append((f"failure|{names[0]}"')], "fires_once", WT),
    ("W2 a stale heartbeat fires every check", WA_, [('    elif (remaining is None or remaining) and not memo.get("stale_reported"):', "    elif (remaining is None or remaining):")], "stale", WT),
    ("W3 staleness with nothing remaining", WA_, [('    elif (remaining is None or remaining) and not memo.get("stale_reported"):', '    elif not memo.get("stale_reported"):')], "nothing_remains", WT),
    ("W4 the heartbeat read as a result branch", WA_, [("if r.startswith(prefix) and r[len(prefix):] != STATUS and", "if r.startswith(prefix) and")], "result_branch", WT),
    ("W5 the loop talks on quiet checks", WA_, [("        n += 1\n", "        out(line)\n        n += 1\n")], "loop_is_silent", WT),
    ("W6 a blocking's numbers make new events", WA_, [("""        key = f"state|{state}|{run}|{re.sub(r'[0-9.]+', '#', reason)}\"""", """        key = f"state|{state}|{run}|{reason}\"""")], "blocking_fires_once", WT),
    # Q-243: a guard refusal re-checked (l)
    ("A41 a recheck without the lead's entry", AG_, [("        for name in book.guard_recheck:", "        for name in [r.name for r in book.runs]:")], "recheck"),
    ("A42 the recheck skips the guard", AG_, [("""        bad = self.guard(run, pkg.guard_idx)
        if bad:
            return refuse("the price-level guard refused the run's files again: " + "; ".join(bad), bad)""", """        bad = []
        if bad:
            return refuse("the price-level guard refused the run's files again: " + "; ".join(bad), bad)""")], "recheck"),
    ("A43 any failure re-checked", AG_, [('        if not str(failed.get("reason", "")).startswith(GUARD_REFUSED):', "        if False:")], "recheck"),
    ("A44 the refused files' sha256 unchecked", AG_, [("            if now != refused_files:", "            if False:")], "recheck"),
    ("A45 a refused recheck retried every wake", AG_, [('                    if json.loads(tried.read_text(encoding="utf-8")).get("origin_master") == at:', "                    if False:")], "recheck"),
    ("A46 the recheck's log exit unchecked", AG_, [('        if not lines or lines[-1].strip() != "EXIT 0":', "        if not lines:")], "recheck"),
    ("A47 the recheck's files unchecked", AG_, [("""        bad = self.file_problems(run, wt)
        if bad:
            return refuse(""", """        bad = []
        if bad:
            return refuse(""")], "recheck"),
    ("A48 the recheck's commit unchecked", AG_, [('        if failed.get("commit") != run.commit:', "        if False:")], "recheck"),
    ("A49 the recheck's log sha256 unchecked", AG_, [('        if failed.get("log_sha256") is not None and failed["log_sha256"] != _sha256(log):', "        if False:")], "recheck"),
    ("S15 a recheck without an acknowledgment", MA_, [("            elif a not in acks:", "            elif False:")], "recheck"),
    # Q-243: the guard's declared schema (extended/price_levels.py, its declared column classes)
    ("P1 level classed on any class", PS_, [("            if decl[f.column] in LEVEL_OK and good(f.column):", "            if good(f.column):")], "planted", PST),
    ("P2 undeclared columns ignored", PS_, [("    undeclared = [h for h in head if h not in decl]", "    undeclared = []")], "planted", PST),
    ("P3 the classes unchecked", PS_, [('    if cls == "text":\n        return True', '    if True:\n        return True')], "planted or class", PST),
    # the fix round (the red team's B-1): the reviewed pair list, a whole bar, the writer's identity
    ("P4 an unlisted pair classed", PS_, [("            why = listed.get(f.column)", '            why = listed.get(f.column, "any pair")')], "plants or planted or pair", PST),
    ("P5 a bar not checked whole", PS_, [("            ok = whole and 0.0 <= v < band[0]", "            ok = 0.0 <= v < band[0]")], "plants or class", PST),
    ("P6 the file pattern unanchored", PS_, [("        m = s.pattern.fullmatch(file)", "        m = s.pattern.search(file)")], "planted or name_form", PST),
    ("P7 the identifying columns not required", PS_, [("    missing = [c for c in schema.required[kind] if c not in head]", "    missing = []")], "planted", PST),
    ("P8 a repeated column accepted", PS_, [("    dupes = sorted({h for h in head if head.count(h) > 1})", "    dupes = []")], "planted", PST),
    ("P9 the writer's identity skipped", PS_, [("                if not kept[i]:\n                    ok[c] = False", "                if False:\n                    ok[c] = False")], "plants or identity or q121", PST),
    ("P10 the pair list's columns unchecked", PS_, [("        if ab is None or ab[0] == ab[1] or not all(c in decl and decl[c] != \"text\" for c in ab):", "        if ab is None:")], "malformed", PST),
    ("P11 the identity's bound unchecked", PS_, [("        if xv > yv + tol or (flagged and abs(xv - yv) > tol):", "        if flagged and abs(xv - yv) > tol:")], "identity", PST),
    ("P12 a missing pair list lists every pair", PS_, [("    if not p.is_file():\n        return {}", "    if not p.is_file():\n        p = ROOT / PAIRS_REL")], "pair_list or pair", PST),
    ("A50 files modified after the log pushed", AG_, [("        if later:\n            return refuse(", "        if False:\n            return refuse(")], "legacy"),
    ("A51 a recheck on guard code not master's", AG_, [("            if not stale:\n                with self.awake(f\"the recheck of {recheck[0].name}\"):\n                    return self.recheck(*recheck)", "            if True:\n                with self.awake(f\"the recheck of {recheck[0].name}\"):\n                    return self.recheck(*recheck)")], "guard_code"),
    ("A52 the guard reads the tree's pair list", AG_, [("                                pairs=PL.load_pairs(pairs_file))", "                                pairs=PL.load_pairs(self.repo / PL.PAIRS_REL))")], "pair_list"),
    ("P13 the race's p unchecked", PS_, [("            if abs(v[0] - v[1] / (v[1] + v[2])) > BOUND_TOL:", "            if False:")], "q121 or identity_checks", PST),
    ("P14 the target unchecked", PS_, [("            if v[0] > target_ticks(v[1], v[2]) + BOUND_TOL * max(1.0, abs(v[0])):", "            if False:")], "q121 or identity_checks", PST),
    ("P15 the guard's target not the writer's", PS_, [("    return int(np.floor(float(R) * int(stop_ticks) + 1e-9))", "    return int(np.ceil(float(R) * int(stop_ticks)))")], "arithmetic", PST),
    ("P16 the pair usage finds nothing stale", PS_, [("    return sorted(listed - used), skipped, n", "    return [], skipped, n")], "stale_entry", PST),
    ("A54 a log pushed past the refusal accepted", AG_, [("        if ended > (marked.timestamp() + 1.0) * 1e9:", "        if False:")], "pushed_past"),
    ("A53 the recheck dated as the run's end", AG_, [('            "finished": computed, "guard_recheck": {', '            "guard_recheck": {')], "legacy"),
    ("W7 a blocking never cleared", WA_, [('        reported = {k for k in reported if not k.startswith("state|")}', "        pass")], "blocking_fires_once", WT),
    # Q-258: large files compressed; the stuck state rebuilt; Q-250: kept awake
    ("G1 the collect's gz sha256 unchecked", CO_, [("        if hashlib.sha256(blobs[o + MT.GZ_SUFFIX]).hexdigest() != info.get(\"gz_sha256\"):", "        if False:")], "compressed_branch_that_disagrees"),
    ("G2 the collect's raw sha256 unchecked", CO_, [("                if raw_sha != compressed[o][\"raw_sha256\"]:", "                if False:")], "compressed_branch_that_disagrees"),
    ("G3 the record's raw sha256 not its files entry", CO_, [("        if not isinstance(info.get(\"raw_sha256\"), str) or info.get(\"raw_sha256\") != files.get(o):", "        if False:")], "compressed_branch_that_disagrees"),
    ("G4 a CSV and its gz both accepted", CO_, [("    if both:\n        raise CollectRefused", "    if False:\n        raise CollectRefused")], "compressed_branch_that_disagrees"),
    ("G5 a gz the record does not name", CO_, [("        if not isinstance(info, dict):\n            raise CollectRefused", "        if False:\n            raise CollectRefused")], "compressed_branch_that_disagrees"),
    ("G6 a plain output the record says compressed", CO_, [("            if o in compressed:\n                raise CollectRefused", "            if False:\n                raise CollectRefused")], "compressed_branch_that_disagrees"),
    ("G7 a gz decompressed unchecked", CO_, [("                except MT.TransportError as exc:\n                    raise CollectRefused(f\"{p}: {exc}\") from None", "                except MT.TransportError as exc:\n                    continue")], "not_gzip"),
    ("A55 the compressed size unchecked", AG_, [("            if info[\"gz_bytes\"] > self.gz_limit:", "            if False:")], "over_the_limit"),
    ("A56 no read-back of the gz", AG_, [("            if sha != files[o] or sha != info[\"raw_sha256\"] or n != info[\"raw_bytes\"]:", "            if False:")], "read_back"),
    ("A57 an unpushed recheck not taken up", AG_, [("                if self.recheck_outcome(r) != \"push failed\":\n                    continue", "                if True:\n                    continue")], "stuck_recheck"),
    ("A58 a branch on origin taken up", AG_, [("            if pushed:\n                self.say(f\"mac/{r.name} is on", "            if False:\n                self.say(f\"mac/{r.name} is on")], "never_rebuilt"),
    ("A59 a ref on origin altered by a commit", AG_, [("        pushed = self.on_origin(run)\n        if pushed:\n            self.say(f\"{ref} is on", "        pushed = self.on_origin(run)\n        if False:\n            self.say(f\"{ref} is on")], "never_rebuilt"),
    ("A60 the rebuild's blobs unchecked", AG_, [("            if off:\n                return refuse(f\"the unpushed branch's files {off}", "            if False:\n                return refuse(f\"the unpushed branch's files {off}")], "disagrees_with_its_record"),
    ("A61 an unpushed gz's sha256 unchecked", AG_, [("            if info.get(\"gz_sha256\") != _sha256(gz):", "            if False:")], "disagrees_with_its_record"),
    ("A62 an unpushed gz's raw sha256 unchecked", AG_, [("            if raw_sha != info.get(\"raw_sha256\") or raw_sha != files.get(o):", "            if False:")], "disagrees_with_its_record"),
    ("A63 an unpushed gz not guarded", AG_, [("        bad = self.guard(run, self.build_index(run, raw))", "        bad = []")], "guarded_on_its_raw"),
    ("A64 a rebuild not guarded", AG_, [("            bad = self.guard(run, pkg.guard_idx)\n            if bad:\n                return refuse(GUARD_REFUSED", "            bad = []\n            if bad:\n                return refuse(GUARD_REFUSED")], "guarded_on_its_raw"),
    ("A65 a plain branch pushed as it is", AG_, [("        if have == plain:                                         # made before Q-258: rebuilt compressed", "        if False:")], "declined_plain or stuck_recheck"),
    ("Q1 not kept awake during a run", AG_, [("        with self.awake(f\"the run {run.name}\"):", "        with contextlib.nullcontext():")], "caffeinate"),
    ("Q2 kept awake for the computation only", AG_, [("        with self.awake(f\"the run {run.name}\"):", "        with contextlib.nullcontext():"), ("        with self.monitor(run.name):\n            rc, tail = self.run_clean(args)", "        with self.monitor(run.name), self.awake(\"x\"):\n            rc, tail = self.run_clean(args)")], "caffeinate"),
    ("Q3 the run's own process not covered", AG_, [("        self._start_awake(p.pid, \"the run's own process\")", "        pass")], "caffeinate"),
    ("Q4 caffeinate without -s", AG_, [("    return [CAFFEINATE, \"-s\", \"-w\", str(int(pid))]", "    return [CAFFEINATE, \"-i\", \"-w\", str(int(pid))]")], "caffeinate"),
    ("Q5 a recheck's push not kept awake", AG_, [("                with self.awake(f\"the recheck of {recheck[0].name}\"):", "                with contextlib.nullcontext():")], "caffeinate"),
    ("A66 a local ref made only if absent (the Mac's crash)", AG_, [('        self.git("update-ref", ref, commit, old or "")', '        self.git("update-ref", ref, commit, "")')], "compare_and_swap or declined_for_size"),
    # Q-262: each recheck's outcome in the status; the watch reports a refusal per origin/master
    ("A67 a guard refusal's REFUSED lines not in the status", AG_, [('                    lines = [str(x)[:RECHECK_TEXT] for x in guard if str(x).startswith("REFUSED ")]', '                    lines = []')], "refused_recheck"),
    ("W9 a refusal reported once ever, not per master", WA_, [("        key = f\"recheck|{name}|{r.get('at')}|{r['outcome']}\"", "        key = f\"recheck|{name}|{r['outcome']}\"")], "refused_recheck", WT),
    ("W10 a passed recheck reported though its branch arrived", WA_, [('        if r["outcome"] == "passed" and name in branches:\n            continue\n', '')], "passed_recheck", WT),
    # Q-265: the supply rebuilt in the checkout at its pin; check runs and their text guard
    ("S16 no output for a scripts command", MA_, [("            if not (isinstance(cmd, str) and cmd.startswith(CHECK_PREFIX)):", "            if False:")], "no_output_is_refused", ST),
    ("S17 any supply accepted", MA_, [("                if x not in MS.SUPPLY:", "                if False:")], "bad_supply", ST),
    ("S18 a supplied file as an output", MA_, [("                elif MS.touches_supply(o):", "                elif False:")], "supplied_file_as_an_output", ST),
    ("R2 the pin unchecked", RC_, [("    if got != item.sha256:\n        return [MS.mismatch_words(item, data)]", "    if False:\n        return [MS.mismatch_words(item, data)]")], "mismatch_refuses", ST),
    ("R3 the builder's exit unchecked", RC_, [("        if rc != 0:\n            return refuse([f\"{s.path}: its builder", "        if False:\n            return refuse([f\"{s.path}: its builder")], "not_this_checkouts", ST),
    ("R4 the rebuilt manifest's commit unchecked", RC_, [('    if m.get("git_commit") != head or m.get("git_dirty") is not False:', "    if False:")], "not_this_checkouts", ST),
    ("R5 the S1 loader skipped", RC_, [('    if not why and item.verifier == "s1_range":', "    if False:")], "not_this_checkouts", ST),
    ("R6 the supply not rebuilt", RC_, [("        if build:                                     # Q-265: the supply rebuilt and checked before the command", "        if False:")], "matching_rebuild or mismatch", ST),
    ("R7 a refused rebuild runs the command", RC_, [("            if refused is not None:", "            if False:")], "mismatch_refuses", ST),
    ("R8 the rebuilt file left writable", RC_, [("            os.chmod(wt / rel, stat.S_IREAD)\n            e = {", "            e = {")], "matching_rebuild", ST),
    ("R9 the pin met after a line-ending conversion", RC_, [("    if got != item.sha256:", "    if got != item.sha256 and MS.sha256((MS.other_eol(data) or ('', b''))[1]) != item.sha256:")], "mismatch_refuses", ST),
    # Q-265's follow-up: the declared line convention applied at write time (the lead's ruling, 2026-12-04)
    ("R10 a builder run without the runner", RC_, [('    return [sys.executable, str(LINESEP_RUNNER), "--linesep", str(item.linesep), *item.builder]', "    return [sys.executable, *item.builder]")], "lf_native_builder_through_the_runner or each_builder_through_the_runner", ST),
    ("R11 the runner leaves os.linesep alone", RW_, [("    os.linesep = LINESEPS[argv[1]]", "    pass")], "lf_native_builder_through_the_runner or vendored_writer", ST),
    ("R12 an undeclared line convention accepted", RC_, [("        if s.linesep not in MS.LINESEPS:", "        if False:")], "undeclared_line_convention", ST),
    ("R13 the declared convention not passed", RC_, [('"--linesep", str(item.linesep), *item.builder]', '"--linesep", "lf", *item.builder]')], "lf_native_builder_through_the_runner", ST),
    # Q-265's fix round (the red team's B-1 and m-1 to m-6)
    ("S19 the runner allowed as an assignment's script", MA_, [('                     "scripts/run_with_linesep.py")', "                     )")], "runner_wrapped", ST),
    ("S20 any identity script a check", MA_, [("            elif cmd.split()[1] not in CHECK_SCRIPTS:", "            elif False:")], "unreviewed_check", ST),
    ("R14 the rebuilt manifest's sha256 unchecked", RC_, [('    if m.get("sha256") != got:', "    if False:")], "not_this_checkouts", ST),
    ("R15 the rebuilt manifest's file name unchecked", RC_, [('    if m.get("result_file") != Path(item.path).name:', "    if False:")], "not_this_checkouts", ST),
    ("R16 the rebuilt manifest's clean run unchecked", RC_, [('    if clean.get("name") != wt.name:', "    if False:")], "not_this_checkouts", ST),
    ("R17 a supplied file already in the checkout accepted", RC_, [("    if there:\n        return refuse(", "    if False:\n        return refuse(")], "already_in_the_checkout", ST),
    ("R18 an unknown verifier accepted", RC_, [("        if s.verifier not in MS.VERIFIERS:", "        if False:")], "unknown_verifier", ST),
    ("R19 the runner runs an absolute path", RW_, [("    if os.path.isabs(script) or p.anchor or p.drive:", "    if False:")], "runs_only_a_repository_script", ST),
    ("R20 the runner runs a script outside scripts/ and identity/", RW_, [('    if not script.endswith(".py") or not p.parts or p.parts[0] not in ROOTS or ".." in p.parts:', '    if not script.endswith(".py"):')], "runs_only_a_repository_script", ST),
    ("R21 the runner follows a link out of its folder", RW_, [("    if root not in real.parents:", "    if False:")], "through_a_link", ST),
    ("R22 a second sys.argv store in the runner", RW_, [("    sys.argv = [script, *argv[3:]]\n", "    sys.argv = [script, *argv[3:]]\n    sys.argv[0] = script\n")], "stores_sys_argv_once", ST),
    ("A76 the pushed status masked in its tail only", AG_, [("                doc = MC.mask_strings(scrub_obj(self.status_doc(state, reason, run, exit_code, diagnostics)))[0]", "                doc = scrub_obj(self.status_doc(state, reason, run, exit_code, diagnostics))")], "pushed_status_is_masked", ST),
    ("X3 a preflight read as the check", MC_, [('    if "preflight" in s:', "    if False:")], "preflight", ST),
    ("X4 a hash masked as a level", MC_, [("        if _hash_head(text, m):\n            continue\n", "")], "text_guard_masks or hash_is_kept", ST),
    ("A68 the supply not passed to run_clean", AG_, [('        supply = [w for path in run.supply for w in ("--build-supply", path)]        # (p)', "        supply = []")], "matching_rebuild", ST),
    ("A69 a supplied file shipped", AG_, [("        if bad:\n            raise AgentRefused(f\"REFUSED: mac/{run.name} would carry", "        if False:\n            raise AgentRefused(f\"REFUSED: mac/{run.name} would carry")], "supplied_file_on_a_branch", ST),
    ("A70 a check's log tail unmasked", AG_, [("            t, n = MC.mask_text(scrub(x))", "            t, n = scrub(x), 0")], "verdict_ships_masked", ST),
    ("A71 the text guard's re-scan skipped", AG_, [("        bad = pkg.problems + self.guard(run, pkg.guard_idx)", "        bad = self.guard(run, pkg.guard_idx)")], "text_guard_finds_a_level", ST),
    ("A72 a check's written file accepted", AG_, [("            return self.fail(run, \"a check run writes no file, and this one changed its checkout: \" + \"; \".join(bad))", "            pass")], "writes_a_file", ST),
    ("A73 the supply refusal's lines not the reason", AG_, [("            if refused:                                   # (p): hashes and reasons only", "            if False:")], "mismatch_refuses", ST),
    ("A74 the status's log tail unmasked", AG_, [('"tail": [MC.mask_text(x)[0] for x in tail_lines(log, STATUS_TAIL)]}', '"tail": tail_lines(log, STATUS_TAIL)}')], "check_that_fails", ST),
    ("C17 the collect's level re-scan skipped", CO_, [("    if n:\n        raise CollectRefused(f\"the check's log or verdicts hold", "    if False:\n        raise CollectRefused(f\"the check's log or verdicts hold")], "collect_refuses_a_check_branch", ST),
    ("C18 a check branch's files unchecked", CO_, [("    if set(entries) != {LOG, RECORD}:", "    if False:")], "collect_refuses_a_check_branch", ST),
    ("C19 a check record's exit unchecked", CO_, [('    if (record.get("exit") != 0 or', "    if (False or")], "collect_refuses_a_check_branch", ST),
    ("A75 an unpushed check branch not re-scanned", AG_, [("            bad = self.check_texts((src / LOG).read_text(encoding=\"utf-8\", errors=\"replace\"), check)", "            bad = []")], "unpushed_check", ST),
    ("W11 a check's verdict not named", WA_, [("            if verdicts and b in verdicts:", "            if False:")], "check_verdict_once", ST),
    ("X1 the text guard misses decimals", MC_, [('NUMBER = re.compile(r"(?<![A-Za-z0-9_.])\\d+(?:\\.\\d+)?(?![0-9])")', 'NUMBER = re.compile(r"(?<![A-Za-z0-9_.])\\d+(?![0-9.])")')], "text_guard_masks", ST),
    ("X2 the text guard ignores the tick grid", MC_, [("    return abs(q - round(q)) <= GRID_TOL", "    return True")], "text_guard_masks", ST),
    # Q-271: one builder run writing several supplied files (F-13's resolution map and stop reference), each at its pin
    ("S21 the table indexes an item's first file only", MS_, [("        for p in s.paths():\n            if p in out:", "        for p in s.paths()[:1]:\n            if p in out:")], "f13_files_are_one", ST),
    ("S22 a file written by two builders accepted", MS_, [("            if p in out:\n                raise SupplyError", "            if False:\n                raise SupplyError")], "written_by_two_builders", ST),
    ("S23 the closure's index check skipped", MS_, [("    for k, s in tab.items():\n        if k not in s.paths():", "    for k, s in []:\n        if k not in s.paths():")], "key_not_its_items_file", ST),
    ("S23b the closure's second index check alone skipped (Q-272, m-4)", MS_, [("            if tab.get(p) is not s:", "            if False:")], "key_not_its_items_file", ST),
    ("S24 a builder run once per file named", MS_, [("        key = s.path ", "        key = p ")], "closure_of_the_map", ST),
    ("S25 touches_supply reads first files only", MS_, [("for s in SUPPLY.values() for p in s.paths())", "for s in SUPPLY.values() for p in (s.path,))")], "second_file_of_a_run", ST),
    ("R23 the second file not verified", RC_, [("for pin in item.pins() for w in verify_file(wt, pin, head, item.builder[0])]", "for pin in item.pins()[:1] for w in verify_file(wt, pin, head, item.builder[0])]")], "mismatch_in_either_file or second_files_manifest", ST),
    ("R24 a second file already in the checkout accepted", RC_, [("for s in items for fp in s.paths() for rel", "for s in items for fp in s.paths()[:1] for rel")], "second_file_already", ST),
    ("R25 a second file left writable and unrecorded", RC_, [("        for rel in (r for fp in s.paths() for r in (fp, fp + MANIFEST_SUFFIX)):", "        for rel in (s.path, s.path + MANIFEST_SUFFIX):")], "one_builder_run_writes_both", ST),
    ("R26 a second file's pin not recorded", RC_, [("            if rel in pins:", "            if rel == s.path:")], "one_builder_run_writes_both", ST),
    ("R27 a second file's name not checked", RC_, [("        for rel in s.paths():                         # Q-271", "        for rel in s.paths()[:1]:                         # Q-271")], "second_file_not_a_plain", ST),
    # Q-272 (the red team's m-1 on Q-271): the binding from the files alone
    ("R28 a manifest's script not compared with its builder", RC_, [('    if m.get("script") != script:', '    if False:')], "rebuild_not_this_checkouts or second_files_manifest", ST),
    ("R29 one run's manifests not compared with each other", RC_, [("    if not why:\n        why = one_run_words(wt, item)\n", "")], "two_clean_runs", ST),
    ("R30 one run's script not among the compared fields", RC_, [('ONE_RUN_FIELDS = ("script", "provenance.clean_run")', 'ONE_RUN_FIELDS = ("provenance.clean_run",)')], "one_run_words_compares", ST),
    # Q-269: the agent provisions its own pinned packages (r) and refuses a run while they are short (s)
    ("K1 the hash flag skipped", AG_, [('"--only-binary=:all:", "--require-hashes", "--no-input",', '"--only-binary=:all:", "--no-input",')], "installed_once", PK),
    ("K2 no check after pip", AG_, [('            after = self.short_of(pins)\n            doc["short_after"] = after', '            after = []\n            doc["short_after"] = after')], "failed_install", PK),
    ("K3 installed on a held lock (the wake's look)", AG_, [("            if stop is not None:\n                return stop\n            self.provision()                # (r): after the self-update, before anything of the wake runs\n", "            if stop is not None:\n                return stop\n        self.provision()\n")], "held_lock", PK),
    ("K4 installed on a held lock (provision's own look)", AG_, [("        if held is not None:                                   # the wake only calls it with the lock free: said", "        if False:")], "held_lock", PK),
    ("K5 a requirement without a digest accepted", AG_, [('((?:[ \\t]+--hash=sha256:[0-9a-f]{64})+)")', '((?:[ \\t]+--hash=sha256:[0-9a-f]{64})*)")')], "hashless or malformed", PK),
    ("K6 the dependencies installed too", AG_, [('"install", "--no-deps", "--only-binary=:all:"', '"install", "--only-binary=:all:"')], "installed_once", PK),
    ("K7 a run started while the packages are short", AG_, [('        if short:\n            self.say(f"REFUSED to start {run.name}', '        if False:\n            self.say(f"REFUSED to start {run.name}')], "failed_install", PK),
    ("K8 pip retried on the same wake", AG_, [("                                          pip_started)\n", "                                          pip_started)\n                if rc != 0:\n                    rc, text = self.installer(pip_argv(self.python, req, force=bool(forced)), PIP_TIMEOUT_S, self.tmp, pip_started)\n")], "no_retry or failed_install", PK),
    ("K9 the file read from the agent's own tree", AG_, [('        got = self.git("show", f"{self.remote}/master:{PACKAGES_REL}", check=False)', '        got = self.git("show", f"HEAD:{PACKAGES_REL}", check=False)')], "origin_master", PK),
    ("K10 pip run off the Mac", AG_, [('    if platform != "darwin":\n        return None, f"REFUSED: the agent installs', '    if False:\n        return None, f"REFUSED: the agent installs')], "run_pip", PK),
    ("K11 pip's configuration kept", AG_, [('if not k.upper().startswith(("PIP_", "PYTHON"))}', 'if True}')], "run_pip", PK),
    ("K12 a failed pip read as success", AG_, [('        if rc != 0:\n            what = "pip did not finish"', '        if False:\n            what = "pip did not finish"')], "failed_install", PK),
    ("K13 the gate ignores this wake's failed install", AG_, [('        if p.get("state") == "failed":\n            return f"their install failed', '        if False:\n            return f"their install failed')], "failed_install", PK),
    ("K14 a refused file lets a run start", AG_, [('        if p.get("state") == "refused":\n            return f"the package file is refused', '        if False:\n            return f"the package file is refused')], "hashless", PK),
    ("K15 a run without this wake's check", AG_, [('            return "they were not checked on this wake (its run lock was held at its start)"', '            return None')], "not_checked", PK),
    # Q-269 fix round (red team 2026-12-05): B-1, m-1 .. m-4, m-7
    ("K16 pip given the file's raw bytes again (B-1)", AG_, [("        req.write_bytes(pip_file)", "        req.write_bytes(data)")], "installed_once or judged_pins", PK),
    ("K17 a coding declaration accepted (B-1)", AG_, [("    if _CODING.search(raw_bytes):", "    if False:")], "utf7 or malformed", PK),
    ("K18 a non-ASCII byte accepted (B-1)", AG_, [("    if odd is not None:", "    if False:")], "malformed", PK),
    ("K19 a byte-order mark accepted (B-1)", AG_, [("    if raw_bytes.startswith(_BOMS):", "    if False:")], "byte_order_mark", PK),
    ("K20 pip run without the agent's own lock (m-2)", AG_, [("        if not self.take_provision_lock():", "        if False:")], "own_lock or cannot_be_taken", PK),
    ("K21 no forced reinstall after a failure (m-3)", AG_, [("            forced = sorted(set(earlier if isinstance(earlier, list) else pins) & set(pins))", "            forced = []")], "forced", PK),
    ("K22 a dead wake's provisioning lock kept (m-3)", AG_, [("            held = self.release_provision_lock(held)     # m-2/m-3: an earlier wake died inside pip (n-1: and pip too)", "            pass")], "interrupted", PK),
    ("K23 the PYTHON* variables kept (m-1)", AG_, [('if not k.upper().startswith(("PIP_", "PYTHON"))}', 'if not k.upper().startswith("PIP_")}')], "run_pip", PK),
    ("K24 pip run without isolated mode (m-1)", AG_, [('    return [python, "-I", "-m", "pip",', '    return [python, "-m", "pip",')], "installed_once", PK),
    ("K25 pip run in the caller's directory (m-1)", AG_, [("stdin=subprocess.DEVNULL, cwd=cwd)", "stdin=subprocess.DEVNULL)")], "run_pip", PK),
    ("K26 the agent's tmp not given as pip's directory (m-1)", AG_, [("force=bool(forced)), PIP_TIMEOUT_S, self.tmp,\n", "force=bool(forced)), PIP_TIMEOUT_S, None,\n")], "installed_once", PK),
    ("K27 the machine not recorded (m-4)", AG_, [('"when": _now(), "machine": PF.machine(),', '"when": _now(), "machine": None,')], "installed_once", PK),
    ("K28 a wake keeps the last wake's packages outcome (m-7; the red team's R6)", AG_, [("        self.packages, self._pins = None, None          # (s): only this wake's own check lets a run start", "        pass")], "starts_without_the_last", PK),
    # Q-269 cycle-2 minors (red team re-read 2026-12-05): n-1, n-2
    ("K29 a run may be named mac-provision (n-1)", MA_, [('RESERVED_NAMES = frozenset({"status", PROVISION_JOB})', 'RESERVED_NAMES = frozenset({"status"})')], "named_mac_provision", PK),
    ("K30 a provisioning lock's task unchecked (n-1)", AG_, [('held.get("job") == PROVISION_JOB and held.get("task") == PROVISION_TASK', 'held.get("job") == PROVISION_JOB')], "own_dead_provisioning", PK),
    ("K31 a provisioning lock released while its pid lives (n-1)", AG_, [('        if pid_alive(held.get("pid")):\n            self.say(f"the provisioning lock is kept', '        if False:\n            self.say(f"the provisioning lock is kept')], "pid_lives or own_dead_provisioning", PK),
    ("K32 pip's pid not put in the lock (n-1)", AG_, [('self._lock_call("set-pid", "--job", PROVISION_JOB, "--pid", str(int(pid)))', 'None')], "pips_own_pid", PK),
    ("K33 run_pip never gives pip's pid (n-1)", AG_, [("            on_start(proc.pid)", "            pass")], "run_pip", PK),
    ("K34 the installing mark not written before pip (n-2; the red team's R11)", AG_, [('        mark("installing")                                     # left so if the wake dies inside pip (m-3)', "        pass")], "stopped_inside_pip", PK),
    ("K35 pip left running when the agent is interrupted", AG_, [("    except BaseException:\n        proc.kill()", "    except BaseException:\n        pass")], "run_pip", PK),
    ("K36 pip left running after its time-out", AG_, [("    except subprocess.TimeoutExpired:\n        proc.kill()", "    except subprocess.TimeoutExpired:\n        pass")], "run_pip", PK),
    ("W12 the watch ignores the packages", WA_, [('    if isinstance(pk, dict) and pk.get("state") in PACKAGES_BAD:', '    if False:')], "watch_reports_a_packages", PK),
    ("W13 a packages failure fires every check", WA_, [("        if key not in reported:\n            events.append((key, f\"the Mac's pinned packages", "        if True:\n            events.append((key, f\"the Mac's pinned packages")], "watch_reports_a_packages", PK),
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    originals = {f: sha(ROOT / f) for f in {m[1] for m in MUTANTS}}
    killed, survived = [], []
    only = sys.argv[1:]
    for mid, f, edits, sel, *rest in MUTANTS:
        test_file = rest[0] if rest else "tests/test_mac_agent.py"
        if only and mid.split()[0] not in only:
            continue
        path = ROOT / f
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        crlf = "\r\n" in text
        s = text.replace("\r\n", "\n")
        for old, new in edits:
            n = s.count(old)
            if n != 1:
                print(f"BAD MUTANT {mid}: its text is found {n} times in {f}")
                return 2
            s = s.replace(old, new)
        try:
            path.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
            out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-o", "addopts=", "-p", "no:cacheprovider",
                                  test_file, "-k", sel], cwd=ROOT, env=env, capture_output=True,
                                 text=True, timeout=900)
        finally:
            path.write_bytes(raw)
        if sha(path) != originals[f]:
            print(f"RESTORE FAILED for {f}")
            return 3
        ok = out.returncode == 1 and " failed" in out.stdout
        (killed if ok else survived).append(mid)
        print(f"{'KILLED' if ok else 'SURVIVED'}  {mid}  (exit {out.returncode}; {out.stdout.strip().splitlines()[-1] if out.stdout.strip() else ''})",
              flush=True)
    for f, h in originals.items():
        if sha(ROOT / f) != h:
            print(f"RESTORE FAILED for {f}")
            return 3
    print(f"{len(killed)} killed, {len(survived)} survived of {len(killed) + len(survived)} run "
          f"({len(MUTANTS)} defined): {survived}")
    return 0 if not survived else 1


if __name__ == "__main__":
    raise SystemExit(main())
