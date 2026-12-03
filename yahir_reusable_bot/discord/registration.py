"""The registration proof: :func:`registration_proof` (HA-2, D-71).

Which registrations on the live client did :func:`~yahir_reusable_bot.discord.gateway.build_client` not install, and
which that it installed are gone or changed? ``build_client`` records what it installed as it returns
(``_record_installed``); the proof compares the client with that record for EQUALITY, both directions, by name and by
object identity (D-71), never against a list of forms. Four kinds: the view store (only the kit given to
``build_client`` and its own exact clones), dynamic items (none), the ``on_*`` event attributes, and the listeners
(``_listeners``, ``extra_events``). ``[]`` = clean; otherwise one exact-``str`` entry per mismatch. Text only: no entry
carries an object. It never raises: a failure is one ``proof unavailable: ...`` entry.

``setup_hook`` keeps the result as its last step (``_keep_proof``, after v2's registration checks, which still refuse
first: this module only reads and reports). ``BotThread.registration_mismatches()`` returns a copy of it, or with
``fresh=True`` re-runs the proof ON the bot loop (``_mismatches`` -> ``_proof_on_loop``) and fails closed with a
one-entry reason, never ``[]``. Call :func:`registration_proof` on the bot loop; the BotThread method is the
cross-thread door. Out of model: EXTENSION-GUIDE §6 "Registration proof (HA-2, 0.5.0)", items 9-13.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import weakref
from typing import Any

import discord

from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit

__all__ = ["registration_proof"]

_ABSENT = object()
_UNREADABLE = "unreadable"
_STORE_FIELDS = ("_views", "_synced_message_views", "_modals", "_dynamic_items")
_LOOP_DOWN = "proof unavailable: bot loop not running"
_TIMED_OUT = "proof unavailable: timeout"


class _Installed:
    """What build_client installed, recorded once when it returns (module-private; never handed to app code)."""

    __slots__ = ("kit", "state", "store", "events", "listeners", "extra_events", "kept", "__weakref__")

    kit: object
    state: object
    store: object
    events: Any
    listeners: Any
    extra_events: Any
    kept: list[str] | None


# Module-private (never on the client). The value holds the client's ``_connection`` and its ``on_*`` closures, so it
# keeps its weak key alive: the record lives as long as the process (one client per process).
_RECORDS: weakref.WeakKeyDictionary[discord.Client, _Installed] = weakref.WeakKeyDictionary()


def _type_name(obj: object) -> str:
    return _class_name(type(obj))


def _class_name(cls: object) -> str:
    """A class's own name through type's C getter, copied to an exact str by ``str.__str__`` (as slots.py's
    ``_name_of``): a str subclass name runs none of its methods in the texts or in ``sorted``."""
    if not isinstance(cls, type):
        return _type_name(cls)
    return str.__str__(type.__dict__["__name__"].__get__(cls))  # exact str copy: no app method runs (r12)


def _entries(value: object) -> Any:
    """A listener map as {exact str name: tuple of entries}, None when absent, ``_UNREADABLE`` otherwise."""
    if value is _ABSENT:
        return None
    if type(value) is not dict:
        return _UNREADABLE
    out: dict[str, tuple[object, ...]] = {}
    for name, items in dict.items(value):
        if type(name) is not str or type(items) is not list:
            return _UNREADABLE
        out[name] = tuple(list.__iter__(items))
    return out


def _events_of(d: dict[Any, Any]) -> Any:
    out: dict[str, tuple[object, ...]] = {}
    for name, obj in dict.items(d):
        if type(name) is not str:
            return _UNREADABLE
        if str.startswith(name, "on_"):
            out[name] = (obj,)
    return out


def _record_installed(client: discord.Client, kit: object) -> None:
    """Called by build_client just before it returns. Records once per client (a second call re-baselines nothing);
    never raises (an unfilled field stays ``unreadable``, which the proof reports)."""
    try:
        if client in _RECORDS:
            return
        rec = _Installed()
        rec.kit, rec.kept = kit, None
        rec.state = rec.store = rec.events = rec.listeners = rec.extra_events = _UNREADABLE
        _RECORDS[client] = rec
        d = vars(client)
        if type(d) is not dict:
            return
        rec.events = _events_of(d)
        rec.listeners = _entries(dict.get(d, "_listeners", _ABSENT))
        rec.extra_events = _entries(dict.get(d, "extra_events", _ABSENT))
        state = dict.get(d, "_connection")
        rec.state = state
        rec.store = vars(state).get("_view_store") if hasattr(state, "__dict__") else _UNREADABLE
    except Exception:  # noqa: BLE001 - an incomplete record makes the proof fail closed
        return


def _keep_proof(client: discord.Client) -> None:
    """Called as setup_hook's last step, after v2's refusals: keep the proof's result for registration_mismatches()."""
    rec = _RECORDS.get(client)
    if rec is not None:
        rec.kept = registration_proof(client)


