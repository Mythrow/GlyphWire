# GlyphWire

Short, informative modern-futuristic news videos for YouTube Shorts, generated in Remotion.

Official repository: https://github.com/Mythrow/GlyphWire.

## Start here
- [Current handoff](docs/PROJECT_STATUS.md) — actual state and next work.
- [Agent instructions](AGENTS.md) — operating constraints.
- [Approved decisions](docs/DECISIONS.md) — owner-approved policy.
- [Production](docs/PRODUCTION.md) — mandatory source-first and QA gates.
- [Visual system](docs/NEWS_VISUAL_SYSTEM.md) — design implementation.
- [Audio handoff](docs/AUDIO_HANDOFF.md) — Work-only narration contract.
- [Roadmap](docs/ROADMAP.md) — future milestones.
- Exact settings: brand/tokens.json, brand/fonts.json, config/audio.json.
- [Archive](docs/archive/README.md) — historical context, not instructions.

Active review branch: glyphwire/production-foundation (PR #9); check current head. Keep GlyphWire self-contained. No publication or merge without owner approval.

## Local setup
Node 22, Python 3.11+ and FFmpeg/ffprobe. Install dependencies with npm install; capture exact resolved versions (see production gate). npm run validate, npm run typecheck, python -m unittest discover -s scripts -p 'test_mix_audio.py'. npm start opens Studio. NativeShort is the new adaptive composition. Use npm run render:native -- stories/design-proof.json out/design-proof.mp4 for a non-news technical demonstration. Older tariff/legacy compositions remain historical references. The new pipeline and GW-002 Belgium source are not yet native-render verified; see current status. Commit the dependency lockfile after successful installation and before the first native render.

Every revision is a new render from committed editable source. Do not edit a prior MP4. Private/generated media remain outside Git; retained source and provenance are mandatory.
