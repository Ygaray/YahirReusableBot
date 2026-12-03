REVIEW: PASS

The folds hold. All seven of my round-1 findings (RV-003429) are fixed in the plan text, with a row where one was asked for. Every tap-path channel the folds touched is pinned by a row with a saved red run. I found no in-model way for app code to get a discord object, or any failure other than one TapError. All findings below are follow-ups. On this strict bar the round passes, and each one gets fixed in the unit before merge.

**Round-1 findings: where each now lives** (`PLAN` = `.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md`)
- **F1:** fixed in the shape ruled.
  - `_attempt` calls `_detach` first, then `_describe` under its own try, then `_fallback` (PLAN:185-191, :50, runtime guarantee :222-227; `tap_sketch.py:324-330`).
  - Rows R9 `describe-int-over-limit` and R10 `int-arg-over-limit` (PLAN:663-664), red runs PR9d :598 and PR10c :604, MP34 :728.
  - No "cannot raise" text is left.
- **F2:** J1 `refused-setup` (:705), PJ1b (:611), MP35 (:729). v2 keeps its door check inside `setup_hook` (v2 anchor G-6), so the case still holds after v2 lands.
- **F3:** `state.clone` is set only by ack and `finish("clone")` (:103, N-129 :987; `tap_sketch.py:493-494`). Covered by H2 `after-finish-none`, PH2b and MP36.
- **F4:** the claim is narrowed (:409) and the classes are named in Out of model 9 (:791-793). See finding 6.
- **F5 (and codex F1):**
  - `CASES` now has 20 entries (:242-246); `_bindable` is forced to refuse at S7-S9 (`test_ha1_probe.py:162-169`).
  - Each refused case pins its text and asserts no Discord call (`:788-791`).
  - H8 covers the no-message and no-user returns; MP37-MP42.
- **F6:** re-derived (:1200-1208). "About 2,900 lines" is within ~5% of my own count from the moved files; docs plus gateway land nearer 200 lines than 160. 12.75-13.25 h is plausible. I'd call it honest.
- **F7:** "a call that matches the signature" now appears at :33, :105 and :825.

**Tap path, re-derived on the changed code**
- **`_describe`, `_name_of`, `_fallback`:** run no app method.
  - The class name is read through type's C getter and copied with `str.__str__`, so a str-subclass name runs nothing.
  - The detail is `BaseException.__str__`, built only when every arg is an exact str or int.
  - The text is f-strings over exact strs.
  - They can only raise ValueError (digit limit) or MemoryError, and `_attempt` guards both.
