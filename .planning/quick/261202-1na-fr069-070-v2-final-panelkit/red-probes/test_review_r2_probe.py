"""Review r2 fold probe (planner, test-only; RV-003423 F1/F2/F3a, RV-003419 F1 = RV-003423 F6 third bullet): the
shape of the new rows R12b[owner@registration], R58 and R59, run against e1513f5 code (a detached e1513f5 worktree,
this file copied into its tests/ as tests/test_panel_final_bind.py, red-probes/test_fold_r1_probe.py copied beside it)
to record each row's red reason; plus stand-ins for the mutation proofs MP20, MP21 and MP22 and their control.
Fakes only (discord.py 2.7.1 ViewStore), synthetic ids 111/222/999/1000, no network. Imports no v2-only name.

Row tests carry their row's test name, so `redruns.sh save <row> <worktree>` selects them with the row's own `-k`.

Stand-ins (env R2_PROTO, read by an autouse fixture; unset = e1513f5 as is): the v2 `_assert_registrable` exactly as
Task 2 writes it (exact types, the clone owner's shadow check on its own line, the view's shadow check, the DynamicItem
walk, then the off-loop check of D-2827), patched over e1513f5's module function (both e1513f5 hooks look it up at call
time), and e1513f5's arming helper replaced by a no-op (v2 deletes it, G-7), so an off-loop-built panel keeps no stop
future after setup_hook, as under v2. R2_PROTO=control is that prototype; MP20 drops the owner's shadow check (A-47);
MP21 reverts A-37 to `isinstance`; MP22 drops the off-loop check (A-48). Each MP must turn its row red; the control
must leave every row here green (so each proof can fail).

Neutral wording (S-489): "a type made past finality" = a class made through a base whose __init_subclass__ does not
chain (`_Swallow`), so `isinstance` accepts its objects although the class is not exactly PanelKit.
"""
from __future__ import annotations

import asyncio
import os
import re
import sys
from typing import Any

import discord
import pytest

sys.path.insert(0, "tests")
import test_fold_r1_probe as r1  # noqa: E402
from test_panel_gate_one_door import (  # noqa: E402
    OPERATOR_ID,
    PROBE_ID,
    _drain,
    _kwargs,
    _no_identity,
    _noop,
    _panel,
    _Probe,
    _tap,
)

import yahir_reusable_bot.discord.gateway as gw  # noqa: E402
import yahir_reusable_bot.discord.panelkit as pk  # noqa: E402
from yahir_reusable_bot.discord.gateway import build_client  # noqa: E402
from yahir_reusable_bot.discord.panelkit import DispatchOutcome, PanelCloneView, PanelKit  # noqa: E402

SELF_BIND_ID = 1000
SHARED_DOOR_TAIL = r"a PanelKit \(the operator-gated panel view\); got _"  # F2: both doors
R1_DOOR_TEXT = r"must be a PanelKit \(the operator-gated panel view\); got _"  # the round-1 pattern (setup_hook only)
OWNER_TEXT = "its owner must be a PanelKit (the operator-gated panel view)"  # R10's text, unchanged in v2


class _Swallow:
    """A base whose __init_subclass__ does not chain (as in R53, R54, R57)."""

    def __init_subclass__(cls, **kw: Any) -> None:
        pass


def _panel_kwargs(hits: list[int]) -> dict[str, Any]:
    kw = _kwargs([lambda sel: [_Probe(hits)]])

    async def _ok(name: str, selection: Any) -> DispatchOutcome:
        return DispatchOutcome(reply="r")

    kw["dispatch"] = _ok
    return kw


def _store(client: discord.Client) -> Any:
    return client._connection._view_store


def _filed(store: Any, message_id: Any) -> dict:
    return store._views.get(message_id, {})


def _mro_descriptors(cls: type) -> list[str]:
    """R12b's derivation: every name whose first value in the MRO has `__get__` (never typed)."""
    first: dict[str, Any] = {}
    for klass in cls.__mro__:
        for name, value in vars(klass).items():
            first.setdefault(name, value)
    return sorted(n for n, v in first.items() if hasattr(type(v), "__get__"))


# ---------------------------------------------------------------------------------- #
# Stand-ins: the v2 `_assert_registrable` of Task 2 (prototype), one line removed or reverted per MP


def _proto_descriptor_names(obj: object) -> list[str]:
    names = []
    for name in list(vars(obj)):
        for klass in type(obj).__mro__:
            if name in vars(klass):
                if hasattr(type(vars(klass)[name]), "__get__"):
                    names.append(name)
                break
    return names


