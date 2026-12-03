"""HA-1 entry-point sweep (r8, B2-01; plan time): every hub entry point that receives a TapContext x what app code can
do to the object, run on the sketch (default ``contract``). For each cell it prints what the app saw (the three
methods, or the two properties), the fake Discord calls made, the entries left in ``_TAP_STATE``, the app methods the
hub ran (``recorded``) and the walker hits on every exception the app caught; then checks the cell against the plan's
verdict (closed = the one text-only TapError "this tap is closed"; named = Out of model 2) and exits 1 on any
mismatch. ``_run_tap`` reads ``_token`` before any app code runs (no cell can reach it); ``labels`` receives no
TapContext; ``_surface`` / ``_attempt`` / ``_order_refusal`` read the tap only through ``_state_of`` (the method cells).

    cd <hub checkout> && uv run --frozen python .planning/quick/261202-8y5-ha1-tapcontext/red-probes/sweep_probe.py [VARIANT]
"""

from __future__ import annotations

import asyncio
import sys
import types
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ha1_harness as h  # noqa: E402
import test_ha1_probe as p  # noqa: E402

OPS = ("ack", "finish", "reply_ephemeral")
CLOSED = "TapError: TapContext.{op}: this tap is closed (on_tap returned); nothing was sent."
RECORDED: list[str] = []


class AppValue:
    """A value whose __hash__ / __eq__ record that the hub ran them (and raise)."""

    def __hash__(self) -> int:
        RECORDED.append("AppValue.__hash__")
        raise RuntimeError("synthetic")

    def __eq__(self, other: object) -> bool:
        RECORDED.append("AppValue.__eq__")
        raise RuntimeError("synthetic")


class AppInt(int):
    """An int subclass with recording __hash__ / __eq__."""

    def __hash__(self) -> int:
        RECORDED.append("AppInt.__hash__")
        return int.__hash__(self)

    def __eq__(self, other: object) -> bool:
        RECORDED.append("AppInt.__eq__")
        return int.__eq__(self, other)


async def methods(target: Any, unbound: Any, out: list[str], errs: list[BaseException]) -> None:
    for op in OPS:
        fn = getattr(unbound, op).__get__(target) if unbound is not None else getattr(target, op)
        try:
            if op == "ack":
                await fn(embed=p.EMBED, content="x", disabled=True)
            elif op == "finish":
                await fn(embed=p.EMBED, content="x", view="clone")
            else:
                await fn("x")
            out.append("returned None")
        except Exception as e:  # noqa: BLE001 - the app's view
            errs.append(e)
            out.append(f"{type(e).__name__}: {e}")


# cell -> (entry points, what the app does, expected outcome of the three methods or the property)
CELLS = {
    "token-unhashable": ("ack/finish/reply_ephemeral", "tap._token = AppValue() in on_tap", "closed"),
    "token-int-subclass": ("ack/finish/reply_ephemeral", "tap._token = AppInt(live token) in on_tap", "closed"),
    "token-other-int": ("ack/finish/reply_ephemeral", "tap._token = 10**9 (never issued) in on_tap", "closed"),
    "token-deleted": ("ack/finish/reply_ephemeral", "del tap._token in on_tap", "closed"),
    "token-never-set": ("ack/finish/reply_ephemeral (unbound)", "object.__new__(TapContext)", "closed"),
    "subclass-live-token": ("ack/finish/reply_ephemeral", "class Sub(TapContext): __slots__ = (); Sub(1, 2)._token = live", "closed"),
    "class-set-to-subclass": ("ack/finish/reply_ephemeral", "tap.__class__ = Sub in on_tap", "closed"),
    "unbound-other-object": ("ack/finish/reply_ephemeral (unbound)", "SimpleNamespace(_token=live)", "closed"),
    "foreign-class-set-to-TapContext": ("ack/finish/reply_ephemeral", "an object of a layout-equal class, __class__ = TapContext, _token = live", "acts on that open tap (Out of model 2)"),
    "ids-rewritten": ("user_id/message_id", "tap._user_id = AppValue(); tap._message_id = 'm'", "returns the app's own values"),
    "ids-deleted": ("user_id", "del tap._user_id", "AttributeError (Out of model 2)"),
    "ids-never-set": ("user_id", "object.__new__(TapContext)", "AttributeError (Out of model 2)"),
}


