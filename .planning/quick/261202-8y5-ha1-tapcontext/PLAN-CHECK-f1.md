VERDICT: ISSUES FOUND (0 BLOCKER, 1 WARNING, 6 INFO)

# Plan check f1 (HA-2 fold round 1): quick 261202-8y5, HA-1 + HA-2, whole unit

Checker: fresh, non-interactive. Plan `261202-8y5-PLAN.md` at sha256 61c122f8...91ec (1150 lines, 159,071 bytes),
hub head 35ed215. Inputs read: CHECKER-BRIEF-HA2.md, BRIEF.md, BRIEF-HA2.md, hub-ask-HA-2.md, CHECKER-BRIEF.md,
PLAN-CHECK.md, PLAN-CHECK-r3.md (item list), the four scripts, red-probes/ (proof_sketch.py, test_ha2_probe.py,
tap_sketch.py H12/none paths, test_ha1_probe.py H12), gateway.py (build_client, setup_hook, summon_panel, BotThread),
panelkit.py, discord.py 2.7.1 in .venv (state.py, client.py, ui/view.py, ui/item.py), consumer @4c1b459 (01-CONTEXT
:584-585, :689; 01-04-PLAN :40, :429; 01-01-PLAN new_view / card post; 01-02-PLAN :502).

## Commands I ran (from /home/user/YahirReusableBot-cloud)

| command | result |
|---|---|
| `bash .../anchor-sweep.sh` (plan mode) | `# 126 sed rows, 0 failing; mode: plan (...)`, exit 0 |
| `bash .../anchor-sweep.sh --build` | `# 126 sed rows, 116 failing`, exit 1 (by design) |
| `bash .../change-list.sh` | `# 14 files covered, 0 omission(s)`, exit 0 |
| `bash .../selftest.sh` | `# selftest: every planted failure caught, every control clean`, exit 0 (incl. the two r4 cases N-95 drift, `registration_proof` OMISSION) |
| `bash .../redruns.sh check '^P'` | `# 47 red row(s), 6 guard row(s) selected, 0 failing`, exit 0 |
| `bash .../redruns.sh check '^PJ'` | `# 19 red row(s), 0 guard row(s) selected, 0 failing` |
| `bash .../redruns.sh check` | `# 116 red row(s), 10 guard row(s) selected, 73 failing`, exit 1 (by design) |
| `uv run --frozen pytest -q -p no:cacheprovider red-probes/test_ha2_probe.py` | `21 failed, 36 passed`: every FAILED id is a variant case (plan :542-543 says 57 / 36 / 21) |
| `uv run --frozen pytest -q -p no:cacheprovider red-probes/test_ha1_probe.py` | `98 failed, 130 passed` (plan :535-536) |
| `-k "test_h12 and contract"` | `3 passed` (first, after-ack, other-items) |
| re-run vs saved first `E` line: J6-subset, J8-subset, J12-empty_on_timeout, H12-none_keeps_view, H12-none_renders_slots, R5-reach_frame, R10-no_detach | identical to the saved runs and to the plan's cells |
| `uv run --frozen python red-probes/frames_probe.py` | exit 0 |
| S-489 grep `bypass|rogue|hostile|attack|exploit|malicious|leak` over the task dir minus the briefs / PLAN-CHECK files | no hit |
| grep `out of scope|untouched|NOT edited` (plan, scripts, probes) | only :126 (`panelkit.py` is NOT edited, correct) and the revision log's mention of the removal |

## A. HA-1 state: R3-01 and r1-r3 items

- **R3-01 closed.** `finish(view=None)` now binds, through `_bindable` at S8/S9, a clone rendered in the `"none"` mode
  (Design :131-135, :216, :236-244; surface :105; truths :38). Probe H12 (first / after-ack / other-items) is green on
  `contract`; PH12 (`none_keeps_view`) and PH12b (`none_renders_slots`) are red for their own reasons (re-run above);
  MP23, MP24 revert the two halves. The consumer's stale path (01-04-PLAN :40 "with its buttons removed", :429) gets
  `components: []` for its slots-only kit (01-01-PLAN :33, :294: one contributor, nine slot buttons). v2 rule 1 holds
  (no `view=None` literal; the bind list stays 9).
- r1/r2 items: closed per PLAN-CHECK-r3; nothing in r4 reopens them (HA-1 rows, MPs, CASES, `_detach`, `_order_refusal`
  unchanged; probe totals unchanged at 228 / 130 / 98). R3-02..R3-07 are present: Out of model 2 `f_back` reason and
  CPython 3.13 (:709-712), the MP8/MP16 two-layer note (:611-613), 11 CASES and 24 worktrees (:222-225, Sizing),
  `_is_hub_frame` (:189), `message_id` never None (:103, Task 3), word list clean.
- The three "revision r3 doubts" (PLAN-CHECK.md): judged in F1-06 (none is a defect).

