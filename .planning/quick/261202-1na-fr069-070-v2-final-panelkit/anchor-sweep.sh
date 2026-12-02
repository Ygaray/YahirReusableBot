#!/bin/bash
# quick 261202-1na anchor sweep (standing order T-6278; modelled on yahir-rig docs/evidence/yr-bl-453/anchor-sweep.sh).
# Reads the plan's "## Anchor map" rows  | <ID>-<n> | <path> | `<exact single-line substring>` |  and requires each
# substring to occur EXACTLY ONCE in its file. Prints the per-file anchor map (path, anchor id, line, count, ok/FAIL).
#   default : the files at BASE (git show BASE:path) — the tree the executor starts from.
#   --build : the REAL files in the working tree (REPO/path); also writes the per-file map to <plan dir>/anchor-map.txt.
# A file that does not exist at the source counts 0 (FAIL). A failing row is tagged `ANCHOR FAIL` (a drifted or missing
# mandated line). Exit 1 on any FAIL or when the plan has no anchor rows.
# usage: anchor-sweep.sh [--build] [PLAN] [REPO] [BASE]
set -euo pipefail
BUILD=0; if [ "${1:-}" = "--build" ]; then BUILD=1; shift; fi
HERE=$(cd "$(dirname "$0")" && pwd)
PLAN=${1:-$HERE/261202-1na-PLAN.md}
REPO=${2:-$(git -C "$HERE" rev-parse --show-toplevel)}
BASE=${3:-e1513f50c970a2884e58a0912aa5e257cef9c6c6}
exec /usr/bin/python3 -I - "$PLAN" "$REPO" "$BASE" "$BUILD" <<'PY'
import os, re, subprocess, sys
plan, repo, base, build = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
rows, in_map = [], False
for line in open(plan, encoding="utf-8"):
    if line.startswith("## "):
        in_map = line.strip().lower().startswith("## anchor map")
        continue
    if in_map:
        m = re.match(r"^\|\s*([A-Z]{1,3}-\d+)\s*\|\s*`?([\w./-]+)`?\s*\|\s*`([^`]+)`\s*\|", line)
        if m:
            rows.append(m.groups())
if not rows:
    print("FAIL: no '## Anchor map' rows found in", plan); sys.exit(1)
cache = {}
def text(path):
    if path not in cache:
        if build:
            p = os.path.join(repo, path)
            cache[path] = open(p, encoding="utf-8").read() if os.path.isfile(p) else None
        else:
            r = subprocess.run(["git", "-C", repo, "show", f"{base}:{path}"], capture_output=True, text=True)
            cache[path] = r.stdout if r.returncode == 0 else None
    return cache[path]
bad, out = 0, {}
for aid, path, sub in rows:
    src = text(path)
    if src is None:
        n, lines = 0, []
    else:
        lines = [i + 1 for i, l in enumerate(src.split("\n")) if sub in l]
        n = src.count(sub)
    ok = n == 1
    bad += not ok
    out.setdefault(path, []).append(f"  {aid}\tline {lines[0] if len(lines) == 1 else lines or '-'}\t{n} hit{'s' if n != 1 else ''}\t{'ok' if ok else 'ANCHOR FAIL'}\t{sub[:70]}")
src_label = "working tree (--build)" if build else f"base {base[:9]}"
report = [f"# anchor map — {len(rows)} anchors over {len(out)} files, source: {src_label}"]
for path in sorted(out):
    report.append(path); report.extend(out[path])
report.append(f"# {len(rows) - bad} ok, {bad} FAIL")
print("\n".join(report))
if build:
    open(os.path.join(os.path.dirname(os.path.abspath(plan)), "anchor-map.txt"), "w").write("\n".join(report) + "\n")
sys.exit(1 if bad else 0)
PY
