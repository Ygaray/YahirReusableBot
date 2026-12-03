**VERDICT: ISSUES FOUND: 0 BLOCKER, 1 WARNING, 5 INFO**

# PLAN-CHECK round 11 (review r2 fold)

## Scope

- **What was checked:** quick 261202-1na on branch `cloud/hub-fix-fr069-070-v2`, head 3f2a321 ("review r2 fold"), against the prior sealed head 7ef5eb1.
- **Inputs read:**
  - the whole plan (1150 lines)
  - PLAN-CHECK.md and PLAN-CHECK-r10.md
  - both round-2 review verdicts: RV-003419 (codex) and RV-003423 (claude)
  - `git diff 7ef5eb1..3f2a321`, which touches eight files: the plan, check-inputs.txt, selftest.sh, the new probe and its two saved records, and the two verdicts
  - discord.py 2.7.1 `ui/view.py`, `interactions.py`, `client.py`, `abc.py`, `state.py` and `webhook/async_.py`
- **Ruling applied:** D-2815 (exact types) stands.
- **Who checked:** a fresh gsd-plan-checker, non-interactive.
- **Repository state:**
  - No repo file was edited.
  - All three worktrees I created (/tmp/r11-sim, /tmp/r11-probe and the scratch ROOT /tmp/r11-root) were removed. `git worktree list` shows only the main tree.
  - `git status` shows only the orchestrator's `.gsd-stage-plan.*` files, which were already there.

## Script outputs (re-run, `YAHIR_RIG=/home/user/yahir-rig`)

| check | exit | key line | expected |
|---|---|---|---|
| `anchor-sweep.sh` (plan mode) | 0 | `# 153 sed rows, 0 failing; mode: plan (base e1513f50c + mandated lines)` | 0 |
| `anchor-sweep.sh --build` (unbuilt head) | 1 | `# 153 sed rows, 110 failing; mode: --build (real files)` | must fail |
| Simulated correct build (detached e1513f5 worktree; all 105 Mandated lines added over 12 files; the 50 distinct replaced OLD lines deleted, 51 base lines removed), then `--build <wt>` | 0 | `# 153 sed rows, 0 failing; mode: --build (real files)` | 0 |
| `change-list.sh` | 0 | `# 17 files covered, 0 omission(s)` | 0 |
| `selftest.sh` (REV = HEAD) | 0 | `# selftest: every planted failure caught, every control clean`. Part 5: grep misses every fixture spelling; compact control found; `19 passed` at both doors; door-open plant `18 failed`; worktree-package control | 0 |
| `precheck-redruns.py check PLAN --json` | 0 | `{"q2": [], "rows": 60, "build": 60}` | 0 |
| `redruns.sh check` (unbuilt) | 1 | `# 60 red row(s), 21 guard row(s) selected, 81 failing` | must fail |
| `test_review_r2_probe.py` as tests/test_panel_final_bind.py in a detached e1513f5 worktree (library identical to e1513f5), with test_fold_r1_probe.py beside it | 1 | `71 failed, 10 passed`. The PASSED/FAILED id set is identical to review-r2-probe-output-e1513f5.txt: R12b[owner@registration] 62 red / 6 green; R58 red; R59 x2 red; six R54 PanelKit door params red; F2 text x2 and two facts green | matches |
| Stand-ins in that worktree: `R2_PROTO=control` / `MP20` / `MP21` / `MP22` | control 0; MP 1 | control `73 passed`; MP20 `68 failed` (only owner@registration); MP21 `1 failed` (R58); MP22 `2 failed` (R59[add_view], R59[store_view]) | each MP red, control green |
| Rows saved the build's way: `ROOT=<scratch> redruns.sh save` R12b/R58/R59 and MP20-22, then `check` | 0 / 0 | `# 3 red row(s) ... 0 failing` for the R rows and again for the MP rows | markers met |
| `grep -cE 'type: ignore\|pyright:'` on the simulated build | n/a | panelkit 2, gateway 0, `__init__` 0 (base: 0/0/0) | 2/0/0 |

