VERDICT: ISSUES FOUND (1 BLOCKER, 5 WARNING, 7 INFO)

# Plan check r1 (FRESH): quick 261202-8y5, hub HA-1 (`slot_contributor` + `TapContext`, D-2818)

Checked: `261202-8y5-PLAN.md` (702 lines, 105,705 bytes, at commit 0e2285d on 15d2c8451) against `BRIEF.md`, the
consumer's ask (GSD-alert-bot 4c1b459: `01-01-PLAN.md` :196 interfaces, :294 `new_view`, :303 `on_tap`;
`docs/reviews/code-alerts-p1-plan/fold-r3-bc.md` A1-A4), and v2's sealed plan (`261202-1na-PLAN.md`: bind-site table,
R35-R56, anchor rows A-/G-/T-). No earlier PLAN-CHECK file exists in this dir. Nothing edited except this file; no
commits; no network. My own probes live in the session scratchpad, not in this dir (source quoted under R1-01).

## What I re-ran (all from /home/user/YahirReusableBot-cloud)

| command | plan says | observed |
|---|---|---|
| `bash .../anchor-sweep.sh` (plan mode) | exit 0, 74 rows 0 failing | exit 0, `# 74 sed rows, 0 failing` |
| `bash .../anchor-sweep.sh --build` | exit 1, 69 failing | exit 1, `# 74 sed rows, 69 failing` |
| `bash .../change-list.sh` | exit 0 | exit 0, `# 9 files covered, 0 omission(s)` |
| `bash .../selftest.sh` | exit 0 | exit 0, every line `ok`, `# selftest: every planted failure caught, every control clean`; tree unchanged after |
| `bash .../redruns.sh check '^P'` | exit 0 | exit 0, `# 18 red row(s), 21 guard row(s) selected, 0 failing` |
| `bash .../redruns.sh check` | exit 1 (build files absent) | exit 1, `# 52 red row(s), 25 guard row(s) selected, 38 failing` |
| `uv run --frozen pytest -q -p no:cacheprovider .../red-probes/test_ha1_probe.py` | 24 failed, 27 passed | `24 failed, 27 passed`, same FAILED ids as check-inputs §5 |
| `uv run --frozen python .../red-probes/frames_probe.py` | exit 0, frames-contract.txt | exit 0; stdout identical to the saved file (only stderr log lines differ) |
| sample rows `-k "<row> and <variant>"`: R3 reach_context, R5 reach_frame, R8 labels_direct; H4 contract | red for own reason / green | each `E` line equals the plan's quoted failure text; H4 contract `3 passed` |
| S-489 word-list grep (case-insensitive) over the task dir | none in planner files | none in planner files; hits only in the orchestrator's BRIEF.md (5) and CHECKER-BRIEF.md (1), where the rule itself is quoted (R1-13) |

Verified sound (no item): build gate stated (frontmatter `build_gate`, Task 1 precondition, V-1..V-9 rows fail in
`--build`); the raise path (`_surface` with no `try`, `_attempt` returns text) gives `__context__ None`,
`__cause__ None`, `__suppress_context__ True` and a clean tb chain for discord.py failures (frames probe (2)); the
callback frame's locals while on_tap runs are proven and reachable only via `f_back` (excluded, Out of model 2);
predicate fires on stand-ins built on real discord.py classes and on REAL `InteractionResponded`/`NotFound`/
`HTTPException` (G1); G2 proves included and excluded edges; v2's checks are kept (S7-S9 are direct `_bindable`
calls, EXPECTED_BIND_SITES 6 -> 9 with `discord/slots.py:...` keys matching v2's `PKG_ROOT`-relative scan,
rules 1b/2/4a/4b, gate, registration hook, exact types; no v2 line edited; K-1..K-4 base lines are not touched by
any v2 anchor row); labels shape fixed; canonical vs rendering decision anchored on kept lines; consumer's calls
(`ack(embed=, content=, disabled=True)`, `finish(embed=, content=, view="clone")`, `reply_ephemeral(text)`, labels
list of `(label, primary)`/None) match the surface; CHANGELOG minor/additive with 0.5.0 (HA1-Q1); HA-2 out of
scope; sizing and hours present; Out of model section present.

