"""``PanelKit`` — the generic persistent operator-panel view machinery (SEAM-07, D-03/D-04).

The reusable-module home of the app's persistent panel view. ``PanelKit`` owns the
generic, domain-agnostic mechanics:

- the persistent-view contract (``timeout=None``, all-static-``custom_id`` children,
  the build-time child-cap asserts, the single clone path ``build_render_view`` returning a
  :class:`PanelCloneView` gated + backstopped by the owning panel — FR-069),
- the **registry-derived command buttons** built FROM the Phase-26 ``CommandRegistry``
  (one :class:`CmdButton` per curated ``command_names`` entry),
- the **operator gate** (``interaction_check`` — bot reject with no ephemeral, non-operator
  reject with an identity-free ephemeral + the sole audit log),
- the per-callback **non-propagating failure-isolation envelope** + the ``View.on_error``
  backstop + ``_safe_error_edit`` (never re-raises),
- the ownership predicate (author + an **app-supplied marker**, D-04).

Everything app-specific is INJECTED at construction (the module's locked
constructor-injection-of-opaque-callables idiom — ``CommandRegistry(specs)`` /
``SchedulerEngine(scheduler)`` / ``ReloadEngine(validate=…)``):

- ``marker`` (D-04 — REQUIRED, no default; the module bakes no marker literal of its own),
- ``render`` (D-01 — the opaque app embed builder the module invokes but never inspects),
- ``contributors`` (D-03 — the app's item builders for its own cosmetic components; each
  is a clone factory the module re-invokes on every render),
- ``dispatch`` (the app closure that runs the per-tap fetch/dispatch off-loop and returns
  a generic :class:`DispatchOutcome`),
- ``selection`` (D-02 — the generic :class:`SelectedContext` holder),
- ``operator_id`` (D-06 — baked at construction; the v1 deferral is preserved).

THE LIVE-ROUTING TRAP (the highest-risk mechanism — clone-dead-after-first-tap): discord.py
routes component interactions by ``message_id`` FIRST, and ``edit_message(view=clone)`` binds
the clone to the panel message — so every tap AFTER the first render dispatches to the
clone's children, NOT the persistent ``add_view``-registered ``self``. A clone carrying a
plain ``discord.ui.Button``/``Select`` (whose base ``callback`` is a no-op ``pass`` in
discord.py 2.7.1) therefore goes DEAD after the first tap with no log. The cure: the clone
path rebuilds every child as a REAL callback-bearing item bound to ``self`` — the module
rebuilds its own :class:`CmdButton`s and RE-INVOKES each app contributor (never an
``isinstance`` check on an app component class). ``disabled`` is applied post-construction
(the item ctors take no ``disabled`` param). Because discord.py runs the gate of the view that
OWNS the tapped item, the clone is a :class:`PanelCloneView` whose ``interaction_check`` /
``on_error`` delegate to the canonical panel (FR-069) — a plain ``View`` clone would be
ungated after the first tap.
"""

from __future__ import annotations

import asyncio
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Awaitable, Callable, Self

import discord
import structlog

if TYPE_CHECKING:
    from yahir_reusable_bot.discord.selection import SelectedContext

__all__ = [
    "PanelKit",
    "PanelCloneView",
    "CmdButton",
    "ItemContributor",
    "DispatchOutcome",
]

_log = structlog.get_logger(__name__)

# Discord component caps the library does NOT enforce at construction — asserted here at
# build time so an overlong id/label fails LOUD here rather than as a generic HTTPException
# at send time. Generic Discord caps; name no app concept.
_MAX_CUSTOM_ID = 100
_MAX_LABEL = 80
_MAX_ROWS = 5
_MAX_OPTIONS = 25
_MAX_PER_ROW = 5
_MAX_CHILDREN = 25

# The transient cue shown on the single ack while the off-loop fetch runs.
_FETCHING_CUE = "⏳ Fetching…"
# Generic best-effort error copy for the failure-isolation path (identity-free).
_ERROR_REPLY = "Sorry — something went wrong."

# A contributor builds the app's items for ONE render. It is called once for the canonical
# (``add_view``'d) view and again on every clone-render, so it MUST return fresh
# callback-bearing items each call (the live-routing trap). It receives the generic
# selection holder so the app can re-derive option defaults from the current selection.
ItemContributor = Callable[["SelectedContext"], "list[discord.ui.Item]"]