def _proto_refuse_shadows(obj: object) -> None:
    names = _proto_descriptor_names(obj)
    if names:
        raise TypeError(
            f"{type(obj).__name__}: instance attribute {names[0]} shadows an attribute of the class (a method or "
            "property); the panel's methods and owner are fixed. Nothing was bound."
        )


def _proto_assert_registrable(form: str) -> Any:
    def _assert_registrable(view: Any) -> None:
        if type(view) is PanelCloneView:
            owner = view._owner
            refuse = not isinstance(owner, PanelKit) if form == "MP21" else type(owner) is not PanelKit  # A-37
            if refuse:
                raise TypeError(
                    "PanelCloneView: its owner must be a PanelKit (the operator-gated panel "
                    f"view); got {type(owner).__name__}. Nothing was registered."
                )
            if form != "MP20":
                _proto_refuse_shadows(owner)  # A-47: the owner at the registration point
        elif type(view) is not PanelKit:
            raise TypeError(
                f"{type(view).__name__}: only an exact PanelKit or PanelCloneView registers "
                "(both classes are final). Nothing was registered."
            )
        _proto_refuse_shadows(view)
        pk._refuse_dynamic_items(list(view.walk_children()))
        if form != "MP22" and getattr(view, "_BaseView__stopped", None) is None:  # A-48 (D-2827)
            raise ValueError(
                "PanelKit: a panel built off the event loop cannot be bound (discord.py would drop every tap). "
                "Re-render with self.view.owner.build_render_view(), or build the panel on the running loop. "
                "Nothing was registered."
            )

    return _assert_registrable


@pytest.fixture(autouse=True)
def _v2_registration_stand_in(monkeypatch: pytest.MonkeyPatch) -> None:
    form = os.environ.get("R2_PROTO")
    if not form:
        return  # e1513f5 as is
    assert form in ("control", "MP20", "MP21", "MP22"), form
    monkeypatch.setattr(pk, "_assert_registrable", _proto_assert_registrable(form))

    async def _no_arming(view: Any, keep: Any) -> None:  # v2 deletes the arming helper (G-7)
        return None

    monkeypatch.setattr(gw, "_arm_view_on_running_loop", _no_arming)


# ---------------------------------------------------------------------------------- #
# R12b[owner@registration] (RV-003423 F1): a CLEAN clone whose panel carries a dict-written shadow, bound by a consumer
# at 1000: only `_assert_registrable`'s `_refuse_shadows(owner)` can refuse it (A-47, MP20)

_R12B_OWNER = [
    pytest.param("owner@registration", name, id=f"owner@registration-{name}") for name in _mro_descriptors(PanelKit)
]


@pytest.mark.parametrize("target,name", _R12B_OWNER)
def test_a_dict_written_shadow_fails_closed_at_the_next_bind(target: str, name: str) -> None:
    async def _main() -> dict:
        panel = _panel()
        client = build_client(on_message=_noop, view=panel)
        store = _store(client)
        clone = panel.build_render_view()  # clean: no shadow on the clone
        panel.__dict__[name] = getattr(panel, name)  # same behaviour; only the shadow differs
        with pytest.raises(TypeError):
            store.add_view(clone, SELF_BIND_ID)
        return _filed(store, SELF_BIND_ID)

    got = asyncio.run(_main())
    assert not got, f"{target}: filed@1000 not empty after a dict-written shadow of {name}"


# ---------------------------------------------------------------------------------- #
# R58 (RV-003419 F1 = RV-003423 F6): an exact clone whose owner is forced (the R10 lever, Out of model 1) to a
# non-chaining PanelKit subclass with unchanged methods: only A-37 (`type(owner) is not PanelKit`) can refuse it


def test_registration_point_refuses_a_clone_whose_owner_is_a_type_made_past_finality() -> None:
    async def _main() -> tuple[str, str, dict]:
        hits: list[int] = []
        good = PanelKit(**_panel_kwargs(hits))
        client = build_client(on_message=_noop, view=good)
        store = _store(client)
        clone = good.build_render_view()  # an exact clone of an exact PanelKit
        past = type("_P", (_Swallow, PanelKit), {})(**_panel_kwargs(hits))  # methods unchanged
        r1._force_owner(clone, past)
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
# R59 (RV-003423 F3a, D-2827): a consumer self-bind of a PanelKit built OFF the loop (v2: no arming anywhere, so the
# panel has no stop future and discord.py would drop every tap): refused loudly at the registration point, nothing
# filed. `store_view` is what `edit_message(view=)` / `send(view=)` call after the HTTP request (interactions.py:1250-1251,
# state.py:415-416): the same `ViewStore.add_view` and so the same hook. The client is built around another (on-loop)
# panel and its setup_hook is not run: under v2 setup_hook binds only a loop-built clone and never touches the
# injected panel's stop future, so the self-bound panel is off-loop either way.


