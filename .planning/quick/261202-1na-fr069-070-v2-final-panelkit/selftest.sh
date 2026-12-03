#!/bin/bash
# quick 261202-1na selftest for anchor-sweep.sh and change-list.sh (standing order T-6278; D-2795, D-2799; pre-check
# §B B1 + n3). Works in a THROWAWAY DETACHED WORKTREE of REV (default HEAD), so it tests the scripts and the plan AS
# COMMITTED:
#   part 1  anchor-sweep.sh exits 0 in plan mode and change-list.sh exits 0; anchor-sweep.sh --build exits 1 at an
#           unbuilt head and lists the rows the build has not made yet (A-29, the `_bindable` predicate, among them);
#   part 2  each planted failure exits 1 with its marker: (a) a drifted MANDATED line (A-29's line rewritten in its
#           Mandated block, not in the row) -> A-29 ANCHOR and nothing else; a drifted KEPT base line (A-2 rewritten in
#           a commit used as BASE) -> A-2 ANCHOR; a build that writes A-3's replacement but keeps the deleted
#           `_GATE_METHODS` line -> A-3 ANCHOR (base line still present); an unlisted test that calls a changed name
#           (module.name and alias.name); an unlisted test that imports a changed name BARE and calls it (D-2795); an
#           unlisted package module that imports a changed name RELATIVELY, bare or as a module alias (n3); an unlisted
#           file whose basename (or stem) is a substring of a path the table names (D-2799); a named path dropped from
#           the table, or written as a basename only (D-2799). There is no schema chain: no tail-pin plant.
#   part 3  fixture rows (kept / new / replaced rows clean in plan mode, red then green in --build; missing, duplicate
#           and missing-file anchors; a map row with no parsable sed (round 5 I-6); empty inputs; a near-miss control).
#   part 4  redruns.sh (round 5 W-1, I-3): at the committed unbuilt head `redruns.sh check` FAILS (it reads the files,
#           so the criterion is not vacuous); on a fixture plan, saved runs pass, and each plant fails with its marker:
#           a red row whose run exits 0, a red row that crashes, a green guard whose run exits non-zero, and a run
#           saved with its CMD split into words (precheck-redruns.py requotes `"a or b"` as `'a or b'`, I-3); review r1
#           fold C1: a test BODY crash (ImportError) WITH a pytest `failed` summary (the current precheck refuses it
#           itself, T-6620, shown by a control), a mutation-proof file whose failures are in another row, a red row with no red marker, an MP
#           marker listed per param group with one group not red (review r1 fold b, R7-04); and
#           YAHIR_RIG unset or naming a tree without precheck-redruns.py (both exit 2).
#           part 2 also plants (review r1 fold C2) a scope cell naming `tests/test_reporting_hooks.py.bak`: no credit.
#   part 5  (review r2 fold, D-2840: Q-748 = 1, narrow) the pre-tag consumer grep of change 16 is a convenience, not a
#           complete list: a consumer test double it misses fails LOUDLY with the door's TypeError in the consumer's
#           repin test run. A fixture consumer test file holds the missed spellings (module-qualified, spaced, positional,
#           `patch.object(..., autospec=True)`): change 16's grep (read from the plan, not typed here) finds none of them
#           (a compact-spelling control shows the grep itself works); run against this worktree's package (asserted), each
#           double reaches `setup_hook` and `summon_panel` and is refused with the door's TypeError, summon before any
#           channel call; a plant that opens the door (`_require_panelkit` returns its argument) makes the fixture fail.
#           The interpreter is $SELFTEST_PY, default the main checkout's .venv/bin/python (the worktree has no venv).
#           precheck-redruns.py comes from $YAHIR_RIG (read-only). NO default (review r1 fold): this script and
#           redruns.sh exit 2 with a message when YAHIR_RIG is unset or the file is missing.
# The worktree is removed on exit. usage: selftest.sh [REV]     (exit 1 if any case is not as expected)
set -uo pipefail
[ -n "${YAHIR_RIG:-}" ] || { echo "selftest.sh: YAHIR_RIG is not set (export YAHIR_RIG=<yahir-rig clone>; no default)" >&2; exit 2; }
[ -f "$YAHIR_RIG/docs/triage/precheck-redruns.py" ] || { echo "selftest.sh: no $YAHIR_RIG/docs/triage/precheck-redruns.py (YAHIR_RIG must name the yahir-rig clone)" >&2; exit 2; }
HERE=$(cd "$(dirname "$0")" && pwd)
TOP=$(git -C "$HERE" rev-parse --show-toplevel); REL=${HERE#"$TOP"/}
REV=$(git -C "$TOP" rev-parse "${1:-HEAD}")
PBASE=e1513f50c970a2884e58a0912aa5e257cef9c6c6
TMP=$(mktemp -d); WT="$TMP/wt"
git -C "$TOP" worktree add -q --detach "$WT" "$REV" || { echo "WRONG  cannot create worktree of $REV"; exit 1; }
trap 'git -C "$TOP" worktree remove --force "$WT" >/dev/null 2>&1; git -C "$TOP" worktree prune; rm -rf "$TMP"' EXIT
D="$WT/$REL"; AS="$D/anchor-sweep.sh"; CL="$D/change-list.sh"; RR="$D/redruns.sh"; PLAN="$D/261202-1na-PLAN.md"
PRE="$YAHIR_RIG/docs/triage/precheck-redruns.py"
echo "# selftest — scripts and plan as committed at ${REV:0:12}, detached worktree $WT"
fail=0
expect() {  # name, want_rc, marker (ERE), cmd...
  local name=$1 want=$2 marker=$3; shift 3
  out=$("$@" 2>&1); rc=$?
  if [ "$rc" = "$want" ] && { [ -z "$marker" ] || grep -qE -- "$marker" <<<"$out"; }; then
    echo "ok     $name (exit $rc${marker:+, shows /$marker/})"
  else
    echo "WRONG  $name (exit $rc, want $want${marker:+ + /$marker/})"; echo "$out" | tail -8 | sed 's/^/       | /'; fail=1
  fi
}
reset_wt() { git -C "$WT" checkout -q -- . && git -C "$WT" clean -fdq; }
scope_edit() {  # $1 out, $2 python expr over the Change scope section text `sec` -> new text
  /usr/bin/python3 -I - "$PLAN" "$1" "$2" <<'PY'
import sys
src, out, expr = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding="utf-8").read()
a = s.index("## Change scope\n"); b = s.index("\n## ", a + 1)
sec = s[a:b]
open(out, "w", encoding="utf-8").write(s[:a] + eval(expr, {"sec": sec}) + s[b:])
PY
}

