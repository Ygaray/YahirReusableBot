# Plan check r1 — quick 261202-1na (FR-069/FR-070 v2, final PanelKit)

## ISSUES FOUND

Plan checked: `.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md` (498 lines), against repo HEAD 09101e7 (library code at e1513f5), discord.py 2.7.1 in `.venv`, and the standing-order artifacts in `check-inputs.txt`.

```yaml
issues:
  - id: V-01
    severity: WARNING
    dimension: Task completeness (verify command)
    description: >
      The automated verify of Task 2 and Task 3 is `uv run --frozen pytest -q`. At e1513f5 the same
      command exits 1 ("3 failed, 376 passed", all three in tests/test_doc_drift.py). The plan's own
      Task 2 and Task 3 done clauses accept those three failures, so the verify command cannot pass
      as written even when the work is correct.
    evidence: "261202-1na-PLAN.md, Task 2 and Task 3 <verify>; /tmp/claude-0/baseline.txt tail: '3 failed, 376 passed in 6.06s' / 'EXIT 1'"
    required_property: "Each task's automated verify exits with the status its done clause requires."
    fix_hint: "Compare the failure set to the three known test_doc_drift ids (for example, pass when the FAILED set equals that list), or deselect them, and state that in the verify line."

  - id: V-02
    severity: WARNING
    dimension: Correctness of design (live route not closed or listed)
    description: >
      Owner swap after bind. The clone's owner is a plain instance attribute set in
      PanelCloneView.__init__ (panelkit.py:264, `self._owner = owner`). PanelCloneView.__setattr__
      (E4) refuses only names that resolve to non-data descriptors in the MRO, so `clone._owner = other_panel`
      is accepted after the clone is filed. The filed clone's interaction_check (panelkit.py:288-289)
      then delegates to the other panel's gate. Nothing in the plan closes this route: no row
      pins `_owner` after construction, and Out-of-model item 2 covers only shadows written after the
      last bind, not rebinding the owner.
    evidence: "panelkit.py:264 `self._owner = owner`; panelkit.py:288-289 interaction_check delegates to self._owner; plan 'Out of model' items 1-6 (no owner entry); plan Test rows (no row touches _owner after construction)"
    required_property: "Every route by which a Discord user's tap reaches a panel callback without the owning panel's gate is either closed by a row or named in the Out-of-model list (planner brief, check dimension 'route completeness')."
    fix_hint: "Either refuse reassignment of `_owner` after construction in PanelCloneView.__setattr__ and add a row to the test file, or add 'rebinding a clone's private _owner after its bind' to Out-of-model item 2 and to EXTENSION-GUIDE §6."

  - id: V-03
    severity: WARNING
    dimension: Correctness of design (stated invariant is false for part of the bind sites)
    description: >
      Lesson 6 says "a shadowed method is never executed by a check", and R4[dict-write] says the door
      checks run before calling into the panel. That holds for the doors (`_require_panelkit` runs
      `_refuse_shadows` before `panel.build_render_view()`), but not for S1-S4. There the view argument
      `self.build_render_view(...)` is evaluated as an argument expression before `_bindable` is entered,
      so `_bindable`'s `_refuse_shadows(owner)` runs after the shadowed method has already executed. The bind
      is still refused (the refusal holds, and R12b[panel@on_command] stays correct), but the invariant
      as written is wrong for four of the six sites.
    evidence: "261202-1na-PLAN.md Lesson 6; derived bind-site table rows S1-S4 (`view=_bindable(self.build_render_view(...), self)`, panelkit.py:588, 596, 606, 709); Python evaluates call arguments before the callee's body runs"
    required_property: "The stated check-ordering invariant (no shadowed method runs before its shadow check) holds at every bind site, or the plan states exactly which part is guaranteed."
    fix_hint: "Either narrow Lesson 6 to say the refusal, not the call, is guaranteed at S1-S4, or call `_refuse_shadows(self)` as its own statement before the argument expression at those four sites and extend R12b to assert the shadow body did not run."

  - id: V-04
    severity: INFO
    dimension: Key links / design (refinement of E6)
    description: >
      The plan narrows E6 rule 4a from "any non-literal `**`" to non-literal `**` in discord-importing modules, with a stated reason (R43 and the derived opaque-kwargs paragraph). The checker confirmed the premises: the three non-literal `**` calls are channels/reporting.py:52, scheduler/engine.py:112 and :123; only discord/gateway.py and discord/panelkit.py import discord; no `"view"` string constant exists in yahir_reusable_bot/. The refinement is acceptable as the one allowed refinement of E6. No change required; keep the stated reason in the plan.
    evidence: "grep of yahir_reusable_bot for non-literal `**` and \"view\"; plan 'Derived bind-site list' paragraph"
    required_property: "Any refinement of an orchestrator decision carries a stated reason in the plan."
    fix_hint: "None required."

  - id: V-05
    severity: INFO
    dimension: Task completeness (verify semantics)
    description: >
      Task 1's verify is a red run by design (`uv run --frozen pytest ...`, expected to exit non-zero). Its done clause says so, so this is consistent. Noted only because a generic verify runner would read a non-zero exit as failure.
    evidence: "261202-1na-PLAN.md, Task 1 <verify> and <done>"
    required_property: "Verify status is interpreted per task."
    fix_hint: "Mark Task 1's verify as expected-red in the verify line."
```

