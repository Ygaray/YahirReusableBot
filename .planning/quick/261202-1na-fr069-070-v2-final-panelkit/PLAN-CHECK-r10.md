**VERDICT: PASSED: 0 BLOCKER, 0 WARNING, 2 INFO**

# PLAN-CHECK round 10 (item-check fold d)

This round covers quick 261202-1na on branch cloud/hub-fix-fr069-070-v2 at head c2fe1c0. The scope is `git diff 15d2c84..c2fe1c0`, which touches five files: the plan, check-inputs.txt, the new probe red-probes/test_fold_d_probe.py, and its two saved records, fold-d-probe-output-e1513f5.txt and fold-d-redrun-sim-e1513f5.txt. I also re-read the changed regions of the plan in context to look for regressions. The owner ruling D-2815 (exact types) stands, and the fold is checked against it.

I am a fresh gsd-plan-checker (opus, run as a general-purpose agent) and made no changes to the repository apart from this file. Scratch work was kept under /tmp/claude-0/-home-user/d9fdc383-8cd3-57d3-b6a0-a82b2a61eca4/scratchpad/checker.
- Both worktrees were removed and pruned. `git worktree list` shows only the main tree.
- `git status` shows only the orchestrator's untracked `.gsd-stage-plan.open.json`.
- The fold changes no library or test file: `git diff --stat 15d2c84..c2fe1c0` lists only files under the task directory.

## Script results (re-run, YAHIR_RIG=/home/user/yahir-rig)

