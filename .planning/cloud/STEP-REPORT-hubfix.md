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
