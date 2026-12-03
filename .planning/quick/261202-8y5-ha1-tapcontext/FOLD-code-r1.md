# Code r1 fold (D-2883): rows and mutation proofs added after the sealed plan

Unit hub-ha1-ha2-tapcontext-code, quick 261202-8y5. Review r1 @64c48e69 passed both lanes (RV-003454, RV-003455);
the lead ruled one fold run (D-2883): rebase onto v2's fold head 5dbdc2e3, fold the claude lane's F1-F3, add the
D-9 known-deviation line. The sealed `261202-8y5-PLAN.md` is not edited; the rows below are in its table format, so
`PLAN=<this file> redruns.sh check` and `precheck-redruns.py check <this file> --build` read them directly.

## F1: a build outside the TapContext render is canonical (truth 1, guide "no other task ... ever sees a rendering mode")

`_TAP_RENDER` holds `(asyncio.current_task(), mode)`. `contribute` uses the mode only when the current task IS the
task that set it; a different task, or a plain loop callback (`current_task()` is None), gets the canonical build.
Truth 1 holds as written; its wording is not changed.

H7T is a new case set of H7 (`test_h7_a_build_outside_the_tap_render_is_canonical`, four parameters):
- (a) `task-from-labels-on-ack`: `labels`, called by the ack's render, starts a task; the task later calls
  `kit.build_render_view()`. It must get all `count` slots labelled `1..count`, and `labels` is never called from it.
- (a) `callback-from-labels-on-ack`: the same, from a plain `loop.call_soon` callback.
- (a) `task-from-contributor-on-finish-none`: another contributor, called by `finish(view=None)`'s render, starts
  the task; it must get the canonical slots (not none).
- (b) `in-render-control`: the render's own task still sees its mode: the ack's clone follows `labels` and the
  `finish(view=None)` clone has no slot button.

## F3: registration_proof entries sorted by name within each kind

J14 (`test_j14_entries_are_sorted_by_name_within_each_kind`) plants several entries of each kind in an order that is
not sorted and checks that the entries of each kind come out sorted by name (the order EXTENSION-GUIDE §6 states).

## Red-first rows and mutation proofs

| id | file (test: its run's `-k`) or MP | claim after the fold (red: on the code before the fold's fix) | red marker | red run |
|---|---|---|---|---|
| H7T | T | (a) a task or loop callback started during a TapContext render builds canonical later; red on the code before the fold's fix by assertion on the three (a) cases, (b) green in the same run | reason `a build started during the tap render, run later, is not canonical` | `uv run --frozen pytest -q tests/test_tap_context.py -k test_h7_a_build_outside_the_tap_render_is_canonical` -> `.planning/quick/261202-8y5-ha1-tapcontext/red-runs/H7T.txt` build |
| MP50 | MP | `contribute` compares the mode only (the task check removed: `_TAP_RENDER` read as before the fold) | rows `H7T[task-from-labels-on-ack]` `H7T[callback-from-labels-on-ack]` `H7T[task-from-contributor-on-finish-none]` reason `a build started during the tap render, run later, is not canonical` | `uv run --frozen pytest -q tests/test_tap_context.py -k test_h7_a_build_outside_the_tap_render_is_canonical` -> `.planning/quick/261202-8y5-ha1-tapcontext/red-runs/MP50.txt` build |
| J14 | J | every kind's entries come out sorted by name (view store, extra, missing, changed); red on the code before the fold's fix by assertion | reason `J14: the proof's entries are not sorted by name within each kind` | `uv run --frozen pytest -q tests/test_registration_proof.py -k test_j14_entries_are_sorted_by_name_within_each_kind` -> `.planning/quick/261202-8y5-ha1-tapcontext/red-runs/J14.txt` build |

## Guards (green after the fold's fix)

| id | file (test: the guard run's `-k`) | claim | when saved | guard run |
|---|---|---|---|---|
| H7T-green | T | every H7T case green | after the F1 fix commit | `uv run --frozen pytest -q tests/test_tap_context.py -k "test_h7_a_build_outside_the_tap_render_is_canonical or test_h7_canonical_mode_builds_all_slots_without_labels"` -> `.planning/quick/261202-8y5-ha1-tapcontext/red-runs/H7T-green.txt` build |
| J14-green | J | J14 green | after the F3 fix commit | `uv run --frozen pytest -q tests/test_registration_proof.py -k "test_j14_entries_are_sorted_by_name_within_each_kind"` -> `.planning/quick/261202-8y5-ha1-tapcontext/red-runs/J14-green.txt` build |
