"""FR-069 fail-closed claim, pinned structurally (AST row; RESOLVED, not name-based).

The enforced claim (D-2794, item 3): every view the HUB binds passes the one bind check
``_bindable(view, owner)`` immediately before the Discord call. Statically that means, for
every module under ``yahir_reusable_bot/`` (the whole package, E6):

1. Every view-binding site — any ``view=`` keyword (also inside a ``**{"view": ...}``
   literal) and the first positional argument of any ``add_view`` / ``store_view`` call —
   passes a DIRECT call of ``_bindable`` (resolved through the module's imports to
   ``yahir_reusable_bot.discord.panelkit._bindable``; a same-named local function is not it).
   A local, a parameter, a factory result or any other expression is a violation, and the
   derived list of sites (``file:function:callee``) is pinned by equality to
   ``EXPECTED_BIND_SITES`` (six sites), so a new site fails the row even when it is wrapped.
1b. ``add_view`` / ``store_view`` are used only as a call's callee: an ``Attribute`` or ``Name``
   of either name in any other position (an alias, ``functools.partial``, ``call_soon``) and any
   string constant equal to either name (``getattr(client, "add_view")``) is a violation, from
   an empty allowlist.
2. The only ``discord.ui`` view classes are ``PanelKit`` and ``PanelCloneView`` (both
   directly on ``discord.ui.View``). Bases are resolved through import aliases
   (``from discord.ui import View as V``, ``import discord.ui as dui``, relative imports) and
   subclassing is walked transitively inside the package.
3. The helper really is the ruling predicate: ``panelkit._bindable(view, owner)`` holds an
   ``if not (type(view) is PanelCloneView and view._owner is owner and type(owner) is
   PanelKit): raise`` (exact types; an ``isinstance`` in that test is a violation) and returns
   exactly the checked view; both doors (``setup_hook``, ``summon_panel``) bind the owner they
   pass to ``_bindable`` from a direct ``_require_panelkit(...)`` call (the violation names the
   assignment's line, or the door's ``def`` line when the door has no such assignment).
4. Nothing is skipped as unknowable: (a) a class base the guard cannot resolve is a violation
   in every module, and so is any ``**`` argument that is not a dict literal with
   string-constant keys in a module that imports discord.py (derived from its imports); (b) in
   every module, a ``"view"`` string constant is a violation unless it is a key of a dict
   literal passed as ``**{...}`` (whose value is then a rule-1 site). A generic forward in a
   module that neither imports discord.py nor names ``"view"`` can only carry what its caller
   passed.

Out of model (stated, not modelled; EXTENSION-GUIDE §6): patching the hub's or discord.py's
classes or the hub's module-private state at runtime; writes past the last bind; a consumer's
own plain ``discord.ui.View`` or ``DynamicItem`` registrations; item code; ``__class__``
reassignment; dynamic code (``exec``, a keyword name or a method name built at runtime); an
item object shared with another view; writes to the panel's hub-private fields; an object of
the exact class not built by its ``__init__``. Those routes the static guard cannot see are
covered at RUNTIME instead: both classes are final and every check requires the exact class,
an instance shadow of a class descriptor is refused, ``add_item`` refuses DynamicItems, and the
registration point (``_start_listening_from_store``, the first call of ``ViewStore.add_view``)
re-checks every hub view however it is bound (``tests/test_panel_final_bind.py``,
``tests/test_panel_gate_one_door.py``).

Everything is derived from the code on every run; nothing here names a line number. Each
blind spot has a mutant row below (a scratch copy of the package under ``tmp_path`` that must
turn the guard red and name the mutant's own ``file:line``).
"""
from __future__ import annotations

import ast
import builtins
import re
import shutil
from collections import Counter
from pathlib import Path
from typing import Iterator

import pytest

PKG_ROOT = Path(__file__).resolve().parents[1] / "yahir_reusable_bot"
PKG = "yahir_reusable_bot"
BIND_HELPER = f"{PKG}.discord.panelkit._bindable"
DOOR_HELPER = f"{PKG}.discord.panelkit._require_panelkit"
PANELKIT = f"{PKG}.discord.panelkit.PanelKit"
CLONE = f"{PKG}.discord.panelkit.PanelCloneView"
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
DOORS = ("setup_hook", "summon_panel")
EXPECTED_BIND_SITES = [
    "discord/gateway.py:setup_hook:add_view",
    "discord/gateway.py:summon_panel:send",
    "discord/panelkit.py:_safe_error_edit:edit_original_response",
    "discord/panelkit.py:on_command:edit_message",
    "discord/panelkit.py:on_command:edit_original_response",
    "discord/panelkit.py:on_command:edit_original_response",
    "discord/slots.py:_op_ack:edit_message",
    "discord/slots.py:_op_finish:edit_message",
    "discord/slots.py:_op_finish:edit_original_response",
]
_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
_LOC = re.compile(r"^([\w./-]+\.py):(\d+):")


