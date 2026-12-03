"""HA-1 plan-time SKETCH of ``slot_contributor`` / ``TapContext`` / ``TapError`` (quick 261202-8y5).

Never imported by the library or by tests/. It runs against the hub at BASE (15d2c8451, v1 code), so it
uses v2's ``_bindable`` when the hub has it and an exact-type stand-in otherwise (v2 is planned, not built).

``VARIANT[0]`` selects one shape. ``contract`` is the shape the plan builds (yahir_reusable_bot/discord/slots.py);
every other name changes ONE thing, so that a row turns red for its own reason:

  reach_return        ack/finish/reply_ephemeral return the discord.py call's result
  carry_args          the TapError carries the discord.py exception in its args
  reach_context       the TapError is raised inside the except block (``from None`` kept): __context__ is set
  reach_cause         ``raise TapError(...) from exc``
  reach_frame         the frame that raises TapError holds the tap's private state (and so the interaction)
  reach_attr          the TapContext keeps the interaction in a slot
  reach_closure       the TapContext keeps a closure over the interaction in a slot
  no_run_tap          the button callback awaits on_tap itself (no ``_run_tap`` frame that catches)
  labels_direct       the contributor calls ``labels`` with no catching frame of its own (r2: and no ``_detach``,
                      the second layer over the same route)
  ack_plain_view      ack binds a plain discord.ui.View holding the clone's items, not the kit's clone
  finish_fresh        finish(view="clone") builds a new clone instead of rebinding the ack's
  reply_response_only reply_ephemeral always uses interaction.response (fails after ack)
  raw_errors          no conversion: discord.py exceptions leave ack/finish/reply_ephemeral as they are
  labels_none_kept    a None slot still renders a button
  ids_zero_based      custom ids use i - 1
  canonical_calls_labels  the canonical build calls ``labels`` too
  no_host_check       the button callback does not require its view to be exactly the kit or its clone
  keep_state          the tap's private state is not dropped when on_tap returns
  no_plain            ``_surface`` skips ``_plain``: app-supplied embed/content/text reach the ops as given (r0 shape)
  labels_raw          ``_labels_result`` returns the raw labels result and ``_slot_specs`` validates it (r0 shape;
                      r2: and no ``_detach``)
  describe_str        ``_describe`` formats ``str(exc)`` (runs an exception's own ``__str__``)
  labels_unchecked    ``_label_specs`` accepts any labels result unchecked (no length, type or label rule)
  factory_unchecked   ``slot_contributor`` checks none of its arguments
  no_detach           ``_attempt`` keeps the caught exception's traceback (r2: no ``_detach``)
  no_clear            ``_detach`` detaches but does not clear the finished hub frames (r2)
  finish_any_order    ``finish`` ignores the kind of the first response (r2: no ``_order_refusal``)
  none_keeps_view     ``finish(view=None)`` sends no view argument, so the card keeps its buttons (r2 shape; r3)
  none_renders_slots  the contributor ignores the "none" mode, so finish(view=None)'s clone still has the slots (r3)
  weak_key            the r5 shape (r6, B1): the tap has a ``__weakref__`` slot and is the key of a
                      ``WeakKeyDictionary`` holding its state (``_WeakKeyTap`` / ``_TAP_WEAK``), instead of an int
                      token keying the plain ``_TAP_STATE`` dict
  labels_gets_kit     ``labels`` receives a holder of the selection AND the rendering kit, not the selection alone
                      (r6, Q1)
  pop_by_slot         the r6 shape (r7, B1F-01): ``_run_tap``'s ``finally`` pops by re-reading ``tap._token`` (a slot
                      on_tap can write) instead of the int it read before awaiting on_tap
  state_unguarded     the r7 shape (r8, B2-01): ``_state_of`` reads ``tap._token`` with no default, so an unset slot
                      (``del tap._token``, ``object.__new__(TapContext)``) raises AttributeError, not the closed TapError
  describe_unguarded  the r8 shape (r9, F1): ``_attempt``'s except block runs ``_describe`` first and unguarded, then
                      ``_detach``; a value ``_describe`` cannot format (an int arg over the int-to-str limit) raises
  log_unguarded       (r9, sweep) ``_quiet_log`` has no guard: a log call that raises leaves the hub frame
  clone_any_finish    the r8 shape (r9, F3): ``_op_finish`` keeps every clone it binds, the "none" clone included
  no_early_return     (r9, F5) the callback does not return when the interaction has no message or no user
  walk_first          the r9 ``_detach`` (r10, C1-01): one ``try``, the frame walk first and the three link cuts after,
                      so a frame check that raises (an app frame's globals) ends ``_detach`` before the cut
  describe_unsliced   the r9 ``_describe`` (r10, C1-04): the whole detail is joined, then cut to 300 characters
  name_uncopied       the r10 ``_name_of`` (r11, item check plant A): the class name exactly as type's getter returns
                      it, so a str subclass ``__name__`` runs its own ``__format__`` / ``__getitem__`` in the failure text
  tb_kept             the r10 ``_detach`` (r11, item check plant B): the saved ``tb`` (head: ``_attempt``'s frame) stays a
                      local of ``_detach`` while the walk runs an app frame's globals check
  cut_after           (r12, review r2 F1) a two-``try`` ``_detach`` in the wrong order: the frame walk in its own
                      ``try`` first, the three link cuts in a second ``try`` after it, so app code the walk runs (the
                      frame check's ``__eq__``) still sees ``sys.exc_info()`` holding the traceback (head: ``_attempt``'s
                      frame)
  one_token           (r13, check R2C1-01) ``_open_tap`` gives every tap the same fixed token (``tap._token = 1``)
                      instead of ``next(_TAP_TOKENS)``, so two open taps share one ``_TAP_STATE`` entry
"""