def _diff(label: str, recorded: object, current: object) -> list[str]:
    """EQUALITY by name and identity, both directions (D-71): extra, missing, changed, one entry per name, in name
    order (the three interleaved; code r1 fold F3)."""
    if recorded is _UNREADABLE or current is _UNREADABLE:
        return [f"{label}: unreadable (not a plain dict of plain lists)"]
    if recorded is None and current is None:
        return []
    if recorded is None:
        return [f"{label}: present, not installed by build_client"]
    if current is None:
        return [f"{label}: installed by build_client, now absent"]
    if type(recorded) is not dict or type(current) is not dict:
        return [f"{label}: unreadable (not a plain dict of plain lists)"]
    out: list[str] = []
    for n in sorted(set(current) | set(recorded)):
        if n not in recorded:
            out.append(f"{label} {n}: not installed by build_client")
        elif n not in current:
            out.append(f"{label} {n}: installed by build_client, now missing")
        else:
            now, was = current[n], recorded[n]
            if len(now) != len(was) or any(a is not b for a, b in zip(now, was)):
                out.append(f"{label} {n}: not the one build_client installed")
    return out


def _allowed(view: object, kit: object) -> bool:
    """The kit given to build_client, or an exact PanelCloneView it owns (v2's fixed owner)."""
    return type(kit) is PanelKit and (view is kit or (type(view) is PanelCloneView and view._owner is kit))


def _views(rec: _Installed, d: dict[Any, Any]) -> list[str]:
    state = dict.get(d, "_connection")
    if state is not rec.state or rec.store is _UNREADABLE:
        return ["view store: the client's connection state is not the one build_client built"]
    sd = vars(state)
    if sd.get("_view_store") is not rec.store:
        return ["view store: the client's view store is not the one build_client built"]
    fields = vars(rec.store)
    got = {f: fields.get(f, _ABSENT) for f in _STORE_FIELDS}
    bad = [f for f, v in got.items() if type(v) is not dict]
    if bad:
        return [f"view store: {f} unreadable" for f in bad]
    out: list[str] = []
    found: dict[int, tuple[object, str]] = {}
    for key, items in dict.items(got["_views"]):
        where = f"message {int.__repr__(key)}" if type(key) is int else "persistent"
        if type(items) is not dict:
            out.append(f"view store: entry for {where} unreadable")
            continue
        for item in dict.values(items):
            if not isinstance(item, discord.ui.Item):
                out.append(f"view store: a {_type_name(item)} that is not an item is filed for {where}")
                continue
            view = discord.ui.Item.view.__get__(item)  # the base property, not a subclass's own view (Out of model 9)
            found.setdefault(id(view), (view, where))
    for key, view in dict.items(got["_synced_message_views"]):
        where = f"message {int.__repr__(key)}" if type(key) is int else "an unreadable message id"
        found.setdefault(id(view), (view, where))
    for view in dict.values(got["_modals"]):
        found.setdefault(id(view), (view, "a modal"))
    for view, where in found.values():
        if not _allowed(view, rec.kit):
            out.append(f"view store: a {_type_name(view)} for {where} is not the kit build_client was given or one of its clones")
    out.sort()  # the view-store entries by their text (exact strs; code r1 fold F3), whatever the store order
    if got["_dynamic_items"]:
        names = sorted(_class_name(c) for c in dict.values(got["_dynamic_items"]))
        out.append(f"dynamic items: {len(names)} registered ({', '.join(names)})")
    return out


