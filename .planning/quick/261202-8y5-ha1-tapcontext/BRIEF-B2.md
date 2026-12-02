# Brief for the B2-01 fold planner (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) + HA-2 (registration proof), revision r7 at 3a42787 (not sealed;
head 52eca2e). Check round b2 (`PLAN-CHECK-b2.md`) found 0 BLOCKER, 1 WARNING (B2-01, pre-existing since r6) and
1 INFO (B2-02). You make ONE planner revision (r8) of `261202-8y5-PLAN.md` for exactly the items below. Plan only: NO
library code, NO tests under `tests/`; probes, sketches and scripts under this task dir only. Change nothing else:
keep every other HA-1/HA-2 clause, row and MP as it is.

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`; in this task dir: `261202-8y5-PLAN.md` (r7), `PLAN-CHECK-b2.md`
   (the items, with the checker's repro), `PLAN-CHECK.md`, `BRIEF-B1F.md` and `BRIEF-B1.md` (their Q2 literal-cell
   rule and script rules still apply), the four scripts + `expand-cells.py`, `red-probes/` (`ha1_harness.py`,
   `tap_sketch.py`, `test_ha1_probe.py`, `runs/`), `check-inputs.txt`; `.planning/cloud/STEP-REPORT-hub-ha1.md`
   section "## B1F-01 fold".
3. The room's red-run checker (READ-ONLY): `/home/user/yahir-rig/docs/triage/precheck-redruns.py` (run `--help`).

## B2-01 WARNING (verbatim from PLAN-CHECK-b2.md; `:N` = plan lines at 3a42787) - adopt the fix
`_state_of` (sketch :160, N-121, Private state :165-167) reads `tap._token` unguarded; `del tap._token` in on_tap or
`object.__new__(TapContext)` -> `ack`/`finish`/`reply_ephemeral` raise `AttributeError` instead of the one text-only
`TapError` (truth :35; Out of model 2 :717-719). Probed on contract: no walker hit, no fake call, no state left. Fix:
`try/except AttributeError: return None` (or `getattr(tap, "_token", None)`); case `token-deleted` (del + `__new__`),
sketch variant + saved red run, probe row, MP; correct the r7 log's "`_state_of` ... no change"; totals.
- Keep `_state_of`'s other guards (exact `type(tap) is TapContext`, `type(token) is int`, `dict.get`) exactly as they
  are; only the slot read changes. Put the new read in the Mandated block (a new N-row with its sed line if the line
  is new text) and in Design "Private state" and Task 2's checklist.
- H9 (or H4) case `token-deleted`: `del tap._token` inside on_tap (then a later or in-callback call) AND an
  `object.__new__(TapContext)` with unbound calls; each of `ack`/`finish`/`reply_ephemeral` raises TapError
  "this tap is closed" (the plan's exact closed text), makes no fake call, leaves no entry. Contract green.
- Sketch variant (e.g. `state_unguarded`) keeping the r7 unguarded read: red for its OWN reason (AttributeError).
  Run from the hub checkout with `uv run --frozen pytest ...` exactly as the cell says, save under `red-probes/runs/`
  (header `$ <cell's exact command>`, `exit: N` trailer, as the existing files); a literal probe row (no macros)
  quoting the failure text; the next free MP (MP33) reverting the guard in the build, with its own reason pattern.
- Correct the r7 revision-log row's "`_state_of` (...): no change" text; add the r8 revision-log section.

## Entry-point sweep (required)
For EVERY hub entry point that receives a TapContext (`ack`, `finish`, `reply_ephemeral`, `labels` (its args),
`_run_tap`, `_surface`/`_attempt`/`_order_refusal`, the properties `user_id`/`message_id`, and any other you find),
list what an app can do to the object: rewrite `_token` (any value: unhashable, int subclass, other int), delete it,
never set it (`object.__new__(TapContext)`), and pass a subclass instance (note `@typing.final` and the exact-type
guard; can a subclass even be made at runtime?), plus the same for `_user_id` / `_message_id` where a hub path reads
them. For each cell: the one text-only TapError, or already rowed (name the row), or a gap. Probe each cell on the
contract sketch (scratch probes under /tmp; anything kept goes in red-probes/). Any gap gets the same fix shape (guard,
case, sketch variant + saved red run, probe row, MP) inside this fold. Return the table in your summary.

## B2-02 INFO
`token-rewritten` runs both variants in one case. Split it into `token-rewritten-unhashable` and
`token-rewritten-restored` (or a PH9b/MP32 row per variant) so each variant has its own saved red run on
`pop_by_slot`; re-save PH9b accordingly and add the second probe row; MP32's rows/reason follow.

## Size
The plan is 183,324 bytes. Keep it at or under ~185,000 bytes; trim only text this fold touches.

## Scripts must, at your head, exit as before
`anchor-sweep.sh` (plan mode) exit 0; `--build` still failing (by design, report count); `change-list.sh` exit 0;
`selftest.sh` exit 0; `redruns.sh check '^P'` exit 0; the room's
`cd /home/user/YahirReusableBot-cloud && python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
exit 0. Replace `check-inputs.txt` with this head's outputs. Update the plan's totals (rows, MPs, probe red runs, probe
case/pass/fail counts), Sizing (changed lines, hours) and the revision log (r8: B2-01, B2-02, sweep).

## Wording rule (S-489)
Phrase all security text as verification, never attack wording. Grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword prose hits; ids/variant names too.

## Rules
Synthetic data only. No credentials, no network, no Discord. Modify nothing outside this task dir. Do not commit;
the orchestrator commits. Never stop to ask: decide. Return: a short summary (plan lines/bytes; each item -> plan
lines, rows, MP, saved red-run file and its first failure line; the entry-point sweep table; all script exit codes and
last lines; size/hours; any doubt).
