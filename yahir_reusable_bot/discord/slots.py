"""Slot buttons and the tap context: :func:`slot_contributor`, :class:`TapContext`, :class:`TapError` (HA-1).

The tap-path contract (D-2818, every item mandatory): app code (the ``labels`` and ``on_tap`` an app passes to
:func:`slot_contributor`) runs inside the hub's tap path and receives no discord.py object. ``on_tap(tap, i)`` gets a
:class:`TapContext` (three ints in ``__slots__``) and the slot number; ``labels`` gets the kit's own
:class:`~yahir_reusable_bot.discord.selection.SelectedContext` only. ``ack`` / ``finish`` / ``reply_ephemeral`` return
``None``, and every failure of a call that matches the signature is ONE text-only :class:`TapError`, raised
``from None`` outside any ``except`` block from a frame that holds no discord object. Every bind passes v2's
``_bindable(clone, kit)`` (sites S7, S8, S9), so the kit's gate owns every tap.

The three render modes (``_TAP_RENDER``, set only by ``_render`` around one synchronous ``build_render_view`` call,
and read only by the task that set it: a task or loop callback started during the render copies the context but is
not that render, so it gets the canonical build):

- ``"canonical"`` (the default: the PanelKit ctor, setup_hook's and summon's clones, the kit's own re-renders): all
  ``count`` slots, labelled ``1..count``, secondary; ``labels`` is not called.
- ``"labels"`` (a TapContext's ``ack`` and ``finish(view="clone")``): ``labels(selection)`` decides each slot.
- ``"none"`` (``finish(view=None)``): no slot button; ``labels`` is not called.

Out of model (named, not claimed; the full list, items 1-14, is in EXTENSION-GUIDE §6 "Slot buttons and
``TapContext``"):

1. App code that imports discord.py itself or holds discord objects through its own state (the consumer's gate).
2. The walk's excluded edges: module globals (``_TAP_STATE``), classes, frame ``f_back`` / ``f_globals``, coroutine
   and task internals, ``gc``, ``sys._getframe``, logging handlers, opaque C containers and weakref proxies.
3. A ``BaseException`` that is not an ``Exception`` (cancellation) leaving on_tap, a kit input or a Discord call:
   it propagates with the hub's and discord.py's frames.
4. What the app's own frames hold on a traceback.
5. The ``__context__`` of a TapError raised while the caller is handling an exception (the caller's own).
7. Everything v2 lists as out of model stays out of model; this module adds no route around v2's checks.
8. Discord-side rendering after a refused bind or a failed HTTP edit.
14. App code deliberately written against the boundary: a known limit, outside the threat model, not gating.
"""

from __future__ import annotations

import asyncio
import inspect
import itertools
import typing
from collections.abc import Awaitable, Callable, Sequence
from contextvars import ContextVar
from typing import Any, Literal

import discord
import structlog

from yahir_reusable_bot.discord.panelkit import ItemContributor, PanelCloneView, PanelKit, _bindable
from yahir_reusable_bot.discord.selection import SelectedContext

__all__ = ["slot_contributor", "TapContext", "TapError"]

_log = structlog.get_logger(__name__)

_PER_ROW = 5
_MAX_SLOTS = 25
_MAX_LABEL = 80
_MAX_CUSTOM_ID = 100
_MAX_DEPTH = 32
_FAILED = object()

SlotLabels = Callable[[SelectedContext[Any]], Sequence[tuple[str, bool] | None]]
OnTap = Callable[["TapContext", int], Awaitable[None]]

# Set only while a TapContext builds its clone, as (the rendering task, mode): "labels" -> the contributor reads
# ``labels`` (rendering); "none" -> it returns no item (finish(view=None)). The mode counts only in the task that set
# it: asyncio copies the context into every task and callback started during the render, and those are not the
# render (code r1 F1, D-2883). Every other build sees the canonical mode.
_TAP_RENDER: ContextVar[tuple[asyncio.Task[Any] | None, str] | None] = ContextVar("_TAP_RENDER", default=None)


def _render_mode() -> str:
    """The mode of the build running now: the TapContext render's mode when this is that render's own task, else
    ``"canonical"`` (no render, or a task / plain loop callback started during one: ``current_task()`` differs or
    is None)."""
    held = _TAP_RENDER.get()
    if held is None:
        return "canonical"
    task, mode = held
    try:
        current = asyncio.current_task()
    except RuntimeError:  # no running loop: not a render
        return "canonical"
    if task is None or current is not task:
        return "canonical"
    return mode


