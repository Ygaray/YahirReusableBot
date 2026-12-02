# Brief for the HA-1 + HA-2 plan checker, pre-check B1 fold round (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus HA-2
(registration proof). It was sealed at r5 (check f2 PASSED); the review lead's pre-check bounced it on B1, and
revision r6 folds B1, Q2, Q1 and an Out-of-model-10 note (assignment: `BRIEF-B1.md`, which quotes the pre-check items
verbatim and the lead's ruling). You are a FRESH checker: judge the plan on its own; read earlier PLAN-CHECK files only
to see whether their items are closed.

Inputs: `BRIEF.md`, `BRIEF-HA2.md`, `BRIEF-B1.md`, `hub-ask-HA-2.md`, `CHECKER-BRIEF.md` (HA-1 items 1-7 still apply),
`CHECKER-BRIEF-HA2.md` (items A-G still apply to the whole unit), `PLAN-CHECK-r1..r3.md`, `PLAN-CHECK-f1.md`,
`PLAN-CHECK-f2.md`, the four scripts, `red-probes/`, `check-inputs.txt`. Hub code: `yahir_reusable_bot/discord/`
(`gateway.py`, `panelkit.py`, `selection.py`); v2 plan
`.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md`. Python stdlib as installed in the venv
(`uv run --frozen python -c "import weakref, inspect; print(inspect.getsourcefile(weakref))"`).

## Verify, at minimum
B1. The `__weakref__` reach channel is CLOSED as the lead ruled: TapContext's slots hold an int token and no
   `__weakref__`; the private state is keyed by that token (not by the app-held object); every place in the plan
   (Public surface, Private state, Mandated lines, Out of model, CHANGELOG/EXTENSION-GUIDE text, sketch) agrees; the
   ":161-162" claim now holds. Look for any OTHER edge from the tap / on_tap's args / labels' args / TapError / its
   traceback to `_TapState` that is in neither the walker's included edges nor Out of model 2's excluded list
   (e.g. weakref callbacks, `__weakref__`, `__class__`, descriptors, gc referrers): actually probe the contract sketch
   from app-code position. The walker (harness) follows `__weakref__` and a weakref's `__callback__` (and its
   `__defaults__` / closure, referent); a G2 plant shows it sees the edge (red on the old harness, green now); the
   sketch variant reverting the fix turns R6 red for its own reason; an MP reverts the fix in the build and names R6.
Q2. Every red-run cell is literal (no `{...}` macros); run
   `cd /home/user/YahirReusableBot-cloud && python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
   -> exit 0; `redruns.sh` runs exactly the cell's command; saved headers match the cells.
Q1. labels' `selection` argument is in the channel entry set with a row and a red sketch variant for its own reason.
OOM10. Out of model 10 names the in-place mutated handler (`__code__` / closure cell swap -> `[]`) and `fresh=`
   (only `True` is fresh; never raises, so no refusal).
X. Nothing else changed: every other HA-1/HA-2 clause, row and MP is kept (`git diff 25b77ea -- <task dir>` shows the
   r6 diff); totals, Sizing and revision log updated consistently.
S. Scripts: run `anchor-sweep.sh` (plan mode exit 0; `--build` still failing), `change-list.sh` (exit 0),
   `selftest.sh` (exit 0), `redruns.sh check '^P'` (exit 0) yourself; re-run a sample of probe rows (incl. every new
   one) with the cell's exact command and compare to the saved output.
W. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive);
   a prose hit in the planner's files is a WARNING (the briefs and PLAN-CHECK files quote the rule itself).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id (B1F-NN), plan
location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-b1.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Do not edit the plan or any other file. No network, no commits.
