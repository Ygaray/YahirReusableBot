"""FR-069 fail-closed claim, pinned structurally (AST row; RESOLVED, not name-based).

The enforced claim (review r1, item A): every route a tap can take reaches
``PanelKit.interaction_check``. Statically that means, for every module under
``yahir_reusable_bot/discord``:

1. Every view-binding site — any ``view=`` keyword (also inside a ``**{"view": ...}``
   literal) and the first positional argument of any ``add_view`` / ``store_view`` call —
   passes a gated view, which is ONLY one of:
   - a call to THE door helper ``_require_panelkit`` (resolved through the module's imports
     to ``yahir_reusable_bot.discord.panelkit._require_panelkit``; a same-named local
     function is not it), the one ``isinstance(PanelKit)`` check that ``summon_panel`` and
     ``build_client``'s ``setup_hook`` both use;
   - ``<receiver>.build_render_view(...)`` where the receiver is ``self`` inside a plain
     method of the ``PanelKit`` class itself, or a local whose every binding in the
     enclosing function is a ``PanelKit``-annotated parameter or a helper-call assignment;
   - a local whose every binding in the enclosing function is a plain assignment from one
     of the two calls above.
   Factory results, parameters, closure variables and anything else are refused.
2. The only ``discord.ui`` view classes are ``PanelKit`` and ``PanelCloneView`` (both
   directly on ``discord.ui.View``). Bases are resolved through import aliases
   (``from discord.ui import View as V``, ``import discord.ui as dui``, relative imports) and
   subclassing is walked transitively inside the package, so a subclass of ``PanelKit`` or
   ``PanelCloneView`` (which could override the gate) is a violation too.
3. The helper really is the check: ``panelkit._require_panelkit`` raises unless
   ``isinstance(<view>, PanelKit)`` and returns the view; ``summon_panel`` and ``setup_hook``
   call it. (The third route, ``DynamicItem`` children, is refused at runtime by
   ``PanelKit`` construction and pinned by ``tests/test_panelkit_dynamic_item_refusal.py``.)

4. Nothing is skipped as unknowable (review r2): a class base the guard cannot resolve (an
   assignment alias ``PK = PanelKit``, a call, an attribute of an unknown object) is a
   violation (``Generic[I]`` resolves through its subscript value, builtins resolve), and
   so is any ``**`` argument that is not a dict literal with string-constant keys.

Limits (stated, not modelled): the guard is static and covers only the hub's own
``yahir_reusable_bot/discord`` package. It does not see dynamic class or view creation
(``type(...)``, ``setattr``, ``exec``), views passed positionally to a method other than
``add_view`` / ``store_view``, or anything a consumer does with its own client
(``client.add_view``, ``add_dynamic_items``, a hand-built ``discord.ui.View`` in its own
callback). Those routes are covered at RUNTIME instead: ``PanelKit`` / ``PanelCloneView``
refuse gate overrides at class definition, the doors (``_require_panelkit``) validate the
whole view, ``add_item`` refuses DynamicItems, and the registration point
(``_start_listening_from_store``, the first call of ``ViewStore.add_view``) re-checks the
gate and the children of every hub view however it is bound
(``tests/test_panel_gate_one_door.py``). A consumer's own plain View stays out of reach.

Everything is derived from the code on every run; nothing here names a line number. Each
blind spot of the earlier name-based check has a mutant row below (a scratch copy of the
package under ``tmp_path`` that must turn the guard red).
"""
from __future__ import annotations

import ast
import builtins
import shutil
from pathlib import Path
from typing import Iterator

import pytest

DISCORD_PKG = Path(__file__).resolve().parents[1] / "yahir_reusable_bot" / "discord"
PKG = "yahir_reusable_bot.discord"
HELPER = f"{PKG}.panelkit._require_panelkit"
PANELKIT = f"{PKG}.panelkit.PanelKit"
CLONE = f"{PKG}.panelkit.PanelCloneView"
GATED_CLASSES = {PANELKIT, CLONE}
VIEW_ROOTS = {
    "discord.ui.View",
    "discord.ui.view.View",
    "discord.ui.LayoutView",
    "discord.ui.view.LayoutView",
    "discord.ui.view.BaseView",
    "discord.ui.Modal",
    "discord.ui.modal.Modal",
}
BIND_CALLS = {"add_view", "store_view"}
_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)


