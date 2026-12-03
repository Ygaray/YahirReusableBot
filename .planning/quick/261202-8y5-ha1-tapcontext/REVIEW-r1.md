# Host plan-review round 1 over the r8 seal (head_sha 4b7256e), lead-approved fold r9 (orchestrator copy)

Verdicts copied verbatim from the scheduled-step prompt. `:N` are plan lines at 4b7256e. Lead ruling for claude F1:
D-2834 (Q-752 = 1, Yahir). Lead-approved handling for the rest: clusters B-F (see "How to take each" at the end).

## Ruling for claimed blocker F1 (D-2834, Q-752 = 1, Yahir; the lead's words)
"A: _detach(exc) first, then the message text under its own try/except Exception with a fixed fallback
'TapContext.<op> failed: <Name>'; drop the 'cannot raise' claims; rows R10 int-arg-over-limit + an R9 _describe case +
a saved red variant + an MP removing the guard. B-F as triaged."
Shape (narrow by construction): in `_attempt`'s except block call `_detach(exc)` FIRST; then build the TapError text
under its own `try/except Exception` with a fixed fallback `TapContext.<op> failed: <Name>`, so nothing past the TapError
boundary raises anything but the one TapError, whatever the app-controlled value. This is a runtime guarantee, not one
more listed case: say so in the Design and check every other hub step after the boundary for the same shape (list
them: each one either already under the guard or brought under it). Rows: R10 param `int-arg-over-limit`
(LookupError(10**5000)), an R9 case calling `_describe` directly, a sketch variant saved red, and an MP that removes the
guard. Correct the plan's ":33, :185-189, :328, :496 and N-65" text that claims `_describe` cannot raise.

## CODEX RV-003427 (PASS)
REVIEW: PASS

No reviewed-head file was unread. Unread because absent from this checkout: the post-head b3 PASS/seal commit. Unrun: fresh pytest probes, frames probe, and sweep probe because `.venv/bin/python` targets an inaccessible interpreter; the external room precheck was also unavailable. The saved-run checker passed 53 red/6 guard rows; selftest, change-list, and all 131 plan anchors passed.

1. **MINOR** [in-model] [follow-up] — The claimed failure matrix omits several promised paths

The plan says every failure line is covered, including `_bindable` refusal and `NotFound` from ephemeral replies ([plan:221](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:221), [plan:227](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:227), [plan:230](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:230)). But `CASES` has only HTTP failures for `send_message`/`followup.send`, no forced `_bindable` failure, and no refusal case for `disabled` ([test_ha1_probe.py:97](.planning/quick/261202-8y5-ha1-tapcontext/red-probes/test_ha1_probe.py:97), [test_ha1_probe.py:109](.planning/quick/261202-8y5-ha1-tapcontext/red-probes/test_ha1_probe.py:109)). The generic `_attempt` design appears to preserve the claim, but these are unpinned mutants. Add red-first cases for each omitted failure class and S7–S9 bind refusals.

2. **MINOR** [in-model] [follow-up] — Most Task 1 RED rows fail at import, not on their own behavioral assertion

Task 1 deliberately imports each missing module inside the test and expects `ModuleNotFoundError` ([plan:486](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:486), [plan:623](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:623)). Consequently R1–R10, H1–H12, and J1–J13 all share an import reason rather than reaching the assertion for their stated claim ([plan:632](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:632)). The later mutation proofs provide behavioral sensitivity, but the initial RED stage does not meet this review’s “own assertion” criterion. Introduce an importable skeletal implementation before saving the behavioral RED runs, or otherwise make each initial row reach its claim-specific assertion.

3. **MINOR** [in-model] [follow-up] — The 2,210-line estimate excludes tracked red-run evidence

Tasks 1 and 2 explicitly commit dozens of `red-runs/*.txt` artifacts ([plan:484](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:484), [plan:494](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:494)), while the sizing section counts only implementation/tests/docs and calls the total “about 2210 lines” ([plan:1145](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:1145)). The existing 61 probe-run files already contain 5,979 lines, and the plan calls for 77 build rows ([plan:1142](.planning/quick/261202-8y5-ha1-tapcontext/261202-8y5-PLAN.md:1142)). Label 2,210 as product/test/docs lines and separately estimate evidence artifacts, or gate the final estimate with `git diff --numstat`.

REVIEW: PASS

## CLAUDE RV-003429 (FAIL)
REVIEW: FAIL

One gap breaks the tap-path promise. If a kit input raises an exception whose argument is a very large int, `_describe` itself raises, inside `_attempt`'s except block and before `_detach` runs. App code then gets a `ValueError` instead of a `TapError`, and that traceback reaches the interaction. The fix is local. The rest of the design checks out against discord.py 2.7.1:

