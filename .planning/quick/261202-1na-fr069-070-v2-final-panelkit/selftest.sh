#!/bin/bash
# quick 261202-1na selftest for anchor-sweep.sh and change-list.sh (standing order T-6278; D-2795, D-2799).
# Works in a THROWAWAY DETACHED WORKTREE of REV (default HEAD), so it tests the scripts and the plan AS COMMITTED:
#   part 1  each script exits 0 on the committed plan and tree;
#   part 2  each planted failure in the worktree (or in a copy of the committed plan) exits 1 with its marker:
#           a drifted mandated line (ANCHOR); an unlisted test that calls a changed name (module.name and alias.name);
#           an unlisted test that imports a changed name BARE and calls it (D-2795); an unlisted file whose basename
#           (or stem) is a substring of a path the table names (D-2799); a named path dropped from the table, or
#           written as a basename only (D-2799: no basename credit). There is no schema chain: no tail-pin plant.
#   part 3  the fixture rows kept from r2 (missing / duplicate / missing-file anchors, empty inputs, a near-miss control).
# The worktree is removed on exit. usage: selftest.sh [REV]     (exit 1 if any case is not as expected)
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
TOP=$(git -C "$HERE" rev-parse --show-toplevel); REL=${HERE#"$TOP"/}
REV=$(git -C "$TOP" rev-parse "${1:-HEAD}")
TMP=$(mktemp -d); WT="$TMP/wt"
git -C "$TOP" worktree add -q --detach "$WT" "$REV" || { echo "WRONG  cannot create worktree of $REV"; exit 1; }
trap 'git -C "$TOP" worktree remove --force "$WT" >/dev/null 2>&1; git -C "$TOP" worktree prune; rm -rf "$TMP"' EXIT
D="$WT/$REL"; AS="$D/anchor-sweep.sh"; CL="$D/change-list.sh"; PLAN="$D/261202-1na-PLAN.md"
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
expect "committed: anchor sweep at base"          0 "# [0-9]+ ok, 0 FAIL" "$AS" "$PLAN" "$WT"
expect "committed: anchor sweep --build"          0 "# [0-9]+ ok, 0 FAIL" "$AS" --build "$PLAN" "$WT"
expect "committed: change list"                   0 " 0 omission"          "$CL" "$PLAN" "$WT"
reset_wt

# ---- part 2: planted failures on the committed plan / tree
# 2a drifted mandated line: anchor A-2's line edited in the real file
sed -i 's/^def _refuse_dynamic_items(items: list\[discord.ui.Item\]) -> None:/def _refuse_dynamic_items(items: list) -> None:/' \
  "$WT/yahir_reusable_bot/discord/panelkit.py"
expect "planted: drifted mandated line (A-2)"     1 "A-2.*0 hits.*ANCHOR FAIL" "$AS" --build "$PLAN" "$WT"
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

# ---- part 3: fixture rows kept from r2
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
| A-1 | yahir_reusable_bot/discord/panelkit.py | `def _require_panelkit(view, door):` |
| A-2 | tests/test_x.py | `import _require_panelkit` |
## Derived names
- `_require_panelkit`
- `build_render_view`
## Change scope
| thing changed | users | handled how |
|---|---|---|
| `_require_panelkit` | `yahir_reusable_bot/discord/panelkit.py`:1, `tests/test_x.py`:1 | Task 1 |
| `build_render_view` | `EXTENSION-GUIDE.md`:1 | unchanged because a doc mention |
MD
}
P="$TMP/plan.md"; mkplan "$P"
expect "fixture clean: anchor sweep at base"      0 "2 ok, 0 FAIL" "$AS" "$P" "$R" "$BASE"
expect "fixture clean: change list"               0 " 0 omission"  "$CL" "$P" "$R"
P1="$TMP/f1.md"; mkplan "$P1"; sed -i 's/^## Derived names/| A-3 | yahir_reusable_bot\/discord\/panelkit.py | `def no_such_anchor():` |\n## Derived names/' "$P1"
expect "fixture: missing anchor"                  1 "A-3.*0 hits.*ANCHOR FAIL" "$AS" "$P1" "$R" "$BASE"
P2="$TMP/f2.md"; mkplan "$P2"; sed -i 's/^## Derived names/| A-4 | yahir_reusable_bot\/discord\/panelkit.py | `    return` |\n## Derived names/' "$P2"
expect "fixture: duplicate anchor"                1 "A-4.*2 hits.*ANCHOR FAIL" "$AS" "$P2" "$R" "$BASE"
P3="$TMP/f3.md"; mkplan "$P3"; sed -i 's/^## Derived names/| A-5 | tests\/test_gone.py | `x = 1` |\n## Derived names/' "$P3"
expect "fixture: anchor file missing"             1 "A-5.*0 hits.*ANCHOR FAIL" "$AS" "$P3" "$R" "$BASE"
cp -a "$R" "$TMP/r7"; echo "x = _require_panelkit_v2" > "$TMP/r7/tests/test_near.py"
expect "fixture control: near-miss name not a hit" 0 " 0 omission" "$CL" "$P" "$TMP/r7"
P8="$TMP/f8.md"; printf '# empty\n## Change scope\n| `a.py` | b | c |\n' > "$P8"
expect "fixture: empty anchor map fails closed"   1 "no '## Anchor map' rows" "$AS" "$P8" "$R" "$BASE"
expect "fixture: empty names fail closed"         1 "0 derived names" "$CL" "$P8" "$R"
P9="$TMP/f9.md"; mkplan "$P9"; sed -i '/^| thing changed/,$d' "$P9"; printf -- '- `tests/test_x.py`\n' >> "$P9"
expect "fixture: a list line is not a table cell" 1 "0 scope paths" "$CL" "$P9" "$R"

[ $fail = 0 ] && echo "# selftest: every planted failure caught, every control clean" || echo "# selftest: FAILED"
exit $fail