@pytest.mark.parametrize("route", ["add_view", "store_view"])
def test_a_self_bind_of_a_panel_built_off_the_loop_is_refused(route: str) -> None:
    hits: list[int] = []
    panel = PanelKit(**_panel_kwargs(hits))  # built with NO running loop (FR-070 composition root)

    async def _main() -> tuple[str, str, dict]:
        client = build_client(on_message=_noop, view=_panel())
        store = _store(client)
        text = ""
        try:
            if route == "add_view":
                store.add_view(panel, SELF_BIND_ID)
            else:
                client._connection.store_view(panel, SELF_BIND_ID)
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


def test_e1513f5_fact_an_armed_offloop_panel_self_bind_dispatches() -> None:
    """F3a's premise on e1513f5 (not a row): setup_hook armed the injected off-loop panel, so a consumer self-bind of
    it at 1000 dispatched the operator's tap. v2 removes the arming; without D-2827 the same bind files a view whose
    taps are dropped silently (`_dispatch_item` returns None with no stop future, ui/view.py:622-626)."""
    if os.environ.get("R2_PROTO"):
        pytest.skip("e1513f5 fact")
    hits: list[int] = []
    panel = PanelKit(**_panel_kwargs(hits))

    async def _main() -> None:
        client = build_client(on_message=_noop, view=panel)
        await client.setup_hook()
        _store(client).add_view(panel, SELF_BIND_ID)
        _store(client).dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID, SELF_BIND_ID))
        await _drain()

    asyncio.run(_main())
    assert hits == [OPERATOR_ID]


def test_e1513f5_fact_an_unarmed_offloop_panel_self_bind_drops_every_tap_silently() -> None:
    """The v2 symptom D-2827 refuses (not a row): an off-loop-built panel nobody armed is filed and the operator's tap
    is dropped with no log and no error."""
    if os.environ.get("R2_PROTO"):
        pytest.skip("e1513f5 fact")
    hits: list[int] = []
    panel = PanelKit(**_panel_kwargs(hits))

    async def _main() -> int:
        client = build_client(on_message=_noop, view=_panel())
        store = _store(client)
        store.add_view(panel, SELF_BIND_ID)
        store.dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID, SELF_BIND_ID))
        await _drain()
        return len(_filed(store, SELF_BIND_ID))

    assert asyncio.run(_main()) > 0
    assert hits == []


# ---------------------------------------------------------------------------------- #
# F2 (RV-003423): R54's PanelKit door params at BOTH doors under the shared tail


class _PastFinalPanel(discord.ui.View):
    """Not a PanelKit at all: e1513f5's `_require_panelkit` then raises its type text, which v2 keeps unchanged."""


@pytest.mark.parametrize(
    "door", ["build_client: view must be", "summon_panel: panel_factory must return"], ids=["setup_hook", "summon"]
)
def test_F2_the_kept_door_type_text_matches_the_shared_tail_at_both_doors(door: str) -> None:
    async def _main() -> str:
        with pytest.raises(TypeError) as exc:
            pk._require_panelkit(_PastFinalPanel(timeout=None), door)
        return str(exc.value)

    text = asyncio.run(_main())
    assert re.search(SHARED_DOOR_TAIL, text), text
    assert bool(re.search(R1_DOOR_TEXT, text)) is door.startswith("build_client"), text  # round 1 missed summon


@pytest.mark.parametrize("kind", ["mixin", "bases", "class-property"])
@pytest.mark.parametrize("site", ["setup_hook", "summon"])
def test_F2_R54_panelkit_door_params_under_the_shared_tail(
    site: str, kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R54's own body with the shared tail; on e1513f5 each param must still fail with "refused for another reason"
    (e1513f5's door text reads "a PanelKit with its own operator gate; got ...")."""
    if os.environ.get("R2_PROTO"):
        pytest.skip("e1513f5 red reason only")
    monkeypatch.setattr(r1, "DOOR_TYPE_TEXT", SHARED_DOOR_TAIL)
    r1.test_R54_a_type_made_past_finality_is_refused_at_every_door("PanelKit", kind, site, monkeypatch)
