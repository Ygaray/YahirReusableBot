RESULT: DONE (build: HA-1 + HA-2 built on v2 candidate ca753e87; verifier passed 9/9; 3 gate deviations: N-32/N-33 by the no-bump order, 1 change-list omission of a v2 file, selftest's unbuilt-head controls inverted by the build)

# Step report: execute the sealed hub HA-1 + HA-2 plan (quick 261202-8y5), cloud build

## HEADs
| repo | sha | note |
|---|---|---|
| YahirReusableBot-cloud `cloud/hub-ha1-tapcontext-build` | build head **the commit holding this report** (child of dec9d98) | pushed fast-forward to origin (private mirror) only |
| merge commit | 791d3eb | `git merge --no-ff 5223e454` onto ca753e87 ("merge sealed HA plan 5223e454 onto v2 code candidate ca753e87 (D-2874, teamlead T-6683 option 1)"); no conflict |
| sealed plan | 5223e45493064446ad2ed111c14622d978a929ac | seal holds: `sha256sum 261202-8y5-PLAN.md` = c69220c3fd37c3fd2e663e3a9606577e336138876d6b27637be246e631d8d0ea = `.gsd-stage-plan.done.json` plan digest |
| v2 code candidate | ca753e87497b25809d391ae9bdc73a40368d607d | base of the build branch |
| yahir-rig | e8ae22dfbc8c442c96f5e635dede02b69824bb4f (= origin/master) | read-only; `YAHIR_RIG=/home/user/yahir-rig` exported for every plan script |
| yahir-gsd | 53c2638326c3a2bdb50379b7d9667204054b9af5 (origin/personal) | `npm ci` + `npm run build:lib` local only (rc 0) |

**HA build CANDIDATE sha:** the head of `cloud/hub-ha1-tapcontext-build` that holds this report (the code under it is unchanged since 0db55ba; docs at 7aea8d3). It sits on top of v2 candidate ca753e87.

Commits (791d3eb..head):
| sha | what |
|---|---|
| 00cf427 | Task 1 RED: tests/test_tap_context.py, tests/test_registration_proof.py, tests/test_panel_view_sites.py (+3 pinned keys) |
| 3343aa2 | Task 1 saved red runs (43 files) |
| 0db55ba | Task 2 GREEN, the fix: slots.py, registration.py, gateway.py (HA-2 lines), `__init__.py`, plus the tests/test_import_hygiene.py isolation fix (deviation D-4) |
| d3736eb | Task 2: MP1-MP49 runs, re-saved guards V36/V41/G1/G2, and G3 |
| 7aea8d3 | Task 3: CHANGELOG 0.5.0 (unreleased, version not bumped), EXTENSION-GUIDE §6, SUMMARY |
| dec9d98 | QUESTIONS-build.md |
| (this) | the report + VERIFICATION.md |

## Step 0: tools
gitleaks 8.30.1, from the official release tarball `gitleaks_8.30.1_linux_x64.tar.gz`. Its sha256 `551f6fc8…f2470eb` matched `gitleaks_8.30.1_checksums.txt` (`sha256sum -c` OK). `gitleaks version` printed `8.30.1`. `gitleaks detect --source . --log-opts=ca753e87..HEAD` found no leaks before each push: after Task 1, after Task 2, after Task 3, after the questions file, and before the final push.

## Build gate (before any edit, at 791d3eb)
- `anchor-sweep.sh --build`: V-1..V-10 all `1 changed ok`. K-1..K-10 are also ok. `# 143 sed rows, 123 failing` (the HA `new` rows, expected before the build).
- `uv sync --frozen` ok. `uv run --frozen pytest -q`: `3 failed, 999 passed`. The 3 failures are v2's known mirror-only `test_doc_drift` ids (`test_no_active_planning_artifact_names_the_stale_daemon_path`, `test_requirements_docs02_exemption_is_not_a_phantom`, `test_every_exempt_prefix_resolves_on_disk`).
- Before counts:
  - ruff `Found 93 errors.` (24 in tests/test_status.py and v2 red-probes, 69 in the HA plan's review-ic-r10/model/model.py)
  - import hygiene `10 passed`
  - pyright `13 diagnostic(s) this run, 12 in the committed baseline`; the 1 NEW is the known channels/reporting.py reportArgumentType

## Task 1: RED (00cf427 tests, 3343aa2 runs)
Each saved row, its exit and its first `E` line:
- R1-R10, H1-H12, G4: exit 1, `E   Failed: ModuleNotFoundError: No module named 'yahir_reusable_bot.discord.slots'`
  - failed-test counts: R1 1, R2-R5 20 each, R6 1, R7 2, R8 1, R9 7, R10 10, H1 1, H2 2, H3 1, H4 20, H5 7, H6 1, H7 1, H8 3, H9 4, H10 9, H11 1, H12 3, G4 1
- J1-J13: exit 1, `E   Failed: ModuleNotFoundError: No module named 'yahir_reusable_bot.discord.registration'`
  - failed-test counts: J1 2, J2 2, J3 1, J4 2, J5 1, J6 1, J7 2, J8 1, J9 1, J10 1, J11 2, J12 6, J13 1
- S1: exit 1, `AssertionError: S1: yahir_reusable_bot.discord does not export ['TapContext', 'TapError', 'slot_contributor']`
- S2: exit 1, `AssertionError: S2: yahir_reusable_bot.discord does not export ['registration_proof']`
- V40: exit 1, `AssertionError: assert ['discord/gat...nal_response'] == [...]`, `Right contains 3 more items, first extra item: 'discord/slots.py:_op_ack:edit_message'`
- Guards G1, G2, V41: exit 0, 1 passed each. V36: exit 0, 2 passed. G3 not saved (post-GREEN).

Gates:
- `redruns.sh check '^(R|H|G[124]|S|V|J)'`: `# 39 red row(s), 4 guard row(s) selected, 0 failing`, exit 0.
- `precheck-redruns.py check … --build --root .`: `154 rows, 49 failing`. All 49 failures are MP1..MP49 `no saved file` (Task 2's). No Task 1 row was reported, and none as a crash.
- ruff on the 3 test files: clean.
- anchor-sweep `--build`: N-29..N-31, N-38..N-62, N-68, N-69, N-74 and N-102 ok.
- Wording grep: 0 hits.

## Task 2: GREEN (0db55ba fix, d3736eb runs)
- The 14 test_panel_view_sites tests that were red at Task 1 (D-3) are green.
- Guards re-saved at exit 0: V36 (2 passed), V41 (1 passed; it now derives S7-S9), G1, G2, and G3 (post-GREEN, new).
- The MP runs ran in a throwaway `git worktree` of 0db55ba with ONE edit each. Each worktree used its own offline `.venv`, checked first: `import yahir_reusable_bot` resolved under /tmp/ha1-MP1. All 49 exit 1, each red on its listed rows (first `E` line):
  - MP1 R1 `… through a return value: ['ack() -> InteractionCallbackResponse', …]`
  - MP2 R2 `['e.args[1] -> InteractionResponded']`
  - MP3 R3 `['e.__context__ -> InteractionResponded']`
  - MP4 R3/R4
  - MP5 R5 `['e.__traceback__[2:_surface].f_locals[state].clone -> PanelCloneView', …]`
  - MP6 R6 `['on_tap.args[0]._interaction -> FakeInteraction']`
  - MP7 R7 `['e.__traceback__[0:_scheduled_task].f_locals[interaction] …']`
  - MP8 R8 `['e.__traceback__[0:_attempt].f_locals[state].interaction …']`
  - MP9 V41 `discord/slots.py:320: …edit_message(…` (not `_bindable`)
  - MP10 H9 `still edited the message (case kept)`
  - MP11 H7 `setup_hook filed 0 slot buttons, not 9`
  - MP12 H8 `hits=[222]`
  - MP13 H2 `(after-ack …)`
  - MP14 R2/H4 `['e.interaction -> FakeInteraction']`
  - MP15 R9 `[('edit_message', 'AppStr', 'NoneType')]`
  - MP16 R9 `['e.__traceback__[0:_attempt]…']`
  - MP17 R9 `_describe ran an app exception's __str__ … calls=['__str__']`
  - MP18 H10 `accepted marker-empty` (9 failed)
  - MP19 H5 `wrong-length was not refused` (6 failed)
  - MP20 R10 `recorded[0].__traceback__.tb_frame.f_locals[state].interaction`
  - MP21 R10 `a finished hub frame above the app frame still holds … PanelKit`
  - MP22 H11 `edited @original (message 7001)`
  - MP23 H12 `sent no view … (first)`
  - MP24 H12 `bound slot buttons (first)`
  - MP25 J6/J8 `not reported: []`
  - MP26 J11 `on a thread other than the bot loop's`
  - MP27 J12 `(timeout): []`
  - MP28 J5
  - MP29 J2 `(other-kit-clone)`
  - MP30 R6 `__weakref__.__callback__…`
  - MP31 R6 `labels.args[0].kit -> PanelKit`
  - MP32 H9 `closing the tap ran a method of the value on_tap wrote to _token`
  - MP33 H9 `no _token raised ['AttributeError']`
  - MP34 R9/R10 `not exactly TapError: ['ValueError']`
  - MP35 J1 `a refused setup_hook kept a result`
  - MP36 H2 `(after-finish-none: it bound one with 0 item(s) …)`
  - MP37-MP40 H4 `the failing ack raised nothing (caught=0)` (disabled / embed key / embed value / embed depth)
  - MP41 H8 `(message-none)`
  - MP42 H8 `(user-none)`
  - MP43 R7 `the exception _run_tap's log raised`
  - MP44 R10 `recorded[0]…state.interaction`
  - MP45 R9 `ran a method of the app's class name: ['__format__', '__getitem__']`
  - MP46 R10 `f_locals[tb].tb_frame.f_locals[state]`
  - MP47 R10 `recorded[3].tb_frame.f_locals[state]`
  - MP48 J12 `(str-names)`
  - MP49 G4 `response calls per tap=(0, 1)`
- `git worktree list` afterwards shows the main tree only.

## Task 3: docs (7aea8d3)
- CHANGELOG `## 0.5.0 — unreleased (version not bumped, not tagged)` sits above 0.4.0. It holds "Minor, additive…" and `### Added` with the plan's 5 bullets, verbatim.
- EXTENSION-GUIDE §6 has the two subsections "Slot buttons and `TapContext` (HA-1, 0.5.0)" and "Registration proof (HA-2, 0.5.0)", with Out of model 1-14 verbatim and the pointers re-aimed. Its Plug-Point rows N-67 and N-119 follow `Status reporting`.
- SUMMARY written. pyproject untouched. `grep -c '^## 0.5.0' CHANGELOG.md` = 1. No tag.

## Final gates (at 7aea8d3; dec9d98 and the report commit add planning docs only)
| gate | output | before → after |
|---|---|---|
| `anchor-sweep.sh --build` (all rows) | exit 1: `N-32 pyproject.toml 0 changed ANCHOR (base line still present x1)`, `N-33 CHANGELOG.md 0 changed ANCHOR`, `# 143 sed rows, 2 failing` | 123 failing → 2 (both by the no-bump order, D-6) |
| `redruns.sh check` (all rows) | exit 0, `# 154 red row(s), 11 guard row(s) selected, 0 failing` | — |
| `precheck-redruns.py check <plan> --build --root .` | exit 0, `154 rows, 0 failing, 0 build` | — |
| `selftest.sh` | exit 1. All planted-failure cases in parts 2-4 are caught (52 ok lines). 4 WRONG lines: (1) and (2) are part 1's "`--build` at the unbuilt head (v2 rows / HA-1 rows)" controls, which now pass because the head is built; (3) is part 1's "change list" (D-7); (4) is part 1's "redruns check (every row), unbuilt": exit 0 because the files now exist | plan head: 0 (D-8) |
| `change-list.sh` | exit 1, `OMISSION tests/test_panel_final_bind.py … build_client[import,word], build_render_view[word], setup_hook[word]`, `# 18 files covered, 1 omission(s)` | plan head: 0 (D-7) |
| `uv run --frozen pytest -q` | `3 failed, 1183 passed` (the 3 known doc-drift ids) | 999 → 1183 passed (+184: 160 tap, 24 registration); same 3 failures |
| Task 2's deselect command | `1183 passed, 3 deselected`, exit 0 | — |
| `uv run ruff check` | `Found 93 errors.` (identical); the changed .py files: `All checks passed!` | 93 → 93 |
| import hygiene | `10 passed` | 10 → 10 |
| `scripts/pyright_baseline.py` | `13 diagnostic(s) this run, 12 in the committed baseline`, 1 NEW = the known channels/reporting.py | unchanged; HA adds none |
| wording grep (bypass\|rogue\|hostile\|attack\|exploit\|malicious) on added lines | 0 hits | — |

## Verifier verdict (fresh GSD verifier, one pass; .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-VERIFICATION.md)
**passed, 9/9 must_haves truths VERIFIED** (file:line evidence), red-first history confirmed, v2 lines unchanged (panelkit.py diff empty, gateway +17/-0). It rebuilt MP7 and MP25 itself and saw R7, J6 and J8 go red for their own reasons. Every deviation was judged acceptable. Three INFO notes, none blocking:
1. The exact MP edits were not kept as diffs, so MP1, MP11, MP21 and MP39 could not be re-checked line for line.
2. Guide item 7 says v2's items are "1-8" while v2's list in the guide has 9. The text is a verbatim copy of the plan.
3. Task 3's "sweep exits 0" check is not met because of the version order.

## Public API added (additive; no existing name, signature or behaviour changed)
- `yahir_reusable_bot.discord.slot_contributor(*, marker: str, prefix: str, count: int, labels: SlotLabels, on_tap: OnTap) -> ItemContributor`
- `yahir_reusable_bot.discord.TapContext` (`@typing.final`, `__slots__ = ("_user_id", "_message_id", "_token")`; `user_id`, `message_id`, `async ack(*, embed, content, disabled) -> None`, `async finish(*, embed, content, view: Literal["clone"] | None) -> None`, `async reply_ephemeral(text) -> None`)
- `yahir_reusable_bot.discord.TapError(Exception)`
- `yahir_reusable_bot.discord.registration_proof(client: discord.Client) -> list[str]`
- `BotThread.registration_mismatches(self, *, fresh: bool = False, timeout: float = 2.0) -> list[str] | None`
- Type aliases `SlotLabels` and `OnTap` in `yahir_reusable_bot.discord.slots` (not re-exported)

## Deviations
- **D-1 (step order, T-6620 crash rule).** `_slots()` and `_reg()` catch `ModuleNotFoundError` and call `pytest.fail("ModuleNotFoundError: …")`, so every Task 1 red is an assertion red under the rig checker. The plan's red markers still match. No claim changed.
- **D-2 (Task 1).** The Mandated `def test_h9_tap_context_after_the_callback_is_closed() -> None:` has no parameter, but MP32 and MP33 need H9's four case ids. The cases are parametrised through a module fixture plus `usefixtures`, so the signature is verbatim and the ids are kept.
- **D-3 (Task 1, unforeseen).** Adding the 3 mandated keys to `EXPECTED_BIND_SITES` turned 14 more v2 guard tests red at Task 1 (`test_the_whole_guard_is_clean_on_the_package`, `test_the_scratch_copy_of_the_package_is_clean`, 12 × the in-place guard case), all on the same pinned-list diff. All are green after Task 2. Task 1's "every other test of test_panel_view_sites.py pass" could not hold as written. No edit was made.
- **D-4 (Task 2, unforeseen).** `tests/test_import_hygiene.py::test_module_imports_with_app_blocked` purges `yahir_reusable_bot*` from `sys.modules`. The tap and registration tests import their module in the test body, so after the purge they got a second `PanelKit` class and the exact-type checks refused their kits (156 failures in the full suite). Fix: 5 lines that snapshot the hub modules before the purge and restore them after. The hygiene check is unchanged; the verifier judged this acceptable.
- **D-5 (Task 2, minor).** In registration.py, `_diff` has one extra fail-closed "unreadable" line (it cannot trigger; added for pyright). slots.py has five rule-named `# pyright: ignore[...]` on BaseException descriptor calls. `_SlotButton.__init__` takes `marker` and `prefix` so the Mandated custom_id/row lines sit inside it. MP edit readings for MP1, MP7, MP11, MP21, MP25 and MP39 follow the sketch's variants (SUMMARY).
- **D-6 (step order).** The version was not bumped: pyproject stays `0.4.0` and the CHANGELOG heading says "version not bumped", so it stays true. Anchor rows N-32 and N-33 fail in `--build`, and Task 3's "sweep exits 0" is not met. HAB-Q1.
- **D-7 (gate, unforeseen).** `change-list.sh` reports 1 omission: `tests/test_panel_final_bind.py`, a v2 file absent at the plan base 15d2c84. HA leaves it unchanged (empty diff) and it passes. Naming it needs a fold of the sealed plan, which was not done. HAB-Q2.
- **D-8 (gate, expected).** `selftest.sh`'s part-1 controls assert the UNBUILT head, so they invert at the built head. Every planted failure is still caught.

No deviation changes a claim, the threat model or the public API.

## Questions
2, in .planning/quick/261202-8y5-ha1-tapcontext/QUESTIONS-build.md ("Proceeding on the recommendations unless you say"):
- HAB-Q1: version at release. Recommended: bump to 0.5.0 in the human-gated tag step.
- HAB-Q2: the change-list omission. Recommended: accept it as recorded.

## Size and time
- Changed lines, evidence excluded: 3,369. That is 791 product, 2,153 tests (1,640 + 505 + 3 + 5), 303 guide/CHANGELOG, plus the SUMMARY. The plan sized it at about 3,000, and the stop threshold is about 6,000.
- Evidence: 14,420 lines in 93 red-runs files.
- Wall time: started 20:16Z (gitleaks first). Task 1 pushed 20:27Z, Task 2 20:43Z, Task 3 20:48Z. Report push about 20:55Z, so roughly 40 minutes.

## Tokens (as reported per agent)
| agent | tokens | tool uses | duration |
|---|---|---|---|
| executor Task 1 | 225,295 | 58 | 7.7 min |
| executor Task 2 | 236,589 | 69 | 15.3 min |
| executor Task 3 | 151,534 | 39 | 5.0 min |
| verifier | 123,802 | 26 | 3.7 min |
| orchestrator (this session) | not visible to me | — | — |

## Not done (human-gated, ECOSYSTEM §3)
No version bump and no tag. No consumer was touched, and nothing was pushed to the public YahirReusableBot repo. Next, after HAB-Q1: bump to 0.5.0 and cut v0.5.0 (HA-1 and HA-2 share the tag). Then repin GsdAlertBot: `[tool.uv.sources]` → `uv lock --upgrade` → `uv sync` → deploy, with the consumer's re-check at its repin gate (fold-r3-bc A1).
