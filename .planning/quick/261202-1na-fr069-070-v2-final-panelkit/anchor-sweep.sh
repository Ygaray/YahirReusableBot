#!/bin/bash
# quick 261202-1na anchor sweep (standing order T-6278; overlay design, translated from yahir-rig
# docs/evidence/yr-bl-241/anchor-sweep.sh; pre-check §B B1).
# Runs every "## Anchor map" row's sed against a scratch copy of the row's target file and requires exactly ONE changed
# line (a pure insert counts as one).
# Plan mode (default): the target text is the file at BASE plus the plan's MANDATED lines for that file that BASE lacks.
#   Mandated lines are DERIVED from the plan, per target file: every line of each fenced block introduced by a line
#   "Mandated in `PATH`:". Nothing is typed into this script. A Mandated block holds only lines the build WRITES; a row
#   over a line the build KEEPS has no Mandated line, so it anchors on BASE alone and a drifted base line fails it.
# --build (the unit's own verify after the build): nothing is appended; each sed runs on the REAL file in REPO's working
#   tree alone, so a mandated line the build left out, or a file not built, fails as ANCHOR.
# Base-line check (a row whose sed is `s/NEW/OLD/`, i.e. the build REPLACES the base line OLD by NEW): OLD, decoded from
#   the sed, must be a whole line of the file at BASE in plan mode, and no line of the real file may be EQUAL to it in
#   --build; either failure reports the row as ANCHOR. The check is whole-line only: a deleted base line left in place
#   fails, but a deleted NAME surviving inside another line (a docstring) does not (change-list.sh and the R rows cover
#   names; plan-check round 5 I-2).
# A map row (`| X-n |`) with no parsable sed cell fails as ANCHOR (no parsable sed); it is never skipped (round 5 I-6).
# usage: anchor-sweep.sh [--build] [REPO] [BASE] [PLAN]
#   (defaults: this checkout, e1513f5 (the plan base), this unit's plan). Plan heads run `anchor-sweep.sh`; the build's
#   verify runs `anchor-sweep.sh --build`.
set -euo pipefail
BUILD=0
if [ "${1:-}" = "--build" ]; then BUILD=1; shift; fi
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${1:-$(git -C "$HERE" rev-parse --show-toplevel)}
BASE=${2:-e1513f50c970a2884e58a0912aa5e257cef9c6c6}
PLAN=${3:-$HERE/261202-1na-PLAN.md}
exec /usr/bin/python3 -I - "$BUILD" "$REPO" "$BASE" "$PLAN" <<'PY'
import difflib, os, re, subprocess, sys, tempfile
build_mode, repo, base, plan = sys.argv[1] == "1", sys.argv[2], sys.argv[3], sys.argv[4]
text = open(plan, encoding="utf-8").read()
mandated = {}
for m in re.finditer(r"Mandated in `([^`]+)`:\s*\n\s*```[a-z]*\n(.*?)\n```", text, re.S):
    mandated.setdefault(m.group(1), []).extend(m.group(2).split("\n"))
SED = re.compile(r"`(sed -i '((?:[^'\\]|\\.)*)' ((?:yahir_reusable_bot|tests|scripts)/[\w./-]+|[A-Z][\w-]*\.md))`")

def unescape(rep):  # the replacement text of a sed s///, as a literal line (GNU sed escapes used by the plan)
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
            pool = [] if build_mode else [x for x in mandated.get(path, []) if x not in have]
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
            if s and s.group(2):  # a replaced base line: OLD must be at BASE (plan mode) / gone (--build)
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
mode = "--build (real files)" if build_mode else f"plan (base {base[:9]} + mandated lines)"
print(f"# {rows} sed rows, {bad} failing; mode: {mode}")
sys.exit(1 if bad or not rows else 0)
PY
