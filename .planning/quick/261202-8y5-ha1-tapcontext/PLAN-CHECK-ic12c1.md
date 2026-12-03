VERDICT: ISSUES FOUND (0 BLOCKER, 3 WARNING, 0 INFO)

# Plan check ic12c1: 261202-8y5-PLAN.md r13 (aeea5e1), HA-1 + HA-2, item-check fold of 8906ad43

Fresh checker, one pass (D-2861). Plan sha256 766f8b72...d726f (equals `.gsd-plan-check.json`), 204,520 B (+2,124 B
over r12's 202,396). Working tree equals aeea5e1 for the task dir. `verify.plan-structure`: valid, 3 auto tasks, each
with files/action/verify/done, no errors or warnings.

## The 5 ruled items

| item | status | evidence |
|---|---|---|
| 1 R2C1-01 | HOLDS, with a selector gap (IC12-01) | `tap_sketch.py:544` `tap._token = 1 if _v("one_token") else next(_TAP_TOKENS)`; G4 parametrized `["contract", "one_token"]`, `got == (1, 1)` assert with the ruled message at `test_ha1_probe.py:1327-1328` BEFORE `calls[0]`. Re-ran PG4b's cell: exit 1, one FAILED id `[one_token]`, `E AssertionError: G4: two open taps did not each get one ack: response calls per tap=(0, 1)` at :1328 (assertion red, T-6620); equal to `runs/G4-one_token.txt` (only timing differs). PG4b row (:616), PG4 `and contract` (:645), G4 in (B) build table (:686), MP49 with reason (:751), guard table without G4, (B) note keeps only G3 post-GREEN (:659-660), Task 1 files/behavior/action/done and Task 2 files/behavior/action/done updated, Sizing 24 + V40 + 42 MPs + 5 guards, 93 rows (49 MPs), log r13. But Task 1's verify and done selector was not updated (IC12-01). |
| 2 R2C1-02 | HOLDS | Out of model 3 (:789-793): "One that app code the hub calls inside its own steps raises (formatting, the frame check's `__eq__` in `_detach`'s walk, a log processor `_quiet_log` calls) is item 14: those steps catch `Exception` only, none is widened, so cancellation propagates (r12); one not deliberate (a `KeyboardInterrupt` landing in a log processor) still propagates, this item (r13)." No "on purpose". Guide copies it verbatim (Task 3); docstring is one line per item (as at r12). Truth :33 / Design :225 still point to "3 / 14" (consistent). |
| 3 R2C1-03 | HOLDS as ruled; two pointers still do not resolve (IC12-02, IC12-03) | Task 3 action (:523): opener, item 6, item 7 re-pointed exactly as ruled; the plan's own list unchanged. |
| 4 R2C1-04 | HOLDS | truth :34 ends "... reaches `_attempt`'s frame or a discord object (on the walk's edges; Out of model 2) (R6-R10, H9; Design; r12)". |
| 5 R2C1-06 | HOLDS | New case `str-sorted` (sibling of `str-names`, said in the log): `_RecDynA`/`_RecDynB` named by `_RecName`, no named view, `add_dynamic_items`. `-k "test_j12_fresh_fails_closed and str-sorted"`: 1 failed (`name_uncopied-str-sorted`), 5 passed (contract green). PJ12e cell re-run: exit 1, FAILED `[name_uncopied-str-names]` and `[name_uncopied-str-sorted]`, str-sorted's E line `... (str-sorted): ['__lt__', '__format__', '__format__', '__format__']` (`__lt__` ran: sorted exercised); first E line unchanged = PJ12e quote; output equals saved `runs/J12-name_uncopied.txt` apart from addresses/timestamps. MP48 lists `J12[str-sorted]`. |

## X / M / S / W

- X: every r13 plan hunk belongs to the fold or its bookkeeping (truth :34, Concurrency `MP49`, Text-only `str-sorted`,
  clause map, Task 1-3, (A)/(B) tables, OOM 3, Sizing, Scripts, log); PJ11 quote is a re-save (thread ids). No new rule
  or case list. Counts check out: rows 93 (49 MPs); red-runs files 29 + 14 + 49 + 1 = 93; precheck 154 rows / 88 build;
  `wc -l` tap_sketch 696, probe 1,331, ha2 probe 506, proof_sketch 309; 77 run files, 9,971 lines.
- M: `python3 -I review-ic-r10/model/model.py /tmp/ic12c1-model` (copy of r13 tap_sketch.py): exit 0, output
  byte-equal to `review-ic-r10/model/run-fix.txt` (only hit: the `f_locals[frame].f_locals[kit]` stub artifact).
- S (YAHIR_RIG exported): `anchor-sweep.sh` exit 0 (`# 143 sed rows, 0 failing; mode: plan`); `--build` exit 1 (133
  failing); `change-list.sh` exit 0 (14 files, 0 omissions); `selftest.sh` exit 0; `redruns.sh check '^P'` exit 0
  (`66 red, 6 guard, 0 failing`); `redruns.sh check` exit 1 (93 build files absent, as stated); precheck-redruns
  `check --json` exit 0 (`{"q2": [], "rows": 154, "build": 88}`); `boundary_probe.py` exit 0 (`contract: 0 cell(s) not as
  the plan states`, equal to `runs/boundary-contract.txt` apart from timestamps). Probe totals: HA-1 163 failed, 279
  passed (442), `-k contract` 157 passed; HA-2 25 failed, 52 passed (77), `-k contract` 23 passed: all equal the
  plan's (A) text. All 66 P rows: quoted text equals the saved file's first `E` line (scripted compare, 0 mismatches).
- W: `git diff 8906ad43 aeea5e1` added lines (plan + probes) grep for
  `bypass|rogue|hostile|attack|exploit|malicious|leak` -i: no hit.

## Findings

### IC12-01 WARNING: Task 1's red-run check skips G4, now a Task 1 red-first row

- Location: Task 1 `<verify>` (:505) and `<done>` (:507): `redruns.sh check '^(R|H|G[12]|S|V|J)'`.
- required_property: Task 1's automated gate checks every file Task 1 saves (r13 adds G4 to the red-first build set).
- Evidence: Task 1 saves 43 files (files list and action include G4), but `G[12]` does not match `G4`. Running
  `redruns.sh check` at this head and filtering its row ids: selector `^(R|H|G[12]|S|V|J)` picks 42 rows, G4 not among
  them. So a missing G4.txt, or one red for the wrong reason, passes Task 1's gate; it is first caught at Task 2's
  `'^(R|H|G|S|V|MP)'`. The brief listed "verify selectors" in the fold's bookkeeping.
- Fix: in Task 1 `<verify>` and `<done>` use `'^(R|H|G[124]|S|V|J)'` (or `'^(R|H|G[^3]|S|V|J)'`); expected and
  fails_when text stay as they are.

### IC12-02 WARNING: the guide copy names a plan anchor id, "N-118", that does not exist in the guide

- Location: Task 3 action (:523): opener "(items 1-14; N-118 continues it with 9-13)" and item 6 "HA-2's
  `registration_proof` (subsection N-118) has its own items 9-13".
- required_property: every pointer in the Out of model list copied into EXTENSION-GUIDE §6 resolves in the guide
  (checker brief item 3).
- Evidence: N-118 is this plan's anchor row id (:993); its guide text is the heading `### Registration proof (HA-2,
  0.5.0)`. `grep -n 'N-118' EXTENSION-GUIDE.md` finds nothing, and Task 3 says to write these phrases as quoted, so a
  builder writes a plan-only id into the public guide.
- Fix: in Task 3, write those two phrases with N-118's heading: item 6 "HA-2's `registration_proof` (subsection
  "Registration proof (HA-2, 0.5.0)") has its own items 9-13"; opener "Out of model, slot buttons and
  `registration_proof` (items 1-14; the Registration proof subsection continues it with 9-13)". This keeps the ruling's
  intent (point into the guide).

### IC12-03 WARNING: copied item 2 still points to a plan section, `Design "The walk"`

- Location: Out of model item 2 (:782, `Weak references are INCLUDED (r6, B1; Design "The walk")`), copied verbatim by
  Task 3 (:523, "items 1-8 and 14 verbatim").
- required_property: as IC12-02.
- Evidence: "The walk" is the plan's Design paragraph (:283). Task 3's §6 content list (labels shape, modes, TapContext
  surface, the three call/failure tables) does not include it, so the pointer does not resolve in the guide. Same class
  as R2C1-03; present since r12, missed by r2c1 and the item check. (Row ids R3/R7/R8/R10 in items 2, 4, 5 do resolve:
  they are test names in tests/test_tap_context.py.)
- Fix: in Task 3's guide copy only, item 2's parenthetical reads "(r6, B1)", or Task 3's §6 content list adds "The
  walk" (its included/excluded edges) so the pointer resolves.

## Notes (not findings)

- Size +2,124 B, about the brief's ~2 KB aim.
- OOM 3's two classes (deliberate = 14, not deliberate = 3) rely on item 14's "deliberately", as ruled.

Tool uses: about 25.
