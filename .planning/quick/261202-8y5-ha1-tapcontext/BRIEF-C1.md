# Brief for the C1 fold planner (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) + HA-2 (registration proof), revision r9 at ecb2169 (not sealed;
branch head f75225a). Check round c1 (`PLAN-CHECK-c1.md`) found 1 BLOCKER (C1-01) and 3 INFO (C1-02..C1-04). The owner
ruled (Q-754 = 1, D-2859): apply c1's probed cut-first fix; record app code deliberately written against the tap
boundary as outside the threat model (a non-gating known limit); no new per-step rule or trigger; plus the rest of the
settled fold. You make ONE planner revision (r10) of `261202-8y5-PLAN.md`. Plan only: NO library code, NO tests under
`tests/`; probes, sketches and scripts under this task dir only. Change nothing else: keep every other HA-1/HA-2
clause, row and MP as it is.

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`; in this task dir: `PLAN-CHECK-c1.md` (THE ITEMS, with c1's tested
   fix), `261202-8y5-PLAN.md` (r9), `PLAN-CHECK.md`, `REVIEW-r1.md`, `BRIEF-R1.md` (its red-run, script and size rules
   still apply), `BRIEF-B2.md`, `BRIEF-B1F.md`, `BRIEF-B1.md` (Q2 literal-cell rule), the four scripts +
   `expand-cells.py`, `red-probes/` (`ha1_harness.py`, `tap_sketch.py`, `proof_sketch.py`, `test_ha1_probe.py`,
   `test_ha2_probe.py`, `sweep_probe.py`, `boundary_probe.py`, `frames_probe.py`, `runs/`), `check-inputs.txt`;
   `.planning/cloud/STEP-REPORT-hub-ha1.md` section "## r1 review fold"; the v2 plan
   `.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md` (this unit extends it).
3. The room's red-run checker (READ-ONLY): `/home/user/yahir-rig/docs/triage/precheck-redruns.py` (run `--help`).
c1's scratch probes (`/tmp/c1probe`, `/tmp/c1fix`) do not exist in this container; rebuild what you need from c1's text.

## THE FOLD (exactly these five; nothing else changes)
1. C1-01 (BLOCKER): the cut-first fix exactly as c1 tested it. In `_detach`: read `tb`; then set `__traceback__`,
   `__cause__` and `__context__` to None through `BaseException`'s descriptors, in their own step, BEFORE any frame
   check; then walk the saved `tb` under a separate `try`, so a failing `_is_hub_frame` only ends the walk. Apply it to
   the plan (Design :195-201 and the Runtime guarantee text, Task 2's checklist, the N-row(s) for `_detach` with sed
   lines / Mandated lines where the text is new) and to the contract sketch `red-probes/tap_sketch.py`. Add:
   - an R10 param (e.g. `globals-check-raises`: the kit input is a function whose globals dict holds a key whose hash
     equals `hash("__name__")` and whose `__eq__` raises; it records its `LookupError` and re-raises during `tap.ack`;
     expect the one TapError, links cut, no walker hit from any recorded object);
   - a sketch variant with the r9 order (one `try`, walk then cut) saved red for its OWN reason (the R10 param, not an
     import or unrelated failure), as a P row with its saved run under `red-probes/runs/`;
   - an MP that restores the single `try` in the build, with its own reason pattern;
   - a `boundary_probe.py` cell for the frame check that raises (re-save `runs/boundary-contract.txt`).
   Reword the Design sentence: the links are cut first, and a failing frame check ends the walk (drop "never raises"
   wording for `_detach` only if it no longer holds as stated; keep it accurate).
2. Threat model / known limits: record, as a NON-GATING known limit outside the threat model, "app code deliberately
   written against the boundary" (that phrase or very close). Name it ONCE in the threat model's out-of-model list
   (the "Out of model" section). Do NOT add a new per-step rule, a new trigger, or a list of further cases.
3. C1-02 (INFO): add one Design line listing the boundary steps and their guards (with C1-01's new `_detach` entry).
   A guard row for `boundary-contract.txt` is optional (your call; say which).
4. C1-03 (INFO): add 35ed215 to the r4 revision-log pointer; make the r9 and r10 log entries point to a real section:
   "detail: REVIEW-r1.md + this log" (r9) and "detail: PLAN-CHECK-c1.md + this log" (r10), or the step report's
   "## r1 review fold" / "## C1 fold (D-2859)" sections (both exist / will exist in `.planning/cloud/STEP-REPORT-hub-ha1.md`).
5. C1-04 (INFO): state `_fallback`'s 100-character cut and its bare second fallback (`TapContext.<op> failed`) in the
   text-format row (Public surface :105 area); slice `detail` before concatenating in `_describe` (plan text + sketch),
   keeping the final 300-character result identical.
Update anchors, row/MP counts, totals and Sizing for every change. Strict bar: every fix is red-first, with a row (or
saved sketch variant) that is red without it. For item 5's `_describe` slice, say which existing row pins the text
(or add a cell) so a regression is red.

## Red runs
Run from the hub checkout with `uv run --frozen pytest ...` exactly as the cell says; save under `red-probes/runs/`
(header `$ <cell's exact command>`, `exit: N` trailer, as the existing files); literal probe rows (no macros) quoting
each first failure text; next free MP (MP44...). If probe line numbers move, re-save the affected runs so each row's
quoted text equals its saved first `E` line (as r8/r9 did). Record the full probe file's totals before and after
(r9 saved: 391 cases, 152 failed, 239 passed; `-k contract` 153 passed).

## Size
The plan is 189,983 bytes. Aim to stay at or under ~192,000 bytes; trim only text this fold touches. Do not condense
other text (C1-03 noted that earlier trims went outside the fold).

## Scripts must, at your head, exit as before
`anchor-sweep.sh` (plan mode) exit 0; `--build` still failing (by design, report count); `change-list.sh` exit 0;
`selftest.sh` exit 0; `redruns.sh check '^P'` exit 0; the room's
`cd /home/user/YahirReusableBot-cloud && python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
(YAHIR_RIG=/home/user/yahir-rig) exit 0; `boundary_probe.py` exit 0 on contract. Replace `check-inputs.txt` with
this head's outputs. Update the plan's totals, Sizing and the revision log (r10: each item -> what changed).

## Wording rule (S-489)
Phrase all security text as verification, never attack wording. Grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword any hit, ids/variant names too.

## Rules
Synthetic data only. No credentials, no network beyond what `uv run --frozen` already has cached, no Discord. Modify
nothing outside this task dir. Do not commit; the orchestrator commits. Never stop to ask: decide. Return: a short
summary (plan lines/bytes; each item -> plan lines, rows, MP, variant, cell, saved red-run file and its first failure
line; all script exit codes and last lines; probe totals before/after; size/hours; any doubt).
