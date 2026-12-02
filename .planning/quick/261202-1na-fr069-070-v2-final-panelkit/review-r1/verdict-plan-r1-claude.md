REVIEW: FAIL

**Read:** the whole plan (780 lines); the base `panelkit.py` and `gateway.py`; discord.py 2.7.1 `ui/view.py` (ViewStore, `dispatch_view`, the dynamic-item path, `from_message`), `ui/item.py`, `ui/select.py`, `client.py` (`login` → `setup_hook`, `add_view`) and the store sites in `interactions.py`; `anchor-sweep.sh`, `change-list.sh`, `selftest.sh`, `redruns.sh`, `check-inputs.txt`; the rig's `precheck-redruns.py` at `~/Projects/yahir-agentic-tools/yahir-rig/docs/triage/` (where `$YAHIR_RIG` should point); `QUESTIONS.md`, `PLAN-CHECK-r6.md`; every probe output; the owner design probe; and the R5 part of the pending probe.

**Not read in full:** `PLAN-CHECK-r1..r5.md` and `PLAN-CHECK.md` (searched only); `STEP-REPORT-hubfix-v2.md` beyond its design and stays/goes sections; the code of the r3, owner-swap and owner-routes probes and most of `test_v2_pending_probe.py` (I read their outputs); `tests/test_panel_view_sites.py` past line 340. The WeatherBot consumer is outside this checkout.

**Not run:** nothing at all, since this lane is read-only. A run would confirm finding 1: the mixin subclass gets created, both doors and `_bindable` accept its clone, and a tap from user 222 lands. It would also confirm finding 5: a pytest run whose test body raises ImportError, once saved, passes `redruns.sh check`.

## Findings

1. **BLOCKER** [in-model] [blocks] — The new finality check can be skipped, and v2 deletes the older check that used to catch that

Worst case: breaking the unit's main promise. `class OpsPanel(RegistryMixin, PanelKit)`, where `RegistryMixin.__init_subclass__` does not call `super()` and the class overrides `interaction_check`, is created with no TypeError. Both doors and `_bindable` accept its clone, and user 222's tap on the hub-bound message runs the callback without `PanelKit.interaction_check`.

Harm: Python only runs the first `__init_subclass__` it finds in the new class's MRO. If a base placed ahead of `PanelKit`/`PanelCloneView` defines one without chaining (a common slip in registry mixins), the "always raise" hook never runs. Setting `S.__bases__ = (PanelKit,)` on a consumer class also runs no hook. After that, every v2 check is `isinstance` plus a `vars()`-only shadow check: `_require_panelkit`, `_bindable`, `_assert_registrable`, `PanelCloneView.__init__` (plan :192, :226, :551). None of them inspects the class's methods. `isinstance` also trusts a `__class__` property, so a plain View that spoofs it passes the doors too.

Impact: the gate is silently replaced on every clone the hub binds for that panel, which is FR-069 all over again. It's also a regression. At e1513f5, `_require_panelkit` compares methods on `type(view)` (panelkit.py:164-173, :770-775), and the registration point does the same (:199-201), so this exact case was refused. The plan deletes both as dead because "no subclass can exist" (plan :75-79, :185-187, :193; STEP-REPORT :11-13).

Evidence: truth 1 (:30) and the How-skipped row (:712) say the "mixin" form is refused. R5's mixin is `type("_Mixin", (), ns)`, which has no `__init_subclass__` of its own (red-probes/test_v2_pending_probe.py:209-210; the same in tests/test_panel_gate_one_door.py:396-404). So no row and no mutation proof covers this case. `@typing.final` is checked statically by pyright only and does nothing at runtime.

Fix, as a runtime proof with no name list (rule 2): require exact types, `type(x) is PanelKit` and `type(view) is PanelCloneView`, in `_require_panelkit`, in `_bindable` (both view and owner), in `_assert_registrable` (both) and in `PanelCloneView.__init__`.
- Red rows, per class:
  - Creating a subclass through a non-chaining mixin succeeds (pin that premise).
  - Its instance is refused at setup_hook, at summon (calls == []), at a hub site through the R6 lever, and at the registration point, with hits == [].
