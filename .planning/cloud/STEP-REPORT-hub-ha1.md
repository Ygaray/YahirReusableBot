RESULT: DONE (HA-2 fold)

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
