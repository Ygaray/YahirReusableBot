"""FR-069 / FR-070 v2 (D-2794) — a final PanelKit, one bind check, a clone at every hub bind.

The rows of quick 261202-1na "## Test rows" that live in this file (R1-R14, R17, R50-R54,
R56-R59). Every row drives the real routes (``build_client``'s ``setup_hook``,
``summon_panel``, ``PanelKit.on_command`` and discord.py 2.7.1's own ``ViewStore.add_view`` /
``dispatch_view``) against the fakes of ``tests/test_panel_gate_one_door.py``: operator 111, a
tap by user 222, panel message 999 (and 1000 for a consumer's own bind). No login, no network.

Task 1 rule (a): no name that exists only in v2 is imported at module level, so each row
fails on the base for its own reason instead of a collection error. The module-private owner
holder is read at call time by the ``_force_owner`` test lever (Out of model 1).

Neutral wording (S-489): "a type made past finality" is an object whose class is not exactly
``PanelKit`` / ``PanelCloneView`` although ``isinstance`` says it is one (a base whose
``__init_subclass__`` does not chain, a ``__bases__`` reassignment, a ``__class__`` property);
"an unlisted View" is a plain ``discord.ui.View`` the panel does not own.
"""
from __future__ import annotations

import ast
import asyncio
import re
import types
import weakref
from pathlib import Path
from typing import Any

import discord
import pytest
from structlog.testing import capture_logs
from test_panel_gate_one_door import (
    MESSAGE_ID,
    NON_OPERATOR_ID,
    OPERATOR_ID,
    PROBE_ID,
    _Channel,
    _drain,
    _Dyn,
    _kwargs,
    _no_identity,
    _noop,
    _panel,
    _Probe,
    _summon,
    _tap,
)
from test_panelkit_clone_gate import _Interaction as _CmdInteraction
from test_panelkit_clone_gate import _panel as _cmd_panel
from test_panelkit_clone_gate import _User

import yahir_reusable_bot.discord.panelkit as panelkit_module
from yahir_reusable_bot.discord.gateway import build_client, summon_panel
from yahir_reusable_bot.discord.panelkit import DispatchOutcome, PanelCloneView, PanelKit

SELF_BIND_ID = 1000
ERROR_REPLY = "Sorry — something went wrong."
STOPPED_SUMMON = (
    "summon_panel: panel_factory must return a PanelKit that is not finished (stop() ran); "
    "got a finished PanelKit. Nothing was registered or posted."
)
DOOR_TYPE_TEXT = r"a PanelKit \(the operator-gated panel view\); got _"  # both doors (shared tail)
BIND_TEXT = r"a panel bind takes only a PanelCloneView"
REGISTER_TEXT = r"only an exact PanelKit or PanelCloneView registers"
OWNER_TEXT = "its owner must be a PanelKit (the operator-gated panel view)"
PANELKIT_SOURCE = Path(panelkit_module.__file__)


# ---------------------------------------------------------------------------------- #
# Shared helpers


def _force_owner(clone: Any, owner: Any) -> None:
    """The R10 test lever (Out of model 1: module-private hub state). v2 holds a clone's owner
    in ``panelkit._CLONE_OWNERS`` (read here at call time, never imported); the base kept it
    as the plain instance attribute ``_owner``."""
    holder = getattr(panelkit_module, "_CLONE_OWNERS", None)
    if holder is not None:
        holder[clone] = owner
    else:
        vars(clone)["_owner"] = owner


class _Swallow:
    """A base whose ``__init_subclass__`` does not chain (a common registry-mixin slip)."""

    def __init_subclass__(cls, **kw: Any) -> None:
        pass


async def _allow(self: Any, interaction: Any) -> bool:
    return True


def _store(client: discord.Client) -> Any:
    return client._connection._view_store


def _filed(store: Any, message_id: Any = None) -> dict:
    return store._views.get(message_id, {})


def _persistent_tap(user_id: int) -> Any:
    tap = _tap(user_id, PROBE_ID)
    tap.message = None  # ViewStore falls back to the persistent (None) map
    return tap


def _panel_kwargs(hits: list[int]) -> dict[str, Any]:
    kw = _kwargs([lambda sel: [_Probe(hits)]])

    async def _ok(name: str, selection: Any) -> DispatchOutcome:
        return DispatchOutcome(reply="r")

    kw["dispatch"] = _ok
    return kw


def _mro_descriptors(cls: type, *, nondata_only: bool = False) -> list[str]:
    """Every name whose FIRST value in ``cls.__mro__`` has ``__get__`` (derived, never typed);
    ``nondata_only`` keeps the non-data descriptors (no ``__set__``), i.e. the methods."""
    first: dict[str, Any] = {}
    for klass in cls.__mro__:
        for name, value in vars(klass).items():
            first.setdefault(name, value)
    return sorted(
        n for n, v in first.items()
        if hasattr(type(v), "__get__") and not (nondata_only and hasattr(type(v), "__set__"))
    )


def _shadowing_names(obj: object) -> list[str]:
    """The names in ``vars(obj)`` that resolve in ``type(obj).__mro__`` to a descriptor."""
    names = []
    for name in list(vars(obj)):
        for klass in type(obj).__mro__:
            if name in vars(klass):
                if hasattr(type(vars(klass)[name]), "__get__"):
                    names.append(name)
                break
    return names


class _RecChan:
    """A channel double that records every call and files a sent view at 999 (discord.py
    stores the view after the HTTP send)."""

    def __init__(self, store: Any, calls: list[str]) -> None:
        self._store, self.calls, self.id = store, calls, 5

    def pins(self) -> Any:
        self.calls.append("pins")

        async def _none() -> Any:
            for m in ():
                yield m

        return _none()

    async def send(self, *, embed: Any = None, view: Any = None) -> Any:
        self.calls.append("send")
        if view is not None:
            self._store.add_view(view, MESSAGE_ID)

        async def _pin() -> None:
            self.calls.append("pin")

        return types.SimpleNamespace(id=MESSAGE_ID, pin=_pin)


