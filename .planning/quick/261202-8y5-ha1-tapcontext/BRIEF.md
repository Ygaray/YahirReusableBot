# Brief for the HA-1 planner (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1, `slot_contributor` + `TapContext` (director Q-743 = 1, D-2818). Plan only: NO library code, NO
tests under `tests/`. Probes, sketches and scripts go under this task dir only.

## Repos (all local, already checked out; do not clone or fetch anything else, never push)
- Hub: `/home/user/YahirReusableBot-cloud`, branch `cloud/hub-ha1-tapcontext` at 15d2c8451 (= v1 fix code e1513f5 +
  the sealed v2 plan). `uv run --frozen ...` works (discord.py 2.7.1 in `.venv`, Python 3.13).
- Consumer (READ-ONLY): `/home/user/GSD-alert-bot` detached at 4c1b459. Read:
  `.planning/phases/01-tap-to-answer-card/01-01-PLAN.md` (interfaces block ~:190-200 = HA-1's ask; Task 2 `on_tap`
  ~:303 = how the consumer calls it), `01-02-PLAN.md` (D-58 entry points), `docs/reviews/code-alerts-p1-plan/fold-r3-bc.md`
  part A, `triage-r3.md`, `verdict-r3-claude` (F1: a discord object reached app code through a discord.py exception).
- GSD tool: `/home/user/yahir-gsd` (read `agents/gsd-planner.md` FIRST and follow its plan format).

## Design you extend: hub v2 (planned, sealed, NOT built)
`.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md` (very long lines; read Design, Derived
bind-site list, Test rows, Out of model, Anchor map + Mandated lines, Change scope, Sizing) and its scripts
`anchor-sweep.sh`, `change-list.sh`, `selftest.sh`, `redruns.sh`, `red-probes/`. HA-1 BUILDS AFTER v2 LANDS: state
that build gate in the plan. HA-1 must not weaken any v2 check: every v2 door, exact-type check (D-2815) and
registration rule holds for HA-1's buttons and clones; name the v2 checks HA-1's path goes through (e.g. `_bindable`
at each new bind site, so v2's pinned EXPECTED_BIND_SITES list in tests/test_panel_view_sites.py grows by HA-1's sites;
`PanelKit.interaction_check` gate; the `_start_listening_from_store` registration hook reached by `store_view` inside
discord.py's `edit_message`/`edit_original_response`; the `__setattr__` shadow rule; finality; `_refuse_dynamic_items`;
`_assert_layout`; v2 AST rules 1/2/4a/4b). The v2 branch may get a small fold (wording + rows on
`PanelCloneView.__init__`); it does not touch the tap path.

## The ask (consumer's text, verbatim)
`slot_contributor(*, marker, prefix, count, labels, on_tap)` -> an `ItemContributor` whose hub-owned buttons carry
`f"{marker}{prefix}{i}"` (i = 1..count, five per row), take label and style from `labels(selection)` (canonical mode:
all `count` when the kit is not rendering) and call `await on_tap(tap, i)`; `TapContext` exposes only `user_id`,
`message_id`, `async ack(*, embed, content, disabled)` (edits the tapped message with the owning kit's own
`build_render_view(disabled=)` clone), `async finish(*, embed, content, view: "clone" | None)` and
`async reply_ephemeral(text)`; it converts embed dicts itself. The consumer reads `labels`' return as a list over
slots 1..count of `(label, primary)` or None (no button); FIX THAT SHAPE in the plan.

## The contract (D-2818, director; all mandatory)
- `ack`, `finish`, `reply_ephemeral` return None.
- Every failure in them surfaces as ONE hub-defined exception class carrying text only, raised `from None`: no discord
  object in the exception, its attributes, its args, `__cause__` or `__context__`, and `__suppress_context__` set.
- No discord object (Interaction, Client, Message, InteractionResponded, any discord.py exception) reaches app code on
  the tap path: not as a TapContext attribute (only the five members are public; say how private state is held so
  `vars(tap)` / attribute walks reach no discord object, e.g. slots + closures or a module-private holder like v2's
  `_CLONE_OWNERS`, or say what is claimed instead), not as a return value, not through an exception, not through a
  traceback (frames of hub code hold the interaction in locals: state what `e.__traceback__.tb_frame.f_locals` can
  reach along the tb chain and close it, e.g. the hub exception is raised from a frame that holds no discord object,
  or `with_traceback(None)`, and PROVE it), and not through `on_tap`'s arguments.
