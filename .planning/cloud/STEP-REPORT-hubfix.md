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

## Pre-check fold (r0)

Branch `cloud/hub-fix-fr069-070`, fast-forward from e55b35e. No tag, no version bump.

### Item 1 — AST row pinning the fail-closed claim
- **1ab9d3f** adds `tests/test_panel_view_sites.py`. It parses every `.py` under `yahir_reusable_bot/discord` with `ast` and asserts:
  - (a) every `view=` keyword is a call to `build_render_view(...)` (any receiver) or to `panel_factory()`;
  - (b) the only classes subclassing `View` / `ui.View` / `discord.ui.View` there are `{PanelKit, PanelCloneView}`.

  The lists come from the code (no line numbers). A non-vacuity row checks the scan sees `gateway.py` and `panelkit.py` and ≥2 `view=` sites. `tmp_path` rows prove each rule can go red.
- **e8e50c4** (with item 2) refines rule (a). A bare local `view=<name>` passes only when every binding of `<name>` in the enclosing function is a plain `name = <allowed call>(...)`. Parameters, loop/with/except targets, imports, walrus and any other reassignment fail it. This was needed because `summon_panel` now posts the checked `panel` (see Deviations).
- **Mutation proof** (throwaway worktree of HEAD, removed after; `git worktree list` showed only the main tree afterwards):
  - A: appended `await interaction.response.edit_message(view=discord.ui.View())` to `panelkit.py` → `test_every_view_kwarg_is_a_gated_constructor` FAILED: `Left contains one more item: 'panelkit.py:572: view=discord.ui.View()'` (1 failed, 9 passed).
  - B: in `gateway.py`, `panel = panel_factory()` → `panel = discord.ui.View()` → FAILED: `Left contains one more item: 'gateway.py:284: view=panel'`.
  - C: added `class _ScratchView(discord.ui.View)` to `selection.py` → `test_only_the_gated_view_classes_subclass_discord_view` FAILED: `assert {'PanelCloneV..._ScratchView'} == {'PanelCloneView', 'PanelKit'}`.
  - (Mutation A was also run against the 1ab9d3f version before the refinement, with the same red line.)

### Item 2 — `summon_panel` refuses a non-PanelKit `panel_factory()` result (v0.3.2)
- **4ac78be (red, tests only)** adds `tests/test_summon_panel_factory_type.py`. Rows: plain `discord.ui.View`, a `PanelCloneView` (`build_render_view()`) and `object()`. Each must raise `TypeError` matching `panel_factory must return a PanelKit`, with no send, no pin, no delete of the owned panel and no operator callback. A guard row checks that a PanelKit factory still sends that exact instance once with the idle embed, pins it, deletes the prior panel and calls `on_resummoned`. The existing `tests/test_gateway.py` summon rows passed `lambda: object()`; they now pass a synthetic PanelKit factory (`make_panel`).
- **Red on e55b35e** (worktree, tests from 4ac78be): 3 failed / 1 passed. Each failing row stopped at `with pytest.raises(TypeError, match=r"panel_factory must return a PanelKit"):` with `Failed: DID NOT RAISE TypeError` (`[plain-view]`, `[render-clone]`, `[not-a-view]`). So on e55b35e the ungated View was posted and pinned. The guard row passed.
- **e8e50c4 (fix):** `summon_panel` calls `panel_factory()` once, at the top. If the result is not a `PanelKit` it raises `TypeError("summon_panel: panel_factory must return a PanelKit (the operator-gated panel view); got <TypeName>. Nothing was posted.")`. This happens before the pin scan, so there is no Discord I/O at all. The message carries no ids or identities, only the class name. The checked `panel` is what gets sent. The `PanelFactory = Callable[[], discord.ui.View]` annotation is unchanged (narrowing is v0.4.0, HF-Q4). `gateway.py` now imports `PanelKit` from `panelkit` (one-way: `panelkit` does not import `gateway`, and the import-hygiene gate still passes 10/10).
- **Error surfacing: RAISE to the caller (not log-and-refuse).** `summon_panel`'s only exception envelope is `except discord.Forbidden` (the TOCTOU backstop), and the check sits before that `try`. So the `TypeError` cannot be swallowed into a silent no-op. A wrong factory is a composition-root programming error, the same class as discord.py's `add_view` `ValueError` that we already rely on, and every summon with it would fail the same way. Raising makes it loud at the first `!panel` and in tests, whereas an ERROR log plus a silent return would look like a summon that did nothing.
- **421c06f (docs):** EXTENSION-GUIDE §6 now says `panel_factory` must return the PanelKit itself. A PanelCloneView is refused too; the previous text allowed it. It also says the TypeError propagates and the annotation stays until v0.4.0. CHANGELOG "Unreleased (for v0.3.2)" › Security gets a new entry. The `gateway.py` module, `summon_panel` docstring and type-alias comment are updated in e8e50c4.

### Item 3 — RED-OUTPUT with reasons
- **1543a6d** rewrites `RED-OUTPUT.txt`. Each FAILED row now has `at:` (the failing source line) and `reason:` (the pytest E-lines; memory addresses stripped). It was regenerated from junitxml in throwaway worktrees:
  - On 781a1a6 (base code + tests from 962911e): the original 28 rows plus A2 gave 29 failed / 7 passed. The 7 green guards are listed as PASSED. The A2 row on base fails earlier, with `AttributeError: 'PanelKit' object has no attribute 'build_render_view'`.
  - A2 on its true red commit 962911e: `at: assert clone.owner is panel`, `AttributeError: 'PanelCloneView' object has no attribute 'owner'`.
  - The item-2 rows on e55b35e (3 failed, 1 guard passed).
  - A footer lists the green guards (including the item-2 PanelKit guard).

### Item 4 — PLAN Task 3 corrected
- **824b1d8:** the PLAN now states the stopped-view behaviour as the code has it. The threat-model line, the Task 1 stopped-view edge (now marked a green guard) and Task 3 all say that `_arm_view_on_running_loop` returns without arming when `view.is_finished()`, and discord.py's `Client.add_view` raises `ValueError('View is already finished.')` (`gateway.py` lines 201-202). That behaviour is pinned by `test_stopped_view_fails_loudly_at_setup_hook`. An "r0 correction" note records the change. The SUMMARY already said ValueError, so it needed no fix; it gained a "Pre-check fold (r0)" section and the new commits (report commit).

### Gates (before e55b35e → after)
| Gate | e55b35e | after |
|---|---|---|
| `uv run --frozen pytest -q` | 300 passed, 3 failed | 314 passed, 3 failed (+10 view-site rows, +4 item-2 rows) |
| `uv run ruff check` | 7 errors (E402, tests/test_status.py) | 7 (same) |
| import-hygiene | 10 passed | 10 passed |
| `scripts/pyright_baseline.py` | 1 NEW (channels/reporting.py) | 1 (same; none in touched files) |

