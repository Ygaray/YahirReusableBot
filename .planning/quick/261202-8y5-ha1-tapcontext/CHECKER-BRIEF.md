# Brief for the HA-1 plan checker (quick 261202-8y5, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir against the planner's assignment `BRIEF.md` (same dir; it holds the
consumer's ask verbatim, the D-2818 contract and the required plan contents). You are a FRESH checker: judge the plan
on its own; do not trust earlier PLAN-CHECK files' conclusions (read them only to see whether earlier items were
closed).

Verify, at minimum (the GSD plan-checker dimensions plus):
1. Every D-2818 clause maps to rows + an MP + a recorded red run: return None; one hub exception class, text only,
   `from None`, `__suppress_context__`; no discord object through return value, exception attrs/args, `__context__`,
   `__cause__`, traceback tb-chain frame locals, TapContext attributes/`vars()` walk, `on_tap` arguments. Each channel
   row is a WALKER over a precisely defined edge set with a predicate that provably fires on the harness's stand-ins
   (not a single-attribute check). Each MP reverts its guarantee and its row goes red. Re-run a sample of the probes
   yourself (`cd /home/user/YahirReusableBot-cloud && uv run --frozen pytest ...` on the files under red-probes/) and
   compare with the saved outputs and the plan's red-run cells.
2. The traceback claim is proven, not asserted: which frames are on the tb chain when app code catches the hub
   exception, what each frame's f_locals holds, and the button callback's frame while `on_tap` runs. Excluded edges
   (globals, class dicts, `f_back`, ...) are named under Out of model with a reason.
3. The public surface is complete and consistent with the consumer's use (GSD-alert-bot 01-01-PLAN.md interfaces and
   Task 2 `on_tap`, read-only at /home/user/GSD-alert-bot): labels shape fixed; canonical mode; five per row; custom ids;
   ack/finish/reply_ephemeral semantics incl. already-responded and deleted message; finish after ack; embed dict
   conversion; concurrency.
4. v2 is not weakened: build gate after v2 lands; every new bind passes `_bindable`; v2's pinned bind-site list and AST
   rules are updated, not loosened; exact-type checks, gate, registration hook named. Cross-check against v2's plan
   `.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md`.
5. Scripts: run `anchor-sweep.sh` (plan mode), `change-list.sh`, `selftest.sh`, `redruns.sh check` (or the mode the
   plan says) yourself; they must exit as the plan says. Anchor rows match Mandated lines; change scope complete.
6. Tasks: GSD format, red-first TDD, verify commands that would actually fail when wrong; CHANGELOG (minor, additive);
   sizing/hours present; HA-2 named out of scope; Out of model section.
7. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive);
   any prose hit is a WARNING.

Severity: BLOCKER = the plan would build something that violates the contract or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Be concrete: each item has
an id (R<round>-NN), the plan location, the evidence (command + output where you ran one), and the exact fix.

Write your result to `PLAN-CHECK-r<round>.md` in the task dir with a first line exactly
`VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Do not edit the plan or any other file. No network, no commits.
