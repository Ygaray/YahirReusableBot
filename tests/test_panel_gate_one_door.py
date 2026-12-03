"""Review r2 — ONE DOOR, COMPLETE: no route into the panel skips the operator gate.

Round 2 found the gate-bypass class again through routes the r1 fold did not cover, because
r1 checked WHAT GETS BUILT (contributor output) rather than WHAT GETS REGISTERED OR BOUND.
Every row here drives discord.py 2.7.1's own ``ViewStore`` (operator 111, a tap by user 222,
a non-null panel message) — no login, no network, synthetic ids only:

- (i)   ``panel.add_item(<DynamicItem>)`` after construction, then ``build_client``'s
        ``setup_hook``: the dynamic template lands in the GLOBAL pattern map and
        ``schedule_dynamic_item_call`` runs the item without the panel's gate.
- (ii)  ``clone = panel.build_render_view(); clone.add_item(<DynamicItem>)`` then the clone is
        bound to the message (``ViewStore.add_view(clone, message_id)``, which is what
        ``edit_message(view=clone)`` does): no door sees a clone added to inside a callback.
- (ii') the same DynamicItem slipped past ``add_item`` (``discord.ui.View.add_item`` called
        directly): the registration point itself (``_start_listening_from_store``, the first
        call of ``ViewStore.add_view``) must refuse it.
- (iii) a ``PanelKit`` whose ``interaction_check`` returns ``True`` (overridden in a subclass
        body, patched onto a subclass after definition, set on the instance, or written into
        ``vars()``), handed to ``build_client`` and to ``summon_panel``. v2 (D-2794): both
        classes are final, so a subclass is refused at class definition, an instance
        assignment is refused at assignment, and a ``vars()`` entry at the door.
- FR-070 at the other door (v2, E1): ``summon_panel`` posts a clone of the factory's panel
  built on the running loop, so a PanelKit built off-loop still dispatches taps on the new
  message (no arming).
- Loud refusal under ``BotThread``: ``setup_hook`` logs the refusal at CRITICAL (identity-free)
  and re-raises.

Guards: a plain PanelKit is accepted by both doors (the operator passes, a non-operator is
rejected); a contributor returning a container that holds a DynamicItem is refused with a
TypeError naming DynamicItem; a DynamicItem slipped into the panel is never filed.
"""
from __future__ import annotations

import asyncio
import types
from typing import Any

import discord
import pytest
from structlog.testing import capture_logs

from yahir_reusable_bot.discord.gateway import build_client, summon_panel
from yahir_reusable_bot.discord.panelkit import PanelKit, _require_panelkit
from yahir_reusable_bot.discord.panelkit import PanelCloneView  # exists at the base (Task 1 rule (a))
from yahir_reusable_bot.discord.selection import SelectedContext

MARKER = "mk:"
OPERATOR_ID = 111
NON_OPERATOR_ID = 222
MESSAGE_ID = 999
PROBE_ID = f"{MARKER}probe"
DYN_ID = f"{MARKER}r2dyn:1"
_DYN_HITS: list[int] = []


class _Dyn(discord.ui.DynamicItem[discord.ui.Button], template=r"mk:r2dyn:(?P<n>\d+)"):
    """A synthetic dynamic button whose callback records the tapping user's id."""

    def __init__(self, n: int = 1) -> None:
        super().__init__(
            discord.ui.Button(label="Dyn", custom_id=f"{MARKER}r2dyn:{n}", row=0)
        )

    @classmethod
    async def from_custom_id(cls, interaction: Any, item: Any, match: Any) -> "_Dyn":
        return cls(int(match["n"]))

    async def callback(self, interaction: Any) -> None:
        _DYN_HITS.append(interaction.user.id)


class _Probe(discord.ui.Button):
    def __init__(self, hits: list[int]) -> None:
        super().__init__(label="Probe", custom_id=PROBE_ID, row=0)
        self._hits = hits

    async def callback(self, interaction: Any) -> None:
        self._hits.append(interaction.user.id)


