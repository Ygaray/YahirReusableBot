"""HA-2 red-first probes on the SKETCH (quick 261202-8y5, the HA-2 fold). Run from the hub checkout:

    uv run --frozen pytest -q -p no:cacheprovider .planning/quick/261202-8y5-ha1-tapcontext/red-probes/test_ha2_probe.py

Each row J1-J13 is parametrized over ``contract`` (must pass) and the variant(s) of proof_sketch.py that undo its
guarantee (must fail, for the row's own reason). The build moves these rows into tests/test_registration_proof.py
against yahir_reusable_bot.discord.registration and BotThread.registration_mismatches. Synthetic ids only (operator 111,
messages 999/998/4242), no network, no token: the bot loop is a plain asyncio loop on a thread (no gateway connect),
set as ``BotThread._loop`` the way tests/test_gateway.py sets it.
"""

from __future__ import annotations

import asyncio
import threading
import time
import types
from typing import Any, Callable, Iterator

import discord
import pytest

import ha1_harness as h
import proof_sketch
import tap_sketch
from yahir_reusable_bot.discord.gateway import BotThread
from yahir_reusable_bot.discord.panelkit import PanelKit
from yahir_reusable_bot.discord.selection import SelectedContext

COUNT = 9


def use(variant: str) -> Any:
    proof_sketch.VARIANT[0] = variant
    return proof_sketch


@pytest.fixture(autouse=True)
def _reset_variant() -> Iterator[None]:
    yield
    proof_sketch.VARIANT[0] = "contract"
    tap_sketch.VARIANT[0] = "contract"


async def _never(*_a: Any) -> Any:
    raise AssertionError("not reached")


async def _noop(_m: Any) -> None:
    return None


def _kit(contributors: list[Any] | None = None) -> PanelKit:
    if contributors is None:
        contributors = [lambda sel: [discord.ui.Button(label="go", custom_id=f"{h.MARKER}go")]]
    return PanelKit(
        registry=types.SimpleNamespace(by_name={}),
        command_names=(),
        marker=h.MARKER,
        operator_id=h.OPERATOR,
        selection=SelectedContext(None),
        contributors=contributors,
        render=lambda reply, arg: discord.Embed(),
        dispatch=_never,
        labels={},
        command_rows={},
    )


class Dyn(discord.ui.DynamicItem[discord.ui.Button], template=r"dyn:(?P<n>\d+)"):  # type: ignore[call-arg]
    def __init__(self, n: int) -> None:
        super().__init__(discord.ui.Button(label="d", custom_id=f"dyn:{n}"))


def _plain_view() -> discord.ui.View:
    v = discord.ui.View(timeout=None)
    v.add_item(discord.ui.Button(label="x", custom_id="zz:1"))
    return v


def _proof_after(sk: Any, plant: Callable[[Any], None] | None = None,
                 before: Callable[[Any], None] | None = None) -> tuple[Any, list[Any]]:
    """On one fresh loop: build_client (sketch), optional change between build and setup_hook, setup_hook, then
    ``plant(client)`` and the proof (clones are built on the running loop, as discord.py needs)."""

    async def main() -> tuple[Any, list[Any]]:
        client = sk.build_client(on_message=_noop, view=_kit())
        if before is not None:
            before(client)
        await client.setup_hook()
        if plant is not None:
            plant(client)
        return client, sk.registration_proof(client)

    return asyncio.run(main())


class LoopThread:
    """A real asyncio loop running forever on its own thread (the bot loop, without a gateway connect)."""

    def __init__(self) -> None:
        self.loop = asyncio.new_event_loop()
        self.ident: int | None = None
        ready = threading.Event()

        def run() -> None:
            asyncio.set_event_loop(self.loop)
            self.ident = threading.get_ident()
            self.loop.call_soon(ready.set)
            self.loop.run_forever()

        self.thread = threading.Thread(target=run, name="probe-bot-loop", daemon=True)
        self.thread.start()
        assert ready.wait(5)

    def run(self, coro: Any, timeout: float = 5.0) -> Any:
        return asyncio.run_coroutine_threadsafe(coro, self.loop).result(timeout)

    def stop(self) -> None:
        if not self.loop.is_closed():
            if self.loop.is_running():
                self.loop.call_soon_threadsafe(self.loop.stop)
            self.thread.join(5)
            self.loop.close()


