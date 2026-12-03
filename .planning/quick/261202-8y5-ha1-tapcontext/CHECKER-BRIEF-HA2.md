# Brief for the HA-1 + HA-2 plan checker (quick 261202-8y5, HA-2 fold rounds, orchestrator-written)

You check `261202-8y5-PLAN.md` in this task dir: the WHOLE unit, HA-1 (`slot_contributor` + `TapContext`) plus
HA-2 (registration proof), folded into one plan. You are a FRESH checker: judge the plan on its own; read earlier
PLAN-CHECK files only to see whether their items are closed.

Inputs: `BRIEF.md` (HA-1 assignment: the consumer's ask and the D-2818 contract), `BRIEF-HA2.md` (fold assignment),
`hub-ask-HA-2.md` (the HA-2 ask, verbatim from the asker), `CHECKER-BRIEF.md` (the HA-1 check list: items 1-7 all
still apply to the HA-1 part), `PLAN-CHECK-r1..r3.md` (+ any later `PLAN-CHECK-f*.md` from this fold), the four
scripts, `red-probes/`. Consumer (READ-ONLY): `/home/user/GSD-alert-bot` @4c1b459, `.planning/phases/01-tap-to-answer-card/`
`01-CONTEXT.md` :585 (HA-2 row), :689 (D-71), `01-02-PLAN.md` :40-41, :100; `01-01-PLAN.md`, `01-04-PLAN.md` for HA-1.
Hub code: `yahir_reusable_bot/discord/gateway.py`, `panelkit.py`; v2 plan
`.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md`.

## Verify, at minimum
A. HA-1 state: R3-01 (`finish(view=None)` removes the card's buttons; GSD-alert-bot 01-CONTEXT.md:584,
   01-04-PLAN.md:40/429) is closed by revision r3 (H12, MP23, MP24, PH12/PH12b) and still closed after the fold; the
   r1-r3 items stay closed; the "revision r3 doubts" in `PLAN-CHECK.md` (kit with other items disabled by
   finish(view=None); the ack's clone still filed for a message with no buttons; H12 after-ack ack with disabled=False)
   are judged. Everything in `CHECKER-BRIEF.md` items 1-7 for HA-1.
B. HA-2 surface matches the ask exactly: `registration_proof(client) -> list[str]` (text only, `[]` = clean) in
   `yahir_reusable_bot.discord`; `build_client` records its installed set at build time (views, dynamic items,
   `on_*` names AND function identity, `_listeners` / `extra_events`) and the proof compares for EQUALITY against
   that record (extra, changed, missing all count; never a list of forms); it runs at the end of `setup_hook` and the
   result is kept; `BotThread.registration_mismatches(*, fresh=False, timeout=2.0) -> list[str] | None` with
   fresh=True on the bot loop (no client read on the caller thread), fail-closed (timeout, stopped loop, raising
   proof -> one-entry non-empty list naming the reason, never `[]`), never raises, None before setup_hook.
   Check the design is buildable against discord.py 2.7.1 as installed (`.venv`): where `on_*` and `_listeners` /
   `extra_events` actually live, how the view store and dynamic items are read, how the kit's own clones (incl. a
   clone built after taps) are told apart from other views, the race of the stored result vs setup_hook.
C. Every ask row and the three mutants map to a row id / MP / saved red run that is red for its own reason (re-run a
   sample yourself: `cd /home/user/YahirReusableBot-cloud && uv run --frozen pytest <file under red-probes/>` and
   compare with the saved outputs and the plan's cells). The proof's text carries no discord object (HA-1's reach
   walker on the returned list).
D. The plan says v2's registration checks and HA-2's proof are separate, names the v2 check that runs at
   registration, and HA-2 does not replace or weaken it; no v2 check is weakened.
E. Whole-unit updates: Tasks (GSD format, red-first, verify commands that would fail when wrong), anchor map /
   mandated lines, change scope (gateway.py now edited), CHANGELOG (minor, additive), Out of model, size and hours
   for the whole unit; no remaining "HA-2 out of scope" text.
F. Scripts: run `anchor-sweep.sh` (plan mode), `change-list.sh`, `selftest.sh`, `redruns.sh check '^P'` yourself;
   they must exit as the plan says (0 each at this head).
G. Wording rule S-489: grep the task dir for `bypass|rogue|hostile|attack|exploit|malicious|leak`
   (case-insensitive); a prose hit in the planner's files is a WARNING (the briefs and PLAN-CHECK files quote the rule
   itself; that is not a hit).

Severity: BLOCKER = the plan would build something that violates the contract/ask or cannot be built/verified as
written; WARNING = a real gap or inconsistency the builder could trip on; INFO = advisory. Each item: id
(F<round>-NN), plan location, evidence (command + output where you ran one), exact fix.

Write your result to `PLAN-CHECK-f<round>.md` in the task dir (round number given in your prompt) with a first line
exactly `VERDICT: PASSED (0 BLOCKER, 0 WARNING, N INFO)` or `VERDICT: ISSUES FOUND (B BLOCKER, W WARNING, N INFO)`.
Do not edit the plan or any other file. No network, no commits.