def _modules(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.py") if "__pycache__" not in p.parts)


class _Module:
    """One parsed module: dotted name, import aliases, top-level defs, parent links."""

    def __init__(self, path: Path, root: Path) -> None:
        self.path = path
        self.tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        parts = list(path.relative_to(root).with_suffix("").parts)
        is_pkg = parts[-1] == "__init__"
        if is_pkg:
            parts = parts[:-1]
        self.name = ".".join([PKG, *parts])
        self.package = self.name if is_pkg else self.name.rsplit(".", 1)[0]
        self.aliases: dict[str, str] = {}
        self.toplevel: dict[str, str] = {}
        self.locally_bound: set[str] = set()  # names bound by anything other than an import
        for node in ast.walk(self.tree):
            for child in ast.iter_child_nodes(node):
                child._parent = node  # type: ignore[attr-defined]
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.asname:
                        self.aliases[a.asname] = a.name
                    else:
                        top = a.name.split(".")[0]
                        self.aliases[top] = top
            elif isinstance(node, ast.ImportFrom):
                base = self._from_base(node)
                for a in node.names:
                    self.aliases[a.asname or a.name] = f"{base}.{a.name}" if base else a.name
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.locally_bound.add(node.name)
            elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                self.locally_bound.add(node.id)
            elif isinstance(node, ast.arg):
                self.locally_bound.add(node.arg)
            elif isinstance(node, (ast.Global, ast.Nonlocal)):
                self.locally_bound.update(node.names)
        for node in self.tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.toplevel[node.name] = f"{self.name}.{node.name}"

    def _from_base(self, node: ast.ImportFrom) -> str:
        if not node.level:
            return node.module or ""
        pkg = self.package.split(".")
        pkg = pkg[: len(pkg) - (node.level - 1)]
        return ".".join(pkg + ([node.module] if node.module else []))

    def resolve(self, expr: ast.expr | None) -> str | None:
        """Dotted full name of a Name/Attribute/string-annotation, or None if unknowable.
        A name both imported and locally (re)bound is unknowable (never trusted)."""
        if isinstance(expr, ast.Name):
            name = expr.id
            if name in self.aliases:
                return None if name in self.locally_bound else self.aliases[name]
            if name in self.toplevel:
                defs = sum(
                    1
                    for n in ast.walk(self.tree)
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                    and n.name == name
                )
                return self.toplevel[name] if defs == 1 else None
            return None
        if isinstance(expr, ast.Attribute):
            inner = self.resolve(expr.value)
            return f"{inner}.{expr.attr}" if inner else None
        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            try:
                return self.resolve(ast.parse(expr.value, mode="eval").body)
            except SyntaxError:
                return None
        return None


def _parent(node: ast.AST) -> ast.AST | None:
    return getattr(node, "_parent", None)


def _enclosing_func(node: ast.AST) -> ast.AST | None:
    p = _parent(node)
    while p is not None and not isinstance(p, _FUNCS):
        p = _parent(p)
    return p


def _name_bindings(func: ast.AST, name: str) -> list[ast.AST]:
    """Every node in ``func`` (nested scopes included) that (re)binds ``name``."""
    out: list[ast.AST] = []
    for node in ast.walk(func):
        if isinstance(node, ast.Name) and node.id == name and isinstance(
            node.ctx, (ast.Store, ast.Del)
        ):
            out.append(node)
        elif isinstance(node, ast.arg) and node.arg == name:
            out.append(node)
        elif isinstance(node, (ast.Import, ast.ImportFrom)) and any(
            (a.asname or a.name.split(".")[0]) == name for a in node.names
        ):
            out.append(node)
        elif isinstance(node, ast.ExceptHandler) and node.name == name:
            out.append(node)
        elif isinstance(node, (ast.Global, ast.Nonlocal)) and name in node.names:
            out.append(node)
        elif isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name == name:
            out.append(node)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and (
            node.name == name and node is not func
        ):
            out.append(node)
    return out


def _plain_assign_value(binding: ast.AST) -> ast.expr | None:
    """``name = <value>`` (single plain target) -> value; any other binding -> None."""
    p = _parent(binding)
    if (
        isinstance(binding, ast.Name)
        and isinstance(p, ast.Assign)
        and len(p.targets) == 1
        and p.targets[0] is binding
    ):
        return p.value
    return None


def _is_helper_call(m: _Module, e: ast.expr | None) -> bool:
    return isinstance(e, ast.Call) and m.resolve(e.func) == HELPER


def _is_panelkit_self(m: _Module, func: ast.AST | None) -> bool:
    if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)) or func.decorator_list:
        return False
    cls = _parent(func)
    if not (
        isinstance(cls, ast.ClassDef)
        and cls in m.tree.body
        and f"{m.name}.{cls.name}" == PANELKIT
    ):
        return False
    first = func.args.args[0] if func.args.args else None
    if first is None or first.arg != "self":
        return False
    return _name_bindings(func, "self") == [first]


