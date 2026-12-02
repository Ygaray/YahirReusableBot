"""HA-1 red-first probes on the SKETCH (quick 261202-8y5). Run from the hub checkout:

    uv run --frozen pytest -q -p no:cacheprovider .planning/quick/261202-8y5-ha1-tapcontext/red-probes/test_ha1_probe.py

Each row is parametrized over ``contract`` (must pass) and the variant(s) that undo its guarantee (must fail, for
the row's own reason). Rows R1-R8 are the reach channels (each a WALKER over the channel's entry edges, then the
full walk of ha1_harness.edges); H1-H9 are the happy path; G1-G4 are guards (no variant). The build moves these
rows into tests/test_tap_context.py against yahir_reusable_bot.discord.slots.
"""

from __future__ import annotations

import asyncio
import types
import weakref
from typing import Any, Callable

import discord
import pytest

import ha1_harness as h
import tap_sketch
from yahir_reusable_bot.discord.gateway import build_client
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit
from yahir_reusable_bot.discord.selection import SelectedContext

COUNT = 9
EMBED = {"title": "card", "description": "synthetic"}


def use(variant: str) -> Any:
    tap_sketch.VARIANT[0] = variant
    return tap_sketch


@pytest.fixture(autouse=True)
def _reset_variant() -> Any:
    yield
    tap_sketch.VARIANT[0] = "contract"


def _labels_default(selection: Any) -> list[Any]:
    return [("one", True), ("two", False)] + [None] * (COUNT - 2)


async def _never(*_a: Any) -> Any:
    raise AssertionError("not reached")


async def _noop(_m: Any) -> None:
    return None


def _kit(sk: Any, on_tap: Callable[..., Any], labels: Callable[[Any], Any] = _labels_default, count: int = COUNT) -> PanelKit:
    return PanelKit(
        registry=types.SimpleNamespace(by_name={}),
        command_names=(),
        marker=h.MARKER,
        operator_id=h.OPERATOR,
        selection=SelectedContext(None),
        contributors=[sk.slot_contributor(marker=h.MARKER, prefix=h.PREFIX, count=count, labels=labels, on_tap=on_tap)],
        render=lambda reply, arg: discord.Embed(),
        dispatch=_never,
        labels={},
        command_rows={},
    )


async def _armed(sk: Any, on_tap: Callable[..., Any], **kw: Any) -> tuple[PanelKit, Any]:
    kit = _kit(sk, on_tap, **kw)
    client = build_client(on_message=_noop, view=kit)
    await client.setup_hook()
    return kit, client


async def _tap(client: Any, slot: int = 1, **kw: Any) -> h.FakeInteraction:
    store = client._connection._view_store
    inter = h.FakeInteraction(client._connection.store_view, custom_id=h.custom_id(slot), **kw)
    store.dispatch_view(2, h.custom_id(slot), inter)
    await h.drain()
    return inter


def _fail_kw(failure: str) -> dict[str, Any]:
    if failure == "deleted":
        return {"fail": h.deleted_message_error()}
    if failure == "http":
        return {"fail": h.server_error()}
    return {}


def _caught_tap_error(variant: str, failure: str) -> BaseException:
    """One operator tap whose second step fails: ``responded`` = ack twice (the REAL InteractionResponded),
    ``deleted`` = ack on a deleted message (REAL NotFound 10008), ``http`` = REAL HTTPException 500."""
    sk = use(variant)
    caught: list[BaseException] = []

    async def on_tap(tap: Any, i: int) -> None:
        if failure == "responded":
            await tap.ack(embed=EMBED, content="first", disabled=True)
        try:
            await tap.ack(embed=EMBED, content="second", disabled=True)
        except Exception as e:  # noqa: BLE001 - the app's view of a failure
            caught.append(e)

    async def main() -> None:
        _kit_, client = await _armed(sk, on_tap)
        await _tap(client, **_fail_kw(failure))

    asyncio.run(main())
    assert len(caught) == 1, f"the failing ack raised nothing (caught={len(caught)})"
    return caught[0]


FAILURES = ["responded", "deleted"]


# ============================================================ R1-R8: the reach channels (walkers)

