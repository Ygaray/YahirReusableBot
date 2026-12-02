"""The reusable Discord gateway: ``BotThread`` + ``build_client`` + summon orchestration (D-06).

The generic, domain-agnostic gateway plumbing relocated out of the app, cut along the
generic/app seam so the module names no app concept and imports zero app code:

- :class:`BotThread` — runs a :class:`discord.Client` on its OWN thread + event loop via
  ``asyncio.run(client.start(token))`` (NOT the blocking ``Client.run`` helper, which only
  works on the main thread). Health failures (invalid token, any crash) die inside the
  thread and NEVER take down the host's scheduler (failure isolation). ``stop`` schedules
  ``client.close()`` cross-thread onto the bot loop and joins.
- :func:`build_client` — the ``Intents.none()`` + three-intent setup, the ``on_ready``
  ``message_content`` startup assertion, and the persistent-view registration in
  ``setup_hook`` (which discord.py invokes ONCE per process, pre-connect — unlike
  ``on_ready``, which re-fires on every reconnect → duplicate registrations). The
  ``on_message`` handler and the persistent view are INJECTED by the caller (the app
  constructs its :class:`~yahir_reusable_bot.discord.panelkit.PanelKit` with its own
  ``render`` + cosmetics + marker and hands it in), so ``setup_hook`` calls
  ``client.add_view(view)`` with NO app import; a view that is not a ``PanelKit`` is
  refused with ``TypeError`` before ``add_view``. ``setup_hook`` then ARMS the view on the
  running loop (public ``View.wait()``), so a view built before any loop runs still
  dispatches (FR-070).
- :func:`summon_panel` — the generic create-before-delete summon orchestration: the pin
  scan, the no-zero-panel-window ordering (send + pin the fresh panel FIRST, then delete
  prior owned), the owned-panel predicate (marker-bound), and the per-write
  ``discord.Forbidden`` backstop. Everything app-specific (the channel resolution, the
  operator-feedback copy, the idle embed, the panel factory) is INJECTED by the caller.
  The factory's result must be a ``PanelKit`` (the operator gate); anything else raises
  ``TypeError`` before any Discord write.

The persistent-view ``custom_id`` routing contract is valid only against the exact
discord.py version the live panel was registered against — the adapter owns the exact
``discord.py==2.7.1`` pin (D-05).
"""

from __future__ import annotations

import asyncio
import threading
from typing import Awaitable, Callable

import discord
import structlog

from yahir_reusable_bot.discord.panelkit import PanelKit, _require_panelkit

__all__ = [
    "BotThread",
    "build_client",
    "summon_panel",
    "REQUIRED_PANEL_PERMS",
]

_log = structlog.get_logger(__name__)

# The exact channel permissions a panel summon preflights BEFORE any write (A4 — names
# Discord permissions, not any app concept). ⚠️ ``pin_messages``, NOT ``manage_messages`` —
# Discord split PIN_MESSAGES out of MANAGE_MESSAGES (effective 2026-01-12) and discord.py 2.7
# exposes the new bit as ``Permissions.pin_messages``; checking ``manage_messages`` would
# falsely pass on a server that granted only the new "Pin Messages" permission.
REQUIRED_PANEL_PERMS: tuple[str, ...] = (
    "view_channel",
    "send_messages",
    "embed_links",
    "read_message_history",
    "pin_messages",
)

# Death-reason taxonomy (D-22), mirroring reliability/retry.py:75-77's REASON_* idiom —
# bare strings, no enum/Literal. Consumed by BotThread.death_reason() so a host park-loop
# can branch programmatically on WHY the bot thread died, not just scrape a CRITICAL log.
# Purely additive alongside is_alive() (D-23) — see BotThread's class docstring for the
# liveness-only contract this taxonomy serves (D-21: NO hub-side reconnect wrapper).
REASON_LOGIN_FAILURE = "login_failure"
REASON_CRASHED = "crashed"