## BLOCKER

**R1-01 [contract / traceback + one-class channels] App-supplied objects are called from hub frames that hold the
interaction, kit or clone; one route also lets a non-TapError leave `ack`.**
- Required property: every piece of app code that runs on the tap path (not only `labels` and `on_tap`, but also
  the methods of objects the app passes in: the `embed` mapping, `content`/`text`, the `labels` result and its
  entries, and the exception objects those raise) runs under a hub frame chain where no frame on any resulting
  traceback holds a discord object, and every failure of ack/finish/reply_ephemeral still surfaces as one TapError.
- Where: Design "The raise path" and the ack/finish table (`_embed` = `discord.Embed.from_dict(dict(embed))` and
  `str(text)` run inside `_op_*`, inside `_attempt`'s `try`); Design "Rendering vs canonical" + Task 2 `_slot_specs`
  (the labels result is checked with `isinstance(raw, (list, tuple))`, `len(raw)` and iterated inside the
  `_render -> build_render_view -> _build_children -> contribute` chain); Task 2 `_describe(op, exc)` (calls
  `str(exc)` inside `_attempt`'s `except` block for ANY exception); must_haves truths 4 and 5 claim the opposite.
- Evidence (contract sketch at BASE, the plan's own harness and walker; probe files in my scratchpad):
  1. Mapping subclass as `embed` whose `__iter__` records then re-raises; `str` subclass as `reply_ephemeral` text
     whose `__str__` does the same; `list` subclass returned by `labels` whose `__iter__` does the same. Walking
     `h.tb_roots(stored[0])`: all three red, e.g.
     `'e.__traceback__[0:_attempt].f_locals[state].interaction -> FakeInteraction'`,
     `'e.__traceback__[1:_op_reply].f_locals[interaction] -> FakeInteraction'`, `... -> PanelCloneView` (`3 failed`).
  2. `embed` mapping whose `__iter__` raises `AppErr`, where `AppErr.__str__` raises: `ack` raises
     `TYPE ValueError CONTEXT AppErr` (not TapError), and its traceback reaches
     `e.__traceback__[3:_attempt].f_locals[state].interaction -> FakeInteraction`,
     `e.__traceback__[3:_attempt].f_locals[state].kit -> PanelKit`,
     `e.__traceback__[4:_describe].f_locals[exc].__traceback__...f_locals[clone] -> PanelCloneView`.
  Route 2 needs no tb access by the app: the failure is not a TapError and `__context__` is set. The consumer's
  fold-r3-bc A says D-2818's trigger treats any further form of this class as a redesign, so it must be closed
  (or explicitly placed out of model by the owner), not left implied.
- Exact fix (one route; any mechanism reaching the property counts): (a) normalise app inputs to exact builtin
  types in a frame that holds no discord object and catches there, before `_attempt`: e.g. a `_plain(op, embed,
  content, flag) -> tuple[args, str | None]` helper called from `_surface` (its own `try`, returns error text, never
  raises) that turns `embed` into a JSON-plain exact `dict` tree and `content`/`text` into exact `str` (or refuses
  non-exact types with a TapError text); (b) validate/copy the labels result INSIDE `_labels_result`'s `try`
  (exact `list`/`tuple`, entries exact `tuple` of exact `str` and `bool`, copied into a new list) so `_slot_specs`
  never calls app code; (c) `_describe` uses `str(exc)` only for exceptions whose class is from discord.py or the
  hub (MRO module check), otherwise the type name only, and cannot raise; (d) add row R9
  `test_r9_app_object_methods_on_the_tap_path` with params `embed-mapping`, `content-str-subclass`,
  `reply-str-subclass`, `labels-list-subclass`, `exception-str-raises` (walker over tb roots of the recorded
  exception, plus `type(e) is TapError` for the last), its probe variant/red run, an MP, a clause-map line, anchor
  rows for the new helper, and update truths 4/5 and the Design text. Note the fakes never call `str(content)`; the
  row must assert the exact-type value handed to the fake, since real discord.py would stringify inside its own
  frames.

## WARNING

**R1-02 [task completeness / verify] Task 1's `<automated>` passes on any non-zero exit.**
- Required property: each task's automated check fails when the task is done wrong.
- Evidence: Task 1 `<verify>` is `uv run --frozen pytest -q tests/test_tap_context.py tests/test_panel_view_sites.py`
  with "exit non-zero is this task's pass condition"; a syntax error, a collection error or a wrong failure reason
  also exits non-zero. The discriminating check (`redruns.sh check '^(R|H|G|S|V)'`) is only in `<done>`. No task has a
  `<fails_when>` sibling.
- Fix: make Task 1's automated command `bash .planning/quick/261202-8y5-ha1-tapcontext/redruns.sh check '^(R|H|G|S|V)'`
  (after the saves; exit 0 expected) and add `<fails_when>` to each task (Task 1: any selected row not red for its
  reason or guard not green; Task 2: non-zero; Task 3: non-zero).

**R1-03 [coverage] Failure rows exercise only `ack`.**
- Required property: every failure the Design table lists for finish and reply_ephemeral has a row.
- Evidence: `_caught_tap_error` drives only `tap.ack` (responded = second ack, deleted/http = failing ack); R2-R5
  and H4 inherit that. No row for `finish` after ack on a deleted message / expired token (`edit_original_response`
  NotFound via `fail_original`, which the harness already supports), `finish(view=<other>)` -> TapError,
  `finish` as first response failing, or `reply_ephemeral` failing (send_message HTTPException, followup error).
  The consumer relies on `finish` failures being TapError (01-01 :303 step 6).
- Fix: add an `op` axis to `_caught_tap_error` (ack / finish-after-ack / finish-first / reply-before / reply-after)
  and parametrize R2-R5 and H4 over it (or add H10 for finish/reply failures), with probe runs.

**R1-04 [clause map / MP] "ONE hub exception class" has no build mutation proof.**
- Required property: each D-2818 clause has an MP that reverts it and turns its row red.
- Evidence: clause map line 2 lists MP2 only; MP2 appends the discord exception to `args` (reverts "text only"),
  not "one class". The probe variant `raw_errors` (PH4) exists, but no MP re-creates it in the build.
- Fix: add MP14: `_attempt` re-raises instead of returning text (or `_surface` awaits the op directly) -> rows
  `H4 R2`; save `red-runs/MP14.txt`; add it to the clause map and Sizing.

**R1-05 [coverage] The fixed labels shape and the factory's construction checks are mostly untested.**
- Required property: each refusal the Public surface promises has a row that fails when the refusal is missing.
- Evidence: H5 tests only "wrong length". Nothing tests a non-tuple entry, `primary` not a `bool` (e.g. `1`), an
  empty or over-80 label (the sketch has no 80 check at all), nor any of `slot_contributor`'s call-time checks
  (empty/whitespace marker or prefix, count 0 or 26, custom id over 100, `labels` not callable, sync `on_tap`).
- Fix: parametrize H5 over the refusal shapes (each: TapError naming the rule, `response.calls == []`), add H10
  `test_h10_slot_contributor_refuses_bad_arguments` (ValueError/TypeError params), with probe variants or at least
  build red runs, and add the 80-char check to the sketch.

**R1-06 [evidence] V36/V41 guard files are saved before slots.py exists, yet claim to cover it.**
- Required property: a saved guard run covers the code its cell claims.
- Evidence: Task 1 saves V36, V41 (and G1, G2); Task 2's action saves only MP files; Task 3's `redruns.sh check`
  reads the Task-1 files. The V41 cell claims "every derived site (incl. S7-S9)" and the V36 cell says "re-run after
  Task 2", but no step re-saves them.
- Fix: Task 2 re-saves V36, V41, G1, G2 after the fix commit (`redruns.sh save V41 .` etc.) and commits them with
  the MP files; say so in the cells.

## INFO

**R1-07 [walker] `walk()` fails open at its node limit.** `while queue and len(keep) < limit` stops silently and
returns the hits found so far, so an over-large graph passes vacuously. Fix: raise (or assert) when the limit is hit.

**R1-08 [walker] Edges neither included nor named as excluded.** `functools.partial` (`func`, `args`, `keywords`),
`collections.deque` and other C containers without `__dict__`/slots are leaves today; a planted interaction behind a
partial or deque in a TapContext slot would not be reported. Fix: add the edges (G2 params) or list them under Out of
model 2.

**R1-09 [MP mechanics] Worktree environment.** MP runs use `git worktree add --detach /tmp/ha1-MPn` and
`uv run --frozen` there, which creates a fresh `.venv` in the worktree from the uv cache. State that it must NOT
reuse the main checkout's env (its editable install points at the unmutated tree, so the MP would run green on the
wrong code) and that the env builds offline.

**R1-10 [frontmatter] `depends_on: ["quick 261202-1na (v2, built)"]` is not a plan id** (GSD dependency tooling
reads it as a missing plan); the gate is already in `build_gate`. `wave: 1` with `wave_count: 3` labels tasks of one
plan as waves. Fix: `depends_on: []` and keep the gate in `build_gate` and the Task 1 precondition.

**R1-11 [docs] EXTENSION-GUIDE "Plug-Point Summary" table** gets no row for the new slot/tap surface (Task 3 adds
only the §6 subsection).

**R1-12 [size] 105,705 bytes is under 120 KB but not "far shorter";** table (B) repeats the same ModuleNotFoundError
sentence in 19 rows. Fix: one shared note above the table.

**R1-13 [S-489] Planner files are clean.** The word-list hits are only in the orchestrator-written BRIEF.md and
CHECKER-BRIEF.md, where the rule is quoted; nothing for the planner to change.

## Structured issues

```yaml
issues:
  - {id: R1-01, plan: "01", dimension: contract_d2818, severity: blocker, task: 2, required_property: "App-object methods on the tap path run under no frame holding a discord object; every failure is one TapError", fix_hint: "normalise inputs to exact builtins in a clean catching frame; validate labels result inside _labels_result; safe _describe; row R9 + MP"}
  - {id: R1-02, plan: "01", dimension: task_completeness, severity: warning, task: 1, required_property: "Automated verify fails when the task is wrong", fix_hint: "redruns.sh check '^(R|H|G|S|V)' as automated; add fails_when"}
  - {id: R1-03, plan: "01", dimension: requirement_coverage, severity: warning, required_property: "finish/reply_ephemeral failures each have a row", fix_hint: "op axis on _caught_tap_error"}
  - {id: R1-04, plan: "01", dimension: clause_map, severity: warning, required_property: "Every D-2818 clause has a reverting MP", fix_hint: "MP14 raw errors -> H4 R2"}
  - {id: R1-05, plan: "01", dimension: requirement_coverage, severity: warning, required_property: "Every promised refusal has a row", fix_hint: "parametrize H5; add H10"}
  - {id: R1-06, plan: "01", dimension: verification_derivation, severity: warning, task: 2, required_property: "Saved guard runs cover the code they claim", fix_hint: "re-save V36 V41 G1 G2 in Task 2"}
  - {id: R1-07, plan: "01", dimension: walker, severity: info}
  - {id: R1-08, plan: "01", dimension: walker, severity: info}
  - {id: R1-09, plan: "01", dimension: task_completeness, severity: info, task: 2}
  - {id: R1-10, plan: "01", dimension: dependency_correctness, severity: info}
  - {id: R1-11, plan: "01", dimension: claude_md_compliance, severity: info, task: 3}
  - {id: R1-12, plan: "01", dimension: scope_sanity, severity: info}
  - {id: R1-13, plan: null, dimension: wording, severity: info}
```

## Recommendation

1 blocker and 5 warnings need a revision; back to the planner. R1-01 is the one that changes the design (where app
inputs are normalised and where `str(exc)` may run); the rest add rows, an MP, re-saves and verify wiring.
