# Brief for the HA-1 + HA-2 plan checker, item-check fold round ic12c1 (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus HA-2
(registration proof), at revision r13. r12 (efc4e15, head 8906ad43) was not sealed: its one checker pass r2c1
(`PLAN-CHECK-r2c1.md`) had 3 WARNING + 3 INFO. The triager item-checked r12 (`review-ic-r12/itemcheck-8906ad43.md`:
all three leftovers true, each with a "smallest fix"), and the review lead ruled one small fold. The planner's
assignment is `BRIEF-IC12.md`. You are a FRESH checker: judge the plan on its own; read earlier PLAN-CHECK files only to
see whether their items are closed. This is the ONE checker pass (D-2861): there is no revise or re-check round after
you, so report every gap you find with an exact fix.

THE RULING (the lead's words, verbatim): "One small fold from 8906ad43, then seal (one checker pass, D-2861):
- R2C1-01: a one_token sketch variant, a length assert in G4 before indexing, PG4b + MP49; G4 goes back to red-first.
- R2C1-02: OOM3's sentence becomes 'app code the hub calls inside its own steps'.
- R2C1-03: guide section 6 items 6/7 re-pointed at the guide; N-37's list titled 'items 1-14'.
- INFO 04: append '(on the walk's edges; OOM 2)'. INFO 06: the J12 str-names case needs two _RecName dynamic item
  classes, since sorted only runs on dynamic items."
(Line numbers in the item check are r12 lines.)

Inputs: `review-ic-r12/`, `BRIEF-IC12.md`, `PLAN-CHECK-r2c1.md`, `review-r2/`, `BRIEF-R2.md`, `CHECKER-BRIEF*.md`
(their items still apply), `PLAN-CHECK*.md`, `BRIEF*.md`, `hub-ask-HA-2.md`, the scripts, `red-probes/`,
`review-ic-r10/`, `check-inputs.txt`. Hub code: `yahir_reusable_bot/discord/`; discord.py 2.7.1 in the hub `.venv`.
The r13 diff: `git diff 8906ad43 R13SHA -- .planning/quick/261202-8y5-ha1-tapcontext/` (R13SHA = the commit whose
subject starts `plan(quick-261202-8y5): revision r13`; find it with `git log --oneline`).

## Verify, at minimum (the 5 ruled items)
1. R2C1-01: tap_sketch variant `one_token` (`_open_tap` sets a fixed token); G4 parametrized over contract and
   one_token; `assert len(a.response.calls) == 1 and len(b.response.calls) == 1` (message `G4: two open taps did not
   each get one ack`) BEFORE any indexing; `runs/G4-one_token.txt` is an ASSERTION red (re-run its cell; its last
   exception is the AssertionError, not IndexError; T-6620) and is P row PG4b; contract G4 green; G4 back in Task 1's
   red-first build set; MP49 (`_open_tap` assigns a fixed token; rows `G4`) with a reason pattern; the (B) note keeps
   only G3 post-GREEN; guard table, Task 1/2 files/behavior/verify/done, Sizing, counts and log all agree.
2. R2C1-02: Out of model 3's sentence now reads "One that app code the hub calls inside its own steps raises
   (formatting, the frame check's `__eq__` in `_detach`'s walk, a log processor `_quiet_log` calls)" under item 14; the
   rest kept (catches `Exception` only, none widened, cancellation propagates); a non-deliberate BaseException (e.g. a
   KeyboardInterrupt landing in a log processor) still propagates (item 3). Same text in the slots.py docstring list
   (Task 2) and guide section 6 (Task 3). One classification per case.
3. R2C1-03: Task 3's guide copy only: item 7 -> "v2's own Out of model list in this guide"; item 6 -> "HA-2's
   `registration_proof` (subsection N-118) has its own items 9-13"; N-37's list opens "Out of model, slot buttons and
   `registration_proof` (items 1-14; N-118 continues it with 9-13)". Every pointer in the copied list resolves in the
   guide.
4. R2C1-04: truth :34 carries "(on the walk's edges; Out of model 2)".
5. R2C1-06: J12 `str-names` (or a minimal sibling case) has two dynamic item classes named by `_RecName` and no named
   view, so `sorted` runs on str-subclass names; green on contract; red under `name_uncopied` by its own
   AssertionError; PJ12e re-saved and its quoted text equals its first `E` line.
X. Nothing else changed: no new rule, trigger or list of further cases (D-2859, D-2868); every other HA-1/HA-2 clause,
   row and MP kept (no condensing outside the fold); anchors, row/MP counts, totals, Sizing and revision log
   consistent; strict bar (each behavioural fix red-first). Safety claims touched still say how they hold by
   construction and under which threat model (D-2861 (b), D-345). Per D-2859 do not raise new findings that are only
   further instances of app code deliberately written against the boundary (Out of model 14).
M. Re-run the lead's model: `python3 -I review-ic-r10/model/model.py <dir with a copy of r13 tap_sketch.py>`; expect 0
   real walker hits (the `f_locals[frame].f_locals[kit]` hit is the stub artifact, as in `review-ic-r10/model/run-fix.txt`).
S. Run yourself (from /home/user/YahirReusableBot-cloud, with `export YAHIR_RIG=/home/user/yahir-rig`):
   `anchor-sweep.sh` (plan mode exit 0; `--build` still failing), `change-list.sh` (exit 0), `selftest.sh` (exit 0),
   `redruns.sh check '^P'` (exit 0),
   `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
   (exit 0; judge any hit on its merits), `boundary_probe.py` (exit 0 on contract); the full HA-1 and HA-2 probe file
   totals vs the plan's stated totals; re-run every new or re-saved probe row and compare to the saved output.
W. Wording rule S-489: grep the planner's r13 additions for `bypass|rogue|hostile|attack|exploit|malicious|leak`
   (case-insensitive); a prose hit there is a WARNING (briefs, review inputs and PLAN-CHECK files quote the rule).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id (IC12-NN),
plan location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-ic12c1.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Scratch probes go under /tmp only. Do not edit the plan or any other file. No network, no commits.
