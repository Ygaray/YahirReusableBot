VERDICT: ISSUES FOUND (0 BLOCKER, 1 WARNING, 1 INFO)

# Plan check b2 (B1F-01 fold): quick 261202-8y5, HA-1 + HA-2, whole unit at revision r7

Checker: fresh, non-interactive (GSD_TEXT_MODE=1). Plan `261202-8y5-PLAN.md` at 3a42787 (1213 lines, 183,324 bytes).
The r7 diff is `git diff 0d24479 3a42787 -- .planning/quick/261202-8y5-ha1-tapcontext/`. Probes ran from
/home/user/YahirReusableBot-cloud with `uv run --frozen`. Scratch probes were in /tmp/b2probe only (copies of
`ha1_harness.py`, `tap_sketch.py` and `test_ha1_probe.py`, plus `test_b2_*` cases). Nothing in the repo was written
except this file.

## Summary

r7 closes B1F-01 as asked. `_run_tap` reads `token = tap._token` once, before `await on_tap`, and pops by that local int.
N-122, the new N-123, the Mandated block, Design (:150-152, "Private state" :161-165), the truths (:34), frames (1)
(:308), the clause map (:332), T-HA1-04, N-17 and Task 2 all say the same thing. I probed both scenarios from app-code
position and ran each on its own (not only as the combined H9 case). Both are green on `contract` and red on
`pop_by_slot`. B1F-02, B1F-03 and B1F-04 are closed. Every script exits as the brief expects.

One other `_token` read site still breaks the plan's own contract text. `_state_of` reads the slot without a guard, so
a TapContext whose `_token` slot is unset (`del tap._token` in on_tap, or `object.__new__(TapContext)`) makes `ack` /
`finish` / `reply_ephemeral` raise `AttributeError` instead of a TapError (B2-01). This does not reach a discord object,
run app code or leave state behind, so it is not a blocker.

## Items

### B2-01 WARNING: an unset `_token` slot makes the three methods raise AttributeError, not TapError

