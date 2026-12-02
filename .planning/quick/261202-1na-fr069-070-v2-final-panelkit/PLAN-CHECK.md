# PLAN-CHECK — quick 261202-1na (round 5 after the §B fold: 0 BLOCKER, 2 WARNING, 6 INFO — NOT re-sealed)

| Round | Checker | Verdict | Open after round |
|---|---|---|---|
| 1 | fresh gsd-plan-checker (haiku, per `checker_model`) | ISSUES FOUND: 0 BLOCKER, 3 WARNING (V-01, V-02, V-03), 2 INFO | fixed by revision 1 |
| 2 | fresh gsd-plan-checker (haiku) | ISSUES FOUND: 1 BLOCKER (R2-01), 1 WARNING (R2-02) | fixed by revision 2 |
| 3 | fresh gsd-plan-checker (**opus**) | ISSUES FOUND: 0 BLOCKER, 1 WARNING (R3-01), 1 INFO (R3-02) | fixed by the r3 standing-order fold |
| 4 | fresh gsd-plan-checker (**opus**), scope = the fold | 0 BLOCKER, 0 WARNING, 3 INFO (R4-01..03) | clean; sealed (seal superseded by the §B fold) |
| 5 | fresh gsd-plan-checker (**opus**), scope = the §B fold (B1/B2, n1-n4) | ISSUES FOUND: 0 BLOCKER, 2 WARNING (W-1, W-2), 6 INFO (I-1..I-6) | **open; not sealed** |

Full verdicts: `PLAN-CHECK-r1.md`, `PLAN-CHECK-r2.md`, `PLAN-CHECK-r3.md`, `PLAN-CHECK-r4.md`, `PLAN-CHECK-r5.md`. Round 3 was a one-step close-out ordered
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
