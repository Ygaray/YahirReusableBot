# PLAN-CHECK — quick 261202-1na (round 11 after review r2 fold: 0 BLOCKER, 1 WARNING, 5 INFO; resolved by the seal pass — SEALED)

| Round | Checker | Verdict | Open after round |
|---|---|---|---|
| 1 | fresh gsd-plan-checker (haiku, per `checker_model`) | ISSUES FOUND: 0 BLOCKER, 3 WARNING (V-01, V-02, V-03), 2 INFO | fixed by revision 1 |
| 2 | fresh gsd-plan-checker (haiku) | ISSUES FOUND: 1 BLOCKER (R2-01), 1 WARNING (R2-02) | fixed by revision 2 |
| 3 | fresh gsd-plan-checker (**opus**) | ISSUES FOUND: 0 BLOCKER, 1 WARNING (R3-01), 1 INFO (R3-02) | fixed by the r3 standing-order fold |
| 4 | fresh gsd-plan-checker (**opus**), scope = the fold | 0 BLOCKER, 0 WARNING, 3 INFO (R4-01..03) | clean; sealed (seal superseded by the §B fold) |
| 5 | fresh gsd-plan-checker (**opus**), scope = the §B fold (B1/B2, n1-n4) | ISSUES FOUND: 0 BLOCKER, 2 WARNING (W-1, W-2), 6 INFO (I-1..I-6) | fixed by the round 5 fold |
| 6 | fresh gsd-plan-checker (**opus**), scope = the round 5 fold (40ab456..34556c0) | PASSED: 0 BLOCKER, 0 WARNING, 5 INFO (N-1..N-5) | clean; sealed (seal superseded by the review r1 fold) |
| 7 | fresh gsd-plan-checker (**opus**), scope = the review r1 fold (918260f..c1ed0e4) | ISSUES FOUND: 1 BLOCKER (R7-01), 2 WARNING (R7-02, R7-03), 2 INFO (R7-04, R7-05) | fixed by review r1 fold b (R7-03 partly; see R8-01) |
| 8 | fresh gsd-plan-checker (**opus**), scope = review r1 fold b (1e240be..e6e88da) | ISSUES FOUND: 0 BLOCKER, 1 WARNING (R8-01), 2 INFO (R8-02, R8-03) | fixed by review r1 fold c |
| 9 | fresh gsd-plan-checker (**opus**), scope = review r1 fold c (7659472..b6fe1d5) | PASSED: 0 BLOCKER, 0 WARNING, 2 INFO (R9-01, R9-02) | clean; sealed (superseded) |
| 10 | fresh gsd-plan-checker (**opus**), scope = item-check fold d (15d2c84..c2fe1c0) | PASSED: 0 BLOCKER, 0 WARNING, 2 INFO (R10-01, R10-02) | clean; sealed (superseded by the review r2 fold) |
| 11 | fresh gsd-plan-checker (**opus**), scope = review r2 fold (7ef5eb1..3f2a321) | ISSUES FOUND: 0 BLOCKER, 1 WARNING (R11-01), 5 INFO (R11-02..R11-06) | resolved by the seal pass (lead ruling: no further fold): R11-01, R11-03 fixed; R11-02, R11-04, R11-05 named; R11-06 advisory; **sealed** |

Full verdicts: `PLAN-CHECK-r1.md`, `PLAN-CHECK-r2.md`, `PLAN-CHECK-r3.md`, `PLAN-CHECK-r4.md`, `PLAN-CHECK-r5.md`, `PLAN-CHECK-r6.md`, `PLAN-CHECK-r7.md`, `PLAN-CHECK-r8.md`, `PLAN-CHECK-r9.md`, `PLAN-CHECK-r10.md`, `PLAN-CHECK-r11.md`. Round 3 was a one-step close-out ordered
by the owner (one planner revision + one fresh check). The check was not clean, so the seal was NOT forced.
GSD gate (cloud session, files excluded from git): a new `plan-open` attempt; `plan-check-record` cycle 3 finished
with verdict `issues` (0 blockers, 1 warning); `plan-seal` not run.

## Closed in round 3
- **R2-01 (BLOCKER):** closed by revision 2 (holder design, R51 10 write-route params, MP14a-c). Checker confirmed every
  owner write route is refused by a row or named out of model.
