# GlyphWire — current handoff

2026-12-01 · Official repository https://github.com/Mythrow/GlyphWire · Active branch glyphwire/production-foundation · PR #9 unmerged.

## Current state
- Core Meta glasses creative format approved; specific Kokoro narration owner-approved. No publication approval. No continuous captions. Original brand-token light review and detailed unboxed map direction accepted; final light, quotation and thumbnail styling pending.
- GW-002 Belgium registered as a draft with external source URLs and retained native source at stories/gw-002-belgium-data-centre.json and .sources.json; native R1 source revision includes regional map/camera, editable isometric facility, calendar, fixed span colours, persistent facility across dispute/quote, and separate thumbnail composition. Previous raster exports are reference only; none used as rendering inputs.
- Owner approved replacing Remotion-only production on 2026-11-30 with an independent browser-free Python/Pillow/FreeType/CairoSVG/FFmpeg pipeline (NumPy where needed). Retain the original NativeShort source, five pinned licensed fonts, brand tokens, map data, model tests and render scripts as reference. The new engine is approved as a direction only: runtime dependency preflight and a source-driven technical demonstration passed in the current environment; reusable renderer implementation, story port and owner visual approval remain pending.
- Music-only stem preparation is reproducible from original bed (33.044898 seconds; 25-second prefix at -11 dB, no loop). Narration not generated or approved. Production rights and verified loop endpoint remain unresolved for future releases.
- Registry contains GW-001 historical tariff proof and GW-002 Belgium draft; Meta preview not registered as a release. No approved final or publication asserted.

## Verified engineering evidence
- Prior foundation checks: see verification/2026-11-30-foundation.md.
- Belgium source check: Git blob-matched model.ts (856a996a97ee87ef2b9568826de213d2c630a9af) and story JSON (fcc16729794578f8ca99c81e8568c8fd5615aff6) tested locally with Node 22.16.0. Strict standalone TypeScript model check passed. 1,500 planned frame states and 54,000 headline glyph states passed deterministic progress, hero continuity and semantic colour checks. These are model tests, not rendered-frame QA.
- Exact committed geographic data (Git blob 24c845ca485e7b9d48a07bf411384fd080f18ee1) inspected through GitHub: six countries, 53 closed finite rings, 12,180 coordinate pairs; both city markers inside Belgium. Native geometry/camera/label aesthetics remain unverified.
- Original bed Git blob c3d52b39a052c1ca56c00261e1f4cf9fc0968e22 matched local file, SHA-256 05c565218da099469b173b772a5f2823f39fafd2f3517faaa6b80284d06fe28c. Actual FFmpeg source-only preparation yielded 25.000000s 48 kHz stereo PCM16, peak -12.6 dBFS, SHA-256 ada29e43c75da0b0a184dff92b05396b2c10c45ccda0b6c815e11b645b7a4e27. Preview stem only; no final mix or narration.
- Historical 2026-11-30 render attempts: direct GitHub/npm DNS resolution failed. Subsequent owner-uploaded offline Linux bundle was reported to restore Remotion 4.0.200 CLI/bundling and typecheck, but local browser rendering was reported blocked by administrator policy (localhost access). Official headless browser download was also reported DNS-blocked. The previous chat reported one legacy headline-scaling validation failure; complete logs and repeat verification are not part of this documentation change. The owner chose a browser-independent engine to avoid recurring prerequisites. GitHub Actions unchanged; no CI repair, no merge, no verified GW-002 MP4/thumbnail.

- Python dependency preflight passed: [observed versions, exact font identities, graphics/codec tests and offline recovery recipe](verification/2026-11-30-python-preflight.md). All core libraries were already installed; five authentic fonts matched Git blobs, SVG/alpha/PNG checks passed, a synthetic 1080×1920/60fps H.264/AAC codec probe encoded and fully decoded 60 frames. No production animation or visual QA claimed. Exact observed Python pins: ../requirements-python.txt.

- Browser-independent technical proof R2 rendered from committed source 24bba8e: [source, commands and actual QA evidence](verification/python-technical-demo.md). 12 s, 1080×1920/60fps, 720 frames, min PSNR 53.35 dB, all three BT.709 tags verified, 36 decoded visual samples and three native comparison crops inspected. Low lime-on-Ivory contrast disclosed. Silent non-news proof only; no GW-002 render, reusable production engine or publication approval.

- Owner requested slower motion and actual scene transitions. Technical proof R3 rendered from committed source 62e8f17: 18 s, 1080×1920/60fps, 1080 decoded frames, min PSNR 53.17 dB, matched design samples unchanged, shared circuit continuous, constructive reversal and directional theme transition. [R3 source/QA](verification/python-technical-demo.md). Review candidate only; global motion rules unchanged.

- R5 source recovered and synchronized: subtle glyph backgrounds, fixed hero position with internal motion, faster entrance/exit and wipe, progress continuity correction. Corrected native R5 re-render complete: 900 frames, 15 s, min PSNR 52.65 dB, progress continuity verified, source/decoded visual samples inspected. Remaining fine-edge and light-theme contrast concerns documented; owner review pending.

- Owner requested revised background designs as source-rendered frames before another video. Four dark-theme candidates rendered at R5 frame 480: contour currents, signal arcs, diagonal traces and layered facets. [R6 source and QA](verification/background-review-r6.md). No repeated logo wallpaper, isolated vertical scan bars or cloudy background. R6 rejected by owner as unsuitable for news Shorts; retained for history.

- R7 news-oriented background family and R7B video background accepted by owner on 2026-12-01. Exact local source for all four R7 options and the R7B render entry point recovered and synchronized after the historical preview. [Approval, provenance and edge-quality diagnosis](verification/background-review-r7.md). R7B: 15 s, 1080×1920/60fps, 900 frames, silent; local source-first violation recorded, not retroactively described as a GitHub-backed render. Owner reports pixelated graphic edges; direct native-resolution Pillow geometry verified as a contributor. Correction and full QA pending. No final demo, GW-002 or publication approval.

- R8 source-layer edge correction completed from committed source 25dc6cb: 4× hero geometry sampling, 900 native frames, all 3,600 outside-hero regression comparisons and 24 wipe frames exact, full decode and min PSNR 53.15 dB. Sampled source and decoded comparisons show smoother graphic edges. [R8 source and QA](verification/technical-demo-r8.md). Await owner review; no new design or release approval.

## Next actions
1. Obtain owner review of R8 corrected preview, preserving approved R7B background, timing and layout. Then qualify reusable renderer and port GW-002. Follow PRODUCTION.md; no raster patches.
2. Deliver native MP4 and independently rendered thumbnail after mandatory QA. Verify legal milestone wording for final publication and obtain owner review of light/quote/thumbnail treatment.
3. After approval, continue narration handoff, verified final mix, publication decisions and real story registry.

See ROADMAP.md for milestones, DECISIONS.md for approved policy and PRODUCTION.md for gates. Archive is historical. No publication or native visual acceptance inferred.
