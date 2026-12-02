"""V-02 probe (scratch): owner swap after bind on e1513f5."""
from __future__ import annotations
import asyncio, sys
import discord
sys.path.insert(0, "tests")
from test_panel_gate_one_door import _Probe, _tap, _kwargs, _drain, MESSAGE_ID, NON_OPERATOR_ID, PROBE_ID
from yahir_reusable_bot.discord.panelkit import PanelKit


def test_owner_swap_after_bind():
    hits: list[int] = []
    outcome = "registered"

    async def _main() -> None:
        nonlocal outcome
        panel = PanelKit(**_kwargs([lambda sel: [_Probe(hits)]]))  # operator 111
        other = PanelKit(**{**_kwargs([]), "operator_id": NON_OPERATOR_ID})  # operator 222
        clone = panel.build_render_view()
        store = discord.ui.view.ViewStore.__new__(discord.ui.view.ViewStore)
        store.__init__(None)
        store.add_view(clone, MESSAGE_ID)
        try:
            clone._owner = other
        except TypeError:
            outcome = "refused at assignment"
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()

    asyncio.run(_main())
    assert hits == [], f"non-operator reached the panel's item through a clone whose _owner was swapped after bind: hits={hits}"
    assert outcome == "refused at assignment"
