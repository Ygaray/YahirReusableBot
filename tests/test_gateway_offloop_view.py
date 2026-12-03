"""FR-070 — a persistent view built with NO running loop must still dispatch taps.

discord.py 2.7.1 ``View.__init__`` creates its internal stop future only when an event loop
is running (view.py:243-248); otherwise it stays ``None`` and ``View._dispatch_item``
returns without scheduling (view.py:622-626) — ``ViewStore.dispatch_view`` then silently
drops every tap routed to the ``add_view``'d view. A consumer that builds its PanelKit in a
sync composition root and hands it to ``build_client(view=...)`` hits exactly that.
v2 (D-2794, E1): ``build_client``'s ``setup_hook`` never binds the injected panel itself; it
binds a clone built on the running loop (``panel.build_render_view()``), which has its stop
future, so the panel's taps dispatch with no arming task; a stopped panel fails loudly at the
door.

Driven through the client's own ``ViewStore`` (no login, no network).
"""
from __future__ import annotations

import asyncio
import gc
import types
from typing import Any

import discord
import pytest
from structlog.testing import capture_logs

from yahir_reusable_bot.discord.gateway import build_client
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit
from yahir_reusable_bot.discord.selection import SelectedContext

MARKER = "mk:"
OPERATOR_ID = 111
PROBE_ID = f"{MARKER}probe"


class _Probe(discord.ui.Button):
    def __init__(self, hits: list[int]) -> None:
        super().__init__(label="Probe", custom_id=PROBE_ID, row=0)
        self._hits = hits

    async def callback(self, interaction: Any) -> None:
        self._hits.append(1)


class _Interaction:
    def __init__(self) -> None:
        self.user = types.SimpleNamespace(id=OPERATOR_ID, bot=False)
        self.data = {"custom_id": PROBE_ID, "component_type": 2}
        self.message = None  # → ViewStore falls back to the persistent (None) map


def _panel(hits: list[int]) -> PanelKit:
    async def _dispatch(name: str, selection: Any) -> Any:
        raise AssertionError("not reached")

    return PanelKit(
        registry=types.SimpleNamespace(by_name={"status": object()}),
        command_names=("status",),
        marker=MARKER,
        operator_id=OPERATOR_ID,
        selection=SelectedContext(None),
        contributors=[lambda sel: [_Probe(hits)]],
        render=lambda reply, arg: discord.Embed(),
        dispatch=_dispatch,
        labels={"status": "Status"},
        command_rows={"status": 1},
    )


async def _noop(message: Any) -> None:
    return None


async def _setup_and_tap(client: discord.Client) -> int:
    """Run setup_hook on THIS loop, dispatch one tap through the ViewStore, count tasks."""
    await client.setup_hook()
    store = client._connection._view_store
    scheduled: list[Any] = []
    original_add_task = store.add_task

    def _count(task: Any) -> None:
        scheduled.append(task)
        original_add_task(task)

    store.add_task = _count
    store.dispatch_view(2, PROBE_ID, _Interaction())
    for _ in range(5):
        await asyncio.sleep(0)
    return len(scheduled)


def test_offloop_panelkit_tap_is_scheduled_and_reaches_callback():
    """v2 (E1): the None-map item belongs to a clone of the panel built on the running loop,
    and no ``view-arm-*`` task is left behind."""
    hits: list[int] = []
    panel = _panel(hits)  # built with NO running loop (sync composition root)
    client = build_client(on_message=_noop, view=panel)

    async def _main() -> tuple[int, Any, list[str]]:
        tasks = await _setup_and_tap(client)
        item = client._connection._view_store._views.get(None, {}).get((2, PROBE_ID))
        arm = [t.get_name() for t in asyncio.all_tasks() if t.get_name().startswith("view-arm-")]
        return tasks, getattr(item, "view", None), arm

    try:
        tasks, view, arm = asyncio.run(_main())
    except Exception as exc:  # the door raised instead of binding a clone: fail by assertion naming the type
        pytest.fail(f"setup_hook raised {type(exc).__name__} for the off-loop panel: {exc}")
    assert tasks == 1, "ViewStore dropped the tap: the off-loop view cannot dispatch"
    assert hits == [1]
    assert type(view) is PanelCloneView, f"the None-map item's view is {type(view).__name__}"
    assert view.owner is panel
    assert arm == [], f"pending arming task(s): {arm}"


@pytest.mark.parametrize("built", ["off-loop", "on-loop"])
def test_setup_hook_refuses_a_plain_view_before_add_view(built: str):
    """Review r1 A2 (flipped from ``test_offloop_plain_view_is_armed_too``): a plain
    ``discord.ui.View`` carries discord.py's default ``interaction_check`` (``True``). Armed
    and ``add_view``'d after a restart it would answer every user's taps on the pinned
    panel's custom ids, ungated. ``setup_hook`` must refuse it with an identity-free
    ``TypeError`` BEFORE ``add_view``: nothing registered, a tap dispatches nothing."""
    hits: list[int] = []

    def _plain() -> discord.ui.View:
        view = discord.ui.View(timeout=None)
        view.add_item(_Probe(hits))
        return view

    async def _main(view: discord.ui.View | None) -> tuple[str, int]:
        view = view or _plain()
        client = build_client(on_message=_noop, view=view)
        store = client._connection._view_store
        try:
            tasks = await _setup_and_tap(client)
        except TypeError as exc:
            assert "build_client: view must be a PanelKit" in str(exc)
            assert str(OPERATOR_ID) not in str(exc) and PROBE_ID not in str(exc)
            store.dispatch_view(2, PROBE_ID, _Interaction())
            for _ in range(5):
                await asyncio.sleep(0)
            return ("refused", len(store._views))
        return ("armed", tasks)

    outcome = asyncio.run(_main(_plain() if built == "off-loop" else None))
    assert outcome == ("refused", 0), f"plain View was registered and dispatched: {outcome}"
    assert hits == []


