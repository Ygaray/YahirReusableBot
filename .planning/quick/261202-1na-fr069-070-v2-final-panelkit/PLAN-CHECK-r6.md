# PLAN-CHECK round 6 — quick 261202-1na, scope = the round 5 fold (40ab456..34556c0)

Checker: fresh gsd-plan-checker method (agents/gsd-plan-checker.md), run as a general-purpose agent, model **opus**.
106,599 tokens, 28 tool uses, 241 s. Planning only: no repository edits.

**VERDICT: PASSED** (0 BLOCKER, 0 WARNING, 5 INFO)

## Re-run by the checker
- anchor-sweep.sh plan mode: exit 0, `# 120 sed rows, 0 failing`.
- anchor-sweep.sh --build on the unbuilt head: exit 1, `# 120 sed rows, 76 failing` (29 new + 47 replaced).
- Simulated correct build (e1513f5 worktree + 71 Mandated lines over 12 files, 46 distinct replaced OLD lines removed), --build: exit 0, 120/120; worktree removed.
- change-list.sh: exit 0, `# 17 files covered, 0 omission(s)` (54 names).
- selftest.sh: exit 0, 40 ok; afterwards `git worktree list` shows only the main tree, `git status` clean.
- precheck-redruns.py check --json: exit 0, `{"q2": [], "rows": 47, "build": 47}` (guard table ignored, as intended).
- redruns.sh check: exit 1, `# 47 red row(s), 19 guard row(s) selected, 66 failing` (all "no saved file": every row is read).
- redruns.sh check '^R': exit 1, `# 29 red row(s), 19 guard row(s) selected, 48 failing`.
- redruns.sh list: exit 0, 65 distinct files (46 red, 19 guard); R29 reuses R5's file, identical CMD.
- check-inputs.txt matches the checker's own runs.

## Round 5 items
- **W-1 CLOSED.** `redruns.sh check` drops the selected rows' `build` tag in a derived copy and runs precheck on it
  (header = cell, exit N != 0, assertion marker); guards need `exit: 0` + a clean `N passed`. Task 1 done = `check '^R'`,
  Tasks 2/3 = `check`. Non-vacuous: fails on this head; selftest part 4 catches exit-0 red, crash, requoted header, guard
  exit 1. All 19 green-predicted rows are in the guard table. R48 is a guard. R49's red is honest: Task 1 (e) asserts the
  unmutated control clean first, which fails at e1513f5 (same reason as R43's scratch-copy row) before the anchor precondition.
- **W-2 CLOSED.** R52 (2 params) checks `__final__` and the AST decorator on both classes; mapped to change 15 and in Change scope.
- **I-1..I-6 CLOSED.** Verbatim-keep rule in Tasks 1-3; whole-line wording; CMD as one argument (selftest plant);
  two-commit order and red-runs in `<files>`; `$YAHIR_RIG` (default `$HOME/yahir-rig`) + `uv sync --frozen` per worktree;
  unparsed map row fails (selftest plant).

## New issues (all INFO; advisory for the executor or a later revision)
- **N-1** R49's cell and the round 5 log say "R43's 10 violations"; under the scoped rule 4a R43's cell says 7
  (R41's 6 + `panelkit._bindable missing`). Marker unaffected. Write "R43's 7 (scoped) violations".
- **N-2** Sizing is stale: 48 R-row saves / 47 distinct files (not 47 / 46); the line names both 6.75-8.75 h and 7-9 h;
  plan length is 780, not "about 785".
- **N-3** precheck's ASSERT regex matches `\bfailed\b`, so any pytest failure counts as red; the predicted-reason match
  stays a manual review check (Task 1 done, RED-OUTPUT §1); a saved guard file does not record its tree. Say "non-zero
  with a pytest failure, not a collection crash".
- **N-4** In the cloud session `HOME=/root`, so the default `$HOME/yahir-rig` misses the clone; redruns.sh fails closed
  (exit 2). Only Task 3 says to set YAHIR_RIG: add `export YAHIR_RIG` to Task 1's save loop.
- **N-5** R48 green at e1513f5 is derived, not probed (new-site-through-imported-`_bindable` depends on how the guard
  resolves `_bindable` when panelkit lacks it); if wrong, `check '^R'` fails closed in Task 1 and the row is reclassified there.

## Size and estimate
780 lines, 172 KB (~43k tokens), 3 tasks, 66 test rows (47 red-first, 19 guard). Checker estimate 7.5-10 h vs the plan's 7-9 h
(mostly ~65 worktree `save` runs, each needing `uv sync`).
