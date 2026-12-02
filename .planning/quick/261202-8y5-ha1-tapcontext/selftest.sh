#!/bin/bash
# quick 261202-8y5 (HA-1) selftest for anchor-sweep.sh, change-list.sh and redruns.sh. Adapted from v2's selftest.sh
# (quick 261202-1na) with two changes: (1) no git worktree: the tree under test is a scratch EXPORT (`git archive`,
# read-only on this repository) in a temp dir, and the drifted-BASE plant commits in a throwaway repository there, so
# nothing outside the temp dir and this task dir is written; (2) redruns.sh is self-contained (no YAHIR_RIG), so the
# YAHIR_RIG cases are gone and the precheck cases test this unit's own checker.
#   SOURCE of the scripts and the plan: this task dir's working copy (default) or `git archive REV` (selftest.sh REV).
#   part 1  anchor-sweep.sh plan mode exits 0; without the v2 overlay it exits 1 on the `v2` rows (V-1 among them);
#           --build exits 1 at the unbuilt head and lists the v2 rows (the build gate: v2 is not built) and HA-1's new
#           rows; change-list.sh exits 0; `redruns.sh check '^P'` (the saved probe runs) exits 0; `redruns.sh check`
#           (every row) exits 1 (the build's red-runs/ files do not exist yet).
#   part 2  planted failures, each exits 1 with its marker: a drifted HA-1 MANDATED line (N-9) -> N-9 ANCHOR only; a
#           drifted v2 MANDATED line in the overlay (V-1) -> V-1 ANCHOR only; (r4, HA-2) a drifted HA-2 MANDATED line in
#           gateway.py (N-95) -> N-95 ANCHOR only, and an unlisted file naming `registration_proof` -> OMISSION; a drifted KEPT base line (K-2, committed in
#           a throwaway repository used as BASE) -> K-2 ANCHOR only; a --build tree that writes the replaced line but
#           keeps the base line (N-32, pyproject version) -> ANCHOR (base line still present); unlisted files that use a
#           changed name (word, module alias, bare import, relative import); a basename-substring file; a named path
#           dropped, written as a basename only, or with a `.bak` suffix.
#   part 3  anchor-sweep fixtures: kept / v2-overlay / new / replaced rows; missing, duplicate and missing-file anchors;
#           a row with no parsable sed; empty inputs; a near-miss control.
#   part 4  redruns.sh on a fixture plan: saved runs pass; a red run that exits 0; a crash; a CMD requoted in the
#           header; a test BODY crash with a pytest `failed` summary (reason mismatch); an MP file whose failures are in
#           another row; an MP marker listed per param group with one group not red; (r2, R2-05) an MP file whose listed
#           row fails for another reason, and an MP marker with no reason to check; a red row with no marker; a guard
#           that exits 1; a build-tagged row with no file; (r6, Q2) a cell that still holds a macro (`{PRUNS}`): redruns.sh
#           expands nothing, so it is read literally and fails (no saved file); (r7, B1F-02) an MP marker whose own
#           `reason` matches no failure section of its listed rows (a probe reason still matches every one).
# usage: selftest.sh [REV]     (exit 1 if any case is not as expected; the temp dir is removed on exit)
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
TOP=$(cd "$HERE/../../.." && pwd); REL=${HERE#"$TOP"/}
PBASE=15d2c84512d4347e21b68012813126bb50e61282
V2REL=.planning/quick/261202-1na-fr069-070-v2-final-panelkit/261202-1na-PLAN.md
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
WT="$TMP/wt"; mkdir -p "$WT"
git -C "$TOP" archive "${1:-HEAD}" | tar -x -C "$WT" || { echo "WRONG  cannot export ${1:-HEAD}"; exit 1; }
if [ -z "${1:-}" ]; then rm -rf "$WT/$REL"; mkdir -p "$WT/$REL"; cp -a "$HERE/." "$WT/$REL/"; fi
D="$WT/$REL"; AS="$D/anchor-sweep.sh"; CL="$D/change-list.sh"; RR="$D/redruns.sh"; PLAN="$D/261202-8y5-PLAN.md"
OV="$WT/$V2REL"
echo "# selftest — scripts and plan from ${1:-the working copy of $REL}; tree = export of ${1:-HEAD} in $WT"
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
edit_line() {  # $1 src, $2 out, $3 old whole line, $4 new whole line: exactly one occurrence or exit 3
  /usr/bin/python3 -I - "$@" <<'PY'
import sys
src, out, old, new = sys.argv[1:5]
s = open(src, encoding="utf-8").read().split("\n")
n = s.count(old)
s = [new if l == old else l for l in s]
open(out, "w", encoding="utf-8").write("\n".join(s))
sys.exit(0 if n == 1 else 3)
PY
}
scope_edit() {  # $1 out, $2 python expr over the Change scope section text `sec` -> new text
  /usr/bin/python3 -I - "$PLAN" "$1" "$2" <<'PY'
import sys
src, out, expr = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding="utf-8").read()
a = s.index("## Change scope\n"); b = s.index("\n## ", a + 1)
open(out, "w", encoding="utf-8").write(s[:a] + eval(expr, {"sec": s[a:b]}) + s[b:])
PY
}
fresh() { rm -rf "$TMP/c"; cp -a "$WT" "$TMP/c"; }

