VERDICT: ISSUES FOUND (1 BLOCKER, 0 WARNING, 6 INFO)

# Plan check r3 (FRESH): quick 261202-8y5, hub HA-1 (`slot_contributor` + `TapContext`, D-2818)

Checked: `261202-8y5-PLAN.md` (841 lines, 118,518 bytes, revision r2 at 0478c06 on 15d2c8451) against `BRIEF.md`,
`CHECKER-BRIEF.md` (round 3), the consumer (GSD-alert-bot 4c1b459, read-only: `01-01-PLAN.md` :196 and Task 2 :303,
`01-04-PLAN.md` :40 and :429, `01-CONTEXT.md` :481 and :584), v2's sealed plan and BASE `panelkit.py`, and discord.py
2.7.1 in `.venv`. PLAN-CHECK-r1.md and -r2.md were read only for their item lists. This file is the only one I
wrote in the task dir. My import of the probe module from a scratch script created
`red-probes/__pycache__/test_ha1_probe.cpython-313.pyc` (gitignored). I deleted it, so the directory now holds only
the planner's three .pyc files. No commits, no network. My own probes are in the session scratchpad, and their
outputs are quoted below.

## What I re-ran (from /home/user/YahirReusableBot-cloud)

| command | plan says | observed |
|---|---|---|
| `bash .../anchor-sweep.sh` (plan mode) | exit 0, 87 rows | exit 0, `# 87 sed rows, 0 failing; mode: plan (base 15d2c8451 + v2 mandated lines + HA-1 mandated lines)` |
| `bash .../anchor-sweep.sh --build` | exit 1, 82 of 87 | exit 1, `# 87 sed rows, 82 failing; mode: --build (real files)` |
| `bash .../change-list.sh` | exit 0 | exit 0, `# 9 files covered, 0 omission(s)` |
| `bash .../selftest.sh` | exit 0 | exit 0. All planted failures are caught, including the new MP-reason cases ("MP file, listed row red for another reason", "MP marker with no reason to check") |
| `bash .../redruns.sh check '^P'` | exit 0 (26 red, 5 guard) | exit 0, `# 26 red row(s), 5 guard row(s) selected, 0 failing` |
| `bash .../redruns.sh check` | exit 1 (build files absent) | exit 1, `# 73 red row(s), 9 guard row(s) selected, 51 failing`. Every failure is a missing red-runs/ file |
| `uv run --frozen pytest -q -p no:cacheprovider .../red-probes/test_ha1_probe.py` | 92 failed, 127 passed | `92 failed, 127 passed`. No FAILED id carries `contract` |
| `-k` samples: H11 `finish_any_order`, R10 `no_detach`, R10 `no_clear`, R8 `labels_direct`; R10 and H11 `contract` | red for own reason / green | Each `E` line equals the plan's quoted text (PH11, PR10, PR10b, PR8). R10 contract `7 passed`, H11 contract `1 passed` |
| `uv run --frozen python .../red-probes/frames_probe.py` | exit 0, = frames-contract.txt | exit 0. Differs from the saved file only in log timestamps and the `$` header. Section (5): tb[1..5] `locals=[]` after `_detach`, tb[6] `by_name` kept |
| S-489 word list over the task dir | none in planner files | Hits only in BRIEF.md (5 lines) and CHECKER-BRIEF.md (1 line), where the rule is quoted |

## r2 items: closure check

| r2 item | closed? | evidence (my runs) |
|---|---|---|
| R2-01 BLOCKER | **closed** | `_attempt` -> `_describe` -> `_detach` (sketch :221-275). My probe, contract sketch with the plan's harness: case (a) is a PanelKit whose `registry.by_name` records its LookupError and re-raises. Case (b) records one exception and raises a new `KeyError from e`. Both give one `TapError` (`TapContext.ack failed: LookupError: r` / `KeyError: other`), and `walk(recorded) == []`. On Python 3.13 the recorded app frame's `f_back` chain is `_build_command_buttons`, `_build_children`, `build_render_view`, `_render`, `_op_ack`, all `locals=[]`, and the chain ends there. The premise "no `except` between `_attempt` and an app call" holds at BASE: panelkit.py has no try/except on :414-460, and :667-669 is the off-loop check, which runs before any app call. v2's Mandated panelkit lines add none on that path. R10 covers 7 params, and MP20/MP21 are listed. See R3-02 for the wording of the `f_back` exclusion. |
| R2-02 WARNING | **closed** | `_TapState.first` is set only after a successful first response (sketch :310-361). `_order_refusal` runs in `_surface` before `_attempt`, and no `await` falls between them. The fake files a bind under `REPLY_ID` 7001 after `send_message` (harness :234, :276-287). `finish_after_reply-refused` is in `CASES`, so R2-R5 and H4 cover it. H11 is red on `finish_any_order` with the quoted text and green on `contract`. MP22, T-HA1-08 and the Design table row are present. Not tested: `finish(view=None)` after a reply. It takes the same `_order_refusal` path, so no item is raised. |
| R2-03 INFO | closed | The `CASES` paragraph now follows the full table (plan :204). |
| R2-04 INFO | closed | The concurrency text matches 2.7.1 (plan :226-231). |
| R2-05 INFO | closed | The redruns.sh MP check now reads each listed row's reasons, and selftest plants both negative cases. |
| R2-06 INFO | closed | 100 cases recomputed and correct (R2-R5 and H4 over 11 `CASES` = 55, plus R1 1, R9 5, R10 7, H5 7, H10 9, and 16 single cases). PC's 95 is correct. Task 2 `<files>` lists V36, V41, G1 and G2. The r2 revision added new count slips: see R3-04. |
| R2-07 INFO | closed (macros added) | The plan size is still 118,518 bytes. That is under the 120 KB target with little margin (R3-04). |
| R2-08 INFO | closed | Clean again. |

