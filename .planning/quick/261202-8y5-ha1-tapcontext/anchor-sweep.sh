#!/bin/bash
# quick 261202-8y5 (HA-1) anchor sweep. Adapted from v2's anchor-sweep.sh (quick 261202-1na, overlay design) with ONE
# change: a second overlay, v2's own plan, because HA-1 builds after v2 lands and v2 is planned, not built.
# Runs every "## Anchor map" row's sed against a scratch copy of the row's target file and requires exactly ONE changed
# line (a pure insert counts as one).
# Plan mode (default): the target text is the file at BASE, plus v2's MANDATED lines for that file that BASE lacks
#   (read from OVERLAY = v2's plan, every fenced block introduced by "Mandated in `PATH`:"), plus this plan's MANDATED
#   lines that neither has. So an HA-1 row may anchor on (a) a line at BASE (kind `kept`), (b) a line v2 writes (kind
#   `v2`: HA-1 depends on it; it exists only once v2 is built), or (c) a line HA-1 writes (kind `new` / `replaced`).
#   Nothing is typed into this script: both Mandated sets are derived from the two plans.
# --build (HA-1's own verify after its build): no overlay; each sed runs on the REAL file in REPO's working tree, so a
#   v2 line that is not built yet (the build gate: HA-1 builds after v2 lands), an HA-1 mandated line the build left
#   out, or a file not built fails as ANCHOR.
# Base-line check (a row whose sed is `s/NEW/OLD/`): OLD must be a whole line at BASE in plan mode, and no line of the
#   real file may be EQUAL to it in --build (whole-line only; names are covered by change-list.sh and the rows).
# A map row (`| X-n |`) with no parsable sed cell fails as ANCHOR (no parsable sed); it is never skipped.
# usage: anchor-sweep.sh [--build] [REPO] [BASE] [PLAN] [OVERLAY]
#   defaults: this checkout, 15d2c8451 (HA-1's plan base = v1 code e1513f5 + v2's sealed plan), this unit's plan,
#   v2's plan (.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md in REPO); OVERLAY `-` = none.
set -euo pipefail
BUILD=0
if [ "${1:-}" = "--build" ]; then BUILD=1; shift; fi
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${1:-$(cd "$HERE/../../.." && pwd)}
BASE=${2:-15d2c84512d4347e21b68012813126bb50e61282}
PLAN=${3:-$HERE/261202-8y5-PLAN.md}
OVERLAY=${4:-$REPO/.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md}
exec /usr/bin/python3 -I - "$BUILD" "$REPO" "$BASE" "$PLAN" "$OVERLAY" <<'PY'
import difflib, os, re, subprocess, sys, tempfile
build_mode, repo, base, plan, overlay = sys.argv[1] == "1", sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
MAND = re.compile(r"Mandated in `([^`]+)`:\s*\n\s*```[a-z]*\n(.*?)\n```", re.S)

def mandated_of(text):
    out = {}
    for m in MAND.finditer(text):
        out.setdefault(m.group(1), []).extend(m.group(2).split("\n"))
    return out

text = open(plan, encoding="utf-8").read()
mine = mandated_of(text)
if overlay != "-":
    if not os.path.isfile(overlay):
        print(f"anchor-sweep: no overlay plan at {overlay} (pass `-` for none)"); sys.exit(2)
    theirs = mandated_of(open(overlay, encoding="utf-8").read())
else:
    theirs = {}
SED = re.compile(r"`(sed -i '((?:[^'\\]|\\.)*)' ((?:yahir_reusable_bot|tests|scripts)/[\w./-]+|[A-Z][\w-]*\.md|pyproject\.toml))`")

def unescape(rep):
    return re.sub(r"\\x([0-9a-fA-F]{2})|\\(.)", lambda m: chr(int(m.group(1), 16)) if m.group(1) else m.group(2), rep)

def source(path):
    if build_mode:
        p = os.path.join(repo, path)
        return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
    got = subprocess.run(["git", "-C", repo, "show", f"{base}:{path}"], capture_output=True, text=True)
    return got.stdout if got.returncode == 0 else ""

in_map = False
bad = rows = 0
with tempfile.TemporaryDirectory() as tmp:
    for line in text.split("\n"):
        if line.startswith("## "):
            in_map = line.strip().lower().startswith("## anchor map")
            continue
        if not in_map or not re.match(r"^\| [A-Z]-\d+ \|", line):
            continue
        rid = line.split("|")[1].strip()
        if not SED.search(line):
            rows += 1
            bad += 1
            print(f"{rid}\t-\t0 changed\tANCHOR (no parsable sed)")
            continue
        for m in SED.finditer(line):
            cmd, script, path = m.group(1), m.group(2), m.group(3)
            src = source(path)
            have = set(src.split("\n"))
            pool = []
            if not build_mode:
                pool = [x for x in theirs.get(path, []) if x not in have]
                pool += [x for x in mine.get(path, []) if x not in have and x not in pool]
            body = src + ("\n" if src and not src.endswith("\n") else "") + "\n".join(pool) + "\n"
            f = os.path.join(tmp, "t" + os.path.splitext(path)[1])
            open(f, "w", encoding="utf-8").write(body)
            r = subprocess.run(["bash", "-c", cmd[: -len(path)] + f], capture_output=True, text=True)
            before, after = body.split("\n"), open(f, encoding="utf-8").read().split("\n")
            ops = difflib.SequenceMatcher(None, before, after, autojunk=False).get_opcodes()
            changed = (sum(i2 - i1 for op, i1, i2, _, _ in ops if op in ("replace", "delete"))
                       + sum(1 for op, *_ in ops if op == "insert"))
            note = ""
            s = re.match(r"^s/((?:[^/\\]|\\.)*)/((?:[^/\\]|\\.)*)/$", script)
            if s and s.group(2):
                old = unescape(s.group(2))
                n_old = src.split("\n").count(old)
                if not build_mode and n_old == 0:
                    note = " (base line not at BASE)"
                elif build_mode and n_old:
                    note = f" (base line still present x{n_old})"
            ok = r.returncode == 0 and changed == 1 and not note
            rows += 1
            bad += not ok
            print(f"{rid}\t{path}\t{changed} changed\t{'ok' if ok else 'ANCHOR'}{note}"
                  f"{'' if r.returncode == 0 else ' sed-error'}")
mode = ("--build (real files)" if build_mode
        else f"plan (base {base[:9]} + v2 mandated lines{'' if theirs else ' [no overlay]'} + HA-1 mandated lines)")
print(f"# {rows} sed rows, {bad} failing; mode: {mode}")
sys.exit(1 if bad or not rows else 0)
PY
