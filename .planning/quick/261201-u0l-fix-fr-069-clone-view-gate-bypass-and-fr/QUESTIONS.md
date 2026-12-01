# Proceeding on the recommendations unless you say

- **HF-Q1 — keep the private `_build_clone_view` alias?** Options: (a) keep it as a thin alias of
  `build_render_view` through v0.3.x; (b) delete it now. **Recommendation: (a)** — a consumer that
  reached into the private name keeps working (and now gets the gated view) until a minor bump.
- **HF-Q2 — release vehicle.** Options: (a) ship FR-069 + FR-070 as v0.3.2 (patch: fixes plus the
  additive `PanelCloneView` / `build_render_view`); (b) v0.4.0. **Recommendation: (a)** — no
  existing signature changed; FR-069 is a security fix consumers should take without friction.
- **HF-Q3 — the 3 `tests/test_doc_drift.py` failures present on cloud/hub-base itself.** They
  reference `.planning` paths (`phases/07-...`, `REQUIREMENTS.md`, a HUMAN-UAT line) that this
  private mirror lacks or words differently. Options: (a) leave them to the public repo where the
  paths exist; (b) fix the mirror's planning tree. **Recommendation: (a)** — out of scope here,
  and the same tests likely pass on the public tree; confirm with one run there before tagging.
- **HF-Q4 — enforce `summon_panel`'s `panel_factory` type (verifier advisory A3).** It is typed
  `Callable[[], discord.ui.View]`; only the docs require it to return the `PanelKit`. Options:
  (a) docs only (as now); (b) narrow the type to `PanelKit | PanelCloneView` in v0.4.0;
  (c) log CRITICAL at summon time when it returns another View. **Recommendation: (b)** in the
  next minor: a type error is caught at the consumer's pyright gate without changing runtime.
