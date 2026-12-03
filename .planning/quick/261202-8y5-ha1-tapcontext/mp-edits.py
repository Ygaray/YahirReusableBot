#!/usr/bin/env python3
"""Code r1 fold (D-2883): the mutation proofs MP1-MP50 as exact edits, so each MP run can be re-made line for line
(the build's INFO-1: the MP edits were not kept as diffs). MP9's row V41 runs tests/test_panel_view_sites.py, which
the fold does not change; it is re-made anyway because V41 scans slots.py, which the fold does change.

    python3 -I mp-edits.py MPn WORKTREE     apply MPn's edits to WORKTREE (each `old` must occur exactly once)
    python3 -I mp-edits.py --list           the MP ids this file holds

Each edit is (file, old, new) against the fold's fix head; the readings follow the plan's MP table and, where it
names one, the sketch variant in red-probes/tap_sketch.py / proof_sketch.py.
"""
import os
import re
import sys

S = "yahir_reusable_bot/discord/slots.py"
R = "yahir_reusable_bot/discord/registration.py"
G = "yahir_reusable_bot/discord/gateway.py"

ATTEMPT_TRY = '''    try:
        await _OPS[op](state, embed, content, flag)
    except Exception as exc:  # noqa: BLE001 - every failure becomes text
        _detach(exc)
'''
ATTEMPT_TRY_NO_DETACH = '''    try:
        await _OPS[op](state, embed, content, flag)
    except Exception as exc:  # noqa: BLE001 - every failure becomes text
'''
SURFACE_TAIL = '''    if text is None:
        text = await _attempt(tap, op, args)
    if text is not None:
        raise TapError(text) from None
    return None
'''
DETACH_BODY_START = '''    try:
        tb = BaseException.__traceback__.__get__(exc)  # pyright: ignore[reportOptionalMemberAccess, reportAttributeAccessIssue]
        BaseException.__traceback__.__set__(exc, None)'''
DETACH_END = '''    except Exception:  # a raising frame check ends the walk (r10)
        pass
'''


def detach_variant(body: str) -> tuple[str, str, str]:
    """Replace _detach's whole body (from its first `try` to its last `pass`) with `body` (regex edit)."""
    return (S, "RE:" + re.escape(DETACH_BODY_START) + r"[\s\S]*?" + re.escape(DETACH_END), body)


WALK_FIRST = '''    try:
        tb = BaseException.__traceback__.__get__(exc)
        nxt = None if tb is None else tb.tb_next
        while nxt is not None and _is_hub_frame(nxt.tb_frame):
            try:
                nxt.tb_frame.clear()
            except RuntimeError:
                pass
            nxt = nxt.tb_next
        BaseException.__traceback__.__set__(exc, None)
        BaseException.__cause__.__set__(exc, None)
        BaseException.__context__.__set__(exc, None)
    except Exception:  # noqa: BLE001
        pass
'''
CUT_AFTER = '''    try:
        tb = BaseException.__traceback__.__get__(exc)
        nxt = None if tb is None else tb.tb_next
        tb = None
        while nxt is not None and _is_hub_frame(nxt.tb_frame):
            try:
                nxt.tb_frame.clear()
            except RuntimeError:
                pass
            nxt = nxt.tb_next
    except Exception:  # noqa: BLE001
        pass
    try:
        BaseException.__traceback__.__set__(exc, None)
        BaseException.__cause__.__set__(exc, None)
        BaseException.__context__.__set__(exc, None)
    except Exception:  # noqa: BLE001
        pass
'''

