# YahirReusableBot — Extension Guide

`yahir_reusable_bot` is the clean, app-agnostic bot core a host application imports
(import root `yahir_reusable_bot`, PyPI name `yahir-reusable-bot`). Its contract is a
**one-way dependency**: the host may import from the module, but no module file imports
the host. Everything app-specific is **injected** at the host's composition root — the
module assembles nothing of its own.

This guide enumerates every documented plug point (the seams established across the
v2.0 extraction, Phases 22–27), each marked **implemented** or **deferred**. Deferred
points are designed-but-unbuilt: build them in a consumer first, then promote to the
module under the rule of three (build-in-consumer-then-promote).

## Plug-Point Summary

| Plug point | Seam | Status | What ships today | Deferred |
|------------|------|--------|------------------|----------|
| `Channel` | SEAM-01 (P22) | **partial** | one delivery adapter | 2nd adapter (Telegram / SMS / Slack) |
| `JobStore` Protocol | SEAM-03 (P23) | **partial** | in-memory `MemoryJobStore` | **durable impl + serialization contract** (see below) |
| Config-schema extension (`validate` / `desired_jobs`) | SEAM-04 (P24) | **implemented** | injected over the host's schema | — |
| Health-check (READY-gate callback) | SEAM-05 (P25) | **implemented** | host-provided callback | — |
| Command registration (`registry` / `bind`) | SEAM-06 (P26) | **implemented** | host registers specs; CLI / Discord / help derive | — |
| Panel `SelectedContext[I]` | SEAM-07 (P27) | **implemented** | generic holder + injected `render` | — |
| `RedactingWriter` / `redaction_processor` | SEAM-08 (P06) | **implemented** | the rendered-text sink, its redaction counter, the wiring self-check, and the optional event-mapping processor | a safe pattern-builder helper, per-pattern replacement beyond the template mechanism and partial masking, config-driven pattern loading, a chain-builder helper for processor ordering, and an unwrap convention for a consumer proxy nested around the writer |
| Status reporting | SEAM-09 | **implemented** | `lifecycle.StatusReporter` + `channels.ReportingChannel` + `SchedulerEngine(on_job_result=)` + `build_client(on_connection=)` | — |
| Slot buttons (`slot_contributor` / `TapContext`) | HA-1 (0.5.0) | **implemented** | operator-gated slot buttons; `on_tap(tap, i)` gets a `TapContext` that hands app code no discord.py object (§6) | — |
| Registration proof (`registration_proof` / `BotThread.registration_mismatches`) | HA-2 (0.5.0) | **implemented** | equality with what `build_client` installed (views, dynamic items, `on_*` attributes, listeners); text only (§6) | — |

---

## 1. `Channel` — delivery surface (SEAM-01, partial)

**Source:** `yahir_reusable_bot/channels/__init__.py`, `channels/base.py`

The channel-agnostic delivery surface: the text-only `Channel` ABC + `DeliveryResult`,
the canonical `send(text) -> DeliveryResult` seam every provider implements. This is a
SUBSET surface by design — the concrete channel implementations and the `build_channel`
factory stay host-side; the host wires them at its composition root.

- **Implemented:** one delivery adapter (the v1 Discord webhook delivery channel, host-side).
- **Deferred:** a **second `Channel` adapter** (Telegram / SMS / Slack). The seam is built;
  no second adapter ships in v2.0. Add one by implementing `send(text) -> DeliveryResult`
  and wiring it at the host composition root — no module change required.

## 2. `JobStore` — the scheduler's job store (SEAM-03, partial)

**Source:** `yahir_reusable_bot/ports/jobstore.py` (the serialization contract is the file's
payload docstring), `ports/__init__.py`

Where a host's scheduled jobs live is HOST policy. The module owns only the *contract* for
what a durable job store would require, plus the trivial in-memory implementation that ships.

- **Implemented:** `MemoryJobStore` — holds each registered job as a live object, never
  serializes. The job set is re-derived from config on each restart, so there is nothing to
  deserialize and no durable-store boundary to cross.
- **Deferred (highest-value extension point):** a **durable `JobStore`** that serializes
  (pickles) each job.

### Durable-`JobStore` serialization contract

A durable backend must satisfy three constraints — all already true of today's jobs, so a
durable backend could be slotted in without changing host registration:

1. **Importable callback.** Every job's callable is a module-level function referenceable by
   import path — never a closure or a bound method on a transient object — so a serializer can
   re-resolve it by reference.
2. **Picklable identity-style positional args.** Positional `args` are plain data (a plain id
   plus plain-data records), never a live client, socket, channel, or threading primitive — so
   the args round-trip through a pickle unchanged.
3. **Per-fire keyword data re-resolved at fire time.** Per-fire keyword data carries a
   holder/registry the job re-reads when it fires, never a baked-in snapshot of mutable state —
   so a later reconfigure changes what an unchanged job does.

**Durable-store boundary (named, not built):** today's jobs additionally thread
**non-picklable runtime handles** through their per-fire keyword data — a live API client, an
open delivery channel, a process stop signal, a config holder. These cannot survive a pickle. A
durable implementation must **relocate these handles out of the job payload into a
process-level registry resolved BY ID at fire time**, leaving only the picklable id in the
stored job. v2.0 ships only the in-memory store, which sidesteps this boundary entirely.

## 3. Config-schema extension — `validate` / `desired_jobs` hooks (SEAM-04, implemented)

**Source:** `yahir_reusable_bot/config/` (`reload.py`, `holder.py`, `__init__.py`)

The config hot-reload seam routes ALL validation through the host's injected concrete
validator — the module never parses/validates the config itself (enforced by the
`test_config_module_never_imports_pydantic` import-hygiene gate). The host injects its
`validate` and `desired_jobs` hooks over its own config schema; the module owns only the
holder + reload plumbing.

## 4. Health-check — READY-gate callback (SEAM-05, implemented)

**Source:** `yahir_reusable_bot/lifecycle/` (`ready_gate.py`, `sdnotify.py`, `health.py`, `identity.py`)

The lifecycle package owns the generic READY gate, the systemd-notify integration, the
generic process-identity guard, and the `HealthResult` type. The host supplies the concrete
health-check callback the READY gate fires once at startup self-check. Generic seam names
(`health` / `ready` / `identity`) are exactly what the module exposes — no host nouns.

**Launch-form constraint on the process-identity guard (D-61):** the identity guard
recognizes a daemon launched as `python -m yourmodule` and its attached twin
`python -myourmodule`, but it deliberately does NOT recognize the bundled short-option
group form, where `-m` is fused onto a preceding single-letter flag (`python -Omyourmodule`,
`python -Imyourmodule`). **Do not launch your daemon that way** — the guard will report a
live daemon as not-running. This is a permanent, deliberate limitation, not an unfixed bug:
the guard's two failure directions are asymmetric. A false negative (this case) merely
reports a live daemon as dead — annoying, but recoverable. A false positive delivers SIGHUP
— whose default disposition is *terminate* — to an unrelated, recycled PID. Partially
reconstructing CPython's short-option-bundling grammar to decode the bundled form risks
exactly that trade in the wrong direction, so the boundary stays where it is. See
`_argv_matches_marker`'s docstring in `yahir_reusable_bot/lifecycle/identity.py` for the
full argument.

