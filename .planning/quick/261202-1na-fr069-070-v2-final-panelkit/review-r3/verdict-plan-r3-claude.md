REVIEW: PASS

Nothing here blocks. After the build, I found no tap on a hub-bound panel message that reaches an item callback without `PanelKit.interaction_check` running and passing. D-2827's off-loop check also can't refuse a hub clone. The four findings are small wording or bookkeeping fixes, all `[follow-up]`.

**Read:**
- **The plan:** all of it. From the revision log I read only the r2-fold and seal-pass entries.
- **Review inputs:**
  - both round-2 verdicts;
  - the step report's "Review r2 fold" and "Seal pass" sections;
  - `PLAN-CHECK-r11.md`;
  - `redruns.sh` and `selftest.sh`;
  - `red-probes/test_review_r2_probe.py`, the rows and the stand-in;
  - the saved output of that probe.
- **discord.py 2.7.1:**
  - `ui/view.py`: BaseView `__init__`, `stop`, `wait`, `_dispatch_item`, `_scheduled_task`, the View `__init__`, and ViewStore;
  - `ui/item.py`: `view`;
  - `state.py`: `store_view` and `parse_interaction_create`;
  - `client.py`: `add_view`;
  - every `store_view` caller, found by grep.
- **Base code at e1513f5:** `panelkit.py` (`_assert_registrable`, `PanelCloneView`, `PanelKit` through the hook, `_require_panelkit`) and the event handlers in `gateway.py`.
- **Other files:** the tests' self-bind sites, ECOSYSTEM §2/§6/§7, EXTENSION-GUIDE §6 at base, and the `scripts/new_consumer.py` wiring sketch.

**Not read in full:**
- `check-inputs.txt`, `anchor-sweep.sh` and `change-list.sh`. I used the outputs recorded in the step report (`STEP-REPORT-hubfix-v2.md:1497-1506`) and `PLAN-CHECK-r11.md:21-35` instead.
- `PLAN-CHECK` rounds 1–10, the older probes, and the step report before the r2 fold.
- WeatherBot is outside this checkout; my search for it timed out.

**Not run:** nothing could run in this read-only lane: no pytest, probes, `selftest.sh`, `redruns.sh`, the anchor sweep, `change-list.sh`, pyright or gitleaks. The rows that need `$YAHIR_RIG` rest on the recorded outputs, and I don't count them as broken. A run on the build would check:
- `redruns.sh check '^(R12b|R58|R59|MP2[0-2])$'`;
- `selftest.sh <fix sha>`, where part 5 should give `19 passed` (R11-04);
- `anchor-sweep.sh --build` after Task 3.

## Findings

1. **MINOR** [in-model] [follow-up] — D-2827's consumer docs don't say that on the edit route, the refusal comes after the message is already edited

- **What the docs say:** C-10 (plan:817), X-16 (plan:834) and change 13 (plan:503) all say a self-bind of an off-loop panel "raises `ValueError` at the registration point and files nothing". They name `edit_message(view=panel)` as a route.
- **What actually happens:** on that route, discord.py stores the view only after the HTTP edit (`interactions.py:1251`). By the time the error is raised, the message already shows the panel's components, and the previous bind stays filed.
- **The plan knows this:** Design (plan:124-125) and the Races table (plan:942) say it. Change 11 says it for DynamicItems (plan:501). Only the D-2827 lines leave it out.
- **Effect:** it fails closed. Left uncaught, the error goes to `on_error` → `_safe_error_edit`, which binds a fresh clone. But a consumer that catches the `ValueError` and responds again gets `InteractionResponded`.
- **Fix and red-first check:** add one clause to C-10 and X-16, and the same to change 13: "on `edit_message`/`send` this is after discord.py's HTTP call, as in change 11: the message shows the panel's components and the previous bind stays filed". C-10 and X-16 are Mandated lines, so `anchor-sweep.sh --build` fails until the clause is written.

2. **MINOR** [in-model] [follow-up] — Change 16 puts the consumer's repin test run "before the tag", but ECOSYSTEM's repin comes after the tag