# Type aliases for the injected collaborators (kept generic). v0.4.0 (HF-Q4) types the panel
# doors as ``PanelKit`` so a consumer's type checker catches a wrong view; the runtime check is
# still the one door helper ``_require_panelkit`` (annotations are not enforced at runtime):
# ``summon_panel`` refuses a ``panel_factory()`` result and ``build_client``'s ``setup_hook``
# refuses a ``view`` that is not a PanelKit with its own gate and no DynamicItem child.
OnMessage = Callable[[discord.Message], Awaitable[None]]
OwnedPredicate = Callable[[discord.Message], bool]
PanelFactory = Callable[[], PanelKit]


def build_client(
    *,
    on_message: OnMessage,
    view: PanelKit,
    on_connection: Callable[[bool], None] | None = None,
) -> discord.Client:
    """Construct the gateway :class:`discord.Client` with minimal intents + injected handlers.

    Intents: start from ``none()`` then enable only ``guilds``, ``guild_messages``, and
    ``message_content`` (the last is a privileged intent that must also be toggled on in the
    Discord developer portal). An ``on_ready`` startup assertion logs CRITICAL if
    ``message_content`` did not actually arrive (so a missing portal toggle is loud, not a
    silently dead bot).

    Persistent-view registration: ``setup_hook`` — which discord.py invokes ONCE per process,
    before the first gateway connect (unlike ``on_ready``, which re-fires on every reconnect)
    — registers the INJECTED ``view`` via ``client.add_view``. That re-binds the
    already-pinned panel's button/select callbacks purely by their static ``custom_id`` after
    a restart, with no boot-time scan. ``view`` is constructed by the caller (the app builds
    its panel with its own cosmetics injected) — so this function imports no app code.

    Gated views only (review r1 A2, r2): ``view`` must be a ``PanelKit`` (typed so since
    v0.4.0) whose gate methods are PanelKit's own and which holds no ``DynamicItem``.
    ``setup_hook`` refuses anything else with ``TypeError`` before arming, before
    ``add_view`` and before the gateway connect — a plain ``discord.ui.View`` (default
    ``interaction_check`` is ``True``) re-bound to the pinned panel's custom ids would answer
    every user's taps. The refusal (and ``add_view``'s ``ValueError`` for a finished view) is
    logged at CRITICAL with its identity-free text and re-raised, so under ``BotThread`` the
    thread dies loudly (``death_reason() == "crashed"``).

    FR-070: the caller may build ``view`` with NO running event loop (a sync composition
    root). discord.py 2.7.1 then leaves the view's internal stop future unset and silently
    drops every tap routed to it. ``setup_hook`` therefore arms the view on the dispatching
    loop (a background ``View.wait()`` task, the public API that creates that future) before
    ``add_view``. A view that is already finished (``is_finished()``) is not armed and
    ``add_view`` raises ``ValueError`` — a loud failure at startup, never a silently dead
    panel. A ``PanelKit`` reports ``is_finished()`` once ``stop()`` ran, even when it was
    built and stopped with no running loop (discord.py's own flag would stay False there and
    arming would revive it), so a stopped panel is refused the same way.
    Build a fresh view per client run: the arming task is cancelled when that run's loop
    shuts down, which finishes the view, so reusing it later fails loudly the same way.

    ``on_connection`` (optional) hears True on ready/resume and False on disconnect — wire a StatusReporter's ``mark_discord`` here.
    """
    intents = discord.Intents.none()
    intents.guilds = True
    intents.guild_messages = True
    intents.message_content = True  # privileged

    client = discord.Client(intents=intents)

    def _connection(up: bool) -> None:
        if on_connection is None:
            return
        try:
            on_connection(up)
        except Exception:
            _log.debug("connection observer failed")

    # Strong reference to the arming task (asyncio keeps only weak refs to tasks).
    _armers: set[asyncio.Task[bool]] = set()

    @client.event
    async def setup_hook() -> None:
        # Runs ONCE per process pre-connect (NOT on_ready: on_ready re-fires on every gateway
        # reconnect → duplicate persistent-view registrations). add_view is a purely-local
        # call (no network/await) → safe before connect. The view is injected, so NO app
        # import is needed here (the deferred back-edge that used to live here is gone).
        #
        # FR-070: arm the view on THIS (the dispatching) loop BEFORE add_view. A View built
        # with no running loop (a sync composition root) has no internal stop future, and
        # discord.py 2.7.1's View._dispatch_item then schedules nothing — every tap routed
        # to it would be dropped silently. The public View.wait() creates the missing future
        # on the running loop in its first step; sleep(0) lets that step run before we
        # return, so no tap can arrive unarmed.
        #
        # Review r1 A2: refuse a non-PanelKit view FIRST (the one door check, raised before
        # arming and add_view). A plain View armed here would answer every user's taps on
        # the pinned panel's custom ids after a restart — discord.py's default
        # interaction_check is True. The TypeError propagates like summon_panel's refusal.
        #
        # Review r2 item 4: under BotThread this raise only ends the thread, so the refusal
        # (or add_view's ValueError for a finished view) is logged at CRITICAL first, with
        # its identity-free text, then re-raised.
        try:
            panel = _require_panelkit(view, "build_client: view must be")
            await _arm_view_on_running_loop(panel, _armers)
            client.add_view(panel)  # a finished view still raises ValueError here — loud
        except (TypeError, ValueError) as exc:
            _log.critical(
                "persistent view refused at setup_hook",
                error=str(exc),
                error_type=type(exc).__name__,
            )
            raise
        # Startup diagnostic: the exact custom_ids registered for post-restart re-bind. Compared
        # against a live interaction's custom_id, this pins any registration/matching mismatch
        # (the class of bug that only surfaces against the real gateway, never a mocked add_view).
        _log.info(
            "persistent view registered",
            custom_ids=[getattr(c, "custom_id", None) for c in panel.children],
        )

    @client.event
    async def on_ready() -> None:
        if not client.intents.message_content:
            _log.critical(
                "message_content intent missing — enable it in the Discord "
                "developer portal; the bot cannot read commands"
            )
        else:
            _log.info("inbound bot ready", user=str(client.user))
        _connection(True)

    @client.event
    async def on_resumed() -> None:
        _connection(True)

    @client.event
    async def on_disconnect() -> None:
        _connection(False)

    # Capture the injected app handler BEFORE the @client.event below rebinds the name
    # ``on_message`` in this scope (the event MUST be named ``on_message`` for discord.py to
    # dispatch to it). Without this capture, ``await on_message(...)`` resolved to the event
    # function itself → infinite recursion (RecursionError) — a live-only failure the
    # mocked-Discord suites never dispatched a real message to trigger.
    _dispatch_message = on_message

    @client.event
    async def on_message(message: discord.Message) -> None:
        await _dispatch_message(message)

    return client


