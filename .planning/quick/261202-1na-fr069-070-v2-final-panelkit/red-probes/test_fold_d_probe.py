"""Item-check fold d probe (planner, test-only; N1): the shape of row R57 and of mutation proof MP19, run against
e1513f5 code (a detached e1513f5 worktree, this file copied into its tests/) to record R57's red reason and to show,
on a prototype of the mandated A-39 line, that the exact-type clause refuses both params and that the `isinstance`
form MP19 puts back constructs both. Fakes only (discord.py 2.7.1), synthetic ids, no network. Imports no v2-only
name.

Neutral wording (S-489): "a type made past finality" = a class made through a base whose __init_subclass__ does not
chain (`_Swallow`), so `isinstance` accepts its objects although the class is not exactly PanelKit / PanelCloneView.
R57 reaches `PanelCloneView.__init__` itself: [clone-mixin] only the `type(self)` half can refuse (the owner is an
exact PanelKit); [owner-mixin] only the `type(owner)` half can refuse (the class is exactly PanelCloneView).
"""
from __future__ import annotations

import asyncio
import sys
from typing import Any

import discord
import pytest

sys.path.insert(0, "tests")
from test_panel_gate_one_door import _kwargs, _Probe  # noqa: E402

from yahir_reusable_bot.discord.panelkit import DispatchOutcome, PanelCloneView, PanelKit  # noqa: E402

KINDS = ["clone-mixin", "owner-mixin"]


class _Swallow:
    """A base whose __init_subclass__ does not chain (as in R53/R54)."""

    def __init_subclass__(cls, **kw: Any) -> None:
        pass


async def _allow(self: Any, interaction: Any) -> bool:
    return True


def _panel_kwargs(hits: list[int]) -> dict[str, Any]:
    kw = _kwargs([lambda sel: [_Probe(hits)]])

    async def _ok(name: str, selection: Any) -> DispatchOutcome:
        return DispatchOutcome(reply="r")

    kw["dispatch"] = _ok
    return kw


def _construct(kind: str) -> str:
    """Build the R57 subject on the running loop; return "constructed" or "refused at construction"."""

    async def _main() -> str:
        hits: list[int] = []
        if kind == "clone-mixin":
            cls: Any = type("_S", (_Swallow, PanelCloneView), {})  # skips PanelCloneView.__init_subclass__
            owner: Any = PanelKit(**_panel_kwargs(hits))  # an exact PanelKit
        else:
            cls = PanelCloneView  # the exact class
            owner = type("_P", (_Swallow, PanelKit), {"interaction_check": _allow})(**_panel_kwargs(hits))
        try:
            cls(owner)
        except TypeError:
            return "refused at construction"
        return "constructed"

    return asyncio.run(_main())


# ---------------------------------------------------------------------------------- #
# R57: PanelCloneView.__init__ refuses a type made past finality on either side (red on e1513f5)


@pytest.mark.parametrize("kind", KINDS)
def test_R57_panelclone_init_refuses_a_type_made_past_finality(kind: str) -> None:
    outcome = _construct(kind)
    assert outcome == "refused at construction", f"{kind} at construction: {outcome}"


# ---------------------------------------------------------------------------------- #
# MP19 prototype: the mandated A-39 clause vs the `isinstance` form MP19 restores, patched onto e1513f5's class


def _proto_init(form: str) -> Any:
    def __init__(self: Any, owner: Any) -> None:
        if form == "exact":  # A-39: `if type(self) is not PanelCloneView or type(owner) is not PanelKit:`
            refuse = type(self) is not PanelCloneView or type(owner) is not PanelKit
        else:  # MP19: the same clause with isinstance
            refuse = not isinstance(self, PanelCloneView) or not isinstance(owner, PanelKit)
        if refuse:
            raise TypeError("PanelCloneView: prototype refusal. Nothing was built.")
        discord.ui.View.__init__(self, timeout=None)
        self._owner = owner

    return __init__


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("form", ["exact", "isinstance"])
def test_MP19_prototype_init_clause(form: str, kind: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(PanelCloneView, "__init__", _proto_init(form))
    outcome = _construct(kind)
    assert outcome == "refused at construction", f"{kind} at construction: {outcome} (form {form})"


@pytest.mark.parametrize("form", ["exact", "isinstance"])
def test_MP19_prototype_controls(form: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Both forms build an exact clone of an exact PanelKit and refuse R11's non-PanelKit owners, so R11 alone cannot
    tell them apart (the gap N1 names)."""
    monkeypatch.setattr(PanelCloneView, "__init__", _proto_init(form))

    async def _main() -> list[str]:
        good = PanelKit(**_panel_kwargs([]))
        got = []
        for owner in (good, discord.ui.View(timeout=None), None, object()):
            try:
                PanelCloneView(owner)
                got.append("constructed")
            except TypeError:
                got.append("refused")
        return got

    assert asyncio.run(_main()) == ["constructed", "refused", "refused", "refused"]