def _is_panelkit_receiver(m: _Module, e: ast.expr, func: ast.AST | None) -> bool:
    if _is_helper_call(m, e):
        return True
    if not isinstance(e, ast.Name) or func is None:
        return False
    if e.id == "self" and _is_panelkit_self(m, func):
        return True
    binds = _name_bindings(func, e.id)
    return bool(binds) and all(
        (isinstance(b, ast.arg) and b.annotation is not None
         and m.resolve(b.annotation) == PANELKIT)
        or _is_helper_call(m, _plain_assign_value(b))
        for b in binds
    )


def _is_gated_call(m: _Module, e: ast.expr | None, func: ast.AST | None) -> bool:
    if _is_helper_call(m, e):
        return True
    return (
        isinstance(e, ast.Call)
        and isinstance(e.func, ast.Attribute)
        and e.func.attr == "build_render_view"
        and _is_panelkit_receiver(m, e.func.value, func)
    )


def _is_gated_view(m: _Module, e: ast.expr, func: ast.AST | None) -> bool:
    if _is_gated_call(m, e, func):
        return True
    if isinstance(e, ast.Name) and func is not None:
        if e.id == "self" and _is_panelkit_self(m, func):
            return True
        binds = _name_bindings(func, e.id)
        return bool(binds) and all(
            _is_gated_call(m, _plain_assign_value(b), func) for b in binds
        )
    return False


def _bind_sites(m: _Module) -> Iterator[tuple[ast.Call, ast.expr]]:
    for node in ast.walk(m.tree):
        if not isinstance(node, ast.Call):
            continue
        for kw in node.keywords:
            if kw.arg == "view":
                yield node, kw.value
            elif kw.arg is None and isinstance(kw.value, ast.Dict):
                for k, v in zip(kw.value.keys, kw.value.values):
                    if isinstance(k, ast.Constant) and k.value == "view":
                        yield node, v
        fn = node.func
        callee = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", None)
        if callee in BIND_CALLS and node.args:
            yield node, node.args[0]


def _parse(root: Path) -> list[_Module]:
    return [_Module(p, root) for p in _modules(root)]


def view_site_violations(root: Path) -> list[str]:
    bad: list[str] = []
    for m in _parse(root):
        for call, value in _bind_sites(m):
            if not _is_gated_view(m, value, _enclosing_func(call)):
                bad.append(f"{m.path.name}:{value.lineno}: {ast.unparse(call)[:80]}")
    return bad


view_kwarg_violations = view_site_violations  # the pre-r1 name, kept for the snippet rows


