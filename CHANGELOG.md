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

### Fixed

- **FR-070 — a view built before the event loop runs dropped every tap.** `build_client`'s
  `setup_hook` now arms the injected view on the running loop (public `View.wait()`) before
  `add_view`, so a `PanelKit` built in a sync composition root dispatches. A stopped view still
  fails loudly (`ValueError` from `add_view`).

### Added

- `PanelCloneView` (with a public `owner`), re-exported from `yahir_reusable_bot.discord`;
  `PanelKit.build_render_view()`.
  Consumers that re-render the panel message themselves should switch to it.