- **What the plan says:** change 16 (plan:506) and Task 3 (plan:295) say a double the grep misses "fails LOUDLY … in the consumer's repin test run, before the tag".
- **What ECOSYSTEM says:** §6 steps 3-4 (`ECOSYSTEM.md:184-186`) cut the tag first. The repin then bumps `[tool.uv.sources]` to that tag, runs `uv lock`, syncs, runs the tests, and deploys. Consumers pin tags only (:46, :196), and tags can't be changed (:194-195).
- **No pre-tag test run exists:** the plan defines no pre-tag repin, and its own known limit says the only pre-tag check is the grep (plan:487).
- **Safety still holds:** the fix lives in the consumer's tests, so the hub tag stands, and those tests run before the deploy.
- **Fix (recommended):** reword to "fails loudly in the consumer's repin test run (ECOSYSTEM §6 step 4: after the tag, before the deploy); the fix is in the consumer's tests, so the tag stands".
- **Alternative:** add a pre-tag trial run of the consumer's tests against the fix sha to the SUMMARY/STEP-REPORT checklist. That would also catch R11-05's self-bind, if the consumer's tests drive one.
- **Red-first check:** a grep for `repin test run, before the tag` over the plan, SUMMARY and STEP-REPORT returns 0 hits.

3. **MINOR** [threat-model-gap] [follow-up] — Out of model doesn't name an item class that changes what `item.view` returns

- **The boundary:** the plan's trust boundary is the gate of whatever view `item.view` returns (threat model, plan:53-56 and :65-66).
  - discord.py dispatches through it: `item.view._dispatch_item(...)` (`ui/view.py:1083`).
  - `Item.view` simply returns `_view` (`ui/item.py:177-179`), which `_update_view` sets (:206-207).
- **What's named:** item 7 covers re-pointing an item through `View.add_item` (plan:480). Item 4 covers item code that overrides `_refresh_state` or `_run_checks` (plan:477).
- **What's missing:** a contributor's own Item subclass can override `view` or `_update_view`. Its taps then go to another view's gate, and no hub check sees it: `_bindable` and `_assert_registrable` walk the children only to look for DynamicItems.
- **Who can do it:** only consumer item code, which is outside the actor model. A Discord user can't open this route.
- **Fix:** widen item 4 to cover the whole case instead of adding one more name (dev-policy rule 2): "a contributor's own Item subclass is consumer code; whatever it overrides on discord.py's dispatch path (`view`/`_update_view`, which pick the gate; `_refresh_state`/`_run_checks`, which run before it) is not claimed".
- **Red-first check:** item 4 is copied verbatim to EXTENSION-GUIDE §6, and X-9's sed matches item 4's current opening words (plan:675). Update X-9 as well; the anchor sweep then pins the new text.

4. **INFO** [in-model] [follow-up] — Sizing's plan length is stale

- Sizing says "Plan length: 1150 lines, 266910 bytes" (plan:973). The file is 1163 lines at HEAD.
- The seal pass added the known-limits block and its log entry, but its log entry says "Sizing unchanged" (plan:1161).
- Every other size claim reproduces (answer 5). Only this one number needs refreshing.

## Answers by question

1. **Round-2 findings: all 9 are closed, none moved.**