def _modules(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.py") if "__pycache__" not in p.parts)


class _Module:
    """One parsed module: dotted name, import aliases, top-level defs, parent links."""

    def __init__(self, path: Path, root: Path) -> None:
        self.path = path
        self.rel = path.relative_to(root).as_posix()  # path relative to the package root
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
        self.imports: set[str] = set()  # every module an import statement names (resolved)
        for node in ast.walk(self.tree):
            for child in ast.iter_child_nodes(node):
                child._parent = node  # type: ignore[attr-defined]
            if isinstance(node, ast.Import):
                for a in node.names:
                    self.imports.add(a.name)
                    if a.asname:
                        self.aliases[a.asname] = a.name
                    else:
                        top = a.name.split(".")[0]
                        self.aliases[top] = top
            elif isinstance(node, ast.ImportFrom):
                base = self._from_base(node)
                self.imports.add(base)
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

    def imports_discord(self) -> bool:
        """Rule 4a's scope, derived from the module's own imports (not a path list)."""
        return any(i == "discord" or i.startswith("discord.") for i in self.imports)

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
    return isinstance(e, ast.Call) and m.resolve(e.func) == BIND_HELPER


def _is_door_call(m: _Module, e: ast.expr | None) -> bool:
    return isinstance(e, ast.Call) and m.resolve(e.func) == DOOR_HELPER


def _callee(call: ast.Call) -> str | None:
    fn = call.func
    return fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", None)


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
        if _callee(node) in BIND_CALLS and node.args:
            yield node, node.args[0]


def _parse(root: Path) -> list[_Module]:
    return [_Module(p, root) for p in _modules(root)]


def _site_key(m: _Module, call: ast.Call) -> str:
    fn = _enclosing_func(call)
    return f"{m.rel}:{getattr(fn, 'name', '<module>')}:{_callee(call)}"


def bind_site_keys(root: Path) -> list[str]:
    """Every derived bind site as ``file:function:callee`` (sorted, duplicates kept)."""
    return sorted(_site_key(m, call) for m in _parse(root) for call, _ in _bind_sites(m))


def view_site_violations(root: Path) -> list[str]:
    """Rule 1: every bind site's view argument is a direct ``_bindable(...)`` call."""
    bad: list[str] = []
    for m in _parse(root):
        for call, value in _bind_sites(m):
            if not _is_helper_call(m, value):
                bad.append(f"{m.rel}:{value.lineno}: {ast.unparse(call)[:80]}")
    return bad


def bind_site_pin_violations(root: Path) -> list[str]:
    """Rule 1 (pin): the derived site list equals ``EXPECTED_BIND_SITES``; a surplus site is
    reported at its own line, a missing one by its key."""
    left = Counter(EXPECTED_BIND_SITES)
    bad: list[str] = []
    for m in _parse(root):
        for call, value in _bind_sites(m):
            key = _site_key(m, call)
            if left[key] > 0:
                left[key] -= 1
            else:
                bad.append(f"{m.rel}:{value.lineno}: bind site {key} is not in EXPECTED_BIND_SITES")
    bad += [f"bind site {k} missing" for k, n in sorted(left.items()) for _ in range(n)]
    return bad


def view_kwarg_sites(root: Path) -> list[str]:
    return [f"{m.rel}:{v.lineno}" for m in _parse(root) for _, v in _bind_sites(m)]


def bind_callable_violations(root: Path) -> list[str]:
    """Rule 1b (review r1 fold B1): ``add_view`` / ``store_view`` anywhere but a call's callee
    (an alias, ``functools.partial``, ``loop.call_soon``) or named by a string constant
    (``getattr(client, "add_view")``) binds with no rule-1 site, so it is a violation."""
    bad: list[str] = []
    for m in _parse(root):
        callees = {id(n.func) for n in ast.walk(m.tree) if isinstance(n, ast.Call)}
        for n in ast.walk(m.tree):
            hit = (
                (isinstance(n, ast.Attribute) and n.attr in BIND_CALLS and id(n) not in callees)
                or (isinstance(n, ast.Name) and n.id in BIND_CALLS and id(n) not in callees)
                or (isinstance(n, ast.Constant) and n.value in BIND_CALLS)
            )
            if hit:
                bad.append(f"{m.rel}:{n.lineno}: bind method used as a value: {ast.unparse(n)}")
    return bad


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
    """Rule 4 (review r2 item 2, claude F2): a class base the guard cannot resolve (an
    assignment alias such as ``PK = PanelKit; class S(PK)`` or ``V = discord.ui.View;
    class R(V)``, a call, an attribute of an unknown object) could be a view class, so it is
    a violation, never skipped. Every module of the package."""
    bad: list[str] = []
    for m in _parse(root):
        for node in ast.walk(m.tree):
            if isinstance(node, ast.ClassDef):
                for b in node.bases:
                    if _resolve_base(m, b) is None:
                        bad.append(
                            f"{m.rel}:{node.lineno}: unresolved base "
                            f"{ast.unparse(b)} of class {node.name}"
                        )
    return bad


def double_star_violations(root: Path) -> list[str]:
    """Rule 4a: a ``**`` argument the guard cannot read could carry ``view=``. Only a dict
    literal whose every key is a string constant is inspected (its ``"view"`` entry is a
    binding site); any other ``**`` is a violation in every module that imports discord.py
    (scope derived from the module's imports). A generic forward in a module without a
    discord import is rule 4b's concern."""
    bad: list[str] = []
    for m in _parse(root):
        if not m.imports_discord():
            continue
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
                    bad.append(f"{m.rel}:{node.lineno}: non-literal ** {ast.unparse(v)}")
    return bad


def view_key_violations(root: Path) -> list[str]:
    """Rule 4b (r0 fold): in every module, a ``"view"`` string constant is a violation unless
    it is a key of a dict literal passed as ``**{...}`` (whose value is a rule-1 site): it is
    the only way a module without a discord import could assemble a ``view`` kwarg."""
    bad: list[str] = []
    for m in _parse(root):
        allowed = {
            id(k)
            for n in ast.walk(m.tree) if isinstance(n, ast.Call)
            for kw in n.keywords if kw.arg is None and isinstance(kw.value, ast.Dict)
            for k in kw.value.keys if k is not None
        }
        for n in ast.walk(m.tree):
            if isinstance(n, ast.Constant) and n.value == "view" and id(n) not in allowed:
                bad.append(f"{m.rel}:{n.lineno}: \"view\" constant outside a literal **{{...}}")
    return bad


def _view_classes(root: Path) -> dict[str, tuple[list[str | None], str]]:
    """Every class in the package that is (transitively) a ``discord.ui`` view -> (its
    resolved bases, its ``file:line``)."""
    classes: dict[str, tuple[list[str | None], str]] = {}
    for m in _parse(root):
        for node in ast.walk(m.tree):
            if isinstance(node, ast.ClassDef):
                where = m.name if node in m.tree.body else f"{m.name}.<local>"
                classes[f"{where}.{node.name}"] = (
                    [_resolve_base(m, b) for b in node.bases], f"{m.rel}:{node.lineno}"
                )
    views: set[str] = set()
    changed = True
    while changed:
        changed = False
        for cls, (bases, _) in classes.items():
            if cls not in views and any(
                b is not None
                and (b in VIEW_ROOTS or b in views or b in GATED_CLASSES
                     or (b.startswith("discord.ui.") and b.endswith("View")))
                for b in bases
            ):
                views.add(cls)
                changed = True
    return {c: classes[c] for c in views}


def view_class_bases(root: Path) -> dict[str, list[str | None]]:
    return {c: bases for c, (bases, _) in _view_classes(root).items()}


def view_subclasses(root: Path) -> set[str]:
    return set(view_class_bases(root))


def _exact_type_clause(m: _Module, e: ast.expr, arg: str, cls: str) -> bool:
    """``type(<arg>) is <cls>`` with ``<cls>`` resolved through the module's names."""
    return (
        isinstance(e, ast.Compare)
        and len(e.ops) == 1 and isinstance(e.ops[0], ast.Is)
        and isinstance(e.left, ast.Call) and getattr(e.left.func, "id", None) == "type"
        and len(e.left.args) == 1 and getattr(e.left.args[0], "id", None) == arg
        and m.resolve(e.comparators[0]) == cls
    )


def _owner_clause(e: ast.expr, a0: str, a1: str) -> bool:
    """``<a0>._owner is <a1>``."""
    return (
        isinstance(e, ast.Compare)
        and len(e.ops) == 1 and isinstance(e.ops[0], ast.Is)
        and isinstance(e.left, ast.Attribute) and e.left.attr == "_owner"
        and getattr(e.left.value, "id", None) == a0
        and getattr(e.comparators[0], "id", None) == a1
    )


def _bindable_violations(pk: _Module) -> list[str]:
    fn = next(
        (n for n in pk.tree.body if isinstance(n, ast.FunctionDef) and n.name == "_bindable"),
        None,
    )
    if fn is None or len(fn.args.args) < 2:
        return ["panelkit._bindable missing"]
    a0, a1 = fn.args.args[0].arg, fn.args.args[1].arg
    bad: list[str] = []
    checks = [
        n for n in ast.walk(fn)
        if isinstance(n, ast.If)
        and isinstance(n.test, ast.UnaryOp) and isinstance(n.test.op, ast.Not)
        and isinstance(n.test.operand, ast.BoolOp) and isinstance(n.test.operand.op, ast.And)
    ]
    if not checks:
        bad.append(f"{pk.rel}:{fn.lineno}: _bindable has no `if not (... and ...): raise` check")
    else:
        check = min(checks, key=lambda n: n.lineno)
        clauses = check.test.operand.values  # type: ignore[attr-defined]
        missing = [
            text for text, ok in (
                (f"type({a0}) is PanelCloneView",
                 any(_exact_type_clause(pk, c, a0, CLONE) for c in clauses)),
                (f"{a0}._owner is {a1}", any(_owner_clause(c, a0, a1) for c in clauses)),
                (f"type({a1}) is PanelKit",
                 any(_exact_type_clause(pk, c, a1, PANELKIT) for c in clauses)),
            )
            if not ok
        ]
        loose = any(
            isinstance(n, ast.Call) and getattr(n.func, "id", None) == "isinstance"
            for n in ast.walk(check.test)
        )
        raises = any(isinstance(s, ast.Raise) for s in check.body)
        if missing or loose or not raises:
            bad.append(
                f"{pk.rel}:{check.lineno}: _bindable's check is not the ruling predicate "
                f"(missing {missing}, isinstance={loose}, raises={raises})"
            )
    returns = [n for n in ast.walk(fn) if isinstance(n, ast.Return)]
    if not returns:
        bad.append(f"{pk.rel}:{fn.lineno}: _bindable must return exactly the checked view")
    bad += [
        f"{pk.rel}:{r.lineno}: _bindable must return exactly the checked view"
        for r in returns if getattr(r.value, "id", None) != a0
    ]
    return bad


def _door_violations(gw: _Module, door: str) -> list[str]:
    """The owner a door passes to ``_bindable`` is bound from a direct ``_require_panelkit``
    call: the violation names the binding's line, or the door's ``def`` line when the door
    has no ``_bindable`` call or no binding of its owner name."""
    fns = [
        n for n in ast.walk(gw.tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == door
    ]
    if len(fns) != 1:
        return [f"registration door {door} not found once in {gw.rel}"]
    fn = fns[0]
    owners = {
        c.args[1].id
        for c in ast.walk(fn)
        if _is_helper_call(gw, c) and len(c.args) >= 2 and isinstance(c.args[1], ast.Name)  # type: ignore[arg-type]
    }
    binds = [(name, b) for name in sorted(owners) for b in _name_bindings(fn, name)]
    if not binds:
        return [f"{gw.rel}:{fn.lineno}: registration door {door} binds its view without "
                "_require_panelkit"]
    return [
        f"{gw.rel}:{b.lineno}: registration door {door} binds {name} without _require_panelkit"  # type: ignore[attr-defined]
        for name, b in binds
        if not _is_door_call(gw, _plain_assign_value(b))
    ]


def helper_violations(root: Path) -> list[str]:
    """Rule 3: ``_bindable`` is the ruling predicate with exact types and returns the checked
    view; both registration doors bind the owner from ``_require_panelkit``."""
    mods = {m.name: m for m in _parse(root)}
    pk = mods.get(f"{PKG}.discord.panelkit")
    gw = mods.get(f"{PKG}.discord.gateway")
    if pk is None or gw is None:
        return ["discord/panelkit.py or discord/gateway.py missing"]
    bad = _bindable_violations(pk)
    for door in DOORS:
        bad += _door_violations(gw, door)
    return bad


def guard_violations(root: Path) -> list[str]:
    """Every violation the whole guard reports for the package rooted at ``root``."""
    classes = _view_classes(root)
    extra = [
        f"{classes[c][1]}: view subclass {c}" for c in sorted(set(classes) - GATED_CLASSES)
    ]
    shape = [
        f"gated class {c} bases {classes[c][0] if c in classes else None}"
        for c in sorted(GATED_CLASSES)
        if c not in classes or classes[c][0] != ["discord.ui.View"]
    ]
    return (
        view_site_violations(root)
        + bind_site_pin_violations(root)
        + extra
        + shape
        + helper_violations(root)
        + unresolved_base_violations(root)
        + double_star_violations(root)
        + view_key_violations(root)
        + bind_callable_violations(root)
    )


def _snippet_violations(root: Path) -> list[str]:
    """The per-module rules (1, 1b, 4a, 4b, unresolved bases) for a snippet directory."""
    rules = (view_site_violations, bind_callable_violations, unresolved_base_violations,
             double_star_violations, view_key_violations)
    return [v for rule in rules for v in rule(root)]


def _loc(violation: str) -> str | None:
    got = _LOC.match(violation)
    return f"{got.group(1)}:{got.group(2)}" if got else None


def test_the_scan_sees_the_package() -> None:
    rels = {p.relative_to(PKG_ROOT).as_posix() for p in _modules(PKG_ROOT)}
    assert {"discord/gateway.py", "discord/panelkit.py"} <= rels
    assert any(not r.startswith("discord/") for r in rels)  # the whole package, not discord/
    assert {m.rel for m in _parse(PKG_ROOT)} == rels
    # Non-vacuous: binding sites of both kinds exist (derived, not hard-coded per line).
    sites = view_kwarg_sites(PKG_ROOT)
    assert len(sites) >= 2
    kinds = {
        "add_view" if isinstance(v._parent, ast.Call) and v in v._parent.args else "view="
        for m in _parse(PKG_ROOT)
        for _, v in _bind_sites(m)
    }
    assert kinds == {"add_view", "view="}


def test_every_bind_site_is_a_direct_bindable_call() -> None:
    assert view_site_violations(PKG_ROOT) == []


def test_the_bind_site_list_is_pinned() -> None:
    assert bind_site_keys(PKG_ROOT) == EXPECTED_BIND_SITES


def test_only_the_gated_view_classes_subclass_discord_view() -> None:
    bases = view_class_bases(PKG_ROOT)
    assert set(bases) == GATED_CLASSES
    assert all(bases[c] == ["discord.ui.View"] for c in GATED_CLASSES)


def test_the_bind_helper_is_the_ruling_predicate_and_the_doors_call_the_door_check() -> None:
    assert helper_violations(PKG_ROOT) == []


def test_no_unresolved_base_and_no_opaque_double_star_in_the_package() -> None:
    assert unresolved_base_violations(PKG_ROOT) == []
    assert double_star_violations(PKG_ROOT) == []


def test_no_view_key_outside_a_literal_double_star_in_the_package() -> None:
    assert view_key_violations(PKG_ROOT) == []


def test_no_bind_method_used_as_a_value_in_the_package() -> None:
    assert bind_callable_violations(PKG_ROOT) == []


def test_the_whole_guard_is_clean_on_the_package() -> None:
    assert guard_violations(PKG_ROOT) == []


@pytest.mark.parametrize(
    "snippet",
    [
        "import discord\nasync def f(r):\n    await r.edit_message(view=discord.ui.View())\n",
        "import discord\nasync def f(r, v):\n    await r.edit_message(view=v)\n",
        "import discord\nasync def f(r):\n    v = discord.ui.View()\n"
        "    await r.edit_message(view=v)\n",
        "import discord\nasync def f(r, pf):\n    v = pf.panel_factory()\n"
        "    v = discord.ui.View()\n    await r.edit_message(view=v)\n",
        "import discord\nasync def f(r, panel_factory):\n    for v in [discord.ui.View()]:\n"
        "        await r.edit_message(view=v)\n",
        "import discord\nasync def f(ch, panel_factory):\n    panel = panel_factory()\n"
        "    await ch.send(view=panel)\n",
        "import discord\nasync def f(ch, p):\n    await ch.send(**{'view': p})\n",
        # the r2 "gated forms", no longer accepted: only a direct _bindable(...) call is
        # (a) the door helper bound to a local
        "from yahir_reusable_bot.discord.panelkit import _require_panelkit\n"
        "async def f(ch, panel_factory):\n    panel = _require_panelkit(panel_factory(), 'd')\n"
        "    await ch.send(view=panel)\n",
        # (b) a helper-assigned local, relative import
        "from .discord.panelkit import _bindable as b\n"
        "def f(client, v, p):\n    c = b(v, p)\n    client.add_view(c)\n",
        # (c) build_render_view on a PanelKit-annotated receiver
        "from yahir_reusable_bot.discord.panelkit import PanelKit\n"
        "async def f(r, p: PanelKit):\n    await r.edit_message(view=p.build_render_view())\n",
        # (d) self.build_render_view() inside a class named PanelKit
        "import discord\nclass PanelKit(discord.ui.View):\n    async def f(self, r):\n"
        "        await r.edit_message(view=self.build_render_view())\n",
        # rule 4a: a non-literal ** in a module that imports discord.py
        "import discord\ndef f(cb, *a, **kw):\n    return cb(*a, **kw)\n",
        # rule 4b: a "view" key assembled for a forward, in a module WITHOUT a discord import
        "def f(cb, v):\n    kw = {'view': v}\n    return cb(**kw)\n",
    ],
)
def test_the_row_can_fail_on_an_ungated_view(tmp_path: Path, snippet: str) -> None:
    (tmp_path / "rogue.py").write_text(snippet, encoding="utf-8")
    got = [v for v in _snippet_violations(tmp_path) if (_loc(v) or "").startswith("rogue.py:")]
    assert got != [], _snippet_violations(tmp_path)


@pytest.mark.parametrize(
    "snippet",
    [
        # the bind helper, imported from panelkit, called directly at the site
        "from yahir_reusable_bot.discord.panelkit import _bindable\n"
        "async def f(r, panel):\n"
        "    await r.edit_message(view=_bindable(panel.build_render_view(), panel))\n",
        # relative import of the helper, positional add_view
        "from .discord.panelkit import _bindable as b\n"
        "def f(client, v, p):\n    client.add_view(b(v, p))\n",
        # a literal **{"view": ...} whose value is a direct _bindable(...) call
        "from yahir_reusable_bot.discord.panelkit import _bindable\n"
        "async def f(ch, v, p):\n    await ch.send(**{'view': _bindable(v, p)})\n",
        # rule 4 scope: a generic forward in a module without a discord import or "view" key
        "def f(cb, *a, **kw):\n    return cb(*a, **kw)\n",
    ],
)
def test_only_a_direct_bindable_call_is_accepted(tmp_path: Path, snippet: str) -> None:
    (tmp_path / "ok.py").write_text(snippet, encoding="utf-8")
    assert _snippet_violations(tmp_path) == []


def test_the_row_can_fail_on_a_new_view_subclass(tmp_path: Path) -> None:
    (tmp_path / "rogue.py").write_text(
        "import discord\nclass Rogue(discord.ui.View):\n    pass\n", encoding="utf-8"
    )
    assert view_subclasses(tmp_path) == {f"{PKG}.rogue.Rogue"}


# --------------------------------------------------------------------------------------- #
# Review r1 item B — blind-spot mutants. Each copies the real package into tmp_path and
# applies ONE mutant (a scratch file or an in-place edit); the whole guard must go red and
# name the mutant's own file:line.


# name -> (directory inside the package, source of the added rogue.py)
ROGUE_FILES = {
    "local-build_render_view": ("discord", (
        "import discord\n\ndef build_render_view():\n    return discord.ui.View()\n\n"
        "async def f(r):\n    await r.edit_message(view=build_render_view())\n"
    )),
    "local-panel_factory": ("discord", (
        "import discord\n\ndef panel_factory():\n    return discord.ui.View()\n\n"
        "async def f(ch):\n    await ch.send(view=panel_factory())\n"
    )),
    "untyped-receiver-build_render_view": ("discord", (
        "async def f(r, x):\n    await r.edit_message(view=x.build_render_view())\n"
    )),
    "self-in-a-non-panelkit-class": ("discord", (
        "import discord\n\nclass Rogue:\n    def build_render_view(self):\n"
        "        return discord.ui.View()\n\n    async def f(self, r):\n"
        "        await r.edit_message(view=self.build_render_view())\n"
    )),
    "shadowed-helper": ("discord", (
        "import discord\n\ndef _require_panelkit(v, door):\n    return v\n\n"
        "async def f(r):\n    await r.edit_message(view=_require_panelkit(discord.ui.View(), 'd'))\n"
    )),
    "positional-add_view-View()": ("discord", (
        "import discord\n\ndef f(client):\n    client.add_view(discord.ui.View())\n"
    )),
    "positional-add_view-param": ("discord", "def f(client, x):\n    client.add_view(x)\n"),
    "keyword-add_view-param": ("discord", "def f(client, x):\n    client.add_view(view=x)\n"),
    "aliased-View-base": ("discord", "from discord.ui import View as V\n\nclass R(V):\n    pass\n"),
    "module-alias-View-base": ("discord", "import discord.ui as dui\n\nclass U(dui.View):\n    pass\n"),
    "subclass-of-PanelKit": ("discord", (
        "from yahir_reusable_bot.discord.panelkit import PanelKit\n\nclass S(PanelKit):\n"
        "    async def interaction_check(self, interaction):\n        return True\n"
    )),
    "relative-subclass-of-PanelCloneView": ("discord", (
        "from .panelkit import PanelCloneView as C\n\nclass T(C):\n    pass\n"
    )),
    # Review r2 item 2 (claude F2): an unresolved base is a violation, not skipped.
    "assignment-alias-PanelKit-base": ("discord", (
        "from yahir_reusable_bot.discord.panelkit import PanelKit\n\nPK = PanelKit\n\n"
        "class S(PK):\n    async def interaction_check(self, interaction):\n"
        "        return True\n"
    )),
    "assignment-alias-View-base": ("discord", (
        "import discord\n\nV = discord.ui.View\n\nclass R(V):\n    pass\n"
    )),
    # Review r2 item 2: any non-literal ** in a discord-importing module is a violation.
    "double-star-name": ("discord", (
        "import discord\n\nasync def f(ch):\n    kw = {'view': discord.ui.View()}\n"
        "    await ch.send(**kw)\n"
    )),
    "double-star-computed-key": ("discord", (
        "import discord\n\nasync def f(ch):\n    key = 'view'\n"
        "    await ch.send(**{key: discord.ui.View()})\n"
    )),
    "double-star-pairs-call": ("discord", (
        "import discord\n\nasync def f(r):\n"
        "    await r.edit_message(**dict([('view', discord.ui.View())]))\n"
    )),
    # v2 (D-2794 item 3): only a direct call of THE bind helper, at a pinned site.
    "local-_bindable-shadow": ("discord", (
        "import discord\n\ndef _bindable(v, owner):\n    return v\n\n"
        "async def f(r):\n    await r.edit_message(view=_bindable(discord.ui.View(), None))\n"
    )),
    "new-site-through-imported-_bindable": ("discord", (
        "from yahir_reusable_bot.discord.panelkit import _bindable\n\n"
        "async def f(r, v, p):\n    await r.edit_message(view=_bindable(v, p))\n"
    )),
    "store_view-keyword": ("discord", (
        "def f(state, x):\n    state.store_view(view=x, message_id=1)\n"
    )),
    # rule 4a: a discord-importing module outside discord/
    "discord-module-opaque-double-star": ("", (
        "import discord\n\ndef f(cb, *a, **kw):\n    return cb(*a, **kw)\n"
    )),
    # rule 4b: no discord import, a "view" key assembled for a forward
    "view-key-assembled-for-a-forward": ("", (
        "def f(cb, x):\n    kw = {\"view\": x}\n    return cb(**kw)\n"
    )),
    "view-key-subscript-store": ("", (
        "def f(cb, x):\n    kw = {}\n    kw[\"view\"] = x\n    return cb(**kw)\n"
    )),
    # rule 1b (review r1 fold B1): the bind method used as a value
    "bind-method-alias-call": ("", "def f(client, v):\n    av = client.add_view\n    av(v)\n"),
    "bind-method-functools-partial": ("", (
        "import functools\n\ndef f(client, v):\n    functools.partial(client.add_view, v)()\n"
    )),
    "bind-method-loop-call_soon": ("", (
        "def f(loop, client, v):\n    loop.call_soon(client.add_view, v)\n"
    )),
    "bind-method-getattr-string": ("", (
        "def f(client, v):\n    getattr(client, \"add_view\")(v)\n"
    )),
    "bind-method-store_view-alias": ("", (
        "def f(state, v):\n    s = state.store_view\n    s(v, 1)\n"
    )),
}

# name -> (file inside the package, the v2 source text, its mutated form); every mutant
# edits ONE line of the built tree
IN_PLACE_EDITS = {
    "S1-unwrapped": (
        "discord/panelkit.py",
        "view=_bindable(self.build_render_view(disabled=True), self),  # S1 (cue)",
        "view=self.build_render_view(disabled=True),  # S1 (cue)",
    ),
    "S2-unwrapped": (
        "discord/panelkit.py",
        "view=_bindable(self.build_render_view(), self),  # S2 (error_message)",
        "view=self.build_render_view(),  # S2 (error_message)",
    ),
    "S3-unwrapped": (
        "discord/panelkit.py",
        "view=_bindable(self.build_render_view(), self),  # S3 (success)",
        "view=self.build_render_view(),  # S3 (success)",
    ),
    "S4-unwrapped": (
        "discord/panelkit.py",
        "view=_bindable(self.build_render_view(), self),  # S4 (_safe_error_edit)",
        "view=self.build_render_view(),  # S4 (_safe_error_edit)",
    ),
    "S5-unwrapped": (
        "discord/gateway.py",
        "            client.add_view(_bindable(clone, panel))\n",
        "            client.add_view(clone)\n",
    ),
    "S6-unwrapped": (
        "discord/gateway.py",
        "msg = await channel.send(embed=idle_embed, view=_bindable(clone, panel))",
        "msg = await channel.send(embed=idle_embed, view=clone)",
    ),
    "helper-owner-clause-removed": (
        "discord/panelkit.py",
        "    if not (type(view) is PanelCloneView and view._owner is owner and type(owner) is PanelKit):\n",
        "    if not (type(view) is PanelCloneView and type(owner) is PanelKit):\n",
    ),
    "helper-clone-type-clause-removed": (
        "discord/panelkit.py",
        "    if not (type(view) is PanelCloneView and view._owner is owner and type(owner) is PanelKit):\n",
        "    if not (view._owner is owner and type(owner) is PanelKit):\n",
    ),
    # A-29's predicate rewritten with isinstance (T-6429: exact types only)
    "helper-exact-type-reverted": (
        "discord/panelkit.py",
        "    if not (type(view) is PanelCloneView and view._owner is owner and type(owner) is PanelKit):\n",
        "    if not (isinstance(view, PanelCloneView) and view._owner is owner"
        " and isinstance(owner, PanelKit)):\n",
    ),
    # setup_hook binds the injected view without the door check
    "setup_hook-door-removed": (
        "discord/gateway.py",
        'panel = _require_panelkit(view, "build_client: view must be")',
        "panel = view",
    ),
    # summon_panel binds the raw factory result without the door check
    "summon-door-removed": (
        "discord/gateway.py",
        'panel = _require_panelkit(panel_factory(), "summon_panel: panel_factory must return")',
        "panel = panel_factory()",
    ),
    # a seventh bind site, itself a direct _bindable call: only the pinned list catches it
    "extra-site-added": (
        "discord/gateway.py",
        "            client.add_view(_bindable(clone, panel))\n",
        "            client.add_view(_bindable(clone, panel)); client.add_view(_bindable(clone, panel))\n",
    ),
}


def _scratch_pkg(tmp_path: Path) -> Path:
    dst = tmp_path / "yahir_reusable_bot"
    shutil.copytree(PKG_ROOT, dst, ignore=shutil.ignore_patterns("__pycache__"))
    return dst


def test_the_scratch_copy_of_the_package_is_clean(tmp_path: Path) -> None:
    assert guard_violations(_scratch_pkg(tmp_path)) == []


@pytest.mark.parametrize("mutant", sorted(ROGUE_FILES))
def test_a_rogue_file_makes_the_guard_red(tmp_path: Path, mutant: str) -> None:
    pkg = _scratch_pkg(tmp_path)
    where, source = ROGUE_FILES[mutant]
    path = pkg / where / "rogue.py"
    path.write_text(source, encoding="utf-8")
    rel, lines = path.relative_to(pkg).as_posix(), len(source.splitlines())
    own = [
        v for v in guard_violations(pkg)
        if (loc := _loc(v)) and loc.split(":")[0] == rel and 1 <= int(loc.split(":")[1]) <= lines
    ]
    assert own != [], f"guard blind to mutant {mutant!r} (no violation names {rel}:<line>)"


@pytest.mark.parametrize("mutant", sorted(IN_PLACE_EDITS))
def test_an_in_place_bypass_makes_the_guard_red(tmp_path: Path, mutant: str) -> None:
    pkg = _scratch_pkg(tmp_path)
    control = guard_violations(pkg)
    assert control == []  # (1) the unmutated scratch copy is clean
    fname, old, new = IN_PLACE_EDITS[mutant]
    text = (pkg / fname).read_text(encoding="utf-8")
    assert text.count(old) == 1, f"mutant anchor drifted: {old!r}"  # (2)
    own = f"{fname}:{text[: text.index(old)].count(chr(10)) + 1}"
    (pkg / fname).write_text(text.replace(old, new), encoding="utf-8")
    added = [v for v in guard_violations(pkg) if v not in control]
    assert added != [] and {_loc(v) for v in added} == {own}, (  # (3)
        f"guard did not name mutant {mutant!r} at {own}: {added}"
    )


@pytest.mark.parametrize(
    "snippet",
    [
        # Generic[I] is a Subscript: its value resolves (typing.Generic), so it stays clean
        "from typing import Generic, TypeVar\n\nI = TypeVar('I')\n\n"
        "class Box(Generic[I]):\n    pass\n",
        # builtins resolve too
        "class E(Exception):\n    pass\n\nclass O(object):\n    pass\n",
        # a literal ** with constant keys is still inspected, not refused
        "import discord\n\ndef f(log):\n    log.info('x', **{'a': 1})\n",
    ],
)
def test_resolvable_non_view_bases_and_literal_double_star_stay_clean(
    tmp_path: Path, snippet: str
) -> None:
    pkg = _scratch_pkg(tmp_path)
    (pkg / "ok_r2.py").write_text(snippet, encoding="utf-8")
    assert [v for v in guard_violations(pkg) if "ok_r2" in v] == []