## Checks that passed (evidence in brackets)

- **Standing-order artifacts.** check-inputs.txt: anchor sweep 88 ok / 0 FAIL at base and --build; change list 0 omission (16 files covered); selftest all 13 planted/control cases pass. No FAIL or OMISSION to flag.
- **Bind-site list complete.** `grep` of yahir_reusable_bot for `view=`, `add_view(`, `store_view(` returns exactly the six sites: panelkit.py:588, 596, 606, 709 and gateway.py:173, 329. Each matches plan S1-S6 (line numbers, function, call). No positional view arguments exist, since discord.py keeps `view=` keyword-only on send, edit_message and edit_original_response.
- **discord.py citations.** view.py:587-600 (_scheduled_task), 622-626 (_dispatch_item), 648-672 (stop / is_finished), 940-941 (add_view calls _start_listening_from_store first), 1054-1085 (dispatch_view), 243-248 (stop future); abc.py:1707-1710; interactions.py:617-618, 1250-1251, 1102-1103; client.py:3198-3199; view.py:790-791. All verified against 2.7.1.
- **Assigned-attribute premise (E4).** Assignments in discord.py ui/view.py (22 names) have no collision with a non-data descriptor in the View MRO. Consistent with R13 and R14.
- **Design routes.** Subclass (R5), class patch (out of model 1), instance method shadow (R12a/b, R3, R4), walk_children and build_render_view routes (R1-R4), dict-written shadows (R12b), DynamicItem (R27, R28, add_item rows), persistent None map (R9), off-loop panel (R15-R18), stopped panel (R8, R9, R20), consumer re-render through clone (R23), plain-View binds (out of model 3). Each is closed by a row or listed out of model, apart from V-02.
- **Test-suite baseline.** 376 passed at e1513f5, plus the three pre-existing test_doc_drift failures, as the plan states.
- **Scope.** Three tasks, one per wave. Estimate stated as an estimate (5.5-7.5 h). Red-run column filled; no PENDING-PROBE remains. Out-of-model list, consumer change list, anchor map, derived names, Lessons S1/5/M1/12/6/1/2 and the v7 self-check trailer are present.
- **Owner ruling 1-6 and E1-E6.** Each item maps to tasks or rows (F2 rows R5/R10/R17/R25; F3 R8; F4 changes 7 and 11, the 0.x rule in Task 3; walk_children and build_render_view routes kept as R1-R4; v0.4.0 with Breaking (security) block; no tag).
- **Anchor map.** Sampled line numbers for panelkit.py (A-12 is_finished, A-22 _require_panelkit, A-23, A-24, A-25) and gateway.py (G-6 to G-16) are correct at e1513f5.
- **Removed names.** `_GATE_METHODS`, `_PANELKIT_GATE`, `_CLONE_GATE`, `_arm_view_on_running_loop`, `_armers`, `_SUMMON_ARMERS` are referenced only inside the two package files the plan changes.
- **Probe evidence.** red-probes/r3-probe-output-e1513f5.txt contains the four r3-route reasons (hits=[222]) and the two class-definition misses that R1-R5 cite.