@pytest.mark.parametrize("variant", ["contract", "reach_return"])
def test_r1_return_values(variant: str) -> None:
    sk = use(variant)
    got: dict[str, Any] = {}

    async def on_tap(tap: Any, i: int) -> None:
        got["ack"] = await tap.ack(embed=EMBED, content="answering", disabled=True)
        got["reply_ephemeral"] = await tap.reply_ephemeral("noted")
        got["finish"] = await tap.finish(embed=EMBED, content="done", view="clone")

    async def main() -> None:
        _k, client = await _armed(sk, on_tap)
        await _tap(client)

    asyncio.run(main())
    hits = h.walk([(f"{k}()", v) for k, v in got.items()])
    assert hits == [], f"R1: a discord object reached app code through a return value: {hits}"
    assert sorted(got) == ["ack", "finish", "reply_ephemeral"] and all(v is None for v in got.values()), (
        f"R1: a tap method returned something other than None: {sorted(k for k, v in got.items() if v is not None)}"
    )


@pytest.mark.parametrize("failure", FAILURES)
@pytest.mark.parametrize("variant", ["contract", "carry_args"])
def test_r2_exception_args_and_attributes(variant: str, failure: str) -> None:
    e = _caught_tap_error(variant, failure)
    hits = h.walk([("e.args", e.args)] + [(f"e.{k}", v) for k, v in vars(e).items()])
    assert hits == [], f"R2: a discord object reached app code through the exception's args or attributes: {hits}"
    assert type(e).__name__ == "TapError" and len(e.args) == 1 and isinstance(e.args[0], str) and vars(e) == {}, (
        f"R2: the failure is not one text-only TapError: {type(e).__name__} args={[type(a).__name__ for a in e.args]}"
    )


@pytest.mark.parametrize("failure", FAILURES)
@pytest.mark.parametrize("variant", ["contract", "reach_context"])
def test_r3_exception_context(variant: str, failure: str) -> None:
    e = _caught_tap_error(variant, failure)
    hits = h.walk([("e.__context__", e.__context__)])
    assert hits == [], f"R3: a discord object reached app code through __context__: {hits}"
    assert e.__context__ is None and e.__suppress_context__ is True, (
        f"R3: __context__ is {type(e.__context__).__name__}, __suppress_context__ is {e.__suppress_context__}"
    )


@pytest.mark.parametrize("failure", FAILURES)
@pytest.mark.parametrize("variant", ["contract", "reach_cause"])
def test_r4_exception_cause(variant: str, failure: str) -> None:
    e = _caught_tap_error(variant, failure)
    hits = h.walk([("e.__cause__", e.__cause__)])
    assert hits == [], f"R4: a discord object reached app code through __cause__: {hits}"
    assert e.__cause__ is None and e.__suppress_context__ is True, (
        f"R4: __cause__ is {type(e.__cause__).__name__}, __suppress_context__ is {e.__suppress_context__}"
    )


@pytest.mark.parametrize("failure", FAILURES)
@pytest.mark.parametrize("variant", ["contract", "reach_frame"])
def test_r5_traceback_frames(variant: str, failure: str) -> None:
    e = _caught_tap_error(variant, failure)
    roots = h.tb_roots(e)
    assert roots, "R5: the caught exception has no traceback frames to walk"
    hits = h.walk(roots)
    assert hits == [], f"R5: a discord object reached app code through the traceback frames' f_locals: {hits}"


@pytest.mark.parametrize("variant", ["contract", "reach_attr", "reach_closure"])
def test_r6_tap_attributes_and_on_tap_args(variant: str) -> None:
    sk = use(variant)
    seen: dict[str, Any] = {}

    async def on_tap(tap: Any, i: int) -> None:
        seen["hits"] = h.walk([("on_tap.args", (tap, i))])  # walked while the tap is open
        seen["public"] = sorted(n for n in dir(tap) if not n.startswith("_"))
        seen["vars"] = getattr(tap, "__dict__", None)

    async def main() -> None:
        _k, client = await _armed(sk, on_tap)
        await _tap(client)

    asyncio.run(main())
    assert "hits" in seen, "R6: on_tap never ran"
    assert seen["hits"] == [], (
        f"R6: a discord object reached app code through the TapContext or on_tap's arguments: {seen['hits']}"
    )
    assert seen["public"] == ["ack", "finish", "message_id", "reply_ephemeral", "user_id"] and seen["vars"] is None, (
        f"R6: TapContext's public surface is {seen['public']}, vars={seen['vars']!r}"
    )


