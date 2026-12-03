VERDICT: ISSUES FOUND (0 BLOCKER, 3 WARNING, 3 INFO)

# Plan check r2c1: 261202-8y5-PLAN.md at r12 (efc4e15), r2 review fold (D-2868)

Fresh checker, one pass (D-2861). Diff judged: `git diff 00313bd8 efc4e15`. Plan 202,396 bytes (r11 197,068).
Everything below was run from /home/user/YahirReusableBot-cloud with `YAHIR_RIG=/home/user/yahir-rig`. Scratch
probes ran on a copy of red-probes/ under /tmp/r2c1/rp; nothing in the task dir was edited apart from this file.

## The 7 fixes (8 refs)

| # | ref | result | evidence |
|---|---|---|---|
| 1 | RV-003449/F1 | HOLDS | `_NameKey.__eq__` records `sys.exc_info()[2]` (probe :566-571). Sketch `cut_after` (tap_sketch.py :367-386) changes only the order: two `try`s, walk then cut, `tb = None` kept. PR10f re-run equals the saved `runs/R10-cut_after.txt`: one FAILED id `[cut_after-globals-check-records]`, first `E` = `R10: ... ['recorded[3].tb_frame.f_locals[state].interaction -> FakeInteraction', ...]`, an assertion on the recorded exc_info traceback. MP47 has its own reason `recorded\[3\]\.tb_frame\.f_locals\[state\]` (recorded[3] is fixed: boom's 2 entries, then `__eq__`'s 2). Contract: a scratch assertion `recorded[3] is None` passes on `contract` (types `LookupError, traceback, RuntimeError, NoneType`) and fails on `cut_after` / `walk_first` (a traceback). |
| 2 | RV-003449/F3 | HOLDS (INFO R2C1-04) | Design :205-209 and truth :34 now say: cut before the walk, the walk may run app code, nothing reaches `_attempt`'s frame or a discord object (what R10 asserts). `grep -n 'no hub frame\|app code runs again'` in the plan: no hit. |
| 3 | RV-003449/F2 + RV-003448/F2 | PARTLY (WARNING R2C1-03) | Task 3 copies Out of model 1-8 and 14 into N-37, with N-118's 9-13 that makes all 14 in §6, so item 3's pointer to 14 resolves. The OOM header (:761-762) and Task 2's docstring checklist (:514) agree (1-5, 7, 8, 14 + a pointer to §6). N-70 reads "cuts the three links, then clears the finished hub frames (R2-01; the r10 order, MP44, MP47)". Open: item 7's pointer and the cross-item numbers inside §6. |
| 4 | RV-003448/F1 | PARTLY (WARNING R2C1-01) | Reclassified: G3, G4 move to the guard table as post-GREEN (red at Task 1 by (note), saved green in Task 2). Every count agrees (Task 1 files/behavior/action/verify `G[12]`/done, Task 2 files/action/done, (B) note, PG3/PG4, Sizing 23 + V40 + 41 MPs + 6 guards; selector check: Task 1 picks 38 red + 4 guards = 42 files, Task 2 picks 73 red + 6 guards). Open: the stated reason does not hold for G4. |
| 5 | RV-003449/F4 | PARTLY (WARNING R2C1-02) | Truth :33 and the runtime guarantee (:225-226) name Out of model 3 / 14; item 2 says "a raising one's `Exception` stops in `_quiet_log`"; item 3 says the steps catch `Exception` only and none is widened. No catch changed in the sketch. Open: the new sentence's scope overlaps item 3's own subject. |
| 6 | RV-003449/F5 | HOLDS | proof_sketch.py: `_type_name(obj) = _class_name(type(obj))`, `_class_name` copies with `str.__str__` (variant `name_uncopied` keeps the r11 shape). Plan: private names :388, Text only :453-455, clause map :476, N-135/N-136, Mandated lines, MP48. J12 gains `str-names` (both the view class name and its exception class name are str subclasses). PJ12e re-run equals `runs/J12-name_uncopied.txt` (one FAILED id, `J12: building the proof's text ran a method of a class name (str-names): ['__format__' x4]`). Scratch: reverting only `_type_name` (N-136) also turns `J12[contract-str-names]` red, so J12 holds both lines. |
| 7 | RV-003449/F6 | HOLDS | Out of model 9's reason now: a scan of `type(item).__mro__` could find it without its code, but the ask fixes the four kinds (none a class scan) and such a class is item 14. Only the reason changed. |
| X | nothing else | HOLDS | Every plan hunk belongs to the fold or its bookkeeping. The two removed phrases ((B) note "library code in Task 1, and G3/G4 would pass at once"; J12 "`proof unavailable: ...`") are fold knock-ons. Counts verified: rows 92 (48 MPs), anchors 143 (10/10/122/1), Mandated 123, 76 run files / 9,831 lines, sketch/probe line counts 694 / 309 / 1,328 / 491, red-runs files 28 + 14 + 48 + 2 = 92. |
| M | model | HOLDS | `python3 -I review-ic-r10/model/model.py /tmp/r2c1-model` (copy of r12 tap_sketch.py): exit 0, output byte-equal to `review-ic-r10/model/run-fix.txt` (one hit, the `f_locals[frame].f_locals[kit]` stub artifact). |

