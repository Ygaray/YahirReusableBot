---
quick_id: 261202-1na
status: complete
base: e1513f5 (plan sealed at 554305f)
branch: cloud/hub-fix-fr069-070-v2-build
requirements: [FR-069, FR-070]
decisions: [D-2794, D-2815, D-2827, D-2840, T-6429, E1-E6]
commits: [0d0bbc5, 6b2a811, b67d3b3, 0583213, 711f37e, "Task 3: docs(quick-261202-1na): v2 changelog, extension guide, 0.x semver rule, red output (D-2794)"]
key-files:
  created:
    - tests/test_panel_final_bind.py
    - .planning/quick/261202-1na-fr069-070-v2-final-panelkit/red-runs/ (54 R files, 26 MP files)
    - .planning/quick/261202-1na-fr069-070-v2-final-panelkit/RED-OUTPUT.txt
  modified:
    - yahir_reusable_bot/discord/panelkit.py
    - yahir_reusable_bot/discord/gateway.py
    - yahir_reusable_bot/discord/__init__.py
    - tests/test_panel_gate_one_door.py
    - tests/test_gateway_offloop_view.py
    - tests/test_summon_panel_factory_type.py
    - tests/test_panel_view_sites.py
    - tests/test_panelkit_clone_gate.py
    - CHANGELOG.md
    - EXTENSION-GUIDE.md
    - ECOSYSTEM.md
metrics:
  completed: 2026-12-03
  tasks: 3
---

# Quick 261202-1na summary — FR-069/FR-070 v2: final PanelKit, one bind check, clone everywhere

- **Task 1, red rows (0d0bbc5, 6b2a811; saved runs b67d3b3):** `tests/test_panel_final_bind.py` (new) and the
  rewritten v1 rows. 54 saved R runs (33 red on e1513f5, 21 green guards) in `red-runs/R*.txt`, each indexed with its
  red reason in `RED-OUTPUT.txt` §1 (`redruns.sh check` reads 60 red rows, R and MP, and 21 guard rows: 0 failing).
- **Task 2, the fix (0583213; mutation proofs 711f37e):** `PanelKit` and `PanelCloneView` are final (exact-type checks
  everywhere, `__init_subclass__` raises, `@typing.final`); one bind check `_bindable(view, owner)` at all six hub bind
  sites; both doors bind `_bindable(panel.build_render_view(), panel)` (no arming, no per-summon task); the clone's
  owner lives in `_CLONE_OWNERS` behind a read-only property; instance shadows of class descriptors are refused at
  assignment, at every bind and at the registration point, whose hook is a data descriptor; a stopped panel is refused
  at both doors and its clones reject every tap; an off-loop self-bind is refused at the registration point (D-2827).
  26 mutation proofs, one layer removed each, all red (`RED-OUTPUT.txt` §2).
- **Task 3, docs (this commit):** CHANGELOG `## 0.4.0` "Breaking (security)" rewritten from the consumer-visible change
  list (finality first, with migration; one bind check; the D-2827 self-bind item; owner fixed; DynamicItem timing;
  stopped panel; one out-of-model line pointing to EXTENSION-GUIDE §6), FR-070 "Fixed" item now "a clone built on the
  running loop, no arming task". EXTENSION-GUIDE §6 rewritten (re-render, doors/finality/migration, every hub bind
  checked, stopped panel, test doubles, FR-070 with the self-bind refusal, contributors per door) plus the 9-item Out
  of model list verbatim. ECOSYSTEM §7 states the 0.x rule. RED-OUTPUT.txt §1-§3. QUESTIONS.md V2-Q1 status.
  Version stays 0.4.0 (already bumped); heading stays "unreleased (version bumped, not tagged)". No tag.

## Gates

