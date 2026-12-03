"""HA-1/HA-2 boundary sweep (r9, review r1 F1; plan time): every hub step that runs AFTER the tap path's boundary (after
an exception is caught, on the way to the raise, or after on_tap returned), each fed an app-controlled value that makes
it fail if it can. The rule (a runtime guarantee, not a list of cases): past the boundary nothing raises into app code
but the ONE text-only TapError, and nothing app code recorded reaches a discord object (the reach walker). Each cell
prints what happened and the guard that holds it, and exits 1 when a cell is not as the plan states. r10 (check c1):
cells 2b (``describe_unsliced`` turns it BAD) and 4b (``walk_first`` turns it BAD).

    cd <hub checkout> && uv run --frozen python .planning/quick/261202-8y5-ha1-tapcontext/red-probes/boundary_probe.py [VARIANT]
"""

from __future__ import annotations

import asyncio
import sys
import tracemalloc
import types
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import discord  # noqa: E402

import ha1_harness as h  # noqa: E402
import proof_sketch  # noqa: E402
import tap_sketch  # noqa: E402
import test_ha1_probe as p  # noqa: E402
from yahir_reusable_bot.discord.selection import SelectedContext  # noqa: E402

VARIANT = sys.argv[1] if len(sys.argv) > 1 else "contract"
BAD: list[str] = []


def cell(name: str, step: str, guard: str, ok: bool, saw: str) -> None:
    print(f"{'ok  ' if ok else 'BAD '} {name}: {step} | held by {guard}\n     {saw}")
    if not ok:
        BAD.append(name)


class AppLog:
    """An app-configured log processor that records its exception and raises it."""

    def __init__(self) -> None:
        self.stored: list[BaseException] = []

    def warning(self, event: str, **kw: Any) -> None:
        try:
            raise RuntimeError(f"synthetic log failure on {event!r}")
        except RuntimeError as e:
            self.stored.append(e)
            raise


def walk_all(excs: list[BaseException]) -> list[str]:
    return sorted({x for e in excs for x in h.walk(h.tb_roots(e) + [("e", e)])})


def tap_once(on_tap: Any, *, labels: Any = p._labels_default, log: Any = None, **kw: Any) -> Any:
    sk = p.use(VARIANT)
    real = sk._log
    if log is not None:
        sk._log = log
    try:
        async def main() -> Any:
            _k, client = await p._armed(sk, on_tap, labels=labels)
            return await p._tap(client, **kw)

        return asyncio.run(main())
    finally:
        sk._log = real
        p.use("contract")


def caught_of(fn: Any) -> list[str]:
    out: list[str] = []

    async def on_tap(tap: Any, i: int) -> None:
        try:
            await fn(tap)
        except BaseException as e:  # noqa: BLE001 - the app's view
            out.append(f"{type(e).__name__}: {str(e)[:90]}")

    return out, on_tap  # type: ignore[return-value]


# 1 _attempt's except block: a failure whose exception _describe cannot format (int arg over the digit limit)
out, on_tap = caught_of(lambda tap: tap.ack(embed=None, content="x", disabled=True))
tap_once(on_tap, fail=LookupError(10**5000))
cell("attempt-int-arg", "_attempt except -> _detach, then _describe under its guard", "_attempt's try/except -> _fallback",
     out == ["TapError: TapContext.ack failed: LookupError"], f"caught={out}")

# 2 _describe on its own: may raise (it is not the guard); a 1,000,000-character class name is cut to 300
sk = p.use(VARIANT)
try:
    got: Any = sk._describe("ack", LookupError(10**5000))
except Exception as x:  # noqa: BLE001
    got = x
Big = type("N" * 1_000_000, (Exception,), {})
cell("describe-direct", "_describe", "none of its own (r9: it may raise; _attempt guards it)",
     type(got) is ValueError and len(sk._describe("ack", Big("x"))) == 300,
     f"int arg -> {type(got).__name__}; huge class name -> {len(sk._describe('ack', Big('x')))} chars")

# 2b (r10, C1-04) _describe cuts the detail before joining it: the same 300-character text, no whole copy of a huge arg
long_arg = "x" * 10_000_000
want_long = ("TapContext.ack failed: LookupError: " + long_arg)[:300]
two = LookupError("y" * 1000, 7)
want_two = ("TapContext.ack failed: LookupError: " + BaseException.__str__(two))[:300]
tracemalloc.start()
got_long = sk._describe("ack", LookupError(long_arg))
peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
cell("describe-long-detail", "_describe on a 10,000,000-character str arg and on two args",
     "the detail cut before the join (r10); the final [:300] unchanged",
     got_long == want_long and sk._describe("ack", two) == want_two and peak < 1_000_000,
     f"text equal={got_long == want_long}, two args equal={sk._describe('ack', two) == want_two}; "
     f"peak under 1 MB={peak < 1_000_000}")

# 3 _fallback and _name_of: a metaclass whose __name__ property raises never runs (type's C getter)
ran: list[str] = []


