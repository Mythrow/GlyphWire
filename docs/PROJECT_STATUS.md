# GlyphWire — current handoff

2026-11-30 · Official repository https://github.com/Mythrow/GlyphWire · Active branch glyphwire/production-foundation · PR #9 unmerged.

## Current state
- Core Meta glasses creative format approved; specific Kokoro narration owner-approved. No publication approval. No continuous captions. Original brand-token light review and detailed unboxed map direction accepted; final light, quotation and thumbnail styling pending.
- GW-002 Belgium registered as a draft with external source URLs and retained native source at stories/gw-002-belgium-data-centre.json and .sources.json; native R1 source revision includes regional map/camera, editable isometric facility, calendar, fixed span colours, persistent facility across dispute/quote, and separate thumbnail composition. Previous raster exports are reference only; none used as rendering inputs.
- NativeShort foundation, pinned five licensed fonts, lossless frame render/encode script and QA gates are retained. No alternative renderer is permitted. New custom story art is not a validated visual output.
- Music-only stem preparation is reproducible from original bed (33.044898 seconds; 25-second prefix at -11 dB, no loop). Narration not generated or approved. Production rights and verified loop endpoint remain unresolved for future releases.
- Registry contains GW-001 historical tariff proof and GW-002 Belgium draft; Meta preview not registered as a release. No approved final or publication asserted.

## Verified engineering evidence
- Prior foundation checks: see verification/2026-11-30-foundation.md.
- Belgium source check: Git blob-matched model.ts (856a996a97ee87ef2b9568826de213d2c630a9af) and story JSON (fcc16729794578f8ca99c81e8568c8fd5615aff6) tested locally with Node 22.16.0. Strict standalone TypeScript model check passed. 1,500 planned frame states and 54,000 headline glyph states passed deterministic progress, hero continuity and semantic colour checks. These are model tests, not rendered-frame QA.
- Exact committed geographic data (Git blob 24c845ca485e7b9d48a07bf411384fd080f18ee1) inspected through GitHub: six countries, 53 closed finite rings, 12,180 coordinate pairs; both city markers inside Belgium. Native geometry/camera/label aesthetics remain unverified.
- Original bed Git blob c3d52b39a052c1ca56c00261e1f4cf9fc0968e22 matched local file, SHA-256 05c565218da099469b173b772a5f2823f39fafd2f3517faaa6b80284d06fe28c. Actual FFmpeg source-only preparation yielded 25.000000s 48 kHz stereo PCM16, peak -12.6 dBFS, SHA-256 ada29e43c75da0b0a184dff92b05396b2c10c45ccda0b6c815e11b645b7a4e27. Preview stem only; no final mix or narration.
- Render blocker confirmed again: local Node 22.16.0, Chromium and FFmpeg are present but no Remotion packages or npm cache. git ls-remote failed DNS resolution for github.com; npm ping failed EAI_AGAIN for registry.npmjs.org. No clean full checkout, lockfile, complete typecheck/validate, native font-loading/render, actual encoded MP4, thumbnail PNG or visual QA available. Do not claim defects fixed in the rendered result. GitHub Actions workflow unchanged; no CI repair or merge.

## Next actions
1. Use a network-enabled render environment to install dependencies and commit the lockfile; run repository validation/typecheck, prepare source audio, render GW-002 from committed source, and inspect every affected interval and all scenes. Follow PRODUCTION.md. Resolve any remaining implementation or visual defects from code only.
2. Deliver native MP4 and independently rendered thumbnail after mandatory QA. Verify legal milestone wording for final publication and obtain owner review of light/quote/thumbnail treatment.
3. After approval, continue narration handoff, verified final mix, publication decisions and real story registry.

See ROADMAP.md for milestones, DECISIONS.md for approved policy and PRODUCTION.md for gates. Archive is historical. No publication or native visual acceptance inferred.
