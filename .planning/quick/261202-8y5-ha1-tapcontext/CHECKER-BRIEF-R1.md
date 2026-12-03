# Brief for the HA-1 + HA-2 plan checker, r1 review fold round c1 (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus HA-2
(registration proof), at revision r9. Host plan-review round 1 over the r8 seal (codex RV-003427 PASS + 3 follow-ups;
claude RV-003429 FAIL: 1 blocks + 5 follow-ups + 1 info; all copied verbatim in `REVIEW-r1.md` with the lead's ruling
D-2834 for F1) is folded into r9 (assignment: `BRIEF-R1.md`). You are a FRESH checker: judge the plan on its own; read
earlier PLAN-CHECK files only to see whether their items are closed.

Inputs: `REVIEW-r1.md`, `BRIEF-R1.md`, `BRIEF.md`, `BRIEF-HA2.md`, `BRIEF-B1.md`, `BRIEF-B1F.md`, `BRIEF-B2.md`,
`hub-ask-HA-2.md`, `CHECKER-BRIEF.md` (HA-1 items 1-7 still apply), `CHECKER-BRIEF-HA2.md` (items A-G still apply),
`CHECKER-BRIEF-B1.md`, `CHECKER-BRIEF-B1F.md`, `CHECKER-BRIEF-B2.md` (their items still apply), `PLAN-CHECK*.md`, the
scripts, `red-probes/`, `check-inputs.txt`. Hub code: `yahir_reusable_bot/discord/`; v2 plan
`.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md`; discord.py 2.7.1 in the hub `.venv`.
The r9 diff: `git diff 4b7256e R9SHA -- .planning/quick/261202-8y5-ha1-tapcontext/` (R9SHA = the commit whose subject
starts `plan(quick-261202-8y5): revision r9`; find it with `git log --oneline`).

## Verify, at minimum
F1 (D-2834, narrow shape). `_attempt`'s except block calls `_detach(exc)` FIRST, then builds the text under its own
   `try/except Exception` with the fixed fallback `TapContext.<op> failed: <Name>`. The Design states it as a runtime
   guarantee; no "cannot raise" claim about `_describe` remains (:33, :185-189, :328, :496, N-65, key link :50 at r8).
   Actually probe the contract sketch from app-code position: a kit input raising `LookupError(10**5000)` during
   `tap.ack(...)` gives the one text-only TapError with the fallback, no walker hit; also try other app-controlled
   values that make text building raise (huge str args -> MemoryError is not required to run, but reason about it).
   R10 `int-arg-over-limit`, the R9 `_describe` case, the saved red variant (re-run its cell; compare to the saved
   file) and the MP removing the guard (own reason) exist.
BOUNDARY. The planner's boundary sweep: every hub step after the TapError boundary on the tap path (and HA-2's
   `_keep_proof`) is either under a guard or brought under it. Probe any you doubt. A step that can still raise past
   the boundary on an app-controlled value is the F1 class: report it as a WARNING at least, labelled "F1 class".
FOLLOW-UPS. codex F1-F3, claude F2-F7: each held as REVIEW-r1.md "How to take each" says (cases with text prefix and
   `calls == []`, red runs, MPs, wording, Rows-table behavioural red per Task 1 row, size re-derived from moved files with
   evidence files counted separately, save count, hours, J1 `refused-setup` + MP, :396 narrowed + Out of model 9,
   `state.clone` rule + H2 `after-finish-none`).
SIZE. Plan size <= ~190,000 bytes; nothing outside the fold trimmed.
X. Nothing else changed: every other HA-1/HA-2 clause, row and MP is kept; totals, Sizing and revision log consistent.
S. Run yourself (from /home/user/YahirReusableBot-cloud): `anchor-sweep.sh` (plan mode exit 0; `--build` still
   failing), `change-list.sh` (exit 0), `selftest.sh` (exit 0), `redruns.sh check '^P'` (exit 0),
   `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
   (exit 0); re-run every new or re-saved probe row and compare to the saved output.
W. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive);
   a prose hit in the planner's files is a WARNING (the briefs, REVIEW-r1.md and PLAN-CHECK files quote the rule).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id (C1-NN), plan
location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-c1.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Scratch probes go under /tmp only. Do not edit the plan or any other file. No network, no commits.
