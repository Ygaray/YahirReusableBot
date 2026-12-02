# PLAN-CHECK round 5 — quick 261202-1na, scope = the §B fold (4caed80..5159a4a)

Checker: fresh gsd-plan-checker method (agents/gsd-plan-checker.md), run as a general-purpose agent, model **opus**.
213,343 tokens, 54 tool uses, 549 s. Planning only: no repository edits.

**VERDICT: ISSUES FOUND (0 BLOCKER, 2 WARNING, 6 INFO)**

## Re-run by the checker
- anchor-sweep.sh plan mode: exit 0, 120 sed rows, 0 failing.
- anchor-sweep.sh --build on the unbuilt head: exit 1, 76 failing, exactly the 29 new + 47 replaced rows; no kept row fails.
- Simulated correct build (BASE + Mandated lines, every replaced OLD line removed), --build: exit 0, 120/120.
- Own cross-check: 71 Mandated lines / 12 files; each new or replaced row maps to exactly one Mandated line; no kept line
  is mandated; kinds 44/29/47 match Sizing; every replaced OLD is at BASE; shared replacement lines are removed by a correct build.
- change-list.sh: exit 0 (54 names, 17 files hit, 24 scope paths, 0 omissions). selftest.sh: exit 0, 28 ok, worktree removed.
- precheck-redruns.py check --json: exit 0, q2 [], 65 rows, 65 build. Every `-k` selects the intended tests; R29 reuses R5's.
- n4 trace re-run on discord.py 2.7.1: `AttributeError: 'View' object has no attribute 'custom_id'`, `_views`/`_modals` empty.
- n1 grep re-run: `grep -rnw "owner\|_owner" discord/ui/` is empty.

## Gating items
- **B1: CLOSED.** Sed + target per row; Mandated blocks parsed from the plan; plan mode = BASE + lines BASE lacks, one
  changed line per sed; --build reads the real file; OLD-gone check proven by the A-3 plant; deleted-name rows target the
  replacement (simulation). Mandated lines agree with Task 2, Design, Test rows and Task 3 (texts, indentation, placement;
  X-6..X-11 are verbatim Out of model lines).
- **B2: CLOSED mechanically.** Cells in `CMD` -> `PATH` build format, probe reason moved, MP split keeps every MP verbatim,
  Tasks 1/2 say how files are written. The green-guard note is not fully honest (W-1).

## Notes n1-n4: all four folds correct (n4 traced).

## Warnings
- **W-1 [verification_derivation].** Task 3 done's `precheck-redruns.py check <PLAN>` passes whatever red-runs/ holds
  (a `build` cell's file is not read), so the criterion is vacuous. R48 is expected to exit 0 at e1513f5 + Task 1 (like R44)
  but is listed as "red by construction"; R49 will exit non-zero on its `mutant anchor drifted` precondition, not on the claim.
  Fix hint: drop the `build` tag on red-first R rows for the Task 3 check (or state the criterion as "every red-first
  R*.txt ends `exit: N`, N≠0, with its predicted assertion"); move R48 to the green guards; mark R49's red as a precondition failure.
- **W-2 [requirement_coverage].** `@typing.final` (change 15) has no Mandated line, no row and no test; A-7/A-11 anchor
  only the class line (two identical decorator lines cannot be single-line anchors). Fix hint: an R14-style row asserting
  `PanelKit.__final__ is True and PanelCloneView.__final__ is True`.

## Info
- **I-1** Kept rows G-3, G-4, G-12, C-5, X-1, X-2, X-4, T-1, A-1 anchor full, wrap-dependent first lines of paragraphs
  Tasks 2/3 rewrite; a rewrap fails --build (fails closed). Say "kept lines stay verbatim" in Tasks 2/3 or use prefix addresses.
- **I-2** The OLD-gone check is whole-line equality; a deleted name on another line (a docstring) passes. Narrow the
  wording or add a whole-word grep of deleted names in --build.
- **I-3** `save` writes `shlex.join(cmd)` for multi-argument CMD, so `-k "a or b"` (R19, R20, R23, R35, R43, R44) is saved
  as `-k 'a or b'`; pass CMD as ONE quoted argument after `--`.
- **I-4** Task 1 needs its tests commit before the saves (worktree = e1513f5 + this commit) but asks for one commit; say amend
  or a second commit. Add red-runs/MP*.txt to Task 2's `<files>`.
- **I-5** `<yahir-rig>` is a placeholder (the script is at yahir-rig docs/triage/precheck-redruns.py); each worktree's
  `uv run --frozen` needs a warm uv cache offline.
- **I-6** anchor-sweep.sh skips a map row whose sed cell does not parse; fail on a `| X-n |` row with no sed.

## Size and estimate
765 lines (about 41k tokens), 3 tasks. 46 distinct R save runs, not 47 (R29 reuses R5). Checker estimate 7.5-10 h vs the plan's 6.75-8.75 h.
