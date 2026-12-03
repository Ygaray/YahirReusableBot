"""HA-2 plan-time sketch (quick 261202-8y5): registration_proof + the build-time record + the loop hop.

This is the build's `yahir_reusable_bot/discord/registration.py` with variant switches (VARIANT[0]); the build writes
the `contract` path without them. At BASE (15d2c8451) the hub has no record, so the sketch's `build_client` wraps the
BASE `build_client` (record at build time, the proof kept at the end of setup_hook) and `registration_mismatches(bt,
...)` stands in for the `BotThread.registration_mismatches` method. Synthetic data only; no network, no token.

The proof answers one question: which registrations on the live client did build_client not install, and which that
it installed are gone or changed? It compares for EQUALITY (both directions, by name and by object identity) against
the record build_client took, never against a list of forms (consumer D-71). Text only: every entry is an exact str.

Variants (each undoes one guarantee; rows in test_ha2_probe.py):
  contract            the plan's design
  none_early_empty    registration_mismatches() before setup_hook returns [] instead of None          (J1)
  no_view_check       the view store is not read                                                       (J2)
  any_clone           any exact PanelCloneView counts as the kit's (owner not compared)               (J2 other-kit-clone)
  no_dynamic_check    dynamic items are not read                                                       (J3)
  record_late         the record is taken when setup_hook starts, not when build_client returns        (J4 before-setup)
  names_only          on_* / listeners compared by name only (no identity)                             (J5)
  subset              only additions are reported (current <= record is not checked): mutant 1         (J6, J8)
  no_listener_check   _listeners / extra_events are not read                                          (J7, J8)
  kit_only            only the kit object itself is allowed in the store (its clones are reported)    (J9)
  cached_fresh        fresh=True returns the setup_hook result                                         (J10)
  caller_thread       fresh=True runs the proof on the CALLER's thread: mutant 2                       (J11 worker-thread)
  block_on_loop       fresh=True from the bot loop's own thread waits on that loop (no direct path)    (J11 loop-thread)
  empty_on_timeout    a timeout returns []: mutant 3                                                   (J12 timeout)
  empty_on_stopped    a stopped loop returns []                                                        (J12 stopped)
  raise_through       an exception from the proof propagates to the caller                             (J12 raises)
  no_proof_guard      registration_proof lets an exception from its body propagate                     (J12 body-raises)
  objects_in_result   a view-store entry carries the view object next to its text                      (J13)
  keep_first          (r9, F2) _keep_proof runs as setup_hook's FIRST line, before v2's refusals       (J1 refused-setup)
  name_uncopied       (r12, review r2 F5) _type_name / _class_name return the class name exactly as type's getter
                      gives it (no str.__str__ copy), so a str subclass name runs its own __format__ in the texts (J12 str-names)
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import weakref
from typing import Any

import discord

from yahir_reusable_bot.discord import gateway as _gateway
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit

VARIANT = ["contract"]


def _v(name: str) -> bool:
    return VARIANT[0] == name


_ABSENT = object()
_UNREADABLE = "unreadable"
_STORE_FIELDS = ("_views", "_synced_message_views", "_modals", "_dynamic_items")


class _Installed:
    """What build_client installed, recorded once when it returns (module-private; never handed to app code)."""

    __slots__ = ("kit", "state", "store", "events", "listeners", "extra_events", "kept", "__weakref__")


_RECORDS: weakref.WeakKeyDictionary[discord.Client, _Installed] = weakref.WeakKeyDictionary()


def _type_name(obj: object) -> str:
    return _class_name(type(obj))


def _class_name(cls: object) -> str:
    """A class's own name through type's C getter, copied to an exact str by ``str.__str__`` (r12: as HA-1's
    ``_name_of``; a str subclass name runs none of its methods in the texts or in ``sorted``)."""
    if not isinstance(cls, type):
        return _type_name(cls)
    if _v("name_uncopied"):  # the r11 shape: the getter's value as it is
        return type.__dict__["__name__"].__get__(cls)
    return str.__str__(type.__dict__["__name__"].__get__(cls))  # exact str copy: no app method runs (r12)


def _entries(value: object) -> Any:
    """A listener map as {exact str name: tuple of entries}, None when absent, _UNREADABLE otherwise."""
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


def _record_installed(client: object, kit: object) -> None:
    """Called by build_client just before it returns. Records once per client; never raises."""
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


def _keep_proof(client: object) -> None:
    """Called as setup_hook's last step: keep the proof's result for registration_mismatches()."""
    rec = _RECORDS.get(client)
    if rec is not None:
        rec.kept = registration_proof(client)


def _diff(label: str, recorded: Any, current: Any) -> list[str]:
    """EQUALITY by name and identity, both directions (D-71)."""
    if recorded is _UNREADABLE or current is _UNREADABLE:
        return [f"{label}: unreadable (not a plain dict of plain lists)"]
    if recorded is None and current is None:
        return []
    if recorded is None:
        return [f"{label}: present, not installed by build_client"]
    if current is None:
        return [] if _v("subset") else [f"{label}: installed by build_client, now absent"]
    out = [f"{label} {n}: not installed by build_client" for n in sorted(set(current) - set(recorded))]
    if not _v("subset"):
        out += [f"{label} {n}: installed by build_client, now missing" for n in sorted(set(recorded) - set(current))]
    if not _v("names_only"):
        for n in sorted(set(current) & set(recorded)):
            now, was = current[n], recorded[n]
            if len(now) != len(was) or any(a is not b for a, b in zip(now, was)):
                if not (_v("subset") and len(now) < len(was) and all(any(x is y for y in was) for x in now)):
                    out.append(f"{label} {n}: not the one build_client installed")
    return out


def _allowed(view: object, kit: object) -> bool:
    if type(kit) is not PanelKit:
        return False
    if view is kit:
        return True
    if _v("kit_only"):
        return False
    if type(view) is not PanelCloneView:
        return False
    return True if _v("any_clone") else view._owner is kit


def _views(rec: _Installed, d: dict[Any, Any]) -> list[Any]:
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
    out: list[Any] = []
    if not _v("no_view_check"):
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
                v = discord.ui.Item.view.__get__(item)  # the base property, not a subclass's own view (Out of model 9)
                found.setdefault(id(v), (v, where))
        for key, v in dict.items(got["_synced_message_views"]):
            where = f"message {int.__repr__(key)}" if type(key) is int else "an unreadable message id"
            found.setdefault(id(v), (v, where))
        for v in dict.values(got["_modals"]):
            found.setdefault(id(v), (v, "a modal"))
        for v, where in found.values():
            if not _allowed(v, rec.kit):
                text = f"view store: a {_type_name(v)} for {where} is not the kit build_client was given or one of its clones"
                out.append((text, v) if _v("objects_in_result") else text)
    if not _v("no_dynamic_check") and got["_dynamic_items"]:
        names = sorted(_class_name(c) for c in dict.values(got["_dynamic_items"]))
        out.append(f"dynamic items: {len(names)} registered ({', '.join(names)})")
    return out


def _prove(client: object) -> list[Any]:
    rec = _RECORDS.get(client)
    if rec is None:
        return ["no build_client record for this client"]
    d = vars(client)
    if type(d) is not dict:
        return ["client attributes unreadable"]
    out = _views(rec, d)
    out += _diff("event attribute", rec.events, _events_of(d))
    if not _v("no_listener_check"):
        out += _diff("listener", rec.listeners, _entries(dict.get(d, "_listeners", _ABSENT)))
        out += _diff("extra_events listener", rec.extra_events, _entries(dict.get(d, "extra_events", _ABSENT)))
    return out


def registration_proof(client: Any) -> list[str]:
    """[] = clean; otherwise one text entry per mismatch. Never raises (fail closed: a one-entry reason)."""
    if _v("no_proof_guard"):
        return _prove(client)
    try:
        return _prove(client)
    except Exception as exc:  # noqa: BLE001 - fail closed, text only
        return [f"proof unavailable: raised {_type_name(exc)}"]


async def _prove_async(client: Any) -> list[str]:
    return registration_proof(client)  # module-global lookup at call time (the J12 `raises` row patches it)


def _texts(got: object) -> list[str]:
    if type(got) is not list or any(type(x) is not str for x in list.__iter__(got)):
        return ["proof unavailable: the proof returned something other than text"]
    return list(got)


def _proof_on_loop(client: Any, loop: Any, timeout: object) -> list[str]:
    if _v("caller_thread"):
        return registration_proof(client)
    if type(timeout) not in (int, float) or not timeout > 0:
        return ["proof unavailable: timeout must be a positive number"]
    if loop is None or loop.is_closed() or not loop.is_running():
        return [] if _v("empty_on_stopped") else ["proof unavailable: bot loop not running"]
    try:
        running = asyncio.get_running_loop()
    except RuntimeError:
        running = None
    if running is loop and not _v("block_on_loop"):
        return _texts(registration_proof(client))  # already on the bot loop's thread: read directly, never wait on it
    coro = _prove_async(client)
    try:
        fut = asyncio.run_coroutine_threadsafe(coro, loop)
    except RuntimeError:
        coro.close()
        return ["proof unavailable: bot loop not running"]
    try:
        got = fut.result(timeout)
    except concurrent.futures.TimeoutError:
        fut.cancel()
        return [] if _v("empty_on_timeout") else ["proof unavailable: timeout"]
    except Exception as exc:  # noqa: BLE001 - fail closed
        if _v("raise_through"):
            raise
        return [f"proof unavailable: raised {_type_name(exc)}"]
    return _texts(got)


def registration_mismatches(bt: Any, *, fresh: bool = False, timeout: float = 2.0) -> list[str] | None:
    """Stand-in for BotThread.registration_mismatches (the build's method is one line calling `_mismatches`)."""
    try:
        rec = _RECORDS.get(bt._client)
        if rec is None or rec.kept is None:
            return [] if _v("none_early_empty") else None
        if fresh is not True or _v("cached_fresh"):
            return list(rec.kept)
        return _proof_on_loop(bt._client, bt._loop, timeout)
    except Exception as exc:  # noqa: BLE001 - never raises to the caller
        if _v("raise_through"):
            raise
        return [f"proof unavailable: raised {_type_name(exc)}"]


def build_client(**kw: Any) -> discord.Client:
    """The BASE build_client plus HA-2's two lines: the record when it returns, the proof kept at setup_hook's end."""
    client = _gateway.build_client(**kw)
    base_hook = client.setup_hook

    async def setup_hook() -> None:
        if _v("record_late"):
            _record_installed(client, kw.get("view"))
        if _v("keep_first"):
            _keep_proof(client)
        await base_hook()
        if not _v("keep_first"):
            _keep_proof(client)

    client.setup_hook = setup_hook  # type: ignore[method-assign]
    if not _v("record_late"):
        _record_installed(client, kw.get("view"))
    return client
