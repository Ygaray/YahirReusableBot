"""HA-1 rows (quick 261202-8y5, D-2818, D-58): ``slot_contributor`` + ``TapContext``, reach channels and happy path.

Rows R1-R10 are the reach channels (each a walk over the channel's entry edges, then the full walk of ``edges``);
H1-H12 are the happy path and the refusals; G1-G4 are guards; S1 is the package export. Moved from the plan-time
probes (red-probes/test_ha1_probe.py on the sketch); each probe row is the same-named test here, without the
sketch's ``variant`` parameter (Task 2's mutation proofs re-create each variant in the real module).

No name of ``yahir_reusable_bot.discord.slots`` is imported at module level: every row that needs it calls
``_slots()`` in its body, which turns a missing module into an assertion failure naming it (room rule T-6620), so
before the module exists each such row fails alone and G1/G2 (harness only) still run.

Synthetic ids only (operator 111, user 222, messages 999/998, marker ``gx:``, prefix ``s:``), no network, no token.

The harness below (fakes on real discord.py classes, the predicate and the walk) is moved verbatim from
red-probes/ha1_harness.py; its docstring, kept:

HA-1 probe harness: discord.py-shaped fakes BUILT ON REAL discord.py CLASSES, and the reach walker.

Synthetic ids only (operator 111, user 222, message 999), no network, no token. Every fake subclasses a real
discord.py class (``discord.Interaction``, ``discord.InteractionResponse``, ``discord.Webhook``) or is a bare
instance of one (``InteractionCallbackResponse``, ``InteractionMessage``, ``WebhookMessage``), so the walker's ONE
predicate (some class in ``type(obj).__mro__`` lives in the ``discord`` package) catches the stand-ins exactly
as it catches the real objects; G1 proves it fires on each. The failure rows raise REAL discord.py exceptions
(``InteractionResponded``, ``NotFound``, ``HTTPException`` built from a fake HTTP response).

The walk (rows R1-R8; G2 proves each edge, included and excluded):
  included edges  instance ``vars()``; every ``__slots__`` slot along the MRO (name-mangled); list / tuple / set /
                  frozenset / collections.deque items; dict and types.MappingProxyType keys and values;
                  (r6, B1) an object's weak references: its ``__weakref__`` slot (``obj.__weakref__`` when not None)
                  and every ``weakref.getweakrefs(obj)`` entry; a weak reference's ``__callback__`` (a function, so
                  its ``__defaults__`` / ``__closure__`` follow) and its own slots (``KeyedRef.key``);
                  functools.partial ``func``, ``args``, ``keywords``; BaseException ``args``, ``__cause__``, ``__context__``,
                  ``__traceback__``; traceback ``tb_frame`` -> that frame's ``f_locals`` and ``tb_next``; a frame
                  reached directly -> its ``f_locals``; function ``__closure__`` cells, ``__defaults__``,
                  ``__kwdefaults__``, ``vars(fn)``; bound method ``__self__`` and ``__func__``; ``weakref.ref``
                  referent; for hub objects (module ``yahir_reusable_bot.*`` or the sketch) every public name in
                  ``dir()`` read with getattr (properties and bound methods).
  excluded edges  module objects; classes / types (class dicts, MRO, ``__subclasses__``); function
                  ``__globals__``; frame ``f_globals``, ``f_builtins``, ``f_back``, ``f_code``; coroutine /
                  generator frames (``cr_frame``, ``cr_await``, ``gi_frame``); asyncio task introspection; ``gc``;
                  the items of C containers that expose neither ``__dict__`` nor ``__slots__`` and are not listed
                  above (``array.array``, ``memoryview``, ``itertools`` objects, ``contextvars.Context``): leaves;
                  (r6) weakref proxies (``weakref.ProxyType`` / ``CallableProxyType``): leaves.
  Containers are read through their base type's own iterator (``list.__iter__``, ``dict.items``), so a container
  subclass's methods never run inside the walk. A discord object is reported and not descended into. The walk FAILS (AssertionError) when it reaches its node
  limit, so an over-large graph never passes as "nothing reached".
"""

from __future__ import annotations

import asyncio
import collections
import collections.abc
import functools
import importlib
import sys
import types
import weakref
from typing import Any, Callable, Iterator

import discord
import pytest
from discord.enums import InteractionResponseType, InteractionType

from yahir_reusable_bot.discord.gateway import build_client
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit
from yahir_reusable_bot.discord.selection import SelectedContext

# ------------------------------------------------------------------ harness (moved verbatim from red-probes/ha1_harness.py)

MARKER = "gx:"
PREFIX = "s:"
OPERATOR = 111
OTHER = 222
MESSAGE_ID = 999
REPLY_ID = 7001  # the ephemeral message a type-4 send_message response creates (r2, R2-02)

HUB_MODULE_PREFIXES = ("yahir_reusable_bot",)
_LEAF = (type(None), bool, int, float, complex, str, bytes, bytearray, range, type, types.ModuleType,
         types.CodeType, types.BuiltinFunctionType, types.CoroutineType, types.GeneratorType,
         types.AsyncGeneratorType, asyncio.Task, asyncio.Future)


# ------------------------------------------------------------------ predicate + walk

def is_discord(obj: object) -> bool:
    """True when some class in type(obj).__mro__ is defined in the discord package (classes themselves are not
    objects that 'reach' anything: the app can import discord; modules likewise)."""
    if isinstance(obj, (type, types.ModuleType)):
        return False
    for cls in type(obj).__mro__:
        mod = getattr(cls, "__module__", "") or ""
        if mod == "discord" or mod.startswith("discord."):
            return True
    return False


def _slot_names(cls: type) -> list[str]:
    out: list[str] = []
    for klass in cls.__mro__:
        slots = klass.__dict__.get("__slots__", ())
        if isinstance(slots, str):
            slots = (slots,)
        for s in slots:
            if s == "__dict__":
                continue
            if s.startswith("__") and not s.endswith("__"):
                s = f"_{klass.__name__.lstrip('_')}{s}"
            out.append(s)
    return out


def edges(obj: object) -> list[tuple[str, object]]:
    if type(obj) in _PROXIES or isinstance(obj, _LEAF) or is_discord(obj):
        return []
    out = _edges(obj)
    # (r6, B1) every weak reference to obj, after its own edges (a slot path is found first)
    out += [(f".getweakrefs()[{n}]", r) for n, r in enumerate(weakref.getweakrefs(obj))]
    return out


_PROXIES = (weakref.ProxyType, weakref.CallableProxyType)


def _edges(obj: object) -> list[tuple[str, object]]:
    out: list[tuple[str, object]] = []
    if isinstance(obj, types.TracebackType):
        out.append((".tb_frame", obj.tb_frame))
        if obj.tb_next is not None:
            out.append((".tb_next", obj.tb_next))
        return out
    if isinstance(obj, types.FrameType):
        return [(f".f_locals[{k}]", v) for k, v in obj.f_locals.items()]
    if isinstance(obj, types.MethodType):
        return [(".__self__", obj.__self__), (".__func__", obj.__func__)]
    if isinstance(obj, types.FunctionType):
        for n, cell in enumerate(obj.__closure__ or ()):
            try:
                out.append((f".__closure__[{n}]", cell.cell_contents))
            except ValueError:
                pass
        if obj.__defaults__:
            out.append((".__defaults__", obj.__defaults__))
        if obj.__kwdefaults__:
            out.append((".__kwdefaults__", obj.__kwdefaults__))
        out += [(f".{k}", v) for k, v in vars(obj).items()]
        return out
    if isinstance(obj, weakref.ref):
        ref = obj()
        out = [(".()", ref)] if ref is not None else []
        # (r6, B1) the callback and a subclass's own slots (KeyedRef.key, WeakMethod's)
        if obj.__callback__ is not None:
            out.append((".__callback__", obj.__callback__))
        for s in _slot_names(type(obj)):
            try:
                out.append((f".{s}", getattr(obj, s)))
            except AttributeError:
                pass
        return out
    if isinstance(obj, functools.partial):
        return [(".func", obj.func), (".args", obj.args), (".keywords", obj.keywords)]
    for base in (list, tuple, set, frozenset, collections.deque):
        if isinstance(obj, base):  # the base type's own iterator: a subclass's __iter__ never runs in the walk
            return [(f"[{n}]", v) for n, v in enumerate(base.__iter__(obj))]
    if isinstance(obj, types.MappingProxyType):
        obj = dict(obj)
    if isinstance(obj, dict):
        pairs = list(dict.items(obj))
        return ([(f"[key {n}]", k) for n, (k, _v) in enumerate(pairs)]
                + [(f"[{k!r}]" if type(k) is str else "[value]", v) for k, v in pairs])
    if isinstance(obj, BaseException):
        out += [(".args", obj.args), (".__cause__", obj.__cause__), (".__context__", obj.__context__),
                (".__traceback__", obj.__traceback__)]
    d = getattr(obj, "__dict__", None)
    if isinstance(d, dict):
        out += [(f".{k}", v) for k, v in d.items()]
    for s in _slot_names(type(obj)):
        try:
            out.append((f".{s}", getattr(obj, s)))
        except AttributeError:
            pass
    mod = getattr(type(obj), "__module__", "") or ""
    if mod.startswith(HUB_MODULE_PREFIXES):
        for name in dir(obj):
            if name.startswith("_"):
                continue
            try:
                out.append((f".{name}", getattr(obj, name)))
            except Exception:  # noqa: BLE001 - a property that raises reaches nothing
                pass
    return out