def view_kwarg_sites(root: Path) -> list[str]:
    return [
        f"{m.path.name}:{v.lineno}" for m in _parse(root) for _, v in _bind_sites(m)
    ]


def _resolve_base(m: _Module, base: ast.expr) -> str | None:
    """A class base, resolved: ``Generic[I]`` resolves through its ``value``; a builtin name
    (``object``, ``Exception``) that the module neither imports nor rebinds resolves to
    ``builtins.<name>``. Anything else unknowable stays ``None`` (a violation, review r2)."""
    if isinstance(base, ast.Subscript):
        base = base.value
    got = m.resolve(base)
    if (
        got is None
        and isinstance(base, ast.Name)
        and base.id not in m.aliases
        and base.id not in m.locally_bound
        and base.id not in m.toplevel
        and hasattr(builtins, base.id)
    ):
        return f"builtins.{base.id}"
    return got


def unresolved_base_violations(root: Path) -> list[str]:
    """Review r2 item 2 (claude F2): a class base the guard cannot resolve (an assignment
    alias such as ``PK = PanelKit; class S(PK)`` or ``V = discord.ui.View; class R(V)``, a
    call, an attribute of an unknown object) could be a view class, so it is a violation,
    never skipped."""
    bad: list[str] = []
    for m in _parse(root):
        for node in ast.walk(m.tree):
            if isinstance(node, ast.ClassDef):
                for b in node.bases:
                    if _resolve_base(m, b) is None:
                        bad.append(
                            f"{m.path.name}:{node.lineno}: unresolved base "
                            f"{ast.unparse(b)} of class {node.name}"
                        )
    return bad


def double_star_violations(root: Path) -> list[str]:
    """Review r2 item 2: a ``**`` argument the guard cannot read could carry ``view=``. Only
    a dict literal whose every key is a string constant is inspected (its ``"view"`` entry
    is a binding site); any other ``**`` in a call inside the package is a violation."""
    bad: list[str] = []
    for m in _parse(root):
        for node in ast.walk(m.tree):
            if not isinstance(node, ast.Call):
                continue
            for kw in node.keywords:
                if kw.arg is not None:
                    continue
                v = kw.value
                literal = isinstance(v, ast.Dict) and all(
                    isinstance(k, ast.Constant) and isinstance(k.value, str) for k in v.keys
                )
                if not literal:
                    bad.append(f"{m.path.name}:{node.lineno}: non-literal ** {ast.unparse(v)}")
    return bad


def view_class_bases(root: Path) -> dict[str, list[str | None]]:
    """Every class in the package that is (transitively) a ``discord.ui`` view -> its
    resolved bases."""
    classes: dict[str, list[str | None]] = {}
    for m in _parse(root):
        for node in ast.walk(m.tree):
            if isinstance(node, ast.ClassDef):
                where = m.name if node in m.tree.body else f"{m.name}.<local>"
                classes[f"{where}.{node.name}"] = [_resolve_base(m, b) for b in node.bases]
    views: set[str] = set()
    changed = True
    while changed:
        changed = False
        for cls, bases in classes.items():
            if cls not in views and any(
                b is not None
                and (b in VIEW_ROOTS or b in views or b in GATED_CLASSES
                     or (b.startswith("discord.ui.") and b.endswith("View")))
                for b in bases
            ):
                views.add(cls)
                changed = True
    return {c: classes[c] for c in views}


def view_subclasses(root: Path) -> set[str]:
    return set(view_class_bases(root))


