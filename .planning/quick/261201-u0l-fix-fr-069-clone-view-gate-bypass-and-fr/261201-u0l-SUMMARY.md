---
quick_id: 261201-u0l
status: complete
commits: [2cb5e3a, 1297064, bcb08b3, e95b0c1, d647bc3, 962911e, 71c4eea, 1ab9d3f, 4ac78be, e8e50c4, 421c06f, 1543a6d, 824b1d8, fcb52dd, 3f8ace4, e14778e, 7266bc4, 8189a3e, 7b07bbb, c442f58, e55ffe3, c51dcb4, e6686e8, 0dd5418, dc93b0b, ed8fd30, 4a5bd50, 7c26566, d0d544a, 39b169c, 82fa816, 87a3538, 0c41f0a, 72e348c, 2c2f1a8, 87fb817, a55d177, 35dbd3c, 008b77f]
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

## Review r1 fold

All eight items are folded red-first on `cloud/hub-fix-fr069-070`. C3 and E are not
behaviour changes. Every red reason is in `RED-OUTPUT.txt` §4-6, captured on 4ac96c5 in a
throwaway worktree.

- **A (one enforcement point):** `panelkit._require_panelkit(view, door)` is the single
  `isinstance(PanelKit)` check. `summon_panel` uses it (its message ending changed to "Nothing was registered or posted." — corrected in the r2 fold, which pins it), and so
  does `build_client`'s `setup_hook`: a non-PanelKit view raises `TypeError` before arming and
  before `add_view` (A2: red e14778e, fix 7266bc4). `PanelKit` construction and every clone
  render refuse `discord.ui.DynamicItem` children (A1: red fcb52dd, where the ViewStore probe
  recorded `hits=[222]`; fix 3f8ace4 + 39b169c).
- **B:** the AST guard is now resolution-based (7c26566), covering import aliases, transitive
  subclassing, positional `add_view`/`store_view`, and the helper allowlisted by its resolved
  name. All 13 blind-spot mutants (11 rogue-file rows + 2 in-place; a 12th rogue row was already green) were red first against the old guard (ed8fd30) and are red
  under the new one. One more mutant, `helper-isinstance-removed`, is also red under the new
  guard.
- **C1:** `build_render_view` raises `RuntimeError` off the running loop (red 8189a3e, fix
  7b07bbb).
- **C2:** `PanelKit.stop()` is final: `is_finished()` returns True even when the panel was
  stopped off-loop, so `setup_hook` refuses it (red c442f58, fix e55ffe3). The docs now say
  "finished (`is_finished()`)".
- **C3:** the foreign-loop row now drops its references and calls `gc.collect()`, and it
  asserts the debug event (c51dcb4, 4a5bd50). With `_consume` removed in a scratch worktree the
  row goes red with "Task exception was never retrieved".
- **D:** `PanelKit.owner` returns the panel, so `self.view.owner.build_render_view()` works on
  both the canonical panel and a clone (red e6686e8, fix 0dd5418, test import fix dc93b0b).
- **E:** the PLAN cites `dispatch_view` as view.py:1054-1085, VERIFICATION line numbers are
  refreshed to 39b169c, and the STATE row is updated. Docs are in d0d544a.
- Suite: 314 passed / 3 failed (4ac96c5) → 346 passed / 3 failed (the same doc-drift rows).
  Ruff 7 → 7, hygiene 10/10, pyright 1 NEW (`channels/reporting.py`) → the same 1.

## Review r2 fold (owner ruling D-2788: narrow, one more fold; release as 0.4.0, not tagged)

Root cause removed: r1 checked what gets BUILT (contributor output); r2 checks what gets
REGISTERED OR BOUND. Red first on 0bf856e for every behaviour change (`RED-OUTPUT.txt` §7),
one layer removed per mutant on 35dbd3c (§8, all red).

- **1a/1b (red 82fa816, fix 72e348c):** `_require_panelkit` validates the whole view (PanelKit;
  no gate method replaced on the class, a mixin, after definition or on the instance, compared
  against import-time originals; no DynamicItem in `walk_children()`). `PanelKit` and
  `PanelCloneView` refuse gate overrides in `__init_subclass__` (`interaction_check`,
  `on_error`, `_scheduled_task`, `_dispatch_item`, `_start_listening_from_store`, `add_item`),
  refuse DynamicItems in `add_item`, and re-check gate + children in
  `_start_listening_from_store`, the first call of discord.py's `ViewStore.add_view` (the point
  every bind converges). `_refuse_dynamic_items` stays the one predicate.
- **2 (red 87a3538, fix 2c2f1a8):** the AST guard reports an unresolved class base and any
  non-literal `**` as violations; the stated limits list what the static guard cannot see.
- **3 (fix 87fb817):** `summon_panel` arms the factory's panel on the running loop before posting.
- **4 (fix a55d177):** `setup_hook` logs a refusal / `add_view` error at CRITICAL
  (`persistent view refused at setup_hook`), then re-raises.
- **5 (0c41f0a, 008b77f):** the summon refusal text is pinned by equality (it changed in r1);
  r1 counts, the D-row cause and VERIFICATION truth 1 corrected.
- **0.4.0 (35dbd3c):** version bumped (pyproject + uv.lock, no tag), `build_client(view:
  PanelKit)`, `PanelFactory = Callable[[], PanelKit]`, CHANGELOG "Breaking (security)".
- Suite: 346 passed / 3 failed (0bf856e) → 376 passed / 3 failed (the same doc-drift rows).
  Ruff 7 → 7, hygiene 10/10, pyright 13/12 (1 NEW, `channels/reporting.py`) → the same.
