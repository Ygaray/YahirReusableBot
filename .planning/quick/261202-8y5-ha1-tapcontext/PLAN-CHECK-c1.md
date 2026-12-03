VERDICT: ISSUES FOUND (1 BLOCKER, 0 WARNING, 3 INFO)

# Plan check c1: quick 261202-8y5 (HA-1 + HA-2) at r9 (commit ecb2169), review-r1 fold

Fresh checker, brief `CHECKER-BRIEF-R1.md`. Subject: the committed files at ecb2169 (the plan in the working tree has
the same sha256 as the commit, 384557033dfa...). r9 diff read in full: `git diff 4b7256e ecb2169 -- <task dir>`
(plan: 39 hunks; 76 files changed in total). Scratch work lives under /tmp only (`/tmp/c1root`, `/tmp/c1probe`,
`/tmp/c1fix`). Nothing in the repo was edited except this file.

## Summary

The D-2834 shape is in the plan and the sketch exactly as ruled. `_attempt` calls `_detach(exc)` first, then runs
`_describe` under its own `try/except Exception`, falling back to `_fallback`. The Design states it as a runtime
guarantee and drops every "cannot raise" claim about `_describe`. R10 `int-arg-over-limit`, R9 `describe-int-over-limit`,
the `describe_unguarded` variant (PR9d, PR10c) and MP34 are all present. Every follow-up is held as "How to take each"
says. All scripts exit as required, and every probe row re-runs to its saved failure lines.

One BLOCKER remains, of the F1 class. `_detach` has a single `try`: it walks the frames first and cuts the exception's
links afterwards. When the frame check on the app's own frame runs app code that raises, `_detach` stops quietly
without cutting `__traceback__`, `__cause__` or `__context__`. An exception a kit input recorded then still reaches
`_attempt`'s `state.interaction` and `state.kit`. I confirmed this with a probe and with a control, and I tested a
local fix that keeps every probe case unchanged.

## Items

### C1-01 BLOCKER (F1 class): `_detach` can stop before cutting the exception's links, on an app-controlled value

- **Required property:** past the boundary, nothing app code recorded reaches a discord object, whatever the app's
  value. This is the Design's r9 "Runtime guarantee" (:217-219), truth :33, and R10's claim (:653: "the walker finds no
  discord object from any recorded object").
- **Plan location:** Design :195-201. `_detach` walks the leading run with
  `_is_hub_frame` (`dict.get(frame.f_globals, "__name__")`), and only "then" sets the three links to None. The Design
  says it "never raises". Task 2's checklist reads "`_detach` (N-70, never raises)". The builder copies the sketch's
  `contract` path, which is `red-probes/tap_sketch.py` `_detach`, lines 344-364: one `try` around both the walk and the
  reset, and `except Exception: pass`. Runtime guarantee :219 says "The other steps already hold (boundary_probe.py)".
  But boundary_probe's `_detach` cell (4) covers only a `__del__` that raises, not a frame check that raises.
- **Mechanism:** `_is_hub_frame` runs on the first non-hub frame, the app's frame. That frame's `f_globals` is the
  app's own dict. If it holds a key whose `__hash__` equals `hash("__name__")` and whose `__eq__` raises, `dict.get`
  runs that `__eq__` and the exception ends `_detach`'s `try`. The three `__set__` calls never run. tb[0] is
  `_attempt`'s frame. It cannot be cleared (it is executing), and its locals stay alive after it returns because the
  traceback still references the frame. So the exception the app recorded still reaches
  `__traceback__.tb_frame.f_locals[state]`. Out of model 2 excludes `f_globals` as a walk edge. It does not exclude an
  app frame's globals as an input to a hub check, and the hit path here uses only included edges (`__traceback__`,
  `tb_frame`, `f_locals`).
- **Evidence:** `/tmp/c1probe/probe_detach.py` sets this up on the contract sketch. The kit's `registry.by_name` is a
  function defined in such a globals dict. It records its `LookupError` and re-raises during `tap.ack(...)`.
  ```
  $ uv run --frozen python /tmp/c1probe/probe_detach.py            # contract sketch
  caught: ['TapError: TapContext.ack failed: LookupError: synthetic kit input failure']
  tb reset: [False]
  walker hits: ['recorded[0].__traceback__.tb_frame.f_locals[state].interaction -> FakeInteraction', 'recorded[0].__traceback__.tb_frame.f_locals[state].kit -> PanelKit']
  $ uv run --frozen python /tmp/c1probe/probe_detach_control.py    # same, __eq__ returns False
  caught: [...same...]
  tb reset: [True]
  walker hits: []
  ```
  R10's walk, the same `h.walk` over `recorded`, would fail with this input. No row or MP covers the case.
