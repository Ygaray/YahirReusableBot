---
quick_id: 261201-u0l
status: complete
commits: [2cb5e3a, 1297064, bcb08b3, e95b0c1, d647bc3, 962911e, 71c4eea, 1ab9d3f, 4ac78be, e8e50c4, 421c06f, 1543a6d, 824b1d8]
---

# Quick 261201-u0l summary — FR-069 + FR-070

- **Red (2cb5e3a):** 35 new rows (`tests/test_panelkit_clone_gate.py`,
  `tests/test_gateway_offloop_view.py`); 28 failed on cloud/hub-base, 7 green guards
  (output: `RED-OUTPUT.txt`).
- **FR-069 (1297064):** `PanelKit.build_render_view()` → `PanelCloneView` whose
  `interaction_check`/`on_error` delegate to the owning panel. All clone callers (cue ack,
  result, error_message edit, `_safe_error_edit`) use it; `_build_clone_view` is a private alias.
- **FR-070 (bcb08b3):** `build_client`'s `setup_hook` arms the injected view on the running
  loop with public `View.wait()` (background task, strong ref, `sleep(0)` before `add_view`).
  Arm chosen over fail-loud: arming is safe with public API, works for any View, and a stopped
  view still fails loudly via discord.py's own `ValueError` in `add_view`.
- **Docs (e95b0c1):** EXTENSION-GUIDE §6, new `CHANGELOG.md` "Unreleased (for v0.3.2)".
- **Verifier advisory A2 (962911e red, 71c4eea fix):** `PanelCloneView.owner`, so a callback on a
  clone re-renders gated via `self.view.owner.build_render_view()`. A1 documented (one view per
  client run); A3 raised as owner question HF-Q4.
- Suite 264 passed / 3 failed (base) → 300 passed / 3 failed (the same pre-existing doc-drift rows).
- Code review: done inline by the verifier pass (no separate gsd-code-reviewer run). <!-- gsd:quick-review -->

## Pre-check fold (r0)

- **AST row (1ab9d3f, refined in e8e50c4):** `tests/test_panel_view_sites.py` parses
  `yahir_reusable_bot/discord/*.py`: every `view=` is a `build_render_view(...)` /
  `panel_factory()` call (or a local bound only to one, in the same function); the only
  `discord.ui.View` subclasses are `PanelKit` and `PanelCloneView`. Mutation-proven red.
- **panel_factory door closed (red 4ac78be, fix e8e50c4, docs 421c06f):** `summon_panel` raises
  `TypeError("summon_panel: panel_factory must return a PanelKit ...")` before any Discord I/O;
  the error propagates to the caller. Annotation unchanged until v0.4.0.
- **RED-OUTPUT (1543a6d):** every red row now carries its failure reason.
- **PLAN fix (824b1d8):** a stopped view fails via discord.py `add_view`'s `ValueError`, not a
  hub `RuntimeError` (this SUMMARY already said ValueError).
- Suite 300 passed / 3 failed (e55b35e) → 314 passed / 3 failed (same doc-drift rows).

Deviations: see `.planning/cloud/STEP-REPORT-hubfix.md`.
