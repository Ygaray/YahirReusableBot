VERDICT: PASSED (0 BLOCKER, 0 WARNING, 3 INFO)

# Plan check b3 (B2-01 fold): quick 261202-8y5, HA-1 + HA-2, whole unit at revision r8

Checker: fresh, non-interactive (GSD_TEXT_MODE=1). Plan `261202-8y5-PLAN.md` at 4b7256e (1215 lines, 184,647 bytes;
sha256 bd33b26d... equals the working file). r8 diff: `git diff 52eca2e 4b7256e -- .planning/quick/261202-8y5-ha1-tapcontext/`.
I ran every probe from /home/user/YahirReusableBot-cloud with `uv run --frozen` (PYTHONDONTWRITEBYTECODE=1). Scratch
work was in /tmp/b3runs and /tmp/b3probe only. Nothing in the repo was written except this file.

## Summary

r8 closes B2-01 and B2-02 as asked.

`_state_of` now reads `token = getattr(tap, "_token", None)` after the exact `type(tap) is TapContext` check and keeps
its `type(token) is int` and `dict.get` guards. The new read is in all of these places:
- Design "Private state" :164-166
- Public surface :101
- Mandated :965, with the new N-124 at :939
- Task 2's checklist :496
- the clause map :333
- T-HA1-04 :1126
- the sketch :155-167

The r7 revision-log line is corrected at :1204-1206.

H9 `token-deleted` is green on `contract`. It is red on `state_unguarded` for its own reason, and the re-run equals the
saved PH9d. `token-rewritten` is split into two variants, each with its own saved red run on `pop_by_slot` (PH9b,
PH9c). MP32 lists both variants with a reason for each, and MP33 is added. The entry-point sweep (`sweep_probe.py`,
12 cells) re-runs identically to the saved file.

Every script exits as the brief expects. Totals are consistent.

Three advisory items:
- The exact-type-before-read order in `_state_of` has no row (pre-existing since r6).
- The fold condensed some revision-log text from outside the fold to stay under the size limit.
- The H9 `token-deleted` build case does not walk its TapErrors.

## Items

### B3-01 INFO: no row pins `_state_of`'s order (exact type first, then the slot read)

