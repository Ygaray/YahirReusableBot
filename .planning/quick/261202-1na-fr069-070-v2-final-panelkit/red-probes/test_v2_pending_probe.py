"""v2 PENDING-PROBE rows (scratch, not committed): each test asserts the v2 expectation of
one row of 261202-1na-PLAN.md "## Test rows" and is run against e1513f5 code to record the
real red reason. Fakes only (discord.py 2.7.1 ViewStore), synthetic ids, no network.

No v2-only name is imported at module level; every row drives the real route.
"""
from __future__ import annotations

import ast
import asyncio
import gc
import shutil
import sys
import types
from pathlib import Path
from typing import Any

import discord
import pytest
from structlog.testing import capture_logs

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_panel_view_sites as vs  # noqa: E402
from test_gateway_offloop_view import (  # noqa: E402
    _Interaction as _OffInteraction,
    _panel as _off_panel,
)
from test_panel_gate_one_door import (  # noqa: E402
    MARKER,
    MESSAGE_ID,
    NON_OPERATOR_ID,
    OPERATOR_ID,
    PROBE_ID,
    _Channel,
    _drain,
    _kwargs,
    _no_identity,
    _noop,
    _panel,
    _Probe,
    _summon,
    _tap,
)
from test_panelkit_clone_gate import (  # noqa: E402
    _Interaction as _CmdInteraction,
    _panel as _cmd_panel,
    _User,
)
from test_summon_panel_factory_type import (  # noqa: E402
    _Channel as _SChannel,
    _Msg,
    _run as _s_run,
    make_panel,
)

from yahir_reusable_bot.discord.gateway import build_client, summon_panel  # noqa: E402
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit  # noqa: E402

ERROR_REPLY = "Sorry — something went wrong."
STOPPED_SUMMON = (
    "summon_panel: panel_factory must return a PanelKit that is not finished (stop() ran); "
    "got a finished PanelKit. Nothing was registered or posted."
)
STOPPED_SETUP = (
    "build_client: view must be a PanelKit that is not finished (stop() ran); "
    "got a finished PanelKit. Nothing was registered or posted."
)


def _store(client: discord.Client) -> Any:
    return client._connection._view_store


def _filed(store: Any, message_id: Any = None) -> dict:
    return store._views.get(message_id, {})


def _persistent_tap(user_id: int) -> Any:
    tap = _tap(user_id, PROBE_ID)
    tap.message = None  # -> ViewStore falls back to the persistent (None) map
    return tap


async def _anoop(*a: Any) -> None:
    return None


# ---------------------------------------------------------------------------------- #
# R3 — instance walk_children patch (panel via setup_hook; clone via ViewStore.add_view)


@pytest.mark.parametrize("variant", ["panel-assign", "panel-dict-write", "clone-assign",
                                     "clone-dict-write"])
def test_R3_instance_walk_children_patch(variant: str):
    other_hits: list[int] = []

    async def _main() -> tuple[str, bool]:
        plain = discord.ui.View(timeout=None)
        plain.add_item(_Probe(other_hits))
        panel = PanelKit(**_kwargs([]))
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        target: Any = panel if variant.startswith("panel") else panel.build_render_view()
        shadow = lambda: iter(plain.children)  # noqa: E731
        outcome = ""
        if variant.endswith("assign"):
            try:
                target.walk_children = shadow
            except TypeError:
                outcome = "refused at assignment"
        else:
            target.__dict__["walk_children"] = shadow
        if not outcome:
            try:
                if variant.startswith("panel"):
                    await client.setup_hook()
                else:
                    store.add_view(target, MESSAGE_ID)
            except TypeError:
                outcome = ("refused at setup_hook" if variant.startswith("panel")
                           else "refused at registration")
            else:
                outcome = "registered"
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        plain_filed = any(
            getattr(it, "view", None) is plain for m in store._views.values() for it in m.values()
        )
        return outcome, plain_filed

    outcome, plain_filed = asyncio.run(_main())
    assert other_hits == [], (
        f"non-operator reached an unlisted View's item via an instance walk_children patch: hits={other_hits}"
    )
    expected = {
        "panel-assign": "refused at assignment",
        "panel-dict-write": "refused at setup_hook",
        "clone-assign": "refused at assignment",
        "clone-dict-write": "refused at registration",
    }[variant]
    assert outcome == expected
    assert not plain_filed


