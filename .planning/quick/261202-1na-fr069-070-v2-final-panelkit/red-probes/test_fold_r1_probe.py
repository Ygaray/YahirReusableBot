"""Review r1 fold probe (planner, test-only; T-6429 ruling A, B1, B2, B5): the shape of rows R53, R54, R56, the two
new R6 bad kinds and the rule-1b AST rule, run against the current tree (library == e1513f5) to record each row's red
reason. Fakes only (discord.py 2.7.1 ViewStore), synthetic ids 111/222/999, no network. Imports no v2-only name.

Neutral wording (S-489): "a type made past finality" = an object whose class is not exactly PanelKit / PanelCloneView
although `isinstance` says it is one (a base whose __init_subclass__ does not chain, a __bases__ reassignment, a
__class__ property); "out-of-model caller" = a test that calls a panel method directly.
"""
from __future__ import annotations

import ast
import asyncio
import sys
import types
from pathlib import Path
from typing import Any

import discord
import pytest

sys.path.insert(0, "tests")
from test_panel_gate_one_door import (  # noqa: E402
    MESSAGE_ID,
    NON_OPERATOR_ID,
    OPERATOR_ID,
    PROBE_ID,
    _Dyn,
    _drain,
    _kwargs,
    _noop,
    _Probe,
    _tap,
)
from test_panelkit_clone_gate import _Interaction as _CmdInteraction, _User  # noqa: E402

import yahir_reusable_bot.discord.panelkit as pk  # noqa: E402
from yahir_reusable_bot.discord.gateway import build_client, summon_panel  # noqa: E402
from yahir_reusable_bot.discord.panelkit import DispatchOutcome, PanelCloneView, PanelKit  # noqa: E402

ERROR_REPLY = "Sorry — something went wrong."
DOOR_TYPE_TEXT = r"must be a PanelKit \(the operator-gated panel view\); got _"
BIND_TEXT = r"a panel bind takes only a PanelCloneView"
REGISTER_TEXT = r"only an exact PanelKit or PanelCloneView registers"


def _force_owner(clone: Any, owner: Any) -> None:
    """The R10 test lever (Out of model 1): v2 writes the module-private holder, e1513f5 the plain attribute."""
    holder = getattr(pk, "_CLONE_OWNERS", None)
    if holder is not None:
        holder[clone] = owner
    else:
        vars(clone)["_owner"] = owner


class _Swallow:
    """A base whose __init_subclass__ does not chain (a common registry-mixin slip)."""

    def __init_subclass__(cls, **kw: Any) -> None:
        pass


async def _allow(self: Any, interaction: Any) -> bool:
    return True


def _store(client: discord.Client) -> Any:
    return client._connection._view_store


def _panel_kwargs(hits: list[int]) -> dict[str, Any]:
    kw = _kwargs([lambda sel: [_Probe(hits)]])

    async def _ok(name: str, selection: Any) -> DispatchOutcome:
        return DispatchOutcome(reply="r")

    kw["dispatch"] = _ok
    return kw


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

        cls = type("_PastFinalClone", (_Swallow, PanelCloneView),
                   {"interaction_check": _allow, "__init__": _init_past})
        c = cls(owner)
    else:
        t = type("_RebasedClone", (discord.ui.View,), {"interaction_check": _allow})
        c = t(timeout=None)
        t.__bases__ = (PanelCloneView,)
        _force_owner(c, owner)
    discord.ui.View.add_item(c, _Probe(hits))
    return c


# ---------------------------------------------------------------------------------- #
# R53 (guard, premise): each route past __init_subclass__ exists and isinstance accepts it


@pytest.mark.parametrize("kind", ["mixin", "bases", "class-property"])
@pytest.mark.parametrize("cls", [PanelKit, PanelCloneView], ids=["PanelKit", "PanelCloneView"])
def test_R53_premise_finality_hooks_can_be_skipped(cls: type, kind: str) -> None:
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


# ---------------------------------------------------------------------------------- #
# R54: a type made past finality is refused at every door, hits == [] first

_R54 = [
    pytest.param(c, k, s, id=f"{c}-{k}-{s}")
    for c in ("PanelKit", "PanelCloneView")
    for k in ("mixin", "bases", "class-property")
    for s in ("setup_hook", "summon", "cue", "registration")
    if not (k == "class-property" and s in ("cue", "registration"))
]


class _RecChan:
    """A channel double that records every call and files a sent view at 999 (discord.py stores after the send)."""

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


async def _summon_on(ch: _RecChan, factory: Any) -> None:
    async def _cb(*a: Any) -> None:
        ch.calls.append("feedback")

    await summon_panel(channel=ch, bot_user=types.SimpleNamespace(id=1),  # type: ignore[arg-type]
                       idle_embed=discord.Embed(), panel_factory=factory, is_owned=lambda m: False,
                       on_created=_cb, on_resummoned=_cb, on_strays_cleaned=_cb)


