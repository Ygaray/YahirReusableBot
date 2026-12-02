VERDICT: PASSED (0 BLOCKER, 0 WARNING, 3 INFO)

# Plan check f2 (HA-2 fold round 2): quick 261202-8y5, HA-1 + HA-2, whole unit at revision r5

Checker: fresh, non-interactive. Plan `261202-8y5-PLAN.md` sha256 9e1ca40e...7d (1147 lines, 153,598 bytes), hub head
8e3481b (r5). Inputs read: CHECKER-BRIEF-HA2.md, CHECKER-BRIEF.md, BRIEF-HA2.md, hub-ask-HA-2.md, PLAN-CHECK.md,
PLAN-CHECK-f1.md, the whole plan, red-probes/proof_sketch.py, red-probes/test_ha2_probe.py (J10-J13), gateway.py
(build_client, setup_hook, BotThread), discord.py 2.7.1 in .venv (client.py `event`, state.py `clear` callers),
consumer @4c1b459 (01-CONTEXT :585, :689; 01-02-PLAN :38-42, :100), `git diff 35ed215 8e3481b` (r4 -> r5).

## Commands I ran (from /home/user/YahirReusableBot-cloud)

| command | result |
|---|---|
| `bash .../anchor-sweep.sh` (plan mode) | `# 126 sed rows, 0 failing; mode: plan (...)`, exit 0 |
| `bash .../anchor-sweep.sh --build` | `# 126 sed rows, 116 failing; mode: --build`, by design (plan :764-765) |
| `bash .../change-list.sh` | `# 14 files covered, 0 omission(s)`, exit 0 |
| `bash .../selftest.sh` | `# selftest: every planted failure caught, every control clean`, exit 0 |
| `bash .../redruns.sh check '^P'` | `# 47 red row(s), 6 guard row(s) selected, 0 failing`, exit 0 |
| `bash .../redruns.sh check` | `# 116 red row(s), 10 guard row(s) selected, 73 failing`, exit 1; all 73 are `no saved file at .../red-runs/...` (build rows, by design) |
| `uv run --frozen pytest -q -p no:cacheprovider red-probes/test_ha2_probe.py` | `21 failed, 36 passed`; every FAILED id is a variant case (plan :534: 57 / 36 / 21) |
| `uv run --frozen pytest -q -p no:cacheprovider red-probes/test_ha1_probe.py` | `98 failed, 130 passed` (plan :528) |
| both probe files `-k contract` | `118 passed` (98 HA-1 + 20 HA-2 contract cases) |
| first `E` line re-run vs saved: H12-none_keeps_view, H12-none_renders_slots, R10-no_clear, H11-finish_any_order, R8-labels_direct, J4-record_late, J6-subset, J9-kit_only, J12-empty_on_stopped, J12-raise_through, J13-objects_in_result | identical to the saved runs and to the plan's cells |
| same for J11-caller_thread | same text, only the thread ids differ (expected); see F2-02 |
| `uv run --frozen python red-probes/frames_probe.py` | exit 0 |
| `uv run --frozen --offline pyright` on the two non-trivial Mandated registration.py lines (N-81, N-82 with the sketch's `isinstance` narrowing) | `0 errors` |
| table row ids r4 vs r5 (`^\| ID \|`) | 124 ids in r4, all present in r5 (+ F1-02..F1-07 log rows): the F1-04 trim dropped no row, MP or red-run cell |
| S-489 grep `bypass\|rogue\|hostile\|attack\|exploit\|malicious\|leak` over the task dir | hits only in BRIEF.md, BRIEF-HA2.md, CHECKER-BRIEF*.md, PLAN-CHECK-f1.md (quoting the rule); none in the plan, scripts or probes |
| grep `out of scope\|untouched\|not edited\|HA-2 is` (plan, scripts, probes) | only :123 (`panelkit.py` is NOT edited, correct), :534 ("untouched variant cases"), :710, :1135 (revision log) |

## Round-1 items (PLAN-CHECK-f1.md): all closed

| item | where closed | verified |
|---|---|---|
| F1-01 (WARNING, summon) | :388-390 states the V-7 / `panel_factory()` rule; Out of model 13 (:723-727); OoM 6 says 9-13 (:710); Task 3 N-118 list "items 9-13 verbatim (13: ...)" (:485) | closed |
| F1-02 | frontmatter :10 and Task 1 precondition :463 say V-1..V-10 | closed |
| F1-03 | :349-351: the value keeps its weak key alive; not claimed freed | closed |
| F1-04 | 153,598 bytes (was 159,071); see F2-01 | closed as INFO |
| F1-05 | :401-403: `kept = rec.kept` read once, assigned once, never mutated, copied | closed |
| F1-06 | :235-236 "(after an ack: to the ack's clone, still filed)" | closed (wording nit F2-03) |
| F1-07 | probe J11 records `_prove` too (test_ha2_probe.py:323-344); J11 row :667; Task 1 :466 | closed (F2-02) |

## A. HA-1 state

- R3-01 stays closed: `finish(view=None)` binds through `_bindable` at S8/S9 a `"none"`-mode clone (public surface
  :103, Design :126-130, :211, :229-238, N-75); H12 contract green (first / after-ack / other-items), PH12 / PH12b red for
  their own reasons (re-run), MP23 / MP24 present (:655-656). v2 rule 1 unchanged (no `view=None` literal; list = 9).
- r1-r3 items stay closed: HA-1 rows, MPs, `CASES` (11), `_detach`, `_order_refusal`, `_is_hub_frame`, `message_id`
  never None, MP8/MP16 two-layer note, Out of model 2 `f_back` / CPython 3.13 are all present; probe totals unchanged
  (228 / 130 / 98); frames_probe exit 0.
- r3 doubts (judged in f1, still hold): other items stay, disabled (H12 `other-items`); the ack's clone stays filed for a
  message with no slot button (:237-238, same kit gate, HA-2 counts it clean); H12 after-ack with `disabled=False` is the
  stronger case.
- CHECKER-BRIEF items 1-7 for HA-1: clause map :302-315 (rows, MPs, probe runs); frames proven (:289-300); surface vs
  consumer unchanged since f1; v2 table :317-331; scripts exit as stated; Tasks GSD format; item 6's "HA-2 out of
  scope" is superseded by the fold (BRIEF-HA2) and correctly removed.

## B. HA-2 surface and buildability

Matches the ask exactly: `registration_proof(client) -> list[str]` re-exported from `yahir_reusable_bot.discord`
(N-99..N-101, S2); record at `build_client`'s return (N-96 before K-9 `return client`; gateway.py:219 is the only
`    return client`), equality both ways by name and identity (`_diff`, never a list of forms); kept at setup_hook's end
(N-95 after V-10); `BotThread.registration_mismatches(*, fresh=False, timeout=2.0) -> list[str] | None` (N-97/N-98)
with `self._client` / `self._loop` (gateway.py:444-445, :566). Against discord.py 2.7.1: `@client.event` is
`setattr(self, coro.__name__, coro)` (client.py:2104), so `vars(client)` `on_*` keys are right; `setup_hook` is not
`on_*`; `_connection` is replaced only by `Client.clear()` (client.py:826) and `_view_store` only in `__init__`
(state.py:275) / `clear(views=True)`; `parse_ready` uses `views=False` (state.py:659). The sketch's
`_proof_on_loop` order (timeout type, loop down, on-loop direct read, bind coro then `run_coroutine_threadsafe` with
`coro.close()` on RuntimeError, `fut.result` -> `[_TIMED_OUT]` / raised-name, `_texts`) matches :400-414. Clones after
taps: `_allowed` = exact PanelKit kit, the kit itself or an exact `PanelCloneView` whose `_owner is kit`; J9 green on
contract, red on `kit_only`. Before setup_hook both `fresh` values give None (record exists, `kept is None`), which is
what the consumer reads as "pending" (01-02-PLAN :40).