# ---------------------------------------------------------------------------------- #
# R4 [dict-write] — instance build_render_view written into vars(panel)


def test_R4_instance_build_render_view_patch_dict_write():
    other_hits: list[int] = []
    executed: list[int] = []

    async def _main() -> str:
        panel = PanelKit(**_kwargs([]))

        def _plain(*, disabled: bool = False) -> Any:
            executed.append(1)
            v = discord.ui.View(timeout=None)
            v.add_item(_Probe(other_hits))
            return v

        panel.__dict__["build_render_view"] = _plain
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        try:
            await client.setup_hook()
        except TypeError:
            return "refused at setup_hook"
        tap = _CmdInteraction(_User(OPERATOR_ID))
        await panel.on_command(tap, "status")  # the hub's cue bind site
        if tap.response.edits:
            store.add_view(tap.response.edits[0]["view"], MESSAGE_ID)
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        return "registered"

    outcome = asyncio.run(_main())
    assert other_hits == [], (
        f"non-operator reached the item via a dict-written build_render_view: hits={other_hits}"
    )
    assert outcome == "refused at setup_hook"
    assert executed == [], "the door executed the shadow before refusing it"


# ---------------------------------------------------------------------------------- #
# R5 — any subclass of either class is refused ("is final")

_R5_BODIES = ["empty", "interaction_check", "on_error", "_scheduled_task", "_dispatch_item",
              "_start_listening_from_store", "add_item"]
_R5_CASES = [
    pytest.param(cls, form, body, id=f"{cls.__name__}-{form}-{body}")
    for cls in (PanelKit, PanelCloneView)
    for form in ("class-stmt", "type()", "mixin")
    for body in _R5_BODIES
]


@pytest.mark.parametrize("cls,form,body", _R5_CASES)
def test_R5_any_subclass_is_refused(cls: type, form: str, body: str):
    ns: dict[str, Any] = {} if body == "empty" else {body: lambda self, *a: None}
    with pytest.raises(TypeError, match="is final") as err:
        if form == "class-stmt":  # a real class statement (exec only to vary the body)
            stmt = "pass" if body == "empty" else f"def {body}(self, *a):\n        return None"
            exec(f"class _S(cls):\n    {stmt}\n", {"cls": cls})
        elif form == "type()":
            type("_S", (cls,), ns)
        else:
            mixin = type("_Mixin", (), ns)
            type("_S", (mixin, cls), {})
    _no_identity(str(err.value))


# ---------------------------------------------------------------------------------- #
# R6 — every bind site refuses a wrong view before any I/O (class patch = test lever)

_SITES = ["cue", "error_message", "success", "safe_error_edit", "setup_hook", "summon"]
_NTH = {"cue": 1, "error_message": 2, "success": 2, "safe_error_edit": 2, "setup_hook": 1,
        "summon": 1}


def _install_bad_render(monkeypatch: pytest.MonkeyPatch, bad: str, nth: int) -> list[Any]:
    original = PanelKit.build_render_view
    produced: list[Any] = []
    count = [0]

    def _render(self: Any, *, disabled: bool = False) -> Any:
        count[0] += 1
        if count[0] < nth:
            return original(self, disabled=disabled)
        if bad == "plain-view":
            v: Any = discord.ui.View(timeout=None)
            v.add_item(_Probe([]))
        else:
            other = PanelKit(**_kwargs([]))
            v = original(other, disabled=disabled)  # a clone owned by ANOTHER panel
        produced.append(v)
        return v

    monkeypatch.setattr(PanelKit, "build_render_view", _render)
    return produced