from __future__ import annotations

import inspect
import itertools
import types
import weakref
from collections.abc import Mapping
from contextvars import ContextVar
from typing import Any, Callable

import discord

from yahir_reusable_bot.discord import panelkit as _pk
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit

VARIANT = ["contract"]


def _v(name: str) -> bool:
    return VARIANT[0] == name


def _bindable_standin(view: object, owner: object) -> PanelCloneView:
    """v2's predicate (exact types), used only while the hub at BASE has no ``_bindable``."""
    if not (type(view) is PanelCloneView and getattr(view, "_owner", None) is owner and type(owner) is PanelKit):
        raise TypeError("a panel bind takes only a PanelCloneView owned by this exact PanelKit")
    return view  # type: ignore[return-value]


_bindable: Callable[[object, object], PanelCloneView] = getattr(_pk, "_bindable", _bindable_standin)

_MAX_SLOTS = 25
_PER_ROW = 5
_MAX_LABEL = 80
_MAX_CUSTOM_ID = 100
_MAX_DEPTH = 32
_FAILED = object()

# Set only while a TapContext builds its clone: "labels" -> the contributor reads ``labels`` ("rendering");
# "none" -> it returns no item (finish(view=None), r3); every other build (the PanelKit ctor, setup_hook's and
# summon's clones, the kit's own re-renders) sees the default "canonical".
_TAP_RENDER: ContextVar[str] = ContextVar("_TAP_RENDER", default="canonical")


class _Log:
    """Stand-in for the build's structlog logger (r9): the probes replace ``_log`` to make a log call raise, as an
    app-configured processor or handler can."""

    def warning(self, event: str, **kw: Any) -> None:
        return None


_log: Any = _Log()


def _quiet_log(event: str, detail: object, exc: BaseException | None = None) -> None:
    """Every slots.py log call (r9, sweep): a logger that raises (an app-configured processor or handler) stops HERE,
    in a frame that holds the event text, one hub value and the caught exception; the class name only (``_name_of``),
    never the exception's text or traceback."""
    if _v("log_unguarded"):
        _log.warning(event, detail=detail, error=None if exc is None else _name_of(type(exc)))
        return
    try:
        _log.warning(event, detail=detail, error=None if exc is None else _name_of(type(exc)))
    except Exception:  # noqa: BLE001 - nothing a log call raises leaves the hub
        pass


