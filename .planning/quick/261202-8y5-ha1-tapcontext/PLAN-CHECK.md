# Plan check summary: quick 261202-8y5 (HA-1 slot_contributor + TapContext, with HA-2 registration proof folded in)

STATUS: SEALED. B2-01 fold (r8, 4b7256e) check round b3: PASSED (0 BLOCKER, 0 WARNING, 3 INFO); B2-01, B2-02 closed. Seal `.gsd-stage-plan.done.json` committed.
(Earlier: B1F-01 fold (r7) check round b2: ISSUES FOUND (0 BLOCKER, 1 WARNING, 1 INFO); b1's B1F-01..04 closed. No seal.)
(Earlier: pre-check B1 fold (r6) check round b1: ISSUES FOUND (1 BLOCKER, 0 WARNING, 3 INFO).)
(The r5 seal file `.gsd-stage-plan.done.json` is deleted in this commit: plan-open removed it and its digest no longer matches r6.)

## HA-1 rounds (earlier step; round cap reached there, not sealed)
| round | checker (fresh, opus) | verdict | revision (fresh planner, opus) |
|---|---|---|---|
| 1 | PLAN-CHECK-r1.md | ISSUES FOUND (1 BLOCKER, 5 WARNING, 7 INFO) | r1: closed R1-01..R1-13 |
| 2 | PLAN-CHECK-r2.md | ISSUES FOUND (1 BLOCKER, 1 WARNING, 6 INFO); r1 items closed | r2: closed R2-01..R2-08 |
| 3 | PLAN-CHECK-r3.md | ISSUES FOUND (1 BLOCKER, 0 WARNING, 6 INFO); r1/r2 items closed | r3: closed R3-01..R3-07 |

## HA-2 fold rounds (this step; whole unit HA-1 + HA-2; GSD plan-open attempt 232afb5c...)
| round | checker (fresh, opus) | verdict | revision (fresh planner, opus) |
|---|---|---|---|
| fold | n/a | n/a | r4: HA-2 folded in (BRIEF-HA2.md) |
| f1 | PLAN-CHECK-f1.md | ISSUES FOUND (0 BLOCKER, 1 WARNING, 6 INFO); R3-01 verified closed by r3; r1-r3 items closed | r5: closed F1-01..F1-07 |
| f2 | PLAN-CHECK-f2.md | PASSED (0 BLOCKER, 0 WARNING, 3 INFO); F1-01..07, R3-01, r1-r3 closed | none (sealed) |

## Open items (INFO only, not blocking; for the build step)
1. F2-01: plan is 153,598 bytes, at the fold brief's ~150 KB (KiB) ceiling.
2. F2-02: saved run PJ11 (`J11-caller_thread.txt`) was made with the r4 probe source; a re-run gives the same reason.
   Optional: re-save it at build time.
3. F2-03: wording slips at plan :234-235 ("canonical kit" -> setup_hook's canonical clone, gated by the kit) and
   :388 (a slots-only `finish(view=None)` clone is not filed). Fix in the build step's first edit or a later fold.


## Pre-check B1 fold (this step; whole unit; GSD plan-open attempt 58ca2902..., cycle 1 `issues`, attempt aborted)
| round | checker (fresh, opus) | verdict | revision (fresh planner, opus) |
|---|---|---|---|
| fold | n/a | n/a | r6: B1 (int token, no `__weakref__`; walker follows weakrefs; PR6c, PG2b, MP30), Q2 (literal cells), Q1 (labels' args in R6; PR6d, MP31), OOM10 |
| b1 | PLAN-CHECK-b1.md | ISSUES FOUND (1 BLOCKER, 0 WARNING, 3 INFO); B1 `__weakref__` closed, Q2/Q1/OOM10 verified | none (one round only; not forced) |

## Open items after b1 (for the next fold)
1. B1F-01 BLOCKER: `_run_tap`'s `finally: _TAP_STATE.pop(tap._token, None)` (Design :151, N-122 :950, sketch
   tap_sketch.py:166) re-reads the app-writable `_token`: an unhashable `_token` raises in the hub's frame (traceback
   reaches FakeInteraction/_SlotButton/PanelKit, R9 channel); `_token = 0` then restored keeps the tap open (H9 red,
   entry never popped). Fix: `token = tap._token` read once in `_run_tap` before awaiting on_tap, pop by that int;
   N-122 + Design text; H9 case `token-rewritten` + sketch variant red, saved; an MP; totals.
2. B1F-02 INFO: MP30 / MP31 name only `R6`; add reason patterns `__weakref__\.__callback__` / `labels' arguments`.
3. B1F-03 INFO: sketch `ack`/`finish` keyword defaults (`disabled=True`, `view="clone"`) vs the plan's no-defaults N-4/N-5.
4. B1F-04 INFO: plan 179,339 bytes (r5 153,598; Q2 macro expansion ~16.8 KB, accepted by BRIEF-B1).


## B1F-01 fold (this step; whole unit; GSD plan-open attempt 3d1aae21..., cycle 1 `issues` (0/1), attempt aborted)
| round | checker (fresh, opus) | verdict | revision (fresh planner, opus) |
|---|---|---|---|
| fold | n/a | n/a | r7 (3a42787): B1F-01 (`_run_tap` pops by `token` read once; H9 `token-rewritten`, PH9b, MP32, N-123), B1F-02 (MP30/MP31 reasons; redruns.sh pins MP reasons), B1F-03 (sketch no defaults), B1F-04 (183,324 bytes) |
| b2 | PLAN-CHECK-b2.md | ISSUES FOUND (0 BLOCKER, 1 WARNING, 1 INFO); B1F-01..04 verified closed | none (one round only; not forced) |

## Open items after b2 (for the next fold)
1. B2-01 WARNING (pre-existing since r6): `_state_of` (sketch tap_sketch.py:160, N-121, Private state :165-167) reads
   `tap._token` unguarded; an unset slot (`del tap._token` in on_tap, or `object.__new__(TapContext)`) makes
   `ack`/`finish`/`reply_ephemeral` raise `AttributeError` instead of the one text-only `TapError` (truth :35, Out of
   model 2 :717-719). No discord reach, no app code, no state left (probed). Fix: `try: token = tap._token` /
   `except AttributeError: return None` (or `getattr(tap, "_token", None)`); H9/H4 case `token-deleted` (del and
   `__new__`), sketch variant + saved red run, probe row, MP; correct the r7 revision-log "`_state_of` ... no change";
   totals, Sizing.
2. B2-02 INFO: H9 `token-rewritten` runs both variants in one case, so PH9b / MP32's reason show only variant (a); both
   verified separately (green on contract, red on `pop_by_slot`). Optional split `token-unhashable` / `token-restored`.


## B2-01 fold (this step; whole unit; GSD plan-open attempt 17bd2445..., cycle 1 `passed` (0/0), plan-seal exit 0)
| round | checker (fresh, opus) | verdict | revision (fresh planner, opus) |
|---|---|---|---|
| fold | n/a | n/a | r8 (4b7256e): B2-01 (`_state_of` reads `getattr(tap, "_token", None)`; N-124; H9 `token-deleted`, sketch `state_unguarded`, PH9d, MP33; r7 log corrected), B2-02 (`token-rewritten-unhashable` / `-restored`, PH9b re-saved, new PH9c, MP32 per-variant reasons), entry-point sweep (`sweep_probe.py`, `sweep-contract.txt`, 12 cells) |
| b3 | PLAN-CHECK-b3.md | PASSED (0 BLOCKER, 0 WARNING, 3 INFO); B2-01, B2-02 verified closed | none (sealed) |

## Open items after b3 (INFO only, not blocking; for the build step)
1. B3-01: no row pins `_state_of`'s order (exact-type check before the slot read); a read-first reorder runs an app
   `__getattr__` on an unbound call yet stays green. Optional: sweep/H9 cell `unbound-getattr` + an MP.
2. B3-02: to stay under 185,000 bytes the planner condensed text outside the fold (r5/r6 revision-log tables -> prose
   citing 8e3481b / 4ac5f84; Design :171; script notes :1166-1173). No clause, row, MP, cell or run lost.
3. B3-03: the H9 `token-deleted` build case does not walk its nine TapErrors (sweep shows `hits=[]` at plan time only).
   Optional: walk them in `_h9_calls`.