def run_cell(sk: Any, cell: str) -> tuple[list[str], list[str], list[int], list[str], list[str]]:
    out: list[str] = []
    errs: list[BaseException] = []
    RECORDED.clear()

    class Sub(sk.TapContext):
        __slots__ = ()

    class Foreign:
        __slots__ = tuple(sk.TapContext.__slots__)

    async def on_tap(tap: Any, i: int) -> None:
        live = tap._token
        if cell == "token-unhashable":
            tap._token = AppValue()
        elif cell == "token-int-subclass":
            tap._token = AppInt(live)
        elif cell == "token-other-int":
            tap._token = 10**9
        elif cell == "token-deleted":
            del tap._token
        if cell.startswith("token-") and cell != "token-never-set":
            await methods(tap, None, out, errs)
        elif cell == "token-never-set":
            await methods(object.__new__(sk.TapContext), sk.TapContext, out, errs)
        elif cell == "subclass-live-token":
            other = Sub(1, 2)
            other._token = live
            await methods(other, None, out, errs)
        elif cell == "class-set-to-subclass":
            tap.__class__ = Sub
            await methods(tap, None, out, errs)
            tap.__class__ = sk.TapContext
        elif cell == "unbound-other-object":
            await methods(types.SimpleNamespace(_token=live, _user_id=1, _message_id=2), sk.TapContext, out, errs)
        elif cell == "foreign-class-set-to-TapContext":
            other = Foreign()
            other._user_id, other._message_id, other._token = 1, 2, live
            other.__class__ = sk.TapContext
            await methods(other, None, out, errs)
        elif cell == "ids-rewritten":
            tap._user_id, tap._message_id = AppValue(), "m"
            out.append(f"user_id -> {type(tap.user_id).__name__}, message_id -> {tap.message_id!r}")
        else:
            target = tap if cell == "ids-deleted" else object.__new__(sk.TapContext)
            if cell == "ids-deleted":
                del target._user_id
            try:
                out.append(f"user_id -> {target.user_id!r}")
            except Exception as e:  # noqa: BLE001
                errs.append(e)
                out.append(f"user_id -> {type(e).__name__}: {e}")

    async def main() -> tuple[Any, list[int]]:
        before = set(dict.keys(sk._TAP_STATE))
        _kit, client = await p._armed(sk, on_tap)
        inter = await p._tap(client)
        return inter, [k for k in dict.keys(sk._TAP_STATE) if k not in before]

    inter, left = asyncio.run(main())
    sent = [c[0] for c in inter.response.calls + inter.calls + inter.followup.calls]
    hits = sorted({x for e in errs for x in h.walk(h.tb_roots(e))})
    return out, sent, left, list(RECORDED), hits


def verdict_ok(cell: str, expect: str, out: list[str], sent: list[str], left: list[int], rec: list[str], hits: list[str]) -> bool:
    if left or rec or hits:
        return False
    if expect == "closed":
        return out == [CLOSED.format(op=op) for op in OPS] and sent == []
    if expect.startswith("acts"):
        return out == ["returned None"] * 3 and sent == ["edit_message", "edit_original_response", "followup.send"]
    if expect.startswith("returns"):
        return out == ["user_id -> AppValue, message_id -> 'm'"] and sent == []
    return len(out) == 1 and out[0].startswith("user_id -> AttributeError: ") and sent == []


def main() -> int:
    variant = sys.argv[1] if len(sys.argv) > 1 else "contract"
    sk = p.use(variant)
    failed = 0
    print(f"variant={variant}")
    for cell, (entry, action, expect) in CELLS.items():
        out, sent, left, rec, hits = run_cell(sk, cell)
        ok = verdict_ok(cell, expect, out, sent, left, rec, hits)
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {cell}: {entry} | {action} | expect {expect}")
        print(f"     sent={sent} left={left} recorded={rec} hits={hits}")
        for line in out:
            print(f"     {line}")
    print(f"# {len(CELLS)} cells, {failed} not as the plan states")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
