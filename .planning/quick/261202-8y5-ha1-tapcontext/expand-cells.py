"""r6 (pre-check Q2): expand the r2/r4 cell macros of 261202-8y5-PLAN.md into literal text, ONCE, in table rows only.

The room's checker (yahir-rig docs/triage/precheck-redruns.py) has no macro step, so every `red run`, `guard run` and
`red marker` cell must be literal. The values are exactly the ones redruns.sh expanded through r5, so every saved
header (written from the expanded command) still equals its cell. Idempotent: a plan with no macro is left unchanged.
usage: python3 expand-cells.py [PLAN]    (default: this task dir's plan; prints the count of rows changed)
"""
import os
import sys

TASK = ".planning/quick/261202-8y5-ha1-tapcontext"
MACROS = {
    "{PROBE2}": f"uv run --frozen pytest -q -p no:cacheprovider {TASK}/red-probes/test_ha2_probe.py",
    "{PROBE}": f"uv run --frozen pytest -q -p no:cacheprovider {TASK}/red-probes/test_ha1_probe.py",
    "{PRUNS}": f"{TASK}/red-probes/runs",
    "{TAP}": "uv run --frozen pytest -q tests/test_tap_context.py",
    "{SITES}": "uv run --frozen pytest -q tests/test_panel_view_sites.py",
    "{RRUNS}": f"{TASK}/red-runs",
    "{REG}": "uv run --frozen pytest -q tests/test_registration_proof.py",
    "{NOSLOTS}": r"No module named 'yahir_reusable_bot\.discord\.slots'",
    "{NOREG}": r"No module named 'yahir_reusable_bot\.discord\.registration'",
}

plan = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "261202-8y5-PLAN.md")
lines = open(plan, encoding="utf-8").read().split("\n")
changed = 0
for n, line in enumerate(lines):
    if not line.lstrip().startswith("|"):
        continue
    new = line
    for k, v in MACROS.items():
        new = new.replace(k, v)
    if new != line:
        lines[n] = new
        changed += 1
open(plan, "w", encoding="utf-8").write("\n".join(lines))
left = [n + 1 for n, line in enumerate(lines) if line.lstrip().startswith("|") and any(k in line for k in MACROS)]
print(f"{changed} table rows expanded; rows still holding a macro: {left or 'none'}")
sys.exit(1 if left else 0)