@dataclass(frozen=True)
class DispatchOutcome:
    """The generic result of an injected ``dispatch`` call (the on_command fetch path).

    The app's ``dispatch`` closure owns the per-tap config read, the off-loop fetch, the
    arg adaptation, and any domain-error handling — and returns this neutral outcome:

    - ``reply`` — the app's surface-agnostic result the module hands to ``render`` to build
      the in-place embed (the success path).
    - ``error_message`` — when set (NOT ``None``), the app signalled a known, user-presentable
      error (e.g. an unknown selection): the module edits the panel content with this string
      and NO embed, exactly mirroring the v1 in-place error edit. ``reply`` is ignored.
    - ``render_arg`` — an OPAQUE per-tap render context the module forwards verbatim to
      ``render(reply, render_arg)`` but NEVER inspects. The app's ``dispatch`` closure carries
      whatever its render needs for THIS tap (e.g. a per-tap location, or ``None`` to suppress
      an indicator) so the render is bound to the tap rather than to shared mutable state — the
      cure for the cross-tap render race (no shared cell). The module stays domain-blind.
    """

    reply: Any = None
    error_message: str | None = None
    render_arg: Any = None


# The injected dispatch seam: ``await dispatch(name, selection)`` → a DispatchOutcome.
DispatchCallable = Callable[[str, "SelectedContext"], Awaitable[DispatchOutcome]]


def _refuse_dynamic_items(items: list[discord.ui.Item]) -> None:
    """THE one DynamicItem predicate: refuse any ``discord.ui.DynamicItem`` (or one nested
    in a container item).

    discord.py 2.7.1 ``ViewStore.add_view`` files a DynamicItem's ``custom_id`` template in a
    GLOBAL pattern map, and a matching tap is run by ``schedule_dynamic_item_call`` on a fresh
    ``View.from_message`` view: only the item's own ``interaction_check`` runs, never the
    owning ``PanelKit.interaction_check`` / ``on_error``. A DynamicItem child would therefore
    be usable by anyone who can see the panel. Every child path calls this (review r2): the
    contributor build, ``PanelKit.add_item`` / ``PanelCloneView.add_item``, the registration
    doors (``_require_panelkit``) and the registration point itself
    (``_start_listening_from_store``, the first call of ``ViewStore.add_view``). Raises
    ``TypeError``; the message names no id, user or marker.
    """
    for item in items:
        nodes: list[object] = [item]
        walk: Any = getattr(item, "walk_children", None)
        if walk is not None:
            nodes.extend(walk())  # container items (ActionRow / Container) nest children
        for node in nodes:
            if isinstance(node, discord.ui.DynamicItem):
                raise TypeError(
                    "PanelKit: a discord.ui.DynamicItem "
                    f"({type(node).__name__}) cannot be part of the panel. Dynamic items "
                    "are dispatched through discord.py's global pattern map and never pass "
                    "the panel's operator gate, so the panel takes static-custom_id items "
                    "only."
                )


# Review r2: the methods on discord.py 2.7.1's tap path that decide whether a tap reaches a
# callback (``ViewStore.add_view`` -> ``_start_listening_from_store``; ``dispatch_view`` ->
# ``_dispatch_item`` -> ``_scheduled_task`` -> ``interaction_check`` -> callback, errors ->
# ``on_error``) plus the child door ``add_item``. A PanelKit / PanelCloneView subclass may
# not replace any of them, on the class, on a base mixed in ahead of it, after definition
# or on the instance: the gate is fixed, so every tap passes ``PanelKit.interaction_check``.
_GATE_METHODS: tuple[str, ...] = (
    "interaction_check",
    "on_error",
    "_scheduled_task",
    "_dispatch_item",
    "_start_listening_from_store",
    "add_item",
)


def _replaced_gate_methods(target: object, originals: dict[str, object]) -> list[str]:
    """The gate methods ``target`` (a class or an instance) does not take from ``originals``
    (captured from PanelKit / PanelCloneView at import, so patching those classes counts)."""
    cls = target if isinstance(target, type) else type(target)
    own = {} if isinstance(target, type) else getattr(target, "__dict__", {})
    return [
        name
        for name in _GATE_METHODS
        if getattr(cls, name, None) is not originals.get(name) or name in own
    ]


def _refuse_gate_override(cls: type, originals: dict[str, object]) -> None:
    replaced = _replaced_gate_methods(cls, originals)
    if replaced:
        raise TypeError(
            f"{cls.__name__} may not override {', '.join(replaced)}: the panel's operator "
            "gate, error backstop and the dispatch path that runs them are fixed, so every "
            "tap passes PanelKit.interaction_check. Subclass without replacing them."
        )