@pytest.mark.parametrize("bad", ["plain-view", "foreign-owner-clone"])
@pytest.mark.parametrize("site", _SITES)
def test_R6_every_bind_site_refuses_a_wrong_view_before_any_io(
    site: str, bad: str, monkeypatch: pytest.MonkeyPatch
):
    from test_panelkit_clone_gate import DispatchOutcome

    produced = _install_bad_render(monkeypatch, bad, _NTH[site])

    if site in ("cue", "error_message", "success", "safe_error_edit"):
        kw: dict[str, Any] = {}
        if site == "error_message":
            kw["outcome"] = DispatchOutcome(error_message="bad pick")
        if site == "safe_error_edit":
            kw["dispatch_raises"] = True
        panel = _cmd_panel(hits=[], **kw)
        tap = _CmdInteraction(_User(OPERATOR_ID))
        asyncio.run(panel.on_command(tap, "status"))
        carrying = [e for e in tap.response.edits + tap.original_edits
                    if any(e.get("view") is p for p in produced)]
        assert carrying == [], f"the bad view was bound at {site}: {len(carrying)} edit(s)"
        if site == "cue":
            assert tap.response.edits == []
            assert tap.original_edits == []
            assert tap.response.sent == [((ERROR_REPLY,), {"ephemeral": True})]
        else:
            assert tap.original_edits == []
        return

    if site == "setup_hook":
        async def _setup() -> tuple[Any, list[dict]]:
            panel = _panel()
            client = build_client(on_message=_noop, view=panel)
            with capture_logs() as logs:
                with pytest.raises(TypeError) as err:
                    await client.setup_hook()
            return (err.value, logs, _store(client)._views)

        exc, logs, views = asyncio.run(_setup())
        crit = [e for e in logs if e.get("log_level") == "critical"]
        assert len(crit) == 1 and crit[0]["error"] == str(exc)
        assert views == {}
        return

    calls: list[str] = []

    class _Chan:
        def pins(self) -> Any:
            calls.append("pins")

            async def _g() -> Any:
                for m in ():
                    yield m

            return _g()

        async def send(self, **kw: Any) -> Any:
            calls.append("send")

            async def _pin() -> None:
                calls.append("pin")

            return types.SimpleNamespace(id=MESSAGE_ID, pin=_pin)

    async def _cb(*a: Any) -> None:
        calls.append("feedback")

    async def _summon_main() -> None:
        await summon_panel(channel=_Chan(), bot_user=types.SimpleNamespace(id=1),  # type: ignore[arg-type]
                           idle_embed=discord.Embed(), panel_factory=lambda: _panel(),
                           is_owned=lambda m: False, on_created=_cb, on_resummoned=_cb,
                           on_strays_cleaned=_cb)

    with pytest.raises(TypeError):
        asyncio.run(_summon_main())
    assert calls == [], f"summon_panel did Discord I/O before refusing: {calls}"


# ---------------------------------------------------------------------------------- #
# R7 — every hub bind is a PanelCloneView owned by the panel


@pytest.mark.parametrize("site", ["setup_hook", "summon", "cue", "success"])
def test_R7_hub_binds_only_clones_owned_by_the_panel(site: str):
    async def _main() -> tuple[Any, Any]:
        if site == "setup_hook":
            panel = _panel()
            client = build_client(on_message=_noop, view=panel)
            await client.setup_hook()
            item = _filed(_store(client)).get((2, PROBE_ID))
            return panel, getattr(item, "view", None)
        if site == "summon":
            panel = _panel()
            client = build_client(on_message=_noop, view=_panel())
            ch = _Channel(client)
            await _summon(ch, lambda: panel)
            return panel, ch.sent[0]
        panel = _cmd_panel(hits=[])
        tap = _CmdInteraction(_User(OPERATOR_ID))
        await panel.on_command(tap, "status")
        bound = tap.response.edits[0]["view"] if site == "cue" else tap.original_edits[-1]["view"]
        return panel, bound

    panel, bound = asyncio.run(_main())
    assert bound is not panel, f"{site} bound the PanelKit itself"
    assert isinstance(bound, PanelCloneView), f"{site} bound {type(bound).__name__}"
    assert bound._owner is panel


# ---------------------------------------------------------------------------------- #
# R8 [off-loop] — summon refuses a stopped factory panel before any I/O


def test_R8_f3_summon_refuses_a_stopped_factory_panel_before_any_io_offloop():
    calls: list[str] = []

    class _Chan:
        def pins(self) -> Any:
            calls.append("pins")

            async def _g() -> Any:
                for m in ():
                    yield m

            return _g()

        async def send(self, **kw: Any) -> Any:
            calls.append("send")

            async def _pin() -> None:
                calls.append("pin")

            return types.SimpleNamespace(id=MESSAGE_ID, pin=_pin)

    async def _cb(*a: Any) -> None:
        calls.append("feedback")

    panel = PanelKit(**_kwargs([]))  # built off-loop
    panel.stop()  # stopped off-loop

    async def _main() -> None:
        await summon_panel(channel=_Chan(), bot_user=types.SimpleNamespace(id=1),  # type: ignore[arg-type]
                           idle_embed=discord.Embed(), panel_factory=lambda: panel,
                           is_owned=lambda m: False, on_created=_cb, on_resummoned=_cb,
                           on_strays_cleaned=_cb)

    with pytest.raises(ValueError) as err:
        asyncio.run(_main())
    assert str(err.value) == STOPPED_SUMMON
    assert calls == []


