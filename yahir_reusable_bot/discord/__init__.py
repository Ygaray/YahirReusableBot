"""The reusable Discord *adapter* — gateway + persistent-view machinery (SEAM-07).

The adapter layer one level up from the channel-agnostic core (SMS/Slack have no
buttons, so this is not core plumbing). Exports the generic, domain-agnostic Discord
plumbing an app wires its own cosmetics + ``render`` into:

- :class:`SelectedContext` — the generic ``[I]`` holder for the panel's selected item
  (an app parameterizes it with its own item type, e.g. ``SelectedContext[str]``).
- :class:`PanelKit` — the persistent-view machinery + registry-derived command buttons +
  ownership test + clone path; ``marker`` / ``render`` / ``contributors`` are injected.
- :class:`PanelCloneView` — the message-bound render clone ``PanelKit.build_render_view``
  returns; its gate and error backstop delegate to the owning panel.
  Both classes are final: defining a subclass raises ``TypeError`` (class statement, ``type()``,
  a cooperative mixin), every check also requires the exact class, and the hub binds only clones.
- :class:`BotThread` + :func:`build_client` — the gateway thread+own-loop + persistent-view
  registration + the create-before-delete summon orchestration.
- :func:`slot_contributor` + :class:`TapContext` + :class:`TapError` — operator-gated slot buttons; on_tap
  gets a ``TapContext`` that hands app code no discord.py object, and every failure is one text-only
  ``TapError`` (HA-1).
- :func:`registration_proof` + :meth:`BotThread.registration_mismatches` — what build_client did not install
  (or installed and is now gone or changed), as text, compared for equality with its record (HA-2).

Every name re-exported here is generic adapter vocabulary; the module names no app domain
concept and bakes no marker literal of its own — the app supplies those at its composition
root (the Phase-25 ``build_runtime``).
"""

from __future__ import annotations

from yahir_reusable_bot.discord.gateway import BotThread, build_client, summon_panel
from yahir_reusable_bot.discord.panelkit import PanelCloneView, PanelKit
from yahir_reusable_bot.discord.registration import registration_proof
from yahir_reusable_bot.discord.selection import SelectedContext
from yahir_reusable_bot.discord.slots import TapContext, TapError, slot_contributor

__all__ = [
    "BotThread",
    "build_client",
    "PanelCloneView",
    "PanelKit",
    "registration_proof",
    "SelectedContext",
    "slot_contributor",
    "summon_panel",
    "TapContext",
    "TapError",
]