# Strong references to summon_panel's arming tasks (review r2 item 3); each task drops out of
# the set when its view stops (or its loop shuts down).
_SUMMON_ARMERS: set[asyncio.Task[bool]] = set()


async def _arm_view_on_running_loop(
    view: discord.ui.View, keep: set[asyncio.Task[bool]]
) -> None:
    """Ensure ``view`` can dispatch on the running loop (FR-070), using public API only.

    ``View.wait()`` creates the view's stop future on the running loop when it is absent
    (a view built off-loop) and otherwise just awaits the existing one. The task lives until
    the view stops; ``keep`` holds the strong reference. If the view already owns a future
    from ANOTHER loop, awaiting it fails at once ("attached to a different loop") — that
    view is already dispatchable (``_dispatch_item`` only checks ``done()``), so the failure
    is consumed and logged at debug rather than surfacing as an unretrieved-task error.
    """
    if view.is_finished():
        return  # finished (is_finished()): add_view raises ValueError — loud, not here
    task = asyncio.create_task(view.wait(), name=f"view-arm-{view.id}")
    keep.add(task)
    task.add_done_callback(keep.discard)

    def _consume(t: asyncio.Task[bool]) -> None:
        if not t.cancelled() and t.exception() is not None:
            _log.debug("view arming wait ended", error=repr(t.exception()))

    task.add_done_callback(_consume)
    await asyncio.sleep(0)  # run wait()'s first step: the stop future now exists


