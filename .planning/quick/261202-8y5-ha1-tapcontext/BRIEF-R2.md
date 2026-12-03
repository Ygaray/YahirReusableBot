# Brief for the r2 review fold planner, r11 -> r12 (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) + HA-2 (registration proof), revision r11 at cd5546d (sealed at
00313bd8; the seal was removed by this step's plan-open). Plan review round 2 at 00313bd8 PASSED on both lanes
(codex RV-003448, claude RV-003449) with follow-ups only; on this strict bar every follow-up is fixed in the unit. The
triager triaged the 8 refs and the review lead ruled them (D-2868). You make ONE planner revision (r12) of
`261202-8y5-PLAN.md`. Plan only: NO library code, NO tests under `tests/`; probes, sketches and scripts under this task
dir only. Change nothing else: keep every other HA-1/HA-2 clause, row and MP as it is.

THE RULING (D-2868, the lead's words, verbatim): "fold all 8 strict refs in one pass per the triager's triage: F1 two-try
order row (_NameKey records exc_info, cut_after variant + MP); F3 over-claims stated as R10 asserts; F2 guide section 6
adds OOM 7/8/14 + docstring + N-70; codex F1 G3/G4 mutants with saved reds or reclassify as post-GREEN guards; F4 one
OOM14 sentence for BaseException from hub-run app code, item 2 says Exceptions (catch not widened); F5 HA-2
_type_name/_class_name reuse str.__str__ + J12 red-first; F6 OOM9 reason. One checker pass (D-2861), triager item check,
accept; no r3. -- triager rec; no recurrence call: F1 row gap on D-2859's order, F5 applies the r11 rule to HA-2, F4
wording under OOM14 (D-345)"
(Plan line numbers in the inputs are lines at 00313bd8, i.e. the r11 plan.)

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`; in this task dir: `review-r2/` (THE INPUTS: `triage-plan-r2.md`,
   `verdict-plan-r2-claude.md`, `verdict-plan-r2-codex.md`), `261202-8y5-PLAN.md` (r11), `PLAN-CHECK.md`,
   `PLAN-CHECK-ic1.md`, `BRIEF-IC.md` and `BRIEF-C1.md` (their red-run, script and size rules still apply),
   `BRIEF-R1.md`, `REVIEW-r1.md`, `BRIEF-B1.md` (Q2 literal-cell rule), the four scripts + `expand-cells.py`,
   `red-probes/` (`tap_sketch.py`, `ha1_harness.py`, `test_ha1_probe.py`, `test_ha2_probe.py`, `boundary_probe.py`,
   `proof_sketch.py`, `runs/` ...), `review-ic-r10/` (incl. `model/model.py`), `check-inputs.txt`;
   `/home/user/YahirReusableBot-cloud/.planning/cloud/STEP-REPORT-hub-ha1.md` section "## Item-check fold (r11)".
3. The room's red-run checker (READ-ONLY): `/home/user/yahir-rig/docs/triage/precheck-redruns.py` at yahir-rig master
   e6bac18 (it carries the T-6620 crash rule and D-2862's listed-row selection; run `--help`). Export
   `YAHIR_RIG=/home/user/yahir-rig` before every plan script.

## THE FOLD (exactly the 8 refs in the triage table, 7 fixes; nothing else changes)
1. RV-003449/F1: pin the cut-before-walk ORDER against a two-try build. `_NameKey.__eq__` (probe) also records
   `sys.exc_info()[2]` (None on the contract). A `cut_after` sketch variant (walk first, cut second, in two separate
   `try`s) saved red for its OWN assertion reason (the recorded exc_info traceback, not an import/unrelated failure),
   as a P row with its saved run under `red-probes/runs/`. One MP (next free number, MP47) with its own reason pattern.
2. RV-003449/F3: restate the two over-claiming sentences (r11 :205-206 "reaches no hub frame via `_detach`" and truth
   :34 "before app code runs again") as the property the rows check: no discord object, nothing reaches `_attempt`'s
   frame (what R10 asserts); the cut runs before the walk, the walk itself may run app code.
3. RV-003449/F2 + RV-003448/F2 (one fix): EXTENSION-GUIDE section 6 (Task 3, r11 :518) copies Out of model 1-14 (or
   adds 7, 8 and 14) so item 3's pointer to 14 resolves and the CHANGELOG's "exact exclusions" claim (:825) is true;
   say what the slots.py module docstring holds (Out-of-model header :751 vs Task 2 checklist :509: make them agree);
   reword N-70 to the r10 order ("cuts the three links, then clears the finished hub frames").
4. RV-003448/F1: G3/G4 either get assertion-specific sketch mutants with saved red runs, or are reclassified as
   post-GREEN guards and taken out of Task 1's red-first set. Say which in the Rows table, and keep every place that
   counts or describes Task 1's red-first set consistent (:642-651, :677-678, PG3/PG4 :636-637).
   Recommendation (your call): reclassify as post-GREEN guards if a sketch mutant would only re-test the kit's
   existing gate rather than new HA-1 code; otherwise add mutants.
5. RV-003449/F4: one general sentence putting a BaseException raised from app code the hub runs (the frame check's
   `__eq__`, a log processor called in `_labels_result`) under Out of model 14. Do NOT widen any catch (cancellation
   must propagate). Fix item 2's ":765 a raising one stops in `_quiet_log`" to say Exceptions. Any claim you touch
   ("whatever the app's value" :33/:222) must keep saying how it holds by construction and under which threat model.
6. RV-003449/F5: HA-2's `_type_name` / `_class_name` reuse `_name_of`'s `str.__str__` copy (in
   `red-probes/proof_sketch.py` and in the plan's HA-2 design / anchors / Task checklist), plus a J12 case where both
   names (the filed view class and the exception class its `__format__` raises) are str subclasses, red-first: a sketch
   variant without the copy saved red for its OWN reason (the new case's assertion), as a P row with its saved run. One
   MP if the existing pattern gives every red-first fix one (follow the plan's own convention; MP48 next).
7. RV-003449/F6: fix Out of model 9's stated reason only (scanning `type(item).__mro__` dicts via type's own descriptors
   needs no class code, so the reason is not "a report would read through it"; give the true reason the plan names
   these classes instead). F4 r1 stays closed.
No new rule, trigger or list of further cases (D-2859, D-2868). Update anchors (anchor-sweep rows), row/MP counts,
totals, Sizing, "Scripts at this head" and the revision log (r12: each ref -> what changed; "detail: review-r2/ + this
log"). Strict bar: every behavioural fix is red-first, with a row (sketch variant) that is red without it.

## Safety claims (D-2861 (b), D-345)
Every safety claim you touch keeps saying how it is built by construction and under which threat model (Out of model
list); add no claim without both.

## Model check
Re-run the lead's model on your r12 sketch:
`python3 -I review-ic-r10/model/model.py <dir holding a copy of your r12 tap_sketch.py>`
Expect still 0 real walker hits (the `f_locals[frame].f_locals[kit]` hit is the model's stub artifact, as in
`review-ic-r10/model/run-fix.txt`). Ideally the output still equals `run-fix.txt`. Report the output.

## Red runs
Run from the hub checkout with `uv run --frozen pytest ...` exactly as the cell says; save under `red-probes/runs/`
(header `$ <cell's exact command>`, `exit: N` trailer, as the existing files); literal probe rows (no macros) quoting
each first failure text. If probe line numbers move, re-save the affected runs so each row's quoted text equals its
saved first `E` line (as r8-r11 did). Record the full HA-1 probe file's totals before and after (r11 saved: 431 cases,
161 failed, 270 passed; `-k contract` 156 passed) and the HA-2 probe file's (r11: 23 failed, 38 passed). Add
boundary_probe cells only if a variant needs one; re-run `boundary_probe.py` (contract exit 0).

