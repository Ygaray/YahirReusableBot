# Changelog

All notable changes to `yahir-reusable-bot`. Versions are semver git tags (immutable); a change
here reaches a consumer only after that consumer repins (see `ECOSYSTEM.md` §3).

## 0.5.1 — 2026-12-08

Patch, additive: no existing name or default behaviour changes (D-3224).

### Fixed

- **`BotThread`**: an inbound gateway crash is logged with its traceback (`exc_info`), not a bare 'crashed' line.
- **`PrivilegedIntentsRequired`** (Discord closes 4014 when a requested privileged intent is off in the developer portal)
  now records `death_reason` `privileged_intents` and logs a CRITICAL naming the requested privileged intents and the
  portal path. Seen live on GSD-alert-bot's first gateway connect (T-7541).

### Added

- **`build_client(..., intents=None)`**: a consumer may pass its own `discord.Intents` (copied; anything else raises
  `TypeError`). Omitted keeps today's three (guilds, guild_messages, message_content), so every consumer is unchanged.

## 0.5.0 — 2026-12-03

Minor, additive: no existing name, signature or behaviour changes.

### Added

- **`slot_contributor(*, marker, prefix, count, labels, on_tap)`** (new, exported from `yahir_reusable_bot.discord`):
  an `ItemContributor` of hub-owned buttons `f"{marker}{prefix}{i}"` (i = 1..count, five per row, count <= 25). On the
  panel and on every clone the hub posts or registers, all `count` slots are present, labelled `1..count`; on a clone
  built by a `TapContext`, `labels(selection)` decides each slot: a list of `count` entries, each `(label, primary)` or
  `None` (no button). A tap that passes the panel's operator gate runs `await on_tap(tap, i)`.
