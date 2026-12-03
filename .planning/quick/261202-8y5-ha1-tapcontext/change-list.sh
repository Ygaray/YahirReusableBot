#!/bin/bash
# quick 261202-8y5 (HA-1) DERIVED change-list grep. Copied from v2's change-list.sh (quick 261202-1na; standing order
# T-6278; D-2795 three spellings; D-2799 exact paths); only the defaults change (this unit's plan; REPO = this checkout
# found from the script's own path, so no git call is needed).
# Every name the plan changes, removes or calls into is DERIVED from the plan (n2): each backticked identifier in the
# FIRST cell ("thing changed") of a table row under "## Change scope" (nothing typed into a separate list). Each is grepped over REPO/yahir_reusable_bot, REPO/tests, REPO/docs (absent in this repo), REPO/scripts and every
# top-level REPO/*.md, in these spellings:
#   mod    `module.name`  — the full dotted module that defines the name at top level (derived by AST, re-exports in a
#                           package __init__ included), e.g. `yahir_reusable_bot.discord.panelkit._require_panelkit`;
#   alias  `alias.name`   — every module alias the repo uses for that module (derived by AST from `import m as a`,
#                           `from pkg import mod [as a]`), plus the module's last component (`panelkit.name`);
#   import the BARE name (and any `as` rename) in every file that imports it (`from module import name`, by AST),
#          relative imports included (`from .panelkit import name`, `from . import panelkit as pk`; n3);
#   word   the bare name as a whole word anywhere (docstrings, docs, attribute calls `obj.name`; the only spelling for
#          a name with no top-level owner in the repo, such as a method or a discord.py attribute).
# "Named" means the EXACT repo path (D-2799): a hit file counts as named only when its full repo-relative path is a
# token in some cell of a table row under a "## Change scope" heading. No basename, stem or \bword\b credit: a token
# `panelkit.py` or `discord/panelkit.py` does not name `yahir_reusable_bot/discord/panelkit.py`, and
# `yahir_reusable_bot/discord/panelkit.py.bak` does not name it either (no dot-word suffix credit, review r1 fold C2).
# Exit 1 lists each omission (file + the names and spellings that hit it). .planning/ history is not scanned.
# usage: change-list.sh [PLAN] [REPO]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PLAN=${1:-$HERE/261202-8y5-PLAN.md}
REPO=${2:-$(cd "$HERE/../../.." && pwd)}
exec /usr/bin/python3 -I - "$PLAN" "$REPO" <<'PY'
import ast, glob, os, re, sys
plan, repo = sys.argv[1], sys.argv[2]
PKG = "yahir_reusable_bot"

# ---- the plan: derived names + every exact path token in a Change scope table cell
# A token ends at the extension: a following word char, `/`, `-` or a dot-word suffix (`tests/test_x.py.bak`) means the
# cell names ANOTHER file, so no credit (review r1 fold C2, codex F5).
PATH_TOKEN = re.compile(r"(?<![\w./-])((?:[\w.-]+/)*[\w.-]+\.(?:py|md|sh|txt|toml|json|cfg|ini|ya?ml|lock))(?![\w/-]|\.\w)")
sec, names, scope = None, [], set()
for line in open(plan, encoding="utf-8"):
    if line.startswith("## "):
        h = line.strip().lower()
        sec = "scope" if h.startswith("## change scope") else None
        continue
    if sec == "scope" and line.lstrip().startswith("|") and not re.match(r"^\s*\|[\s|:-]+\|\s*$", line):
        cells = line.strip().strip("|").split("|")
        if cells[0].strip().lower() != "thing changed":
            for tok in re.findall(r"`([^`]+)`", cells[0]):
                if re.fullmatch(r"[A-Za-z_]\w*", tok) and tok not in names:
                    names.append(tok)
        for cell in cells:
            scope.update(PATH_TOKEN.findall(cell))
if not names or not scope:
    print(f"FAIL: plan gives {len(names)} derived names (first Change scope cells) and {len(scope)} scope paths in "
          "Change scope table cells (both must be non-empty)"); sys.exit(1)

# ---- the files scanned
files = []
for d in (PKG, "tests", "docs", "scripts"):
    files += [p for p in glob.glob(os.path.join(repo, d, "**", "*"), recursive=True)
              if os.path.isfile(p) and "__pycache__" not in p and not p.endswith(".pyc")]