@pytest.fixture
def bot() -> Iterator[tuple[Any, Any, LoopThread, PanelKit]]:
    """(sketch, BotThread, loop thread, kit): build_client on the main thread, setup_hook NOT yet run."""
    sk = proof_sketch
    lt = LoopThread()
    kit = _kit()
    client = sk.build_client(on_message=_noop, view=kit)
    bt = BotThread("synthetic-token", client=client)
    bt._loop = lt.loop  # as tests/test_gateway.py does; no thread start, no gateway connect
    try:
        yield sk, bt, lt, kit
    finally:
        lt.stop()


def _setup_on_loop(bt: Any, lt: LoopThread) -> None:
    lt.run(bt._client.setup_hook())


# ------------------------------------------------------------------ J1 clean / None before setup_hook

def _refused(sk: Any, lt: LoopThread, view: Any) -> tuple[str, Any, Any]:
    """r9 (F2): build_client with ``view``, setup_hook refused by the base checks (it raises), then both calls."""
    bt = BotThread("synthetic-token", client=sk.build_client(on_message=_noop, view=view))
    bt._loop = lt.loop
    try:
        lt.run(bt._client.setup_hook())
        raised = "nothing"
    except Exception as e:  # noqa: BLE001 - the refusal the base setup_hook raises
        raised = type(e).__name__
    return raised, sk.registration_mismatches(bt), sk.registration_mismatches(bt, fresh=True)


@pytest.mark.parametrize("param", ["setup-ok", "refused-setup"])
@pytest.mark.parametrize("variant", ["contract", "none_early_empty", "keep_first"])
def test_j1_clean_after_setup_hook_and_none_before(variant: str, param: str, bot: Any) -> None:
    """refused-setup (r9, F2): a stopped kit and a plain View, each refused by setup_hook's base checks: setup_hook
    raises and keeps nothing, so both calls return None (``_keep_proof`` is setup_hook's LAST step)."""
    sk, bt, lt, _kit_ = bot
    use(variant)
    if param == "refused-setup":
        stopped = _kit()
        stopped.stop()
        got = [_refused(sk, lt, stopped), _refused(sk, lt, _plain_view())]
        assert [g[0] for g in got] != ["nothing", "nothing"], f"J1: setup_hook refused neither view: {got!r}"
        assert all(g[1] is None and g[2] is None for g in got), f"J1: a refused setup_hook kept a result: {got!r}"
        return
    early, early_fresh = sk.registration_mismatches(bt), sk.registration_mismatches(bt, fresh=True)
    assert early is None and early_fresh is None, (
        f"J1: registration_mismatches() before setup_hook is not None: plain={early!r} fresh={early_fresh!r}")
    _setup_on_loop(bt, lt)
    got = (sk.registration_mismatches(bt), sk.registration_mismatches(bt, fresh=True), lt.run(_proof_async(sk, bt)))
    assert got == ([], [], []), f"J1: a clean client after setup_hook is not []: {got!r}"


async def _proof_async(sk: Any, bt: Any) -> list[str]:
    return sk.registration_proof(bt._client)


# ------------------------------------------------------------------ J2-J8 one row per mismatch kind

J2_PARAMS = ["plain-view", "other-kit-clone"]


@pytest.mark.parametrize("param", J2_PARAMS)
@pytest.mark.parametrize("variant", ["contract", "no_view_check", "any_clone"])
def test_j2_extra_view(variant: str, param: str) -> None:
    sk = use(variant)

    def plant(client: Any) -> None:
        if param == "plain-view":
            client.add_view(_plain_view())
        else:  # an exact PanelCloneView whose owner is ANOTHER PanelKit
            client._connection.store_view(_kit().build_render_view(), 4242)

    _c, got = _proof_after(sk, plant)
    assert any(e.startswith("view store: a ") for e in got if type(e) is str), (
        f"J2: an extra view ({param}) is not reported: {got!r}")


@pytest.mark.parametrize("variant", ["contract", "no_dynamic_check"])
def test_j3_dynamic_item(variant: str) -> None:
    sk = use(variant)
    _c, got = _proof_after(sk, lambda c: c.add_dynamic_items(Dyn))
    assert "dynamic items: 1 registered (Dyn)" in got, f"J3: a registered dynamic item is not reported: {got!r}"


async def _h(*_a: Any) -> None:
    return None


async def on_message(_m: Any) -> None:  # the replacement keeps the event's name (discord.py dispatches by name)
    return None


