RESULT: DONE (forced seal D-2872: IC12-01 selector G[12]->G[124], IC12-02 guide copy names subsection "Registration proof (HA-2, 0.5.0)" not N-118, IC12-03 guide copy of OOM item 2 points at the walk in its own subsection; every plan script as required; plan-open 69c72fe7..., plan-seal exit 0 with check no_record (no checker pass, by ruling); seal file committed)
(Previous first line, item-check fold r13: RESULT: PARTIAL (item-check fold r13: r13 (aeea5e1) folds the 5 ruled items (R2C1-01 one_token/G4 assert/PG4b/MP49, R2C1-02 OOM3 sentence, R2C1-03 guide pointers, INFO 04, INFO 06 str-sorted) with every script/probe/model run as required and both new reds assertion reds, but the one plan-check pass ic12c1 found ISSUES (0 BLOCKER, 3 WARNING: IC12-01 Task 1 selector misses G4, IC12-02 guide copy names plan anchor N-118, IC12-03 OOM2 guide copy points to plan Design 'The walk'); not sealed, not forced, attempt aborted, no seal file). Superseded by the forced seal (D-2872) below.)
(Previous first line, r2 fold: RESULT: PARTIAL (r2 fold: r12 (efc4e15) folds all 8 refs (7 fixes) per D-2868 and every script/probe/model run is as required, but the one plan-check pass r2c1 found ISSUES (0 BLOCKER, 3 WARNING, 3 INFO: R2C1-01 G4 per-tap state not red-first, R2C1-02 OOM3 sentence too wide, R2C1-03 guide section 6 pointers); not sealed, not forced, attempt aborted; open items go to the triager's item check). Superseded by the item-check fold (r13) below.)

(Previous first line, item-check fold: RESULT: DONE (item-check fold: r11 (cd5546d) applies the lead's 2-line fix (str.__str__ copy in _name_of, tb = None before the _detach walk) with R9 name-str-subclass / R10 globals-check-records, red variants name_uncopied / tb_kept, MP45 / MP46, the Out of model 3 -> 14 sentence and the :637 nit; fresh check round ic1 PASSED (0 BLOCKER, 0 WARNING, 5 INFO); plan sealed, seal file committed). Superseded by the r2 review fold below.)

(Previous first line, C1 fold: RESULT: DONE (C1 fold: r10 (3fc8e0b) applies the cut-first _detach fix and C1-02..C1-04 per D-2859, names app code deliberately written against the boundary as a non-gating known limit (Out of model 14); fresh check round c2 PASSED (0 BLOCKER, 0 WARNING, 3 INFO); plan sealed, seal file committed). Superseded by the item-check fold below.)

(Previous first line, r1 review fold: RESULT: PARTIAL (r1 review fold: r9 (ecb2169) folds RV-003427 F1-F3 and RV-003429 F1-F7 with D-2834 as ruled, but the one fresh check round c1 found 1 BLOCKER of the F1 class (C1-01: _detach can stop before cutting the exception's links when an app frame's globals hold a key whose __eq__ raises); not fixed, not sealed; back to the lead). Superseded by the C1 fold below.)

(Previous first line, B2-01 fold: RESULT: DONE (B2-01 fold: r8 closes B2-01 and B2-02, entry-point sweep with no open gap; fresh check round b3 PASSED (0 BLOCKER, 0 WARNING, 3 INFO); plan re-sealed, seal file committed). Superseded by the r1 review fold below.)

(Previous first line, B1F-01 fold: RESULT: PARTIAL (B1F-01 fold: r7 closes B1F-01..04 (checker-verified), but the one fresh check round b2 found 0 BLOCKER, 1 WARNING (B2-01: _state_of reads an unset _token slot unguarded -> AttributeError, not TapError; pre-existing since r6); not sealed, not forced). Superseded by the B2-01 fold below.)
(Previous first line, pre-check B1 fold: RESULT: PARTIAL (pre-check B1 fold: r6 closes B1's __weakref__ channel, Q2/Q1/OOM10 done, but the one fresh check round b1 found 1 BLOCKER (B1F-01: _run_tap pops by the app-writable _token); not sealed, not forced). Superseded by the B1F-01 fold below.)
(Earlier first line, HA-2 fold: RESULT: DONE (HA-2 fold). Superseded by the pre-check B1 fold below.)
(Earlier first line, for the HA-1 step: RESULT: PARTIAL (round cap reached ... not sealed). Superseded by the HA-2 fold below, which re-checked and sealed the whole unit.)

# Step report: hub HA-1, `slot_contributor` + `TapContext` (quick 261202-8y5): plan step

## HEADs
- YahirReusableBot-cloud: branch `cloud/hub-ha1-tapcontext`, created from 15d2c8451 (the sealed v2 plan head) and
  fast-forward only. The revision r3 plan commit is 8c3ff88ee8846d4b67710fa6fc25a1c7a6310459; the pushed HEAD is the
  commit that carries this report (`git log -1 origin/cloud/hub-ha1-tapcontext`).
- GSD-alert-bot: 4c1b45909d2b042c77353901d932e75070e10314 (cloud/p4-s13-inputs, detached, read-only, not pushed).
- yahir-gsd: origin/personal = 53c2638326c3a2bdb50379b7d9667204054b9af5 (`npm ci` + `npm run build:lib` local only).

## Plan
`.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md`: 860 lines, 119,379 bytes, sha256
c846e495bd5660840e2448d2773735c84ed99b285cc5525629ab99055a1ff25e. 3 tasks, red-first TDD. Build gate: HA-1 builds
only AFTER hub v2 (quick 261202-1na) lands; its 9 `v2` anchor rows pass `--build` only on a v2-built tree.

## Public surface (new module `yahir_reusable_bot/discord/slots.py`, re-exported from `yahir_reusable_bot.discord`)
- `slot_contributor(*, marker: str, prefix: str, count: int, labels: SlotLabels, on_tap: OnTap) -> ItemContributor`:
  buttons `f"{marker}{prefix}{i}"`, i = 1..count (1..25), five per row; `ValueError`/`TypeError` at call for bad
  arguments (row H10).
- `SlotLabels = Callable[[SelectedContext[Any]], Sequence[Optional[tuple[str, bool]]]]`: exactly `count` entries, each
  `(label, primary)` (exact str, 1..80 chars; exact bool, True = primary style) or None (no button). It is called only
  while a TapContext renders its clone; every other build (ctor, setup_hook/summon clones) is canonical: all `count`
  slots, `labels` not called.
- `OnTap = Callable[[TapContext, int], Awaitable[None]]`.
- `TapContext` (`@typing.final`, `__slots__ = ("_user_id", "_message_id", "__weakref__")`, interaction state in a
  module-private holder keyed by the tap): public members exactly `user_id: int`, `message_id: int` (never None),
  `async ack(*, embed, content, disabled) -> None`, `async finish(*, embed, content, view: "clone" | None) -> None`,
  `async reply_ephemeral(text) -> None`. ack = `response.edit_message(view=_bindable(kit.build_render_view(disabled=),
  kit))`; finish = `edit_original_response` after a response (else `response.edit_message`); `view="clone"` reuses
  the ack's clone; `view=None` binds a no-slot clone (r3); finish after a reply-only response is refused;
  reply_ephemeral = `response.send_message(ephemeral=True)` or `followup.send(ephemeral=True)`. Embed dicts are
  copied as exact builtins and converted by the hub (`discord.Embed.from_dict`).
- `TapError(Exception)`: the ONE failure class, text only, raised `from None` from a frame holding no discord object
  and outside any except block; the hub also detaches and clears finished hub frames of any exception it caught
  (`_detach`, r2).

## Contract clause -> rows, MP, red run (probe red runs saved under red-probes/runs/)
| D-2818 clause | build row | MP | probe red run (variant) |
|---|---|---|---|
| ack/finish/reply_ephemeral return None | R1 | MP1 | PR1 (`reach_return`) |
| one hub exception class, text only | R2, H4 (all 11 op x failure CASES), R9 | MP2, MP14 | PR2 (`carry_args`), PH4 (`raw_errors`), PR9 (`no_plain`) |
| `from None`, `__suppress_context__`, nothing in `__cause__` | R4 | MP4 | PR4 (`reach_cause`) |
| nothing in `__context__` | R3 | MP3 | PR3 (`reach_context`) |
| no discord object via traceback tb-chain frame locals | R5, R7, R8, R9, R10 | MP5, MP7, MP8, MP15, MP16, MP20, MP21 | PR5 (`reach_frame`), PR7, PR8, PR9, PR9b, PR10 (`no_detach`), PR10b (`no_clear`) |
| failure text built without app code | R9 | MP17 | PR9c (`describe_str`) |
| no discord object as TapContext attribute / `vars()` walk | R6 | MP6 | PR6 (`reach_attr`), PR6b (`reach_closure`) |
| no discord object via on_tap's arguments | R6 | MP6 | PR6, PR6b |
| walker predicate fires on the harness stand-ins | G1, G2 (guards) | n/a | PG1, PG2 |
Happy path: H1-H12 (ack/finish/reply on a fake interaction harness, labels shape, custom ids, five per row, canonical
mode, refusals, reply-then-finish H11, finish(view=None) H12), G3 (non-operator tap stopped by the kit's gate before
`on_tap`), G4 (concurrency), S1. Each channel row is a walker over a defined edge set (attributes, slots, vars,
containers incl. partial/deque/mappingproxy, args, cause/context, tb_next frames' f_locals, closures, bound-method
self); excluded edges (module globals, class dicts, `f_back`, frame introspection) are under Out of model, matching the
consumer's static gate (fold-r3-bc A2). Totals: 25 red-first build rows + V40, 24 MPs, 4 guards; 28 probe red runs
(every variant red for its own reason, contract sketch green: 98 failed / 130 passed, no `contract` case failing).
Example red texts: PR10 `R10: a discord object reached app code through an exception a kit input recorded:
['recorded[0].__traceback__.tb_frame.f_locals[state].interaction -> FakeInteraction', ...]`; PH12 `AssertionError: H12:
finish(view=None) sent no view, so the card keeps its slot buttons (first)`. Every red-run cell in the plan quotes its
saved file verbatim.

## v2 checks HA-1 goes through (none weakened)
`_bindable` (exact types, owner, shadow, DynamicItem) at 3 new bind sites S7-S9; the pinned `EXPECTED_BIND_SITES` list
grows 6 -> 9 (AST rule 1 unchanged: no `view=None` literal); AST rules 1b, 2, 4a, 4b; `PanelKit.interaction_check`
(gate before `on_tap`); registration hook `_start_listening_from_store` -> `_assert_registrable` via `store_view` inside
discord.py's edits; finality + exact types (D-2815) and the fixed clone owner (`_CLONE_OWNERS`); the `__setattr__`
shadow rule; `_refuse_dynamic_items`; `_assert_layout`; setup_hook/summon canonical clones. `panelkit.py` and
`gateway.py` are not edited.

## Check rounds (all agents: general-purpose, model opus, each FRESH, told to read agents/gsd-planner.md or agents/gsd-plan-checker.md first)
| round | checker verdict | planner revision |
|---|---|---|
| r0 plan | n/a | 702 lines |
| 1 | ISSUES FOUND (1 BLOCKER R1-01: app input methods ran in hub frames holding the interaction; 5 WARNING; 7 INFO) | r1 closed R1-01..13 |
| 2 | ISSUES FOUND (1 BLOCKER R2-01: other kit inputs (registry, maps, contributors) ran in hub frames; 1 WARNING R2-02 reply-then-finish; 6 INFO); r1 items verified closed | r2 closed R2-01..08 (`_detach` + frame clearing, `_order_refusal`) |
| 3 | ISSUES FOUND (1 BLOCKER R3-01: finish(view=None) kept the buttons, the consumer needs them removed; 0 WARNING; 6 INFO); r1/r2 items verified closed | r3 closed R3-01..07 (no-slot clone via `_bindable`); NOT re-checked |
Open items are listed in the task dir's `PLAN-CHECK.md`.

## Seal
NOT sealed (no round had 0 BLOCKER / 0 WARNING). GSD gate: plan-open attempt 8aba9ff6...; plan-check-record cycles
1-3 finished `issues`; plan-seal not run. No `.gsd-stage-plan.done.json` exists, so there is no seal path or sha256.
`.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*`. The gate's `.gsd-stage-plan.open.json` stays
uncommitted, since it is neither the seal file nor a planning doc.

## Script outputs at the r3 head (orchestrator re-run; full outputs in the task dir's check-inputs.txt)
- `anchor-sweep.sh` (plan mode): exit 0, `# 89 sed rows, 0 failing; mode: plan (base 15d2c8451 + v2 mandated lines + HA-1 mandated lines)`.
  `--build`: exit 1, 84 of 89 rows failing (by design at an unbuilt head).
- `change-list.sh`: exit 0, `# 9 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 28 red row(s), 5 guard row(s) selected, 0 failing`; `redruns.sh check` (all rows):
  exit 1, `# 78 red row(s), 9 guard row(s) selected, 54 failing` (build red-runs/ files absent, by design).
- Deviation: `redruns.sh` is self-contained. v2's version reads yahir-rig's precheck-redruns.py, and yahir-rig is not
  in this session's allowed repos. `selftest.sh` uses a `git archive` export instead of a worktree.

## S-489 wording grep
`grep -rniE "bypass|rogue|hostile|attack|exploit|malicious|leak"` over the planner's files (plan, scripts, probes,
check-inputs, questions) returns 0 hits. The hits in BRIEF.md and CHECKER-BRIEF.md are the orchestrator's verbatim
quote of the grep rule itself, and the PLAN-CHECK files quote that rule when reporting the grep.

## Size and hours (estimates, from the plan)
About 1,510 changed lines (slots.py ~395, tests/test_tap_context.py ~1,035, CHANGELOG 25, EXTENSION-GUIDE 50, small
edits elsewhere). Build 7-8 agent-hours (Task 1 ~3 h, Task 2 ~3.5 h with 24 mutation worktrees, Task 3 ~0.75 h),
plus 1-2 more plan-check rounds (~1 h each) and one code-review round (~1-1.5 h).

## Out of scope
HA-2 (`registration_proof` / `BotThread.registration_mismatches()`) is not in this unit.

## Deviations
1. Not sealed (PARTIAL), see above. Revision r3 was made after check round 3 and has not been checked.
2. `redruns.sh` is self-contained (yahir-rig unavailable); `selftest.sh` uses `git archive`.
3. The release number is 0.5.0, on HA1-Q1's recommendation.
4. `message_id` is typed `int`, never None. This narrows the consumer's `int | None`, and EXTENSION-GUIDE §6 will state it.
5. The orchestrator briefs (BRIEF.md, CHECKER-BRIEF.md) are committed in the task dir.

## Questions
1 owner-level question (HA1-Q1, the release number) is in `.planning/cloud/QUESTIONS-hub-ha1.md`, with the same text
in the task dir's QUESTIONS-draft.md, which the plan references.

## gitleaks
gitleaks 8.30.1 came from the official GitHub release tarball (linux x64); its sha256 is OK against
`gitleaks_8.30.1_checksums.txt`. `gitleaks detect --source . --log-opts=15d2c8451..HEAD` ran before every push, and
none found a leak.

## Wall time
Start 2026-12-02T06:25:30Z; push time is in the final commit's timestamp (about 08:05Z, ~1 h 40 min).

## Tokens (subagent totals as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r0 | opus | 393,144 | 78 | 27.8 min |
| checker r1 | opus | 240,811 | 46 | 8.3 min |
| planner revision r1 | opus | 294,865 | 62 | 16.1 min |
| checker r2 | opus | 192,687 | 44 | 6.0 min |
| planner revision r2 | opus | 274,682 | 56 | 15.6 min |
| checker r3 | opus | 180,496 | 39 | 7.9 min |
| planner revision r3 | opus | 207,413 | 71 | 10.0 min |
| total (subagents) | | 1,784,098 | 396 | |

## HA-2 fold

Scheduled step: fold hub ask HA-2 (registration proof; teamlead T-6474, Q-743) into the HA-1 unit, fresh check rounds,
seal. Plan only: no library code, no tests under `tests/`.

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from aece47858d398ba6f02642d6cf3864b4ed80ae2f:
  r4 (fold) 35ed215eab98dfbd102e3ca0f210dc17c9205d0c; plan-check f1 ca33e4e; r5 8e3481bf8e708571c4ee89353ab6500a11a37cef;
  plan-check f2 35f1b239a185e4c95f1cfad0a12bdf871c9e083d (the seal's `head_sha` 35f1b23); the seal file and this report
  are in the next commit, which is the pushed HEAD (`git log -1 origin/cloud/hub-ha1-tapcontext`).
- Ask input: `origin/cloud/hub-ha1-ha2-inputs` @2d36750f662b4bf5754916649ebe70597d928559, `.planning/cloud/inputs/hub-ask-HA-2.md`,
  copied unchanged to the task dir as `hub-ask-HA-2.md` (not pushed to that branch).
- GSD-alert-bot: 4c1b45909d2b042c77353901d932e75070e10314 (cloud/p4-s13-inputs, detached, read-only, not pushed).
- yahir-gsd: origin/personal 53c2638326c3a2bdb50379b7d9667204054b9af5 (`npm ci` + `npm run build:lib` local only).

### Plan
`261202-8y5-PLAN.md`: 1,147 lines, 153,598 bytes, sha256 9e1ca40e55d4ffc7a60e61b9175038e16e1b90918a01ebfc96069cbbfbc9927d
(the sealed digest). Tasks 1-3 now cover HA-1 and HA-2 (no new task); build gate: after v2 lands (V-1..V-10).

### HA-2 surface (new module `yahir_reusable_bot/discord/registration.py`, re-exported from `yahir_reusable_bot.discord`)
- `registration_proof(client) -> list[str]`: text only, `[]` = clean, never raises.
- Record: `build_client` records what it installed once, just before `return client` (the kit, the view store,
  `on_*` names with their function objects, `_listeners`, `extra_events`) in a module-private `WeakKeyDictionary`
  (values keep their key alive: one record per client for the process; stated, F1-03).
- Equality: one helper compares current state to the record in both directions, by name and object identity, for
  `on_*` and both listener maps (D-71: extra, changed, missing all count; never a list of forms).
- Views: clean only if the view is the kit itself or an exact `PanelCloneView` whose owner is the kit; any other view
  (plain View, another kit's clone, incl. summon's clone of a different `panel_factory()` kit, Out of model 13) is
  reported. Dynamic items: any registered one is reported.
- `setup_hook` runs the proof as its last step (after v2's checks and the registered log) and keeps the result.
- `BotThread.registration_mismatches(*, fresh=False, timeout=2.0) -> list[str] | None`: fresh=False returns a copy of
  the kept result (read once; assigned once, never mutated) or None before setup_hook; fresh=True runs the proof on the
  bot loop via `run_coroutine_threadsafe` (directly if already on the loop thread), fail-closed one-entry lists
  `proof unavailable: timeout` / `proof unavailable: bot loop not running` / `proof unavailable: raised <Type>`, never
  `[]` on failure, never raises; None before setup_hook.
- `gateway.py` is now edited (about 25 added lines; no existing line changed); the HA-1 text saying it is not edited
  is fixed. v2's registration checks (`_require_panelkit`, `_bindable` / `_refuse_dynamic_items`,
  `_start_listening_from_store` -> `_assert_registrable`) run at registration and are separate; HA-2 only reads and
  reports after them and does not replace or weaken any of them.

### Ask rows and mutants -> row / MP / red run (saved under `red-probes/runs/`; sketch `red-probes/proof_sketch.py`, probe `red-probes/test_ha2_probe.py`)
| ask row / mutant | row | MP | red run |
|---|---|---|---|
| clean `[]`; None before setup_hook | J1 | | J1-none_early_empty.txt |
| extra view | J2 | MP29 (owner not compared) | J2-no_view_check.txt, J2-any_clone.txt |
| dynamic item | J3 | | J3-no_dynamic_check.txt |
| extra `on_*` (`on_interaction` set after setup) | J4 | | J4-record_late.txt |
| changed `on_*` (`on_message` swapped) | J5 | MP28 (names only) | J5-names_only.txt |
| missing hub `on_*` | J6 | MP25 | J6-subset.txt |
| extra listener | J7 | | J7-no_listener_check.txt |
| missing listener | J8 | MP25 | J8-subset.txt, J8-no_listener_check.txt |
| clone of the kit built after taps stays clean | J9 | | J9-kit_only.txt (via HA-1's tap path) |
| fresh=True from a non-loop thread sees a later mutation | J10 | | J10-cached_fresh.txt |
| fail closed: timeout / stopped loop / raising proof | J12 | MP27 ([] on timeout) | J12-empty_on_timeout.txt, J12-empty_on_stopped.txt, J12-raise_through.txt, J12-no_proof_guard.txt |
| mutant: subset instead of equality | J6 / J8 | MP25 | J6-subset.txt, J8-subset.txt |
| mutant: caller-thread read (assertion on the loop thread) | J11 | MP26 | J11-caller_thread.txt, J11-block_on_loop.txt |
| mutant: `[]` on timeout | J12[timeout] | MP27 | J12-empty_on_timeout.txt |
| text only (HA-1's reach walker on the result) | J13 | | J13-objects_in_result.txt |
| export | S2 | | build-time red |
Contract run: contract-ha2.txt. HA-2 probe totals: 57 cases, 21 failed (exactly the variant cases, each for its own
row's reason), 36 passed. HA-1 probe totals unchanged: 98 failed / 130 passed.

### Check rounds (whole unit HA-1 + HA-2; every agent general-purpose, model opus, FRESH, told to read agents/gsd-planner.md / agents/gsd-plan-checker.md first)
| round | verdict | revision |
|---|---|---|
| fold | n/a | r4: HA-2 folded (planner) |
| f1 | ISSUES FOUND (0 BLOCKER, 1 WARNING, 6 INFO). R3-01 (finish(view=None) removes the buttons) verified closed by r3; r1-r3 items closed. F1-01 WARNING: summon's clone is owned by `panel_factory()`'s kit, not always the build_client kit | r5: closed F1-01..F1-07 exactly |
| f2 | PASSED (0 BLOCKER, 0 WARNING, 3 INFO); F1-01..07, R3-01, r1-r3 closed | none |
Open INFO (in `PLAN-CHECK.md`): F2-01 size at the ~150 KiB ceiling; F2-02 PJ11 saved with the r4 probe source (re-run
gives the same reason); F2-03 two wording slips (:234-235, :388).

### Seal
GSD gate: plan-open attempt 232afb5cf34de2bd1160d672a12fec99; plan-check-record cycle 1 `issues` (0/1), cycle 2
`passed` (0/0); plan-seal exit 0. Committed seal file:
`.planning/quick/261202-8y5-ha1-tapcontext/.gsd-stage-plan.done.json`, sha256
5da263f93ef2880498dc74d174f410582d107ef09ffbdbf38e762b26958b0a49 (head_sha 35f1b23, plan digest 9e1ca40e..., check cycle 2
passed). Read before commit: no credential, no host path. `.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*`.

### Script outputs (orchestrator re-run at r5; full outputs in check-inputs.txt)
- `anchor-sweep.sh` plan mode: exit 0, `# 126 sed rows, 0 failing; mode: plan (base 15d2c8451 + v2 mandated lines + HA-1 mandated lines)`; `--build`: exit 1, 116 of 126 failing (by design).
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 47 red row(s), 6 guard row(s) selected, 0 failing`; all rows: exit 1, 73 failing
  (build files absent, by design).
- Pre-fold baseline at aece478: 89 rows / 9 files / selftest clean / 28 red + 5 guard, all exit 0.

### S-489 grep
`grep -rniE "bypass|rogue|hostile|attack|exploit|malicious|leak"` over the task dir excluding BRIEF*, CHECKER-BRIEF*
and PLAN-CHECK* (which quote the rule itself): 0 hits.

### Size and hours (whole unit; estimates from the plan's Sizing)
About 2,110 changed lines (HA-1 1,510 + HA-2 600: registration.py ~200, gateway.py ~25,
tests/test_registration_proof.py ~330, __init__ 3, CHANGELOG 9, EXTENSION-GUIDE 35). Build 9.5-10.5 agent-hours (HA-2
adds ~2.5 h); review: one code-review round after Task 2 (~1.5-2 h); the plan is sealed, so no further plan-check
round is required unless a later fold reopens it. Rows: 39 red-first build rows + V40, 29 MPs, 4 guards.

### Deviations
1. Two optional extras by the planner beyond the ask: MP28 (names only) and MP29 (clone owner); fresh=True on the
   loop's own thread runs the proof directly; an unfillable record reports "unreadable" instead of raising.
2. Plan is 153,598 bytes, at the brief's ~150 KB ceiling only in KiB (F2-01, INFO).
3. Briefs `BRIEF-HA2.md` and `CHECKER-BRIEF-HA2.md` are committed in the task dir. The gate's lock and check files
   stay uncommitted (excluded).
4. Release stays 0.5.0 (HA1-Q1); HA-2 rides the same tag and repin. Tag/repin/deploy stay human-gated.

### Questions
0 new owner-level questions (a "HA-2 fold" section saying so is appended to `.planning/cloud/QUESTIONS-hub-ha1.md`).

### gitleaks
gitleaks 8.30.1 came from the official GitHub release tarball (linux x64), sha256 OK against
`gitleaks_8.30.1_checksums.txt`; `gitleaks version` -> 8.30.1 before the fold work. `gitleaks detect --source .
--log-opts=aece47858d398ba6f02642d6cf3864b4ed80ae2f..HEAD` at the seal commit 7b1a232f38516a70c77c883e5aff8f2f5ed59b6d: 5 commits scanned, `no leaks found` (exit 0); re-run on the final commit before the push. A checker's scratch id list (`261202-8y5-PLAN.md.ids`, untracked) was moved out of the task dir, not committed.

### Wall time
Start 2026-12-02T13:03:21Z; seal 13:51:25Z; push time is the final commit's timestamp (~50 min).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r4 (fold) | opus | 336,826 | 83 | 22.2 min |
| checker f1 | opus | 193,337 | 46 | 7.0 min |
| planner r5 | opus | 220,867 | 73 | 10.6 min |
| checker f2 | opus | 167,536 | 27 | 4.6 min |
| total | | 918,566 | 229 | |

## Pre-check B1 fold

Scheduled step: one planner revision (r6) for the §B pre-check's B1 (rig-triager; lead ruling T-6448: CLOSE it), plus
Q2, Q1 and the non-gating OOM10 / `fresh=` notes; plan scripts; ONE fresh plan-checker round; re-seal only if clean.
Plan only: no library code, no tests under `tests/`.

### Result
PARTIAL. r6 closes the `__weakref__` channel and Q2/Q1/OOM10 are verified by the checker, but check round b1 is
ISSUES FOUND (1 BLOCKER, 0 WARNING, 3 INFO). The BLOCKER is new in r6: `_run_tap`'s close pops by re-reading the
app-writable `_token` slot. Not sealed and not forced; the GSD attempt was recorded `issues` and aborted. Open items
are in `PLAN-CHECK.md` and `PLAN-CHECK-b1.md`.

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from 25b77ea: briefs 861c4a8 (BRIEF-B1.md,
  CHECKER-BRIEF-B1.md); r6 4ac5f84; the check, this report and the seal-file deletion are in the next commit (the pushed
  HEAD, `git log -1 origin/cloud/hub-ha1-tapcontext`).
- yahir-gsd: origin/personal 53c263832 (`npm ci` + `npm run build:lib` local only). yahir-rig: b3de07a (read-only;
  `precheck-redruns.py` only).

### Items -> where held, red run (plan line numbers at 4ac5f84)
| item | held in | red run (saved under red-probes/runs/; first failure line) |
|---|---|---|
| B1: `__weakref__` reach channel | Public surface :101 (`__slots__ = ("_user_id", "_message_id", "_token")`, no `__weakref__`); Private state :157-173 (`_TAP_STATE: dict[int, _TapState]`, `_TAP_TOKENS = itertools.count(1)`, `_state_of`); the :161-162 claim rewritten (the dict is reachable only through module globals; the token is an int that reaches nothing); walker included edges :272-275; Out of model 2 :709; anchors N-3 :812, N-11 :820, N-120..N-122 :922-924 | sketch variant `weak_key` (PR6c, :559) -> `R6-weak_key.txt`: `AssertionError: R6: a discord object reached app code through the TapContext or on_tap's arguments: ['on_tap.args[0].__weakref__.__callback__.__defaults__[0].().data[value].interaction -> FakeInteraction', 'on_tap.args[0].__weakref__.__callback__.__defaults__[0].().data[value].kit -> PanelKit']` |
| B1: walker follows `__weakref__`, `getweakrefs`, a weakref's `__callback__` (-> `__defaults__`/closure, referent) | `red-probes/ha1_harness.py` (`_slot_names` skips only `__dict__`); G2 claim :698 | plant G2 on the r5 walker (PG2b, :561) -> `G2-r5_walker.txt`: `AssertionError: G2: the walk does not follow ['WeakKeyDictionary key (__weakref__ slot)', 'WeakKeyDictionary key (getweakrefs)', 'weakref callback']`; green on the r6 walker |
| B1: MP reverting the fix | MP30 (:692): slot back + tap as the WeakKeyDictionary key -> R6 red | build-time row (not run at plan time; PR6c is its sketch analogue) |
| Q2: macro cells | every red-run / guard / marker cell literal (131 rows, via the new `expand-cells.py`); `redruns.sh` runs exactly the cell's text; `selftest.sh` plants a leftover `{PRUNS}` cell (caught); all probe runs re-saved from their literal cells | room checker before: exit 1, 47 rows `no saved file at {PRUNS}/...`; after: exit 0 |
| Q1: labels' `selection` | PICK: added to the channel entry set with a row (R6 extended, not Out of model): channel list :285, clause map :327, `SlotLabels` :99; extra MP31 (:693) | sketch variant `labels_gets_kit` (PR6d, :560) -> `R6-labels_gets_kit.txt`: `AssertionError: R6: a discord object reached app code through labels' arguments: ['labels.args[0].kit -> PanelKit']` |
| OOM10 in-place handler | PICK: named in Out of model 10 (:741): a handler mutated in place (`__code__` / closure cells / defaults swapped) keeps its identity, the proof returns `[]` | no row (named) |
| `fresh=` non-bool | PICK: named in Out of model 10 (:741): read as `fresh is True`; the method never raises (the ask), so no TypeError; any other value returns the kept result | no row (named) |

### Script outputs (orchestrator re-run at 4ac5f84; the planner's full outputs are in check-inputs.txt)
- `anchor-sweep.sh` plan mode: exit 0, `# 129 sed rows, 0 failing; mode: plan (base 15d2c8451 + v2 mandated lines + HA-1 mandated lines)`; `--build`: exit 1, `# 129 sed rows, 119 failing` (by design).
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 50 red row(s), 6 guard row(s) selected, 0 failing`; all rows: exit 1, 75 failing (build files absent, by design).
- Room checker `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`:
  at 25b77ea (as committed) exit 1, `{"q2": [<47 rows, each "no saved file at {PRUNS}/<file>">], "rows": 116, "build": 69}`;
  at r6 exit 0, `{"q2": [], "rows": 121, "build": 71}`.
- Probe totals: HA-1 231 cases (101 failed = exactly the variant cases + G2's `r5_walker`, 130 passed); HA-2 57 (21/36), unchanged.
- S-489 grep (`bypass|rogue|hostile|attack|exploit|malicious|leak`, task dir excluding BRIEF*, CHECKER-BRIEF*, PLAN-CHECK*, which quote the rule): 0 hits.

### Check round b1 (fresh, general-purpose, model opus, read agents/gsd-plan-checker.md first)
VERDICT: ISSUES FOUND (1 BLOCKER, 0 WARNING, 3 INFO) (`PLAN-CHECK-b1.md`).
- B1F-01 BLOCKER: `_run_tap`'s `finally: _TAP_STATE.pop(tap._token, None)` (Design :151, N-122 :950, sketch
  tap_sketch.py:166) re-reads `_token`, which app code can write. Reproduced on the contract sketch: (1) an unhashable
  `_token` makes the pop raise in the hub frame, and that exception's traceback reaches FakeInteraction / `_SlotButton`
  / PanelKit (R9 channel); (2) `_token = 0` before return, then restored, leaves the tap open (a later `ack` edits; H9
  red; the entry stays for the process). r5 popped by the tap object, so r6 introduced it. Fix for the next fold:
  read `token = tap._token` once in `_run_tap` before awaiting on_tap and pop by that int; N-122 + Design; an H9 case
  `token-rewritten` with a red sketch variant, saved; an MP; totals. (Orchestrator confirmed the pop line in plan :151,
  :950 and the sketch :166.)
- B1F-02 INFO: MP30 / MP31 rows have no own reason pattern (add `__weakref__\.__callback__` / `labels' arguments`).
- B1F-03 INFO: sketch `ack`/`finish` keyword defaults vs the plan's no-default N-4/N-5.
- B1F-04 INFO: plan size 179,339 bytes.
Verified closed by the checker: B1's `__weakref__` (from on_tap and labels: `getweakrefs(tap) == []`, `tap.__weakref__`
AttributeError, slots/methods hold ints only, contextvars clean, walker finds nothing), the walker/plant/PR6c/MP30, Q2
(room checker exit 0, headers equal cells), Q1, OOM10, nothing else changed (macro expansion undone, the r6 diff
touches only the fold items, totals, Sizing, scripts section, revision log).

### Seal
NOT sealed. GSD gate: plan-open attempt 58ca2902231f671a0746ed01871bc2f8 (removed the r5 seal), plan-check-record
cycle 1 finished `issues` (1/0), plan-abort with that reason; plan-seal not run. The r5 seal file
`.planning/quick/261202-8y5-ha1-tapcontext/.gsd-stage-plan.done.json` (sha256
5da263f93ef2880498dc74d174f410582d107ef09ffbdbf38e762b26958b0a49, digest of the r5 plan) is DELETED in this commit:
its digest no longer matches r6, so keeping it would claim a seal that does not hold. No new seal path / sha256.
`.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*` (the stale seal path that was there is removed); the
gate's `.gsd-stage-plan.open.json` stays uncommitted.

### Plan size and hours
`261202-8y5-PLAN.md`: 1,194 lines, 179,339 bytes (r5: 1,147 / 153,598; ~16.8 KB is the Q2 macro expansion, ~9 KB new
r6 content), sha256 423b68ab2b40ac56442774e58223fac9edc215aaf976a564c0ffa12b92ffda16. About 2,145 changed lines
(HA-1 1,545); build 9.75-10.75 agent-hours (r6 +0.25 h); one more fold + check round for B1F-01 (~0.5 h planner,
~0.1 h checker) before seal; one code-review round after Task 2 (~1.5-2 h). Rows: 75 build-table rows, 31 MPs;
probe red runs HA-1 31, HA-2 19.

### Deviations
1. Planner extras beyond the ruling: MP31 (mutation proof for Q1), `_state_of`'s exact-type check, weakref proxies as
   an excluded leaf (named in the walk and Out of model 2), Out of model 2 saying the token is not a secret; R6's
   on_tap now also acks.
2. The venv's CPython is 3.13.18 (the pre-check names 3.13.13); `weakref.py:369` is the same `remove(k, selfref=ref(self))` line.
3. Plan size grew past the earlier ~150 KB ceiling (accepted by BRIEF-B1 for the Q2 expansion).

### gitleaks
gitleaks 8.30.1 from the official GitHub release tarball (linux x64), sha256 OK against `gitleaks_8.30.1_checksums.txt`;
`gitleaks version` -> 8.30.1 before the fold work. `gitleaks detect --source . --log-opts=25b77ea..HEAD`: no leaks
before the pushes of 861c4a8 and 4ac5f84; re-run on the report commit before its push: 3 commits scanned, `no leaks found` (exit 0).

### Wall time
Start 2026-12-02T15:24:42Z; check done 15:46:43Z; push time is the final commit's timestamp (~25 min).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r6 | opus | 259,719 | 62 | 13.2 min |
| checker b1 | opus | 168,050 | 39 | 5.5 min |
| total | | 427,769 | 101 | |

## B1F-01 fold

Scheduled step: one planner revision (r7) for check round b1's B1F-01 BLOCKER and its three INFOs (B1F-02..04); plan
scripts; ONE fresh plan-checker round (b2); re-seal only if clean. Plan only: no library code, no tests under `tests/`.

### Result
PARTIAL. r7 closes B1F-01..04 (verified by the b2 checker), but round b2 is ISSUES FOUND (0 BLOCKER, 1 WARNING,
1 INFO). The WARNING (B2-01) is pre-existing since r6, not introduced by r7: `_state_of` reads `tap._token` with no
guard for an unset slot. Not sealed, not forced. Open items are in `PLAN-CHECK.md` and `PLAN-CHECK-b2.md`.

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from 0d24479: briefs 9284fea (BRIEF-B1F.md,
  CHECKER-BRIEF-B1F.md); r7 3a42787; checker brief diff fix c1ac5c7; check b2 + this report in the next commit (the
  pushed HEAD).
- yahir-gsd: origin/personal 53c263832 (`npm ci` + `npm run build:lib` local only). yahir-rig: read-only,
  `precheck-redruns.py` only.

### Items -> where held, red run (plan lines at 3a42787)
| item | held in | red run |
|---|---|---|
| B1F-01: `_run_tap` pops by the token read once | truths :34; Design :151-152, Private state :160-167; frames (1) :304 (`_run_tap` locals `['index','on_tap','tap','token']`, frames-contract.txt re-saved); clause map :332 (new row -> H9 / MP32 / PH9b); N-17 note; N-122 now `/^ *_TAP_STATE\.pop(token, None)$/`; new N-123 (`token = tap._token  # read once, before on_tap runs; ...`) in Mandated; Task 2 (MP1-MP32, checklist `_run_tap` (N-17, N-123, N-122)); T-HA1-04 cites MP32; revision log :1210 | probe H9 case `token-rewritten` ((a) app `_token` whose `__hash__`/`__eq__` raise and are recorded -> harness walk of what the app recorded; (b) `0` then restored -> late ack refused "this tap is closed", no fake call, no entry left); sketch variant `pop_by_slot`; row PH9b :578 -> `red-probes/runs/H9-pop_by_slot.txt`: `H9: closing the tap ran a method of the value on_tap wrote to _token, and a discord object reached app code through its exception: ['e.__traceback__[0:_scheduled_task].f_locals[interaction] -> FakeInteraction', '...[item] -> _SlotButton', '...[self] -> PanelKit']`; variant (b) alone also red on `pop_by_slot` (late edit_message, 1 entry left; planner and checker scratch runs) |
| B1F-01: MP reverting the fix | MP32 :700: `_TAP_STATE.pop(tap._token, None)` -> rows `H9[token-rewritten]` reason `H9: closing the tap ran a method of the value on_tap wrote to _token` | build-time row (PH9b is its sketch analogue) |
| B1F-02: MP30 / MP31 own reasons | MP30 :698 reason `__weakref__\.__callback__`; MP31 :699 reason `through labels\x27 arguments`; `redruns.sh` now requires each MP marker's own reason to match an `E` line of a FAILED section of its rows (pins MP9, MP14, MP30-MP32); `selftest.sh` plants a case for the rule (caught) | MP30 pattern matches PR6c not PR6; MP32 pattern matches PH9b not PH9 (saved runs) |
| B1F-03: sketch `ack`/`finish` no defaults | `tap_sketch.py` matches N-4/N-5; all 37 HA-1 probe runs and frames-contract.txt re-saved; every row's failure text still equals its saved first `E` line | n/a |
| B1F-04: size | 183,324 bytes (<= 185,000); only fold text touched | n/a |

### Other `tap._token` read sites checked (sketch tap_sketch.py at 3a42787; plan N-121 / Private state)
- `_open_tap` (:426-427): writes `next(_TAP_TOKENS)` and reads it back in the same hub frame, no app code between, on
  the hub's own exact TapContext: safe.
- `_state_of` (:154-162): `type(tap) is TapContext`, slot read via the class's member descriptor (C, no app code),
  `type(token) is int`, `dict.get`: a rewritten value -> None -> "closed" TapError; no app method runs, no state left.
  `_attempt` / `_order_refusal` reach the token only through it. BUT b2 found B2-01 here: an UNSET slot raises
  `AttributeError` (see below). No reach, no app code, no state; a contract-text mismatch (WARNING), left open.
- `_run_tap` (:439): fixed (B1F-01). `no_run_tap` variant (:477): same fix.
- labels (`_render`) and the button callback do not read `_token`.

### Script outputs (orchestrator re-run at r7 working tree = 3a42787)
- `anchor-sweep.sh` plan mode: exit 0, `# 130 sed rows, 0 failing; mode: plan (...)`; `--build`: exit 1, `# 130 sed rows, 120 failing` (by design).
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 51 red row(s), 6 guard row(s) selected, 0 failing`; all rows exit 1, 76 failing (build files absent, by design).
- Room checker `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`: exit 0, `{"q2": [], "rows": 123, "build": 72}`.
- Probe totals: HA-1 235 cases (103 failed = variant cases, 132 passed), 32 HA-1 red runs; HA-2 57 (21/36) unchanged. Unit: 32 MPs, 76 build-table rows; anchors 130 (109 new), Mandated 110.
- S-489 grep (`bypass|rogue|hostile|attack|exploit|malicious|leak`, task dir excluding BRIEF*, CHECKER-BRIEF*, PLAN-CHECK*): 0 hits.

### Check round b2 (fresh, general-purpose, model opus, read agents/gsd-plan-checker.md first; not the b1 checker)
VERDICT: ISSUES FOUND (0 BLOCKER, 1 WARNING, 1 INFO) (`PLAN-CHECK-b2.md`).
- B2-01 WARNING (pre-existing since r6): `_state_of` (sketch :160, N-121, Private state :165-167) reads `tap._token`
  unguarded; `del tap._token` in on_tap or `object.__new__(TapContext)` -> `ack`/`finish`/`reply_ephemeral` raise
  `AttributeError` instead of the one text-only `TapError` (truth :35; Out of model 2 :717-719). Probed on contract: no
  walker hit, no fake call, no state left. Fix: `try/except AttributeError: return None` (or `getattr(tap, "_token",
  None)`); case `token-deleted` (del + `__new__`), sketch variant + saved red run, probe row, MP; correct the r7 log's
  "`_state_of` ... no change"; totals.
- B2-02 INFO: `token-rewritten` runs both variants in one case; PH9b/MP32 show only (a); both verified separately.
  Optional split.
- Verified closed: B1F-01 (all plan sites + every other read), PH9b re-run equal to saved (timestamps aside), B1F-02
  (patterns match their own runs; redruns.sh enforces; selftest plant caught), B1F-03, B1F-04, totals, scripts, S-489.

### Seal
NOT sealed. GSD gate: plan-open attempt 3d1aae211874fc62a950ad853948cf1f (no prior seal to remove), plan-check-record
cycle 1 begin/finish `issues` (0 blockers, 1 warning), plan-abort with reason "check round b2: 0 BLOCKER, 1 WARNING
(B2-01 ...); not forced"; plan-seal not run, so there is no `.gsd-stage-plan.done.json` to commit (no seal path /
sha256). `.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*`; the gate's open record was removed by the abort.

### Plan size and hours
`261202-8y5-PLAN.md`: 1,213 lines, 183,324 bytes (r6: 1,194 / 179,339), sha256
20293b99d7b979bf91cde7c591fbb1157962eac72bf5a717a8049ed4f4a4cbd6. About 2,180 changed lines; build 10-11 agent-hours
(r7 +0.25 h). Next: one fold + check round for B2-01 (~0.4 h planner, ~0.1 h checker) before seal; one code-review
round after Task 2 (~1.5-2 h).

### Deviations
1. Planner extra: `redruns.sh` rule pinning every MP marker's own `reason` (needed for B1F-02's patterns to pin
   anything); it also tightens MP9/MP14, unconfirmable until build files exist.
2. The checker brief first pointed at `git diff HEAD` (uncommitted); after the r7 commit it was corrected to
   `git diff 0d24479 3a42787` (c1ac5c7) before the checker ran.

### gitleaks
gitleaks 8.30.1 from the official GitHub release tarball (linux x64), sha256 OK against `gitleaks_8.30.1_checksums.txt`;
`gitleaks version` -> 8.30.1 before the fold work. `gitleaks detect --source . --log-opts=0d24479..HEAD`: no leaks
before the pushes of 9284fea and c1ac5c7; re-run on the report commit before its push: 4 commits scanned, `no leaks found` (exit 0).

### Wall time
Start 2026-12-02T16:02:56Z; check b2 done ~16:18Z; push time is the final commit's timestamp (~18 min).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r7 | opus | 207,555 | 55 | 9.3 min |
| checker b2 | opus | 100,422 | 25 | 3.8 min |
| total | | 307,977 | 80 | |

## B2-01 fold

Scheduled step: one planner revision (r8) for check round b2's B2-01 WARNING and B2-02 INFO, plus an entry-point
sweep; plan scripts; ONE fresh plan-checker round (b3); re-seal if clean. Plan only: no library code, no tests under
`tests/`.

### Result
DONE. r8 (4b7256e) closes B2-01 and B2-02; the sweep found two gaps (both the B2-01 shape: an unset `_token` slot) and
r8 closes them. Round b3 PASSED (0 BLOCKER, 0 WARNING, 3 INFO), so the T-6448 pre-ruling path (naming-only edit) was
not needed. Plan sealed through the GSD gate; seal file committed.

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from 52eca2e: briefs 1e4baa9 (BRIEF-B2.md,
  CHECKER-BRIEF-B2.md); r8 4b7256e; check b3 + seal + this report in the next commit (the pushed HEAD).
- yahir-gsd: origin/personal 53c263832 (`npm ci` + `npm run build:lib` local only). yahir-rig: read-only,
  `precheck-redruns.py` only.

### Items -> where held, red run (plan lines at 4b7256e)
| item | held in | red run |
|---|---|---|
| B2-01: `_state_of` reads `token = getattr(tap, "_token", None)`; exact-type, `type(token) is int` and `dict.get` guards unchanged | Public surface :101 (an `object.__new__` TapContext raises the closed TapError); Design "Private state" :163-166; clause map :333; Out of model 2 :719-726; anchor-map text :804; new N-124 :939 + Mandated line under `def _state_of`; Task 2 (`_state_of (N-121, N-124 ...)`, MP1-MP33, N-120..N-124); T-HA1-04; revision log r7 row corrected ("`_state_of` ... no change" was wrong) and r8 section :1209-1215 | probe H9 case `token-deleted` (`del tap._token` in on_tap, calls in and after on_tap, unbound calls on `object.__new__(TapContext)`: 9 calls, each `TapError: TapContext.<op>: this tap is closed (on_tap returned); nothing was sent.`, no fake call, no entry left); green on `contract`; sketch variant `state_unguarded`; row PH9d :581 -> `red-probes/runs/H9-state_unguarded.txt`, first failure `H9: a method of a TapContext with no _token raised ['AttributeError'], not the closed TapError (9 of 9 calls)` (exit 1; b3 re-run equal) |
| B2-01: MP | MP33 :704: `_state_of` reads `token = tap._token` (no default) -> rows `H9[token-deleted]`, reason `H9: a method of a TapContext with no _token raised` | build-time row (PH9d is its sketch analogue) |
| B2-02: split `token-rewritten` | cases `token-rewritten-unhashable` / `token-rewritten-restored`; PH9b :579 (`-k ... pop_by_slot and unhashable`) re-saved `H9-pop_by_slot.txt` (first failure unchanged: `H9: closing the tap ran a method of the value on_tap wrote to _token, and a discord object reached app code through its exception: [...]`); new PH9c :580 -> `H9-pop_by_slot-restored.txt`, first failure `H9: a TapContext used after on_tap returned still edited the message (case token-rewritten-restored)`; MP32 :703 rows both variants, each with its own reason | PH9b, PH9c (b3 re-runs equal to saved) |
| side effect | PH9 (`keep_state`) gains a second reason `H9: on_tap returned but the tap\x27s entry was left` (new cases fail there); its quoted text now names `(case kept)`; PC 100 -> 102 contract cases; all 39 HA-1 probe runs re-saved (probe line numbers moved), each row's quoted text equals its saved first `E` line | |
| size | 184,647 bytes (<= 185,000); to fit, the r5/r6/r7 revision-log tables became short prose citing 8e3481b / 4ac5f84 / 3a42787 and Design :171 / script notes :1166-1173 were shortened (b3 INFO B3-02: no clause, row, MP, cell or run lost) | |

### Entry-point sweep (planner probe `red-probes/sweep_probe.py`, saved `red-probes/runs/sweep-contract.txt`: 12 cells, exit 0 on `contract`; its two unset-slot cells fail on `state_unguarded`; b3 re-ran it equal)
| entry point x app action | result on contract | status |
|---|---|---|
| ack/finish/reply_ephemeral x `_token` set to an unhashable value | closed TapError x3, no app method run | row H9 `token-rewritten-unhashable` (PH9b, MP32) |
| same x an int subclass carrying the live token | closed TapError x3 (`type(token) is int`), no app method run | probed; no gap |
| same x another int never issued (incl. 0 of an app-built TapContext) | closed TapError x3 | Public surface :101; no gap |
| same x another open tap's live token | acts on that tap (still returns None or raises TapError) | named in Out of model 2 |
| same x `0` then the live token restored | closed TapError | row H9 `token-rewritten-restored` (PH9c, MP32) |
| same x `del tap._token` | was AttributeError, now closed TapError | GAP fixed here (H9 `token-deleted`, PH9d, MP33) |
| same, unbound x `object.__new__(TapContext)` (slot never set) | was AttributeError, now closed TapError | GAP fixed here (same row) |
| same x a subclass instance (`class Sub(TapContext): __slots__ = ()`, live token; `@typing.final` is static only) | closed TapError (exact-type guard) | probed; no gap |
| same x `tap.__class__ = Sub` | closed TapError | probed; no gap |
| same, unbound x a non-TapContext object (SimpleNamespace with the live token) | closed TapError | probed; no gap |
| same x a same-layout object whose `__class__` is set to TapContext | acts on the tap its token names | named (Out of model 2, r8 sentence) |
| `user_id` / `message_id` x `_user_id` / `_message_id` rewritten | return the app's own values | named (Out of model 2) |
| `user_id` / `message_id` x slot deleted / never set | AttributeError; no hub state, no discord object; not one of the three methods (the one-TapError rule covers the methods) | named (Out of model 2) |
| `_run_tap` | reads `_token` before any app code; closes by that local int | rows H9 (every case: no entry left), MP32 |
| `_surface` / `_attempt` / `_order_refusal` | reach the tap only through `_state_of` | covered by the method cells |
| `labels` (its arguments) | gets no TapContext (SelectedContext only; R6 walks it); the render reads no tap | R6 / PR6d |
| `_open_tap` | writes and reads back with no app code between | no gap |

### Script outputs (orchestrator re-run at r8 = 4b7256e; full outputs in check-inputs.txt)
- `anchor-sweep.sh` plan mode: exit 0, `# 131 sed rows, 0 failing; mode: plan (base 15d2c8451 + v2 mandated lines + HA-1 mandated lines)`; `--build`: exit 1, `# 131 sed rows, 121 failing; mode: --build (real files)` (by design).
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 53 red row(s), 6 guard row(s) selected, 0 failing`; all rows exit 1, 77 failing (build files absent, by design).
- Room checker `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`: exit 0, `{"q2": [], "rows": 126, "build": 73}`.
- New red runs on the sketch: PH9d `state_unguarded` exit 1 (first failure above); PH9c `pop_by_slot` restored exit 1; PH9b re-saved exit 1. MP33 / MP32 are build-time rows (reasons matched against the sketch runs by `redruns.sh`).
- Probe totals: HA-1 245 cases (137 passed, 108 failed = variant cases), PC 102 contract cases, 34 HA-1 red runs + 5 guard runs; HA-2 57 (21/36) unchanged. Unit: 33 MPs, 77 build-table rows; anchors 131 (110 new), Mandated 111.
- S-489 grep (`bypass|rogue|hostile|attack|exploit|malicious|leak`, task dir excluding BRIEF*, CHECKER-BRIEF*, PLAN-CHECK*): 0 hits.

### Check round b3 (fresh, general-purpose, model opus, read agents/gsd-plan-checker.md first; not the b1/b2 checker)
VERDICT: PASSED (0 BLOCKER, 0 WARNING, 3 INFO) (`PLAN-CHECK-b3.md`). B2-01 and B2-02 verified closed (contract
probe of `del` + `__new__`, PH9b/PH9c/PH9d and the sweep re-run equal to saved, totals and scripts re-run).
- B3-01 INFO: no row pins `_state_of`'s order (exact-type check before the slot read); a read-first reorder lets an app
  `__getattr__` run on an unbound call yet stays green (pre-existing since r6). Optional cell `unbound-getattr` + MP.
- B3-02 INFO: text outside the fold condensed for size (revision-log tables, Design :171, script notes); nothing lost.
- B3-03 INFO: the H9 `token-deleted` build case does not walk its nine TapErrors (sweep shows `hits=[]` at plan time).
The T-6448 pre-ruling path was not taken (no WARNING/BLOCKER).

### Seal
SEALED. GSD gate: plan-open attempt 17bd2445555556a5c9d5cfc25b2258c4 (no prior seal to remove), plan-check-record
cycle 1 begin (over 4b7256e's plan) / finish `passed` (0 blockers, 0 warnings), plan-seal `--exit-kind plan-phase`
exit 0 (`check: {outcome: checked, cycle: 1, verdict: passed}`). Committed seal file:
`.planning/quick/261202-8y5-ha1-tapcontext/.gsd-stage-plan.done.json`, sha256
f20b7c08609b2f7e074aa45099f549e9e430b27556721c462b536168bf2398c5 (head_sha 4b7256e, plan digest bd33b26d...).
Read before commit: stage/phase/exit kind, head sha, timestamps, plan digest, review/check outcomes; no credential,
no host path. `.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*`.

### Plan size and hours
`261202-8y5-PLAN.md`: 1,215 lines, 184,647 bytes (r7: 1,213 / 183,324), sha256
bd33b26d2b380520a6ab428695efa96fabcf9b87970a41ce5f5809ff170b3d7c. About 2,210 changed lines; build 10-11
agent-hours (r8 +0.2 h); one code-review round after Task 2 (~1.5-2 h).

### Deviations
1. The planner condensed revision-log tables and two passages outside the fold to stay under 185,000 bytes (B3-02,
   INFO; content kept in the cited commits).
2. The planner's first `uv run --frozen` created the gitignored hub `.venv` and fetched the locked wheels through the
   proxy (needed to run the cells as written; outside the task dir, not committed).
3. Probe properties `user_id` / `message_id` on an unset slot raise AttributeError; the planner named this in Out of
   model 2 rather than guarding (the one-TapError truth covers the three methods). b3 did not flag it.

### gitleaks
gitleaks 8.30.1 from the official GitHub release tarball (linux x64), sha256 551f6fc8... OK against
`gitleaks_8.30.1_checksums.txt`; `gitleaks version` -> 8.30.1 before the fold work. `gitleaks detect --source . --log-opts=52eca2e..HEAD` before the push: on the seal/report commit 3 commits scanned, `no leaks found` (exit 0); re-run after this line was added: see the push (a finding would have stopped it).

### Wall time
Start 2026-12-02T16:32Z; r8 committed 16:47Z; b3 done and sealed 16:52Z; push time is the final commit's timestamp
(~22 min).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r8 | opus | 253,482 | 66 | 12.5 min |
| checker b3 | opus | 110,070 | 34 | 4.1 min |
| total | | 363,552 | 100 | |

## r1 review fold

Scheduled step: one planner revision (r9) folding host plan-review round 1 over the r8 seal: codex RV-003427 PASS
(F1-F3 follow-ups) and claude RV-003429 FAIL (F1 blocks, F2-F6 follow-ups, F7 info). F1 is taken in the narrow shape
ruled in D-2834 (Q-752 = 1). After r9: the plan scripts, ONE fresh plan-checker round (c1), and a re-seal only if c1 is
clean. Plan only: no library code, no tests under `tests/`. Verdicts copied verbatim in the task dir's `REVIEW-r1.md`.
Briefs: `BRIEF-R1.md` and `CHECKER-BRIEF-R1.md`.

### Result
PARTIAL. r9 holds every finding, the scripts pass, and c1 confirms F1 and all follow-ups held. But c1 found **C1-01, a
BLOCKER in the F1 class**: a hub step past the TapError boundary (`_detach`) can stop early on an app-controlled value.
As the step rules say, it is recorded, not fixed and not sealed, and it goes back to the lead. No second planner round.

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from e349102:
  - 4b90134: `REVIEW-r1.md` and `BRIEF-R1.md`
  - b500004: `CHECKER-BRIEF-R1.md`
  - ecb2169: r9
  - the next commit, which is the pushed HEAD: `PLAN-CHECK-c1.md`, the deletion of the stale r8 seal, and this report.
- yahir-gsd: origin/personal (`npm ci` + `npm run build:lib` were local only).
- yahir-rig: read-only; only `precheck-redruns.py` was used.

### C1-01 (BLOCKER, F1 class; c1's words condensed; full text in `PLAN-CHECK-c1.md`)
- **Where:** `_detach` (Design :195-201, sketch `tap_sketch.py:344-364`).
- **What fails:** `_detach` runs one `try` that walks the frames first and cuts `__traceback__`, `__cause__` and
  `__context__` only afterwards. `_is_hub_frame` runs `dict.get(frame.f_globals, "__name__")` on the app's frame. If
  the app's globals hold a key whose hash equals `hash("__name__")` and whose `__eq__` raises, that read raises.
  `_detach`'s `except` swallows it and the three cuts never run.
- **Effect:** an exception a kit input recorded still reaches `_attempt`'s `state.interaction` and `state.kit`. The
  app still gets the one fallback TapError, but R10's "no discord object from any recorded object" fails.
- **Evidence:** c1's probe `/tmp/c1probe/probe_detach.py` gives `tb reset: [False]` and these walker hits:
  - `recorded[0].__traceback__.tb_frame.f_locals[state].interaction -> FakeInteraction`
  - `... f_locals[state].kit -> PanelKit`

  The control, where `__eq__` returns False, is clean.
- **c1's suggested fix (tested by c1 on a /tmp copy only):** cut the three links first, through `BaseException`'s
  descriptors, then walk the saved tb under a separate `try`. The probe is then clean, `-k contract` gives 153 passed,
  and the full probe gives 152 failed / 239 passed, the same as the saved totals. It also needs an R10 case, a sketch
  variant saved red, an MP, a boundary_probe cell, and a reworded Design sentence ("never raises" -> cut first).
- **Repeat class:** this is the fourth round in a row to find a tap-path step that does not hold past the boundary on
  an app-controlled value (B1F-01, B2-01, RV-003429 F1, C1-01). r9's boundary sweep listed `_detach` as "own try
  (existing)" and probed only a `__del__` that raises. That cell missed the frame check.

### Findings -> where held in r9 (plan lines at ecb2169) and red run
| finding | held in | red run (saved under red-probes/runs/; first failure) |
|---|---|---|
| RV-003429 F1 (D-2834) | `_attempt`: `_detach(exc)` first, then text under its own `try/except Exception` -> `_fallback` (`TapContext.<op> failed: <Name>`, name cut to 100, bare `TapContext.<op> failed` if even that fails); truth :33, key link :50, Design :189 (`_describe` "it can raise") and Runtime guarantee :217, clause map :333, Task 2 :501, N-65 :912, N-125/N-126 :965-966, Mandated :974; every "cannot raise" claim on `_describe` dropped; rows R10 `int-arg-over-limit`, R9 `describe-int-over-limit`; MP34 :716 | PR9d :590 `R9-describe_unguarded.txt`: `R9: the failure app code caught is not exactly TapError: ['ValueError']`; PR10c :595 `R10-describe_unguarded.txt`: `R10: the ack's failure is ['ValueError: Exceeds the limit (4300 digits) for integer string conversion; ...'], not ['TapError: TapContext.ack failed: LookupError']` |
| boundary sweep gap (log calls) | every slots.py log through `_quiet_log` (N-127/N-128); `_run_tap` logs the class name only, no `exc_info`; R7 `log-raises`; MP43 :725 | PR7b :570 `R7-log_unguarded.txt`: `R7: a discord object reached app code through the traceback of the exception _run_tap's log raised: [...]` |
| RV-003429 F2 | J1 `refused-setup` (stopped kit + plain View; both calls return None); HA-2 Design :421; MP35 (move `_keep_proof` first) | PJ1b :600 `J1-keep_first.txt`: `J1: a refused setup_hook kept a result: [('ValueError', [], []), ('TypeError', [], [])]` |
| RV-003429 F3 | `state.clone` set only on ack and `"clone"` (N-129, Public surface :103); H2 `after-finish-none`; MP36 | PH2b :574 `H2-clone_any_finish.txt`: `H2: finish(view='clone') did not rebind the ack's clone (after-finish-none: it bound one with 0 item(s), the ack's has 2)` |
| RV-003429 F4 | named in Out of model 9 (:775) rather than reported (such a class overrides the item protocol, so any report reads through the same override); claim narrowed :401, N-82 :935 | boundary cell `item-defines-_view` (the subclass's `_view` runs) |
| RV-003427 F1 + RV-003429 F5 | `CASES` 11 -> 20 (Design :237): `_bindable` refused at S7/S8/S9, NotFound on both reply calls, `disabled` not exact bool, embed non-str key, embed value outside plain JSON, depth 33; H4 pins each prefix and no Discord call; H8 `message-none` / `user-none` (N-130); MP37-MP42; PR2 gains a second reason for the bind cases | PH4b :577 `H4-no_plain.txt`: `H4: unexpected text 'TapContext.finish failed: TypeError: finish(view=...) takes "clone" or None'`; PH8b :582 `H8-no_early_return.txt`: `H8: the callback did not return quietly for a tap with no message or no user (message-none): calls=['send_message', 'edit_original_response'] raised=[]` |
| RV-003429 F7 | truth :33, Public surface :105, CHANGELOG bullet N-36 :883: "every failure of a call that matches the signature" | wording |
| RV-003427 F2 | Rows (B) :637: a rule mapping each Task 1 row to its sketch runs / MPs; no importable skeleton (it would put library code in Task 1 and pass G3/G4 at once or need its own keep-red rule); rows with no MP named (H1, H3, H6, J3, J4, J7, J9, J10, J13: c1 checked) | per-row runs listed there |
| RV-003427 F3 + RV-003429 F6 | Sizing :1172 re-derived from `wc -l`: about 2,800 product/test/doc lines; evidence counted separately (87 red-runs files, about 9,500 lines); saves 30 HA-1 + 14 HA-2; SUMMARY reports `git diff --numstat` | n/a |

### Boundary sweep (planner probe `red-probes/boundary_probe.py`, saved `runs/boundary-contract.txt`: 11 cells, exit 0 on contract)
| step after the boundary | status in r9 |
|---|---|
| `_attempt`'s except | brought under the guard (D-2834): `_detach` first, text under `try` -> `_fallback` (R10, R9, MP34) |
| `_describe` | may raise; guarded by `_attempt` |
| `_fallback` / `_name_of` | own `try`; C getter (a metaclass `__name__` property never runs) |
| `_detach` | listed as "own try (existing)"; **c1 found it is not enough (C1-01): the frame check can end the try before the cuts** |
| `_order_refusal` / `_state_of`, then `_surface`'s raise | exact-type guards (r8); the raise carries an exact str |
| `_labels_result`'s except and its log | under `_quiet_log` (r9) |
| `_run_tap`'s close and its log | pop by int token (r7); log under `_quiet_log`, name-only (r9: R7, MP43) |
| callback refusal / early-return logs | under `_quiet_log` (r9) |
| HA-2 `_keep_proof` | `registration_proof`'s own `try` |
| Item subclass defining `_view` | named, Out of model 9 (F4) |

### Script outputs (orchestrator re-run at ecb2169; c1 re-ran them equal; full outputs in check-inputs.txt)
- `anchor-sweep.sh` plan mode: exit 0, `# 137 sed rows, 0 failing; mode: plan (...)`. With `--build`: exit 1,
  `# 137 sed rows, 127 failing; mode: --build (real files)`. This fails by design.
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 60 red row(s), 6 guard row(s) selected, 0 failing`. All rows: exit 1, 87 failing
  (by design).
- Room checker `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check <PLAN> --json`: exit 0,
  `{"q2": [], "rows": 143, "build": 83}`.
- New red runs on the sketch, each exit 1 with the first failures above: PR7b, PH2b, PH4b, PH8b, PR9d, PR10c, PJ1b. c1
  re-ran all 66 probe rows equal to the saved files. MP34-MP43 are build-time rows; their reasons were matched against
  the sketch runs.
- Totals:
  - HA-1 probe: 391 cases (239 passed, 152 failed); 40 red runs and 5 guard runs.
  - HA-2 probe: 61 cases (38 passed, 23 failed).
  - 43 MPs, 87 build rows, 137 anchors, 117 Mandated lines.
- S-489 grep (`bypass|rogue|hostile|attack|exploit|malicious|leak`; task dir excluding the briefs, `REVIEW-r1.md` and
  `PLAN-CHECK*`): 0 hits. The planner renamed one probe variable from `leaked` to `escaped`.

### Check round c1 (fresh, general-purpose, model opus, read agents/gsd-plan-checker.md first)
VERDICT: ISSUES FOUND (1 BLOCKER, 0 WARNING, 3 INFO) (`PLAN-CHECK-c1.md`).
- **F1 held:** probed `LookupError(10**5000)` from a kit input and from the Discord call. The re-runs match the saved
  runs.
- **Follow-ups and totals:** all held; totals consistent.
- **C1-01 BLOCKER, F1 class:** above.
- **C1-02 INFO:** the boundary sweep's saved run is not a row in any table, so `redruns.sh` never reads it.
- **C1-03 INFO:** text outside the fold was condensed for size (the r1-r8 log, script notes, the frames_probe
  sentence); nothing was lost. The r9 log cites "detail in the step report" (this section), and the r4 pointer lacks
  its commit (35ed215).
- **C1-04 INFO:** `_fallback`'s 100-character cut and its bare second fallback appear only in the sketch, not in the
  plan's text-format row.

### Seal
NOT sealed. GSD gate:
- plan-open attempt 4aa421f5ea6f9020ca432ed1629d8f6d, which removed the r8 seal;
- plan-check-record cycle 1 begin (over ecb2169), then finish `issues` (1/0);
- plan-abort with the C1-01 reason; plan-seal was not run.

The r8 seal file `.planning/quick/261202-8y5-ha1-tapcontext/.gsd-stage-plan.done.json` (sha256
f20b7c08609b2f7e074aa45099f549e9e430b27556721c462b536168bf2398c5, the r8 plan's digest) is DELETED in this commit, as
the B1 fold did. Its digest no longer matches r9, so keeping it would claim a seal that does not hold. There is no new
seal path or sha256. `.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*`. The aborted attempt left no open
file.

### Plan size and hours
- `261202-8y5-PLAN.md`: 1,203 lines, 189,983 bytes (<= 190,000), sha256
  384557033dfa89207924469e78d0bc2f181fa34e642107d43e6b7e9909134b0b.
- The planner's first pass reached 198,278 bytes. I sent it back, in the same revision, to compress only text r9 had
  added or rewritten.
- About 2,800 product/test/doc lines, plus about 87 evidence files (about 9,500 lines).
- Build 12-13 agent-hours, plus one code-review round after Task 2.

### Deviations
1. **Planner design choices beyond the letter of the ruling:**
   - The sweep's log gap became `_quiet_log` and name-only logging in `_run_tap`.
   - R10 now checks the failure text before its walks.
   - R9's case asserts CPython's default int-digit limit is on.
   - J1 `refused-setup` assumes v2 still refuses a plain View in `setup_hook`.
   - PH4b's first failure comes from the `finish_view` case.
2. The size pass was a resume of the same r9 planner, not a second planner round.
3. Before c1, I pushed the fold brief, the checker brief and r9 to the branch, each after a clean gitleaks run.

### gitleaks
- Installed gitleaks 8.30.1 from the official GitHub release tarball (linux x64). The sha256 checked OK against
  `gitleaks_8.30.1_checksums.txt`, and `gitleaks version` printed 8.30.1 before the fold work.
- Each push ran `gitleaks detect --source . --log-opts=e349102..HEAD` first: `no leaks found` before b500004 and before
  ecb2169. The final push's result is in the commit that carries this report; a finding would have stopped the push.

### Wall time
Started 14:44Z. r9 was committed at 15:14Z, and c1 finished and the attempt was aborted at 15:23Z (about 40 min to the
report).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r9 (incl. size-pass resume) | opus | 416,016 | 102 | 26.8 min |
| checker c1 | opus | 192,339 | 54 | 8.6 min |
| total | | 608,355 | 156 | |

## C1 fold (D-2859)

Scheduled step: ONE planner revision (r10) folding check round c1 as the owner ruled (Q-754 = 1, D-2859): c1's probed
cut-first `_detach` fix; app code deliberately written against the boundary recorded once as a non-gating known limit
outside the threat model (no new per-step rule or trigger); plus C1-02..C1-04. Then the plan scripts, ONE fresh
plan-checker round (c2), and a re-seal if clean. Plan only: no library code, no tests under `tests/`. Briefs:
`BRIEF-C1.md` (planner) and `CHECKER-BRIEF-C1.md` (checker).

### Result
DONE. r10 (3fc8e0b) folds all five items; every script exits as required; c2 PASSED (0 BLOCKER, 0 WARNING, 3 INFO);
plan sealed through the GSD gate; seal file committed.

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from f75225a: 36c516d `BRIEF-C1.md`; 696f65a
  `CHECKER-BRIEF-C1.md`; 3fc8e0b r10; the next commit (the pushed HEAD) carries `PLAN-CHECK-c2.md`, `PLAN-CHECK.md`,
  the seal file and this report.
- yahir-gsd: origin/personal 53c263832 (`npm ci` + `npm run build:lib` local only). yahir-rig: read-only,
  `precheck-redruns.py` only.

### Items -> what changed (plan lines at 3fc8e0b) and red run
| item | changed | red run |
|---|---|---|
| 1. C1-01 (BLOCKER) cut-first | `_detach` reads `tb`, cuts `__traceback__` / `__cause__` / `__context__` through `BaseException`'s descriptors in their own step, then walks the saved `tb` under a separate `try` (a failing `_is_hub_frame` only ends the walk). Design :195-203 reworded ("links cut first; a failing frame check ends the walk"; "never raises an Exception" kept: it still holds); Runtime guarantee :221; Task 2 checklist :506 (N-131, MP1-MP44); R10 build row :658; clause map :337; T-HA1-07 :1178; new N-131 :980 + Mandated :1016. Sketch `tap_sketch.py` `_detach` :347 (walk `try` :387); new variant `walk_first` :356 (r9 order). New R10 param `globals-check-raises` (kit getter whose globals hold a key with `hash("__name__")` and a raising `__eq__`; records its LookupError, re-raises during `tap.ack`; asserts one TapError, no walker hit, frame check ran). New MP44 :732 (restore the single `try`; reason `kit -> PanelKit\x27\]`). New boundary cell 4b `detach-frame-check-raises`. | PR10d :601 -> `red-probes/runs/R10-walk_first.txt` (exit 1, only `walk_first-globals-check-raises` FAILED): `R10: a discord object reached app code through an exception a kit input recorded: ['recorded[0].__traceback__.tb_frame.f_locals[state].interaction -> FakeInteraction', 'recorded[0].__traceback__.tb_frame.f_locals[state].kit -> PanelKit']`. Cell 4b BAD on `walk_first` (links left: `__traceback__`, `__cause__`, `__context__`) -> `runs/boundary-walk_first.txt` (exit 1); ok on contract (`runs/boundary-contract.txt` re-saved, exit 0). c2 re-ran c1's input: contract clean, `walk_first` two hits. |
| 2. known limit | Out of model 14 :798: "App code deliberately written against the boundary: a known limit, outside the threat model, not gating." Named once; no rule, trigger or case list added. | n/a (non-gating, by ruling) |
| 3. C1-02 | One Design line :221 lists every step after the boundary, its guard and its boundary_probe cell (1, 2/2b, 3, 4/4b, 5, 6-8, 9, 10). No guard row for `boundary-contract.txt` (`redruns.sh` guard rows need pytest `N passed` output; this probe is not pytest). | covered by cells 4b / 2b above and below |
| 4. C1-03 | r4 pointer cites 35ed215 :1211; r9 "detail: REVIEW-r1.md + this log" :1214; r10 "detail: PLAN-CHECK-c1.md + this log" :1218. | n/a (log text) |
| 5. C1-04 | Text-format row :105 states the `<Name>` cut at 100 and the bare `TapContext.<op> failed`; Design :188 `detail = BaseException.__str__(exc)[:300]` before the join (final `[:300]` unchanged); sketch :408; new N-132 :981 + Mandated :1017; new boundary cell 2b `describe-long-detail` (exact 300-char text for a 10,000,000-char str arg and for two args; tracemalloc peak < 1 MB); variant `describe_unsliced` (r9 join). | cell 2b BAD on `describe_unsliced` (peak over 1 MB) -> `runs/boundary-describe_unsliced.txt` (exit 1); ok on contract |
| side effect | All HA-1 P-row runs re-saved (probe line numbers moved); 61/61 quoted first failures equal their saved first `E` line. | |

### Script outputs (orchestrator re-run at 3fc8e0b; c2 re-ran them equal; full outputs in check-inputs.txt)
- `anchor-sweep.sh` plan mode: exit 0, `# 139 sed rows, 0 failing; mode: plan (base 15d2c8451 + v2 mandated lines + HA-1 mandated lines)`; `--build`: exit 1, `# 139 sed rows, 129 failing; mode: --build (real files)` (by design).
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 61 red row(s), 6 guard row(s) selected, 0 failing` (all rows: exit 1, 88 failing, by design).
- `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check <PLAN> --json`: exit 0, `{"q2": [], "rows": 145, "build": 84}`.
- `boundary_probe.py` (contract): exit 0, `# contract: 0 cell(s) not as the plan states: []`. `frames_probe` / `sweep_probe` exit 0, unchanged (random task name only).
- Full HA-1 probe file: before (r9 saved) 391 cases, 152 failed, 239 passed; after 404 cases, **155 failed, 249 passed** (re-run by me and by c2). `-k contract`: 153 -> 154 passed. HA-2 probe: 61 cases, 23 failed, 38 passed (unchanged).
- Totals: 88 build rows, 44 MPs, 158 HA-1 cases, 139 anchors (118 new), 119 Mandated lines.
- S-489 grep (`bypass|rogue|hostile|attack|exploit|malicious|leak`) over every added plan line, the sketches, probes and new runs: 0 hits. `PLAN-CHECK-c2.md` hits once, only where it quotes the grep command.

### Check round c2 (fresh, general-purpose, model opus, read agents/gsd-plan-checker.md first; not any earlier checker)
VERDICT: PASSED (0 BLOCKER, 0 WARNING, 3 INFO) (`PLAN-CHECK-c2.md`). C1-01..C1-04 verified closed; c1's input re-probed
from app code (contract: one TapError, links cut incl. app-set cause/context, no hit; `walk_first`: links left, 2 hits);
all 67 probe rows re-run equal to saved (J11 differs only in thread ids); counts and sizes match; nothing outside the
fold changed.
- C2-01 INFO: the Runtime guarantee's "whatever the app's value" does not point at Out of model 14 (the list header
  already limits it). Optional "(in model; Out of model 14)".
- C2-02 INFO: N-70's anchor-row description keeps the r9 order wording; N-131 / Design / sketch carry the new order.
- C2-03 INFO: plan 192,688 bytes, 688 over the ~192,000 aim; growth is fold text only.

### Seal
SEALED. GSD gate: plan-open attempt 687c040cdf068059582ae4913dea2f42 (no prior seal to remove; c1 had deleted the r8
one), plan-check-record cycle 1 begin (over 3fc8e0b) / finish `passed` (0 blockers, 0 warnings), plan-seal
`--exit-kind plan-phase` exit 0 (`check: {outcome: checked, cycle: 1, verdict: passed}`). Committed seal file:
`.planning/quick/261202-8y5-ha1-tapcontext/.gsd-stage-plan.done.json`, sha256
a346cc80fe9e0d37c1705304dbe2f0116b8e12f7bcde51eb42fea212a70bec46 (head_sha 3fc8e0b, plan digest c204393f...). Read
before commit: stage/phase/exit kind, an mtime, head sha, timestamp, plan digest, review/check outcomes; no credential,
no host path. `.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*`. The attempt's open record was consumed by
the seal (never committed).

### Plan size and hours
`261202-8y5-PLAN.md`: 1,219 lines, 192,688 bytes (r9: 1,203 / 189,983), sha256
c204393f93cbfc88a112e12ab1c66165a6b812f5aeec1a6b0f69e069a56edece. About 2,850 changed product/test/doc lines
(`tap_sketch.py` 658, probe 1,274); evidence 88 red-runs files plus 72 probe files (8,586 lines). Build 12.5-13
agent-hours (Task 2 ~7.25 h), plus one code-review round after Task 2.

### Questions
None new at owner level (nothing appended to QUESTIONS-hub-ha1.md). Engineering calls made here: no guard row for
`boundary-contract.txt` (not a pytest run); "never raises an Exception" kept for `_detach` (still true); cell 2b's
1 MB tracemalloc threshold (CPython-dependent; plan time only, N-132 holds the slice in the build).

### Deviations
1. Plan 688 bytes over the brief's ~192,000 aim (C2-03, INFO); not trimmed further to avoid condensing r9 text.
2. Cells 4b and 2b run at plan time only; in the build MP44 + N-131 hold the `_detach` order and N-132 (line presence)
   holds the slice.
3. Briefs and r10 were pushed to the branch before c2, each after a clean gitleaks run.

### gitleaks
gitleaks 8.30.1 from the official GitHub release tarball (linux x64), sha256 checked OK against
`gitleaks_8.30.1_checksums.txt`; `gitleaks version` -> 8.30.1 before the fold work. `gitleaks detect --source .
--log-opts=f75225a..HEAD`: `no leaks found` before the 696f65a and 3fc8e0b pushes; the final push ran it again on the
commit carrying this report (a finding would have stopped the push).

### Wall time
Start 17:00Z; r10 committed 17:15Z; c2 done and sealed 17:20Z; report ~17:25Z (~25 min).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r10 | opus | 224,086 | 69 | 11.9 min |
| checker c2 | opus | 160,412 | 32 | 5.2 min |
| total | | 384,498 | 101 | |

## Item-check fold (r11)

Scheduled step: ONE planner revision (r11) of exactly the items the review lead ruled on the e5edeab item check (NOT
CLEAR on text only: plants A and B, both of the F1 class), the plan scripts and the lead's model on the r11 sketch,
ONE fresh plan-checker round (ic1), and a re-seal. Plan only: no library code, no tests under `tests/`. Inputs saved
verbatim (host paths replaced) under `.planning/quick/261202-8y5-ha1-tapcontext/review-ic-r10/`
(`itemcheck-e5edeabb.md`, `model/fix-sketch.diff`, `model/model.py`, `model/run-contract.txt`, `model/run-fix.txt`).
Briefs: `BRIEF-IC.md` (planner), `CHECKER-BRIEF-IC.md` (checker).

### Result
DONE. r11 (cd5546d) folds the five items; every script exits as required; the lead's model on the r11 sketch prints
exactly `run-fix.txt`; ic1 PASSED (0 BLOCKER, 0 WARNING, 5 INFO); plan sealed through the GSD gate; seal file committed.

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from e5edeab: f86d37c (review-ic-r10 inputs +
  `BRIEF-IC.md`); 7cc3f2b (`CHECKER-BRIEF-IC.md`); cd5546d r11; the next commit (the pushed HEAD) carries
  `PLAN-CHECK-ic1.md`, `PLAN-CHECK.md`, the seal file and this report.
- yahir-gsd: origin/personal 53c263832 (`npm ci` + `npm run build:lib` local only). yahir-rig: read-only,
  `precheck-redruns.py` only (checkout b3de07a; it does not contain 70eede1d, see IC1-04).

### Items -> what changed (plan lines at cd5546d) and red run
| item | changed | red run |
|---|---|---|
| 1. 2-line fix | Sketch `red-probes/tap_sketch.py`: `_name_of` returns `str.__str__(type.__dict__["__name__"].__get__(cls))` (:403); `_detach` sets `tb = None` right after reading `tb.tb_next`, before the walk (:386-387). Plan: truth :34, Design :187-188 (`_describe` / `_name_of`) and :195-206 (`_detach`), Runtime guarantee step 3, Task 2 checklist and done line (N-120..N-134, MP1-MP46), T-HA1-07; new N-133 / N-134 + two Mandated lines. The claims at r10 :33/:189/:196/:219 are kept as written and now hold. | via items 2 and 3 |
| 2. Plant A | R9 param `name-str-subclass` (exception class whose `__name__` is a str subclass; `__format__`, `__getitem__`, `__str__`, `__repr__` record what they raise and re-raise); asserts no method ran, no walker hit, text `TapContext.ack failed: AppNamedErr: ...`. Variant `name_uncopied`, row PR9e; MP45 (`_name_of` without the copy; reason `R9: building the failure text ran a method of the app\x27s class name`). Knock-on: PR9c's reason widened (`describe_str` is also red on the new param; first E line unchanged). | `red-probes/runs/R9-name_uncopied.txt`: exit 1, 1 failed (only the new param), `AssertionError: R9: building the failure text ran a method of the app's class name: ['__format__', '__getitem__']; walker: ['e.__traceback__[0:_attempt].f_locals[state].interaction -> FakeInteraction', ...]` |
| 3. Plant B | R10 param `globals-check-records` (C1-01's `_NameKey`, its `__eq__` records the exception it raises). Variant `tb_kept`, row PR10e; MP46 (`_detach` without `tb = None`; reason `f_locals\[tb\]\.tb_frame\.f_locals\[state\]`). The harness shows only the `tb` path (the model's `f_locals[frame].f_locals[kit]` hit is its stub artifact). | `red-probes/runs/R10-tb_kept.txt`: exit 1, 1 failed, `R10: a discord object reached app code through an exception a kit input recorded: ['recorded[2].__traceback__.tb_frame.f_locals[tb].tb_frame.f_locals[state].interaction -> FakeInteraction', '... .kit -> PanelKit']` |
| 4. Out of model 3 | One sentence (:778-779): a BaseException raised from formatting is item 14; since r11 the hub formats no app value. | n/a (text) |
| 5. Nit :637 | :642-644 now: "each row fails alone at run time (an import crash by design under the room's rule, not a collection error; the behavioural red is below)". | n/a (text) |
| side effect | All 48 HA-1 probe runs re-saved (probe line numbers moved); every existing first E line byte-identical to r10. | |

### Script outputs (orchestrator re-run at cd5546d; ic1 re-ran them equal; full outputs in check-inputs.txt)
- `anchor-sweep.sh` plan mode: exit 0, `# 141 sed rows, 0 failing; mode: plan (base 15d2c8451 + v2 mandated lines + HA-1 mandated lines)`; `--build`: exit 1, `# 141 sed rows, 131 failing` (by design).
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 63 red row(s), 6 guard row(s) selected, 0 failing` (all rows: exit 1, 90 failing, by design).
- `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check <PLAN> --json`: exit 0, `{"q2": [], "rows": 149, "build": 86}`.
- `boundary_probe.py` (contract): exit 0; `walk_first` / `describe_unsliced` exit 1 (by design). No new cell.
- Full HA-1 probe file: before (r10) 404 cases, 155 failed, 249 passed; after **431 cases, 161 failed, 270 passed**
  (re-run by me and by ic1). `-k contract`: 154 -> 156 passed. HA-2 probe: 23 failed, 38 passed (unchanged).
- Totals: 90 build rows, 46 MPs, 160 HA-1 cases, 141 anchors (120 new), 121 Mandated lines.

### model.py on the r11 sketch (`python3 -I review-ic-r10/model/model.py <copy dir>`; exit 0; byte-identical to `run-fix.txt`)
```
type(_name_of(E1)) = str
[name-str-subclass-format-records] caught=['TapError: TapContext.ack failed: E1: x'] app_ran=[] hits=[]
[name-str-subclass-format-raises] caught=['TapError: TapContext.ack failed: E1b: x'] app_ran=[] hits=[]
[name-format-raises-BaseException] caught=['TapError: TapContext.ack failed: E1c: x'] app_ran=[] hits=[]
[globals-eq-records] caught=['TapError: TapContext.ack failed: LookupError: kit input'] app_ran=['__eq__'] hits=['recorded[0].__traceback__.tb_next.tb_frame.f_locals[frame].f_locals[kit] -> PanelKit']
[globals-check-raises (C1-01 shape)] caught=['TapError: TapContext.ack failed: LookupError: kit'] app_ran=['__eq__'] hits=[]
[int-over-limit] caught=['TapError: TapContext.ack failed: LookupError'] app_ran=[] hits=[]
[args-and-class-methods-raise] caught=['TapError: TapContext.ack failed: E4'] app_ran=[] hits=[]
[metaclass-getattr] caught=['TapError: TapContext.ack failed: E5: m'] app_ran=[] hits=[]
[cause-context-weakref] caught=['TapError: TapContext.ack failed: E6: outer'] app_ran=[] hits=[]
```
Plant A: 0 hits. Plant B: 0 walker hits on the `tb` path; the one remaining hit is the stub artifact the item check
names (its op hands the kit to the app callable; Out of model 1). Baseline: the same model on the e5edeab sketch
reproduced `run-contract.txt` exactly.

### Check round ic1 (fresh, general-purpose, model opus, read agents/gsd-plan-checker.md first)
VERDICT: PASSED (0 BLOCKER, 0 WARNING, 5 INFO) (`PLAN-CHECK-ic1.md`). The five items verified; plants A and B
re-probed in the real harness (plant A also through on_tap / labels, with a ValueError and a KeyboardInterrupt):
contract clean, variants red; 74 saved runs re-run (72 identical, 2 differ only in nondeterministic ids); 21 plan
hunks, all fold or bookkeeping.
- IC1-01 INFO: plan +4,380 bytes (197,068), above the ~2-3 KB aim; fold text only (two literal P rows ~1.7 KB).
- IC1-02 INFO: PR9c's reason widened (knock-on of the new R9 param); logged.
- IC1-03 INFO: C2-01 closed; C2-02 (N-70 wording) still open, non-gating; C2-03 recurs as IC1-01.
- IC1-04 INFO: item-check note 6's precheck false positive did not occur (this yahir-rig checkout lacks 70eede1d).
- IC1-05 INFO: HA-2 `_type_name` left as is (note 7, not in the ruling).

### Seal
SEALED. GSD gate: plan-open attempt 45a48b6f83e8cb9e425cb343ac71af54 (removed the r10 seal), plan-check-record
cycle 1 begin (over cd5546d) / finish `passed` (0 blockers, 0 warnings), plan-seal `--exit-kind plan-phase` exit 0
(`check: {outcome: checked, cycle: 1, verdict: passed}`). Committed seal file:
`.planning/quick/261202-8y5-ha1-tapcontext/.gsd-stage-plan.done.json`, sha256
297d6b0d1258144366e7f1ddad151fd0e5b61461766f80fd536d430495556645 (head_sha cd5546d, plan digest
5931d9be6c879dabf1d5cb22e0bbbc86d57761a2dc90a41d1f0c495c013d2b73 = `sha256sum` of the plan). Read before commit:
stage/phase/exit kind, an mtime, head sha, timestamp, plan digest, review/check outcomes; no credential, no host path.
`.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*`. The attempt's open record was consumed by the seal
(never committed).

### Plan size and hours
`261202-8y5-PLAN.md`: 1,237 lines, 197,068 bytes (r10: 1,219 / 192,688). About 2,900 changed product/test/doc lines;
evidence 90 red-runs files plus 74 probe files (9,589 lines). Build 12.75-13.25 agent-hours (Task 2 ~7.5 h, two more
MPs), plus one code-review round after Task 2.

### Questions
None new at owner level (nothing appended to QUESTIONS-hub-ha1.md). Engineering calls: PR9c's reason widened (direct
knock-on); size growth over the aim accepted (literal rows); note 7 (HA-2) left out as the ruling does not name it.

### Deviations
1. Plan +4.4 KB vs the brief's ~2-3 KB aim (IC1-01, INFO).
2. PR9c (a row outside the five items) had its reason pattern widened; the row's text and first E line are unchanged.
3. Item-check note 6 could not be reproduced: this container's yahir-rig checkout (b3de07a) lacks 70eede1d.

### S-489 wording grep
`bypass|rogue|hostile|attack|exploit|malicious|leak` over every added plan/probe line and the two new runs: 0 hits.
The briefs quote the grep command itself.

### gitleaks
gitleaks 8.30.1 from the official GitHub release tarball (linux x64), sha256 551f6fc8...f2470eb checked OK against
`gitleaks_8.30.1_checksums.txt`; `gitleaks version` -> 8.30.1 before any fold work. `gitleaks detect --source .
--log-opts=e5edeab..HEAD`: `no leaks found` before the 7cc3f2b and cd5546d pushes; the final push ran it again on the
commit carrying this report (a finding would have stopped the push).

### Wall time
Start 17:45Z; r11 committed ~17:58Z; ic1 done and sealed 18:05Z; report ~18:10Z (~25 min).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r11 | opus | 237,106 | 66 | 9.9 min |
| checker ic1 | opus | 144,674 | 39 | 5.7 min |
| total | | 381,780 | 105 | |

## r2 review fold (r12)

Scheduled step: ONE planner revision (r12) of exactly the 8 refs (7 fixes) the review lead ruled (D-2868) on plan
review round 2 at 00313bd8 (codex RV-003448 PASS, claude RV-003449 PASS, follow-ups only), the plan scripts and the
lead's model on the r12 sketch, ONE fresh plan-checker pass (D-2861, no revise or re-check loop), seal only if clean.
Plan only: no library code, no tests under `tests/`. Inputs saved verbatim under
`.planning/quick/261202-8y5-ha1-tapcontext/review-r2/` (`triage-plan-r2.md`, `verdict-plan-r2-codex.md`,
`verdict-plan-r2-claude.md`); the ruling is quoted verbatim in `BRIEF-R2.md` (planner) and `CHECKER-BRIEF-R2.md`.

### Result
PARTIAL. r12 (efc4e15) folds the 8 refs; every script exits as required; the lead's model on r12 prints exactly
`run-fix.txt`. The one checker pass r2c1 returned ISSUES FOUND (0 BLOCKER, 3 WARNING, 3 INFO), so the plan is NOT
sealed: not forced, the open items are in `PLAN-CHECK.md`, the attempt is aborted, and the findings go to the
triager's item check (no r3 run here, per D-2861).

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from 00313bd8: f68b71e (review-r2 inputs +
  `BRIEF-R2.md`); 1b5d190 (`CHECKER-BRIEF-R2.md`); efc4e15 r12; the next commit (the pushed HEAD)
  carries `PLAN-CHECK-r2c1.md`, `PLAN-CHECK.md`, the r11 seal deletion and this report.
- yahir-rig: master e6bac18c98ea85ac59c7e0f89afdbeaaa3a47af4 (read-only; `docs/triage/precheck-redruns.py` with the
  T-6620 crash rule and D-2862 listed-row selection; `YAHIR_RIG` exported for every plan script).
- yahir-gsd: origin/personal 53c2638326c3a2bdb50379b7d9667204054b9af5 (`npm ci` + `npm run build:lib` local only;
  gsd-core 1.13.0).

### Refs -> what changed (plan lines at efc4e15) and red run
| ref | changed | red run |
|---|---|---|
| RV-003449/F1 | Probe `_NameKey.__eq__` also records `sys.exc_info()[2]` (None on contract). Sketch variant `cut_after` (two `try`s, walk first, cut second). Row PR10f :612; MP47 :747 (reason `recorded\[3\]\.tb_frame\.f_locals\[state\]`); Design :204-208, clause map :343, T-HA1-07 :1209. | `red-probes/runs/R10-cut_after.txt`: exit 1, 1 failed, `R10: a discord object reached app code through an exception a kit input recorded: ['recorded[3].tb_frame.f_locals[state].interaction -> FakeInteraction', 'recorded[3].tb_frame.f_locals[state].kit -> PanelKit']` |
| RV-003449/F3 | Truth :34 and Design :204-208 restated: links cut before the walk, the walk may run app code; a recorded exception reaches no discord object and not `_attempt`'s frame (what R10 asserts). | n/a (text) |
| RV-003449/F2 + RV-003448/F2 | Task 3 :523: EXTENSION-GUIDE §6 copies Out of model 1-8 and 14 (with 9-13 in the HA-2 subsection: all 14). OOM header :761-762 and Task 2 checklist :514 agree: the slots.py docstring names items 1-5, 7, 8, 14, one line each, pointing to §6. N-70 reads "cuts the three links, then clears the finished hub frames". | n/a (text) |
| RV-003448/F1 | G3/G4 reclassified as post-GREEN guards (no sketch mutants): moved to the guard table :756-757; (B) note :656-658; PG3/PG4 :643-644; Task 1 check `redruns.sh check '^(R\|H\|G[12]\|S\|V\|J)'` :503-507; Task 2 saves them green :512-517; Sizing :1218-1219. (Checker: R2C1-01.) | n/a (guards) |
| RV-003449/F4 | Out of model 3 :788-792: one sentence putting a BaseException from app code the hub runs (formatting, the frame check's `__eq__`, a log processor) under item 14; steps catch `Exception` only, no catch widened (cancellation propagates). Item 2: "a raising one's `Exception` stops in `_quiet_log`; a BaseException: item 3". Truth :33 and runtime guarantee :225-226 name how they hold and Out of model 3/14. (Checker: R2C1-02.) | n/a (text) |
| RV-003449/F5 | `proof_sketch.py`: `_class_name` holds the `str.__str__` copy, `_type_name` returns `_class_name(type(obj))`. J12 case `str-names` (filed view class and the exception class its `__format__` raises both str-subclass names). Variant `name_uncopied`; PJ12e :635; J12 :722; MP48 :748 (reason `J12: building the proof\x27s text ran a method of a class name`); N-135/N-136 :1007-1008 + two Mandated lines; HA-2 text :454-455, ask map :480, T-HA2-02. | `red-probes/runs/J12-name_uncopied.txt`: exit 1, 1 failed, `J12: building the proof's text ran a method of a class name (str-names): ['__format__', '__format__', '__format__', '__format__']` |
| RV-003449/F6 | Out of model 9 :805-807, reason only: a `type(item).__mro__` dict scan could find such a class without running its code, but the ask fixes the proof's four kinds (none a class scan) and such a class is item 14. | n/a (text) |
| side effect | All 74 existing probe runs re-saved (probe line numbers moved); every quoted first E line equals its file; PJ11's nondeterministic thread ids updated. | |

Revision log :1258 maps each ref ("detail: review-r2/ + this log"). Totals: 92 build rows (48 MPs), 143 anchors, 123
Mandated lines.

### Script outputs (orchestrator re-run at efc4e15; r2c1 re-ran them equal; full outputs in check-inputs.txt)
- `anchor-sweep.sh` plan mode: exit 0, `# 143 sed rows, 0 failing; mode: plan (...)`; `--build`: exit 1, `# 143 sed rows, 133 failing` (by design).
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 65 red row(s), 6 guard row(s) selected, 0 failing` (all rows: exit 1, 92 failing, by design).
- `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check <PLAN> --json` (rig e6bac18): exit 0, `{"q2": [], "rows": 151, "build": 86}`.
- `boundary_probe.py` (contract): exit 0, `# contract: 0 cell(s) not as the plan states: []`; `walk_first` / `describe_unsliced` exit 1 (by design). No new cell.
- Full HA-1 probe file: before (r11) 431 cases, 161 failed, 270 passed; after **441 cases, 162 failed, 279 passed**; `-k contract` 156 passed (unchanged).
  HA-2 probe file: before 61 cases, 23 failed, 38 passed; after **71 cases, 24 failed, 47 passed** (22 contract).

### model.py on the r12 sketch (`python3 -I review-ic-r10/model/model.py <copy dir>`; exit 0)
Byte-identical to `review-ic-r10/model/run-fix.txt` (as in the r11 section above): 0 real walker hits; the only hit is
the known stub artifact `f_locals[frame].f_locals[kit]` (Out of model 1).

### Check round r2c1 (fresh, general-purpose, model opus, read agents/gsd-plan-checker.md first; one pass)
VERDICT: ISSUES FOUND (0 BLOCKER, 3 WARNING, 3 INFO) (`PLAN-CHECK-r2c1.md`). F1, F3, F5, F6 hold (cut_after red only
on its own assertion; contract's recorded exc_info traceback None, confirmed; J12 red under `name_uncopied` and also
when only `_type_name` is reverted). Model byte-equal; all scripts as above; all 71 P rows re-run equal to saved; S-489
grep clean. C2-02 / IC1-03 (N-70) closed.
- R2C1-01 WARNING: G4's post-GREEN reclassification reason is false; per-tap state isolation is red-first nowhere (a scratch one-token variant reddens only G4, by IndexError). Fix: variant `one_token`, an assertion in G4 before it indexes, saved red `G4-one_token.txt` as PG4b, MP49; at minimum correct the (B) note.
- R2C1-02 WARNING: Out of model 3's new sentence ("any app code the hub runs on the tap path") also covers on_tap and the kit inputs, whose cancellation item 3 keeps legitimate. Fix: "app code the hub calls inside its own steps raises on purpose (...)".
- R2C1-03 WARNING: the Out of model items copied into EXTENSION-GUIDE §6 keep pointers that do not resolve there (item 7 -> the plan's v2-checks table; item 6 "section HA-2"; HA-1's item numbers beside v2's own 1-8 list). Fix: reword the copies, add a list heading.
- R2C1-04 INFO: truth :34 "nothing reaches `_attempt`'s frame" holds on the walk's edges (`f_back` excluded, Out of model 2); optional qualifier.
- R2C1-05 INFO: plan +5,328 bytes, top of the ~3-5 KB allowance (recurs IC1-01).
- R2C1-06 INFO: J12 `str-names` files one entry, so `sorted` is not exercised; holds by construction.

### Seal
NOT SEALED (D-2861: not forced). GSD gate: plan-open attempt 08fc30f4c77fdce53bdd1b93a0ce28a3 (removed the r11 seal),
plan-check-record cycle 1 begin (over efc4e15) / finish `issues` (0 blockers, 3 warnings), plan-abort with the r2c1
reason; plan-seal not run, so there is no seal file to commit (no seal path / sha256). The r11 seal file
`.gsd-stage-plan.done.json` is deleted in this commit (its digest no longer matches r12; plan sha256 now
b5753e6c872ceb57329695e0ad932b431b17372fc8d6cb060cd5a05492cc481c). `.git/info/exclude` holds only `*.lock` and
`.gsd-plan-check*`; the attempt's open record was consumed by the abort (never committed).

### Plan size and hours
`261202-8y5-PLAN.md`: 1,262 lines, 202,396 bytes (r11: 1,237 / 197,068; +5.3 KB, four literal rows). About 3,000 changed
product/test/doc lines plus ~12,000 lines of evidence. Build 13.25-13.75 agent-hours (was 12.75-13.25; Task 2 ~7.75 h
for two more MPs and the G3/G4 saves, Task 3 ~1.5 h for the longer guide list).

### Questions
None new at owner level (nothing appended to QUESTIONS-hub-ha1.md). The three warnings are text/row fixes inside the
ruling's scope, for the triager's item check.

### Deviations
1. Not sealed: the single checker pass found 3 WARNINGs; per D-2861 no revise or re-check loop was run.
2. G3/G4 went the reclassify route (the planner's call); r2c1 contests G4's stated reason (R2C1-01).
3. Planner doubt for the build: J12's `_no_name_method_ran` must run after the `except` block (as in the probe), or
   pytest formats the str-subclass name while reporting.

### S-489 wording grep
`bypass|rogue|hostile|attack|exploit|malicious|leak` over every added plan/probe line and the new runs: 0 hits; r2c1
grep of the planner's files: 0 hits. Hits only in the verbatim review inputs and briefs quoting the rule.

### gitleaks
gitleaks 8.30.1 from the official GitHub release tarball (linux x64), sha256 551f6fc8...f2470eb checked OK against
`gitleaks_8.30.1_checksums.txt`; `gitleaks version` -> 8.30.1 before any fold work. `gitleaks detect --source .
--log-opts=00313bd8..HEAD`: `no leaks found` before each push (checker brief, efc4e15) and again on the commit carrying
this report.

### Wall time
Start 18:55Z; r12 committed ~19:13Z; r2c1 done ~19:22Z; report ~19:23Z (~28 min).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r12 | opus | 293,501 | 71 | 14.3 min |
| checker r2c1 | opus | 176,090 | 47 | 8.6 min |
| total | | 469,591 | 118 | |

## Item-check fold (r13)

Scheduled step: ONE planner revision (r13) of exactly the lead's ruling on the triager's item check of 8906ad43
(R2C1-01..03 + INFO 04/06), the plan scripts and the lead's model on the r13 sketch, ONE fresh plan-checker pass
(D-2861, no revise or re-check loop), seal only if clean. Plan only: no library code, no tests under `tests/`. Input
saved verbatim (host path line replaced, as given) at
`.planning/quick/261202-8y5-ha1-tapcontext/review-ic-r12/itemcheck-8906ad43.md`; ruling quoted verbatim in
`BRIEF-IC12.md` (planner) and `CHECKER-BRIEF-IC12.md`.

### Result
PARTIAL. r13 (aeea5e1) folds all 5 ruled items; every script exits as required; the model on r13 is byte-equal to
`run-fix.txt`. The one checker pass ic12c1 returned ISSUES FOUND (0 BLOCKER, 3 WARNING, 0 INFO), so r13 is NOT sealed:
not forced, open items in `PLAN-CHECK.md`, attempt aborted, no seal file (no seal path / sha256).

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`, fast-forward from 8906ad43: ba2627c (item-check input +
  `BRIEF-IC12.md`); f209a97 (`CHECKER-BRIEF-IC12.md`); aeea5e1 r13; the next commit (the pushed HEAD) carries
  `PLAN-CHECK-ic12c1.md`, `PLAN-CHECK.md`, the question and this report.
- yahir-rig: master e8ae22dfbc8c442c96f5e635dede02b69824bb4f (read-only; `docs/triage/precheck-redruns.py`; `YAHIR_RIG`
  exported for every plan script).
- yahir-gsd: origin/personal 53c2638326c3a2bdb50379b7d9667204054b9af5 (`npm ci` + `npm run build:lib` local only;
  gsd-core 1.13.0, runtime-identity ok).

### Items -> what changed (plan lines at aeea5e1) and red run
| item | changed | red run |
|---|---|---|
| R2C1-01 | `tap_sketch.py` variant `one_token` (`_open_tap`: `tap._token = 1 if _v("one_token") else next(_TAP_TOKENS)`, :544). G4 parametrized over contract/one_token, with `assert len(a.response.calls) == 1 and len(b.response.calls) == 1` (message `G4: two open taps did not each get one ack: response calls per tap=...`) before indexing (test_ha1_probe.py:1327-1328). PG4b :616; PG4 cell `-k "... and contract"` :645; G4 build row back in the red-first set :686; MP49 :751 (`_open_tap` assigns a fixed token; rows `G4`; reason `G4: two open taps did not each get one ack`); (B) note :659-660 (only G3 post-GREEN); guard table (G3 only), Task 1/2 files/behavior/action/done, Design :270, Sizing, log. | `red-probes/runs/G4-one_token.txt`: exit 1; FAILED `test_g4_two_taps_get_their_own_clone_and_message[one_token]` only; `E AssertionError: G4: two open taps did not each get one ack: response calls per tap=(0, 1)` (assertion red, T-6620 clean; precheck exit 0) |
| R2C1-02 | Out of model 3 :789-795: "One that app code the hub calls inside its own steps raises (formatting, the frame check's `__eq__` in `_detach`'s walk, a log processor `_quiet_log` calls) is item 14"; rest kept (catch `Exception` only, none widened, cancellation propagates); a non-deliberate one (a KeyboardInterrupt landing in a log processor) still propagates (item 3). No "on purpose". The docstring list and guide copy take the list verbatim. | n/a (text) |
| R2C1-03 | Task 3 guide copy only (:523): list opens "Out of model, slot buttons and `registration_proof` (items 1-14; N-118 continues it with 9-13)"; item 6 "HA-2's `registration_proof` (subsection N-118) has its own items 9-13"; item 7 "(v2's own Out of model list in this guide)". Plan's own list unchanged. (Checker: IC12-02, IC12-03.) | n/a (text) |
| INFO 04 | Truth :34 carries "(on the walk's edges; Out of model 2)". | n/a (text) |
| INFO 06 | New J12 param `str-sorted` (sibling of `str-names`, kept for the view path N-136): two dynamic item classes `_RecDynA`/`_RecDynB` named by `_RecName`, no named view. Contract green (`dynamic items: 2 registered (RecDynA, RecDynB)`). MP48 rows add `J12[str-sorted]`; HA-2 text :455, ask map :480. | `runs/J12-name_uncopied.txt` (PJ12e) re-saved: exit 1; FAILED `[name_uncopied-str-names]`, `[name_uncopied-str-sorted]`; first `E AssertionError: J12: building the proof's text ran a method of a class name (str-names): ['__format__', '__format__', '__format__', '__format__']` (unchanged quote); str-sorted's own: `... (str-sorted): ['__lt__', '__format__', '__format__', '__format__']` (`sorted` ran `__lt__` first) |
| side effect | All P runs re-saved (77 files; line numbers, counts, J11 thread ids only); PJ11 quote updated; 0 quote/first-E mismatches. | |

Totals: 93 build rows (49 MPs), 143 anchors, 123 Mandated lines; precheck 154 rows / 88 build.

### Script outputs (orchestrator re-run at aeea5e1; ic12c1 re-ran them equal; full outputs in check-inputs.txt)
- `anchor-sweep.sh` plan mode: exit 0, `# 143 sed rows, 0 failing`; `--build`: exit 1, `# 143 sed rows, 133 failing` (by design).
- `change-list.sh`: exit 0, `# 14 files covered, 0 omission(s)`.
- `selftest.sh`: exit 0, `# selftest: every planted failure caught, every control clean`.
- `redruns.sh check '^P'`: exit 0, `# 66 red row(s), 6 guard row(s) selected, 0 failing` (all rows: exit 1, 93 failing, build files absent, by design).
- `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check <PLAN> --json`: exit 0, `{"q2": [], "rows": 154, "build": 88}` (no separate redruns check mode; `--build` exit 1 by design).
- `boundary_probe.py` (contract): exit 0, `# contract: 0 cell(s) not as the plan states: []`. `frames_probe.py` exit 0; `sweep_probe.py` exit 0, `# 12 cells, 0 not as the plan states`.
- HA-1 probe file: before (r12) 441 cases, 162 failed, 279 passed; after **442 cases, 163 failed, 279 passed**; `-k contract` 156 -> 157 passed.
  HA-2 probe file: before 71 cases, 24 failed, 47 passed; after **77 cases, 25 failed, 52 passed** (contract 22 -> 23).

### model.py on the r13 sketch (`python3 -I review-ic-r10/model/model.py <copy dir>`; exit 0)
Byte-identical to `review-ic-r10/model/run-fix.txt` (`cmp` equal, orchestrator and checker): 0 real walker hits; only
the known stub artifact `f_locals[frame].f_locals[kit]` (Out of model 1).

### Check round ic12c1 (fresh, general-purpose, model opus, read agents/gsd-plan-checker.md first; one pass)
VERDICT: ISSUES FOUND (0 BLOCKER, 3 WARNING, 0 INFO) (`PLAN-CHECK-ic12c1.md`). All 5 ruled items present and verified
(PG4b re-run equal, assertion red; J12 str-sorted red by its own assertion with `__lt__` first; counts, Sizing, model,
scripts, S-489 grep clean). R2C1-01..04, 06 closed.
- IC12-01 WARNING: Task 1 `<verify>`/`<done>` (:505, :507) still check `'^(R|H|G[12]|S|V|J)'`, which misses G4 (now a Task 1 red-first row; 43 saved, 42 checked). Fix: `'^(R|H|G[124]|S|V|J)'` in both. (Orchestrator confirmed by grep.)
- IC12-02 WARNING: the guide copy (:523) names the plan-only anchor "N-118" (opener and item 6); EXTENSION-GUIDE.md has no N-118. Fix: name the heading `Registration proof (HA-2, 0.5.0)`. (This wording came from the ruling itself.)
- IC12-03 WARNING: Out of model item 2 (:782), copied into guide section 6, points to the plan's Design "The walk" (:283), not carried by section 6 (same class as R2C1-03, since r12). Fix: in the guide copy item 2's parenthetical reads "(r6, B1)", or section 6 adds "The walk".

### Seal
NOT SEALED (D-2861: not forced). GSD gate: plan-open attempt dc78e1e0911da115cc7e62bfb599b9b6 (no prior seal to
remove), plan-check-record cycle 1 begin (over aeea5e1) / finish `issues` (0 blockers, 3 warnings), plan-abort with the
ic12c1 reason; plan-seal not run, so there is no `.gsd-stage-plan.done.json` to commit (no seal path / sha256). Plan
sha256 at r13: 766f8b72102efdfa9eb60d95aa011d710296cd4fc9e40b103015496be64d726f. `.git/info/exclude` holds only
`*.lock` and `.gsd-plan-check*`; the attempt's open record was never committed.

### Plan size and hours
`261202-8y5-PLAN.md`: 1,273 lines, 204,520 bytes (r12: 1,262 / 202,396; +2,124 B). Build 13.5-14 agent-hours (Task 2
~8 h with MP49). Evidence: 77 probe run files (9,971 lines).

### Questions
One appended to QUESTIONS-hub-ha1.md ("Proceeding on the recommendations unless you say"): HA-IC3-Q1 (route for the
three ic12c1 text WARNINGs: recommendation, item check, then one small fold + one checker pass + seal).

### Deviations
1. Not sealed: the single checker pass found 3 WARNINGs; per D-2861 no revise or re-check loop was run.
2. INFO 06 went as a sibling case `str-sorted` (planner's call), not a change to `str-names`, so N-136's view path stays covered.
3. IC12-02 is caused by wording the ruling prescribed ("subsection N-118"); applied as ruled.

### S-489 wording grep
`bypass|rogue|hostile|attack|exploit|malicious|leak` over every added plan/probe line: 0 hits (orchestrator and
ic12c1). Hits only in verbatim review inputs and briefs quoting the rule.

### gitleaks
gitleaks 8.30.1 from the official GitHub release tarball (linux x64), sha256
551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb checked OK against `gitleaks_8.30.1_checksums.txt`;
`gitleaks version` -> 8.30.1 before any fold work. `gitleaks detect --source . --log-opts=8906ad43..HEAD`: `no leaks
found` before each push (f209a97, aeea5e1) and again on the commit carrying this report.

### Wall time
Start 19:38Z; r13 committed ~19:51Z; ic12c1 done ~19:54Z; report ~19:56Z (~18 min).

### Tokens (subagents, as reported by the harness; the orchestrator's own count is not visible)
| agent | model | tokens | tool uses | wall |
|---|---|---|---|---|
| planner r13 | opus | 176,771 | 57 | 8.8 min |
| checker ic12c1 | opus | 149,034 | 24 | 4.1 min |
| total | | 325,805 | 81 | |

## Forced seal (D-2872)

Scheduled step: apply exactly the lead's three mechanical fixes (IC12-01..03 from `PLAN-CHECK-ic12c1.md`) to r13
(ae51fb6), re-run the plan scripts that read the edited lines, then seal through the GSD gate with NO checker pass, by
ruling D-2872 ("Apply the 3 mechanical fixes ... then seal with NO further checker pass (forced seal, cite D-2872). The
triager's narrow re-check covers it."). No library code, no tests, no planner, no plan checker.

### Result
DONE. All three fixes are in the plan; every script exits as required; sealed with `check: {outcome: no_record}`. The
gate did not refuse a seal without a check cycle (it records `no_record` and seals), so no plan-check-record was
written: no checker cycle is recorded for this attempt, and none ran.

### HEADs
- YahirReusableBot-cloud `cloud/hub-ha1-tapcontext`: fast-forward from ae51fb6; one commit (plan, PLAN-CHECK.md, seal
  file, this report).
- yahir-rig: master e8ae22d (read-only; `docs/triage/precheck-redruns.py`; `YAHIR_RIG` exported for every script).
- yahir-gsd: origin/personal 53c2638 (`npm ci` + `npm run build:lib` local only; gsd-core 1.13.0).

### Fixes -> plan lines (before at ae51fb6 / after)
| fix | line(s) | before | after |
|---|---|---|---|
| IC12-01 | :505 `<verify>`, :507 `<done>` | `redruns.sh check '^(R|H|G[12]|S|V|J)'` | `redruns.sh check '^(R|H|G[124]|S|V|J)'` (both) |
| IC12-02 | :523 Task 3 action, opener | `(items 1-14; N-118 continues it with 9-13)` | `(items 1-14; the subsection "Registration proof (HA-2, 0.5.0)" continues it with 9-13)` |
| IC12-02 | :523 Task 3 action, item 6 | `HA-2's `registration_proof` (subsection N-118) has its own items 9-13` | `HA-2's `registration_proof` (subsection "Registration proof (HA-2, 0.5.0)") has its own items 9-13` (the guide heading N-118 writes, :1104) |
| IC12-03 | :523 Task 3 action, section 6 list | `the TapContext surface and the three call/failure tables of this plan's Design` | `the TapContext surface, the walk (its included and excluded edges, from this plan's Design "The walk"; D-2872) and the three call/failure tables of this plan's Design` |
| IC12-03 | :523 Task 3 action, re-pointed items | `... item 7's parenthetical reads "(v2's own Out of model list in this guide)",` | `... item 7's parenthetical reads "(v2's own Out of model list in this guide)" and item 2's parenthetical reads "(r6, B1; the walk, in this subsection)" (D-2872),` |
| log | :1275-1278 (new) | none | `r13 + D-2872 (mechanical fixes after ic12c1, ...)` entry; counts and anchors unchanged |

The plan's own Out of model item 2 (:782) is unchanged (only the guide copy is re-pointed). No anchor row, count,
Mandated line or plan script changed (the edits touch no anchor text and no table cell). Plan: 1,278 lines, 205,233
bytes (r13: 1,273 / 204,520; +713 B).

### Scripts (at the fixed plan; YAHIR_RIG=/home/user/yahir-rig exported)
| command | exit | count |
|---|---|---|
| `anchor-sweep.sh` (plan mode) | 0 | `# 143 sed rows, 0 failing; mode: plan` |
| `anchor-sweep.sh --build` | 1 (by design) | `# 143 sed rows, 133 failing` |
| `change-list.sh` | 0 | `# 14 files covered, 0 omission(s)` |
| `selftest.sh` | 0 | `# selftest: every planted failure caught, every control clean` |
| `redruns.sh check '^P'` | 0 | `# 66 red row(s), 6 guard row(s) selected, 0 failing` |
| `redruns.sh check '^PG4'` | 0 | `# 1 red row(s), 1 guard row(s) selected, 0 failing` (PG4b's saved `runs/G4-one_token.txt`: exit 1, one FAILED id `[one_token]`, `E AssertionError: G4: two open taps did not each get one ack: response calls per tap=(0, 1)`: an assertion red) |
| `redruns.sh check '^(R|H|G[124]|S|V|J)'` (Task 1's new selector) | 1 (by design: build files absent at the plan head) | `# 39 red row(s), 4 guard row(s) selected, 43 failing`; 43 rows = Task 1's 43 saved files, G4 now among them (`G4 red no saved file at .../red-runs/G4.txt`); the old selector picked 42 |
| `redruns.sh check` (all rows) | 1 (by design) | `# 154 red row(s), 11 guard row(s) selected, 93 failing` |
| `python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check <PLAN> --json` | 0 | `{"q2": [], "rows": 154, "build": 88}` |

### GSD gate (GSD_TEXT_MODE=1, `node /home/user/yahir-gsd/gsd-core/bin/gsd-tools.cjs`)
- `milestone plan-open .planning/quick/261202-8y5-ha1-tapcontext --owner plan-phase`: exit 0,
  `{"ok": true, "owner": "plan-phase", "attempt": "69c72fe71c7e77f1741eae31e84cc780", "run": "f1c7204ed7660e42f8672afc98babb47", "removed_seal": false, "cleared_stale_claim": false}`.
- No `plan-check-record` (no checker ran; the gate did not ask for one).
- `milestone plan-seal .planning/quick/261202-8y5-ha1-tapcontext --exit-kind plan-phase`: exit 0,
  `{"ok": true, "mode": "not_required", "outcome": "not_required", "check": {"outcome": "no_record"}, "seal": "<repo>/.planning/quick/261202-8y5-ha1-tapcontext/.gsd-stage-plan.done.json"}`.
  `no_record` is the honest state: sealed by ruling D-2872 with no checker pass after ic12c1.

### Seal
SEALED by ruling D-2872 (forced, no checker pass). Committed seal file
`.planning/quick/261202-8y5-ha1-tapcontext/.gsd-stage-plan.done.json`, sha256
7d9f84939ecb8c88367fd0badc1bdf51f72ed81efeaa348648a82ce27f19d666 (head_sha ae51fb6, plan digest
c69220c3fd37c3fd2e663e3a9606577e336138876d6b27637be246e631d8d0ea = `sha256sum` of the plan; r13 was 766f8b72...d726f).
Read before commit: stage/phase/exit kind, an mtime, head sha, timestamp, plan digest, review `not_required`, check
`no_record`; no credential, no host path. `.git/info/exclude` holds only `*.lock` and `.gsd-plan-check*`; the attempt's
open record was consumed by the seal (never committed). PLAN-CHECK.md carries the line "Sealed by ruling D-2872 (no
checker pass after ic12c1; IC12-01..03 applied as mechanical fixes)."

### Wording check (S-489)
Added lines (plan, PLAN-CHECK.md, this section) grep -i for the six S-489 words: no hit.

### Questions
None (no HA-S13-Q1).

### Wall time and tokens
About 4 minutes wall (20:02-20:06 UTC). Token counts are not visible to this session.