- **`_detach`:**
  - The three cuts are C descriptors and run before `tb` is dropped and before any frame check.
  - App code that runs during the walk (the frame check's `__eq__`, or finalizers that `frame.clear()` triggers) sees the links already cut.
  - `_detach`'s locals reach only the app frame's traceback entry.
- **`_quiet_log`:** hands log processors only ints and exact strs. The hub binds nothing into structlog context (grep of `yahir_reusable_bot/`).
- **Token-keyed tap state:** unchanged by the folds apart from `_run_tap`'s log call.

**New rows (item 3)**
- Each new case fails on its own assertion on its sketch variant: PR9e, PR10e, PR10c/PR9d, PR10d, PR7b, PH2b, PH4b, PH8b, PJ1b.
- Each has an MP whose reason matches that text. `redruns.sh` lets an MP turn extra cases of a listed row red, so MP44 also reddening `globals-check-records` is fine.
- The Task 1 build rows fail on the ruled import crash; their behavioural red is in the probe runs and the MPs (PLAN:642-651).

1. **MINOR** [in-model] [follow-up] — No row catches `_detach` doing the walk first and the cut second in two separate `try`s; the "cut before any frame check" order is only pinned against the one-`try` version
- The claim is at PLAN:196-198 ("in their own step BEFORE any frame check") and :204-205.
- MP44 (:738) and PR10d (`tap_sketch.py:361-376`) only test the one-`try` version.
- A build with two `try`s, walk first, passes every row:
  - `_NameKey.__eq__` (`test_ha1_probe.py:561-568`) records only the RuntimeError it raises.
  - The walker runs after the ack (`:681-682`), when the late cut has already run.
  - Cell 4b only checks the links after `_detach` returns.
- In that build, app code running during the walk would see `sys.exc_info()` with the traceback still attached. Its head is `_attempt`'s frame, which holds `state` (interaction, kit). That app code could be the frame check's `__eq__`, or a finalizer run by `frame.clear()` on an app value a hub frame held, such as the `by_name` result or a `command_names` entry (`panelkit.py:422-436`).
- Fix (red-first):
  - Have `_NameKey.__eq__` also record `sys.exc_info()[2]`; it is None on `contract`.
  - Add a sketch variant `cut_after`, saved red, and a matching MP.

2. **MINOR** [in-model] [follow-up] — EXTENSION-GUIDE §6 still copies only Out of model items 1-5 and 9-13, so item 3's new pointer to item 14 dangles and the listed exclusions are incomplete
- Task 3 (PLAN:518) is unchanged since r8.
- r10 added item 14 (:807-808), the exclusion that bounds "whatever the app's value".
- r11 made item 3 say "is item 14" (:778-779). In the guide, item 3 would point at an item that isn't there, and items 7, 8 and 14 would be missing.
- The CHANGELOG sends readers to §6 for "what it excludes" (:825-827).
- Also loose:
  - The Out-of-model header says the list is also in the slots.py module docstring (:751), but Task 2's checklist doesn't ask for it (:509).
  - N-70's description still states the r9 order (:935). C2-02 and IC1-03 both raised this and it is still open.
- Fix: copy items 1-14, or add 7, 8 and 14 and fix the pointer. Say what the module docstring holds. Reword N-70 to "cuts the three links, then clears the finished hub frames".

3. **MINOR** [in-model] [follow-up] — Two fold sentences claim more than `_detach` does
- **PLAN:205-206** says the exception the frame check records "reaches no hub frame via `_detach`".
  - Its traceback actually starts at `_detach`'s frame and passes through `_is_hub_frame`'s; both are hub frames.
  - What holds, and what R10 asserts (`test_ha1_probe.py:681-682`), is narrower: neither frame holds a discord object, and nothing reaches `_attempt`'s frame.
- **Truth :34** says each kit-input exception is `_detach`ed "before app code runs again".
  - The cut is. The walk itself runs app code before it finishes.
- A reviewer holding the build to the literal text would reject correct code.
- Fix: state the property the rows actually check.

4. **MINOR** [threat-model-gap] [follow-up] — "Whatever the app's value" (:33, :222) goes further than Out of model 3 for a BaseException raised by app code the hub runs
- `_detach`'s walk and `_quiet_log` catch only `Exception` (`tap_sketch.py:394`, `:124-127`).
- A `SystemExit` from the frame check's `__eq__`, or from a log processor called in `_labels_result`, escapes `_attempt` raw, with `_attempt`'s frame on its traceback.
- Out of model 3 (:776-779) names on_tap, kit inputs, the Discord call and formatting, but not these two. Item 2's "a raising one stops in `_quiet_log`" (:765-766) is only true for Exceptions.
- Both cases need deliberate app code (item 14) or the app's own logging config, so nothing gates. This is the same shape as item-check note 2, which r11 answered by naming formatting.
- Fix: one general sentence putting such BaseExceptions under item 14. Don't widen the catch, since cancellation has to propagate.

5. **MINOR** [out-of-model] [follow-up] — HA-2's "never raises" only holds when the class name is a plain str
- `_type_name` and `_class_name` (`proof_sketch.py:67-72`) return the class name uncopied.
- The f-strings at :184, :195 and in the fail-closed branches (:225, :265, :281) can run a str-subclass name's `__format__`, and `sorted` at :198 runs its `__lt__`.
- Suppose a filed view class and the exception class its `__format__` raises both have such names. Then `registration_proof`'s own `except` raises again (:224-225).
  - `_keep_proof` raises at the end of setup_hook.
  - `registration_mismatches(fresh=True)` raises to the caller.
- That contradicts :377, :378, :428 and Out of model 10. IC1-05's "fails closed" is true only when the raised exception's own class name is a plain str.
- It fails loud and needs deliberately built classes, so it's a follow-up.
- Fix: reuse `_name_of`'s `str.__str__` copy in both helpers, and add a J12 case where both class names are str subclasses.

6. **INFO** [out-of-model] [follow-up] — Out of model 9 gives a wrong reason for not reporting these item classes
- It says "a report would read through it" (:791-793).
- It wouldn't have to: scanning the class dicts of `type(item).__mro__` through type's own descriptors finds `view`, `_view` or `__getattribute__` without running the class's code.
- Naming the classes was an allowed choice, so F4 stays closed. Only the stated reason needs changing.

**Not read, so not judged**
- Re-saved run files other than `R10-walk_first.txt` and `boundary-contract.txt`
- The BRIEF and CHECKER-BRIEF files
- PLAN-CHECK-c1 and c2 in full
- `model.py`
- `frames_probe.py`, `sweep_probe.py`, `expand-cells.py`, `ha1_harness.py`
- The sources of `anchor-sweep.sh`, `change-list.sh` and `selftest.sh`
- `tap_sketch.py:440-668` outside the r9-r11 hunks
- `test_ha2_probe.py` outside J1

**Not run (read-only lane):** every probe, all four scripts, the rig's `precheck-redruns.py` and `model.py`.
- A run would confirm the 63 red / 6 guard and 161 failed / 270 passed totals the step report gives.
- A run of the current rig checker would confirm its captured-output strip (`precheck-redruns.py:50-52`, `:100`) clears item-check note 6. I read that code but couldn't run it.
- For finding 1, a run would show a `cut_after` variant passing every R10 case today.

REVIEW: PASS
