VERDICT: ISSUES FOUND (1 BLOCKER, 0 WARNING, 3 INFO)

# Plan check b1 (pre-check B1 fold): quick 261202-8y5, HA-1 + HA-2, whole unit at revision r6

Checker: fresh, non-interactive (GSD_TEXT_MODE=1). Plan `261202-8y5-PLAN.md` at 4ac5f84 (1194 lines, 179,339 bytes);
r6 diff = `git diff 25b77ea 4ac5f84 -- .planning/quick/261202-8y5-ha1-tapcontext/`. Probes run from
/home/user/YahirReusableBot-cloud with `uv run --frozen` (CPython 3.13, discord.py 2.7.1 from `.venv`). Scratch probes
lived in /tmp/b1probe only; nothing in the repo was written except this file.

## Summary

r6 closes the r5 reach channel it was asked to close. TapContext has no `__weakref__`, the walker follows weak
references and their callbacks, G2 and the r5-walker plant both behave as the plan says, and the macros are gone (the
room's checker exits 0). The fix adds a new problem, though. Under the plan's own model, the app can write to the
tap's `_token` slot, and `_run_tap`'s mandated `finally: _TAP_STATE.pop(tap._token, None)` (N-122) reads that slot after
on_tap returns. That means it runs app code (`__hash__` / `__eq__`) in a hub frame whose callers hold the interaction.
It also means the tap's real entry can survive on_tap. Both effects are reproduced on the `contract` sketch below
(B1F-01).

## Items

### B1F-01 BLOCKER: `_run_tap` closes the tap by re-reading the app-writable `_token` slot (N-122)

- Where: Design "The button and its callback"/"What each frame holds" (:151, `finally: _TAP_STATE.pop(tap._token, None)`),
  Design "Private state" (:158-172), Mandated slots.py line `_TAP_STATE.pop(tap._token, None)`, anchor N-122 (:924),
  Task 2 checklist (`_run_tap` (N-17, N-122)), sketch `tap_sketch.py:162-166` (`_close`).
- required_property: (a) no method of an app object runs in a hub frame whose callers hold discord objects, so no
  exception that an app method raised and recorded can reach the interaction through its traceback (the R9 channel,
  D-2818); (b) after on_tap returns, the tap's entry is popped and a stored TapContext is inert (truths :34, H9, the
  CHANGELOG's "After `on_tap` returns, the context is closed").
- Why it is in model: the plan itself treats "a `_token` the app rewrote" as in model. `_state_of` guards it with
  `type(tap._token) is int` (:161-163), and Out of model 2 discusses an app writing a token into `_token` (:710-712).
  `__slots__` members are writable. Only the close path (`_run_tap`'s finally) has no guard. It pops by whatever the slot
  holds when on_tap returns. The r5 shape popped by the exact tap, which has object hashing, so r6 introduced this.
- Evidence (contract sketch, from app position; `/tmp/b1probe/test_b1_token.py`, run as
  `uv run --frozen pytest -q -s -p no:cacheprovider /tmp/b1probe/test_b1_token.py`):
  1. on_tap does `tap._token = Tok()` where `Tok.__hash__` raises `RuntimeError` and appends it to an app list. Result:
     `recorded: [RuntimeError('app hash')]`, `hits: ['rec[0].__traceback__.tb_frame.f_locals[interaction] ->
     FakeInteraction', 'rec[0].__traceback__.tb_frame.f_locals[item] -> _SlotButton',
     'rec[0].__traceback__.tb_frame.f_locals[self] -> PanelKit']`, `state left: 1`. The exception leaves
     `_run_tap`'s finally and unwinds through `_SlotButton.callback` and discord.py's `_scheduled_task`. Those frames
     hold the interaction, the button and the kit, and the app holds that traceback. That is the walker's included
     edge `__traceback__ -> tb_frame -> f_locals`.
  2. on_tap saves its token, sets `tap._token = 0` and returns. After that the app restores the token and calls `ack`.
     The fake records `('edit_message', {'content': 'late', ... 'view': <PanelCloneView ...>})`. The tap was not
     closed: H9 fails, and the interaction, kit and clone stay in `_TAP_STATE` for the life of the process.
- Fix: close by the hub's own int, not by re-reading the slot. In `_run_tap`, read `token = tap._token` before
  `await on_tap(...)` (the hub wrote it, the class is exact `TapContext` and no app code has run yet), then
  `finally: _TAP_STATE.pop(token, None)`. Another way is to pass the token from `_open_tap` into `_run_tap`. N-17 then
  changes too, and the frame still holds only ints and the tap. Then:
  - Update N-122 to the new line, and update Design :151 and "Private state".
  - Add an H9 parameter or row, `token-rewritten`, that covers both scenarios above: (1) after the tap, `_TAP_STATE`
    is empty and nothing the app recorded reaches a discord object; (2) a late ack with the token restored raises
    "this tap is closed" and makes no call.
  - Add a sketch variant (e.g. `pop_by_slot`, the r6 shape) that turns that case red for its own reason, saved under
    `red-probes/runs/`, plus an MP that reverts the build to `pop(tap._token, None)`.
  - Update totals, Sizing and the revision log.

### B1F-02 INFO: MP30 / MP31 markers do not pin their own reason

- Where: :692 (MP30) and :693 (MP31). Both say only "rows `R6`", so `redruns.sh` accepts any R6 probe reason, PR6's
  generic `... through the TapContext or on_tap's arguments` included. An MP30 build that went red through some other
  path (for example a leftover `_spare`) would still pass the check.
- Fix: add `reason` patterns. For MP30: ``reason `__weakref__\.__callback__` `` (PR6c's). For MP31:
  ``reason `through labels\x27 arguments` `` (PR6d's).

### B1F-03 INFO: the sketch's `ack` / `finish` have defaults; the plan says they have none

- `tap_sketch.py:132,135` gives `disabled: bool = True` and `view: str | None = "clone"`. My probe printed
  `__kwdefaults__` `{'disabled': True}` / `{'view': 'clone'}`. Design :169 ("`__func__` = a plain function with no
  closure or defaults") and the Mandated N-4/N-5 signatures have no defaults, so the build follows N-4/N-5 and the
  values are plain builtins either way. No reach. Keep the sketch and the mandated lines in step at the next touch.

### B1F-04 INFO: plan size

- The plan is 179,339 bytes (r5: 153,598). BRIEF-B1 accepts the Q2 expansion growth. Noted only for the size ceiling
  that F2-01 named.

## Brief checklist

| item | result | evidence |
|---|---|---|
| B1 channel closed | yes for `__weakref__` (see B1F-01 for the new close-path gap) | contract sketch from on_tap: `getweakrefs(tap) == []`, `tap.__weakref__` -> AttributeError, `weakref.ref(tap)` -> TypeError, slots `_user_id/_message_id/_token` (+ the sketch-only `_spare`), `__reduce_ex__` state ints only, method `__closure__`/`__defaults__` None, `contextvars.copy_context()` holds no discord object (on_tap: `decimal_context`; labels: `_TAP_RENDER='labels'`), walker over on_tap/labels functions and labels' `SelectedContext` -> `[]`; `gc.get_referrers(tap)` -> coroutine only (excluded edge) |
| plan agrees everywhere | yes: truths :34, Public surface :101, Private state :158-172, The walk :272-279, clause map :325-329, Out of model 2 :709-721, N-3/N-11/N-120..N-122, Mandated, Task 1/2, revision log. `grep WeakKey` remaining hits are HA-2 `_RECORDS` and v2 `_CLONE_OWNERS` (both keyed by discord objects the app does not get on the tap path) and MP30/PR6c (the revert) | grep output |
| ":161-162" claim holds | yes (now :168-171) | probe above |
| walker follows `__weakref__`, `getweakrefs`, `__callback__`, KeyedRef slots; proxies leaves | yes (`ha1_harness.py` `edges`/`_edges`) | diff |
| G2 plant red on old harness, green now | yes: PG2b re-run red (`G2: the walk does not follow ['WeakKeyDictionary key (__weakref__ slot)', ...]`), PG2 green | re-run equal to saved |
| sketch variant reverting the fix turns R6 red for its own reason | yes: PR6c re-run: `... ['on_tap.args[0].__weakref__.__callback__.__defaults__[0].().data[value].interaction -> FakeInteraction', '... .kit -> PanelKit']` | re-run equal to saved |
| MP reverts the fix and names R6 | yes, MP30 (see B1F-02) | :692 |
| Q2 literal cells | yes: no `{PROBE}`/`{PRUNS}`/`{TAP}`/... in any table row (only prose :1150/:1157 and v2's V-9 f-string) | grep |
| room checker | `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/.../261202-8y5-PLAN.md --json` -> exit 0, `{"q2": [], "rows": 121, "build": 71}` (71 = 39 + V40 + 31 MPs; 50 probe red rows) | run |
| saved headers = cells | yes for every sampled row (PR6, PR6b, PR6c, PR6d, PG2b, PG2, PC, PR5, PH9, PR10, PJ12, PCJ, PG1): line 1 == `$ <cell>`; the E/FAILED/summary lines of the re-run equal the saved ones (PH9 differs only in an object address) | re-run |
| Q1 | yes: labels' argument is in the entry set (:60-61, :103 SlotLabels note, :276-277, clause map :327), R6 build row :628, PR6d red (`['labels.args[0].kit -> PanelKit']`), MP31 | re-run |
| OOM10 | yes: :741-745 names the in-place `__code__` / closure-cell / `__defaults__` swap (-> `[]`) and `fresh is True` (never raises, so no refusal; `1`/`"yes"` return the kept result) | read |
| X: nothing else changed | yes: after undoing the macro expansion, the only r6 changes are the B1/Q1/Q2/OOM10 lines, totals, Sizing, Scripts, the revision log and the PJ11 re-save (thread ids only) | scripted diff of 25b77ea..4ac5f84 with the expansions undone |
| totals | consistent: probe file 231 cases, 101 failed / 130 passed (re-run); HA-2 57 / 21 / 36; 31 HA-1 red runs in runs/; MPs 31; HA-1 build rows 56, unit 75; anchors 129 (108 new), Mandated 109 | re-run + count |
| S scripts | anchor-sweep plan mode exit 0 (129 rows, 0 failing); `--build` exit 1 (119 of 129); change-list exit 0 (14 files, 0 omissions); selftest exit 0 (incl. the r6 macro plant); `redruns.sh check '^P'` exit 0 (50 red, 6 guard) | run |
| W wording S-489 | no hit outside the briefs and PLAN-CHECK files | `grep -rniE 'bypass\|rogue\|hostile\|attack\|exploit\|malicious\|leak'` |
| earlier items | f2's F2-02 (PJ11 saved with the r4 probe) is closed by the r6 re-save; F2-01 see B1F-04; F2-03 untouched (INFO, build step) | read |
