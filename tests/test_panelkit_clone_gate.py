"""FR-069 — the render-clone view must carry the operator gate and the error backstop.

discord.py 2.7.1 binds the view passed to ``edit_message`` / ``edit_original_response`` to
the panel message, and ``View._scheduled_task`` (view.py:587-600) runs the
``interaction_check`` and ``on_error`` of the view that OWNS the tapped item. Before the fix
``PanelKit._build_clone_view`` returned a plain ``discord.ui.View`` — default
``interaction_check`` is ``True`` — so after the operator's first tap ANY user who could see
the message could use every control, and a raising callback skipped PanelKit's backstop.

Every row below drives the clone exactly the way discord.py does
(``view._scheduled_task(item, interaction)``) against synthetic fakes — no network.
"""
from __future__ import annotations

import asyncio
import types
from typing import Any

import discord
import pytest
from structlog.testing import capture_logs

from yahir_reusable_bot.discord.panelkit import DispatchOutcome, PanelCloneView, PanelKit
from yahir_reusable_bot.discord.selection import SelectedContext

MARKER = "mk:"  # neutral placeholder marker
OPERATOR_ID = 111
NON_OPERATOR_ID = 222
REJECT_TEXT = "This panel is in use by someone else."
ERROR_TEXT = "Sorry — something went wrong."


class _User:
    def __init__(self, id: int, bot: bool = False) -> None:
        self.id = id
        self.bot = bot


class _FalsySentinel:
    def __bool__(self) -> bool:
        return False


class _Response:
    def __init__(self) -> None:
        self.sent: list[tuple[tuple, dict]] = []
        self.edits: list[dict] = []

    async def send_message(self, *args: Any, **kwargs: Any) -> None:
        self.sent.append((args, kwargs))

    async def edit_message(self, **kwargs: Any) -> None:
        self.edits.append(kwargs)

    def is_done(self) -> bool:
        return bool(self.edits or self.sent)


class _Interaction:
    def __init__(self, user: Any, custom_id: str = f"{MARKER}cmd:status") -> None:
        self.user = user
        self.data = {"custom_id": custom_id, "component_type": 2}
        self.message = None
        self.response = _Response()
        self.original_edits: list[dict] = []

    async def edit_original_response(self, **kwargs: Any) -> None:
        self.original_edits.append(kwargs)


class _Probe(discord.ui.Button):
    """A contributor item whose callback records that it ran (or raises)."""

    def __init__(self, hits: list[int], *, raises: bool = False) -> None:
        super().__init__(label="Probe", custom_id=f"{MARKER}probe", row=0)
        self._hits = hits
        self._raises = raises

    async def callback(self, interaction: Any) -> None:
        self._hits.append(1)
        if self._raises:
            raise RuntimeError("synthetic callback failure")


def _panel(
    *, hits: list[int], outcome: DispatchOutcome | None = None, dispatch_raises: bool = False,
    probe_raises: bool = False,
) -> PanelKit:
    registry = types.SimpleNamespace(by_name={"status": object()})

    async def _dispatch(name: str, selection: Any) -> DispatchOutcome:
        if dispatch_raises:
            raise RuntimeError("synthetic dispatch failure")
        return outcome or DispatchOutcome(reply="r")

    def _render(reply: Any, render_arg: Any) -> discord.Embed:
        return discord.Embed(description="ok")

    return PanelKit(
        registry=registry,
        command_names=("status",),
        marker=MARKER,
        operator_id=OPERATOR_ID,
        selection=SelectedContext(None),
        contributors=[lambda sel: [_Probe(hits, raises=probe_raises)]],
        render=_render,
        dispatch=_dispatch,
        labels={"status": "Status"},
        command_rows={"status": 1},
    )


def _clone_from(source: str, hits: list[int], *, probe_raises: bool = False) -> discord.ui.View:
    """Run an operator tap through ``on_command`` and return the view the fake captured."""
    if source == "error_message":
        panel = _panel(hits=hits, outcome=DispatchOutcome(error_message="bad pick"),
                       probe_raises=probe_raises)
    elif source == "safe_error_edit":
        panel = _panel(hits=hits, dispatch_raises=True, probe_raises=probe_raises)
    else:
        panel = _panel(hits=hits, probe_raises=probe_raises)
    tap = _Interaction(_User(OPERATOR_ID))
    asyncio.run(panel.on_command(tap, "status"))
    if source == "cue":
        view = tap.response.edits[0]["view"]
    else:
        view = tap.original_edits[-1]["view"]
        if source == "safe_error_edit":
            assert tap.original_edits[-1]["content"] == ERROR_TEXT
    assert isinstance(view, discord.ui.View)
    return view