class TapError(Exception):
    """The one failure type of the tap path: text only."""

    def __init__(self, text: str) -> None:
        super().__init__(str(text))


class _TapState:
    __slots__ = ("interaction", "kit", "clone", "first")

    def __init__(self, interaction: Any, kit: PanelKit) -> None:
        self.interaction = interaction
        self.kit = kit
        self.clone: PanelCloneView | None = None
        self.first: str | None = None  # the kind of the interaction's one response: "edit" or "reply" (r2)


# r6 (B1): the private state is keyed by an int token the tap holds in a slot; the dict is reachable only through
# module globals. Tokens come from a module-private counter starting at 1 (0, a TapContext the app built, is never
# issued; no token is issued twice), written by _open_tap, popped by _run_tap's finally.
_TAP_STATE: dict[int, _TapState] = {}
_TAP_TOKENS = itertools.count(1)


class TapContext:
    """What on_tap gets: user_id, message_id, ack, finish, reply_ephemeral. Nothing else is public."""

    __slots__ = ("_user_id", "_message_id", "_token", "_spare")  # the build: no "_spare" (variants only)

    def __init__(self, user_id: int, message_id: int) -> None:
        self._user_id = user_id
        self._message_id = message_id
        self._token = 0  # names no entry until _open_tap sets a fresh one

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def message_id(self) -> int:
        return self._message_id

    async def ack(self, *, embed: Mapping[str, Any] | None, content: str | None, disabled: bool) -> None:
        return await _surface(self, "ack", embed, content, disabled)

    async def finish(self, *, embed: Mapping[str, Any] | None, content: str | None, view: str | None) -> None:
        return await _surface(self, "finish", embed, content, view)

    async def reply_ephemeral(self, text: str) -> None:
        return await _surface(self, "reply_ephemeral", None, text, None)


class _WeakKeyTap(TapContext):
    """weak_key variant only: the r5 shape, a TapContext with a ``__weakref__`` slot, keyed weakly."""

    __slots__ = ("__weakref__",)


_TAP_WEAK: "weakref.WeakKeyDictionary[TapContext, _TapState]" = weakref.WeakKeyDictionary()


def _state_of(tap: TapContext) -> _TapState | None:
    """The open tap's state, or None. Exact types only: an unbound call with another object, or a ``_token`` slot
    the app rewrote to a non-int, runs no app method (no __hash__ / __eq__ / descriptor of an app object). An unset
    slot (the app deleted it, or built the tap with ``object.__new__``) reads as None (r8, B2-01): the tap is closed."""
    if _v("weak_key"):
        return _TAP_WEAK.get(tap)
    if type(tap) is not TapContext:
        return None
    if _v("state_unguarded"):
        token = tap._token  # the r7 shape: an unset slot raises AttributeError
    else:
        token = getattr(tap, "_token", None)  # an unset slot reads as None: the tap is closed
    return dict.get(_TAP_STATE, token) if type(token) is int else None


def _close(tap: TapContext, token: int) -> None:
    """Pops the tap's entry by ``token``, the int the hub read before any app code ran (r7, B1F-01): never by
    re-reading ``tap._token``, which on_tap can write (a value whose __hash__ / __eq__ is app code, or another int)."""
    if _v("weak_key"):
        _TAP_WEAK.pop(tap, None)
    elif _v("pop_by_slot"):
        _TAP_STATE.pop(tap._token, None)  # the r6 shape: runs the app's __hash__ / misses the entry
    else:
        _TAP_STATE.pop(token, None)