@pytest.mark.parametrize("variant", ["contract", "no_run_tap"])
def test_r7_exception_leaving_on_tap(variant: str) -> None:
    sk = use(variant)
    stored: list[BaseException] = []

    async def on_tap(tap: Any, i: int) -> None:
        try:
            raise ValueError("synthetic app failure")
        except ValueError as e:
            stored.append(e)
            raise

    async def main() -> None:
        _k, client = await _armed(sk, on_tap)
        await _tap(client)

    asyncio.run(main())
    assert stored, "R7: on_tap never ran"
    hits = h.walk(h.tb_roots(stored[0]))
    assert hits == [], (
        f"R7: a discord object reached app code through the traceback of an exception that left on_tap: {hits}"
    )


@pytest.mark.parametrize("variant", ["contract", "labels_direct"])
def test_r8_exception_raised_by_labels(variant: str) -> None:
    sk = use(variant)
    stored: list[BaseException] = []
    texts: list[str] = []

    def labels(selection: Any) -> Any:
        try:
            raise LookupError("synthetic labels failure")
        except LookupError as e:
            stored.append(e)
            raise

    async def on_tap(tap: Any, i: int) -> None:
        try:
            await tap.ack(embed=EMBED, content="answering", disabled=True)
        except Exception as e:  # noqa: BLE001
            texts.append(str(e))

    async def main() -> None:
        _k, client = await _armed(sk, on_tap, labels=labels)
        await _tap(client)

    asyncio.run(main())
    assert stored, "R8: labels never ran on the tap render"
    hits = h.walk(h.tb_roots(stored[0]))
    assert hits == [], (
        f"R8: a discord object reached app code through the traceback of an exception raised by labels: {hits}"
    )
    assert texts and "labels" in texts[0], f"R8: the ack's failure text does not name labels: {texts}"


# ============================================================ H1-H9: the happy path

@pytest.mark.parametrize("variant", ["contract", "ack_plain_view"])
def test_h1_ack_binds_the_kits_disabled_clone(variant: str) -> None:
    sk = use(variant)
    out: dict[str, Any] = {}

    async def on_tap(tap: Any, i: int) -> None:
        out["index"], out["user"], out["message"] = i, tap.user_id, tap.message_id
        await tap.ack(embed=EMBED, content="answering 1", disabled=True)

    async def main() -> None:
        kit, client = await _armed(sk, on_tap)
        inter = await _tap(client, slot=1)
        out["kit"], out["inter"] = kit, inter
        out["filed"] = client._connection._view_store._synced_message_views.get(h.MESSAGE_ID)

    asyncio.run(main())
    calls = out["inter"].response.calls
    assert [c[0] for c in calls] == ["edit_message"], f"H1: ack made {[c[0] for c in calls]}"
    kw = calls[0][1]
    bound = kw.get("view")
    assert type(bound) is PanelCloneView and bound._owner is out["kit"], (
        f"H1: ack did not bind the kit's own clone: got {type(bound).__name__}"
    )
    assert out["filed"] is bound, "H1: the ack's clone is not the view filed for the tapped message"
    assert [(c.custom_id, c.label, c.style, c.disabled) for c in bound.children] == [
        (h.custom_id(1), "one", discord.ButtonStyle.primary, True),
        (h.custom_id(2), "two", discord.ButtonStyle.secondary, True),
    ], "H1: the clone's buttons do not follow labels(selection) with disabled=True"
    assert isinstance(kw.get("embed"), discord.Embed) and kw["embed"].title == "card" and kw.get("content") == "answering 1"
    assert (out["index"], out["user"], out["message"]) == (1, h.OPERATOR, h.MESSAGE_ID)


@pytest.mark.parametrize("variant", ["contract", "finish_fresh"])
def test_h2_finish_after_ack_rebinds_the_ack_clone(variant: str) -> None:
    sk = use(variant)
    out: dict[str, Any] = {}
    mode = {"n": 0}

    async def on_tap(tap: Any, i: int) -> None:
        mode["n"] += 1
        if mode["n"] == 1:
            await tap.ack(embed=EMBED, content="answering", disabled=True)
            await tap.finish(embed=EMBED, content="answered", view="clone")
        else:
            await tap.finish(embed=EMBED, content="no buttons change", view=None)

    async def main() -> None:
        _kit, client = await _armed(sk, on_tap)
        out["first"] = await _tap(client)
        out["second"] = await _tap(client, message_id=998)

    asyncio.run(main())
    first, second = out["first"], out["second"]
    ack_view = first.response.calls[0][1]["view"]
    assert [c[0] for c in first.calls] == ["edit_original_response"], f"H2: finish after ack made {first.calls}"
    assert first.calls[0][1].get("view") is ack_view, "H2: finish(view='clone') did not rebind the ack's clone"
    assert [c[0] for c in second.response.calls] == ["edit_message"] and "view" not in second.response.calls[0][1], (
        "H2: finish(view=None) with no ack must be one response.edit_message with no view argument"
    )


