#!/bin/bash
# quick 261202-8y5 (HA-1) red-run helper. Adapted from v2's redruns.sh (quick 261202-1na) and SELF-CONTAINED: v2's
# script calls yahir-rig's docs/triage/precheck-redruns.py, which is not available in this session, so the precheck
# part (cell format, `save` file format, the plan-time Q2 checks) is re-implemented below with the same cell format and
# the same checks. No YAHIR_RIG, no network.
#
# The plan's tables with a `red run` or `guard run` column hold cells in precheck-redruns.py format:
#     `CMD` -> `PATH` [build]
# A `red run` table also has a `red marker` column:
#     R/H/P rows: reason `PATTERN` [`PATTERN` ...]  Python regexes, any one may match (a table cell cannot hold `|`)
#     MP rows:    rows `ID[sub] ID ...` [reason `PATTERN` ...]   the rows the mutation proof must turn red; `[sub]`
#                 narrows to the params whose pytest id contains `sub`; the optional `reason` patterns are added to
#                 each listed row's probe reasons (r2, R2-05: see the MP check below)
# Cell macros (r2, R2-07; expanded in every CMD and PATH before anything else, so a saved header is the EXPANDED
# command): {PROBE} = uv run --frozen pytest -q -p no:cacheprovider <task dir>/red-probes/test_ha1_probe.py,
# {PRUNS} = <task dir>/red-probes/runs, {TAP} = uv run --frozen pytest -q tests/test_tap_context.py,
# {SITES} = uv run --frozen pytest -q tests/test_panel_view_sites.py, {RRUNS} = <task dir>/red-runs; HA-2 fold (r4):
# {PROBE2} = uv run --frozen pytest -q -p no:cacheprovider <task dir>/red-probes/test_ha2_probe.py (the HA-2 probes, rows
# PJ*), {REG} = uv run --frozen pytest -q tests/test_registration_proof.py (the HA-2 build rows J1-J13, S2)
# (<task dir> = .planning/quick/261202-8y5-ha1-tapcontext). Marker macros (r4, expanded in the `red marker` cell only):
# {NOSLOTS} / {NOREG} = the regex `No module named 'yahir_reusable_bot\.discord\.slots'` / `...registration'`.
# `build` marks a run the BUILD makes (red-runs/, absent at the plan head). Probe rows (ids `P...`) carry no `build`
# tag: their files are saved at plan time under red-probes/runs/.
#
# `save ID CWD`  runs the row's CMD with `bash -c CMD` in CWD (env PYTHONDONTWRITEBYTECODE=1), and writes ROOT/PATH as:
#                line 1 `$ CMD` (the cell byte for byte), the combined stdout+stderr, last line `exit: N`.
# `check [ROWS]` (ROWS = an ERE over row ids, default every row) drops the `build` tag of every SELECTED row and checks
#                its file (rows not selected are not read):
#   every selected red row (precheck's Q2):
#     - the file exists, line 1 is `$ CMD` equal to the cell's CMD, the last line is `exit: N`;
#     - N != 0 (`exit 0: not red`), and the output has a pytest failure (a `FAILED` line or `N failed`;
#       otherwise `is a crash`: a collection error or a run that never reached a test);
#   then (v2's C1):
#     R/H/G/P rows - the FAILED ids name only the row's own tests (the `test_*` words of its `-k`, or its `::test_*`
#            node ids), each of them has at least one FAILED id, there is no `ERROR` summary line, and EVERY failure
#            section (`___ test_id ___` under FAILURES) has an `E` line matching one of the row's reason patterns;
#     MP rows - for each listed row, at least one FAILED id of that row's tests (from that row's own run cell),
#            within `[sub]` when given, AND (r2, R2-05) every such FAILED id has a failure section with an `E` line
#            matching that row's reason: the `reason` patterns of every probe row (id `P...`) whose `row` column is
#            the listed row, plus the MP marker's own `reason` patterns; a listed row with neither fails the check.
#   every selected guard row: header equal to the cell's CMD, `exit: 0`, a pytest `N passed` and no `failed`/`error`.
# usage (env PLAN = this unit's plan, ROOT = the checkout that holds the files; both default to this checkout):
#   redruns.sh list  [ROWS]     rows, one per distinct PATH: id TAB path TAB cmd TAB red|guard TAB build|plan
#   redruns.sh save  ID CWD
#   redruns.sh check [ROWS]     exit 0 when every selected row passes, 1 with one line per failing row, 2 on usage
# At the plan head: `check '^P'` (the probe runs, HA-1's P* and HA-2's PJ*) exits 0; `check` (every row) exits 1 because the build's red-runs/
# files do not exist yet (the build-time mode fails at the unbuilt head, as v2's does).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PLAN=${PLAN:-$HERE/261202-8y5-PLAN.md}
ROOT=${ROOT:-$(cd "$HERE/../../.." && pwd)}
exec /usr/bin/python3 -I - "$PLAN" "$ROOT" "$@" <<'PY'
import os, re, subprocess, sys
plan, root, argv = sys.argv[1], sys.argv[2], sys.argv[3:]
CELL = re.compile(r"^`(?P<cmd>[^`]+)`\s*(?:->|→)\s*`(?P<path>[^`]+)`\s*(?P<build>build)?\s*$")
SEP = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
MARK = re.compile(r"^(?P<kind>reason|rows)\s+(?P<body>(?:`[^`]+`\s*)+?)(?:\s*reason\s+(?P<extra>(?:`[^`]+`\s*)+))?$")
TASK = ".planning/quick/261202-8y5-ha1-tapcontext"
MACROS = {"{PROBE}": f"uv run --frozen pytest -q -p no:cacheprovider {TASK}/red-probes/test_ha1_probe.py",
          "{PRUNS}": f"{TASK}/red-probes/runs", "{TAP}": "uv run --frozen pytest -q tests/test_tap_context.py",
          "{SITES}": "uv run --frozen pytest -q tests/test_panel_view_sites.py", "{RRUNS}": f"{TASK}/red-runs",
          "{PROBE2}": f"uv run --frozen pytest -q -p no:cacheprovider {TASK}/red-probes/test_ha2_probe.py",
          "{REG}": "uv run --frozen pytest -q tests/test_registration_proof.py",
          "{NOSLOTS}": r"No module named 'yahir_reusable_bot\.discord\.slots'",
          "{NOREG}": r"No module named 'yahir_reusable_bot\.discord\.registration'"}

