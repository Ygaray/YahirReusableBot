# Proceeding on the recommendations unless you say

- **V2-Q1: what do the two doors bind?** The ruling says every bind site accepts only
  `isinstance(view, PanelCloneView) and view._owner is self`, and it names `summon_panel` and `setup_hook` as bind sites.
  Today (e1513f5) those two doors bind the `PanelKit` itself.
  Options: (a) both doors check the PanelKit and then bind `panel.build_render_view()`, so every hub bind is a clone
  owned by a final PanelKit and the PanelKit itself never enters discord.py's ViewStore; (b) keep binding the PanelKit at
  the two doors and use a second predicate there (`isinstance(view, PanelKit)`).
  **Recommendation: (a).** It gives one predicate at every site, as the ruling words it. Because the clone is built on
  the bot loop, FR-070 also holds with no arming tasks: the per-summon `wait()` task (r3 F4, change 7) goes away.
  `panel.stop()` still ends the panel, because the one gate rejects taps once the panel is finished.
  The cost: inside a callback on any message the hub binds, `self.view` is a clone, so a consumer must call
  `self.view.owner` to reach the panel (this already works on both; a consumer's own bind of the PanelKit
  still gives the PanelKit, change 13).
  **Status: proceeding on (a)**, built in 0583213. Later rulings narrowed it without changing the choice: the
  predicate uses exact types (`type(view) is PanelCloneView`, `type(owner) is PanelKit`; T-6429, D-2815), and a
  consumer's own bind of the PanelKit gives the PanelKit only for a panel built on the running loop; one built off
  the loop is refused with `ValueError` at the registration point (D-2827, change 13).
