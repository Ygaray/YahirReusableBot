"""R2-01 probe (planner, test-only; the shape of rows R50/R51): every Python-level write route to a FILED clone's
owner. Steps as R50: clone of panel (operator 111) filed at 999 via discord.py 2.7.1 ViewStore.add_view; the route
writes `other` (a PanelKit with operator 222) as the owner; 222 taps the panel's probe item.
Asserts, in order: hits == [] FIRST; the owner accessor is still the panel; then the route's v2 outcome:
  a/b/c/f routes -> TypeError at the write ("the owner is fixed at construction");
  d routes (vars / __dict__ writes) -> no effect on reads (the data descriptor wins) AND the written entry is refused
  at the next registration (store.add_view(clone, 1000) -> TypeError, shadow rule).
Imports no new name (runs on e1513f5 and on v2 unchanged)."""
from __future__ import annotations
import asyncio, sys
import discord
import pytest
sys.path.insert(0, "tests")
from test_panel_gate_one_door import _Probe, _tap, _kwargs, _drain, MESSAGE_ID, NON_OPERATOR_ID, PROBE_ID
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit


def _del_then_assign(c, o):
    del c._owner
    c._owner = o


def _object_delattr_then_setattr(c, o):
    object.__delattr__(c, "_owner")
    object.__setattr__(c, "_owner", o)


ROUTES = {  # (write, kind)  kind "raise": TypeError at the write; "dict": no effect + refused at next registration
    "a-assign": (lambda c, o: setattr(c, "_owner", o), "raise"),
    "a-owner-assign": (lambda c, o: setattr(c, "owner", o), "raise"),
    "b-del": (lambda c, o: delattr(c, "_owner"), "raise"),
    "b-del-owner": (lambda c, o: delattr(c, "owner"), "raise"),
    "b-del-then-assign": (_del_then_assign, "raise"),
    "c-object-setattr": (lambda c, o: object.__setattr__(c, "_owner", o), "raise"),
    "c-object-delattr-then-setattr": (_object_delattr_then_setattr, "raise"),
    "d-vars-write": (lambda c, o: vars(c).__setitem__("_owner", o), "dict"),
    "d-dict-update": (lambda c, o: c.__dict__.update(_owner=o, owner=o), "dict"),
    "f-reinit": (lambda c, o: PanelCloneView.__init__(c, o), "raise"),
}


@pytest.mark.parametrize("route", list(ROUTES))
def test_clone_owner_is_fixed_on_every_write_route(route: str):
    write, kind = ROUTES[route]
    hits: list[int] = []
    outcome = "accepted"
    refiled = "not tried"
    state: dict = {}

    async def _main() -> None:
        nonlocal outcome, refiled
        panel = PanelKit(**_kwargs([lambda sel: [_Probe(hits)]]))  # operator 111
        other = PanelKit(**{**_kwargs([]), "operator_id": NON_OPERATOR_ID})  # operator 222
        clone = panel.build_render_view()
        store = discord.ui.view.ViewStore.__new__(discord.ui.view.ViewStore)
        store.__init__(None)
        store.add_view(clone, MESSAGE_ID)
        try:
            write(clone, other)
        except Exception as exc:  # recorded, asserted below
            outcome = type(exc).__name__
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        state.update(panel=panel, clone=clone)
        if kind == "dict":
            try:
                store.add_view(clone, MESSAGE_ID + 1)
                refiled = "registered"
            except TypeError:
                refiled = "refused at registration"

    asyncio.run(_main())
    assert hits == [], f"{route}: non-operator reached the panel's item after the owner write: hits={hits}"
    assert state["clone"]._owner is state["panel"], f"{route}: the clone's owner changed"
    if kind == "raise":
        assert outcome == "TypeError", f"{route}: expected TypeError at the write, got {outcome}"
    else:
        assert refiled == "refused at registration", f"{route}: the written entry was {refiled} at the next bind"
