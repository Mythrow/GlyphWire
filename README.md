# GlyphWire

Short, informative modern-futuristic news videos for YouTube Shorts, generated programmatically from editable source using a browser-independent Python rendering pipeline (approved 2026-11-30; reusable R11 core implemented and regression-qualified).

Official repository: https://github.com/Mythrow/GlyphWire.

## Start here
- [Current handoff](docs/PROJECT_STATUS.md) — actual state and next work.
- [Agent instructions](AGENTS.md) — operating constraints.
- [Approved decisions](docs/DECISIONS.md) — owner-approved policy.
- [Editorial policy](docs/EDITORIAL_POLICY.md) — global sourcing, bias review, fact-checking, freshness and speed-to-publication.
- [Production architecture and authority hierarchy](docs/ARCHITECTURE.md) — one renderer, reusable modules, test-only templates.
- [Offline asset recovery](docs/ASSET_RECOVERY.md) — pinned assets and recovery commands.
- [Reusable renderer](docs/RENDERER.md) — architecture and render command.
- [Production](docs/PRODUCTION.md) — mandatory source-first and QA gates.
- [Visual system](docs/NEWS_VISUAL_SYSTEM.md) — design implementation.
- [Audio handoff](docs/AUDIO_HANDOFF.md) — Work-only narration contract.
- [Roadmap](docs/ROADMAP.md) — future milestones.
- Exact settings: brand/tokens.json, brand/fonts.json, config/motion-r11.json, config/audio.json.
- [Archive](docs/archive/README.md) — historical context, not instructions.

Active review branch: glyphwire/production-foundation (PR #9); check current head. Keep GlyphWire self-contained. No publication or merge without owner approval.

## Local setup
Python 3.11+ with Pillow (FreeType), CairoSVG and FFmpeg/ffprobe; NumPy where needed. Test the actual runtime and pin verified Python/native library and encoder versions before rendering. The source-driven [R11 Python technical proof](docs/verification/technical-demo-r11.md) passed the recorded render and regression checks and received owner visual and motion approval on 2026-12-01. It is the current design reference, incorporating the R8 antialiased hero rendering baseline. The [reusable GlyphWire renderer](docs/RENDERER.md) reproduces all 900 historical R11 lossless frames exactly in explicit reference QA mode. Its owner-approved R3 layout uses measured clearance and a headline origin y360 after the owner rejected y248; all 900 reference frames preserve pixels outside the authorized relocated content regions. Independent thumbnail alignment shares the same rules. The core visual qualification and both AV-V2 GW-Templates migrations are complete and owner-approved; other module variants and story-specific final production gates remain subject to QA. See [discovery workflow](docs/NEWS_DISCOVERY.md) and [news registry](content/registry.json) for candidate selection. See content/templates.json; neither template consumes a numbered news ID. See PRODUCTION.md and PROJECT_STATUS.md for migration and qualification gates. Node 22 and the existing Remotion package/scripts remain for retained source/model checks and historical engineering reference only. They are not prerequisites for the new renderer. No new preview should depend on Chromium or npm installation.

Every revision is a new render from committed editable source. Do not edit a prior MP4. Private/generated media remain outside Git; retained source and provenance are mandatory.