- **Fix (tested):** cut the links first, then walk.
  1. In `_detach`, read `tb`, then set `__traceback__`, `__cause__` and `__context__` to None through
     `BaseException`'s descriptors, in their own step, before any frame check.
  2. Then walk the saved `tb` under a separate `try`, so a failing `_is_hub_frame` only ends the walk. The hub frames
     above the app frame are already cleared by then, because the walk runs top-down.

  I applied this to a /tmp copy of the sketch (`/tmp/c1fix`). The probe gives `tb reset: [True]` and
  `walker hits: []`. `test_ha1_probe.py -k contract` gives 153 passed. The full probe file gives
  `152 failed, 239 passed`, identical to the saved totals.

  Then, as for D-2834:
  - add an R10 param such as `globals-check-raises`;
  - add a sketch variant (the r9 order) saved red for its own reason;
  - add an MP that restores the single `try`;
  - add a `boundary_probe.py` cell;
  - reword the Design sentence: the links are cut first, and a failing frame check ends the walk.

  This is the fourth tap-path step that a review has found failing on an app-controlled value after the boundary. The
  narrow rule for `_detach` is: nothing that can run app code (a frame check) comes before the three link cuts.

### C1-02 INFO: the plan names the boundary sweep's steps only by pointing at `boundary_probe.py`

- **Required property:** D-2834 says to check every other step after the boundary and "list them: each one either
  already under the guard or brought under it".
- **Location:** Design :217-219 names `_attempt`, `_describe`, `_fallback` and `_quiet_log`, then says "The other steps
  already hold (boundary_probe.py)".
- **Evidence:** the probe's 10 cells do list the steps with their guards: `_attempt`, `_describe`, `_fallback` /
  `_name_of`, `_detach`, `_order_refusal` + `_surface`'s raise, `_labels_result`, `_run_tap`, the two callback logs,
  `_keep_proof` / `registration_proof`, and Out of model 9. Re-running it gives exit 0 and the same output as
  `runs/boundary-contract.txt`, apart from random task ids. But that file is not a row in any table, so
  `redruns.sh check` never reads it. The same holds for `sweep-contract.txt` and `frames-contract.txt`, which is
  existing precedent.
- **Fix:** add one line in the Design listing the steps and their guards (C1-01 changes the `_detach` entry), or add a
  guard row for `boundary-contract.txt`.

### C1-03 INFO: text outside the fold was condensed to stay under the byte cap, and two log pointers are loose

- **Location:**
  - Revision log :1196-1203: the r1-r8 entries are replaced by commit pointers.
  - Scripts section :1191-1194: the r4/r6/r7 notes on the selftest planted cases and the MP-reason pinning are dropped.
  - Design :201-203: the frames_probe frame list is condensed.
  - Sizing: the "Plan length" pointer is dropped.
- **Evidence:** `git diff 4b7256e ecb2169`, hunks @@ -1180,36, -1163,14 and -201,3.
  - The r9 log says "detail in the step report", but `.planning/cloud/STEP-REPORT-hub-ha1.md` at ecb2169 has no r9 /
    review-r1 section; its last section is "## B2-01 fold".
  - "r4 HA-2 fold" has no commit; it is 35ed215.
  - No clause, row or MP was lost: the anchor sweep has 137/137 rows, and the precheck counts 143 rows.
  - This matches B3-02's precedent.
- **Fix:** add 35ed215 to the r4 pointer. Either have the orchestrator's step report carry the r9 section, or say
  "detail: REVIEW-r1.md + this log".

### C1-04 INFO: `_fallback`'s inner bare text and the 100-character cut are only in the sketch

- **Location:** Public surface :105 (text format) and Design :217 state `TapContext.<op> failed: <Name>`. The sketch's
  `_fallback` also cuts `<Name>` to 100 characters and has a second fallback, the bare `TapContext.<op> failed`.
  `boundary_probe` cell 3 pins the cut, and N-126 pins only the `def` line.
- **Related point:** `_describe` builds the full f-string before cutting it to 300 characters. A very large exact-str
  argument costs a full copy, and a `MemoryError` there falls back correctly.
- **Fix (optional):** state both in the text-format row, and slice `detail` before concatenating.

## Brief checklist

