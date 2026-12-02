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
  labels_direct       the contributor calls ``labels`` with no catching frame of its own
  ack_plain_view      ack binds a plain discord.ui.View holding the clone's items, not the kit's clone
  finish_fresh        finish(view="clone") builds a new clone instead of rebinding the ack's
  reply_response_only reply_ephemeral always uses interaction.response (fails after ack)
  raw_errors          no conversion: discord.py exceptions leave ack/finish/reply_ephemeral as they are
  labels_none_kept    a None slot still renders a button
  ids_zero_based      custom ids use i - 1
  canonical_calls_labels  the canonical build calls ``labels`` too
  no_host_check       the button callback does not require its view to be exactly the kit or its clone
  keep_state          the tap's private state is not dropped when on_tap returns
"""

from __future__ import annotations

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
_FAILED = object()

# Set only while a TapContext builds its clone: the contributor then reads ``labels`` ("rendering");
# every other build (the PanelKit ctor, setup_hook's and summon's clones, the kit's own re-renders) is canonical.
_TAP_RENDER: ContextVar[bool] = ContextVar("_TAP_RENDER", default=False)


class TapError(Exception):
    """The one failure type of the tap path: text only."""

    def __init__(self, text: str) -> None:
        super().__init__(str(text))


class _TapState:
    __slots__ = ("interaction", "kit", "clone")

    def __init__(self, interaction: Any, kit: PanelKit) -> None:
        self.interaction = interaction
        self.kit = kit
        self.clone: PanelCloneView | None = None


_TAP_STATE: "weakref.WeakKeyDictionary[TapContext, _TapState]" = weakref.WeakKeyDictionary()


class TapContext:
    """What on_tap gets: user_id, message_id, ack, finish, reply_ephemeral. Nothing else is public."""

    __slots__ = ("_user_id", "_message_id", "_spare", "__weakref__")

    def __init__(self, user_id: int, message_id: int) -> None:
        self._user_id = user_id
        self._message_id = message_id

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def message_id(self) -> int:
        return self._message_id

    async def ack(self, *, embed: Mapping[str, Any] | None, content: str | None, disabled: bool = True) -> None:
        return await _surface(self, "ack", embed, content, disabled)

    async def finish(self, *, embed: Mapping[str, Any] | None, content: str | None, view: str | None = "clone") -> None:
        return await _surface(self, "finish", embed, content, view)

    async def reply_ephemeral(self, text: str) -> None:
        return await _surface(self, "reply_ephemeral", None, text, None)


async def _surface(tap: TapContext, op: str, embed: Any, content: Any, flag: Any) -> None:
    """The frame app code sees in a traceback: it holds tap, op, embed, content, flag and a str only."""
    if _v("reach_frame"):
        held = _TAP_STATE.get(tap)  # noqa: F841 - the variant keeps the tap's state in the raising frame
    if _v("raw_errors"):
        await _OPS[op](_TAP_STATE[tap], embed, content, flag)
        return None
    if _v("reach_context") or _v("reach_cause"):
        try:
            await _OPS[op](_TAP_STATE[tap], embed, content, flag)
        except Exception as exc:
            if _v("reach_cause"):
                raise TapError(_describe(op, exc)) from exc
            raise TapError(_describe(op, exc)) from None
        return None
    text, result, carried = await _attempt(tap, op, embed, content, flag)
    if text is not None:
        if _v("carry_args"):
            err = TapError(text)
            err.args = (text, carried)
            raise err from None
        raise TapError(text) from None
    if _v("reach_return"):
        return result
    return None


async def _attempt(tap: TapContext, op: str, embed: Any, content: Any, flag: Any) -> tuple[str | None, Any, Any]:
    """Runs one operation; RETURNS its failure text (never raises), so no frame holding the interaction is
    ever on a TapError's traceback."""
    state = _TAP_STATE.get(tap)
    if state is None:
        return f"TapContext.{op}: this tap is closed (on_tap returned); nothing was sent.", None, None
    try:
        result = await _OPS[op](state, embed, content, flag)
    except Exception as exc:  # noqa: BLE001 - every failure becomes text
        return _describe(op, exc), None, (exc if _v("carry_args") else None)
    return None, (result if _v("reach_return") else None), None


def _describe(op: str, exc: BaseException) -> str:
    return f"TapContext.{op} failed: {type(exc).__name__}: {exc}"[:300]


def _embed(embed: Any) -> Any:
    if embed is None:
        return None
    if isinstance(embed, Mapping):
        return discord.Embed.from_dict(dict(embed))
    raise TypeError(f"embed must be a dict or None; got {type(embed).__name__}")