@pytest.mark.parametrize("variant", ["contract", "reply_response_only"])
def test_h3_reply_ephemeral_before_and_after_ack(variant: str) -> None:
    sk = use(variant)
    errors: list[str] = []
    mode = {"n": 0}

    async def on_tap(tap: Any, i: int) -> None:
        mode["n"] += 1
        try:
            if mode["n"] == 2:
                await tap.ack(embed=EMBED, content="answering", disabled=True)
            await tap.reply_ephemeral("nothing was recorded")
        except Exception as e:  # noqa: BLE001
            errors.append(str(e))

    async def main() -> tuple[Any, Any]:
        _kit, client = await _armed(sk, on_tap)
        return await _tap(client), await _tap(client, message_id=998)

    before, after = asyncio.run(main())
    assert errors == [], f"H3: reply_ephemeral raised TapError: {errors}"
    assert before.response.calls == [("send_message", {"content": "nothing was recorded", "ephemeral": True})]
    assert after._cs_followup.calls == [("followup.send", {"content": "nothing was recorded", "ephemeral": True})]


@pytest.mark.parametrize("failure", ["responded", "deleted", "http"])
@pytest.mark.parametrize("variant", ["contract", "raw_errors"])
def test_h4_failures_become_one_text_only_tap_error(variant: str, failure: str) -> None:
    e = _caught_tap_error(variant, failure)
    want = {"responded": "InteractionResponded", "deleted": "NotFound", "http": "HTTPException"}[failure]
    assert type(e).__name__ == "TapError", f"H4: ack raised {type(e).__name__}, not the hub's TapError"
    assert e.args[0].startswith("TapContext.ack failed: " + want), f"H4: unexpected text {e.args[0]!r}"


@pytest.mark.parametrize("variant", ["contract", "labels_none_kept"])
def test_h5_labels_shape(variant: str) -> None:
    sk = use(variant)
    out: dict[str, Any] = {}
    shape = {"n": 0}

    def labels(selection: Any) -> Any:
        shape["n"] += 1
        if shape["n"] == 1:
            return [("one", False), None, ("three", True)] + [None] * (COUNT - 3)
        return [("one", False)]  # wrong length: a TapError, nothing sent

    async def on_tap(tap: Any, i: int) -> None:
        try:
            await tap.ack(embed=EMBED, content="x", disabled=False)
        except Exception as e:  # noqa: BLE001
            out.setdefault("errors", []).append(str(e))

    async def main() -> None:
        _kit, client = await _armed(sk, on_tap, labels=labels)
        out["good"] = await _tap(client)
        out["bad"] = await _tap(client, message_id=998)

    asyncio.run(main())
    bound = out["good"].response.calls[0][1]["view"]
    ids = [c.custom_id for c in bound.children]
    assert ids == [h.custom_id(1), h.custom_id(3)], f"H5: a None slot rendered a button: ids={ids}"
    assert [c.style for c in bound.children] == [discord.ButtonStyle.secondary, discord.ButtonStyle.primary]
    assert [c.row for c in bound.children] == [0, 0]
    assert out["bad"].response.calls == [] and any("labels must return a list of 9" in t for t in out.get("errors", [])), (
        f"H5: a wrong-length labels result was not refused before any edit: {out.get('errors')}"
    )


@pytest.mark.parametrize("variant", ["contract", "ids_zero_based"])
def test_h6_custom_ids_and_five_per_row(variant: str) -> None:
    sk = use(variant)

    async def main() -> list[tuple[str, int]]:
        kit = _kit(sk, _never, count=12)
        return [(c.custom_id, c.row) for c in kit.children]

    got = asyncio.run(main())
    ids = [c for c, _r in got]
    assert ids == [h.custom_id(i) for i in range(1, 13)], f"H6: custom ids are not marker+prefix+i for i=1..count: {ids}"
    assert [r for _c, r in got] == [0] * 5 + [1] * 5 + [2] * 2, f"H6: rows are not five per row: {got}"