## B. HA-2 surface and buildability against discord.py 2.7.1

Matches the ask: `registration_proof(client) -> list[str]` in `yahir_reusable_bot.discord` (re-export N-99..N-101);
record at `build_client`'s return (N-96 before `return client`, K-9); equality both ways by name and identity (`_diff`,
D-71; never a list of forms); kept at setup_hook's end (N-95 after V-10); `BotThread.registration_mismatches(*,
fresh=False, timeout=2.0) -> list[str] | None` with the loop hop, the on-loop direct path, and every fail-closed path a
one-entry reason. Checked against the installed library:
- `@client.event` stores the function as an instance attribute (client.py `setattr(self, coro.__name__, coro)`), so
  `vars(client)` `on_*` keys are the right source; `setup_hook` is not `on_*` and is not recorded (fine; it runs once).
- `_listeners` is an instance dict of lists of `(future, check)` tuples (client.py:302); `extra_events` does not exist
  on the plain `discord.Client` `build_client` builds (recorded absent; correct). No discord.py-internal `wait_for` or
  `self.on_* =` outside docstrings / app_commands (grep), so a clean live client stays `[]`.
- ViewStore fields (ui/view.py:901-911) match the four the plan reads; `_views` is nested (message id -> {key: item})
  and the sketch handles it; `Item.view` is a base property (ui/item.py:176-177).
- The view store is never replaced on reconnect: `parse_ready` calls `clear(views=False)` (state.py:659); only a
  user-called `Client.clear()` replaces it, which the proof reports (fail closed).
- `concurrent.futures.CancelledError` is an `Exception` subclass on 3.13 and `concurrent.futures.TimeoutError is
  TimeoutError`, so `fut.result(timeout)` cannot raise past `_proof_on_loop` / `_mismatches`.
- The kit's own clones: `_allowed` = exact `PanelKit` kit, and the view is the kit or an exact `PanelCloneView` whose
  `_owner is kit`; J9 (a tap's ack clone for 999 plus a later clone for 998) green on contract, red on `kit_only`.
  See F1-01 for the summon case.

## C. Ask rows and mutants

Every ask row maps to a J row with a saved red run that is red for its own reason (ask map :430-447, cells :576-594);
the three mutants are MP25 (subset: J6, J8 red), MP26 (caller thread: J11[worker-thread] red), MP27 (`[]` on timeout:
J12[timeout] red). J13 runs HA-1's walker (`h.walk`) over the result (`objects_in_result` red). S2 covers the export.

## D. Separation from v2

Section :422-428 names v2's registration checks (`_require_panelkit`, `_bindable`, `_start_listening_from_store` ->
`_assert_registrable` + `_refuse_dynamic_items`, V-1..V-4, K-6, K-7), states HA-2 only reads and reports after them,
edits no v2 line and replaces none. Kept anchors K-6, K-7 pin them. Correct.

## E. Whole-unit updates

Tasks 1-3 carry HA-2 (files, behaviour, action, verify, fails_when, done); change scope names `gateway.py` as edited;
CHANGELOG has the two HA-2 bullets (minor, additive, 0.5.0 kept); Out of model 9-12; Sizing and hours for the whole
unit; no "HA-2 out of scope" text left. Gaps: F1-02, F1-04.

## Items

### F1-01 WARNING: summon_panel's panel is not "the kit's" clone; the plan says it is, and documents nothing

- Location: plan :394-395 ("Every hub bind (setup_hook's clone V-6, summon's V-7, HA-1's S7-S9) files an exact
  `PanelCloneView` owned by the kit"); Out of model 9-12; Task 3's EXTENSION-GUIDE N-118 content list.
- Evidence: gateway.py `summon_panel` binds `panel = _require_panelkit(panel_factory(), ...)`, a PanelKit from the
  app's factory, and v2's V-7 binds `_bindable(panel.build_render_view(), panel)` (plan :136), so summon's clone is
  owned by the FACTORY's kit. `_allowed(view, kit)` compares `view._owner is kit` against the `view` given to
  `build_client` (mandated line in registration.py). A factory that returns a new PanelKit (the docstring's "constructs
  the app's panel") therefore makes every proof after a summon non-empty (`view store: a PanelCloneView for message N
  is not the kit build_client was given ...`), and a consumer that gates taps on `fresh=True` refuses every tap. This
  follows the ask's literal definition, so the behaviour is not wrong; the plan's sentence is, and a hub consumer that
  uses `summon_panel` (GsdAlertBot does not, 01-CONTEXT :335-336) gets no warning. No row covers summon.
- Fix: replace "summon's V-7" in :394 with an accurate sentence: "summon's V-7 clone is owned by `panel_factory()`'s
  kit; it is allowed only when the factory returns the kit given to `build_client`, else it is reported (the ask's
  definition)". Add it as Out of model item 13 (or a documented behaviour) and to Task 3's N-118 content list so
  EXTENSION-GUIDE states it. Optional: a J2 param `summon-other-kit` (a clone of another kit filed under a message id,
  which J2 `other-kit-clone` already exercises) named as the summon case.

### F1-02 INFO: the build gate still lists V-1..V-9; HA-2 depends on V-10

- Location: frontmatter `build_gate` (:10) and Task 1 `<precondition>` (:466) say "every V-1..V-9 row ok"; V-10 (v2's
  registered log, the anchor for N-95) was added in r4 (:868, :1147).
- Evidence: `grep -n "V-1\.\.V-9" 261202-8y5-PLAN.md` -> :10, :466; `V-10` appears only at :365, :769, :868, :1147.
  If v2 lands with another spelling of that log line, the gate passes and the drift shows only at Task 3's
  `anchor-sweep.sh --build`.
- Fix: write "V-1..V-10" in both places.

### F1-03 INFO: `_RECORDS` entries are never collected

- Location: HA-2 surface :355-358 (`_RECORDS: weakref.WeakKeyDictionary[discord.Client, _Installed]`, "module-private
  like v2's `_CLONE_OWNERS`").
- Evidence: the value holds `state` (`ConnectionState`, whose `dispatch` is the client's bound method) and `events`
  (closures over `client`), so the value keeps its weak key alive. Run on the sketch: build a client, `del` it,
  `gc.collect()` -> `records alive after del + gc: 1`. Harmless for one client per process; every test client stays
  alive for the rest of the suite.
- Fix: state it (one client per process; the record lives as long as the process), or hold the record's references
  weakly. Either way, do not claim the weak key frees the entry.

### F1-04 INFO: plan size over the fold brief's ceiling

- Location: whole plan; check-inputs.txt footer.
- Evidence: 159,071 bytes; BRIEF-HA2.md asks to keep the whole plan under ~150 KB.
- Fix: trim about 10 KB in a later fold (for example the HA-1 build-row table's repeated `(note)` / `{NOSLOTS}` cells, or
  the long Change-scope user lists). No clause, row or MP needs to go.

### F1-05 INFO: the kept-result read across threads is not stated

- Location: HA-2 design "Kept at setup_hook's end" / "The loop hop" (:400-417).
- Evidence: `_keep_proof` writes `rec.kept` on the bot loop while `fresh=False` reads it on a caller thread. This is safe
  because `kept` goes from None to a list once and the list is never mutated; the sketch's stand-in reads `rec.kept`
  twice (`is None`, then `list(rec.kept)`), which is safe only because of that. The plan does not state it.
- Fix: one sentence: `_mismatches` reads `kept = rec.kept` once; `kept` is assigned once, never mutated, and returned as
  a copy.

### F1-06 INFO: the three r3 doubts, judged (no defect)

- A kit with other items keeps them, disabled, after `finish(view=None)`: documented (:105, :216, :240), and H12
  `other-items` pins it. The consumer's kit is slots-only, so its card loses every button. Acceptable.
- After an ack, the ack's clone stays filed for a message that shows no slot button (:243-244): it is the kit's own
  clone, gated by the kit, and HA-2 treats it as clean. Wording slip: :241-243 says that a client that still sends an old
  slot id "is routed by the None-map registration to the canonical kit". After an ack, discord.py looks up the message
  id first, so the id goes to the ack's clone (same gate, same `on_tap`). Fix: add "(after an ack: to the ack's clone,
  still filed)".
- H12 after-ack acks with `disabled=False`: this is the stronger case (enabled slot buttons are removed by finish). Not a
  gap.

### F1-07 INFO: J11 detects mutant 2 only through the `registration_proof` global

- Location: J11 (:677), MP26 (:682).
- Evidence: J11 records the thread by patching `registration_proof`. MP26 calls that name on the caller thread, so it is
  caught. A different caller-thread read, such as `_prove(client)` or `vars(client)` in `_proof_on_loop`, would pass J11.
- Fix (optional): have J11 also patch `_prove` (or wrap `_RECORDS.get`) with the same thread recorder, so the row checks
  the read itself and not one name.

## Not issues (checked)

- Import cycle: registration.py imports panelkit only; gateway.py imports registration; no `gateway` import in
  registration.py.
- `import test_tap_context as tap` in tests/test_registration_proof.py works: tests/ has no `__init__.py` (prepend mode
  puts tests/ on sys.path), and pyproject sets `pythonpath = ["."]`.
- J8 builds its record with `_record_installed` on a bare Client instead of `build_client`. That is fine: it is the
  same call, and a real `build_client` cannot carry a waiter at build time.
- Task verify commands fail when wrong (redruns `check` per prefix with reason markers and FAILED-id coverage; the
  full suite; anchor-sweep `--build`). selftest plants an HA-2 Mandated-line drift and an HA-2 omission.