def _prove(client: discord.Client) -> list[str]:
    rec = _RECORDS.get(client)
    if rec is None:
        return ["no build_client record for this client"]
    d = vars(client)
    if type(d) is not dict:
        return ["client attributes unreadable"]
    out = _views(rec, d)
    out += _diff("event attribute", rec.events, _events_of(d))
    out += _diff("listener", rec.listeners, _entries(dict.get(d, "_listeners", _ABSENT)))
    out += _diff("extra_events listener", rec.extra_events, _entries(dict.get(d, "extra_events", _ABSENT)))
    return out


def registration_proof(client: discord.Client) -> list[str]:
    """``[]`` when the client holds only what ``build_client`` installed (the kit and its own clones in the view
    store, no dynamic item, the same ``on_*`` attributes, listeners and ``extra_events``); otherwise one text entry
    per mismatch. Never raises: an inner failure is the one entry ``proof unavailable: raised <TypeName>``. Call it ON
    the bot loop; ``BotThread.registration_mismatches(fresh=True)`` is the cross-thread door."""
    try:
        return _prove(client)
    except Exception as exc:  # noqa: BLE001 - fail closed, text only
        return [f"proof unavailable: raised {_type_name(exc)}"]


async def _prove_async(client: discord.Client) -> list[str]:
    return registration_proof(client)  # module-global lookup at call time


def _texts(got: object) -> list[str]:
    if type(got) is not list or any(type(x) is not str for x in list.__iter__(got)):
        return ["proof unavailable: the proof returned something other than text"]
    return list(got)


def _proof_on_loop(client: discord.Client, loop: asyncio.AbstractEventLoop | None, timeout: object) -> list[str]:
    """The proof run on the bot loop (never on the caller's thread); every failure is one entry, never ``[]``."""
    if not (type(timeout) is int or type(timeout) is float) or not timeout > 0:
        return ["proof unavailable: timeout must be a positive number"]
    if loop is None or loop.is_closed() or not loop.is_running():
        return [_LOOP_DOWN]
    try:
        running = asyncio.get_running_loop()
    except RuntimeError:
        running = None
    if running is loop:  # on the bot loop's own thread: read directly, never wait on it
        return _texts(registration_proof(client))
    coro = _prove_async(client)
    try:
        fut = asyncio.run_coroutine_threadsafe(coro, loop)
    except RuntimeError:
        coro.close()
        return [_LOOP_DOWN]
    try:
        got = fut.result(timeout)
    except concurrent.futures.TimeoutError:
        fut.cancel()
        return [_TIMED_OUT]
    except Exception as exc:  # noqa: BLE001 - fail closed
        return [f"proof unavailable: raised {_type_name(exc)}"]
    return _texts(got)


def _mismatches(client: discord.Client, loop: asyncio.AbstractEventLoop | None, fresh: object, timeout: object) -> list[str] | None:
    """``BotThread.registration_mismatches``' body: None before setup_hook kept a result (or for a client
    build_client did not build); a copy of the kept result; with ``fresh is True`` the proof re-run on the bot loop.
    Never raises."""
    try:
        rec = _RECORDS.get(client)
        if rec is None:
            return None
        kept = rec.kept  # read once: assigned once (None -> a list) on the bot loop, never mutated
        if kept is None:
            return None
        if fresh is not True:
            return list(kept)
        return _proof_on_loop(client, loop, timeout)
    except Exception as exc:  # noqa: BLE001 - never raises to the caller
        return [f"proof unavailable: raised {_type_name(exc)}"]
