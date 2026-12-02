# Plan check r3 — quick 261202-1na (FR-069/FR-070 v2, final PanelKit)

Fresh gsd-plan-checker (general-purpose agent told to read agents/gsd-plan-checker.md first), model **opus**.
Plan checked as it stands after planner revision 2: `261202-1na-PLAN.md` (549 lines). Library at e1513f5, discord.py 2.7.1.
Checker scratch probe: `/tmp/claude-0/checker-r3/test_holder_r3.py` (not committed; a stand-in with the planned holder shape).

## ISSUES FOUND

```yaml
issues:
  - id: R3-01
    severity: WARNING
    dimension: must_haves / threat-model claim accuracy (R2-01 second half)
    description: >
      Which writes change a filed clone's owner? Route (g), `__class__` reassignment on a filed clone,
      changes which gate the clone uses. The plan names (g) in Design (line 97), Out of model 5 (line 310)
      and Out of model 2 (line 307). Three statements of the guarantee still omit it:
      (1) the threat-model sentence (lines 59-62) says only class patching and `_CLONE_OWNERS` writes do,
      both Out of model 1; (2) must_haves truth 7 (line 26) lists a-f and declares only (e) out of model;
      (3) consumer-visible change 14 (line 328) "Not claimed" names only Out of model 1, and Task 3 writes
      the CHANGELOG from it. Lesson W1 (line 527) says every claim is worded as the one guarantee, which
      does not hold for (g).
    evidence: >
      Checker probe with the planned holder shape: clone filed at 999 in a discord.py 2.7.1 ViewStore, then
      `clone.__class__ = Rogue` (a plain discord.ui.View subclass whose interaction_check returns True), then
      a tap by user 222 -> hits=[222]; `object.__setattr__(clone, "__class__", Rogue)` gives the same result
      (`__class__` is a data descriptor, so the MRO `__setattr__` rule forwards it; View has no `__slots__`).
      Plan lines 26, 59-62, 307, 310, 328, 527.
    required_property: >
      Every statement of the owner guarantee (threat model, truth 7, change 14 and so the CHANGELOG
      "Not claimed" line, Lesson W1) names the same exception set as Out of model 1 and 5, including
      `__class__` reassignment.
    fix_hint: >
      Add "(g) `__class__` reassignment is Out of model 5" to truth 7; widen the threat-model sentence to
      Out of model 1 and 5; add `__class__` reassignment (Out of model 5) to change 14's "Not claimed".
      A row is optional since the route is already named out of model.
    task: 3
  - id: R3-02
    severity: INFO
    dimension: Security wording (S-489)
    description: >
      Out of model 4 (line 309) begins "Hostile item code"; Task 3 copies the list into EXTENSION-GUIDE §6.
      It describes a scope limit, not attack steps, and two earlier rounds accepted it; neutral wording fits S-489 better.
    evidence: 261202-1na-PLAN.md:309
    required_property: Security text reads as what is verified or out of scope, not attack wording.
    fix_hint: e.g. "Item code that overrides `_refresh_state` or `_run_checks` (both run before the gate) ...".
    task: 3
```

## Checks that passed (summary of the checker's evidence)

- **R2-01, the routes themselves: CLOSED.** Holder design (module-private WeakKeyDictionary written only by
  `__init__`, a second `__init__` refused, `owner`/`_owner` one read-only property whose setter/deleter share the
  identity-free `_owner_is_fixed` refusal) refuses routes a, b, c, f with TypeError and hits=[]; route d leaves the
  owner read unchanged (property beats instance dict) and the written entry is a shadow refused at the next bind.
  R51's 10 params are red on e1513f5 (`red-probes/owner-routes-probe-output-e1513f5.txt`). Extra routes the checker
  probed: `View.__init__(clone)` re-run (owner unchanged), wholesale `__dict__` replacement (fails closed),
  `copy.copy`/`__new__` (owner None, fails `_bindable`), deepcopy/pickle (raise), weak-key lifetime (a filed clone keeps
  its entry; an unfiled one is dropped), no clone back-reference from the PanelKit (no leak). Route e is Out of model 1;
  route g is Out of model 5 (see R3-01 for the wording gap).
- **Holder vs discord.py 2.7.1:** `timeout` forwarded to its setter, `_cache_key` written by `ViewStore.add_view`,
  `stop()`/`is_finished()` work; citations interactions.py:1102-1103, webhook/async_.py:1876-1877, ui/view.py:963,
  :233-250, :761-763 match; no `owner`/`_owner` use under discord/ui; no `__eq__`/`__hash__` on View classes.
- **R2-02: CLOSED.** Every occurrence says "every hub bind is a clone" and names the consumer self-bind (change 13
  line 327, Task 3 line 221, Task 1 (f) line 204, files_modified line 15, stays/goes line 186, Questions line 539,
  QUESTIONS.md:12-13, threat model line 68, Design). R23 [panel] unchanged; no "always a" left.
- **Standing-order scripts:** anchor sweep 91 ok / 0 FAIL (base and --build), change list 16 files / 0 omission,
  selftest all cases pass. PENDING-PROBE count 0; all 48 table rows have a red-run cell.
- **Tasks/scope/estimate:** 3 tasks, one per wave, each with files/action/verify/done; estimate 6.25-8.25 h stated as an estimate.
- **Lessons/trailer:** S1,5,M1,12,6,1,2,W1 present; trailer `Self-check: v7 checks=S1,5,M1,12,6,1,2,W1 findings=8 fixed=8`.
- **Key links:** anchors A-26..A-28 at panelkit.py:264, 286, 289; `_owner` reads at :193, :289, :297 stay valid.

## Verdict

0 BLOCKER, 1 WARNING (R3-01, wording only), 1 INFO (R3-02). Both round-2 items are closed in substance. Not clean,
so the plan is not sealed.