@pytest.mark.parametrize("cls,kind,site", _R54)
def test_R54_a_type_made_past_finality_is_refused_at_every_door(
    cls: str, kind: str, site: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    hits: list[int] = []
    calls: list[str] = []
    original = PanelKit.build_render_view

    async def _main() -> tuple[str, str, list[dict]]:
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

                monkeypatch.setattr(PanelKit, "build_render_view", _lever)
        else:
            subject = _bad_clone(kind, good, hits)
            if site in ("setup_hook", "summon", "cue"):  # the R6 lever returns the subject
                monkeypatch.setattr(PanelKit, "build_render_view", lambda self, *, disabled=False: subject)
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
                store.add_view(subject, 1000)
                outcome = "registered"
        except (TypeError, ValueError) as err:
            outcome, text = f"refused at {site}", str(err)
        mid = 1000 if site == "registration" else MESSAGE_ID
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID, mid))
        persistent = _tap(NON_OPERATOR_ID, PROBE_ID)
        persistent.message = None
        store.dispatch_view(2, PROBE_ID, persistent)
        await _drain()
        return outcome, text, edits

    outcome, text, edits = asyncio.run(_main())
    assert hits == [], f"non-operator reached a callback through a {kind} {cls}: hits={hits}"
    assert outcome == f"refused at {site}", f"{kind} {cls} at {site}: {outcome}"
    if site == "summon":
        assert calls == [], f"summon_panel did Discord I/O before refusing: {calls}"
    if site == "cue":
        assert edits == []
        return
    want = (REGISTER_TEXT if site == "registration" else DOOR_TYPE_TEXT if cls == "PanelKit" else BIND_TEXT)
    import re
    assert re.search(want, text), f"{kind} {cls} at {site} refused for another reason: {text!r}"


# ---------------------------------------------------------------------------------- #
# R6 (B5): two more bad kinds, each a clone OF THE SAME PANEL (owner right), refused by _bindable's own lines

_SITES = ["cue", "error_message", "success", "safe_error_edit", "setup_hook", "summon"]
_NTH = {"cue": 1, "error_message": 2, "success": 2, "safe_error_edit": 2, "setup_hook": 1, "summon": 1}


@pytest.mark.parametrize("bad", ["clone-with-dynamic-item", "clone-with-instance-shadow"])
@pytest.mark.parametrize("site", _SITES)
def test_R6b_bind_site_refuses_a_bad_clone_of_its_own_panel(
    site: str, bad: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = PanelKit.build_render_view
    produced: list[Any] = []
    count = [0]

    def _render(self: Any, *, disabled: bool = False) -> Any:
        count[0] += 1
        v = original(self, disabled=disabled)
        if count[0] >= _NTH[site]:
            if bad == "clone-with-dynamic-item":
                discord.ui.View.add_item(v, _Dyn(7))  # slipped past PanelCloneView.add_item
            else:
                vars(v)["interaction_check"] = _allow.__get__(v)
            produced.append(v)
        return v

    monkeypatch.setattr(PanelKit, "build_render_view", _render)
    if site in ("cue", "error_message", "success", "safe_error_edit"):
        from test_panelkit_clone_gate import _panel as _cmd_panel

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
        return
    calls: list[str] = []

    async def _door() -> Any:
        client = build_client(on_message=_noop, view=PanelKit(**_panel_kwargs([])))
        if site == "setup_hook":
            await client.setup_hook()
            return _store(client)._views
        await _summon_on(_RecChan(_store(client), calls), lambda: PanelKit(**_panel_kwargs([])))
        return None

    with pytest.raises(TypeError):
        asyncio.run(_door())
    assert calls == [], f"summon_panel did Discord I/O before refusing: {calls}"


# ---------------------------------------------------------------------------------- #
# R56 (B2): the registration hook cannot be shadowed by a vars() entry, nor assigned


@pytest.mark.parametrize("route", ["vars-write", "assign"])
@pytest.mark.parametrize("cls", ["PanelKit", "PanelCloneView"])
def test_R56_the_registration_hook_is_never_shadowed(cls: str, route: str) -> None:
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
            store.add_view(subject, 1000)
            outcome = "registered"
        except TypeError:
            outcome = "refused at registration"
        store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID, 1000))
        await _drain()
        return outcome

    outcome = asyncio.run(_main())
    assert hits == [], f"{route}: non-operator reached the item past the registration point: hits={hits}"
    assert outcome == {"vars-write": "refused at registration", "assign": "refused at assignment"}[route]