async def _summon_on(ch: Any, factory: Any) -> None:
    async def _cb(*a: Any) -> None:
        ch.calls.append("feedback")

    await summon_panel(
        channel=ch,  # type: ignore[arg-type]
        bot_user=types.SimpleNamespace(id=1),  # type: ignore[arg-type]
        idle_embed=discord.Embed(),
        panel_factory=factory,
        is_owned=lambda m: False,
        on_created=_cb,
        on_resummoned=_cb,
        on_strays_cleaned=_cb,
    )


# ---------------------------------------------------------------------------------- #
# R1-R4 — the r3 routes (build_render_view / walk_children, on the class or the instance)


def test_r3_f1_build_render_view_class_override_never_binds_a_plain_view() -> None:
    hits: list[int] = []
    other_hits: list[int] = []

    async def _main() -> str:
        try:

            class _Sub(PanelKit):
                def build_render_view(self, *, disabled: bool = False) -> Any:
                    v = discord.ui.View(timeout=None)
                    v.add_item(_Probe(other_hits))
                    return v

        except TypeError:
            return "refused at class definition"
        panel = _Sub(**_panel_kwargs(hits))
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        try:
            await client.setup_hook()
        except TypeError:
            return "refused at setup_hook"
        tap = _CmdInteraction(_User(OPERATOR_ID))
        await panel.on_command(tap, "status")  # the hub's cue bind site
        for edit in tap.response.edits:
            store.add_view(edit["view"], MESSAGE_ID)  # what edit_message(view=) does after the HTTP edit
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        return "registered"

    outcome = asyncio.run(_main())
    assert other_hits == [], (
        "non-operator reached the item via the hub's cue bind of an overridden "
        f"build_render_view: hits={other_hits}"
    )
    assert outcome == "refused at class definition"


def test_r3_codex_walk_children_class_override_never_files_an_unlisted_view() -> None:
    other_hits: list[int] = []
    holder: dict[str, Any] = {}

    async def _main() -> str:
        plain = discord.ui.View(timeout=None)  # built on the running loop (dispatchable)
        plain.add_item(_Probe(other_hits))
        holder["plain"] = plain
        try:

            class _Sub(PanelKit):
                def walk_children(self) -> Any:
                    yield from holder["plain"].children

        except TypeError:
            return "refused at class definition"
        panel = _Sub(**_kwargs([]))
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        try:
            await client.setup_hook()
            outcome = "registered"
        except TypeError:
            outcome = "refused at setup_hook"
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        return outcome

    outcome = asyncio.run(_main())
    assert other_hits == [], (
        "non-operator reached an unlisted View's item filed through an overridden "
        f"walk_children: hits={other_hits}"
    )
    assert outcome == "refused at class definition"


@pytest.mark.parametrize(
    "variant", ["panel-assign", "panel-dict-write", "clone-assign", "clone-dict-write"]
)
def test_r3_instance_walk_children_patch(variant: str) -> None:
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
                outcome = (
                    "refused at setup_hook" if variant.startswith("panel")
                    else "refused at registration"
                )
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
        f"non-operator reached an unlisted View's item via an instance walk_children patch: "
        f"hits={other_hits}"
    )
    expected = {
        "panel-assign": "refused at assignment",
        "panel-dict-write": "refused at setup_hook",
        "clone-assign": "refused at assignment",
        "clone-dict-write": "refused at registration",
    }[variant]
    assert outcome == expected
    assert not plain_filed, "the store holds an item of the unlisted View"


@pytest.mark.parametrize("route", ["assign", "dict-write"])
def test_r3_instance_build_render_view_patch(route: str) -> None:
    other_hits: list[int] = []
    executed: list[int] = []

    async def _main() -> str:
        panel = PanelKit(**_panel_kwargs([]))

        def _plain(*, disabled: bool = False) -> Any:
            executed.append(1)
            v = discord.ui.View(timeout=None)
            v.add_item(_Probe(other_hits))
            return v

        if route == "assign":
            try:
                panel.build_render_view = _plain  # type: ignore[method-assign]
            except TypeError:
                return "refused at assignment"
        else:
            panel.__dict__["build_render_view"] = _plain
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        try:
            await client.setup_hook()
        except TypeError:
            return "refused at setup_hook"
        tap = _CmdInteraction(_User(OPERATOR_ID))
        await panel.on_command(tap, "status")  # the hub's cue bind site
        for edit in tap.response.edits:
            store.add_view(edit["view"], MESSAGE_ID)
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        return "registered"

    outcome = asyncio.run(_main())
    how = {"assign": "an instance build_render_view patch",
           "dict-write": "a dict-written build_render_view"}[route]
    assert other_hits == [], f"non-operator reached the item via {how}: hits={other_hits}"
    assert outcome == {"assign": "refused at assignment", "dict-write": "refused at setup_hook"}[route]
    if route == "dict-write":
        assert executed == [], "the door executed the shadow before refusing it"


# ---------------------------------------------------------------------------------- #
# R5 — finality's first layer: any subclass definition is refused ("is final")

_R5_BODIES = [
    "empty", "interaction_check", "on_error", "_scheduled_task", "_dispatch_item",
    "_start_listening_from_store", "add_item",
]
_R5_CASES = [
    pytest.param(cls, form, body, id=f"{cls.__name__}-{form}-{body}")
    for cls in (PanelKit, PanelCloneView)
    for form in ("class-stmt", "type()", "mixin")
    for body in _R5_BODIES
]


@pytest.mark.parametrize("cls,form,body", _R5_CASES)
def test_a_cooperative_subclass_definition_is_refused(cls: type, form: str, body: str) -> None:
    ns: dict[str, Any] = {} if body == "empty" else {body: lambda self, *a: None}
    with pytest.raises(TypeError, match="is final") as err:
        if form == "class-stmt":  # a real class statement (exec only to vary the body)
            stmt = "pass" if body == "empty" else f"def {body}(self, *a):\n        return None"
            exec(f"class _S(cls):\n    {stmt}\n", {"cls": cls})
        elif form == "type()":
            type("_S", (cls,), ns)
        else:  # a cooperative mixin: no __init_subclass__ of its own
            mixin = type("_Mixin", (), ns)
            type("_S", (mixin, cls), {})
    _no_identity(str(err.value))


