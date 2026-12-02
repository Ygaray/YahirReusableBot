"""HA-1 frames probe (plan time): prints, on the CONTRACT sketch, (1) the live stack under on_tap (function name +
local names + which locals are discord objects), (2) the traceback chain of a TapError app code catches, frame by
frame, with the same columns, (3) the same for an Exception that leaves on_tap and one raised by labels. Evidence for
the plan's "What each frame holds" and "The raise path"; the rows R5/R7/R8 enforce it.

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


def kit(on_tap: Any, labels: Any) -> PanelKit:
    return PanelKit(
        registry=types.SimpleNamespace(by_name={}), command_names=(), marker=h.MARKER, operator_id=h.OPERATOR,
        selection=SelectedContext(None),
        contributors=[tap_sketch.slot_contributor(marker=h.MARKER, prefix=h.PREFIX, count=9, labels=labels, on_tap=on_tap)],
        render=lambda r, a: discord.Embed(), dispatch=_never, labels={}, command_rows={},
    )


async def run(on_tap: Any, labels: Any = lambda s: [("one", True)] + [None] * 8, fail: Any = None) -> None:
    k = kit(on_tap, labels)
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


asyncio.run(main())