def walk(roots: list[tuple[str, object]], limit: int = 50000) -> list[str]:
    """Every (shortest, breadth-first) path from roots to a discord object along the included edges ([] = nothing
    reached). Raises AssertionError when the walk reaches ``limit`` nodes (never a silent partial answer)."""
    seen: set[int] = set()
    keep: list[object] = []
    hits: list[str] = []
    queue = collections.deque(roots)
    while queue:
        path, obj = queue.popleft()
        if id(obj) in seen:
            continue
        seen.add(id(obj))
        keep.append(obj)
        if len(keep) > limit:
            raise AssertionError(f"walk: node limit {limit} reached; the graph was not fully walked")
        if is_discord(obj):
            hits.append(f"{path} -> {type(obj).__name__}")
            continue
        queue.extend((path + name, child) for name, child in edges(obj))
    return sorted(hits)


def tb_roots(exc: BaseException, label: str = "e") -> list[tuple[str, object]]:
    """The traceback channel only: f_locals of every frame along exc.__traceback__ (tb_next chain)."""
    roots: list[tuple[str, object]] = []
    tb, n = exc.__traceback__, 0
    while tb is not None:
        code = tb.tb_frame.f_code.co_name
        roots += [(f"{label}.__traceback__[{n}:{code}].f_locals[{k}]", v) for k, v in tb.tb_frame.f_locals.items()]
        tb, n = tb.tb_next, n + 1
    return roots


# ------------------------------------------------------------------ fakes on real discord.py classes

class _HttpResp:
    """The two fields discord.HTTPException reads from an aiohttp response."""

    def __init__(self, status: int, reason: str) -> None:
        self.status = status
        self.reason = reason


def deleted_message_error() -> discord.NotFound:
    return discord.NotFound(_HttpResp(404, "Not Found"), {"code": 10008, "message": "Unknown Message"})


def unknown_webhook_error() -> discord.NotFound:
    return discord.NotFound(_HttpResp(404, "Not Found"), {"code": 10015, "message": "Unknown Webhook"})


def server_error() -> discord.HTTPException:
    return discord.HTTPException(_HttpResp(500, "Internal Server Error"), {"code": 0, "message": "synthetic failure"})


def _blank(cls: type) -> Any:
    return cls.__new__(cls)


class FakeResponse(discord.InteractionResponse):
    """discord.InteractionResponse with the HTTP replaced: records each call, raises the REAL
    InteractionResponded on a second response, raises ``fail`` when set, files a bound view like discord.py."""

    def __init__(self, parent: "FakeInteraction", store: Any, fail: BaseException | None) -> None:
        super().__init__(parent)  # type: ignore[arg-type]
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.fail = fail
        self._store = store

    async def edit_message(self, **kw: Any) -> Any:  # type: ignore[override]
        self.calls.append(("edit_message", kw))
        if self._response_type:
            raise discord.InteractionResponded(self._parent)
        if self.fail is not None:
            raise self.fail
        self._response_type = InteractionResponseType.message_update
        self._parent._original_id = self._parent.message.id  # @original = the tapped card
        bound = kw.get("view")
        if bound and not bound.is_finished() and bound.is_dispatchable():
            self._store(bound, self._parent.message.id)
        return _blank(discord.InteractionCallbackResponse)

    async def send_message(self, content: Any = None, **kw: Any) -> Any:  # type: ignore[override]
        self.calls.append(("send_message", {"content": content, **kw}))
        if self._response_type:
            raise discord.InteractionResponded(self._parent)
        if self.fail is not None:
            raise self.fail
        self._response_type = InteractionResponseType.channel_message
        self._parent._original_id = REPLY_ID  # @original = the NEW ephemeral message (discord.py 2.7.1)
        return _blank(discord.InteractionCallbackResponse)


class FakeWebhook(discord.Webhook):
    def __init__(self, fail: BaseException | None = None) -> None:  # no super().__init__: no session, no token
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.fail = fail

    async def send(self, content: Any = None, **kw: Any) -> Any:  # type: ignore[override]
        self.calls.append(("followup.send", {"content": content, **kw}))
        if self.fail is not None:
            raise self.fail
        return _blank(discord.WebhookMessage)


def _message(custom_id: str, message_id: int) -> Any:
    row = discord.components.ActionRow(
        {"type": 1, "components": [{"type": 2, "style": 1, "label": "x", "custom_id": custom_id}]}
    )
    return types.SimpleNamespace(id=message_id, components=[row], flags=types.SimpleNamespace(components_v2=False))


class FakeInteraction(discord.Interaction):
    """A component interaction (real discord.Interaction subclass, built without its ctor)."""

    def __init__(self, store: Any, *, custom_id: str, user_id: int = OPERATOR, bot: bool = False,
                 message_id: int = MESSAGE_ID, fail: BaseException | None = None,
                 fail_original: BaseException | None = None,
                 fail_followup: BaseException | None = None) -> None:
        self.id = 1
        self.type = InteractionType.component
        self.user = types.SimpleNamespace(id=user_id, bot=bot)  # type: ignore[assignment]
        self.data = {"custom_id": custom_id, "component_type": 2}  # type: ignore[assignment]
        self.message = _message(custom_id, message_id)
        self._cs_response = FakeResponse(self, store, fail)
        self._cs_followup = FakeWebhook(fail_followup)
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.fail_original = fail_original
        self._store_fn = store
        self._original_id = message_id

    async def edit_original_response(self, **kw: Any) -> Any:  # type: ignore[override]
        """PATCH .../messages/@original: the message of the interaction's one response (discord.py 2.7.1
        webhook/async_.py:484-529); a bound view is filed under THAT message's id (interactions.py:612-618)."""
        self.calls.append(("edit_original_response", kw))
        if not self.response.is_done():
            raise unknown_webhook_error()
        if self.fail_original is not None:
            raise self.fail_original
        bound = kw.get("view")
        if bound and not bound.is_finished() and bound.is_dispatchable():
            self._store_fn(bound, self._original_id)
        return _blank(discord.InteractionMessage)


def custom_id(i: int) -> str:
    return f"{MARKER}{PREFIX}{i}"


async def drain() -> None:
    for _ in range(60):
        await asyncio.sleep(0)


# ------------------------------------------------------------------ the module under test (imported per row)

SLOTS_MODULE = "yahir_reusable_bot.discord.slots"


def _slots() -> Any:
    """The new module, imported inside the row's body; a missing module fails the row by assertion (T-6620)."""
    try:
        return importlib.import_module(SLOTS_MODULE)
    except ModuleNotFoundError as exc:
        missing = f"ModuleNotFoundError: {exc}"
    pytest.fail(missing)


# ============================================================ rows

COUNT = 9
EMBED = {"title": "card", "description": "synthetic"}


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
        marker=MARKER,
        operator_id=OPERATOR,
        selection=SelectedContext(None),
        contributors=[sk.slot_contributor(marker=MARKER, prefix=PREFIX, count=count, labels=labels, on_tap=on_tap)],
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


async def _tap(client: Any, slot: int = 1, **kw: Any) -> FakeInteraction:
    store = client._connection._view_store
    inter = FakeInteraction(client._connection.store_view, custom_id=custom_id(slot), **kw)
    store.dispatch_view(2, custom_id(slot), inter)
    await drain()
    return inter


CASES = [
    "ack-responded", "ack-deleted", "ack-http",
    "finish_after_ack-deleted", "finish_after_ack-http",
    "finish_first-deleted", "finish_first-http", "finish_view-refused",
    "reply_before-http", "reply_after-http", "finish_after_reply-refused",
    # r9 (F5): v2's _bindable refusing at S7 / S8 / S9; NotFound on both reply calls; four _plain refusals
    "ack-bindrefused", "finish_after_ack-bindrefused", "finish_first-bindrefused",
    "reply_before-deleted", "reply_after-deleted",
    "ack_disabled-refused", "ack_embedkey-refused", "ack_embedvalue-refused", "ack_embeddepth-refused",
]
OP_NAME = {"ack": "ack", "finish_after_ack": "finish", "finish_first": "finish", "finish_view": "finish",
           "reply_before": "reply_ephemeral", "reply_after": "reply_ephemeral", "finish_after_reply": "finish",
           "ack_disabled": "ack", "ack_embedkey": "ack", "ack_embedvalue": "ack", "ack_embeddepth": "ack"}
_EMBED_RULE = ("TapContext.ack: embed must hold str keys and dict, list, str, int, float, bool or None values only; "
               "nothing was sent.")