# ---------------------------------------------------------------------------------- #
# R6 — every bind site refuses a wrong view before any I/O (class patch = the test lever)

_SITES = ["cue", "error_message", "success", "safe_error_edit", "setup_hook", "summon"]
_NTH = {"cue": 1, "error_message": 2, "success": 2, "safe_error_edit": 2, "setup_hook": 1,
        "summon": 1}
_BAD_KINDS = ["plain-view", "foreign-owner-clone", "clone-with-dynamic-item",
              "clone-with-instance-shadow"]


def _bad_render(bad: str, nth: int, produced: list[Any]) -> Any:
    """A replacement for ``PanelKit.build_render_view`` that returns the bad view from the
    ``nth`` call onward (installed by ``monkeypatch.setattr``; class patching is out of
    model, so it is only a lever to hand a hub site a wrong view)."""
    original = PanelKit.build_render_view
    count = [0]

    def _render(self: Any, *, disabled: bool = False) -> Any:
        count[0] += 1
        if count[0] < nth:
            return original(self, disabled=disabled)
        if bad == "plain-view":
            v: Any = discord.ui.View(timeout=None)
            v.add_item(_Probe([]))
        elif bad == "foreign-owner-clone":
            v = original(PanelKit(**_kwargs([])), disabled=disabled)  # owned by ANOTHER panel
        elif bad == "clone-with-dynamic-item":
            v = original(self, disabled=disabled)
            discord.ui.View.add_item(v, _Dyn(7))  # slipped past PanelCloneView.add_item
        else:
            v = original(self, disabled=disabled)
            vars(v)["interaction_check"] = _allow.__get__(v)  # an allow-all instance shadow
        produced.append(v)
        return v

    return _render


@pytest.mark.parametrize("bad", _BAD_KINDS)
@pytest.mark.parametrize("site", _SITES)
def test_every_bind_site_refuses_a_wrong_view_before_any_io(site: str, bad: str) -> None:
    produced: list[Any] = []
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(PanelKit, "build_render_view", _bad_render(bad, _NTH[site], produced))

        if site in ("cue", "error_message", "success", "safe_error_edit"):
            kw: dict[str, Any] = {}
            if site == "error_message":
                kw["outcome"] = DispatchOutcome(error_message="bad pick")
            if site == "safe_error_edit":
                kw["dispatch_raises"] = True
            panel = _cmd_panel(hits=[], **kw)
            tap = _CmdInteraction(_User(OPERATOR_ID))
            asyncio.run(panel.on_command(tap, "status"))
            carrying = [
                e for e in tap.response.edits + tap.original_edits
                if any(e.get("view") is p for p in produced)
            ]
            assert carrying == [], f"the bad view was bound at {site}: {len(carrying)} edit(s)"
            if site == "cue":
                assert tap.response.edits == []
                assert tap.original_edits == []
                assert tap.response.sent == [((ERROR_REPLY,), {"ephemeral": True})]
            else:
                assert tap.original_edits == []
            return

        if site == "setup_hook":

            async def _setup() -> tuple[Any, list[dict], dict]:
                client = build_client(on_message=_noop, view=_panel())
                seen: BaseException | None = None
                with capture_logs() as logs:
                    try:
                        await client.setup_hook()
                    except Exception as err:  # any type: a wrong one fails by assertion naming it, below
                        seen = err
                return seen, logs, _store(client)._views

            exc, logs, views = asyncio.run(_setup())
            if exc is None:
                pytest.fail("DID NOT RAISE TypeError at setup_hook")
            if not isinstance(exc, TypeError):
                pytest.fail(f"expected TypeError at setup_hook, got {type(exc).__name__}: {exc}")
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
            await summon_panel(
                channel=_Chan(),  # type: ignore[arg-type]
                bot_user=types.SimpleNamespace(id=1),  # type: ignore[arg-type]
                idle_embed=discord.Embed(), panel_factory=lambda: _panel(),
                is_owned=lambda m: False, on_created=_cb, on_resummoned=_cb,
                on_strays_cleaned=_cb,
            )

        seen: BaseException | None = None
        try:
            asyncio.run(_summon_main())
        except Exception as err:  # any type: a wrong one fails by assertion naming it, below
            seen = err
        if seen is None:
            pytest.fail("DID NOT RAISE TypeError at summon")
        if not isinstance(seen, TypeError):
            pytest.fail(f"expected TypeError at summon, got {type(seen).__name__}: {seen}")
        assert calls == [], f"summon_panel did Discord I/O before refusing: {calls}"


# ---------------------------------------------------------------------------------- #
# R7 — every hub bind is a PanelCloneView owned by the panel (E1)


@pytest.mark.parametrize("site", ["setup_hook", "summon", "cue", "success"])
def test_hub_binds_only_clones_owned_by_the_panel(site: str) -> None:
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
    assert type(bound) is PanelCloneView, f"{site} bound {type(bound).__name__}"
    assert bound._owner is panel


# ---------------------------------------------------------------------------------- #
# R8 — F3: summon refuses a stopped factory panel before any Discord I/O


@pytest.mark.parametrize("built", ["on-loop", "off-loop"])
def test_f3_summon_refuses_a_stopped_factory_panel_before_any_io(built: str) -> None:
    calls: list[str] = []
    pre: Any = None
    if built == "off-loop":
        pre = PanelKit(**_kwargs([]))  # built with NO running loop
        pre.stop()  # stopped off-loop

    async def _main() -> None:
        panel = pre
        if panel is None:
            panel = PanelKit(**_kwargs([]))  # built ON the loop
            panel.stop()
        client = build_client(on_message=_noop, view=_panel())
        await _summon_on(_RecChan(_store(client), calls), lambda: panel)

    with pytest.raises(ValueError) as err:
        asyncio.run(_main())
    assert str(err.value) == STOPPED_SUMMON
    assert calls == [], f"summon_panel did Discord I/O before refusing: {calls}"


# ---------------------------------------------------------------------------------- #
# R9 — stop() ends the panel on every bound clone (the stopped check is the gate's first)


