# Brief for the HA-1 + HA-2 plan checker, B1F-01 fold round (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus HA-2
(registration proof), at revision r7. Round b1 (`PLAN-CHECK-b1.md`) found 1 BLOCKER (B1F-01) + 3 INFO in r6; r7 folds
them (assignment: `BRIEF-B1F.md`). You are a FRESH checker: judge the plan on its own; read earlier PLAN-CHECK files
only to see whether their items are closed.

Inputs: `BRIEF.md`, `BRIEF-HA2.md`, `BRIEF-B1.md`, `BRIEF-B1F.md`, `hub-ask-HA-2.md`, `CHECKER-BRIEF.md` (HA-1 items
1-7 still apply), `CHECKER-BRIEF-HA2.md` (items A-G still apply), `CHECKER-BRIEF-B1.md` (B1/Q2/Q1/OOM10 still apply),
`PLAN-CHECK-r1..r3.md`, `PLAN-CHECK-f1.md`, `PLAN-CHECK-f2.md`, `PLAN-CHECK-b1.md`, the scripts, `red-probes/`,
`check-inputs.txt`. Hub code: `yahir_reusable_bot/discord/`; v2 plan
`.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md`. The r7 diff:
`git diff 0d24479 3a42787 -- .planning/quick/261202-8y5-ha1-tapcontext/` (r6 + b1 at 0d24479; r7 at 3a42787).

## Verify, at minimum
B1F-01. `_run_tap` reads `token = tap._token` once before awaiting on_tap and pops by that local int; N-122, the
   Mandated block, Design and Task 2 agree. Actually probe the contract sketch from app-code position: an unhashable
   `_token` written by on_tap, and a rewrite-then-restore, leave `_TAP_STATE` empty, no app-recorded exception reaches a
   discord object, a late `ack` raises the closed `TapError` and makes no call. Check EVERY other read of `tap._token`
   in the plan and sketch (`_open_tap`, `_state_of`, the methods, labels, close): none may let an app-written value run
   app code in a hub frame whose callers hold discord objects, reach a discord object, or leave state behind.
   The new H9 case `token-rewritten` (both variants) is green on the contract and red on the sketch variant reverting
   the fix for its own reason (re-run it with the cell's exact command and compare to the saved file); an MP reverts
   the fix in the build and names the row with its own reason.
B1F-02. MP30 / MP31 carry their own reason patterns.
B1F-03. The sketch's `ack` / `finish` have no keyword defaults, matching N-4/N-5.
B1F-04. Plan size <= ~185,000 bytes; nothing outside the fold trimmed.
X. Nothing else changed: every other HA-1/HA-2 clause, row and MP is kept; totals, Sizing and revision log consistent.
S. Run yourself (from /home/user/YahirReusableBot-cloud): `anchor-sweep.sh` (plan mode exit 0; `--build` still
   failing), `change-list.sh` (exit 0), `selftest.sh` (exit 0), `redruns.sh check '^P'` (exit 0),
   `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
   (exit 0); re-run a sample of probe rows (every new or re-saved one) and compare to the saved output.
W. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive);
   a prose hit in the planner's files is a WARNING (the briefs and PLAN-CHECK files quote the rule itself).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id (B2-NN), plan
location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-b2.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Scratch probes go under /tmp only. Do not edit the plan or any other file. No network, no commits.
