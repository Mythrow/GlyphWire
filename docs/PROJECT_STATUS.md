# GlyphWire — current handoff

2026-11-30 · Active branch glyphwire/production-foundation · PR #9 unmerged.

## Current state
- Core Meta glasses creative format approved; specific Kokoro narration owner-approved. No publication approval. No continuous captions. Light theme supported, original-token palette review requested; detailed unboxed map direction accepted. Final light, quotation and thumbnail styling pending.
- Belgium historical exports are raster-derived and have quality defects. Never reuse them as revision inputs. No new Belgium render in this change.
- Reusable NativeShort composition added alongside legacy tariff compositions. It consumes structured story props and supports full-frame text, theme tokens, pinned font files, character entrances/exits, fixed colour assignment, persistent keyed vector/map hero and calendar. Generic projected map shapes are supported; actual geographic data/camera paths and story-specific detailed art must be supplied and validated. Not a finished Belgium composition.
- Five OFL-licensed static font faces committed with upstream revision and matching Git blob hashes. Render preflight checks actual bytes/glyph coverage, runs tests/typecheck, records dependency tree, checks all planned frames, then verifies encoded metadata/decode and writes QA record. Native render and visual acceptance are not yet verified here. The lossless-sequence runner includes a per-frame YUV PSNR comparison and native metadata/faststart gate; real output is pending.
- Mixer updated to use approved config gains, explicit hash-bound speech intervals and smooth 3dB ducking. Actual approved music rights and loop endpoint still unresolved. Test actual narration mix before release.
- Content registry contains only GW-001 tariff proof. Meta/Belgium not registered as releases. No publication asserted.

## Verification performed 2026-11-30
- Exact Git-blob-matched local copies of src/news/model.ts, scripts/native.test.mjs, stories/design-proof.json, scripts/mix_audio.py and scripts/test_mix_audio.py were exercised in Node 22.16.0 / Python 3.13.5 / FFmpeg 7.1.5. The motion test initially caught reverse exit ordering; corrected and rerun: 3/3 tests passed, deterministic state checked over all 1,440 demo frames; standalone strict TypeScript model check passed. The local test palette used the matching approved values from brand/tokens.json, not a full checkout.
- Mixer: 3/3 unit tests passed; actual FFmpeg 15-second synthetic two-tone mix measured normal bed -11.00 dB, speech bed -14.00 dB, voice +3.00 dB; duration 15.0 s, peak 0.1592 linear. Test used synthetic tracks and explicit test speech intervals, not the approved music/narration or a verified production loop endpoint.
- No full checkout, Remotion dependencies or browser render available in this runtime (GitHub DNS/network unavailable in container). Full repository typecheck/validate, renderer/browser font loading and visual QA remain unverified. Actions deliberately not repaired or altered. Do not label the new pipeline production-ready until native proof passes.

## Next actions
1. Verify new native composition in a clean Node/Remotion environment; run typecheck and complete rendered-frame/mobile QA. Verify test suite and mixer against actual audio. GitHub Actions investigation explicitly deferred by owner; workflow file unchanged.
2. Rebuild Belgium from retained editable source (story research, detailed geographic geometry and facility artwork, quote/calendar, exact brand fonts and colours). No raster patches. Provide source-derived MP4 only after production gate.
3. Owner reviews light theme, quotation and thumbnail. Later editorial/launch decisions and real story registry.

See ROADMAP.md for milestones, DECISIONS.md for approved policy and PRODUCTION.md for gates. Historical status is in archive/2026-11-30/PROJECT_STATUS.md. No inference of passing CI or native render from this code change.
