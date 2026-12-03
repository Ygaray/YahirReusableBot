# Brief for the item-check fold planner, r10 -> r11 (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) + HA-2 (registration proof), revision r10 at 3fc8e0b (sealed at
e5edeab; the seal is removed by this step's plan-open). The review lead's item check of e5edeab
(`review-ic-r10/itemcheck-e5edeabb.md`, model files in `review-ic-r10/model/`) found NOT CLEAR on text only: two inputs
of the F1 class (plants A and B). The lead ruled a small patch. You make ONE planner revision (r11) of
`261202-8y5-PLAN.md`. Plan only: NO library code, NO tests under `tests/`; probes, sketches and scripts under this task
dir only. Change nothing else: keep every other HA-1/HA-2 clause, row and MP as it is.

THE RULING (the lead's words, verbatim): "Take the 2-line fix so the claims at :189/:196 and :33/:219 are true as
written: str.__str__(...) in _name_of, and tb = None before the walk in _detach. Add R9/R10 params with red sketch
variants and one MP each (A: an exception class whose __name__ is a str subclass; B: _NameKey with a recorded __eq__
raise reaching state.interaction via tb). OOM3: say a BaseException from formatting is OOM14. Nit :637 'the row's own'
wording. No new rule or trigger (D-2859)."
(Plan line numbers in the item check and the ruling are lines at e5edeab, i.e. the r10 plan.)

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`; in this task dir: `review-ic-r10/` (THE ITEMS: the item check,
   `model/fix-sketch.diff`, `model/model.py`, `model/run-contract.txt`, `model/run-fix.txt`), `261202-8y5-PLAN.md`
   (r10), `PLAN-CHECK.md`, `PLAN-CHECK-c1.md`, `PLAN-CHECK-c2.md`, `BRIEF-C1.md` (its red-run, script and size rules
   still apply), `BRIEF-R1.md`, `BRIEF-B1.md` (Q2 literal-cell rule), the four scripts + `expand-cells.py`,
   `red-probes/` (`tap_sketch.py`, `ha1_harness.py`, `test_ha1_probe.py`, `boundary_probe.py`, `proof_sketch.py`,
   `runs/` ...), `check-inputs.txt`; `.planning/cloud/STEP-REPORT-hub-ha1.md` section "## C1 fold (D-2859)".
3. The room's red-run checker (READ-ONLY): `/home/user/yahir-rig/docs/triage/precheck-redruns.py` (run `--help`).
   Note item-check note 6: the current precheck may flag PR7, PR7b, PH8b, PH9b as crashes (a false positive in its
   captured-output scan). Report what it prints at your head; do not rework those older rows (out of this fold).

## THE FOLD (exactly these five; nothing else changes)
1. The 2-line fix, as in `review-ic-r10/model/fix-sketch.diff`: `_name_of` returns `str.__str__(name)` (an exact str
   copy; no app method runs); `_detach` sets `tb = None` right after reading what the walk needs (`tb.tb_next`),
   before the walk. Apply it to the plan so the claims at r10 :189/:196 ("runs no method of an app object", "(no app
   method runs)") and :33/:219 ("whatever the app's value") hold AS WRITTEN (do not scope them down), and to truth
   :34, N-65, T-HA1-07 as needed; the N-rows / sed lines and Mandated lines for `_name_of` and `_detach`; Task 2's
   checklist. And to the contract sketch `red-probes/tap_sketch.py`.
2. Plant A: an R9 (or R10) param, e.g. `name-str-subclass`: an exception class whose `__name__` is a str subclass
   whose methods (`__format__`, `__getitem__`, `__str__` ...) record the exception they raise and re-raise; expect the
   one TapError, no app method ran, no walker hit from any recorded object. A sketch variant without the `str.__str__`
   copy (e.g. `name_uncopied`), saved red for its OWN reason (the new param's assertion, not an import or unrelated
   failure), as a P row with its saved run under `red-probes/runs/`. One MP (next free number, MP45) that removes the
   copy in the build, with its own reason pattern.
3. Plant B: an R10 param, e.g. `globals-check-records`: C1-01's `_NameKey` input (kit input function whose globals
   hold a key with `hash("__name__")` and a raising `__eq__`) plus the `__eq__` recording the exception it raises;
   expect one TapError and no walker hit (it reached `state.interaction` through `_detach`'s `tb` local before the
   fix). A sketch variant without `tb = None` (e.g. `tb_kept`) saved red for its OWN reason, as a P row with its saved
   run. One MP (MP46) that removes `tb = None`, with its own reason pattern. Note the item check: the model's second
   hit for B (`f_locals[frame].f_locals[kit]`) is a stub artifact (the model's op hands the kit to the app callable;
   Out of model 1); your harness's real hub path decides.
4. Out of model 3: add ONE sentence saying a BaseException raised from formatting (app code run while the hub formats
   an exception) is covered by Out of model 14. (After fix 1 the hub formats no app value; say it in one sentence.)
5. Nit r10 :637-638: fix "so the failure is the row's own, not a collection error" for the Task 1 ModuleNotFoundError
   (item-check note 5): under the room's rule it is an import crash by design; the behavioural red lives where
   :643-645 says. Reword only that phrase.
No new rule, trigger or list of further cases (D-2859). Optional only if one line: item-check note 7 (HA-2's
`_type_name` in f-strings) is non-gating and NOT in the ruling; leave the HA-2 proof as is.
Update anchors (anchor-sweep rows), row/MP counts, totals, Sizing and the revision log (r11: each item -> what
changed; "detail: review-ic-r10/itemcheck-e5edeabb.md + this log"). Strict bar: every fix is red-first, with a row
(sketch variant) that is red without it.

## Model check
Re-run the lead's model on your r11 sketch:
`python3 -I review-ic-r10/model/model.py <dir holding a copy of your r11 tap_sketch.py>`
Expect 0 hits for `name-str-subclass-format-records` (plant A) and 0 hits on the `tb` path for `globals-eq-records`
(plant B; the remaining `f_locals[frame].f_locals[kit]` hit is the stub artifact, as in `run-fix.txt`). Ideally the
output equals `run-fix.txt`. Report the output.

## Red runs
Run from the hub checkout with `uv run --frozen pytest ...` exactly as the cell says; save under `red-probes/runs/`
(header `$ <cell's exact command>`, `exit: N` trailer, as the existing files); literal probe rows (no macros) quoting
each first failure text. If probe line numbers move, re-save the affected runs so each row's quoted text equals its
saved first `E` line (as r8-r10 did). Record the full probe file's totals before and after (r10 saved: 404 cases, 155
failed, 249 passed; `-k contract` 154 passed). Add boundary_probe cells only if a variant needs one; re-run
`boundary_probe.py` (contract exit 0).