# ---------------------------------------------------------------------------------- #
# R9 — stop() ends the panel on every bound clone


@pytest.mark.parametrize("user", ["operator", "none", "missing"])
def test_R9_stop_ends_the_panel_on_every_bound_clone(user: str):
    hits: list[int] = []
    who: Any = {"operator": types.SimpleNamespace(id=OPERATOR_ID, bot=False), "none": None,
                "missing": discord.utils.MISSING}[user]

    async def _main() -> None:
        panel = _panel(hits)
        client = build_client(on_message=_noop, view=panel)
        await client.setup_hook()
        store = _store(client)
        store.add_view(panel.build_render_view(), MESSAGE_ID)  # the clone bound at 999
        panel.stop()
        at_msg = _tap(OPERATOR_ID, PROBE_ID)
        at_msg.user = who
        persistent = _persistent_tap(OPERATOR_ID)
        persistent.user = who
        store.dispatch_view(2, PROBE_ID, at_msg)
        store.dispatch_view(2, PROBE_ID, persistent)
        await _drain()

    with capture_logs() as logs:
        asyncio.run(_main())
    assert hits == [], f"a tap reached the callback after panel.stop(): hits={hits}"
    stopped = [e for e in logs if e.get("event") == "panel reject (stopped)"]
    assert len(stopped) == 2, (
        f"expected 2 'panel reject (stopped)' logs, got events {[e.get('event') for e in logs]}"
    )


# ---------------------------------------------------------------------------------- #
# R11 — PanelCloneView refuses a non-PanelKit owner at construction


@pytest.mark.parametrize("owner", ["plain-view", "none", "object"])
def test_R11_panelclone_refuses_a_non_panelkit_owner_at_construction(owner: str):
    x: Any = {"plain-view": discord.ui.View(timeout=None), "none": None,
              "object": object()}[owner]
    with pytest.raises(TypeError):
        PanelCloneView(x)


# ---------------------------------------------------------------------------------- #
# R12a/R12b — instance shadows of class descriptors (names derived from the MRO)


def _mro_descriptors(cls: type, *, nondata_only: bool) -> list[str]:
    first: dict[str, Any] = {}
    for klass in cls.__mro__:
        for name, value in vars(klass).items():
            first.setdefault(name, value)
    return sorted(
        n for n, v in first.items()
        if hasattr(type(v), "__get__") and not (nondata_only and hasattr(type(v), "__set__"))
    )


_R12A = [
    pytest.param(cls, name, id=f"{cls.__name__}-{name}")
    for cls in (PanelKit, PanelCloneView)
    for name in _mro_descriptors(cls, nondata_only=True)
]


@pytest.mark.parametrize("cls,name", _R12A)
def test_R12a_assigning_a_class_method_name_on_an_instance_is_refused(cls: type, name: str):
    panel = PanelKit(**_kwargs([]))
    obj: Any = panel if cls is PanelKit else PanelCloneView(panel)
    value = getattr(obj, name)
    with pytest.raises(TypeError):
        setattr(obj, name, value)
    assert name not in vars(obj)


_R12B = [
    pytest.param(target, name, id=f"{target}-{name}")
    for target in ("panel@setup_hook", "panel@summon", "panel@on_command", "clone@registration")
    for name in _mro_descriptors(
        PanelCloneView if target.startswith("clone") else PanelKit, nondata_only=False
    )
]


