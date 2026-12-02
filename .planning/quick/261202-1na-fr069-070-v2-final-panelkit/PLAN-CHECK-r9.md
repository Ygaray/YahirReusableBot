**VERDICT: PASSED: 0 BLOCKER, 0 WARNING, 2 INFO**

# PLAN-CHECK round 9 (review r1 fold c)

This round covers quick 261202-1na on branch cloud/hub-fix-fr069-070-v2 at head b6fe1d5. The scope is `git diff 7659472..b6fe1d5`, which touches six files: the plan, check-inputs.txt, the two probes test_r3_routes_probe.py and test_v2_pending_probe.py, and their two saved output extracts. I also re-read the whole plan to look for regressions.

I am a fresh gsd-plan-checker (opus, run as a general-purpose agent) and made no changes to the repository. Scratch work was kept under /tmp/claude-0/checker9. I removed it afterwards, along with the worktree, and pruned. `git worktree list` shows only the main tree, and `git status` is clean. The library and tests/ at HEAD are identical to e1513f5: `git diff --stat e1513f5..HEAD -- yahir_reusable_bot tests` is empty.

## Script results (re-run, YAHIR_RIG=/home/user/yahir-rig)

| check | result | expected |
|---|---|---|
| anchor-sweep.sh (plan mode) | exit 0, `# 141 sed rows, 0 failing; mode: plan (base e1513f50c + mandated lines)` | 0 |
| anchor-sweep.sh --build (unbuilt head) | exit 1, `# 141 sed rows, 97 failing`. That is 47 rows reported as ANCHOR (the new rows), plus the 50 replaced rows: 48 with "base line still present x1" and 2 with "x2" | must fail |
| simulated correct build: a detached e1513f5 worktree with all 92 Mandated lines added over 12 files, the 49 distinct replaced OLD lines deleted (50 lines removed), then `--build <worktree>` | exit 0, `# 141 sed rows, 0 failing; mode: --build (real files)`. The guide in the worktree now carries `MagicMock(spec_set=PanelKit)` on the X-14 line | 0 |
| change-list.sh | exit 0, `# 17 files covered, 0 omission(s)` | 0 |
| selftest.sh (default REV = HEAD b6fe1d5) | exit 0, 48 `ok` lines, `# selftest: every planted failure caught, every control clean` | 0 |
| `precheck-redruns.py check <plan> --json` | exit 0, `{"q2": [], "rows": 53, "build": 53}` | 0 |
| redruns.sh check | exit 1, `# 53 red row(s), 21 guard row(s) selected, 74 failing` | fails while unbuilt |
| redruns.sh check with YAHIR_RIG unset | exit 2 | 2 |
| redruns.sh list | 73 distinct files | 73 |
| test_r3_routes_probe.py, copied into tests/ of a fresh e1513f5 worktree | `7 failed` | 7 failed |
| test_v2_pending_probe.py, same worktree, `-rA` | `441 failed, 25 passed` | 441 failed, 25 passed |

Checks of the saved extracts against these runs:
- **r3-probe-output-e1513f5.txt:** I cut my run with the recipe check-inputs §9 records (the `E` lines without blank or `assert [` lines, the `[error` lines, the `FAILED` ids and the summary). The result has 25 lines and is identical to the saved file, apart from timestamps and durations.
- **R2's citation of line 5 holds word for word:** `AssertionError: non-operator reached an unlisted View's item filed through an overridden walk_children: hits=[222]`.
- **R3's citation of line 8 holds word for word:** `AssertionError: non-operator reached an unlisted View's item via an instance walk_children patch: hits=[222]`.
- **pending-probe-output-e1513f5.txt (295 lines):**
  - All 23 row headers have the same FAILED/PASSED counts as my run, totalling 441 and 25.
  - Every test id the file names has the same outcome in my run.
  - The four R3 `reason:` lines match my run's `E` lines, and my run has exactly 4 such lines.
  - The fold's diff of this file changes only the date, path and command lines (2, 3, 5) and the four R3 reasons.
  - Six other `reason:` lines do not match my run character for character. Each is a display annotation such as `(e.g. [...])` or a random `view-arm-<hex>` task name. The fold did not touch them.

The counts agree:
- 141 anchors: 44 kept, 47 new, 50 replaced.
- 92 Mandated lines over 12 files.
- 53 red-first rows and 21 guards.
- The plan is 1014 lines and 228998 bytes, which matches Sizing.

## R8 closure