@pytest.mark.parametrize("user", ["operator", "none", "missing"])
def test_stop_ends_the_panel_on_every_bound_clone(user: str) -> None:
    hits: list[int] = []
    who: Any = {
        "operator": types.SimpleNamespace(id=OPERATOR_ID, bot=False),
        "none": None,
        "missing": discord.utils.MISSING,
    }[user]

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
# R10 (guard) — the registration point refuses a clone whose owner is not a PanelKit


def test_registration_point_refuses_a_clone_whose_owner_is_not_a_panelkit() -> None:
    hits: list[int] = []

    async def _main() -> tuple[str, str, dict]:
        panel = PanelKit(**_panel_kwargs(hits))
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        clone = panel.build_render_view()
        _force_owner(clone, discord.ui.View(timeout=None))  # the lever (Out of model 1)
        text = ""
        try:
            store.add_view(clone, MESSAGE_ID)
            outcome = "registered"
        except TypeError as exc:
            outcome, text = "refused at registration", str(exc)
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        return outcome, text, _filed(store, MESSAGE_ID)

    outcome, text, filed = asyncio.run(_main())
    assert hits == [], f"non-operator reached the item through a clone with a foreign owner: {hits}"
    assert outcome == "refused at registration"
    assert OWNER_TEXT in text, text
    _no_identity(text)
    assert not filed


# ---------------------------------------------------------------------------------- #
# R11 — PanelCloneView refuses a non-PanelKit owner at construction (E5)


@pytest.mark.parametrize("owner", ["plain-view", "none", "object"])
def test_panelclone_refuses_a_non_panelkit_owner_at_construction(owner: str) -> None:
    x: Any = {"plain-view": discord.ui.View(timeout=None), "none": None, "object": object()}[owner]
    with pytest.raises(TypeError):
        PanelCloneView(x)


# ---------------------------------------------------------------------------------- #
# R12a / R12b / R12c — instance shadows of class descriptors (names derived from the MRO)

_R12A = [
    pytest.param(cls, name, id=f"{cls.__name__}-{name}")
    for cls in (PanelKit, PanelCloneView)
    for name in _mro_descriptors(cls, nondata_only=True)
]


@pytest.mark.parametrize("cls,name", _R12A)
def test_assigning_a_class_method_name_on_an_instance_is_refused(cls: type, name: str) -> None:
    panel = PanelKit(**_kwargs([]))
    obj: Any = panel if cls is PanelKit else PanelCloneView(panel)
    value = getattr(obj, name)
    with pytest.raises(TypeError):
        setattr(obj, name, value)
    assert name not in vars(obj)


_R12B = [
    pytest.param(target, name, id=f"{target}-{name}")
    for target in ("panel@setup_hook", "panel@summon", "panel@on_command", "clone@registration",
                   "owner@registration")
    for name in _mro_descriptors(PanelCloneView if target.startswith("clone") else PanelKit)
]


@pytest.mark.parametrize("target,name", _R12B)
def test_a_dict_written_shadow_fails_closed_at_the_next_bind(target: str, name: str) -> None:
    def _shadow(obj: Any) -> None:
        obj.__dict__[name] = getattr(obj, name)  # same behaviour; only the shadow differs

    async def _main() -> tuple[str, Any]:
        if target == "panel@setup_hook":
            panel = _panel()
            _shadow(panel)
            client = build_client(on_message=_noop, view=panel)
            with pytest.raises(TypeError):
                await client.setup_hook()
            return "store", _store(client)._views
        if target == "panel@summon":
            panel = _panel()
            _shadow(panel)
            client = build_client(on_message=_noop, view=_panel())
            ch = _Channel(client)
            with pytest.raises(TypeError):
                await _summon(ch, lambda: panel)
            return "sent", ch.sent
        if target == "panel@on_command":
            panel = _cmd_panel(hits=[])
            client = build_client(on_message=_noop, view=panel)
            await client.setup_hook()
            _shadow(panel)  # written after setup_hook
            tap = _CmdInteraction(_User(OPERATOR_ID))
            await panel.on_command(tap, "status")
            return "edits", tap.response.edits
        if target == "clone@registration":
            panel = _panel()
            client = build_client(on_message=_noop, view=panel)
            clone = panel.build_render_view()
            _shadow(clone)
            store = _store(client)
            with pytest.raises(TypeError):
                store.add_view(clone, MESSAGE_ID)
            return "filed@999", _filed(store, MESSAGE_ID)
        # owner@registration: a CLEAN clone, then the panel's dict-written shadow, then a
        # consumer bind at 1000 (only the registration point's owner line can refuse it)
        panel = _panel()
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        clone = panel.build_render_view()
        _shadow(panel)
        with pytest.raises(TypeError):
            store.add_view(clone, SELF_BIND_ID)
        return "filed@1000", _filed(store, SELF_BIND_ID)

    what, got = asyncio.run(_main())
    assert not got, f"{target}: {what} not empty after a dict-written shadow of {name}"


def test_data_descriptor_assignment_is_forwarded_not_shadowed() -> None:
    """discord.py itself sets ``view.timeout = ...`` (interactions.py:1102-1103): a data
    descriptor is forwarded to its own setter and never lands in ``vars``."""

    async def _main() -> tuple[Any, Any]:
        panel = PanelKit(**_kwargs([]))
        clone = panel.build_render_view()
        clone.timeout = 900.0
        panel.timeout = 900.0
        return panel, clone

    panel, clone = asyncio.run(_main())
    for view in (panel, clone):
        assert view.timeout == 900.0
        assert "timeout" not in vars(view)


