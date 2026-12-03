# Proceeding on the recommendation unless you say otherwise

- **HA1-Q1: which release carries HA-1?** v2 bumped the hub to 0.4.0 and left it untagged; HA-1 builds after v2 and
  is additive (three new names, nothing existing changes).
  Options: (a) HA-1 is its own minor, 0.5.0: v2 is tagged v0.4.0 exactly as reviewed, then HA-1 as v0.5.0;
  (b) fold HA-1 into the untagged 0.4.0, so one tag carries both; (c) a patch, 0.4.1.
  **Recommendation: (a).** Why: tags are immutable and v2's 0.4.0 notes are a sealed, reviewed security release;
  a separate minor keeps that release byte-for-byte and lets a consumer pin v0.4.0 without HA-1 (an additive
  public API is a minor under semver's 0.x rule, ECOSYSTEM §7, so (c) does not fit).
  The cost: two tags and, for GsdAlertBot, one repin to v0.5.0 (it needs both anyway).
