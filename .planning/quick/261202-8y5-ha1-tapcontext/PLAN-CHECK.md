# Plan check summary: quick 261202-8y5 (HA-1 slot_contributor + TapContext, with HA-2 registration proof folded in)

STATUS: NOT SEALED. r2 review fold (r12, efc4e15; D-2868) check round r2c1 (one pass, D-2861): ISSUES FOUND (0 BLOCKER, 3 WARNING, 3 INFO); attempt 08fc30f4c77fdce53bdd1b93a0ce28a3 aborted, not forced; the r11 seal file is deleted in this commit (plan-open removed it; its digest no longer matches r12). Open items (to the triager's item check; detail in PLAN-CHECK-r2c1.md):
- R2C1-01 WARNING: G4's post-GREEN reclassification reason is false; per-tap state isolation (two open taps keep their own token/state) is red-first nowhere (a scratch one-token variant reddens only G4, by IndexError). Fix: variant `one_token`, an assertion in G4 before it indexes, saved red `G4-one_token.txt` as PG4b, MP49; at minimum correct the (B) note.
- R2C1-02 WARNING: Out of model 3's new sentence ("any app code the hub runs on the tap path") also covers on_tap and the kit inputs, whose cancellation item 3 keeps legitimate. Fix: "app code the hub calls inside its own steps raises on purpose (...)".
- R2C1-03 WARNING: the Out of model items copied into EXTENSION-GUIDE §6 keep pointers that do not resolve there (item 7 -> the plan's "v2 checks HA-1's path goes through" table, item 6 "section HA-2"; HA-1's item numbers sit beside v2's own 1-8 list in §6). Fix: reword the copies, add a list heading.
- R2C1-04 INFO: truth :34 "nothing reaches `_attempt`'s frame" holds on the walk's edges (`f_back` excluded, Out of model 2); optional qualifier.
- R2C1-05 INFO: plan +5,328 bytes (202,396), top of the ~3-5 KB allowance.
- R2C1-06 INFO: J12 `str-names` files one entry, so `sorted` is not exercised; the claim holds by construction.
(Earlier: SEALED. Item-check fold (r11, cd5546d; review lead's ruling on the e5edeab item check) check round ic1: PASSED (0 BLOCKER, 0 WARNING, 5 INFO); plants A and B closed. Seal `.gsd-stage-plan.done.json` committed.)
(Earlier: SEALED. C1 fold (r10, 3fc8e0b; D-2859) check round c2: PASSED (0 BLOCKER, 0 WARNING, 3 INFO); C1-01..C1-04 closed. Seal `.gsd-stage-plan.done.json` committed.)
(Earlier: r1 review fold (r9, ecb2169) check round c1: ISSUES FOUND (1 BLOCKER C1-01, 0 WARNING, 3 INFO); attempt aborted, r8 seal deleted.)
(Earlier: B2-01 fold (r8, 4b7256e) check round b3: PASSED (0 BLOCKER, 0 WARNING, 3 INFO); sealed.)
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


## r1 review fold (whole unit; GSD plan-open attempt 4aa421f5..., cycle 1 `issues` (1/0), attempt aborted)
| round | checker (fresh, opus) | verdict | revision (fresh planner, opus) |
|---|---|---|---|
| fold | n/a | n/a | r9 (ecb2169): RV-003427 F1-F3, RV-003429 F1-F7 (D-2834: `_attempt` detaches first, guarded text with fixed fallback; boundary sweep; MP34-MP43) |
| c1 | PLAN-CHECK-c1.md | ISSUES FOUND (1 BLOCKER C1-01, 0 WARNING, 3 INFO C1-02..C1-04) | none (one round only; not forced) |

## C1 fold (whole unit; D-2859; GSD plan-open attempt 687c040c..., cycle 1 `passed` (0/0), plan-seal exit 0)
| round | checker (fresh, opus) | verdict | revision (fresh planner, opus) |
|---|---|---|---|
| fold | n/a | n/a | r10 (3fc8e0b): C1-01 (`_detach` cuts the three links first, separate walk `try`; N-131; R10 `globals-check-raises`, sketch `walk_first`, PR10d, MP44, boundary cell 4b), known limit Out of model 14 (non-gating), C1-02 (Design boundary-steps line), C1-03 (35ed215; r9/r10 log pointers), C1-04 (text row; `_describe` slices `detail`; N-132, cell 2b, `describe_unsliced`) |
| c2 | PLAN-CHECK-c2.md | PASSED (0 BLOCKER, 0 WARNING, 3 INFO); C1-01..C1-04 verified closed | none (sealed) |

## Open items after c2 (INFO only, not blocking; for the build step)
1. C2-01: the Runtime guarantee says "whatever the app's value" without pointing at Out of model 14 (the list header
   already limits it). Optional: add "(in model; Out of model 14)".
2. C2-02: N-70's anchor-row description keeps the r9 order wording ("clears the finished hub frames, cuts the three
   links"); N-131, the Design and the sketch carry the new order. Optional reword; the anchor is unaffected.
3. C2-03: plan 192,688 bytes, 688 over the ~192,000 aim; growth is fold text only, nothing condensed.

## Item-check fold (whole unit; review lead's ruling on itemcheck-e5edeabb.md; GSD plan-open attempt 45a48b6f..., cycle 1 `passed` (0/0), plan-seal exit 0)
| round | checker (fresh, opus) | verdict | revision (fresh planner, opus) |
|---|---|---|---|
| fold | n/a | n/a | r11 (cd5546d): `_name_of` returns `str.__str__(...)` (N-133); `_detach` sets `tb = None` before the walk (N-134); R9 `name-str-subclass`, sketch `name_uncopied`, PR9e, MP45 (plant A); R10 `globals-check-records`, sketch `tb_kept`, PR10e, MP46 (plant B); Out of model 3 -> 14 sentence; the :637 wording nit |
| ic1 | PLAN-CHECK-ic1.md | PASSED (0 BLOCKER, 0 WARNING, 5 INFO); five items verified; lead's model on r11 equals `run-fix.txt` | none (sealed) |

## Open items after ic1 (INFO only, not blocking; for the build step)
1. IC1-01: plan 197,068 bytes (+4,380 over r10), above the brief's ~2-3 KB growth aim; fold text only.
2. IC1-02: PR9c's reason widened (`describe_str` is also red on the new R9 param); logged in the revision log.
3. IC1-03: C2-01 closed; C2-02 (N-70 wording) still open, non-gating; C2-03 recurs as IC1-01.
4. IC1-04: item-check note 6's precheck false positive did not occur with this container's yahir-rig checkout.
5. IC1-05: HA-2's `_type_name` f-strings left as is (item-check note 7; not in the ruling).