def expand(text):
    for k, v in MACROS.items():
        text = text.replace(k, v)
    return text

def cell_match(cell):
    """CELL on the macro-expanded cell (a macro never holds a backtick)."""
    return CELL.match(expand(cell))
KOPT = re.compile(r"""(?:^|\s)-k\s+(?:"([^"]+)"|'([^']+)'|(\S+))""")
NODE = re.compile(r"::(test_\w+)")
FAILED = re.compile(r"^FAILED (\S+)")
HEADER = re.compile(r"^_+ ([A-Za-z]\S*) _+$")

def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]

ROWCOL = {}  # probe row id -> its `row` column (the build row it probes)

def tables(lines):
    """(kind, row id, cell, marker cell) for every row of a table with a `red run` or `guard run` column."""
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and SEP.match(lines[i + 1]):
            head = [x.lower() for x in split_row(lines[i])]
            kind = "red" if "red run" in head else "guard" if "guard run" in head else None
            col = head.index(kind + " run") if kind else None
            mcol = head.index("red marker") if "red marker" in head else None
            rcol = head.index("row") if "row" in head else None
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                if kind:
                    c = split_row(lines[i])
                    if rcol is not None and rcol < len(c):
                        ROWCOL[c[0]] = c[rcol]
                    yield kind, c[0], c[col] if col < len(c) else "", c[mcol] if mcol is not None and mcol < len(c) else ""
                i += 1
            continue
        i += 1

def names_of(cmd):
    """The test functions a run selects: the test_* words of its -k expression, else its ::test_* node ids."""
    m = KOPT.search(cmd)
    if m:
        expr = next(g for g in m.groups() if g)
        return sorted(set(re.findall(r"\btest_\w+", expr)))
    return sorted(set(NODE.findall(cmd)))

def failed_ids(out):
    return [m.group(1).split("::")[-1] for m in map(FAILED.match, out.splitlines()) if m]

