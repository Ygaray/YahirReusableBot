---
quick_id: 261201-u0l
verified: 2026-12-01
mode: quick-task, non-interactive, goal-backward, adversarial
branch: cloud/hub-fix-fr069-070
base: origin/cloud/hub-base (781a1a6)
commits: [2cb5e3a, 1297064, bcb08b3, e95b0c1]
status: passed
blockers: 0
warnings: 0
advisories: 3
---

> Line numbers refreshed in the review r1 fold to the code at 39b169c (they predated 71c4eea);
> the verdict below is the original verifier's, for commits 2cb5e3a..e95b0c1.

# Verification: 261201-u0l (FR-069 clone gate bypass, FR-070 off-loop view drops taps)

**Verdict: PASSED.** Both goals hold in the source, not only in the tests. There are no
blockers or warnings. Three advisories cover hardening the consumer path. None of them
reopens FR-069 or FR-070 inside the hub.

## Must-haves (goal-backward)

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Every view the hub binds to a panel message is gated by PanelKit's one `interaction_check` | VERIFIED | `grep "view="` over `yahir_reusable_bot/` finds 5 bind sites: 4 x `self.build_render_view(...)` (panelkit.py:484/492/502/604 at 39b169c: cue, error_message, success, `_safe_error_edit`) and `summon_panel`'s `panel_factory()` (gateway.py:296 `view=panel` at 39b169c; since the r1 fold it passes `_require_panelkit` first, gateway.py:287). The hub has no `discord.ui.View(` constructor left (the old `view = discord.ui.View(timeout=None)` is gone). *Added in the r2 fold:* the sixth bind site, the A2 door, is `build_client`'s `setup_hook` → `client.add_view(panel)` (a positional bind `grep "view="` cannot see; `panel` comes from `_require_panelkit(view, "build_client: view must be")`). Since r2 every bind of a hub view is also re-checked at the registration point `PanelKit/PanelCloneView._start_listening_from_store` (first call of discord.py's `ViewStore.add_view`). |
| 2 | No gate logic is copied | VERIFIED | `PanelCloneView.interaction_check` is just `return await self._owner.interaction_check(i)`, and `on_error` is just `await self._owner.on_error(i, e, item)` (panelkit.py:176-212 at 39b169c). |
| 3 | Non-operator, bot and missing-user (None and MISSING) taps on a clone are rejected with the canonical ephemeral and log, and the callback is not reached | VERIFIED | discord.py 2.7.1 `_scheduled_task` (view.py:587-600) runs the gate of the owning view. That view is now the clone, which delegates. Tests cover every clone source: `test_clone_rejects_*` x {cue, success, error_message, safe_error_edit}. |
| 4 | Callback errors on a clone reach `PanelKit.on_error` (backstop log + generic edit) and never re-raise | VERIFIED | Covered by `test_clone_callback_failure_reaches_panelkit_on_error_backstop[*]` and `test_clone_on_error_chain_never_reraises_when_the_error_edit_fails`. |
| 5 | The gate does not block the operator; the clone keeps `timeout=None`, the canonical custom_id order and the public helper | VERIFIED | Covered by `test_clone_still_lets_the_operator_through[*]` and `test_public_render_view_helper_is_gated_persistent_and_canonical_order`. `PanelCloneView` is exported from `panelkit.__all__` and `yahir_reusable_bot.discord`. |
| 6 | A view built with no running loop dispatches taps after `setup_hook` | VERIFIED | `_arm_view_on_running_loop` creates a task for `view.wait()` (view.py:700-701 creates `__stopped` on the running loop) and then calls `sleep(0)` before `add_view`. Taps also cannot arrive before `setup_hook` returns, because it runs pre-connect. Tests: `test_offloop_panelkit_tap_is_scheduled_and_reaches_callback` and `test_offloop_plain_view_is_armed_too`. |
| 7 | A stopped view fails loudly, never silently | VERIFIED | Arming is skipped when `is_finished()`, and `Client.add_view` then raises `ValueError('View is already finished.')`. Covered by `test_stopped_view_fails_loudly_at_setup_hook`. |
| 8 | A view built on a foreign loop or on the running loop still dispatches, with no leaked task error | VERIFIED | The foreign-loop `RuntimeError` is caught by `_consume` and logged at debug. `_consume` checks `t.cancelled()` before `t.exception()`, so a cancelled task cannot raise inside the callback. Tests: `test_view_built_on_a_foreign_loop_*` and `test_onloop_view_still_dispatches_after_setup_hook`. |
| 9 | Docs are present (EXTENSION-GUIDE section 6, CHANGELOG "Unreleased (for v0.3.2)"); no version bump or tag | VERIFIED | Checked in diff e95b0c1. |
| 10 | The tests were red before the fix (TDD) | VERIFIED | Commit 2cb5e3a is tests only. `RED-OUTPUT.txt` lists the FR-069 and FR-070 failure rows; the green guards were green on the base. |

