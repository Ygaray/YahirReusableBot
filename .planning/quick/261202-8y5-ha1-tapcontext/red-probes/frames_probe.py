"""HA-1 frames probe (plan time): prints, on the CONTRACT sketch, (1) the live stack under on_tap (function name +
local names + which locals are discord objects), (2) the traceback chain of a TapError app code catches, frame by
frame, with the same columns, (3) the same for an Exception that leaves on_tap and one raised by labels. Evidence for
the plan's "What each frame holds" and "The raise path"; the rows R5/R7/R8 enforce it. (5) (r2, R2-01): the
traceback of an exception a kit input (the registry) raised, as ``_attempt`` catches it: which frames are hub frames,
which one is executing, and what each holds after ``_detach``; R10 enforces it.

    cd <hub checkout> && uv run --frozen python .planning/quick/261202-8y5-ha1-tapcontext/red-probes/frames_probe.py
"""

from __future__ import annotations

import asyncio
import sys
import types
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import discord  # noqa: E402

import ha1_harness as h  # noqa: E402
import tap_sketch  # noqa: E402
from yahir_reusable_bot.discord.gateway import build_client  # noqa: E402
from yahir_reusable_bot.discord.panelkit import PanelKit  # noqa: E402
from yahir_reusable_bot.discord.selection import SelectedContext  # noqa: E402

tap_sketch.VARIANT[0] = "contract"


def describe(frame: types.FrameType) -> str:
    loc = frame.f_locals
    disc = sorted(k for k, v in loc.items() if h.is_discord(v))
    return f"{frame.f_code.co_name:<22} locals={sorted(loc)} discord_locals={disc}"


async def _never(*_a: Any) -> Any:
    raise AssertionError


async def _noop(_m: Any) -> None:
    return None


def kit(on_tap: Any, labels: Any, registry: Any = None) -> PanelKit:
    return PanelKit(
        registry=registry or types.SimpleNamespace(by_name={}), command_names=("go",) if registry else (), marker=h.MARKER, operator_id=h.OPERATOR,
        selection=SelectedContext(None),
        contributors=[tap_sketch.slot_contributor(marker=h.MARKER, prefix=h.PREFIX, count=9, labels=labels, on_tap=on_tap)],
        render=lambda r, a: discord.Embed(), dispatch=_never, labels={"go": "Go"}, command_rows={"go": 2},
    )


async def run(on_tap: Any, labels: Any = lambda s: [("one", True)] + [None] * 8, fail: Any = None,
              registry: Any = None) -> None:
    k = kit(on_tap, labels, registry)
    client = build_client(on_message=_noop, view=k)
    await client.setup_hook()
    inter = h.FakeInteraction(client._connection.store_view, custom_id=h.custom_id(1), fail=fail)
    client._connection._view_store.dispatch_view(2, h.custom_id(1), inter)
    await h.drain()


def tb_frames(e: BaseException) -> list[str]:
    out, tb = [], e.__traceback__
    while tb is not None:
        out.append(describe(tb.tb_frame))
        tb = tb.tb_next
    return out


async def main() -> None:
    print("(1) live stack while on_tap runs (innermost first, via f_back; f_back is an EXCLUDED edge):")

    async def on_tap_stack(tap: Any, i: int) -> None:
        f = sys._getframe()
        for _ in range(4):
            print("   ", describe(f))
            f = f.f_back
            if f is None:
                break

    await run(on_tap_stack)

    print("(2) traceback chain of the TapError app code catches (ack on a deleted message):")
    caught: list[BaseException] = []

    async def on_tap_ack(tap: Any, i: int) -> None:
        try:
            await tap.ack(embed={"title": "t"}, content="c", disabled=True)
        except Exception as e:  # noqa: BLE001
            caught.append(e)

    await run(on_tap_ack, fail=h.deleted_message_error())
    e = caught[0]
    for line in tb_frames(e):
        print("   ", line)
    print(f"    type={type(e).__name__} args={e.args!r} vars={vars(e)} cause={e.__cause__!r} "
          f"context={e.__context__!r} suppress_context={e.__suppress_context__}")

    print("(3) traceback chain of an Exception that leaves on_tap:")
    stored: list[BaseException] = []

    async def on_tap_raise(tap: Any, i: int) -> None:
        try:
            raise ValueError("synthetic")
        except ValueError as err:
            stored.append(err)
            raise

    await run(on_tap_raise)
    for line in tb_frames(stored[0]):
        print("   ", line)

    print("(4) traceback chain of an exception raised by labels:")
    lab: list[BaseException] = []

    def labels(selection: Any) -> Any:
        try:
            raise LookupError("synthetic")
        except LookupError as err:
            lab.append(err)
            raise

    async def on_tap_quiet(tap: Any, i: int) -> None:
        try:
            await tap.ack(embed=None, content="c", disabled=True)
        except Exception:  # noqa: BLE001
            pass

    await run(on_tap_quiet, labels=labels)
    for line in tb_frames(lab[0]):
        print("   ", line)

    print("(5) an exception the kit's registry raised on a tap render, as _attempt catches it (before / after _detach):")
    armed = {"on": False}

    class AppRegistry:
        @property
        def by_name(self) -> Any:
            if armed["on"]:
                raise LookupError("synthetic")
            return {"go": "go"}

    real_detach = tap_sketch._detach

    def traced_detach(exc: BaseException) -> None:
        entries, tb = [], exc.__traceback__
        while tb is not None:
            entries.append(tb)
            tb = tb.tb_next
        for n, t in enumerate(entries):
            print(f"    before tb[{n}] hub={tap_sketch._is_hub_frame(t.tb_frame)!s:<5}", describe(t.tb_frame))
        try:
            entries[0].tb_frame.clear()
        except RuntimeError as err:
            print(f"    tb[0].tb_frame.clear() -> RuntimeError: {err}")
        real_detach(exc)
        for n, t in enumerate(entries):
            print(f"    after  tb[{n}]", describe(t.tb_frame))
        print(f"    after  exc.__traceback__={exc.__traceback__!r} __cause__={exc.__cause__!r} "
              f"__context__={exc.__context__!r}")

    tap_sketch._detach = traced_detach

    async def on_tap_armed(tap: Any, i: int) -> None:
        armed["on"] = True
        try:
            await tap.ack(embed=None, content="c", disabled=True)
        except Exception as err:  # noqa: BLE001
            print(f"    app caught {type(err).__name__}: {err}")

    try:
        await run(on_tap_armed, registry=AppRegistry())
    finally:
        tap_sketch._detach = real_detach


asyncio.run(main())