# ---- part 1: as committed
expect "committed: anchor sweep, plan mode"       0 "# [0-9]+ sed rows, 0 failing" "$AS" "$WT" "$PBASE" "$PLAN"
expect "committed: anchor sweep --build, unbuilt" 1 $'A-29\t.*ANCHOR' "$AS" --build "$WT" "$PBASE" "$PLAN"
expect "committed: change list"                   0 " 0 omission"          "$CL" "$PLAN" "$WT"
expect "committed: plan-time Q2 (all build)"      0 '"q2": \[\]'            python3 "$PRE" check "$PLAN" --json
expect "committed: redruns.sh check, unbuilt"     1 "red row\(s\), [0-9]+ guard row\(s\) selected, [1-9][0-9]* failing" env PLAN="$PLAN" ROOT="$WT" "$RR" check
reset_wt

# ---- part 2: planted failures on the committed plan / tree
# 2a' (B1 model case (a)) a drifted MANDATED line: A-29's predicate rewritten in its Mandated block, not in the row
/usr/bin/python3 -I - "$PLAN" "$TMP/p2a.md" <<'PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read().split("\n")
old = "    if not (type(view) is PanelCloneView and view._owner is owner and type(owner) is PanelKit):"
n = 0
for i, l in enumerate(s):
    if l == old:
        s[i] = l.replace("view._owner is owner", "view.owner is owner"); n += 1
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(s))
sys.exit(0 if n == 1 else 3)
PY
[ $? -eq 0 ] || { echo "WRONG  precondition: A-29's mandated line is not exactly once in the plan"; fail=1; }
expect "planted: drifted mandated line (A-29)"    1 $'^A-29\t.*0 changed\tANCHOR' "$AS" "$WT" "$PBASE" "$TMP/p2a.md"
expect "planted: ... and only that row fails"     1 "sed rows, 1 failing" "$AS" "$WT" "$PBASE" "$TMP/p2a.md"
# 2a  a drifted KEPT base line: A-2's line edited and committed in the worktree, that commit used as BASE
sed -i 's/^def _refuse_dynamic_items(items: list\[discord.ui.Item\]) -> None:/def _refuse_dynamic_items(items: list) -> None:/' \
  "$WT/yahir_reusable_bot/discord/panelkit.py"
