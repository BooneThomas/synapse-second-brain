# ADR-014: Time and Recency Display

**Status:** Accepted (Phase X2). Proposed by the builder; owner review pending.

## Context

In personal mode (Markdown vaults, code repos), files have modification timestamps. Showing
recency visually helps the user see which parts of their knowledge graph are actively maintained
versus stale.

## Options Considered

1. **Color-based recency:** map age to a color gradient (e.g. blue = old, orange = recent).
   - Pro: very visible.
   - Con: conflicts with cluster colors, the primary color channel.

2. **Brightness-based recency:** recent nodes glow 40% brighter than oldest nodes.
   - Pro: works alongside cluster colors, subtle but meaningful.
   - Con: less dramatic; hard to read exact age from brightness alone.

3. **Size-based recency:** recent = bigger.
   - Pro: very visible.
   - Con: conflicts with degree-based sizing.

## Decision

Option 2: brightness-based recency via the `vRecency` shader attribute. Each node gets
`recency = (mtime - minTime) / timeRange`, normalized 0–1. The fragment shader multiplies
brightness by `0.6 + 0.4 * recency`, so the oldest nodes are at 60% brightness and the
newest at 100%. Wikipedia nodes (no mtime) default to 1.0 (full brightness).

## Consequences

- **Positive:** personal builds show knowledge freshness at a glance.
- **Negative:** demo corpus (Wikipedia) has no meaningful mtime, so no visible effect there.
- **Extension:** could add a time slider or "growth" animation to replay knowledge accumulation.

## When I Would Choose Differently

If the visualization had more visual channels available (e.g. icon shapes or aura rings), a
dedicated recency indicator would be clearer. For now, brightness modulation is the least
disruptive addition to the existing visual language.