async def _surface(tap: TapContext, op: str, embed: Any, content: Any, flag: Any) -> None:
    """The frame app code sees in a traceback: it holds tap, op, the app's own arguments, their plain copy and a
    str only (no discord object). App inputs are made plain HERE (``_plain``), before any frame holds one."""
    if _v("reach_frame"):
        held = _state_of(tap)  # noqa: F841 - the variant keeps the tap's state in the raising frame
    if _v("no_plain"):
        args, text = (embed, content, flag), None
    else:
        args, text = _plain(op, embed, content, flag)
    if text is None and not _v("finish_any_order"):
        text = _order_refusal(tap, op)
    if text is not None:
        raise TapError(text) from None
    if _v("raw_errors"):
        await _OPS[op](_state_of(tap), *args)
        return None
    if _v("reach_context") or _v("reach_cause"):
        try:
            await _OPS[op](_state_of(tap), *args)
        except Exception as exc:
            if _v("reach_cause"):
                raise TapError(_describe(op, exc)) from exc
            raise TapError(_describe(op, exc)) from None
        return None
    text, result, carried = await _attempt(tap, op, args)
    if text is not None:
        if _v("carry_args") and carried is not None:
            err = TapError(text)
            err.args = (text, carried)
            raise err from None
        raise TapError(text) from None
    if _v("reach_return"):
        return result
    return None


def _is_leaf(t: type) -> bool:
    return t is str or t is int or t is float or t is bool or t is type(None)


def _plain_tree(value: Any, depth: int) -> Any:
    """An exact-builtin copy of a JSON-plain tree (dict with str keys, list/tuple, str, int, float, bool, None),
    or _FAILED. Only ``type(x) is ...`` checks and exact-builtin operations: no app method runs."""
    t = type(value)
    if _is_leaf(t):
        return value
    if depth >= _MAX_DEPTH:
        return _FAILED
    if t is dict:
        out: dict[str, Any] = {}
        for k, v in dict.items(value):
            if type(k) is not str:
                return _FAILED
            c = _plain_tree(v, depth + 1)
            if c is _FAILED:
                return _FAILED
            out[k] = c
        return out
    if t is list or t is tuple:
        items = []
        for v in value:
            c = _plain_tree(v, depth + 1)
            if c is _FAILED:
                return _FAILED
            items.append(c)
        return items
    return _FAILED


def _plain(op: str, embed: Any, content: Any, flag: Any) -> tuple[tuple[Any, ...], str | None]:
    """Normalise the app's arguments to exact builtins in a frame that holds no discord object, or return the
    refusal text. Never raises; calls no method of an app object (exact-type checks only)."""
    try:
        if op == "reply_ephemeral":
            if type(content) is not str:
                return (), "TapContext.reply_ephemeral: text must be a str; nothing was sent."
            return (None, content, None), None
        if embed is not None and type(embed) is not dict:
            return (), f"TapContext.{op}: embed must be a dict or None; nothing was sent."
        tree = None if embed is None else _plain_tree(embed, 0)
        if tree is _FAILED:
            return (), (f"TapContext.{op}: embed must hold str keys and dict, list, str, int, float, bool or None "
                        "values only; nothing was sent.")
        if content is not None and type(content) is not str:
            return (), f"TapContext.{op}: content must be a str or None; nothing was sent."
        if op == "ack" and type(flag) is not bool:
            return (), "TapContext.ack: disabled must be a bool; nothing was sent."
        if op == "finish" and not (flag is None or (type(flag) is str and flag == "clone")):
            return (), 'TapContext.finish: view must be "clone" or None; nothing was sent.'
        return (tree, content, flag), None
    except Exception:  # noqa: BLE001 - defensive: exact-type code cannot raise short of MemoryError
        return (), f"TapContext.{op}: its arguments could not be read; nothing was sent."


async def _attempt(tap: TapContext, op: str, args: tuple[Any, ...]) -> tuple[str | None, Any, Any]:
    """Runs one operation; RETURNS its failure text (never raises), so no frame holding the interaction is
    ever on a TapError's traceback."""
    state = _state_of(tap)
    if state is None:
        return f"TapContext.{op}: this tap is closed (on_tap returned); nothing was sent.", None, None
    try:
        result = await _OPS[op](state, *args)
    except Exception as exc:  # noqa: BLE001 - every failure becomes text
        if _v("describe_unguarded"):
            text = _describe(op, exc)  # the r8 order: _describe first, unguarded, then _detach
            _detach(exc)
            return text, None, None
        if not (_v("no_detach") or _v("labels_direct") or _v("labels_raw")):
            _detach(exc)  # first (r9, F1): the exception is cut loose before any step that could raise
        try:
            text = _describe(op, exc)
        except Exception:  # noqa: BLE001 - the runtime guarantee: past the boundary only the one TapError
            text = _fallback(op, exc)
        return text, None, (exc if _v("carry_args") else None)
    return None, (result if _v("reach_return") else None), None


