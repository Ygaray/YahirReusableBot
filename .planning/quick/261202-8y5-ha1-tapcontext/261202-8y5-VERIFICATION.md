---
phase: quick-261202-8y5
verified: 2026-12-03T00:00:00Z
status: passed
score: 9/9 must-haves verified
behavior_unverified: 0
overrides_applied: 0
---

# quick-261202-8y5 (hub HA-1 TapContext + HA-2 registration_proof): verification

Repo /home/user/YahirReusableBot-cloud, branch cloud/hub-ha1-tapcontext-build, HEAD 7aea8d3, range 791d3eb..HEAD. Read-only, one pass; worktree clean afterwards.
Known and accepted by instruction: pyproject stays 0.4.0 and the CHANGELOG heading says "version not bumped", so anchor rows N-32 and N-33 fail.

## Truths (plan lines 28-52)
| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | slot ids `marker+prefix+i`, row (i-1)//5; canonical = all count, `1..count`, secondary, labels not called | VERIFIED | slots.py:410-411, 482-495 (canonical branch :489); H6/H7 pass |
| 2 | TapContext render: labels(selection) checked with exact types inside `_labels_result`'s try; anything else is a TapError before any edit | VERIFIED | slots.py:428-459 (try :448-452, TypeError :458), the render happens before edit_message (:316-317); H1/H5/R9 pass |
| 3 | on_tap is reached only after the view's gate and only for an exact PanelKit or a PanelCloneView owned by one | VERIFIED | `_kit_of` slots.py:394-400; callback :416-425; G3/H8 pass |
| 4 | the 3 methods return None; every failure is one text-only TapError, `from None`, outside any except, from a frame holding no discord object | VERIFIED | `_surface` :138-148 (no try; raise :147); `_attempt` :211-227 (detach first :221, guarded describe :222-225); `_fallback` :291-297; R1-R5, H4 over CASES, R7, R9, R10, H11 pass |
| 5 | no discord object reaches app code: 3 int slots, no `__weakref__`, `_TAP_STATE` keyed by int token, popped by the int `_run_tap` read before on_tap; `_plain`/`_labels_result`; `_name_of` uses `str.__str__`; `_detach` cuts the links, then walks | VERIFIED | :109 slots; :97-98, 366-379; `_run_tap` :382-391 (token :385, pop :391); `_plain` :184-208; `_name_of` :274-276; `_detach` :247-271 (cut :254-260, then a separate try :261-271, `tb = None` :263); R6-R10, H9 pass |
| 6 | HA-2: proof is [] exactly when the store holds only the kit and its clones, there are no dynamic items, and on_*/_listeners/extra_events equal the record both ways; one str per mismatch | VERIFIED | registration.py:123-141 (`_diff`), 144-185 (`_allowed`/`_views`), 188-210; J1-J9, J13 pass |
| 7 | HA-2: setup_hook keeps the result; None before; fresh=True runs on the bot loop, never raises, fails closed with one entry | VERIFIED | gateway.py `_keep_proof` after the registered log; registration.py:223-266; J10-J12 pass |
| 8 | HA-2 only reads and reports; v2 checks run first; no v2 line edited | VERIFIED | `git diff 791d3eb..HEAD -- panelkit.py` is empty; the gateway diff is 17 added lines and 0 removed (import, `_keep_proof` as setup_hook's last line, `_record_installed` before `return client`, the new method) |
| 9 | S7-S9 bind via `_bindable(clone, kit)`; pinned list = 9; finish(view=None) binds a "none"-mode clone | VERIFIED | slots.py:320/337/343 are the only code `view=`; the other hits are docstrings or comments; EXPECTED_BIND_SITES has 9 entries; :332 "none" mode; H12, V40, V41 pass |

Score 9/9. Each behavior truth is backed by a named test that passes. I also built two mutants myself (see below).

## Gates (run by me, `YAHIR_RIG=/home/user/yahir-rig`)
- `anchor-sweep.sh --build`: 143 sed rows, 2 fail (N-32 pyproject, N-33 CHANGELOG), exit 1. Both are expected by instruction; every other row ok.
- `redruns.sh check`: 154 red rows and 11 guard rows, 0 failing, exit 0.
- `precheck-redruns.py check PLAN --build --root .`: 154 rows, 0 failing, exit 0.
- `pytest -q` on test_tap_context, test_registration_proof and test_panel_view_sites: 255 passed, exit 0.
- Full suite with v2's 3 doc-drift ids deselected: 1183 passed, exit 0 (run once).
- Import-hygiene gate: 10 passed (no domain nouns). `ruff check` on the 8 touched .py files: all checks passed.
- pyright baseline: 13 vs 12. The 1 NEW diagnostic is in channels/reporting.py, which this range does not touch, so it is pre-existing. HA adds none.
- Wording rule: added lines matching bypass|rogue|hostile|attack|exploit|malicious = 0 hits.
- Red-first history:
  - 00cf427 (tests only) and 3343aa2 (43 red-run files) contain no slots.py or registration.py (checked with `git ls-tree`).
  - red-runs/R1.txt shows `Failed: ModuleNotFoundError: No module named 'yahir_reusable_bot.discord.slots'`.
  - Fix 0db55ba comes after them; MP1-MP49 and the re-saved guards are in d3736eb; docs are in 7aea8d3.
  - The only deletions in the range are 4 lines in d3736eb, from re-saving guard files that 3343aa2 created. The net numstat from 791d3eb shows only additions.
- My own mutants, built from `git archive 0db55ba` under /tmp/verif, not git worktrees:
  - MP25 (`_diff` reports additions only): J6 and J8 go red, with "...now missing ... in []".
  - MP7 (callback awaits on_tap directly): R7 goes red, with `_scheduled_task`/`callback` locals FakeInteraction, PanelKit and similar reaching app code.
  - Both match the rows' stated reasons.

## Deviation judgments (SUMMARY)
- **tests/test_import_hygiene.py snapshot/restore (+5 lines, file not in files_modified):** acceptable.
  - The purge and the import of the package with the blocker on are unchanged, so the gate still imports fresh under the blocker.
  - The restore only puts the pre-test module objects back, after the blocker is removed, and changes no assertion.
  - It fixes order-dependent exact-type failures, so later tests see the same PanelKit class. No plan claim, threat-model item or API is affected.
- **Extra `_diff` line (registration.py:133-134):** acceptable. Fail closed, and it matches the plan's "a non-exact map -> unreadable".
  - It is unreachable in practice: `_events_of`/`_entries` only return a dict, None or `_UNREADABLE`.
- **Five `pyright: ignore[...]` (slots.py:255-258, 284):** acceptable.
  - Each is scoped to its rule and sits on BaseException C-descriptor `__get__`/`__set__` calls that are correct at runtime.
  - They do not change behavior or hide any new diagnostic.
- **`_SlotButton.__init__(..., *, marker, prefix, ...)`:** acceptable. The class is private and custom_id keeps the same value (`f"{marker}{prefix}{index}"`).
- **MP edit readings (MP1, MP7, MP11, MP21, MP25, MP39):** acceptable in substance, but there is no saved record of them.
  - The SUMMARY says the readings were "recorded", but the MP*.txt files hold only pytest output and the d3736eb message names only MP8/MP16.
  - So the exact edits behind MP1/MP11/MP21/MP39 cannot be audited against their rows' text.
  - The saved outputs are red on the listed rows, and redruns/precheck read them against the row markers.
  - I rebuilt MP7 and MP25 under the plainest reading of each row and both went red, which matches.
- **Pre-existing test helpers:** red rows `pytest.fail` naming ModuleNotFoundError (T-6620), and H9 is parametrized through a fixture. Both fine.
- **Task 3 doc readings:** acceptable.
  - The single call/failure table is split into three tables, one per method.
  - The refusal text for an embed tree is documented.
  - EXTENSION-GUIDE.md:410 item 7 says "(its items 1-8)" while v2's list there has 9 items. This is verbatim plan text, recorded by the executor.

## Gaps
None blocking. No truth failed and no human items.
- INFO-1: the readings of the 6 MP edits are not stored anywhere that can be audited (see above). A later quick could add each MP's diff to its red-run file.
- INFO-2: the "1-8" vs 9-item mismatch in EXTENSION-GUIDE.md:410 comes from the plan text.
- INFO-3: Task 3's `<done>` ("anchor-sweep exits 0") is not met, by the step owner's instruction (N-32/N-33). The version bump, the tag and the GsdAlertBot repin are still human-gated (ECOSYSTEM §3).

_Verifier: Claude (gsd-verifier), single pass, read-only; scratch files in /tmp/verif/_
