REVIEW: PASS

None of the six findings blocks the unit's promise: I found no in-model tap that reaches a callback without `PanelKit.interaction_check`. But two of them mean the plan, as written, can't pass its own Task 2 gate (findings 1 and 2), so they should be fixed before the build starts.

**What I read:**
- The whole plan (1060 lines), both round-1 verdicts, `PLAN-CHECK-r9.md` and `PLAN-CHECK-r10.md`.
- The step report's "Review r1 fold", "fold b" and "fold c" sections.
- `redruns.sh`, `selftest.sh`, and the `change-list.sh` diff since `19dcedb`.
- The rig's `precheck-redruns.py`. I read it in the yahir-rig clone (`docs/triage/`); I couldn't print `$YAHIR_RIG`, so I assumed that's where it points.
- Probes: all of `test_fold_r1_probe.py` and `test_fold_d_probe.py` with their saved outputs; R1–R4, R12a/b and the AST prototype from the pending and r3 probes.
- Base code at `e1513f5`: `panelkit.py`, `gateway.py` (through summon's pin step), the one-door test doubles, the AST guard's door rule and `IN_PLACE_EDITS`, CHANGELOG 0.4.0, EXTENSION-GUIDE §6, and the pytest/pyright settings in `pyproject.toml`.
- discord.py 2.7.1: `ui/view.py` (BaseView, View, ViewStore, `dispatch_view`, the DynamicItem path, `from_message`), `interactions.py` `edit_message`, and every `store_view` caller.

**Not read in full:**
- `PLAN-CHECK-r1..r8.md` and `PLAN-CHECK.md` (searched only).
- `check-inputs.txt` (searched only) and `anchor-sweep.sh`.
- The owner probes and their outputs, and most of `test_v2_pending_probe.py`.
- The step report's fold d section (`PLAN-CHECK-r10.md` covers it).
- ECOSYSTEM.md beyond §7's semver line.
- The WeatherBot consumer is outside this checkout.

**Not run:** nothing — this lane is read-only, so no tests, scripts or pyright. Findings 1 and 2 come from reading the planned code against the probes' assertions. A run would confirm them:
- **Finding 1:** run MP4c in a worktree of a correct build, then `redruns.sh check '^MP4c$'`.
- **Finding 2:** run R54's three PanelKit summon params on a correct build.

The pyright result for the B2 hook rests on the orchestrator's recorded run (STEP-REPORT:1141-1155).

## Findings

1. **MINOR** [in-model] [follow-up] — MP4c can't meet its marker, so Task 2's `redruns.sh check` can't pass as written

- **What MP4c does:** it removes the door's shadow check and `_bindable`'s owner shadow check. Its marker lists `R12b[panel@setup_hook] R12b[panel@summon] R3[panel-dict-write]` (plan:369-371).
- **Why two of those stay green:** `_assert_registrable` keeps its own `_refuse_shadows(owner)` (plan:240, :276). At setup_hook nothing happens between `_bindable` and `client.add_view`. So the panel's dict-written shadow is still refused inside `client.add_view`, before anything is filed.
  - R12b[panel@setup_hook] still gets its TypeError and an empty store (`red-probes/test_v2_pending_probe.py:489-495`).
  - R3[panel-dict-write] still gets "refused at setup_hook" with the unlisted item never filed (:93-143).
- **The plan already says this elsewhere:** it uses exactly this reasoning to keep MP16/MP17's setup_hook params green (plan:385-386).
- **Only one listed row turns red:** R12b[panel@summon], because the fake channel's `send` records the view before filing it (base `tests/test_panel_gate_one_door.py:325-329`).
- **Why it now fails the gate:** since fold C1, an MP file passes only if every listed row has a FAILED id (`redruns.sh:175-184`). So Task 2's done criterion (plan:278) can't be met.
- **Related gap:** no row pins `_assert_registrable`'s `_refuse_shadows(owner)` on its own. R12b has no `owner@registration` target (plan:345), and deleting that line leaves every row green, even though truth 4 and How-skipped:863 claim it.

Fix and red-first:
- Narrow MP4c's marker to `R12b[panel@summon]`. Or have MP4c remove the registration point's owner line too; then all three listed rows turn red.
- Add an R12b target `owner@registration`: a clean clone whose panel carries a dict-written shadow, then `store.add_view(clone, 1000)`, expecting TypeError and nothing filed. On `e1513f5` it is red for every name outside the six gate names.
- Give that line its own mutation proof.

2. **MINOR** [in-model] [follow-up] — R54's three PanelKit params at summon can't pass on a correct build

- **What R54 expects:** R54 and Task 1 (b') require the refusal text `must be a PanelKit (the operator-gated panel view); got` "at the doors" (plan:267, :363). The probe's `DOOR_TYPE_TEXT` is the same (`test_fold_r1_probe.py:41`, :266).
- **Why summon never matches:** that wording is setup_hook's door string. Summon's door string is the kept `"summon_panel: panel_factory must return"` (G-14, plan:562; base `gateway.py:315`), and `_require_panelkit`'s text is unchanged (plan:276).
  - So the correct v2 refusal reads `summon_panel: panel_factory must return a PanelKit (the operator-gated panel view); got _PastFinalPanel. ...`, which R32 pins (plan:408).
  - After Task 2, R54[PanelKit-mixin-summon], [PanelKit-bases-summon] and [PanelKit-class-property-summon] fail with "refused for another reason", and Task 2's suite gate (plan:277-278) fails.
- **Why no round caught it:** on `e1513f5` these params already fail that same assertion (fold-r1-probe-output:21, :29, :37), so the probe looked as predicted.
- **Fix:** match `a PanelKit \(the operator-gated panel view\); got _` at both doors. The `e1513f5` red reason still holds, because `e1513f5`'s text reads "with its own operator gate". Red-first check: R54's summon params on the built tree.

3. **MINOR** [in-model] [follow-up] — The consumer change list leaves out two v2 behaviour changes

(a) A consumer's own bind of a PanelKit built off-loop silently drops every tap.
- Change 13 and Task 3's guide text keep a consumer's own bind of the PanelKit (`client.add_view(panel)`, `edit_message(view=panel)`) as supported: "still gated by its own `interaction_check`" (plan:473, :284).
- But v2 deletes the arming (plan:243). A PanelKit built off-loop — the FR-070 case the guide calls "fine" (X-4, plan:633) — has no stop future. discord.py then drops every tap on a message where that panel is self-bound, and logs nothing (`ui/view.py:243-248`, :622-626).
- At `e1513f5` that path worked, because setup_hook armed the injected panel (base `gateway.py:171-173`).
- Nothing gets past the gate; the message just goes silently dead, which is the FR-070 symptom.

(b) Contributors now run again at each door.
- setup_hook and summon now call `panel.build_render_view()` (plan:553, :558). At `e1513f5` contributors ran only at construction and on re-render (base `panelkit.py:83-87`, :441-460).
- Round 1 asked for a line on this (`verdict-plan-r1-claude.md:74`); none was added.

Fix:
- Add both to change 13 and the guide. For (a): "self-binding a PanelKit built off the loop drops every tap; re-render with `self.view.owner.build_render_view()`".
- Red-first row: build a PanelKit off-loop, self-bind it with `store.add_view(panel, 1000)`, then have the operator tap. Today that gives `hits == []`. Pin whichever outcome is chosen: the documented drop, or a loud refusal.

4. **MINOR** [in-model] [follow-up] — The pre-tag test-double grep is a growing spelling list (R9-01 still open)

The grep `spec(_set)?=Panel(Kit|CloneView)|create_autospec\(Panel(Kit|CloneView)` (plan:476, :284) misses these spellings, all of which the exact types refuse (plan:472, :787):
- module-qualified forms, e.g. `MagicMock(spec=panelkit.PanelKit)`;
- the spaced form `spec = PanelKit`;
- a positional spec, `Mock(PanelKit)`;
- `create_autospec( PanelKit` (with a space);
- `patch.object(..., "PanelKit", autospec=True)`.

This list has grown three times already (R7-05 → R8-03 → R9-01; `PLAN-CHECK-r9.md:52-56`). Dev-policy rule 2 says to narrow the claim rather than keep adding spellings. Change 16 could say: "a double the grep misses fails with `TypeError` at a door in the repin's test run, before the tag." Red-first: a selftest fixture containing the missed spellings, with change 16 reworded to match.

5. **MINOR** [in-model] [follow-up] — Two How-skipped rows still disagree with Out of model 3/5/9 (R9-02, R10-01)

- **Row :870 overclaims.** It says a `__class__` reassignment "fails the exact-type checks at the next bind". But Out of model 5 and 9 (plan:453, :457) say a reassignment into exactly `PanelKit` or `PanelCloneView` passes those checks.
- **Row :861 under-claims.** Its qualifier is "(at the doors and hub binds; Out of model 3)", yet it lists `_assert_registrable` among its mitigations, and truth 1 (plan:30) covers the registration point.

Both are the wording leftovers already flagged in `PLAN-CHECK-r10.md:52-59` and `PLAN-CHECK-r9.md:58-62`. Rewording the two cells is enough; no row is needed.

6. **INFO** [in-model] [follow-up] — Mutation-proof precision notes (each a one-line plan edit)

- **MP7 (plan:374)** predicts `R6[*-plain-view]`, but only the setup_hook and summon params will turn red. Without the type clause, `view._owner` on a plain View raises AttributeError, and `on_command`'s error handling swallows it at S1-S4 (base `panelkit.py:608-612`, :711-719). The marker still passes; the prediction is overstated.
- **MP18's marker `R56[vars-write]` (plan:387)** is one group covering both classes. MP15 was split per class for exactly this reason (R7-04, plan:384). Use `R56[PanelKit-vars-write] R56[PanelCloneView-vars-write]`.
- **A-37's exact half has no row of its own.** That is `type(owner) is not PanelKit` in `_assert_registrable` (plan:539).
  - R10's owner is a plain View, which `isinstance` would refuse too (plan:396).
  - R54 binds the subject itself at registration (plan:363).
  - The route needs the `_force_owner` lever (Out of model 1), so this is defence in depth. An R57-style param would close it.
- **R49's door-removed mutants** must report "exactly the mutant's own file:line" (plan:267, :359). But the inherited door rule reports `registration door X does not call _require_panelkit` with no line (base `tests/test_panel_view_sites.py:434-436`; probe :916-921). The plan should say which line the door rule reports — for example, where `_bindable`'s owner argument is bound, which is the line the mutant edits.
- **"Nothing broader" counts only `pyright: ignore` (plan:278).** A bare `# type: ignore` would pass that check, and pyright honours it by default (`pyproject.toml` doesn't disable it). Count `type: ignore|pyright:` instead.

## Answers by question

1. **Round-1 findings: all closed, none moved.**

   | Round-1 finding | Where it is now held |
   |---|---|
   | codex F1/F4 and claude F1 | Exact types: R53, R54 per site, MP15 per class, R57/MP19 for `__init__`'s halves |
   | codex F2 and claude F6 | Rule 1b: R55 and five R48 rows |
   | codex F3 | B2 property hook: R56, MP18 |
   | claude F2 | Out of model 7/8, plus X-12/X-13 |
   | claude F3 | Wording fixed: "live until the next bind" is gone; truths 4 and 6 narrowed |
   | claude F4 | R6 B5 kinds, MP16/MP17 |
   | claude F5 | The red-marker column |
   | codex F5 | The path-token lookahead in `change-list.sh` (:31-33), plus a selftest plant |
   | codex F6 | Counts reproduce |

   The new defects are findings 2 (R54's summon text) and 3b (the round-1 "worth a line" note on contributors).

2. **Routes.** Every way a tap reaches a callback goes through one of two paths:
   - `dispatch_view` → `item.view._dispatch_item` → `_scheduled_task`, which runs the gate before the callback;
   - the global DynamicItem map, which runs only the item's own check.

   `View.from_message` builds items with no-op callbacks, so it reaches no panel callback. After the build:
   - A hub-bound message holds only exact clones whose owner is an exact, fixed PanelKit.
   - Instance shadows are refused at the bind and again at the registration point.
   - Every `store_view` caller converges on `ViewStore.add_view` → the hook; `ui/view.py:941` is the only call.
   - Every former `isinstance` check is now exact: A-35 to A-39, plus the A-29 predicate.

   I found no in-model route that skips `PanelKit.interaction_check`. What remains is Out of model 1–9. Every statement of the guarantee agrees except the two How-skipped cells in finding 5.

3. **B2 hook as a property.**
   - **discord.py's call still works:** it looks the hook up on the instance (`ui/view.py:941`), and a property is a data descriptor.
   - **An instance-dict entry is refused:** a `vars()` entry changes nothing and is itself refused as a shadow. Set, delete and `object.__setattr__` all reach `_hook_is_fixed`. `View.__init_subclass__` ignores the property.
   - **Type-cleanliness:** this rests on the orchestrator's pyright 1.1.411 run (13 diagnostics, only the known `reporting.py` one new). The ignore names one rule on two lines; finding 6 covers enforcing "nothing broader".

4. **Rows and proofs.**
   - For R rows, `redruns.sh check` now rejects a body crash that has a pytest summary: every failure section must match a reason pattern (`redruns.sh:185-200`; selftest plant at `selftest.sh:292-296`).
   - MP rows are checked per listed row, but not by reason.
   - MP15 (per class) and MP19 (the fold d simulation) hold. MP4c does not (finding 1), and three R54 params can't go green (finding 2).
   - Rule 1b holds from an empty allowlist for alias calls, `functools.partial`, `call_soon`, `getattr(client, "add_view")`, dunder access and decorators. Computed strings are Out of model 6.

5. **Consumer impact and size.**
   - **Test doubles:** the exact types do refuse `MagicMock(spec=...)` and `create_autospec(...)`, because `type()` of a mock is a per-instance Mock subclass.
   - **Consumer list:** the grep misses some spellings (finding 4), and the change list lacks two behaviour changes (finding 3).
   - **Change scope:** my own grep of the tests for instance writes, subclasses and direct `PanelCloneView(` constructions matches the table.
   - **Size:** the counts reproduce — 76 rows (32 R and 23 MP red-first, 21 guards) and 144 anchors (46+16+3+53+9+15+2). The 10.25–13 h estimate is honest (the checker said 10.75–13.5 h); findings 1, 2 and 6 add minutes, not hours.

REVIEW: PASS