## Size
The plan is 192,688 bytes. Aim to stay near it (this fold adds a few rows; a growth of ~2-3 KB is fine); trim only
text this fold touches. Do not condense other text.

## Scripts must, at your head, exit as before
`anchor-sweep.sh` (plan mode) exit 0; `--build` still failing (by design, report count); `change-list.sh` exit 0;
`selftest.sh` exit 0; `redruns.sh check '^P'` exit 0; the room's
`cd /home/user/YahirReusableBot-cloud && python3 $YAHIR_RIG/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
(YAHIR_RIG=/home/user/yahir-rig): report exit + output (see note 6 above); `boundary_probe.py` exit 0 on contract.
Replace `check-inputs.txt` with this head's outputs.

## Wording rule (S-489)
Phrase all security text as verification, never attack wording. Grep everything you wrote for
`bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword any hit, ids/variant names too.

## Rules
Synthetic data only. No credentials, no network beyond what `uv run --frozen` already has cached, no Discord. Modify
nothing outside this task dir (do not edit `review-ic-r10/`). Do not commit; the orchestrator commits. Never stop to
ask: decide. Return: a short summary (plan lines/bytes; each item -> plan lines, rows, MP, variant, saved red-run file
and its first failure line; model.py output on r11; all script exit codes and last lines; probe totals
before/after; size/hours; any doubt).