REFUSED = {"finish_view": 'TapContext.finish: view must be "clone" or None',
           "finish_after_reply": "TapContext.finish: the tap's response was an ephemeral reply",
           "ack_disabled": "TapContext.ack: disabled must be a bool; nothing was sent.",
           "ack_embedkey": _EMBED_RULE, "ack_embedvalue": _EMBED_RULE, "ack_embeddepth": _EMBED_RULE}
# the Discord calls made BEFORE the failing op (r9): a refused op adds none
BEFORE = {"finish_after_ack": ["edit_message"], "reply_after": ["edit_message"], "finish_after_reply": ["send_message"]}
LAST: dict[str, Any] = {}


def _deep(n: int) -> Any:
    tree: Any = "x"
    for _ in range(n):
        tree = {"k": tree}
    return tree


ARGS = {"ack_disabled": {"embed": EMBED, "content": "x", "disabled": 1},
        "ack_embedkey": {"embed": {1: "x"}, "content": "x", "disabled": True},
        "ack_embedvalue": {"embed": {"title": b"card"}, "content": "x", "disabled": True},
        "ack_embeddepth": {"embed": _deep(33), "content": "x", "disabled": True}}


def _fail_kw(op: str, failure: str) -> dict[str, Any]:
    make = {"deleted": deleted_message_error, "http": server_error}.get(failure)
    if make is None:
        return {}
    if op == "finish_after_ack":
        return {"fail_original": make()}  # edit_original_response fails (message deleted / server error)
    if op == "reply_after":
        return {"fail_followup": make()}  # followup.send fails
    return {"fail": make()}  # the interaction's one response.* call fails


def _caught_tap_error(case: str) -> BaseException:
    """One operator tap whose step under test fails. ``case`` = ``<op>-<failure>``: op ack (second ack after a first
    one = the REAL InteractionResponded, or the first ack failing), finish_after_ack (ack, then finish's
    edit_original_response fails), finish_first (finish as the first response fails), finish_view (finish with a view
    other than "clone"/None: refused, nothing sent), reply_before (send_message fails), reply_after (ack, then
    followup.send fails), finish_after_reply (reply_ephemeral, then finish: refused, nothing sent); failure deleted = REAL NotFound 10008, http = REAL HTTPException 500."""
    sk = _slots()
    op, failure = case.split("-")
    caught: list[BaseException] = []
    binds = {"n": 0, "refuse": 2 if op == "finish_after_ack" else 1}
    real_bindable = sk._bindable

    def refusing_bindable(view: Any, owner: Any) -> Any:  # r9: v2's _bindable refusing the Nth bind (S7 / S8 / S9)
        binds["n"] += 1
        if binds["n"] == binds["refuse"]:
            raise TypeError("a panel bind takes only a PanelCloneView owned by this exact PanelKit")
        return real_bindable(view, owner)

    async def on_tap(tap: Any, i: int) -> None:
        if failure == "responded" or op in ("finish_after_ack", "reply_after"):
            await tap.ack(embed=EMBED, content="first", disabled=True)
        if op == "finish_after_reply":
            await tap.reply_ephemeral("noted")
        try:
            if op in ARGS:
                await tap.ack(**ARGS[op])
            elif op == "ack":
                await tap.ack(embed=EMBED, content="second", disabled=True)
            elif op == "finish_view":
                await tap.finish(embed=EMBED, content="done", view="other")
            elif op.startswith("finish"):
                await tap.finish(embed=EMBED, content="done", view="clone")
            else:
                await tap.reply_ephemeral("noted")
        except Exception as e:  # noqa: BLE001 - the app's view of a failure
            caught.append(e)

    async def main() -> Any:
        _kit_, client = await _armed(sk, on_tap)
        return await _tap(client, **_fail_kw(op, failure))

    if failure == "bindrefused":
        sk._bindable = refusing_bindable
    try:
        inter = asyncio.run(main())
    finally:
        sk._bindable = real_bindable
    LAST["sent"] = [n for n, _kw in inter.response.calls + inter.calls + inter._cs_followup.calls]
    assert len(caught) == 1, f"the failing {OP_NAME[op]} raised nothing (caught={len(caught)})"
    return caught[0]


# ============================================================ R1-R8: the reach channels (walkers)

def test_r1_return_values() -> None:
    sk = _slots()
    got: dict[str, Any] = {}

    async def on_tap(tap: Any, i: int) -> None:
        got["ack"] = await tap.ack(embed=EMBED, content="answering", disabled=True)
        got["reply_ephemeral"] = await tap.reply_ephemeral("noted")
        got["finish"] = await tap.finish(embed=EMBED, content="done", view="clone")

    async def main() -> None:
        _k, client = await _armed(sk, on_tap)
        await _tap(client)

    asyncio.run(main())
    hits = walk([(f"{k}()", v) for k, v in got.items()])
    assert hits == [], f"R1: a discord object reached app code through a return value: {hits}"
    assert sorted(got) == ["ack", "finish", "reply_ephemeral"] and all(v is None for v in got.values()), (
        f"R1: a tap method returned something other than None: {sorted(k for k, v in got.items() if v is not None)}"
    )


@pytest.mark.parametrize("case", CASES)
def test_r2_exception_args_and_attributes(case: str) -> None:
    e = _caught_tap_error(case)
    hits = walk([("e.args", e.args)] + [(f"e.{k}", v) for k, v in vars(e).items()])
    assert hits == [], f"R2: a discord object reached app code through the exception's args or attributes: {hits}"
    assert type(e).__name__ == "TapError" and len(e.args) == 1 and isinstance(e.args[0], str) and vars(e) == {}, (
        f"R2: the failure is not one text-only TapError: {type(e).__name__} args={[type(a).__name__ for a in e.args]}"
    )


@pytest.mark.parametrize("case", CASES)
def test_r3_exception_context(case: str) -> None:
    e = _caught_tap_error(case)
    hits = walk([("e.__context__", e.__context__)])
    assert hits == [], f"R3: a discord object reached app code through __context__: {hits}"
    assert e.__context__ is None and e.__suppress_context__ is True, (
        f"R3: __context__ is {type(e.__context__).__name__}, __suppress_context__ is {e.__suppress_context__}"
    )


@pytest.mark.parametrize("case", CASES)
def test_r4_exception_cause(case: str) -> None:
    e = _caught_tap_error(case)
    hits = walk([("e.__cause__", e.__cause__)])
    assert hits == [], f"R4: a discord object reached app code through __cause__: {hits}"
    assert e.__cause__ is None and e.__suppress_context__ is True, (
        f"R4: __cause__ is {type(e.__cause__).__name__}, __suppress_context__ is {e.__suppress_context__}"
    )


@pytest.mark.parametrize("case", CASES)
def test_r5_traceback_frames(case: str) -> None:
    e = _caught_tap_error(case)
    roots = tb_roots(e)
    assert roots, "R5: the caught exception has no traceback frames to walk"
    hits = walk(roots)
    assert hits == [], f"R5: a discord object reached app code through the traceback frames' f_locals: {hits}"


def test_r6_tap_attributes_and_on_tap_args() -> None:
    sk = _slots()
    seen: dict[str, Any] = {"labels": []}

    def labels(*args: Any, **kwargs: Any) -> list[Any]:
        # r6 (Q1): labels' arguments are a channel entry too, walked at each call (the tap's ack renders its clone)
        seen["labels"].append(walk([("labels.args", args), ("labels.kwargs", kwargs)]))
        return _labels_default(None)

    async def on_tap(tap: Any, i: int) -> None:
        seen["hits"] = walk([("on_tap.args", (tap, i))])  # walked while the tap is open
        seen["public"] = sorted(n for n in dir(tap) if not n.startswith("_"))
        seen["vars"] = getattr(tap, "__dict__", None)
        await tap.ack(embed=EMBED, content="r6", disabled=True)

    async def main() -> None:
        _k, client = await _armed(sk, on_tap, labels=labels)
        await _tap(client)

    asyncio.run(main())
    assert "hits" in seen, "R6: on_tap never ran"
    assert seen["hits"] == [], (
        f"R6: a discord object reached app code through the TapContext or on_tap's arguments: {seen['hits']}"
    )
    assert seen["public"] == ["ack", "finish", "message_id", "reply_ephemeral", "user_id"] and seen["vars"] is None, (
        f"R6: TapContext's public surface is {seen['public']}, vars={seen['vars']!r}"
    )
    assert seen["labels"], "R6: labels never ran on the tap's ack"
    via_labels = sorted({p for hits in seen["labels"] for p in hits})
    assert via_labels == [], f"R6: a discord object reached app code through labels' arguments: {via_labels}"


class _AppLog:
    """r9 (sweep): an app-configured log processor that records its exception and raises it."""

    def __init__(self, stored: list[BaseException]) -> None:
        self.stored = stored

    def warning(self, event: str, **kw: Any) -> None:
        try:
            raise RuntimeError(f"synthetic: the app's log processor failed on {event!r}")
        except RuntimeError as e:
            self.stored.append(e)
            raise