# ---- part 1: as given
expect "plan mode (base + v2 overlay + HA-1 mandated)" 0 "# [0-9]+ sed rows, 0 failing" "$AS" "$TOP" "$PBASE" "$PLAN" "$OV"
expect "plan mode without the v2 overlay"            1 $'V-1\t.*ANCHOR' "$AS" "$TOP" "$PBASE" "$PLAN" -
expect "--build at the unbuilt head (v2 rows)"       1 $'V-1\t.*ANCHOR' "$AS" --build "$WT" "$PBASE" "$PLAN" "$OV"
expect "--build at the unbuilt head (HA-1 rows)"     1 $'N-1\t.*ANCHOR' "$AS" --build "$WT" "$PBASE" "$PLAN" "$OV"
expect "change list"                                 0 " 0 omission" "$CL" "$PLAN" "$WT"
expect "redruns check '^P' (saved probe runs)"       0 "red row\(s\), [0-9]+ guard row\(s\) selected, 0 failing" env PLAN="$PLAN" ROOT="$WT" "$RR" check '^P'
expect "redruns check (every row), unbuilt"          1 "no saved file at .planning/quick/261202-8y5-ha1-tapcontext/red-runs/" env PLAN="$PLAN" ROOT="$WT" "$RR" check

# ---- part 2: planted failures
L_N9='        raise TapError(text) from None'
edit_line "$PLAN" "$TMP/p-n9.md" "$L_N9" '        raise TapError(text) from exc' || { echo "WRONG  precondition: N-9's mandated line is not exactly once in the plan"; fail=1; }
expect "planted: drifted HA-1 mandated line (N-9)"   1 $'^N-9\t.*0 changed\tANCHOR' "$AS" "$TOP" "$PBASE" "$TMP/p-n9.md" "$OV"
expect "planted: ... and only that row fails"        1 "sed rows, 1 failing" "$AS" "$TOP" "$PBASE" "$TMP/p-n9.md" "$OV"
L_N95='        _keep_proof(client)  # HA-2: the setup_hook result, kept for BotThread.registration_mismatches()'
edit_line "$PLAN" "$TMP/p-n95.md" "$L_N95" '        _keep_proof(client)' || { echo "WRONG  precondition: N-95's mandated line is not exactly once in the plan"; fail=1; }
expect "planted: drifted HA-2 mandated line (N-95)"  1 $'^N-95\t.*0 changed\tANCHOR' "$AS" "$TOP" "$PBASE" "$TMP/p-n95.md" "$OV"
expect "planted: ... and only that row fails"        1 "sed rows, 1 failing" "$AS" "$TOP" "$PBASE" "$TMP/p-n95.md" "$OV"
L_V1='def _bindable(view: object, owner: object) -> PanelCloneView:'
edit_line "$OV" "$TMP/ov-v1.md" "$L_V1" 'def _bindable(view: object, owner: object) -> object:' || { echo "WRONG  precondition: V-1's line is not exactly once in v2's plan"; fail=1; }
expect "planted: drifted v2 mandated line (V-1)"     1 $'^V-1\t.*0 changed\tANCHOR' "$AS" "$TOP" "$PBASE" "$PLAN" "$TMP/ov-v1.md"
expect "planted: ... and only that row fails"        1 "sed rows, 1 failing" "$AS" "$TOP" "$PBASE" "$PLAN" "$TMP/ov-v1.md"
DR="$TMP/drift"; mkdir -p "$DR"; git -C "$TOP" archive "$PBASE" | tar -x -C "$DR"
sed -i 's/^    def build_render_view(self, \*, disabled: bool = False) -> PanelCloneView:$/    def build_render_view(self, *, disabled: bool = False) -> "PanelCloneView":/' "$DR/yahir_reusable_bot/discord/panelkit.py"
git -C "$DR" init -q && git -C "$DR" add -A && git -C "$DR" -c user.email=selftest@invalid -c user.name=selftest commit -qm drift
DRIFT=$(git -C "$DR" rev-parse HEAD)
expect "planted: drifted kept base line (K-2)"       1 $'^K-2\t.*0 changed\tANCHOR' "$AS" "$DR" "$DRIFT" "$PLAN" "$OV"
expect "planted: ... and only that row fails"        1 "sed rows, 1 failing" "$AS" "$DR" "$DRIFT" "$PLAN" "$OV"
fresh; printf 'version = "0.5.0"\n' >> "$TMP/c/pyproject.toml"
expect "planted: replaced base line kept (N-32)"     1 $'^N-32\t.*1 changed\tANCHOR \\(base line still present' "$AS" --build "$TMP/c" "$PBASE" "$PLAN" "$OV"
fresh; printf 'def test_planted() -> None:\n    assert "slot_contributor"\n' > "$TMP/c/tests/test_planted_word.py"
expect "planted: unlisted test names a new name (word)" 1 "OMISSION	tests/test_planted_word.py	.*slot_contributor\[word" "$CL" "$PLAN" "$TMP/c"
fresh; printf 'from yahir_reusable_bot.discord import panelkit as pk\n\nX = pk.ItemContributor\n' > "$TMP/c/tests/test_planted_alias.py"
expect "planted: unlisted test uses alias.name"      1 "OMISSION	tests/test_planted_alias.py	.*ItemContributor\[alias" "$CL" "$PLAN" "$TMP/c"
fresh; printf 'from yahir_reusable_bot.discord.panelkit import ItemContributor as IC\n\nX = IC\n' > "$TMP/c/tests/test_planted_bare.py"
expect "planted: unlisted bare import (renamed)"     1 "OMISSION	tests/test_planted_bare.py	.*ItemContributor\[(mod,|alias,)*import" "$CL" "$PLAN" "$TMP/c"
fresh; printf 'from .panelkit import ItemContributor as IC\n\nX = IC\n' > "$TMP/c/yahir_reusable_bot/discord/planted_rel.py"
expect "planted: unlisted relative bare import"      1 "OMISSION	yahir_reusable_bot/discord/planted_rel.py	.*ItemContributor\[import" "$CL" "$PLAN" "$TMP/c"
fresh; printf 'def test_planted() -> None:\n    assert "registration_proof"\n' > "$TMP/c/tests/test_planted_ha2.py"
expect "planted: unlisted test names an HA-2 name"   1 "OMISSION	tests/test_planted_ha2.py	.*registration_proof\[word" "$CL" "$PLAN" "$TMP/c"
fresh; printf 'X = "TapContext"\n' > "$TMP/c/tests/slots.py"
expect "planted: basename-substring file"            1 "OMISSION	tests/slots.py	" "$CL" "$PLAN" "$TMP/c"
VICTIM=tests/test_panel_view_sites.py
scope_edit "$TMP/p-drop.md" "sec.replace('\`$VICTIM\`', 'REMOVED')"
expect "planted: $VICTIM dropped from the table"     1 "OMISSION	$VICTIM	" "$CL" "$TMP/p-drop.md" "$WT"
scope_edit "$TMP/p-base.md" "sec.replace('\`$VICTIM\`', '\`${VICTIM##*/}\`')"
expect "planted: $VICTIM named by basename only"     1 "OMISSION	$VICTIM	" "$CL" "$TMP/p-base.md" "$WT"
scope_edit "$TMP/p-bak.md" "sec.replace('\`$VICTIM\`', '\`$VICTIM.bak\`')"
expect "planted: $VICTIM named with a .bak suffix"   1 "OMISSION	$VICTIM	" "$CL" "$TMP/p-bak.md" "$WT"

