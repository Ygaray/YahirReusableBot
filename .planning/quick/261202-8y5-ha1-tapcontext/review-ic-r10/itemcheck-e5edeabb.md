# Item check: hub-ha1-ha2-tapcontext plan (unit 326) at e5edeabb, strict bar

Repo YahirReusableBot-cloud (the review lead's host checkout), task dir `.planning/quick/261202-8y5-ha1-tapcontext/`.
Head e5edeabb (r10 = 3fc8e0b, plus the c2 seal). Baselines: r1 triage (10 gates, `../r1/triage-plan-r1.md`) and
C1-01..04 (PLAN-CHECK-c1.md, ruled by D-2859). Static only: `git show/diff`. The models are in `model/`: a copy of
tap_sketch.py loaded under `python3 -I`, with stub `discord` / `panelkit` modules and nothing imported from the repo.
- `model/run-contract.txt`: the contract sketch.
- `model/run-fix.txt`: the same run with the 2-line fix in `model/fix-sketch.diff`.

## Overall: NOT CLEAR

The ten r1 gates and C1-01..04 are fixed as ruled. The seal matches. Every new r10 row is red for its own assertion
reason. The standing plant fails on two inputs, both of the F1 class (a value an input carries gets a hub reference
out to app code):
- **Plant A:** an exception class whose `__name__` is a str subclass makes `_describe` and `_fallback` run app methods.
  A recorded raise from those methods reaches `state.interaction` / `state.kit`. This also makes the plan's "runs no
  app method" claims false.
- **Plant B:** C1-01's own `_NameKey` input, with one extra line that records the exception its `__eq__` raises,
  reaches `state.interaction` through `_detach`'s `tb` local.

Under D-2292 this is the fifth door in the same class. Whether Out of model 14 already absorbs it is a ruling call,
not mine. The plan's text claims it either way, so it gates.

## Per-ref table

| ref | status | PLAN:line @e5edeabb | why |
|---|---|---|---|
| RV-003429/F1 | FIXED | :184-190, :219-224, R9 :657, R10 :658, PR9d :595, PR10c :600, MP34 :722 | `_detach` runs first, then `_describe` under a guard, then `_fallback`. Nothing about `_describe` still says it "cannot raise". In the model, `LookupError(10**5000)` gives `TapContext.ack failed: LookupError` with no walker hit. (Plant A is a separate retention hole; note 1.) |
| RV-003429/F2 | FIXED | J1 `refused-setup` :699, PJ1b :606, MP35 :723 | as ruled |
| RV-003429/F3 | FIXED | :103, N-129 :978, H2 `after-finish-none` :660, PH2b :579, MP36 :724 | `state.clone` is set only for "clone" |
| RV-003429/F4 | FIXED | :406, Out of model 9 :785-788, N-82 :944 | the claim is narrowed and the item classes are named |
| RV-003429/F5 | FIXED | H4 `CASES` 20 :662, PH4b :582, H8 :666 + PH8b :587, MP37-MP42 :725-730, N-130 :979 | one row per `_plain` refusal, plus the early return |
| RV-003427/F1 | FIXED | same as F5 (`bindrefused`, `deleted`, `ack_disabled` cases in `CASES`) | one fix with F5 |
| RV-003429/F6 | FIXED | Sizing :1185-1196 | re-derived for r10 (658 / 1,274 / 301 / 432; 88 files); c2 measured it |
| RV-003427/F3 | FIXED | :1192-1194 | the evidence lines are counted separately |
| RV-003427/F2 | FIXED | :637-645 | the rows with a behavioural red are listed (sketch runs and MPs; no MP for H1, H3, H6, J3, J4, J7, J9, J10, J13). Nit, non-gating: :637-638 still calls the ModuleNotFoundError "the row's own" failure (note 5) |
| RV-003429/F7 | FIXED | :33, :105, :816 / N-36 :892, CHANGELOG :1063 | "for a call that matches the signature" |
| C1-01 | FIXED | :195-201, N-131 :980, Mandated :1016, R10 `globals-check-raises` :658, PR10d :601, MP44 :732, T-HA1-07 :1178; sketch :372-388 | the links are cut first and the walk runs in its own `try`. The input exactly as c1 gave it has no hit in my model. The same input with one recording line does (plant B) |
| C1-02 | FIXED | :221-224 | lists the steps, their guards and the cells (1-10, 2b, 4b) |
| C1-03 | FIXED | :1213-1219 | 35ed215 added; the r9 and r10 entries point to REVIEW-r1.md / PLAN-CHECK-c1.md |
| C1-04 | FIXED | :105 (`<Name>` cut at 100, bare fallback), :188, N-132 :981, Mandated :1017; cell 2b | the slice comes before the join; the bare fallback text has no run (MemoryError only, acceptable) |

## Plants table

| plant | input | result on the contract sketch (model) | verdict |
|---|---|---|---|
| `__str__` / `__repr__` / `__format__` raise (class and args) | `E4(BadS, BadO)`, where E4 overrides `__str__`, `__repr__`, `__getattr__`, `__getattribute__` | `TapContext.ack failed: E4`, no app method ran, 0 hits | holds |
| >4300-digit int | `LookupError(10**5000)`, recorded | fallback text, 0 hits | holds |
| str subclass with raising methods, as an arg | `BadS("a")` in args | no detail (only exact str/int count), no method ran | holds |
| **str subclass as the class `__name__`** | `E1.__name__ = NameStr("E1")`; `__format__` raises and records its exception | `_name_of` returns the NameStr. `_describe` runs `__format__`; `_fallback` runs `__getitem__`. Hits: `recorded[0].__traceback__.tb_frame.f_locals[state].interaction -> FakeInteraction` and `.kit -> PanelKit` | **FAILS** [blocks], note 1 |
| same, `__format__` raises a BaseException | KeyboardInterrupt from `__format__` | escapes `_attempt` raw to the app, carrying hub frames | **FAILS** (no Out of model 3 entry covers formatting), note 2 |
| exception holds state in `__cause__` / `__context__`; weakref callback | `E6 from ValueError`, plus `weakref.ref(e, cb)` | links cut, 0 hits; the callback gets only the ref | holds |
| raising `__getattr__` / metaclass `__getattribute__` | E4, `Meta` | never run (BaseException and type descriptors) | holds |
| **frame-check `__eq__` records its own raise** | C1-01's `_NameKey` plus `rec.append(e)` | `recorded[0].__traceback__.tb_frame.f_locals[tb].tb_frame.f_locals[state].interaction -> FakeInteraction` (`_detach`'s saved `tb` holds tb[0] = `_attempt`'s frame) | **FAILS** [blocks], note 1 |

The model's second hit for B (`f_locals[frame].f_locals[kit]`) is an artifact: my stub op hands the kit to the app
callable (Out of model 1). The tested fix (`fix-sketch.diff`) clears every real hit:
- `_name_of` returns `str.__str__(name)`, an exact copy, so no app method runs.
- `_detach` sets `tb = None` right after reading `tb.tb_next`.

## New rows: red at base for their own reason?

| row | saved run | result |
|---|---|---|
| PR10d (`walk_first`) | runs/R10-walk_first.txt | exit 1, `1 failed, 8 passed`; only `[walk_first-globals-check-raises]`, an AssertionError (R10 walker hits). Own reason, not a crash |
| R10 `globals-check-raises` in PR10 / PR10b | R10-no_detach.txt, R10-no_clear.txt | 8 failed each, including the new param, all AssertionError |
| R10 build cell (Task 1) | none yet (build) | reason `No module named ...slots`: an import crash by design. Its behavioural red is PR10d (as :643 rules) |
| MP44 | build, not run | edit "one `try`, walk then cut", reason `kit -> PanelKit\x27\]`. The sketch twin is PR10d, which is red by assertion |
| cell 4b | runs/boundary-walk_first.txt | exit 1, `BAD detach-frame-check-raises ... links left=[...]`: the script's own check, not a crash |
| cell 2b (C1-04 slice) | runs/boundary-describe_unsliced.txt | exit 1, `BAD describe-long-detail ... peak under 1 MB=False`: own check. Cell 3 pins the 100 cut |
| PC | runs/contract.txt | `154 passed`, exit 0 |

## Seal

`.gsd-stage-plan.done.json` has sha256 `c204393f93cb…6edece`, and `git show e5edeabb:<plan> | sha256sum` gives the same
value: they match. `head_sha` 3fc8e0b is the plan commit, and the plan is unchanged at e5edeabb (that commit only
adds docs).

## Notes

1. **[blocks] F1 class, fifth door: plants A and B.**
   - **The claims they falsify:**
     - truth :34 "`_describe` runs no app method";
     - :186-190 "no metaclass attribute runs ... so it runs no method of an app object";
     - :196 "(no app method runs)";
     - N-65 :921;
     - :33 and :219 "whatever the app's value";
     - T-HA1-07.
   - **Plant A mechanism:** `type.__name__` accepts a str subclass and keeps it, so `type.__dict__["__name__"].__get__`
     returns the app object. The f-string in `_describe` then runs its `__format__`. The exception it raises is caught
     by `_attempt`'s guard, so its traceback starts at `_attempt`'s frame, which holds `state`.
   - **Plant B mechanism:** the cut-first fix leaves `tb` (head = `_attempt`'s frame) as a live local of `_detach`
     while the app's `__eq__` runs.
   - **Fix (tested in the model, 2 lines):** `str.__str__(...)` in `_name_of`, and `tb = None` before the walk. Then:
     an R9 param `name-str-subclass`, an R10 param `globals-check-records`, sketch variants saved red, MPs, and an
     anchor update.
   - **Ruling needed:** Out of model 14 ("deliberately written against the boundary") could be read to cover both,
     but it equally covers C1-01's input, which was gated. Per D-2292 this needs a narrow / split / redesign call
     before r2. My recommendation is NARROW: make the two fixes and keep the claims.
2. **[blocks] BaseException from app formatting.** With plant A, a KeyboardInterrupt raised in `__format__` leaves
   `_attempt` raw, carrying hub frames. Out of model 3 names only on_tap, a kit input and the Discord call. Either
   name formatting there, or close the hole: the fix in note 1 removes the app call, and the model confirms it.
3. **[blocks] Out of model 14's wording.** The item itself is worded as a non-gating known limit. It adds no rule or
   trigger, and it sits under "none is claimed" (:743), so the item alone widens nothing. But it has no boundary, and
   truths :33 / :34 and :219 still claim "whatever the app's value" and "runs no app method" (c2's C2-01 INFO). Taken
   together, the plan claims more than it covers. Strict bar: scope the three sentences ("in model; Out of model 14")
   or make them true (note 1).
4. **No design change beyond D-2834 / D-2859.** The r9→r10 plan diff (33 hunks of lines) is only the fold: cut-first,
   R10 param, PR10d, MP44, cells 2b/4b, Out of model 14, C1-02/03/04, counts and Sizing. c1 and c2 found no hunk
   outside the fold.
5. (non-gating) :637-638 still says the Task 1 ModuleNotFoundError is "the row's own, not a collection error". Under
   the room's rule it is a crash. :643-645 names where the behavioural red lives, so this is a wording nit.
6. (non-gating, tooling) **The current precheck no longer exits 0.** I ran the room's current
   `precheck-redruns.py` (master, with T-6620 70eede1d) on a git-archive copy of e5edeabb. It exits 1 on four older
   rows: PR7, PR7b, PH8b and PH9b, reported as "a crash (ValueError/RuntimeError/AttributeError in a test)". Each is
   an AssertionError in the test. The tracebacks the precheck reads are in "Captured stdout call" (discord's on_error
   backstop log). That is a false positive in T-6620's `body_crash`: its bare-traceback scan does not skip captured
   output. The plan's "precheck 0" (:1209) was true for the older precheck. None of the four is an r10 row.
7. (non-gating) The HA-2 proof formats `_type_name(...)` in f-strings (proof_sketch.py :184, :195), so plant A's
   `__format__` runs there too. `registration_proof`'s `try` catches it and fails closed, which the HA-2 claims
   allow. The tap-path fix in note 1 (an exact-str `_name_of`) should be reused there for consistency.