def sections(out):
    secs, cur, inside = {}, None, False
    for line in out.splitlines():
        if re.match(r"^=+ FAILURES =+$", line):
            inside = True; continue
        if inside and re.match(r"^=+ .* =+$", line):
            break
        hd = HEADER.match(line) if inside else None
        if hd:
            cur = hd.group(1); secs.setdefault(cur, []); continue
        if inside and cur and line.startswith("E "):
            secs[cur].append(line[1:].strip())
    return secs

def named(tid, names, sub=None):
    base, _, param = tid.partition("[")
    return (not names or base in names) and (sub is None or sub in param)

def read_saved(path, cmd):
    """(body lines, exit code) or an error string."""
    if not os.path.isfile(path):
        return f"no saved file at {os.path.relpath(path, root)}"
    body = open(path, errors="replace").read().splitlines()
    if not body or not body[0].startswith("$ ") or not re.match(r"^exit: -?\d+$", body[-1]):
        return f"{os.path.relpath(path, root)} wasn't written by `save` (no `$ CMD` header or `exit: N` trailer)"
    if body[0][2:] != cmd:
        return f"{os.path.relpath(path, root)} is the output of `{body[0][2:]}`, not the cell's command"
    return body[1:-1], int(body[-1].split()[1])

lines = open(plan, encoding="utf-8").read().split("\n")
found = list(tables(lines))
if not argv or argv[0] not in ("list", "save", "check"):
    print("usage: redruns.sh list [ROWS] | save ID CWD | check [ROWS]", file=sys.stderr); sys.exit(2)
if not any(k == "red" for k, *_ in found) or not any(k == "guard" for k, *_ in found):
    print(f"{plan}: needs a `red run` table and a `guard run` table", file=sys.stderr); sys.exit(2)
verb = argv[0]
sel = re.compile(argv[1] if verb in ("list", "check") and len(argv) > 1 else ".*")

if verb == "list":
    seen = set()
    for kind, rid, cell, _ in found:
        m = cell_match(cell)
        if sel.search(rid) and m and m["path"] not in seen:
            seen.add(m["path"])
            print(f"{rid}\t{m['path']}\t{m['cmd']}\t{kind}\t{'build' if m['build'] else 'plan'}")
    sys.exit(0)