@pytest.mark.parametrize("param", ["on-tap-raises", "log-raises"])
def test_r7_exception_leaving_on_tap(param: str) -> None:
    """An Exception that leaves on_tap stops in _run_tap; log-raises (r9, sweep): _run_tap's log call then raises
    (an app-configured processor that records its exception), and that exception stops in _run_tap too."""
    sk = _slots()
    stored: list[BaseException] = []
    logged: list[BaseException] = []

    async def on_tap(tap: Any, i: int) -> None:
        try:
            raise ValueError("synthetic app failure")
        except ValueError as e:
            stored.append(e)
            raise

    async def main() -> None:
        _k, client = await _armed(sk, on_tap)
        await _tap(client)

    real_log = sk._log
    if param == "log-raises":
        sk._log = _AppLog(logged)
    try:
        asyncio.run(main())
    finally:
        sk._log = real_log
    assert stored, "R7: on_tap never ran"
    hits = walk(tb_roots(stored[0]))
    assert hits == [], (
        f"R7: a discord object reached app code through the traceback of an exception that left on_tap: {hits}"
    )
    if param == "log-raises":
        assert logged, "R7: _run_tap did not log the exception that left on_tap"
        via_log = walk(tb_roots(logged[0]))
        assert via_log == [], (
            f"R7: a discord object reached app code through the traceback of the exception _run_tap's log raised: {via_log}"
        )


def test_r8_exception_raised_by_labels() -> None:
    sk = _slots()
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
    hits = walk(tb_roots(stored[0]))
    assert hits == [], (
        f"R8: a discord object reached app code through the traceback of an exception raised by labels: {hits}"
    )
    assert texts and "labels raised; no slot was rendered" in texts[0], f"R8: the ack's failure text is not the labels rule: {texts}"


class _AppErr(Exception):
    """An app's own exception class (synthetic)."""


R9_PARAMS = ["embed-mapping", "content-str-subclass", "reply-str-subclass", "labels-list-subclass",
             "exception-str-raises", "describe-int-over-limit", "name-str-subclass"]


@pytest.mark.parametrize("param", R9_PARAMS)
def test_r9_app_object_methods_on_the_tap_path(param: str) -> None:
    """App-supplied objects whose methods record their exception and re-raise it. Whatever hub frame calls such a
    method must hold no discord object (walk the recorded exception's traceback frames), no non-exact value may reach
    the discord.py call, the failure app code sees is exactly TapError, and _describe never runs an app __str__."""
    sk = _slots()
    recorded: list[BaseException] = []
    str_calls: list[str] = []
    caught: list[BaseException] = []

    class AppErrStr(_AppErr):
        def __str__(self) -> str:
            str_calls.append("__str__")
            raise ValueError("synthetic: the app exception's __str__ raises")

    name_ran: list[str] = []

    class AppName(str):
        """(r11, plant A) an app exception class's ``__name__``: each method records the exception it raises."""

        def _ran(self, what: str) -> Any:
            name_ran.append(what)
            try:
                raise ValueError(f"synthetic: the class name's {what} raises")
            except ValueError as e:
                recorded.append(e)
                raise

        def __format__(self, spec: str) -> str:
            return self._ran("__format__")

        def __getitem__(self, key: Any) -> Any:
            return self._ran("__getitem__")

        def __str__(self) -> str:
            return self._ran("__str__")

        def __repr__(self) -> str:
            return self._ran("__repr__")

    class AppNamedErr(_AppErr):
        pass

    AppNamedErr.__name__ = AppName("AppNamedErr")  # type keeps the str subclass object as the class name

    def boom(cls: type = _AppErr) -> Any:
        try:
            raise cls("synthetic app method failure")
        except _AppErr as e:
            recorded.append(e)
            raise

    class AppMapping(collections.abc.Mapping):
        def __init__(self, err: type) -> None:
            self.err = err

        def __getitem__(self, key: Any) -> Any:
            return boom(self.err)

        def __iter__(self) -> Any:
            return boom(self.err)

        def __len__(self) -> int:
            return 1

    class AppStr(str):
        def __str__(self) -> str:
            return boom()

    class AppList(list):
        def __iter__(self) -> Any:
            return boom()

    def labels(selection: Any) -> Any:
        if param == "labels-list-subclass":
            return AppList([None] * COUNT)
        return _labels_default(selection)

    async def on_tap(tap: Any, i: int) -> None:
        try:
            if param == "embed-mapping":
                await tap.ack(embed=AppMapping(_AppErr), content="x", disabled=True)
            elif param == "content-str-subclass":
                await tap.ack(embed=None, content=AppStr("x"), disabled=True)
            elif param == "reply-str-subclass":
                await tap.reply_ephemeral(AppStr("x"))
            elif param in ("labels-list-subclass", "describe-int-over-limit", "name-str-subclass"):
                await tap.ack(embed=None, content="x", disabled=True)
            else:
                await tap.ack(embed=AppMapping(AppErrStr), content="x", disabled=True)
        except BaseException as e:  # noqa: BLE001 - the app's view of a failure
            caught.append(e)

    async def main() -> Any:
        _k, client = await _armed(sk, on_tap, labels=labels)
        if param == "describe-int-over-limit":  # r9 (F1): the ack's Discord call fails with an int arg over the limit
            return await _tap(client, fail=LookupError(10**5000))
        if param == "name-str-subclass":  # r11 (plant A): the ack's Discord call fails with the app's named class
            return await _tap(client, fail=AppNamedErr("synthetic app method failure"))
        return await _tap(client)

    inter = asyncio.run(main())
    hits = sorted({x for e in recorded for x in walk(tb_roots(e))})
    if param == "name-str-subclass":  # r11 (plant A): the failure text copies the class name, runs none of its methods
        assert name_ran == [] and hits == [], (
            f"R9: building the failure text ran a method of the app's class name: {name_ran}; walker: {hits}"
        )
        assert [str(e) for e in caught] == ["TapContext.ack failed: AppNamedErr: synthetic app method failure"], (
            f"R9: the ack's failure is not the copied class name's text: {[str(e)[:120] for e in caught]}"
        )
    assert hits == [], (
        "R9: a discord object reached app code through the traceback of an exception raised by an app object's "
        f"method: {hits}"
    )
    handed = [(name, kw.get("content"), kw.get("embed"))
              for name, kw in inter.response.calls + inter.calls + inter._cs_followup.calls]
    odd = [(n, type(c).__name__, type(m).__name__) for n, c, m in handed
           if not (type(c) is str or c is None) or not (type(m) is discord.Embed or m is None)]
    assert odd == [], f"R9: a non-exact value reached the discord.py call: {odd}"
    assert caught and all(type(e) is sk.TapError for e in caught), (
        f"R9: the failure app code caught is not exactly TapError: {[type(e).__name__ for e in caught]}"
    )
    if param == "exception-str-raises":
        str_calls.clear()
        try:
            text: Any = sk._describe("ack", AppErrStr("synthetic"))
        except Exception as x:  # noqa: BLE001
            text = x
        assert type(text) is str and str_calls == [], (
            f"R9: _describe ran an app exception's __str__ or raised: {type(text).__name__}, calls={str_calls}"
        )
    if param == "describe-int-over-limit":
        # r9 (F1): _describe called directly MAY raise (CPython's int-to-str digit limit, 4300 by default); _attempt
        # runs it under its own guard, so the ack's failure is the fixed fallback text
        assert sys.get_int_max_str_digits() > 0, "R9: the int-to-str digit limit is off; the case needs it on"
        try:
            got: Any = sk._describe("ack", LookupError(10**5000))
        except Exception as x:  # noqa: BLE001
            got = x
        assert type(got) is ValueError, f"R9: _describe on an int arg over the limit gave {type(got).__name__}, not ValueError"
        assert [str(e) for e in caught] == ["TapContext.ack failed: LookupError"], (
            f"R9: the ack's failure is not the fallback text: {[str(e) for e in caught]}"
        )


R10_PARAMS = ["registry", "command-names", "labels-map", "emoji-map", "rows-map", "contributor", "self-caught",
              "int-arg-over-limit", "globals-check-raises", "globals-check-records"]


class _NameKey:
    """(r10, C1-01) A globals key whose hash equals ``hash("__name__")`` and whose ``__eq__`` raises, so a lookup of
    ``"__name__"`` in that dict (the hub's frame check) raises. (r11, plant B) With ``rec``, ``__eq__`` also records
    the exception it raises (``globals-check-records``) and (r12, review r2 F1) then the traceback ``sys.exc_info()``
    showed when it was called (None once ``_detach`` has cut the links)."""

    def __init__(self, ran: list[str], rec: list[Any] | None = None) -> None:
        self.ran, self.rec = ran, rec

    def __hash__(self) -> int:
        return hash("__name__")

    def __eq__(self, other: object) -> bool:
        self.ran.append("__eq__")
        seen = sys.exc_info()[2]  # r12: the exception being handled while the hub's walk runs this method
        try:
            raise RuntimeError("synthetic: the frame check's globals lookup raises")
        except RuntimeError as e:
            if self.rec is not None:
                self.rec.extend([e, seen])
            raise