def helper_violations(root: Path) -> list[str]:
    """The door helper exists in panelkit.py, really checks isinstance(PanelKit), returns
    the checked view, and both registration doors call it."""
    mods = {m.name: m for m in _parse(root)}
    pk = mods.get(f"{PKG}.panelkit")
    if pk is None:
        return ["panelkit.py missing"]
    fn = next(
        (n for n in pk.tree.body if isinstance(n, ast.FunctionDef)
         and n.name == "_require_panelkit"),
        None,
    )
    if fn is None or not fn.args.args:
        return ["panelkit._require_panelkit missing"]
    arg0 = fn.args.args[0].arg
    bad: list[str] = []
    checks = [
        n for n in fn.body
        if isinstance(n, ast.If)
        and isinstance(n.test, ast.UnaryOp) and isinstance(n.test.op, ast.Not)
        and isinstance(n.test.operand, ast.Call)
        and getattr(n.test.operand.func, "id", None) == "isinstance"
        and len(n.test.operand.args) == 2
        and getattr(n.test.operand.args[0], "id", None) == arg0
        and pk.resolve(n.test.operand.args[1]) == PANELKIT
        and any(isinstance(s, ast.Raise) for s in n.body)
    ]
    if not checks:
        bad.append("_require_panelkit has no `if not isinstance(view, PanelKit): raise`")
    returns = [n for n in ast.walk(fn) if isinstance(n, ast.Return)]
    if not returns or any(getattr(r.value, "id", None) != arg0 for r in returns):
        bad.append("_require_panelkit must return exactly the checked view")
    users = {
        getattr(_enclosing_func(n), "name", None)
        for m in mods.values()
        for n in ast.walk(m.tree)
        if _is_helper_call(m, n)  # type: ignore[arg-type]
    }
    for door in ("summon_panel", "setup_hook"):
        if door not in users:
            bad.append(f"registration door {door} does not call _require_panelkit")
    return bad


def guard_violations(root: Path) -> list[str]:
    """Every violation the whole guard reports for the package rooted at ``root``."""
    bases = view_class_bases(root)
    extra = [f"view subclass {c}" for c in sorted(set(bases) - GATED_CLASSES)]
    shape = [
        f"gated class {c} bases {bases.get(c)}"
        for c in sorted(GATED_CLASSES)
        if bases.get(c) != ["discord.ui.View"]
    ]
    return (
        view_site_violations(root)
        + extra
        + shape
        + helper_violations(root)
        + unresolved_base_violations(root)
        + double_star_violations(root)
    )


def test_the_scan_sees_the_package() -> None:
    names = {p.name for p in _modules(DISCORD_PKG)}
    assert {"gateway.py", "panelkit.py"} <= names
    # Non-vacuous: binding sites of both kinds exist (derived, not hard-coded per line).
    sites = view_kwarg_sites(DISCORD_PKG)
    assert len(sites) >= 2
    kinds = {
        "add_view" if isinstance(v._parent, ast.Call) and v in v._parent.args else "view="
        for m in _parse(DISCORD_PKG)
        for _, v in _bind_sites(m)
    }
    assert kinds == {"add_view", "view="}


def test_every_view_kwarg_is_a_gated_constructor() -> None:
    assert view_site_violations(DISCORD_PKG) == []


def test_only_the_gated_view_classes_subclass_discord_view() -> None:
    bases = view_class_bases(DISCORD_PKG)
    assert set(bases) == GATED_CLASSES
    assert all(bases[c] == ["discord.ui.View"] for c in GATED_CLASSES)


def test_the_door_helper_is_the_isinstance_check_and_both_doors_use_it() -> None:
    assert helper_violations(DISCORD_PKG) == []


def test_no_unresolved_base_and_no_opaque_double_star_in_the_package() -> None:
    assert unresolved_base_violations(DISCORD_PKG) == []
    assert double_star_violations(DISCORD_PKG) == []


def test_the_whole_guard_is_clean_on_the_package() -> None:
    assert guard_violations(DISCORD_PKG) == []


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
        "async def f(ch, panel_factory):\n    panel = panel_factory()\n"
        "    await ch.send(view=panel)\n",
        "async def f(ch, p):\n    await ch.send(**{'view': p})\n",
    ],
)
def test_the_row_can_fail_on_an_ungated_view(tmp_path: Path, snippet: str) -> None:
    (tmp_path / "rogue.py").write_text("import discord\n" + snippet, encoding="utf-8")
    assert view_kwarg_violations(tmp_path) != []


