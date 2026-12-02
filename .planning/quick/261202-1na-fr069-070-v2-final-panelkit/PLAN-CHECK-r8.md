**VERDICT: ISSUES FOUND: 0 BLOCKER, 1 WARNING, 2 INFO**

# PLAN-CHECK round 8 (review r1 fold b)

Quick 261202-1na, branch cloud/hub-fix-fr069-070-v2, head e6e88da. Scope: `git diff 1e240be..e6e88da`. That covers the plan, check-inputs.txt, selftest.sh and three probes. I also re-read the plan as a whole to check for regressions.

The checker was a fresh gsd-plan-checker (opus, run as a general-purpose agent) and did not touch the repository. Scratch work went under /tmp/claude-0/checker8 and has been removed. The worktree was removed and pruned. `git worktree list` shows only the main tree and `git status` is clean. The library and tests/ at HEAD are identical to e1513f5 (`git diff --stat e1513f5..HEAD -- yahir_reusable_bot tests` is empty).

## Script results (re-run, YAHIR_RIG=/home/user/yahir-rig)

| check | result | expected |
|---|---|---|
| anchor-sweep.sh (plan mode) | exit 0, `# 141 sed rows, 0 failing` | 0 |
| anchor-sweep.sh --build (unbuilt head) | exit 1, `# 141 sed rows, 97 failing`: 47 ANCHOR (new rows, X-14 among them), plus 48 "base line still present x1" and 2 "x2" (the 50 replaced rows) | FAIL |
| simulated correct build: detached worktree of e1513f5, all 92 Mandated lines applied over 12 files, 50 replaced OLD lines removed (49 distinct), then `--build <worktree>` | exit 0, `# 141 sed rows, 0 failing` | 0 |
| change-list.sh | exit 0, `# 17 files covered, 0 omission(s)` | 0 |
| selftest.sh (tests the committed e6e88da) | exit 0, 48 `ok`, including the new `planted: MP marker per group, one group not red (R7-04)` | 0 |
| `precheck-redruns.py check <plan> --json` | exit 0, `{"q2": [], "rows": 53, "build": 53}` | 0 |
| redruns.sh check | exit 1, `# 53 red row(s), 21 guard row(s) selected, 74 failing` (no saved files yet) | fails while unbuilt |
| redruns.sh check, YAHIR_RIG unset | exit 2 | 2 |
| redruns.sh list | 73 distinct red-runs files | 73 |
| probes on the current tree (library == e1513f5) | test_fold_r1_probe.py: `36 failed, 14 passed`; test_r3_routes_probe.py: `7 failed` | as recorded |

The counts agree:
- 141 anchors: 44 kept, 47 new, 50 replaced.
- 92 Mandated lines over 12 files.
- 53 red-first rows and 21 guards.
- `wc -l` of the plan is 995, which matches Sizing.
- The plan's own pyright counts match mine (below).

## R7 findings: closed or open

| item | status | evidence |
|---|---|---|
| R7-01 BLOCKER (the B2 line adds a new pyright error) | **CLOSED** | See the detail below. |
| R7-02 WARNING (registration-point overclaim) | **CLOSED** (two small leftovers, R8-02 INFO) | Truth 1 (l.30), the Design (l.86-90), change 12 (l.463), Task 3's guide sentence (l.284), Lesson 5 (l.883) and Out of model 3 and 6 (both copies, l.443/446 and l.766/769) are all narrowed. Each now says: refused at both doors and every hub bind; at the registration point only when the class keeps the hub's hook (the `mixin` and `bases` kinds); a `__class__`-property object or a class whose body replaces the hook runs View's own hook (Out of model 3). This matches R54's 20 sites, where class-property is tested at setup_hook and summon only. |
| R7-03 WARNING (S-489) | **PARTLY CLOSED → R8-01 WARNING** | Closed: rows R1-R3, the round 5 log, the RED-OUTPUT map line, and test_fold_r1_probe.py (`other_hits`, `plain`, `added.py`). Open: see R8-01. |
| R7-04 INFO (MP15 marker precision) | **CLOSED** | See the detail below. |
| R7-05 INFO (spec-mocks) | **CLOSED** (one gap, R8-03 INFO) | Change 12 names the test doubles. The X-14 anchor `sed -i '/^ *\*\*Test doubles:\*\* .*$/d' EXTENSION-GUIDE.md` matches Mandated line l.772. X-14 is ok in the simulated build and ANCHOR on the unbuilt head, as expected. The claims match the design: setup_hook, summon, `PanelCloneView(owner)` and every hub bind refuse it. Change 16 and Task 3 carry the pre-tag consumer grep `grep -rnE 'spec=Panel(Kit\|CloneView)\|create_autospec\(Panel(Kit\|CloneView)' tests/`, to be listed in SUMMARY and STEP-REPORT. Anchor-sweep and change-list are consistent: check-inputs records X-14 ok and ANCHOR in the right sections. |
| D-2815 | cited | Frontmatter `decisions` and the Design (l.79). QUESTIONS.md still lists only V2-Q1. |