## BLOCKER

**R3-01 [surface vs consumer use] `finish(view=None)` keeps the card's buttons. The consumer documents
`view=None` as removing them, and its stale-card path depends on that.**
- Required property: every TapContext member behaves the way the consumer's plans use it (brief item 3). Where
  the hub's meaning differs, the difference is either resolved or put to the owner before the build.
- Where: Public surface `TapContext.finish` (plan :90, "`view=None`: sends NO view argument, so the message keeps
  its components"). Also the Design table row `finish(embed, content, None)` (:200, "no view argument (components
  unchanged)"), the CHANGELOG entry (:543, "`None` leaves the components") and H2 (:456).
- Consumer evidence (4c1b459). `01-CONTEXT.md:584` (HA-1 row): "`finish(*, embed, content, view: "clone" | None)`
  (also valid as the first response when there was no `ack`, as on the stale-card path; `view=None` removes the
  buttons ...)". `01-CONTEXT.md:481` D-50 (2): the stale card is edited "with `view=None`". `01-04-PLAN.md:40` (I7):
  "`tap.finish(embed=None, content=STALE_CARD, view=None)` ... with its buttons removed". `01-04-PLAN.md:429`:
  "(HA-1, D-58: removes that card's buttons and replaces its content in the same response ...)".
- Effect if built as written: after a restart, a tap on an old card gets its content replaced, but its slot buttons
  stay live. Every later tap repeats the stale-card path. App code cannot remove them any other way, because it has
  no discord import (D-57). The consumer's I7 cannot be met. In discord.py 2.7.1, `edit_message(view=None)` removes
  the components and files nothing (interactions.py:1211-1212 `prevent_view_updates_for`, :1250 `if view and ...`).
  So removing components is not a bind.
- Why the plan chose this: v2's AST rule 1 accepts only a direct `_bindable(...)` call as a `view=` argument
  (plan :90).
- Exact fix (one route; any route that makes the property hold counts):
  - (a) `_op_finish`'s None branch passes `view=None` explicitly on both calls. v2's rule 1 is amended to accept the
    `None` constant as a non-bind `view=` argument, at pinned keys only. This narrows v2's rule rather than loosening
    it: a constant `None` binds nothing. The amendment needs a v2-table row, a row (H2 or a new H12: the call carries
    `view=None` and nothing is filed for the message) and an MP that drops the argument. Update the surface, the
    Design table, the CHANGELOG and EXTENSION-GUIDE text, and add an anchor row.
  - (b) Keep the current meaning. Add `HA1-Q2` to QUESTIONS-draft.md: the consumer's D-50 (2) and I7 must change, or
    the hub gains another removal value. State the gap in the CHANGELOG.

  Either way the Design must say what a later tap on that card does.

## WARNING

None.

## INFO

**R3-02 [Out of model 2 wording] The reason given for excluding `f_back` is not accurate.**
- Plan :517-518 says "`f_back` stays excluded in general: `_attempt` and the frames above it are live". Once the
  tap ends they are finished frames, not live ones.
- Self-caught case (R10 `self-caught`): nothing is cleared. The app frame's `f_back` is `_build_command_buttons`,
  which keeps `self` = PanelKit after it finishes.
- Python 3.12 (the hub's `requires-python = ">=3.12"`): a cleared frame's `f_back` still links upward. My pure-Python
  check of the same `_attempt -> coroutine -> sync -> genexpr -> app` shape, run with `/usr/bin/python3.12`, printed
  `up: attempt ['app', 'f', 'r', 'state', 'tb']` after `asyncio.run` returned. On 3.13 the chain stops at the first
  cleared frame.
- `f_back` remains an excluded edge, and the consumer's gate (fold-r3-bc A2) forbids `tb_frame` and `f_locals`. So
  no clause is affected. Out of model items 1-5 go verbatim into EXTENSION-GUIDE, though.
- Fix: reword item 2 to say that `f_back` reaches finished hub frames that hold discord objects (name both cases),
  and state that the probes ran on CPython 3.13.

**R3-03 [MP precision] MP8, MP16, PR8 and PR9b each revert two layers.**
- Each one combines `labels_direct` or `labels_raw` with `_attempt` skipping `_detach` (sketch :230). Table (B)'s
  note says each MP is "ONE edit, the named one".
- With `_detach` in place, the `_labels_result` catching frame is not shown to carry R8 on its own. Without
  `_detach`, R8 stays green because `_labels_result` catches. Each layer alone is redundant for R8.
- Fix: state in the clause map and the table (B) note that R8 (and R9 `labels-list-subclass`) is held by two layers,
  and that these MPs revert both.

**R3-04 [bookkeeping] Counts that the r2 revision did not update.**
- R2 row (:446) says "[`CASES`, 10 op x failure cases]", but `CASES` has 11 (probe :90-95).
- Sizing (:798) says "19 mutation worktrees", but there are 22 MPs. The r2 note covers the hours but not the count.
- The plan is 118,518 bytes, about 1.5 KB under the 120 KB target. Fold R3-01 compactly.

**R3-05 [Design wording] `_detach`'s run stops at the first frame outside the hub and discord.py modules
(`_is_hub_frame`, sketch :246-252). The Design (:170) says it stops at "the first app frame".**
- The two differ only if a stdlib frame sits between hub frames on the path. The BASE build path has none
  (panelkit.py :414-460, :636-681), so nothing breaks today.
- Fix: say "the first frame outside `yahir_reusable_bot.*` / `discord*`", and name the module test the build uses.
  The sketch also lists its own `__name__`.

**R3-06 [surface typing] The consumer's HA-1 row types `message_id: int | None` (`01-CONTEXT.md:584`). The plan gives
`int`, because the callback returns when `interaction.message is None`.** The two are compatible (narrower). Fix
(optional): state the narrowing in EXTENSION-GUIDE §6 so the consumer can drop its `None` branch.

**R3-07 [S-489] The planner's files are clean.** The only word-list hits are the quoted rule in BRIEF.md and
CHECKER-BRIEF.md. This file avoids the list.

Verified sound (no item):
- Build gate: frontmatter, Task 1 precondition, V-1..V-9.
- 3 tasks, each with files, action, verify, fails_when and done. Red-first order.
- HA-2 is out of scope (Out of model 6).
- CHANGELOG is minor and additive under 0.5.0 (HA1-Q1).
- S7-S9 bind sites and v2's pinned list grows to 9.
- The walker predicate fires on stand-ins built on real discord.py classes and on the real exceptions (G1, G2).
- `_describe` and `_plain` run no app method.
- The ack/finish/reply_ephemeral order and failure table, apart from R3-01.

## Structured issues

```yaml
issues:
  - {id: R3-01, plan: "01", dimension: requirement_coverage, severity: blocker, task: 2, required_property: "finish(view=None) means what the consumer's plans use it for (remove the card's buttons), or the difference is put to the owner", fix_hint: "send view=None explicitly with a v2 rule-1 amendment for the None constant, plus a row and an MP; or HA1-Q2 plus a stated gap"}
  - {id: R3-02, plan: "01", dimension: out_of_model, severity: info, required_property: "each excluded edge has an accurate reason"}
  - {id: R3-03, plan: "01", dimension: verification_derivation, severity: info, required_property: "each MP is the one edit it is described as"}
  - {id: R3-04, plan: "01", dimension: task_completeness, severity: info}
  - {id: R3-05, plan: "01", dimension: documentation, severity: info}
  - {id: R3-06, plan: "01", dimension: interface, severity: info}
  - {id: R3-07, plan: null, dimension: wording, severity: info}
```

## Recommendation

Send the plan back to the planner for R3-01 only. Every r1 and r2 item is closed; I re-ran R2-01's `_detach` and
frame-clearing evidence and R2-02's reply-then-finish refusal myself. R3-01 surfaced because the consumer's 01-04 and
01-CONTEXT use `finish(view=None)` to remove buttons, and earlier rounds checked only 01-01. The INFO items are text
fixes that can ride along with it.