@pytest.mark.parametrize("param", R10_PARAMS)
def test_r10_kit_inputs_on_the_tap_render(param: str) -> None:
    """The kit's OTHER inputs (registry, command_names, labels / emoji / command_rows maps, another contributor) run
    inside v2's build_render_view while a TapContext renders, under hub frames that hold the interaction, the kit and
    the clone. Each is an app object whose method, once on_tap starts, records its exception (and that exception's own
    traceback) and re-raises it (``self-caught``: it catches its own exception and returns normally;
    ``globals-check-raises``, r10: the registry's ``by_name`` is a function whose globals hold a ``_NameKey``, so the
    hub's frame check on its frame raises; ``globals-check-records``, r11: and its ``__eq__`` records what it raises). Walk every recorded object: no discord object. For a raising input, the hub frame directly above the app frame has finished
    by the time ack returns and must hold no discord object either (r2, R2-01: ``_attempt`` -> ``_detach``)."""
    sk = _slots()
    armed = {"on": False}
    recorded: list[Any] = []
    above: list[Any] = []
    caught: list[str] = []
    eq_ran: list[str] = []

    def boom() -> Any:
        try:  # int-arg-over-limit (r9, F1): the registry raises LookupError(10**5000), which _describe cannot format
            raise LookupError(10**5000 if param == "int-arg-over-limit" else "synthetic kit input failure")
        except LookupError as e:
            recorded.extend([e, e.__traceback__])
            above.append(e.__traceback__.tb_frame.f_back)  # the app method's frame; its f_back = the hub caller
            raise

    def hit(name: str) -> bool:
        if armed["on"] and param == "self-caught" and name == "registry":
            try:
                boom()
            except LookupError:
                above.clear()  # nothing left the app frame: no hub frame above it has finished
            return False
        return armed["on"] and (param == name or (param == "int-arg-over-limit" and name == "registry"))

    class AppRegistry:
        @property
        def by_name(self) -> Any:
            if hit("registry"):
                boom()
            return {"go": "go"}

    def by_name_src(self: Any) -> Any:
        if hit("globals-check-raises") or hit("globals-check-records"):
            boom()
        return {"go": "go"}

    app_globals: dict[Any, Any] = {}  # no "__name__": the key below is the only one with its hash
    by_name_fn = types.FunctionType(by_name_src.__code__, app_globals, "by_name", None, by_name_src.__closure__)
    app_globals[_NameKey(eq_ran, recorded if param == "globals-check-records" else None)] = None  # set after the
    # function is made (making it reads "__name__")

    class AppRegistryGlobals:
        by_name = property(by_name_fn)

    class AppNames:
        def __iter__(self) -> Any:
            if hit("command-names"):
                boom()
            return iter(["go"])

    class AppMap:
        def __init__(self, name: str, value: Any) -> None:
            self.name, self.value = name, value

        def __getitem__(self, key: Any) -> Any:
            if hit(self.name):
                boom()
            return self.value

        def get(self, key: Any, default: Any = None) -> Any:
            if hit(self.name):
                boom()
            return None

        def __len__(self) -> int:
            return 1

    def other_contributor(selection: Any) -> list[Any]:
        if hit("contributor"):
            boom()
        return []

    async def on_tap(tap: Any, i: int) -> None:
        armed["on"] = True
        try:
            await tap.ack(embed=EMBED, content="answering", disabled=True)
        except Exception as e:  # noqa: BLE001
            caught.append(f"{type(e).__name__}: {e}")
        armed["on"] = False

    async def main() -> None:
        kit = PanelKit(
            registry=AppRegistryGlobals() if param.startswith("globals-check-") else AppRegistry(),
            command_names=AppNames(), marker=MARKER, operator_id=OPERATOR,  # type: ignore[arg-type]
            selection=SelectedContext(None),
            contributors=[sk.slot_contributor(marker=MARKER, prefix=PREFIX, count=COUNT, labels=_labels_default,
                                              on_tap=on_tap), other_contributor],
            render=lambda reply, arg: discord.Embed(), dispatch=_never,
            labels=AppMap("labels-map", "Go"), emoji=AppMap("emoji-map", None), command_rows=AppMap("rows-map", 2),  # type: ignore[arg-type]
        )
        client = build_client(on_message=_noop, view=kit)
        await client.setup_hook()
        await _tap(client)

    asyncio.run(main())
    assert recorded, f"R10: the {param} input never ran on the tap render"
    want = {"self-caught": [], "int-arg-over-limit": ["TapError: TapContext.ack failed: LookupError"]}.get(
        param, ["TapError: TapContext.ack failed: LookupError: synthetic kit input failure"])
    assert caught == want, f"R10: the ack's failure is {[c[:120] for c in caught]}, not {want}"
    hits = walk([(f"recorded[{n}]", v) for n, v in enumerate(recorded)])
    assert hits == [], f"R10: a discord object reached app code through an exception a kit input recorded: {hits}"
    back = [(f"{f.f_code.co_name}.f_back[{f.f_back.f_code.co_name}]", f.f_back) for f in above if f.f_back is not None]
    held = walk(back)
    assert held == [], f"R10: a finished hub frame above the app frame still holds a discord object: {held}"
    if param.startswith("globals-check-"):  # r10 (C1-01): the case reached the frame check that raises
        assert eq_ran, "R10: the hub's frame check never read the app frame's globals"


# ============================================================ H1-H9: the happy path

def test_h1_ack_binds_the_kits_disabled_clone() -> None:
    sk = _slots()
    out: dict[str, Any] = {}

    async def on_tap(tap: Any, i: int) -> None:
        out["index"], out["user"], out["message"] = i, tap.user_id, tap.message_id
        await tap.ack(embed=EMBED, content="answering 1", disabled=True)

    async def main() -> None:
        kit, client = await _armed(sk, on_tap)
        inter = await _tap(client, slot=1)
        out["kit"], out["inter"] = kit, inter
        out["filed"] = client._connection._view_store._synced_message_views.get(MESSAGE_ID)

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
        (custom_id(1), "one", discord.ButtonStyle.primary, True),
        (custom_id(2), "two", discord.ButtonStyle.secondary, True),
    ], "H1: the clone's buttons do not follow labels(selection) with disabled=True"
    assert isinstance(kw.get("embed"), discord.Embed) and kw["embed"].title == "card" and kw.get("content") == "answering 1"
    assert (out["index"], out["user"], out["message"]) == (1, OPERATOR, MESSAGE_ID)


@pytest.mark.parametrize("param", ["after-ack", "after-finish-none"])
def test_h2_finish_after_ack_rebinds_the_ack_clone(param: str) -> None:
    """after-finish-none (r9, F3): ack, finish(view=None), then finish(view="clone") rebinds the ACK's clone (with
    its slot buttons), never the no-slot clone finish(view=None) bound."""
    sk = _slots()
    out: dict[str, Any] = {}

    async def on_tap(tap: Any, i: int) -> None:
        await tap.ack(embed=EMBED, content="answering", disabled=True)
        if param == "after-finish-none":
            await tap.finish(embed=EMBED, content="cleared", view=None)
        await tap.finish(embed=EMBED, content="answered", view="clone")

    async def main() -> None:
        _kit, client = await _armed(sk, on_tap)
        out["first"] = await _tap(client)

    asyncio.run(main())
    first = out["first"]
    ack_view = first.response.calls[0][1]["view"]
    n = 2 if param == "after-finish-none" else 1
    assert [c[0] for c in first.calls] == ["edit_original_response"] * n, f"H2: finish after ack made {first.calls}"
    bound = first.calls[-1][1].get("view")
    assert bound is ack_view, (
        f"H2: finish(view='clone') did not rebind the ack's clone ({param}: it bound one with "
        f"{len(bound.children) if bound is not None else 'no'} item(s), the ack's has {len(ack_view.children)})"
    )


def test_h3_reply_ephemeral_before_and_after_ack() -> None:
    sk = _slots()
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


@pytest.mark.parametrize("case", CASES)
def test_h4_failures_become_one_text_only_tap_error(case: str) -> None:
    e = _caught_tap_error(case)
    op, failure = case.split("-")
    name = OP_NAME[op]
    assert type(e) is _slots().TapError, f"H4: {name} raised {type(e).__name__}, not the hub's TapError"
    want = {"responded": "InteractionResponded", "deleted": "NotFound", "http": "HTTPException",
            "bindrefused": "TypeError"}.get(failure)
    prefix = f"TapContext.{name} failed: {want}" if want else REFUSED[op]
    assert e.args[0].startswith(prefix), f"H4: unexpected text {e.args[0]!r}"
    if failure in ("refused", "bindrefused"):  # r9 (F5): a refused op makes no Discord call
        assert LAST["sent"] == BEFORE.get(op, []), f"H4: the refused {name} ({case}) made a Discord call: {LAST['sent']}"