- **R2-02 (WARNING):** closed by revision 2 (claim narrowed to "every hub bind is a clone", consumer self-bind named).

## Closed in round 4 (the standing-order fold)
- **R3-01 (WARNING):** closed by wording. Truth 7, the threat model and change 14 now name `__class__` (Out of model 5) beside Out of model 1, and W1 stays true.
- **R3-02 (INFO):** closed by wording. Out of model 4 now has neutral wording.

## Round 4 gate
GSD gate (cloud session; the gate files are excluded from git):
- a new `plan-open` attempt;
- `plan-check-record` cycle 4 finished with verdict `passed` (0 blockers, 0 warnings);
- `plan-seal` ran, outcome `not_required` (quick task) with check `checked`/`passed`, and wrote `.gsd-stage-plan.done.json`.

## Advisory items left open (INFO; for the executor or a later revision)
- **R4-01:** the change-list.sh path token credits `x.py` from `x.py.bak` (lookahead `(?![\w/-]|\.\w)` + a selftest plant).
- **R4-02:** the Change scope row for the removed mechanisms lists 10 of 15 lines. Add panelkit.py:391, 753, 770, 782, 783.
- **R4-03:** add a docs-readers row: `tests/test_extension_guide.py` and `tests/test_doc_drift.py` are unchanged because Task 3 does not touch their anchors.

## Round 5 (the §B fold) — open items, seal NOT forced
B1 and B2 are CLOSED (checker re-ran every script; a simulated correct build passes 120/120; precheck-redruns check exit 0).
n1-n4 folded correctly. Open:
- **W-1 (WARNING):** Task 3's `precheck-redruns.py check` criterion is vacuous while every cell is tagged `build`; R48 is
  expected exit 0 at e1513f5 (move to green guards); R49 is red on a precondition. Fix: drop `build` on red-first R rows
  for the Task 3 check (or restate it as "every red-first R*.txt exits non-zero with its predicted assertion").
- **W-2 (WARNING):** `@typing.final` (change 15) is pinned by nothing. Fix: an R14-style `__final__` row on both classes.
- **I-1..I-6 (INFO):** verbatim-keep rule for kept rows in Tasks 2/3; OLD-gone wording vs whole-line check; pass `save`'s
  CMD as one argument (`-k "a or b"` requoting); Task 1 commit order + red-runs/MP*.txt in Task 2 `<files>`; the
  `<yahir-rig>` placeholder and uv cache; fail on an unparsed map row.
GSD gate (cloud session, gate files excluded from git): new `plan-open` attempt 8a580072…; `plan-check-record` cycle 1
finished with verdict `issues` (0 blockers, 2 warnings); `plan-seal` NOT run.

## Round 6 (the round 5 fold) — clean, re-sealed
W-1, W-2 and I-1..I-6 are CLOSED (checker re-ran every script; simulated correct build 120/120; `redruns.sh check` fails on
the unbuilt head and its plants are caught). Advisory INFO left open (not folded, so the checked plan stays the sealed plan):
- **N-1:** R49 says "R43's 10 violations"; scoped rule 4a gives 7.
- **N-2:** Sizing counts stale (48 R saves / 47 files; two hour ranges; 780 lines).
- **N-3:** the red check accepts any pytest failure; the predicted-reason match stays a review step.
- **N-4:** `$HOME/yahir-rig` default misses the clone where HOME=/root; Task 1's save loop should `export YAHIR_RIG` (fails closed).
- **N-5:** R48 green at e1513f5 is derived, not probed (fails closed in Task 1 if wrong).
GSD gate (cloud session, gate files excluded from git): new `plan-open` attempt 76946e0d…; `plan-check-record` cycle 1
finished with verdict `passed` (0 blockers, 0 warnings); `plan-seal` outcome `not_required` (quick task), check
`checked`/`passed`, wrote `.gsd-stage-plan.done.json`.