def _render(kit: PanelKit, disabled: bool) -> PanelCloneView:
    token = _TAP_RENDER.set(True)
    try:
        return kit.build_render_view(disabled=disabled)
    finally:
        _TAP_RENDER.reset(token)


async def _op_ack(state: _TapState, embed: Any, content: Any, disabled: Any) -> Any:
    clone = _render(state.kit, bool(disabled))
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
    return result


async def _op_finish(state: _TapState, embed: Any, content: Any, view: Any) -> Any:
    if view not in ("clone", None):
        raise TypeError(f'finish(view=...) takes "clone" or None; got {view!r}')
    interaction = state.interaction
    if view is None:
        if interaction.response.is_done():
            return await interaction.edit_original_response(content=content, embed=_embed(embed))
        return await interaction.response.edit_message(content=content, embed=_embed(embed))
    clone = state.clone
    if clone is None or _v("finish_fresh"):
        clone = _render(state.kit, True)
    if interaction.response.is_done():
        result = await interaction.edit_original_response(
            content=content, embed=_embed(embed), view=_bindable(clone, state.kit)
        )
    else:
        result = await interaction.response.edit_message(
            content=content, embed=_embed(embed), view=_bindable(clone, state.kit)
        )
    state.clone = clone
    return result


async def _op_reply(state: _TapState, _embed_unused: Any, text: Any, _flag: Any) -> Any:
    interaction = state.interaction
    if interaction.response.is_done() and not _v("reply_response_only"):
        return await interaction.followup.send(str(text), ephemeral=True)
    return await interaction.response.send_message(str(text), ephemeral=True)


_OPS = {"ack": _op_ack, "finish": _op_finish, "reply_ephemeral": _op_reply}


def _open_tap(interaction: Any, kit: PanelKit) -> TapContext:
    tap = TapContext(int(interaction.user.id), int(interaction.message.id))
    _TAP_STATE[tap] = _TapState(interaction, kit)
    if _v("reach_attr"):
        tap._spare = interaction
    if _v("reach_closure"):
        tap._spare = lambda: interaction
    return tap


async def _run_tap(on_tap: Callable[..., Any], tap: TapContext, index: int) -> None:
    """Holds on_tap, tap and index only, and catches every Exception: one that leaves on_tap stops here."""
    try:
        await on_tap(tap, index)
    except Exception:  # noqa: BLE001 - logged by the build; never reaches discord.py's frames
        pass
    finally:
        if not _v("keep_state"):
            _TAP_STATE.pop(tap, None)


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
            return  # the build logs "slot tap refused (not a panel view)"
        if interaction.message is None or not interaction.user:
            return
        tap = _open_tap(interaction, kit)  # type: ignore[arg-type]
        if _v("no_run_tap"):
            try:
                await self._on_tap(tap, self._index)
            finally:
                _TAP_STATE.pop(tap, None)
            return
        await _run_tap(self._on_tap, tap, self._index)


def _labels_result(labels: Callable[[Any], Any], selection: Any) -> Any:
    """The one frame that calls app ``labels``; an exception from it stops here (its traceback holds this
    frame and the app's own frames only)."""
    try:
        return labels(selection)
    except Exception:  # noqa: BLE001
        return _FAILED


def _slot_specs(labels: Callable[[Any], Any], selection: Any, count: int) -> list[tuple[str, bool] | None]:
    raw = labels(selection) if _v("labels_direct") else _labels_result(labels, selection)
    if raw is _FAILED:
        raise TypeError("slot_contributor: labels raised; no slot was rendered")
    if not isinstance(raw, (list, tuple)) or len(raw) != count:
        raise TypeError(f"slot_contributor: labels must return a list of {count} entries")
    out: list[tuple[str, bool] | None] = []
    for spec in raw:
        if spec is None:
            out.append(None)
            continue
        if (
            not isinstance(spec, tuple) or len(spec) != 2 or not isinstance(spec[0], str)
            or not spec[0] or not isinstance(spec[1], bool)
        ):
            raise TypeError("slot_contributor: each labels entry is (label: str, primary: bool) or None")
        out.append((spec[0], spec[1]))
    return out


def slot_contributor(
    *, marker: str, prefix: str, count: int, labels: Callable[[Any], Any], on_tap: Callable[..., Any]
) -> Callable[[Any], list[discord.ui.Item]]:
    if not (isinstance(count, int) and 1 <= count <= _MAX_SLOTS):
        raise ValueError(f"slot_contributor: count must be 1..{_MAX_SLOTS}")

    def contribute(selection: Any) -> list[discord.ui.Item]:
        if _TAP_RENDER.get() or _v("canonical_calls_labels"):
            specs = _slot_specs(labels, selection, count)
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