def _assert_registrable(view: object) -> None:
    """The registration-point check (review r2): run by ``_start_listening_from_store``, the
    first call of discord.py 2.7.1 ``ViewStore.add_view`` — the one place every bind
    converges (``Client.add_view``, ``send(view=)``, ``edit_message(view=)``,
    ``edit_original_response(view=)``). Refuses a replaced gate (on the view, or on a
    clone's owner) and any DynamicItem among the children, before anything is filed."""
    if isinstance(view, PanelCloneView):
        owner = view._owner
        if not isinstance(owner, PanelKit):
            raise TypeError(
                "PanelCloneView: its owner must be a PanelKit (the operator-gated panel "
                f"view); got {type(owner).__name__}. Nothing was registered."
            )
        replaced = _replaced_gate_methods(view, _CLONE_GATE) + _replaced_gate_methods(
            owner, _PANELKIT_GATE
        )
    else:
        replaced = _replaced_gate_methods(view, _PANELKIT_GATE)
    if replaced:
        raise TypeError(
            f"{type(view).__name__}: the panel's operator gate is replaced "
            f"({', '.join(replaced)}). Nothing was registered."
        )
    walk: Any = getattr(view, "walk_children")
    _refuse_dynamic_items(list(walk()))


class CmdButton(discord.ui.Button):
    """A panel command button — a static-``custom_id`` button delegating to ``on_command``.

    Carries the registry command ``name``, the owning :class:`PanelKit`, and the bot-owned
    ``custom_id`` ``f"{marker}cmd:{name}"`` (marker injected, D-04). The label + optional
    emoji are passed in by the caller (``PanelKit`` reads them from app-supplied maps), kept
    as SEPARATE params so emoji is never concatenated into the label.
    """

    def __init__(
        self,
        name: str,
        panel: "PanelKit",
        *,
        marker: str,
        label: str,
        emoji: str | None,
        row: int,
    ) -> None:
        super().__init__(
            label=label,
            emoji=emoji,  # SEPARATE param, never concatenated into the label
            custom_id=f"{marker}cmd:{name}",
            style=discord.ButtonStyle.primary,
            row=row,
        )
        self._name = name
        self._panel = panel

    async def callback(self, interaction: discord.Interaction) -> None:
        await self._panel.on_command(interaction, self._name)


class PanelCloneView(discord.ui.View):
    """The render-clone view — gated by, and backstopped by, its owning :class:`PanelKit`.

    FR-069: discord.py 2.7.1 binds the view passed to ``edit_message`` /
    ``edit_original_response`` to the panel message, and ``View._scheduled_task`` runs the
    ``interaction_check`` and ``on_error`` of the view that OWNS the tapped item — i.e. this
    clone, not the ``add_view``'d canonical panel. A plain ``discord.ui.View`` clone would run
    the default ``interaction_check`` (``True``): after the operator's first tap anyone who
    can see the message could use every control, and a raising callback would skip the
    backstop. This class carries NO gate or backstop logic of its own — both methods are pure
    delegations to the owner, so there is exactly ONE gate and ONE backstop.

    ``timeout=None`` (persistence discipline). Build it through
    :meth:`PanelKit.build_render_view`, never by hand.
    """

    def __init__(self, owner: "PanelKit") -> None:
        super().__init__(timeout=None)
        self._owner = owner

    def __init_subclass__(cls) -> None:
        # Review r2: a subclass may not replace the delegating gate / backstop / dispatch path.
        _refuse_gate_override(cls, _CLONE_GATE)
        super().__init_subclass__()

    def add_item(self, item: discord.ui.Item[Any]) -> Self:
        """Refuse a ``DynamicItem`` before it joins the clone (review r2 1b): a callback that
        adds to ``self.view`` passes no registration door before ``edit_message``."""
        _refuse_dynamic_items([item])
        return super().add_item(item)

    def _start_listening_from_store(self, store: Any) -> None:
        _assert_registrable(self)  # the registration point (first call of add_view)
        super()._start_listening_from_store(store)

    @property
    def owner(self) -> "PanelKit":
        """The owning panel — a callback re-renders via
        ``self.view.owner.build_render_view()`` (never a hand-built View). The same recipe
        works when ``self.view`` is the canonical panel: ``PanelKit.owner`` is the panel."""
        return self._owner

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return await self._owner.interaction_check(interaction)

    async def on_error(
        self,
        interaction: discord.Interaction,
        error: Exception,
        item: discord.ui.Item,
    ) -> None:
        await self._owner.on_error(interaction, error, item)


