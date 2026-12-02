RESULT: PARTIAL (round cap reached: check round 3 found 1 BLOCKER (R3-01, finish(view=None) kept the buttons); revision r3 fixed it but no 4th check round is allowed, so the plan is NOT sealed and no seal file exists)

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