@pytest.mark.parametrize("param", ["after-setup", "before-setup"])
@pytest.mark.parametrize("variant", ["contract", "record_late"])
def test_j4_extra_on_attribute(variant: str, param: str) -> None:
    sk = use(variant)
    if param == "after-setup":
        _c, got = _proof_after(sk, lambda c: setattr(c, "on_interaction", _h))
    else:  # set between build_client and setup_hook: the setup_hook result already names it
        client, _p = _proof_after(sk, before=lambda c: setattr(c, "on_interaction", _h))
        got = sk._RECORDS[client].kept
    assert "event attribute on_interaction: not installed by build_client" in got, (
        f"J4: an extra on_* attribute ({param}) is not reported: {got!r}")


@pytest.mark.parametrize("variant", ["contract", "names_only"])
def test_j5_changed_on_attribute(variant: str) -> None:
    sk = use(variant)
    _c, got = _proof_after(sk, lambda c: setattr(c, "on_message", on_message))  # same name, another function
    assert "event attribute on_message: not the one build_client installed" in got, (
        f"J5: a changed on_* attribute is not reported: {got!r}")


@pytest.mark.parametrize("variant", ["contract", "subset"])
def test_j6_missing_hub_on_attribute(variant: str) -> None:
    sk = use(variant)
    _c, got = _proof_after(sk, lambda c: delattr(c, "on_disconnect"))
    assert "event attribute on_disconnect: installed by build_client, now missing" in got, (
        f"J6: a missing hub on_* attribute is not reported: {got!r}")


def _waiter(loop: asyncio.AbstractEventLoop) -> tuple[Any, Any]:
    return (loop.create_future(), lambda *_a: True)


@pytest.mark.parametrize("param", ["wait-for", "extra-events"])
@pytest.mark.parametrize("variant", ["contract", "no_listener_check"])
def test_j7_extra_listener(variant: str, param: str) -> None:
    sk = use(variant)

    def plant(client: Any) -> None:
        if param == "wait-for":  # what client.wait_for("message") files
            client._listeners.setdefault("message", []).append(_waiter(asyncio.get_running_loop()))
        else:
            client.extra_events = {"on_message": [_h]}

    want = {"wait-for": "listener message: not installed by build_client",
            "extra-events": "extra_events listener: present, not installed by build_client"}[param]
    _c, got = _proof_after(sk, plant)
    assert want in got, f"J7: an extra listener ({param}) is not reported: {got!r}"


@pytest.mark.parametrize("variant", ["contract", "subset", "no_listener_check"])
def test_j8_missing_listener(variant: str) -> None:
    """A client recorded WITH one wait_for listener (the same record call build_client makes), then it goes."""
    sk = use(variant)
    loop = asyncio.new_event_loop()
    try:
        client = discord.Client(intents=discord.Intents.none())
        client._listeners["message"] = [_waiter(loop)]
        sk._record_installed(client, _kit())
        clean = sk.registration_proof(client)
        client._listeners.pop("message")
        got = sk.registration_proof(client)
    finally:
        loop.close()
    assert clean == [], f"J8: the recorded client is not clean before the change: {clean!r}"
    assert "listener message: installed by build_client, now missing" in got, (
        f"J8: a missing listener is not reported: {got!r}")


# ------------------------------------------------------------------ J9 the kit's own clones after taps stay clean

@pytest.mark.parametrize("variant", ["contract", "kit_only"])
def test_j9_clone_after_taps_stays_clean(variant: str) -> None:
    sk = use(variant)

    async def on_tap(tap: Any, i: int) -> None:
        await tap.ack(embed={"title": "t"}, content="working", disabled=True)

    def labels(_s: Any) -> list[Any]:
        return [(str(i), i == 1) for i in range(1, COUNT + 1)]

    kit = _kit([tap_sketch.slot_contributor(marker=h.MARKER, prefix=h.PREFIX, count=COUNT, labels=labels, on_tap=on_tap)])

    async def main() -> list[str]:
        client = sk.build_client(on_message=_noop, view=kit)
        await client.setup_hook()
        inter = h.FakeInteraction(client._connection.store_view, custom_id=h.custom_id(1))
        client._connection._view_store.dispatch_view(2, h.custom_id(1), inter)
        await h.drain()
        client._connection.store_view(kit.build_render_view(disabled=True), 998)  # a clone built after the tap
        filed = client._connection._view_store._synced_message_views
        assert set(filed) >= {h.MESSAGE_ID, 998}, f"J9 setup: the tap's clone was not filed: {sorted(filed)}"
        return sk.registration_proof(client)

    got = asyncio.run(main())
    assert got == [], f"J9: the kit's own clones after taps are reported: {got!r}"