def _item(view: discord.ui.View, custom_id: str) -> Any:
    return next(c for c in view.children if getattr(c, "custom_id", None) == custom_id)


SOURCES = ["cue", "success", "error_message", "safe_error_edit"]


@pytest.mark.parametrize("source", SOURCES)
@pytest.mark.parametrize("cid", [f"{MARKER}probe", f"{MARKER}cmd:status"])
def test_clone_rejects_non_operator_with_canonical_ephemeral_and_log(source: str, cid: str):
    hits: list[int] = []
    clone = _clone_from(source, hits)
    item = _item(clone, cid)
    item.disabled = False  # the cue clone is disabled cosmetically; the gate must still hold
    hits.clear()
    tap = _Interaction(_User(NON_OPERATOR_ID), custom_id=cid)
    with capture_logs() as logs:
        asyncio.run(clone._scheduled_task(item, tap))
    assert hits == [], "callback reached past the operator gate"
    assert tap.response.edits == [] and tap.original_edits == []
    assert tap.response.sent == [((REJECT_TEXT,), {"ephemeral": True})]
    rejects = [e for e in logs if e["event"] == "panel reject (non-operator)"]
    assert len(rejects) == 1 and rejects[0]["user_id"] == NON_OPERATOR_ID


@pytest.mark.parametrize("source", SOURCES)
def test_clone_rejects_bot_user_silently_with_log(source: str):
    hits: list[int] = []
    clone = _clone_from(source, hits)
    hits.clear()
    tap = _Interaction(_User(OPERATOR_ID, bot=True), custom_id=f"{MARKER}probe")
    with capture_logs() as logs:
        asyncio.run(clone._scheduled_task(_item(clone, f"{MARKER}probe"), tap))
    assert hits == []
    assert tap.response.sent == []
    assert [e["event"] for e in logs].count("panel reject (bot)") == 1


@pytest.mark.parametrize("source", SOURCES)
@pytest.mark.parametrize("user", [None, _FalsySentinel()], ids=["none", "missing"])
def test_clone_rejects_missing_user_with_log(source: str, user: Any):
    hits: list[int] = []
    clone = _clone_from(source, hits)
    hits.clear()
    tap = _Interaction(user, custom_id=f"{MARKER}probe")
    with capture_logs() as logs:
        asyncio.run(clone._scheduled_task(_item(clone, f"{MARKER}probe"), tap))
    assert hits == []
    assert tap.response.sent == []
    assert [e["event"] for e in logs].count("panel reject (no user)") == 1


@pytest.mark.parametrize("source", SOURCES)
def test_clone_callback_failure_reaches_panelkit_on_error_backstop(source: str):
    hits: list[int] = []
    clone = _clone_from(source, hits, probe_raises=True)
    hits.clear()
    tap = _Interaction(_User(OPERATOR_ID), custom_id=f"{MARKER}probe")
    with capture_logs() as logs:
        asyncio.run(clone._scheduled_task(_item(clone, f"{MARKER}probe"), tap))
    assert hits == [1]
    assert [e["event"] for e in logs].count("panel view on_error backstop") == 1
    assert tap.original_edits and tap.original_edits[-1]["content"] == ERROR_TEXT


@pytest.mark.parametrize("source", SOURCES)
def test_clone_still_lets_the_operator_through(source: str):
    """Edge: the gate must not over-close — the operator's tap reaches the callback."""
    hits: list[int] = []
    clone = _clone_from(source, hits)
    hits.clear()
    tap = _Interaction(_User(OPERATOR_ID), custom_id=f"{MARKER}probe")
    asyncio.run(clone._scheduled_task(_item(clone, f"{MARKER}probe"), tap))
    assert hits == [1]


def test_public_render_view_helper_is_gated_persistent_and_canonical_order():
    """Edge: consumers that re-render (e.g. a select) use a public helper — never a
    hand-built ungated View. It keeps timeout=None and the canonical custom_id order."""
    hits: list[int] = []
    panel = _panel(hits=hits)

    async def _main() -> None:  # on the bot loop (review r1 C1: off-loop now refuses)
        view = panel.build_render_view()
        assert view.timeout is None
        assert [c.custom_id for c in view.children] == [c.custom_id for c in panel.children]
        assert all(c.disabled for c in panel.build_render_view(disabled=True).children)
        tap = _Interaction(_User(NON_OPERATOR_ID), custom_id=f"{MARKER}probe")
        assert await view.interaction_check(tap) is False

    asyncio.run(_main())