## C. Ask rows and mutants

Ask map :429-444: every ask row -> a J row with a saved PJ run red for its own reason (sample re-run above); mutants:
MP25 (subset; J6, J8), MP26 (caller thread; J11[worker-thread]), MP27 (`[]` on timeout; J12[timeout]); MP28, MP29
extra. J13 runs HA-1's walker on the result (`objects_in_result` red: `['result[0][1] -> View', ...]`).

## D. Separation from v2

:419-425 names v2's registration checks (`_require_panelkit`, `_bindable`, `_start_listening_from_store` ->
`_assert_registrable` + `_refuse_dynamic_items`; V-1..V-4, K-6, K-7), says HA-2 runs after them, only reads and
reports, edits no v2 line. No v2 check weakened.

## E. Whole-unit updates

Tasks 1-3 carry HA-2 (files, action, verify, fails_when, done); `files_modified` and Change scope name `gateway.py` as
edited (:20, :1048-1060); CHANGELOG minor/additive, two HA-2 bullets equal to Mandated N-116/N-117; Out of model 6,
9-13; Sizing: anchor rows 126 = 10 kept + 10 v2 + 105 new + 1 replaced, Mandated lines 106 over 10 files (I counted
32+8+3+1+6+4+28+18+5+1 = 106), 73 build table rows (116 red + 10 guard in `redruns.sh` = 47 probe + 69 build red, 6 + 4
guards); hours 9.5-10.5 h build + review rounds. No "HA-2 out of scope" text left.