The 3 failures are the same pre-existing mirror-only `tests/test_doc_drift.py` rows (HF-Q3, left as is).

### Deviations
1. **Item 1 rule (a) widened by one, conservatively.** Item 2 needs the factory result checked before posting it. Calling the factory again at the send site would build two views, and rebinding `panel_factory` to a lambda would hide the check. So the send site is now `view=panel`. The AST rule accepts a bare local only when every binding of it in the enclosing function is a plain assignment from an allowed call; anything else is red. Mutations A, B and C above prove it.
2. **PanelCloneView is refused by `summon_panel`.** The task says "not a PanelKit". The old EXTENSION-GUIDE sentence allowed "the PanelKit (or a build_render_view() result)", and it is now corrected. No hub code posted a clone through the factory.
3. **Factory call moved to the top of `summon_panel`, before the pin scan** (previously at send time). This gives no I/O at all on refusal. If `pins()` then raises `Forbidden`, a PanelKit has been built and discarded, which is harmless.
4. No verifier re-run (optional per the task); no subagents spawned. GSD agent types are not registered here.
5. gitleaks: 8.30.3 and 8.30.2 return 404 on the official release-download URLs (as in the previous step). Installed **v8.30.1** linux x64 from the official tarball, sha256 `OK` against `gitleaks_8.30.1_checksums.txt`.

### gitleaks
`gitleaks detect --source . --log-opts=e55b35ee65267631f9edac7e83d863043be04a49..HEAD`: 7 commits scanned (1ab9d3f..report commit), **no leaks found**; re-run after this line was added (8 commits), result below the push.
- Final pre-push run: 8 commits scanned, no leaks found.

### Wall time
Start 2026-12-01T21:51:45Z → report written 21:56Z; push right after (see the commit time of this report).

### Tokens visible
No subagents ran in this step. The orchestrator's own token count is not visible to it.

## Review r1 fold

Branch `cloud/hub-fix-fr069-070`, fast-forward from 4ac96c5. There is no tag and no version bump. Every behaviour change was red first: the test commit comes before its fix, and each red reason was captured on 4ac96c5 in a throwaway worktree (`RED-OUTPUT.txt` §4-6).