@pytest.mark.parametrize("target,name", _R12B)
def test_R12b_a_dict_written_shadow_fails_closed_at_the_next_bind(target: str, name: str):
    def _shadow(obj: Any) -> None:
        obj.__dict__[name] = getattr(obj, name)  # same behaviour; only the shadow differs

    async def _main() -> Any:
        if target == "panel@setup_hook":
            panel = _panel()
            _shadow(panel)
            client = build_client(on_message=_noop, view=panel)
            with pytest.raises(TypeError):
                await client.setup_hook()
            return ("store", _store(client)._views)
        if target == "panel@summon":
            panel = _panel()
            _shadow(panel)
            client = build_client(on_message=_noop, view=_panel())
            ch = _Channel(client)
            with pytest.raises(TypeError):
                await _summon(ch, lambda: panel)
            return ("sent", ch.sent)
        if target == "panel@on_command":
            panel = _cmd_panel(hits=[])
            client = build_client(on_message=_noop, view=panel)
            await client.setup_hook()
            _shadow(panel)  # written after setup_hook
            tap = _CmdInteraction(_User(OPERATOR_ID))
            await panel.on_command(tap, "status")
            return ("edits", tap.response.edits)
        panel = _panel()
        client = build_client(on_message=_noop, view=panel)
        clone = panel.build_render_view()
        _shadow(clone)
        store = _store(client)
        with pytest.raises(TypeError):
            store.add_view(clone, MESSAGE_ID)
        return ("filed@999", _filed(store, MESSAGE_ID))

    what, got = asyncio.run(_main())
    assert not got, f"{target}: {what} not empty after a dict-written shadow of {name}"


# ---------------------------------------------------------------------------------- #
# R15, R17, R18, R20 — FR-070 / stopped door (O rows, changed)


def test_R15_offloop_panelkit_tap_is_scheduled_and_reaches_callback():
    hits: list[int] = []
    panel = _off_panel(hits)  # built with NO running loop
    client = build_client(on_message=_noop, view=panel)

    async def _main() -> tuple[int, Any, list[str]]:
        await client.setup_hook()
        store = _store(client)
        scheduled: list[Any] = []
        orig = store.add_task

        def _count(t: Any) -> None:
            scheduled.append(t)
            orig(t)

        store.add_task = _count
        store.dispatch_view(2, PROBE_ID, _OffInteraction())
        for _ in range(5):
            await asyncio.sleep(0)
        item = _filed(store).get((2, PROBE_ID))
        arm = [t.get_name() for t in asyncio.all_tasks() if t.get_name().startswith("view-arm-")]
        return len(scheduled), getattr(item, "view", None), arm

    tasks, view, arm = asyncio.run(_main())
    assert tasks == 1
    assert hits == [1]
    assert isinstance(view, PanelCloneView), f"the None-map item's view is {type(view).__name__}"
    assert view._owner is panel
    assert arm == []


def test_R17_no_view_task_outlives_setup_hook_or_three_summons():
    async def _main() -> list[str]:
        client = build_client(on_message=_noop, view=_panel())
        await client.setup_hook()
        for _ in range(3):
            await _summon(_Channel(client), lambda: _panel())
        await _drain()
        return [t.get_name() for t in asyncio.all_tasks()
                if t.get_name().startswith("view-arm-") and not t.done()]

    pending = asyncio.run(_main())
    assert pending == [], f"{len(pending)} pending view-arm-* task(s)"


def test_R18_view_built_on_a_foreign_loop_still_dispatches_and_leaks_nothing():
    hits: list[int] = []

    async def _build() -> PanelKit:
        return _off_panel(hits)

    panel: Any = asyncio.run(_build())  # loop A (now closed)
    client: Any = build_client(on_message=_noop, view=panel)
    errors: list[Any] = []

    async def _main() -> int:
        asyncio.get_running_loop().set_exception_handler(lambda loop, ctx: errors.append(ctx))
        await client.setup_hook()
        store = _store(client)
        scheduled: list[Any] = []
        orig = store.add_task

        def _count(t: Any) -> None:
            scheduled.append(t)
            orig(t)

        store.add_task = _count
        store.dispatch_view(2, PROBE_ID, _OffInteraction())
        for _ in range(5):
            await asyncio.sleep(0)
        return len(scheduled)

    with capture_logs() as logs:
        tasks = asyncio.run(_main())
    client = panel = None
    del _main
    gc.collect()
    assert tasks == 1
    assert hits == [1]
    assert errors == [], [e.get("message") for e in errors]
    arming = [e for e in logs if e["event"] == "view arming wait ended"]
    assert len(arming) == 0, f"arming log present: {arming}"