def test_offloop_panelkit_tap_through_build_client_still_dispatches_after_refusal_rule():
    """Guard for A2: the refusal never touches a PanelKit (off-loop built, armed, dispatched)."""
    hits: list[int] = []
    client = build_client(on_message=_noop, view=_panel(hits))
    assert asyncio.run(_setup_and_tap(client)) == 1
    assert hits == [1]


def test_stopped_view_fails_loudly_at_setup_hook():
    """Edge (plan-check finding 1; F3 in v2): a view already stopped can never dispatch. The
    door refuses it with ``ValueError`` and its own text (no longer discord.py's
    ``'View is already finished.'``): nothing is registered, a tap does nothing."""
    hits: list[int] = []

    async def _main() -> tuple[str, int]:
        panel = _panel(hits)  # built ON the loop so stop() actually finishes it
        panel.stop()
        client = build_client(on_message=_noop, view=panel)
        store = client._connection._view_store
        try:
            await client.setup_hook()
        except ValueError as exc:
            store.dispatch_view(2, PROBE_ID, _Interaction())
            for _ in range(5):
                await asyncio.sleep(0)
            return str(exc), len(store._views)
        return "registered", len(store._views)

    text, filed = asyncio.run(_main())
    assert text == (
        "build_client: view must be a PanelKit that is not finished (stop() ran); "
        "got a finished PanelKit. Nothing was registered or posted."
    )
    assert filed == 0
    assert hits == []


def test_view_stopped_off_loop_is_refused_at_setup_hook_not_revived():
    """Review r1 C2: ``stop()`` on a view built off-loop cannot resolve its (absent) stop
    future, so discord.py's ``is_finished()`` stays False. The decision: refuse it. A stopped
    ``PanelKit`` reports ``is_finished()`` True however it was stopped, so the door (F3)
    raises ``ValueError`` with its own text; nothing is registered, a tap does nothing."""
    hits: list[int] = []
    panel = _panel(hits)  # built with NO running loop
    panel.stop()  # also off-loop
    client = build_client(on_message=_noop, view=panel)
    store = client._connection._view_store

    async def _main() -> str:
        try:
            await _setup_and_tap(client)
        except ValueError as exc:
            store.dispatch_view(2, PROBE_ID, _Interaction())
            for _ in range(5):
                await asyncio.sleep(0)
            return f"refused: {exc}"
        return "armed (revived)"

    assert asyncio.run(_main()) == (
        "refused: build_client: view must be a PanelKit that is not finished (stop() ran); "
        "got a finished PanelKit. Nothing was registered or posted."
    )
    assert hits == []
    assert len(store._views) == 0


def test_view_built_on_a_foreign_loop_still_dispatches_and_leaks_nothing():
    """Edge (plan-check finding 3, review r1 C3; v2 E1): a panel built on ANOTHER loop (now
    closed) is handed to ``setup_hook`` on this loop. v2 binds a clone built on this loop, so
    the tap dispatches with no arming task at all: no "view arming wait ended" log and no
    unretrieved-task error. Every reference to the client, the panel and the coroutine is
    dropped and ``gc.collect()`` runs BEFORE the assert, so a leaked task would report through
    the loop's exception handler and turn this row red."""
    hits: list[int] = []

    async def _build() -> PanelKit:
        return _panel(hits)

    panel = asyncio.run(_build())  # loop A (now closed)
    client: Any = build_client(on_message=_noop, view=panel)
    errors: list[Any] = []

    async def _main() -> int:
        asyncio.get_running_loop().set_exception_handler(lambda loop, ctx: errors.append(ctx))
        return await _setup_and_tap(client)  # loop B

    with capture_logs() as logs:
        tasks = asyncio.run(_main())
    client = panel = None  # panel -> ViewStore -> client -> arming task
    del _main
    gc.collect()
    assert tasks == 1
    assert hits == [1]
    assert errors == [], [e.get("message") for e in errors]
    arming = [e for e in logs if e["event"] == "view arming wait ended"]
    assert len(arming) == 0, f"arming log present: {arming}"
    assert arming == []


def test_onloop_view_still_dispatches_after_setup_hook():
    """Green guard: a view built ON the running loop keeps working after setup_hook."""
    hits: list[int] = []

    async def _main() -> int:
        client = build_client(on_message=_noop, view=_panel(hits))
        return await _setup_and_tap(client)

    assert asyncio.run(_main()) == 1
    assert hits == [1]