| item | status | evidence |
|---|---|---|
| R8-01 WARNING (S-489: the probe wording kept as is) | **CLOSED** | The test name at r3 probe l.58 is now `test_r3_codex_walk_children_override_hides_an_unlisted_views_items`. The messages at l.80, l.99 and pending l.134 now read "non-operator reached an unlisted View's item ...". The two extracts were cut again in the same shape, and my run reproduces them. The R2 and R3 cells quote lines 5 and 8 word for word. Task 1 (b) now says "moved probe messages and test names use neutral wording, S-489". The fold c log records that this replaces fold b's decision to keep the old wording. The S-489 word grep over D, leaving out review-r1/* and PLAN-CHECK*.md, finds only plan l.353, 406, 569, 824, 987-988 and 1007-1008, plus check-inputs l.358: all inherited e1513f5 identifiers or log entries naming that accepted exception. No file under red-probes/ has a hit. |
| R8-02 INFO (unqualified "is refused") | **CLOSED** (small leftover, R9-02 INFO) | l.170 and the l.846 threat-model row now add "(at the doors and hub binds; Out of model 3)". l.232 is unchanged, which R8-02 allowed. |
| R8-03 INFO (`spec_set=` missing from the grep) | **CLOSED** (a related gap, R9-01 INFO) | Change 12 (l.463), change 16 (l.467), Task 3 (l.284) and the X-14 Mandated line (l.772) now all name `spec_set=`. The grep is now `spec(_set)?=Panel(Kit\|CloneView)\|create_autospec\(Panel(Kit\|CloneView)`; on a fixture it matches `spec=PanelKit`, `spec_set=PanelCloneView` and `create_autospec(PanelKit, ...)`. The X-14 anchor still matches: ok in plan mode and in the simulated build. |

## Issues

### R9-01 INFO: the pre-tag consumer grep misses module-qualified and spaced spellings
- dimension: claude_md_compliance (ECOSYSTEM §3 ripple)
- required_property: the pre-tag check finds every test double of PanelKit or PanelCloneView in a consumer's tests that the exact types now refuse.
- evidence: on a fixture the grep does not match `MagicMock(spec=panelkit.PanelKit)`, `spec=yahir_reusable_bot.discord.panelkit.PanelKit` or `MagicMock(spec = PanelKit)`. It matches `spec=PanelKitX` (harmless false positive). Impact is small: a missed double fails loudly with `TypeError` when the consumer's tests run during the repin, so nothing ships silently.
- fix_hint (non-binding): `(spec(_set)?\s*=\s*|create_autospec\(\s*)([A-Za-z_][\w.]*\.)?Panel(Kit|CloneView)\b`, or add "a double that the grep misses fails with TypeError in the repin's test run" to change 16.

### R9-02 INFO: the qualifier on the l.846 threat-model row is narrower than its own mitigation list
- dimension: verification_derivation
- required_property: a row's scope qualifier agrees with the mitigations it lists.
- evidence: l.846 reads "exact types (at the doors and hub binds; Out of model 3): `_require_panelkit`, `_bindable` (view and owner), `_assert_registrable` (view and owner), `PanelCloneView.__init__`". `_assert_registrable` is the registration point, which the qualifier leaves out. The row claims less than the plan delivers, so it does not repeat the R7-02 overclaim.
- fix_hint (non-binding): "(at the doors and hub binds; at the registration point when the class keeps the hub's hook; Out of model 3)".

## Other checks (no finding)
- Whole-plan structure: frontmatter (`requirements: [FR-069, FR-070]`, decisions including D-2815) unchanged; the three tasks each still have files, action, verify and done.
- Change 12 (l.463): the fold c edit adds only `MagicMock(spec_set=PanelKit)`; the R7-02 narrowing is intact.
- Mandated code: no Mandated code line changed (only the EXTENSION-GUIDE X-14 line), so the round 8 pyright result (13 diagnostics, 1 NEW: the known reporting.py one) still holds.
- check-inputs.txt §9 and §10 accurately record the probe runs, the extract recipe and the S-489 grep with each remaining hit's justification.
- Revision log: the fold c entry is accurate; every checked claim reproduced.
- Sizing: line count updated; estimate stays 10-12.5 h (the fold adds no build work).

## Estimate
Plan: 10-12.5 h. Checker: **10.5-13 h**, driven by 73 `save` runs, 22 mutation worktrees, and writing each R row's messages to hit its marker. R9-01 and R9-02 together are under 0.1 h if taken up.