## 5. Command registration — `registry` / `bind` (SEAM-06, implemented)

**Source:** `yahir_reusable_bot/registry/` (`spec.py`, `registry.py`, `match.py`, `dispatch.py`, `__init__.py`)

The generic command-registry + dispatcher mechanism. A host registers its own commands into
the generic `CommandSpec` + `DispatchContext`, builds a `CommandRegistry` via `build_registry`,
matches text with the opt-in `match_command`, and dispatches via `dispatch_spec` /
`dispatch_reply`. Every app-specific — command names, handler closures, the flag grammar — is
injected; the module assembles nothing of its own. A different bot registers its own specs into
the same mechanism, and the CLI / Discord / help surfaces all derive from the registry.

## 6. Panel `SelectedContext[I]` — interactive panel state (SEAM-07, implemented)

**Source:** `yahir_reusable_bot/discord/` (`panelkit.py`, `gateway.py`, `selection.py`)

The Discord adapter owns the generic interactive panel mechanism: a generic
`SelectedContext[I]` holder for the current selection, the panel kit, and the gateway. The
host injects its `render` function (the panel's app-specific embed rendering stays host-side
and is injected at the composition root — the render cycle was resolved by **ownership**, not a
deferred import). The `discord.py==2.7.1` pin lives in this module's `pyproject.toml`; the
panel's persistent-view `custom_id` routing contract is valid only against that exact version —
do NOT loosen it.

**Re-rendering the panel message — use `PanelKit.build_render_view()` (FR-069).** discord.py
binds whatever view you pass to `edit_message` / `edit_original_response` to the panel message,
and later taps run the `interaction_check` / `on_error` of the view that owns the tapped item.
`panel.build_render_view(disabled=False)` returns a `PanelCloneView` (exported from
`yahir_reusable_bot.discord`, `timeout=None`) carrying fresh callback-bearing children whose gate
and error backstop delegate to the panel — the ONE operator gate, the ONE backstop. A contributor
that edits the message itself (e.g. a select re-rendering on change) must attach this view, never
a hand-built `discord.ui.View(...)`, which would leave every control open to any user after that
edit. On every message the HUB binds (the first post, every re-render, also after a summon or a
restart) `self.view` in a panel callback is a `PanelCloneView`. On a consumer's own bind of the
`PanelKit` (`client.add_view(panel)`, `edit_message(view=panel)`) of a panel built on the running
loop it is the `PanelKit`, still gated by its own `interaction_check`; such a bind of a panel
built off the loop is refused (FR-070 below). Inside a callback, re-render with
`self.view.owner.build_render_view()`: `self.view.owner` reaches the panel on both
(`PanelKit.owner` is the panel). A clone's owner is fixed at construction: `owner` / `_owner` is
read-only, so a set, a delete, `object.__setattr__` / `object.__delattr__` or a second
`__init__` raises `TypeError`, and a `vars()` / `__dict__` write changes no read and is refused
at the next bind. **Call `build_render_view()` on the bot loop** (inside a callback, or in code
awaited from one): off the running loop it raises `RuntimeError`, because a view built off-loop
would be bound to the message yet drop every tap.

**Every registration door takes a `PanelKit` only.** A plain `discord.ui.View` has discord.py's
default allow-all `interaction_check`, so the hub refuses it at each door with `TypeError`
(identity-free; it propagates to the caller, it is not swallowed like the `discord.Forbidden`
backstop): `summon_panel`'s `panel_factory()` result (a plain View, a `PanelCloneView`, a
non-view — refused before anything is posted, pinned or deleted) and `build_client(view=...)`
(refused in `setup_hook` before `add_view`; logged at CRITICAL, then re-raised). Since v0.4.0
both are typed `PanelKit`, so your type checker flags a wrong view too. The doors validate the
WHOLE view, not only its type. **`PanelKit` and `PanelCloneView` are final:** defining a subclass
(class statement, `type()` or a cooperative mixin) raises `TypeError` at class definition, and
both classes carry `@typing.final`, so pyright flags a subclass. Every check also requires the
EXACT class (`type(x) is PanelKit` / `type(view) is PanelCloneView`), so an object of a class
made past `__init_subclass__` (a base whose `__init_subclass__` does not chain, a `__bases__`
reassignment, a `__class__` property) is refused at both doors and at every hub bind, and at the
registration point only when its class keeps the hub's hook; a `__class__`-property object or a
class whose body replaces the hook is your own view (Out of model 3). **Migration:** compose the
panel through its contributors (`ItemContributor`), the injected `dispatch` / `render`, or a
wrapper object that holds the `PanelKit`, and move any subclass override there. An instance
attribute that replaces a class method is refused at assignment and at every bind, and the
registration hook cannot be replaced on the instance. **Every hub bind is checked:** the doors
and every re-render the hub makes bind a fresh `PanelCloneView` from the panel's
`build_render_view()`, passed through one bind check immediately before the Discord call. It
raises `TypeError` (nothing sent, nothing filed) unless the view is exactly a `PanelCloneView`
owned by that panel, the panel is exactly a `PanelKit`, neither carries an instance attribute
shadowing a class method or property, and no child is a `DynamicItem`. **Stopped panel:**
`PanelKit.stop()` ends the panel: every bound clone rejects every tap (log
`panel reject (stopped)`, no ephemeral), and a stopped panel is refused at `setup_hook` and at
`summon_panel` with `ValueError` (nothing registered or posted). **No `discord.ui.DynamicItem`
anywhere:** discord.py dispatches dynamic items through a global pattern map that runs only the
item's own check, never the panel's gate, so a contributor that returns one (even inside a
container), `add_item` on the panel or on a clone (also `self.view.add_item(...)` in a
callback), either door, every hub bind and the registration point (`ViewStore.add_view`,
reached by every `add_view` / `send(view=)` / `edit_message(view=)` of a hub view) all raise
`TypeError`. The hub's own binds refuse before any HTTP call; your own `edit_message(view=...)`
refused at the registration point is refused after discord.py's HTTP edit: the message shows
the new components, the refused view is not filed, and the previous bind for that message stays
filed, so taps go to the previous, still-gated view. What stays out of the hub's reach is a view
you build and bind yourself: never pass a hand-built `discord.ui.View` to `edit_message`, and
never register `DynamicItem`s on the bot's client whose template could match the panel's custom
ids.

**Test doubles:** a `MagicMock(spec=PanelKit)`, `MagicMock(spec_set=PanelKit)` or `create_autospec(PanelKit, instance=True)` (or the same of `PanelCloneView`) is not the exact class, so `build_client(view=...)` at `setup_hook`, `summon_panel`, `PanelCloneView(owner)` and every hub bind refuse it with `TypeError` (new in 0.4.0); pass a real `PanelKit`.

