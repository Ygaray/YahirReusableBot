"""HA-2 rows (quick 261202-8y5, D-58 s9, D-71): ``registration_proof`` and ``BotThread.registration_mismatches``.

Rows J1-J13 compare the live client's registrations with the record ``build_client`` takes as it returns (equality,
both ways) and check the fail-closed, text-only result; S2 is the package export. Moved from the plan-time probes
(red-probes/test_ha2_probe.py on the sketch), each row without the sketch's ``variant`` parameter, against the real
``build_client`` and ``BotThread.registration_mismatches``.

No name of ``yahir_reusable_bot.discord.registration`` is imported at module level: every row calls ``_reg()`` first in
its body, which turns a missing module into an assertion failure naming it (room rule T-6620). The walker and the tap
fakes come from ``test_tap_context`` (pytest's prepend import mode puts tests/ on sys.path).

Synthetic ids only (operator 111, messages 999/998/4242), no network, no token: the bot loop is a plain asyncio loop on
a thread (no gateway connect), set as ``BotThread._loop`` the way tests/test_gateway.py sets it.
"""
from __future__ import annotations

import asyncio
import importlib
import threading
import time
import types
from typing import Any, Callable, Iterator

import discord
import pytest

import test_tap_context as tap
from yahir_reusable_bot.discord.gateway import BotThread, build_client
from yahir_reusable_bot.discord.panelkit import PanelKit
from yahir_reusable_bot.discord.selection import SelectedContext

COUNT = 9


REGISTRATION_MODULE = "yahir_reusable_bot.discord.registration"


def _reg() -> Any:
    """The new module, imported first in each row's body; a missing module fails the row by assertion (T-6620)."""
    try:
        return importlib.import_module(REGISTRATION_MODULE)
    except ModuleNotFoundError as exc:
        missing = f"ModuleNotFoundError: {exc}"
    pytest.fail(missing)


async def _never(*_a: Any) -> Any:
    raise AssertionError("not reached")


async def _noop(_m: Any) -> None:
    return None


