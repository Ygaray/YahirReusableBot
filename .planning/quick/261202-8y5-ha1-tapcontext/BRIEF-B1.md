# Brief for the pre-check B1 fold planner (quick 261202-8y5, orchestrator-written)

Unit: hub HA-1 (`slot_contributor` + `TapContext`) + HA-2 (registration proof), sealed at 25b77ea (seal head 35f1b23).
The review lead's §B pre-check (rig-triager) bounced it on ONE item, B1. You make ONE planner revision (r6) of
`261202-8y5-PLAN.md` for exactly the items below. Plan only: NO library code, NO tests under `tests/`; probes,
sketches and scripts under this task dir only. Change nothing else: keep every other HA-1/HA-2 clause, row and MP.

## Read first
1. `/home/user/yahir-gsd/agents/gsd-planner.md` (plan format; follow it).
2. `/home/user/YahirReusableBot-cloud/CLAUDE.md`; in this task dir: `261202-8y5-PLAN.md` (sealed r5), `PLAN-CHECK.md`,
   `PLAN-CHECK-f2.md`, `BRIEF.md`, `BRIEF-HA2.md`, the four scripts, `red-probes/` (`ha1_harness.py`, `tap_sketch.py`,
   `test_ha1_probe.py`, `proof_sketch.py`, `test_ha2_probe.py`, `runs/`), `check-inputs.txt`.
3. The room's red-run checker (READ-ONLY): `/home/user/yahir-rig/docs/triage/precheck-redruns.py` (run its `--help`).

