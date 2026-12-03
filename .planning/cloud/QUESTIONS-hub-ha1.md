# Proceeding on the recommendations unless you say

- **HA1-Q1: which release carries HA-1?** v2 bumps the hub to 0.4.0 (untagged); HA-1 builds after v2 and is additive
  (`slot_contributor`, `TapContext`, `TapError`; nothing existing changes).
  Options: (a) its own minor, 0.5.0 (v2 tagged v0.4.0 as reviewed, then HA-1 as v0.5.0); (b) fold into the untagged
  0.4.0 (one tag); (c) patch 0.4.1.
  **Recommendation: (a).** Why: tags are immutable and v2's 0.4.0 is a sealed, reviewed security release; an additive
  API is a minor under the 0.x rule (ECOSYSTEM §7), at the cost of one more tag (GsdAlertBot repins once to v0.5.0).

## HA-2 fold

No new owner-level question (0). HA-2 is additive, rides HA1-Q1's release (0.5.0) and the same repin; engineering
details are decided in the plan.

## Item-check fold (r13): Proceeding on the recommendations unless you say
- HA-IC3-Q1: r13 (aeea5e1) carries all five ruled items, but the single checker pass ic12c1 found 3 WARNINGs, so
  r13 is NOT sealed (D-2861, not forced). Two of them are text in the guide copy. IC12-02 comes from the ruling's own
  wording: "subsection N-118" is a plan-only anchor id and does not exist in EXTENSION-GUIDE.md. IC12-03 is an older
  pointer of the same class in Out of model item 2 ("Design 'The walk'"). The third, IC12-01, is a Task 1 selector
  (`G[12]` -> `G[124]`). All three are bounded text fixes with no behaviour change and need no new row.
  Recommendation: the triager item-checks ic12c1, then one more fold applies exactly the checker's three fixes, then
  one checker pass and seal. The alternative is that you accept them as build-step edits and seal r13 by ruling. That
  would need an explicit override, because D-2861 forbids forcing a seal here.