# ------------------------------------------------------------------ J10, J11 fresh=True: later mutation, on the loop

@pytest.mark.parametrize("variant", ["contract", "cached_fresh"])
def test_j10_fresh_sees_a_later_mutation(variant: str, bot: Any) -> None:
    sk, bt, lt, _k = bot
    use(variant)
    _setup_on_loop(bt, lt)

    async def mutate() -> None:
        bt._client.on_interaction = _h

    lt.run(mutate())
    kept, fresh = sk.registration_mismatches(bt), sk.registration_mismatches(bt, fresh=True)
    assert kept == [], f"J10: the setup_hook result changed: {kept!r}"
    assert fresh == ["event attribute on_interaction: not installed by build_client"], (
        f"J10: fresh=True from a worker thread did not see the later mutation: {fresh!r}")


@pytest.mark.parametrize("param", ["worker-thread", "loop-thread"])
@pytest.mark.parametrize("variant", ["contract", "caller_thread", "block_on_loop"])
def test_j11_fresh_reads_on_the_bot_loop(variant: str, param: str, bot: Any, monkeypatch: Any) -> None:
    sk, bt, lt, _k = bot
    use(variant)
    _setup_on_loop(bt, lt)
    real, seen = sk.registration_proof, []
    real_prove, seen_prove = sk._prove, []  # r5 (F1-07): the read itself, not only the public name

    def recording(client: Any) -> list[str]:
        seen.append(threading.get_ident())
        return real(client)

    def recording_prove(client: Any) -> list[Any]:
        seen_prove.append(threading.get_ident())
        return real_prove(client)

    monkeypatch.setattr(sk, "registration_proof", recording)
    monkeypatch.setattr(sk, "_prove", recording_prove)
    if param == "worker-thread":
        out: list[Any] = []
        t = threading.Thread(target=lambda: out.append(sk.registration_mismatches(bt, fresh=True)))
        t.start()
        t.join(5)
        assert out == [[]], f"J11: fresh=True from a worker thread: {out!r}"
        assert seen == [lt.ident], (
            f"J11: the proof read client state on a thread other than the bot loop's: ran on {seen!r}, loop {lt.ident!r}")
        assert seen_prove == [lt.ident], (
            f"J11: the proof read client state on a thread other than the bot loop's: _prove ran on {seen_prove!r}, "
            f"loop {lt.ident!r}")
    else:
        async def on_loop() -> Any:
            t0 = time.monotonic()
            r = sk.registration_mismatches(bt, fresh=True, timeout=0.5)
            return r, time.monotonic() - t0

        got, took = lt.run(on_loop())
        assert got == [] and took < 0.4, (
            f"J11: fresh=True called on the bot loop's own thread waited on that loop: {got!r} after {took:.2f}s")


# ------------------------------------------------------------------ J12 fail closed: never [], never raises

NAME_RAN: list[str] = []


class _NamedErr(Exception):
    """(r12, review r2 F5) The exception a str-subclass class name raises; its own class name is one too."""


class _RecName(str):
    """(r12) A class name that is a str subclass: each method records its call and raises ``_NamedErr``."""

    def _ran(self, name: str) -> Any:
        NAME_RAN.append(name)
        raise _NamedErr("synthetic: a class name's method ran")

    def __format__(self, spec: str) -> str:
        return self._ran("__format__")

    def __str__(self) -> str:
        return self._ran("__str__")

    def __repr__(self) -> str:
        return self._ran("__repr__")

    def __lt__(self, other: object) -> bool:
        return self._ran("__lt__")

    def __getitem__(self, key: Any) -> Any:
        return self._ran("__getitem__")


class _NamedView(discord.ui.View):
    """(r12) A plain view whose class name is a str subclass (filed for message 4242 by the ``str-names`` case)."""


class _RecDynA(discord.ui.DynamicItem[discord.ui.Button], template=r"rda:(?P<n>\d+)"):  # type: ignore[call-arg]
    """(r13, check R2C1-06) A dynamic item class whose name is a str subclass (``str-sorted``: two such, so ``sorted``
    compares them)."""