def _kit(contributors: list[Any] | None = None) -> PanelKit:
    if contributors is None:
        contributors = [lambda sel: [discord.ui.Button(label="go", custom_id=f"{tap.MARKER}go")]]
    return PanelKit(
        registry=types.SimpleNamespace(by_name={}),
        command_names=(),
        marker=tap.MARKER,
        operator_id=tap.OPERATOR,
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


def _proof_after(reg: Any, plant: Callable[[Any], None] | None = None,
                 before: Callable[[Any], None] | None = None) -> tuple[Any, list[Any]]:
    """On one fresh loop: build_client, optional change between build and setup_hook, setup_hook, then
    ``plant(client)`` and the proof (clones are built on the running loop, as discord.py needs)."""

    async def main() -> tuple[Any, list[Any]]:
        client = build_client(on_message=_noop, view=_kit())
        if before is not None:
            before(client)
        await client.setup_hook()
        if plant is not None:
            plant(client)
        return client, reg.registration_proof(client)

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


Bot = tuple[BotThread, LoopThread, PanelKit]  # the ``bot`` fixture: (BotThread, bot loop, kit)


@pytest.fixture
def bot() -> Iterator[Bot]:
    """(BotThread, loop thread, kit): build_client on the main thread, setup_hook NOT yet run."""
    lt = LoopThread()
    kit = _kit()
    client = build_client(on_message=_noop, view=kit)
    bt = BotThread("synthetic-token", client=client)
    bt._loop = lt.loop  # as tests/test_gateway.py does; no thread start, no gateway connect
    try:
        yield bt, lt, kit
    finally:
        lt.stop()


def _setup_on_loop(bt: Any, lt: LoopThread) -> None:
    lt.run(bt._client.setup_hook())


# ------------------------------------------------------------------ J1 clean / None before setup_hook

def _refused(lt: LoopThread, view: Any) -> tuple[str, Any, Any]:
    """r9 (F2): build_client with ``view``, setup_hook refused by the base checks (it raises), then both calls."""
    bt = BotThread("synthetic-token", client=build_client(on_message=_noop, view=view))
    bt._loop = lt.loop
    try:
        lt.run(bt._client.setup_hook())
        raised = "nothing"
    except Exception as e:  # noqa: BLE001 - the refusal the base setup_hook raises
        raised = type(e).__name__
    return raised, bt.registration_mismatches(), bt.registration_mismatches(fresh=True)


@pytest.mark.parametrize("param", ["setup-ok", "refused-setup"])
def test_j1_clean_after_setup_hook_and_none_before(param: str, bot: Bot) -> None:
    """refused-setup (r9, F2): a stopped kit and a plain View, each refused by setup_hook's base checks: setup_hook
    raises and keeps nothing, so both calls return None (``_keep_proof`` is setup_hook's LAST step)."""
    _reg()
    bt, lt, _kit_ = bot
    if param == "refused-setup":
        stopped = _kit()
        stopped.stop()
        got = [_refused(lt, stopped), _refused(lt, _plain_view())]
        assert [g[0] for g in got] != ["nothing", "nothing"], f"J1: setup_hook refused neither view: {got!r}"
        assert all(g[1] is None and g[2] is None for g in got), f"J1: a refused setup_hook kept a result: {got!r}"
        return
    early, early_fresh = bt.registration_mismatches(), bt.registration_mismatches(fresh=True)
    assert early is None and early_fresh is None, (
        f"J1: registration_mismatches() before setup_hook is not None: plain={early!r} fresh={early_fresh!r}")
    _setup_on_loop(bt, lt)
    got = (bt.registration_mismatches(), bt.registration_mismatches(fresh=True), lt.run(_proof_async(bt)))
    assert got == ([], [], []), f"J1: a clean client after setup_hook is not []: {got!r}"


async def _proof_async(bt: Any) -> list[str]:
    return _reg().registration_proof(bt._client)


# ------------------------------------------------------------------ J2-J8 one row per mismatch kind

J2_PARAMS = ["plain-view", "other-kit-clone"]


@pytest.mark.parametrize("param", J2_PARAMS)
def test_j2_extra_view(param: str) -> None:
    reg = _reg()

    def plant(client: Any) -> None:
        if param == "plain-view":
            client.add_view(_plain_view())
        else:  # an exact PanelCloneView whose owner is ANOTHER PanelKit
            client._connection.store_view(_kit().build_render_view(), 4242)

    _c, got = _proof_after(reg, plant)
    assert any(e.startswith("view store: a ") for e in got if type(e) is str), (
        f"J2: an extra view ({param}) is not reported: {got!r}")


def test_j3_dynamic_item() -> None:
    reg = _reg()
    _c, got = _proof_after(reg, lambda c: c.add_dynamic_items(Dyn))
    assert "dynamic items: 1 registered (Dyn)" in got, f"J3: a registered dynamic item is not reported: {got!r}"


async def _h(*_a: Any) -> None:
    return None


async def on_message(_m: Any) -> None:  # the replacement keeps the event's name (discord.py dispatches by name)
    return None


@pytest.mark.parametrize("param", ["after-setup", "before-setup"])
def test_j4_extra_on_attribute(param: str) -> None:
    reg = _reg()
    if param == "after-setup":
        _c, got = _proof_after(reg, lambda c: setattr(c, "on_interaction", _h))
    else:  # set between build_client and setup_hook: the setup_hook result already names it
        client, _p = _proof_after(reg, before=lambda c: setattr(c, "on_interaction", _h))
        got = reg._RECORDS[client].kept
    assert "event attribute on_interaction: not installed by build_client" in got, (
        f"J4: an extra on_* attribute ({param}) is not reported: {got!r}")


def test_j5_changed_on_attribute() -> None:
    reg = _reg()
    _c, got = _proof_after(reg, lambda c: setattr(c, "on_message", on_message))  # same name, another function
    assert "event attribute on_message: not the one build_client installed" in got, (
        f"J5: a changed on_* attribute is not reported: {got!r}")


def test_j6_missing_hub_on_attribute() -> None:
    reg = _reg()
    _c, got = _proof_after(reg, lambda c: delattr(c, "on_disconnect"))
    assert "event attribute on_disconnect: installed by build_client, now missing" in got, (
        f"J6: a missing hub on_* attribute is not reported: {got!r}")


def _waiter(loop: asyncio.AbstractEventLoop) -> tuple[Any, Any]:
    return (loop.create_future(), lambda *_a: True)


@pytest.mark.parametrize("param", ["wait-for", "extra-events"])
def test_j7_extra_listener(param: str) -> None:
    reg = _reg()

    def plant(client: Any) -> None:
        if param == "wait-for":  # what client.wait_for("message") files
            client._listeners.setdefault("message", []).append(_waiter(asyncio.get_running_loop()))
        else:
            client.extra_events = {"on_message": [_h]}

    want = {"wait-for": "listener message: not installed by build_client",
            "extra-events": "extra_events listener: present, not installed by build_client"}[param]
    _c, got = _proof_after(reg, plant)
    assert want in got, f"J7: an extra listener ({param}) is not reported: {got!r}"


def test_j8_missing_listener() -> None:
    """A client recorded WITH one wait_for listener (the same record call build_client makes), then it goes."""
    reg = _reg()
    loop = asyncio.new_event_loop()
    try:
        client = discord.Client(intents=discord.Intents.none())
        client._listeners["message"] = [_waiter(loop)]
        reg._record_installed(client, _kit())
        clean = reg.registration_proof(client)
        client._listeners.pop("message")
        got = reg.registration_proof(client)
    finally:
        loop.close()
    assert clean == [], f"J8: the recorded client is not clean before the change: {clean!r}"
    assert "listener message: installed by build_client, now missing" in got, (
        f"J8: a missing listener is not reported: {got!r}")


# ------------------------------------------------------------------ J9 the kit's own clones after taps stay clean

def test_j9_clone_after_taps_stays_clean() -> None:
    reg = _reg()

    async def on_tap(tap: Any, i: int) -> None:
        await tap.ack(embed={"title": "t"}, content="working", disabled=True)

    def labels(_s: Any) -> list[Any]:
        return [(str(i), i == 1) for i in range(1, COUNT + 1)]

    kit = _kit([tap._slots().slot_contributor(marker=tap.MARKER, prefix=tap.PREFIX, count=COUNT, labels=labels, on_tap=on_tap)])

    async def main() -> list[str]:
        client = build_client(on_message=_noop, view=kit)
        await client.setup_hook()
        inter = tap.FakeInteraction(client._connection.store_view, custom_id=tap.custom_id(1))
        client._connection._view_store.dispatch_view(2, tap.custom_id(1), inter)
        await tap.drain()
        client._connection.store_view(kit.build_render_view(disabled=True), 998)  # a clone built after the tap
        filed = client._connection._view_store._synced_message_views
        assert set(filed) >= {tap.MESSAGE_ID, 998}, f"J9 setup: the tap's clone was not filed: {sorted(filed)}"
        return reg.registration_proof(client)

    got = asyncio.run(main())
    assert got == [], f"J9: the kit's own clones after taps are reported: {got!r}"


# ------------------------------------------------------------------ J10, J11 fresh=True: later mutation, on the loop

def test_j10_fresh_sees_a_later_mutation(bot: Any) -> None:
    _reg()
    bt, lt, _k = bot
    _setup_on_loop(bt, lt)

    async def mutate() -> None:
        bt._client.on_interaction = _h

    lt.run(mutate())
    kept, fresh = bt.registration_mismatches(), bt.registration_mismatches(fresh=True)
    assert kept == [], f"J10: the setup_hook result changed: {kept!r}"
    assert fresh == ["event attribute on_interaction: not installed by build_client"], (
        f"J10: fresh=True from a worker thread did not see the later mutation: {fresh!r}")


@pytest.mark.parametrize("param", ["worker-thread", "loop-thread"])
def test_j11_fresh_reads_on_the_bot_loop(param: str, bot: Any, monkeypatch: Any) -> None:
    reg = _reg()
    bt, lt, _k = bot
    _setup_on_loop(bt, lt)
    real, seen = reg.registration_proof, []
    real_prove, seen_prove = reg._prove, []  # r5 (F1-07): the read itself, not only the public name

    def recording(client: Any) -> list[str]:
        seen.append(threading.get_ident())
        return real(client)

    def recording_prove(client: Any) -> list[Any]:
        seen_prove.append(threading.get_ident())
        return real_prove(client)

    monkeypatch.setattr(reg, "registration_proof", recording)
    monkeypatch.setattr(reg, "_prove", recording_prove)
    if param == "worker-thread":
        out: list[Any] = []
        t = threading.Thread(target=lambda: out.append(bt.registration_mismatches(fresh=True)))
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
            r = bt.registration_mismatches(fresh=True, timeout=0.5)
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
def test_j12_fresh_fails_closed(param: str, bot: Any, monkeypatch: Any) -> None:
    """(r12, review r2 F5) ``str-names``: the filed view's class name and the name of the exception class its
    ``__format__`` raises are both str subclasses; the one entry names the view and no method of either name runs.
    (r13) ``str-sorted``: two dynamic item classes named by ``_RecName`` and no named view, so ``sorted`` compares
    str-subclass names; the one entry lists both and no method of a name runs."""
    reg = _reg()
    bt, lt, _k = bot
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
        monkeypatch.setattr(reg, "registration_proof", boom)
    elif param == "str-names":
        lt.run(_file_named_view(bt._client))
    elif param == "str-sorted":
        bt._client.add_dynamic_items(_RecDynB, _RecDynA)
    else:
        monkeypatch.setattr(reg, "_prove", boom)
    try:
        if param == "body-raises":
            got = lt.run(_proof_async(bt))
        else:
            got = bt.registration_mismatches(fresh=True, timeout=0.2)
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

def test_j13_result_is_text_only() -> None:
    reg = _reg()

    def plant(client: Any) -> None:  # every kind at once
        client.add_view(_plain_view())
        client._connection.store_view(_kit().build_render_view(), 4242)
        client.add_dynamic_items(Dyn)
        client.on_interaction = _h
        client.on_message = on_message
        del client.on_disconnect
        client._listeners.setdefault("message", []).append(_waiter(asyncio.get_running_loop()))

    _c, got = _proof_after(reg, plant)
    reached = tap.walk([("result", got)])
    assert not reached, f"J13: a discord object reached the caller through the proof's result: {reached}"
    assert len(got) >= 7 and all(type(e) is str for e in got), f"J13: an entry is not an exact str: {got!r}"


# ------------------------------------------------------------------ J14 the order of the entries (code r1 fold, F3)

J14_KINDS = ("view store", "dynamic items", "event attribute", "listener", "extra_events listener")


def _j14_kind_and_name(entry: str) -> tuple[str, str]:
    """(kind, name): the kind is the entry's label (the longest that prefixes it); the name is the word after a kind
    3/4 label, or the whole text for the view store and dynamic items."""
    kind = max((k for k in J14_KINDS if entry.startswith(k + " ") or entry.startswith(k + ":")), key=len)
    if kind in ("view store", "dynamic items"):
        return kind, entry
    return kind, entry[len(kind) + 1:].split(":", 1)[0]


def test_j14_entries_are_sorted_by_name_within_each_kind() -> None:
    """Code r1 fold (D-2883, F3): the entries come out kind by kind (view store, dynamic items, event attribute,
    listener, extra_events listener) and, within each kind, sorted by name (kinds 3 and 4: extra, missing and changed
    names interleaved in name order; view store: by the entry's text)."""
    reg = _reg()

    def plant(client: Any) -> None:  # several entries of each kind, planted in an order that is not sorted
        client._connection.store_view(_kit().build_render_view(), 9999)
        client._connection.store_view(_kit().build_render_view(), 1111)
        client.add_view(_plain_view())
        client.on_zeta = _h
        client.on_message = on_message
        del client.on_disconnect
        client.on_alpha = _h
        loop = asyncio.get_running_loop()
        client._listeners.setdefault("zeta", []).append(_waiter(loop))
        client._listeners.setdefault("alpha", []).append(_waiter(loop))

    _c, got = _proof_after(reg, plant)
    keyed = [_j14_kind_and_name(e) for e in got]
    kinds = [k for k, _n in keyed]
    assert kinds == sorted(kinds, key=J14_KINDS.index), (
        f"J14: the proof's entries are not grouped kind by kind in the stated order: {got!r}")
    per_kind = {k: [n for kk, n in keyed if kk == k] for k in J14_KINDS}
    assert all(names == sorted(names) for names in per_kind.values()), (
        f"J14: the proof's entries are not sorted by name within each kind: {per_kind!r}")
    assert len(per_kind["view store"]) >= 3 and len(per_kind["event attribute"]) == 4 and len(per_kind["listener"]) == 2, (
        f"J14: not every planted entry was reported: {got!r}")


# ------------------------------------------------------------------ S2 the package export


def test_s2_the_package_exports_registration_proof() -> None:
    package = importlib.import_module("yahir_reusable_bot.discord")
    missing = sorted({"registration_proof"} - set(package.__all__))
    assert not missing, f"S2: yahir_reusable_bot.discord does not export {missing}"