def test_premise_normal_operation_sets_no_shadowing_instance_attribute() -> None:
    """E4 premise: normal operation (off/on-loop builds, setup_hook, taps, the three
    on_command binds, summon, stop) leaves no descriptor name in ``vars`` of a panel or of
    any view the hub bound."""
    seen: list[Any] = []

    offloop = _panel()  # built with NO running loop

    async def _main() -> None:
        client = build_client(on_message=_noop, view=offloop)
        await client.setup_hook()
        store = _store(client)
        store.dispatch_view(2, PROBE_ID, _persistent_tap(OPERATOR_ID))
        store.dispatch_view(2, PROBE_ID, _persistent_tap(NON_OPERATOR_ID))
        await _drain()
        seen.extend(it.view for m in store._views.values() for it in m.values())
        for kw in ({}, {"outcome": DispatchOutcome(error_message="bad pick")},
                   {"dispatch_raises": True}):
            panel = _cmd_panel(hits=[], **kw)
            tap = _CmdInteraction(_User(OPERATOR_ID))
            await panel.on_command(tap, "status")
            seen.append(panel)
            seen.extend(e["view"] for e in tap.response.edits + tap.original_edits)
        onloop = _panel()
        ch = _Channel(client)
        await _summon(ch, lambda: onloop)
        seen.extend([onloop, *ch.sent])
        offloop.stop()
        onloop.stop()

    asyncio.run(_main())
    seen.append(offloop)
    assert len(seen) >= 8
    shadows = {f"{type(v).__name__}@{id(v)}": _shadowing_names(v) for v in seen}
    assert all(names == [] for names in shadows.values()), shadows


# ---------------------------------------------------------------------------------- #
# R14 (guard) — the discord.py 2.7.1 facts the design rests on (Lesson 2)

_DISCORD_DIR = Path(discord.__file__).resolve().parent


class _GateView(discord.ui.View):
    """A plain View whose gate records its calls and answers ``allow``."""

    def __init__(self, allow: bool, calls: list[str]) -> None:
        super().__init__(timeout=None)
        self._allow, self._calls = allow, calls

    async def interaction_check(self, interaction: Any) -> bool:
        self._calls.append("gate")
        return self._allow


class _HookView(discord.ui.View):
    """A plain View that records how much the store had filed when its hook ran."""

    def __init__(self, seen: list[int]) -> None:
        super().__init__(timeout=None)
        self._seen = seen

    def _start_listening_from_store(self, store: Any) -> None:
        self._seen.append(sum(len(m) for m in store._views.values()))
        super()._start_listening_from_store(store)


def _fact(fact: str) -> None:  # noqa: C901 — one premise per branch
    if fact == "version":
        assert discord.__version__ == "2.7.1"
    elif fact == "offloop-no-future":
        off = discord.ui.View(timeout=None)  # built with NO running loop
        off.add_item(_Probe([]))

        async def _main() -> tuple[Any, Any]:
            on = discord.ui.View(timeout=None)
            hits: list[int] = []
            on.add_item(_Probe(hits))
            dropped = off._dispatch_item(off.children[0], _tap(OPERATOR_ID, PROBE_ID))
            task = on._dispatch_item(on.children[0], _tap(OPERATOR_ID, PROBE_ID))
            if task is not None:
                await task
            return dropped, hits

        dropped, hits = asyncio.run(_main())
        assert dropped is None and hits == [OPERATOR_ID]
    elif fact == "add_view-calls-hook-first":
        seen: list[int] = []

        async def _main() -> int:
            client = build_client(on_message=_noop, view=_panel())
            v = _HookView(seen)
            v.add_item(_Probe([]))
            _store(client).add_view(v, MESSAGE_ID)
            return len(_filed(_store(client), MESSAGE_ID))

        assert asyncio.run(_main()) == 1 and seen == [0]
    elif fact == "scheduled-task-runs-owner-gate":
        calls: list[str] = []
        hits: list[int] = []

        async def _main() -> None:
            client = build_client(on_message=_noop, view=_panel())
            store = _store(client)
            for allow, mid in ((False, MESSAGE_ID), (True, SELF_BIND_ID)):
                v = _GateView(allow, calls)
                v.add_item(_Probe(hits))
                store.add_view(v, mid)
                store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID, mid))
                await _drain()

        asyncio.run(_main())
        assert calls == ["gate", "gate"] and hits == [NON_OPERATOR_ID]
    elif fact == "dispatch-prefers-message-id":
        at_none: list[int] = []
        at_msg: list[int] = []

        async def _main() -> None:
            client = build_client(on_message=_noop, view=_panel())
            store = _store(client)
            a, b = discord.ui.View(timeout=None), discord.ui.View(timeout=None)
            a.add_item(_Probe(at_none))
            b.add_item(_Probe(at_msg))
            store.add_view(a, None)
            store.add_view(b, MESSAGE_ID)
            store.dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID))
            store.dispatch_view(2, PROBE_ID, _persistent_tap(NON_OPERATOR_ID))
            await _drain()

        asyncio.run(_main())
        assert at_msg == [OPERATOR_ID] and at_none == [NON_OPERATOR_ID]
    elif fact == "client-add_view-finished":

        async def _main() -> str:
            client = build_client(on_message=_noop, view=_panel())
            v = discord.ui.View(timeout=None)
            v.add_item(_Probe([]))
            v.stop()
            try:
                client.add_view(v)
            except ValueError as exc:
                return str(exc)
            return "registered"

        assert asyncio.run(_main()) == "View is already finished."
    elif fact == "send-and-edit-store-after-http":
        import inspect

        send = inspect.getsource(discord.abc.Messageable.send)
        assert send.index("state.http.send_message(") < send.index("state.store_view(view")
        edit = inspect.getsource(discord.InteractionResponse.edit_message)
        assert edit.index("adapter.create_interaction_response(") < edit.index(
            "state.store_view(view"
        )
    elif fact == "add_view-files-dynamic-globally":

        async def _main() -> tuple[bool, bool]:
            client = build_client(on_message=_noop, view=_panel())
            store = _store(client)
            v = discord.ui.View(timeout=None)
            v.add_item(_Dyn(3))
            store.add_view(v, MESSAGE_ID)
            pattern = _Dyn.__discord_ui_compiled_template__  # type: ignore[attr-defined]
            return pattern in store._dynamic_items, bool(_filed(store, MESSAGE_ID))

        assert asyncio.run(_main()) == (True, False)
    elif fact == "v2-items-refused":
        with pytest.raises(ValueError, match="v2 items cannot be added to this view"):
            discord.ui.View(timeout=None).add_item(discord.ui.TextDisplay("x"))
    elif fact == "view-identity-hash-and-weakref":
        assert discord.ui.View.__hash__ is object.__hash__
        assert discord.ui.View.__eq__ is object.__eq__
        v = discord.ui.View(timeout=None)
        assert weakref.ref(v)() is v
    elif fact == "ui-never-names-owner":
        word = re.compile(r"\b_?owner\b")
        hits_ = [
            f"{p.name}:{n}"
            for p in sorted((_DISCORD_DIR / "ui").rglob("*.py"))
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
            if word.search(line)
        ]
        assert hits_ == []
    else:  # hook-read-through-the-instance
        calls_ = [
            (p.relative_to(_DISCORD_DIR).as_posix(), line.strip())
            for p in sorted(_DISCORD_DIR.rglob("*.py"))
            for line in p.read_text(encoding="utf-8").splitlines()
            if "_start_listening_from_store(" in line and not line.lstrip().startswith("def ")
        ]
        assert calls_ == [("ui/view.py", "view._start_listening_from_store(self)")]


