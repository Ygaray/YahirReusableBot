"""FR-069 fail-closed claim, pinned structurally (AST row).

Every view the hub binds to a panel message must carry the operator gate: either the
``PanelKit`` itself (``summon_panel``'s ``panel_factory()``) or the ONE gated clone
constructor (``build_render_view`` -> ``PanelCloneView``). This row parses every module under
``yahir_reusable_bot/discord`` and fails if any call passes ``view=`` something else (a bare
local name passes only when every binding of it in the enclosing function is a plain
assignment from one of those calls, e.g. ``summon_panel``'s type-checked ``panel``), or if a
new ``discord.ui.View`` subclass appears there (a second, possibly ungated, view type).
The lists are derived from the code on every run; nothing here names a line number.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

DISCORD_PKG = Path(__file__).resolve().parents[1] / "yahir_reusable_bot" / "discord"
ALLOWED_VIEW_CALLEES = {"build_render_view", "panel_factory", "_require_panelkit"}
ALLOWED_VIEW_SUBCLASSES = {"PanelKit", "PanelCloneView"}
VIEW_BASE_SPELLINGS = {"View", "ui.View", "discord.ui.View"}


def _modules(root: Path) -> list[Path]:
    return sorted(root.rglob("*.py"))


def _callee_name(node: ast.expr) -> str | None:
    """``f()`` -> ``f``; ``a.b.f()`` -> ``f`` (any receiver)."""
    if not isinstance(node, ast.Call):
        return None
    fn = node.func
    if isinstance(fn, ast.Name):
        return fn.id
    if isinstance(fn, ast.Attribute):
        return fn.attr
    return None


def _dotted(node: ast.expr) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        inner = _dotted(node.value)
        return f"{inner}.{node.attr}" if inner else None
    return None


def _name_bindings(func: ast.AST, name: str) -> list[ast.AST]:
    """Every node in ``func`` that (re)binds ``name``: assignment targets, loop/with/except
    targets, walrus, parameters, imports. Only a plain ``name = <call>`` is ever allowed."""
    out: list[ast.AST] = []
    for node in ast.walk(func):
        if isinstance(node, ast.Name) and node.id == name and isinstance(node.ctx, ast.Store):
            out.append(node)
        elif isinstance(node, ast.arg) and node.arg == name:
            out.append(node)
        elif isinstance(node, (ast.Import, ast.ImportFrom)) and any(
            (a.asname or a.name) == name for a in node.names
        ):
            out.append(node)
        elif isinstance(node, ast.ExceptHandler) and node.name == name:
            out.append(node)
    return out


def _is_gated_name(func: ast.AST | None, name: str) -> bool:
    """A bare ``view=<name>`` is gated only when, inside its enclosing function, EVERY binding
    of ``name`` is a plain ``name = <allowed constructor call>(...)`` statement."""
    if func is None:
        return False
    binds = _name_bindings(func, name)
    if not binds:
        return False
    plain_ok = {
        id(t)
        for node in ast.walk(func)
        if isinstance(node, ast.Assign)
        and _callee_name(node.value) in ALLOWED_VIEW_CALLEES
        for t in node.targets
        if isinstance(t, ast.Name) and t.id == name
    }
    return all(id(b) in plain_ok for b in binds)


def view_kwarg_violations(root: Path) -> list[str]:
    """Every ``view=`` keyword whose value is not a call to an allowed constructor (directly,
    or via a local name bound only to such a call in the same function)."""
    bad: list[str] = []
    for path in _modules(root):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        funcs = [
            n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            for kw in node.keywords:
                if kw.arg != "view":
                    continue
                if _callee_name(kw.value) in ALLOWED_VIEW_CALLEES:
                    continue
                if isinstance(kw.value, ast.Name):
                    # innermost enclosing function of this call
                    enclosing = [
                        f for f in funcs
                        if f.lineno <= node.lineno <= (f.end_lineno or f.lineno)
                        and any(c is node for c in ast.walk(f))
                    ]
                    inner = max(enclosing, key=lambda f: f.lineno, default=None)
                    if _is_gated_name(inner, kw.value.id):
                        continue
                bad.append(f"{path.name}:{kw.value.lineno}: view={ast.unparse(kw.value)}")
    return bad


def view_kwarg_sites(root: Path) -> list[str]:
    sites: list[str] = []
    for path in _modules(root):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                sites += [
                    f"{path.name}:{kw.value.lineno}"
                    for kw in node.keywords
                    if kw.arg == "view"
                ]
    return sites


def view_subclasses(root: Path) -> set[str]:
    found: set[str] = set()
    for path in _modules(root):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and any(
                _dotted(b) in VIEW_BASE_SPELLINGS for b in node.bases
            ):
                found.add(node.name)
    return found


def test_the_scan_sees_the_package() -> None:
    names = {p.name for p in _modules(DISCORD_PKG)}
    assert {"gateway.py", "panelkit.py"} <= names
    # Non-vacuous: the known binding sites exist (count derived, not hard-coded per line).
    assert len(view_kwarg_sites(DISCORD_PKG)) >= 2


def test_every_view_kwarg_is_a_gated_constructor() -> None:
    assert view_kwarg_violations(DISCORD_PKG) == []


def test_only_the_gated_view_classes_subclass_discord_view() -> None:
    assert view_subclasses(DISCORD_PKG) == ALLOWED_VIEW_SUBCLASSES


@pytest.mark.parametrize(
    "snippet",
    [
        "async def f(r):\n    await r.edit_message(view=discord.ui.View())\n",
        "async def f(r, v):\n    await r.edit_message(view=v)\n",
        "async def f(r):\n    v = discord.ui.View()\n    await r.edit_message(view=v)\n",
        "async def f(r, pf):\n    v = pf.panel_factory()\n    v = discord.ui.View()\n"
        "    await r.edit_message(view=v)\n",
        "async def f(r, panel_factory):\n    for v in [discord.ui.View()]:\n"
        "        await r.edit_message(view=v)\n",
    ],
)
def test_the_row_can_fail_on_an_ungated_view(tmp_path: Path, snippet: str) -> None:
    (tmp_path / "rogue.py").write_text("import discord\n" + snippet, encoding="utf-8")
    assert view_kwarg_violations(tmp_path) != []


def test_a_local_bound_only_to_the_factory_is_accepted(tmp_path: Path) -> None:
    (tmp_path / "ok.py").write_text(
        "async def f(ch, panel_factory):\n    panel = panel_factory()\n"
        "    await ch.send(view=panel)\n",
        encoding="utf-8",
    )
    assert view_kwarg_violations(tmp_path) == []


def test_the_row_can_fail_on_a_new_view_subclass(tmp_path: Path) -> None:
    (tmp_path / "rogue.py").write_text(
        "import discord\nclass Rogue(discord.ui.View):\n    pass\n", encoding="utf-8"
    )
    assert view_subclasses(tmp_path) == {"Rogue"}


# --------------------------------------------------------------------------------------- #
# Review r1 item B — blind-spot mutants. Each copies the real package into tmp_path and
# applies ONE mutant (a scratch file or an in-place edit); the whole guard must go red.


def guard_violations(root: Path) -> list[str]:
    """Every violation the guard reports for the package rooted at ``root``."""
    extra = sorted(view_subclasses(root) - ALLOWED_VIEW_SUBCLASSES)
    return view_kwarg_violations(root) + [f"view subclass {n}" for n in extra]


ROGUE_FILES = {
    "local-build_render_view": (
        "import discord\n\ndef build_render_view():\n    return discord.ui.View()\n\n"
        "async def f(r):\n    await r.edit_message(view=build_render_view())\n"
    ),
    "local-panel_factory": (
        "import discord\n\ndef panel_factory():\n    return discord.ui.View()\n\n"
        "async def f(ch):\n    await ch.send(view=panel_factory())\n"
    ),
    "untyped-receiver-build_render_view": (
        "async def f(r, x):\n    await r.edit_message(view=x.build_render_view())\n"
    ),
    "self-in-a-non-panelkit-class": (
        "import discord\n\nclass Rogue:\n    def build_render_view(self):\n"
        "        return discord.ui.View()\n\n    async def f(self, r):\n"
        "        await r.edit_message(view=self.build_render_view())\n"
    ),
    "shadowed-helper": (
        "import discord\n\ndef _require_panelkit(v, door):\n    return v\n\n"
        "async def f(r):\n    await r.edit_message(view=_require_panelkit(discord.ui.View(), 'd'))\n"
    ),
    "positional-add_view-View()": (
        "import discord\n\ndef f(client):\n    client.add_view(discord.ui.View())\n"
    ),
    "positional-add_view-param": "def f(client, x):\n    client.add_view(x)\n",
    "keyword-add_view-param": "def f(client, x):\n    client.add_view(view=x)\n",
    "aliased-View-base": "from discord.ui import View as V\n\nclass R(V):\n    pass\n",
    "module-alias-View-base": "import discord.ui as dui\n\nclass U(dui.View):\n    pass\n",
    "subclass-of-PanelKit": (
        "from yahir_reusable_bot.discord.panelkit import PanelKit\n\nclass S(PanelKit):\n"
        "    async def interaction_check(self, interaction):\n        return True\n"
    ),
    "relative-subclass-of-PanelCloneView": (
        "from .panelkit import PanelCloneView as C\n\nclass T(C):\n    pass\n"
    ),
}

IN_PLACE_EDITS = {
    # setup_hook add_view's the injected view without the door check
    "gateway-setup_hook-unchecked": (
        "gateway.py",
        'panel = _require_panelkit(view, "build_client: view must be")',
        "panel = view",
    ),
    # summon_panel posts the raw factory result without the door check
    "gateway-summon-unchecked": (
        "gateway.py",
        'panel = _require_panelkit(panel_factory(), "summon_panel: panel_factory must return")',
        "panel = panel_factory()",
    ),
}


def _scratch_pkg(tmp_path: Path) -> Path:
    import shutil

    dst = tmp_path / "discord"
    shutil.copytree(DISCORD_PKG, dst, ignore=shutil.ignore_patterns("__pycache__"))
    return dst


def test_the_scratch_copy_of_the_package_is_clean(tmp_path: Path) -> None:
    assert guard_violations(_scratch_pkg(tmp_path)) == []


@pytest.mark.parametrize("mutant", sorted(ROGUE_FILES))
def test_a_rogue_file_makes_the_guard_red(tmp_path: Path, mutant: str) -> None:
    pkg = _scratch_pkg(tmp_path)
    (pkg / "rogue.py").write_text(ROGUE_FILES[mutant], encoding="utf-8")
    assert guard_violations(pkg) != [], f"guard blind to mutant {mutant!r}"


@pytest.mark.parametrize("mutant", sorted(IN_PLACE_EDITS))
def test_an_in_place_bypass_makes_the_guard_red(tmp_path: Path, mutant: str) -> None:
    pkg = _scratch_pkg(tmp_path)
    fname, old, new = IN_PLACE_EDITS[mutant]
    text = (pkg / fname).read_text(encoding="utf-8")
    assert text.count(old) == 1, f"mutant anchor drifted: {old!r}"
    (pkg / fname).write_text(text.replace(old, new), encoding="utf-8")
    assert guard_violations(pkg) != [], f"guard blind to mutant {mutant!r}"