def _quiet_log(event: str, detail: object, exc: BaseException | None = None) -> None:
    """Every log call of this module: a logger that raises (an app-configured processor or handler) stops HERE, in a
    frame that holds the event text, one hub value and the caught exception; the class name only (``_name_of``),
    never the exception's text or traceback."""
    try:
        _log.warning(event, detail=detail, error=None if exc is None else _name_of(type(exc)))
    except Exception:  # noqa: BLE001 - nothing a log call raises leaves the hub
        pass


class TapError(Exception):
    """The one failure type of ``ack`` / ``finish`` / ``reply_ephemeral``: text only (``args == (text,)``)."""

    def __init__(self, text: str) -> None:
        super().__init__(str(text))


class _TapState:
    __slots__ = ("interaction", "kit", "clone", "first")

    def __init__(self, interaction: Any, kit: PanelKit) -> None:
        self.interaction = interaction
        self.kit = kit
        self.clone: PanelCloneView | None = None
        self.first: str | None = None  # the kind of the interaction's one response: "edit" or "reply"


# The private state is keyed by an int token the tap holds in a slot; the dict is reachable only through module
# globals. Tokens come from a module-private counter starting at 1 (0, a TapContext the app built, is never issued;
# no token is issued twice), written by _open_tap, popped by _run_tap's finally.
_TAP_STATE: dict[int, _TapState] = {}
_TAP_TOKENS = itertools.count(1)


@typing.final
class TapContext:
    """What ``on_tap(tap, i)`` gets: ``user_id``, ``message_id``, ``ack``, ``finish``, ``reply_ephemeral``.

    Built only by the hub. Three ints in ``__slots__`` (no ``__dict__``, no ``__weakref__``); the tap's state lives in
    the module-private ``_TAP_STATE``, keyed by ``_token``, and is dropped when on_tap returns: a stored TapContext is
    then closed and every method raises :class:`TapError`. ``message_id`` is never None."""

    __slots__ = ("_user_id", "_message_id", "_token")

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

    async def ack(self, *, embed: dict[str, Any] | None, content: str | None, disabled: bool) -> None:
        """Edit the tapped message with the kit's clone rendered by ``labels`` (``disabled`` applies to its items)."""
        return await _surface(self, "ack", embed, content, disabled)

    async def finish(self, *, embed: dict[str, Any] | None, content: str | None, view: Literal["clone"] | None) -> None:
        """Edit the tapped message: ``view="clone"`` rebinds the ack's clone (or a new disabled one); ``view=None``
        binds a disabled clone with no slot button."""
        return await _surface(self, "finish", embed, content, view)

    async def reply_ephemeral(self, text: str) -> None:
        """Send ``text`` as an ephemeral reply (the first response, or a followup after one)."""
        return await _surface(self, "reply_ephemeral", None, text, None)


async def _surface(tap: TapContext, op: str, embed: object, content: object, flag: object) -> None:
    """The frame app code sees in a TapError's traceback: it holds tap, op, the app's own arguments, their plain copy
    and a str only (no discord object). No ``try``: the raise is outside any except block."""
    args, text = _plain(op, embed, content, flag)
    if text is None:
        text = _order_refusal(tap, op)
    if text is None:
        text = await _attempt(tap, op, args)
    if text is not None:
        raise TapError(text) from None
    return None


def _is_leaf(t: type) -> bool:
    return t is str or t is int or t is float or t is bool or t is type(None)


def _plain_tree(value: Any, depth: int) -> Any:
    """An exact-builtin copy of a JSON-plain tree (dict with str keys, list/tuple, str, int, float, bool, None), or
    ``_FAILED``. Only ``type(x) is ...`` checks and exact-builtin operations: no app method runs."""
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
        items: list[Any] = []
        for v in value:
            c = _plain_tree(v, depth + 1)
            if c is _FAILED:
                return _FAILED
            items.append(c)
        return items
    return _FAILED