- **Gate:** discord.py dispatches a tap to `item.view` (`ui/view.py:1079-1083`) and runs that view's `interaction_check` before the callback (`:587-598`). That is the same view `_kit_of(self.view)` reads.
- **Bind sites:** S7-S9 bind `_bindable(clone, state.kit)`, and the three keys match v2's `file:function:callee` derivation in sorted order, so the pinned list grows to 9 consistently.
- **Walker:** it is complete for the channels it claims.
- **Tap state:** the token-keyed state closes the r5-r8 routes into the tap's private state.
- **HA-2:** the record's timing, the two-way `_diff` by name and identity, `_allowed`, the loop hop and the fail-closed branches all hold against the J rows.

**What I read:**
- the r8 plan in full;
- `tap_sketch.py`, `proof_sketch.py`, `ha1_harness.py`, `test_ha1_probe.py`, `test_ha2_probe.py` and the head of `sweep_probe.py`;
- `check-inputs.txt`, `hub-ask-HA-2.md`, PLAN-CHECK b1 and b2 (and b3 at 6f48ae3), and the step report's r7 section;
- v2's bind-site derivation and Mandated block;
- the base `gateway.py`, `panelkit.py` and `selection.py`;
- the discord.py 2.7.1 code the plan cites.

**Not read (so not judged):** the four scripts' source, `frames_probe.py`, `expand-cells.py`, the individual saved run files (taken as the plan quotes them), the BRIEF and CHECKER-BRIEF files, and PLAN-CHECK r1-r3 and f1-f2.

**Not run (read-only lane):** every probe, the four scripts, the room checker and any Python. Findings 1 and 4 say what a run would show.

