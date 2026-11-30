# GlyphWire

A YouTube Shorts channel: quick, informative, modern-futuristic motion graphics about news, built in Remotion.

Start here: [current handoff](docs/PROJECT_STATUS.md) → [approved decisions](docs/DECISIONS.md) → [mandatory production gates](docs/PRODUCTION.md) → [news visual system](docs/NEWS_VISUAL_SYSTEM.md). Audio production: [narration and alignment handoff](docs/AUDIO_HANDOFF.md). Agents also read [AGENTS.md](AGENTS.md).

## Quick start
```sh
npm install
npm run validate
npm run typecheck
npm start
npm run render:preview
npm run render:tariff
```
The tariff render is a visual proof, not a final video. Short is the existing topic-based preview engine; future adaptive modules are described in the news visual system and await implementation/approval; LegacyShort preserves the older lower-third layout.

## Layout

- brand/: approved design tokens, logos and owner-supplied music (rights confirmation open).
- src/brand/: typed brand layer, fonts, motion helpers and logo.
- src/shorts/: reusable topic renderer, hero components and legacy template.
- stories/: structured preview/story props.
- content/: canonical registry and provenance.
- config/: narrator and music configuration.
- scripts/: validation and local audio tools.
- publishing/ and analytics/: release and performance records (no invented data).

Generated media and private inputs stay outside public Git. Manual owner approval and upload only.

**Source-first rule:** retain editable story code and reproducibility records before rendering; never revise an exported GlyphWire MP4. See PRODUCTION.md. Historical raster proofs are reference only. Work on the active review branch until validated and merged; do not assume the default branch contains the latest decisions.
