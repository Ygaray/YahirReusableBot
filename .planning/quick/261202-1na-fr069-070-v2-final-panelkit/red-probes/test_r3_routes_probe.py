"""r3 route probes (scratch, not committed to tests/): run on e1513f5 to record red reasons."""
from __future__ import annotations
import asyncio, sys, types
from typing import Any
import discord
sys.path.insert(0, "tests")
from test_panel_gate_one_door import (  # reuse the committed fakes
    _Probe, _tap, _kwargs, _noop, _drain, MESSAGE_ID, NON_OPERATOR_ID, OPERATOR_ID, PROBE_ID, MARKER,
)
from yahir_reusable_bot.discord.gateway import build_client
from yahir_reusable_bot.discord.panelkit import PanelKit


class _EditResp:
    def __init__(self) -> None:
        self.edits: list[Any] = []
        self.sent: list[Any] = []
    async def edit_message(self, **kw: Any) -> None:
        self.edits.append(kw)
    async def send_message(self, content: str, *, ephemeral: bool = False) -> None:
        self.sent.append((content, ephemeral))
    def is_done(self) -> bool:
        return bool(self.edits or self.sent)


def test_r3_f1_build_render_view_override_binds_a_plain_view():
    hits: list[int] = []
    other_hits: list[int] = []

    class _Sub(PanelKit):  # accepted on e1513f5: build_render_view is not in _GATE_METHODS
        def build_render_view(self, *, disabled: bool = False) -> Any:
            v = discord.ui.View(timeout=None)
            v.add_item(_Probe(other_hits))
            return v

    async def _main() -> None:
        panel = _Sub(**_kwargs([lambda sel: [_Probe(hits)]]))
        client = build_client(on_message=_noop, view=panel)
        await client.setup_hook()  # the door accepts the subclass
        store = client._connection._view_store
        resp = _EditResp()
        op_tap = types.SimpleNamespace(user=types.SimpleNamespace(id=OPERATOR_ID, bot=False),
                                       data={"custom_id": f"{MARKER}cmd:status"}, response=resp,
                                       edit_original_response=_noop_kw)
        await panel.on_command(op_tap, "status")  # the hub's cue bind site
        bound = resp.edits[0]["view"]
        store.add_view(bound, MESSAGE_ID)  # what edit_message(view=) does after the HTTP edit
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()

    async def _noop_kw(**kw: Any) -> None:
        return None

    asyncio.run(_main())
    assert other_hits == [], f"non-operator reached the item via the hub's cue bind of an overridden build_render_view: hits={other_hits}"


def test_r3_codex_walk_children_override_hides_an_unlisted_views_items():
    other_hits: list[int] = []
    holder: dict[str, Any] = {}

    class _Sub(PanelKit):  # accepted on e1513f5: walk_children is not in _GATE_METHODS
        def walk_children(self):  # the door and registration point walk this; so does ViewStore.add_view
            yield from holder['plain'].children

    async def _main() -> None:
        plain = discord.ui.View(timeout=None)  # built on the running loop (dispatchable)
        plain.add_item(_Probe(other_hits))
        holder['plain'] = plain
        panel = _Sub(**_kwargs([]))
        client = build_client(on_message=_noop, view=panel)
        await client.setup_hook()
        store = client._connection._view_store
        stored = store._views.get(None, {}).get((2, PROBE_ID))
        print("stored item's view:", type(getattr(stored, "view", None)).__name__)
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()

    asyncio.run(_main())
    assert other_hits == [], f"non-operator reached an unlisted View's item filed through an overridden walk_children: hits={other_hits}"


def test_r3_instance_walk_children_patch_on_a_plain_panelkit():
    """Finality does not stop an INSTANCE attribute: same route without a subclass."""
    other_hits: list[int] = []

    async def _main() -> None:
        plain = discord.ui.View(timeout=None)
        plain.add_item(_Probe(other_hits))
        panel = PanelKit(**_kwargs([]))
        panel.walk_children = lambda: iter(plain.children)
        client = build_client(on_message=_noop, view=panel)
        await client.setup_hook()
        store = client._connection._view_store
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()

    asyncio.run(_main())
    assert other_hits == [], f"non-operator reached an unlisted View's item via an instance walk_children patch: hits={other_hits}"


def test_r3_instance_build_render_view_patch_on_a_plain_panelkit():
    other_hits: list[int] = []

    async def _main() -> None:
        panel = PanelKit(**_kwargs([]))
        def _plain(*, disabled: bool = False) -> Any:
            v = discord.ui.View(timeout=None); v.add_item(_Probe(other_hits)); return v
        panel.build_render_view = _plain
        client = build_client(on_message=_noop, view=panel)
        await client.setup_hook()
        store = client._connection._view_store
        resp = _EditResp()
        async def _eor(**kw: Any) -> None: return None
        op_tap = types.SimpleNamespace(user=types.SimpleNamespace(id=OPERATOR_ID, bot=False),
                                       data={"custom_id": f"{MARKER}cmd:status"}, response=resp,
                                       edit_original_response=_eor)
        await panel.on_command(op_tap, "status")
        store.add_view(resp.edits[0]["view"], MESSAGE_ID)
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()

    asyncio.run(_main())
    assert other_hits == [], f"non-operator reached the item via an instance build_render_view patch: hits={other_hits}"


def test_any_panelkit_subclass_is_refused_at_class_definition():
    import pytest
    with pytest.raises(TypeError):
        class _Keeps(PanelKit):
            pass


def test_any_panelclone_subclass_is_refused_at_class_definition():
    import pytest
    from yahir_reusable_bot.discord.panelkit import PanelCloneView
    with pytest.raises(TypeError):
        class _Keeps(PanelCloneView):
            pass


def test_f3_summon_refuses_a_stopped_factory_panel_before_any_write():
    import pytest
    from yahir_reusable_bot.discord.gateway import summon_panel
    calls: list[str] = []

    class _Chan:
        def pins(self):
            calls.append("pins")
            async def _g():
                if False:
                    yield None
            return _g()
        async def send(self, **kw: Any) -> Any:
            calls.append("send")
            m = types.SimpleNamespace(id=MESSAGE_ID)
            async def _pin() -> None: calls.append("pin")
            m.pin = _pin
            return m

    async def _cb(*a: Any) -> None:
        calls.append("cb")

    async def _main() -> None:
        panel = PanelKit(**_kwargs([]))
        panel.stop()
        await summon_panel(channel=_Chan(), bot_user=types.SimpleNamespace(id=1), idle_embed=discord.Embed(),
                           panel_factory=lambda: panel, is_owned=lambda m: False,
                           on_created=_cb, on_resummoned=_cb, on_strays_cleaned=_cb)

    with pytest.raises((TypeError, ValueError)):
        asyncio.run(_main())
    assert calls == [], f"summon_panel wrote before refusing a stopped panel: {calls}"