class _Response:
    def __init__(self) -> None:
        self.sent: list[tuple[str, bool]] = []

    async def send_message(self, content: str, *, ephemeral: bool = False) -> None:
        self.sent.append((content, ephemeral))

    def is_done(self) -> bool:
        return bool(self.sent)


def _message(custom_id: str, message_id: int = MESSAGE_ID) -> Any:
    """The panel message as Discord delivers it (one action row with the tapped button)."""
    row = discord.components.ActionRow(
        {
            "type": 1,
            "components": [{"type": 2, "style": 1, "label": "x", "custom_id": custom_id}],
        }
    )
    return types.SimpleNamespace(
        id=message_id, components=[row], flags=types.SimpleNamespace(components_v2=False)
    )


def _tap(user_id: int, custom_id: str, message_id: int = MESSAGE_ID) -> Any:
    return types.SimpleNamespace(
        user=types.SimpleNamespace(id=user_id, bot=False),
        data={"custom_id": custom_id, "component_type": 2},
        message=_message(custom_id, message_id),
        response=_Response(),
    )


def _kwargs(contributors: list[Any]) -> dict[str, Any]:
    async def _dispatch(name: str, selection: Any) -> Any:
        raise AssertionError("not reached")

    return dict(
        registry=types.SimpleNamespace(by_name={"status": object()}),
        command_names=("status",),
        marker=MARKER,
        operator_id=OPERATOR_ID,
        selection=SelectedContext(None),
        contributors=contributors,
        render=lambda reply, arg: discord.Embed(),
        dispatch=_dispatch,
        labels={"status": "Status"},
        command_rows={"status": 1},
    )


def _panel(hits: list[int] | None = None, cls: type = PanelKit) -> Any:
    hits = hits if hits is not None else []
    return cls(**_kwargs([lambda sel: [_Probe(hits)]]))


async def _noop(message: Any) -> None:
    return None


async def _drain() -> None:
    for _ in range(10):
        await asyncio.sleep(0)


def _no_identity(text: str) -> None:
    for needle in (str(OPERATOR_ID), str(NON_OPERATOR_ID), str(MESSAGE_ID), MARKER):
        assert needle not in text, f"refusal text leaks {needle!r}: {text}"


# ---------------------------------------------------------------------------------- #
# (i) panel.add_item(DynamicItem) after construction, then the setup_hook door


def test_i_panel_add_item_dynamic_then_setup_hook_never_reaches_the_dynamic_callback():
    _DYN_HITS.clear()

    async def _main() -> str:
        panel = _panel()
        try:
            panel.add_item(_Dyn())
        except TypeError as exc:
            assert "DynamicItem" in str(exc)
            _no_identity(str(exc))
            outcome = "refused at add_item"
        else:
            outcome = "added"
        client = build_client(on_message=_noop, view=panel)
        try:
            await client.setup_hook()
        except TypeError:
            outcome += "; refused at setup_hook"
        client._connection._view_store.dispatch_view(2, DYN_ID, _tap(NON_OPERATOR_ID, DYN_ID))
        await _drain()
        return outcome

    outcome = asyncio.run(_main())
    assert _DYN_HITS == [], (
        f"non-operator {NON_OPERATOR_ID} reached a DynamicItem added with panel.add_item "
        f"(gate bypassed via schedule_dynamic_item_call): hits={_DYN_HITS}"
    )
    assert outcome == "refused at add_item"


# ---------------------------------------------------------------------------------- #
# (ii) clone.add_item(DynamicItem) inside a callback, then the clone is bound to the message


def test_ii_clone_add_item_dynamic_then_bound_never_reaches_the_dynamic_callback():
    _DYN_HITS.clear()

    async def _main() -> str:
        panel = _panel()
        client = build_client(on_message=_noop, view=panel)
        store = client._connection._view_store
        clone = panel.build_render_view()
        try:
            clone.add_item(_Dyn())
        except TypeError as exc:
            assert "DynamicItem" in str(exc)
            _no_identity(str(exc))
            outcome = "refused at clone.add_item"
        else:
            outcome = "added"
        store.add_view(clone, MESSAGE_ID)  # what edit_message(view=clone) does
        store.dispatch_view(2, DYN_ID, _tap(NON_OPERATOR_ID, DYN_ID))
        await _drain()
        return outcome

    outcome = asyncio.run(_main())
    assert _DYN_HITS == [], (
        f"non-operator {NON_OPERATOR_ID} reached a DynamicItem added to a render clone "
        f"(bound with ViewStore.add_view, no door): hits={_DYN_HITS}"
    )
    assert outcome == "refused at clone.add_item"


