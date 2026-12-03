# Brief for the HA-1 + HA-2 plan checker, C1 fold round c2 (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus HA-2
(registration proof), at revision r10. Round c1 (`PLAN-CHECK-c1.md`) over r9 found C1-01 (BLOCKER) and C1-02..C1-04
(INFO). The owner ruled (Q-754 = 1, D-2859): apply c1's probed cut-first fix; record app code deliberately written
against the tap boundary as outside the threat model (a non-gating known limit); no new per-step rule or trigger; plus
the rest of the settled fold. The planner's assignment is `BRIEF-C1.md`. You are a FRESH checker: judge the plan on
its own; read earlier PLAN-CHECK files only to see whether their items are closed.

Inputs: `PLAN-CHECK-c1.md`, `BRIEF-C1.md`, `BRIEF-R1.md`, `REVIEW-r1.md`, `BRIEF.md`, `BRIEF-HA2.md`, `BRIEF-B1.md`,
`BRIEF-B1F.md`, `BRIEF-B2.md`, `hub-ask-HA-2.md`, `CHECKER-BRIEF*.md` (their items still apply), `PLAN-CHECK*.md`, the
scripts, `red-probes/`, `check-inputs.txt`. Hub code: `yahir_reusable_bot/discord/`; v2 plan
`.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md`; discord.py 2.7.1 in the hub `.venv`.
The r10 diff: `git diff ecb2169 R10SHA -- .planning/quick/261202-8y5-ha1-tapcontext/` (R10SHA = the commit whose
subject starts `plan(quick-261202-8y5): revision r10`; find it with `git log --oneline`).

## Verify, at minimum (the five fold items)
1. C1-01 (cut-first). In the plan and the contract sketch `red-probes/tap_sketch.py`, `_detach` reads `tb`, then sets
   `__traceback__`, `__cause__` and `__context__` to None through `BaseException`'s descriptors in their own step
   BEFORE any frame check, then walks the saved `tb` under a separate `try` so a failing `_is_hub_frame` only ends the
   walk. Design :195-201-area and Runtime guarantee text, Task 2's checklist and the `_detach` N-row say so; the
   Design sentence reads "links cut first; a failing frame check ends the walk". Actually probe the contract sketch
   from app-code position with c1's input (a kit input function whose globals hold a key with `hash("__name__")` and a
   raising `__eq__`, recording its `LookupError` and re-raising during `tap.ack`): one TapError, links cut, no walker
   hit. The R10 param, the r9-order sketch variant saved red for its OWN reason (re-run its cell; compare to the saved
   file), the MP restoring the single `try` (own reason pattern) and the `boundary_probe.py` cell exist.
2. Known limit. "App code deliberately written against the boundary" (or very close) is named ONCE in the plan's
   out-of-model list as a non-gating known limit; no new per-step rule, no new trigger, no list of further cases.
   (Per D-2859, do not raise new findings that are only further instances of deliberately written app code; a
   step past the boundary that fails on an ordinary app value is still in scope.)
3. C1-02. One Design line lists the boundary steps and their guards, incl. the new `_detach` entry.
4. C1-03. The r4 pointer cites 35ed215; r9 and r10 log entries point to a real section.
5. C1-04. The text-format row states `_fallback`'s 100-character cut and the bare `TapContext.<op> failed`;
   `_describe` slices `detail` before concatenating (plan + sketch) with the same final text; a row pins it.
X. Nothing else changed: every other HA-1/HA-2 clause, row and MP is kept (no condensing outside the fold); anchors,
   row/MP counts, totals, Sizing and revision log consistent; strict bar (each fix red-first).
S. Run yourself (from /home/user/YahirReusableBot-cloud): `anchor-sweep.sh` (plan mode exit 0; `--build` still
   failing), `change-list.sh` (exit 0), `selftest.sh` (exit 0), `redruns.sh check '^P'` (exit 0),
   `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
   (exit 0), `boundary_probe.py` (exit 0 on contract); the full probe file totals vs the plan's stated totals;
   re-run every new or re-saved probe row and compare to the saved output.
W. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak`
   (case-insensitive); a prose hit in the planner's files is a WARNING (the briefs, REVIEW-r1.md and PLAN-CHECK files
   quote the rule).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id (C2-NN), plan
location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-c2.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Scratch probes go under /tmp only. Do not edit the plan or any other file. No network, no commits.
