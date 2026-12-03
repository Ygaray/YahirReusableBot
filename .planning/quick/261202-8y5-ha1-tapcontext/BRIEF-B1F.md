# Brief for the B1F-01 fold planner (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) + HA-2 (registration proof), revision r6 at 4ac5f84 (not sealed).
Check round b1 (`PLAN-CHECK-b1.md`) found ONE BLOCKER introduced by r6 (B1F-01) plus 3 INFO. You make ONE planner
revision (r7) of `261202-8y5-PLAN.md` for exactly the items below. Plan only: NO library code, NO tests under
`tests/`; probes, sketches and scripts under this task dir only. Change nothing else: keep every other HA-1/HA-2
clause, row and MP as it is.

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`; in this task dir: `261202-8y5-PLAN.md` (r6), `PLAN-CHECK-b1.md`
   (the items, with the checker's repro), `PLAN-CHECK.md`, `BRIEF-B1.md` (the r6 brief: its Q2 literal-cell rule and
   script rules still apply), the four scripts + `expand-cells.py`, `red-probes/` (`ha1_harness.py`, `tap_sketch.py`,
   `test_ha1_probe.py`, `runs/`), `check-inputs.txt`.
3. The room's red-run checker (READ-ONLY): `/home/user/yahir-rig/docs/triage/precheck-redruns.py` (run `--help`).

## B1F-01 BLOCKER (from PLAN-CHECK-b1.md; `:N` = plan lines at 4ac5f84)
`_run_tap`'s `finally: _TAP_STATE.pop(tap._token, None)` (Design :151, N-122 :924/:950, sketch tap_sketch.py:166)
re-reads `_token`, which app code can write. Reproduced on the contract sketch: (1) an unhashable `_token` (a `__hash__`
that raises and that the app records) makes the pop raise in the hub frame, and that exception's traceback reaches
FakeInteraction / `_SlotButton` / PanelKit (R9 channel); (2) `_token = 0` set before on_tap returns, then restored by
the app, leaves the tap open (a later `ack` edits; H9 red; the entry stays for the process).
FIX (the checker's; adopt it): in `_run_tap`, read `token = tap._token` ONCE before awaiting on_tap (the hub wrote it,
no app code has run yet) and `finally: _TAP_STATE.pop(token, None)` by that local int. Update N-122 (the mandated line
and its sed row), the Mandated slots.py block, Design (:151 and "Private state") and the Task 2 checklist to say so.
- Add an H9 case `token-rewritten` to the probe (`test_ha1_probe.py`) with BOTH variants: (a) unhashable `_token`
  value: after the tap `_TAP_STATE` is empty and nothing the app recorded reaches a discord object (use the harness
  walker); (b) rewrite-then-restore: a late `ack` with the token restored raises `TapError` "this tap is closed" (or
  the plan's exact closed text) and makes no fake call. Contract stays green.
- Add a sketch variant in `tap_sketch.py` (e.g. `pop_by_slot`, the r6 shape) that turns that case red for its OWN
  reason; run it from the hub checkout with `uv run --frozen pytest ...` exactly as the cell says and save it under
  `red-probes/runs/` (header `$ <cell's exact command>`, `exit: N` trailer, as the existing files); the probe row cell
  is literal (no macros) and quotes the failure text.
- Add an MP (next free number, MP32) that reverts the fix in the build (pop by re-reading `tap._token`) and turns the
  H9 row red, with its own reason pattern.
- Check the same pattern at EVERY place the hub reads `tap._token` (`_open_tap`, `_state_of`, `_run_tap`, and anything
  `ack`/`finish`/`reply_ephemeral`/labels/close reach): no app-written value may reach a discord object, run app code
  in a hub frame whose callers hold discord objects, or leave state behind. If another site has the pattern, fix it the
  same way and give it a row; if not, state in your return summary which lines you checked and why each is safe.

## The b1 INFOs (fold all three)
- B1F-02: MP30 / MP31 have no reason pattern of their own; add one each (`__weakref__\.__callback__` for MP30,
  `labels' arguments` for MP31, in the form `redruns.sh` and the room's checker accept) so each MP's red run is matched
  to its own reason.
- B1F-03: the sketch's `ack`/`finish` have keyword defaults (`disabled: bool = True`, `view: str | None = "clone"`)
  while N-4/N-5 say no default; make the sketch match the plan (re-save any saved run whose output this changes).
- B1F-04: the plan is 179,339 bytes. Do NOT grow it past ~185 KB (185,000 bytes); trim only text this fold touches,
  nothing else.

## Scripts must, at your head, exit as before
`anchor-sweep.sh` (plan mode) exit 0; `--build` still failing (by design, report count); `change-list.sh` exit 0;
`selftest.sh` exit 0; `redruns.sh check '^P'` exit 0; the room's
`cd /home/user/YahirReusableBot-cloud && python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
exit 0. Replace `check-inputs.txt` with this head's outputs. Update the plan's totals (rows, MPs, probe red runs, probe
case/pass/fail counts), Sizing (changed lines, hours) and the revision log (r7: B1F-01..04).

## Wording rule (S-489)
Phrase all security text as verification, never attack wording. Grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword prose hits; ids/variant names too.

## Rules
Synthetic data only. No credentials, no network, no Discord. Modify nothing outside this task dir. Do not commit;
the orchestrator commits. Never stop to ask: decide. Return: a short summary (plan lines/bytes; each item -> plan
lines, rows, MP, saved red-run file and its first failure line; the `_token` read sites checked with lines and
verdicts; all script exit codes and last lines; size/hours; any doubt).