async def summon_panel(
    *,
    channel: discord.abc.Messageable,
    bot_user: discord.abc.User,
    idle_embed: discord.Embed,
    panel_factory: PanelFactory,
    is_owned: OwnedPredicate,
    on_created: Callable[[], Awaitable[None]],
    on_resummoned: Callable[[], Awaitable[None]],
    on_strays_cleaned: Callable[[int], Awaitable[None]],
) -> None:
    """Create-before-delete summon orchestration — the no-zero-panel-window ordering (D-06).

    The GENERIC half of the app's ``!panel`` summon: scan the channel's pins for bot-owned
    panels (via the injected marker-bound ``is_owned`` predicate), post + pin a FRESH panel
    at the channel bottom FIRST (create-before-delete, so there is never a zero-panel window
    even if a later delete fails), then DELETE every prior owned panel + strays.

    Everything app-specific is INJECTED: the resolved ``channel`` + ``bot_user`` (the caller
    does the config read + channel resolution + permission preflight), the ``idle_embed``
    (built via the app's render), the ``panel_factory`` (constructs the app's panel with its
    cosmetics injected), and the operator-feedback callbacks (``on_created`` /
    ``on_resummoned`` / ``on_strays_cleaned`` — the caller owns the copy strings). The
    send+pin is guarded by an outer ``discord.Forbidden`` catch (the TOCTOU backstop): a
    permission revoked between the caller's preflight and a write is logged and swallowed,
    never bubbled.

    **Per-item delete resilience (D-25):** each prior owned panel's ``delete()`` is guarded by
    its OWN ``try/except (discord.NotFound, discord.HTTPException, discord.Forbidden)`` — one
    failed delete (already-gone message, revoked permission mid-loop) logs a warning and
    continues, so it can never abort the remaining deletes and leave 2+ live panels.

    **Pin-cap headroom-reserve (D-26):** if the fresh panel's ``pin()`` fails with
    ``discord.HTTPException`` (the channel is at its pin cap — never hardcode the exact cap
    number, A1/A2 in RESEARCH.md are unresolved between discord.py's docstring and Discord's
    documented error code) AND >=1 owned panel exists, ONE owned stray is evicted first
    (freeing a slot) and the pin is retried. The no-zero-window invariant (D-24/D-06) is
    carried by the fresh panel itself — create-before-delete already sent it live above — so
    it holds even when the LAST owned stray is evicted. (The original >=2 threshold was too
    conservative: it left the common single-owned-panel re-summon fresh-but-unpinned at the
    cap. See the inline comment at the eviction site.)

    **Residual limitation (D-27):** if the channel is saturated with FOREIGN (non-owned) pins
    — no owned stray to evict — or the retried pin still fails, the fresh panel is left sent
    but unpinned, and a loud CRITICAL is emitted rather than silently swallowing it. This is a
    documented, out-of-authority edge: the hub cannot evict pins it does not own.

    **Gated views only (FR-069 follow-up, review r2):** ``panel_factory()`` must return a
    ``PanelKit`` (the operator gate + error backstop; ``PanelFactory`` is typed so since
    v0.4.0). Any other result — a plain ``discord.ui.View`` (discord.py's default
    ``interaction_check`` lets every user in), a ``PanelCloneView``, a non-view, a PanelKit
    whose gate methods are replaced, or one holding a ``DynamicItem`` — raises ``TypeError``
    BEFORE any Discord I/O: no pin scan, no send, no pin, no delete, no operator callback.
    The ``TypeError`` propagates to the caller (it is not one of the swallowed
    ``discord.Forbidden`` cases): a wrong factory is a composition-root programming error and
    must fail loudly, never degrade into a silent no-op summon. The factory is called first,
    before the pin scan.

    **Armed before posting (FR-070, review r2):** the factory's panel is armed on the running
    loop (the helper ``setup_hook`` uses) before it is sent, so a PanelKit the factory built
    off-loop still dispatches taps on the new message.
    """
    panel = _require_panelkit(panel_factory(), "summon_panel: panel_factory must return")
    # Review r2 item 3 (FR-070 at the summon door): arm the factory's panel on THIS (the
    # bot's) loop with the same helper setup_hook uses, BEFORE it is posted. A PanelKit the
    # factory built off-loop (or cached from a sync composition root) has no stop future, and
    # discord.py 2.7.1 would bind it to the new message yet drop every tap silently.
    await _arm_view_on_running_loop(panel, _SUMMON_ARMERS)
    try:
        # Scan owned panels FIRST. Async iterator — NOT ``await channel.pins()`` (deprecated
        # awaitable). Discord caps pins at 50, no pagination needed.
        matches = [m async for m in channel.pins() if is_owned(m)]
        num_matches = len(matches)
        # Create-before-delete (no-orphan ordering): post the fresh panel as the NEWEST
        # channel message (bottom) and pin it FIRST, so there is never a zero-panel window
        # even if a later delete fails.
        msg = await channel.send(embed=idle_embed, view=panel)
        try:
            await msg.pin()
        except discord.Forbidden:
            # Re-raise to the outer TOCTOU backstop below — Forbidden is a distinct,
            # preflight-revoked-permission case, not the pin-cap case handled here.
            raise
        except discord.HTTPException:
            # Pin-cap headroom-reserve (D-26): react generically to the HTTPException —
            # never branch on a specific cap count. Evict when there is >=1 owned stray:
            # create-before-delete already made the fresh panel live, so the no-zero-window
            # invariant (D-24) holds even when the LAST owned stray is evicted. The >=2
            # threshold was too conservative — it left the common single-owned-panel
            # re-summon fresh-but-unpinned at the cap, violating the success criterion (WR-01).
            if len(matches) >= 1:
                # DISC-08: peek, don't pop — the stray leaves `matches` only on a
                # SUCCESSFUL delete (the `else:` below). A failed delete leaves it
                # in `matches`, so the `for old in matches:` cleanup loop below
                # retries it on this same call instead of silently dropping it.
                stray = matches[0]
                try:
                    await stray.delete()
                except (discord.NotFound, discord.HTTPException, discord.Forbidden):
                    _log.warning(
                        "stray panel delete failed; continuing",
                        channel_id=getattr(channel, "id", None),
                    )
                else:
                    matches.pop(0)
                try:
                    await msg.pin()
                except discord.Forbidden:
                    # DISC-07: Forbidden is a subclass of HTTPException and Python's
                    # except is first-match, so this branch MUST precede the
                    # HTTPException one below or it is unreachable dead code. Log
                    # and SWALLOW (do not re-raise): re-raising would return from
                    # summon_panel before the `for old in matches:` cleanup loop
                    # runs below, leaving every stray undeleted. This stays a
                    # classification fix, not a control-flow change.
                    _log.critical(
                        "panel pin forbidden on retry (permission revoked "
                        "mid-summon); fresh panel left unpinned",
                        channel_id=getattr(channel, "id", None),
                    )
                except discord.HTTPException:
                    _log.critical(
                        "panel pin failed at cap even after evicting a stray",
                        channel_id=getattr(channel, "id", None),
                    )
            else:
                # D-27 residual (reached only when matches is empty — zero owned strays):
                # a foreign-pin-saturated channel with no owned pin to evict. The fresh
                # panel was already sent (create-before-delete holds); it stays unpinned.
                # Documented limitation — not chased further.
                _log.critical(
                    "panel pin failed at cap with no owned stray to evict "
                    "(foreign-pin saturation); fresh panel sent but left unpinned",
                    channel_id=getattr(channel, "id", None),
                )
        # THEN DELETE every prior owned panel (the previously-pinned one + any strays).
        # Deleting the old pinned message also clears its pin, so net pins return to exactly
        # one. DELETE, never unpin-only — an unpinned-but-live View still responds to clicks.
        # Per-item catch (D-25): one failed delete must never abort the rest.
        for old in matches:
            try:
                await old.delete()
            except (discord.NotFound, discord.HTTPException, discord.Forbidden):
                _log.warning(
                    "stray panel delete failed; continuing",
                    channel_id=getattr(channel, "id", None),
                )
        if num_matches == 0:
            await on_created()
        elif num_matches > 1:
            # One prior panel is logically replaced by the fresh one; the rest were strays.
            await on_strays_cleaned(num_matches - 1)
        else:
            await on_resummoned()
    except discord.Forbidden:
        # TOCTOU backstop: a permission was revoked between the preflight and the send/pin
        # write. Log CRITICAL and return — never let the 403 bubble out. ``channel_id`` is a
        # non-secret structured field; never leak the token.
        _log.critical(
            "panel summon write forbidden (403) despite preflight",
            channel_id=getattr(channel, "id", None),
        )
        return