git -C "$WT" -c user.email=selftest@invalid -c user.name=selftest commit -qam "selftest: drifted A-2" \
  || { echo "WRONG  precondition: cannot commit the drift"; fail=1; }
DRIFT=$(git -C "$WT" rev-parse HEAD)
expect "planted: drifted kept base line (A-2)"    1 $'^A-2\t.*0 changed\tANCHOR' "$AS" "$WT" "$DRIFT" "$PLAN"
expect "planted: ... and only that row fails"     1 "sed rows, 1 failing" "$AS" "$WT" "$DRIFT" "$PLAN"
git -C "$WT" checkout -q --detach "$REV"; reset_wt
# 2r  a build that writes A-3's replacement line but keeps the deleted `_GATE_METHODS` line (--build)
/usr/bin/python3 -I - "$WT/yahir_reusable_bot/discord/panelkit.py" <<'PY'
import sys
p = sys.argv[1]
open(p, "a", encoding="utf-8").write("\n\ndef _descriptor_names(obj: object) -> list[str]:\n    return []\n")
PY
expect "planted: deleted base line still present (A-3)" 1 $'^A-3\t.*1 changed\tANCHOR \\(base line still present' "$AS" --build "$WT" "$PBASE" "$PLAN"
reset_wt
# 2b unlisted test calls a changed name: module.name spelling
cat > "$WT/tests/test_planted_call.py" <<'PY'
import yahir_reusable_bot.discord.panelkit


def test_planted() -> None:
    yahir_reusable_bot.discord.panelkit._require_panelkit(object(), "door")
PY
expect "planted: unlisted test calls module.name" 1 "OMISSION	tests/test_planted_call.py	.*_require_panelkit\[mod" "$CL" "$PLAN" "$WT"
reset_wt
# 2c unlisted test calls a changed name: alias.name spelling (alias derived from the planted import)
cat > "$WT/tests/test_planted_alias.py" <<'PY'
from yahir_reusable_bot.discord import gateway as gw


def test_planted() -> None:
    assert gw.summon_panel
PY
expect "planted: unlisted test calls alias.name"  1 "OMISSION	tests/test_planted_alias.py	.*summon_panel\[alias" "$CL" "$PLAN" "$WT"
reset_wt
# 2d unlisted test imports a changed name BARE (renamed) and calls it (D-2795)
cat > "$WT/tests/test_planted_bare.py" <<'PY'
from yahir_reusable_bot.discord.panelkit import _require_panelkit as door_check


def test_planted() -> None:
    door_check(object(), "door")
PY
expect "planted: unlisted bare import + call"     1 "OMISSION	tests/test_planted_bare.py	.*_require_panelkit\[(mod,|alias,)*import" "$CL" "$PLAN" "$WT"
reset_wt
# 2d' (n3) unlisted package module that imports a changed name RELATIVELY (bare, renamed) and calls it
cat > "$WT/yahir_reusable_bot/discord/planted_rel.py" <<'PY'
from .panelkit import _require_panelkit as door_check


def planted() -> None:
    door_check(object(), "door")
PY
expect "planted: unlisted relative bare import (n3)" 1 "OMISSION	yahir_reusable_bot/discord/planted_rel.py	.*_require_panelkit\[import" "$CL" "$PLAN" "$WT"
reset_wt
# 2d'' (n3) unlisted package module that imports the MODULE relatively under an alias and calls alias.name
cat > "$WT/yahir_reusable_bot/discord/planted_rel_alias.py" <<'PY'
from . import gateway as gw


def planted() -> object:
    return gw.summon_panel