def _plain(op: str, embed: object, content: object, flag: object) -> tuple[tuple[Any, ...], str | None]:
    """The app's arguments as exact builtins, in a frame that holds no discord object, or the refusal text. Never
    raises; runs no method of an app object (exact-type checks only)."""
    try:
        if op == "reply_ephemeral":
            if type(content) is not str:
                return (), "TapContext.reply_ephemeral: text must be a str; nothing was sent."
            return (None, content, None), None
        if embed is not None and type(embed) is not dict:
            return (), f"TapContext.{op}: embed must be a dict or None; nothing was sent."
        tree = None if embed is None else _plain_tree(embed, 0)
        if tree is _FAILED:
            return (), (
                f"TapContext.{op}: embed must hold str keys and dict, list, str, int, float, bool or None "
                "values only; nothing was sent."
            )
        if content is not None and type(content) is not str:
            return (), f"TapContext.{op}: content must be a str or None; nothing was sent."
        if op == "ack" and type(flag) is not bool:
            return (), "TapContext.ack: disabled must be a bool; nothing was sent."
        if op == "finish" and not (flag is None or (type(flag) is str and flag == "clone")):
            return (), 'TapContext.finish: view must be "clone" or None; nothing was sent.'
        return (tree, content, flag), None
    except Exception:  # noqa: BLE001 - defensive: exact-type code cannot raise short of MemoryError
        return (), f"TapContext.{op}: its arguments could not be read; nothing was sent."


async def _attempt(tap: TapContext, op: str, args: tuple[Any, ...]) -> str | None:
    """Runs one operation and RETURNS its failure text (never raises), so no frame holding the interaction is ever
    on a TapError's traceback: the caught exception is detached first, then described (guarded)."""
    state = _state_of(tap)
    if state is None:
        return f"TapContext.{op}: this tap is closed (on_tap returned); nothing was sent."
    embed, content, flag = args
    try:
        await _OPS[op](state, embed, content, flag)
    except Exception as exc:  # noqa: BLE001 - every failure becomes text
        _detach(exc)
        try:
            text = _describe(op, exc)
        except Exception:  # noqa: BLE001 - past the boundary only the one TapError
            text = _fallback(op, exc)
        return text
    return None


def _order_refusal(tap: TapContext, op: str) -> str | None:
    """finish edits only after ack or as the first response: after an ephemeral reply, ``@original`` is the reply,
    not the tapped card (discord.py 2.7.1 edit_original_response), so finish is refused and nothing is sent."""
    state = _state_of(tap)
    if op == "finish" and state is not None and state.first == "reply":
        return "TapContext.finish: the tap's response was an ephemeral reply; finish edits only after ack; nothing was sent."
    return None


_HUB_PREFIXES = ("yahir_reusable_bot.", "discord.")


def _is_hub_frame(frame: Any) -> bool:
    name = dict.get(frame.f_globals, "__name__")
    return type(name) is str and (name == "discord" or name.startswith(_HUB_PREFIXES))


def _detach(exc: BaseException) -> None:
    """Called in ``_attempt``'s except block on the exception it caught. (1) Reads its traceback, then sets its
    ``__traceback__``, ``__cause__`` and ``__context__`` to None through BaseException's own descriptors (no method of
    an app exception runs), in their own step, BEFORE any frame check. (2) Reads ``tb.tb_next`` and drops ``tb``, then
    walks under a separate ``try`` and clears the LEADING RUN of hub and discord.py frames below ``_attempt`` (they
    have finished; ``_attempt``'s own entry is executing and is skipped; the run stops at the first app frame, so the
    app's own frames keep their locals). A frame check that raises only ends the walk. Never raises an Exception."""
    try:
        tb = BaseException.__traceback__.__get__(exc)  # pyright: ignore[reportOptionalMemberAccess, reportAttributeAccessIssue]
        BaseException.__traceback__.__set__(exc, None)  # pyright: ignore[reportOptionalMemberAccess, reportAttributeAccessIssue]
        BaseException.__cause__.__set__(exc, None)  # pyright: ignore[reportOptionalMemberAccess, reportAttributeAccessIssue]
        BaseException.__context__.__set__(exc, None)  # pyright: ignore[reportOptionalMemberAccess, reportAttributeAccessIssue]
    except Exception:  # noqa: BLE001 - defensive: C-level descriptors on a BaseException cannot fail
        return
    try:
        nxt = None if tb is None else tb.tb_next
        tb = None  # the walk holds no link to _attempt's frame (r11)
        while nxt is not None and _is_hub_frame(nxt.tb_frame):
            try:
                nxt.tb_frame.clear()
            except RuntimeError:  # an executing or suspended frame: none below _attempt, kept as a guard
                pass
            nxt = nxt.tb_next
    except Exception:  # a raising frame check ends the walk (r10)
        pass


