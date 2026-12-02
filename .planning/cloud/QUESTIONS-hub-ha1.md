# Proceeding on the recommendations unless you say

- **HA1-Q1: which release carries HA-1?** v2 bumps the hub to 0.4.0 (untagged); HA-1 builds after v2 and is additive
  (`slot_contributor`, `TapContext`, `TapError`; nothing existing changes).
  Options: (a) its own minor, 0.5.0 (v2 tagged v0.4.0 as reviewed, then HA-1 as v0.5.0); (b) fold into the untagged
  0.4.0 (one tag); (c) patch 0.4.1.
  **Recommendation: (a).** Why: tags are immutable and v2's 0.4.0 is a sealed, reviewed security release; an additive
  API is a minor under the 0.x rule (ECOSYSTEM §7), at the cost of one more tag (GsdAlertBot repins once to v0.5.0).