PY
expect "planted: unlisted relative module alias (n3)" 1 "OMISSION	yahir_reusable_bot/discord/planted_rel_alias.py	.*summon_panel\[alias" "$CL" "$PLAN" "$WT"
reset_wt
# 2e unlisted file whose basename is a substring of a named path (D-2799)
grep -qF '`yahir_reusable_bot/discord/panelkit.py`' "$PLAN" || { echo "WRONG  precondition: the plan no longer names yahir_reusable_bot/discord/panelkit.py"; fail=1; }
printf 'from yahir_reusable_bot.discord.panelkit import PanelKit\n\nP = PanelKit\n' > "$WT/tests/panelkit.py"
expect "planted: basename-substring file (D-2799)" 1 "OMISSION	tests/panelkit.py	" "$CL" "$PLAN" "$WT"
reset_wt
# 2f unlisted file whose stem is a substring of a named path, under docs/ (D-2799; docs/ is scanned)
mkdir -p "$WT/docs"; echo 'Call summon_panel from the bot loop.' > "$WT/docs/gateway.md"
expect "planted: stem-substring doc (D-2799)"     1 "OMISSION	docs/gateway.md	" "$CL" "$PLAN" "$WT"
reset_wt
# 2g a named path dropped from every Change scope cell
VICTIM=tests/test_reporting_hooks.py
scope_edit "$TMP/p2g.md" "sec.replace('\`$VICTIM\`', 'REMOVED')"
expect "planted: $VICTIM dropped from the table" 1 "OMISSION	$VICTIM	" "$CL" "$TMP/p2g.md" "$WT"
# 2h the same path written as its basename only (no basename credit, D-2799)
scope_edit "$TMP/p2h.md" "sec.replace('\`$VICTIM\`', '\`${VICTIM##*/}\`')"
expect "planted: $VICTIM named by basename only" 1 "OMISSION	$VICTIM	" "$CL" "$TMP/p2h.md" "$WT"
# 2i (review r1 fold C2) the same path written with a dot-word suffix: `...py.bak` names another file, no credit
scope_edit "$TMP/p2i.md" "sec.replace('\`$VICTIM\`', '\`$VICTIM.bak\`')"
grep -qF "$VICTIM.bak" "$TMP/p2i.md" || { echo "WRONG  precondition: the .bak plant did not land"; fail=1; }
expect "planted: $VICTIM named with a .bak suffix (C2)" 1 "OMISSION	$VICTIM	" "$CL" "$TMP/p2i.md" "$WT"

# ---- part 3: fixture rows (kept from r2, translated to the overlay format)
R="$TMP/repo"; mkdir -p "$R/yahir_reusable_bot/discord" "$R/tests"
cat > "$R/yahir_reusable_bot/discord/panelkit.py" <<'PY'
def _require_panelkit(view, door):
    return view
def build_render_view():
    return None