def _name_of(cls: type) -> str:
    """A class's own name, read through type's C getter (no metaclass attribute runs) and copied to an exact str."""
    return str.__str__(type.__dict__["__name__"].__get__(cls))  # exact str copy: no app method runs (r11)


def _describe(op: str, exc: BaseException) -> str:
    """Failure text from the exception's class name and its RAW args (only when every arg is an exact str or int),
    formatted by ``BaseException.__str__`` (never the class's own ``__str__``). Runs no app method. It MAY raise on a
    value it cannot format (an int arg over the int-to-str digit limit): ``_attempt`` guards it (``_fallback``)."""
    name = _name_of(type(exc))
    raw = BaseException.args.__get__(exc)  # pyright: ignore[reportAttributeAccessIssue]
    detail = ""
    if all(type(a) is str or type(a) is int for a in raw):
        detail = BaseException.__str__(exc)[:300]
    return (f"TapContext.{op} failed: {name}: {detail}" if detail else f"TapContext.{op} failed: {name}")[:300]


def _fallback(op: str, exc: BaseException) -> str:
    """The fixed text when ``_describe`` raised: ``TapContext.<op> failed: <Name>`` (cut to 100 characters), or the
    bare ``TapContext.<op> failed``. Never raises."""
    try:
        return f"TapContext.{op} failed: {_name_of(type(exc))[:100]}"
    except Exception:  # noqa: BLE001 - no app value is left to read
        return f"TapContext.{op} failed"


def _embed(embed: Any) -> discord.Embed | None:
    """``embed`` is already an exact dict tree (``_plain``) or None; discord.py builds the Embed from it."""
    if embed is None:
        return None
    return discord.Embed.from_dict(embed)


def _render(kit: PanelKit, disabled: bool, mode: str) -> PanelCloneView:
    token = _TAP_RENDER.set((asyncio.current_task(), mode))
    try:
        return kit.build_render_view(disabled=disabled)
    finally:
        _TAP_RENDER.reset(token)


async def _op_ack(state: _TapState, embed: Any, content: Any, disabled: Any) -> None:
    clone = _render(state.kit, disabled is True, "labels")
    await state.interaction.response.edit_message(
        content=content,
        embed=_embed(embed),
        view=_bindable(clone, state.kit),  # S7 (ack)
    )
    state.clone = clone
    state.first = "edit"


async def _op_finish(state: _TapState, embed: Any, content: Any, view: Any) -> None:
    if not (view is None or (type(view) is str and view == "clone")):
        raise TypeError('finish takes "clone" or None')  # defensive: _plain refused it already
    interaction = state.interaction
    clone = state.clone if view is not None else None
    if clone is None:
        clone = _render(state.kit, True, "labels" if view is not None else "none")
    if interaction.response.is_done():
        await interaction.edit_original_response(
            content=content,
            embed=_embed(embed),
            view=_bindable(clone, state.kit),  # S8 (finish after a response)
        )
    else:
        await interaction.response.edit_message(
            content=content,
            embed=_embed(embed),
            view=_bindable(clone, state.kit),  # S9 (finish as the first response)
        )
        state.first = "edit"
    if view is not None:
        state.clone = clone  # "clone" only: finish(view=None)'s no-slot clone is never kept (r9)


async def _op_reply(state: _TapState, embed: Any, text: Any, flag: Any) -> None:
    interaction = state.interaction
    if interaction.response.is_done():
        await interaction.followup.send(text, ephemeral=True)
        return
    await interaction.response.send_message(text, ephemeral=True)
    state.first = "reply"


_OPS: dict[str, Callable[[_TapState, Any, Any, Any], Awaitable[None]]] = {
    "ack": _op_ack,
    "finish": _op_finish,
    "reply_ephemeral": _op_reply,
}


def _open_tap(interaction: Any, kit: PanelKit) -> TapContext:
    tap = TapContext(int(interaction.user.id), int(interaction.message.id))
    tap._token = next(_TAP_TOKENS)
    _TAP_STATE[tap._token] = _TapState(interaction, kit)
    return tap


