# Brief for the HA-1 + HA-2 plan checker, item-check fold round ic1 (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus HA-2
(registration proof), at revision r11. The review lead's item check of e5edeab (r10 + c2 seal;
`review-ic-r10/itemcheck-e5edeabb.md`, model files in `review-ic-r10/model/`) found NOT CLEAR on text only: two inputs
of the F1 class (plants A and B). The lead ruled a small patch; the planner's assignment is `BRIEF-IC.md`. You are a
FRESH checker: judge the plan on its own; read earlier PLAN-CHECK files only to see whether their items are closed.

THE RULING (the lead's words, verbatim): "Take the 2-line fix so the claims at :189/:196 and :33/:219 are true as
written: str.__str__(...) in _name_of, and tb = None before the walk in _detach. Add R9/R10 params with red sketch
variants and one MP each (A: an exception class whose __name__ is a str subclass; B: _NameKey with a recorded __eq__
raise reaching state.interaction via tb). OOM3: say a BaseException from formatting is OOM14. Nit :637 'the row's own'
wording. No new rule or trigger (D-2859)." (Line numbers are r10 lines.)

Inputs: `review-ic-r10/`, `BRIEF-IC.md`, `PLAN-CHECK-c1.md`, `PLAN-CHECK-c2.md`, `BRIEF-C1.md`, `BRIEF-R1.md`,
`REVIEW-r1.md`, `BRIEF.md`, `BRIEF-HA2.md`, `BRIEF-B1.md`, `hub-ask-HA-2.md`, `CHECKER-BRIEF*.md` (their items still
apply), `PLAN-CHECK*.md`, the scripts, `red-probes/`, `check-inputs.txt`. Hub code: `yahir_reusable_bot/discord/`;
discord.py 2.7.1 in the hub `.venv`. The r11 diff: `git diff 3fc8e0b R11SHA -- .planning/quick/261202-8y5-ha1-tapcontext/`
(R11SHA = the commit whose subject starts `plan(quick-261202-8y5): revision r11`; find it with `git log --oneline`).

## Verify, at minimum (the five fold items)
1. The 2-line fix in the plan (Design, truths :33/:34, Runtime guarantee, N-rows / sed + Mandated lines for `_name_of`
   and `_detach`, Task 2 checklist, T-HA1-07) and in the contract sketch `red-probes/tap_sketch.py`: `_name_of`
   returns `str.__str__(...)` of type's getter; `_detach` sets `tb = None` after reading `tb.tb_next`, before the walk.
   The claims "runs no app method" / "whatever the app's value" now hold as written. Re-run the lead's model:
   `python3 -I review-ic-r10/model/model.py <dir with a copy of r11 tap_sketch.py>`; expect 0 hits for plant A and no
   `f_locals[tb]` hit for plant B (the `f_locals[frame].f_locals[kit]` hit is the model's stub artifact, as in
   `review-ic-r10/model/run-fix.txt`). Also probe plants A and B yourself from app-code position in the real probe
   harness.
2. Plant A: R9/R10 param (exception class whose `__name__` is a str subclass with raising, recording methods); a
   sketch variant without the copy, saved red for its OWN reason (re-run its cell; compare to the saved file); one MP
   removing the copy, own reason pattern.
3. Plant B: R10 param (C1-01's `_NameKey` plus a recorded `__eq__` raise); a sketch variant without `tb = None`, saved
   red for its OWN reason; one MP removing it, own reason pattern.
4. Out of model 3: one sentence saying a BaseException from formatting is covered by Out of model 14.
5. The r10 :637-638 "the row's own" wording is fixed.
X. Nothing else changed: no new rule, trigger or list of further cases (D-2859); every other HA-1/HA-2 clause, row and
   MP kept (no condensing outside the fold); anchors, row/MP counts, totals, Sizing and revision log consistent; strict
   bar (each fix red-first). Per D-2859 do not raise new findings that are only further instances of app code
   deliberately written against the boundary (Out of model 14); a step past the boundary that fails on an ordinary app
   value is still in scope.
S. Run yourself (from /home/user/YahirReusableBot-cloud): `anchor-sweep.sh` (plan mode exit 0; `--build` still
   failing), `change-list.sh` (exit 0), `selftest.sh` (exit 0), `redruns.sh check '^P'` (exit 0),
   `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
   (item-check note 6: the current precheck may report PR7, PR7b, PH8b, PH9b as crashes, a false positive of its
   captured-output scan; judge any hit on its merits and say whether it is that one), `boundary_probe.py` (exit 0 on
   contract); the full probe file totals vs the plan's stated totals; re-run every new or re-saved probe row and
   compare to the saved output.
W. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak`
   (case-insensitive); a prose hit in the planner's files is a WARNING (briefs, REVIEW-r1.md, review-ic-r10 and
   PLAN-CHECK files quote the rule or the lead's text).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id (IC1-NN),
plan location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-ic1.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Scratch probes go under /tmp only. Do not edit the plan or any other file. No network, no commits.