# ---- part 3: anchor-sweep fixtures (v2's set, plus a v2-overlay row)
R="$TMP/repo"; mkdir -p "$R/yahir_reusable_bot/discord" "$R/tests"
printf 'def _require_panelkit(view, door):\n    return view\ndef build_render_view():\n    return None\n' > "$R/yahir_reusable_bot/discord/panelkit.py"
echo 'from yahir_reusable_bot.discord.panelkit import _require_panelkit' > "$R/tests/test_x.py"
git -C "$R" init -q && git -C "$R" add -A && git -C "$R" -c user.email=t@t -c user.name=t commit -qm fixture
FB=$(git -C "$R" rev-parse HEAD)
FOV="$TMP/fov.md"; printf '# overlay\nMandated in `yahir_reusable_bot/discord/panelkit.py`:\n```python\ndef _bindable(view, owner):\n```\n' > "$FOV"
mkplan() {
cat > "$1" <<'MD'
# fixture plan
## Anchor map
| K-1 | `yahir_reusable_bot/discord/panelkit.py` | `sed -i '/^def _require_panelkit(view, door):$/d' yahir_reusable_bot/discord/panelkit.py` | kept | x |
| V-1 | `yahir_reusable_bot/discord/panelkit.py` | `sed -i '/^def _bindable(view, owner):$/d' yahir_reusable_bot/discord/panelkit.py` | v2 | x |
| N-1 | `yahir_reusable_bot/discord/slots.py` | `sed -i '/^class TapContext:$/d' yahir_reusable_bot/discord/slots.py` | new | x |
| N-2 | `yahir_reusable_bot/discord/panelkit.py` | `sed -i 's/^def build_render_view(\*, disabled=False):$/def build_render_view():/' yahir_reusable_bot/discord/panelkit.py` | replaced | x |

Mandated in `yahir_reusable_bot/discord/slots.py`:
```python
class TapContext:
```

Mandated in `yahir_reusable_bot/discord/panelkit.py`:
```python
def build_render_view(*, disabled=False):
```
## Change scope
| thing changed | users | handled how |
|---|---|---|
| `_require_panelkit` | `yahir_reusable_bot/discord/panelkit.py`:1, `tests/test_x.py`:1 | x |
MD
}
addrow() {
  /usr/bin/python3 -I - "$1" "$2" <<'PY'
import sys
p, row = sys.argv[1], sys.argv[2]
s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write(s.replace("\n\nMandated in", "\n" + row + "\n\nMandated in", 1))
PY
}
P="$TMP/plan.md"; mkplan "$P"
expect "fixture clean: plan mode with overlay"       0 "4 sed rows, 0 failing" "$AS" "$R" "$FB" "$P" "$FOV"
expect "fixture: v2 row needs the overlay"           1 $'V-1\t.*0 changed\tANCHOR' "$AS" "$R" "$FB" "$P" -
expect "fixture: --build before any build"           1 "4 sed rows, 3 failing" "$AS" --build "$R" "$FB" "$P" "$FOV"
cp -a "$R" "$TMP/rb"; printf 'def _bindable(view, owner):\n' >> "$TMP/rb/yahir_reusable_bot/discord/panelkit.py"
expect "fixture: --build after v2 only (HA-1 rows fail)" 1 "4 sed rows, 2 failing" "$AS" --build "$TMP/rb" "$FB" "$P" "$FOV"
sed -i 's/^def build_render_view():$/def build_render_view(*, disabled=False):/' "$TMP/rb/yahir_reusable_bot/discord/panelkit.py"
echo 'class TapContext:' > "$TMP/rb/yahir_reusable_bot/discord/slots.py"
expect "fixture: --build after v2 and HA-1"          0 "4 sed rows, 0 failing" "$AS" --build "$TMP/rb" "$FB" "$P" "$FOV"
expect "fixture clean: change list"                  0 " 0 omission" "$CL" "$P" "$R"
P1="$TMP/f1.md"; mkplan "$P1"; addrow "$P1" "| K-4 | \`yahir_reusable_bot/discord/panelkit.py\` | \`sed -i '/^def no_such_anchor():\$/d' yahir_reusable_bot/discord/panelkit.py\` | kept | x |"
expect "fixture: missing anchor"                     1 $'K-4\t.*0 changed\tANCHOR' "$AS" "$R" "$FB" "$P1" "$FOV"
P2="$TMP/f2.md"; mkplan "$P2"; addrow "$P2" "| K-5 | \`yahir_reusable_bot/discord/panelkit.py\` | \`sed -i '/^    return/d' yahir_reusable_bot/discord/panelkit.py\` | kept | x |"
expect "fixture: duplicate anchor"                   1 $'K-5\t.*2 changed\tANCHOR' "$AS" "$R" "$FB" "$P2" "$FOV"
P3="$TMP/f3.md"; mkplan "$P3"; addrow "$P3" "| K-6 | \`tests/test_gone.py\` | \`sed -i '/^x = 1\$/d' tests/test_gone.py\` | kept | x |"
expect "fixture: anchor file missing"                1 $'K-6\t.*0 changed\tANCHOR' "$AS" "$R" "$FB" "$P3" "$FOV"
P4="$TMP/f4.md"; mkplan "$P4"; addrow "$P4" "| K-7 | \`yahir_reusable_bot/discord/panelkit.py\` | \`sed -e '/^x\$/d' yahir_reusable_bot/discord/panelkit.py\` | kept | x |"
expect "fixture: map row with no parsable sed"       1 $'K-7\t-\t0 changed\tANCHOR \\(no parsable sed' "$AS" "$R" "$FB" "$P4" "$FOV"
cp -a "$R" "$TMP/r7"; echo "x = _require_panelkit_v2" > "$TMP/r7/tests/test_near.py"
expect "fixture control: near-miss name not a hit"   0 " 0 omission" "$CL" "$P" "$TMP/r7"
P8="$TMP/f8.md"; printf '# empty\n## Change scope\n| `a.py` | b | c |\n' > "$P8"
expect "fixture: empty anchor map fails closed"      1 "# 0 sed rows" "$AS" "$R" "$FB" "$P8" "$FOV"
expect "fixture: empty names fail closed"            1 "0 derived names" "$CL" "$P8" "$R"
expect "fixture: missing overlay file exits 2"       2 "no overlay plan" "$AS" "$R" "$FB" "$P" "$TMP/no-such-overlay.md"