- Where: Design :164-166 ("None unless `type(tap) is TapContext` and `token = getattr(...)` ... so no method of an app
  object runs (an unbound call with another object ...)"); Mandated :964-965 pins `def _state_of` and the `getattr`
  line, not the type check or its order.
- Evidence: I made a scratch sketch copy (`/tmp/b3probe/tap_sketch.py`) whose `_state_of` reads
  `getattr(tap, "_token", None)` before `type(tap) is not TapContext`. Run as
  `uv run --frozen pytest -q -s -p no:cacheprovider /tmp/b3probe/test_b3.py`:
  - An unbound `TapContext.ack/finish/reply_ephemeral` call on an app object whose class defines `__getattr__` records
    `['Other.__getattr__(_token)', ...]` (6 calls). The app sees the closed TapError, so the hub ran an app method.
  - The correct order records `[]`.
  - With the same reordering applied to the `contract` path: `test_ha1_probe.py -k contract` gives
    `102 passed, 143 deselected`, and `sweep_probe.py` gives `# 12 cells, 0 not as the plan states`. So no row or MP
    catches the reordering.
- Impact: none on reach. The app code runs inside a call the app made itself; the hub frames above it hold no discord
  object at that point, and `f_back` is Out of model 2. The builder copies the sketch's `contract` path, which has the
  right order. The same gap existed for r7's `tap._token` read, so it is not introduced by r8.
- Fix (optional): add a sweep/H9 cell `unbound-getattr`: an unbound call on an object whose class defines
  `__getattr__`/`__getattribute__` that records, expecting the closed TapError and `recorded == []`. Add an MP that
  moves the slot read above the type check.

### B3-02 INFO: the fold also trimmed text outside the fold to stay under 185,000 bytes

- Where:
  - revision log :1195-1206: the r5 and r6 tables became prose pointing at 8e3481b and 4ac5f84, and the r7 table was
    condensed (the r7 row needed rewriting anyway);
  - Design :171 ("What the token gives app code: an int" became "The token is an int");
  - script notes :1166-1167, :1172-1173 (r6/r7 sentences shortened).
- Evidence: `git diff -U0 52eca2e 4b7256e -- .../261202-8y5-PLAN.md`. The r8 log says so itself ("size | r5-r7 log
  tables point at git history"). The cited commits exist (`git log`), and 8e3481b's plan holds the F1-01..F1-07 table.
- Impact: no clause, row, MP, cell or run is lost (counts below). The brief's SIZE item asks that "nothing outside the
  fold [be] trimmed", which these hunks do not strictly meet. They are history and wording, not build input.
- Fix: none needed for the build. If the orchestrator holds the letter of the rule, restore the r5/r6 tables and trim
  fold-only text instead.

### B3-03 INFO: the H9 `token-deleted` build case does not walk its TapErrors

- Where: probe `test_ha1_probe.py:853-924`. The walk asserts only over `recorded`, which is AppToken exceptions. The
  nine `token-deleted` outcomes are compared as strings.
- Evidence: `sweep_probe.py` walks those exceptions at plan time and reports `hits=[]` for `token-deleted` and
  `token-never-set`. The build test (copied from the probe) has no such walk. These TapErrors come out of the same
  `_surface` path as the `kept` case, so the R5/R3/R4 rows' walks cover the path.
- Fix (optional): in `_h9_calls`, keep the exception objects and assert `h.walk(h.tb_roots(e)) == []` for
  `token-deleted`.

## Brief checklist

| item | result | evidence |
|---|---|---|
| B2-01 guard | yes: `getattr(tap, "_token", None)` after the exact-type check; `type(token) is int` and `dict.get` kept | sketch :155-167; plan :164-166, :939, :965, :496, :101 |
| B2-01 contract green | yes | `-k contract`: `102 passed, 143 deselected` (equals the saved contract.txt) |
| B2-01 from app-code position | `del tap._token` in on_tap, calls in and after on_tap, unbound on `object.__new__`: 9 closed TapErrors, no fake call, no entry left, `hits=[]` (sweep) | H9 contract case; sweep cells `token-deleted` and `token-never-set` |
| PH9d own reason | `H9: a method of a TapContext with no _token raised ['AttributeError'], not the closed TapError (9 of 9 calls)`; `1 failed, 3 passed`, exit 1; equal to saved (addresses and times masked) | the cell's exact command |
| MP33 | reverts to `token = tap._token`, rows `H9[token-deleted]`, own reason (the walk and `sent` assertions pass first under that revert, so the named assertion is the one that fails) | :704 |
| r7 log corrected | yes | :1204-1206 |
| SWEEP | 12 cells: `_token` rewritten (unhashable, int subclass, other int), deleted, never set, subclass, `__class__` to subclass, unbound other object: closed TapError; foreign layout-equal `__class__` = TapContext acts (Out of model 2); `user_id`/`message_id` rewritten, deleted or never set (Out of model 2, no hub state). `_run_tap` reads before app code; labels gets no TapContext; `_surface`/`_attempt`/`_order_refusal` read only through `_state_of`. One gap in the order (B3-01). | `uv run --frozen python .../sweep_probe.py`: exit 0, equal to sweep-contract.txt; on `state_unguarded` the two unset-slot cells FAIL with AttributeError |
| B2-02 | PH9b (`-k ... pop_by_slot and unhashable`) and PH9c (`... restored`) each re-run equal to saved, `1 failed, 244 deselected`; MP32 rows both variants, two reasons; PH9 (keep_state) `4 failed`, equal to saved | cells' exact commands |
| SIZE | 184,647 <= 185,000; trims outside the fold noted | B3-02 |
| X | other hunks are totals, Sizing, revision log, the PH9 reason (follows the new test message) | `git diff -U0` |
| totals | probe 245 cases, 137 passed / 108 failed, 0 contract failures (full re-run); HA-1 34 red + 5 guard runs; room checker rows 126 (b2 123 + PH9c, PH9d, MP33), build 73 (72 + MP33); anchors 131; build table 77 / HA-1 58; H9 4 cases | re-run + count |
| S scripts | anchor-sweep plan exit 0 (`131 sed rows, 0 failing`); `--build` exit 1 (`121 failing`); change-list exit 0 (`14 files covered, 0 omission(s)`); selftest exit 0; `redruns.sh check '^P'` exit 0 (`53 red row(s), 6 guard row(s) selected, 0 failing`); room checker exit 0 `{"q2": [], "rows": 126, "build": 73}` | run |
| W (S-489) | hits only in BRIEF*, CHECKER-BRIEF* and PLAN-CHECK-b1/f1/f2 (quoting the rule); none in the plan, probes, scripts, runs or check-inputs.txt | `grep -rniE` |
| b2 items | B2-01 and B2-02 closed | above |
