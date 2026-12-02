# Brief for the HA-2 fold planner (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) plus HA-2 (registration proof), ONE plan unit, ONE repin
(teamlead T-6474, Q-743). You make ONE planner revision of `261202-8y5-PLAN.md` that folds HA-2 in. Plan only: NO
library code, NO tests under `tests/`. Probes, sketches and scripts go under this task dir only.

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`, and in this task dir: `BRIEF.md` (the HA-1 assignment; all of it
   still holds), `261202-8y5-PLAN.md` (the HA-1 plan at revision r3, NOT sealed), `PLAN-CHECK.md`, `PLAN-CHECK-r3.md`
   (R3-01 and its r3 fix; keep it), the four scripts, `red-probes/`, `check-inputs.txt`, `QUESTIONS-draft.md`.
3. THE ASK: `hub-ask-HA-2.md` in this task dir (verbatim from the asker). Its API, mismatch kinds, fail-closed rules,
   rows and three mutants are ALL in scope.
4. Hub code: `yahir_reusable_bot/discord/gateway.py` (`build_client` :86, its `setup_hook` :149, `BotThread` :418),
   `panelkit.py`, the v2 plan `.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md` (Design,
   registration checks: `_start_listening_from_store` -> `_assert_registrable`, `_refuse_dynamic_items`, Anchor map).
5. Consumer cites (READ-ONLY, `/home/user/GSD-alert-bot` @4c1b459): `.planning/phases/01-tap-to-answer-card/01-CONTEXT.md`
   :585 (HA-2 row, D-58 s9), :689 (D-71), `01-02-PLAN.md` :40-41 and :100.

## Keys (fixed by the asker; do not change)
- `registration_proof(client) -> list[str]` in `yahir_reusable_bot.discord`: text only, `[]` = clean.
- `build_client` records its installed set at build time; the proof compares for EQUALITY against that record
  (D-71: extra, changed and missing all count; never a list of forms).
- It runs at the end of `setup_hook`; the result is kept.
- `BotThread.registration_mismatches(*, fresh=False, timeout=2.0) -> list[str] | None`: `fresh=False` returns the
  kept result or None before setup_hook; `fresh=True` re-runs the proof ON THE BOT LOOP (never reads client state on
  the caller thread), fails closed (timeout, stopped loop, raise -> a one-entry non-empty list naming the reason,
  never `[]`), never raises, None before setup_hook.

## What the revision must add (keep every HA-1 clause, row, MP and seal-relevant decision as it is unless HA-2 needs a named change)
- HA-2 design: public surface, where it lives (module; re-export), how `build_client` records the installed set
  (views, dynamic items, `on_*` names AND function identity, `_listeners` / `extra_events`), how the proof reads each,
  the loop hop for `fresh=True` and each fail-closed path, how HA-1's `PanelCloneView` clones and the kit stay clean
  (a clone built after taps: say how the proof tells the kit's own clones from any other view), and that the proof's
  text carries no discord object (reuse HA-1's reach walker on the returned list).
- Every row the ask lists, red-first, each with a red-run cell (red on the current base, or on a sketch under
  `red-probes/` for its own reason; actually run it with `uv run --frozen pytest ...` from the hub checkout and save
  the output under `red-probes/runs/`, quote the failure text verbatim). Rows: clean `[]` / None before setup_hook;
  extra view; dynamic item; extra `on_*`; changed `on_*`; missing hub `on_*`; extra listener; missing listener;
  clone after taps clean; `fresh=True` from a non-loop thread sees a later mutation; fail-closed timeout / stopped
  loop / raising proof (each non-empty, never `[]`).
- The three mutants as MPs: subset instead of equality (the missing-`on_*` row red); caller-thread read (an
  assertion on the loop thread goes red); `[]` on timeout.
- A note that v2's registration checks and HA-2's proof are separate: name which v2 check runs at registration
  (e.g. `_assert_registrable` via `_start_listening_from_store`, `_refuse_dynamic_items`) and state that HA-2 does
  not replace or weaken it.
- Update for the WHOLE unit: Tasks (GSD format, red-first TDD; add HA-2 to an existing task or a new one), the anchor
  map / mandated lines (so `anchor-sweep.sh` plan mode still exits 0 with the new rows), `change-list.sh` scope
  (gateway.py now changes: say so, and fix any HA-1 text that says gateway.py is not edited), `redruns.sh` rows /
  reason patterns for the new red runs, `selftest.sh` if it needs a new planted case, the CHANGELOG entry, Out of
  model, size (est. changed lines) and hours (build agent-hours + review rounds; estimates). Remove "HA-2 out of
  scope" / "HA-2 is untouched" wherever HA-1 wrote it (plan :376, :543 and anywhere else; also in scripts/probes).
- Release number (HA1-Q1): keep 0.5.0 unless HA-2 changes it.
- Plan size: it is ~119 KB now. Keep the whole plan under ~150 KB; prefer tables, trim repetition if needed, but do
  not drop any HA-1 clause, row or MP.

## Scripts must, at this head, exit as before
`anchor-sweep.sh` (plan mode) exit 0; `change-list.sh` exit 0; `selftest.sh` exit 0; `redruns.sh check '^P'` exit 0
(probe rows, now including HA-2's); the all-rows / `--build` modes fail at the unbuilt head by design. Put the outputs
into `check-inputs.txt` (replace it with this head's outputs).

## Wording rule (S-489)
Phrase all security text as verification ("which registrations on the live client did build_client not
install?"), never attack wording. Before finishing, grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword prose hits. Row ids/variant names
avoid those words too.

## Rules
Synthetic data only. No credentials, no network, no Discord. Do not modify anything outside this task dir. Do not
commit; the orchestrator commits. Never stop to ask: decide. Owner-level questions only (none expected) go in
`QUESTIONS-draft.md` under a heading "HA-2 fold" (ids HA2-Q1.., options, recommendation, one line of why).
Return: a short summary (plan line/byte count, HA-2 surface, each ask row and mutant -> row id / MP / red-run file,
script exit codes and last lines, size/hours, any doubt).