# ---- part 4: redruns.sh on a fixture plan
RP="$TMP/rr.md"; RROOT="$TMP/rr"; mkdir -p "$RROOT" "$TMP/fx"
fx() {  # $1 script name, then "id|E-line" pairs; the script prints a pytest-shaped run and exits 1
  local f="$TMP/fx/$1" p; shift
  {
    echo 'cat <<'"'"'OUT'"'"''
    echo 'FF'
    echo '=================================== FAILURES ==================================='
    for p in "$@"; do printf '____________________ %s ____________________\n\nE       %s\n\n' "${p%%|*}" "${p#*|}"; done
    echo '=========================== short test summary info ============================'
    for p in "$@"; do printf 'FAILED tests/test_x.py::%s - x\n' "${p%%|*}"; done
    echo "$# failed in 0.01s"
    echo 'OUT'
    echo 'exit 1'
  } > "$f"
}
fx red.sh 'test_one[p1]|AssertionError: R1: a discord object reached app code: [x]' \
  'test_two|AssertionError: R1: a discord object reached app code: [x]'
fx red5.sh 'test_five|AssertionError: R5: a discord object reached app code: [x]'
fx crash.sh "test_one[p1]|ModuleNotFoundError: No module named 'planted'" \
  'test_two|AssertionError: R1: a discord object reached app code: [x]'