**The counts reproduce:**
- 81 table rows: 34 red-first R rows, 26 MP rows and 21 green guards.
- 80 saved files (54 R saves + 26 MP); the effort basis gives the same 54 + 26.
- 153 anchors (43 kept, 59 new, 51 replaced) and 105 Mandated lines.
- 686 cases (615 + 68 + 1 + 2); 593 probed (477 + 43 + 2 + 71), 555 red.
- 10.75-13.75 h, the same in Sizing and in the fold log.

## Item closure (the 11 lead-approved items)

| # | item | status | evidence |
|---|---|---|---|
| 1 | RV-003423 F1: MP4c marker; R12b `owner@registration` + its own MP | CLOSED | MP4c (l.392) is narrowed to `R12b[panel@summon]`, with the reason R12b[panel@setup_hook] and R3[panel-dict-write] stay green. The new target is in R12b (l.364) and Task 1 (b'''). A-47 is its own line, Mandated and anchored. MP20 (l.410) is red on the stand-in (68 failed) and the control is green. |
| 2 | RV-003423 F2: R54 shared door tail | CLOSED | Task 1 (b') and R54's expected cell (l.382) use `a PanelKit \(the operator-gated panel view\); got _`. The probe confirms the kept texts of both doors match the tail, and the six PanelKit door params stay red on e1513f5 for the e1513f5 reason. |
| 3 | RV-003423 F6: MP7, MP18, R49 file:line, "nothing broader" | CLOSED (see R11-01 for a side effect) | MP7 (l.395) lists only setup_hook/summon plain-view + R42. MP18 (l.408) is per class (ids `PanelKit-vars-write` / `PanelCloneView-vars-write` match the fp ids). The door rule now names the assignment line (Task 1 (e); R49 l.378). Task 2 done greps `type: ignore\|pyright:` (2/0/0 on the simulated build). |
| 4 | RV-003419 F1: R58 + MP21 | CLOSED | R58 (l.385): exact clone, `_force_owner` to `type("_P", (_Swallow, PanelKit), {})`; red on e1513f5 for `owner-mixin at registration: registered`. MP21 (l.411) reverts only A-37; stand-in 1 failed, control green. T-54 anchored. |
| 5 | RV-003423 F3(b): contributors at each door | CLOSED | Change 13 (l.498), Task 3 and the new Mandated/anchored X-17. |
| 6 | RV-003419 F3 = RV-003423 F5 | CLOSED | Route g row (How-skipped l.20 of the table) says INTO an exact class is Out of model 5/9. The exact-types row qualifier includes the registration point. R5 is `test_a_cooperative_subclass_definition_is_refused` everywhere (R5, R29, T-42, Mandated). The effort basis (51+1+2 = 54, 22+1+3 = 26) equals the totals. |
| 7 | RV-003423 F3(a) / D-2827: loud off-loop self-bind refusal | CLOSED | There is ONE check, the last statement of `_assert_registrable` (A-48..A-50, Mandated and anchored). R59 covers `store.add_view` and `ConnectionState.store_view` (the edit_message/send route). MP22 has a stand-in and a control. Also updated: change 13, X-4 (now replaced), X-16, CHANGELOG C-10, truth 8, the threat model, Design, the stays/goes table, How-skipped and Races. Design soundness is below. |
| 8 | Cluster 3 / D-2840: change 16 narrowed | CLOSED | Change 16 (l.501) and Task 3 say "a convenience, not a complete list"; a missed double "fails LOUDLY with a TypeError at a door ... before the tag". No spelling was added: the grep is unchanged, and selftest reads it from the plan. Selftest part 5 has nine spellings (qualified, spaced, positional, `patch.object(..., autospec=True)`), each refused at both doors, with a plant and a worktree control. No remaining claim says the grep finds every double. |

**S-489 wording.** The only hit in the + lines of the diff is the inherited e1513f5 id `test_an_in_place_bypass_makes_the_guard_red`, plus check-inputs' own grep command.

### D-2827 design check against discord.py 2.7.1

- **The attribute read.** `BaseView.__init__` sets `self.__stopped` (mangled `_BaseView__stopped`) to `None` with no running loop, else to `loop.create_future()` (ui/view.py:243-248).
  - `stop()` resolves an existing future but never resets it to `None` (:650-656). So a stopped on-loop panel or clone is not misread as off-loop.
  - `wait()` creates the future lazily (:700-701). A panel that was off-loop and then awaited therefore passes, which is correct: it now dispatches.
- **No misfire on hub binds.**
  - Every hub bind is a clone that `build_render_view` builds on the running loop (it raises off-loop).
  - setup_hook's persistent clone is built inside setup_hook.
  - The foreign-loop case (R18) has a future.
  - The on-loop self-binds in existing tests (R23[panel]: `_panel()` inside `asyncio.run`) pass.
  - No other e1513f5 test calls `add_view`/`store_view` on a panel (grep).
- **Every route converges on the check.**
  - `Client.add_view` (client.py:3201), `Messageable.send` (abc.py:1710), `edit_message` (interactions.py:1251), `edit_original_response` (:618), followups (:1105), webhook sends (async_.py:1929, :2136; `_WebhookState.__getattr__` forwards to the parent state) and `message.py`/`channel.py` all go through `ConnectionState.store_view` -> `ViewStore.add_view` -> `view._start_listening_from_store` (view.py:941), the B2 data descriptor.
  - The refusal is raised before anything is filed. On the edit route it comes after the HTTP edit, as change 11 already states; `_response_type` is set before `store_view`, so `is_done()` stays truthful.
- **Pinning.** `discord.py==2.7.1` is exact in pyproject and checked by R14[version]. If the name were renamed, `getattr` would return `None` for every view and every hub bind would be refused: loud, and red across R7/R15/R16/R33. It is not pinned by a premise param of its own (R11-02).

## Findings

### R11-01 WARNING: the line-naming door rule (RV-003423 F6 fold) makes the e1513f5 predictions for R42, R43 and R49 stale
- **dimension:** verification_derivation / consistency
- **required_property:** a row's predicted e1513f5 red reason, and the Lesson 1 instruction the executor must reproduce, agree with the rule the plan mandates.
- **What changed.** The fold rewrote the door rule (Task 1 (e), plan l.278).
  - In each door function it "finds the assignment that binds the name passed as `_bindable`'s second argument (`panel`) ... or [reports] the door's `def` line when no such assignment exists".
  - At e1513f5 neither door calls `_bindable` (gateway.py:171, :315 only call `_require_panelkit`), so read as written, the rule reports BOTH doors' `def` lines on the base tree.
- **The predictions written before the fold were not updated:**
  - **R42 (l.376):** "pp: `assert ['panelkit._bindable missing'] == []` (the door half passes: both doors call `_require_panelkit`)". It would now also list two door violations.
  - **R43 (l.377):** "the red reason is the 7 R41 + R42 violations". It would now be 9.
  - **R49 (l.378):** step (1) "listing R43's 7 violations". It would now be 9.
  - **Lesson 1 (l.~946):** "Task 1's committed rows must reproduce those reasons in RED-OUTPUT §1 before Task 2 starts (R43 with the 7 scoped violations)". This is a literal executor instruction that the mandated rule contradicts.
- **The parenthetical is ambiguous.** "(`panel`)" can be read as a fixed name. Under that reading the e1513f5 door half passes, the predictions hold, and the "no `_bindable` call" case is unspecified. The two readings give different red outputs.
- **The gates are unaffected:** the R42/R43/R49 markers (`panelkit\._bindable missing`, `gateway\.py:173`, `_bindable missing`) still match. The failure is execution friction: Task 1's reproduce-the-reason step and the RED-OUTPUT §1 record contradict the plan's own text.
- **Suggested fix (one route):** state the rule's behaviour when the door has no `_bindable` call, then align R42, R43, R49 and Lesson 1 with it. Either:
  - predict 9 violations at e1513f5 (the two door `def` lines added), or
  - say the rule falls back to "the door calls `_require_panelkit`" when no `_bindable` call exists, so it reports nothing at e1513f5. The `*-door-removed` mutants keep their `_bindable` calls, so R49's per-mutant line is unaffected either way.

### R11-02 INFO: A-48 reads `_BaseView__stopped`, but no premise param pins that attribute by name
- **Evidence:**
  - R14[offloop-no-future] (l.423) is described only through the Verified facts (l.453: future or `None`, `_dispatch_item`, `stop`, `is_finished`). The plan does not say that the premise reads the mangled name A-48 reads.
  - The only pins are the exact `discord.py==2.7.1` dependency and R14[version]. A rename would fail loudly (every registration refused), not silently.
- **Suggested fix:** have R14[offloop-no-future] assert that `getattr(View(), "_BaseView__stopped", None)` is `None` off-loop and an `asyncio.Future` on-loop, so the premise is the same expression A-48 uses.

### R11-03 INFO: change 16 says a missed double fails "at a door (`setup_hook` or `summon_panel`)", which is narrower than change 12 / X-14
- **Evidence:**
  - Change 12 (l.497) and X-14 also list `PanelCloneView(owner)` as a refusal point. A missed double passed as an owner fails at construction, not at a door.
  - A double that never reaches a check is unaffected by v2, so "fails" applies only to doubles that do reach one.
  - The claim is still loud and pre-tag, so D-2840 is met.
- **Suggested fix:** "fails LOUDLY with a `TypeError` where it is first checked (a door, or `PanelCloneView(owner)`)".

### R11-04 INFO: selftest part 5 proves the door refusal only on the unbuilt (e1513f5) library
- **Evidence:**
  - selftest.sh defaults REV to HEAD, and its worktree's package is e1513f5. There the doors refuse the doubles through the method compare that v2 deletes (`isinstance` accepts a spec'd mock).
  - No task's done criterion re-runs `selftest.sh <fix commit>`. The v2 outcome follows from the exact type (R54/MP15) and the kept door text (R32), so the claim holds, but the evidence is not measured on the build.
- **Suggested fix:** add `bash $D/selftest.sh <fix sha>` (exit 0, part 5 `19 passed`) to Task 2's or Task 3's done criterion.

### R11-05 INFO: the pre-tag consumer check covers test doubles only, not D-2827's runtime break
- **Evidence:**
  - C-10 and change 13 make a consumer's own bind of an off-loop-built `PanelKit` raise `ValueError` at runtime, after the HTTP edit on the edit route.
  - The pre-tag list (change 16, Task 3) greps only test doubles. A consumer whose tests do not drive that self-bind would first see the error in production.
  - The repin is human-gated and the CHANGELOG lists the change as Breaking, so this is advisory.
- **Suggested fix:** add a pre-tag consumer grep for self-binds of the panel, e.g. `add_view(` / `view=panel` / `view=self` in panel code, to the SUMMARY/STEP-REPORT checklist.

### R11-06 INFO: R59 does not drive `Client.add_view`, which C-10 and X-16 name first
- **Evidence:**
  - R59's params are `store.add_view` and `client._connection.store_view`.
  - `Client.add_view` reaches the same `store_view` (client.py:3201), after its own `is_finished()` / `is_persistent()` checks, which an unstopped persistent `PanelKit` passes. So the claim holds by convergence, not by a row.
- **Suggested fix (optional):** add a `client-add_view` param to R59. It is red on e1513f5 for the same reason.

## Counts

0 BLOCKER, 1 WARNING (R11-01), 5 INFO (R11-02..R11-06).