@pytest.mark.parametrize("variant", ["contract", "canonical_calls_labels"])
def test_h7_canonical_mode_builds_all_slots_without_labels(variant: str) -> None:
    sk = use(variant)
    calls: list[str] = []

    def labels(selection: Any) -> Any:
        calls.append("labels")
        return [None] * COUNT

    async def main() -> list[tuple[str, str, Any]]:
        kit, client = await _armed(sk, _never, labels=labels)
        filed = [v for v in client._connection._view_store._views.get(None, {}).values()]
        assert len(filed) == COUNT, f"H7: setup_hook filed {len(filed)} slot buttons, not {COUNT}"
        return [(c.custom_id, c.label, c.style) for c in kit.children]

    got = asyncio.run(main())
    assert calls == [], f"H7: the canonical build called labels {len(calls)} time(s)"
    assert got == [(h.custom_id(i), str(i), discord.ButtonStyle.secondary) for i in range(1, COUNT + 1)], (
        f"H7: the canonical build is not all {COUNT} slots labelled 1..{COUNT}: {got}"
    )


@pytest.mark.parametrize("variant", ["contract", "no_host_check"])
def test_h8_a_slot_hosted_outside_the_kit_never_runs_on_tap(variant: str) -> None:
    sk = use(variant)
    hits: list[int] = []

    async def on_tap(tap: Any, i: int) -> None:
        hits.append(tap.user_id)

    async def main() -> None:
        _kit, client = await _armed(sk, on_tap)
        plain = discord.ui.View(timeout=None)
        for item in sk.slot_contributor(marker=h.MARKER, prefix=h.PREFIX, count=COUNT, labels=_labels_default,
                                        on_tap=on_tap)(SelectedContext(None)):
            plain.add_item(item)
        client._connection.store_view(plain, h.MESSAGE_ID)
        await _tap(client, user_id=h.OTHER)

    asyncio.run(main())
    assert hits == [], f"H8: on_tap ran for a slot hosted outside a PanelKit: hits={hits}"


@pytest.mark.parametrize("variant", ["contract", "keep_state"])
def test_h9_tap_context_after_the_callback_is_closed(variant: str) -> None:
    sk = use(variant)
    kept: list[Any] = []
    late: list[str] = []

    async def on_tap(tap: Any, i: int) -> None:
        kept.append(tap)

    async def main() -> Any:
        _kit, client = await _armed(sk, on_tap)
        inter = await _tap(client)
        try:
            await kept[0].ack(embed=EMBED, content="late", disabled=True)
        except Exception as e:  # noqa: BLE001
            late.append(f"{type(e).__name__}: {e}")
        return inter

    inter = asyncio.run(main())
    assert inter.response.calls == [], "H9: a TapContext used after on_tap returned still edited the message"
    assert late and late[0].startswith("TapError: TapContext.ack: this tap is closed"), f"H9: {late}"


# ============================================================ G1-G4: guards

def test_g1_predicate_fires_on_every_stand_in() -> None:
    sk = use("contract")

    async def main() -> dict[str, bool]:
        kit = _kit(sk, _never)
        inter = h.FakeInteraction(lambda v, m: None, custom_id=h.custom_id(1))
        return {
            "FakeInteraction": h.is_discord(inter),
            "FakeResponse": h.is_discord(inter.response),
            "FakeWebhook": h.is_discord(inter.followup),
            "InteractionResponded": h.is_discord(discord.InteractionResponded(inter)),
            "NotFound": h.is_discord(h.deleted_message_error()),
            "HTTPException": h.is_discord(h.server_error()),
            "InteractionCallbackResponse": h.is_discord(h._blank(discord.InteractionCallbackResponse)),
            "PanelKit": h.is_discord(kit),
            "PanelCloneView": h.is_discord(kit.build_render_view()),
            "slot button": h.is_discord(kit.children[0]),
            "Embed": h.is_discord(discord.Embed()),
        }

    fired = asyncio.run(main())
    assert all(fired.values()), f"G1: the predicate missed {[k for k, v in fired.items() if not v]}"
    quiet = {
        "TapContext": sk.TapContext(1, 2), "TapError": sk.TapError("x"), "SelectedContext": SelectedContext(None),
        "int": 1, "str": "x", "dict": {}, "discord module": discord, "Interaction class": discord.Interaction,
    }
    assert [k for k, v in quiet.items() if h.is_discord(v)] == []