if verb == "save":
    if len(argv) != 3:
        print("save needs ID CWD", file=sys.stderr); sys.exit(2)
    hit = [c for k, r, c, _ in found if r == argv[1]]
    m = cell_match(hit[0]) if hit else None
    if not m:
        print(f"no parsable cell for row {argv[1]}", file=sys.stderr); sys.exit(2)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(["bash", "-c", m["cmd"]], cwd=argv[2], capture_output=True, text=True, env=env)
    out = os.path.join(root, m["path"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"$ {m['cmd']}\n{r.stdout}{r.stderr}")
        if not (r.stdout + r.stderr).endswith("\n"):
            f.write("\n")
        f.write(f"exit: {r.returncode}\n")
    print(f"saved {m['path']} (exit {r.returncode})")
    sys.exit(0)

bad = []
cmd_of = {}
for kind, rid, cell, _ in found:
    m = cell_match(cell)
    if m and rid not in cmd_of:
        cmd_of[rid] = m["cmd"]
probe_marks = {}
for kind, rid, cell, mk in found:
    pm = MARK.match(expand(mk.strip())) if kind == "red" and rid.startswith("P") else None
    if pm and pm["kind"] == "reason":
        probe_marks[rid] = re.findall(r"`([^`]+)`", pm["body"])
n_red = n_guard = 0
for kind, rid, cell, mk in found:
    if not sel.search(rid):
        continue
    m = cell_match(cell)
    if kind == "guard":
        n_guard += 1
        if not m:
            bad.append(f"{rid}\tguard\tcell isn't `CMD` -> `PATH` [build]"); continue
        got = read_saved(os.path.join(root, m["path"]), m["cmd"])
        if isinstance(got, str):
            bad.append(f"{rid}\tguard\t{got}"); continue
        body, rc = got
        if rc != 0:
            bad.append(f"{rid}\tguard\t{m['path']} exit: {rc}: a green guard must end `exit: 0`"); continue
        out = "\n".join(body)
        if not re.search(r"\b\d+ passed\b", out) or re.search(r"\b\d+ (failed|errors?)\b", out):
            bad.append(f"{rid}\tguard\t{m['path']} has no clean pytest `N passed` summary")
        continue
    n_red += 1
    if not m:
        bad.append(f"{rid}\tred\tcell isn't `CMD` -> `PATH` [build]"); continue
    mm = MARK.match(expand(mk.strip()))
    if not mm:
        bad.append(f"{rid}\tred\tno parsable red marker (reason `PATTERN`... or rows `ID[sub] ...`)"); continue
    got = read_saved(os.path.join(root, m["path"]), m["cmd"])
    if isinstance(got, str):
        bad.append(f"{rid}\tred\t{got}"); continue
    body, rc = got
    out = "\n".join(body)
    if rc == 0:
        bad.append(f"{rid}\tred\t{m['path']} exit 0: not red"); continue
    if not re.search(r"^FAILED |\b\d+ failed\b", out, re.M):
        bad.append(f"{rid}\tred\t{m['path']} is a crash (exit {rc}, no pytest failure)"); continue
    ids, items = failed_ids(out), re.findall(r"`([^`]+)`", mm["body"])
    if mm["kind"] == "rows":
        extra = re.findall(r"`([^`]+)`", mm["extra"] or "")
        secs = sections(out)
        for ref in " ".join(items).split():
            r = re.match(r"^([A-Z]+[\w-]*?)(?:\[([^\]]+)\])?$", ref)
            if not r or r.group(1) not in cmd_of:
                bad.append(f"{rid}\tred\tmarker names {ref!r}, not a row with a run cell"); continue
            names = names_of(cmd_of[r.group(1)])
            mine = [t for t in ids if named(t, names, r.group(2))]
            if not mine:
                bad.append(f"{rid}\tred\t{m['path']}: listed row {ref} has no FAILED id "
                           f"(failed: {', '.join(ids[:4]) or 'none'}{' ...' if len(ids) > 4 else ''})"); continue
            pats = [re.compile(x) for x in extra + [p for pid, pm in probe_marks.items()
                                                    if ROWCOL.get(pid) == r.group(1) for p in pm]]
            if not pats:
                bad.append(f"{rid}\tred\tlisted row {ref}: no reason to check (no probe row for it, no `reason` "
                           "in the MP marker)"); continue
            off = [t for t in mine if not any(p.search("\n".join(secs.get(t, []))) for p in pats)]
            if off:
                first = (secs.get(off[0]) or ["no E line"])[0]
                bad.append(f"{rid}\tred\t{m['path']}: {off[0]} (row {ref}) failed for another reason than the "
                           f"row's: {first[:120]}")
        continue
    names, pats = names_of(m["cmd"]), [re.compile(x) for x in items]
    if not ids:
        bad.append(f"{rid}\tred\t{m['path']}: no FAILED id in the pytest summary"); continue
    if re.search(r"^ERROR ", out, re.M):
        bad.append(f"{rid}\tred\t{m['path']}: an ERROR summary line (a setup or collection error, not the row)"); continue
    strays = [t for t in ids if not named(t, names)]
    if strays:
        bad.append(f"{rid}\tred\t{m['path']}: FAILED ids outside the row's tests: {', '.join(strays[:3])}"); continue
    missing = [n for n in names if not any(t.partition("[")[0] == n for t in ids)]
    if missing:
        bad.append(f"{rid}\tred\t{m['path']}: no FAILED id for {', '.join(missing)}"); continue
    secs = sections(out)
    off = [t for t in ids if not any(p.search("\n".join(secs.get(t, []))) for p in pats)]
    if off:
        first = (secs.get(off[0]) or ["no E line"])[0]
        bad.append(f"{rid}\tred\t{m['path']}: {off[0]} failed for another reason than predicted: {first[:120]}")
for b in bad:
    print(b)
print(f"# {n_red} red row(s), {n_guard} guard row(s) selected, {len(bad)} failing")
sys.exit(1 if bad or not (n_red + n_guard) else 0)
PY