| Item | Commits | What changed | Red row(s) → red reason (on 4ac96c5) | Mutation proof |
|---|---|---|---|---|
| A1 | red fcb52dd → fix 3f8ace4, 39b169c (pyright typing) | `_refuse_dynamic_items` runs in `PanelKit._build_children`, so it covers construction and every clone render. It runs before `add_item` and raises `TypeError` for any `discord.ui.DynamicItem`, including one nested in a container. The message is identity-free. This also adds `_require_panelkit(view, door)`, the one door check, and `summon_panel` now calls it in place of its inline check. *(Corrected in the r2 fold: the text did change — r0 ended "Nothing was posted.", the helper ends "Nothing was registered or posted."; the prefix regex still matched, which hid it. Now pinned by equality in 0c41f0a.)* | `test_dynamic_item_contributor_is_refused_before_it_reaches_the_view_store` (a ViewStore probe: PanelKit with operator 111, tap by user 222 on a non-null message): `non-operator 222 reached the DynamicItem callback through ViewStore.schedule_dynamic_item_call (gate bypassed): hits=[222]`. `test_panelkit_construction_refuses_a_dynamic_item_child_identity_free` and `test_a_render_clone_refuses_a_dynamic_item_added_after_construction`: `DID NOT RAISE TypeError`. | AST rule 3: the `helper-isinstance-removed` mutant is red (`_require_panelkit has no if not isinstance(view, PanelKit): raise`). |
| A2 | red e14778e → fix 7266bc4 | `setup_hook` calls `_require_panelkit(view, "build_client: view must be")` before it arms the view or calls `add_view`. The `TypeError` propagates, the same way `summon_panel`'s does. The annotation is unchanged until v0.4.0. `test_offloop_plain_view_is_armed_too` is flipped into the refusal row. Two guards are kept: a PanelKit built off-loop and one built on-loop are both still armed and still dispatch. | `test_setup_hook_refuses_a_plain_view_before_add_view[off-loop]` and `[on-loop]`: `plain View was registered and dispatched: ('armed', 1)`. | In-place mutants `gateway-setup_hook-unchecked` and `gateway-summon-unchecked` are red under the new guard. |
| B | red ed8fd30 → fix 7c26566 (+ the 4a5bd50 lint fix in the C3 row) | The guard in `tests/test_panel_view_sites.py` now resolves names. Binding sites are every `view=` (also a `**{"view": …}` literal) and the first positional argument of `add_view` / `store_view`. A gated value is one of: a call to `panelkit._require_panelkit` resolved through imports (a same-named local does not count), `build_render_view` called on `self` inside `PanelKit` or on a PanelKit-annotated parameter or helper-bound local, or a local bound only to those. View classes are resolved through aliases and relative imports, with transitive subclassing, and must be exactly {PanelKit, PanelCloneView}, both directly on `discord.ui.View`. The helper must be the isinstance check, and both `summon_panel` and `setup_hook` must call it. The docstring states the enforced claim. | *(Counts corrected in the r2 fold: 12 rogue-file rows, of which 11 were blind and 1 — keyword-add_view-param — already green; plus 2 in-place rows blind on ed8fd30; 13 blind mutants in all.)* These pass the 4ac96c5 guard (`guard blind to mutant …`): local-build_render_view, local-panel_factory, untyped-receiver-build_render_view, self-in-a-non-panelkit-class, shadowed-helper, positional-add_view-View(), positional-add_view-param, aliased-View-base (`from discord.ui import View as V; class R(V)`), module-alias-View-base, subclass-of-PanelKit, relative-subclass-of-PanelCloneView, and on ed8fd30 gateway-setup_hook-unchecked and gateway-summon-unchecked. keyword-add_view-param was already caught by the old guard (green guard). | Under the new guard every mutant is red, each with its violation (`RED-OUTPUT.txt` §5b). For example, aliased-View-base gives `view subclass yahir_reusable_bot.discord.rogue.R` and positional-add_view-param gives `rogue.py:2: client.add_view(x)`. The scratch packages live under pytest `tmp_path`, and the one-off dump used `tempfile` dirs. Both are removed. |
| C1 | red 8189a3e → fix 7b07bbb | `build_render_view` (and therefore the `_build_clone_view` alias) calls `asyncio.get_running_loop()` first. Off-loop it raises `RuntimeError("PanelKit.build_render_view must be called on the bot's running event loop …")`. The docstring and the guide now say to call it on the bot loop. Two rows that called it off-loop were moved onto a loop, and a guard checks that the on-loop clone is dispatchable. | `test_build_render_view_off_loop_fails_loudly`: `DID NOT RAISE RuntimeError`. | — |
| C2 | red c442f58 → fix e55ffe3 | Decision: **refuse**. `PanelKit.stop()` records the stop, and `PanelKit.is_finished()` returns `stop-recorded or super().is_finished()`. A panel stopped off-loop is therefore finished: `setup_hook` skips arming, and discord.py's `add_view` raises `ValueError('View is already finished.')`. The wording is now "finished (`is_finished()`)" in the `gateway.py` docstring and comment, the CHANGELOG, EXTENSION-GUIDE §6 and the PLAN. | `test_view_stopped_off_loop_is_refused_at_setup_hook_not_revived`: `'armed (revived)' == 'refused: View is already finished.'`. | — |
| C3 | c51dcb4, 4a5bd50 (test only) | The foreign-loop row now rebinds `client`/`panel` to None (the panel's ViewStore cancel callback leads back to the client, which holds the arming task), deletes `_main`, and calls `gc.collect()` before its asserts. It also asserts the `view arming wait ended` debug event ("different loop"). | Green on 4ac96c5 by design, because `_consume` exists there. | In a throwaway worktree with `task.add_done_callback(_consume)` removed, the row is RED: `AssertionError: ['Task exception was never retrieved']`. With the line restored it is green again. The worktree was removed. |
| D | red e6686e8 → fix 0dd5418, dc93b0b (test import) | `PanelKit.owner` returns `self`. I picked this over delegating `build_render_view` on `PanelCloneView` because the already-documented recipe `self.view.owner.build_render_view()` stays one spelling on both view types, and no second public clone-building entry point appears for the AST guard to resolve. The guide text and the `PanelCloneView.owner` docstring are updated. | `test_documented_rerender_recipe_works_on_the_canonical_panel_and_a_clone[canonical]`: `the documented recipe raised on the canonical view: ['panel view on_error backstop']` (AttributeError routed to the backstop). The `[clone]` row is green on base. | — |
| E | d0d544a, 46ff6a0, STATE commit on top | The PLAN now cites `dispatch_view` as view.py:1054-1085, and its threat model states the enforced claim (including the DynamicItem route and the hub's reach). VERIFICATION line numbers are refreshed to 39b169c, with a note. The STATE.md row now points at 46ff6a0 (the report commit). The single commit on top changes only that STATE row and this report's gitleaks line. | — | — |

### Gates (before 4ac96c5 → after)
| Gate | 4ac96c5 | after (39b169c and later) |
|---|---|---|
| `uv run --frozen pytest -q` | 314 passed, 3 failed | 346 passed, 3 failed (same 3 mirror-only `test_doc_drift` rows) |
| `uv run ruff check` | 7 errors (E402, tests/test_status.py) | 7 (same) |
| import-hygiene | 10 passed | 10 passed |
| `scripts/pyright_baseline.py` | 13 diagnostics / 12 baseline, 1 NEW (channels/reporting.py) | same (13 / 12, the same 1 NEW) |

### Behaviour changes a consumer can see (pre-tag check of WeatherBot)
1. **`build_client(view=…)` with a non-`PanelKit` view** now raises `TypeError` in `setup_hook`, at client start. Under `BotThread` that kills the bot thread with `death_reason() == "crashed"` and a CRITICAL log. Calling `build_client` itself does not raise. Check that WeatherBot passes its `PanelKit`, not a wrapper or plain View.
2. **A contributor that returns a `discord.ui.DynamicItem`** (or a container holding one) now makes `PanelKit(...)` raise `TypeError`, and clone renders raise it too.
3. **`build_render_view()` / `_build_clone_view()` off the running loop** now raise `RuntimeError`. Calls inside callbacks, or inside `summon_panel`'s factory, are unaffected. Check for any sync or startup-time call in WeatherBot.
4. **`PanelKit.stop()` is final:** `is_finished()` returns True after it even when off-loop, and a stopped panel is refused at `setup_hook` (`ValueError`).
5. **New public attribute `PanelKit.owner`** (it returns the panel). This would clash with a consumer subclass attribute named `owner`.
6. `summon_panel`'s refusal text CHANGED *(corrected in the r2 fold; this line said "unchanged")*: r0's `… got <Type>. Nothing was posted.` is now `summon_panel: panel_factory must return a PanelKit (the operator-gated panel view); got <Type>. Nothing was registered or posted.` (pinned by equality since 0c41f0a). The other new texts are `build_client: view must be a PanelKit (the operator-gated panel view); got <Type>. Nothing was registered or posted.` and the DynamicItem message.

### Deviations
1. **Helper message shape.** `_require_panelkit(view, door)` builds `f"{door} a PanelKit …"`. The door strings carry the verb (`"summon_panel: panel_factory must return"` / `"build_client: view must be"`), which keeps `summon_panel`'s `TypeError` prefix and its pinned regex matching. *(Corrected in the r2 fold: the full text was NOT byte-identical — the ending changed from "Nothing was posted." to "Nothing was registered or posted.")*
2. **The refusal is in `setup_hook`, not in the `build_client()` call**, as the task specified. Existing rows that build a client with a plain View but never start it (`tests/test_gateway.py`, `tests/test_reporting_hooks.py`) are untouched.
3. **C3 is test-only and green on base by design.** It is proven by the `_consume`-removed mutation, not by a red commit.
4. **Two intermediate commits were not fully gate-clean.** 0dd5418 had the 2 new D rows failing in the full suite: the `sys.modules` purge in `tests/test_import_hygiene.py` (its `finally:` deletes the `yahir_reusable_bot` modules, so a later import builds a second `PanelCloneView` class) broke a function-local `isinstance` *(corrected in the r2 fold; this said `tests/test_reload.py`)*. dc93b0b fixes that. 3f8ace4..d0d544a carried one extra pyright diagnostic (the DynamicItem walk typing), which 39b169c fixes. History was not rewritten.
5. **Limits of the AST guard, stated rather than modelled:** dynamic class or view creation (`type(...)`, `setattr`, `exec`) and calls made by a consumer on its own client (`client.add_view`, `add_dynamic_items`) are out of its reach. `build_render_view` on a PanelKit-annotated parameter is accepted (per the task), and annotations are not enforced at runtime.
6. **Where the in-place mutants are red.** The two in-place B mutants edit the door-helper calls that only exist from 3f8ace4/7266bc4 onwards. On 4ac96c5 they fail with "anchor drifted", so their true red is recorded on ed8fd30 (the old guard over the post-A code).
7. **No verifier re-run and no subagents.** GSD agent types are not registered here.
8. **gitleaks 8.30.3 and 8.30.2 returned 404** on the official release URLs. I installed **v8.30.1** linux x64 from the official tarball, and its sha256 was `OK` against `gitleaks_8.30.1_checksums.txt`.

### gitleaks
`gitleaks detect --source . --log-opts=4ac96c5d5b123754466b1c8f7cf68e60a435f6ae..HEAD` before the report commit scanned 17 commits and found **no leaks**. The final pre-push run, which includes the report commit and the STATE commit, scanned 19 commits and found **no leaks**.

### Wall time
Start 2026-12-01T22:45:49Z. Report written 22:59Z. The push followed right after (see this commit's time).

### Tokens visible
No subagents ran in this step. The orchestrator's own token count is not visible to it.

## Review r2 fold

Branch `cloud/hub-fix-fr069-070`, fast-forward from 0bf856e. Owner ruling D-2788: narrow, one
more fold, then a final review round r3. Released as **0.4.0** (version bumped, **not tagged**).
The root cause is removed: r1 checked what gets BUILT (contributor output); r2 checks what gets
REGISTERED OR BOUND, at the doors and at discord.py's own registration point. Every behaviour
change was red first on 0bf856e (throwaway worktree, tests from 0c41f0a on the 0bf856e code:
23 failed / 42 passed; `RED-OUTPUT.txt` §7). Every fix layer was then removed one at a time in
throwaway worktrees of 35dbd3c, and each removal turned a row red (§8). The worktrees are gone;
`git worktree list` shows only the main tree.

| Item | Commit(s) | What changed | Red row(s) → red reason on 0bf856e | Mutation proof (35dbd3c, one layer removed) |
|---|---|---|---|---|
| 1a | red 82fa816 → fix 72e348c | `_require_panelkit(view, door)` validates the WHOLE view and raises an identity-free `TypeError`. It checks that the view is a `PanelKit`. It checks that no gate method is replaced; the gate methods are `_GATE_METHODS` = `interaction_check`, `on_error`, `_scheduled_task`, `_dispatch_item`, `_start_listening_from_store` and `add_item`. A replacement counts on the class, on a base mixed in ahead of PanelKit, when patched on after definition, or as an instance attribute. The check compares against the functions captured at import, so patching `PanelKit` itself is caught too. It checks that no item in `walk_children()` is a `DynamicItem`. `PanelKit.__init_subclass__` refuses overrides at class definition. A subclass that keeps the gate is still accepted. | (iii) `test_iii_build_client_refuses_…[class-override / patched-after-definition / instance-attribute]` gives `non-operator reached the probe through a replaced gate: [222]`. `test_iii_summon_panel_refuses_…[×3]` gives `non-operator reached the probe on the summoned panel: [222]`. `test_iii_every_gate_method_override_…[on_error/_scheduled_task/_dispatch_item]` and `test_iii_a_mixin_…` give `DID NOT RAISE TypeError`. `test_guard_the_door_refuses_a_dynamic_item_…` gives `DID NOT RAISE TypeError`. | `1a-door-gate-check-removed`: 4 red. The `_start_listening_from_store` layer still refused, but with the wrong text: `_Patched: the panel's operator gate is replaced (interaction_check). Nothing was registered.`, where the row expects the door text. `1a-door-dynamic-walk-removed`: the door row is red (`DID NOT RAISE`). `1a-init_subclass-check-removed`: 6 red (`'refused at setup_hook' == 'refused at class definition'` and `DID NOT RAISE` ×4). |
| 1b | red 82fa816 → fix 72e348c | `PanelKit.add_item` and `PanelCloneView.add_item` call `_refuse_dynamic_items([item])` before `super()`. This covers `clone.add_item(…)` / `self.view.add_item(…)` inside a callback, which no door sees. `PanelCloneView.__init_subclass__` refuses gate overrides. Both classes override `_start_listening_from_store`, which discord.py 2.7.1 `ViewStore.add_view` calls FIRST. That override re-checks the gate (for a clone, also the owner's gate) and the whole `walk_children()` before anything is filed. `_refuse_dynamic_items` remains the one predicate. Its text no longer says "a contributor returned". | (i) `test_i_panel_add_item_dynamic_then_setup_hook_…` gives `non-operator 222 reached a DynamicItem added with panel.add_item (gate bypassed via schedule_dynamic_item_call): hits=[222]`. (ii) `test_ii_clone_add_item_dynamic_then_bound_…` gives `non-operator 222 reached a DynamicItem added to a render clone (bound with ViewStore.add_view, no door): hits=[222]`. (ii') `test_ii_registration_point_refuses_…[clone]/[panel]` gives `non-operator reached the slipped DynamicItem: hits=[222]`. | `1b-panelkit-add_item-refusal-removed`: red (`'added; refused at setup_hook' == 'refused at add_item'`, so the door still held). `1b-clone-add_item-refusal-removed`: red. The registration point raised `TypeError: PanelKit: a discord.ui.DynamicItem (_Dyn) cannot be part of the panel…` out of `store.add_view`, so there was still no hit. `1b-registration-point-check-removed`: both (ii') rows red with `hits=[222]`. |
| 1c | 82fa816 (tests) | The red rows above are `ViewStore` rows on discord.py 2.7.1: operator 111, a tap by user 222, a non-null message (id 999). Two guards were green on base: `test_guard_a_subclass_that_keeps_the_gate_is_accepted_and_still_gated[build_client/summon_panel]` (the operator dispatches, 222 gets the ephemeral) and `test_guard_a_container_holding_a_dynamic_item_is_refused` (claude F3: `ActionRow(_Dyn())` from a contributor raises `TypeError` matching "DynamicItem"; r1's contributor walk already did this). | see 1a/1b | see 1a/1b |
| 2 | red 87a3538 → fix 2c2f1a8 | An unresolved class base is now a VIOLATION, not skipped. `Subscript.value` resolves, so `Generic[I]` stays clean, and builtins resolve. Any `**` in a call that is not a dict literal with string-constant keys is a violation. The module docstring gains rule 4 and the stated limit list. Clean rows: `Generic[I]`, `Exception`/`object`, and a literal `**{'a': 1}`. | `test_a_rogue_file_makes_the_guard_red[assignment-alias-PanelKit-base / assignment-alias-View-base / double-star-name / double-star-computed-key / double-star-pairs-call]` gives `guard blind to mutant '…'` (5 rows). | The mutants are the rogue rows: blind on 0bf856e and red under 2c2f1a8 (§8b). Examples: `rogue.py:5: unresolved base PK of class S`, `non-literal ** kw`, `non-literal ** dict([('view', discord.ui.View())])`. |
| 3 | red 82fa816 → fix 87fb817 | `summon_panel` calls `_arm_view_on_running_loop(panel, _SUMMON_ARMERS)` after the door and before the pin scan and the post. This is the same helper `setup_hook` uses. Strong references live in a module-level set, and each task leaves the set when it ends (`keep` is now a set with `discard` as the done-callback, and `build_client` uses the same). | `test_summon_arms_an_offloop_factory_panel_before_posting_it` gives `ViewStore dropped the tap: the summoned off-loop panel was never armed \| assert 0 == 1` (0 tasks scheduled under the new message id). | `3-summon-arming-removed`: red (`assert 0 == 1`). |
| 4 | red 82fa816 → fix a55d177 | `setup_hook` wraps door → arm → `add_view` in `except (TypeError, ValueError)`. It logs CRITICAL `persistent view refused at setup_hook` with `error=str(exc)` (identity-free) and `error_type`, then re-raises. | `test_setup_hook_logs_the_refusal_at_critical_then_reraises[plain-view]/[stopped-panel]` gives `no CRITICAL refusal log at setup_hook: [] \| assert 0 == 1`. | `4-critical-log-removed`: both rows red. |
| 5 | 0c41f0a (pin), 008b77f (docs) | The summon refusal text DID change in r1. It is now pinned by equality: `summon_panel: panel_factory must return a PanelKit (the operator-gated panel view); got <Type>. Nothing was registered or posted.` (r0 ended "Nothing was posted."). The r1 report (A1 row, change 6, deviation 1) and the SUMMARY are corrected in place and marked. The red counts are fixed: 12 rogue rows (11 blind + 1 already green) plus 2 in-place, in the r1 B row and in RED-OUTPUT §5. The D-row break was the `sys.modules` purge in `tests/test_import_hygiene.py`, not `test_reload` (deviation 4). VERIFICATION truth 1 now lists the A2 door `client.add_view(panel)`. The `_require_panelkit` docstring says "before arming, `add_view` and the gateway connect (the login HTTP call has already run there)" (72e348c). | pin row: green on 0bf856e (the text was already the r1 text; this is a pin, not a behaviour change) | — |
| version | 35dbd3c | `pyproject.toml` and the `uv.lock` project entry are at 0.4.0 (`uv lock --check --offline` is clean). There is NO tag. HF-Q4 is folded: `build_client(view: PanelKit)` and `PanelFactory = Callable[[], PanelKit]`. The runtime door checks stay, since annotations are not enforced. CHANGELOG `## 0.4.0 — unreleased (version bumped, not tagged)` gains a **Breaking (security)** block. EXTENSION-GUIDE §6 and the gateway docstrings are updated. `_build_clone_view` stays as a deprecated, gated alias (docstring and CHANGELOG). | — (typing/docs) | pyright: the narrowing removed no diagnostics (13/12 before and after). |

### Gates (before 0bf856e → after, HEAD = the report commit)
| Gate | 0bf856e | after |
|---|---|---|
| `uv run --frozen pytest -q` | 346 passed, 3 failed | 376 passed, 3 failed (the same 3 mirror-only `test_doc_drift` rows). The +30 are 21 one-door rows, 5 rogue AST rows, 3 clean AST rows and 1 package AST row. |
| `uv run ruff check` | 7 errors (E402, tests/test_status.py) | 7 (the same; every touched file is clean) |
| import-hygiene | 10 passed | 10 passed |
| `scripts/pyright_baseline.py` | 13 diagnostics / 12 baseline, 1 NEW (`channels/reporting.py`) | the same 13 / 12 and the same 1 NEW (the narrowing removed none) |

### Consumer-visible changes, v0.3.1 → 0.4.0 (complete; input to the owner's pre-tag WeatherBot check)
1. **FR-069: non-operators are rejected on re-rendered panels.** After the first render, the panel message carries a `PanelCloneView` whose gate and backstop delegate to the `PanelKit`. A non-operator tap gets the ephemeral "This panel is in use by someone else." plus the reject log; a bot or user-less tap is rejected silently with a log. A raising callback now reaches `PanelKit.on_error` instead of discord.py's default.
2. **New public API:** `PanelKit.build_render_view(disabled=False) -> PanelCloneView`, `PanelCloneView` (with `.owner`), and `PanelKit.owner` (the panel itself), all exported from `yahir_reusable_bot.discord`. A consumer subclass attribute named `owner` would now clash.
3. **`_build_clone_view`** now returns a gated `PanelCloneView` (it returned a plain View) and is deprecated (docs only; it emits no runtime warning).
4. **`build_render_view()` / `_build_clone_view()` off the running loop** raise `RuntimeError`.
5. **`summon_panel` refusal (r0):** a `panel_factory()` result that is not a `PanelKit` is refused with `TypeError` before any Discord I/O, and the error propagates. This covers a plain View, a `PanelCloneView` and a non-view. Exact text: `summon_panel: panel_factory must return a PanelKit (the operator-gated panel view); got <Type>. Nothing was registered or posted.`
6. **`summon_panel` calls the factory first, before the pin scan** (it used to be called at send time). The factory's side effects therefore happen even when the pin scan then raises `Forbidden`, which is swallowed as before.
7. **`summon_panel` arms the factory's panel on the loop before posting** (r2 item 3). A panel built off-loop now dispatches. Each summoned panel has a background `View.wait()` task until it stops.
8. **`build_client(view=…)` refuses a non-`PanelKit`** in `setup_hook` with `TypeError`. Calling `build_client` itself does not raise. The refusal is logged at CRITICAL (`persistent view refused at setup_hook`, r2 item 4) and re-raised. Under `BotThread` the thread dies with `death_reason() == "crashed"`.
9. **`setup_hook` arms the view (FR-070).** A `PanelKit` built in a sync composition root now dispatches. Build one view per client run, because reusing it after its loop ended fails loudly.
10. **`PanelKit.stop()` is final.** `is_finished()` is True after it, even off-loop. A stopped panel is refused at `setup_hook` with `ValueError('View is already finished.')`, now also logged at CRITICAL.
11. **No `DynamicItem` anywhere in the panel.** `TypeError` is raised from contributors (including one nested in a container), `PanelKit.add_item`, `PanelCloneView.add_item` (e.g. `self.view.add_item(…)` in a callback), both doors, and the registration point. New text: `PanelKit: a discord.ui.DynamicItem (<Type>) cannot be part of the panel. …` (r1 said "a contributor returned …"). A refusal at the registration point of an `edit_message(view=…)` bind happens AFTER discord.py's HTTP edit, because discord.py stores the view after the request. The message is then edited but has no registered view: taps fail closed, and the error reaches the callback's `on_error` backstop. The `add_item` refusal is the one that fires before the post.
12. **The gate is fixed.** A `PanelKit` or `PanelCloneView` subclass that overrides `interaction_check`, `on_error`, `_scheduled_task`, `_dispatch_item`, `_start_listening_from_store` or `add_item` (also through a mixin) raises `TypeError` **at class definition**, which means at the import of the consumer module. A gate patched on after definition or set on the instance is refused at both doors and at the registration point. A subclass that keeps these methods is unaffected.
13. **Annotations narrowed:** `build_client(view: PanelKit)` and `PanelFactory = Callable[[], PanelKit]`. A consumer's pyright gate flags a wrong view.
14. **Version 0.4.0** (minor): the consumer's repin goes to the v0.4.0 tag once it is cut. The tag is human-gated and not done here.

### Why no route into the panel skips the gate now
A tap runs a panel callback only through discord.py 2.7.1's `ViewStore`. Either a `(message_id | None, custom_id)` entry is filed by `ViewStore.add_view` and dispatched via `view._dispatch_item` → `_scheduled_task` → `interaction_check`, or a DynamicItem template is filed by `add_view` in the global pattern map. Every hub view therefore reaches Discord only through `ViewStore.add_view`, whose first call is the view's `_start_listening_from_store`. For both hub view classes that call is now a check that cannot be overridden. These are the routes I checked:
1. **`build_client(view)` → `setup_hook` → `client.add_view`**: the door (type, gate, whole-tree DynamicItem walk), then the registration point. Rows (i), (iii)×3, item 4, and the r1 A2 rows.
2. **`summon_panel` factory → `channel.send(view=panel)` → `store_view`**: the door before any I/O, then the registration point. Rows (iii)×3, item 3, and the r0 rows.
3. **The hub's own re-renders** (cue ack, error_message, success, `_safe_error_edit`) → `build_render_view()` → `PanelCloneView`. Its gate delegates to the owner, its children pass `_build_children` (contributor walk) and `add_item`, and its bind (`edit_message` / `edit_original_response` → `store_view`) passes the registration point, which checks the clone's gate, the owner's gate and the tree. The r1 clone-gate rows, (ii) and (ii').
4. **A consumer callback re-rendering via `self.view.owner.build_render_view()`**: the same as 3 (r1 D rows).
5. **Adding children after construction:** `panel.add_item` / `clone.add_item` are refused (rows i, ii). A DynamicItem that skips `add_item` (`discord.ui.View.add_item` called directly) is refused at the registration point (row ii'). Containers (`ActionRow`, `Container`) cannot enter a non-layout View in 2.7.1 (`ValueError: v2 items cannot be added to this view`), so a container mutated after insertion is not a route; a contributor's container is walked anyway (guard row). An item slipped into an ALREADY-registered panel is not filed in the store, so it cannot be tapped.
6. **Gate replacement:** in the class body or a mixin → `__init_subclass__`; patched on after definition or on the instance → both doors and the registration point; patching `PanelKit` / `PanelCloneView` themselves → compared against the import-time originals. The private dispatch path (`_dispatch_item`, `_scheduled_task`) and the checks themselves (`_start_listening_from_store`, `add_item`) are in the forbidden set too.
7. **The DynamicItem global pattern map** is filed only by `ViewStore.add_view` of a view holding one, which the registration point refuses for hub views (rows i, ii, ii').
8. **The persistent fallback map (message_id None)** is filed only by `setup_hook`'s `add_view` (route 1).
9. **New bind sites or view classes inside the hub** are caught by the static AST guard. It sees bind keywords, positional `add_view` / `store_view`, `**` (now refused unless it is a literal), view subclasses through aliases (an unresolved base is now refused), and the helper's shape.
10. **A `PanelCloneView` hand-built by a consumer** is still gated by its owner, and the registration point checks the owner's type and gate.

Stated limits (outside the hub's reach, documented in EXTENSION-GUIDE §6 and the AST guard docstring):
- A plain `discord.ui.View` that a consumer builds and binds itself, in its own callback or with its own `client.add_view`.
- `DynamicItem`s a consumer registers on its client (`add_dynamic_items`) whose template matches the panel ids.
- Deliberately hostile item code. For example, an item subclass overriding `_refresh_state`, which discord.py runs before the gate, or a direct mutation of private discord.py state (`view._children`, `store._views`).
- Dynamic code generation (`type()`, `setattr`, `exec`) is outside the static guard. The runtime checks cover it for the hub's classes, since `type("S", (PanelKit,), {...})` still runs `__init_subclass__` (row `test_iii_every_gate_method_override_…`).

### Deviations
1. **The forbidden set is wider than the spec's two methods.** It also covers `_scheduled_task`, `_dispatch_item`, `_start_listening_from_store` and `add_item`, because replacing any of them can skip the gate or the checks. A subclass that keeps all six is still allowed, as specified.
2. **A registration-point check was added beyond the doors.** It overrides discord.py's private `_start_listening_from_store`, which `ViewStore.add_view` calls first. This is safe only because the hub pins `discord.py==2.7.1` exactly. Rows (ii')[clone/panel] pin that discord.py's call order still holds: if the hook stopped being called, the DynamicItem would be filed and the row would show `hits=[222]`. It is the one point every bind converges on, so it covers binds no door sees.
3. **Stricter gate comparison than "`type(view).interaction_check is PanelKit.interaction_check`".** The check also catches instance attributes and compares against originals captured at import, so patching PanelKit itself counts.
4. **Two refusal texts changed:** the DynamicItem message, and the new gate-replaced messages. All are identity-free and listed in the change list.
5. **Item 2 mutants:** the first "dict-call" mutant (`**dict(view=…)`) was already caught on 0bf856e, because its inner `view=` keyword is a bind site. It was replaced by `double-star-computed-key` and `double-star-pairs-call`, which are blind on base, so there are 3 `**` rows (the spec asked for 2).
6. **1a and 1b share one commit (72e348c)**, since they are one edit to `panelkit.py`. 1c is the shared red commit 82fa816.
7. **`_build_clone_view` is deprecated in docs only.** The suite runs with `filterwarnings = error`, and a runtime `DeprecationWarning` would also fail any consumer suite with the same posture.
8. **Residual, not changed:** a STOPPED `PanelKit` returned by `summon_panel`'s factory is posted, but discord.py does not store a finished view, so the panel is dead. This fails closed (no bypass) but is not loud. It is left for r3/owner: refuse a finished factory panel in `summon_panel`, or leave it as is.
9. **No verifier re-run and no subagents.** GSD agent types are not registered here.
10. **gitleaks:** 8.30.3 and 8.30.2 return 404 on the official release URLs. I installed **v8.30.1** linux x64 from the official tarball, and its sha256 was `OK` against `gitleaks_8.30.1_checksums.txt`.

### gitleaks
`gitleaks detect --source . --log-opts=0bf856ef021e8dd9bc66a11ce0393b4b77de49f7..HEAD` before the report commit scanned 9 commits and found **no leaks**. With the report commit: 10 commits, **no leaks**. The final pre-push run (11 commits, including this line's commit) was re-run before the push; any finding would have stopped it.

### Wall time
Start 2026-12-02T00:08:24Z. Report written 00:20Z (about 12 minutes). The push followed right after (see this commit's time).

### Tokens visible
No subagents ran in this step. The orchestrator's own token count is not visible to it.

## v2 (D-2794)

Quick 261202-1na: `PanelKit` and `PanelCloneView` final, one bind check at every hub bind, the doors bind a clone built
on the running loop (FR-070 with no arming). Base e1513f5; plan sealed at 554305f; branch
`cloud/hub-fix-fr069-070-v2-build`. Summary: `.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-SUMMARY.md`.

### Commits
- 0d0bbc5 test: v2 red rows (finality, one bind check, shadow, F3, stop gate, AST pin)
- 6b2a811 test: R51 red run retrieves the dispatched tap task (deviation 1)
- b67d3b3 test: saved red and guard runs on e1513f5 (`red-runs/R*.txt`, 54 files)
- 0583213 fix: final PanelKit/PanelCloneView, one bind check at all six sites, clone everywhere
- 711f37e test: saved mutation-proof runs (`red-runs/MP*.txt`, 26 files)
- this commit, docs: CHANGELOG 0.4.0, EXTENSION-GUIDE §6, ECOSYSTEM §7 0.x rule, RED-OUTPUT.txt, QUESTIONS.md,
  SUMMARY, this section, the STATE.md row

### Gates (before 554305f -> after, Task 3 head)
- Suite: 3 failed, 376 passed -> 999 passed, 3 deselected (the 3 pre-existing `test_doc_drift` ids, deselected by id;
  run alone they still fail, the same 3).
- ruff: 24 errors -> 24 errors (no Python touched in Task 3).
- Import hygiene: 10 passed -> 10 passed.
- pyright baseline: 13 vs 12 (1 known NEW, `channels/reporting.py`) -> 13 vs 12, the same 1 known NEW.
- `anchor-sweep.sh --build`: 153 rows, 0 failing. `redruns.sh check`: 60 red rows, 21 guard rows, 0 failing.
  `change-list.sh`: 18 files, 0 omissions. `grep -c "is final" CHANGELOG.md`: 1.

### Consumer-visible changes, v0.3.1 -> 0.4.0 (v2; verbatim from the plan)
1. **FR-069:** non-operators are rejected on every panel message the hub binds; a non-operator tap gets the identity-free ephemeral "This panel is in use by someone else." plus the reject log; bot / user-less taps are rejected silently with a log; a raising callback reaches `PanelKit.on_error`.
2. **New public API:** `PanelKit.build_render_view(disabled=False) -> PanelCloneView`, `PanelCloneView` (with `.owner`), `PanelKit.owner`, exported from `yahir_reusable_bot.discord`.
3. **`_build_clone_view`** returns a gated `PanelCloneView` and is deprecated (docs only).
4. **`build_render_view()` off the running loop** raises `RuntimeError`.
5. **`summon_panel` refuses a non-`PanelKit` `panel_factory()` result** with `TypeError` before any Discord I/O (text unchanged and pinned).
6. **`summon_panel` calls the factory, the door check and the bind check first**, before the pin scan.
7. **`summon_panel` posts a fresh `PanelCloneView` built on the bot loop, never the factory's `PanelKit`.** An off-loop-built panel dispatches; no background task is created per summon (r2 kept one `View.wait()` task per summon for the process life; v2 removes it).
8. **`build_client(view=...)` refuses a non-`PanelKit`** in `setup_hook` (`TypeError`); `build_client` itself does not raise; refusals are logged at CRITICAL (`persistent view refused at setup_hook`) and re-raised (`death_reason() == "crashed"` under `BotThread`).
9. **`setup_hook` registers a `PanelCloneView` built on the running loop** (FR-070), not the `PanelKit`; no arming task.
10. **`PanelKit.stop()` ends the panel:** every bound clone rejects every tap (log `panel reject (stopped)`, no ephemeral), and a stopped panel is refused at `setup_hook` AND at `summon_panel` with `ValueError` "<door> a PanelKit that is not finished (stop() ran); got a finished PanelKit. Nothing was registered or posted." (the `setup_hook` text was discord.py's `View is already finished.`).
11. **No `DynamicItem` anywhere in the panel** (contributors incl. containers, `add_item` on the panel and on a clone, every hub bind, the registration point). Corrected wording: the hub's own binds refuse BEFORE any HTTP call. A consumer's own `edit_message(view=...)` refused at the registration point is refused AFTER discord.py's HTTP edit (discord.py stores after the request): the message shows the new components, the refused view is not filed, and the PREVIOUS bind for that message stays registered in the `ViewStore`, so taps go to the previous, still-gated view (fails closed).
12. **`PanelKit` and `PanelCloneView` are final** (replaces "the gate is fixed"): defining a subclass raises `TypeError` at class definition, i.e. at import of the consumer module (class statement, `type()` or a cooperative mixin), and every hub check requires the EXACT class (`type(x) is PanelKit` / `type(view) is PanelCloneView`), so an object whose class skipped that hook (a base whose `__init_subclass__` does not chain, a `__bases__` reassignment, a `__class__` property) is refused at both doors and at every hub bind (R54), and at the registration point when its class keeps the hub's hook (a `__bases__`-rebased or non-chaining-mixin subclass inherits it); a `__class__`-property object (a plain View) or a class whose body replaces the hook runs View's own hook and is the consumer's own view (Out of model 3). A test double of either class (`MagicMock(spec=PanelKit)`, `MagicMock(spec_set=PanelKit)`, `create_autospec(PanelKit, instance=True)`, the same for `PanelCloneView`) is not the exact class either, so `setup_hook`, `summon_panel`, `PanelCloneView(owner)` and every hub bind refuse it (`TypeError`; e1513f5's `isinstance` accepted it; review r1 fold b, R7-05); an instance attribute that replaces a class method is refused at assignment and at every bind, and the registration hook cannot be replaced on the instance (R56). Migration: move subclass behaviour into contributors (`ItemContributor`), the injected `dispatch` / `render`, or a wrapper object that holds the `PanelKit`. Not claimed: class patching; a shadow written after the last bind (it stays live on the clones already filed, since a refused bind never unfiles them); an item object shared with another view, and writes to the hub-private fields (Out of model 7, 8); and the rest of the Out of model list.
13. **Every hub bind passes a `PanelCloneView`, so on every message the hub binds `self.view` in a panel callback is a `PanelCloneView`** (also after a restart or a summon; R7, R15, R16, R33). Exception, named: a consumer that binds the `PanelKit` itself (`client.add_view(panel)`, `edit_message(view=panel)`) gets the `PanelKit` as `self.view` on that message, still gated by the panel's own `interaction_check` (R23 [panel]). Reach the panel with `self.view.owner`, which works on both (`PanelKit.owner` is the panel). **New (D-2827):** such a self-bind of a `PanelKit` built OFF the event loop (no stop future now that the arming is gone; discord.py would drop every tap on it silently), or of a `PanelCloneView` the consumer constructed off the loop (`client.add_view(clone)`; review r3 seal pass, RV-003436 F1, R59[clone]), is refused at the registration point with an identity-free `ValueError` that names the fix (re-render with `self.view.owner.build_render_view()`, or build the panel on the running loop); nothing is filed (R59, MP22). On `edit_message` or `send` that point comes after discord.py's HTTP edit, as in change 11: the message already shows the view's components and the previous bind for it stays filed (review r3 seal pass, RV-003438 F1). **Contributors run again at each door** (review r2 fold, RV-003423 F3b): `setup_hook` and `summon_panel` call `build_render_view()`, so every contributor runs once per door call as well as on every re-render, not only at construction (R7); return fresh items each time (Out of model 7).
14. **`PanelCloneView(owner)` refuses a non-`PanelKit` owner** at construction (`TypeError`), and its owner is fixed afterwards: `owner`/`_owner` is read-only; set, delete, `object.__setattr__`/`object.__delattr__` and a second `__init__` raise `TypeError`; a `vars()`/`__dict__` write changes nothing and is refused at the next bind (R50, R51). Not claimed: class patching and the hub's module-private state (Out of model 1), and `__class__` reassignment (Out of model 5).
15. **Annotations narrowed:** `build_client(view: PanelKit)`, `PanelFactory = Callable[[], PanelKit]`; both classes are `@typing.final`, so pyright flags a subclass.
16. **Version 0.4.0:** in 0.x a breaking change bumps the MINOR (ECOSYSTEM §7). Tag, WeatherBot repin and deploy are human-gated; not done here. Pre-tag consumer check (R7-05, R8-03): grep each consumer's tests for `spec=PanelKit`, `spec=PanelCloneView`, `spec_set=PanelKit`, `spec_set=PanelCloneView`, `create_autospec(PanelKit` and `create_autospec(PanelCloneView` (change 12's test doubles): `grep -rnE 'spec(_set)?=Panel(Kit|CloneView)|create_autospec\(Panel(Kit|CloneView)' tests/`. The grep is a convenience, not a complete list (D-2840): a consumer test double the grep misses fails LOUDLY with a `TypeError` where it is first checked, in the consumer's repin test run (ECOSYSTEM §6 step 4: after the tag, before the deploy; the fix is in the consumer's tests, so the tag stands): passed as the owner of `PanelCloneView(owner)` it fails at construction, before any door (change 12, X-14); any other missed double fails at a door (`setup_hook` or `summon_panel`) (seal pass, R11-03; selftest.sh part 5: qualified, spaced, positional and `patch.object` autospec spellings, each refused at both doors).

### Out of model
Stated verbatim (9 items) in EXTENSION-GUIDE.md §6 "Out of model (the hub does not claim these)" and pointed to from
the CHANGELOG: class or module-state patching (1); writes after the last bind (2); a consumer's own plain View, a
class past finality whose class replaces the hook, or its own `DynamicItem`s (3); item code (4); `__class__`
reassignment (5); dynamic code outside the static guard (6); an item object shared with another view (7); the
hub-private plain-data fields `_operator_id` / `_stop_requested` (8); an object of the exact class not built by its
`__init__` (9).

### Deviations
1. **Task 1 extra commit 6b2a811:** the R51 red run now retrieves the dispatched tap task's exception, so the
   failed-closed tap leaves no unretrieved-task ERROR log line. Test-only.
2. **Task 1 test mechanics:** `MonkeyPatch.context()` is the patching lever in R6, R54 and R22 (their signatures take
   no fixture); `PanelCloneView` is imported on a separate line in `tests/test_panel_gate_one_door.py`; R35's third
   snippet gains `import discord`; R44/R48 snippets carry their setup. No claim or red reason changed.
3. **Task 3 CHANGELOG placement:** the C-4 line ("Every hub bind passes a `PanelCloneView`") replaces "Gate overrides
   are forbidden" (under Security) and sits under "Breaking (security)" next to the finality item.
4. **Task 3 QUESTIONS.md:** a status line added to V2-Q1 (proceeding on (a); exact types; D-2827).
5. **Task 3 RED-OUTPUT §3** derived at the Task 3 head with the test module's own helpers, not from a saved run.

### Human-gated (ECOSYSTEM §3; not done)
Tag `v0.4.0` -> WeatherBot repin -> deploy. Pre-tag consumer check: in each consumer's tests (WeatherBot today) run
`grep -rnE 'spec(_set)?=Panel(Kit|CloneView)|create_autospec\(Panel(Kit|CloneView)' tests/` (`spec=` / `spec_set=` of
`PanelKit` or `PanelCloneView`, `create_autospec(PanelKit` / `create_autospec(PanelCloneView`). Each hit is a test
double the exact types now refuse; migrate it to a real `PanelKit` in that consumer's repin (ECOSYSTEM §6 step 4:
after the tag, before the deploy; the tag stands). The grep is a convenience, not a complete list (D-2840): a double
it misses (a qualified, spaced or positional spec, `patch.object(..., autospec=True)`) fails loudly with a
`TypeError` where it is first checked in the consumer's repin test run: as the owner of `PanelCloneView(owner)` at
construction, before any door; any other missed double at a door. Known limit (R11-05): a consumer's own self-bind
of a `PanelKit` built off the event loop, or of a `PanelCloneView` constructed off the loop (R59[clone]), is refused
at runtime (`ValueError`), not caught by this check.

### gitleaks
`gitleaks detect --source . --log-opts=e1513f5..HEAD` (8.30.1) before the Task 3 commit: 47 commits scanned, no
leaks. Re-run after the Task 3 commit: see the commit report.
