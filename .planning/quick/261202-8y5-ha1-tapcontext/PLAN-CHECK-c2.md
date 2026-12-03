VERDICT: PASSED (0 BLOCKER, 0 WARNING, 3 INFO)

# Plan check c2: quick 261202-8y5 (HA-1 + HA-2) at r10 (commit 3fc8e0b), C1 fold (D-2859)

Fresh checker, brief `CHECKER-BRIEF-C1.md`. Subject: the committed files at 3fc8e0b (`git diff --quiet HEAD --
.planning` is clean; the only untracked file is the orchestrator's `.gsd-stage-plan.open.json`). I read the r10 diff
in full: `git diff ecb2169 3fc8e0b -- <task dir>` (58 files; plan +49/-33 lines). Scratch work is under /tmp only
(`/tmp/c2root`, `/tmp/c2probe`, `/tmp/c2_*.out`). Nothing in the repo was edited except this file.

## Summary

The fold is in exactly as ruled.
- **C1-01.** The contract sketch's `_detach` reads `tb` and cuts the three links in their own step. It then walks the
  saved `tb` under a separate `try`. The plan's Design, Task 2 checklist, N-131, Mandated line, R10 param, PR10d,
  MP44, boundary cell 4b and T-HA1-07 all say so.
- **Out of model 14** records deliberately written app code once, as a non-gating known limit. The fold adds no rule,
  trigger or list of cases.
- **C1-02, C1-03 and C1-04** are closed.

I probed the contract sketch from app-code position with c1's input: one TapError, links cut, no walker hit. The
r9-order variant is red for its own reason. Every script exits as required. All 67 probe rows re-run to their saved
failure lines. The plan's totals match the measured ones. No hunk of the plan diff falls outside the fold.

## Items

### C2-01 INFO: the Runtime guarantee sentence does not name its scope next to Out of model 14

- **Location:** Design :218-219 says "Past the boundary nothing raises into app code but the one TapError, whatever the
  app's value". Out of model 14 (:798-799) now excludes app code deliberately written against the boundary.
- **Evidence:** the out-of-model header (:743, "none is claimed") already scopes every claim, so the plan is
  consistent as written. A reader of the guarantee sentence alone does not see the limit.
- **Fix (optional):** append "(in model; Out of model 14)" to that sentence.

### C2-02 INFO: N-70's description keeps the r9 order wording

- **Location:** N-70 (:926) reads "clears the finished hub frames, cuts the three links (R2-01)".
- **Evidence:** the Design (:187-197), N-131 (:980, "walk after the cut"), Task 2's checklist and the sketch all give
  the r10 order. The sed anchor (`def _detach(...)`) is unaffected. `anchor-sweep.sh` gives N-70 ok.
- **Fix (optional):** reword it to "cuts the three links, then clears the finished hub frames (R2-01; r10 order)".

### C2-03 INFO: plan size is slightly over the fold brief's aim

- **Evidence:** `wc -c` gives 192,688 bytes, 688 over the "~192,000" aim. All growth is in fold hunks, and no text
  outside the fold was condensed (C1-03's concern).
- **Fix:** none needed. If a later fold needs room, trim only within that fold's text.

## Brief checklist

### 1. C1-01 (cut first): held

**Plan text**
- Design :187-197: `_detach` "reads `tb`, then sets `__traceback__`, `__cause__` and `__context__` to None through
  `BaseException`'s descriptors ..., in their own step BEFORE any frame check (r10, C1-01); then, under a separate
  `try`, it walks the saved `tb`". It continues: "A frame check that raises ... only ends the walk: the links are cut
  and the hub frames above already cleared. `_detach` never raises an Exception."
- Runtime guarantee steps line (:221-224): "`_detach`, cut first (4, 4b)".
- Task 2 checklist: "`_detach` (N-70, N-131: cut, then walk in its own `try`; never raises)".
- N-131 and its Mandated line `    except Exception:  # a raising frame check ends the walk (r10)`.
- T-HA1-07 adds "links cut first (r10)" and MP44.

**Sketch.** `tap_sketch.py` `_detach` contract path:
- first `try`: get `tb`, then the three `__set__` calls, with `except Exception: return`;
- second `try`: the walk, with `except Exception:  # a raising frame check ends the walk (r10)`.

The `walk_first` variant restores the r9 single `try`.

**Probe from app-code position (c1's input).** `/tmp/c2probe/probe_detach.py`:
- the kit's `registry.by_name` is a function built with `types.FunctionType` over a globals dict holding a key with
  `hash("__name__")` and a raising `__eq__`;
- the input records its `LookupError` (with an app-set `__cause__` and `__context__`) and re-raises during `tap.ack`.

```
$ uv run --frozen python -I /tmp/c2probe/probe_detach.py contract
caught: ['TapError: TapContext.ack failed: LookupError: synthetic kit input failure']
frame check ran: True
links: [('__traceback__', True), ('__cause__', True), ('__context__', True)]
walker hits: []
$ uv run --frozen python -I /tmp/c2probe/probe_detach.py walk_first
caught: [...same...]
frame check ran: True
links: [('__traceback__', False), ('__cause__', False), ('__context__', False)]
walker hits: ['recorded[0].__traceback__.tb_frame.f_locals[state].interaction -> FakeInteraction', 'recorded[0].__traceback__.tb_frame.f_locals[state].kit -> PanelKit']
```

**R10 param.** `globals-check-raises` is in R10's param list. The contract case asserts `eq_ran`, so the case
provably reaches the raising frame check.

**PR10d.** The r9-order variant is saved red for its own reason. `runs/R10-walk_first.txt` gives
`1 failed, 8 passed`. Only `[walk_first-globals-check-raises]` fails, and its first `E` line is the R10 walker text
quoted in the row. A re-run into /tmp gives identical `E`, `FAILED` and summary lines.

**MP44.** It restores the single `try`, with its own reason pattern `kit -> PanelKit\x27\]`. The pattern matches only
the two-hit list (PR10's `no_detach` list goes on past `kit`).

**Boundary cell 4b** (`detach-frame-check-raises`):
- ok on contract;
- `boundary_probe.py walk_first` exits 1 with `BAD  detach-frame-check-raises`, identical to the saved
  `runs/boundary-walk_first.txt`.

### 2. Known limit: held

`grep -n -i deliberately` gives one hit, Out of model 14 (:798): "App code deliberately written against the boundary:
a known limit, outside the threat model, not gating." The fold adds no per-step rule, no trigger and no list of
further cases. Per D-2859, no finding here is a further instance of deliberately written app code.

### 3. C1-02: held

One Design line (:221-224) lists every step past the boundary with its guard and boundary cell, including
"`_detach`, cut first (4, 4b)", and states "No guard row".

### 4. C1-03: held

- The r4 pointer reads "r4 HA-2 fold 35ed215".
- The r9 entry reads "detail: REVIEW-r1.md + this log".
- The r10 entry reads "detail: PLAN-CHECK-c1.md + this log". Both files exist.

### 5. C1-04: held

- The text-format row (:105) states the fallback as "`TapContext.<op> failed: <Name>`, `<Name>` cut at 100, or bare
  `TapContext.<op> failed`".
- `_describe` in the plan (:188-189) and in the sketch uses `BaseException.__str__(exc)[:300]` before the join. The
  final `[:300]` is kept, so the text is the same.
- What pins it:
  - N-132 (the sliced line);
  - boundary cell 2b (text equality for a 10,000,000-character arg and for two args, plus peak memory under 1 MB);
  - `describe_unsliced` turns cell 2b BAD (exit 1, identical to the saved `runs/boundary-describe_unsliced.txt`);
  - the existing R9 and R10 text assertions pin the final text.

### X. Nothing else changed: held

Every plan hunk is a fold item, its count or Sizing, or the revision log.

| Measure | Plan says | Measured |
|---|---|---|
| Probe file | 404 cases, 155 failed, 249 passed | `155 failed, 249 passed` |
| `-k contract` | 154 | `154 passed` |
| Delta from r9 | 9 `walk_first` cases + 4 new-param cases = +13; failures +3 | +3 failures: `no_detach`, `no_clear` and `walk_first` on `globals-check-raises` |
| HA-1 red runs | 41 | 61 red − 20 PJ = 41 |
| Unit rows | 88 rows (44 MPs): HA-1 25 + 1 + 38 + 4; HA-2 14 + 6 | 88 (68 + 20) |
| Anchors | 139: 10 kept + 10 v2 + 118 new + 1 replaced; 119 Mandated lines | 139 |
| Cases | 158 | 154 contract + S1, G1, G3, G4 |
| `tap_sketch.py` | 658 lines | 658 |
| `test_ha1_probe.py` | 1,274 lines | 1,274 |
| `runs/` | 72 files, 8,586 lines | 72 files, 8,586 lines |
| Hours | +0.25 h on Task 2 | — |

MP20 and MP21 keep their r9 param lists, which is correct: `globals-check-raises` needs MP44's mutation.

### S. Scripts (run from the hub checkout): held

- `anchor-sweep.sh`: exit 0, "139 sed rows, 0 failing".
- `--build`: exit 1, "139 sed rows, 129 failing" (by design).
- `change-list.sh`: exit 0, "14 files covered, 0 omission(s)".
- `selftest.sh`: exit 0, "every planted failure caught, every control clean".
- `redruns.sh check '^P'`: exit 0, "61 red row(s), 6 guard row(s) selected, 0 failing".
- `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .../261202-8y5-PLAN.md --json`: exit 0,
  `{"q2": [], "rows": 145, "build": 84}` (c1: 143 / 83; +PR10d, +MP44).
- `boundary_probe.py`: exit 0. Its output equals `runs/boundary-contract.txt` apart from timestamps, and includes
  `ok describe-long-detail` and `ok detach-frame-check-raises`.
- `frames_probe.py` and `sweep_probe.py`: exit 0. Their output equals the saved files apart from a random task name.
- All 67 probe rows re-saved with `ROOT=/tmp/c2root redruns.sh save <id> .`:
  - `check '^P'` on them exits 0;
  - every file's `E`, `FAILED`, summary and `exit:` lines equal the saved ones;
  - the one exception is J11, which differs only in thread ids (not touched in r10).

### W. Wording (S-489): held

`grep -rniE 'bypass|rogue|hostile|attack|exploit|malicious|leak'` over the task dir hits only the briefs, `BRIEF-*.md`
and the PLAN-CHECK files, which quote the rule. It finds nothing in the plan, the probes, the sketches, the scripts,
`runs/` or `check-inputs.txt`. Lines added in r10 outside those files also give no hit.
