#!/bin/bash
# quick 261202-1na red-run helper (pre-check §B B2; plan-check round 5: W-1, I-3, I-5).
# The plan's "## Test rows" section holds two tables, both in yahir-rig precheck-redruns.py cell format
# (`CMD` -> `PATH` build):
#   "red run" column   red-first rows (R*, MP*). precheck-redruns.py reads this table.
#   "guard run" column green guards. Their saved run must end `exit: 0`. precheck-redruns.py does not read this table
#                      (it has no `red run` column); this script checks it.
# The `build` tag lets the plan pass the plan-time Q2 check before red-runs/ exists. After the build has written the
# files, `check` re-reads the selected rows as PLAN-TIME rows: it drops their `build` tag in a derived copy of the plan
# and runs precheck-redruns.py check on that copy, so each saved red file must carry its cell's `$ CMD` header, a
# non-zero `exit: N` trailer and an assertion marker (not a crash). Each saved guard file must carry its header,
# `exit: 0` and a pytest `N passed` line with no `failed` or `error` count. So the criterion reads the files.
# precheck-redruns.py is used read-only from ${YAHIR_RIG:-$HOME/yahir-rig}/docs/triage/precheck-redruns.py.
# usage (env PLAN = this unit's plan, ROOT = the checkout that holds red-runs/; both default to this checkout):
#   redruns.sh list  [ROWS]    rows to save, one per distinct PATH: id TAB path TAB cmd TAB red|guard
#   redruns.sh save  ID CWD    run row ID's cell CMD in CWD with precheck-redruns.py save. CMD is passed as ONE argument,
#                              so the `$ CMD` header equals the cell byte for byte (no requoting of `-k "a or b"`, I-3)
#   redruns.sh check [ROWS]    exit 0 when every selected row's saved file passes, 1 with one line per failing row
#   ROWS is an ERE over row ids (default: every row). Task 1 checks '^R', Tasks 2 and 3 check every row. Rows not
#   selected keep their `build` tag, so they pass without being read.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
RIG=${YAHIR_RIG:-$HOME/yahir-rig}
PRE="$RIG/docs/triage/precheck-redruns.py"
[ -f "$PRE" ] || { echo "redruns.sh: no $PRE (set YAHIR_RIG to the yahir-rig clone)" >&2; exit 2; }
PLAN=${PLAN:-$HERE/261202-1na-PLAN.md}
ROOT=${ROOT:-$(git -C "$HERE" rev-parse --show-toplevel)}
exec /usr/bin/python3 -I - "$PRE" "$PLAN" "$ROOT" "$@" <<'PY'
import json, os, re, subprocess, sys, tempfile
pre, plan, root, argv = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
CELL = re.compile(r"^`(?P<cmd>[^`]+)`\s*(?:->|→)\s*`(?P<path>[^`]+)`\s*(?P<build>build)?\s*$")
SEP = re.compile(r"^\s*\|[\s:|-]+\|\s*$")

def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]

def tables(lines):
    """Yield (kind, row id, cell, line index) for every row of a table with a `red run` or `guard run` column."""
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and SEP.match(lines[i + 1]):
            head = [h.lower() for h in split_row(lines[i])]
            kind = "red" if "red run" in head else "guard" if "guard run" in head else None
            col = head.index(kind + " run") if kind else None
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                if kind:
                    cells = split_row(lines[i])
                    yield kind, cells[0], cells[col] if col < len(cells) else "", i
                i += 1
            continue
        i += 1

text = open(plan, encoding="utf-8").read()
lines = text.split("\n")
found = list(tables(lines))
if not argv or argv[0] not in ("list", "save", "check"):
    print("usage: redruns.sh list [ROWS] | save ID CWD | check [ROWS]", file=sys.stderr); sys.exit(2)
verb = argv[0]
if not any(k == "red" for k, *_ in found) or not any(k == "guard" for k, *_ in found):
    print(f"{plan}: needs a `red run` table and a `guard run` table", file=sys.stderr); sys.exit(2)