PY
echo 'from yahir_reusable_bot.discord.panelkit import _require_panelkit' > "$R/tests/test_x.py"
echo "See build_render_view." > "$R/EXTENSION-GUIDE.md"
git -C "$R" init -q && git -C "$R" add -A && git -C "$R" -c user.email=t@t -c user.name=t commit -qm fixture
BASE=$(git -C "$R" rev-parse HEAD)
mkplan() {
cat > "$1" <<'MD'
# fixture plan
## Anchor map
| A-1 | `yahir_reusable_bot/discord/panelkit.py` | `sed -i '/^def _require_panelkit(view, door):$/d' yahir_reusable_bot/discord/panelkit.py` | kept | x |
| A-2 | `tests/test_x.py` | `sed -i '/^from yahir_reusable_bot\.discord\.panelkit import _require_panelkit$/d' tests/test_x.py` | kept | x |
| A-3 | `yahir_reusable_bot/discord/panelkit.py` | `sed -i 's/^def _bindable(view, owner):$/def build_render_view():/' yahir_reusable_bot/discord/panelkit.py` | replaced | x |

Mandated in `yahir_reusable_bot/discord/panelkit.py`:
```python
def _bindable(view, owner):
```
## Change scope
| thing changed | users | handled how |
|---|---|---|
| `_require_panelkit` | `yahir_reusable_bot/discord/panelkit.py`:1, `tests/test_x.py`:1 | Task 1 |
| `build_render_view` | `EXTENSION-GUIDE.md`:1 | unchanged because a doc mention |
MD
}
addrow() {  # $1 plan, $2 row line: inserted before the Mandated block
  /usr/bin/python3 -I - "$1" "$2" <<'PY'
import sys
p, row = sys.argv[1], sys.argv[2]
s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write(s.replace("\n\nMandated in", "\n" + row + "\n\nMandated in", 1))
PY
}
P="$TMP/plan.md"; mkplan "$P"
expect "fixture clean: anchor sweep, plan mode"   0 "3 sed rows, 0 failing" "$AS" "$R" "$BASE" "$P"
expect "fixture: --build before the build"        1 $'A-3\t.*0 changed\tANCHOR \\(base line still present' "$AS" --build "$R" "$BASE" "$P"
cp -a "$R" "$TMP/rb"; sed -i 's/^def build_render_view():$/def _bindable(view, owner):/' "$TMP/rb/yahir_reusable_bot/discord/panelkit.py"
expect "fixture: --build after a correct build"   0 "3 sed rows, 0 failing" "$AS" --build "$TMP/rb" "$BASE" "$P"
expect "fixture clean: change list"               0 " 0 omission"  "$CL" "$P" "$R"
P1="$TMP/f1.md"; mkplan "$P1"; addrow "$P1" "| A-4 | \`yahir_reusable_bot/discord/panelkit.py\` | \`sed -i '/^def no_such_anchor():\$/d' yahir_reusable_bot/discord/panelkit.py\` | kept | x |"
expect "fixture: missing anchor"                  1 $'A-4\t.*0 changed\tANCHOR' "$AS" "$R" "$BASE" "$P1"
P2="$TMP/f2.md"; mkplan "$P2"; addrow "$P2" "| A-5 | \`yahir_reusable_bot/discord/panelkit.py\` | \`sed -i '/^    return/d' yahir_reusable_bot/discord/panelkit.py\` | kept | x |"
expect "fixture: duplicate anchor"                1 $'A-5\t.*2 changed\tANCHOR' "$AS" "$R" "$BASE" "$P2"
P3="$TMP/f3.md"; mkplan "$P3"; addrow "$P3" "| A-6 | \`tests/test_gone.py\` | \`sed -i '/^x = 1\$/d' tests/test_gone.py\` | kept | x |"
expect "fixture: anchor file missing"             1 $'A-6\t.*0 changed\tANCHOR' "$AS" "$R" "$BASE" "$P3"
cp -a "$R" "$TMP/r7"; echo "x = _require_panelkit_v2" > "$TMP/r7/tests/test_near.py"
expect "fixture control: near-miss name not a hit" 0 " 0 omission" "$CL" "$P" "$TMP/r7"
P10="$TMP/f10.md"; mkplan "$P10"; addrow "$P10" "| A-7 | \`yahir_reusable_bot/discord/panelkit.py\` | \`sed -e '/^x\$/d' yahir_reusable_bot/discord/panelkit.py\` | kept | x |"
expect "fixture: map row with no parsable sed (I-6)" 1 $'A-7\t-\t0 changed\tANCHOR \\(no parsable sed' "$AS" "$R" "$BASE" "$P10"
P8="$TMP/f8.md"; printf '# empty\n## Change scope\n| `a.py` | b | c |\n' > "$P8"
expect "fixture: empty anchor map fails closed"   1 "# 0 sed rows" "$AS" "$R" "$BASE" "$P8"
expect "fixture: empty names fail closed"         1 "0 derived names" "$CL" "$P8" "$R"
P9="$TMP/f9.md"; mkplan "$P9"; sed -i '/^| thing changed/,$d' "$P9"; printf -- '- `tests/test_x.py`\n' >> "$P9"
expect "fixture: a list line is not a table cell" 1 "0 scope paths" "$CL" "$P9" "$R"

# ---- part 4: redruns.sh on a fixture plan (round 5 W-1, I-3; review r1 fold C1 + YAHIR_RIG)
RP="$TMP/rr.md"; RROOT="$TMP/rr"; mkdir -p "$RROOT" "$TMP/fx"
# pytest-shaped fixture runs: a failure section per test id (`___ id ___` + an `E` line), FAILED summary lines, `N failed`
fx() {  # $1 script name, then "id|E-line" pairs; the script prints the run and exits 1
  local f="$TMP/fx/$1" p; shift
  {
    echo 'cat <<'"'"'OUT'"'"''
    echo 'FF'
    echo '=================================== FAILURES ==================================='
    for p in "$@"; do printf '____________________ %s ____________________\n\nE       %s\n\n' "${p%%|*}" "${p#*|}"; done
    echo '=========================== short test summary info ============================'
    for p in "$@"; do printf 'FAILED tests/test_x.py::%s\n' "${p%%|*}"; done
    echo "$# failed in 0.01s"
    echo 'OUT'
    echo 'exit 1'
  } > "$f"
}
fx red.sh 'test_one[p1]|AssertionError: non-operator reached the item: hits=[222]' \
  'test_two|AssertionError: non-operator reached the item: hits=[222]'