@pytest.mark.parametrize(
    "fact",
    [
        "version", "offloop-no-future", "add_view-calls-hook-first",
        "scheduled-task-runs-owner-gate", "dispatch-prefers-message-id",
        "client-add_view-finished", "send-and-edit-store-after-http",
        "add_view-files-dynamic-globally", "v2-items-refused", "view-identity-hash-and-weakref",
        "ui-never-names-owner", "hook-read-through-the-instance",
    ],
)
def test_premise_discord_py_2_7_1(fact: str) -> None:
    _fact(fact)


# ---------------------------------------------------------------------------------- #
# R17 — no view task outlives setup_hook or three summons (the arming is gone)


def test_no_view_task_outlives_setup_hook_or_three_summons() -> None:
    async def _main() -> list[str]:
        client = build_client(on_message=_noop, view=_panel())
        await client.setup_hook()
        for _ in range(3):
            await _summon(_Channel(client), lambda: _panel())
        await _drain()
        return [
            t.get_name() for t in asyncio.all_tasks()
            if t.get_name().startswith("view-arm-") and not t.done()
        ]

    pending = asyncio.run(_main())
    assert pending == [], f"{len(pending)} pending view-arm-* task(s)"


# ---------------------------------------------------------------------------------- #
# R50 / R51 — a clone's owner is fixed at construction (R2-01)


def test_clone_owner_is_fixed_after_construction() -> None:
    hits: list[int] = []
    state: dict[str, Any] = {}

    async def _main() -> str:
        panel = PanelKit(**_kwargs([lambda sel: [_Probe(hits)]]))  # operator 111
        other = PanelKit(**{**_kwargs([]), "operator_id": NON_OPERATOR_ID})  # operator 222
        clone = panel.build_render_view()
        store = discord.ui.view.ViewStore.__new__(discord.ui.view.ViewStore)
        store.__init__(None)
        store.add_view(clone, MESSAGE_ID)
        outcome = "accepted"
        try:
            clone._owner = other
        except TypeError:
            outcome = "refused at assignment"
        except Exception as exc:  # another refusal type: the row fails by assertion naming it, below
            state["wrong_type"] = type(exc).__name__
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        state.update(panel=panel, clone=clone)
        return outcome

    outcome = asyncio.run(_main())
    assert hits == [], (
        "non-operator reached the panel's item through a clone whose _owner was swapped after "
        f"bind: hits={hits}"
    )
    if "wrong_type" in state:
        pytest.fail(f"expected TypeError at the assignment, got {state['wrong_type']}")
    assert outcome == "refused at assignment"
    assert state["clone"]._owner is state["panel"]


def _del_then_assign(c: Any, o: Any) -> None:
    del c._owner
    c._owner = o


def _object_delattr_then_setattr(c: Any, o: Any) -> None:
    object.__delattr__(c, "_owner")
    object.__setattr__(c, "_owner", o)


