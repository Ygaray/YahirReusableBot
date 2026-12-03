# Item check: hub-ha1-ha2-tapcontext plan (unit 335) at 8906ad43, r2 fold (D-2868) against triage-plan-r2 (8 refs)

Repo YahirReusableBot-cloud (the triager's host checkout), task dir `.planning/quick/261202-8y5-ha1-tapcontext/`.
Head 8906ad43 is ff on 00313bd8 (4 commits: f68b71e inputs, 1b5d190 checker brief, efc4e15 r12 plan, 8906ad4 r2c1 check,
seal removed). Static only (git show/diff/log/grep). Models: scratch copies of the r12 `tap_sketch.py` / `proof_sketch.py`
under `python3 -I` (Python 3.12.3) with stub `discord` / `panelkit` / `gateway` modules; nothing imported from the repo.
Model files: `model/` here (`f1_model.py`, `f5_model.py`, `g4_model.py`, runs `run-f1.txt`, `run-f5.txt`, `run-g4.txt`).
PLAN:line = `git show 8906ad43:.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md`.

## Overall: CLEAR after fix

Six of the 8 refs are fixed as ruled and both new red runs are assertion reds. Three checker leftovers are still true:
R2C1-01 (G4's reclassification reason is false; per-tap isolation has no red-first row), R2C1-02 (the OOM3 sentence
reclassifies item 3's own cases) and R2C1-03 (copied OOM items 6/7 point into the plan, not the guide). Each has a
bounded text or row fix (below). None needs a redesign or an r3 review; one fold plus an item check of the G4 red run
and the text.

## Per-ref table

| ref | status | PLAN:line @8906ad43 | why |
|---|---|---|---|
| RV-003449/F1 (cut-before-walk order) | FIXED | :207-208 (Design), :514 (Task 2 `_detach` N-70/N-131), :612 PR10f, :747 MP47, :949 N-70 | `_NameKey.__eq__` records `sys.exc_info()[2]` (probe diff, `rec.extend([e, seen])`); sketch `cut_after` is a two-`try` walk-then-cut and only that. Model `run-f1.txt`: contract records `NoneType`, 0 hits; `cut_after` and `walk_first` record a traceback reaching `f_locals[state].interaction -> FakeInteraction` (RED). Saved `runs/R10-cut_after.txt`: `1 failed, 9 passed`, exit 1, only `[cut_after-globals-check-records]`, `E AssertionError: R10: ... ['recorded[3].tb_frame.f_locals[state].interaction ...` at test_ha1_probe.py:686, before the Captured block. MP47 reason matches the text |
| RV-003449/F3 (over-claims) | FIXED | :34 truth, :205-208 Design | "reaches no hub frame via _detach" and "before app code runs again" are gone; the text now says links are cut before the walk (which may run app code) and nothing reaches `_attempt`'s frame or a discord object, what R10 asserts. Residual wording note R2C1-04 (f_back edge) is INFO |
| RV-003449/F2 (guide OOM copy) | PARTLY | :523 Task 3, :761-762 OOM header, :514 Task 2 docstring list, :949 N-70 | All three asks done: §6 gets 1-8 + 14 (N-37) and 9-13 (N-118), so item 3's pointer to 14 resolves; docstring scope stated identically at :514/:761; N-70 says cut then clear (r10 order). But the newly copied item 7 (:798-799) points to the plan section "v2 checks HA-1's path goes through" (:353), which §6 does not carry, and item 6 (:796) points to "section HA-2": same dangling-pointer class (R2C1-03) |
| RV-003448/F2 (OOM14 missing from guide) | FIXED | :523 | OOM 14 now copied verbatim into N-37 |
| RV-003448/F1 (G3/G4 import-only red) | PARTLY | :655-657 (B) note, :756-757 guard rows, :512-513, :1218-1219 Sizing | Taken the reclassify way, consistently (files, behavior, Sizing). But the stated reason is false for G4 (R2C1-01): per-tap isolation is new HA-1 code (`_open_tap`'s fresh token), and no red-first row or MP holds it |
| RV-003449/F4 (BaseException wording) | PARTLY | :33 truth, :224-226 runtime guarantee, :781-782 item 2, :787-792 item 3 | Truth/runtime guarantee name OOM 3/14; item 2 now says "a raising one's `Exception` stops in `_quiet_log`"; no catch widened (sketch diff only adds `cut_after`). But the new item-3 sentence ("any app code the hub runs on the tap path") also covers on_tap and kit inputs, item 3's own subject (R2C1-02) |
| RV-003449/F5 (HA-2 class-name copy) | FIXED | :388, :453-455, :480, :635 PJ12e, :748 MP48, :1007 N-135, N-136, :1157 Mandated | proof_sketch `_type_name = _class_name(type(x))`, `_class_name` copies with `str.__str__`; variant `name_uncopied` keeps r11. Model `run-f5.txt`: contract returns the one view entry, `ran=[]` (also with two str-name dynamic items: sorted ran nothing); `name_uncopied` makes `registration_proof` RAISE `NamedErr` after `__format__` x2. Saved `runs/J12-name_uncopied.txt`: `1 failed, 4 passed`, exit 1, `E AssertionError: J12: building the proof's text ran a method of a class name (str-names): ['__format__' x4]` at test_ha2_probe.py:426, before Captured stdout |
| RV-003449/F6 (OOM9 reason) | FIXED | :804-807 | Reason now: a `type(item).__mro__` scan could find it without its code, but the ask fixes four kinds, none a class scan; item 14. Only the reason changed |

New reds: both PR10f and PJ12e fail by the test's own `AssertionError` (headers `____ test_r10...[cut_after-globals-check-records] ____`,
`_____________ test_j12...[name_uncopied-str-names] _____________`; J12 has one `_ _ _` call-frame separator into
`_no_name_method_ran`, not a chained crash). No `Traceback` / non-assertion error as the row's last exception.

## Leftovers table (PLAN-CHECK-r2c1.md, D-2861)

| item | sev | verdict | evidence @8906ad43 | smallest fix |
|---|---|---|---|---|
| R2C1-01 G4 reason false | WARNING | STILL TRUE (bounce) | (B) note :655-657 says G4's HA-1 part is red-first in H1, H9 (MP10, MP32, MP33). H1 (:673) is one tap; H9 (:681) is close-after-return; MP list has no row on token issue (MP6/MP30/MP32/MP33 are slot/weak-key/pop/getattr shapes). Model `run-g4.txt`: a one-token `_open_tap` makes two open taps share one `_TapState` (tap A's state is B's), and every single-tap row is unaffected by construction. Checker's pytest run: only G4 fails, and by `IndexError` (a crash), so even G4 is no assertion red | Sketch variant `one_token` (`_open_tap` sets `tap._token = 1`); parametrize G4 over `["contract", "one_token"]` and assert `len(a.response.calls) == 1 and len(b.response.calls) == 1` with message `G4: two open taps did not each get one ack` BEFORE indexing; save `runs/G4-one_token.txt` (assertion red), P row PG4b; G4 back to red-first build row; MP49 (`_open_tap` assigns a fixed token; rows `G4`); (B) note: only G3 post-GREEN; guard table, Sizing, counts, log. Text-only fallback (rewrite the note to say per-tap isolation has no red-first row) leaves a strict-bar gap: teamlead's call |
| R2C1-02 OOM3 sentence scope | WARNING | STILL TRUE (bounce) | :787-790: first sentence puts a BaseException leaving on_tap / a kit input in item 3 (propagates); the new sentence puts one "raised by any app code the hub runs on the tap path" in item 14, which literally includes on_tap and kit inputs. Two classes for one case; copied verbatim into docstring and §6 | Replace "One raised by any app code the hub runs on the tap path (formatting, ...)" with "One that app code the hub calls inside its own steps raises (formatting, the frame check's `__eq__` in `_detach`'s walk, a log processor `_quiet_log` calls)". Keep the rest. (Drop the checker's "on purpose": item 14 already says "deliberately", and a KeyboardInterrupt landing in a log processor is not on purpose: say such a one still propagates, item 3) |
| R2C1-03 guide pointers | WARNING | STILL TRUE (bounce) | Item 7 (:798-799) points to plan section :353, not in Task 3's §6 content list (:523); item 6 (:796) says "section HA-2". v2 writes its own numbered OOM list into the guide (v2 plan X-5..X-13, `261202-1na-PLAN.md:623,631`), so bare "item N" in §6 is ambiguous | In Task 3 (copy only): item 7 -> "(v2's own Out of model list in this guide)"; item 6 -> "HA-2's `registration_proof` (subsection N-118) has its own items 9-13"; open N-37's list with "Out of model, slot buttons and `registration_proof` (items 1-14; N-118 continues it with 9-13)" |
| R2C1-04 truth :34 on walk edges | INFO | STILL TRUE (non-gating) | :34 "nothing app code holds reaches `_attempt`'s frame": a recorded traceback's `_detach` frame links by `f_back` to `_attempt`; true only on the walk's edges (OOM 2) | Optional, fold with the bounce: append "(on the walk's edges; Out of model 2)" |
| R2C1-05 size +5,328 B | INFO | TRUE, no action | `wc -c` = 202,396 | none |
| R2C1-06 J12 str-names doesn't exercise `sorted` | INFO | TRUE (non-gating); checker's fix mis-aimed | `sorted` over class names runs only in the dynamic-items branch (`_views`, proof_sketch :~214); the view text path has no sort. Filing two `_NamedView`s (checker's option) would not run `__lt__`. Model: two str-name dynamic items under contract run nothing; the claim holds by construction | Optional: a case with two dynamic item classes named by `_RecName` (and no named view, so `__format__` does not fire first) |

## Files touched 00313bd8..8906ad43

- Inputs/bookkeeping: `review-r2/{triage-plan-r2.md, verdict-plan-r2-codex.md, verdict-plan-r2-claude.md}`, `BRIEF-R2.md`,
  `CHECKER-BRIEF-R2.md`, `PLAN-CHECK-r2c1.md`, `PLAN-CHECK.md`, `check-inputs.txt`, `.planning/cloud/STEP-REPORT-hub-ha1.md`;
  `.gsd-stage-plan.done.json` deleted (r11 seal removed because r12 is not sealed: correct, not a ref fix).
- Fix: `261202-8y5-PLAN.md`; `red-probes/tap_sketch.py` (only the `cut_after` variant + docstring); `proof_sketch.py`
  (`_class_name` copy + `name_uncopied`); `test_ha1_probe.py` (`_NameKey` exc_info record, `cut_after` param);
  `test_ha2_probe.py` (J12 `str-names`, `name_uncopied`); 2 new runs (`R10-cut_after`, `J12-name_uncopied`).
- 74 re-saved runs: compared first `E` / FAILED / summary / exit lines with line numbers and times normalized: only
  object addresses, thread ids, the J12 pass count (+1 param) and the J12 assertion's indentation (now inside an `if`)
  differ. No red reason changed.
- Nothing outside the refs and their bookkeeping.

## Claims widened?

No claim was widened beyond what rows check, with two exceptions already listed: the G4 reason (R2C1-01, false) and the
`sorted` mention in :455 (true by construction, not row-checked: R2C1-06). "the `sys.exc_info()` it sees holds no
traceback" (:207) holds in the model and in PR10f. The OOM3 sentence narrows rather than widens, but overlaps (R2C1-02).

## Notes

1. The fold of R2C1-01 must keep G4's new red an assertion red: under `one_token` the current G4 crashes with `IndexError`
   before any assert; the length assert has to come first.
2. Per D-2861, R2C1-01..03 are bounce items for the planner; R2C1-04 rides along optionally; 05/06 need nothing.