fx red5.sh 'test_five|AssertionError: non-operator reached the item: hits=[222]'
fx crash.sh "test_one[p1]|ImportError: cannot import name '_bindable' from 'panelkit'" \
  'test_two|AssertionError: non-operator reached the item: hits=[222]'
cat > "$RP" <<'MD'
# fixture plan
## Test rows
| id | claim | red marker | red run |
|---|---|---|---|
| R1 | quoted -k style | reason `hits=\[222\]` | `bash fx/red.sh -k "test_one or test_two"` -> `red-runs/R1.txt` build |
| R2 | cites R1 | reason `no such text` `hits=\[222\]` | `bash fx/red.sh -k "test_one or test_two"` -> `red-runs/R1.txt` build |
| R5 | another row | reason `hits=\[222\]` | `bash fx/red5.sh -k test_five` -> `red-runs/R5.txt` build |
| MP1 | turns R1[p1] red | rows `R1[p1]` | `bash fx/red.sh` -> `red-runs/MP1.txt` build |

| id | claim | guard run |
|---|---|---|
| R3 | a green guard | `bash -c "echo 3 passed in 0.01s"` -> `red-runs/R3.txt` build |
MD
rr() { env PLAN="$RP" ROOT="$RROOT" "$RR" "$@"; }
resave() {  # $1 saved file, $2 header command, $3 fixture script whose output becomes the body (exit 1)
  { echo "\$ $2"; bash "$3"; echo "exit: 1"; } > "$1"
}
expect "fixture control: plain precheck passes with no files" 0 '"build": 4' python3 "$PRE" check "$RP" --json
expect "fixture: redruns check before any save"   1 "R1	red	no saved file" rr check
expect "fixture: list dedupes a cited file"       0 "^R3	red-runs/R3.txt	" rr list
[ "$(rr list | wc -l)" = 4 ] || { echo "WRONG  fixture: list should print 4 distinct files"; fail=1; }
for r in R1 R5 MP1 R3; do rr save $r "$TMP" >/dev/null; done
expect "fixture: saved runs pass (header, ids, reason, MP rows)" 0 "4 red row\(s\), 1 guard row\(s\) selected, 0 failing" rr check
expect "fixture: ROWS filter selects one row"     0 "1 red row\(s\), 0 guard row\(s\) selected, 0 failing" rr check '^R2$'
R1CMD='bash fx/red.sh -k "test_one or test_two"'
cp "$RROOT/red-runs/R1.txt" "$TMP/R1.keep"; cp "$RROOT/red-runs/MP1.txt" "$TMP/MP1.keep"
sed -i 's/^exit: 1$/exit: 0/' "$RROOT/red-runs/R1.txt"
expect "planted: red row whose run exits 0"       1 "R1	red	.*exit 0: not red" rr check
printf '$ %s\nImportError: no module\nexit: 1\n' "$R1CMD" > "$RROOT/red-runs/R1.txt"
expect "planted: red row that crashes (no summary)" 1 "R1	red	.*is a crash" rr check
python3 "$PRE" save --out "$RROOT/red-runs/R1.txt" --cwd "$TMP" -- bash fx/red.sh -k "test_one or test_two" >/dev/null
expect "planted: CMD split into words (I-3)"      1 "R1	red	.*is the output of .bash fx/red.sh -k 'test_one" rr check
# C1a: the test BODY dies on ImportError and pytest still prints FAILED + `2 failed`. The current room checker catches
# it itself (T-6620: a test red on a non-assertion exception is a crash), so precheck's crash message is the one
# redruns.sh reports for the row (§B pre-check fix: control and marker updated; the plant is unchanged)
resave "$RROOT/red-runs/R1.txt" "$R1CMD" "$TMP/fx/crash.sh"
sed 's#^\(| R1 | .*\)` build |$#\1` |#' "$RP" > "$TMP/rr-r1-built.md"
expect "control: precheck alone refuses the body crash (T-6620)" 1 '"row": "R1", "problem": "[^"]*is a crash \(ImportError in a test\)' python3 "$PRE" check "$TMP/rr-r1-built.md" --root "$RROOT" --json
expect "planted: body crash WITH a pytest summary (C1)" 1 "R1	red	.*is a crash \(ImportError in a test\), not the assertion going red" rr check
cp "$TMP/R1.keep" "$RROOT/red-runs/R1.txt"
# C1b: a mutation-proof file whose failures are all in another row (R5's test_five): its listed row R1[p1] is not red
resave "$RROOT/red-runs/MP1.txt" "bash fx/red.sh" "$TMP/fx/red5.sh"
expect "planted: MP file whose failures are in another row (C1)" 1 "MP1	red	.*listed row R1\[p1\] has no FAILED id" rr check
cp "$TMP/MP1.keep" "$RROOT/red-runs/MP1.txt"
# R7-04 (review r1 fold b): a marker listing one entry per param group, as MP15 lists `R54[PanelKit-] R54[PanelCloneView-]`,
# fails when one group is not red: the saved MP1 run fails R1[p1] only, so `R1[p2]` has no FAILED id
sed 's#rows `R1\[p1\]`#rows `R1[p1] R1[p2]`#' "$RP" > "$TMP/rr-pergroup.md"
grep -qF 'rows `R1[p1] R1[p2]`' "$TMP/rr-pergroup.md" || { echo "WRONG  precondition: the per-group plant did not land"; fail=1; }
expect "planted: MP marker per group, one group not red (R7-04)" 1 "MP1	red	.*listed row R1\[p2\] has no FAILED id" env PLAN="$TMP/rr-pergroup.md" ROOT="$RROOT" "$RR" check
sed 's#^| R5 | another row | reason [^|]*|#| R5 | another row | - |#' "$RP" > "$TMP/rr-nomarker.md"
grep -q '^| R5 | another row | - |' "$TMP/rr-nomarker.md" || { echo "WRONG  precondition: the no-marker plant did not land"; fail=1; }
expect "planted: red row with no red marker (C1)" 1 "R5	red	no parsable red marker" env PLAN="$TMP/rr-nomarker.md" ROOT="$RROOT" "$RR" check
sed -i 's/^exit: 0$/exit: 1/' "$RROOT/red-runs/R3.txt"
expect "planted: green guard whose run exits 1"   1 "R3	guard	.*must end .exit: 0." rr check
# YAHIR_RIG has no default (review r1 fold): unset, or a tree without precheck-redruns.py, exits 2 with a message
expect "planted: YAHIR_RIG unset"                 2 "YAHIR_RIG is not set" env -u YAHIR_RIG PLAN="$RP" ROOT="$RROOT" "$RR" check
expect "planted: YAHIR_RIG without the precheck"  2 "no .*/docs/triage/precheck-redruns.py" env YAHIR_RIG="$TMP/no-rig" PLAN="$RP" ROOT="$RROOT" "$RR" check