H5_SHAPES = {
    "ok": None,
    "wrong-length": ([("one", False)], "labels must return a list of 9 entries"),
    "not-a-list": ({n: None for n in range(COUNT)}, "labels must return a list of 9 entries"),
    "entry-not-tuple": ([["one", True]] + [None] * (COUNT - 1), "each labels entry is (label: str, primary: bool) or None"),
    "primary-not-bool": ([("one", 1)] + [None] * (COUNT - 1), "each labels entry is (label: str, primary: bool) or None"),
    "empty-label": ([("  ", True)] + [None] * (COUNT - 1), "a slot label is 1..80 characters"),
    "label-over-80": ([("x" * 81, True)] + [None] * (COUNT - 1), "a slot label is 1..80 characters"),
}


@pytest.mark.parametrize("shape", list(H5_SHAPES))
def test_h5_labels_shape(shape: str) -> None:
    sk = _slots()
    out: dict[str, Any] = {"errors": []}
    spec = H5_SHAPES[shape]

    def labels(selection: Any) -> Any:
        if spec is None:
            return [("one", False), None, ("three", True)] + [None] * (COUNT - 3)
        return spec[0]

    async def on_tap(tap: Any, i: int) -> None:
        try:
            await tap.ack(embed=EMBED, content="x", disabled=False)
        except Exception as e:  # noqa: BLE001
            out["errors"].append(str(e))

    async def main() -> None:
        _kit, client = await _armed(sk, on_tap, labels=labels)
        out["inter"] = await _tap(client)

    asyncio.run(main())
    calls = out["inter"].response.calls
    if spec is None:
        bound = calls[0][1]["view"]
        ids = [c.custom_id for c in bound.children]
        assert ids == [custom_id(1), custom_id(3)], f"H5: a None slot rendered a button: ids={ids}"
        assert [c.style for c in bound.children] == [discord.ButtonStyle.secondary, discord.ButtonStyle.primary]
        assert [c.row for c in bound.children] == [0, 0]
        return
    assert calls == [] and len(out["errors"]) == 1 and spec[1] in out["errors"][0], (
        f"H5: the labels result {shape} was not refused by its rule before any edit: "
        f"calls={[c[0] for c in calls]} errors={out['errors']}"
    )


H10_CASES = {
    "marker-empty": ({"marker": ""}, ValueError, "marker must be a non-blank str"),
    "marker-blank": ({"marker": "  "}, ValueError, "marker must be a non-blank str"),
    "prefix-empty": ({"prefix": ""}, ValueError, "prefix must be a non-blank str"),
    "count-0": ({"count": 0}, ValueError, "count must be an int in 1..25"),
    "count-26": ({"count": 26}, ValueError, "count must be an int in 1..25"),
    "count-bool": ({"count": True}, ValueError, "count must be an int in 1..25"),
    "custom-id-over-100": ({"marker": "m" * 98}, ValueError, "custom id is over 100 characters"),
    "labels-not-callable": ({"labels": [None] * COUNT}, TypeError, "labels must be callable"),
    "on-tap-sync": ({"on_tap": lambda tap, i: None}, TypeError, "on_tap must be an async def"),
}


@pytest.mark.parametrize("case", list(H10_CASES))
def test_h10_slot_contributor_refuses_bad_arguments(case: str) -> None:
    sk = _slots()
    change, want, rule = H10_CASES[case]
    args: dict[str, Any] = {"marker": MARKER, "prefix": PREFIX, "count": COUNT, "labels": _labels_default,
                            "on_tap": _never, **change}
    try:
        sk.slot_contributor(**args)
    except Exception as e:  # noqa: BLE001
        assert type(e) is want and rule in str(e), f"H10: {case} raised {type(e).__name__}: {e}, not {want.__name__}"
        return
    raise AssertionError(f"H10: slot_contributor accepted {case}")


def test_h11_finish_after_an_ephemeral_reply_is_refused() -> None:
    """After a reply-only response, @original is the ephemeral reply: finish must not edit it (nor file the clone
    under its id); it raises the refusal TapError and sends nothing (r2, R2-02)."""
    sk = _slots()
    errors: list[str] = []

    async def on_tap(tap: Any, i: int) -> None:
        await tap.reply_ephemeral("noted")
        try:
            await tap.finish(embed=EMBED, content="done", view="clone")
        except Exception as e:  # noqa: BLE001
            errors.append(f"{type(e).__name__}: {e}")

    async def main() -> tuple[Any, Any]:
        _kit, client = await _armed(sk, on_tap)
        inter = await _tap(client)
        return inter, client._connection._view_store._synced_message_views.get(REPLY_ID)

    inter, filed = asyncio.run(main())
    assert inter.calls == [] and filed is None, (
        f"H11: finish after an ephemeral reply edited @original (message {REPLY_ID}): "
        f"calls={[c[0] for c in inter.calls]} filed={type(filed).__name__}"
    )
    assert errors == ["TapError: TapContext.finish: the tap's response was an ephemeral reply; finish edits only "
                      "after ack; nothing was sent."], f"H11: {errors}"


H12_PARAMS = ["first", "after-ack", "other-items"]


@pytest.mark.parametrize("param", H12_PARAMS)
def test_h12_finish_none_removes_the_slot_buttons(param: str) -> None:
    """finish(view=None) removes the card's slot buttons (consumer D-50 (2), I7; r3, R3-01): its one Discord call
    binds, through _bindable, a clone of the kit rendered in the "none" mode (the slot contributor returns no item,
    labels is not called). first = the stale-card path (no ack: response.edit_message); after-ack =
    edit_original_response; other-items = a kit with one more contributor: its item stays, disabled."""
    sk = _slots()
    calls = {"labels": 0}

    def labels(selection: Any) -> Any:
        calls["labels"] += 1
        return _labels_default(selection)

    async def on_tap(tap: Any, i: int) -> None:
        if param == "after-ack":
            await tap.ack(embed=EMBED, content="answering", disabled=False)
        calls["labels"] = 0
        await tap.finish(embed=None, content="card from before a restart", view=None)

    def other(selection: Any) -> list[Any]:
        return [discord.ui.Button(label="o", custom_id=f"{MARKER}o:1", row=4)]

    async def main() -> tuple[Any, Any, PanelKit]:
        kit = _kit(sk, on_tap, labels=labels)
        if param == "other-items":
            kit = PanelKit(registry=types.SimpleNamespace(by_name={}), command_names=(), marker=MARKER,
                           operator_id=OPERATOR, selection=SelectedContext(None),
                           contributors=[sk.slot_contributor(marker=MARKER, prefix=PREFIX, count=COUNT,
                                                             labels=labels, on_tap=on_tap), other],
                           render=lambda reply, arg: discord.Embed(), dispatch=_never, labels={}, command_rows={})
        client = build_client(on_message=_noop, view=kit)
        await client.setup_hook()
        inter = await _tap(client)
        return inter, client._connection._view_store._synced_message_views.get(MESSAGE_ID), kit

    inter, filed, kit = asyncio.run(main())
    made = inter.calls if param == "after-ack" else inter.response.calls[-1:]
    name = "edit_original_response" if param == "after-ack" else "edit_message"
    assert [c[0] for c in made] == [name], f"H12: finish(view=None) made {[c[0] for c in made]}, not one {name}"
    kw = made[0][1]
    assert "view" in kw and kw["view"] is not None, (
        f"H12: finish(view=None) sent no view, so the card keeps its slot buttons ({param})"
    )
    bound = kw["view"]
    slots = [c.custom_id for c in bound.children if str(c.custom_id).startswith(MARKER + PREFIX)]
    assert slots == [], f"H12: finish(view=None) bound slot buttons ({param}): {slots}"
    assert type(bound) is PanelCloneView and bound._owner is kit, f"H12: not the kit's own clone: {type(bound).__name__}"
    assert calls["labels"] == 0, "H12: finish(view=None) called labels"
    if param == "other-items":
        assert [(c.custom_id, c.disabled) for c in bound.children] == [(f"{MARKER}o:1", True)], (
            f"H12: other items: {[(c.custom_id, c.disabled) for c in bound.children]}"
        )
        assert filed is bound, "H12: the clone with the kit's other item was not filed through store_view"
    else:
        assert bound.to_components() == [], f"H12: components sent: {bound.to_components()}"
        ack_clone = inter.response.calls[0][1]["view"] if param == "after-ack" else None
        assert filed is ack_clone, f"H12: finish(view=None) filed {type(filed).__name__} for the card"


def test_h6_custom_ids_and_five_per_row() -> None:
    sk = _slots()

    async def main() -> list[tuple[str, int]]:
        kit = _kit(sk, _never, count=12)
        return [(c.custom_id, c.row) for c in kit.children]

    got = asyncio.run(main())
    ids = [c for c, _r in got]
    assert ids == [custom_id(i) for i in range(1, 13)], f"H6: custom ids are not marker+prefix+i for i=1..count: {ids}"
    assert [r for _c, r in got] == [0] * 5 + [1] * 5 + [2] * 2, f"H6: rows are not five per row: {got}"


def test_h7_canonical_mode_builds_all_slots_without_labels() -> None:
    sk = _slots()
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
    assert got == [(custom_id(i), str(i), discord.ButtonStyle.secondary) for i in range(1, COUNT + 1)], (
        f"H7: the canonical build is not all {COUNT} slots labelled 1..{COUNT}: {got}"
    )


