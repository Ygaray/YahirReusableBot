---
phase: "quick-261202-8y5 HA-1 + HA-2 (code r1 fold, D-2883)"
verified: "2026-12-03T22:20:34Z"
status: passed
score: "9/9 must-haves verified"
covered_files: [".planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md", ".planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-SUMMARY.md", ".planning/quick/261202-8y5-ha1-tapcontext/FOLD-code-r1.md", "EXTENSION-GUIDE.md", "tests/test_registration_proof.py", "tests/test_tap_context.py", "yahir_reusable_bot/discord/registration.py", "yahir_reusable_bot/discord/slots.py"]
covered_digest: "v1:sha256:d842d43f7f5e86f08267296b492dc893e2961972aa40afa1588cf952a772aa2e"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: passed
  previous_score: "9/9"
  gaps_closed: []
  gaps_remaining: []
  regressions: []
advisory:
  - finding: "F2 wording: discord.py retries a connection reset only for errno 54/10054 (macOS / Windows ECONNRESET); on Linux ECONNRESET is 104, so a reset is not retried there"
    category: other
    reason: "Guide line 313-317 says the adapter retries 'a connection reset' without the platform condition; resolve by naming the errnos or 'on macOS/Windows'"
    evidence_status: "async_.py AsyncWebhookAdapter.request: `if attempt < 4 and e.errno in (54, 10054)`; python3 errno.ECONNRESET == 104 on this host"
---

# quick-261202-8y5: code r1 fold (D-2883) verification report

**Goal:** fold the claude lane's code r1 findings F1-F3 onto the HA-1 + HA-2 build (verified passed 9/9 at 64c48e69),
merge v2's fold head 5dbdc2e3, add the rows/MPs without editing the sealed plan.
**Verified at:** 237028c (fold head); HEAD moved during this pass to facd9cf, a docs-only commit adding HAF-Q1 to
QUESTIONS-build.md (no code, test or run file changed).
**Status:** passed
**Re-verification:** yes (previous: passed 9/9 at 64c48e69, no gaps)