_OWNER_ROUTES = {  # (write, kind) kind "raise": TypeError at the write; "dict": no effect + refused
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


@pytest.mark.parametrize("route", list(_OWNER_ROUTES))
def test_clone_owner_is_fixed_on_every_write_route(route: str) -> None:
    write, kind = _OWNER_ROUTES[route]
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
        dispatched: list[asyncio.Task[None]] = []
        add_task = store.add_task

        def _keep(task: asyncio.Task[None]) -> None:
            dispatched.append(task)
            add_task(task)

        store.add_task = _keep
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        for task in dispatched:  # retrieve a tap that failed closed (no unretrieved-task log)
            if task.done() and not task.cancelled():
                task.exception()
        state.update(panel=panel, clone=clone)
        if kind == "dict":
            try:
                store.add_view(clone, MESSAGE_ID + 1)
                refiled = "registered"
            except TypeError:
                refiled = "refused at registration"

    asyncio.run(_main())
    assert hits == [], f"{route}: non-operator reached the panel's item after the owner write: hits={hits}"
    assert getattr(state["clone"], "_owner", None) is state["panel"], f"{route}: the clone's owner changed" + (
        "" if hasattr(state["clone"], "_owner") else ": the clone has no attribute '_owner'"
    )
    if kind == "raise":
        assert outcome == "TypeError", f"{route}: expected TypeError at the write, got {outcome}"
    else:
        assert refiled == "refused at registration", f"{route}: the written entry was {refiled} at the next bind"


# ---------------------------------------------------------------------------------- #
# R52 — both classes carry @typing.final (change 15)


def _final_decorated(class_name: str) -> bool:
    tree = ast.parse(PANELKIT_SOURCE.read_text(encoding="utf-8"))
    finals = {
        a.asname or a.name
        for n in tree.body if isinstance(n, ast.ImportFrom) and n.module == "typing"
        for a in n.names if a.name == "final"
    }
    typing_names = {
        a.asname or a.name
        for n in tree.body if isinstance(n, ast.Import)
        for a in n.names if a.name == "typing"
    }
    node = next(
        n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name
    )
    return any(
        (isinstance(d, ast.Name) and d.id in finals)
        or (isinstance(d, ast.Attribute) and d.attr == "final"
            and isinstance(d.value, ast.Name) and d.value.id in typing_names)
        for d in node.decorator_list
    )


@pytest.mark.parametrize("cls", [PanelKit, PanelCloneView], ids=["PanelKit", "PanelCloneView"])
def test_both_classes_are_typing_final(cls: type) -> None:
    assert getattr(cls, "__final__", False) is True, f"{cls.__name__}.__final__ is not True"
    assert _final_decorated(cls.__name__), f"class {cls.__name__} has no @typing.final decorator"


# ---------------------------------------------------------------------------------- #
# R53 (guard, premise) / R54 — a type made past finality


def _bad_panel_cls(kind: str) -> type:
    if kind == "mixin":
        return type("_PastFinalPanel", (_Swallow, PanelKit), {"interaction_check": _allow})
    t = type("_RebasedPanel", (discord.ui.View,), {"interaction_check": _allow})
    t.__bases__ = (PanelKit,)  # runs no __init_subclass__
    return t


class _SpoofPanel(discord.ui.View):
    interaction_check = _allow

    @property  # type: ignore[misc]
    def __class__(self) -> type:  # noqa: D401
        return PanelKit


class _SpoofClone(discord.ui.View):
    interaction_check = _allow

    @property  # type: ignore[misc]
    def __class__(self) -> type:
        return PanelCloneView


def _bad_panel(kind: str, hits: list[int]) -> Any:
    if kind == "class-property":
        sp = _SpoofPanel(timeout=None)
        discord.ui.View.add_item(sp, _Probe(hits))
        return sp
    return _bad_panel_cls(kind)(**_panel_kwargs(hits))


def _bad_clone(kind: str, owner: Any, hits: list[int]) -> Any:
    if kind == "class-property":
        c: Any = _SpoofClone(timeout=None)
        c._owner = owner
    elif kind == "mixin":

        def _init_past(self: Any, o: Any) -> None:
            discord.ui.View.__init__(self, timeout=None)
            _force_owner(self, o)

        cls = type(
            "_PastFinalClone", (_Swallow, PanelCloneView),
            {"interaction_check": _allow, "__init__": _init_past},
        )
        c = cls(owner)
    else:
        t = type("_RebasedClone", (discord.ui.View,), {"interaction_check": _allow})
        c = t(timeout=None)
        t.__bases__ = (PanelCloneView,)
        _force_owner(c, owner)
    discord.ui.View.add_item(c, _Probe(hits))
    return c


@pytest.mark.parametrize("kind", ["mixin", "bases", "class-property"])
@pytest.mark.parametrize("cls", [PanelKit, PanelCloneView], ids=["PanelKit", "PanelCloneView"])
def test_premise_finality_hooks_can_be_skipped(cls: type, kind: str) -> None:
    if kind == "mixin":
        made = type("_S", (_Swallow, cls), {"interaction_check": _allow})  # no TypeError
        assert issubclass(made, cls) and made is not cls
    elif kind == "bases":
        made = type("_T", (discord.ui.View,), {})
        made.__bases__ = (cls,)  # no TypeError, no __init_subclass__
        assert issubclass(made, cls) and made is not cls
    else:
        spoof = (_SpoofPanel if cls is PanelKit else _SpoofClone)(timeout=None)
        assert isinstance(spoof, cls) and type(spoof) is not cls


_R54 = [
    pytest.param(c, k, s, id=f"{c}-{k}-{s}")
    for c in ("PanelKit", "PanelCloneView")
    for k in ("mixin", "bases", "class-property")
    for s in ("setup_hook", "summon", "cue", "registration")
    if not (k == "class-property" and s in ("cue", "registration"))
]


@pytest.mark.parametrize("cls,kind,site", _R54)
def test_a_type_made_past_finality_is_refused_at_every_door(cls: str, kind: str, site: str) -> None:
    hits: list[int] = []
    calls: list[str] = []
    original = PanelKit.build_render_view

    async def _main(mp: pytest.MonkeyPatch) -> tuple[str, str, list[dict]]:
        client = build_client(on_message=_noop, view=PanelKit(**_panel_kwargs([])))
        store = _store(client)
        good = PanelKit(**_panel_kwargs(hits))
        if cls == "PanelKit":
            subject: Any = _bad_panel(kind, hits)
            if site == "cue":  # the R6 lever: a clone of `good`, its owner forced to the subject

                def _lever(self: Any, *, disabled: bool = False) -> Any:
                    c = original(good, disabled=disabled)
                    _force_owner(c, self)
                    return c

                mp.setattr(PanelKit, "build_render_view", _lever)
        else:
            subject = _bad_clone(kind, good, hits)
            if site in ("setup_hook", "summon", "cue"):  # the R6 lever returns the subject
                mp.setattr(PanelKit, "build_render_view", lambda self, *, disabled=False: subject)
        text, edits = "", []
        try:
            if site == "setup_hook":
                door = build_client(on_message=_noop, view=subject if cls == "PanelKit" else good)
                store = _store(door)
                await door.setup_hook()
                outcome = "registered"
            elif site == "summon":
                ch = _RecChan(store, calls)
                await _summon_on(ch, lambda: subject if cls == "PanelKit" else good)
                outcome = "posted"
            elif site == "cue":  # an out-of-model caller runs the panel's command path
                tap = _CmdInteraction(_User(OPERATOR_ID))
                await (subject if cls == "PanelKit" else good).on_command(tap, "status")
                edits = tap.response.edits + tap.original_edits
                for e in edits:
                    try:
                        store.add_view(e["view"], MESSAGE_ID)
                    except TypeError:
                        pass
                outcome = "edited" if edits else "refused at cue"
            else:
                store.add_view(subject, SELF_BIND_ID)
                outcome = "registered"
        except (TypeError, ValueError) as err:
            outcome, text = f"refused at {site}", str(err)
        except Exception as err:  # another type: the row fails by assertion naming it, below
            outcome, text = f"raised {type(err).__name__}", str(err)
        mid = SELF_BIND_ID if site == "registration" else MESSAGE_ID
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID, mid))
        store.dispatch_view(2, PROBE_ID, _persistent_tap(NON_OPERATOR_ID))
        await _drain()
        return outcome, text, edits

    with pytest.MonkeyPatch.context() as mp:
        outcome, text, edits = asyncio.run(_main(mp))
    assert hits == [], (
        f"non-operator reached a callback through a {kind} {cls}: hits={hits} ({outcome} at {site})"
    )
    if outcome.startswith("raised "):
        pytest.fail(
            f"{kind} {cls} at {site}: expected a TypeError or ValueError refusal, "
            f"got {outcome.removeprefix('raised ')}: {text}"
        )
    assert outcome == f"refused at {site}", f"{kind} {cls} at {site}: {outcome}"
    if site == "summon":
        assert calls == [], f"summon_panel did Discord I/O before refusing: {calls}"
    if site == "cue":
        assert edits == []
        return
    want = (
        REGISTER_TEXT if site == "registration"
        else DOOR_TYPE_TEXT if cls == "PanelKit" else BIND_TEXT
    )
    assert re.search(want, text), f"{kind} {cls} at {site} refused for another reason: {text!r}"