@pytest.mark.parametrize(
    "snippet",
    [
        # the door helper, imported from panelkit, bound to a local
        "from yahir_reusable_bot.discord.panelkit import _require_panelkit\n"
        "async def f(ch, panel_factory):\n    panel = _require_panelkit(panel_factory(), 'd')\n"
        "    await ch.send(view=panel)\n    ch.add_view(panel)\n",
        # relative import of the helper
        "from .panelkit import _require_panelkit as rp\n"
        "def f(client, v):\n    client.add_view(rp(v, 'd'))\n",
        # build_render_view on a PanelKit-typed parameter (string annotation too)
        "from yahir_reusable_bot.discord.panelkit import PanelKit\n"
        "async def f(r, p: PanelKit, q: 'PanelKit'):\n"
        "    await r.edit_message(view=p.build_render_view())\n"
        "    await r.edit_message(view=q.build_render_view(disabled=True))\n",
    ],
)
def test_the_gated_forms_are_accepted(tmp_path: Path, snippet: str) -> None:
    (tmp_path / "ok.py").write_text(snippet, encoding="utf-8")
    assert view_site_violations(tmp_path) == []


def test_the_row_can_fail_on_a_new_view_subclass(tmp_path: Path) -> None:
    (tmp_path / "rogue.py").write_text(
        "import discord\nclass Rogue(discord.ui.View):\n    pass\n", encoding="utf-8"
    )
    assert view_subclasses(tmp_path) == {f"{PKG}.rogue.Rogue"}


# --------------------------------------------------------------------------------------- #
# Review r1 item B — blind-spot mutants. Each copies the real package into tmp_path and
# applies ONE mutant (a scratch file or an in-place edit); the whole guard must go red.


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
    # Review r2 item 2 (claude F2): an unresolved base is a violation, not skipped.
    "assignment-alias-PanelKit-base": (
        "from yahir_reusable_bot.discord.panelkit import PanelKit\n\nPK = PanelKit\n\n"
        "class S(PK):\n    async def interaction_check(self, interaction):\n"
        "        return True\n"
    ),
    "assignment-alias-View-base": (
        "import discord\n\nV = discord.ui.View\n\nclass R(V):\n    pass\n"
    ),
    # Review r2 item 2: any non-literal ** in a call is a violation (it can carry view=).
    "double-star-name": (
        "import discord\n\nasync def f(ch):\n    kw = {'view': discord.ui.View()}\n"
        "    await ch.send(**kw)\n"
    ),
    "double-star-computed-key": (
        "import discord\n\nasync def f(ch):\n    key = 'view'\n"
        "    await ch.send(**{key: discord.ui.View()})\n"
    ),
    "double-star-pairs-call": (
        "import discord\n\nasync def f(r):\n"
        "    await r.edit_message(**dict([('view', discord.ui.View())]))\n"
    ),
}

IN_PLACE_EDITS = {
    # the helper no longer checks anything (rule 3 of the module docstring)
    "helper-isinstance-removed": (
        "panelkit.py",
        "    if not isinstance(view, PanelKit):\n",
        "    if False:\n",
    ),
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


@pytest.mark.parametrize(
    "snippet",
    [
        # Generic[I] is a Subscript: its value resolves (typing.Generic), so it stays clean
        "from typing import Generic, TypeVar\n\nI = TypeVar('I')\n\n"
        "class Box(Generic[I]):\n    pass\n",
        # builtins resolve too
        "class E(Exception):\n    pass\n\nclass O(object):\n    pass\n",
        # a literal ** with constant keys is still inspected, not refused
        "def f(log):\n    log.info('x', **{'a': 1})\n",
    ],
)
def test_resolvable_non_view_bases_and_literal_double_star_stay_clean(
    tmp_path: Path, snippet: str
) -> None:
    pkg = _scratch_pkg(tmp_path)
    (pkg / "ok_r2.py").write_text(snippet, encoding="utf-8")
    assert guard_violations(pkg) == []
