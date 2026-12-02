REVIEW: PASS

Coverage: all changed artifacts and relevant hub/discord.py 2.7.1 sources were readable. I ran the anchor sweep (120/120 plan-mode; expected 76 failures on the unbuilt tree), change-list check, and focused Python probes. I could not execute pytest because the venv interpreter target is outside the sandbox, or `redruns.sh`/`selftest.sh` because `$YAHIR_RIG` is unset and inaccessible; I inspected their saved outputs instead. External consumer repositories were unreadable, so consumer compatibility remains a pre-tag check rather than a passed part of this review.

1. **MAJOR** [in-model] [follow-up] — A non-cooperative leading mixin bypasses runtime finality

Harm: `class S(Swallow, PanelKit)` succeeds when `Swallow.__init_subclass__` does not call `super()`. `S` can override `interaction_check`; the doors accept it as a `PanelKit`, and its clones delegate to the overridden gate, allowing a Discord user’s tap to reach a callback without the intended check passing.
Impact: The design premise that no subclass can exist—and therefore that the removed method-identity machinery is dead—is false for an ordinary Python multiple-inheritance configuration.

R5 puts the mixin first but gives it only the listed gate-method bodies, never a swallowing `__init_subclass__`, so it does not exercise this route. Evidence: `261202-1na-PLAN.md:75-80`, `:184-189`, `:267`, `:377`; `red-probes/test_v2_pending_probe.py:189-210`. Add a red-first non-cooperative-mixin case and either enforce finality through a mechanism that it cannot skip or explicitly constrain/list this configuration.

2. **MINOR** [out-of-model] [follow-up] — The bind-site scanner misses positional calls through an alias

The derived scanner recognizes `view=`, literal `**{"view": ...}`, and callees syntactically named `add_view`/`store_view`. A new hub site such as `register = client.add_view; register(raw_view)` has none of those shapes, so the six-site equality and direct-`_bindable` rule remain green. This contradicts the claim that a later hub bind site is necessarily detected. Evidence: `261202-1na-PLAN.md:138-145`, `:163-178`, `:217`, `:709-711`. Add an alias-call rogue row and resolution, or name positional callable aliasing out of model.

3. **MINOR** [out-of-model] [follow-up] — The registration hook can shadow the check that is supposed to reject shadows

`vars(clone)["_start_listening_from_store"] = lambda store: None` causes `ViewStore.add_view` to call that instance attribute instead of `PanelCloneView._start_listening_from_store`, so `_assert_registrable` never runs. Combined with another dict-written method shadow or slipped child, a consumer bind can file the altered view. R12b stores `getattr(obj, name)`, preserving the original hook’s behavior, so it cannot reveal this self-bypass. Evidence: `261202-1na-PLAN.md:67`, `:99`, `:217`, `:358`, `:714-720`, `:640`. Narrow the “next registration refuses it” claim and list this case out of model, or add a red-first behavioral row and another enforcement point.

4. **MINOR** [out-of-model] [follow-up] — `isinstance` does not guarantee that a door received either final class

Python permits an unrelated proxy to expose `__class__ = PanelKit` or `PanelCloneView`, making `isinstance(proxy, Target)` true. A proxy can therefore satisfy the literal owner predicate while providing arbitrary `walk_children`, registration, dispatch, and gate methods; neither `@typing.final` nor the two `__init_subclass__` methods protect it. The out-of-model list does not name type-proxying. Evidence: `261202-1na-PLAN.md:30-36`, `:57-64`, `:93-95`, `:226`, `:354-362`. Add a red-first proxy case and use an exact runtime-type premise where compatible with D-2794, or state this boundary explicitly.

5. **MINOR** [in-model] [follow-up] — Exact-path scope credit accepts backup-file suffixes

`PATH_TOKEN` accepts `tests/test_x.py` inside `tests/test_x.py.bak`, despite the plan’s exact-path-only claim. The selftest covers basename and stem collisions but not this suffix collision. Evidence: `change-list.sh:14-16`, `:28-30`; `selftest.sh:147-162`; `261202-1na-PLAN.md:674-681`. Add the `.py.bak` plant and reject a dot-word suffix after the recognized path.

6. **MINOR** [in-model] [follow-up] — Numeric bookkeeping remains internally stale

The plan is exactly 780 lines but says “about 785”; R49 describes ten pre-scope violations where the scoped rule gives seven; and the R-save/file count is stale around the R29 reuse. These do not weaken runtime proof, but they make the requested size/proof accounting inconsistent. Evidence: `261202-1na-PLAN.md:287-288`, `:754-760`; `PLAN-CHECK-r6.md:27-31`. Normalize the counts and retain one estimate range.

REVIEW: PASS