def _order_refusal(tap: TapContext, op: str) -> str | None:
    """finish edits only after ack or as the first response: after an ephemeral reply, ``@original`` is the reply,
    not the tapped card (discord.py 2.7.1 edit_original_response), so finish is refused and nothing is sent (r2)."""
    state = _state_of(tap)
    if op == "finish" and state is not None and state.first == "reply":
        return "TapContext.finish: the tap's response was an ephemeral reply; finish edits only after ack; nothing was sent."
    return None


_HUB_MODULES = ("yahir_reusable_bot.", "discord.", "discord", __name__)


def _is_hub_frame(frame: Any) -> bool:
    name = dict.get(frame.f_globals, "__name__")
    return type(name) is str and (name in _HUB_MODULES or name.startswith(_HUB_MODULES[:2]))


def _detach(exc: BaseException) -> None:
    """Called in ``_attempt``'s except block on the exception it caught (r2, R2-01). (1) Reads its traceback, then
    sets its ``__traceback__``, ``__cause__`` and ``__context__`` to None through BaseException's own descriptors (no
    method of an app exception runs), in their own step, BEFORE any frame check (r10, C1-01). (2) Reads ``tb.tb_next``
    and drops ``tb`` (r11), then walks under a separate ``try`` and clears the LEADING RUN of hub and discord.py frames
    below ``_attempt``: the exception unwound them, so they have finished (``_attempt``'s own entry, tb[0], is
    executing and is skipped; the run stops at the first app frame, so the app's own frames keep their locals). A frame
    check that raises (an app frame's globals) only ends the walk: the links are already cut, the hub frames above it
    already cleared and no local of ``_detach`` reaches ``_attempt``'s frame. An app object that recorded this exception
    (or the traceback ``sys.exc_info()`` showed it during the walk: None, r12) then reaches no discord object and not
    ``_attempt``'s frame through it (its traceback passes only ``_detach``'s and ``_is_hub_frame``'s frames, which hold
    none). Never raises an Exception."""
    if _v("cut_after"):  # r12 (review r2 F1): two tries, walk first, cut second
        try:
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
        return
    if _v("walk_first"):  # the r9 order: one try, walk first, cut after; a raising frame check skips the cut
        try:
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
        return
    try:
        tb = BaseException.__traceback__.__get__(exc)
        BaseException.__traceback__.__set__(exc, None)
        BaseException.__cause__.__set__(exc, None)
        BaseException.__context__.__set__(exc, None)
    except Exception:  # noqa: BLE001 - defensive: C-level descriptors on a BaseException cannot fail
        return
    try:
        nxt = None if tb is None else tb.tb_next
        if not _v("tb_kept"):
            tb = None  # the walk holds no link to _attempt's frame (r11)
        while nxt is not None and not _v("no_clear") and _is_hub_frame(nxt.tb_frame):
            try:
                nxt.tb_frame.clear()
            except RuntimeError:  # an executing or suspended frame: none below _attempt, kept as a guard
                pass
            nxt = nxt.tb_next
    except Exception:  # a raising frame check ends the walk (r10)
        pass


def _name_of(cls: type) -> str:
    """A class's own name, read through type's C getter (no metaclass attribute runs) and copied to an exact str by
    ``str.__str__`` (r11: a str subclass ``__name__`` runs none of its methods)."""
    if _v("name_uncopied"):  # the r10 shape: the getter's value as it is
        return type.__dict__["__name__"].__get__(cls)
    return str.__str__(type.__dict__["__name__"].__get__(cls))  # exact str copy: no app method runs (r11)


