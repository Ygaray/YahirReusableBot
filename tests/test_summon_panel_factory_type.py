"""Pre-check item 2 — ``summon_panel`` refuses a ``panel_factory()`` result that is not a PanelKit.

``panel_factory()`` is the one view-binding site in ``gateway.py`` that does not go through the
gated clone constructor. A plain ``discord.ui.View`` posted there has discord.py's default
``interaction_check`` (``True``), so every control on the fresh panel message would be open to
any user. The hub closes that door at runtime: a non-PanelKit result raises ``TypeError``
BEFORE any Discord write (no send, no pin, no delete). v0.4.0 narrows the annotation to
``Callable[[], PanelKit]`` (HF-Q4); these rows pass wrong types on purpose, to pin the runtime
refusal that annotations cannot give. Synthetic fakes only; no network.
"""
from __future__ import annotations

import asyncio
import types
from typing import Any

import discord
import pytest

from yahir_reusable_bot.discord.gateway import summon_panel
from yahir_reusable_bot.discord.panelkit import DispatchOutcome, PanelCloneView, PanelKit
from yahir_reusable_bot.discord.selection import SelectedContext


def make_panel() -> PanelKit:
    async def _dispatch(name: str, selection: Any) -> DispatchOutcome:
        return DispatchOutcome(reply="r")

    def _render(reply: Any, render_arg: Any) -> discord.Embed:
        return discord.Embed(description="ok")

    return PanelKit(
        registry=types.SimpleNamespace(by_name={"status": object()}),
        command_names=("status",),
        marker="mk:",
        operator_id=111,
        selection=SelectedContext(None),
        contributors=[],
        render=_render,
        dispatch=_dispatch,
        labels={"status": "Status"},
        command_rows={"status": 1},
    )


class _Msg:
    def __init__(self) -> None:
        self.deleted = False
        self.pinned = False

    async def delete(self) -> None:
        self.deleted = True

    async def pin(self) -> None:
        self.pinned = True


class _Channel:
    id = 424242

    def __init__(self, owned: list[_Msg], fresh: _Msg) -> None:
        self._owned = owned
        self._fresh = fresh
        self.sends: list[dict] = []

    async def pins(self):
        for m in self._owned:
            yield m

    async def send(self, **kwargs: Any) -> _Msg:
        self.sends.append(kwargs)
        return self._fresh


def _run(channel: _Channel, factory: Any, calls: list[str]) -> None:
    async def _created() -> None:
        calls.append("created")

    async def _resummoned() -> None:
        calls.append("resummoned")

    async def _strays(n: int) -> None:
        calls.append(f"strays:{n}")

    asyncio.run(
        summon_panel(
            channel=channel,
            bot_user=object(),
            idle_embed=discord.Embed(description="idle"),
            panel_factory=factory,
            is_owned=lambda m: True,
            on_created=_created,
            on_resummoned=_resummoned,
            on_strays_cleaned=_strays,
        )
    )


@pytest.mark.parametrize(
    "factory",
    [
        pytest.param(lambda: discord.ui.View(timeout=None), id="plain-view"),
        pytest.param(lambda: make_panel().build_render_view(), id="render-clone"),
        pytest.param(lambda: object(), id="not-a-view"),
    ],
)
def test_non_panelkit_factory_is_refused_before_any_write(
    factory: Any, request: pytest.FixtureRequest
) -> None:
    old = _Msg()
    fresh = _Msg()
    channel = _Channel([old], fresh)
    calls: list[str] = []

    with pytest.raises(TypeError, match=r"panel_factory must return a PanelKit") as err:
        _run(channel, factory, calls)
    # Review r2 item 5: pin the WHOLE refusal text. It changed in the r1 fold (r0 ended
    # "Nothing was posted."; the shared door helper now ends "Nothing was registered or
    # posted."), so a consumer matching on it must match this exact string.
    got = {"plain-view": "View", "render-clone": "PanelCloneView", "not-a-view": "object"}[
        request.node.callspec.id
    ]
    assert str(err.value) == (
        "summon_panel: panel_factory must return a PanelKit (the operator-gated panel "
        f"view); got {got}. Nothing was registered or posted."
    )

    assert channel.sends == []  # nothing posted
    assert fresh.pinned is False  # nothing pinned
    assert old.deleted is False  # the live panel is untouched
    assert calls == []  # no operator feedback for a refused summon


def test_panelkit_factory_still_posts_pins_and_replaces_exactly_as_before() -> None:
    """v2 (E1): the posted view is a PanelCloneView owned by the factory's panel, built on the
    running loop; pin, delete and operator feedback are unchanged."""
    old = _Msg()
    fresh = _Msg()
    channel = _Channel([old], fresh)
    calls: list[str] = []
    built: list[PanelKit] = []

    def factory() -> PanelKit:
        built.append(make_panel())
        return built[-1]

    _run(channel, factory, calls)

    assert len(built) == 1
    assert len(channel.sends) == 1
    sent = channel.sends[0]["view"]
    assert type(sent) is PanelCloneView, f"sends[0]['view'] is {type(sent).__name__}"
    assert channel.sends[0]["view"].owner is built[0]
    assert channel.sends[0]["embed"].description == "idle"
    assert fresh.pinned is True
    assert old.deleted is True
    assert calls == ["resummoned"]