# ---- part 5: test doubles the change-16 grep misses fail loudly at a door (review r2 fold, D-2840)
PY=${SELFTEST_PY:-$TOP/.venv/bin/python}
CONS="$TMP/consumer/tests"; mkdir -p "$CONS"
ERE=$(/usr/bin/python3 -I - "$PLAN" <<'PY'
import re, sys
line = next(l for l in open(sys.argv[1], encoding="utf-8") if l.startswith("16. **Version 0.4.0:**"))
pats = re.findall(r"`grep -rnE '([^']+)' tests/`", line)
print(pats[0] if len(pats) == 1 else "")
PY
)
[ -n "$ERE" ] || { echo "WRONG  precondition: change 16 does not hold exactly one pre-tag grep"; fail=1; }
cat > "$CONS/test_consumer_doubles.py" <<'PY'
"""A consumer's tests (fixture): test doubles of the panel classes in spellings the change-16 grep misses."""
from __future__ import annotations

import asyncio
import os
import sys
import types
from typing import Any
from unittest import mock
from unittest.mock import MagicMock, Mock, NonCallableMagicMock, create_autospec, patch

import discord
import pytest

import yahir_reusable_bot as pkg_root
import yahir_reusable_bot.discord as discord_pkg
from yahir_reusable_bot.discord import PanelCloneView, PanelKit, panelkit
from yahir_reusable_bot.discord.gateway import build_client, summon_panel

DOOR_TEXT = r"must (be|return) a PanelKit"


