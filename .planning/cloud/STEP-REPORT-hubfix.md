RESULT: DONE

# Step report — hub fix FR-069 + FR-070 (quick 261201-u0l)

## HEADs
- YahirReusableBot-cloud base: `cloud/hub-base` = 781a1a6 (hub main, v0.3.1 + docs)
- Branch: `cloud/hub-fix-fr069-070` (pushed HEAD = the commit carrying this report; previous: 71c4eea)
- yahir-gsd: `origin/personal` = 53c2638326c3a2bdb50379b7d9667204054b9af5 (npm ci + build:lib, local only)

## Red commits
**2cb5e3a** (tests only): 28 failed / 7 green guards on 781a1a6. Full list: `.planning/quick/261201-u0l-*/RED-OUTPUT.txt`.
- `test_clone_rejects_non_operator_with_canonical_ephemeral_and_log` ×8 (probe + cmd button × cue/success/error_message/safe_error_edit): callback reached past the gate (`assert [1] == []`) / cue clone ran `on_command` (`edit_message` recorded).
- `test_clone_rejects_bot_user_silently_with_log` ×4: no "panel reject (bot)" log (`assert 0 == 1`), callback reached.
- `test_clone_rejects_missing_user_with_log` ×8 (None + MISSING-shaped): no "panel reject (no user)" log, callback reached.
- `test_clone_callback_failure_reaches_panelkit_on_error_backstop` ×4: no "panel view on_error backstop" log (default View.on_error ran).
- `test_clone_on_error_chain_never_reraises_when_the_error_edit_fails`: backstop not reached (`assert 0 == 1`).
- `test_public_render_view_helper_is_gated_persistent_and_canonical_order`: `AttributeError: 'PanelKit' object has no attribute 'build_render_view'`.
- `test_offloop_panelkit_tap_is_scheduled_and_reaches_callback`: `ViewStore dropped the tap: the off-loop view was never armed` (0 tasks).
- `test_offloop_plain_view_is_armed_too`: `assert 0 == 1` (0 tasks).
- Green guards: operator still passes ×4, stopped view raises ValueError at setup_hook, foreign-loop view dispatches without leaking, on-loop view dispatches.

**962911e** (edge from verifier advisory A2): `test_clone_exposes_its_owner_so_a_callback_can_re_render_gated` — `AttributeError: 'PanelCloneView' object has no attribute 'owner'`.

## Fix commits
- 1297064 — FR-069: `PanelKit.build_render_view()` → `PanelCloneView` (timeout=None) whose `interaction_check`/`on_error` delegate to the owning PanelKit (one gate, one backstop, no copied logic). All callers incl. `_safe_error_edit` use it; `_build_clone_view` kept as a private alias.
- bcb08b3 — FR-070: `build_client.setup_hook` arms the view before `add_view`.
- e95b0c1 — docs: EXTENSION-GUIDE §6, new CHANGELOG.md "Unreleased (for v0.3.2)".
- 71c4eea — `PanelCloneView.owner`; documents one view per client run (A1); HF-Q4 (A3).
- d647bc3 + report commit — planning artifacts (PLAN, SUMMARY, VERIFICATION, QUESTIONS, STATE.md row).

## FR-070 choice: ARM (not fail-loud)
discord.py 2.7.1 verified in the installed .venv: `View.__init__` view.py:243-248 (future only if a loop runs), `_dispatch_item` view.py:622-626 (returns None when the future is None/done), `View.wait()` view.py:700-703 (creates the future on the running loop). Arming uses only that public API: `asyncio.create_task(view.wait())`, strong ref held in the client closure, `await asyncio.sleep(0)` so the future exists before `add_view` (no tap can arrive in between: setup_hook runs pre-connect on the dispatching loop). It works for any injected View, so consumers need no change. Still loud where arming cannot help: a stopped view is not armed and discord.py's `add_view` raises `ValueError('View is already finished.')` (pinned by a green guard). A view owning a foreign-loop future is already dispatchable; its failed `wait()` is consumed at debug (pinned by a row asserting no loop exception-handler call).

## Public API change (additive) — consumers should use
- `PanelKit.build_render_view(disabled=False) -> PanelCloneView`, and `PanelCloneView` (exported from `yahir_reusable_bot.discord`, with `.owner`). Any consumer code that re-renders the panel message (e.g. a select callback) must attach `panel.build_render_view()` / `self.view.owner.build_render_view()`, never a hand-built `discord.ui.View`. Building the PanelKit before the loop runs is now supported; build one view per client run.
- Not live in any consumer until a tag (v0.3.2 suggested) + repin — human-gated, not done here.

## Gates (before → after)
| Gate | cloud/hub-base 781a1a6 | after |
|---|---|---|
| `uv run --frozen pytest -q` | 264 passed, 3 failed | 300 passed, 3 failed |
| `uv run ruff check` | 7 errors (E402, tests/test_status.py) | 7 (same, file untouched) |
| import-hygiene (`tests/test_import_hygiene.py`) | 10 passed | 10 passed |
| `scripts/pyright_baseline.py` | 1 NEW diagnostic (channels/reporting.py) | 1 (same; none in touched files) |

The 3 failures are pre-existing `tests/test_doc_drift.py` rows (`test_no_active_planning_artifact_names_the_stale_daemon_path`, `test_requirements_docs02_exemption_is_not_a_phantom`, `test_every_exempt_prefix_resolves_on_disk`) that reference `.planning` paths absent from this private mirror. Pre-existing failures were confirmed on base in a throwaway worktree (by me and by the verifier). Not fixed (out of scope; HF-Q3).

## Deviations
1. GSD agent types not registered: plan-checker and verifier ran as general-purpose agents told to read `agents/gsd-plan-checker.md` / `agents/gsd-verifier.md`. Planner and executor work was done inline by the orchestrator (context already held the verified discord.py facts); no gsd-planner/gsd-executor/gsd-phase-researcher/gsd-code-reviewer spawn.
2. Full mode's discussion step skipped (non-interactive; decisions locked by the task prompt). Research done inline (discord.py source read directly, cited above), no RESEARCH.md.
3. Plan-check iteration 1 found 1 blocker (the stopped-view row was a false red: discord.py already raises ValueError) + 4 warnings; the plan was revised before the red commit (recorded in the PLAN). No second checker iteration.
4. Worktree isolation not used (single sequential executor on the branch); `init.quick` produced `branch_name: null`, work stayed on the prescribed branch.
5. Gates were not all green at base: the 3 doc-drift failures, 7 ruff E402 and 1 pyright diagnostic pre-exist and are unchanged; recorded instead of fixed.
6. gitleaks: no 8.30.x release index reachable (api.github.com 403 via proxy); probed release download URLs, 8.30.3/8.30.2 not found, installed v8.30.1 linux x64 from the official release tarball, sha256 verified against the release checksums file.
7. No CHANGELOG existed; created `CHANGELOG.md` with "Unreleased (for v0.3.2)". No version bump, no tag.

## Questions
4 (HF-Q1..HF-Q4) in `.planning/quick/261201-u0l-*/QUESTIONS.md`, headed "Proceeding on the recommendations unless you say".

## Wall time
Start 2026-12-01T21:35:07Z → push: see the commit time of this report (written 21:44Z, pushed right after).

## Tokens visible
Subagents: plan-checker 45,899; verifier 86,388. The orchestrator's own token count is not visible to it.

## gitleaks
v8.30.1 `gitleaks detect --source . --log-opts=origin/cloud/hub-base..HEAD`: 8 commits scanned, no leaks found (re-run after this line was added, before push).
