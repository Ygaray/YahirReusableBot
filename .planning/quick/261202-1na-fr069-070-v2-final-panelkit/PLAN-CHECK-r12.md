# Plan check round 12 — review r3 seal pass fold (3f0ba45e..d54a23f)

Checker: GSD plan-checker (agents/gsd-plan-checker.md), general-purpose agent, opus, fresh; scoped to the six fixes of
the review r3 ruling and to "nothing else changed since 3f0ba45e". Read-only. Report as returned (headings kept):

## ISSUES FOUND

**Phase:** quick 261202-1na (fr069-070 v2 final panelkit). Recheck of the review r3 seal-pass fold, 3f0ba45e..d54a23f.
**Plans checked:** 1. **Issues:** 0 blockers, 0 warnings, 1 info. All six fixes are closed as ruled. Nothing outside
the six fixes and their bookkeeping changed. Advisory only: no revision required.

### Advisories (info)

**R12-01 [INFO] (consistency, fold-introduced).** Every place that lists the D-2827 off-loop refusal should name both
bind kinds R59 now covers, or name neither.
- Plan line 487, the R11-05 KNOWN LIMIT, names only a self-bound off-loop `PanelKit`; the fold extended the refusal to a
  hand-built off-loop `PanelCloneView` (`client.add_view(clone)`), which the pre-tag check does not cover either.
- Nothing in it is false: the runtime refusal is the same `ValueError`, and C-10 and X-16 document both kinds. The
  Design paragraph (l.116-126) and the change-table row at l.250 are panel-only too, but true (A-48 is generic).
- Fix (non-binding): in l.487, after "a `PanelKit` built off the event loop", add "(or of a `PanelCloneView`
  constructed off the loop, R59[clone])". Optionally the same in l.116 and l.250.

### Per-fix table (plan lines at d54a23f)

| Fix | Closed? | Where |
|---|---|---|
| 1. RV-003436/F1 | Yes | R59 l.386 (param `clone`, `client.add_view(clone, message_id=1000)`, red `... via clone: registered`); MP22 l.412 (marker `R59[add_view] R59[store_view] R59[clone]`, removes only A-48, r3 stand-in 3 failed); truth l.37; Task 3 l.295; change 13 l.503; C-10 l.666/817; X-16 l.682/834; route row l.921 |
| 2. RV-003436/F2 | Yes | Task 2 `<done>` l.289 (three part 5 `ok` lines, first `19 passed`); R11-04 l.486 closed |
| 3. RV-003438/F1 | Yes | change 13 l.503; C-10 l.817 + sed l.666; X-16 l.834 + sed l.682; Task 3 l.295; both seds pin the clause (`--build` ANCHOR until written) |
| 4. RV-003438/F2 | Yes | Task 3 l.295 (twice); change 16 l.506; STEP-REPORT l.1396; 0 hits outside review-r3/ |
| 5. RV-003438/F3 | Yes | Out of model 4 l.477 = EXTENSION-GUIDE copy l.827 (diff-checked); X-9 sed l.675; route row l.925 |
| 6. RV-003436/F3 = RV-003438/F4 | Yes | l.974 "1182 lines, 277605 bytes" = `wc -lc`; seal log l.1164; effort note l.988-990 |

### Checked
- discord.py 2.7.1: `Client.add_view` (client.py:3166-3201) -> `store_view` at :3201; `is_finished()` False with no stop
  future (ui/view.py:669); `ViewStore.add_view` runs the hook first (:941); stop future only on a running loop
  (:243-248); `edit_message` stores after the HTTP response (interactions.py:1233-1251), `send` likewise
  (interactions.py:1105, abc.py:1710); ui/item.py:177-179, 206-207; ui/view.py:1083, 589-591 as cited.
- Diff: only the plan, one STEP-REPORT line, 3 r3 probe files, 3 verbatim review-r3 inputs; `yahir_reusable_bot/` and
  `tests/` untouched; rows 81, anchors 153, Mandated lines 105 unchanged.
- R59[clone] evidence: probe output and redrun sim consistent; MP22 `[sub]` markers each select one param (no id is a
  substring of another).
- Task 2 selftest gate satisfiable at the fix commit: v2 door text matches `must (be|return) a PanelKit` (19 passed);
  the door-open plant reaches `_bindable` and fails 18; grep counts exactly 3.

### Commands (YAHIR_RIG=/home/user/yahir-rig)
| Command | Exit | Result |
|---|---|---|
| anchor-sweep.sh | 0 | 153 rows, 0 failing |
| anchor-sweep.sh --build | 1 | 110 failing (unbuilt), C-10, X-9, X-16 among them |
| change-list.sh | 0 | 17 files, 0 omissions |
| precheck-redruns.py check --json | 0 | q2 [], rows 60, build 60 |

VERDICT: issues BLOCKERS=0 WARNINGS=0 INFO=1