## Gate results

| Gate | Branch HEAD | Base 781a1a6 (throwaway worktree, since removed) | Delta |
|------|-------------|------|-------|
| `uv run --frozen pytest -q` | 299 passed, 3 failed | 264 passed, 3 failed | +35 new tests, all passing. The same 3 `test_doc_drift.py` failures occur on both (missing `.planning` paths in the mirror). |
| `uv run ruff check` | 7 errors | 7 errors | The same 7 E402 errors in `tests/test_status.py` (lines 127-231) occur on both. |
| `uv run pytest -q tests/test_import_hygiene.py` | 10 passed | n/a | Clean. |
| `uv run python scripts/pyright_baseline.py` | 1 new diagnostic | the same 1 | The same `channels/reporting.py` reportArgumentType diagnostic occurs on both, so the change adds none. |

## Adversarial probes (scratch script; the repo was not modified)

- **Arming task cancelled:** `_consume` checks `cancelled()` first, so nothing leaks. The task is
  only cancelled at `asyncio.run` teardown, and the hub never exposes a handle that could cancel
  it early.
- **Foreign loop (the view's future belongs to a closed loop A, armed on loop B):** the tap
  dispatches (1 task). The arming error is consumed and logged at debug.
- **View stopped later:** `stop()` resolves the future, `wait()` returns normally, and
  `_consume` logs nothing. Later taps are dropped, which is the intended `stop()` behaviour.
- **`setup_hook` called twice on one client or loop:** this creates two arming tasks that both
  wait on the same future. `add_view` re-registers idempotently. Harmless.
- **A view reused across two loops (a host that respawns BotThread with the same view object):**
  see advisory A1. The second `setup_hook` raises `ValueError` loudly. It does not drop taps
  silently.
- **Ungated view reaching the message:** no path inside the hub. The remaining paths are on the
  consumer side; see advisories A2 and A3.

## Advisories (non-blocking; for the human or the next quick task)

- **A1. An off-loop view cannot be reused across event loops.** When `asyncio.run` tears down
  loop 1, it cancels the arming task. That also cancels the view's `__stopped` future, which
  discord.py created on loop 1 through `wait()`. The view then reports `is_finished()`. If a
  consumer's park loop respawns BotThread with the same PanelKit, `add_view` raises
  `ValueError` and BotThread dies with `death_reason() == "crashed"`. This is loud, so it meets
  the FR-070 "or fail loudly" clause, and it is better than the base (silently dead). It is
  still a footgun.
  *Fix:* add one line to the EXTENSION-GUIDE FR-070 paragraph and the `build_client` docstring:
  "build a fresh view per `build_client`/`BotThread`; a view cannot be reused across event
  loops." Alternatively, make the arming task shield the future so teardown cannot cancel it,
  for example `await asyncio.shield(...)` inside a wrapper coroutine.
- **A2. `PanelCloneView` has no public way to reach its owner.** After the first render, a
  contributor item's `self.view` is the clone. The clone has no `build_render_view`, and the
  owner is only available as the private `_owner`. A consumer that follows the new guide
  ("attach `build_render_view()`") must capture the PanelKit through a late-bound closure, or
  else reach for `_owner` or hand-build a View.
  *Fix:* add `PanelCloneView.build_render_view(self, *, disabled=False)` that delegates to the
  owner, or add a read-only `owner` property. Also add a test that a contributor callback on a
  clone can re-render through it.
- **A3. `summon_panel`'s `panel_factory` is enforced only by documentation.** `PanelFactory` is
  typed as `Callable[[], discord.ui.View]`, so a consumer that returns a plain View would bind an
  ungated view to the panel message.
  *Fix (optional):* narrow the alias to `Callable[[], PanelKit | PanelCloneView]`, or check the
  type and log CRITICAL when a factory returns a plain View. Both are hygiene-clean, since this
  is a same-package import.

## Human-gated follow-up (ECOSYSTEM.md section 3)

This change is not live in any consumer until someone cuts a tag (v0.3.2) and each consumer
repins (`[tool.uv.sources]` bump, `uv lock --upgrade`, `uv sync`, deploy). Consumers that
re-render the panel message themselves should switch to `build_render_view()`. Both steps need
human confirmation.