**Building the panel before the loop runs (FR-070): fine at the hub's doors, refused on a self-bind.** You may construct the `PanelKit` in
a sync composition root and pass it to `build_client(view=...)`, or return it from a
`panel_factory`: `setup_hook` and `summon_panel` each build a fresh `PanelCloneView` from it on
the bot's running loop and bind that, so taps dispatch; no arming and no background task is
created. A panel is finished once `stop()` ran, even when it was built and stopped with no loop
running, and a finished panel is refused at both doors with `ValueError` (at `setup_hook` logged
at CRITICAL).
Binding such a panel yourself (`client.add_view(panel)`, `edit_message(view=panel)`), or a `PanelCloneView` you constructed with no running loop (`client.add_view(clone)`), is refused with `ValueError` at the registration point (discord.py would drop every tap on a view built with no running loop); on `edit_message` or `send` that point comes after discord.py's HTTP edit, so the message already shows the view's components and the previous bind for it stays filed. Re-render with `self.view.owner.build_render_view()` and bind that, or build the panel on the running loop.

**Contributors run again at each door:** `setup_hook` and `summon_panel` call `build_render_view()`, so every contributor runs once per door call as well as on every re-render, not only at construction; return fresh items each time (Out of model 7).

**Items added to the panel itself are not bound:** an item you add with `panel.add_item(x)` is no longer bound by any hub bind (new in 0.4.0): every hub bind is a `PanelCloneView` rebuilt from the command buttons and the contributors only, so return the item from a contributor instead. A tap on such an item on a message posted by v0.3.1 and not re-rendered is dropped by discord.py with no log.

**Out of model (the hub does not claim these):**

