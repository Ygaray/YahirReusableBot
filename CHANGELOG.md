# Changelog

All notable changes to `yahir-reusable-bot`. Versions are semver git tags (immutable); a change
here reaches a consumer only after that consumer repins (see `ECOSYSTEM.md` §3).

## 0.4.0 — unreleased (version bumped, not tagged)

Released as a minor (owner decision D-2788), not v0.3.2: the panel doors now refuse views and
subclasses v0.3.1 accepted, and their annotations are narrowed.

### Breaking (security)

Each item fails loudly with `TypeError` (identity-free text) instead of binding a panel that a
non-operator could drive:

- **`build_client(view=...)` takes a `PanelKit` only** (annotation narrowed from
  `discord.ui.View`). Anything else is refused in `setup_hook`, before arming, `add_view` and the
  gateway connect; the refusal (or `add_view`'s `ValueError` for a finished view) is logged at
  CRITICAL as `persistent view refused at setup_hook` and re-raised, so under `BotThread` the
  thread dies with `death_reason() == "crashed"`.
- **`summon_panel`'s `panel_factory` must return a `PanelKit`** (`PanelFactory` narrowed to
  `Callable[[], PanelKit]`). A plain View, a `PanelCloneView` or a non-view is refused before
  any Discord I/O. The factory now runs first, before the pin scan. Refusal text:
  `summon_panel: panel_factory must return a PanelKit (the operator-gated panel view); got
  <Type>. Nothing was registered or posted.` (the r0 pre-release text ended "Nothing was
  posted.").
- **The panel gate is fixed.** A `PanelKit` or `PanelCloneView` subclass may not replace
  `interaction_check`, `on_error`, `_scheduled_task`, `_dispatch_item`,
  `_start_listening_from_store` or `add_item` (refused at class definition, including through a
  base mixed in ahead of it). Both doors also refuse a PanelKit whose gate was patched onto its
  class after definition or set on the instance. A subclass that keeps them is allowed.
- **No `discord.ui.DynamicItem` anywhere in the panel.** Refused when a contributor returns one
  (also nested in a container), by `PanelKit.add_item` / `PanelCloneView.add_item` (e.g.
  `self.view.add_item(...)` inside a callback), by both doors (whole `walk_children()`), and at
  the registration point (`ViewStore.add_view` -> `_start_listening_from_store`) for every bind
  of a hub view (`add_view`, `send(view=)`, `edit_message(view=)`). The message no longer says
  "a contributor returned"; it reads `PanelKit: a discord.ui.DynamicItem (<Type>) cannot be part
  of the panel. ...`.
- **`build_render_view()` / `_build_clone_view()` off the running loop raise `RuntimeError`.**
- **`PanelKit.stop()` is final:** `is_finished()` is True after it even off-loop, and a stopped
  panel is refused at `setup_hook` (`ValueError('View is already finished.')`).
- **Non-operators are rejected on re-rendered panels** (FR-069): after the first render the panel
  message carries a gated `PanelCloneView`; a consumer relying on anyone being able to tap a
  re-rendered panel will see the identity-free ephemeral "This panel is in use by someone
  else." instead.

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
  is now called before the pin scan and its panel is armed on the running loop before posting.
  The annotation is narrowed to `Callable[[], PanelKit]` in this release.
- **`build_client` refuses a non-`PanelKit` view.** `setup_hook` used to `add_view` any injected
  view; after a restart a plain `discord.ui.View` carrying the panel's custom ids answered every
  user's taps ungated. It now raises `TypeError` ("build_client: view must be a PanelKit ...")
  before arming and `add_view`. Both doors use one check (`panelkit._require_panelkit`), which
  validates the whole view (type, unreplaced gate, no DynamicItem at any depth). The `view`
  annotation is narrowed to `PanelKit` in this release.
- **`PanelKit` refuses `discord.ui.DynamicItem` children.** discord.py stores a dynamic item's
  `custom_id` template in a global pattern map and runs only the item's own check on a matching
  tap, never the panel's `interaction_check` / `on_error`. Construction (and every clone render)
  now raises `TypeError` for a contributor that returns one; review r2 extends this to every
  child path and to the registration point (see Breaking).
- **Gate overrides are forbidden** (review r2): a `PanelKit` subclass whose `interaction_check`
  returned `True` passed both doors in the r1 fold. Overrides of the gate methods are now refused
  at class definition and at both doors (see Breaking).

### Fixed

- **FR-070 — a view built before the event loop runs dropped every tap.** `build_client`'s
  `setup_hook` now arms the injected view on the running loop (public `View.wait()`) before
  `add_view`, so a `PanelKit` built in a sync composition root dispatches. `summon_panel` arms
  the factory's panel the same way before posting it (review r2), so an off-loop panel returned
  by the factory dispatches on the new message too. A finished view
  (`is_finished()`) is not armed and still fails loudly (`ValueError` from `add_view`). A
  `PanelKit` now reports `is_finished()` once `stop()` ran, so one built and stopped with no
  running loop is refused too instead of being revived by the arming.
- **`PanelKit.build_render_view()` fails loudly off the running loop** (`RuntimeError`) instead
  of returning a clone that would drop every tap silently. Call it on the bot loop.

### Added

- `PanelCloneView` (with a public `owner`), re-exported from `yahir_reusable_bot.discord`;
  `PanelKit.build_render_view()`; `PanelKit.owner` (the panel itself), so the re-render recipe
  `self.view.owner.build_render_view()` works on the canonical panel and on a clone alike.
  Consumers that re-render the panel message themselves should switch to it.
