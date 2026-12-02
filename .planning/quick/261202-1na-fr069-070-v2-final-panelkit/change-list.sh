#!/bin/bash
# quick 261202-1na DERIVED change-list grep (standing order T-6278). Every name under the plan's "## Derived names"
# (`- `name`` lines: each identifier the plan changes, removes or calls into) is grepped, as a whole word, over the
# package, the tests and the root docs (REPO/yahir_reusable_bot, REPO/tests, REPO/*.md, REPO/scripts). Every file found must be named in
# the plan's "## Change scope" or "## Change scope — hits needing no change" list. Exit 1 lists each omission
# (file + the names that hit it). .planning/ history is not scanned.
# usage: change-list.sh [PLAN] [REPO]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PLAN=${1:-$HERE/261202-1na-PLAN.md}
REPO=${2:-$(git -C "$HERE" rev-parse --show-toplevel)}
exec /usr/bin/python3 -I - "$PLAN" "$REPO" <<'PY'
import glob, os, re, sys
plan, repo = sys.argv[1], sys.argv[2]
sec, names, scope = None, [], set()
for line in open(plan, encoding="utf-8"):
    if line.startswith("## "):
        h = line.strip().lower()
        sec = "names" if h.startswith("## derived names") else "scope" if h.startswith("## change scope") else None
        continue
    m = re.match(r"^\s*-\s*`([^`]+)`", line)
    if m and sec == "names":
        names.append(m.group(1))
    elif m and sec == "scope":
        scope.add(m.group(1).strip().rstrip("/"))
if not names or not scope:
    print(f"FAIL: plan lists {len(names)} derived names and {len(scope)} scope paths (both must be non-empty)"); sys.exit(1)
files = []
for d in ("yahir_reusable_bot", "tests", "scripts"):
    files += [p for p in glob.glob(os.path.join(repo, d, "**", "*"), recursive=True)
              if os.path.isfile(p) and "__pycache__" not in p and not p.endswith(".pyc")]
files += [p for p in glob.glob(os.path.join(repo, "*.md")) if os.path.isfile(p)]
hits = {}
for n in names:
    pat = re.compile(r"(?<![\w])" + re.escape(n) + r"(?![\w])")
    for p in files:
        try:
            s = open(p, encoding="utf-8").read()
        except UnicodeDecodeError:
            continue
        if pat.search(s):
            hits.setdefault(os.path.relpath(p, repo), []).append(n)
print(f"# change list — {len(names)} derived names, {len(hits)} files hit, {len(scope)} files in Change scope")
for n in names:
    fs = sorted(f for f, ns in hits.items() if n in ns)
    print(f"{n}\t{len(fs)} file(s)\t{', '.join(fs) if fs else '(no hit: new or doc-only name)'}")
missing = sorted(f for f in hits if f not in scope)
for f in missing:
    print(f"OMISSION\t{f}\tnot in Change scope; hit by: {', '.join(sorted(set(hits[f])))}")
print(f"# {len(hits) - len(missing)} files covered, {len(missing)} omission(s)")
sys.exit(1 if missing else 0)
PY