@pytest.mark.parametrize("which", ["clone", "panel"])
def test_ii_registration_point_refuses_a_dynamic_item_that_skipped_add_item(which: str):
    """(ii') the convergence point: whatever route put a DynamicItem into the view's
    children, ``ViewStore.add_view`` (``_start_listening_from_store``, its first call)
    refuses it before anything is filed — no pattern, no dispatch entry."""
    _DYN_HITS.clear()

    async def _main() -> str:
        panel = _panel()
        client = build_client(on_message=_noop, view=panel)
        store = client._connection._view_store
        view = panel.build_render_view() if which == "clone" else panel
        discord.ui.View.add_item(view, _Dyn())  # bypasses the PanelKit/PanelCloneView door
        try:
            store.add_view(view, MESSAGE_ID)
        except TypeError as exc:
            assert "DynamicItem" in str(exc)
            _no_identity(str(exc))
            outcome = "refused at registration"
        else:
            outcome = "registered"
        store.dispatch_view(2, DYN_ID, _tap(NON_OPERATOR_ID, DYN_ID))
        await _drain()
        return f"{outcome}; patterns={len(store._dynamic_items)}"

    outcome = asyncio.run(_main())
    assert _DYN_HITS == [], f"non-operator reached the slipped DynamicItem: hits={_DYN_HITS}"
    assert outcome == "refused at registration; patterns=0"


# ---------------------------------------------------------------------------------- #
# (iii) a PanelKit whose gate is replaced, at both doors (v2: both classes are final)


async def _allow_all(self: Any, interaction: Any) -> bool:
    return True


def _gate_replaced_panel(how: str, hits: list[int]) -> Any:
    """A PanelKit whose interaction_check lets everyone in, built four ways; returns the
    refusal outcome (a str) when the build itself is refused."""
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
            panel.interaction_check = types.MethodType(_allow_all, panel)  # instance attribute
        except TypeError as exc:
            _no_identity(str(exc))
            return "refused at assignment"
        return panel
    panel.__dict__["interaction_check"] = types.MethodType(_allow_all, panel)  # vars() entry
    return panel


HOWS = ["class-override", "subclass-then-patched", "instance-attribute", "instance-dict-write"]


@pytest.mark.parametrize("how", HOWS)
def test_iii_build_client_refuses_a_panelkit_whose_gate_is_replaced(how: str):
    hits: list[int] = []

    async def _main() -> str:
        panel = _gate_replaced_panel(how, hits)
        if isinstance(panel, str):
            return panel
        client = build_client(on_message=_noop, view=panel)
        store = client._connection._view_store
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
    expected = {
        "class-override": "refused at class definition",
        "subclass-then-patched": "refused at class definition",
        "instance-attribute": "refused at assignment",
        "instance-dict-write": "refused at setup_hook",
    }[how]
    assert outcome == expected


class _Channel:
    """A text channel double: no pins; ``send`` binds the view like discord.py does."""

    def __init__(self, client: discord.Client, message_id: int = MESSAGE_ID) -> None:
        self._client = client
        self._message_id = message_id
        self.sent: list[Any] = []
        self.id = 5

    def pins(self) -> Any:
        async def _none() -> Any:
            for m in ():
                yield m

        return _none()

    async def send(self, *, embed: Any = None, view: Any = None) -> Any:
        self.sent.append(view)
        # discord.py 2.7.1 Messageable.send: store_view(view, message.id) when not finished
        if view is not None and not view.is_finished():
            self._client._connection.store_view(view, self._message_id)

        async def _pin() -> None:
            return None

        return types.SimpleNamespace(id=self._message_id, pin=_pin)


def _channel(client: discord.Client) -> _Channel:
    return _Channel(client)