## Items

### F2-01 INFO: plan size at the fold brief's ceiling

- Location: whole plan; check-inputs.txt footer.
- Evidence: `wc -c` -> 153,598 bytes; BRIEF-HA2.md: "under ~150 KB" (150 KiB = 153,600 bytes). Not a defect (prompt:
  size is INFO); the plan is usable.
- Fix: none needed now; any later fold should trim before adding.

### F2-02 INFO: the saved J11 run predates the r5 probe change

- Location: red-probes/runs/J11-caller_thread.txt; plan :1147 ("saved runs unchanged and valid").
- Evidence: the saved file's traceback shows the r4 source of `test_j11_fresh_reads_on_the_bot_loop` (no
  `seen_prove` lines). Re-running it now gives the same first `E` line (`J11: the proof read client state on a thread
  other than the bot loop's: ran on [...]`), only thread ids differ, and `redruns.sh check '^P'` passes. The claim holds;
  the evidence file is simply not from the current probe source. Also, J11 still detects a caller-thread read through the
  two patched names only (a direct `vars(client)` read in `_proof_on_loop` would pass); MP26 (the ask's mutant) is caught.
- Fix (optional): `redruns.sh save PJ11 ...` again so the saved run shows the r5 source.

### F2-03 INFO: two wording nits

- :234-235: "routed by the None-map registration to the canonical kit": under v2 the None map holds setup_hook's
  canonical CLONE (V-6), gated by the kit. Fix: "to setup_hook's canonical clone (the kit's gate)".
- :388: "setup_hook's clone (V-6) and HA-1's S7-S9 file an exact PanelCloneView": a slots-only `finish(view=None)`
  clone is not filed (:232). Fix: "file (when dispatchable)".

## Not issues (checked)

- Task 2's `fails_when` / done check `^(R|H|G|S|V|MP)`: J rows are checked in Task 1 and their files are not re-saved
  in Task 2; MP25-MP29 are inside `MP`; Task 3 runs `redruns.sh check` over every row.
- Each J row calls `_reg()` first, so J9 (which also needs slots.py) is red at Task 1 for `{NOREG}`, its own marker.
- `_RECORDS.get(client)` on the caller thread uses the default `object.__hash__`, so `fresh=True` reads no client state
  there; `kept` is hub state, set once.
