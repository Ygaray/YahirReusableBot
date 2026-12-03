VERDICT: PASSED (0 BLOCKER, 0 WARNING, 5 INFO)

# Plan check ic1: 261202-8y5-PLAN.md at r11 (cd5546d), item-check fold of e5edeab

Fresh checker, brief `CHECKER-BRIEF-IC.md`. Whole unit (HA-1 + HA-2) judged at r11; the five fold items checked against
the lead's ruling (`review-ic-r10/itemcheck-e5edeabb.md`). Diff checked: `git diff 3fc8e0b cd5546d` on the plan (21
hunks), `red-probes/tap_sketch.py`, `red-probes/test_ha1_probe.py`, `check-inputs.txt` and the re-saved runs. Commit
cd5546d touches only the task dir. Scratch work is under /tmp (`/tmp/ic1-*`, `/tmp/ic1_probe`).

## The five fold items

| # | item | result | evidence |
|---|---|---|---|
| 1 | 2-line fix | DONE | Sketch :403 `return str.__str__(type.__dict__["__name__"].__get__(cls))`; :386-387 `tb = None` right after `nxt = ... tb.tb_next`, before the walk. Plan: truth :34 (`_name_of` copies with `str.__str__`); Design :187-188 and :197-199; :205-206 (one recorded raise reaches no hub frame via `_detach`, MP46); Runtime guarantee step 3 :226; Task 2 checklist (`_detach` N-134, `_name_of` N-133); done list N-120..N-134; N-133/N-134 sed rows :991-992; Mandated lines :1029-1030 (equal to the sketch lines after indentation); T-HA1-07. Claims at :33, :34, :189-190 and :197 are kept as written, and they now hold (see model and probes below). |
| 2 | Plant A | DONE | R9 param `name-str-subclass` (`AppName(str)`: `__format__`, `__getitem__`, `__str__` and `__repr__` each record the exception they raise and re-raise it). Asserts no method ran, no walker hit and the exact text. Variant `name_uncopied`; PR9e; `runs/R9-name_uncopied.txt` is `1 failed, 6 passed` and fails only `[name_uncopied-name-str-subclass]`, on the row's own assertion (`R9: building the failure text ran a method of the app's class name: ['__format__', '__getitem__'] ...`). MP45 removes the copy; its own reason is the same text. |
| 3 | Plant B | DONE | R10 param `globals-check-records` (C1-01's `_NameKey` with `rec`; `__eq__` records the exception it raises). Variant `tb_kept`; PR10e; `runs/R10-tb_kept.txt` is `1 failed, 9 passed` and fails only `[tb_kept-globals-check-records]`, on the walker's assertion (`... f_locals[tb].tb_frame.f_locals[state].interaction -> FakeInteraction`). MP46 removes `tb = None`; its own reason is `f_locals\[tb\]\.tb_frame\.f_locals\[state\]`. |
| 4 | Out of model 3 | DONE | :778-779: "One raised from formatting (app code run while the hub formats an exception) is item 14; since r11 the hub formats no app value". This is one sentence plus a clause; it adds no rule. |
| 5 | Nit :637 | DONE | :642-644: "each row fails alone at run time (an import crash by design under the room's rule, not a collection error; the behavioural red is below)". |
| X | Nothing else | HOLDS | All 21 plan hunks belong to the fold or its bookkeeping: clause map, PC count 156, probe totals, anchors 141, Sizing, scripts line, revision log. One knock-on is the widened PR9c reason (IC1-02). No new rule, trigger or case list. No clause, row or MP was removed. |

## The lead's model on the r11 sketch

`python3 -I review-ic-r10/model/model.py /tmp/ic1-model/sk` (holding a copy of the r11 `tap_sketch.py`) exits 0, and
its output is byte-identical to `review-ic-r10/model/run-fix.txt` (`diff` is empty):
- Plant A (`name-str-subclass-format-records`): `app_ran=[] hits=[]`.
- `name-format-raises-BaseException`: a TapError, nothing escapes.
- Plant B (`globals-eq-records`): no `f_locals[tb]` hit. The only hit left is
  `recorded[0].__traceback__.tb_next.tb_frame.f_locals[frame].f_locals[kit]`, the model's stub artifact (Out of model 1), as
  run-fix.txt notes.

## Own probes from app-code position (real discord.py 2.7.1 harness)

Plant A was probed with `/tmp/ic1_probe/test_ic1.py`, which imports the probe module and uses `_armed` / `_tap` / `h.walk`.
The class `__name__` is a str subclass whose `__format__`, `__getitem__`, `__str__`, `__repr__`, `__len__`, `__add__`,
`__radd__`, `__mod__`, `__iter__`, `__hash__` and `__eq__` each record the exception they raise and re-raise it (as a
ValueError, or as a KeyboardInterrupt). There are three entry points: the ack's Discord call fails with it, on_tap raises
it, and labels raises it.
- On `contract`, all 6 cases have no method run, no walker hit and nothing escaping. The ack text is
  `TapContext.ack failed: AppNamed: synthetic`.
- On `name_uncopied`, the Discord-call cases are red: `__format__` and `__getitem__` run, giving `_attempt ... state` hits.
  With the BaseException form, a raw KeyboardInterrupt reaches app code. This reproduces item-check notes 1 and 2 at r10,
  and the fix closes both.

Plant B: `-k globals-check-records` gives `4 failed, 2 passed`. `contract` and `describe_unguarded` pass; `no_detach`,
`no_clear`, `walk_first` and `tb_kept` are red.

## Scripts (run at cd5546d, from the hub checkout)

| script | result |
|---|---|
| `anchor-sweep.sh` | exit 0: `# 141 sed rows, 0 failing; mode: plan`. N-133 and N-134 are `1 changed ok`. |
| `anchor-sweep.sh --build` | exit 1: `# 141 sed rows, 131 failing` (by design, as the plan states). |
| `change-list.sh` | exit 0: `# 14 files covered, 0 omission(s)` |
| `selftest.sh` | exit 0: `# selftest: every planted failure caught, every control clean` |
| `redruns.sh check '^P'` | exit 0: `# 63 red row(s), 6 guard row(s) selected, 0 failing` |
| `redruns.sh check` | exit 1: `# 149 red row(s), 10 guard row(s) selected, 90 failing` (build files are absent; 90 matches the 90 build rows). |
| `precheck-redruns.py check ... --json` | exit 0: `{"q2": [], "rows": 149, "build": 86}`. r10 had 145 / 84; the +4 / +2 are PR9e, PR10e, MP45 and MP46. Note 6's PR7 / PR7b / PH8b / PH9b false positive did not appear (IC1-04). |
| `boundary_probe.py` (the cell's `uv run --frozen python ...`) | exit 0: `# contract: 0 cell(s) not as the plan states: []` |

## Probe totals and re-runs

- Full probe file: `431` cases, `161 failed, 270 passed`. `-k contract`: `156 passed`. This equals the plan's r11 totals
  (:560) and PC (:633). No FAILED id contains `contract`.
- `wc -l`: tap_sketch.py 668 and test_ha1_probe.py 1324 (Sizing :1203-1204). There are 74 run files with 9,589 lines
  (:1206).
- I re-ran every saved file under `red-probes/runs/` (74 files, each by its `$` header) and compared them after
  normalising timings, timestamps and addresses, with uv's TLS warning line dropped:
  - 72 are identical.
  - J11-caller_thread.txt and frames-contract.txt differ only in thread ids and a task-name hash.
  - The quotes for PR9e, PR10e and PR9c equal the first `E` line of their saved files.

## Wording rule (S-489)

`grep -rniE 'bypass|rogue|hostile|attack|exploit|malicious|leak'` over the task dir has no hit in the planner's files:
the plan, the sketches, the probes, the runs, the scripts and check-inputs.txt. The only hits are in briefs and in the
lead's `review-ic-r10/model/model.py`.

## Items

### IC1-01 INFO: the plan grew about 4.4 KB against the ~2-3 KB aim
- Location: the whole plan.
- Evidence: `wc -c` is 192,688 at r10 and 197,068 at r11 (+4,380). All the growth is inside the 21 fold hunks; the long
  PR9e and PR10e quote cells account for most of it.
- Fix: none required. To trim, the PR9e quote could stop after the `name_ran` list. It must still equal the first `E`
  line, so the test message would have to change too. Not worth a revision.

### IC1-02 INFO: PR9c's reason was widened (a knock-on of the fold)
- Location: PR9c :596.
- Evidence: the `describe_str` variant formats `type(exc).__name__` directly, so it is also red on `name-str-subclass`
  (`runs/R9-describe_str.txt`: `2 failed`, the second for the class-name reason). PR9c therefore carries both patterns.
  The revision log names it ("PR9c reason widened"). PR9c's own case (`exception-str-raises`) is still red for its own
  reason, and MP17 is unaffected (it is narrowed to `R9[exception-str-raises]`).
- Fix: none.

### IC1-03 INFO: PLAN-CHECK-c2 items, where they stand
- C2-01 (the scope of the Runtime guarantee against Out of model 14) is closed. The fold makes the claims true instead
  of scoping them.
- C2-02 (N-70's description keeps the r9-order wording, :935 "clears the finished hub frames, cuts the three links") is
  unchanged and still non-gating. It is outside this fold.
- C2-03 (size) recurs as IC1-01.
- Fix: optionally, N-70's description could read "cuts the three links, then clears the finished hub frames" in a later
  revision.

### IC1-04 INFO: the precheck false positive from note 6 did not occur
- Evidence: `python3 /home/user/yahir-rig/docs/triage/precheck-redruns.py check .planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md --json`
  exits 0 with `{"q2": [], "rows": 149, "build": 86}`. PR7, PR7b, PH8b and PH9b are not reported. The plan's "precheck 0"
  (:1219-1220) is true at this head.
- Fix: none.

### IC1-05 INFO: item-check note 7 is left as ruled
- Location: proof_sketch.py :67-72, :184, :195.
- Evidence: HA-2's `_type_name` still returns type's getter value uncopied, as the brief allows (non-gating, not in the
  ruling). `registration_proof`'s `try` makes it fail closed.
- Fix: none for this unit. A later HA-2 touch could reuse the `str.__str__` copy for consistency.