async def _anoop(*args: Any) -> None:
    return None


async def _summon(ch: _Channel, factory: Any) -> None:
    await summon_panel(
        channel=ch,  # type: ignore[arg-type]
        bot_user=types.SimpleNamespace(id=1),  # type: ignore[arg-type]
        idle_embed=discord.Embed(),
        panel_factory=factory,
        is_owned=lambda m: False,
        on_created=_anoop,
        on_resummoned=_anoop,
        on_strays_cleaned=_anoop,
    )


@pytest.mark.parametrize("how", HOWS)
def test_iii_summon_panel_refuses_a_panelkit_whose_gate_is_replaced(how: str):
    hits: list[int] = []

    async def _main() -> tuple[str, list[Any]]:
        client = build_client(on_message=_noop, view=_panel())
        ch = _channel(client)
        panel = _gate_replaced_panel(how, hits)
        if isinstance(panel, str):
            return panel, ch.sent
        try:
            await _summon(ch, lambda: panel)
        except TypeError as exc:
            _no_identity(str(exc))
            outcome = "refused at summon"
        else:
            outcome = f"posted {len(ch.sent)}"
        client._connection._view_store.dispatch_view(2, PROBE_ID, _tap(NON_OPERATOR_ID, PROBE_ID))
        await _drain()
        return outcome, ch.sent

    outcome, sent = asyncio.run(_main())
    assert hits == [], f"non-operator reached the probe on the summoned panel: {hits}"
    expected = {
        "class-override": "refused at class definition",
        "subclass-then-patched": "refused at class definition",
        "instance-attribute": "refused at assignment",
        "instance-dict-write": "refused at summon",
    }[how]
    assert outcome == expected
    assert sent == []


# The r2 rows test_iii_every_gate_method_override_... and test_iii_a_mixin_... are removed:
# superseded by tests/test_panel_final_bind.py::test_a_cooperative_subclass_definition_is_refused
# (R5: the same names, both classes, class statement / type() / cooperative mixin).


# ---------------------------------------------------------------------------------- #
# Guards


@pytest.mark.parametrize("door", ["build_client", "summon_panel"])
def test_guard_a_plain_panelkit_is_accepted_at_both_doors_and_still_gated(door: str):
    """The gate is not over-closed: a plain PanelKit passes the door check and both doors,
    the operator's tap reaches the callback, a non-operator gets the identity-free ephemeral."""
    hits: list[int] = []

    async def _main() -> list[tuple[str, bool]]:
        panel = _panel(hits)
        assert _require_panelkit(panel, "build_client: view must be") is panel
        if door == "build_client":
            client = build_client(on_message=_noop, view=panel)
            await client.setup_hook()
        else:
            client = build_client(on_message=_noop, view=_panel())
            ch = _channel(client)
            await _summon(ch, lambda: panel)
            assert len(ch.sent) == 1
        store = client._connection._view_store
        store.dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID))
        stranger = _tap(NON_OPERATOR_ID, PROBE_ID)
        store.dispatch_view(2, PROBE_ID, stranger)
        await _drain()
        return stranger.response.sent

    sent = asyncio.run(_main())
    assert hits == [OPERATOR_ID]
    assert sent == [("This panel is in use by someone else.", True)]


def test_guard_a_container_holding_a_dynamic_item_is_refused():
    """claude F3: ``ActionRow(_Dyn())`` from a contributor -> TypeError naming DynamicItem."""
    with pytest.raises(TypeError, match="DynamicItem") as err:
        PanelKit(**_kwargs([lambda sel: [discord.ui.ActionRow(_Dyn())]]))
    _no_identity(str(err.value))


