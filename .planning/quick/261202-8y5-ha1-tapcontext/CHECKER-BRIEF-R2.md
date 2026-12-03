# Brief for the HA-1 + HA-2 plan checker, r2 review fold round r2c1 (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus HA-2
(registration proof), at revision r12. Plan review round 2 at 00313bd8 (r11, sealed) PASSED on both lanes with
follow-ups only (`review-r2/verdict-plan-r2-codex.md` RV-003448, `review-r2/verdict-plan-r2-claude.md` RV-003449); the
triager triaged the 8 refs (`review-r2/triage-plan-r2.md`) and the review lead ruled them (D-2868). The planner's
assignment is `BRIEF-R2.md`. You are a FRESH checker: judge the plan on its own; read earlier PLAN-CHECK files only to
see whether their items are closed. This is the ONE checker pass (D-2861): there is no revise or re-check round after
you, so report every gap you find with an exact fix.

THE RULING (D-2868, the lead's words, verbatim): "fold all 8 strict refs in one pass per the triager's triage: F1 two-try
order row (_NameKey records exc_info, cut_after variant + MP); F3 over-claims stated as R10 asserts; F2 guide section 6
adds OOM 7/8/14 + docstring + N-70; codex F1 G3/G4 mutants with saved reds or reclassify as post-GREEN guards; F4 one
OOM14 sentence for BaseException from hub-run app code, item 2 says Exceptions (catch not widened); F5 HA-2
_type_name/_class_name reuse str.__str__ + J12 red-first; F6 OOM9 reason. One checker pass (D-2861), triager item check,
accept; no r3. -- triager rec; no recurrence call: F1 row gap on D-2859's order, F5 applies the r11 rule to HA-2, F4
wording under OOM14 (D-345)"
(Line numbers in the review inputs are r11 lines.)

Inputs: `review-r2/`, `BRIEF-R2.md`, `PLAN-CHECK-ic1.md`, `BRIEF-IC.md`, `BRIEF-C1.md`, `BRIEF-R1.md`, `REVIEW-r1.md`,
`BRIEF.md`, `BRIEF-HA2.md`, `BRIEF-B1.md`, `hub-ask-HA-2.md`, `CHECKER-BRIEF*.md` (their items still apply),
`PLAN-CHECK*.md`, the scripts, `red-probes/`, `review-ic-r10/`, `check-inputs.txt`. Hub code:
`yahir_reusable_bot/discord/`; discord.py 2.7.1 in the hub `.venv`. The r12 diff:
`git diff 00313bd8 R12SHA -- .planning/quick/261202-8y5-ha1-tapcontext/` (R12SHA = the commit whose subject starts
`plan(quick-261202-8y5): revision r12`; find it with `git log --oneline`).

## Verify, at minimum (the 7 fixes for the 8 refs)
1. RV-003449/F1: `_NameKey.__eq__` also records `sys.exc_info()[2]` (None on contract); a `cut_after` sketch variant
   (walk first, cut second, two `try`s) saved red for its OWN assertion reason (re-run its cell; compare to the saved
   file); one MP with its own reason pattern. Confirm the contract still passes the new assertion.
2. RV-003449/F3: r11 :205-206 and truth :34 now state the property the rows check (no discord object, nothing reaches
   `_attempt`'s frame; the walk may run app code), with no over-claim left.
3. RV-003449/F2 + RV-003448/F2: EXTENSION-GUIDE §6 (Task 3) carries Out of model items 1-14 (or adds 7, 8, 14) so item
   3's pointer to 14 resolves and the CHANGELOG "exact exclusions" claim holds; the slots.py module docstring content is
   stated consistently (Out-of-model header vs Task 2 checklist); N-70 reworded to the r10 order.
4. RV-003448/F1: G3/G4 either have assertion-specific sketch mutants with saved red runs, or are reclassified as
   post-GREEN guards and out of Task 1's red-first set; the Rows table says which, and every count/description of Task
   1's red-first set agrees.
5. RV-003449/F4: one general sentence putting a BaseException from app code the hub runs (frame check `__eq__`, a log
   processor in `_labels_result`) under Out of model 14; no catch widened (cancellation propagates); item 2 says
   Exceptions stop in `_quiet_log`.
6. RV-003449/F5: HA-2 `_type_name` / `_class_name` reuse the `str.__str__` copy in `red-probes/proof_sketch.py` and the
   plan; a J12 case with both names str subclasses; a sketch variant without the copy saved red for its OWN reason;
   MP if the plan's convention gives one.
7. RV-003449/F6: Out of model 9's reason fixed (only the reason).
X. Nothing else changed: no new rule, trigger or list of further cases (D-2859, D-2868); every other HA-1/HA-2 clause,
   row and MP kept (no condensing outside the fold); anchors, row/MP counts, totals, Sizing and revision log
   consistent; strict bar (each behavioural fix red-first). Safety claims touched still say how they hold by
   construction and under which threat model (D-2861 (b), D-345). Per D-2859 do not raise new findings that are only
   further instances of app code deliberately written against the boundary (Out of model 14); a step past the boundary
   that fails on an ordinary app value is still in scope.
M. Re-run the lead's model: `python3 -I review-ic-r10/model/model.py <dir with a copy of r12 tap_sketch.py>`; expect 0
   real walker hits (the `f_locals[frame].f_locals[kit]` hit is the stub artifact, as in `review-ic-r10/model/run-fix.txt`).
S. Run yourself (from /home/user/YahirReusableBot-cloud, with `export YAHIR_RIG=/home/user/yahir-rig`):
   `anchor-sweep.sh` (plan mode exit 0; `--build` still failing), `change-list.sh` (exit 0), `selftest.sh` (exit 0),
   `redruns.sh check '^P'` (exit 0),
   `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
   (exit 0; judge any hit on its merits), `boundary_probe.py` (exit 0 on contract); the full HA-1 and HA-2 probe file
   totals vs the plan's stated totals; re-run every new or re-saved probe row and compare to the saved output.
W. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak`
   (case-insensitive); a prose hit in the planner's files is a WARNING (briefs, REVIEW-r1.md, review-r2, review-ic-r10
   and PLAN-CHECK files quote the rule or reviewers' text).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id (R2C1-NN),
plan location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-r2c1.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Scratch probes go under /tmp only. Do not edit the plan or any other file. No network, no commits.