@pytest.mark.parametrize("built", ["on-loop", "off-loop"])
def test_R20_stopped_view_is_refused_at_setup_hook_with_the_door_text(built: str):
    """[on-loop] = O::test_stopped_view_fails_loudly_at_setup_hook (changed);
    [off-loop] = O::test_view_stopped_off_loop_is_refused_at_setup_hook_not_revived (changed)."""
    hits: list[int] = []
    pre: Any = None
    if built == "off-loop":
        pre = _off_panel(hits)
        pre.stop()

    async def _main() -> tuple[str, int]:
        panel = pre
        if panel is None:
            panel = _off_panel(hits)  # built ON the loop
            panel.stop()
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        try:
            await client.setup_hook()
        except ValueError as exc:
            store.dispatch_view(2, PROBE_ID, _OffInteraction())
            await _drain()
            return str(exc), len(store._views)
        return "registered", len(store._views)

    text, filed = asyncio.run(_main())
    assert text == STOPPED_SETUP
    assert filed == 0
    assert hits == []


# ---------------------------------------------------------------------------------- #
# R16 — summon binds a loop-built clone of an off-loop factory panel


def test_R16_summon_binds_a_loop_built_clone_of_an_offloop_factory_panel():
    hits: list[int] = []
    offloop = _panel(hits)  # built with NO running loop

    async def _main() -> tuple[int, Any]:
        client = build_client(on_message=_noop, view=_panel())
        ch = _Channel(client)
        await _summon(ch, lambda: offloop)
        store = _store(client)
        scheduled: list[Any] = []
        orig = store.add_task

        def _count(t: Any) -> None:
            scheduled.append(t)
            orig(t)

        store.add_task = _count
        store.dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID))
        await _drain()
        return len(scheduled), ch.sent[0]

    tasks, sent = asyncio.run(_main())
    assert tasks == 1
    assert hits == [OPERATOR_ID]
    assert isinstance(sent, PanelCloneView), f"ch.sent[0] is {type(sent).__name__}"
    assert sent._owner is offloop


# ---------------------------------------------------------------------------------- #
# R22 [shadowed-panel, bad-clone] — setup_hook logs the refusal at CRITICAL then re-raises


@pytest.mark.parametrize("bad", ["shadowed-panel", "bad-clone"])
def test_R22_setup_hook_logs_the_refusal_at_critical_then_reraises(
    bad: str, monkeypatch: pytest.MonkeyPatch
):
    if bad == "bad-clone":
        monkeypatch.setattr(PanelKit, "build_render_view",
                            lambda self, *, disabled=False: discord.ui.View(timeout=None))

    async def _main() -> tuple[BaseException, list[dict[str, Any]]]:
        view = _panel()
        if bad == "shadowed-panel":
            view.__dict__["build_render_view"] = view.build_render_view
        client = build_client(on_message=_noop, view=view)
        with capture_logs() as logs:
            with pytest.raises((TypeError, ValueError)) as err:
                await client.setup_hook()
        return err.value, logs

    exc, logs = asyncio.run(_main())
    critical = [e for e in logs if e.get("log_level") == "critical"]
    assert len(critical) == 1
    assert critical[0]["event"] == "persistent view refused at setup_hook"
    assert critical[0]["error"] == str(exc)
    _no_identity(repr(critical[0]))


# ---------------------------------------------------------------------------------- #
# R24/R25 — a PanelKit whose gate is replaced, at both doors (v2 outcomes)


async def _allow_all(self: Any, interaction: Any) -> bool:
    return True


def _v2_gate_replaced_panel(how: str, hits: list[int]) -> Any:
    if how == "class-override":
        try:
            class _Open(PanelKit):
                async def interaction_check(self, interaction: Any) -> bool:
                    return True
        except TypeError as exc:
            _no_identity(str(exc))
            return "refused at class definition"
        return _panel(hits, cls=_Open)
    if how == "subclass-then-patched":
        try:
            class _Patched(PanelKit):
                pass
        except TypeError as exc:
            _no_identity(str(exc))
            return "refused at class definition"
        _Patched.interaction_check = _allow_all  # type: ignore[method-assign]
        return _panel(hits, cls=_Patched)
    panel = _panel(hits)
    if how == "instance-attribute":
        try:
            panel.interaction_check = types.MethodType(_allow_all, panel)
        except TypeError as exc:
            _no_identity(str(exc))
            return "refused at assignment"
        return panel
    panel.__dict__["interaction_check"] = types.MethodType(_allow_all, panel)
    return panel