def _describe(op: str, exc: BaseException) -> str:
    """Failure text from the exception's class name and its RAW args (only when every arg is an exact str or int),
    formatted by BaseException.__str__ (never the class's own __str__). Calls no app method. It MAY raise on a value
    it cannot format (an exact int arg over the int-to-str digit limit: ValueError; MemoryError): ``_attempt`` runs it
    under its own guard and falls back to ``_fallback`` (r9, F1). ``detail`` is cut to 300 characters before it is
    joined (r10, C1-04): the 300-character result is the same, and a huge str arg is not copied whole."""
    if _v("describe_str"):
        return f"TapContext.{op} failed: {type(exc).__name__}: {exc}"[:300]
    name = _name_of(type(exc))
    raw = BaseException.args.__get__(exc)
    detail = ""
    if all(type(a) is str or type(a) is int for a in raw):
        detail = BaseException.__str__(exc) if _v("describe_unsliced") else BaseException.__str__(exc)[:300]
    return (f"TapContext.{op} failed: {name}: {detail}" if detail else f"TapContext.{op} failed: {name}")[:300]


def _fallback(op: str, exc: BaseException) -> str:
    """The fixed text when ``_describe`` raised (r9, F1): ``TapContext.<op> failed: <Name>``, the class name read by
    ``_name_of`` (type's C getter: no app method) and cut to 100 characters; should even that fail (MemoryError), the
    bare ``TapContext.<op> failed``, built from the hub's own op literal only. Never raises."""
    try:
        return f"TapContext.{op} failed: {_name_of(type(exc))[:100]}"
    except Exception:  # noqa: BLE001 - no app value is left to read
        return f"TapContext.{op} failed"


def _embed(embed: Any) -> Any:
    """``embed`` is already an exact dict tree (``_plain``) or None; discord.py builds the Embed from it."""
    if embed is None:
        return None
    return discord.Embed.from_dict(embed)


def _render(kit: PanelKit, disabled: bool, mode: str) -> PanelCloneView:
    token = _TAP_RENDER.set(mode)
    try:
        return kit.build_render_view(disabled=disabled)
    finally:
        _TAP_RENDER.reset(token)


_LABELS_KIT: list[Any] = [None]  # labels_gets_kit variant only: the kit of the clone being rendered


async def _op_ack(state: _TapState, embed: Any, content: Any, disabled: Any) -> Any:
    if _v("labels_gets_kit"):
        _LABELS_KIT[0] = state.kit
    clone = _render(state.kit, disabled is True, "labels")
    if _v("ack_plain_view"):
        plain = discord.ui.View(timeout=None)
        for item in list(clone.children):
            clone.remove_item(item)
            plain.add_item(item)
        result = await state.interaction.response.edit_message(content=content, embed=_embed(embed), view=plain)
    else:
        result = await state.interaction.response.edit_message(
            content=content, embed=_embed(embed), view=_bindable(clone, state.kit)
        )
    state.clone = clone
    state.first = "edit"
    return result


async def _op_finish(state: _TapState, embed: Any, content: Any, view: Any) -> Any:
    if not (view is None or (type(view) is str and view == "clone")):
        raise TypeError('finish(view=...) takes "clone" or None')
    interaction = state.interaction
    if view is None and _v("none_keeps_view"):
        if interaction.response.is_done():
            return await interaction.edit_original_response(content=content, embed=_embed(embed))
        result = await interaction.response.edit_message(content=content, embed=_embed(embed))
        state.first = "edit"
        return result
    # r3 (R3-01): view=None binds a clone rendered in the "none" mode (no slot button), through the same two
    # bind lines as "clone"; view="clone" rebinds the ack's (or the last "clone") clone, or renders one (r9, F3).
    clone = state.clone if view is not None else None
    if clone is None or _v("finish_fresh"):
        clone = _render(state.kit, True, "labels" if view is not None else "none")
    if interaction.response.is_done():
        result = await interaction.edit_original_response(
            content=content, embed=_embed(embed), view=_bindable(clone, state.kit)
        )
    else:
        result = await interaction.response.edit_message(
            content=content, embed=_embed(embed), view=_bindable(clone, state.kit)
        )
        state.first = "edit"
    if view is not None or _v("clone_any_finish"):
        state.clone = clone  # "clone" only: finish(view=None)'s no-slot clone is never kept (r9)
    return result