- Also cover a `__bases__` reassignment, a `__class__`-property spoof at both doors, and a mutation proof that puts `isinstance` back.
- Reword truth 1, the stays/goes rows, change 12 and the rule-3 AST shape.

This is the "a subclass replaces the gate" class coming back across linked units (unit 307, then this one), so rule 7 / D-2292 applies before another round. The exact-type check above is the cheap way out.

2. **MINOR** [threat-model-gap] [follow-up] — Two ways to change what the gate resolves to that the Out of model list doesn't name

(a) **Re-pointing a filed item.** `dispatch_view` runs `item.view._dispatch_item` (view.py:1079-1085), so the gate that runs is the one of whatever view the item points to at tap time. The public `View.add_item(item)` re-points it (view.py:471 → item.py:206-207). Suppose a panel item object is also added to another view: a consumer's plain View built on the loop, or another panel's clone because a contributor shared by two panels returns a cached item. Then a tap on the hub-bound message is gated by that other view (allow-all, or the other panel's operator). The threat-model line names `item.view` as the boundary (:55). But the How-skipped table (:707-725) and Out of model 3 and 4 (:359-360) only cover binding a plain View and writing private discord.py state. The fresh-items rule for contributors (panelkit.py:83-87) is written as a liveness rule, not a security one.

(b) **Private fields the gate reads.** `_operator_id` and `_stop_requested` are plain data and stay writable by design. Writing them retargets the allowlist or un-stops the panel on every filed clone. Out of model 1 names the hub's module-private state, but not these instance fields.

Fix: name both in Out of model and in EXTENSION-GUIDE (an item object must belong to one hub view; the fresh-items contract matters for security). Optionally close (a) for the hub's own `CmdButton` with an item-level `interaction_check` that delegates to `self._panel`. Red-first row for that: a CmdButton from a filed clone is also added to a plain View built on the loop; a 222 tap gives hits == [] and the panel's reject log.

3. **MINOR** [in-model] [follow-up] — Three claims say more than the design delivers
- (a) "Live until the next bind" appears at :358, :377 and :715, and EXTENSION-GUIDE copies it word for word. But a refused bind never unfiles what's already filed. A shadow written after the last bind stays live on every filed clone, including setup_hook's None-map clone, for the life of the process. CmdButton taps stop at S1's refusal, but contributor callbacks still run.
- (b) Truth 4 (:33) says any descriptor name is "refused at assignment". By design (:83-85), data descriptors such as `timeout` are passed through to their setter instead.
- (c) Truth 6 (:35) says "before any Discord I/O" at setup_hook. But setup_hook runs inside `login`, after the HTTP login (client.py:679, :693).

4. **MINOR** [in-model] [follow-up] — No row pins `_bindable`'s own DynamicItem walk or its shadow check on the clone

Change 11 promises that hub binds refuse "BEFORE any HTTP call" (:376). That rests on the `_refuse_dynamic_items(...)` and `_refuse_shadows(view)` lines in `_bindable` (:226). But:
- R6 hands a hub site only two bad kinds, plain-view and foreign-owner-clone (:268).
- R12b and R3 test bad clones only at the registration point.
- MP4b removes the owner and view shadow checks together (:296), and no mutation proof removes the walk.

Delete either line and every row stays green; the registration point still refuses, but only after the HTTP edit. Red-first fix: add two R6 bad kinds, clone-with-dynamic-item and clone-with-instance-shadow, each expecting zero edits and sends, plus one mutation proof per line.

5. **MINOR** [in-model] [follow-up] — `redruns.sh check` doesn't catch a crashed red run, and doesn't check which rows a mutation proof turned red

Green runs are caught, but crashes mostly aren't. The precheck's "assertion marker" regex matches pytest's own `FAILED` / `N failed` summary (precheck-redruns.py:30, :87-89). So a test whose body dies on an ImportError, NameError or AttributeError still counts as red. Only collection-time crashes are caught, and the selftest's crash plant has no pytest summary line (selftest.sh:250-251). A mutation-proof file also passes if anything in its five test files fails, not just the rows its row lists (:292-309; redruns.sh:83-101). Round 6's N-3 flagged this and it's still unfolded. The plan still says "an assertion marker, not a crash" (:236, :251), so Task 1's reason match is effectively manual. Fix: for each red file, require FAILED lines naming the row's own test ids plus its predicted-reason text; for each mutation-proof file, require the failed set to include the listed rows. Otherwise, narrow the wording.

6. **MINOR** [in-model] [follow-up] — The AST rule misses `add_view`/`store_view` passed as a callable

`_bind_sites` only treats a call as a bind when the callee is named `add_view` or `store_view` (tests/test_panel_view_sites.py:281-284), and the plan keeps that (:138-140). So `functools.partial(client.add_view, v)`, `loop.call_soon(client.add_view, v)`, `av = client.add_view; av(v)` and `getattr(client, "add_view")(v)` all bind without `_bindable`, while R40/R41 stay green. Truth 3 (:32) says the rule derives every bind site. Fix, in the same shape as rule 4b and starting from empty: flag any `add_view`/`store_view` attribute that isn't in callee position, and any such string constant. Add R48 rogue rows for all four spellings.

## Answers by question

1. **Routes.** Both store maps dispatch through `item.view`, and the dynamic map runs only a DynamicItem's own check. `View.from_message` builds items with no callbacks, so it can't reach a panel callback. Closed by the plan: the six hub bind sites, consumer binds (via the registration point), instance shadows, owner write routes a-d and f, stopped panels, and taps with no user or from bots. Still open: finding 1, and finding 2a. The owner exception set ({1, 5}) is stated the same way everywhere.

2. **Finality and the owner.** Finality does not hold (finding 1). The owner holder is sound for routes a-d and f. It doesn't clash with discord.py's own writes: discord.py only writes `_cache_key`, `timeout` (through its setter) and private `_BaseView__*` / `_children` / `id` fields, never `owner` or `_owner`; R13 and R14 pin this. Writes still live: shadows after the last bind (Out of model 2; see 3a), `__class__` (Out of model 5), `_CLONE_OWNERS` and class patching (Out of model 1), and the two routes in finding 2.

3. **What goes and what stays.** Truly dead: the instance half of `_replaced_gate_methods`, the DynamicItem walk in `_require_panelkit` (the panel is never hub-bound; R28), and the arming code. Not dead: the class-level comparison and the snapshots (finding 1). FR-070 holds at both doors, because the clone is built on the bot's running loop (R15, R16, R18). `summon_panel` refuses a stopped panel before `channel.pins()` (R8 asserts calls == []).

4. **Rows and proofs.** The probe outputs show the rows going red on their own assertions; R51[b-del] is an AttributeError, as the plan predicts. Gaps in the mutation proofs: findings 1 and 4. The AST rule holds from empty for the `view` keyword, but not for `add_view` references (finding 6). The red/green split is honest: five red rows contain green params, the plan says so, and most of those params are killed by a mutation proof; R7[cue]/[success] are killed only by R41.

5. **Plan artifacts and scope.**
   - `anchor-sweep.sh` proves each mandated line and each kept line appears exactly once, and each replaced line is gone. It doesn't prove placement or order (R6 and R8 do), and since it has no row selector, the per-task `--build` checks mean reading its output by hand.
   - `change-list.sh` and `selftest.sh` do what they claim.
   - The change scope is complete.
   - The consumer change list matches the planned code except change 12 (finding 1) and the 3a wording. Contributors now also run once more at each door, which is harmless under the fresh-items rule but worth a line.
   - The counts check out (47 red-first + 19 guard rows, 120 anchors, 71 mandated lines). 7-9 h is at the low end, since round 6 estimated 7.5-10 h, and this fold adds about 2 h.

REVIEW: FAIL
