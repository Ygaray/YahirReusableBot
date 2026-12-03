VERDICT: ISSUES FOUND (1 BLOCKER, 1 WARNING, 6 INFO)

# Plan check r2 (FRESH): quick 261202-8y5, hub HA-1 (`slot_contributor` + `TapContext`, D-2818)

Checked: `261202-8y5-PLAN.md` (781 lines, 117,062 bytes, revision r1 at 732d1a8 on 15d2c8451) against `BRIEF.md`,
`CHECKER-BRIEF.md` (round 2), the consumer (GSD-alert-bot 4c1b459: `01-01-PLAN.md` interfaces :196 and Task 2
`new_view` / `on_tap`; `fold-r3-bc.md` part A), v2's sealed plan (`261202-1na-PLAN.md`: Derived bind-site list,
R40/R41, rule 1 = `view=` keyword sites only) and discord.py 2.7.1 in `.venv`. PLAN-CHECK-r1.md was read only for its
item list. Nothing edited except this file; no commits; no network. My extra probe is in the session scratchpad
(`p2/probe_kit_inputs.py`), not in this dir; its source and output are summarised under R2-01.

## What I re-ran (from /home/user/YahirReusableBot-cloud)

| command | plan says | observed |
|---|---|---|
| `bash .../anchor-sweep.sh` (plan mode) | exit 0, 81 rows | exit 0, `# 81 sed rows, 0 failing; mode: plan (base 15d2c8451 + v2 mandated lines + HA-1 mandated lines)` |
| `bash .../anchor-sweep.sh --build` | exit 1, 76 of 81 | exit 1, `# 81 sed rows, 76 failing` |
| `bash .../change-list.sh` | exit 0 | exit 0, `# 9 files covered, 0 omission(s)` |
| `bash .../selftest.sh` | exit 0 | exit 0, `# selftest: every planted failure caught, every control clean`; `git status` unchanged after |
| `bash .../redruns.sh check '^P'` | exit 0 (23 red, 5 guard) | exit 0, `# 23 red row(s), 5 guard row(s) selected, 0 failing` |
| `bash .../redruns.sh check` | exit 1 (build files absent) | exit 1, `# 65 red row(s), 9 guard row(s) selected, 46 failing` (every failure a missing red-runs/ file) |
| `uv run --frozen pytest -q -p no:cacheprovider .../red-probes/test_ha1_probe.py` | 80 failed, 106 passed | `80 failed, 106 passed`; 0 FAILED ids carry `contract`; every FAILED id is a variant case of its own row |
| sample `-k`: R9 `labels_raw`, H5 `labels_unchecked`, H10 `factory_unchecked`, R9 `contract` | red for own reason / green | each `E` line equals the plan's quoted text (PR9b, PH5b, PH10); R9 contract `5 passed` |
| `uv run --frozen python .../red-probes/frames_probe.py` | exit 0, = frames-contract.txt | exit 0; stdout differs from the saved file only in log timestamps |
| S-489 word list over the task dir | none in planner files | hits only in BRIEF.md (5) and CHECKER-BRIEF.md (1), where the rule is quoted |

## r1 items: closure check

| r1 item | closed? | evidence |
|---|---|---|
| R1-01 BLOCKER | closed for the inputs it named | `_plain` runs before `_attempt` (sketch :121-131, :188-210); `_label_specs` runs inside `_labels_result`'s try (sketch :365-392); `_describe` reads the C-level name and `BaseException.__str__` on exact str/int args (sketch :226-241). Probe: the five R9 params green on `contract`, red on `no_plain` / `labels_raw` / `describe_str`. MP15-MP17, truths 4/5, T-HA1-07 updated. A further input of the same class remains open: R2-01. |
| R1-02 WARNING | closed | Task 1 `<automated>` is `redruns.sh check '^(R\|H\|G\|S\|V)'`; every task has `<fails_when>`. |
| R1-03 WARNING | closed | `CASES` (10, probe :89-94) drives R2-R5 and H4; FAILED ids include `finish_after_ack-*`, `finish_first-*`, `reply_before-http`, `reply_after-http`. |
| R1-04 WARNING | closed | MP14 (rows `H4 R2`) in table (B) and the clause map. |
| R1-05 WARNING | closed | H5 over 7 shapes, H10 over 9 cases, probe variants PH5b / PH10 red as quoted; MP18, MP19. |
| R1-06 WARNING | closed | Task 2 action re-saves V36, V41, G1, G2 after the fix commit; the cells say so (see R2-06 for the `<files>` list). |
| R1-07..R1-13 INFO | closed | `walk()` raises at its limit (harness :157-158); partial / deque / mappingproxy edges (harness :110-116) and Out of model 2 names the rest; MP env text in Task 2; `depends_on: []`; N-67 Plug-Point row; shared note above table (B); S-489 clean. |