- Rows that PLANT each case, red-first, one per channel: (1) return value, (2) exception attribute / args,
  (3) `__context__`, (4) `__cause__`, (5) traceback frame locals, (6) a TapContext attribute / `vars()` walk; plus the
  happy path (ack/finish/reply_ephemeral on a fake interaction harness, labels shape, custom ids, five per row,
  canonical mode, a non-operator tap stopped by the kit's gate before `on_tap`). Each channel row is a WALKER that fails
  if ANY object reachable through that channel is a discord object (an isinstance/module check over the walk), not a
  check of one named attribute. Define the walk precisely (which edges: attributes, `__slots__`, `vars`, containers,
  `args`, `__cause__`/`__context__`, tb_next chain frames' `f_locals`, closures/cells, bound-method `__self__`...) and
  which edges are excluded and why (e.g. module globals/class dicts/`f_back`: name them under Out of model; the
  consumer's own static gate, fold-r3-bc A2, forbids `__traceback__`/`tb_frame`/`f_locals`/`__context__`/`__cause__`).
  PITFALL: a fake interaction is not a discord.py type; make the walker's predicate catch the harness's stand-ins
  (e.g. fakes built on real discord classes, or a marker the predicate also checks) and prove the predicate fires on
  the planted object, and use REAL discord.py exception classes (InteractionResponded, NotFound, HTTPException built
  from a fake response) in the failure rows.
- At least one MP (mutation proof) per channel: revert the guarantee (return the discord result, drop `from None`,
  keep the interaction in the raising frame, expose the interaction attribute, ...) and show the matching row red.
- Red-first without library code: a sketch TapContext (leaking variants + the contract variant, and whatever sketch
  slot_contributor the happy rows need) under `red-probes/` ONLY. Show each row red on the leaking sketch for its own
  reason and green on the contract sketch. Record each red run (row, variant, failure text) in a "red run" column.
  Actually RUN the probes (`uv run --frozen pytest ... ` from the hub checkout, pointing at the probe file) and save the
  outputs under `red-probes/` (e.g. `red-probes/runs/<row>-<variant>.txt`), and quote the failure text verbatim.

## Plan contents (required sections)
Design; public surface (names, signatures, the exception class name and module, where the code lives under
`yahir_reusable_bot/discord/`); how the button callback builds TapContext and calls `on_tap` (and what its frame
holds while `on_tap` runs); what ack/finish do on an already-responded interaction and on a deleted message (both
become the hub exception); finish after ack (which discord call each makes); concurrency (two taps, a tap during a
re-render, a TapContext used after the callback returned); how the contributor knows "rendering" vs "canonical" (a
decision you make; if it touches `PanelKit`/`build_render_view`, anchor it on v2's built lines); "Out of model" (e.g.
app code that imports discord itself is the consumer's static gate, not this unit); Tasks (GSD format, red-first TDD,
build gate = after v2 lands); test rows with red runs; MPs; anchor map + mandated lines with the SAME scripts as v2
adapted to this task dir (`anchor-sweep.sh`, `change-list.sh`, `selftest.sh`, `redruns.sh`); CHANGELOG entry (minor,
additive); size (est. changed lines) and hours (build agent-hours + review rounds; estimates). HA-2
(`registration_proof` / `BotThread.registration_mismatches()`) is NOT in this unit: name it as out of scope.

Script adaptation notes: yahir-rig is NOT available in this session (v2's `redruns.sh` reads
`$YAHIR_RIG/docs/triage/precheck-redruns.py`). Make this unit's `redruns.sh` self-contained (its own checker under this
task dir, same cell format and same checks: header, exit trailer, failure marker, per-row reason patterns, MP row
coverage, guard `exit: 0`) and say so. The anchor base: v2 is not built, so for files v2 changes the plan-mode text is
the file at BASE (15d2c8451) plus v2's Mandated lines plus HA-1's; make anchor-sweep take v2's plan as an overlay (or
anchor HA-1 rows only on lines that exist at BASE or are mandated by either plan) and explain it. All four scripts must
run and exit as intended at this plan head: anchor-sweep plan mode exit 0; change-list exit 0; selftest exit 0;
`redruns.sh check` on the probe runs as designed (and `--build`/build-time modes fail at the unbuilt head, as in v2).

## Output files (in `.planning/quick/261202-8y5-ha1-tapcontext/`)
- `261202-8y5-PLAN.md` (GSD quick plan; frontmatter like v2's). Aim for a plan a builder can follow; keep it far
  shorter than v2's (target well under 120 KB; prose lines may be long but prefer tables).
- `red-probes/` (sketches, probe tests, saved runs), the four scripts, `check-inputs.txt` (outputs of the four
  scripts at this head), `QUESTIONS-draft.md` ONLY for owner-level questions (ids HA1-Q1.., options, recommendation,
  one line of why); decide engineering details yourself.

## Wording rule (S-489)
Phrase all security text as verification ("which objects reachable from a tap's exception are discord objects?"),
never attack wording. Before finishing, grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword hits in prose ("reach", "carry").
Row ids/variant names should avoid "leak" too (use e.g. `reach-return`, `carry-args`). Note: v2's text uses some of
these words; do not copy them.

## Rules
Synthetic data only. No credentials or tokens, no network, no Discord. Do not modify anything outside this task dir
(no edits to library code, tests, v2's task dir). Do not commit; the orchestrator commits. Never stop to ask: decide.
Return: a short summary (plan path, line/byte count, rows/MPs count, the public surface, script exit codes, red-run
count and any row you could not make red, open doubts).