- **`TapContext`** (new): what `on_tap(tap, i)` receives. Its public members are only `user_id`, `message_id`,
  `ack(*, embed, content, disabled)` (edits the tapped message with the panel's own clone), `finish(*, embed, content,
  view)` (`view="clone"` rebinds the ack's clone, `None` removes the slot buttons) and `reply_ephemeral(text)`; embeds are
  plain `dict`s and text is a plain `str` (subclasses are refused). All three return `None`. After `on_tap` returns, the context is closed.
- **`TapError`** (new): every failure of a call to `ack`, `finish` or `reply_ephemeral` that matches the signature is
  one `TapError` carrying text only, raised `from None`; no discord.py object is reachable from it, its traceback or anything else the tap path
  hands app code (see EXTENSION-GUIDE §6 for the exact claim and what it excludes).
- **`registration_proof(client)`** (new, exported from `yahir_reusable_bot.discord`): the client's registrations
  compared for equality with what `build_client` recorded as it returned: views other than the panel's own clones,
  dynamic items, and `on_*` attributes and listeners that were added, changed or removed. `[]` means clean; otherwise
  one text entry per mismatch (no discord.py object). `setup_hook` runs it as its last step and keeps the result.
- **`BotThread.registration_mismatches(*, fresh=False, timeout=2.0)`** (new): the result `setup_hook` kept, or a
  fresh proof run on the bot's event loop (`fresh=True`, safe from a worker thread); `None` until `setup_hook` ran. A
  timeout, a stopped loop or a failing proof gives a one-entry reason, never `[]`; it never raises.

## 0.4.0 — unreleased (version bumped, not tagged)

Released as a minor (owner decision D-2788), not v0.3.2: the panel doors now refuse views and
subclasses v0.3.1 accepted, and their annotations are narrowed.

### Breaking (security)

Each item fails loudly (`TypeError` or `ValueError`, identity-free text) instead of binding a
panel that a non-operator could drive:

- **`PanelKit` and `PanelCloneView` are final.** Defining a subclass (class statement, `type()`,
  or a cooperative mixin) raises `TypeError` at class definition, i.e. at import of the consumer
  module, and every hub check also requires the EXACT class (`type(x) is PanelKit` /
  `type(view) is PanelCloneView`): an object whose class skipped that hook (a base whose
  `__init_subclass__` does not chain, a `__bases__` reassignment, a `__class__` property) is
  refused at both doors and at every hub bind, and at the registration point when its class
  keeps the hub's hook. Both classes carry `@typing.final`, so pyright flags a subclass. A test
  double of either class (`MagicMock(spec=...)`, `MagicMock(spec_set=...)`,
  `create_autospec(..., instance=True)`) is not the exact class either, so `setup_hook`,
  `summon_panel`, `PanelCloneView(owner)` and every hub bind refuse it with `TypeError`; pass a
  real `PanelKit`. An instance attribute that replaces a class method is refused at assignment
  and at every bind, and the registration hook cannot be replaced on the instance.
  **Migration:** `PanelKit` is final, so move subclass behaviour into contributors
  (`ItemContributor`), the injected `dispatch` / `render`, or a wrapper object that holds the
  `PanelKit`.
- **Every hub bind passes a `PanelCloneView`**, so on every message the hub binds `self.view` in a
  panel callback is a `PanelCloneView` (also after a restart or a summon). One bind check
  (`_bindable`) runs immediately before each hub bind and raises `TypeError` before the edit,
  post or `add_view` unless the view is exactly a `PanelCloneView` owned by that panel, the
  owner is exactly a `PanelKit`, neither carries an instance attribute shadowing a class method
  or property, and no child is a `DynamicItem`. Exception: a consumer that binds the `PanelKit`
  itself (`client.add_view(panel)`, `edit_message(view=panel)`) of a panel built on the running
  loop gets the `PanelKit` as `self.view` on that message, still gated by the panel's own
  `interaction_check`. Reach the panel with `self.view.owner`, which works on both
  (`PanelKit.owner` is the panel). Contributors run again at each door: `setup_hook` and
  `summon_panel` call `build_render_view()`, so every contributor runs once per door call as
  well as on every re-render, not only at construction; return fresh items each time.
- **Items added to the `PanelKit` itself (`panel.add_item(x)`) are no longer bound by any hub bind.** Every hub bind is a `PanelCloneView` rebuilt from the command buttons and the contributors only, so `x` never reaches a hub-bound message; use a contributor instead. A tap on such an item on a message posted by v0.3.1 and not re-rendered is dropped by discord.py with no log.
- **A self-bind of a `PanelKit` built off the event loop is refused** (new in 0.4.0): `client.add_view(panel)` or `edit_message(view=panel)` of a panel built with no running loop, or `client.add_view(clone)` of a `PanelCloneView` you constructed with no running loop, raises `ValueError` at the registration point and files nothing (discord.py would have dropped every tap on it); on `edit_message` or `send` that point comes after discord.py's HTTP edit, so the message already shows the view's components and the previous bind for it stays filed; the error names the fix: re-render with `self.view.owner.build_render_view()`, or build the panel on the running loop.
- **`PanelCloneView(owner)` refuses an owner that is not exactly a `PanelKit`** at construction
  (`TypeError`), and the owner is fixed afterwards: `owner` / `_owner` is read-only; a set, a
  delete, `object.__setattr__` / `object.__delattr__` and a second `__init__` raise `TypeError`;
  a `vars()` / `__dict__` write changes no read and is refused at the next bind.
- **`build_client(view=...)` takes a `PanelKit` only** (annotation narrowed from
  `discord.ui.View`). Anything else is refused in `setup_hook` with `TypeError`, before
  `add_view` and the gateway connect; `build_client` itself does not raise. The refusal (or the
  stopped panel's `ValueError`, below) is logged at CRITICAL as `persistent view refused at
  setup_hook` and re-raised, so under `BotThread` the thread dies with
  `death_reason() == "crashed"`.
- **`summon_panel`'s `panel_factory` must return a `PanelKit`** (`PanelFactory` narrowed to
  `Callable[[], PanelKit]`). A plain View, a `PanelCloneView` or a non-view is refused before
  any Discord I/O. The factory, the door check and the bind check now run first, before the pin
  scan. Refusal text:
  `summon_panel: panel_factory must return a PanelKit (the operator-gated panel view); got
  <Type>. Nothing was registered or posted.` (the r0 pre-release text ended "Nothing was
  posted.").
- **No `discord.ui.DynamicItem` anywhere in the panel.** Refused when a contributor returns one
  (also nested in a container), by `PanelKit.add_item` / `PanelCloneView.add_item` (e.g.
  `self.view.add_item(...)` inside a callback), by both doors and every hub bind (whole
  `walk_children()`), and at the registration point (`ViewStore.add_view` ->
  `_start_listening_from_store`). The hub's own binds refuse BEFORE any HTTP call. A consumer's
  own `edit_message(view=...)` refused at the registration point is refused AFTER discord.py's
  HTTP edit (discord.py stores the view after the request): the message shows the new
  components, the refused view is not filed, and the previous bind for that message stays
  registered in the `ViewStore`, so taps go to the previous, still-gated view (fails closed).
  The message no longer says "a contributor returned"; it reads `PanelKit: a
  discord.ui.DynamicItem (<Type>) cannot be part of the panel. ...`.
- **`build_render_view()` / `_build_clone_view()` off the running loop raise `RuntimeError`.**
- **`PanelKit.stop()` ends the panel:** every bound clone rejects every tap (log
  `panel reject (stopped)`, no ephemeral), and a stopped panel is refused at `setup_hook` AND at
  `summon_panel` with `ValueError` "`<door>` a PanelKit that is not finished (stop() ran); got a
  finished PanelKit. Nothing was registered or posted." (the `setup_hook` text was discord.py's
  `View is already finished.`). `is_finished()` is True after `stop()`, even off the loop.
- **Non-operators are rejected on every panel message the hub binds** (FR-069): a consumer
  relying on anyone being able to tap the panel will see the identity-free ephemeral "This panel
  is in use by someone else." instead; bot and user-less taps are rejected silently with a log.
- Not claimed (out of model): class patching, a shadow written after the last bind, an item object shared with another view, writes to the hub-private fields and the rest of the list in EXTENSION-GUIDE.md §6 "Out of model".

### Security

- **FR-069 — the panel render clone bypassed the operator gate.** `PanelKit`'s clone path returned
  a plain `discord.ui.View`; discord.py 2.7.1 binds that clone to the panel message and runs the
  gate of the view owning the tapped item, so after the operator's first tap any user who could
  see the message could use every control, and a raising callback skipped the panel's error
  backstop. The single clone path is now the public `PanelKit.build_render_view(disabled=False)`,
  returning a `PanelCloneView` whose `interaction_check` and `on_error` delegate to the owning
  panel. `_build_clone_view` remains as a private alias.
- **`summon_panel` refuses a non-`PanelKit` `panel_factory()` result.** The factory's view is
  bound to the fresh panel message; a plain `discord.ui.View` there has discord.py's default
  allow-all `interaction_check`. `summon_panel` now raises `TypeError` ("panel_factory must
  return a PanelKit ...") before any Discord write (no pin scan, send, pin or delete), and the
  error reaches the caller. A factory returning the `PanelKit` behaves as before, except that it
  is now called before the pin scan, and the message gets a fresh `PanelCloneView` built on the
  running loop, never the factory's `PanelKit`. The annotation is narrowed to
  `Callable[[], PanelKit]` in this release.
- **`build_client` refuses a non-`PanelKit` view.** `setup_hook` used to `add_view` any injected
  view; after a restart a plain `discord.ui.View` carrying the panel's custom ids answered every
  user's taps ungated. It now raises `TypeError` ("build_client: view must be a PanelKit ...")
  before `add_view`. Both doors use one check (`panelkit._require_panelkit`: exact type, no
  instance shadow, not stopped) and register or post only a clone that passes the one bind
  check (`_bindable`). The `view` annotation is narrowed to `PanelKit` in this release.
- **`PanelKit` refuses `discord.ui.DynamicItem` children.** discord.py stores a dynamic item's
  `custom_id` template in a global pattern map and runs only the item's own check on a matching
  tap, never the panel's `interaction_check` / `on_error`. Construction (and every clone render)
  now raises `TypeError` for a contributor that returns one; review r2 extends this to every
  child path and to the registration point (see Breaking).

### Fixed

- **FR-070 — a view built before the event loop runs dropped every tap.** `build_client`'s
  `setup_hook` now registers a `PanelCloneView` built on the running loop (no arming task), so a
  `PanelKit` built in a sync composition root dispatches. `summon_panel` posts a fresh
  `PanelCloneView` built on the running loop the same way, so an off-loop panel returned by the
  factory dispatches on the new message too, and no background task is created per summon. A
  stopped panel is refused at both doors (`ValueError`, see Breaking).
- **`PanelKit.build_render_view()` fails loudly off the running loop** (`RuntimeError`) instead
  of returning a clone that would drop every tap silently. Call it on the bot loop.

### Added

- `PanelCloneView` (with a public `owner`), re-exported from `yahir_reusable_bot.discord`;
  `PanelKit.build_render_view()`; `PanelKit.owner` (the panel itself), so the re-render recipe
  `self.view.owner.build_render_view()` works on the canonical panel and on a clone alike.
  Consumers that re-render the panel message themselves should switch to it.