class Meta(type):
    @property
    def __name__(cls) -> str:  # type: ignore[override]
        ran.append("Meta.__name__")
        raise RuntimeError("synthetic")


AppErr = Meta("AppErr", (Exception,), {})
fb = sk._fallback("finish", AppErr(10**5000))
fb_big = sk._fallback("ack", Big("x"))
cell("fallback-name", "_fallback / _name_of", "_fallback's try (bare op text); _name_of reads type's C getter",
     fb == "TapContext.finish failed: AppErr" and ran == [] and len(fb_big) == len("TapContext.ack failed: ") + 100,
     f"{fb!r}; metaclass ran={ran}; huge name -> {len(fb_big)} chars")

# 4 _detach: a finished hub frame it clears holds an app object whose __del__ raises
unraisable: list[str] = []
old_hook = sys.unraisablehook
sys.unraisablehook = lambda u: unraisable.append(type(u.exc_value).__name__)


class Del:
    def __del__(self) -> None:
        raise RuntimeError("synthetic __del__ failure")


src = "def hub_frame():\n    held = Del()\n    raise LookupError('synthetic')\n"
ns = vars(tap_sketch)
ns["Del"] = Del
exec(compile(src, "<hub>", "exec"), ns)  # a function whose frame counts as a hub frame (sketch globals)
escaped: list[str] = []


def catcher() -> None:
    try:
        ns["hub_frame"]()
    except LookupError as e:
        try:
            sk._detach(e)
        except BaseException as x:  # noqa: BLE001
            escaped.append(type(x).__name__)


catcher()
del ns["Del"], ns["hub_frame"]
sys.unraisablehook = old_hook
cell("detach-del-raises", "_detach clears a frame whose local's __del__ raises", "_detach's try (CPython reports a "
     "finalizer's exception as unraisable; it never propagates)", escaped == [] and unraisable == ["RuntimeError"],
     f"raised from _detach={escaped}; unraisable={unraisable}")

# 4b (r10, C1-01) _detach: the frame check raises on an app frame's globals (a key whose hash is hash("__name__") and
#    whose __eq__ raises); the three links are cut first, and the hub frame above the app frame is already cleared
eq_ran: list[str] = []
app_globals: dict[Any, Any] = {}


def app_src() -> None:
    raise LookupError("synthetic kit input failure")


app_fn = types.FunctionType(app_src.__code__, app_globals, "app_fn")
app_globals[p._NameKey(eq_ran)] = None
ns["held_stand_in"] = object()
exec(compile("def hub_frame2(fn):\n    held = held_stand_in\n    fn()\n", "<hub>", "exec"), ns)
escaped.clear()
links: list[str] = []
hub_locals: list[str] = []


def catcher2() -> None:
    try:
        ns["hub_frame2"](app_fn)
    except LookupError as e:
        BaseException.__cause__.__set__(e, ValueError("synthetic cause"))
        BaseException.__context__.__set__(e, ValueError("synthetic context"))
        hub = e.__traceback__.tb_next.tb_frame
        try:
            sk._detach(e)
        except BaseException as x:  # noqa: BLE001
            escaped.append(type(x).__name__)
        links.extend(n for n in ("__traceback__", "__cause__", "__context__") if getattr(e, n) is not None)
        hub_locals.extend(sorted(hub.f_locals))


catcher2()
del ns["held_stand_in"], ns["hub_frame2"]
cell("detach-frame-check-raises", "_detach on an app frame whose globals' frame check raises", "_detach cuts the "
     "links first, then walks under its own try (r10); a failing frame check ends the walk",
     escaped == [] and eq_ran != [] and links == [] and hub_locals == [],
     f"raised from _detach={escaped}; frame check raised={eq_ran != []}; links left={links}; hub frame locals="
     f"{hub_locals}")

# 5 _order_refusal and _surface's raise: _token deleted / rewritten before finish; the raise carries an exact str
out, _ = caught_of(lambda tap: tap.finish(embed=None, content="x", view="clone"))
texts: list[Any] = []


async def on_tap_order(tap: Any, i: int) -> None:
    for v in ("del", object(), 10**5000):
        if v == "del":
            del tap._token
        else:
            tap._token = v
        try:
            await tap.finish(embed=None, content="x", view="clone")
        except BaseException as e:  # noqa: BLE001
            texts.append((type(e).__name__, type(e.args[0]).__name__ if e.args else None))


tap_once(on_tap_order)
cell("order-refusal-token", "_order_refusal (_state_of) then _surface's raise", "_state_of's exact-type guards (r8)",
     texts == [("TapError", "str")] * 3, f"{texts}")

# 6 _labels_result's except and its log: labels raises an int-arg exception AND the log raises
log = AppLog()
out, on_tap = caught_of(lambda tap: tap.ack(embed=None, content="x", disabled=True))


def labels_boom(selection: Any) -> Any:
    raise LookupError(10**5000)