## Round 7 (the review r1 fold: RV-003407, RV-003408, ruling T-6429) — open items, seal NOT forced
All 12 review findings (codex F1-F6, claude F1-F6) are folded; the checker re-ran every script and its own simulated
build (140/140). Open:
- **R7-01 (BLOCKER):** the mandated hook line `_start_listening_from_store = property(_registration_hook, _hook_is_fixed,
  _hook_is_fixed)` (A-43/A-44) raises a NEW pyright `reportAssignmentType` error on each class (pyright 1.1.411, basic),
  so Task 2's "no new diagnostic" gate cannot pass. Fix: mandate `# pyright: ignore[reportAssignmentType]` on both lines
  and in A-43/A-44 (checked: it clears the error).
- **R7-02 (WARNING):** truth 1, change 12 and Task 3's EXTENSION-GUIDE sentence say an object made past finality
  (including a `__class__`-property object) is refused at the registration point; it is a plain View, so View's own hook
  runs. Narrow the three statements to match Out of model 3 and R54.
- **R7-03 (WARNING, S-489):** fold-touched text still uses non-neutral words (rows R1-R3 "rogue_*", the round 5 log line,
  the new probe's locals/label) while the revision log says the wording is neutral.
- **R7-04 (INFO):** MP15's marker `R54` passes on any one param; list per class for a per-class proof.
- **R7-05 (INFO):** exact types refuse `MagicMock(spec=PanelKit)` / `create_autospec(PanelKit)`; add a consumer grep to
  the pre-tag check.
GSD gate (cloud session, gate files excluded from git): new `plan-open` attempt 974922f2…; `plan-check-record` cycle 1
finished with verdict `issues` (1 blocker, 2 warnings); `plan-seal` NOT run.

## Round 8 (review r1 fold b: R7-01..R7-05, D-2815) — open items, seal NOT forced
Closed: R7-01 (mandated `# pyright: ignore[reportAssignmentType]` on both B2 hook lines and A-43/A-44; pyright 1.1.411
proof by orchestrator and checker: 13 diagnostics, only the known reporting.py one new), R7-02 (registration-point claim
narrowed to Out of model 3 everywhere), R7-04 (MP15 marker `R54[PanelKit-] R54[PanelCloneView-]` + selftest plant), R7-05
(change 12, change 16 pre-tag consumer grep, X-14 guide line). D-2815 (Q-740 = 1, exact types) cited; ruling A stands.
Open:
- **R8-01 (WARNING, S-489):** the fold renamed locals on three probe lines (test_r3_routes_probe.py l.80, l.99;
  test_v2_pending_probe.py l.134) but kept the listed word in their assertion messages and the r3 test name (l.58),
  citing the saved outputs; those outputs can be regenerated (library == e1513f5). Fix: reword, re-run both probes,
  re-cut both extracts, and add a neutral-wording clause to Task 1 (b).
- **R8-02 (INFO):** l.170 and l.846 could add "(at the doors and hub binds; Out of model 3)".
- **R8-03 (INFO):** the pre-tag spec-mock grep misses `spec_set=`; use `spec(_set)?=Panel(Kit|CloneView)` (and X-14).
GSD gate (cloud session, gate files excluded from git): new `plan-open` attempt c4bd250e…; `plan-check-record` cycle 1
`--begin`, then `--finish` with verdict `issues` (0 blockers, 1 warning); `plan-seal` NOT run.

## Round 9 (review r1 fold c: R8-01..R8-03) — clean, re-sealed
Closed: R8-01 (probe messages and the r3 test name reworded to neutral wording; both probes re-run on e1513f5 with
unchanged counts, r3 7 failed, pending 441 failed / 25 passed; both extracts re-cut in the same shape, R2 "line 5" and
R3 "line 8" quoted word for word; Task 1 (b) neutral-wording clause), R8-02 (qualifier at l.170 and l.846), R8-03
(`spec(_set)?=Panel(Kit|CloneView)` in change 16 and Task 3; `spec_set=` in change 12 and the X-14 line). The checker
re-ran every script, its own simulated build (141/141) and both probes. Advisory INFO left open (not folded, so the
checked plan stays the sealed plan):
- **R9-01:** the pre-tag consumer grep misses module-qualified (`spec=panelkit.PanelKit`) and spaced (`spec = PanelKit`)
  spellings; a missed double fails loudly with TypeError in the repin's test run.
- **R9-02:** the l.846 qualifier leaves out the registration point that the row's own mitigation list includes
  (claims less than delivered).
GSD gate (cloud session, gate files excluded from git): new `plan-open` attempt 3752297d…; `plan-check-record` cycle 1
`--begin`, then `--finish` with verdict `passed` (0 blockers, 0 warnings); `plan-seal` outcome `not_required` (quick
task), check `checked`/`passed`, wrote `.gsd-stage-plan.done.json`.

## Round 10 (item-check fold d: N1, N2, N3) — clean, re-sealed
Closed: N1 (red-first row R57 `[clone-mixin / owner-mixin]` reaches each exact-type half of `PanelCloneView.__init__`;
MP19 reverts A-39 to `isinstance` with marker `R57[clone-mixin] R57[owner-mixin]`; R57 red on e1513f5 for its own
reason, MP19 marker met and its exact-clause control not red), N2 (A-13, I-2 + new I-3 and the CHANGELOG line now read
"defining a subclass raises TypeError (class statement, type(), a cooperative mixin); every check also requires the exact
class"; C-3 fails on the old wording, shown by a control), N3 (Out of model 9 in both copies, anchor X-15; side effects
checked against the code). The checker re-ran every script, its own simulated build (144/144) and the fold d probe.
Advisory INFO left open (not folded, so the checked plan stays the sealed plan):
- **R10-01:** How-skipped route g row (l.870) still says every `__class__` reassignment fails the exact-type checks;
  add "to a class other than exactly PanelKit/PanelCloneView; INTO the class, Out of model 9" (l.871 already covers it).
- **R10-02:** R5's mandated test name `test_any_subclass_is_refused` keeps the "any subclass" wording; a test name, not
  consumer-facing; renaming touches R5's cell, anchor and markers.
GSD gate (cloud session; only `*.lock` and `.gsd-plan-check*` excluded from git): new `plan-open` attempt 1d892b06…;
`plan-check-record` cycle 1 `--begin`, then `--finish` with verdict `passed` (0 blockers, 0 warnings); `plan-seal
--exit-kind plan-phase` outcome `not_required` (quick task), check `checked`/`passed`; the seal file
`.gsd-stage-plan.done.json` is committed from now on (S12-Q1 = 1).

## Round 11 (review r2 fold: RV-003419, RV-003423; D-2827, D-2840) — open items, seal NOT forced
All 11 lead-approved items are closed as scoped (checker re-ran every script, its own simulated build 153/153, the
review-r2 probe on e1513f5 with ids identical to the saved output, and the MP20-MP22 stand-ins plus their control).
The D-2827 check was verified against discord.py 2.7.1 `ui/view.py`: no false refusal of on-loop clones (setup_hook's
persistent clone included, `stop()` never resets the future), and every self-bind route converges on
`ViewStore.add_view` -> the registration hook. Open:
- **R11-01 (WARNING):** the fold's new door rule (Task 1 (e)) reports the door's `def` line when a door has no
  `_bindable` assignment, which is the case at e1513f5; read as written it adds 2 violations there. Stale as a result:
  R42's "the door half passes", R43's and R49's "7 violations" (now 9), Lesson 1's "R43 with the 7 scoped
  violations"; "(`panel`)" can read as a fixed name. Markers still match, so no gate fails. Fix: state the rule's
  output for a door with no `_bindable` call; align R42, R43, R49, Lesson 1.
- **R11-02 (INFO):** no R14 premise param names `_BaseView__stopped`; have R14[offloop-no-future] assert A-48's
  `getattr` expression.
- **R11-03 (INFO):** change 16 says a missed double fails "at a door"; for `PanelCloneView(owner)` (change 12, X-14)
  it fails at construction.
- **R11-04 (INFO):** selftest part 5 shows the door refusal only on the unbuilt e1513f5 library (via the method
  compare v2 deletes); no task re-runs `selftest.sh <fix sha>` on the build.
- **R11-05 (INFO):** the pre-tag consumer check covers test doubles only, not D-2827's runtime break (a consumer's own
  self-bind of an off-loop panel).