@pytest.mark.parametrize("door", ["build_client", "summon_panel"])
def test_guard_a_dynamic_item_slipped_into_the_panel_is_never_filed(door: str):
    """E1: the panel itself is never bound, so a DynamicItem slipped into it (past
    ``PanelKit.add_item``) never reaches the store, whatever the door did with the panel."""
    _DYN_HITS.clear()

    async def _main() -> int:
        panel = _panel()
        discord.ui.View.add_item(panel, _Dyn())  # slipped past PanelKit.add_item
        if door == "build_client":
            client = build_client(on_message=_noop, view=panel)
            try:
                await client.setup_hook()
            except TypeError as exc:
                _no_identity(str(exc))
        else:
            client = build_client(on_message=_noop, view=_panel())
            try:
                await _summon(_channel(client), lambda: panel)
            except TypeError as exc:
                _no_identity(str(exc))
        store = client._connection._view_store
        store.dispatch_view(2, DYN_ID, _tap(NON_OPERATOR_ID, DYN_ID))
        await _drain()
        return len(store._dynamic_items)

    patterns = asyncio.run(_main())
    assert patterns == 0, "the slipped DynamicItem's template was filed"
    assert _DYN_HITS == [], f"non-operator reached the slipped DynamicItem: hits={_DYN_HITS}"


# ---------------------------------------------------------------------------------- #
# FR-070 at the summon door


def test_summon_binds_a_loop_built_clone_of_an_offloop_factory_panel():
    """A PanelKit built off-loop (no stop future) and returned by the factory: summon posts a
    clone of it built on the running loop (E1), so a tap under the new message id is
    scheduled, not silently dropped, and the posted view is a PanelCloneView it owns."""
    hits: list[int] = []
    offloop = _panel(hits)  # built with NO running loop

    async def _main() -> tuple[int, Any]:
        client = build_client(on_message=_noop, view=_panel())
        ch = _channel(client)
        await _summon(ch, lambda: offloop)
        store = client._connection._view_store
        scheduled: list[Any] = []
        original = store.add_task

        def _count(task: Any) -> None:
            scheduled.append(task)
            original(task)

        store.add_task = _count
        store.dispatch_view(2, PROBE_ID, _tap(OPERATOR_ID, PROBE_ID))
        await _drain()
        return len(scheduled), ch.sent[0]

    try:
        tasks, sent = asyncio.run(_main())
    except Exception as exc:  # the door raised instead of posting a clone: fail by assertion naming the type
        pytest.fail(f"summon raised {type(exc).__name__} for the off-loop factory panel: {exc}")
    assert tasks == 1, "ViewStore dropped the tap: the summoned view cannot dispatch"
    assert hits == [OPERATOR_ID]
    assert type(sent) is PanelCloneView, f"ch.sent[0] is {type(sent).__name__}"
    assert sent.owner is offloop


# ---------------------------------------------------------------------------------- #
# Loud refusal under BotThread


@pytest.mark.parametrize("bad", ["plain-view", "stopped-panel", "shadowed-panel", "bad-clone"])
def test_setup_hook_logs_the_refusal_at_critical_then_reraises(bad: str):
    """[shadowed-panel]: a dict-written ``build_render_view`` on the panel (refused by the door
    check); [bad-clone]: ``PanelKit.build_render_view`` class-patched to return a plain View
    (the test lever, Out of model 1; refused by the bind check)."""

    async def _main() -> tuple[BaseException, list[dict[str, Any]]]:
        if bad == "plain-view":
            view: Any = discord.ui.View(timeout=None)
        else:
            view = _panel()
        if bad == "stopped-panel":
            view.stop()
        if bad == "shadowed-panel":
            view.__dict__["build_render_view"] = view.build_render_view
        client = build_client(on_message=_noop, view=view)
        with capture_logs() as logs:
            with pytest.raises((TypeError, ValueError)) as err:
                await client.setup_hook()
        return err.value, logs

    with pytest.MonkeyPatch.context() as mp:
        if bad == "bad-clone":
            mp.setattr(
                PanelKit, "build_render_view",
                lambda self, *, disabled=False: discord.ui.View(timeout=None),
            )
        exc, logs = asyncio.run(_main())
    critical = [e for e in logs if e.get("log_level") == "critical"]
    assert len(critical) == 1, f"no CRITICAL refusal log at setup_hook: {logs}"
    event = critical[0]
    assert event["event"] == "persistent view refused at setup_hook"
    assert event["error"] == str(exc)
    assert event["error_type"] == type(exc).__name__
    _no_identity(repr(event))