def test_clone_on_error_chain_never_reraises_when_the_error_edit_fails():
    """Edge (plan-check finding 5): the clone's delegated on_error runs _safe_error_edit,
    which builds another clone; if that edit itself raises, nothing escapes."""
    hits: list[int] = []
    clone = _clone_from("success", hits, probe_raises=True)

    class _BrokenEdit(_Interaction):
        async def edit_original_response(self, **kwargs: Any) -> None:
            raise RuntimeError("synthetic edit failure")

    tap = _BrokenEdit(_User(OPERATOR_ID), custom_id=f"{MARKER}probe")
    with capture_logs() as logs:
        asyncio.run(clone._scheduled_task(_item(clone, f"{MARKER}probe"), tap))  # no raise
    events = [e["event"] for e in logs]
    assert events.count("panel view on_error backstop") == 1
    assert tap.response.sent == [((ERROR_TEXT,), {"ephemeral": True})]


def test_clone_exposes_its_owner_so_a_callback_can_re_render_gated():
    """Edge (verifier advisory A2): a consumer callback running on a clone gets
    ``self.view`` = the clone; it must reach the gated re-render path without a private
    attribute — ``clone.owner.build_render_view()``."""
    hits: list[int] = []
    panel = _panel(hits=hits)

    async def _main() -> None:  # on the bot loop (review r1 C1)
        clone = panel.build_render_view()
        assert clone.owner is panel
        again = clone.owner.build_render_view()
        tap = _Interaction(_User(NON_OPERATOR_ID), custom_id=f"{MARKER}probe")
        assert await again.interaction_check(tap) is False

    asyncio.run(_main())


def test_build_render_view_off_loop_fails_loudly():
    """Review r1 C1: a clone built with no running loop has no stop future (discord.py 2.7.1
    view.py:243-246) so ``_dispatch_item`` (view.py:622-624) drops every tap on it silently.
    ``build_render_view`` must refuse off-loop with a clear ``RuntimeError`` instead."""
    panel = _panel(hits=[])
    with pytest.raises(RuntimeError, match="build_render_view must be called on the bot"):
        panel.build_render_view()
    with pytest.raises(RuntimeError, match="build_render_view must be called on the bot"):
        panel._build_clone_view()  # the gated alias takes the same path


def test_build_render_view_on_loop_returns_a_dispatchable_clone():
    """Guard for C1: on the loop the clone is armed (a tap through _dispatch_item schedules)."""
    hits: list[int] = []
    panel = _panel(hits=hits)

    async def _main() -> None:
        clone = panel.build_render_view()
        tap = _Interaction(_User(OPERATOR_ID), custom_id=f"{MARKER}probe")
        task = clone._dispatch_item(_item(clone, f"{MARKER}probe"), tap)
        assert task is not None
        await task

    asyncio.run(_main())
    assert hits == [1]


class _Rerender(discord.ui.Button):
    """A consumer contributor that re-renders the panel message in place through the
    documented recipe: ``self.view.owner.build_render_view()``."""

    def __init__(self, rendered: list[Any]) -> None:
        super().__init__(label="Rerender", custom_id=f"{MARKER}rerender", row=0)
        self._rendered = rendered

    async def callback(self, interaction: Any) -> None:
        view = self.view.owner.build_render_view()
        await interaction.response.edit_message(view=view)
        self._rendered.append(view)


@pytest.mark.parametrize("bound_to", ["canonical", "clone"])
def test_documented_rerender_recipe_works_on_the_canonical_panel_and_a_clone(bound_to: str):
    """Review r1 D, R2-02: on every message the HUB binds, the tapped item's ``self.view`` is a
    clone (``PanelCloneView``, after a summon, a restart or a re-render); on a consumer's own
    self-bind of the panel it is the ``PanelKit`` itself. The documented recipe must not raise
    on either (before the fix: AttributeError -> on_error backstop)."""
    rendered: list[Any] = []

    async def _main() -> list[str]:
        panel = PanelKit(
            registry=types.SimpleNamespace(by_name={"status": object()}),
            command_names=("status",),
            marker=MARKER,
            operator_id=OPERATOR_ID,
            selection=SelectedContext(None),
            contributors=[lambda sel: [_Rerender(rendered)]],
            render=lambda reply, arg: discord.Embed(),
            dispatch=lambda name, sel: None,  # not reached
            labels={"status": "Status"},
            command_rows={"status": 1},
        )
        view = panel if bound_to == "canonical" else panel.build_render_view()
        tap = _Interaction(_User(OPERATOR_ID), custom_id=f"{MARKER}rerender")
        with capture_logs() as logs:
            await view._scheduled_task(_item(view, f"{MARKER}rerender"), tap)
        events = [e["event"] for e in logs]
        assert rendered, f"the documented recipe raised on the {bound_to} view: {events}"
        assert isinstance(rendered[-1], PanelCloneView) and rendered[-1].owner is panel
        assert tap.response.edits == [{"view": rendered[-1]}]
        return events

    assert "panel view on_error backstop" not in asyncio.run(_main())
