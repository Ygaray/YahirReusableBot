#!/bin/bash
# quick 261202-1na selftest for anchor-sweep.sh and change-list.sh: build a throwaway fixture repo + plan, show the
# clean case passes, then plant each failure and show each one is CAUGHT (exit 1 + the expected marker). Finally plant
# an omission into a copy of the REAL plan (one Change scope line dropped) and show the real-plan run catches it.
# usage: selftest.sh        (prints one line per case; exit 1 if any case is not as expected)
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
AS="$HERE/anchor-sweep.sh"; CL="$HERE/change-list.sh"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
R="$TMP/repo"; mkdir -p "$R/yahir_reusable_bot/discord" "$R/tests"
cat > "$R/yahir_reusable_bot/discord/panelkit.py" <<'PY'
def _require_panelkit(view, door):
    return view
def build_render_view():
    return None
PY
cat > "$R/tests/test_x.py" <<'PY'
from yahir_reusable_bot.discord.panelkit import _require_panelkit
PY
echo "See build_render_view." > "$R/EXTENSION-GUIDE.md"
git -C "$R" init -q && git -C "$R" add -A && git -C "$R" -c user.email=t@t -c user.name=t commit -qm fixture
BASE=$(git -C "$R" rev-parse HEAD)
mkplan() {  # $1 = output path; reads extra edits from the case
cat > "$1" <<'MD'
# fixture plan
## Anchor map
| A-1 | yahir_reusable_bot/discord/panelkit.py | `def _require_panelkit(view, door):` |
| A-2 | tests/test_x.py | `import _require_panelkit` |
## Derived names
- `_require_panelkit`
- `build_render_view`
## Change scope
- `yahir_reusable_bot/discord/panelkit.py`
- `tests/test_x.py`
## Change scope — hits needing no change
- `EXTENSION-GUIDE.md`
MD
}
fail=0
expect() {  # name, want_rc, marker, cmd...
  local name=$1 want=$2 marker=$3; shift 3
  out=$("$@" 2>&1); rc=$?
  if [ "$rc" = "$want" ] && { [ -z "$marker" ] || grep -q -- "$marker" <<<"$out"; }; then
    echo "ok     $name (exit $rc${marker:+, shows '$marker'})"
  else
    echo "WRONG  $name (exit $rc, want $want${marker:+ + '$marker'})"; echo "$out" | sed 's/^/       | /'; fail=1
  fi
}
P="$TMP/plan.md"; mkplan "$P"
expect "clean: anchor sweep at base"            0 "2 ok, 0 FAIL" "$AS" "$P" "$R" "$BASE"
expect "clean: anchor sweep --build (real files)" 0 "2 ok, 0 FAIL" "$AS" --build "$P" "$R" "$BASE"
expect "clean: change list"                      0 "0 omission"   "$CL" "$P" "$R"
# plant 1: an anchor that does not exist
P1="$TMP/p1.md"; mkplan "$P1"; sed -i 's/^## Derived names/| A-3 | yahir_reusable_bot\/discord\/panelkit.py | `def no_such_anchor():` |\n## Derived names/' "$P1"
expect "planted: missing anchor caught"          1 "A-3.*0 hits.*FAIL" "$AS" "$P1" "$R" "$BASE"
# plant 2: an anchor that occurs twice
P2="$TMP/p2.md"; mkplan "$P2"; sed -i 's/^## Derived names/| A-4 | yahir_reusable_bot\/discord\/panelkit.py | `    return` |\n## Derived names/' "$P2"
expect "planted: duplicate anchor caught"        1 "A-4.*2 hits.*FAIL" "$AS" "$P2" "$R" "$BASE"
# plant 3: an anchor in a file that does not exist
P3="$TMP/p3.md"; mkplan "$P3"; sed -i 's/^## Derived names/| A-5 | tests\/test_gone.py | `x = 1` |\n## Derived names/' "$P3"
expect "planted: anchor file missing caught"     1 "A-5.*0 hits.*FAIL" "$AS" "$P3" "$R" "$BASE"
# plant 4: the working tree drifts from base (anchor edited away) — --build sees the real files
cp -a "$R" "$TMP/r4"; sed -i 's/def _require_panelkit(view, door):/def _require_panelkit(view):/' "$TMP/r4/yahir_reusable_bot/discord/panelkit.py"
expect "planted: --build sees real-file drift"   1 "A-1.*0 hits.*FAIL" "$AS" --build "$P" "$TMP/r4" "$BASE"
# plant 5: a Change scope line dropped
P5="$TMP/p5.md"; mkplan "$P5"; sed -i '/^- `tests\/test_x.py`$/d' "$P5"
expect "planted: scope omission caught"          1 "OMISSION	tests/test_x.py" "$CL" "$P5" "$R"
# plant 6: a new file in the repo that names a derived name
cp -a "$R" "$TMP/r6"; echo "x = _require_panelkit" > "$TMP/r6/tests/test_planted.py"
expect "planted: unlisted new file caught"       1 "OMISSION	tests/test_planted.py" "$CL" "$P" "$TMP/r6"
# plant 7: a word-boundary near miss must NOT count (no false omission)
cp -a "$R" "$TMP/r7"; echo "x = _require_panelkit_v2" > "$TMP/r7/tests/test_near.py"
expect "control: near-miss name not a hit"       0 "0 omission"   "$CL" "$P" "$TMP/r7"
# plant 8: empty anchor map / empty names fail closed
P8="$TMP/p8.md"; printf '# empty\n## Change scope\n- `a`\n' > "$P8"
expect "planted: empty anchor map fails closed"  1 "no '## Anchor map' rows" "$AS" "$P8" "$R" "$BASE"
expect "planted: empty names fail closed"        1 "0 derived names" "$CL" "$P8" "$R"
# plant 9: the REAL plan with one Change scope line dropped (a file the derived grep actually hits)
REAL="$HERE/261202-1na-PLAN.md"
if [ -f "$REAL" ]; then
  f=$("$CL" "$REAL" 2>/dev/null | awk -F'\t' '/^[^#]/ && $2 ~ /file\(s\)/ {n=split($3,a,", "); for(i=1;i<=n;i++) print a[i]}' | sort -u \
      | while read -r c; do grep -qxF -- "- \`$c\`" "$REAL" && { echo "$c"; break; }; done)
  P9="$TMP/p9.md"; grep -vxF -- "- \`$f\`" "$REAL" > "$P9"
  if [ -n "$f" ] && "$CL" "$REAL" >/dev/null 2>&1; then
    expect "planted on REAL plan: drop '$f'"     1 "OMISSION	$f" "$CL" "$P9"
  else
    echo "WRONG  planted on REAL plan: the real plan's change list is not clean yet (or no scope file is hit)"; fail=1
  fi
fi
[ $fail = 0 ] && echo "# selftest: every planted failure caught, every control clean" || echo "# selftest: FAILED"
exit $fail