def _state_of(tap: TapContext) -> _TapState | None:
    """The open tap's state, or None. Exact types only: an unbound call with another object, or a ``_token`` slot the
    app rewrote to a non-int, runs no app method. An unset slot reads as None: the tap is closed."""
    if type(tap) is not TapContext:
        return None
    token = getattr(tap, "_token", None)  # an unset slot reads as None: the tap is closed
    return dict.get(_TAP_STATE, token) if type(token) is int else None


async def _run_tap(on_tap: OnTap, tap: TapContext, index: int) -> None:
    """Holds on_tap, tap, index and the tap's int token only, and catches every Exception: one that leaves on_tap
    stops here. The token is read ONCE, before on_tap runs, and the close pops by it."""
    token = tap._token  # read once, before on_tap runs; the close pops by this int
    try:
        await on_tap(tap, index)
    except Exception as exc:  # noqa: BLE001 - never reaches discord.py's frames
        _quiet_log("slot on_tap raised", index, exc)
    finally:
        _TAP_STATE.pop(token, None)


def _kit_of(view: object) -> PanelKit | None:
    if type(view) is PanelCloneView:
        owner = getattr(view, "_owner", None)
        return owner if type(owner) is PanelKit else None
    if type(view) is PanelKit:
        return view
    return None


class _SlotButton(discord.ui.Button):
    """A hub-owned slot button: ``custom_id`` = marker + prefix + its 1-based index, five per row."""

    def __init__(self, index: int, on_tap: OnTap, *, marker: str, prefix: str, label: str, primary: bool) -> None:
        super().__init__(
            label=label,
            style=discord.ButtonStyle.primary if primary else discord.ButtonStyle.secondary,
            custom_id=f"{marker}{prefix}{index}",
            row=(index - 1) // _PER_ROW,
        )
        self._index = index
        self._on_tap = on_tap

    async def callback(self, interaction: discord.Interaction) -> None:
        kit = _kit_of(self.view)
        if kit is None:
            _quiet_log("slot tap refused (not a panel view)", self.custom_id)
            return
        if interaction.message is None or not interaction.user:
            _quiet_log("slot tap refused (no message or no user)", self.custom_id)
            return
        tap = _open_tap(interaction, kit)
        await _run_tap(self._on_tap, tap, self._index)


def _label_specs(raw: object, count: int) -> list[tuple[str, bool] | None] | str:
    """The fixed labels shape, checked with exact types only (no app method runs); a NEW list, or the rule text."""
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


def _labels_result(labels: SlotLabels, selection: Any, count: int) -> list[tuple[str, bool] | None] | str:
    """The one frame that calls app ``labels`` and reads its result; an exception from either stops here (its
    traceback holds this frame and the app's own frames only)."""
    try:
        return _label_specs(labels(selection), count)
    except Exception as exc:  # noqa: BLE001 - the class name only (_quiet_log)
        _quiet_log("slot labels raised", count, exc)
        return "slot_contributor: labels raised; no slot was rendered"


def _slot_specs(labels: SlotLabels, selection: Any, count: int) -> list[tuple[str, bool] | None]:
    got = _labels_result(labels, selection, count)
    if isinstance(got, str):  # the hub's own rule text (exact str)
        raise TypeError(got)
    return got


def slot_contributor(
    *, marker: str, prefix: str, count: int, labels: SlotLabels, on_tap: OnTap
) -> ItemContributor:
    """An :data:`ItemContributor` of ``count`` hub-owned slot buttons (``f"{marker}{prefix}{i}"``, i = 1..count, five
    per row). Canonical builds carry all ``count`` slots labelled ``1..count``; a TapContext's ``ack`` /
    ``finish(view="clone")`` render them from ``labels(selection)``: a list of exactly ``count`` entries, each
    ``(label: str, primary: bool)`` or ``None`` (no button). A tap that passed the kit's gate runs
    ``await on_tap(tap, i)``. ``ValueError`` / ``TypeError`` on a bad argument."""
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

    def contribute(selection: SelectedContext[Any]) -> list[discord.ui.Item[Any]]:
        mode = _render_mode()
        if mode == "none":
            return []
        if mode == "labels":
            specs = _slot_specs(labels, selection, count)
        else:
            specs = [(str(i), False) for i in range(1, count + 1)]
        items: list[discord.ui.Item[Any]] = []
        for i, spec in enumerate(specs, 1):
            if spec is None:
                continue
            items.append(_SlotButton(i, on_tap, marker=marker, prefix=prefix, label=spec[0], primary=spec[1]))
        return items

    return contribute