**R7-01 detail.** The line `# pyright: ignore[reportAssignmentType]` now appears in the Design (l.122-128), Task 2 action (l.276), Task 2 done (l.278), A-43/A-44 (l.536-537), the Mandated block (l.672-673) and the log.

I checked it independently:
1. I made a `git archive HEAD` copy with the repo .venv.
2. I applied the B2 shape to panelkit.py: `NoReturn` import, `_registration_hook(self: discord.ui.View) -> Callable[[Any], None]`, `_hook_is_fixed(*_args: object) -> NoReturn`, and both `_start_listening_from_store` methods replaced by the exact mandated lines.
3. I ran `uv run --frozen python scripts/pyright_baseline.py` (pyright 1.1.411, nothing downloaded):

| version | diagnostics | NEW |
|---|---|---|
| unmodified HEAD | 13 | 1 (reporting.py) |
| B2, bare line | 15 | 2 (reporting.py, plus panelkit.py `Type "property" is not assignable to declared type "(self: Self@BaseView, store: ViewStore) -> None"`) |
| B2, mandated line with ignore | 13 | 1 (only the known channels/reporting.py reportArgumentType) |

Further checks on the mandated version:
- The A-43 and A-44 regexes each match their line exactly once (`grep -c` = 1 each).
- `grep -c 'pyright: ignore'` is 2, and e1513f5 has 0.
- `ruff check` passes on the file. The 149-character line is not flagged.
- At runtime, `vars(PanelKit)['_start_listening_from_store']` is a `property`.

**R7-04 detail.** The marker is `R54[PanelKit-] R54[PanelCloneView-]`. In redruns.sh, `named()` takes the part after `[` and tests `sub in param`. Each listed entry must have at least one FAILED id. R54 ids are `<cls>-<kind>-<site>` (for example `PanelKit-mixin-setup_hook`), so "PanelKit-" never matches a "PanelCloneView-…" id.

The new selftest plant lists `R1[p1] R1[p2]` against a saved MP1 run where only R1[p1] failed. It expects and gets `listed row R1[p2] has no FAILED id`, and its precondition grep confirms the plant landed. check-inputs §8 shows the per-class fixture going 1 failing, then 0. The check is still "at least one id per class", not "every id". That is the granularity R7-04 asked for.

## Issues

