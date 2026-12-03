# Brief for the HA-1 + HA-2 plan checker, B2-01 fold round b3 (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus HA-2
(registration proof), at revision r8. Round b2 (`PLAN-CHECK-b2.md`) found 0 BLOCKER, 1 WARNING (B2-01) + 1 INFO (B2-02)
in r7; r8 folds them (assignment: `BRIEF-B2.md`). You are a FRESH checker: judge the plan on its own; read earlier
PLAN-CHECK files only to see whether their items are closed.

Inputs: `BRIEF.md`, `BRIEF-HA2.md`, `BRIEF-B1.md`, `BRIEF-B1F.md`, `BRIEF-B2.md`, `hub-ask-HA-2.md`, `CHECKER-BRIEF.md`
(HA-1 items 1-7 still apply), `CHECKER-BRIEF-HA2.md` (items A-G still apply), `CHECKER-BRIEF-B1.md` and
`CHECKER-BRIEF-B1F.md` (their items still apply), `PLAN-CHECK-r1..r3.md`, `PLAN-CHECK-f1.md`, `PLAN-CHECK-f2.md`,
`PLAN-CHECK-b1.md`, `PLAN-CHECK-b2.md`, the scripts, `red-probes/`, `check-inputs.txt`. Hub code:
`yahir_reusable_bot/discord/`; v2 plan `.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md`.
The r8 diff: `git diff 52eca2e R8SHA -- .planning/quick/261202-8y5-ha1-tapcontext/` (R8SHA = the commit whose subject
starts `plan(quick-261202-8y5): revision r8`; find it with `git log --oneline`).

## Verify, at minimum
B2-01. `_state_of` reads the slot so an unset slot yields None (closed TapError), and keeps its exact-type,
   `type(token) is int` and `dict.get` guards. Actually probe the contract sketch from app-code position: `del
   tap._token` in on_tap and `object.__new__(TapContext)` make `ack` / `finish` / `reply_ephemeral` raise the closed
   TapError, no fake call, no entry left, no walker hit. The new case is green on the contract and red on its sketch
   variant for its own reason (re-run with the cell's exact command; compare to the saved file); an MP reverts the guard
   in the build and names the row with its own reason. The r7 revision-log line is corrected.
SWEEP. For every hub entry point that receives a TapContext (the three methods, labels' args, `_run_tap`, the
   properties, any other): rewrite / delete / never-set `_token` (and `_user_id` / `_message_id` where read),
   `object.__new__`, a subclass instance. Each gives the one text-only TapError or is already rowed. Probe any cell you
   doubt.
B2-02. `token-rewritten`'s two variants each have their own saved red run on `pop_by_slot`, and MP32 / PH9b follow.
SIZE. Plan size <= ~185,000 bytes; nothing outside the fold trimmed.
X. Nothing else changed: every other HA-1/HA-2 clause, row and MP is kept; totals, Sizing and revision log consistent.
S. Run yourself (from /home/user/YahirReusableBot-cloud): `anchor-sweep.sh` (plan mode exit 0; `--build` still
   failing), `change-list.sh` (exit 0), `selftest.sh` (exit 0), `redruns.sh check '^P'` (exit 0),
   `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
   (exit 0); re-run every new or re-saved probe row and compare to the saved output.
W. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive);
   a prose hit in the planner's files is a WARNING (the briefs and PLAN-CHECK files quote the rule itself).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id (B3-NN), plan
location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-b3.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Scratch probes go under /tmp only. Do not edit the plan or any other file. No network, no commits.