- **R11-06 (INFO):** R59 does not drive `Client.add_view` (named by C-10/X-16); it converges at `client.py:3201`.
GSD gate (cloud session; only `*.lock` and `.gsd-plan-check*` excluded from git): new `plan-open` attempt f3a08ec2…
(it removed the round 10 seal file, so the committed seal is deleted with this round); `plan-check-record` cycle 1
`--begin`, then `--finish` with verdict `issues` (0 blockers, 1 warning); `plan-seal` NOT run.

## Round 11 resolution (seal pass, plan 75efca0) — sealed
Lead ruling: no further fold; mechanical text corrections only (no row, MP, anchor or Mandated line added or changed).
- **R11-01 (WARNING) — fixed.** Task 1 (e) says the door rule reads the owner name from the `_bindable` call ("whatever
  that name is ... `panel` is only what both doors call it today") and reports both doors' `def` lines when a door has
  no `_bindable` call, as at e1513f5: `discord/gateway.py:149` (setup_hook) and `:253` (summon_panel). Derived by running
  that rule over e1513f5's gateway.py (2 violations), added to the pp output's 7 under scoped rule 4a. R42 now predicts 3
  violations (the door half does NOT pass; the helper half is reported first, so the E line's first extra item still
  matches `panelkit\._bindable missing`); R43 and R49 predict 9 (was 7); Lesson 1 says R43 with 9 and R42 with 3. The
  only remaining "7 scoped violations" is the round 6 revision-log entry (history).
- **R11-03 (INFO) — fixed.** Change 16 and Task 3: a missed double fails with a `TypeError` where it is first checked:
  as the owner of `PanelCloneView(owner)`, at construction, before any door; any other missed double, at a door.
- **R11-02 (INFO) — named, carried.** No R14 premise param pins `_BaseView__stopped` by name (plan, Out of model,
  "Known limits and carried items"). Not a one-word textual pin: it would add an assertion to R14, so it is carried.
- **R11-04 (INFO) — named, carried.** selftest part 5 shows the door refusal only on the unbuilt library; no task
  re-runs it on the build (same list).
- **R11-05 (INFO) — named, KNOWN LIMIT.** The pre-tag consumer check covers test doubles only, not D-2827's off-loop
  self-bind refusal (refused at runtime, not caught before the tag) (same list).
- **R11-06 (INFO) — left advisory** (not in the lead's ruling); R59 still converges at `client.py:3201`.
Scripts on 75efca0: anchor-sweep plan 0 (153/0 failing); --build 1 (110 failing, unbuilt); change-list 0 (17 files, 0
omissions); selftest 0 (53 ok); precheck-redruns check 0 `{"q2": [], "rows": 60, "build": 60}`; redruns.sh check 1
(81 failing, unbuilt).
GSD gate (cloud session; only `*.lock` and `.gsd-plan-check*` excluded from git): new `plan-open` attempt f345f612…;
`plan-check-record` cycle 1 `--begin`, then `--finish` with verdict `passed` (0 blockers, 0 warnings) recording this
resolution; `plan-seal --exit-kind plan-phase` outcome `not_required` (quick task), check `checked`/`passed`, wrote
`.gsd-stage-plan.done.json` (committed, S12-Q1 = 1). The gate did not ask for a fresh checker verdict, so none ran.

## Round 12 (review r3 seal pass, plan d54a23f) — sealed
Lead ruling on review r3 at 3f0ba45e (codex RV-003436 PASS, claude RV-003438 PASS, 0 [blocks]): six fixes (seven refs)
folded in one seal pass, then ONE fresh checker (opus) scoped to the six fixes and the diff since 3f0ba45e. Verdict:
0 BLOCKER, 0 WARNING, 1 INFO (full text `PLAN-CHECK-r12.md`). All six closed as ruled; nothing else changed.
- **R12-01 (INFO) — advisory, not folded.** The R11-05 known-limit line (l.487), Design l.116-126 and the change-table
  row l.250 name only the off-loop `PanelKit`; R59[clone], C-10, X-16 and change 13 also name the hand-built off-loop
  `PanelCloneView`. True as written (A-48 is generic). Not folded: the ruling allows exactly the six fixes.
GSD gate: new `plan-open` attempt 35eface9…; `plan-check-record` cycle 1 `--begin`, then `--finish` verdict `passed`
(0 blockers, 0 warnings); `plan-seal --exit-kind plan-phase` outcome `not_required`, check `checked`/`passed`; seal file
`.gsd-stage-plan.done.json` committed (head d54a23f, plan digest 0fbe83e2…).