def _double(spelling: str) -> Any:
    if spelling == "qualified-spec":
        return MagicMock(spec=panelkit.PanelKit)
    if spelling == "qualified-autospec":
        return create_autospec(discord_pkg.PanelCloneView, instance=True)
    if spelling == "spaced-spec":
        return MagicMock(spec = PanelKit)
    if spelling == "spaced-spec_set":
        return MagicMock(spec_set = PanelCloneView)
    if spelling == "spaced-autospec":
        return create_autospec( PanelKit, instance=True)
    if spelling == "positional-Mock":
        return Mock(PanelKit)
    if spelling == "positional-NonCallableMagicMock":
        return NonCallableMagicMock(PanelKit)
    if spelling == "module-mock-qualified":
        return mock.MagicMock(spec=discord_pkg.PanelKit)
    with patch.object(sys.modules[__name__], "PanelKit", autospec=True) as factory:
        return factory.return_value


SPELLINGS = ["qualified-spec", "qualified-autospec", "spaced-spec", "spaced-spec_set", "spaced-autospec",
             "positional-Mock", "positional-NonCallableMagicMock", "module-mock-qualified", "patch.object-autospec"]


@pytest.fixture(autouse=True)
def _door_open_plant(monkeypatch: pytest.MonkeyPatch) -> None:
    if os.environ.get("FIXTURE_DOOR_OPEN"):
        import yahir_reusable_bot.discord.gateway as gw
        monkeypatch.setattr(gw, "_require_panelkit", lambda view, door: view)


def test_the_package_under_test_is_the_selftest_worktree() -> None:
    assert os.path.realpath(pkg_root.__file__).startswith(os.path.realpath(os.environ["FIXTURE_ROOT"]))


async def _noop(message: Any) -> None:
    return None


@pytest.mark.parametrize("spelling", SPELLINGS)
def test_setup_hook_refuses_the_double(spelling: str) -> None:
    async def _main() -> None:
        client = build_client(on_message=_noop, view=_double(spelling))
        await client.setup_hook()

    with pytest.raises(TypeError, match=DOOR_TEXT):
        asyncio.run(_main())


@pytest.mark.parametrize("spelling", SPELLINGS)
def test_summon_refuses_the_double_before_any_discord_call(spelling: str) -> None:
    calls: list[str] = []

    class _Chan:
        id = 5

        def pins(self) -> Any:
            calls.append("pins")
            raise AssertionError("pins reached")

        async def send(self, **kw: Any) -> Any:
            calls.append("send")
            raise AssertionError("send reached")

    async def _cb(*a: Any) -> None:
        calls.append("feedback")

    async def _main() -> None:
        await summon_panel(channel=_Chan(), bot_user=types.SimpleNamespace(id=1), idle_embed=discord.Embed(),
                           panel_factory=lambda: _double(spelling), is_owned=lambda m: False,
                           on_created=_cb, on_resummoned=_cb, on_strays_cleaned=_cb)

    with pytest.raises(TypeError, match=DOOR_TEXT):
        asyncio.run(_main())
    assert calls == []
PY
printf 'from unittest.mock import MagicMock\nfrom yahir_reusable_bot.discord import PanelKit\n\nD = MagicMock(spec=PanelKit)\n' > "$TMP/consumer/control_compact.py"
in_wt() { (cd "$WT" && "$@"); }
expect "committed: change-16 grep misses every fixture spelling" 1 "" grep -rnE "$ERE" "$CONS"
expect "control: change-16 grep finds the compact spelling"       0 "MagicMock\(spec=PanelKit\)" grep -rnE "$ERE" "$TMP/consumer/control_compact.py"
if [ -x "$PY" ]; then
  expect "committed: each missed double is refused at both doors (D-2840)" 0 "19 passed" in_wt env FIXTURE_ROOT="$WT" "$PY" -m pytest -q -p no:cacheprovider "$CONS/test_consumer_doubles.py"
  expect "planted: a door that accepts the double fails the fixture"      1 "18 failed" in_wt env FIXTURE_DOOR_OPEN=1 FIXTURE_ROOT="$WT" "$PY" -m pytest -q -p no:cacheprovider "$CONS/test_consumer_doubles.py"
  expect "control: the fixture asserts it runs this worktree's package"   1 "test_the_package_under_test_is_the_selftest_worktree" env FIXTURE_ROOT="$WT" "$PY" -m pytest -q -p no:cacheprovider "$CONS/test_consumer_doubles.py" -k test_the_package_under_test
else
  echo "WRONG  no interpreter at $PY (set SELFTEST_PY to a python with the repo's dependencies)"; fail=1
fi

[ $fail = 0 ] && echo "# selftest: every planted failure caught, every control clean" || echo "# selftest: FAILED"
exit $fail
