# Plan check r2 — quick 261202-1na (FR-069/FR-070 v2, final PanelKit)

## ISSUES FOUND

Plan checked: `.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md` (503 lines, fresh check, judged as it stands). Code checked at e1513f5 (library), discord.py 2.7.1 in `.venv`. Standing-order artifacts re-read in `check-inputs.txt`.

Round-1 issues:
- V-01 (verify command runs the 3 known test_doc_drift failures): RESOLVED. Task 2 and Task 3 verify deselect the three ids; all three exist at tests/test_doc_drift.py:154, :227, :248 and match /tmp/claude-0/baseline.txt.
- V-02 (owner swap after bind): NOT FULLY RESOLVED. Plain `clone._owner = x` is refused (R50, MP14), but deleting the attribute first is not. See R2-01 below.
- V-03 (Lesson 6 ordering claim false at S1-S4): RESOLVED. Lesson 6 now states the guarantee per site (refusal before the Discord call at S1-S4; no shadowed panel method runs at the doors), and R12b asserts refusal only for `build_render_view` at S1.
- V-04 (E6 rule 4a refinement): no change required; reason retained in the plan.
- V-05 (Task 1 red verify): RESOLVED. Task 1 `<expected>` marks the non-zero exit as the pass condition.

```yaml
issues:
  - id: R2-01
    severity: BLOCKER
    dimension: Correctness of design (live route not closed or listed)
    description: >
      The owner of a filed clone can be re-pointed at another panel's gate after the bind by a
      two-statement sequence that the planned guard does not refuse: `del clone._owner` followed by
      `clone._owner = other_panel`. PanelCloneView.__setattr__ (Task 2) refuses `_owner` only when
      `"_owner" in vars(self)`. The plan defines no `__delattr__`, so the delete removes the only
      entry the check looks at, and the following assignment is accepted. The filed clone's
      interaction_check then delegates to other_panel's gate (panelkit.py:288-289 at e1513f5, unchanged
      in v2). R50 tests only the plain assignment; Out-of-model item 2 lists only `vars`/`__dict__`/
      `object.__setattr__` writes, not deletion; must_haves truth 7 and the threat-model line both say
      the owner is fixed at construction, which is false for this route. Reproduced: a plain reassignment
      raises "PanelCloneView: the owner is fixed at construction", and after `del c._owner` the assignment
      `c._owner = "panel_B"` succeeds (pure-Python probe with the planned __setattr__ body).
    evidence: >
      261202-1na-PLAN.md Task 2 action (`PanelCloneView.__setattr__` ... "when \"_owner\" in vars(self)");
      Test rows R50 (assignment only); Out of model 2 (no deletion); must_haves truth
      "A clone's owner is fixed at construction"; grep of the plan for `__delattr__` or `del ` finds
      nothing relevant; panelkit.py:264 `self._owner = owner`, :288-289 `interaction_check` delegation;
      red-probes/owner-swap-probe-output-e1513f5.txt (the assignment route only).
    required_property: >
      Every route by which a filed PanelCloneView's `_owner` can change after its bind is either refused
      by a row (with a red reason on e1513f5 or a stated green-guard reason) or named in the Out-of-model
      list; the must_haves claim "fixed at construction" holds for every such route.
    fix_hint: >
      Refuse deletion of `_owner` once set (a `__delattr__` on PanelCloneView with the same identity-free
      TypeError text, or an equivalent single predicate shared with `__setattr__`), add a row to R50 (or a
      sibling row) that runs `del clone._owner` then the assignment and asserts `TypeError`, with
      `clone._owner is panel` and hits == [] first, red on e1513f5 by the same owner-swap steps, and add
      the `del` variant to MP14. If it is not closed, name `del`/rebinding of a clone's `_owner` after
      construction explicitly in Out-of-model item 2 and in the threat-model and must_haves wording.
    task: 2
  - id: R2-02
    severity: WARNING
    dimension: Consumer-visible claims (overstated invariant)
    description: >
      Consumer-visible change 13 says `self.view` in any panel callback is always a PanelCloneView, and
      Task 3 repeats "`self.view` is always a `PanelCloneView`" in EXTENSION-GUIDE §6. The plan's own Design
      paragraph keeps `_start_listening_from_store` for "consumer binds of a clone or of the panel itself",
      and R23 keeps a consumer self-bind of the PanelKit as a green row ("the [panel] param = a consumer
      self-bind of the PanelKit"). A consumer that calls `client.add_view(panel)` or edits with `view=panel`
      therefore gets `self.view` as a PanelKit. The guarantee the code gives is "every hub bind is a clone".
    evidence: >
      261202-1na-PLAN.md Consumer-visible change list item 13 ("always a PanelCloneView"); Task 3 action
      (EXTENSION-GUIDE §6 "`self.view` is always a `PanelCloneView`"); Design paragraph ("consumer binds of a
      clone or of the panel itself"); Test rows R23 ("[panel] param = a consumer self-bind of the PanelKit",
      green on e1513f5).
    required_property: >
      Each consumer-facing statement about what `self.view` is equals what the code guarantees: either
      "every hub bind passes a clone" with the consumer self-bind named, or the registration point refuses a
      PanelKit view and R23 is changed to match.
    fix_hint: >
      Narrow change 13 and the EXTENSION-GUIDE §6 sentence to hub binds (and name the consumer self-bind as
      the exception), or make `_assert_registrable` refuse a PanelKit view and update R23 and the Design
      paragraph to match.
    plan: null
```