## Size
The plan is 197,068 bytes. This fold adds a few rows and a guide list; a growth of ~3-5 KB is fine; trim only text this
fold touches. Do not condense other text.

## Scripts must, at your head, exit as before
With `export YAHIR_RIG=/home/user/yahir-rig`: `anchor-sweep.sh` (plan mode) exit 0; `--build` still failing (by design,
report count); `change-list.sh` exit 0; `selftest.sh` exit 0; `redruns.sh check '^P'` exit 0; the room's
`cd /home/user/YahirReusableBot-cloud && python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
exit 0 (report output); and its redruns check mode if it has one (see `--help`; report exit + output);
`boundary_probe.py` exit 0 on contract. Replace `check-inputs.txt` with this head's outputs.

## Wording rule (S-489)
Phrase all security text as verification, never attack wording. Grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword any hit, ids/variant names too.

## Rules
Synthetic data only. No credentials, no network beyond what `uv run --frozen` already has cached, no Discord. Modify
nothing outside this task dir (do not edit `review-r2/` or `review-ic-r10/`). Do not commit; the orchestrator commits.
Never stop to ask: decide. Return: a short summary (plan lines/bytes; each ref -> plan lines at r12, rows, MP, variant,
saved red-run file and its first failure line; which way G3/G4 went; model.py output on r12; all script exit codes and
last lines; probe totals before/after; size/hours; any doubt).