cat > "$RP" <<'MD'
# fixture plan
## Test rows
| id | claim | red marker | red run |
|---|---|---|---|
| PR1 | probe row, -k with words | reason `discord object reached` | `bash fx/red.sh -k "test_one or test_two"` -> `runs/PR1.txt` |
| R5 | build row | reason `R5: a discord` | `bash fx/red5.sh -k test_five` -> `red-runs/R5.txt` build |
| MP1 | turns PR1[p1] red | rows `PR1[p1]` reason `R1: a discord` | `bash fx/red.sh` -> `red-runs/MP1.txt` build |

| id | claim | guard run |
|---|---|---|
| PG1 | a green guard | `bash -c "echo 3 passed in 0.01s"` -> `runs/PG1.txt` |
MD
rr() { env PLAN="$RP" ROOT="$RROOT" "$RR" "$@"; }
expect "fixture: check before any save"              1 "PR1	red	no saved file" rr check
expect "fixture: list shows plan and build rows"     0 $'^R5\tred-runs/R5.txt\t.*\tred\tbuild' rr list
for r in PR1 R5 MP1 PG1; do rr save $r "$TMP" >/dev/null; done
expect "fixture: saved runs pass"                    0 "3 red row\(s\), 1 guard row\(s\) selected, 0 failing" rr check
expect "fixture: ROWS filter selects the probe rows" 0 "1 red row\(s\), 1 guard row\(s\) selected, 0 failing" rr check '^P'
cp "$RROOT/runs/PR1.txt" "$TMP/PR1.keep"; cp "$RROOT/red-runs/MP1.txt" "$TMP/MP1.keep"
sed -i 's/^exit: 1$/exit: 0/' "$RROOT/runs/PR1.txt"
expect "planted: red row whose run exits 0"          1 "PR1	red	.*exit 0: not red" rr check '^P'
printf '$ %s\nModuleNotFoundError: no module\nexit: 1\n' 'bash fx/red.sh -k "test_one or test_two"' > "$RROOT/runs/PR1.txt"
expect "planted: red row that crashes (no summary)"  1 "PR1	red	.*is a crash" rr check '^P'
{ echo "\$ bash fx/red.sh -k 'test_one or test_two'"; bash "$TMP/fx/red.sh"; echo "exit: 1"; } > "$RROOT/runs/PR1.txt"
expect "planted: CMD requoted in the header"         1 "PR1	red	.*is the output of .bash fx/red.sh -k 'test_one" rr check '^P'
{ echo '$ bash fx/red.sh -k "test_one or test_two"'; bash "$TMP/fx/crash.sh"; echo "exit: 1"; } > "$RROOT/runs/PR1.txt"
expect "planted: body crash WITH a pytest summary"   1 "PR1	red	.*test_one\[p1\] failed for another reason than predicted: ModuleNotFoundError" rr check '^P'
cp "$TMP/PR1.keep" "$RROOT/runs/PR1.txt"
{ echo '$ bash fx/red.sh'; bash "$TMP/fx/red5.sh"; echo "exit: 1"; } > "$RROOT/red-runs/MP1.txt"
expect "planted: MP file whose failures are in another row" 1 "MP1	red	.*listed row PR1\[p1\] has no FAILED id" rr check
{ echo '$ bash fx/red.sh'; bash "$TMP/fx/crash.sh"; echo "exit: 1"; } > "$RROOT/red-runs/MP1.txt"
expect "planted: MP file, listed row red for another reason" 1 "MP1	red	.*test_one\[p1\] \(row PR1\[p1\]\) failed for another reason than the row's: ModuleNotFoundError" rr check
cp "$TMP/MP1.keep" "$RROOT/red-runs/MP1.txt"
sed 's#rows `PR1\[p1\]` reason `R1: a discord`#rows `PR1[p1]`#' "$RP" > "$TMP/rr-noreason.md"
expect "planted: MP marker with no reason to check"  1 "MP1	red	listed row PR1\[p1\]: no reason to check" env PLAN="$TMP/rr-noreason.md" ROOT="$RROOT" "$RR" check
sed 's#rows `PR1\[p1\]` reason `R1: a discord`#rows `PR1[p1]` reason `R1: planted own reason`#' "$RP" > "$TMP/rr-ownreason.md"
expect "planted: MP own reason matches no failure (r7)" 1 "MP1	red	.*the MP's own reason .R1: planted own reason. matches no failure" env PLAN="$TMP/rr-ownreason.md" ROOT="$RROOT" "$RR" check
sed 's#rows `PR1\[p1\]`#rows `PR1[p1] PR1[p2]`#' "$RP" > "$TMP/rr-pergroup.md"
expect "planted: MP marker per group, one group not red" 1 "MP1	red	.*listed row PR1\[p2\] has no FAILED id" env PLAN="$TMP/rr-pergroup.md" ROOT="$RROOT" "$RR" check
sed 's#^| R5 | build row | reason [^|]*|#| R5 | build row | - |#' "$RP" > "$TMP/rr-nomarker.md"
expect "planted: red row with no red marker"         1 "R5	red	no parsable red marker" env PLAN="$TMP/rr-nomarker.md" ROOT="$RROOT" "$RR" check
sed -i 's/^exit: 0$/exit: 1/' "$RROOT/runs/PG1.txt"
expect "planted: green guard whose run exits 1"      1 "PG1	guard	.*must end .exit: 0." rr check '^P'
rm -f "$RROOT/red-runs/R5.txt"
expect "planted: build row with no file"             1 "R5	red	no saved file at red-runs/R5.txt" rr check '^R'
sed 's#`runs/PR1.txt`#`{PRUNS}/PR1.txt`#' "$RP" > "$TMP/rr-macro.md"
expect "planted: a macro left in a cell (r6: none expanded)" 1 "PR1	red	no saved file at \{PRUNS\}/PR1.txt" env PLAN="$TMP/rr-macro.md" ROOT="$RROOT" "$RR" check '^P'

[ $fail = 0 ] && echo "# selftest: every planted failure caught, every control clean" || echo "# selftest: FAILED"
exit $fail