- Where: Design "Private state" (:165-167, `_state_of`: "None unless `type(tap) is TapContext` and `type(tap._token) is
  int`"); Mandated `def _state_of(tap: TapContext) -> _TapState | None:` (N-121); sketch `tap_sketch.py:160`
  (`token = tap._token`); r7 revision-log B1F-01 row ("`_state_of` (...): no change").
- Contract it breaks: truths :35 ("every failure in them (... a closed tap) is ONE text-only TapError") and Out of model
  2 (:717-719: an app that writes a TapContext's `_token` slot gets methods that "still return `None` or raise TapError
  text"). The plan treats app writes to `_token` as in model, and deleting a `__slots__` member is the same kind of
  access.
- Evidence (contract sketch; `/tmp/b2probe/test_ha1_probe.py::test_b2_other_reads`, run as
  `uv run --frozen pytest -q -s -p no:cacheprovider /tmp/b2probe/test_ha1_probe.py -k b2_`):
  - `del`: `ack: AttributeError: 'tap_sketch.TapContext' object has no attribute '_token'`. `finish` and
    `reply_ephemeral` give the same error. 0 calls, `left []`, and no walker hits on the exception's traceback (frames
    ack/_surface/_order_refusal/_state_of hold no discord object).
  - `new` (`object.__new__(TapContext)`, unbound calls): the same three AttributeErrors.
  - `subint` (an `int` subclass with recording `__hash__`/`__eq__`): all three give `TapError ... this tap is closed`,
    and nothing is recorded. The `type(token) is int` guard holds.
- Fix: in `_state_of`, read the slot so that an unset slot yields None. Either `try: token = tap._token` /
  `except AttributeError: return None`, or `token = getattr(tap, "_token", None)`. Both are safe: the class is exact
  `TapContext` (no app `__getattribute__`), and the slot is a member descriptor. Then:
  - Add an H9 (or H4) case `token-deleted` covering `del tap._token` in on_tap and an `object.__new__(TapContext)`. Each
    of the three methods must raise TapError "this tap is closed" and make no call.
  - Add a sketch variant that keeps the unguarded read (red: `AttributeError`). Save its run, give it a probe row and
    an MP.
  - Update the B1F-01 revision-log row's "`_state_of` ... no change" line, totals and Sizing.
  - Pre-existing since r6, not introduced by r7.

### B2-02 INFO: PH9b / MP32 pin only variant (a)'s reason

- H9 `token-rewritten` runs variant (a) (unhashable `_token`, slot 1) and variant (b) (`0`, then restored, slot 2) in
  one case. On `pop_by_slot` the first assertion (the walk) fails, so the saved PH9b and MP32's reason show only (a).
- I checked (b) on its own (`test_b2_only_restore`). On `contract` the late ack raises `TapError: TapContext.ack: this
  tap is closed (on_tap returned); nothing was sent.`, with no calls and no entry left. On `pop_by_slot` it shows
  `('edit_message', {'content': 'late', ...})` and `left [2]`. (a) on its own (`test_b2_only_unhashable`) is green on
  `contract` (`recorded [] hits [] left []`). On `pop_by_slot` it is red, with the three `_scheduled_task` hits and
  `left [4]`.
- So both variants are covered, and the later assertions would catch a partial revert. Optional: split the case into
  `token-unhashable` / `token-restored` so that each saved red run shows its own reason.

## Brief checklist

| item | result | evidence |
|---|---|---|
| B1F-01 fix in plan | yes | Design :150-152, Private state :161-165, truths :34, frames (1) :308, clause map :332, Task 2 :500, N-17 :833, N-122/N-123 :931-932, Mandated :958-959, T-HA1-04 :1118, revision log :1210 |
| H9 `token-rewritten` contract green | yes | `-k test_h9`: `3 failed, 3 passed`; the failures are keep_state x2 and pop_by_slot[token-rewritten] |
| PH9b re-run equals saved | yes: the `H9-pop_by_slot.txt` re-run differs only in timestamps and duration (and the uv warning line's position); `1 failed, 1 passed, 233 deselected`; the E line holds the three `_scheduled_task` hits | the cell's exact command |
| each variant on its own | (a) and (b) both green on contract and red on pop_by_slot | B2-02 |
| other `_token` reads | `_open_tap` (writes, then re-reads before any app code: safe); `_run_tap` (read once before on_tap: safe); `_state_of` (exact type, `type(token) is int`, `dict.get`: no app code, no reach, no state; but an unset slot raises AttributeError, see B2-01); `no_run_tap` variant path (sketch only); ack/finish/reply reach `_token` only through `_state_of`; labels and the close do not read it | read + probes |
| MP32 | reverts to `_TAP_STATE.pop(tap._token, None)`, rows `H9[token-rewritten]`, own reason | :700 |
| B1F-02 | MP30 reason `__weakref__\.__callback__`, MP31 reason `through labels\x27 arguments`; each matches its PR6c/PR6d saved E lines (2 hits each); redruns.sh now requires each own reason to match a failure section; the selftest plant "MP own reason matches no failure (r7)" is caught | grep + selftest |
| B1F-03 | sketch `ack`/`finish` have no keyword defaults (diff) | diff |
| B1F-04 | 183,324 bytes, under 185,000; the hunks touch only fold text | wc, diff hunks |
| X nothing else changed | every r7 hunk is B1F-01..04, totals, Sizing or the revision log; HA-2 rows and runs untouched | `git diff -U0` hunk list |
| totals | probe 235 cases, 132 passed / 103 failed (re-run); PC 100 passed; 32 HA-1 red runs in runs/; room checker rows 123, build 72 (39 + V40 + 32 MPs); anchors 130 (109 new); Mandated 110 | re-run + count |
| re-saved runs sampled | R6-weak_key, R6-labels_gets_kit, H1-ack_plain_view, G2-r5_walker, H4-raw_errors, H9-keep_state: E/FAILED/summary lines equal (addresses masked) | re-run |
| S scripts | anchor-sweep plan exit 0 (130 rows, 0 failing); `--build` exit 1 (120 of 130); change-list exit 0 (14 files, 0 omissions); selftest exit 0; `redruns.sh check '^P'` exit 0 (51 red, 6 guard); room checker exit 0 `{"q2": [], "rows": 123, "build": 72}` | run |
| W wording S-489 | no hit outside the briefs and PLAN-CHECK files | `grep -rniE` |
| b1 items | B1F-01..04 closed | above |