class _RecDynB(discord.ui.DynamicItem[discord.ui.Button], template=r"rdb:(?P<n>\d+)"):  # type: ignore[call-arg]
    """(r13) The second one."""


_NamedErr.__name__ = _RecName("NamedErr")
_NamedView.__name__ = _RecName("NamedView")
_RecDynA.__name__ = _RecName("RecDynA")
_RecDynB.__name__ = _RecName("RecDynB")


async def _file_named_view(client: Any) -> None:
    v = _NamedView(timeout=None)
    v.add_item(discord.ui.Button(label="x", custom_id="zz:2"))
    client._connection.store_view(v, 4242)


def _no_name_method_ran(param: str) -> None:
    assert not NAME_RAN, f"J12: building the proof's text ran a method of a class name ({param}): {NAME_RAN}"


@pytest.mark.parametrize("param", ["timeout", "stopped", "raises", "body-raises", "str-names", "str-sorted"])
@pytest.mark.parametrize("variant", ["contract", "empty_on_timeout", "empty_on_stopped", "raise_through", "no_proof_guard",
                                     "name_uncopied"])
def test_j12_fresh_fails_closed(variant: str, param: str, bot: Any, monkeypatch: Any) -> None:
    """(r12, review r2 F5) ``str-names``: the filed view's class name and the name of the exception class its
    ``__format__`` raises are both str subclasses; the one entry names the view and no method of either name runs.
    (r13) ``str-sorted``: two dynamic item classes named by ``_RecName`` and no named view, so ``sorted`` compares
    str-subclass names; the one entry lists both and no method of a name runs."""
    sk, bt, lt, _k = bot
    use(variant)
    NAME_RAN.clear()
    _setup_on_loop(bt, lt)
    want = {"timeout": "proof unavailable: timeout", "stopped": "proof unavailable: bot loop not running",
            "raises": "proof unavailable: raised RuntimeError", "body-raises": "proof unavailable: raised RuntimeError",
            "str-names": "view store: a NamedView for message 4242 is not the kit build_client was given or one of its "
                         "clones", "str-sorted": "dynamic items: 2 registered (RecDynA, RecDynB)"}[param]

    def boom(_c: Any) -> list[str]:
        raise RuntimeError("synthetic")

    if param == "timeout":
        lt.loop.call_soon_threadsafe(time.sleep, 0.6)  # the bot loop is busy past the timeout
    elif param == "stopped":
        lt.stop()
    elif param == "raises":
        monkeypatch.setattr(sk, "registration_proof", boom)
    elif param == "str-names":
        lt.run(_file_named_view(bt._client))
    elif param == "str-sorted":
        bt._client.add_dynamic_items(_RecDynB, _RecDynA)
    else:
        monkeypatch.setattr(sk, "_prove", boom)
    try:
        if param == "body-raises":
            got = lt.run(_proof_async(sk, bt))
        else:
            got = sk.registration_mismatches(bt, fresh=True, timeout=0.2)
    except Exception as exc:  # noqa: BLE001 - the row's own failure
        if not NAME_RAN:  # r12: a str-subclass name ran: reported below, outside this block, unformatted
            raise AssertionError(f"J12: the proof raised to the caller ({param}): {type(exc).__name__}") from None
        got = None
    finally:
        if param == "timeout":
            time.sleep(0.5)
    _no_name_method_ran(param)
    assert got == [want], f"J12: not a one-entry fail-closed reason ({param}): {got!r}"


# ------------------------------------------------------------------ J13 text only: no discord object in the result

@pytest.mark.parametrize("variant", ["contract", "objects_in_result"])
def test_j13_result_is_text_only(variant: str) -> None:
    sk = use(variant)

    def plant(client: Any) -> None:  # every kind at once
        client.add_view(_plain_view())
        client._connection.store_view(_kit().build_render_view(), 4242)
        client.add_dynamic_items(Dyn)
        client.on_interaction = _h
        client.on_message = on_message
        del client.on_disconnect
        client._listeners.setdefault("message", []).append(_waiter(asyncio.get_running_loop()))

    _c, got = _proof_after(sk, plant)
    reached = h.walk([("result", got)])
    assert not reached, f"J13: a discord object reached the caller through the proof's result: {reached}"
    assert len(got) >= 7 and all(type(e) is str for e in got), f"J13: an entry is not an exact str: {got!r}"