### R8-01 WARNING: S-489. The fold edited probe lines that still carry the listed wording and kept that wording
- dimension: claude_md_compliance (standing order S-489)
- required_property: text that is ours and that the fold touched uses neutral wording, unless an accepted exception applies.
- evidence:
  - `grep -rniE 'bypass|rogue|hostile|attack|exploit' D`, hits outside saved verdicts and saved outputs:
    - Plan l.353, l.406, l.569, l.824, l.987-988 and check-inputs l.357 are the inherited identifiers. They are in tests/test_panel_view_sites.py:550/642/649, so they are accepted.
    - red-probes/test_r3_routes_probe.py l.58 (test name `..._hides_a_rogue_views_items`), l.80 and l.99 (assertion messages).
    - red-probes/test_v2_pending_probe.py l.134 (assertion message).
  - The fold's own hunks cover l.80, l.99 and l.134 (`@@ -80 +80`, `@@ -99 +99`, `@@ -132,3 +132,3 @@`). It renamed `rogue_hits` to `other_hits` on those same lines and left the message words in place.
  - The log gives the reason: the saved outputs quote those messages. That reason does not hold. The outputs can be regenerated:
    - The library and tests are unchanged since e1513f5.
    - The fold itself re-ran all three probes and recorded identical outcomes (check-inputs §9). I reproduced `7 failed` and `36 failed, 14 passed` on the current tree.
    - The saved r3 output is a short extract (its lines 5 and 8 are the two messages). It can be cut again in the same shape, so R2/R3's "line 5" and "line 8" citations would survive.
    - Nothing depends on the words. The markers are `hits=\[222\]`.
  - A side effect: the R2 cell reads "line 5, its wording quoted there): non-operator reached the unlisted View's item …". The R3 cell splices quoted fragments around a paraphrase. Neither matches the saved line word for word. That is accurate only because it says the wording is in the file.
  - Task 1 (b) says "Move the orchestrator probes (red-probes/test_r3_routes_probe.py) into tests/…" and gives no explicit instruction to reword the moved messages. The neutral-wording note is only at l.319 and in Lesson 1 (l.887). A literal move could carry the wording into tests/.
- fix_hint (non-binding):
  - Reword the four probe strings and the test name, for example "reached an unlisted View's item" or `..._hides_an_unlisted_views_items`.
  - Re-run the r3 probe on the current tree and the pending probe in an e1513f5 worktree, as recorded. Regenerate the two saved outputs in the same extract shape.
  - Keep or adjust the R2/R3 line citations.
  - Add one clause to Task 1 (b): moved messages and names use neutral wording (S-489).
  - Or, if the owner prefers frozen evidence, record that as an accepted exception in the log.

### R8-02 INFO: two unqualified "is refused" statements remain near the R7-02 text
- dimension: verification_derivation
- evidence:
  - Owner-holding paragraph, l.170: "the exact types mean no other class can stand in for the property (a subclass made past `__init_subclass__` is refused, R54)".
  - Stays/goes row, l.232: "is refused by type before a method compare would run".
  - Threat-model row, l.846: lists `__class__` property with mitigation `_assert_registrable` and does not name the hook condition.
  - None of these names the registration point, so none restates the R7-02 overclaim. Read together with Out of model 3, they are true for the hub's own checks.
- fix_hint: optionally add "(at the doors and hub binds; Out of model 3)" to l.170 and l.846.

### R8-03 INFO: the pre-tag consumer grep misses `spec_set=`
- dimension: claude_md_compliance (ECOSYSTEM §3 ripple)
- evidence: `MagicMock(spec_set=PanelKit)` also makes `__class__` report PanelKit, so e1513f5's `isinstance` accepted it and the exact types now refuse it. The pattern `spec=Panel(Kit|CloneView)` does not match `spec_set=PanelKit`. The X-14 guide line names only `spec=` and `create_autospec`.
- fix_hint: use `spec(_set)?=Panel(Kit|CloneView)` in change 16 and Task 3, and optionally add "`spec_set=`" to the X-14 line (then re-run anchor-sweep).

## Other checks (no finding)
- R2's renamed test `…never_files_an_unlisted_view` is used consistently: the old name appears nowhere in the plan, and no T-row or Mandated line names R2's test.
- No saved output quotes a renamed local. pytest renders `hits=[222]` and `assert [222] == []` without names, so "none was rewritten" is true.
- The revision log entry for fold b discloses accurately what was kept and why.
- The estimate moved to 10-12.5 h with a stated basis.

## Estimate
Plan: 10-12.5 h. Checker: **10.5-13 h**. Folding R8-01 (reword, re-run two probes, re-cut two extracts) is about 0.25-0.5 h. The rest is the same as round 7: 73 `save` runs, 22 mutation worktrees, and writing each R row's messages to hit its marker.