V2_HOWS = ["class-override", "subclass-then-patched", "instance-attribute",
           "instance-dict-write"]


@pytest.mark.parametrize("how", V2_HOWS)
def test_R24_build_client_refuses_a_panelkit_whose_gate_is_replaced(how: str):
    hits: list[int] = []

    async def _main() -> str:
        panel = _v2_gate_replaced_panel(how, hits)
        if isinstance(panel, str):
            return panel
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        try:
            await client.setup_hook()
        except TypeError as exc:
            _no_identity(str(exc))
            outcome = "refused at setup_hook"
        else:
            outcome = "registered"
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        return outcome

    outcome = asyncio.run(_main())
    assert hits == [], f"non-operator reached the probe through a replaced gate: {hits}"
    expected = {"class-override": "refused at class definition",
                "subclass-then-patched": "refused at class definition",
                "instance-attribute": "refused at assignment",
                "instance-dict-write": "refused at setup_hook"}[how]
    assert outcome == expected


@pytest.mark.parametrize("how", V2_HOWS)
def test_R25_summon_panel_refuses_a_panelkit_whose_gate_is_replaced(how: str):
    hits: list[int] = []

    async def _main() -> tuple[str, list[Any]]:
        client = build_client(on_message=_noop, view=_panel())
        ch = _Channel(client)
        panel = _v2_gate_replaced_panel(how, hits)
        if isinstance(panel, str):
            return panel, ch.sent
        try:
            await _summon(ch, lambda: panel)
        except TypeError as exc:
            _no_identity(str(exc))
            outcome = "refused at summon"
        else:
            outcome = f"posted {len(ch.sent)}"
        _store(client).dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        return outcome, ch.sent

    outcome, sent = asyncio.run(_main())
    assert hits == [], f"non-operator reached the probe on the summoned panel: {hits}"
    expected = {"class-override": "refused at class definition",
                "subclass-then-patched": "refused at class definition",
                "instance-attribute": "refused at assignment",
                "instance-dict-write": "refused at summon"}[how]
    assert outcome == expected
    assert sent == []


# ---------------------------------------------------------------------------------- #
# R33 — summon happy path posts a PanelCloneView owned by the factory panel


def test_R33_panelkit_factory_still_posts_pins_and_replaces_exactly_as_before():
    old = _Msg()
    fresh = _Msg()
    channel = _SChannel([old], fresh)
    calls: list[str] = []
    built: list[PanelKit] = []

    def factory() -> PanelKit:
        built.append(make_panel())
        return built[-1]

    _s_run(channel, factory, calls)
    assert len(built) == 1
    assert len(channel.sends) == 1
    sent = channel.sends[0]["view"]
    assert isinstance(sent, PanelCloneView), f"sends[0]['view'] is {type(sent).__name__}"
    assert sent._owner is built[0]
    assert channel.sends[0]["embed"].description == "idle"
    assert fresh.pinned is True
    assert old.deleted is True
    assert calls == ["resummoned"]


# ---------------------------------------------------------------------------------- #
# R41-R43 — the v2 AST guard (scan root yahir_reusable_bot/, direct _bindable(...) only)

PKG_ROOT = Path(__file__).resolve().parents[1] / "yahir_reusable_bot"
V2_PKG = "yahir_reusable_bot"
BIND_HELPER = f"{V2_PKG}.discord.panelkit._bindable"
DOOR_HELPER = f"{V2_PKG}.discord.panelkit._require_panelkit"
EXPECTED_BIND_SITES = sorted([
    "discord/panelkit.py:on_command:edit_message",
    "discord/panelkit.py:on_command:edit_original_response",
    "discord/panelkit.py:on_command:edit_original_response",
    "discord/panelkit.py:_safe_error_edit:edit_original_response",
    "discord/gateway.py:setup_hook:add_view",
    "discord/gateway.py:summon_panel:send",
])