## Observable truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | Merge b18bd4e brings v2's fold content in, and HA's 0.5.0 section and §6 subsections stay intact | ✓ VERIFIED | b18bd4e parents = 64c48e69, 5dbdc2e3. `git diff 5dbdc2e3 HEAD -- tests/test_panel_final_bind.py yahir_reusable_bot/discord/panelkit.py` is empty, so v2's files arrived byte for byte. Against v2, EXTENSION-GUIDE.md and CHANGELOG.md lose no line. Against 64c48e69, the guide loses only the four lines the fold rewrites, and CHANGELOG loses none. The v2 lines are present: EXTENSION-GUIDE.md:211 ("Items added to the panel itself are not bound ... new in 0.4.0") and CHANGELOG.md:69. `## 0.5.0` is at CHANGELOG.md:6. §6 `### Slot buttons and TapContext` is at :225 and `### Registration proof` at :430. |
| 2 | F1: a build outside the TapContext render is canonical: truth 1 ("every build that is not a TapContext clone") and the guide's "no other task ... ever sees a rendering mode" hold as written | ✓ VERIFIED | slots.py:69 `_TAP_RENDER: ContextVar[tuple[Task\|None,str]\|None]`, default None. slots.py:72-86 `_render_mode()`: None gives canonical, a RuntimeError (no loop) gives canonical, `task is None or current is not task` gives canonical, otherwise the mode. slots.py:330 `_render` sets `(asyncio.current_task(), mode)`, and its `finally` keeps `_TAP_RENDER.reset(token)` (:334). slots.py:505 `contribute` reads `_render_mode()`. Legitimate paths: `_render` is called only from `_op_ack` (:338) and `_op_finish` (:354). Both are coroutines awaited inside the tap's task, and `build_render_view` is synchronous, so every contributor of the render runs in the task that set the tuple and keeps its mode. The H7T `in-render-control` case proves this (the ack clone follows labels; finish(view=None) has no slot). `asyncio.to_thread` or a thread gets RuntimeError and so canonical. An eager task gets a new current_task and so canonical. Guide :260-264 states the task rule. |
| 3 | F1 red-first, and MP50 kills the task check | ✓ VERIFIED | I re-ran d414194 (the test commit, before the fix) in a worktree: 3 failed, 1 passed, each by `AssertionError: H7 (<case>): a build started during the tap render, run later, is not canonical` (test_tap_context.py:1372). This matches red-runs/H7T.txt. `d414194..c8c66b7` touches slots.py only. The suite at HEAD passes H7T-green (5 passed). I re-created MP50 with mp-edits.py and got the same 3 FAILED ids, matching red-runs/MP50.txt. |
| 4 | F2: the guide's "Calls and failures" matches the installed discord.py 2.7.1 | ✓ VERIFIED (INFO-1) | `.venv/.../discord/webhook/async_.py` AsyncWebhookAdapter.request: `for attempt in range(5)`. A 5xx does `sleep(1 + attempt*2)`, which is 1, 3, 5, 7, 9 = 25 s, then raises DiscordServerError. A 429 is retried after `retry_after` only when the `Via` header is present (the proxy); otherwise it raises. OSError is retried only when `errno in (54, 10054)`. Tap calls reach it through interactions.py `adapter.create_interaction_response` / `edit_original_interaction_response`, and `followup.send` goes through `execute_webhook`. The hub has no retry loop in slots.py. Guide :313-319. |
| 5 | F3: §6 item 7 says "items 1-9"; `_diff` interleaves in name order; `_views` sorts; the guide states the order; J14 red-first | ✓ VERIFIED | v2's Out of model list has exactly 9 items (guide :215-223), and item 7 at :421 says "items 1-9". registration.py:137 loops `for n in sorted(set(current) \| set(recorded))` with an extra/missing/changed branch, and registration.py:187 has `out.sort()` before the dynamic-items entry. Guide :438-442 states the kind order and the within-kind order (kind 4 covers extra_events, see :460). I re-ran J14 at ec24b33: it fails by `AssertionError: J14: the proof's entries are not sorted by name within each kind` (matches red-runs/J14.txt). `ec24b33..d4ee2e9` touches registration.py only. J14-green passes. |
| 6 | The sealed PLAN is not edited, and the new rows live in FOLD-code-r1.md | ✓ VERIFIED | `git diff 64c48e69 HEAD -- .../261202-8y5-PLAN.md` gives 0 lines. FOLD-code-r1.md holds H7T, MP50 and J14 plus the guards H7T-green and J14-green, in the plan's table format. |
| 7 | Rows and MPs: every MP is kept as an exact edit and reproducible; the saved runs check | ✓ VERIFIED | `mp-edits.py --list` gives 50 ids. All 50 apply cleanly to HEAD's slots/registration/gateway (0 failures, each old text found exactly once). I re-created MP50, MP25 and MP33 in detached worktrees, and each failing-test set and count equals the saved red-runs file. `redruns.sh check`: 154 red, 11 guard, 0 failing. With PLAN=FOLD: 3 red, 2 guard, 0 failing. `precheck-redruns.py check --build`: PLAN 154 rows / 0 failing, FOLD 3 rows / 0 failing. In the Task-1 red rows H1, J1 and R1, the module is missing (`ModuleNotFoundError: ...slots` / `...registration`), which is consistent with an unbuilt-tree re-save. |
| 8 | The suite and gates are not regressed | ✓ VERIFIED | `uv run --frozen pytest -q`: 1188 passed, 3 failed, and the 3 are the known test_doc_drift failures. The import-hygiene gate is in that run and passes. `ruff check`: 93 errors, the same count and the same files as at 64c48e69 (.planning probe/model files and tests/test_status.py), none in the hub or the fold's tests. The pyright baseline shows 1 new diagnostic in channels/reporting.py, identical at 64c48e69 (INFO-5). |
| 9 | The known deviations are acceptable | ✓ VERIFIED | `anchor-sweep.sh --build`: 143 rows, 3 failing. N-32 and N-33 fail because of no version bump (D-2875, as before). N-12 fails because the sealed plan's mandated `ContextVar[str]` line is necessarily replaced by the F1 fix that D-2883 requires, and H7T plus MP50 cover the new line. This is raised as HAF-Q1, proceeding unless Yahir says. `change-list.sh`: 1 omission (tests/test_panel_final_bind.py), the known HAB-Q2 v2 file. `selftest.sh`: exactly 4 WRONG, all unbuilt-head controls run on a built head (D-8). |

**Score:** 9/9 truths verified (0 present, behavior-unverified).

## Behavioral spot-checks

| Behavior | Command | Result | Status |
|---|---|---|---|
| H7T red before the fix | worktree at d414194: `pytest -k test_h7_a_build_outside...` | 3 failed / 1 passed, by assertion | ✓ |
| J14 red before the fix | worktree at ec24b33: `pytest -k test_j14` | 1 failed, by assertion | ✓ |
| MP50 / MP25 / MP33 | `mp-edits.py MPn <wt>` + the row's `-k` | 3 / 2 / 1 FAILED, ids match the saved runs | ✓ |
| Full suite | `uv run --frozen pytest -q` | 1188 passed, 3 known doc_drift | ✓ |

All temporary worktrees were removed (`git worktree list` shows only the main tree).

## INFO notes (non-blocking)

- INFO-1 (F2 wording): discord.py retries a connection reset only for errno 54/10054, the macOS and Windows ECONNRESET. Linux's ECONNRESET is 104, so on a Linux host a reset is not retried. The guide (:313-317) says "and a connection reset" without that condition. Suggested wording: "a connection reset reported as errno 54/10054 (macOS/Windows)".
- INFO-2 (F1): the ContextVar tuple holds a strong reference to the rendering task. A long-lived task or callback started during a render keeps that (finished) Task object reachable through its copied context until it ends. This is negligible. Also, a `_render` run outside any task would lose its mode, but no such path exists (only `_op_ack` and `_op_finish`, both coroutines).
- INFO-3 (F3): the fail-closed early return `view store: <field> unreadable` for several bad fields comes out in `_STORE_FIELDS` order, not text order (registration.py:33, :164). It is reachable only by patching ViewStore internals, which is Out of model 1.
- INFO-4: whole-repo `ruff check` shows 93 errors, all pre-existing and identical at 64c48e69.
- INFO-5: the pyright baseline gate reports 1 new diagnostic in yahir_reusable_bot/channels/reporting.py. It is pre-existing (same at 64c48e69) and not in the fold's files.
- INFO-6: HEAD moved from 237028c to facd9cf during verification. That commit is docs-only (QUESTIONS-build.md HAF-Q1), and all results apply to both.
- INFO-7: accepting N-12 as failing rests on HAF-Q1 (proceeding unless Yahir says). The tag, repin and deploy remain human-gated (ECOSYSTEM §3).

## Gaps summary

None. The merge is clean and complete. F1, F2 and F3 are implemented, F1 and F3 are red-first, and MP50 kills the F1
task check. The sealed plan is untouched, every MP is kept as an exact edit and re-creatable, and all saved-run checks
pass.

---

_Verified: 2026-12-03T22:20:34Z_
_Verifier: Claude (gsd-verifier)_