class PanelKit(discord.ui.View):
    """The persistent operator-panel root (``timeout=None``, static-id children).

    The generic machinery; all app specifics are injected (see the module docstring). The
    command buttons are built from the injected ``registry`` over the curated
    ``command_names`` (resolving labels/emoji from the app-supplied maps); the app's own
    cosmetic items are built by the injected ``contributors``. The assembled child order is
    a load-bearing contract (the byte-frozen ``custom_id`` golden pins it): contributors
    and command buttons each declare their row, and the children are added contributors-then-
    command-buttons but sorted by row so the rendered order is row-stable.
    """

    def __init__(
        self,
        *,
        registry: Any,
        command_names: tuple[str, ...],
        marker: str,
        operator_id: int,
        selection: "SelectedContext",
        contributors: list[ItemContributor],
        # SURF-02 (D-62): arity-narrowed from the loose `Callable[..., discord.Embed]` —
        # `panelkit` always calls `render(reply, render_arg)` with exactly two positional
        # args (see `on_command` below), so this is arity-accurate and deliberately
        # type-vacuous: `render_arg` is an opaque per-tap context the module forwards but
        # never inspects, consistent with `DispatchOutcome.render_arg: Any` above. Pinned
        # by `tests/test_panelkit.py::test_render_annotation_is_arity_narrowed_to_two_positional_args`.
        render: Callable[[Any, Any], discord.Embed],
        dispatch: DispatchCallable,
        labels: dict[str, str],
        emoji: dict[str, str] | None = None,
        command_rows: dict[str, int],
    ) -> None:
        super().__init__(timeout=None)  # REQUIRED for persistence (Phase-18 discipline)
        # D-41 (DISC-06): fail LOUD at construction on an empty/whitespace-only marker —
        # cid.startswith("") is always True, so an unvalidated empty marker would make
        # is_owned_panel claim every bot-authored pin (summon_panel could then delete
        # unrelated pins). Placed BEFORE the collaborator assignments / _build_children /
        # _assert_layout so a bad marker never reaches child construction. A ValueError
        # (not assert) because this is genuine consumer-input validation that must
        # survive -O, matching MATCH-02's D-34 reasoning.
        if not marker or not marker.strip():
            raise ValueError(
                f"PanelKit marker must be a non-empty, non-whitespace string "
                f"(an empty marker makes cid.startswith(marker) match every "
                f"bot-authored pin); got {marker!r}"
            )
        # Required injected collaborators (no module default — the positive injection
        # assertion checks render/contributors/marker have no default).
        self._registry = registry
        self._command_names = command_names
        self._marker = marker
        self._operator_id = operator_id  # baked at construction (preserve v1 deferral)
        self._selection = selection
        self._contributors = contributors
        self._render = render
        self._dispatch = dispatch
        self._labels = labels
        self._emoji = emoji or {}
        self._command_rows = command_rows

        # Build the canonical children once (every custom_id must be registered at
        # add_view time — never add_item/remove_item post-registration, Phase-18).
        for item in self._build_children():
            self.add_item(item)

        self._assert_layout()

    # -- lifecycle: stop is final however it was called (review r1 C2) ---------- #

    def stop(self) -> None:
        """Stop the panel. Final, on or off the loop (see :meth:`is_finished`)."""
        self._stop_requested = True
        super().stop()

    def is_finished(self) -> bool:
        """``True`` once :meth:`stop` ran (or discord.py finished the view).

        discord.py 2.7.1 ``View.stop()`` can only resolve the internal stop future when one
        exists; a panel built AND stopped with no running loop has none, so the base
        ``is_finished()`` would stay ``False`` and ``build_client``'s arming would revive a
        stopped panel. Recording the stop makes it final: ``setup_hook`` skips arming and
        discord.py's ``add_view`` raises ``ValueError('View is already finished.')``.
        """
        return getattr(self, "_stop_requested", False) or super().is_finished()

    # -- the gate is fixed; every child and every registration is checked (review r2) -- #

    def __init_subclass__(cls) -> None:
        """A subclass may not replace a gate method (``_GATE_METHODS``): it is refused with
        ``TypeError`` at class definition. A subclass that keeps them is allowed."""
        _refuse_gate_override(cls, _PANELKIT_GATE)
        super().__init_subclass__()

    def add_item(self, item: discord.ui.Item[Any]) -> Self:
        """Refuse a ``DynamicItem`` (or a container holding one) before it joins the panel."""
        _refuse_dynamic_items([item])
        return super().add_item(item)

    def _start_listening_from_store(self, store: Any) -> None:
        """discord.py 2.7.1 ``ViewStore.add_view`` calls this FIRST, for every registration
        of this view; refusing here files nothing (no pattern, no dispatch entry)."""
        _assert_registrable(self)
        super()._start_listening_from_store(store)

    @property
    def owner(self) -> "PanelKit":
        """The panel itself — so ``self.view.owner.build_render_view()`` works from any
        callback, whether ``self.view`` is this canonical panel (``add_view``'d, after a
        summon or a restart) or a :class:`PanelCloneView` (whose ``owner`` is this panel)."""
        return self

    # -- child assembly -------------------------------------------------------- #

    def _build_command_buttons(self) -> list[discord.ui.Item]:
        """Build the registry-derived command buttons (the module-owned control surface).

        One :class:`CmdButton` per curated ``command_names`` entry, each resolved through the
        injected ``registry`` (a missing name fails LOUD here at construction rather than at
        send time). The button's label/emoji come from the app-supplied maps; its row from
        the app-supplied ``command_rows`` contract.
        """
        by_name = getattr(self._registry, "by_name", {})
        buttons: list[discord.ui.Item] = []
        for name in self._command_names:
            assert name in by_name, (  # noqa: S101 — build-time allow-list guard
                f"panel curated command {name!r} is not in the registry — a rename "
                f"broke the panel layout"
            )
            buttons.append(
                CmdButton(
                    name,
                    self,
                    marker=self._marker,
                    label=self._labels[name],
                    emoji=self._emoji.get(name),
                    row=self._command_rows[name],
                )
            )
        return buttons

    def _build_children(self) -> list[discord.ui.Item]:
        """Assemble the full child set: command buttons + contributor items, row-ordered.

        The module's command buttons and every app contributor's items are gathered, then
        STABLE-sorted by ``row`` so the assembled order reproduces today's snapshot
        byte-for-byte (Select row 0 → command rows 1-2 → grid rows 3-4). Within a row the
        relative order is the order produced here (contributors are invoked in the order the
        app supplied them; command buttons follow the curated ``command_names`` order).
        """
        items: list[discord.ui.Item] = []
        # App contributors first (they own rows 0 and 3-4), then the module command buttons
        # (rows 1-2); the stable row sort below interleaves them into the canonical order.
        for contributor in self._contributors:
            items.extend(contributor(self._selection))
        # Review r1 A1: refuse DynamicItem children BEFORE any add_item (canonical build AND
        # every clone render, since both come through here) — they would bypass the gate.
        _refuse_dynamic_items(items)
        items.extend(self._build_command_buttons())
        items.sort(key=lambda c: (c.row if c.row is not None else _MAX_ROWS))
        return items

    # -- build-time layout guard ---------------------------------------------- #

    def _assert_layout(self) -> None:
        """Build-time layout guard — assert the FULL panel fits Discord's caps."""
        self._assert_layout_children(self.children)

    def _assert_layout_children(self, children: Any) -> None:
        """Assert an arbitrary child set fits Discord's caps (the load-bearing guard).

        Split out so a dedicated overflow test can drive a hand-built over-cap child set
        WITHOUT going through ``add_item`` (which raises its own ``ValueError`` for the
        per-row / total caps before this guard runs).
        """
        rows = {child.row for child in children if child.row is not None}
        assert len(rows) <= _MAX_ROWS, (  # noqa: S101
            f"panel uses {len(rows)} rows (>{_MAX_ROWS})"
        )
        per_row = Counter(child.row for child in children if child.row is not None)
        for row, count in per_row.items():
            assert count <= _MAX_PER_ROW, (  # noqa: S101
                f"panel row {row} has {count} children (>{_MAX_PER_ROW} per row)"
            )
        assert len(children) <= _MAX_CHILDREN, (  # noqa: S101
            f"panel has {len(children)} children (>{_MAX_CHILDREN} total)"
        )
        for child in children:
            options = getattr(child, "options", None)
            if options is not None:
                assert len(options) <= _MAX_OPTIONS, (  # noqa: S101
                    f"panel Select has {len(options)} options (>{_MAX_OPTIONS})"
                )
            custom_id = getattr(child, "custom_id", None)
            assert custom_id is not None and len(custom_id) <= _MAX_CUSTOM_ID, (  # noqa: S101
                f"panel child custom_id {custom_id!r} exceeds {_MAX_CUSTOM_ID} chars"
            )
            label = getattr(child, "label", None)
            if label is not None:
                assert len(label) <= _MAX_LABEL, (  # noqa: S101
                    f"panel child label {label!r} exceeds {_MAX_LABEL} chars"
                )

    # -- ownership predicate (marker-bound, D-04) ------------------------------ #

    def is_owned_panel(
        self, msg: discord.Message, bot_user: discord.abc.User
    ) -> bool:
        """Return True iff ``msg`` is a panel THIS bot owns (author + injected marker).

        Two conditions, both required (author-alone would risk deleting an unrelated pinned
        bot message): the message was authored by the bot (snowflake ``.id`` match), AND some
        child component carries a ``custom_id`` starting with the injected ``marker`` (the
        unforgeable static marker only the panel's children carry). The walk is defensive
        (``getattr`` everywhere) so an unexpected component shape can't crash the bot thread.
        """
        return is_owned_panel(msg, bot_user, marker=self._marker)

    # -- operator gate (relocated verbatim; operator_id injected) -------------- #

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        """The single operator gate — runs before EVERY child callback.

        Rejects any absent user, any bot (defense-in-depth), and any non-operator. The
        non-operator reject is a SINGLE byte-exact identity-free ephemeral
        ``send_message`` (which suppresses the foreign user's "interaction failed" toast
        and physically cannot edit the shared panel) plus an explicit reject log — that
        log is the SOLE audit record (a clean ``return False`` does NOT route through
        ``on_error``). The reject copy never interpolates the user / custom_id / command /
        operator.

        D-40 (DISC-05): ``interaction.user``'s absence sentinel in discord.py 2.7.1 is
        ``discord.utils.MISSING`` (a distinct object, falsy but NOT ``None``) — the guard
        below is a FALSY check (``if not interaction.user:``), not an identity (``is
        None``) check, so it catches both ``None`` and ``MISSING`` alike. No ephemeral ack
        is sent (there is no user to ack); the reject log matches every other reject
        path's audit-log contract.
        """
        if not interaction.user:
            _log.info(
                "panel reject (no user)",
                custom_id=(interaction.data or {}).get("custom_id"),
            )
            return False
        if interaction.user.bot:
            # INTENTIONAL asymmetry: a bot actor gets NO ephemeral ack (it needs no
            # human-readable feedback); Discord's "interaction failed" toast fires on the
            # triggering client. The reject log is still emitted so EVERY reject path leaves
            # an audit record. Do NOT "fix" this into a double-ack.
            _log.info(
                "panel reject (bot)",
                user_id=interaction.user.id,
                custom_id=(interaction.data or {}).get("custom_id"),
            )
            return False
        if interaction.user.id != self._operator_id:
            _log.info(
                "panel reject (non-operator)",
                user_id=interaction.user.id,
                custom_id=(interaction.data or {}).get("custom_id"),
            )
            await interaction.response.send_message(
                "This panel is in use by someone else.",  # generic, identity-free
                ephemeral=True,
            )
            return False
        return True

    # -- command callback (registry dispatch; render injected) ----------------- #

    async def on_command(self, interaction: discord.Interaction, name: str) -> None:
        """Dispatch a tapped command through the injected ``dispatch`` and render in place.

        The single-ack contract: exactly ONE ``interaction.response.*`` call — the
        ``edit_message`` cue/ack that disables every component to neutralize double-taps —
        BEFORE the off-loop fetch; the result then lands via ``edit_original_response`` (the
        followup path, never a second ``response.*`` which would raise
        ``InteractionResponded``). The injected ``dispatch`` closure owns the per-tap config
        read (``holder.current()``), the off-loop fetch, the arg adaptation, and the domain
        error catch — returning a generic :class:`DispatchOutcome`. The whole body's outer
        non-propagating envelope wraps everything so a raising handler can never cross into
        the gateway loop / scheduler thread.
        """
        try:
            # ① the SINGLE response.* call — acks (<3s), shows the cue, disables every
            # component (double-tap guard) on the always-visible full panel.
            await interaction.response.edit_message(
                content=_FETCHING_CUE,
                view=self.build_render_view(disabled=True),
            )
            outcome = await self._dispatch(name, self._selection)
            if outcome.error_message is not None:
                # Generic-but-helpful in-place edit (the valid options live in the message).
                await interaction.edit_original_response(
                    content=outcome.error_message,
                    embed=None,
                    view=self.build_render_view(),
                )
                return
            # ② result lands via the FOLLOWUP path — the injected render builds the embed
            # from the reply + the OPAQUE per-tap ``render_arg`` the dispatch carried back
            # (the app draws its own indicator line). Binding the render context to THIS
            # tap's outcome (not shared state) is what eliminates the cross-tap render race.
            await interaction.edit_original_response(
                content=None,
                embed=self._render(outcome.reply, outcome.render_arg),
                view=self.build_render_view(),
            )
        except Exception:  # noqa: BLE001 — non-propagating (failure isolation)
            _log.exception(
                "panel command callback failed", custom_id=f"{self._marker}cmd:{name}"
            )
            await self._safe_error_edit(interaction)

    # -- failure-isolation backstop (relocated verbatim) ----------------------- #

    async def on_error(
        self,
        interaction: discord.Interaction,
        error: Exception,
        item: discord.ui.Item,
    ) -> None:
        """The ``View.on_error`` backstop — the LAST line of failure isolation.

        The per-callback ``try/except`` is the primary boundary; this override backstops any
        callback exception that escapes it (the dead-button case). Logs in structlog format,
        attempts a best-effort generic in-place answer, and NEVER re-raises.
        """
        _log.exception(
            "panel view on_error backstop",
            custom_id=getattr(item, "custom_id", None),
        )
        await self._safe_error_edit(interaction)

    # -- the single clone path (re-invokes contributors; no isinstance; gated) -- #

    def build_render_view(self, *, disabled: bool = False) -> PanelCloneView:
        """Build a fresh render-clone — the SINGLE child-cloning path (the live-routing fix).

        PUBLIC: any code that re-renders the panel message (the module's own ack / result /
        error edits, AND a consumer contributor such as a select that edits the message in
        place) must attach the view this returns — never a hand-built ``discord.ui.View``,
        which would bind an UNGATED view to the panel message (FR-069).

        It returns a :class:`PanelCloneView` (``timeout=None``) whose ``interaction_check``
        and ``on_error`` delegate to ``self`` — the one operator gate and the one backstop —
        carrying REAL callback-bearing clones of EVERY child, with one knob (``disabled``).

        It NEVER mutates the registered persistent view (``self``): the canonical view keeps
        all its children (so ``add_view`` registers every ``custom_id`` and post-restart taps
        route); this only produces the message-bound clone.

        THE LIVE-ROUTING TRAP: the clone MUST carry the REAL callback-bearing items, NOT plain
        ``discord.ui.Button``/``Select`` (whose base ``callback`` is a no-op ``pass``).
        discord.py binds THIS clone to the panel message, so every tap after the first render
        dispatches to the clone's children — and through the clone's own gate, hence the
        delegating subclass. The cure for the items: rebuild the module's own command buttons
        AND re-invoke each app contributor (which returns fresh callback-bearing items bound to
        the app's own handlers) — never an ``isinstance`` check against an app component class.
        ``disabled`` is applied post-construction (the item ctors take no ``disabled`` param).

        CALL IT ON THE BOT LOOP (review r1 C1): discord.py 2.7.1 gives a view its internal
        stop future only when built under a running loop; a clone built off-loop would be
        bound to the message yet drop every tap silently. Off-loop it raises
        ``RuntimeError`` before building anything. Every real caller (an interaction
        callback, ``summon_panel``'s factory) already runs on the bot loop.
        """
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            raise RuntimeError(
                "PanelKit.build_render_view must be called on the bot's running event loop "
                "(e.g. inside an interaction callback); a clone built off-loop would drop "
                "every tap silently."
            ) from None
        view = PanelCloneView(self)
        for clone in self._build_children():
            # Applied post-construction — the callback-bearing items take no ``disabled``
            # ctor param; a disabled child still renders but cannot be tapped.
            clone.disabled = disabled
            view.add_item(clone)
        return view

    def _build_clone_view(self, *, disabled: bool = False) -> PanelCloneView:
        """DEPRECATED back-compat private alias of :meth:`build_render_view` (same single,
        gated path). Use ``build_render_view``; this alias is kept through v0.4.x."""
        return self.build_render_view(disabled=disabled)

    async def _safe_error_edit(self, interaction: discord.Interaction) -> None:
        """Best-effort generic in-place error answer — never re-raises.

        By the time a callback's envelope reaches here the single ``edit_message`` ack has
        almost always already fired, so the surface is the followup path:
        ``edit_original_response`` edits the panel message in place without a second
        ``response.*`` ack. If the interaction was somehow NOT yet acked, fall back to
        ``response.send_message`` ephemeral. The WHOLE helper is wrapped so a failed error
        reply (expired token, network) is swallowed — a best-effort answer must never
        re-raise into the gateway loop.
        """
        try:
            try:
                # Attach a fresh gated clone (NOT the raw persistent ``self``, NOT a plain
                # View): the clone carries REAL callback-bearing items bound to the panel and
                # delegates its gate/backstop to ``self`` (FR-069), so the message-bound error
                # view still routes live AND stays operator-gated. Callback routing on the persistent ``self``
                # (add_view) is unaffected; this only re-renders the message.
                await interaction.edit_original_response(
                    content=_ERROR_REPLY,
                    embed=None,
                    view=self.build_render_view(),
                )
            except Exception:  # noqa: BLE001
                if not interaction.response.is_done():
                    await interaction.response.send_message(
                        _ERROR_REPLY, ephemeral=True
                    )
                else:
                    _log.exception("panel error reply failed")
        except Exception:  # noqa: BLE001 — best-effort error reply; never re-raise
            _log.exception("panel error reply failed")


