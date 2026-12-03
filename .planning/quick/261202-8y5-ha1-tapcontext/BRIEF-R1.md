# Brief for the r1 review-fold planner (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) + HA-2 (registration proof), revision r8 at 4b7256e (sealed; branch
head e349102). Host plan-review round 1 gave codex PASS (RV-003427, 3 follow-ups) and claude FAIL (RV-003429, 1 blocks,
5 follow-ups, 1 info). The lead approved ONE fold for all of them. You make ONE planner revision (r9) of
`261202-8y5-PLAN.md`. Plan only: NO library code, NO tests under `tests/`; probes, sketches and scripts under this task
dir only. Change nothing else: keep every other HA-1/HA-2 clause, row and MP as it is.

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`; in this task dir: `REVIEW-r1.md` (THE ITEMS: both verdicts verbatim,
   the lead's ruling D-2834 for F1, and how to take each), `261202-8y5-PLAN.md` (r8), `PLAN-CHECK-b3.md`,
   `PLAN-CHECK.md`, `BRIEF-B2.md`, `BRIEF-B1F.md`, `BRIEF-B1.md` (their Q2 literal-cell rule and script rules still
   apply), the four scripts + `expand-cells.py`, `red-probes/` (`ha1_harness.py`, `tap_sketch.py`, `proof_sketch.py`,
   `test_ha1_probe.py`, `test_ha2_probe.py`, `sweep_probe.py`, `runs/`), `check-inputs.txt`;
   `.planning/cloud/STEP-REPORT-hub-ha1.md` section "## B2-01 fold"; the v2 plan
   `.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md` (this unit extends it).
3. The room's red-run checker (READ-ONLY): `/home/user/yahir-rig/docs/triage/precheck-redruns.py` (run `--help`).

## F1 (claude RV-003429 F1, blocks) - the NARROW shape ruled in D-2834; take it exactly
- `_attempt`'s except block: `_detach(exc)` FIRST; then the TapError text under its own `try/except Exception` with
  the fixed fallback `TapContext.<op> failed: <Name>` (`<Name>` via `_name_of`, which must itself not raise; if it
  can, the fallback must still be a fixed str built without app code - decide and state it). Mandated lines for the new
  shape (new N-rows with sed lines where the text is new); Task 2 checklist (drop "`_detach(exc)` after `_describe`").
- Design: state it as a RUNTIME GUARANTEE (nothing past the TapError boundary raises anything but the one TapError,
  whatever the app-controlled value), not one more listed case. Drop every "`_describe` cannot raise" claim: :33,
  :185-189, :328, :496, N-65's note, key link :50, and any other you find (grep `cannot raise`, `never raises`).
- BOUNDARY SWEEP (required): list every hub step that runs after the boundary on the tap path (after an exception is
  caught / on the way to the raise / after on_tap returns): `_attempt`'s except, `_describe`, `_name_of`, `_detach`,
  `_surface`'s raise, `_order_refusal`, `_labels_result`'s except/log, `_run_tap`'s close and its log, the
  `_SlotButton` callback's refusal log, `_keep_proof` in HA-2 and any other you find. For each: already under a guard
  (name it) or brought under it in r9 (same shape: guard, case, saved red run, MP). Probe each on the contract sketch.
  Return the table.
- Rows: R10 param `int-arg-over-limit` (`LookupError(10**5000)` from a kit input during the clone build; expect the one
  TapError with the fallback text, no walker hit); an R9 case calling `_describe` directly (it may raise; the case pins
  what it does and that `_attempt` still yields the fallback); a sketch variant (e.g. `describe_unguarded`: the r8
  order, `_describe` then `_detach`, no guard) saved red for its OWN reason; an MP that removes the guard in the build,
  with its own reason pattern.

## Follow-ups (all fixed in this fold; strict bar) - see REVIEW-r1.md "How to take each"
- codex F1 + claude F5: one red-first case per missing failure/refusal: forced `_bindable` refusal at S7, S8, S9;
  NotFound on the ephemeral reply; `disabled` not an exact bool; embed non-str key; embed value outside plain JSON;
  embed depth 33; the callback's early return when message is None and when user is None. Each pins its text prefix
  and `calls == []` (and no walker hit where the row walks). Each needs a red run on the sketch (an existing or new
  variant that breaks it) and, where the build could drift, an MP.
- claude F7: reword :33 and the CHANGELOG bullet (:783) to "every failure of a call that matches the signature".
- codex F2: in the Rows table state, for every Task 1 row (R1-R10, H1-H12, J1-J13), which behavioural red it has
  (sketch variant run / MP), so no row's only red is ModuleNotFoundError. (An importable skeleton is allowed if simpler;
  then say how it is kept from passing any row.) Pick one; say why.
- codex F3 + claude F6: re-derive the size from the moved files (`wc -l` the probes/sketches) and count the evidence
  files (red-runs/*.txt, their count and lines) separately; fix the save count (30, not 28, or whatever the r9 count
  is) and the hours.
- claude F2: J1 case `refused-setup` (a stopped kit or a plain View: both calls return None) + an MP moving
  `_keep_proof` to setup_hook's first line.
- claude F3: set `state.clone` only on ack and on `"clone"` (preferred) or document "the last bound clone"; H2 case
  `after-finish-none`; sketch variant red + MP if you change the shape.
- claude F4: narrow the :396 claim and name such Item classes (defining `view`, `_view` or `__getattribute__` outside
  discord.py) in Out of model 9, or report them in the proof; pick one, say why.

## Red runs
Run from the hub checkout with `uv run --frozen pytest ...` exactly as the cell says; save under `red-probes/runs/`
(header `$ <cell's exact command>`, `exit: N` trailer, as the existing files); literal probe rows (no macros) quoting
each first failure text; next free MPs (MP34...). If probe line numbers move, re-save the affected runs so each row's
quoted text equals its saved first `E` line (as r8 did).

## Size
The plan is 184,647 bytes. Keep it at or under ~190,000 bytes; trim only text this fold touches.

## Scripts must, at your head, exit as before
`anchor-sweep.sh` (plan mode) exit 0; `--build` still failing (by design, report count); `change-list.sh` exit 0;
`selftest.sh` exit 0; `redruns.sh check '^P'` exit 0; the room's
`cd /home/user/YahirReusableBot-cloud && python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
exit 0. Replace `check-inputs.txt` with this head's outputs. Update the plan's totals (rows, MPs, probe red runs, probe
case/pass/fail counts), Sizing and the revision log (r9: each finding id -> what changed).

## Wording rule (S-489)
Phrase all security text as verification, never attack wording. Grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword prose hits; ids/variant names too.

## Rules
Synthetic data only. No credentials, no network beyond what `uv run --frozen` already has cached, no Discord. Modify
nothing outside this task dir. Do not commit; the orchestrator commits. Never stop to ask: decide. Return: a short
summary (plan lines/bytes; each finding id -> plan lines, rows, MP, saved red-run file and its first failure line; the
boundary sweep table; all script exit codes and last lines; size/hours; any doubt).