| check | result | expected |
|---|---|---|
| anchor-sweep.sh (plan mode) | exit 0, `# 144 sed rows, 0 failing; mode: plan (base e1513f50c + mandated lines)` | 0 |
| anchor-sweep.sh --build (unbuilt head) | exit 1, `# 144 sed rows, 100 failing`: 50 `ANCHOR` (the new rows, including I-3, T-53 and X-15) and 50 `ANCHOR (base line still present)`; 44 ok | must fail |
| simulated correct build: a detached e1513f5 worktree with all 95 Mandated lines added over 12 files and the 49 distinct replaced OLD lines deleted (50 base lines removed), then `--build <worktree>` | exit 0, `# 144 sed rows, 0 failing; mode: --build (real files)` | 0 |
| negative control on that build: the CHANGELOG finality line rewritten to the old "Defining any subclass raises `TypeError` at class-" wording | exit 1, only `C-3 CHANGELOG.md 0 changed ANCHOR` | C-3 fails (confirms the fold log's claim) |
| change-list.sh | exit 0, `# 17 files covered, 0 omission(s)` | 0 |
| selftest.sh (default REV = HEAD c2fe1c0) | exit 0, 48 `ok` lines, `# selftest: every planted failure caught, every control clean`, `scripts and plan as committed at c2fe1c057ef8` | 0 |
| `precheck-redruns.py check <plan> --json` | exit 0, `{"q2": [], "rows": 55, "build": 55}` | 0 |
| redruns.sh check | exit 1, `# 55 red row(s), 21 guard row(s) selected, 76 failing` | fails while unbuilt |
| redruns.sh check with YAHIR_RIG unset | exit 2 | 2 |
| redruns.sh list | 75 distinct files | 75 |
| test_fold_d_probe.py copied into tests/ of a fresh e1513f5 worktree (`git diff --quiet e1513f5 -- yahir_reusable_bot tests`: identical), `uv run --frozen pytest -q -rA` | `4 failed, 4 passed`. R57[clone-mixin] and R57[owner-mixin] fail with `AssertionError: clone-mixin at construction: constructed` / `owner-mixin at construction: constructed`; the `isinstance` prototype fails on both subjects; the exact prototype and both controls pass | matches fold-d-probe-output-e1513f5.txt line for line |
| R57 run the way the build will (that worktree's tests/test_panel_final_bind.py = R57 alone under its row name; `ROOT=<scratch> redruns.sh save R57`, then `check '^R57$'`) | save exit 1 (2 failed); check `0 failing` (exit 0) | marker met |
| MP19 the same way: e1513f5 has no clause, so this is the `isinstance` revert or weaker | save exit 1; `check '^MP19$'` `0 failing` | marker met |
| MP19 control: an autouse fixture puts the exact A-39 clause on `PanelCloneView.__init__` | save exit 0 (76 passed); `check '^MP19$'` reports `MP19.txt exit 0: not red`, 1 failing | marker NOT met (the proof can fail) |
| `ruff check red-probes/test_fold_d_probe.py` | All checks passed | clean |

**R57 is red for its own reason.** Both subjects are built without complaint on e1513f5, whose `PanelCloneView.__init__` checks neither the class nor the owner. The failure is the row's own assertion (`at construction: constructed`): not an import or collection error, and not a `TypeError` raised anywhere else.

The subjects also reach only the half each param names:
- `clone-mixin` passes an exact `PanelKit` owner, so only `type(self) is not PanelCloneView` can refuse it.
- `owner-mixin` uses the exact `PanelCloneView` class, so only `type(owner) is not PanelKit` can refuse it.

The owner-mixin panel is built outside the `try`. In v2 that is safe: the Mandated set has no exact-type check in `PanelKit.__init__`, and R54 already builds the same mixin `PanelKit` kinds.

## Item-check closure (fold d)

| item | status | evidence |
|---|---|---|
| N1 MINOR (A-39's exact halves had no row) | **CLOSED** | **Row and proof:** red-first row R57 (l.365; 2 params, reason `at construction: constructed`, cell `-k test_panelclone_init_refuses_a_type_made_past_finality` -> red-runs/R57.txt build) and MP19 (l.388; A-39 reverted to `isinstance`; marker `rows R57[clone-mixin] R57[owner-mixin]`). The R57 marker holds on e1513f5, and the MP19 marker holds for the revert and fails for the exact clause (table above). Deleting only the `type(self)` clause turns R57[clone-mixin] red; using `isinstance(owner, PanelKit)` turns R57[owner-mixin] red. **Wiring:** T-53 anchors the test signature (Mandated, ok in plan mode and in the simulated build). Truth 1, Task 1 (b''), Task 2 (A-39 text names R57, MP12, MP19), the row map (l.422), New names (l.817), Change scope (l.842), the threat-model row (l.861) and Sizing are all updated. |
| N2 MINOR (stale "any subclass raises" in three Mandated lines) | **CLOSED** | The three lines are now:<br>- A-13 (l.659): "defining a subclass raises TypeError (class statement, type(), a cooperative mixin); every check also requires the exact class".<br>- The package docstring: I-2 and new I-3 (l.704-705).<br>- The CHANGELOG item (l.767): "Defining a subclass (class statement, `type()`,".<br>Each sed carries the new words, so the old wording fails its row: A-13 and I-2/I-3 are whole-line rows, and C-3's prefix now covers the new words (shown failing above). Task 2 (l.276) and Task 3 (l.284) say the same. `grep "any subclass"` over the plan now hits only the fold log (l.1034), but R5's test name keeps the phrase (R10-02). The new wording agrees with R53: a non-chaining mixin is not in the "raises" list, and "every check also requires the exact class" covers its objects. |
| N3 INFO (exact-class object not built by `__init__`) | **CLOSED** | Out of model 9 is present and identical in both copies (l.457 and the EXTENSION-GUIDE Mandated block, l.786; `diff` of the numbered items: identical, 1-9). X-15 anchors it, and Task 3 now says "9 items". Out of model 5 points INTO-the-class reassignment at item 9. Lesson 12, the Design owner paragraph (l.172), a new How-skipped row (l.871) and the list header (l.448) name it. It adds no row, as asked. Its side-effect claims are checked under "Other checks". |

**Nothing else changed.** Every hunk of the plan diff belongs to N1, N2, N3, the counts, or the fold d log and Self-check line. check-inputs.txt changes only the header, the re-run counts, §10's shifted S-489 line numbers, and the new §11.

## Issues

### R10-01 INFO: the How-skipped row for route g still says every `__class__` reassignment fails the exact-type check
- dimension: verification_derivation
- required_property: each claim row agrees with the Out of model list it points to.
- evidence:
  - l.870 reads "`__class__` reassignment of a clone or panel (route g) | ... | fails the exact-type checks at the next bind (fails closed); after the last bind, not claimed | Out of model 5".
  - Fold d narrowed Out of model 5 to "to any class other than exactly `PanelKit`/`PanelCloneView`" and moved assignment INTO the class to item 9, which passes the exact-type check. Example: `clone.__class__ = PanelKit`.
  - The new l.871 row covers that case, so a careful reader gets the right answer from the two rows together. On its own, l.870 still claims more than the hub delivers. This is the same class of gap as R8-02.
- fix_hint (non-binding): "to a class other than exactly `PanelKit`/`PanelCloneView`: fails the exact-type checks at the next bind (fails closed); INTO the class, Out of model 9; after the last bind, not claimed".

### R10-02 INFO: R5's mandated test name keeps the "any subclass" wording that N2 removed elsewhere
- dimension: verification_derivation
- required_property: the plan does not state "any subclass is refused" where R53 shows a subclass made through a non-chaining base is created.
- evidence:
  - The Mandated signature `def test_any_subclass_is_refused(cls: type, form: str, body: str)` and its T row are unchanged.
  - R5 parametrizes class statement, `type()` and a cooperative mixin. The R53 premise in the same file shows a non-chaining mixin subclass is created.
  - This is a test name, not a consumer-facing claim. Renaming it would touch R5's cell, its T anchor, the Mandated signature and every marker that cites R5, so leaving it is acceptable.
- fix_hint (non-binding): leave it, or rename to `test_defining_a_subclass_is_refused` together with every R5 cell and marker in one edit.

## Other checks (no finding)

**Out of model 9 side-effect claims, verified against code:**
- **Uninitialised object fails by `AttributeError`:** e1513f5 `PanelKit.is_finished` returns `getattr(self, "_stop_requested", False) or super().is_finished()`. discord.py 2.7.1 `View.is_finished` reads `self.__stopped` (ui/view.py:667-672), so an object made by `object.__new__` raises `AttributeError` there.
- **Outside the CRITICAL log:** `setup_hook` logs CRITICAL only on `except (TypeError, ValueError)` (gateway.py:174 at e1513f5), so that `AttributeError` propagates unlogged.
- **Off-loop copy not stopped:** off the loop `View.__init__` sets `__stopped = None` (view.py:244-248). A shallow copy shares the future only when one exists (built on the loop), so "a copy of a panel built off the loop is not stopped by the original's `stop()`" is correctly qualified.
- **Clone made that way:** its owner (`_CLONE_OWNERS.get(self)`) is `None`, so `_bindable` (`view._owner is owner`) and `_assert_registrable` (`type(owner) is PanelKit`) refuse it.

**Counts, all reproduced:**

| item | value |
|---|---|
| Test-row tables | 76 rows (53 R, of which 32 red-first + 21 guards; 23 MP) |
| precheck-redruns rows | 55 |
| Anchors | 144 (44 kept, 50 new, 50 replaced) |
| Mandated lines | 95 over 12 files |
| Distinct saved files | 75 |
| Probed cases | 522 (477 + 43 + 2), 490 red |
| Plan size | 1060 lines, 240884 bytes, which matches Sizing |

**MP list and row map:** MP1-MP19 appear in Task 2's behaviour. l.419's "MP15-MP18 are new in the review r1 fold" stays accurate, since MP19 is mapped separately on l.422.

**S-489 wording:**
- The S-489 word grep (bypass|rogue|hostile|attack|exploit|malicious) over the diff's `+` lines: 0 hits.
- The same grep over the task directory, leaving out review-r1/ and PLAN-CHECK-r*.md: only the inherited e1513f5 identifiers that check-inputs §10 lists (plan l.359, 414, 579, 839, 1006-1007, 1026-1027; check-inputs l.366; PLAN-CHECK.md l.75). This is the known kept exception.
- The new probe and both of its records use neutral wording.

**Minor notes, no finding:**
- **A-39 anchor note:** the note cell (l.541) still cites only "(R11, R54)". The note is informational; Task 2's text names R57, MP12 and MP19.
- **A-13 docstring length:** the new A-13 docstring is a 169-character line. The repo has no ruff config, so E501 is not selected and the line passes; earlier rounds already accepted 149-character Mandated lines.
- **Pyright:** the only Mandated code lines changed are docstrings, so the round 8 pyright result (1 NEW, the known reporting.py diagnostic) still holds.

**Previous INFOs:** R9-01 and R9-02 (round 9) were outside the scope of this fold and remain as advisories. l.861 now also names R57 and MP19.

## Estimate
Plan: 10.25-13 h. Checker: **10.75-13.5 h**, driven by 75 `save` runs, 23 mutation worktrees, and writing each R row's messages to hit its marker. R57 and MP19 add about 0.5 h, a little above the plan's 0.25-0.5 h, because of the extra worktree. R10-01 and R10-02 together are under 0.1 h if taken up (R10-02 longer if the rename is chosen).