def is_owned_panel(
    msg: discord.Message, bot_user: discord.abc.User, *, marker: str
) -> bool:
    """Module-level ownership predicate (author + app-supplied ``marker``).

    The free function the summon orchestration binds the marker into (so the summon scan and
    ``PanelKit.is_owned_panel`` share one implementation). Both conditions required: the
    message was authored by the bot (snowflake ``.id`` match), AND some child carries a
    ``custom_id`` starting with ``marker``. Defensive ``getattr`` throughout — an unexpected
    component shape is skipped, never raised on.
    """
    author_id = getattr(msg.author, "id", None)
    bot_id = getattr(bot_user, "id", None)
    if author_id is None or bot_id is None or author_id != bot_id:
        return False
    for row in msg.components:
        for child in getattr(row, "children", []):
            cid = getattr(child, "custom_id", None)
            if cid is not None and cid.startswith(marker):
                return True
    return False


def _require_panelkit(view: object, door: str) -> PanelKit:
    """The ONE registration-door enforcement point for the operator gate (review r1 A, r2).

    Every hub door that binds a caller-supplied view to Discord calls this first:
    ``summon_panel`` (the ``panel_factory()`` result it posts) and ``build_client``'s
    ``setup_hook`` (the view it ``add_view``s). It validates the WHOLE view:

    - it is a ``PanelKit`` (a plain View carries discord.py's allow-all ``interaction_check``);
    - its gate is PanelKit's own: no ``_GATE_METHODS`` entry is replaced on its class, on a
      base mixed in ahead of PanelKit, after definition, or on the instance (a subclass that
      keeps them is allowed);
    - no child, at any depth (``walk_children``), is a ``discord.ui.DynamicItem``.

    Raises ``TypeError`` (identity-free: only the door, the type and the method names). At
    ``summon_panel`` that is before any Discord I/O; at ``setup_hook`` it is before arming,
    ``add_view`` and the gateway connect (the login HTTP call has already run there).
    ``_start_listening_from_store`` repeats the gate and DynamicItem checks at the
    registration point itself, for binds no door sees (a clone in a callback).
    Returns the checked view, typed ``PanelKit``.
    """
    if not isinstance(view, PanelKit):
        raise TypeError(
            f"{door} a PanelKit (the operator-gated panel view); got "
            f"{type(view).__name__}. Nothing was registered or posted."
        )
    replaced = _replaced_gate_methods(view, _PANELKIT_GATE)
    if replaced:
        raise TypeError(
            f"{door} a PanelKit with its own operator gate; got {type(view).__name__} with "
            f"{', '.join(replaced)} replaced. Nothing was registered or posted."
        )
    _refuse_dynamic_items(list(view.walk_children()))
    return view


# The gate methods as defined at import (review r2): every check compares against these, so
# patching PanelKit / PanelCloneView themselves after import is detected too.
_PANELKIT_GATE: dict[str, object] = {n: getattr(PanelKit, n) for n in _GATE_METHODS}
_CLONE_GATE: dict[str, object] = {n: getattr(PanelCloneView, n) for n in _GATE_METHODS}