class BotThread:
    """Run the gateway client on its OWN thread + event loop.

    Uses ``asyncio.run(client.start(token))`` (NOT the blocking ``Client.run`` helper, which
    only works on the main thread). Health failures (invalid token, any crash) die inside this
    thread and NEVER take down the host's scheduler (failure isolation). ``stop`` schedules
    ``client.close()`` cross-thread onto the bot loop via ``asyncio.run_coroutine_threadsafe``
    and then joins the thread.

    The client is INJECTED (built by :func:`build_client` with the caller's ``on_message`` +
    persistent view) so ``BotThread`` names no app concept and constructs nothing app-specific.

    **Liveness/reconnect contract (D-21/D-22/D-23):** ``is_alive()`` is the documented signal
    the host park-loop consults to decide respawn/alert/exit policy — the hub itself NEVER
    respawns. There is deliberately NO hub-side reconnect/backoff wrapper around
    ``client.start()``: discord.py's own ``reconnect=True`` default already retries every
    *recoverable* disconnect with an ``ExponentialBackoff``; the failures that actually reach
    ``_run``'s except handlers (bad token, disallowed/privileged intents, auth-close) are
    exactly the ones discord.py deliberately refuses to retry, so a wrapper here would hot-loop
    them straight into a Discord rate-limit/ban. ``death_reason()`` is purely additive alongside
    the unchanged ``is_alive()`` — it lets a host branch on WHY the bot died (``login_failure``
    vs. ``crashed``) instead of only scraping a CRITICAL log.
    """

    def __init__(self, token: str, *, client: discord.Client) -> None:
        self._token = token
        self._client = client
        self._loop: asyncio.AbstractEventLoop | None = None
        # ``_loop_started`` signals only that the thread reached ``_amain`` and the event loop
        # is up — it does NOT imply a successful gateway login. An invalid token raises
        # ``LoginFailure`` AFTER this is set; that failure surfaces later as a CRITICAL log in
        # ``_run`` and flips ``_failed``.
        self._loop_started = threading.Event()
        # Set in the ``_run`` except handlers when the thread dies. Lets the host make a
        # dead-start teardown explicit instead of inferring it from ``loop.is_running()``.
        # Failure isolation is preserved: ``_run`` never raises.
        self._failed = False
        # The death-reason (D-22): None while alive/never-died; set in ``_run``'s except
        # branches alongside ``_failed``. Purely additive — see ``death_reason()``.
        self._death_reason: str | None = None
        self._thread = threading.Thread(
            target=self._run, name="discord-gateway", daemon=True
        )

    def start(self) -> None:
        """Start the bot thread and wait (up to 5s) for its event LOOP to come up.

        NOTE: a returned ``start()`` means only that the bot loop started — NOT that the
        gateway authenticated/connected. An invalid token logs CRITICAL and flips
        ``is_alive()`` to False asynchronously; callers must consult ``is_alive()`` (not the
        mere return of ``start()``) to know the bot is live.
        """
        self._thread.start()
        if not self._loop_started.wait(timeout=5.0):
            _log.warning("bot thread did not signal loop-started within 5s")

    def is_alive(self) -> bool:
        """True unless the bot thread has died in ``_run``.

        Returns False once a ``LoginFailure`` / unexpected crash has been caught in ``_run``
        (``_failed`` set) OR the underlying thread has exited. The host can use this to null
        out a confirmed-dead bot and skip a no-op ``stop()``.
        """
        return not self._failed and self._thread.is_alive()

    def death_reason(self) -> str | None:
        """Why the bot thread died, or ``None`` if it hasn't (D-22).

        Purely additive alongside :meth:`is_alive` (D-23) — one of :data:`REASON_LOGIN_FAILURE`
        (bad token) or :data:`REASON_CRASHED` (any other unexpected crash), set in ``_run``'s
        except branches. Lets a host park-loop branch programmatically on WHY the bot died
        instead of only scraping a CRITICAL log. The hub never respawns on either reason —
        that policy decision belongs to the consumer (D-21).
        """
        return self._death_reason

    def stop(self, timeout: float = 5.0) -> None:
        """Stop the bot: schedule ``client.close()`` cross-thread, then join.

        **Degrade-not-raise (D-28):** ``loop.is_running()`` is a fast path only, NOT a
        guarantee — the loop can close in the gap between that check and the schedule call
        below (the TOCTOU this guards against). ``stop()`` must NEVER raise, and the thread
        join below is ALWAYS reached — never early-return inside either except branch below.

        **Bind-before-schedule and cause-specific reclaim (HYG-03 / D-64):** ``coro`` is
        bound to a name BEFORE any scheduling attempt, so the coroutine object returned by
        ``self._client.close()`` is reachable on every failure path. The schedule and the
        await (``future.result()``) are split into two separate ``try`` blocks:

        - If scheduling itself fails (the TOCTOU race above — the loop closed before the
          schedule call ran), the coroutine was never scheduled, so it is explicitly
          reclaimed before logging. This reclaim is safe ONLY on this branch: a coroutine
          already live on the loop raises ``RuntimeError: cannot close a running
          coroutine`` if closed, so the await branch below must never do this.
        - If scheduling succeeds but ``future.result()`` raises or times out, ``coro`` is
          live on the loop and is left alone — the existing message is logged unchanged.

        The two branches log deliberately DISTINCT messages so an operator can tell "the
        loop died early" from "the client hung" — the same don't-conflate-two-causes
        posture DISC-07 takes in ``summon_panel``.
        """
        loop = self._loop
        if loop is not None and loop.is_running():
            coro = self._client.close()
            try:
                future = asyncio.run_coroutine_threadsafe(coro, loop)
            except Exception:  # noqa: BLE001 — never scheduled; reclaim best-effort
                coro.close()
                _log.warning(
                    "bot client.close() could not be scheduled (bot loop already closed)"
                )
            else:
                try:
                    future.result(timeout=timeout)
                except Exception:  # noqa: BLE001 — scheduled but await failed;
                    # coro is live on the loop, do NOT close it here
                    _log.warning("bot client.close() did not complete cleanly")
        self._thread.join(timeout=timeout)
        if self._thread.is_alive():
            _log.warning("bot thread did not stop within timeout")

    def _run(self) -> None:
        """Thread target: run the bot loop; isolate ALL failures here.

        On ANY failure the ``_failed`` flag is set so ``is_alive()`` reports a dead start,
        then the failure is SWALLOWED — it never propagates into the host thread (failure
        isolation).
        """
        try:
            asyncio.run(self._amain())
        except discord.LoginFailure:
            # Publish the reason BEFORE the liveness flag (WR-02): a host park-loop that
            # observes is_alive() == False (i.e. _failed) must never then read
            # death_reason() == None. Setting the reason first closes the cross-thread
            # interleaving window between these two writes.
            self._death_reason = REASON_LOGIN_FAILURE
            self._failed = True
            _log.critical(
                "invalid Discord token; inbound bot disabled, scheduler unaffected"
            )
        except Exception:  # noqa: BLE001 — die alone; never crash the process
            # Reason before liveness flag — see the WR-02 note above.
            self._death_reason = REASON_CRASHED
            self._failed = True
            _log.critical("inbound bot thread crashed; scheduler unaffected")

    async def _amain(self) -> None:
        """Bot loop entrypoint: record the loop, signal loop-started, then start the client."""
        self._loop = asyncio.get_running_loop()
        self._loop_started.set()
        async with self._client:
            await self._client.start(self._token)  # NOT the blocking Client.run helper