H7_TWIN_CASES = ["task-from-labels-on-ack", "callback-from-labels-on-ack", "task-from-contributor-on-finish-none",
                 "in-render-control"]


@pytest.mark.parametrize("case", H7_TWIN_CASES)
def test_h7_a_build_outside_the_tap_render_is_canonical(case: str) -> None:
    """Code r1 fold (D-2883, F1): a task (or a plain loop callback) started DURING a TapContext render copies the
    render's context, but it is not that render: its later ``kit.build_render_view()`` is a canonical build (all
    ``count`` slots labelled ``1..count``, labels never called from it). The in-render control: the render's own
    task still sees its mode (the ack's clone follows labels; the finish(view=None) clone has no slot button)."""
    sk = _slots()
    later: dict[str, Any] = {}
    labels_in_later: list[str] = []
    arm = {"labels": False, "other": False}
    spawned: list[Any] = []

    def build_later(kit: PanelKit) -> None:
        later["slots"] = [c.label for c in kit.build_render_view().children
                          if str(c.custom_id).startswith(MARKER + PREFIX)]

    def spawn(kit_box: dict[str, PanelKit], how: str) -> None:
        loop = asyncio.get_running_loop()
        if how == "callback":
            def callback() -> None:
                later["in_callback"] = True
                build_later(kit_box["kit"])
            loop.call_soon(callback)
            return

        async def later_task() -> None:
            await asyncio.sleep(0)
            later["task"] = asyncio.current_task()
            build_later(kit_box["kit"])
        spawned.append(loop.create_task(later_task()))

    box: dict[str, PanelKit] = {}

    def labels(selection: Any) -> Any:
        task = asyncio.current_task() if _loop_running() else None
        if task is not None and task is later.get("task"):
            labels_in_later.append("labels")
        if arm["labels"]:
            arm["labels"] = False
            spawn(box, "callback" if case == "callback-from-labels-on-ack" else "task")
        return _labels_default(selection)

    def other(selection: Any) -> list[Any]:
        if arm["other"]:
            arm["other"] = False
            spawn(box, "task")
        return []

    async def on_tap(tap: Any, i: int) -> None:
        if case == "task-from-contributor-on-finish-none":
            arm["other"] = True
            await tap.finish(embed=None, content="cleared", view=None)
        else:
            arm["labels"] = case != "in-render-control"
            await tap.ack(embed=EMBED, content="answering", disabled=False)
            if case == "in-render-control":
                await tap.finish(embed=None, content="cleared", view=None)

    async def main() -> FakeInteraction:
        kit = PanelKit(registry=types.SimpleNamespace(by_name={}), command_names=(), marker=MARKER,
                       operator_id=OPERATOR, selection=SelectedContext(None),
                       contributors=[sk.slot_contributor(marker=MARKER, prefix=PREFIX, count=COUNT,
                                                         labels=labels, on_tap=on_tap), other],
                       render=lambda reply, arg: discord.Embed(), dispatch=_never, labels={}, command_rows={})
        box["kit"] = kit
        client = build_client(on_message=_noop, view=kit)
        await client.setup_hook()
        inter = await _tap(client)
        for t in spawned:
            await t
        await drain()
        return inter

    inter = asyncio.run(main())
    canonical = [str(i) for i in range(1, COUNT + 1)]
    if case == "in-render-control":
        ack_view = inter.response.calls[0][1]["view"]
        assert [c.label for c in ack_view.children] == ["one", "two"], (
            f"H7 ({case}): the ack's own render did not follow labels: {[c.label for c in ack_view.children]}"
        )
        none_view = inter.calls[-1][1]["view"]
        assert [c.custom_id for c in none_view.children] == [], (
            f"H7 ({case}): the finish(view=None) render kept slot buttons: {[c.custom_id for c in none_view.children]}"
        )
        return
    assert "slots" in later, f"H7 ({case}): the build started during the tap render never ran"
    assert later["slots"] == canonical, (
        f"H7 ({case}): a build started during the tap render, run later, is not canonical: {later['slots']}"
    )
    assert labels_in_later == [], (
        f"H7 ({case}): a build started during the tap render, run later, called labels {len(labels_in_later)} time(s)"
    )


def _loop_running() -> bool:
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return False
    return True


@pytest.mark.parametrize("param", ["plain-view", "message-none", "user-none"])
def test_h8_a_slot_hosted_outside_the_kit_never_runs_on_tap(param: str) -> None:
    """plain-view: a slot hosted in a plain View. r9 (F5): message-none (dispatched by the kit, interaction.message is
    None) and user-none (the kit's slot button's callback called with no user; the kit's gate stops such a tap first
    when dispatched): the callback returns before on_tap, makes no Discord call and raises nothing."""
    sk = _slots()
    hits: list[int] = []
    left: list[str] = []

    async def on_tap(tap: Any, i: int) -> None:
        hits.append(tap.user_id)

    async def main() -> Any:
        kit, client = await _armed(sk, on_tap)
        if param == "message-none":
            store = client._connection._view_store
            inter = FakeInteraction(client._connection.store_view, custom_id=custom_id(1))
            inter.message = None
            store.dispatch_view(2, custom_id(1), inter)
            await drain()
            return inter
        if param == "user-none":
            inter = FakeInteraction(client._connection.store_view, custom_id=custom_id(1))
            inter.user = None  # type: ignore[assignment]
            try:
                await kit.children[0].callback(inter)
            except Exception as e:  # noqa: BLE001
                left.append(type(e).__name__)
            return inter
        plain = discord.ui.View(timeout=None)
        for item in sk.slot_contributor(marker=MARKER, prefix=PREFIX, count=COUNT, labels=_labels_default,
                                        on_tap=on_tap)(SelectedContext(None)):
            plain.add_item(item)
        client._connection.store_view(plain, MESSAGE_ID)
        return await _tap(client, user_id=OTHER)

    inter = asyncio.run(main())
    assert hits == [], f"H8: on_tap ran for a slot hosted outside a PanelKit: hits={hits}"
    if param != "plain-view":
        sent = [n for n, _kw in inter.response.calls + inter.calls + inter._cs_followup.calls]
        assert sent == [] and left == [], (
            f"H8: the callback did not return quietly for a tap with no message or no user ({param}): "
            f"calls={sent} raised={left}"
        )


H9_CASES = ["kept", "token-rewritten-unhashable", "token-rewritten-restored", "token-deleted"]
H9_OPS = ("ack", "finish", "reply_ephemeral")


async def _h9_calls(tap_or_blank: Any, where: str, out: list[tuple[str, str, str]], unbound: Any = None) -> None:
    """Calls each of the three methods once (unbound through ``unbound``, the class, when given); records
    (where, op, the outcome as "<type>: <text>")."""
    for op in H9_OPS:
        fn = getattr(unbound, op).__get__(tap_or_blank) if unbound is not None else getattr(tap_or_blank, op)
        try:
            if op == "ack":
                await fn(embed=EMBED, content="late", disabled=True)
            elif op == "finish":
                await fn(embed=EMBED, content="late", view="clone")
            else:
                await fn("late")
            out.append((where, op, "returned"))
        except Exception as e:  # noqa: BLE001 - the app's view of a failure
            out.append((where, op, f"{type(e).__name__}: {e}"))


H9_CASE: list[str] = []


@pytest.fixture(params=H9_CASES)
def _h9_case(request: Any) -> Iterator[str]:
    """H9's case, one test id per value (``[kept]``, ``[token-deleted]``, ...), while the row keeps the plan's
    parameterless signature; the row reads it from ``H9_CASE``."""
    H9_CASE[:] = [request.param]
    yield request.param
    H9_CASE.clear()