1. Patching the hub's or discord.py's CLASSES or the hub's module-private state at runtime (`PanelKit.x = ...`, `PanelCloneView.x = ...` incl. `PanelCloneView._owner`/`owner` (owner route e), `discord.ui.View.x = ...`, `ViewStore` internals, `panelkit._CLONE_OWNERS[clone] = ...`). The test suite uses this only as a lever (R6, R22, R10, R54).
2. Writing `vars(view)` / `object.__setattr__` / `__dict__` AFTER the last bind: a shadowed METHOD written after the last bind stays live on every clone already filed (setup_hook's None-map clone included) for the life of the process, because a refused bind never unfiles what is filed (F4); each later hub bind of that panel or clone is refused (a `CmdButton` tap then stops at S1's refusal, with no edit), but a contributor item's own callback still runs behind the shadowed gate. This item does NOT cover a clone's owner: which writes change a filed clone's owner? None of (a) set, (b) delete, (c) `object.__setattr__`/`object.__delattr__`, (f) a second `__init__` (each raises `TypeError`, R50, R51) or (d) a `vars()`/`__dict__` write (no effect on the read, refused at the next bind, R51[d]); only item 1 (class or module-state patching) and item 5 (`__class__`) remain. Nor the registration hook: a `vars()` entry under its name changes no read (B2, R56).
3. A consumer binding its own plain `discord.ui.View` (a `__class__`-property object is one: its class is a plain View subclass, so View's own hook runs), or its own object of a class made past finality whose CLASS replaces `_start_listening_from_store` (the registration point then never runs for it; no hub site binds it, R54), or registering its own `DynamicItem`s (`add_dynamic_items`) whose template matches the panel ids.
4. Item code: a contributor's own `Item` subclass is consumer code, and whatever it overrides on discord.py's dispatch path is not claimed: `view` or `_update_view`, which pick the view whose gate a tap meets (ui/view.py:1083, ui/item.py:177-179, 206-207), `_refresh_state` or `_run_checks`, which run before the gate (ui/view.py:589-591), or any other method or property of the item that discord.py calls while dispatching; and direct mutation of private discord.py state (`view._children`, `store._views`).
5. `__class__` reassignment (owner route g): to any class other than exactly `PanelKit`/`PanelCloneView` it fails the exact-type checks at the next bind (fails closed); after the last bind it is case 2; INTO exactly `PanelKit` or `PanelCloneView` it is item 9.
6. Dynamic code outside the static guard (`exec`, code generated at runtime in the hub, a keyword name built at runtime such as `{k: v}` with `k` computed and splatted from a module that imports no discord.py — the static rule 4b catches every `"view"` constant and rule 1b every `"add_view"`/`"store_view"` constant, not computed strings); `type("S", (PanelKit,), {})` is NOT out of model — it runs `__init_subclass__` and is refused (R5); nor is a class that skips that hook (a non-chaining base, a `__bases__` reassignment, a `__class__` property): the exact types refuse its objects at both doors and every hub bind (R54), and at the registration point when its class keeps the hub's hook (item 3 names the rest).
7. Re-pointing a panel item: discord.py dispatches a tap through `item.view` (ui/view.py:1079-1085) and the public `View.add_item(item)` re-points it (ui/view.py:471, ui/item.py:206-207), so a panel item object that is also added to another view (a consumer's plain View, or another panel's clone through a contributor that returns a cached item) is gated by that other view. The contract: an item object belongs to ONE hub view, and a contributor returns NEW items on every call (the fresh-items rule of the panelkit module docstring is a security rule, not only a liveness rule); the hub builds its own `CmdButton`s fresh for every view.
8. Writing the panel's plain-data fields `_operator_id` or `_stop_requested` (or any other hub-private `_` field): they stay writable by design (plain data, not descriptors, so the MRO rule does not cover them), and a write retargets the allowlist or un-stops the panel on every filed clone. They are hub-private; a consumer never writes them.
9. An object of the exact class not built by its `__init__` (`object.__new__(PanelKit)`, directly or from a metaclass `__call__`; `copy.copy(panel)`; `__class__` assignment INTO the class, e.g. `view.__class__ = PanelKit`) passes the exact-type checks and is the consumer's own panel: the hub claims only that its gate is `PanelKit`'s (every method is the class's own, and an instance shadow is refused at every check), and its `_operator_id` is whatever the consumer put there (item 8). Two side effects are named, not claimed: an uninitialised one fails closed by `AttributeError` at the first read of unset state (`is_finished()` in `_require_panelkit`, before any Discord call), which is outside `setup_hook`'s CRITICAL log (that log records only `TypeError`/`ValueError`; the error still propagates and nothing is registered or posted); and a copy of a panel built off the loop is not stopped by the original's `stop()`. A `PanelCloneView` made the same way has owner `None` and is refused at `_bindable` and at the registration point (Lesson 12).

### Slot buttons and `TapContext` (HA-1, 0.5.0)

**Source:** `yahir_reusable_bot/discord/slots.py`. `slot_contributor`, `TapContext` and `TapError` are exported from
`yahir_reusable_bot.discord`; the type aliases `SlotLabels` and `OnTap` live in the module.

`slot_contributor(*, marker, prefix, count, labels, on_tap)` returns an `ItemContributor` (pass it to the `PanelKit`
like any other contributor) of hub-owned buttons whose `custom_id` is `f"{marker}{prefix}{i}"`, `i = 1..count`, five
per row (slot `i` sits on row `(i - 1) // 5`). At the call it raises `ValueError` when `marker` or `prefix` is not a
non-blank `str`, when `count` is not an `int` in 1..25 (Discord's 5 rows x 5; `True` is refused) or when the custom id
would be over 100 characters, and `TypeError` when `labels` is not callable or `on_tap` is not an `async def`. Every call
of the returned contributor returns new buttons (the fresh-items rule above).

**The `labels` shape (fixed).** `labels(selection)` receives the kit's own `SelectedContext` and nothing else. It
returns a `list` (or `tuple`) of EXACTLY `count` entries; entry `k` (0-based) is slot `k + 1`; each entry is
`(label, primary)` with `label` a non-blank `str` of at most 80 characters and `primary` a `bool` (`True` ->
`ButtonStyle.primary`, `False` -> `ButtonStyle.secondary`), or `None` = no button for that slot (the slot's row stays
`(i - 1) // 5`, so the remaining buttons do not move rows). The check uses exact types only (`type(x) is list` /
`tuple` / `str` / `bool`): a subclass is refused like any other value, no method of your result runs, and the hub copies
it into a new list. Any other value, or `labels` raising, fails the clone build with the hub's own `TypeError` naming the
rule (`slot_contributor: labels must return a list of <count> entries`, `slot_contributor: each labels entry is (label:
str, primary: bool) or None`, `slot_contributor: a slot label is 1..80 characters`, `slot_contributor: labels raised; no
slot was rendered`), which the calling `ack` / `finish` turns into a `TapError` before any Discord call.

**Canonical vs rendering mode.** Only a `TapContext` renders slots from `labels`. The contributor builds in one of three
modes:

- **canonical** (every build that is not a `TapContext` clone: the `PanelKit` constructor, `setup_hook`'s and
  `summon_panel`'s clones, the kit's own re-renders): all `count` slots, labelled `1`..`count`, secondary; `labels` is
  NOT called. So the persistent registration after a restart always carries every slot id, and a tap on an earlier card
  still finds its item, whatever the selection is.
- **rendering** (`ack`, and `finish(view="clone")` when it builds a clone): `labels(selection)` decides each slot, in
  the shape above.
- **none** (`finish(view=None)`): no slot button and `labels` is not called. A kit whose only items are slots sends
  `components: []` (the card loses its buttons); a kit with other items keeps those, disabled.

The mode is a module-private `ContextVar`, set only around the one synchronous `build_render_view` call a `TapContext`
makes, and it holds the task that set it: a build counts as rendering only in that same task. asyncio copies the
context into every task and loop callback started during the render (say, by `labels` or another contributor), but
those are not the render, so their later builds are canonical (H7). So no other task (a concurrent canonical build
included) ever sees a rendering mode.

**The tap.** discord.py runs the owning view's `interaction_check` before any item callback, so a slot tap reaches the
hub only after the kit's operator gate passed (on the `PanelKit` or through a `PanelCloneView`; the stopped check
included). The callback then accepts only a view that is exactly the `PanelKit` or a `PanelCloneView` owned by an exact
`PanelKit`, and an interaction that carries a message and a user; anything else is logged (`slot tap refused ...`) and
dropped, and `on_tap` is not called. Then `await on_tap(tap, i)` runs with a new `TapContext` and the slot number `i`. An
`Exception` that leaves `on_tap` stops in the hub and is logged by its class name only (`slot on_tap raised`); the hub
makes no error edit for it (it cannot know what you already sent). When `on_tap` returns, the tap is closed.

**The `TapContext` surface.** Its public members are exactly:

- `user_id: int` and `message_id: int`, read-only. **`message_id` is never `None`**: a tap whose interaction carries no
  message is dropped before `on_tap` runs, so the type is `int`, not `int | None`.
- `async ack(*, embed, content, disabled) -> None`: edits the tapped message with the kit's own
  `build_render_view(disabled=disabled)` clone, rendered from `labels`, and keeps that clone for `finish`.
- `async finish(*, embed, content, view) -> None`: `view="clone"` rebinds the ack's clone (if no ack ran: a new rendered
  clone with `disabled=True`); `view=None` binds a new disabled clone in the none mode (no slot button).
- `async reply_ephemeral(text) -> None`: an ephemeral reply (the first response, or a followup after one).

All three return `None`. Arguments are plain builtins, checked with exact types: `embed` is `None` (clears the embed) or
a plain `dict` whose tree holds only `str` keys and `dict` / `list` / `tuple` / `str` / `int` / `float` / `bool` /
`None` values (depth at most 32), which the hub copies and turns into a `discord.Embed` itself; `content` is `None`
(clears it) or a `str`; `text` is a `str`; `disabled` is a `bool`; `view` is `"clone"` or `None`. A subclass of `dict` /
`str` / `bool` is refused, not converted (converting it would run its methods). A refused argument is a `TapError`
(`TapContext.<op>: <argument> must be ...; nothing was sent.`, or for an embed tree `... embed must hold str keys and ...
values only; nothing was sent.`) and no Discord call is made. **App code needs no `discord` import:** it passes and
receives plain builtins, a `TapContext` and a `TapError` only. `TapContext` is `@typing.final`, holds three ints in
`__slots__` (no `__dict__`, no `__weakref__`) and is built only by the hub: one you construct yourself names no tap, and
every method raises `TapError`. After `on_tap` returns, every method of a stored `TapContext` raises
`TapError("TapContext.<op>: this tap is closed (on_tap returned); nothing was sent.")`. Await the three methods one after
another: there is no hub lock for concurrent calls on one tap (both requests go out; Discord rejects the second, and that
call ends in one `TapError`).

**`TapError`.** The ONE failure type of the three methods, for every failure of a call that matches the signature (a
discord.py exception from any of the four Discord calls, a refused argument, a bad `labels` result, an exception from a
kit input during the clone build, a refused bind, a `finish` after a reply-only response, a closed tap). Text only:
`args == (text,)`, `vars(e) == {}`, `__cause__ is None`, `__suppress_context__ is True`, and `__context__` is `None`
unless you were already handling an exception when you called (Out of model 5). It is raised `from None`, outside any
`except` block, from a frame that holds no discord object; the traceback you catch is your own frames,
`TapContext.<op>` and the hub's `_surface`. Its texts:

- `TapContext.<op> failed: <ExceptionType>: <detail>`: a Discord call failed; the detail is the exception's own args
  formatted by `BaseException.__str__`, only when every arg is a plain `str` or `int`, cut at 300 characters; else
  `TapContext.<op> failed: <Name>` (the name cut at 100) or the bare `TapContext.<op> failed`.
- `TapContext.<op>: <argument> must be ...; nothing was sent.`: a refused argument.
- `TapContext.finish: the tap's response was an ephemeral reply; finish edits only after ack; nothing was sent.`
- `TapContext.<op>: this tap is closed (on_tap returned); nothing was sent.`

**Calls and failures.** Each method makes at most one Discord call, and the hub adds no retry of its own. discord.py's
webhook adapter (`AsyncWebhookAdapter.request`, which carries every tap call: `create_interaction_response`,
`edit_original_interaction_response` and `execute_webhook`) does retry, up to 5 attempts: a 5xx after a 1, 3, 5, 7
and 9 second back-off (about 25 s in the worst case), a 429 that came through Discord's proxy after its `retry_after`,
and a connection reset reported as errno 54 or 10054 (macOS / Windows; Linux's ECONNRESET, 104, is not retried).
So a `TapError` for a 5xx can arrive about 25 s after the call, and an edit or reply that Discord applied before
answering 5xx can still surface as a `TapError` (or, on a retried followup, post twice). Every bind passes v2's bind
check `_bindable(clone, kit)` (sites S7 ack, S8 finish after a response, S9 finish as the first response), so the kit's
gate owns every later tap on the card. A failed call files nothing (discord.py files a view only after a successful
edit), so the previous bind for that message stays filed and gated.

`ack(embed, content, disabled)`:

| Interaction state | Discord call made | On failure |
|---|---|---|
| not responded | `response.edit_message(content=, embed=, view=<clone>)`, clone = `build_render_view(disabled=disabled)` in rendering mode, kept for `finish` only after the call succeeded (S7) | `InteractionResponded` (a second ack, or after `reply_ephemeral`), `NotFound` 10008 (message deleted) or 10062 (token expired), `HTTPException`, a refused argument, a `labels` `TypeError`, a refused bind -> `TapError`; nothing filed |
| tap closed (on_tap returned) | none | `TapError` "this tap is closed" |

`finish(embed, content, view)`:

| `view` | Interaction state | Discord call made | On failure |
|---|---|---|---|
| `"clone"` | responded (after ack) | `edit_original_response(content=, embed=, view=<the ack's clone>)` (S8) | `NotFound` (message deleted / token expired), `HTTPException` -> `TapError` |
| `"clone"` | not responded | `response.edit_message(..., view=<clone>)`, a new rendered clone with `disabled=True` (S9) | as `ack` |
| `None` | responded / not responded | `edit_original_response(...)` (S8) / `response.edit_message(...)` (S9), a new clone with `disabled=True` in the none mode: no slot button; a slots-only kit sends `components: []` | as above |
| anything else | any | none | `TapError` `TapContext.finish: view must be "clone" or None; nothing was sent.` |
| `"clone"` / `None` | responded by `reply_ephemeral` only | none: the interaction's original response is the ephemeral reply, not the tapped card | `TapError` `TapContext.finish: the tap's response was an ephemeral reply; finish edits only after ack; nothing was sent.` |
| any | tap closed (on_tap returned) | none | `TapError` "this tap is closed" |

`reply_ephemeral(text)`:

| Interaction state | Discord call made | On failure |
|---|---|---|
| not responded | `response.send_message(text, ephemeral=True)` | `HTTPException` / `NotFound`, a `text` that is not a `str` -> `TapError` |
| responded | `followup.send(text, ephemeral=True)` | as above |
| tap closed (on_tap returned) | none | `TapError` "this tap is closed" |

`finish(view="clone")` after an ack rebinds the SAME clone object, so the ack's render stays the message's view.
`finish(view=None)` on a slots-only kit sends `components: []` and files nothing (an empty view is not dispatchable); a
client that still sends an old slot id is routed by the persistent registration to the canonical kit (after an ack: to
the ack's clone, still filed), its gate, and `on_tap` again, so a stale-card path can repeat `finish(view=None)`.

**What reaches app code: the claim and the walk.** A *discord object* is an object for which some class in
`type(obj).__mro__` has `__module__` equal to `discord` or starting with `discord.` (classes and modules are not counted:
the app can import discord). The `PanelKit`, a `PanelCloneView` and the slot button are discord objects by this
predicate, so they may not reach app code either. The claim: no discord object is reachable, along the walk's included
edges, from what the hub hands app code on the tap path: `on_tap`'s arguments `(tap, i)`, `labels`' arguments, the
`TapContext`, the three methods' return values, a `TapError` (its `args`, `vars()`, `__context__`, `__cause__` and the
`f_locals` of every frame on its traceback), and the tracebacks of exceptions that leave `on_tap` or `labels` (each stops
in a hub frame that holds none). An exception raised by one of the kit's other inputs during a clone build
(`registry.by_name`, `command_names`, the label / emoji / row maps, another contributor) has its traceback, cause and
context links cut, and the finished hub and discord.py frames it unwound cleared, before the hub reads it, so an app
object that recorded it reaches no discord object through it. `tests/test_tap_context.py` (rows R1-R10) walks each
channel.

- **Included edges:** instance `vars()`; every `__slots__` slot along the MRO (name-mangled); list / tuple / set /
  frozenset / `collections.deque` items (read through the base type's own iterator); dict and `types.MappingProxyType`
  keys and values; `functools.partial` `func`, `args`, `keywords`; `BaseException` `args`, `__cause__`, `__context__`,
  `__traceback__`; traceback `tb_frame` -> `f_locals`, and `tb_next`; a frame reached directly -> `f_locals`; function
  `__closure__` cells, `__defaults__`, `__kwdefaults__`, `vars(fn)`; bound method `__self__`, `__func__`; `weakref.ref`
  referent; an object's weak references (its `__weakref__` slot and every `weakref.getweakrefs(obj)` entry), and a weak
  reference's `__callback__` and its own slots; for hub objects (module `yahir_reusable_bot.*`), every public name in
  `dir()` read with `getattr` (properties, bound methods).
- **Excluded edges:** exactly Out of model item 2's list: module globals, classes, frame `f_back` / `f_globals` /
  `f_builtins` / `f_code`, coroutine and generator internals (incl. `gi_frame`), task introspection, `gc`,
  `sys._getframe`, logging handlers and processors, other C containers, and weakref proxies as leaves.

A discord object is reported and not descended into. The walk is breadth-first (each report is a shortest path) and
FAILS when it reaches its node limit (50,000), so an over-large graph never passes as "nothing reached".

**Out of model, slot buttons and `registration_proof` (items 1-14; the subsection "Registration proof (HA-2, 0.5.0)" continues it with 9-13)** (named, not claimed):

1. App code that imports discord.py itself, or holds discord objects through its own state (the consumer's `Panel`
   holds the `PanelKit` it built as `self.view`; a `labels` or `on_tap` closure over such state). That is the
   consumer's static gate (fold-r3-bc A2: a hub value's call result is a hub value; no `__traceback__`, `tb_frame`,
   `f_locals`, `__context__`, `__cause__`), not this unit. The rows' app callables close over test-local recorders only.
2. The walk's excluded edges: module globals and function `__globals__` (`yahir_reusable_bot.discord.slots._TAP_STATE`,
   a dict keyed by int tokens, holds an open tap's interaction, kit and clone; the token is not a secret: an app that
   writes another open tap's token into a TapContext's `_token` slot acts on that tap through the same three methods,
   which still return `None` or raise TapError text, as it could by reading `_TAP_STATE` itself; so does an object whose
   `__class__` it sets to TapContext. r8 sweep (`sweep_probe.py`): `user_id` / `message_id` return what the app wrote to
   their slot; a deleted or never-set one raises AttributeError (no hub state, no discord object; not a tap method)); classes (class dicts, MRO, `__subclasses__`); frame `f_back`,
   `f_globals`, `f_builtins`, `f_code` (the live stack under on_tap is discord.py's dispatch: `_scheduled_task` ->
   `_SlotButton.callback` -> `_run_tap` -> on_tap); coroutine and generator internals (`cr_frame`, `cr_await` of a
   pending `tap.ack(...)` coroutine); asyncio task introspection (`asyncio.current_task()`, `all_tasks()`); `gc`
   (`get_referrers`, `get_objects`); `sys._getframe`; logging handlers and processors (a raising one's `Exception` stops in
`_quiet_log`, r9; a BaseException: item 3); the items of C containers that expose neither
   `__dict__` nor `__slots__` and are not an included edge (`array.array`, `memoryview`, `itertools` objects,
   `contextvars.Context`), and weakref proxies (`weakref.proxy`; r6): the hub puts no discord object in any of them on
   the tap path (r1, R1-08). Weak references are INCLUDED (r6, B1; the walk, in this subsection): an object's `__weakref__` slot and
   `weakref.getweakrefs(obj)`, a reference's referent, `__callback__` and own slots; the hub keys no object app code
   gets in a weak mapping. `_detach` (r2)
   empties the finished hub frames one `f_back` step above a raising kit input's frame (R10), but `f_back` stays
   excluded: from an app frame it reaches finished hub frames that hold discord objects, e.g. after R10 `self-caught`
   (nothing raised, nothing cleared: `_build_command_buttons` keeps `self` = the PanelKit) and, on CPython 3.12, past a
   cleared frame (its `f_back` still links upward; 3.13 stops there). The probes ran on CPython 3.13 (R3-02).
3. A `BaseException` that is not an `Exception` (`asyncio.CancelledError`, `KeyboardInterrupt`, `SystemExit`) leaving
   on_tap, a kit input or a tap method's Discord call: `_run_tap` and `_attempt` let it propagate (cancellation must
   work), so its traceback holds the hub's and discord.py's frames. One that app code the hub calls inside its own steps
   raises (formatting, the frame check's `__eq__` in `_detach`'s walk, a log processor `_quiet_log` calls) is item 14:
   those steps catch `Exception` only, none is widened, so cancellation propagates (r12); one not deliberate (a
   `KeyboardInterrupt` landing in a log processor) still propagates, this item (r13). Since r11 the hub formats no
   app value (`_name_of` copies the name).
4. What the APP's own frames hold on a traceback (R7, R8 walk the hub's frames and the app's test-local ones; a real
   app's frames hold the app's state, item 1).
5. The `__context__` of a TapError raised while the CALLER is handling an exception: Python sets it to the caller's own
   exception; the hub adds none (R3 pins `None` when no exception is being handled).
6. HA-2's `registration_proof` (subsection "Registration proof (HA-2, 0.5.0)") has its own items 9-13.
7. Everything v2 lists as out of model (its items 1-9) stays out of model; HA-1 adds no route around them (v2's own Out of model list in this guide).
8. Discord-side rendering: what a client shows after a refused bind or a failed HTTP edit (nothing is sent on a refused
   bind; discord.py files nothing after a failed edit; the previous bind for that message stays filed and gated).

Items 9-13 are HA-2's, in the subsection "Registration proof (HA-2, 0.5.0)" below.

14. (r10, D-2859) App code deliberately written against the boundary: a known limit, outside the threat model, not
   gating.

### Registration proof (HA-2, 0.5.0)

**Source:** `yahir_reusable_bot/discord/registration.py` (`registration_proof`, exported from
`yahir_reusable_bot.discord`) and `yahir_reusable_bot/discord/gateway.py` (`BotThread.registration_mismatches`).

Which registrations on the live client did `build_client` not install, and which that it installed are gone or changed?
`build_client` records what it installed as it returns (once per client; the record is module-private, never on the
client, and a second call re-baselines nothing). `registration_proof(client) -> list[str]` compares the client with that
record for EQUALITY, both directions, by name and by object identity, never against a list of allowed forms. `[]` means
clean; otherwise one `str` entry per mismatch. Order: the kinds in the order listed below (view store, dynamic items,
event attributes, listeners, `extra_events` listeners), and within each kind sorted by name: the view-store entries by
their text, whatever order the store holds them in; for kinds 3 and 4, the extra, missing and changed entries of one
label interleaved in the order of their names (J14). Text only: no entry carries an object.
It never raises: an inner failure is the one entry `proof unavailable: raised <TypeName>`, and a client `build_client`
did not build is `no build_client record for this client`.

**Call `registration_proof` on the bot loop.** Called directly off the loop it reads client state on the caller's
thread (Out of model 11). From another thread use `BotThread.registration_mismatches`, the cross-thread door.

**The four mismatch kinds and their texts:**

1. **View store** (the client's `ViewStore`: `_views`, `_synced_message_views`, `_modals`, `_dynamic_items`). Each
   filed view must be the kit given to `build_client` or an exact `PanelCloneView` that kit owns (`setup_hook`'s clone,
   HA-1's ack / finish clones; `summon_panel`'s clone only when `panel_factory()` returns that same kit, Out of model
   13). Texts: `view store: a <TypeName> for message <id> is not the kit build_client was given or one of its clones`
   (or `for persistent`, `for a modal`); `view store: a <TypeName> that is not an item is filed for <where>`;
   `view store: the client's connection state is not the one build_client built`; `view store: the client's view store
   is not the one build_client built`; and, failing closed, `view store: <field> unreadable` / `view store: entry for
   <where> unreadable`.
2. **Dynamic items:** any registered one is `dynamic items: <n> registered (<class names>)`.
3. **Event attributes** (each `on_*` attribute on the client, as `@client.event` stores it), label `event attribute`.
4. **Listeners** (`client._listeners`, the `wait_for` waiters, label `listener`; and a `commands.Bot`'s `extra_events`,
   label `extra_events listener`).

Kinds 3 and 4 share one comparison: `<label> <name>: not installed by build_client` (extra),
`<label> <name>: installed by build_client, now missing` (missing), `<label> <name>: not the one build_client
installed` (changed: another object, or another number of them), `<label>: present, not installed by build_client` /
`<label>: installed by build_client, now absent` (a whole map on one side only), and, failing closed,
`<label>: unreadable (not a plain dict of plain lists)`.

**Kept and fresh.** `setup_hook` runs the proof as its LAST step, after v2's registration checks, and keeps the result;
a `setup_hook` that v2 refused keeps nothing, and if the app replaced `client.setup_hook` nothing is kept.
`BotThread.registration_mismatches(*, fresh=False, timeout=2.0) -> list[str] | None`:

- `None` before `setup_hook` kept a result (also for a client `build_client` did not build, a replaced `setup_hook` or a
  refused one).
- `fresh=False` (the default): a copy of the kept result.
- `fresh=True`: the proof re-run ON the bot loop (scheduled there from a worker thread, waiting at most `timeout`
  seconds; on the loop's own thread it runs directly), so no client state is read on the caller's thread. Only
  `fresh is True` re-runs it; any other value returns the kept result (Out of model 10).
- **Fail closed:** every failure is ONE entry, never `[]`: `proof unavailable: timeout must be a positive number`,
  `proof unavailable: bot loop not running`, `proof unavailable: timeout`, `proof unavailable: raised <TypeName>`,
  `proof unavailable: the proof returned something other than text`. It never raises.

**It reports; it never replaces v2's registration checks.** v2 refuses at REGISTRATION: the `PanelKit`-only doors, the
bind check `_bindable` at every hub bind, and the registration hook every filed `PanelKit` / `PanelCloneView` reaches.
Those all still run and refuse first. The proof runs after registration and only reads and reports; it replaces, skips,
reorders or weakens no v2 check. It sees what v2's hook cannot by design: a plain View filed through `client.add_view`,
dynamic items on the client, and the `on_*` attributes and listeners.

**Out of model (continued, items 9-13):**

9. (HA-2) Client state outside the ask's four kinds (`client._handlers`, `_hooks`, `http`, other `ConnectionState`
   internals, app-command trees) and class-level patches (`discord.Client.on_error = h`, a patched `ViewStore`, a
   patched `registration` module or its `_RECORDS`: module globals, item 2). (r9) An item class defining `view`, `_view`
   or `__getattribute__` outside discord.py: its code runs in the proof's read (named, not reported: a scan of the
   `type(item).__mro__` dicts could find it without its code, but the ask fixes the proof's four kinds, none a class
   scan, and such a class is written to mislead the read: item 14; r12).
10. (HA-2) A point-in-time read: a change made and undone between two proofs is not seen (the consumer proves at
   startup and before each tap, D-2818 (2)). App objects in the store are compared by `type()` and `is` only, so (r6)
   a registered function changed in place (its `__code__`, closure cells or `__defaults__` swapped) keeps its identity
   and the proof returns `[]` for it. `fresh` (r6) is read as `fresh is True`: `registration_mismatches` never raises
   (the ask), so it does not refuse a non-bool; any other value (`1`, `"yes"`) returns the kept result.
11. (HA-2) `registration_proof(client)` called directly off the bot loop reads on the caller's thread (documented: call
   it on the loop); the cross-thread door, `registration_mismatches(fresh=True)`, never does.
12. (HA-2) What the consumer does with the result (01-02-PLAN :40-41, :100) is the consumer's plan; the hub reports.
13. (HA-2, r5) `summon_panel`'s clone (V-7) is owned by the kit `panel_factory()` returns. If that is not the kit given
   to `build_client` (a factory that builds a new PanelKit), every proof after the summon reports it (`view store: a
   PanelCloneView for message <id> is not the kit build_client was given or one of its clones`; J2 `other-kit-clone` is
   that case), so a consumer that gates taps on `fresh=True` refuses every tap. This is the ask's definition, kept: a
   factory meant to pass returns the kit given to `build_client` (GsdAlertBot does not summon, 01-CONTEXT :335-336).

## 7. Secret redaction — insertion seams into a consumer's own logging (SEAM-08, implemented)

**Source:** `yahir_reusable_bot/redact/` (`core.py`, `registry.py`, `sink.py`, `verify.py`,
`processor.py`, `__init__.py`)

Every other seam in this guide is the host implementing a Protocol the module calls. SEAM-08
**inverts** that shape: the module supplies callable mechanism — `RedactingWriter`,
`assert_redaction_active`, `REDACTION_PROCESSOR_MARKER`, `redaction_processor` — plus a
registration entry point (`register_patterns`, Phase 5), and the HOST wires that mechanism into
its OWN `structlog.configure()` call. There is no redaction Protocol here and none to go looking
for — this is the single most useful sentence in this section for a future reader.

**What the module owns versus what the host injects.** The module owns the pattern-pair type and
its literal mode (`RedactionPattern`, Phase 5), the substitution loop (`redact_secrets`), the
vetting registration call (`register_patterns`), the sink (`RedactingWriter`), its redaction
counter, the wiring self-check (`assert_redaction_active`), and the optional processor
(`redaction_processor`). The host owns every pattern's CONTENT (what a secret shape looks like),
the decision to wire redaction at all, the wiring itself, and the disablement value. The module
hardcodes no pattern and never configures logging on its own initiative — it never calls
`structlog.configure()` and never assigns to `sys.stderr` by itself.

**Recipe 1 — required.** Pass `RedactingWriter` as the render target of the host's own logger
factory, in the host's own composition root:

```python
import sys
import structlog
from yahir_reusable_bot.redact import RedactingWriter

structlog.configure(
    logger_factory=structlog.PrintLoggerFactory(
        file=RedactingWriter(sys.stderr, patterns)
    ),
)
```

**Recipe 2 — optional, broader.** The host assigns `RedactingWriter` over the process's own
`sys.stderr` in its own composition root:

```python
sys.stderr = RedactingWriter(sys.stderr, patterns)
```

This additionally covers stdlib `logging` records, bare `print()` calls, and third-party library
output the structlog-only recipe never sees. The ordering constraint is a hard requirement, not a
tip: this assignment must happen **before any** stdlib `logging` handler is constructed, because a
handler resolves its stream at construction time — an already-bound handler keeps writing to the
original stream even after the swap. The module never performs this assignment itself; the host's
own visible line of code does, which is what keeps a security-relevant process-wide mutation
auditable.

**Proving it is on.** `assert_redaction_active(*, deep=False)` raises rather than returns a status
— call it once at boot AND again after any reconfiguration, because `structlog`'s configuration is
global mutable state and a second `structlog.configure()` call can drop the wiring with no error of
its own. The opt-in `deep=True` option proves the scrub code path executes against a non-secret
probe entirely in memory, and catches an empty pattern set and a disabled writer; it does NOT prove
that any particular secret shape is covered, and it deliberately does not require a canary pattern.

**The optional processor.** `redaction_processor(patterns)` is additive defense-in-depth for
field-level `event_dict` scrubbing before serialization. It has a chain-order precondition — place
it after the exception formatters (`structlog.processors.format_exc_info` /
`structlog.processors.dict_tracebacks`) in the processors chain, or it never sees traceback text —
and, stated at least as prominently as its benefit: it is **NOT** a substitute for the sink, because
some renderers (`structlog.dev.ConsoleRenderer`) format exception output directly into their own
output buffer regardless of where the processor sits in the chain. The self-check warns, never
raises, about ordering; a host's own hand-written redaction processor can opt into that same check
by setting `REDACTION_PROCESSOR_MARKER` truthy on its own callable.

**Telemetry, described accurately.** `RedactingWriter.redaction_count` is readable off the live
writer instance, and an optional `on_redaction` push hook can be supplied at construction. It
counts **changed writes**, not individual substitutions, and is monotonic for process lifetime — a
rate is obtained by diffing two point-in-time reads, never by treating it as a per-substitution
total.

**When a pattern is malformed.** `register_patterns` vets every pattern at registration; a
hand-built, unregistered `RedactionPattern` sits outside that contract, and its substitution can
raise. When it does, the writer fails closed: it withholds the original payload and forwards a
fixed, non-secret, self-describing placeholder in its place. It does NOT forward the original — an
unproven payload might carry the very secret redaction exists to catch — and it does NOT raise,
because an exception inside a logging call would break the caller and can mask the very error being
logged. The optional `on_error` hook, supplied at construction alongside `on_redaction`, fires once
the placeholder has already reached the target, receiving only the caught error: it deliberately
does not receive the withheld payload, and `redaction_count` does not move on this path, because no
substitution occurred — only a withholding. Wire the hook if a silently-withheld log line would
matter, and prefer `register_patterns` over hand-building a `RedactionPattern`, which is what keeps
this branch unreachable in the first place.

**Known limitations.**

- The self-check cannot see a writer nested inside the host's own proxy and will raise — wrap the
  stream with `RedactingWriter` FIRST, then wrap that in any additional proxy.
- The self-check reads a private attribute of the logging library's shipped factories, and the
  dependency is pinned with a lower bound only — a future release can break it; it fails loudly
  with a distinct message naming the installed version rather than silently passing.
- Recipe 2 is a Python-level stream proxy and therefore cannot intercept a write made through the
  stream's raw byte buffer or a direct file-descriptor write.
- A `name=value`-shaped pattern whose value boundary excludes a quote or backslash can under-redact
  a secret whose own value contains one of those characters inside already-escaped text —
  literal-value mode (`RedactionPattern.literal`) matches verbatim and sidesteps it.
- `RedactingWriter` is a TEXT-MODE sink when redaction is active: a `bytes`-like payload is decoded
  to `str` and the scrubbed `str` (not a re-encoded `bytes`) is forwarded, so the wrapped target must
  accept `str` (`sys.stderr`, a `"w"` file, structlog's render file). A binary-only target (`"wb"`
  file, `sys.stdout.buffer`, a socket) works only while redaction is disabled/unpatterned — where the
  original `bytes` is forwarded by identity — and raises `TypeError` once redaction turns on. Wrap the
  target's text layer, not its raw byte buffer.

**Implemented:** `RedactingWriter` (rendered-text sink, both recipes, redaction counter,
`probe_redaction_path`), `assert_redaction_active` (wiring proof, opt-in deep check, ordering
warning), `redaction_processor` (optional event-mapping scrub). **Deferred:** a safe
pattern-builder helper, per-pattern replacement beyond the template mechanism and partial masking,
config-driven pattern loading, a chain-builder helper for processor ordering, and an unwrap
convention for a consumer proxy nested around the writer.

---

## 8. Status reporting (SEAM-09, implemented)

**Source:** `yahir_reusable_bot/lifecycle/status.py`, `channels/reporting.py`, `scheduler/engine.py`, `discord/gateway.py`

A bot reports liveness and its last outcomes to `$XDG_STATE_HOME/yahir-bots/<slug>.json`
(schema_version 1) so the usage-dashboard Bots tab can show it. The hub owns the file contract;
every observer hook is opt-in and does nothing when unwired. Sketch (the scaffolder's `wiring.py`
stub carries the same):

```python
from yahir_reusable_bot.lifecycle import StatusReporter
from yahir_reusable_bot.channels import ReportingChannel

reporter = StatusReporter("<slug>", scope="user", patterns=<your redaction patterns>)
reporter.start(loop=<the bot's main asyncio loop>)         # first write + heartbeat; the loop makes a hang visible
channel = ReportingChannel(channel, reporter.record_delivery)   # + record=("send_briefing",) for extra delivery methods
engine = SchedulerEngine(scheduler, on_job_result=reporter.record_job)
client = build_client(on_message=..., view=..., on_connection=reporter.mark_discord)
# once healthy: reporter.running()      on graceful shutdown: reporter.stopping()
```

**A bot with no asyncio loop** (e.g. a main thread parked on an Event, work on scheduler threads —
WeatherBot's shape): do **not** call `start()`. Its timer thread would keep beating even while the
scheduler is stalled. Instead write the first status with `reporter.heartbeat()` at startup and call
`reporter.heartbeat()` from the bot's own recurring scheduler job, constructing the reporter with
`interval_s=` equal to that job's period (readers mark it stale after 3 x `interval_s`, so a stalled
scheduler goes red). If that job is also wired through `on_job_result`, `last_job` will usually
name it.

Guarantees:

- **Heartbeat** is timed by the reporter's own daemon thread (`interval_s`, default 60 s); no
  scheduler wiring is needed. Pass the bot's event loop to `start(loop=...)` and each beat is posted
  onto that loop, so a hung loop stops beating. Readers treat a heartbeat older than 3 x
  `interval_s` as stale and show red. Without a loop only process death (SIGKILL) is detected.
- **`hub_version`** defaults from the installed package metadata; do not pass it.
- `mark_discord(True)` also promotes `state` from `starting` to `running` (never touches `stopped`).
- **Best-effort writes:** atomic (temp file + `os.replace`, file mode 0600), and any write error is
  swallowed and logged at debug. Status reporting never raises into the bot.
- **Redaction:** every error string first passes the built-in baseline that is always applied (Discord
  webhook URLs, Discord bot tokens, `Bearer` values, `Authorization` header values, and
  `token=` / `key=` / `secret=` style values), then the bot's own `patterns`.
- **300-character cap** on every recorded error string. No message content is ever recorded.
- **`stopping()`** on graceful shutdown records `state: stopped`, so a deliberate stop is
  distinguishable from a crash.
- `ReportingChannel` re-raises channel exceptions after recording them; observer failures in any hook
  are swallowed. `record=("method", ...)` observes extra delivery methods (each must return a
  `DeliveryResult`) the same way as `send`; any other attribute passes through to the wrapped channel.

---

## How a host wires the module

The host imports the module's generic mechanisms and injects all of its specifics at a single
**composition root** (the only crossing point — a stable, public-name boundary). The host
supplies the concrete `Channel`, the `JobStore` (today `MemoryJobStore`), the config
`validate` / `desired_jobs` hooks, the health-check callback, the command specs, and the panel
`render` function. None of these require subclassing — the ports are structural Protocols.