## B1 (verbatim from the pre-check; `:N` = plan lines at 25b77ea)
1. **Unclosed reach channel, claimed closed: `TapContext.__weakref__`.**
   - Plan :101/:158 give `TapContext.__slots__ = (..., "__weakref__")`, and the tap is a key in
     `_TAP_STATE: WeakKeyDictionary`.
   - `WeakKeyDictionary.__setitem__` stores `ref(key, self._remove)`. `_remove` is `def remove(k, selfref=ref(self))`
     (CPython 3.13 weakref.py:369, the venv's uv cpython-3.13.13).
   - So from app code, `tap.__weakref__.__callback__.__defaults__[0]().data` -> `_TapState` -> `.interaction` / `.kit` /
     `.clone`, all while on_tap runs.
   - This contradicts plan :161-162 ("`_TAP_STATE` is reachable only through module globals").
   - Plan :258 says the walk follows "every `__slots__` slot along the MRO", but `red-probes/ha1_harness.py:75`
     (`_slot_names`) silently skips `__weakref__`. A weakref's `__callback__` is in neither the included nor the
     excluded edge lists (:258-267, Out of model 2). So R6 can't see it.

THE LEAD'S RULING (teamlead T-6448): CLOSE it.
- Key the private state by an int token held in TapContext's slots (e.g. `_TAP_STATE: dict[int, _TapState]`, token
  from a module-private counter, written by `_open_tap`, popped by `_run_tap`'s `finally`), and DROP the
  `__weakref__` slot. Fix plan :161-162 (and every other place that says `__weakref__` / `WeakKeyDictionary` for the
  tap state: Public surface, Private state, Mandated lines N-3 etc., the sketch) to match. Say what the token gives
  app code (an int; the dict is reachable only through module globals, the excluded edge) and that a stored
  TapContext stays inert (H9) because the token's entry is popped.
- Walker (harness + the plan's included-edge list): follow `__weakref__` (the slot / `obj.__weakref__` when not
  None, and `weakref.getweakrefs(obj)` if you judge it needed) and a weakref's `__callback__`, and from there the
  function's `__defaults__` / `__closure__` (already function edges) and a `weakref.ref` referent (already an edge),
  as the channel uses them. Update Out of model 2's lists so no edge is in neither list.
- A guard plant (G2) showing the walker now sees the edge: an object with a `__weakref__` slot keyed in a
  WeakKeyDictionary whose values hold a discord stand-in -> the walk reports a path through
  `.__weakref__.__callback__.__defaults__[0]...`; red on the OLD harness (`_slot_names` skipping `__weakref__`) for
  its own reason, green on the new one.
- A sketch variant in `tap_sketch.py` (e.g. `weak_key`: slot back + tap as the WeakKeyDictionary key) that turns R6
  red on the probe for its own reason (the reported path through `__weakref__.__callback__`), saved under
  `red-probes/runs/`; and an MP row in the plan (next free MP number) that reverts the fix in the build (slot back +
  tap as the WeakKeyDictionary key) and turns R6 red. Contract path stays green.
- Show every new/changed row red on the sketch for its own reason (actually run it from the hub checkout with
  `uv run --frozen pytest ...` and save with the cell's exact command; see Q2 below), quote the failure text verbatim
  in the cell.

## Q2 (pre-check, verbatim)
"probe cells use `{PROBE}` / `{PRUNS}` / `{TAP}` macros, which only the unit's own redruns.sh expands. The room's
precheck-redruns.py has no macro step, so its check may fail the probe rows on PATH."
The orchestrator ran it on the plan as committed: `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check
.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json` (from the hub checkout root) -> exit 1, 47 rows,
all `no saved file at {PRUNS}/...`. FIX: make every red-run cell literal (commands and paths, NO macros) in ALL row
tables (probe rows and build rows, HA-1 and HA-2) so the room's checker passes UNCHANGED (exit 0). Saved files must
have the header `$ <the cell's exact command>` and an `exit: N` trailer (the room's `save` format; the existing saved
files' headers already use the expanded probe command with the repo-relative task path; check each matches). `redruns.sh`
may keep its own helpers but must run exactly the cell's command (drop or neutralise the macro expansion; `selftest.sh`
must still exit 0, adjusting any planted macro case). Do the expansion with a script, not by hand, and verify with the
room's checker. Expansion grows the plan (~10 KB); that is accepted: do NOT trim other content to compensate.

## Q1 (low): labels' `selection` argument — ORCHESTRATOR PICK: ADD IT WITH A ROW
The argument `labels(selection)` receives (the kit's `SelectedContext`, the app's own holder) joins the channel entry
set: extend R6's entry set (or a new row, your call) with a walk of labels' arguments at call time (no discord object
reachable), with a sketch variant that passes something holding the tap state / kit (e.g. `labels_gets_kit`) red for
its own reason on the probe, saved; and the build row cell. State it in the channel list / clause table.

## Non-gating (pre-check, verbatim): "HA-2 doesn't name an in-place mutated handler (__code__/closure cell swap passes []); fresh= treats only True as fresh (1/"yes" return cached)"
ORCHESTRATOR PICKS: (a) name the in-place mutated handler (a registered function whose `__code__` / closure cells /
defaults are swapped in place keeps its identity, so the proof returns `[]`) in Out of model 10; (b) `fresh=`: NAME
it (Out of model 10): `registration_mismatches` never raises (the ask), so it does not refuse a non-bool; `fresh` is
read as `fresh is True`, any other value returns the kept result. No new row for these two.

## Scripts must, at your head, exit as before
`anchor-sweep.sh` (plan mode) exit 0 (update mandated lines / rows for the token change); `--build` still failing (by
design); `change-list.sh` exit 0; `selftest.sh` exit 0; `redruns.sh check '^P'` exit 0; plus NEW: the room's
`precheck-redruns.py check <PLAN> --json` exit 0. Replace `check-inputs.txt` with this head's outputs (all five).
Update the plan's totals (rows, MPs, guards, probe red runs, probe pass/fail counts), Sizing (changed lines, hours) and
the revision log (r6: B1, Q2, Q1, OOM10).

## Wording rule (S-489)
Phrase all security text as verification ("what can app code reach from the tap?"), never attack wording. Grep
everything you wrote for `bypass|rogue|hostile|attack|exploit|malicious|leak` (case-insensitive) and reword prose
hits; row ids / variant names avoid them too.

## Rules
Synthetic data only. No credentials, no network, no Discord. Modify nothing outside this task dir. Do not commit;
the orchestrator commits. Never stop to ask: decide. Return: a short summary (plan lines/bytes; each item -> plan
lines, rows, MP, plant, saved red-run file and its first failure line; the Q1 / OOM10 / fresh handling; all five
script exit codes and last lines; size/hours; any doubt).
