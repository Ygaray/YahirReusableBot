"""Review r3 seal-pass probe (RV-003436 F1, test-only): R59 with its third param, an exact `PanelCloneView` built with
NO running loop and bound by the consumer through the public `Client.add_view` (param id `clone`; the id holds neither
`add_view` nor `store_view`, so MP22's `[sub]` markers stay one param each). Run against e1513f5 code in a detached
e1513f5 worktree: this file copied into its tests/ as tests/test_panel_final_bind.py, red-probes/test_review_r2_probe.py
copied beside it as tests/test_review_r2_probe.py and red-probes/test_fold_r1_probe.py as tests/test_fold_r1_probe.py.

The R59 test here is the whole row (all three params) under the row's own test name, so `redruns.sh save R59 <worktree>`
selects it with the row's `-k`. The MP22 stand-in and its control reuse the r2 probe's autouse fixture (env R2_PROTO:
the v2 `_assert_registrable` prototype patched over e1513f5's, arming dropped; MP22 = the off-loop check removed).
Fakes only (discord.py 2.7.1 ViewStore), synthetic ids 111/999/1000, no network. Imports no v2-only name.
"""
from __future__ import annotations

import asyncio
import sys

import pytest

sys.path.insert(0, "tests")
import test_review_r2_probe as r2  # noqa: E402
from test_panel_gate_one_door import OPERATOR_ID, PROBE_ID, _drain, _no_identity, _noop, _panel, _Probe, _tap  # noqa: E402
from test_review_r2_probe import _v2_registration_stand_in  # noqa: E402,F401  (autouse fixture, R2_PROTO stand-ins)

from yahir_reusable_bot.discord.gateway import build_client  # noqa: E402
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit  # noqa: E402

SELF_BIND_ID = r2.SELF_BIND_ID


# R59 (RV-003423 F3a, D-2827; RV-003436 F1): a consumer self-bind of a view built OFF the loop: the PanelKit itself
# (`store.add_view`, or `store_view` as `edit_message(view=)` / `send(view=)` call it after the HTTP request), or an
# exact PanelCloneView of an exact PanelKit constructed by hand off the loop and bound through `Client.add_view`
# (client.py:3201 -> `store_view` -> `ViewStore.add_view` -> the hook). Each must be refused at the registration point
# with nothing filed.


@pytest.mark.parametrize("route", ["add_view", "store_view", "clone"])
def test_a_self_bind_of_a_panel_built_off_the_loop_is_refused(route: str) -> None:
    hits: list[int] = []
    panel = PanelKit(**r2._panel_kwargs(hits))  # built with NO running loop (FR-070 composition root)
    clone = None
    if route == "clone":
        clone = PanelCloneView(panel)  # exact class, exact owner, built with NO running loop
        clone.add_item(_Probe(hits))

    async def _main() -> tuple[str, str, dict]:
        client = build_client(on_message=_noop, view=_panel())
        store = r2._store(client)
        text = ""
        try:
            if route == "add_view":
                store.add_view(panel, SELF_BIND_ID)
            elif route == "store_view":
                client._connection.store_view(panel, SELF_BIND_ID)
            else:
                client.add_view(clone, message_id=SELF_BIND_ID)
            outcome = "registered"
        except ValueError as exc:
            outcome, text = "refused at registration", str(exc)
        store.dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID, SELF_BIND_ID))
        await _drain()
        return outcome, text, r2._filed(store, SELF_BIND_ID)

    outcome, text, filed = asyncio.run(_main())
    assert outcome == "refused at registration", f"off-loop self-bind via {route}: {outcome}"
    assert "build_render_view()" in text and "event loop" in text
    _no_identity(text)
    assert not filed


def test_e1513f5_fact_an_offloop_clone_bound_through_client_add_view_drops_every_tap_silently() -> None:
    """The symptom RV-003436 F1's param refuses (not a row): on e1513f5 a hand-built off-loop clone is filed by
    `Client.add_view` and the operator's tap is dropped with no log and no error (no stop future)."""
    import os

    if os.environ.get("R2_PROTO"):
        pytest.skip("e1513f5 fact")
    hits: list[int] = []
    clone = PanelCloneView(PanelKit(**r2._panel_kwargs(hits)))
    clone.add_item(_Probe(hits))

    async def _main() -> int:
        client = build_client(on_message=_noop, view=_panel())
        client.add_view(clone, message_id=SELF_BIND_ID)
        r2._store(client).dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID, SELF_BIND_ID))
        await _drain()
        return len(r2._filed(r2._store(client), SELF_BIND_ID))

    assert asyncio.run(_main()) > 0
    assert hits == []