EDITS: dict[str, list[tuple[str, str, str]]] = {
    "MP1": [  # the ops return the discord.py call's result; _attempt and _surface hand it back
        (S, '''    await state.interaction.response.edit_message(
        content=content,
        embed=_embed(embed),
        view=_bindable(clone, state.kit),  # S7 (ack)
    )
    state.clone = clone
    state.first = "edit"
''', '''    result = await state.interaction.response.edit_message(
        content=content,
        embed=_embed(embed),
        view=_bindable(clone, state.kit),  # S7 (ack)
    )
    state.clone = clone
    state.first = "edit"
    return result
'''),
        (S, '''    if interaction.response.is_done():
        await interaction.edit_original_response(''', '''    if interaction.response.is_done():
        return await interaction.edit_original_response('''),
        (S, '''        await interaction.followup.send(text, ephemeral=True)
        return
    await interaction.response.send_message(text, ephemeral=True)
    state.first = "reply"
''', '''        return await interaction.followup.send(text, ephemeral=True)
    result = await interaction.response.send_message(text, ephemeral=True)
    state.first = "reply"
    return result
'''),
        (S, '''        await _OPS[op](state, embed, content, flag)
    except Exception as exc:''', '''        result = await _OPS[op](state, embed, content, flag)
    except Exception as exc:'''),
        (S, '''        return text
    return None


def _order_refusal''', '''        return text
    return ("", result)


def _order_refusal'''),
        (S, SURFACE_TAIL, '''    result = None
    if text is None:
        text = await _attempt(tap, op, args)
        if type(text) is tuple:
            text, result = None, text[1]
    if text is not None:
        raise TapError(text) from None
    return result
'''),
    ],
    "MP2": [  # _attempt also returns the exception; _surface appends it to the TapError's args
        (S, '''            text = _fallback(op, exc)
        return text
''', '''            text = _fallback(op, exc)
        return (text, exc)
'''),
        (S, SURFACE_TAIL, '''    carried = None
    if text is None:
        text = await _attempt(tap, op, args)
        if type(text) is tuple:
            text, carried = text
    if text is not None:
        err = TapError(text)
        if carried is not None:
            err.args = (text, carried)
        raise err from None
    return None
'''),
    ],
    "MP3": [  # _surface awaits the op in its own try (no _attempt), raise ... from None
        (S, SURFACE_TAIL, '''    if text is None:
        try:
            await _OPS[op](_state_of(tap), *args)
        except Exception as exc:
            raise TapError(_describe(op, exc)) from None
    if text is not None:
        raise TapError(text) from None
    return None
'''),
    ],
    "MP4": [  # as MP3 but from exc
        (S, SURFACE_TAIL, '''    if text is None:
        try:
            await _OPS[op](_state_of(tap), *args)
        except Exception as exc:
            raise TapError(_describe(op, exc)) from exc
    if text is not None:
        raise TapError(text) from None
    return None
'''),
    ],
    "MP5": [  # _surface reads the tap's state into a local before it raises (sketch reach_frame)
        (S, '''    args, text = _plain(op, embed, content, flag)
    if text is None:
        text = _order_refusal(tap, op)''', '''    held = _state_of(tap)  # noqa: F841
    args, text = _plain(op, embed, content, flag)
    if text is None:
        text = _order_refusal(tap, op)'''),
    ],
    "MP6": [  # TapContext.__slots__ gains _interaction, set by _open_tap (sketch reach_attr)
        (S, '''    __slots__ = ("_user_id", "_message_id", "_token")''',
         '''    __slots__ = ("_user_id", "_message_id", "_token", "_interaction")'''),
        (S, '''    _TAP_STATE[tap._token] = _TapState(interaction, kit)
    return tap''', '''    _TAP_STATE[tap._token] = _TapState(interaction, kit)
    tap._interaction = interaction
    return tap'''),
    ],
    "MP7": [  # the callback awaits on_tap itself (sketch no_run_tap)
        (S, '''        tap = _open_tap(interaction, kit)
        await _run_tap(self._on_tap, tap, self._index)''', '''        tap = _open_tap(interaction, kit)
        token = tap._token
        try:
            await self._on_tap(tap, self._index)
        finally:
            _TAP_STATE.pop(token, None)'''),
    ],
    "MP8": [  # _slot_specs calls labels directly (sketch labels_direct) and _attempt skips _detach
        (S, '''    got = _labels_result(labels, selection, count)''', '''    got = _label_specs(labels(selection), count)'''),
        (S, ATTEMPT_TRY, ATTEMPT_TRY_NO_DETACH),
    ],
    "MP9": [  # S7 passes view=clone (no _bindable)
        (S, '''        view=_bindable(clone, state.kit),  # S7 (ack)''', '''        view=clone,  # S7 (ack)'''),
    ],
    "MP10": [  # _run_tap keeps the tap open (sketch keep_state)
        (S, '''    finally:
        _TAP_STATE.pop(token, None)''', '''    finally:
        pass'''),
    ],
    "MP11": [  # the contributor reads labels in canonical mode too (sketch canonical_calls_labels)
        (S, '''        if mode == "labels":
            specs''', '''        if mode == "labels" or mode == "canonical":
            specs'''),
    ],
    "MP12": [  # the callback runs on_tap when _kit_of returns None (sketch no_host_check)
        (S, '''        if kit is None:
            _quiet_log("slot tap refused (not a panel view)"''', '''        if kit is None and False:
            _quiet_log("slot tap refused (not a panel view)"'''),
    ],
    "MP13": [  # _op_finish builds a fresh clone even after an ack (sketch finish_fresh)
        (S, '''    if clone is None:
        clone = _render(state.kit, True,''', '''    if True:
        clone = _render(state.kit, True,'''),
    ],
    "MP14": [  # _attempt's except re-raises the discord.py exception instead of returning its text
        (S, ATTEMPT_TRY, ATTEMPT_TRY_NO_DETACH + '''        raise
'''),
    ],
    "MP15": [  # _surface skips _plain (sketch no_plain)
        (S, '''    args, text = _plain(op, embed, content, flag)''', '''    args, text = (embed, content, flag), None'''),
    ],
    "MP16": [  # labels raw, checked with isinstance / len / iteration (r0 shape, sketch labels_raw); no _detach
        (S, '''        return _label_specs(labels(selection), count)''', '''        return labels(selection)'''),
        (S, '''    got = _labels_result(labels, selection, count)
    if isinstance(got, str):  # the hub's own rule text (exact str)
        raise TypeError(got)
    return got
''', '''    got = _labels_result(labels, selection, count)
    if type(got) is str:
        raise TypeError(got)
    raw = got
    if not isinstance(raw, (list, tuple)) or len(raw) != count:
        raise TypeError(f"slot_contributor: labels must return a list of {count} entries")
    out = []
    for spec in raw:
        if spec is not None and not (isinstance(spec, tuple) and len(spec) == 2):
            raise TypeError("slot_contributor: each labels entry is (label: str, primary: bool) or None")
        out.append(spec)
    return out
'''),
        (S, ATTEMPT_TRY, ATTEMPT_TRY_NO_DETACH),
    ],
    "MP17": [  # _describe formats the exception with its own __str__ (sketch describe_str)
        (S, '''    name = _name_of(type(exc))
    raw = BaseException.args''', '''    return f"TapContext.{op} failed: {type(exc).__name__}: {exc}"
    name = _name_of(type(exc))
    raw = BaseException.args'''),
    ],
    "MP18": [  # slot_contributor checks none of its arguments (sketch factory_unchecked)
        (S, "RE:" + re.escape('''    for name, value in (("marker", marker), ("prefix", prefix)):''') + r"[\s\S]*?"
         + re.escape('''        raise TypeError("slot_contributor: on_tap must be an async def")
'''), ""),
    ],
    "MP19": [  # _label_specs returns the entries unchecked (sketch labels_unchecked)
        (S, '''    if not (type(raw) is list or type(raw) is tuple) or len(raw) != count:''',
         '''    return [None if e is None else (e[0], e[1]) for e in raw]  # type: ignore
    if not (type(raw) is list or type(raw) is tuple) or len(raw) != count:'''),
    ],
    "MP20": [  # _attempt does not call _detach (sketch no_detach)
        (S, ATTEMPT_TRY, ATTEMPT_TRY_NO_DETACH),
    ],
    "MP21": [  # _detach sets the three links to None but clears no frame (sketch no_clear)
        (S, '''        while nxt is not None and _is_hub_frame(nxt.tb_frame):''',
         '''        while False and nxt is not None and _is_hub_frame(nxt.tb_frame):'''),
    ],
    "MP22": [  # _order_refusal returns None
        (S, '''    state = _state_of(tap)
    if op == "finish" and state is not None''', '''    return None
    state = _state_of(tap)
    if op == "finish" and state is not None'''),
    ],
    "MP23": [  # finish(view=None) sends no view argument (r2 shape, sketch none_keeps_view)
        (S, '''    interaction = state.interaction
    clone = state.clone if view is not None else None''', '''    interaction = state.interaction
    if view is None:
        if interaction.response.is_done():
            await interaction.edit_original_response(content=content, embed=_embed(embed))
            return
        await interaction.response.edit_message(content=content, embed=_embed(embed))
        state.first = "edit"
        return
    clone = state.clone if view is not None else None'''),
    ],
    "MP24": [  # contribute ignores the "none" mode (sketch none_renders_slots)
        (S, '''        if mode == "none":
            return []''', '''        if mode == "none" and False:
            return []'''),
    ],
    "MP25": [  # (HA-2) _diff reports additions only (sketch subset, mutant 1)
        (R, '''        return [f"{label}: installed by build_client, now absent"]''', '''        return []'''),
        (R, '''        elif n not in current:
            out.append(f"{label} {n}: installed by build_client, now missing")
''', '''        elif n not in current:
            pass
'''),
    ],
    "MP26": [  # (HA-2) _proof_on_loop reads on the caller's thread (sketch caller_thread, mutant 2)
        (R, '''    if not (type(timeout) is int or type(timeout) is float) or not timeout > 0:''',
         '''    return registration_proof(client)
    if not (type(timeout) is int or type(timeout) is float) or not timeout > 0:'''),
    ],
    "MP27": [  # (HA-2) a timeout returns [] (sketch empty_on_timeout, mutant 3)
        (R, '''        return [_TIMED_OUT]''', '''        return []'''),
    ],
    "MP28": [  # (HA-2) _diff compares names only (sketch names_only)
        (R, '''            if len(now) != len(was) or any(a is not b for a, b in zip(now, was)):''',
         '''            if False:'''),
    ],
    "MP29": [  # (HA-2) _allowed accepts any exact PanelCloneView (sketch any_clone)
        (R, '''(type(view) is PanelCloneView and view._owner is kit)''', '''(type(view) is PanelCloneView)'''),
    ],
    "MP30": [  # (r6, B1) the r5 shape: __weakref__ back, WeakKeyDictionary keyed by the tap (sketch weak_key)
        (S, '''import itertools
''', '''import itertools
import weakref
'''),
        (S, '''    __slots__ = ("_user_id", "_message_id", "_token")''',
         '''    __slots__ = ("_user_id", "_message_id", "_token", "__weakref__")'''),
        (S, '''_TAP_STATE: dict[int, _TapState] = {}''', '''_TAP_STATE: Any = weakref.WeakKeyDictionary()'''),
        (S, '''    _TAP_STATE[tap._token] = _TapState(interaction, kit)''', '''    _TAP_STATE[tap] = _TapState(interaction, kit)'''),
        (S, '''    return dict.get(_TAP_STATE, token) if type(token) is int else None''', '''    return _TAP_STATE.get(tap)'''),
        (S, '''    finally:
        _TAP_STATE.pop(token, None)''', '''    finally:
        _TAP_STATE.pop(tap, None)'''),
    ],
    "MP31": [  # (r6, Q1) labels gets SimpleNamespace(selection=, kit=), the kit handed down by a ContextVar
        (S, '''import itertools
''', '''import itertools
import types
'''),
        (S, '''def _render_mode() -> str:''', '''_LABELS_KIT: ContextVar[Any] = ContextVar("_LABELS_KIT", default=None)


def _render_mode() -> str:'''),
        (S, '''    token = _TAP_RENDER.set((asyncio.current_task(), mode))''', '''    _LABELS_KIT.set(kit)
    token = _TAP_RENDER.set((asyncio.current_task(), mode))'''),
        (S, '''            specs = _slot_specs(labels, selection, count)''',
         '''            specs = _slot_specs(labels, types.SimpleNamespace(selection=selection, kit=_LABELS_KIT.get()), count)'''),
    ],
    "MP32": [  # (r7, B1F-01) the close pops by re-reading the slot (sketch pop_by_slot)
        (S, '''    finally:
        _TAP_STATE.pop(token, None)''', '''    finally:
        _TAP_STATE.pop(tap._token, None)'''),
    ],
    "MP33": [  # (r8, B2-01) _state_of reads tap._token with no getattr default (sketch state_unguarded)
        (S, '''    token = getattr(tap, "_token", None)  # an unset slot reads as None: the tap is closed''',
         '''    token = tap._token'''),
    ],
    "MP34": [  # _describe unguarded (no _fallback)
        (S, '''        try:
            text = _describe(op, exc)
        except Exception:  # noqa: BLE001 - past the boundary only the one TapError
            text = _fallback(op, exc)
        return text''', '''        text = _describe(op, exc)
        return text'''),
    ],
    "MP35": [  # _keep_proof first in setup_hook
        (G, '''        _keep_proof(client)  # HA-2: the setup_hook result, kept for BotThread.registration_mismatches()
''', ""),
        (G, '''    async def setup_hook() -> None:
''', '''    async def setup_hook() -> None:
        _keep_proof(client)
'''),
    ],
    "MP36": [  # _op_finish keeps the None clone too (sketch clone_any_finish)
        (S, '''    if view is not None:
        state.clone = clone''', '''    if True:
        state.clone = clone'''),
    ],
    "MP37": [  # no disabled check
        (S, '''        if op == "ack" and type(flag) is not bool:''', '''        if False:'''),
    ],
    "MP38": [  # no key check
        (S, '''            if type(k) is not str:
                return _FAILED''', '''            if False:
                return _FAILED'''),
    ],
    "MP39": [  # any value a leaf (a value of no listed type is kept as it is)
        (S, '''        return items
    return _FAILED''', '''        return items
    return value'''),
    ],
    "MP40": [  # no depth limit
        (S, '''    if depth >= _MAX_DEPTH:''', '''    if False:'''),
    ],
    "MP41": [  # N-130 without its message test
        (S, '''        if interaction.message is None or not interaction.user:''', '''        if not interaction.user:'''),
    ],
    "MP42": [  # N-130 without its user test
        (S, '''        if interaction.message is None or not interaction.user:''', '''        if interaction.message is None:'''),
    ],
    "MP43": [  # _quiet_log without its try (sketch log_unguarded)
        (S, '''    try:
        _log.warning(event, detail=detail, error=None if exc is None else _name_of(type(exc)))
    except Exception:  # noqa: BLE001 - nothing a log call raises leaves the hub
        pass''', '''    _log.warning(event, detail=detail, error=None if exc is None else _name_of(type(exc)))'''),
    ],
    "MP44": [detach_variant(WALK_FIRST)],  # (r10) _detach in one try, walk then cut (sketch walk_first)
    "MP45": [  # (r11) _name_of without the str.__str__ copy (N-133; sketch name_uncopied)
        (S, '''    return str.__str__(type.__dict__["__name__"].__get__(cls))  # exact str copy: no app method runs (r11)''',
         '''    return type.__dict__["__name__"].__get__(cls)'''),
    ],
    "MP46": [  # (r11) _detach without tb = None (N-134; sketch tb_kept)
        (S, '''        tb = None  # the walk holds no link to _attempt's frame (r11)
''', ""),
    ],
    "MP47": [detach_variant(CUT_AFTER)],  # (r12) walk first, cut second, two separate tries (sketch cut_after)
    "MP48": [  # (r12) _class_name without the str.__str__ copy (N-135)
        (R, '''    return str.__str__(type.__dict__["__name__"].__get__(cls))  # exact str copy: no app method runs (r12)''',
         '''    return type.__dict__["__name__"].__get__(cls)'''),
    ],
    "MP49": [  # (r13) _open_tap assigns a fixed token
        (S, '''    tap._token = next(_TAP_TOKENS)''', '''    tap._token = 1'''),
    ],
    "MP50": [  # (code r1 fold, F1) contribute compares the mode only: the task check removed
        (S, '''    task, mode = held
    try:
        current = asyncio.current_task()
    except RuntimeError:  # no running loop: not a render
        return "canonical"
    if task is None or current is not task:
        return "canonical"
    return mode''', '''    return held[1]'''),
    ],
}


def apply(mp: str, tree: str) -> None:
    for path, old, new in EDITS[mp]:
        full = os.path.join(tree, path)
        src = open(full, encoding="utf-8").read()
        if old.startswith("RE:"):
            hits = list(re.finditer(old[3:], src))
            if len(hits) != 1:
                sys.exit(f"{mp}: {path}: regex edit matched {len(hits)} times, not 1")
            src = src[:hits[0].start()] + new + src[hits[0].end():]
        else:
            n = src.count(old)
            if n != 1:
                sys.exit(f"{mp}: {path}: edit text occurs {n} times, not 1: {old[:60]!r}")
            src = src.replace(old, new)
        open(full, "w", encoding="utf-8").write(src)


if __name__ == "__main__":
    if sys.argv[1:] == ["--list"]:
        print(" ".join(EDITS))
    elif len(sys.argv) == 3 and sys.argv[1] in EDITS:
        apply(sys.argv[1], sys.argv[2])
        print(f"{sys.argv[1]}: {len(EDITS[sys.argv[1]])} edit(s) applied under {sys.argv[2]}")
    else:
        sys.exit(__doc__)
