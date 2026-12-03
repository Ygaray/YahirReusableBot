# Brief for the item-check fold planner, r12 -> r13 (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) + HA-2 (registration proof), revision r12 at efc4e15 (head
8906ad43, NOT sealed: its one checker pass r2c1 had 3 WARNING). The triager item-checked r12
(`review-ic-r12/itemcheck-8906ad43.md`: 5 refs FIXED, 3 PARTLY, only through the three checker leftovers, all true).
The review lead ruled one small fold. You make ONE planner revision (r13) of `261202-8y5-PLAN.md`. Plan only: NO
library code, NO tests under `tests/`; probes, sketches and scripts under this task dir only. Change nothing else.

THE RULING (the lead's words, verbatim): "One small fold from 8906ad43, then seal (one checker pass, D-2861):
- R2C1-01: a one_token sketch variant, a length assert in G4 before indexing, PG4b + MP49; G4 goes back to red-first.
- R2C1-02: OOM3's sentence becomes 'app code the hub calls inside its own steps'.
- R2C1-03: guide section 6 items 6/7 re-pointed at the guide; N-37's list titled 'items 1-14'.
- INFO 04: append '(on the walk's edges; OOM 2)'. INFO 06: the J12 str-names case needs two _RecName dynamic item
  classes, since sorted only runs on dynamic items."