| Round-2 finding | Where the plan holds it now |
|---|---|
| RV-003419 F1, and RV-003423 F6's third bullet | R58 (plan:385), MP21 (:411), the A-37 note (:569) |
| RV-003419 F2 = RV-003423 F4 | change 16 (:506), Task 3 (:295), selftest part 5 (`selftest.sh:324-445`); wording issue in finding 2 |
| RV-003419 F3 = RV-003423 F5 | route-g row (:919), registration-point qualifier (:910), R5 renamed (:357, :373, :798, :643), effort basis 54 + 26 (:988) |
| RV-003423 F1 | MP4c narrowed (:392), R12b[owner@registration] (:364), A-47 (:579, :727), MP20 (:410) |
| RV-003423 F2 | R54 and Task 1 (b') use the shared door text (:382, :278) |
| RV-003423 F3a | D-2827: A-48..A-50 (:580-582), R59 (:386), MP22 (:412), change 13, C-10, X-4, X-16; doc gap in finding 1 |
| RV-003423 F3b | change 13 and X-17 (:503, :835) |
| RV-003423 F6 | MP7 (:395), MP18 per class (:408), door rule names a line (:278, :378), `type: ignore\|pyright:` count (:289) |

2. **D-2827 is right against discord.py 2.7.1.**
   - **Where the future comes from:** `BaseView.__init__` creates the stop future only when a loop is running (`ui/view.py:243-248`). Nothing sets it back to `None`: `stop()` resolves it (:655-656) and `wait()` creates it (:700-701). `_dispatch_item` drops every tap when it is `None` (:622-624).
   - **Every bind route reaches the check:** every `store_view` caller goes through `ViewStore.add_view`, which runs the hook first (:941). So the refusal happens before anything is filed.
   - **A hub clone is never refused:** `build_render_view()` refuses to run off the loop, and `View.__init__` calls `BaseView.__init__` (:761-762). So every clone the hub binds has a future, the foreign-loop case R18 included.
   - **Existing tests are safe:** the tests that self-bind a panel build it inside `asyncio.run` (`tests/test_panel_gate_one_door.py:188-228`), so the new check leaves them green.

   **D-2840:** change 16's narrowed wording is true, apart from "before the tag" (finding 2).
   - Part 5 shows that the grep misses all 9 spellings, and that the fixture fails when the door is opened.
   - At the plan head the library is still e1513f5. There, 7 of the 9 doubles are specced on `PanelKit`, so they pass `isinstance` and are refused only by the six-name method compare that v2 deletes. The fixture's regex `must (be|return) a PanelKit` (`selftest.sh:355`) matches that refusal text too. R11-04 already says this.
   - The v2 outcome still follows: a specced mock is R54's class-property case, since `type()` is a Mock subclass while `__class__` reports the specced class.

3. **Routes.** discord.py has two ways for a tap to reach code:
   - `dispatch_view` → `item.view._dispatch_item` → `_scheduled_task`, which runs the gate before the callback;
   - the global DynamicItem map (:1043-1052), which runs only the item's own check (:1031).

   The hub registers no `on_interaction` listener. Its only event handlers in e1513f5's `gateway.py` are `setup_hook`, `on_ready`, `on_resumed`, `on_disconnect` and `on_message`.

   After the build:
   - every hub bind's view is checked by `_bindable` right before the Discord call, and checked again at the hook;
   - every clone's gate delegates to an exact `PanelKit` owner that can't be changed.

   I found no in-model route. Out of model items 1–9 and the known limits cover the rest. The truths, threat model, How-skipped (:905-927) and changes 12–14 state this consistently, except for the unnamed case in finding 3.

4. **New rows and proofs.**
   - **Red at e1513f5:** R12b[owner@registration] (62 of 68 params), R58 and R59 all fail on their own assertion there (probe output :140-144).
   - **One line per proof:** MP20, MP21 and MP22 each remove only their own line (stand-ins in the probe at :124, :118 and :133). The saved stand-ins fail 68, 1 and 2 cases respectively, and the control passes (`PLAN-CHECK-r11.md:33`).
   - **Seal-pass predictions:** R42's 3 violations and R43/R49's 9 match the door rule the seal pass wrote down (step report :1487-1495).

5. **Consumer impact and size.**
   - **The counts reproduce by grep:** 55 R rows + 26 MP rows = 81 table rows (34 red-first R + 21 guards), 153 anchors, and 54 + 26 = 80 saved runs.
   - **Change scope is complete for D-2827:** it touches only `panelkit.py`, the new test file, CHANGELOG and EXTENSION-GUIDE. No other test self-binds an off-loop panel, and the scaffolder's wiring sketch (`scripts/new_consumer.py:199`) doesn't self-bind either.
   - **The change list is true** apart from findings 1–2, and R11-05's known limit is stated honestly.

REVIEW: PASS
