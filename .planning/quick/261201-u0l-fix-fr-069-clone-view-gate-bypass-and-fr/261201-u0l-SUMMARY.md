---
quick_id: 261201-u0l
status: complete
commits: [2cb5e3a, 1297064, bcb08b3, e95b0c1]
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
- Suite 264 passed / 3 failed (base) → 299 passed / 3 failed (the same pre-existing doc-drift rows).

Deviations: see `.planning/cloud/STEP-REPORT-hubfix.md`.