(Plan line numbers in the item check are lines at 8906ad43, i.e. the r12 plan.)

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`; in this task dir: `review-ic-r12/itemcheck-8906ad43.md` (THE INPUT;
   its "smallest fix" column gives the detail), `PLAN-CHECK-r2c1.md` (the three WARNINGs + INFOs), `261202-8y5-PLAN.md`
   (r12), `PLAN-CHECK.md`, `BRIEF-R2.md` (its red-run, script, size and wording rules still apply), `BRIEF-IC.md`,
   `BRIEF-C1.md`, `BRIEF-B1.md` (Q2 literal-cell rule), the four scripts + `expand-cells.py`, `red-probes/`
   (`tap_sketch.py`, `ha1_harness.py`, `test_ha1_probe.py`, `test_ha2_probe.py`, `boundary_probe.py`,
   `proof_sketch.py`, `runs/`), `review-ic-r10/` (incl. `model/model.py`), `check-inputs.txt`;
   `/home/user/YahirReusableBot-cloud/.planning/cloud/STEP-REPORT-hub-ha1.md` section "## r2 review fold (r12)".
3. The room's red-run checker (READ-ONLY): `/home/user/yahir-rig/docs/triage/precheck-redruns.py` at yahir-rig master
   e8ae22dfbc8c442c96f5e635dede02b69824bb4f (T-6620 crash rule: a red row whose last exception is not an assertion is a
   crash, not a red; D-2862 listed-row selection; run `--help`). Export `YAHIR_RIG=/home/user/yahir-rig` before every
   plan script.

## THE FOLD (exactly these 5; nothing else changes)
1. R2C1-01: sketch variant `one_token` in `red-probes/tap_sketch.py` (`_open_tap` sets a fixed token, e.g.
   `tap._token = 1`, instead of `next(_TAP_TOKENS)`). Parametrize G4 (`test_ha1_probe.py`) over `["contract",
   "one_token"]` and assert `len(a.response.calls) == 1 and len(b.response.calls) == 1` with the message
   `G4: two open taps did not each get one ack` (you may append the observed lengths) BEFORE any indexing, so the
   one_token red is an AssertionError, not an IndexError. Save `red-probes/runs/G4-one_token.txt` as P row PG4b
   (literal cell, quoting its first `E` line). Contract G4 stays green. G4 goes back to a red-first build row (Task 1
   red by (note), as before r12); MP49 (`_open_tap` assigns a fixed token; rows `G4`; with a reason pattern, as the
   other MPs). The (B) note keeps only G3 as post-GREEN. Update the guard table (G4 out), Task 1/Task 2 files,
   behavior, action, verify selectors, done lines, PG4 row text, Sizing, row/MP counts, totals and the revision log.
2. R2C1-02: in Out of model 3 replace the sentence "One raised by any app code the hub runs on the tap path
   (formatting, ...) is item 14" with: "One that app code the hub calls inside its own steps raises (formatting, the
   frame check's `__eq__` in `_detach`'s walk, a log processor `_quiet_log` calls)" ... is item 14; keep the rest
   ("those steps catch `Exception` only, none is widened, so cancellation propagates"), and say a BaseException that
   is not deliberate (e.g. a KeyboardInterrupt landing in a log processor) still propagates (item 3). Do NOT add
   "on purpose" (item 14 already says "deliberately"). Same text wherever this sentence is copied (the slots.py
   docstring list in Task 2 and guide section 6 in Task 3).
3. R2C1-03: in Task 3's guide copy ONLY (the plan's own Out of model list stays as is): item 7's pointer becomes
   "(v2's own Out of model list in this guide)"; item 6 becomes "HA-2's `registration_proof` (subsection N-118) has its
   own items 9-13"; open N-37's list with "Out of model, slot buttons and `registration_proof` (items 1-14; N-118
   continues it with 9-13)". If N-37 / N-118 are Mandated / anchor rows, update their anchors.
4. INFO R2C1-04: append "(on the walk's edges; Out of model 2)" to truth :34's sentence (after "`_attempt`'s frame or a
   discord object").
5. INFO R2C1-06: the J12 `str-names` case (`test_ha2_probe.py`) adds two dynamic item classes named by `_RecName` (and
   no named view, so `__format__` does not fire first), so `sorted` runs on str-subclass names. It must stay green on
   contract and be red under `name_uncopied` for its own assertion reason (`J12: building the proof's text ran a
   method of a class name ...`); re-save `runs/J12-name_uncopied.txt` (PJ12e) and update PJ12e's quoted text if its
   first `E` line changes. If this needs a second case id rather than changing `str-names`, keep it minimal and say
   which in the log. Check, under `name_uncopied`, that `__lt__` (or another `_RecName` method) is among what ran.
No new rule, trigger or list of further cases (D-2859, D-2868). Update anchors (anchor-sweep rows), row/MP counts,
totals, Sizing, "Scripts at this head" and the revision log (r13: each item -> what changed; "detail:
review-ic-r12/ + this log"). Strict bar: every behavioural fix is red-first with a row red without it.

## Safety claims (D-2861 (b), D-345)
Every safety claim you touch keeps saying how it is built by construction and under which threat model (Out of model
list); add no claim without both.

## Model check
`python3 -I review-ic-r10/model/model.py <dir holding a copy of your r13 tap_sketch.py>`: expect still 0 real walker
hits (only the known stub artifact `f_locals[frame].f_locals[kit]`); ideally output equals `run-fix.txt`. Report it.

## Red runs
Run from the hub checkout with `uv run --frozen pytest ...` exactly as the cell says; save under `red-probes/runs/`
(header `$ <cell's exact command>`, `exit: N` trailer, as existing files); literal probe rows (no macros). Every new
or re-saved red must be an ASSERTION red under the rig checker (T-6620): its last exception is the test's own
AssertionError, not IndexError/Traceback. If probe line numbers move, re-save affected runs so each row's quoted text
equals its saved first `E` line. Record the full HA-1 probe file's totals before and after (r12: 441 cases, 162
failed, 279 passed; `-k contract` 156 passed) and HA-2's (r12: 71 cases, 24 failed, 47 passed). Re-run
`boundary_probe.py` (contract exit 0).

## Size
Plan is 202,396 bytes. This fold is small: aim for <= ~2 KB growth; trim only text this fold touches.

## Scripts must, at your head, exit as before
With `export YAHIR_RIG=/home/user/yahir-rig`: `anchor-sweep.sh` (plan mode) exit 0; `--build` still failing (report
count); `change-list.sh` exit 0; `selftest.sh` exit 0; `redruns.sh check '^P'` exit 0; from the repo root
`python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
exit 0, and its redruns check mode if it has one (`--help`); `boundary_probe.py` exit 0 on contract. Replace
`check-inputs.txt` with this head's outputs.

## Wording rule (S-489)
Phrase all security text as verification, never attack wording. Grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword any hit.

## Rules
Synthetic data only. No credentials, no network beyond what `uv run --frozen` has cached, no Discord. Modify nothing
outside this task dir (do not edit `review-ic-r12/`, `review-r2/` or `review-ic-r10/`). Do not commit; the
orchestrator commits. Never stop to ask: decide. Return: a short summary (plan lines/bytes; each item -> plan lines at
r13, rows, MP, variant, saved red-run file and its exit / FAILED ids / first E line; model.py output; every script exit
code and last line; probe totals before/after; size/hours; any doubt).