async def _op_reply(state: _TapState, _embed_unused: Any, text: Any, _flag: Any) -> Any:
    interaction = state.interaction
    if interaction.response.is_done() and not _v("reply_response_only"):
        return await interaction.followup.send(text, ephemeral=True)
    result = await interaction.response.send_message(text, ephemeral=True)
    state.first = "reply"
    return result


_OPS = {"ack": _op_ack, "finish": _op_finish, "reply_ephemeral": _op_reply}


def _open_tap(interaction: Any, kit: PanelKit) -> TapContext:
    if _v("weak_key"):
        tap: TapContext = _WeakKeyTap(int(interaction.user.id), int(interaction.message.id))
        _TAP_WEAK[tap] = _TapState(interaction, kit)
    else:
        tap = TapContext(int(interaction.user.id), int(interaction.message.id))
        tap._token = 1 if _v("one_token") else next(_TAP_TOKENS)  # r13: one_token, every tap shares one entry
        _TAP_STATE[tap._token] = _TapState(interaction, kit)
    if _v("reach_attr"):
        tap._spare = interaction
    if _v("reach_closure"):
        tap._spare = lambda: interaction
    return tap


async def _run_tap(on_tap: Callable[..., Any], tap: TapContext, index: int) -> None:
    """Holds on_tap, tap, index and the tap's int token only, and catches every Exception: one that leaves on_tap
    stops here. The token is read ONCE, before on_tap runs (the hub wrote it; no app code has run), and the close
    pops by it (r7, B1F-01)."""
    token = tap._token  # read once, before on_tap runs; the close pops by this int
    try:
        await on_tap(tap, index)
    except Exception as exc:  # noqa: BLE001 - never reaches discord.py's frames
        _quiet_log("slot on_tap raised", index, exc)
    finally:
        if not _v("keep_state"):
            _close(tap, token)


def _kit_of(view: object) -> PanelKit | None:
    if type(view) is PanelCloneView:
        owner = getattr(view, "_owner", None)
        return owner if type(owner) is PanelKit else None
    if type(view) is PanelKit:
        return view  # type: ignore[return-value]
    return None


class _SlotButton(discord.ui.Button):
    def __init__(self, index: int, on_tap: Callable[..., Any], *, custom_id: str, label: str, primary: bool, row: int) -> None:
        super().__init__(
            label=label,
            custom_id=custom_id,
            style=discord.ButtonStyle.primary if primary else discord.ButtonStyle.secondary,
            row=row,
        )
        self._index = index
        self._on_tap = on_tap

    async def callback(self, interaction: discord.Interaction) -> None:
        kit = _kit_of(self.view)
        if kit is None and not _v("no_host_check"):
            _quiet_log("slot tap refused (not a panel view)", self.custom_id)
            return
        if (interaction.message is None or not interaction.user) and not _v("no_early_return"):
            _quiet_log("slot tap refused (no message or no user)", self.custom_id)
            return
        tap = _open_tap(interaction, kit)  # type: ignore[arg-type]
        if _v("no_run_tap"):
            token = tap._token
            try:
                await self._on_tap(tap, self._index)
            finally:
                _close(tap, token)
            return
        await _run_tap(self._on_tap, tap, self._index)