def test_g2_walker_follows_every_named_edge_and_no_excluded_edge() -> None:
    x = h.FakeInteraction(lambda v, m: None, custom_id=h.custom_id(1))

    class Slotted:
        __slots__ = ("a", "__b")

        def __init__(self) -> None:
            self.a = 0
            self.__b = x

    class Plain:
        def __init__(self) -> None:
            self.v = x

        def m(self) -> None:
            return None

    def raiser() -> None:
        local = x  # noqa: F841 - the frame local the walk must find
        raise RuntimeError("synthetic")

    try:
        raiser()
    except RuntimeError as err:
        tb_err = err
    cause = RuntimeError("c")
    cause.__cause__ = RuntimeError("inner", x)
    ctx = RuntimeError("c")
    ctx.__context__ = RuntimeError("inner", x)

    def closure() -> Any:
        return x

    def with_default(a: Any = x) -> Any:
        return a

    holder = Plain()
    included = {
        "slot (mangled)": Slotted(), "vars": holder, "list": [x], "tuple": (x,), "set": {x}, "dict value": {"k": x},
        "dict key": {x: 1}, "exception args": RuntimeError(x), "__cause__": cause, "__context__": ctx,
        "traceback frame local": tb_err, "closure cell": closure, "function default": with_default,
        "bound method __self__": holder.m, "weakref": weakref.ref(holder),
    }
    missed = [k for k, v in included.items() if not h.walk([(k, v)])]
    assert missed == [], f"G2: the walk does not follow {missed}"

    mod = types.ModuleType("m")
    mod.x = x  # type: ignore[attr-defined]
    cls_attr = type("C", (), {"x": x})()
    globs_fn = types.FunctionType((lambda: None).__code__, {"x": x})

    def outer() -> Any:
        hold = x  # noqa: F841 - lives in the CALLER frame, reached only by f_back
        return inner()

    def inner() -> Any:
        import sys

        return sys._getframe()

    excluded = {"module": mod, "class attribute": cls_attr, "__globals__": globs_fn, "f_back": outer()}
    followed = [k for k, v in excluded.items() if h.walk([(k, v)])]
    assert followed == [], f"G2: the walk follows an excluded edge: {followed}"


def test_g3_non_operator_tap_is_stopped_by_the_kits_gate_before_on_tap() -> None:
    sk = use("contract")
    hits: list[int] = []

    async def on_tap(tap: Any, i: int) -> None:
        hits.append(tap.user_id)

    async def main() -> tuple[Any, Any]:
        _kit, client = await _armed(sk, on_tap)
        return await _tap(client, user_id=h.OTHER), await _tap(client, user_id=333, bot=True)

    other, bot = asyncio.run(main())
    assert hits == [], f"G3: on_tap ran for a tap the kit's gate rejects: hits={hits}"
    assert other.response.calls == [("send_message", {"content": "This panel is in use by someone else.", "ephemeral": True})]
    assert bot.response.calls == []


def test_g4_two_taps_get_their_own_clone_and_message() -> None:
    sk = use("contract")
    gate = asyncio.Event
    seen: list[tuple[int, int]] = []

    async def main() -> tuple[Any, Any, Any]:
        both = gate()
        inside = {"n": 0}

        async def on_tap(tap: Any, i: int) -> None:
            inside["n"] += 1
            if inside["n"] == 2:
                both.set()
            await both.wait()  # both taps are inside on_tap at once
            await tap.ack(embed=EMBED, content=f"answering {i}", disabled=True)
            seen.append((tap.message_id, i))

        _kit, client = await _armed(sk, on_tap)
        store = client._connection._view_store
        a = h.FakeInteraction(client._connection.store_view, custom_id=h.custom_id(1), message_id=999)
        b = h.FakeInteraction(client._connection.store_view, custom_id=h.custom_id(2), message_id=998)
        store.dispatch_view(2, h.custom_id(1), a)
        store.dispatch_view(2, h.custom_id(2), b)
        await h.drain()
        return a, b, store

    a, b, store = asyncio.run(main())
    va, vb = a.response.calls[0][1]["view"], b.response.calls[0][1]["view"]
    assert sorted(seen) == [(998, 2), (999, 1)]
    assert va is not vb and store._synced_message_views[999] is va and store._synced_message_views[998] is vb