tap_once(on_tap, labels=labels_boom, log=log)
cell("labels-log-raises", "_labels_result's except -> _quiet_log", "_quiet_log's try",
     out == ["TapError: TapContext.ack failed: TypeError: slot_contributor: labels raised; no slot was rendered"]
     and len(log.stored) == 1 and walk_all(log.stored) == [],
     f"caught={out}; log raised {len(log.stored)}, its walk={walk_all(log.stored)}")

# 7 _run_tap's except and log, then the close: on_tap raises an int-arg exception whose __str__ raises; the log raises
log = AppLog()
str_ran: list[str] = []


class AppErrStr(Exception):
    def __str__(self) -> str:
        str_ran.append("__str__")
        raise RuntimeError("synthetic")


async def on_tap_raise(tap: Any, i: int) -> None:
    raise AppErrStr(10**5000)


before = set(dict.keys(tap_sketch._TAP_STATE))
inter = tap_once(on_tap_raise, log=log)
left = [k for k in dict.keys(tap_sketch._TAP_STATE) if k not in before]
sent = [n for n, _ in inter.response.calls + inter.calls + inter._cs_followup.calls]
cell("run-tap-log-raises", "_run_tap except -> _quiet_log; finally pops by the int token", "_quiet_log's try; the pop "
     "reads no app value (r7)", str_ran == [] and left == [] and sent == [] and walk_all(log.stored) == [],
     f"app __str__ ran={str_ran}; left={left}; calls={sent}; log walk={walk_all(log.stored)}")

# 8 the callback's refusal and early-return logs, the log raising
for name, kw in (("refused-not-panel", {}), ("refused-no-message", {"message": None})):
    log = AppLog()
    hits: list[int] = []

    async def on_tap_hit(tap: Any, i: int) -> None:
        hits.append(i)

    sk = p.use(VARIANT)
    real = sk._log
    sk._log = log
    errors: list[str] = []
    try:
        async def main() -> Any:
            kit, client = await p._armed(sk, on_tap_hit)
            client._connection._view_store  # noqa: B018
            inter = h.FakeInteraction(client._connection.store_view, custom_id=h.custom_id(1))
            if name == "refused-no-message":
                inter.message = None
                target = kit.children[0]
            else:
                plain = discord.ui.View(timeout=None)
                target = sk.slot_contributor(marker=h.MARKER, prefix=h.PREFIX, count=p.COUNT,
                                             labels=p._labels_default, on_tap=on_tap_hit)(SelectedContext(None))[0]
                plain.add_item(target)
            try:
                await target.callback(inter)
            except BaseException as e:  # noqa: BLE001 - would reach discord.py's View.on_error
                errors.append(type(e).__name__)
            return inter

        inter = asyncio.run(main())
    finally:
        sk._log = real
        p.use("contract")
    cell(f"callback-{name}", "_SlotButton.callback's refusal log", "_quiet_log's try",
         hits == [] and errors == [] and len(log.stored) == 1 and walk_all(log.stored) == [],
         f"on_tap ran={hits}; left the callback={errors}; log raised {len(log.stored)}, walk={walk_all(log.stored)}")

# 9 HA-2 _keep_proof / registration_proof / registration_mismatches(fresh=True): an object filed in the store whose
#   __class__ property raises an int-arg exception
proof_sketch.VARIANT[0] = "contract"


class Liar:
    @property  # type: ignore[misc]
    def __class__(self) -> Any:
        raise LookupError(10**5000)


async def keep() -> Any:
    client = proof_sketch.build_client(on_message=p._noop, view=p._kit(tap_sketch, p._never))
    await client.setup_hook()
    client._connection._view_store._views[None]["liar"] = Liar()
    proof_sketch._keep_proof(client)
    return proof_sketch._RECORDS[client].kept


try:
    kept: Any = asyncio.run(keep())
except BaseException as e:  # noqa: BLE001
    kept = f"raised {type(e).__name__}"
cell("keep-proof-raising-class", "_keep_proof -> registration_proof", "registration_proof's try (one entry)",
     kept == ["proof unavailable: raised LookupError"], f"kept={kept}")

# 10 HA-2 named, not checked (r9, F4; Out of model 9): an Item subclass defining _view runs inside the proof's read
ran_view: list[str] = []


class ViewLiar(discord.ui.Button):  # type: ignore[type-arg]
    @property
    def _view(self) -> Any:  # type: ignore[override]
        ran_view.append("_view")
        return None

    @_view.setter
    def _view(self, value: Any) -> None:
        pass


async def named() -> Any:
    client = proof_sketch.build_client(on_message=p._noop, view=p._kit(tap_sketch, p._never))
    await client.setup_hook()
    client._connection._view_store._views[None]["liar"] = ViewLiar(label="x", custom_id="zz:2")
    return proof_sketch.registration_proof(client)


res = asyncio.run(named())
cell("item-defines-_view", "registration_proof reads Item.view (base property)", "named: Out of model 9 (r9, F4)",
     ran_view != [], f"the subclass's _view ran {len(ran_view)} time(s); proof={res}")

print(f"# {VARIANT}: {len(BAD)} cell(s) not as the plan states: {BAD}")
sys.exit(1 if BAD else 0)