def _label_specs(raw: Any, count: int) -> list[tuple[str, bool] | None] | str:
    """The fixed labels shape, checked with exact types only (no app method runs); a NEW list, or the rule text."""
    if _v("labels_unchecked"):
        return [None if spec is None else (spec[0], spec[1]) for spec in raw]
    if not (type(raw) is list or type(raw) is tuple) or len(raw) != count:
        return f"slot_contributor: labels must return a list of {count} entries"
    out: list[tuple[str, bool] | None] = []
    for spec in raw:
        if spec is None:
            out.append(None)
            continue
        if type(spec) is not tuple or len(spec) != 2 or type(spec[0]) is not str or type(spec[1]) is not bool:
            return "slot_contributor: each labels entry is (label: str, primary: bool) or None"
        if not spec[0].strip() or len(spec[0]) > _MAX_LABEL:
            return f"slot_contributor: a slot label is 1..{_MAX_LABEL} characters"
        out.append((spec[0], spec[1]))
    return out


def _labels_result(labels: Callable[[Any], Any], selection: Any, count: int) -> Any:
    """The one frame that calls app ``labels`` and reads its result; an exception from either stops here (its
    traceback holds this frame and the app's own frames only)."""
    try:
        if _v("labels_raw"):
            return labels(selection)
        return _label_specs(labels(selection), count)
    except Exception as exc:  # noqa: BLE001 - the class name only (_quiet_log)
        _quiet_log("slot labels raised", count, exc)
        return "slot_contributor: labels raised; no slot was rendered"


def _slot_specs(labels: Callable[[Any], Any], selection: Any, count: int) -> list[tuple[str, bool] | None]:
    if _v("labels_direct"):
        got = _label_specs(labels(selection), count)
    else:
        got = _labels_result(labels, selection, count)
    if _v("labels_raw") and type(got) is not str:
        raw = got  # the r0 shape: validation (and so app methods) run here, inside the clone build
        if not isinstance(raw, (list, tuple)) or len(raw) != count:
            raise TypeError(f"slot_contributor: labels must return a list of {count} entries")
        got = []
        for spec in raw:
            if spec is not None and not (isinstance(spec, tuple) and len(spec) == 2):
                raise TypeError("slot_contributor: each labels entry is (label: str, primary: bool) or None")
            got.append(spec)
    if type(got) is str:
        raise TypeError(got)
    return got


def slot_contributor(
    *, marker: str, prefix: str, count: int, labels: Callable[[Any], Any], on_tap: Callable[..., Any]
) -> Callable[[Any], list[discord.ui.Item]]:
    if not _v("factory_unchecked"):
        for name, value in (("marker", marker), ("prefix", prefix)):
            if type(value) is not str or not value.strip():
                raise ValueError(f"slot_contributor: {name} must be a non-blank str")
        if type(count) is not int or not 1 <= count <= _MAX_SLOTS:
            raise ValueError(f"slot_contributor: count must be an int in 1..{_MAX_SLOTS}")
        if len(f"{marker}{prefix}{count}") > _MAX_CUSTOM_ID:
            raise ValueError(f"slot_contributor: custom id is over {_MAX_CUSTOM_ID} characters")
        if not callable(labels):
            raise TypeError("slot_contributor: labels must be callable")
        if not inspect.iscoroutinefunction(on_tap):
            raise TypeError("slot_contributor: on_tap must be an async def")

    def contribute(selection: Any) -> list[discord.ui.Item]:
        mode = _TAP_RENDER.get()
        if mode == "none" and not _v("none_renders_slots"):
            return []
        if mode == "labels" or _v("canonical_calls_labels"):
            arg = types.SimpleNamespace(selection=selection, kit=_LABELS_KIT[0]) if _v("labels_gets_kit") else selection
            specs = _slot_specs(labels, arg, count)
        else:
            specs = [(str(i), False) for i in range(1, count + 1)]
        items: list[discord.ui.Item] = []
        for i, spec in enumerate(specs, 1):
            if spec is None:
                if not _v("labels_none_kept"):
                    continue
                spec = (str(i), False)
            n = i - 1 if _v("ids_zero_based") else i
            items.append(
                _SlotButton(i, on_tap, custom_id=f"{marker}{prefix}{n}", label=spec[0], primary=spec[1], row=(i - 1) // _PER_ROW)
            )
        return items

    return contribute


__all__ = ["TapContext", "TapError", "slot_contributor", "VARIANT"]