files += [p for p in glob.glob(os.path.join(repo, "*.md")) if os.path.isfile(p)]
src = {}
for p in files:
    try:
        src[os.path.relpath(p, repo)] = open(p, encoding="utf-8").read()
    except UnicodeDecodeError:
        pass

def modname(rel):
    parts = rel[:-3].split("/")
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)

def absmod(rel, n):  # the absolute module an ImportFrom names (relative imports resolved against rel's package, n3)
    if not n.level:
        return n.module
    pkg = modname(rel).split(".") if rel.endswith("__init__.py") else modname(rel).split(".")[:-1]
    if n.level - 1 > len(pkg):
        return None
    head = pkg[: len(pkg) - (n.level - 1)]
    return ".".join(head + ([n.module] if n.module else [])) or None
trees = {}
for rel, s in src.items():
    if rel.endswith(".py"):
        try:
            trees[rel] = ast.parse(s)
        except SyntaxError:
            pass
modules = {modname(r): r for r in trees}

# top-level definitions per module (def/class/assign, plus from-imports = re-exports)
defs = {}
for rel, t in trees.items():
    d = set()
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            d.add(n.name)
        elif isinstance(n, ast.Assign):
            d.update(x.id for x in n.targets if isinstance(x, ast.Name))
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            d.add(n.target.id)
        elif isinstance(n, ast.ImportFrom) and absmod(rel, n) and rel.endswith("__init__.py"):
            d.update(a.asname or a.name for a in n.names)  # a package re-export (absolute or relative)
    defs[modname(rel)] = d

# imports per file: module aliases (alias -> module) and bare imports (local name -> (module, name))
aliases, bare = {}, {}
for rel, t in trees.items():
    for n in ast.walk(t):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.asname and a.name in modules:
                    aliases.setdefault(a.name, set()).add(a.asname)
        elif isinstance(n, ast.ImportFrom) and absmod(rel, n):
            mod = absmod(rel, n)
            for a in n.names:
                full = f"{mod}.{a.name}"
                if full in modules:
                    aliases.setdefault(full, set()).add(a.asname or a.name)
                elif mod in modules:
                    bare.setdefault(rel, {}).setdefault(a.name, set()).add(a.asname or a.name)

def rx(s):
    return re.compile(r"(?<![\w])" + s + r"(?![\w])")

hits = {}   # rel -> {name: set(spellings)}
for name in names:
    owners = sorted(m for m, d in defs.items() if name in d)
    pats = []
    for m in owners:
        pats.append(("mod", rx(re.escape(m) + r"\." + re.escape(name))))
        for al in sorted(aliases.get(m, set()) | {m.rsplit(".", 1)[-1]}):
            pats.append(("alias", re.compile(r"(?<![\w.])" + re.escape(al) + r"\." + re.escape(name) + r"(?![\w])")))
    word = rx(re.escape(name))
    for rel, s in src.items():
        kinds = {k for k, p in pats if p.search(s)}
        for local in bare.get(rel, {}).get(name, set()):
            if rx(re.escape(local)).search(s):
                kinds.add("import")
        if word.search(s):
            kinds.add("word")
        if kinds:
            hits.setdefault(rel, {}).setdefault(name, set()).update(kinds)

ORDER = ("mod", "alias", "import", "word")
def fmt(ks):
    return ",".join(k for k in ORDER if k in ks)
print(f"# change list — {len(names)} derived names, {len(hits)} files hit, {len(scope)} exact paths in Change scope cells")
print(f"# spellings: mod = module.name, alias = alias.name, import = bare name in a file that imports it, word = whole word")
for name in names:
    owners = sorted(m for m, d in defs.items() if name in d)
    fs = sorted(f for f, ns in hits.items() if name in ns)
    shown = ", ".join(f"{f}[{fmt(hits[f][name])}]" for f in fs) if fs else "(no hit: new or doc-only name)"
    print(f"{name}\towner: {', '.join(owners) or '-'}\t{len(fs)} file(s)\t{shown}")
missing = sorted(f for f in hits if f not in scope)
for f in missing:
    print(f"OMISSION\t{f}\tnot named (exact path) in a Change scope cell; hit by: "
          + ", ".join(f"{n}[{fmt(k)}]" for n, k in sorted(hits[f].items())))
print(f"# {len(hits) - len(missing)} files covered, {len(missing)} omission(s)")
sys.exit(1 if missing else 0)
PY