# ---------------------------------------------------------------------------------- #
# B2 design probe (pure discord.py 2.7.1): a data-descriptor hook beats a vars() entry and refuses assignment


def _hook_is_fixed(*_a: object) -> None:
    raise TypeError("the registration hook is fixed. Nothing was changed.")


def test_B2_design_property_hook_on_discord_py() -> None:
    ran: list[str] = []

    def _registration_hook(self: discord.ui.View) -> Any:
        def start_listening(store: Any) -> None:
            ran.append("checked")
            discord.ui.View._start_listening_from_store(self, store)

        return start_listening

    class _H(discord.ui.View):
        _start_listening_from_store = property(_registration_hook, _hook_is_fixed, _hook_is_fixed)

    async def _main() -> None:
        client = build_client(on_message=_noop, view=PanelKit(**_panel_kwargs([])))
        store = _store(client)
        v = _H(timeout=None)
        v.add_item(_Probe([]))
        vars(v)["_start_listening_from_store"] = lambda store: None  # changes no read
        store.add_view(v, 1000)
        assert ran == ["checked"] and (2, PROBE_ID) in store._views[1000]
        for write in (lambda: setattr(v, "_start_listening_from_store", None),
                      lambda: object.__setattr__(v, "_start_listening_from_store", None),
                      lambda: delattr(v, "_start_listening_from_store")):
            with pytest.raises(TypeError):
                write()
        t = _H(timeout=30.0)  # the timeout branch of the base hook still runs through the property
        store.add_view(t, 1001)
        assert t._BaseView__timeout_task is not None  # type: ignore[attr-defined]

    asyncio.run(_main())


# ---------------------------------------------------------------------------------- #
# B1 rule 1b prototype: add_view/store_view used as a value (not in callee position) or named by a string constant

BIND_CALLS = {"add_view", "store_view"}


def _bind_callable_violations(tree: ast.AST, name: str) -> list[str]:
    callees = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    bad = []
    for n in ast.walk(tree):
        hit = ((isinstance(n, ast.Attribute) and n.attr in BIND_CALLS and id(n) not in callees)
               or (isinstance(n, ast.Name) and n.id in BIND_CALLS and id(n) not in callees)
               or (isinstance(n, ast.Constant) and n.value in BIND_CALLS))
        if hit:
            bad.append(f"{name}:{n.lineno}")
    return bad


@pytest.mark.parametrize("snippet", [
    "def f(client, v):\n    av = client.add_view\n    av(v)\n",
    "import functools\n\ndef f(client, v):\n    functools.partial(client.add_view, v)()\n",
    "def f(loop, client, v):\n    loop.call_soon(client.add_view, v)\n",
    "def f(client, v):\n    getattr(client, \"add_view\")(v)\n",
    "def f(state, v):\n    s = state.store_view\n    s(v, 1)\n",
], ids=["alias-call", "functools-partial", "loop-call_soon", "getattr-string", "store_view-alias"])
def test_B1_rule_1b_flags_every_value_use(snippet: str) -> None:
    got = _bind_callable_violations(ast.parse(snippet), "rogue.py")
    assert got and all(g.startswith("rogue.py:") for g in got), got


def test_B1_rule_1b_package_is_clean() -> None:
    bad = []
    for p in sorted(Path("yahir_reusable_bot").rglob("*.py")):
        bad += _bind_callable_violations(ast.parse(p.read_text(encoding="utf-8")), str(p))
    assert bad == []


# ---------------------------------------------------------------------------------- #
# Fact at e1513f5 (expected PASS here; it records why exact types are needed): a non-chaining-mixin subclass is
# created, accepted at the setup_hook door, and a non-operator reaches a callback through it when its class replaces a
# method e1513f5's six-name compare does not list (walk_children, the codex r3 route). The plan before this fold kept
# only isinstance at the doors, so it accepted every such subclass, whatever it replaced (claude F1).


def test_e1513f5_fact_a_mixin_subclass_is_accepted_and_reached() -> None:
    rogue_hits: list[int] = []

    async def _main() -> None:
        rogue = discord.ui.View(timeout=None)
        rogue.add_item(_Probe(rogue_hits))
        cls = type("_PastFinalWalk", (_Swallow, PanelKit),
                   {"walk_children": lambda self: iter(rogue.children)})
        panel = cls(**_panel_kwargs([]))
        client = build_client(on_message=_noop, view=panel)
        await client.setup_hook()  # accepted: no TypeError at e1513f5
        persistent = _tap(NON_OPERATOR_ID, PROBE_ID)
        persistent.message = None
        _store(client).dispatch_view(2, PROBE_ID, persistent)
        await _drain()

    asyncio.run(_main())
    assert rogue_hits == [NON_OPERATOR_ID]
