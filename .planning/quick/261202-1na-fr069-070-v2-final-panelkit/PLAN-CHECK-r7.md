# PLAN-CHECK round 7 (review r1 fold)

Quick 261202-1na. Scope: the review r1 fold, `git diff 918260f..c1ed0e4`. That covers the plan, redruns.sh, selftest.sh,
change-list.sh, check-inputs.txt, and the new red-probes/test_fold_r1_probe.py with its output. I checked it against the
lead's ruling T-6429 (A, B1-B5, C1-C3, YAHIR_RIG, S-489).
Checker: a fresh gsd-plan-checker (agents/gsd-plan-checker.md), run as a general-purpose agent. Read-only: no repository
edits. Scratch work went under /tmp/claude-0/checker/ and was removed afterwards. `git worktree list` shows only the main
tree and `git status` is clean.

**VERDICT: ISSUES FOUND: 1 BLOCKER, 2 WARNING, 2 INFO**

## Script results (re-run by the checker, YAHIR_RIG=/home/user/yahir-rig)

| check | result | expected |
|---|---|---|
| anchor-sweep.sh (plan mode) | exit 0, `# 140 sed rows, 0 failing` | 0 |
| anchor-sweep.sh --build (unbuilt head) | exit 1, `# 140 sed rows, 96 failing` (46 new + 50 replaced) | FAIL |
| simulated correct build: detached worktree of e1513f5, 91 Mandated lines added over 12 files, 50 replaced OLD lines removed (49 distinct; the S2/S4 line occurs twice), then --build | exit 0, `# 140 sed rows, 0 failing`; worktree removed | 0 |
| change-list.sh | exit 0, `# 17 files covered, 0 omission(s)` | 0 |
| selftest.sh (tests the committed HEAD c1ed0e4) | exit 0, 47 `ok`, including the C1 plants (body crash with a pytest summary, MP file failing in another row, row with no marker), the C2 `.py.bak` plant, and both YAHIR_RIG plants | 0 |
| selftest.sh with YAHIR_RIG unset | exit 2 | 2 |
| `precheck-redruns.py check <plan> --json` | exit 0, `{"q2": [], "rows": 53, "build": 53}` | 0 |
| redruns.sh check | exit 1, `# 53 red row(s), 21 guard row(s) selected, 74 failing` (no saved files yet) | fail unbuilt |
| redruns.sh check '^R' | exit 1, `# 31 red row(s), 21 guard row(s) selected, 52 failing` | fail unbuilt |
| redruns.sh list | 73 distinct files (R29 reuses R5's file) | 73 per Sizing |
| redruns.sh with YAHIR_RIG unset | exit 2 | 2 |
| test_fold_r1_probe.py against the current tree (library == e1513f5) | `36 failed, 14 passed` | as claimed |

For the probe, the E-line reasons match fold-r1-probe-output-e1513f5.txt:
- R54: "refused for another reason" x10, "at cue: edited" x4, `'registered' == 'refused at setup_hook'` x3, `'posted' == 'refused at summon'` x3.
- R56: "vars-write ... hits=[222]" x2, `'registered' == 'refused at assignment'` x2.
- R6's new kinds: "the bad view was bound at <site>" with 2 edits at cue and 1 elsewhere; "DID NOT RAISE TypeError" at setup_hook and summon.
- R53 x6, B1 x6, B2 design, and the e1513f5 fact all pass.

Each failing row's E-lines match its `red marker` patterns, so `redruns.sh check '^R'` can pass on the real Task 1 files.

The counts agree: 53 red-first rows (31 R + 22 MP), 21 guards, 140 anchors (44 kept + 46 new + 50 replaced), and 91 Mandated lines.

## Review r1 findings: closed or open

| finding | status | where |
|---|---|---|
| codex F1 (a non-cooperative leading mixin gets past finality) | CLOSED | exact types in Design, truth 1, Task 2 action, and A-29/A-35..A-40. Rows: R53 (premise guard), R54 (20 params, red at e1513f5 by fp), MP15. The rows hold under v2: the past-finality clone is built through its own `__init__` plus `_force_owner`, so PanelCloneView.__init__'s exact type does not stop the test setup. |
| codex F2 (bind through an alias call) | CLOSED | rule 1b `bind_callable_violations`, from an empty allowlist. Rows: R55 (guard), five `bind-method-*` rows in R48, and T-50..T-52. The prototype flags all five spellings and finds the package clean. |
| codex F3 (registration hook shadowed via `vars()`) | CLOSED in design, but see **R7-01** | `_start_listening_from_store` becomes a data descriptor (`_registration_hook`, `_hook_is_fixed`). Rows: R56, MP18, R14[hook-read-through-the-instance]. Checked on discord.py 2.7.1: the only call is `view._start_listening_from_store(self)` at ui/view.py:941, an instance lookup, so a data descriptor wins over a `vars()` entry and the entry is itself refused by `_refuse_shadows`. The design probe passes. The mandated line adds a new pyright error (R7-01). |
| codex F4 (`isinstance` trusts a `__class__` proxy) | CLOSED at the doors and hub sites; overclaimed at the registration point (**R7-02**) | R54 class-property at setup_hook and summon; `type()` ignores `__class__` |
| codex F5 (`.py.bak` suffix gets credit) | CLOSED | change-list.sh PATH_TOKEN lookahead `(?![\w/-]\|\.\w)`; selftest plant |
| codex F6 (counts are stale) | CLOSED | R49 cites R43's 7 scoped violations; Sizing recounted (74 rows, 73 files, 140 anchors, 954 lines); one estimate range, 9.5-12 h. Older ranges appear only in historical revision-log entries. |
| claude F1 BLOCKER (finality can be skipped) | CLOSED | same as codex F1, plus the `__bases__` and class-property kinds, the stays/goes rewrite (which compare is dead and why), change 12, and the rule-3 AST shape (R42, R49[helper-exact-type-reverted]) |
| claude F2 (item re-pointing; writable `_operator_id`/`_stop_requested`) | CLOSED | Out of model 7 and 8, EXTENSION-GUIDE X-12/X-13, How-skipped rows. The optional CmdButton check was declined with a stated reason; the ruling makes it optional. |
| claude F3 (three claims say more than the code does) | CLOSED | "live until the next bind" is gone. Out of model 2 and change 12 now say a refused bind never unfiles what is filed and contributor callbacks still run. Truth 4 splits non-data descriptors from data descriptors. Truth 6 says setup_hook runs inside `login` after the HTTP login. |
| claude F4 (no row pins `_bindable`'s own DynamicItem walk or shadow check) | CLOSED | R6 kinds `clone-with-dynamic-item` and `clone-with-instance-shadow` (24 params), MP16, MP17. MP4b is narrowed to the owner line. The plan says why `setup_hook-*` stays green under MP16/MP17 (the registration point refuses inside `add_view`). |
| claude F5 (redruns.sh check misses body crashes and MP rows) | CLOSED (see **R7-04** for the precision of MP15) | `red marker` column. R files: FAILED ids must be exactly the row's `-k` tests, each one present, no ERROR line, and every failure section matching a reason regex. MP files: each listed row must have a FAILED id within `[sub]`. Selftest plants both. |
| claude F6 (add_view passed as a callable) | CLOSED | same as codex F2 |

Ruling extras:
- **YAHIR_RIG:** CLOSED. redruns.sh and selftest.sh exit 2 when it is unset or the file is missing; there is no `$HOME` default.
- **S-489:** OPEN (R7-03).

## Issues

### R7-01 BLOCKER: the mandated B2 hook line adds a new pyright error, so Task 2's done criterion cannot be met as written
- dimension: claude_md_compliance / task_completeness (Dimension 10, HYG-04 type-check gate)
- required_property: every line the plan mandates verbatim keeps `uv run python scripts/pyright_baseline.py` free of
  new diagnostics, as Task 2 `<done>` requires ("no NEW diagnostic beyond the known channels/reporting.py one").
- evidence: Mandated block lines 662-663 and anchors A-43/A-44 (end-anchored `...  # clone (B2)$` /
  `...  # panel (B2)$`) require, in the class bodies of `PanelCloneView(discord.ui.View)` and `PanelKit(discord.ui.View)`:
  `_start_listening_from_store = property(_registration_hook, _hook_is_fixed, _hook_is_fixed)  # clone (B2)`.
  I ran a scratch module with the planned shapes (the property on a `discord.ui.View` subclass, the `_registration_hook`
  getter, `_hook_is_fixed -> NoReturn`, the owner property alias, and the `_bindable` exact-type predicate) through the
  repo's pyright 1.1.411 in `basic` mode with python 3.12 and the repo .venv. It reports, once per class:
  `error: Type "property" is not assignable to declared type "(self: Self@BaseView, store: ViewStore) -> None"
  (reportAssignmentType)`.
  pyright-baseline.json has no reportAssignmentType key; its only panelkit.py entry is the `disabled` attribute one. So
  the gate reports a new diagnostic. Adding `# pyright: ignore[reportAssignmentType]` to the line clears it (checked),
  but that changes the line and fails the end-anchored A-43/A-44 rows. A non-interactive executor is left with three
  bad options: fail the gate, edit a mandated line, or add an unplanned file-wide `# pyright: reportAssignmentType=false`
  that weakens the gate for all of panelkit.py. Everything else in the scratch module (the exact-type narrowing in
  `_bindable`, `_owner = owner`, the `cast` getter) type-checks clean.
- fix_hint (non-binding): mandate the suppressed form in the Mandated block and in A-43/A-44, for example
  `_start_listening_from_store = property(_registration_hook, _hook_is_fixed, _hook_is_fixed)  # pyright: ignore[reportAssignmentType]  # clone (B2)`.
  Or pick another typed spelling that pyright accepts, and re-run the simulated build plus pyright on it.

### R7-02 WARNING: truth 1, change 12 and Task 3's guide sentence say a type made past finality is refused at the registration point; for two of the named kinds the code cannot do that
- dimension: verification_derivation (claims must equal what the code guarantees; ruling B4's bar)
- required_property: every statement of the exact-type guarantee names the same exceptions the Out of model list does.
- evidence:
  - Truth 1 (line 30) and change 12 (line 454) both say an object whose class is not exactly one of the two classes,
    including "a `__class__` property", is refused "at the registration point". Task 3 (line 276) tells EXTENSION-GUIDE
    to state that "a subclass made past `__init_subclass__` is refused at both doors, every hub bind and the
    registration point".
  - The registration point runs only through the classes' own `_start_listening_from_store`. A `__class__`-property
    object is a plain `discord.ui.View` subclass, so `ViewStore.add_view` calls View's hook and `_assert_registrable`
    never runs. The same holds for a past-finality class whose class body replaces the hook.
  - Out of model 3 names both cases, and R54 deliberately tests class-property only at setup_hook and summon. So the
    model is right; the three summary statements are wider than the code.
- fix_hint (non-binding): narrow the three statements to match. For example: refused at both doors and every hub bind;
  refused at the registration point when its class keeps the hub's hook, with Out of model 3 covering the rest.

### R7-03 WARNING: S-489. The fold's touched text still uses the listed attack words, and the revision log says it does not
- dimension: claude_md_compliance (the lead's standing wording order S-489)
- required_property: text the fold wrote or rewrote uses neutral terms, so the log's "Neutral wording (S-489) in the
  touched text" is true.
- evidence (`git diff -U0 918260f..c1ed0e4`, added lines):
  - Plan rows R1-R3 were rewritten by the fold (the `red marker` column) and keep "rogue_hits", "a rogue View's item",
    "store holds no rogue item" and "reached a rogue item".
  - The round 5 revision-log entry the fold edited keeps "e1513f5 is the bypassed tree".
  - The new probe red-probes/test_fold_r1_probe.py has `rogue_hits`, `rogue = discord.ui.View(...)` and
    `walk_children: iter(rogue.children)` in `test_e1513f5_fact_*`, plus the "rogue.py" file label in the B1 prototype.
  - Test identifiers inherited from e1513f5 (`test_a_rogue_file_makes_the_guard_red`, `ROGUE_FILES`,
    `test_an_in_place_bypass_makes_the_guard_red`) are pre-existing names, and renaming them is a separate change. The
    prose and the new probe code are not.
- fix_hint (non-binding): reword the prose, for example "non-operator", "unowned view", "the unwired tree". In the
  probe and the rows Task 1 moves in, rename the new locals and labels (`other_hits`, `plain`, `added.py`). Or narrow
  the log claim to name what was left and why.

### R7-04 INFO: MP15's marker `R54` passes on any one of R54's 20 params
- dimension: verification_derivation (precision of C1)
- evidence: redruns.sh's MP check needs at least one FAILED id per listed row. Ruling A asks that the isinstance-restoring
  mutation proof turn the rows red per class. As written, an MP15 file in which only one PanelCloneView param failed
  still passes. By my trace, all 20 params do go red under MP15, so the claim holds; only the machine check is looser.
- fix_hint: `rows \`R54[PanelKit-] R54[PanelCloneView-]\`` (the substring "PanelKit-" does not match "PanelCloneView-"),
  or one entry per kind.

### R7-05 INFO: the exact types also refuse spec-mocks, which is new consumer-visible behaviour to check before the tag
- dimension: claude_md_compliance (ECOSYSTEM §3 ripple)
- evidence: `unittest.mock.create_autospec(PanelKit, instance=True)` and `MagicMock(spec=PanelKit)` set `__class__`, so
  `isinstance` accepted them at e1513f5. `type(x) is PanelKit` refuses them now at setup_hook and summon. The hub's own
  tests have none (`grep -rn "spec=PanelKit\|spec=PanelCloneView" tests yahir_reusable_bot` is empty). WeatherBot is not
  in this checkout. Change 12 already says "the exact class", so this is not an unstated regression.
- fix_hint: add one line to the pre-tag consumer check: grep WeatherBot tests for `spec=PanelKit` / `create_autospec(PanelKit`.

## Other checks (no finding)
- **Exact-type design on discord.py 2.7.1:**
  - `type()` ignores a `__class__` property.
  - A `__bases__`-rebased class and a non-chaining-mixin class both inherit the data-descriptor hook, so they are
    refused at the registration point.
  - `PanelCloneView.__init__`'s `type(self) is PanelCloneView` does not stop the R54 setup (the probe builds the mixin
    clone through its own `__init__` and `_force_owner`).
  - MP15 traced: every R54 param fails, either hits=[222] or an outcome or edit mismatch.
  - In `_assert_registrable` and `_bindable`, `view._owner` is read only after the exact-type test, through the data
    descriptor, so a `vars()` entry cannot affect it.
- **B2:** `discord.ui.View._start_listening_from_store` resolves to `BaseView`'s method (ui/view.py:602), which sets only
  the cancel callback and the timeout task. Nothing in the hub or tests calls the hook on the class (`git grep` at e1513f5),
  so making it a property breaks no caller.
- **Rule 1b:** no false positive on the package. A docstring is a whole-string Constant, so it is not equal to "add_view";
  the only use is the callee at gateway.py:173.
- **C1 markers:** each R row's marker regexes match the recorded probe E-lines (R5 `Regex pattern did not match`, R22
  `DID NOT RAISE`, R24/R25 quoted outcome, R51 `has no attribute '_owner'`, R54, R56, R6). Stacked parametrize puts the
  innermost id first, so the `<site>-<bad>` ids and the MP16/MP17 `[sub]` filters are right.
- **Plan structure:** 3 tasks, waves 1-3, each with files, action, verify and done. Task 1's verify is EXPECTED RED with
  stated `<expected>`. No checkpoint gates. No CONTEXT.md, RESEARCH.md or PATTERNS.md, so dimensions 7, 7c, 11 and 12
  are skipped.

## Estimate
Plan: 9.5-12 h. Checker: **10-13 h**. Folding R7-01 to R7-03 is about 0.5 h. The rest of the gap comes from 73 `save`
runs and 22 mutation worktrees, each needing a `uv sync --frozen`, plus writing every R row's messages to hit its
marker.