@pytest.mark.usefixtures("_h9_case")
def test_h9_tap_context_after_the_callback_is_closed() -> None:
    """kept: a TapContext on_tap stored is closed once on_tap returns. on_tap writes the tap's ``_token`` slot (r7,
    B1F-01; r8, B2-02: one case per value): token-rewritten-unhashable, a value whose __hash__ / __eq__ record their
    exception and re-raise it; token-rewritten-restored, 0, then the app restores the hub's token after on_tap
    returned. The close must pop by the hub's own int: nothing the app recorded reaches a discord object (walk), the
    late ack is refused with no Discord call, no entry is left. token-deleted (r8, B2-01): on_tap deletes the slot
    and calls the three methods, calls them again after on_tap returned, and calls them unbound on
    ``object.__new__(TapContext)`` (no slot set): each raises the closed TapError, nothing is sent, no entry is left."""
    sk = _slots()
    case = H9_CASE[0]
    kept: list[Any] = []
    saved: list[Any] = []
    recorded: list[BaseException] = []
    late: list[str] = []
    calls: list[tuple[str, str, str]] = []

    class AppToken:
        def _fail(self) -> Any:
            try:
                raise RuntimeError("synthetic: a method of the app's _token value")
            except RuntimeError as e:
                recorded.append(e)
                raise

        def __hash__(self) -> int:
            return self._fail()

        def __eq__(self, other: object) -> bool:
            return self._fail()

    async def on_tap(tap: Any, i: int) -> None:
        kept.append(tap)
        if case == "token-rewritten-unhashable":
            tap._token = AppToken()
        elif case == "token-rewritten-restored":
            saved.append(tap._token)
            tap._token = 0
        elif case == "token-deleted":
            del tap._token
            await _h9_calls(tap, "in on_tap", calls)

    async def main() -> tuple[Any, list[int]]:
        before = set(dict.keys(sk._TAP_STATE))
        _kit, client = await _armed(sk, on_tap)
        inter = await _tap(client)
        if case == "token-rewritten-restored":
            kept[0]._token = saved[0]  # the app restores the hub's token after on_tap returned
        if case == "token-deleted":
            await _h9_calls(kept[0], "after", calls)
            await _h9_calls(object.__new__(sk.TapContext), "new", calls, unbound=sk.TapContext)
        try:
            await kept[0].ack(embed=EMBED, content="late", disabled=True)
        except Exception as e:  # noqa: BLE001
            late.append(f"{type(e).__name__}: {e}")
        return inter, [k for k in dict.keys(sk._TAP_STATE) if k not in before]

    inter, left = asyncio.run(main())
    hits = sorted({x for e in recorded for x in walk(tb_roots(e))})
    assert hits == [], (
        "H9: closing the tap ran a method of the value on_tap wrote to _token, and a discord object reached app code "
        f"through its exception: {hits}"
    )
    sent = inter.response.calls + inter.calls + inter.followup.calls
    assert sent == [], f"H9: a TapContext used after on_tap returned still edited the message (case {case})"
    if case == "token-deleted":
        closed = "TapError: TapContext.{}: this tap is closed (on_tap returned); nothing was sent."
        bad = [got for _w, op, got in calls if got != closed.format(op)]
        assert len(calls) == 9 and bad == [], (
            f"H9: a method of a TapContext with no _token raised {sorted({b.split(':')[0] for b in bad})}, not the "
            f"closed TapError ({len(bad)} of {len(calls)} calls)"
        )
    assert late and late[0].startswith("TapError: TapContext.ack: this tap is closed"), f"H9: {late}"
    assert left == [], f"H9: on_tap returned but the tap's entry was left in _TAP_STATE: {len(left)} left"


# ============================================================ G1-G4: guards

def test_g1_predicate_fires_on_every_stand_in() -> None:
    """Harness only (no slots import): the kit's item is a plain ``discord.ui.Button`` from a plain contributor (the
    slot button's own class is reported as ``-> _SlotButton`` in PR7's saved run); TapContext and TapError are covered
    by R5/R6's walks."""

    async def main() -> dict[str, bool]:
        kit = PanelKit(
            registry=types.SimpleNamespace(by_name={}),
            command_names=(),
            marker=MARKER,
            operator_id=OPERATOR,
            selection=SelectedContext(None),
            contributors=[lambda sel: [discord.ui.Button(label="go", custom_id=f"{MARKER}go")]],
            render=lambda reply, arg: discord.Embed(),
            dispatch=_never,
            labels={},
            command_rows={},
        )
        inter = FakeInteraction(lambda v, m: None, custom_id=custom_id(1))
        return {
            "FakeInteraction": is_discord(inter),
            "FakeResponse": is_discord(inter.response),
            "FakeWebhook": is_discord(inter.followup),
            "InteractionResponded": is_discord(discord.InteractionResponded(inter)),
            "NotFound": is_discord(deleted_message_error()),
            "HTTPException": is_discord(server_error()),
            "InteractionCallbackResponse": is_discord(_blank(discord.InteractionCallbackResponse)),
            "PanelKit": is_discord(kit),
            "PanelCloneView": is_discord(kit.build_render_view()),
            "button": is_discord(kit.children[0]),
            "Embed": is_discord(discord.Embed()),
        }

    fired = asyncio.run(main())
    assert all(fired.values()), f"G1: the predicate missed {[k for k, v in fired.items() if not v]}"
    quiet = {
        "SelectedContext": SelectedContext(None), "SimpleNamespace": types.SimpleNamespace(),
        "int": 1, "str": "x", "dict": {}, "discord module": discord, "Interaction class": discord.Interaction,
    }
    assert [k for k, v in quiet.items() if is_discord(v)] == []


def _ignore(*_a: Any) -> None:
    return None


def test_g2_walker_follows_every_named_edge_and_no_excluded_edge() -> None:
    x = FakeInteraction(lambda v, m: None, custom_id=custom_id(1))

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

    class WeakSlotted:  # r6 (B1): the r5 TapContext shape, a __weakref__ slot, keyed in a WeakKeyDictionary
        __slots__ = ("a", "__weakref__")

        def __init__(self) -> None:
            self.a = 0

    class WeakPlain:  # a __dict__ class keyed the same way (reached through weakref.getweakrefs)
        pass

    wk_slotted, wk_plain, wk_kept = WeakSlotted(), WeakPlain(), WeakPlain()
    wkd: Any = weakref.WeakKeyDictionary()
    wkd[wk_slotted] = Plain()  # the value holds the stand-in (.v), as _TapState held the interaction
    wkd[wk_plain] = Plain()
    included = {
        "slot (mangled)": Slotted(), "vars": holder, "list": [x], "tuple": (x,), "set": {x}, "dict value": {"k": x},
        "dict key": {x: 1}, "exception args": RuntimeError(x), "__cause__": cause, "__context__": ctx,
        "traceback frame local": tb_err, "closure cell": closure, "function default": with_default,
        "bound method __self__": holder.m, "weakref": weakref.ref(holder),
        "partial func": functools.partial(holder.m), "partial args": functools.partial(print, x),
        "partial keywords": functools.partial(print, end=x), "deque": collections.deque([x]),
        "mappingproxy": types.MappingProxyType({"k": x}),
        "WeakKeyDictionary key (__weakref__ slot)": wk_slotted, "WeakKeyDictionary key (getweakrefs)": wk_plain,
        "weakref callback": weakref.ref(wk_kept, functools.partial(_ignore, x)),
    }
    missed = [k for k, v in included.items() if not walk([(k, v)])]
    assert missed == [], f"G2: the walk does not follow {missed}"
    via = walk([("k", wk_slotted)])
    assert any(p.startswith("k.__weakref__.__callback__.__defaults__[0]") for p in via), (
        f"G2: the walk does not report the __weakref__.__callback__ path: {via}"
    )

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
    followed = [k for k, v in excluded.items() if walk([(k, v)])]
    assert followed == [], f"G2: the walk follows an excluded edge: {followed}"
    try:
        walk([("wide", list(range(20)))], limit=10)
    except AssertionError as err:
        assert "node limit" in str(err)
    else:
        raise AssertionError("G2: the walk returned at its node limit instead of failing")


def test_g3_non_operator_tap_is_stopped_by_the_kits_gate_before_on_tap() -> None:
    sk = _slots()
    hits: list[int] = []

    async def on_tap(tap: Any, i: int) -> None:
        hits.append(tap.user_id)

    async def main() -> tuple[Any, Any]:
        _kit, client = await _armed(sk, on_tap)
        return await _tap(client, user_id=OTHER), await _tap(client, user_id=333, bot=True)

    other, bot = asyncio.run(main())
    assert hits == [], f"G3: on_tap ran for a tap the kit's gate rejects: hits={hits}"
    assert other.response.calls == [("send_message", {"content": "This panel is in use by someone else.", "ephemeral": True})]
    assert bot.response.calls == []


def test_g4_two_taps_get_their_own_clone_and_message() -> None:
    sk = _slots()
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
        a = FakeInteraction(client._connection.store_view, custom_id=custom_id(1), message_id=999)
        b = FakeInteraction(client._connection.store_view, custom_id=custom_id(2), message_id=998)
        store.dispatch_view(2, custom_id(1), a)
        store.dispatch_view(2, custom_id(2), b)
        await drain()
        return a, b, store

    a, b, store = asyncio.run(main())
    got = (len(a.response.calls), len(b.response.calls))  # before any indexing: a missing ack is an assertion red
    assert got == (1, 1), f"G4: two open taps did not each get one ack: response calls per tap={got}"
    va, vb = a.response.calls[0][1]["view"], b.response.calls[0][1]["view"]
    assert sorted(seen) == [(998, 2), (999, 1)]
    assert va is not vb and store._synced_message_views[999] is va and store._synced_message_views[998] is vb


# ============================================================ S1: the package export

TAP_SURFACE = {"slot_contributor", "TapContext", "TapError"}


def test_s1_the_package_exports_the_tap_surface() -> None:
    package = importlib.import_module("yahir_reusable_bot.discord")
    missing = sorted(TAP_SURFACE - set(package.__all__))
    assert not missing, f"S1: yahir_reusable_bot.discord does not export {missing}"
    sk = _slots()
    assert sorted(sk.__all__) == sorted(TAP_SURFACE), f"S1: slots.__all__ is {sk.__all__!r}, not {sorted(TAP_SURFACE)}"