# ---------------------------------------------------------------------------------- #
# R56 — the registration hook cannot be shadowed by a vars() entry, nor assigned (B2)


@pytest.mark.parametrize("route", ["vars-write", "assign"])
@pytest.mark.parametrize("cls", ["PanelKit", "PanelCloneView"])
def test_the_registration_hook_is_never_shadowed(cls: str, route: str) -> None:
    hits: list[int] = []

    async def _main() -> str:
        client = build_client(on_message=_noop, view=PanelKit(**_panel_kwargs([])))
        store = _store(client)
        panel = PanelKit(**_panel_kwargs(hits))
        subject: Any = panel if cls == "PanelKit" else panel.build_render_view()
        noop = lambda store: None  # noqa: E731
        if route == "assign":
            try:
                subject._start_listening_from_store = noop
            except TypeError:
                return "refused at assignment"
        else:
            vars(subject)["_start_listening_from_store"] = noop
            vars(subject)["interaction_check"] = _allow.__get__(subject)
        try:
            store.add_view(subject, SELF_BIND_ID)
            outcome = "registered"
        except TypeError:
            outcome = "refused at registration"
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID, SELF_BIND_ID))
        await _drain()
        return outcome

    outcome = asyncio.run(_main())
    assert hits == [], f"{route}: non-operator reached the item past the registration point: hits={hits}"
    assert outcome == {"vars-write": "refused at registration", "assign": "refused at assignment"}[route]


# ---------------------------------------------------------------------------------- #
# R57 — PanelCloneView.__init__ refuses a type made past finality on either side

_R57_KINDS = ["clone-mixin", "owner-mixin"]


def _construct(kind: str) -> str:
    """Build the R57 subject on the running loop; "constructed" or "refused at construction"."""

    async def _main() -> str:
        hits: list[int] = []
        if kind == "clone-mixin":
            cls: Any = type("_S", (_Swallow, PanelCloneView), {})  # skips the class's hook
            owner: Any = PanelKit(**_panel_kwargs(hits))  # an exact PanelKit
        else:
            cls = PanelCloneView  # the exact class
            owner = type("_P", (_Swallow, PanelKit), {"interaction_check": _allow})(
                **_panel_kwargs(hits)
            )
        try:
            cls(owner)
        except TypeError:
            return "refused at construction"
        return "constructed"

    return asyncio.run(_main())


@pytest.mark.parametrize("kind", _R57_KINDS)
def test_panelclone_init_refuses_a_type_made_past_finality(kind: str) -> None:
    outcome = _construct(kind)
    assert outcome == "refused at construction", f"{kind} at construction: {outcome}"


# ---------------------------------------------------------------------------------- #
# R58 — the registration point refuses an exact clone whose owner is a type made past
# finality (methods unchanged): only the exact owner check can refuse it


def test_registration_point_refuses_a_clone_whose_owner_is_a_type_made_past_finality() -> None:
    async def _main() -> tuple[str, str, dict]:
        hits: list[int] = []
        good = PanelKit(**_panel_kwargs(hits))
        client = build_client(on_message=_noop, view=good)
        store = _store(client)
        clone = good.build_render_view()  # an exact clone of an exact PanelKit
        past = type("_P", (_Swallow, PanelKit), {})(**_panel_kwargs(hits))  # methods unchanged
        _force_owner(clone, past)
        text = ""
        try:
            store.add_view(clone, SELF_BIND_ID)
            outcome = "registered"
        except TypeError as exc:
            outcome, text = "refused at registration", str(exc)
        return outcome, text, _filed(store, SELF_BIND_ID)

    outcome, text, filed = asyncio.run(_main())
    assert outcome == "refused at registration", f"owner-mixin at registration: {outcome}"
    assert OWNER_TEXT in text, f"owner-mixin at registration refused for another reason: {text!r}"
    _no_identity(text)
    assert not filed


# ---------------------------------------------------------------------------------- #
# R59 — D-2827: a consumer self-bind of a view built off the loop is refused loudly


@pytest.mark.parametrize("route", ["add_view", "store_view", "clone"])
def test_a_self_bind_of_a_panel_built_off_the_loop_is_refused(route: str) -> None:
    hits: list[int] = []
    panel = PanelKit(**_panel_kwargs(hits))  # built with NO running loop (FR-070 composition root)
    clone = None
    if route == "clone":
        clone = PanelCloneView(panel)  # exact class, exact owner, built with NO running loop
        clone.add_item(_Probe(hits))

    async def _main() -> tuple[str, str, dict]:
        client = build_client(on_message=_noop, view=_panel())  # another, on-loop panel
        store = _store(client)
        text = ""
        try:
            if route == "add_view":
                store.add_view(panel, SELF_BIND_ID)
            elif route == "store_view":
                client._connection.store_view(panel, SELF_BIND_ID)  # what edit_message(view=) calls
            else:
                client.add_view(clone, message_id=SELF_BIND_ID)
            outcome = "registered"
        except ValueError as exc:
            outcome, text = "refused at registration", str(exc)
        store.dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID, SELF_BIND_ID))
        await _drain()
        return outcome, text, _filed(store, SELF_BIND_ID)

    outcome, text, filed = asyncio.run(_main())
    assert outcome == "refused at registration", f"off-loop self-bind via {route}: {outcome}"
    assert "build_render_view()" in text and "event loop" in text
    _no_identity(text)
    assert not filed