@pytest.fixture
def v2pkg(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(vs, "PKG", V2_PKG)  # _Module names modules from vs.PKG


def _callee(call: ast.Call) -> str | None:
    fn = call.func
    return fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", None)


def bind_site_keys(root: Path) -> list[str]:
    keys = []
    for m in vs._parse(root):
        for call, _ in vs._bind_sites(m):
            fn = vs._enclosing_func(call)
            keys.append(f"{m.path.relative_to(root).as_posix()}:"
                        f"{getattr(fn, 'name', '<module>')}:{_callee(call)}")
    return sorted(keys)


def direct_bindable_violations(root: Path) -> list[str]:
    bad = []
    for m in vs._parse(root):
        for call, value in vs._bind_sites(m):
            if not (isinstance(value, ast.Call) and m.resolve(value.func) == BIND_HELPER):
                bad.append(f"{m.path.relative_to(root).as_posix()}:{value.lineno}: "
                           f"{ast.unparse(call)[:80]}")
    return bad


def v2_helper_violations(root: Path) -> list[str]:
    mods = {m.name: m for m in vs._parse(root)}
    pk = mods.get(f"{V2_PKG}.discord.panelkit")
    if pk is None:
        return ["panelkit.py missing"]
    bad: list[str] = []
    fn = next((n for n in pk.tree.body if isinstance(n, ast.FunctionDef)
               and n.name == "_bindable"), None)
    if fn is None or len(fn.args.args) < 2:
        bad.append("panelkit._bindable missing")
    else:
        a0, a1 = fn.args.args[0].arg, fn.args.args[1].arg

        def _clauses(test: ast.expr) -> list[str]:
            if not (isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not)
                    and isinstance(test.operand, ast.BoolOp)
                    and isinstance(test.operand.op, ast.And)):
                return []
            return [ast.unparse(v) for v in test.operand.values]

        want = {f"isinstance({a0}, PanelCloneView)", f"{a0}._owner is {a1}",
                f"isinstance({a1}, PanelKit)"}
        ok = any(isinstance(n, ast.If) and want <= set(_clauses(n.test))
                 and any(isinstance(s, ast.Raise) for s in n.body) for n in ast.walk(fn))
        if not ok:
            bad.append("_bindable has no `if not (isinstance(view, PanelCloneView) and "
                       "view._owner is owner and isinstance(owner, PanelKit)): raise`")
        rets = [n for n in ast.walk(fn) if isinstance(n, ast.Return)]
        if not rets or any(getattr(r.value, "id", None) != a0 for r in rets):
            bad.append("_bindable must return exactly the checked view")
    users = {getattr(vs._enclosing_func(n), "name", None)
             for m in mods.values() for n in ast.walk(m.tree)
             if isinstance(n, ast.Call) and m.resolve(n.func) == DOOR_HELPER}
    for door in ("summon_panel", "setup_hook"):
        if door not in users:
            bad.append(f"registration door {door} does not call _require_panelkit")
    return bad


def v2_guard_violations(root: Path) -> list[str]:
    bases = vs.view_class_bases(root)
    extra = [f"view subclass {c}" for c in sorted(set(bases) - vs.GATED_CLASSES)]
    shape = [f"gated class {c} bases {bases.get(c)}" for c in sorted(vs.GATED_CLASSES)
             if bases.get(c) != ["discord.ui.View"]]
    keys = bind_site_keys(root)
    pin = [] if keys == EXPECTED_BIND_SITES else [f"bind-site list drifted: {keys}"]
    return (direct_bindable_violations(root) + pin + extra + shape
            + v2_helper_violations(root) + vs.unresolved_base_violations(root)
            + vs.double_star_violations(root))


def test_R41_every_bind_site_is_a_direct_bindable_call(v2pkg: None):
    assert direct_bindable_violations(PKG_ROOT) == []


def test_R42_the_bind_helper_is_the_ruling_predicate_and_the_doors_call_the_door_check(
    v2pkg: None,
):
    assert v2_helper_violations(PKG_ROOT) == []


def test_R43_the_whole_guard_is_clean_on_the_package(v2pkg: None):
    assert v2_guard_violations(PKG_ROOT) == []


def test_R43_the_scratch_copy_of_the_package_is_clean(v2pkg: None, tmp_path: Path):
    dst = tmp_path / "yahir_reusable_bot"
    shutil.copytree(PKG_ROOT, dst, ignore=shutil.ignore_patterns("__pycache__"))
    assert v2_guard_violations(dst) == []


def test_R40_control_bind_site_list_matches_at_e1513f5(v2pkg: None):
    """Control (not a PENDING row): the derived site list equals the six pinned keys."""
    assert bind_site_keys(PKG_ROOT) == EXPECTED_BIND_SITES
