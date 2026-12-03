# QUESTIONS-build — quick 261202-1na (hub v2 build)

## Code r1 fold (D-2869) — Proceeding on the recommendations unless you say

- **CF-Q1** MP7's saved run also fails `R22[bad-clone]` (`test_setup_hook_logs_the_refusal_at_critical_then_reraises[bad-clone]`,
  tests/test_panel_gate_one_door.py) on `E AttributeError: 'View' object has no attribute '_owner'` (red-runs/MP7.txt:887),
  the same crash form F1 removed from R6. R22 is NOT in MP7's listed rows (`R6[setup_hook-plain-view] R6[summon-plain-view] R42`),
  so neither `redruns.sh check` nor `precheck-redruns.py --build` reads it, and it was in the committed FAILED-id set at ca753e87 too.
  Options: (a) leave it (no listed row proves anything by it); (b) give R22's setup_hook branch the same any-exception catch in a
  later unit. **Recommendation: (a)** for this unit (D-2869 names only R6 and R54; no claim depends on R22 in MP7); file (b) as a
  test-hygiene follow-up if the lead wants every MP failure, listed or not, to be by assertion.