## Scripts at efc4e15

| command | result |
|---|---|
| `anchor-sweep.sh` | exit 0, `# 143 sed rows, 0 failing; mode: plan` |
| `anchor-sweep.sh --build` | exit 1, `# 143 sed rows, 133 failing` (by design) |
| `change-list.sh` | exit 0, `# 14 files covered, 0 omission(s)` |
| `selftest.sh` | exit 0, `# selftest: every planted failure caught, every control clean` |
| `redruns.sh check '^P'` | exit 0, `# 65 red row(s), 6 guard row(s) selected, 0 failing` |
| `redruns.sh check` | `# 151 red row(s), 12 guard row(s) selected, 92 failing` (build files absent, by design) |
| `precheck-redruns.py check PLAN --json` | exit 0, `{"q2": [], "rows": 151, "build": 86}` (r11: 149 / 86; +PR10f, PJ12e; MP47/48 in, G3/G4 out of the `red run` tables) |
| `precheck-redruns.py check PLAN --build --json` | q2 86 (build files absent, by design) |
| `boundary_probe.py` / `frames_probe.py` / `sweep_probe.py` | exit 0 each (`# contract: 0 cell(s) not as the plan states`, `# 12 cells, 0 not as the plan states`) |
| HA-1 probe file | `162 failed, 279 passed` = plan (441); `-k contract` 156 passed = PC |
| HA-2 probe file | `24 failed, 47 passed` = plan (71); `-k contract` 22 passed = PCJ |
| every P row re-run (71 rows, my script /tmp/r2c1/rerun.py) | 0 differ from the saved file (first `E` line, summary line, exit; PJ11's thread ids excepted) |
| S-489 grep over the planner's files | no hit |

## Items

### R2C1-01 WARNING: G4's reclassification reason is false; per-tap isolation is red-first nowhere

Location: (B) note :657-659 ("G3, G4 ... re-test v2's gate and discord.py's per-message filing; their HA-1 parts are
red-first in H8 (MP12), H1, H9 (MP10, MP32, MP33)"); guard rows G3/G4 :756-757; Sizing :1218-1219.

required_property: a Task 1 row taken out of the red-first set only re-tests code that HA-1 does not write
(BRIEF-R2 item 4's own test: "reclassify ... if a sketch mutant would only re-test the kit's existing gate rather
than new HA-1 code"); every HA-1 guarantee has a row that is red without it (strict bar).

Evidence: G3 fits (the gate is v2's / discord.py's `View._scheduled_task`; HA-1's half is H8 / MP12). G4 does not:
"each ack binds its own clone for its own message id" while two taps are open rests on HA-1's new per-tap state
(`_open_tap`'s fresh token keying `_TAP_STATE`). Scratch mutant in /tmp/r2c1/rp/tap_sketch.py:
`tap._token = 1 if _v("contract") else next(_TAP_TOKENS)` (every tap shares one state entry), then
`uv run --frozen pytest -q -p no:cacheprovider /tmp/r2c1/rp/test_ha1_probe.py -k "contract or test_g"` ->
`FAILED ...test_g4_two_taps_get_their_own_clone_and_message`, `FAILED ...[r5_walker]` (expected), `2 failed, 158 passed`:
every R1-R10 / H1-H12 contract case stays green. G4 fails by `E IndexError: list index out of range`, a
non-assertion crash, so even G4 is not an assertion red for this mutant. H1 is one tap; H9 is close-after-return.
After r12 no red-first row and no MP holds per-tap isolation.

Fix (inside the codex F1 option the ruling allows): give G4 an assertion-specific mutant. tap_sketch.py variant
`one_token` (`_open_tap` sets `tap._token = 1`); parametrize G4 over `["contract", "one_token"]`; before indexing,
`assert len(a.response.calls) == 1 and len(b.response.calls) == 1, f"G4: two open taps did not each get one ack: {...}"`;
save `red-probes/runs/G4-one_token.txt` and add P row PG4b (reason `G4: two open taps did not each get one ack`);
put G4 back in Task 1's red-first set as a build row (or keep it post-GREEN and say so), and add MP49 (`_open_tap`
assigns one fixed token; rows `G4`). Update the (B) note (G3 only post-GREEN), the guard table, Sizing, totals and the
revision log. Minimum if no row is added: rewrite the note to say G4's per-tap isolation is held only by the
post-GREEN G4, with no red-first row and no MP.

### R2C1-02 WARNING: Out of model 3's new sentence puts item 3's own cases under item 14

Location: Out of model 3 (:787-792): "One raised by any app code the hub runs on the tap path (formatting, the frame
check's `__eq__` in `_detach`'s walk, a log processor `_quiet_log` calls) is item 14". Copied verbatim into the slots.py
docstring (Task 2) and EXTENSION-GUIDE §6 (Task 3).

required_property: one classification per case (D-345 wording under OOM14); item 3 keeps legitimate cancellation.

Evidence: on_tap and the kit inputs are app code the hub runs on the tap path, and the sentence just before puts a
BaseException leaving them in item 3 ("`_run_tap` and `_attempt` let it propagate (cancellation must work)"). Read
literally, a `CancelledError` leaving on_tap, or a `KeyboardInterrupt` delivered while a log processor runs, is now
item 14 ("deliberately written against the boundary"). The ruling asked for BaseExceptions from app code the hub runs
in its own steps (the frame check's `__eq__`, a log processor in `_labels_result`).

Fix: replace "One raised by any app code the hub runs on the tap path (formatting, ...)" with "One that app code the
hub calls inside its own steps raises on purpose (formatting, the frame check's `__eq__` in `_detach`'s walk, a log
processor `_quiet_log` calls)"; keep "those steps catch `Exception` only, none is widened, so cancellation
propagates (r12)". Truth :33 and :226 need no change.

### R2C1-03 WARNING: the copied Out of model items still have unresolved pointers inside EXTENSION-GUIDE §6

Location: Task 3 action (:523, "items 1-8 and 14 verbatim (r12; with N-118's 9-13, §6 holds all 14)"); Out of model
items 6, 7, 9 (:797-807).

required_property: the guide carries "the exact claim and what it excludes" (CHANGELOG, TapError bullet) with every
pointer resolving there (the reason for RV-003449/F2).

Evidence: item 7 points to "the table 'v2 checks HA-1's path goes through'", a plan section (plan :353). Task 3's
§6 content list (labels shape, modes, TapContext surface, the three call/failure tables) does not include it, so the
pointer does not resolve in the guide. Item 6 says "HA-2 is part of this unit (section HA-2)", which also points into
the plan. v2 already writes its own numbered "Out of model" list 1-8 into §6 (v2 plan X-5..X-13). HA-1's numbers
inside §6 ("item 3" in item 2, "item 14" in items 3 and 9, "item 2" in item 9) therefore sit next to v2's
items 2/3 in the same section, and items 9-13 go in a different subsection (N-118) from 1-8 and 14 (N-37).

Fix: in Task 3, (a) item 7: replace the parenthetical with "(the panel's Out of model list above in §6)"; (b) item 6:
"HA-2's `registration_proof` (subsection N-118) has its own items 9-13"; (c) open the N-37 list with "Out of model
(slot buttons and `registration_proof`; items 1-14)" and say in N-118 that its 9-13 continue that list, so "item N"
always means this list. Wording-only edits to the copy; the plan's own list stays as it is.

### R2C1-04 INFO: truth :34's "nothing app code holds reaches `_attempt`'s frame" holds on the walk's edges

Location: must_haves truth :34; Design :205-209.

Evidence: every frame on a recorded traceback (for example `_detach`'s, at the head of what `__eq__` recorded) links by
`f_back` to `_attempt`'s executing frame. `f_back` is an excluded edge (Out of model 2), and R10 asserts through the
walker. The claim is true in the plan's model ("reach" = the walk, :63), but this touched clause does not name its
threat model (D-2861 (b)). Fix (optional): append "(on the walk's edges; Out of model 2)" after "`_attempt`'s frame or a
discord object".

### R2C1-05 INFO: the plan grew 5,328 bytes, at the top of the ~3-5 KB allowance

197,068 -> 202,396 bytes. No fold-external text was condensed or grown. No fix needed.

### R2C1-06 INFO: J12 `str-names` checks texts and `except`, not `sorted`

Text only (:453-455) says a str-subclass name runs nothing "in a text, `sorted` or an `except`". The `str-names` case
files one entry, so `sorted` compares nothing and `_RecName.__lt__` cannot run. The claim holds by construction (the
names are exact strs), and no row is needed. Optional: file two `_NamedView`s (4242, 4243) in the case so `__lt__`
would run under `name_uncopied`.

## Prior PLAN-CHECK items

C2-02 / IC1-03 (N-70 order wording) closed by r12. IC1-01 (size) recurs as R2C1-05. No other earlier item reopens.
