"""HA-1 probe harness: discord.py-shaped fakes BUILT ON REAL discord.py CLASSES, and the reach walker.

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
import functools
import types
import weakref
from typing import Any

import discord
from discord.enums import InteractionResponseType, InteractionType

MARKER = "gx:"
PREFIX = "s:"
OPERATOR = 111
OTHER = 222
MESSAGE_ID = 999
REPLY_ID = 7001  # the ephemeral message a type-4 send_message response creates (r2, R2-02)

HUB_MODULE_PREFIXES = ("yahir_reusable_bot", "tap_sketch")
# Probe-only switch (r6, B1; NOT moved into tests/): "r5" restores the r5 walker, which skipped the ``__weakref__``
# slot and followed no weak reference's callback, so G2's ``r5_walker`` case shows the edge it could not see.
WALKER = ["current"]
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
            if s == "__dict__" or (s == "__weakref__" and WALKER[0] == "r5"):
                continue
            if s.startswith("__") and not s.endswith("__"):
                s = f"_{klass.__name__.lstrip('_')}{s}"
            out.append(s)
    return out


def edges(obj: object) -> list[tuple[str, object]]:
    if type(obj) in _PROXIES or isinstance(obj, _LEAF) or is_discord(obj):
        return []
    out = _edges(obj)
    if WALKER[0] != "r5":  # (r6, B1) every weak reference to obj, after its own edges (a slot path is found first)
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
        if WALKER[0] != "r5":  # (r6, B1) the callback and a subclass's own slots (KeyedRef.key, WeakMethod's)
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
