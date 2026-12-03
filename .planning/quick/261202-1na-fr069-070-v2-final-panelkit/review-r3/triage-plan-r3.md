# hub-fix-fr069-070-v2 plan r3 triage (unit 323) — rig-triager, for teamlead

Head 3f0ba45e (sealed). codex RV-003436 PASS (F1-F3 MINOR in-model [follow-up]); claude RV-003438 PASS (F1-F2 MINOR in-model,
F3 MINOR threat-model-gap, F4 INFO in-model; all [follow-up]). 0 [blocks]; all r2 findings closed. Strict bar (D-2266): every
[follow-up] is fixed in the unit before merge, so all fold before seal; nothing goes to the follow-ups item from this round.

| ref | fold | what |
|---|---|---|
| RV-003436/F1 | yes | R59 covers only an off-loop PanelKit; add an exact off-loop PanelCloneView param (also via Client.add_view), into MP22 and the consumer docs |
| RV-003436/F2 | yes | selftest part 5 runs against unbuilt e1513f5; put `selftest.sh <fix-sha>` in Task 2 or 3's done gate |
| RV-003436/F3 | yes | stale sizing line (1150 lines / 266910 bytes vs 1163 / 270489) |
| RV-003438/F4 | yes, dup of RV-003436/F3 | same line; one fix (and the seal log's "Sizing unchanged") |
| RV-003438/F1 | yes | D-2827 docs (C-10, X-16, change 13) omit that on edit_message/send the refusal comes after discord.py's HTTP edit; one clause each, Mandated lines so anchor-sweep --build pins it |
| RV-003438/F2 | yes | "repin test run, before the tag" contradicts ECOSYSTEM §6 (tag first); reword to "after the tag, before the deploy; the tag stands" (rec), grep row 0 hits |
| RV-003438/F3 | yes | widen Out of model item 4 to any override on discord.py's dispatch path (view/_update_view/_refresh_state/_run_checks), rule 2, not one more name; update X-9 and EXTENSION-GUIDE §6 copy |

Recurrence: none. No class repeats from r1/r2 (F3 widens a claim instead of listing a name). All are text/row edits inside the
accepted design. Rec: fold the 6 fixes (7 refs) in one seal pass, then my item check at the new seal head, then accept; no r4.