| gate | before (554305f) | after (Task 3) |
|---|---|---|
| `uv run --frozen pytest -q` with the 3 known `test_doc_drift` ids deselected | (full run: 3 failed, 376 passed) | 999 passed, 3 deselected (exit 0) |
| the 3 known `test_doc_drift` ids | fail | fail, the same 3 ids (pre-existing, unchanged) |
| `ruff check` | 24 errors | 24 errors (Task 3 touches no Python) |
| import hygiene (`tests/test_import_hygiene.py`) | 10 passed | 10 passed |
| `scripts/pyright_baseline.py` | 13 vs baseline 12 (1 known NEW, `channels/reporting.py`) | 13 vs 12, the same 1 known NEW |
| `anchor-sweep.sh --build` | — | 153 rows, 0 failing |
| `redruns.sh check` (`YAHIR_RIG` set) | — | 60 red rows, 21 guard rows, 0 failing |
| `change-list.sh` | — | 18 files covered, 0 omissions |
| `grep -c "is final" CHANGELOG.md` | — | 1 |
| `gitleaks detect --log-opts=e1513f5..HEAD` | — | no leaks |

## Human-gated next steps (ECOSYSTEM §3, not done here)

1. Tag `v0.4.0` on the hub.
2. WeatherBot repin (`[tool.uv.sources]` bump, `uv lock --upgrade`, `uv sync`, its tests).
3. Deploy (live-host restart).

**Pre-tag consumer check (R7-05, R8-03; D-2840):** in each consumer's tests (WeatherBot today) run
`grep -rnE 'spec(_set)?=Panel(Kit|CloneView)|create_autospec\(Panel(Kit|CloneView)' tests/` (it covers `spec=PanelKit`,
`spec=PanelCloneView`, `spec_set=PanelKit`, `spec_set=PanelCloneView`, `create_autospec(PanelKit` and
`create_autospec(PanelCloneView`). Each hit is a test double the exact types now refuse; migrate it to a real
`PanelKit` in that consumer's repin (ECOSYSTEM §6 step 4: after the tag, before the deploy; the tag stands). The grep
is a convenience, not a complete list: a double it misses (a qualified, spaced or positional spec,
`patch.object(..., autospec=True)`) fails loudly with a `TypeError` where it is first checked in the consumer's repin
test run: passed as the owner of `PanelCloneView(owner)` it fails at construction, before any door; any other missed
double reaches a door and fails there with the door's `TypeError` (selftest.sh part 5). Known limit (R11-05): the
check covers test doubles only; a consumer's own self-bind of a `PanelKit` built off the event loop, or of a
`PanelCloneView` constructed off the loop (R59[clone]), is refused at runtime (`ValueError`, C-10, X-16), not caught
before the tag.

## Deviations

1. **[Task 1] extra commit 6b2a811:** the R51 red run left the dispatched tap task's exception unretrieved, which
   logged an ERROR line; the test now retrieves the task's exception so the failed-closed tap leaves no stray log.
   Test-only, no claim changed.
2. **[Task 1] test mechanics:** `MonkeyPatch.context()` is the class-patching lever in R6, R54 and R22, because those
   test signatures take no fixture; `PanelCloneView` is imported on a separate line in
   `tests/test_panel_gate_one_door.py`; R35's third snippet gains `import discord`; R44/R48 snippets carry the
   setup they need to parse. No row's claim or red reason changed.
3. **[Task 3] CHANGELOG placement:** the "Every hub bind passes a `PanelCloneView`" line (anchor C-4) replaces the
   "Gate overrides are forbidden" item, which sat under "Security"; it is placed under "Breaking (security)" next to
   the finality item, since it is a consumer-visible break (change 13). The anchor row is placement-free.
4. **[Task 3] QUESTIONS.md:** V2-Q1 already had the options and the recommendation; a short status line was added
   (proceeding on (a), built in 0583213; exact types per T-6429/D-2815; the off-loop self-bind refusal per D-2827) so
   it does not read wider than the built code.
5. **[Task 3] RED-OUTPUT §3** was derived at the Task 3 head by a scratch script that calls the test module's own
   helpers (the same steps as `test_an_in_place_bypass_makes_the_guard_red` and `test_a_rogue_file_makes_the_guard_red`),
   not from a saved run; every mutant reports at least one violation at its own file:line.

## Self-Check: PASSED

CHANGELOG.md, EXTENSION-GUIDE.md, ECOSYSTEM.md, RED-OUTPUT.txt, QUESTIONS.md, this SUMMARY, the STEP-REPORT section
and the STATE.md row exist; commits 0d0bbc5, 6b2a811, b67d3b3, 0583213, 711f37e are on the branch.