## BLOCKER

**R2-01 [D-2818 traceback channel] PanelKit's other app inputs run inside the hub frames that hold the interaction,
kit and clone; the plan says no app code does, and Out of model does not name them.**
- Required property: every piece of app code that runs on the tap path runs under a hub frame chain where no
  frame on a resulting traceback holds a discord object, or the plan names the exception under Out of model, with
  the D-2818 owner's agreement.
- Where: Design "The raise path" ("App exceptions do not reach it in the first place: all app code on the tap path
  runs in `_plain` (none ...), `_labels_result` and `_run_tap`"); must_haves truth 5 ("no method of an app object
  runs in a hub frame that holds a discord object"); T-HA1-07; Out of model 1-8 (none covers it).
- Why it holds: `_attempt -> _op_ack/_op_finish -> _render -> PanelKit.build_render_view -> _build_children` runs,
  besides the slot contributor, `getattr(self._registry, "by_name", {})`, iteration of `command_names`,
  `name in by_name`, `self._labels[name]`, `self._emoji.get(name)`, `self._command_rows[name]` (panelkit.py:422-437)
  and every other contributor the app passed (:453-454). Each is an app-supplied object. An exception from any of
  them passes up through `build_render_view`, `_render`, `_op_*` and `_attempt`. HA-1 cannot catch it closer, because
  it starts inside v2's frames.
- Evidence (contract sketch, the plan's own harness and walker): a PanelKit whose `registry` is a plain app class
  with a `by_name` property that, once on_tap starts, records its exception and re-raises. Result:
  `caught: [('TapError', ('TapContext.ack failed: LookupError: app registry',))]` (one class holds) and
  `walk(tb_roots(recorded))` = `['e.__traceback__[0:_attempt].f_locals[state].interaction -> FakeInteraction',
  'e.__traceback__[2:_render].f_locals[kit] -> PanelKit', 'e.__traceback__[3:build_render_view].f_locals[view] ->
  PanelCloneView', 'e.__traceback__[4:_build_children].f_locals[items][0] -> _SlotButton']`. That is the same route
  R1-01 route 1 closed for `labels`.
- Exact fix (one route; any change that makes the property hold counts): (a) Out of model gets a new item: "the
  kit's other inputs (`registry`, `command_names`, `labels`, `emoji`, `command_rows`) and every other contributor run
  inside v2's `build_render_view` while a TapContext renders. Their exceptions' tracebacks hold the hub's render
  frames. Contributors return discord.py items, so they are app code that imports discord (item 1). The mapping
  inputs are covered only when they are exact builtins (the consumer passes `SimpleNamespace(by_name={})`, `()`, `{}`,
  `{}`)". Correct truth 5, the Design sentence and T-HA1-07 to match. Add `HA1-Q2` to QUESTIONS-draft.md, because
  this narrows D-2818 and fold-r3-bc A calls any further form of the class a redesign trigger. Or (b) `_render`
  refuses with a TapError before building when the kit's mapping inputs are not exact `dict` / `tuple` / `list` /
  `SimpleNamespace` values. Add a row and an MP for that check (it reads the kit's private attributes, so name it in
  the v2 table). With either route, add a row that pins the boundary you choose: the probe above, red on the
  pre-fix sketch.

## WARNING

**R2-02 [surface semantics] `finish` after a `reply_ephemeral`-first response edits the ephemeral reply, not the
tapped card, and files the clone under the reply's message id. The harness cannot show this.**
- Required property: `finish` edits the tapped message, or it refuses with a TapError and sends nothing, in every
  response order the surface allows (brief item 3, "already-responded").
- Evidence: the Design table has the `finish ... responded (after ack)` row only. `_op_finish` uses
  `interaction.response.is_done()` alone to pick `edit_original_response` (sketch :275-296). In discord.py 2.7.1,
  `edit_original_response` PATCHes `.../messages/@original` (webhook/async_.py:484-529). After a type-4
  `send_message` response, `@original` is the new ephemeral message, and the view is filed as
  `store_view(view, message.id)` with the returned message's id (interactions.py:612-618). The harness's
  `FakeInteraction.edit_original_response` always files under `self.message.id`, the tapped card (harness :272-281).
  No `CASES` entry covers reply-then-finish (probe :89-94). The consumer's tracer replies and then returns (01-01
  :303 step 1). A hub caller that replies first and then finishes would rewrite its own ephemeral note with the
  panel clone.
- Exact fix: `_TapState` records the kind of the first response (`ack`/`finish` edit vs `reply`). After a
  reply-only response, `finish` returns the refusal text `TapContext.finish: the tap's response was an ephemeral
  reply; finish edits only after ack; nothing was sent.` and makes no Discord call (or the plan defines another
  behaviour). Make the fake mirror discord.py: after `send_message`, `edit_original_response` edits and files under
  a new message id. Add `finish_after_reply-refused` to `CASES` (or an H row) with a probe variant, a red run, an MP,
  and a line in the ack/finish table and EXTENSION-GUIDE text.

## INFO

**R2-03 [doc] The Design table is split.** Plan :183-187: the `CASES` paragraph sits between the
`reply_ephemeral(text)` row and the `| any of the three | tap closed ... |` row. That last row renders as an orphan
line. Task 3 copies "the three call/failure tables" into EXTENSION-GUIDE §6. Fix: move the paragraph below the table.

**R2-04 [concurrency wording] "discord.py's response-type check decides" is not what 2.7.1 does.**
`InteractionResponse.edit_message` checks `_response_type` before its awaited HTTP call and sets it after
(interactions.py, the check ~:1197, the set ~:1242). So under `gather(tap.ack(...), tap.reply_ephemeral(...))` both
requests go out. Discord rejects the second (an HTTPException, so a TapError still results). Also `state.clone` is
unset while the ack awaits, so a concurrent `finish(view="clone")` renders a fresh clone. Fix: reword. Optionally add
a per-tap "a call is in flight" refusal.

**R2-05 [redruns MP check] MP rows are checked for "some FAILED id of the listed row", not for that row's
reason** (redruns.sh header, "MP rows - for each listed row, at least one FAILED id"). An MP edit that breaks the
module in some other way, for example an AttributeError, still counts as proof. This is inherited from v2. Fix: also
require each MP failure section's `E` line to match the listed row's probe reason (the PRn/PHn marker).

**R2-06 [bookkeeping] Two small mismatches.** Sizing says "88 cases". The parametrisation gives 87: 82 cases
matching `contract` (PC's own count) plus G1-G4 and S1. Task 2 `<files>` lists `red-runs/MP*.txt` only, but its
action and `<done>` also re-save and commit V36, V41, G1 and G2. Fix: 87, and add the four guard files to `<files>`.

**R2-07 [size] 117,062 bytes** (r0: 105,705). That is under the 120 KB target and about half of v2's 228,998, but
not "well under". The growth comes from the r1 rows. Fix (optional): drop the repeated `uv run ... -k` prefix in
table (A) cells by moving it to a shared note.

**R2-08 [S-489] Planner files are clean.** The only word-list hits are the quoted rule in BRIEF.md and
CHECKER-BRIEF.md. This file avoids the list too.

Verified sound (no item): the build gate (frontmatter, Task 1 precondition, V-1..V-9 rows); `depends_on: []`;
3 tasks with files/action/verify/fails_when/done; red-first; HA-2 out of scope (Out of model 6); CHANGELOG minor and
additive under 0.5.0 (HA1-Q1); sizing and hours; the S7-S9 keys follow v2's `file:function:callee` form and rule 1's
`view=`-keyword derivation (reply's `send_message`/`followup.send` carry no `view=`, so they are not sites); the
consumer's calls match the surface (`ack(embed=dict, content=str, disabled=True)`, `finish(..., view="clone")`,
`reply_ephemeral(str)`, labels entries `(str, bool)`/None built from f-strings and `==`); the walker predicate fires
on stand-ins built on real discord.py classes and on the REAL `InteractionResponded`/`NotFound`/`HTTPException`.

## Structured issues

```yaml
issues:
  - {id: R2-01, plan: "01", dimension: contract_d2818, severity: blocker, task: 2, required_property: "App code on the tap path runs under no hub frame holding a discord object, or the exception is named under Out of model with the owner's agreement", fix_hint: "Out of model item + HA1-Q2 + truth 5/Design/T-HA1-07 corrected, or an exact-type precheck in _render; a row pinning the chosen boundary"}
  - {id: R2-02, plan: "01", dimension: requirement_coverage, severity: warning, task: 2, required_property: "finish edits the tapped message or refuses, in every response order", fix_hint: "record first response kind; refuse finish after a reply-only response; fake mirrors @original; CASES finish_after_reply-refused + MP"}
  - {id: R2-03, plan: "01", dimension: documentation, severity: info}
  - {id: R2-04, plan: "01", dimension: concurrency, severity: info}
  - {id: R2-05, plan: "01", dimension: verification_derivation, severity: info}
  - {id: R2-06, plan: "01", dimension: task_completeness, severity: info, task: 2}
  - {id: R2-07, plan: "01", dimension: scope_sanity, severity: info}
  - {id: R2-08, plan: null, dimension: wording, severity: info}
```

## Recommendation

Back to the planner. Every r1 item is closed. R2-01 is the same property as R1-01, reached through the kit's other
inputs. It needs a scope decision (Out of model plus an owner question) or an exact-type precheck, not another wrapper
frame. R2-02 adds one case and corrects the fake. The INFO items are small text fixes.