1. **MAJOR** [in-model] [blocks] — `_describe` can raise, so a kit input's exception leaves `_attempt` as a non-TapError before `_detach` runs
Worst case: breaking the unit's main promise: a kit input raises `LookupError(10**5000)` during `tap.ack(...)`, and on_tap catches a `ValueError` whose traceback holds `_attempt`'s `state` (interaction, kit, clone).
Harm: a kit input raises an exception carrying an exact int of more than 4,300 digits while a tap renders its clone. The kit inputs are the registry, `command_names`, the label/emoji/row maps and other contributors (T-HA1-07, `261202-8y5-PLAN.md:1128`; R10's actor). `_describe` lets exact ints through and calls `BaseException.__str__`, i.e. `str(args[0])`. CPython 3.11+ refuses int-to-str conversion beyond 4,300 digits with `ValueError`. That happens inside `_attempt`'s except block, before `_detach` (`tap_sketch.py:281-287`, `:336-346`), and nothing above catches it.
Impact: the app receives a `ValueError`, not a `TapError`. Its traceback holds `_attempt`'s frame (`state`) and `_describe`'s frame (`exc`). Its `__context__`, and any copy the input recorded, still has the uncleared `_op_ack` / `_render` / `build_render_view` frames. That reopens exactly what R2, R3, R5 and R10 pin.
- **Where the plan claims otherwise:** the Design says `_describe` "cannot raise" (`261202-8y5-PLAN.md:185-189`). Task 2 mandates "`_detach(exc)` after `_describe`" (`:496`; key link `:50`). The truth at `:33` lists "an exception from a kit input during the clone build" as a `TapError` case.
- **What a run would show:** change R10's `boom()` (`test_ha1_probe.py:431-437`) to `LookupError(10**5000)` on the `contract` sketch. Expect `caught == ["ValueError: Exceeds the limit (4300 digits) ..."]` and a walker hit `recorded[0].__traceback__.tb_frame.f_locals[state].interaction -> FakeInteraction`, like PR10, plus PR10b's `above` hit.
- **Why nothing catches it today:** R9 `exception-str-raises` and MP17 cover an app `__str__`, which `_describe` never calls. The b1-b3 sweeps exercise the TapContext object, not kit-input exceptions.
- **Fix (a runtime guarantee per dev-policy rule 2, not another listed case):**
  - In `_attempt`'s except block, call `_detach(exc)` first.
  - Then build the text under its own `try/except Exception`, falling back to `TapContext.<op> failed: <Name>`. A huge multi-arg `str` repr ending in `MemoryError` is covered by the same guard.
  - Add R10 param `int-arg-over-limit`, an R9 case calling `_describe` directly, a sketch variant saved red, and an MP that removes the guard.
  - Update `:33`, `:185-189`, `:328`, `:496` and N-65's note.
- **Repeat class:** this is the third round that found a tap-path step raising past the `TapError` boundary on an app-controlled value (B1F-01 at b1, B2-01 at b2, now this one). Per D-2292 the lead raises the narrow call before another round; the single catch-all above is that narrow shape.

2. **MINOR** [in-model] [follow-up] — No row pins that a refused setup_hook keeps nothing
The plan claims `_keep_proof` runs after v2's refusals and that "nothing is kept" when setup is refused (`:415-416`, `:443`). N-95 (`:923`, Mandated `:1083`) pins only the line's text, not its position. On a successful setup the kept result is `[]` whether `_keep_proof` comes first or last, so J1 (`:682`; `test_ha2_probe.py:148-157`), J4 and J10 can't tell the two placements apart. If it were misplaced, a refused setup would report `[]` instead of None. That is fail-safe, because the bot thread is dead. Fix: a J1 case `refused-setup` (a stopped kit or a plain View: both calls return None), plus an MP that moves `_keep_proof` to the first line of setup_hook.

3. **MINOR** [in-model] [follow-up] — `finish(view="clone")` after `finish(view=None)` rebinds the slot-less clone
`:103` and `:222` say `view="clone"` rebinds the ack's clone. `_op_finish` (`tap_sketch.py:398-410`) stores every clone it binds in `state.clone`, the `"none"`-mode clone included. So ack → finish(None) → finish("clone") rebinds the clone with no slot buttons. It is still the kit's own clone through `_bindable`, so the gate is unaffected. Fix: set `state.clone` only on ack and on `"clone"`, or document "the last bound clone"; add H2 case `after-finish-none`.

4. **MINOR** [threat-model-gap] [follow-up] — HA-2's "the base property, so no item subclass runs" is overstated
`Item.view` is `return self._view` (`ui/item.py:177-179`), so an Item subclass that defines `_view` or `__getattribute__` runs inside the proof. If that subclass also overrides `view`, the proof sees the kit (`proof_sketch.py:181-186`) while `dispatch_view` calls `item.view` (`ui/view.py:1079-1083`) and sends taps to an ungated view. The result is `[]` with an extra registration. This needs a deliberately misleading discord class filed into the store. Neither the ask (`hub-ask-HA-2.md:9-11`) nor Out of model 9 (`:751-753`) places that case. Fix: narrow the claim at `:396` and name such classes in Out of model 9. Alternatively, report any item whose class defines `view`, `_view` or `__getattribute__` outside discord.py.

5. **MINOR** [in-model] [follow-up] — Several stated refusals have no row
`_plain`'s rules (`:107-117`) promise refusal texts, but only the `view` refusal (H4, `:645`) and the reply-order refusal (H11) have their text pinned. R9 (`:640`) checks embed, content and text by type only. These have no case at all:
- `disabled` that is not an exact bool;
- an embed with a non-str key;
- an embed value outside the plain JSON types;
- embed depth 33.

The callback's early return when `interaction.message is None` or there is no user (`:145`) also has no row; it is the basis of "message_id is never None" (`:101`). Fix: one H4-style case per rule (text prefix and `calls == []`), plus a row for the two early returns.

6. **MINOR** [in-model] [follow-up] — The size is understated by about 15%
Most of the test code is moved from the probes, so the line counts follow from the files:

| file | plan says | source moved | likely |
|---|---|---|---|
| `tests/test_tap_context.py` | ~1,100 | `ha1_harness.py` (322) + `test_ha1_probe.py` (1,110), about 90 variant-only lines | ~1,340 |
| `tests/test_registration_proof.py` | 330 | `test_ha2_probe.py` (410) | ~380 |
| `slots.py` | 400 | `tap_sketch.py` (581), about 130 variant-only lines | ~450 |
| `registration.py` | 200 | `proof_sketch.py` (297), less wrapper, stand-in and variants | ~240 |

That puts the unit at about 2,500-2,600 changed lines, not 2,210 (`:1145-1152`). HA-1's Task 1 also saves 30 runs, not 28 (`:1149`). The unit is already hard, so no split follows; correct the numbers and hours.

7. **INFO** [in-model] [follow-up] — "Every failure is one TapError" doesn't cover call-signature errors
`ack` and `finish` take keyword-only parameters with no defaults (N-4, N-5). So `tap.ack(embed=e, content=c)` raises Python's `TypeError` in the app's own frame: no hub frame and no discord object, but not a `TapError`. Truth `:33` and the CHANGELOG bullet (`:783`) read as covering it. Suggest "every failure of a call that matches the signature".

REVIEW: FAIL

## How to take each (lead-approved clusters B-F)
- codex F1 + claude F5: one red-first case per missing failure/refusal (forced `_bindable` refusal at S7, S8, S9;
  NotFound on the ephemeral reply; `disabled` not an exact bool; embed non-str key; embed value outside plain JSON;
  embed depth 33; the early return when message or user is None), each with its text prefix and `calls == []`.
- claude F7: reword ":33" and the CHANGELOG bullet to "every failure of a call that matches the signature".
- codex F2 (triager's ruling): state which Task 1 rows get a behavioural red (sketch variants / MPs) and say so in the
  Rows table, so no row's only red is ModuleNotFoundError. An importable skeleton before the behavioural red saves is
  allowed if simpler; then say how the skeleton is kept from passing any row.
- codex F3 + claude F6: re-derive the size from the moved files and count evidence files separately; fix the save
  count (30, not 28) and the hours.
- claude F2: J1 case `refused-setup` + an MP moving `_keep_proof` to setup_hook's first line.
- claude F4: narrow the ":396" claim and name such Item classes in Out of model 9 (or report them; pick one, say why).
- claude F3: set `state.clone` only on ack and on "clone" (or document "the last bound clone"); H2 case `after-finish-none`.
- Keep the plan at or under ~190 KB; trim only text this fold touches. Change nothing else.