sel = re.compile(argv[1] if verb in ("list", "check") and len(argv) > 1 else ".*")

if verb == "list":
    seen = set()
    for kind, rid, cell, _ in found:
        m = CELL.match(cell)
        if sel.search(rid) and m and m["path"] not in seen:
            seen.add(m["path"])
            print(f"{rid}\t{m['path']}\t{m['cmd']}\t{kind}")
    sys.exit(0)

if verb == "save":
    if len(argv) != 3:
        print("save needs ID CWD", file=sys.stderr); sys.exit(2)
    hit = [(k, c) for k, r, c, _ in found if r == argv[1]]
    m = CELL.match(hit[0][1]) if hit else None
    if not m:
        print(f"no parsable cell for row {argv[1]}", file=sys.stderr); sys.exit(2)
    sys.exit(subprocess.run(["python3", pre, "save", "--out", os.path.join(root, m["path"]), "--cwd", argv[2],
                             "--", m["cmd"]]).returncode)

# check: red rows through precheck-redruns.py on a copy with the selected rows' `build` tag dropped
bad = []
view = list(lines)
for kind, rid, cell, i in found:
    if kind == "red" and sel.search(rid):
        cells = view[i].rsplit("` build |", 1)
        if len(cells) == 2:
            view[i] = cells[0] + "` |" + cells[1]
with tempfile.TemporaryDirectory() as tmp:
    p = os.path.join(tmp, "plan-built-view.md")
    open(p, "w", encoding="utf-8").write("\n".join(view))
    r = subprocess.run(["python3", pre, "check", p, "--root", root, "--json"], capture_output=True, text=True)
    try:
        q2 = json.loads(r.stdout)["q2"]
    except (ValueError, KeyError):
        print(f"precheck-redruns.py check failed: exit {r.returncode} {r.stderr.strip()}"); sys.exit(1)
    bad += [f"{x['row']}\tred\t{x['problem']}" for x in q2]
    if r.returncode not in (0, 1) or (r.returncode == 1) != bool(q2):
        bad.append(f"-\tred\tprecheck-redruns.py exit {r.returncode} with {len(q2)} finding(s)")
n_red = sum(1 for k, r_, *_ in found if k == "red" and sel.search(r_))
# guard rows: header is the cell's command, `exit: 0`, a pytest `N passed` line and no failed/error count
n_guard = 0
for kind, rid, cell, _ in found:
    if kind != "guard" or not sel.search(rid):
        continue
    n_guard += 1
    m = CELL.match(cell)
    if not m:
        bad.append(f"{rid}\tguard\tcell isn't `CMD` -> `PATH` [build]"); continue
    f = os.path.join(root, m["path"])
    if not os.path.isfile(f):
        bad.append(f"{rid}\tguard\tno saved file at {m['path']}"); continue
    body = open(f, errors="replace").read().splitlines()
    if not body or not body[0].startswith("$ ") or not re.match(r"^exit: -?\d+$", body[-1]):
        bad.append(f"{rid}\tguard\t{m['path']} wasn't written by `save`"); continue
    if body[0][2:].strip() != m["cmd"].strip():
        bad.append(f"{rid}\tguard\t{m['path']} is the output of `{body[0][2:].strip()}`, not the cell's command"); continue
    if body[-1] != "exit: 0":
        bad.append(f"{rid}\tguard\t{m['path']} {body[-1]}: a green guard must end `exit: 0`"); continue
    out = "\n".join(body[1:-1])
    if not re.search(r"\b\d+ passed\b", out) or re.search(r"\b\d+ (failed|errors?)\b", out):
        bad.append(f"{rid}\tguard\t{m['path']} has no clean pytest `N passed` summary")
for b in bad:
    print(b)
print(f"# {n_red} red row(s), {n_guard} guard row(s) selected, {len(bad)} failing")
sys.exit(1 if bad or not (n_red + n_guard) else 0)
PY