- **F1 (D-2834):** held.
  - `_attempt`: `_detach(exc)` first, then a guarded `_describe`, then `_fallback`. See :50, :185-187, Task 2 checklist
    :501, N-125, N-126 and the sketch at :304-324.
  - The Design states it as a runtime guarantee (:217).
  - The "cannot raise" claims are gone. Grep for `cannot raise` finds none about `_describe`; N-65 now reads "may raise:
    guarded"; :188-189 reads "it can raise ... `_attempt` guards it".
  - Probed from app code: `LookupError(10**5000)` from a kit input (R10) and from the Discord call (R9 and
    boundary cell 1) each give exactly `TapError: TapContext.ack failed: LookupError`, with no walker hit.
  - Huge str args: a single arg is returned as is and then cut. With several args, `repr` allocates in proportion to
    their size, and a `MemoryError` there is caught by the guard and falls back. A huge class name is cut at 300 (or at
    100 in the fallback). A metaclass `__name__` never runs.
  - The saved red variants re-run identically: R9 and R10 `describe_unguarded` (PR9d, PR10c). MP34 has its own reason
    patterns.
- **BOUNDARY:** every listed step holds on the contract sketch (boundary_probe exit 0, re-run) except `_detach`, which
  is C1-01, the F1 class.
  - Also checked: `_surface`'s raise (exact str text), `_order_refusal` / `_state_of` (exact types), `_run_tap`'s close
    (pops by an int), `_quiet_log` (the class name only; the details are hub values), and `_keep_proof` (it calls
    `registration_proof`, which is fully guarded, with names read through type's C getter).
- **FOLLOW-UPS:** all held.
  - codex F1 + claude F5: `CASES` grows from 11 to 20. Cases added: `ack-`, `finish_after_ack-` and
    `finish_first-bindrefused` (S7, S8, S9); `reply_before-` and `reply_after-deleted`; and `ack_disabled`,
    `_embedkey`, `_embedvalue` and `_embeddepth-refused`. Each checks its text prefix and that a refused op sends
    nothing (`BEFORE`). H8 adds `message-none` and `user-none`. Saved red runs: PH4b, PH8b. MPs: MP37-MP42.
  - claude F7: the wording at :33, :105 and :807 is fixed, with N-36 rewritten to match.
  - codex F2: the rule is at :637-639. I re-computed which rows have no MP from the MP table, and the list matches the
    plan's exactly: H1, H3, H6, J3, J4, J7, J9, J10, J13. Every R, H and J row has a P row. The plan also gives its
    reason for not adding a skeleton.
  - codex F3 + claude F6: the size figures match `wc -l` of the moved files: 633, 322 + 1,241, 301 and 432, about
    2,800 lines. The evidence files are counted apart (87 files; 69 probe files with 7,899 lines). Saves are Task 1
    30 + 14. Hours are 12-13 h.
  - claude F2: J1 `refused-setup`, PJ1b, MP35.
  - claude F3: N-129, H2 `after-finish-none`, PH2b, MP36.
  - claude F4: :401 is narrowed, Out of model 9 names the classes and says why (named, not reported), N-82 is
    reworded, and boundary cell 10 checks it.
- **SIZE:** 189,983 bytes, under about 190,000. On trims, see C1-03.
- **X:** totals are consistent.
  - HA-1 has 25 + 1 + 37 + 4 build rows and HA-2 has 14 + 6, for 87 rows and 43 MPs.
  - Cases: 157, of which 153 are contract plus S1, G1, G3 and G4. HA-2 has 22.
  - Probe: 391 cases (239 passed, 152 failed); `-k contract` gives 153. HA-2: 61 cases (38 passed, 23 failed); 21
    contract.
  - Anchors: 137 rows, 117 Mandated lines.
  - No other clause, row or MP is changed. The diff hunks outside the fold are the condensations in C1-03.
- **S (run from the hub checkout):**
  - `anchor-sweep.sh`: exit 0, 137 rows, 0 failing.
  - `--build`: exit 1, 127 of 137 failing.
  - `change-list.sh`: exit 0, 14 files, 0 omissions.
  - `selftest.sh`: exit 0, "every planted failure caught".
  - `redruns.sh check '^P'`: exit 0, 60 red and 6 guard rows, 0 failing.
  - `precheck-redruns.py check ... --json`: exit 0, `{"q2": [], "rows": 143, "build": 83}`.
  - I re-ran all 66 probe rows into `/tmp/c1root` with `ROOT=/tmp/c1root redruns.sh save`. `check '^P'` on them
    exits 0. Every file's `E`, `FAILED`, summary and `exit:` lines equal the saved ones once durations and addresses
    are normalised.
  - `boundary-`, `sweep-` and `frames-contract` re-run with exit 0 and the same output, apart from a random task name.
- **W:** grep for `bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) finds nothing in the task
  dir outside the briefs, REVIEW-r1.md and the PLAN-CHECK files. That includes the plan, the probes, the sketches,
  the scripts and the runs.
