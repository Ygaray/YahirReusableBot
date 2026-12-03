# Quick 261202-8y5 build: questions

## Proceeding on the recommendations unless you say

- **HAB-Q1: the version number at release.** The step order said not to bump the version, so `pyproject.toml` is still
  `version = "0.4.0"`. The CHANGELOG section reads `## 0.5.0 — unreleased (version not bumped, not tagged)`. Because of
  that, anchor rows N-32 and N-33 fail in `anchor-sweep.sh --build`, as instructed. Note that 0.4.0 itself is also
  untagged.
  Options:
  - (a) In the human-gated tag step, bump to 0.5.0 and change the heading to `(version bumped, not tagged)`. This makes
    N-32 and N-33 pass. Cut v0.4.0 and then v0.5.0, or only v0.5.0.
  - (b) Release HA-1 and HA-2 inside 0.4.0: merge the two sections, keep the version, and write a plan fold for
    N-32/N-33.
  - (c) Leave the version as it is.

  Recommendation: (a). HA-1 and HA-2 are additive and the sealed plan (HA1-Q1) already chose 0.5.0. The change is two
  lines, made in the tag step.

- **HAB-Q2: `change-list.sh` reports 1 omission.** The file is `tests/test_panel_final_bind.py`. v2's build added it
  after the plan base 15d2c84, so the plan's Change scope (written at that base) does not name it. It uses
  `build_client`, `build_render_view` and `setup_hook`. HA does not edit it (empty diff) and it passes. Fixing the
  omission means editing the sealed plan.
  Options:
  - (a) Accept it as a recorded deviation, and name the file in the plan's next fold, if one ever happens.
  - (b) Order a mechanical fold now: one exact path added to the `build_client` / `setup_hook` Change scope row, then a
    re-seal.

  Recommendation: (a). The plan's "unchanged because no signature, return value, refusal or log changes" holds for
  this file too, and the full suite proves it.

## Code r1 fold + v2 rebase (D-2883): Proceeding on the recommendations unless you say

- **HAF-Q1: the sealed plan's N-12 anchor after F1.** The F1 fix the ruling requires changes the mandated line
  `_TAP_RENDER: ContextVar[str] = ContextVar("_TAP_RENDER", default="canonical")` to hold `(current_task, mode)`, so
  `anchor-sweep.sh --build` now fails N-12 as well as N-32/N-33. The sealed plan is not edited. Recommended: accept
  N-12 as failing by the D-2883 ruling only (recorded as D-10 in the step report, the new line covered by H7T and
  MP50 in FOLD-code-r1.md); the alternative is a plan fold that re-states N-12, which reopens the seal.
