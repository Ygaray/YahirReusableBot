# Changelog

All notable changes to `yahir-reusable-bot`. Versions are semver git tags (immutable); a change
here reaches a consumer only after that consumer repins (see `ECOSYSTEM.md` §3).

## Unreleased (for v0.3.2)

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
  error reaches the caller. A factory returning the `PanelKit` behaves exactly as before. The
  `panel_factory` annotation is unchanged (`Callable[[], View]`); narrowing it is planned for
  v0.4.0.
- **`build_client` refuses a non-`PanelKit` view.** `setup_hook` used to `add_view` any injected
  view; after a restart a plain `discord.ui.View` carrying the panel's custom ids answered every
  user's taps ungated. It now raises `TypeError` ("build_client: view must be a PanelKit ...")
  before arming and `add_view`. Both doors use one check (`panelkit._require_panelkit`). The
  `view` annotation is unchanged until v0.4.0.
- **`PanelKit` refuses `discord.ui.DynamicItem` children.** discord.py stores a dynamic item's
  `custom_id` template in a global pattern map and runs only the item's own check on a matching
  tap, never the panel's `interaction_check` / `on_error`. Construction (and every clone render)
  now raises `TypeError` for a contributor that returns one.

### Fixed

- **FR-070 — a view built before the event loop runs dropped every tap.** `build_client`'s
  `setup_hook` now arms the injected view on the running loop (public `View.wait()`) before
  `add_view`, so a `PanelKit` built in a sync composition root dispatches. A finished view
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