## Checks that passed (evidence in brackets)

- **Standing-order artifacts.** check-inputs.txt: anchor sweep 88 ok / 0 FAIL at base and --build (the 88 anchors are the 25 A-, 16 G-, 1 I-, 34 T-, 7 C-, 4 X-, 1 E- rows of the plan, which I counted); change list 0 omission (16 files covered); selftest all 13 planted/control cases pass. No FAIL or OMISSION.
- **Bind-site list complete.** `grep -rn "view=\|add_view(\|store_view(\|\.send(\|edit_message(\|edit_original_response(\|followup\|\.edit("` over `yahir_reusable_bot/` returns exactly the six sites: panelkit.py:588, 596, 606, 709 and gateway.py:173, 329 (plus the `view=` lines that are the same calls). No positional view argument exists on send / edit_message / edit_original_response in discord.py 2.7.1 (`view=` is keyword-only).
- **Pending-probe placeholders.** `grep -c PENDING-PROBE` = 0. Every row in the Test rows table has a red-run entry.
- **discord.py citations (spot check).** view.py:243-248 (stop future created only under a running loop), :587-600 (`_scheduled_task`: `_refresh_state`, `_run_checks` and `interaction_check`, then callback, errors to `on_error`), :622-626 (`_dispatch_item` returns None when the future is None or done), :940-941 (`add_view` calls `_start_listening_from_store` first), :1054-1056 (`dispatch_view`); interactions.py:1102-1103 (`view.timeout = 15 * 60.0`); client.py:3198-3199 (`View is already finished.`); abc.py:1707-1710 (store after send). All match the installed 2.7.1 source.
- **Owner-gate and E4 premises.** panelkit.py:264 `self._owner = owner` and :288-289 delegation match the plan. Data descriptors in the MRO are assignment-forwarded (R12c, the `timeout` path), so the derived `__setattr__` rule does not refuse discord.py's own writes. Premise R13 is a green guard.
- **V-03 narrowing.** Lesson 6 and R12b now state exactly what is guaranteed at S1-S4 (refusal before the HTTP call; the argument `self.build_render_view(...)` runs before `_bindable`), which matches Python's evaluation order.
- **Route completeness (other routes).** Subclass (R5), class patch (Out of model 1), instance method shadow by assignment (R3, R4, R12a), dict-written shadow (R12b), walk_children and build_render_view routes as red rows (R1-R4, probe reasons in red-probes/r3-probe-output-e1513f5.txt), DynamicItem (R23, R27, R28), persistent None map (R9), off-loop panel (R15-R18, R20), stopped panel (R8, R9, R20), consumer re-render through the clone (R23), plain-View binds and consumer DynamicItems (Out of model 3). Each is closed by a row or listed out of model, apart from R2-01.
- **F2, F3, F4 and the owner's rulings 1-6.** F2 rows: R5 (forbidden-set names incl. `_start_listening_from_store`, `add_item`, `PanelCloneView.__init_subclass__`), R10 (registration-point clone branch), R8/R25 (nothing sent), R17 (armer cleanup). F3: R8, R20, change 10. F4: change 7 (removal), change 11 (corrected wording), Out of model 2 (shadow after last bind), ECOSYSTEM 0.x rule (E-1). Ruling 5: R1-R4 red routes with probe reasons. Ruling 6: v0.4.0, Breaking (security) block, no tag.
- **Test rows and red-first.** Each behaviour row states a red reason on e1513f5 or a green-guard reason; R13, R14 and R19 are green guards for premises; R49 and R48 are red by construction on mutants.
- **Scope.** 3 tasks, one per wave (wave 1 tests-only, wave 2 fix, wave 3 docs and release). Build-time estimate stated as an estimate (5.75-7.75 h). Tasks carry files, action, verify and done.
- **Lessons S1/5/M1/12/6/1/2 and the Self-check trailer.** Present and answered; last line is `Self-check: v7 checks=S1,5,M1,12,6,1,2 findings=5 fixed=5`.
- **Must_haves derivation.** Truths trace to D-2794 items 1-3, E1, E4, V-02, F3 and FR-070. Artifacts and key_links name the real functions and sites.
- **Stays/goes table.** Covers every mechanism the brief lists (forbidden set, `_replaced_gate_methods`, snapshots, both `__init_subclass__`, add_item overrides, `_start_listening_from_store`, `_assert_registrable`, `_require_panelkit`, `_refuse_dynamic_items`, arming helper and armers, stop/is_finished, off-loop RuntimeError, `_build_clone_view`, owner properties, CRITICAL log, AST rules 1-4).

INFO-only notes (no action required): V-04 (the scoped rule 4a refinement of E6) is accepted with its stated reason. The anchor map has no header row; the sweep parses every row, so this is cosmetic.

## Verdict

1 BLOCKER (R2-01), 1 WARNING (R2-02). The plan needs revision before execution: close the `del clone._owner` route (or list it out of model), and narrow or repair the `self.view` guarantee in change 13 and EXTENSION-GUIDE §6.
