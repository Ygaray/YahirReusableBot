"""Review r1 item A1 — a ``DynamicItem`` contributor must not bypass the operator gate.

discord.py 2.7.1 ``ViewStore.add_view`` (view.py:949-955) stores a ``DynamicItem``'s
compiled ``custom_id`` template in a GLOBAL pattern map instead of the per-view dispatch
map. A tap whose ``custom_id`` matches the pattern is then run by
``ViewStore.schedule_dynamic_item_call`` (view.py:988-1055) on a fresh ``View.from_message``
view: only the item's OWN ``interaction_check`` runs, never the owning ``PanelKit``'s
``interaction_check`` or ``on_error``. So any non-operator could drive such an item. The hub
closes that route at the source: ``PanelKit`` construction (and every clone render, which
re-invokes the contributors) refuses a ``DynamicItem`` child with ``TypeError``.

Driven through the client's own ``ViewStore`` (no login, no network, synthetic ids).
"""
from __future__ import annotations

import asyncio
import types
from typing import Any

import discord
import pytest

from yahir_reusable_bot.discord.gateway import build_client
from yahir_reusable_bot.discord.panelkit import PanelKit
from yahir_reusable_bot.discord.selection import SelectedContext

MARKER = "mk:"
OPERATOR_ID = 111
NON_OPERATOR_ID = 222
DYN_ID = f"{MARKER}dyn:1"
_HITS: list[int] = []


class _Dyn(discord.ui.DynamicItem[discord.ui.Button], template=r"mk:dyn:(?P<n>\d+)"):
    """A synthetic dynamic button whose callback records the tapping user's id."""

    def __init__(self, n: int = 1) -> None:
        super().__init__(discord.ui.Button(label="Dyn", custom_id=f"{MARKER}dyn:{n}", row=0))

    @classmethod
    async def from_custom_id(cls, interaction: Any, item: Any, match: Any) -> "_Dyn":
        return cls(int(match["n"]))

    async def callback(self, interaction: Any) -> None:
        _HITS.append(interaction.user.id)


def _panel(contributors: list[Any]) -> PanelKit:
    async def _dispatch(name: str, selection: Any) -> Any:
        raise AssertionError("not reached")

    return PanelKit(
        registry=types.SimpleNamespace(by_name={"status": object()}),
        command_names=("status",),
        marker=MARKER,
        operator_id=OPERATOR_ID,
        selection=SelectedContext(None),
        contributors=contributors,
        render=lambda reply, arg: discord.Embed(),
        dispatch=_dispatch,
        labels={"status": "Status"},
        command_rows={"status": 1},
    )


def _message() -> Any:
    """A panel message as Discord would deliver it (one action row with the dynamic button)."""
    row = discord.components.ActionRow(
        {
            "type": 1,
            "components": [{"type": 2, "style": 1, "label": "Dyn", "custom_id": DYN_ID}],
        }
    )
    return types.SimpleNamespace(
        id=999, components=[row], flags=types.SimpleNamespace(components_v2=False)
    )


async def _noop(message: Any) -> None:
    return None


def test_dynamic_item_contributor_is_refused_before_it_reaches_the_view_store():
    """(i) ViewStore probe: a correct PanelKit (operator 111) with a DynamicItem contributor,
    registered through ``build_client``'s ``setup_hook`` (``ViewStore.add_view``), then a tap
    by user 222 on a non-null panel message. Before the fix the non-operator callback ran
    (``_HITS == [222]``); after it, construction refuses the item and nothing is registered."""
    _HITS.clear()

    async def _main() -> str:
        try:
            panel = _panel([lambda sel: [_Dyn()]])
        except TypeError:
            return "refused at construction"
        client = build_client(on_message=_noop, view=panel)
        await client.setup_hook()
        store = client._connection._view_store
        tap = types.SimpleNamespace(
            user=types.SimpleNamespace(id=NON_OPERATOR_ID, bot=False),
            data={"custom_id": DYN_ID, "component_type": 2},
            message=_message(),
        )
        store.dispatch_view(2, DYN_ID, tap)
        for _ in range(10):
            await asyncio.sleep(0)
        return "registered"

    outcome = asyncio.run(_main())
    assert _HITS == [], (
        f"non-operator {NON_OPERATOR_ID} reached the DynamicItem callback through "
        f"ViewStore.schedule_dynamic_item_call (gate bypassed): hits={_HITS}"
    )
    assert outcome == "refused at construction"


def test_panelkit_construction_refuses_a_dynamic_item_child_identity_free():
    """(ii) plain construction row: TypeError naming the rule, no ids/identities in it."""
    with pytest.raises(TypeError, match="DynamicItem") as err:
        _panel([lambda sel: [_Dyn()]])
    msg = str(err.value)
    assert str(OPERATOR_ID) not in msg and DYN_ID not in msg and MARKER not in msg


def test_a_render_clone_refuses_a_dynamic_item_added_after_construction():
    """Edge: contributors are re-invoked on every clone render; a contributor that starts
    returning a DynamicItem later is refused there too (never bound to the message)."""
    calls = {"n": 0}

    def _late(sel: Any) -> list[Any]:
        calls["n"] += 1
        if calls["n"] == 1:
            return [discord.ui.Button(label="Plain", custom_id=f"{MARKER}plain", row=0)]
        return [_Dyn()]

    panel = _panel([_late])

    async def _render() -> Any:
        return panel.build_render_view()

    with pytest.raises(TypeError, match="DynamicItem"):
        asyncio.run(_render())
