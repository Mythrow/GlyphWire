# Reusable renderer R11 qualification — 2026-12-01

Implementation authorized by owner. Source: 3578c0f94671f2790b89137550397bd62e846c90. Reference: owner-approved R11 at 72b65de170629fb0671b415f573d538b1513baf5. Original historical scripts, brand assets and reference story unchanged.

## Actual execution
Direct GitHub downloads from runtime unavailable; exact committed files recovered through connector and checked by Git blob hashes, including original R11 source and authorized fonts/logo. No historical exports used for rendering. Python 3.13.5, Pillow 12.3.0, CairoSVG 2.8.2, NumPy 2.3.5, fontTools 4.63.0, Raqm 0.10.5, FreeType 2.14.3, FFmpeg 7.1.5. New CLI init/worker and encode functions executed in batches to accommodate runtime limits. See RENDERER.md for reproducible whole-run command.

- Offline smoke tests: 4 passed, including timeline continuity, independent second story, rejection of invalid module/overlap/bounds/transition/glyph, all four background styles in both themes.
- Fresh original R11 source rendered independently for every frame and compared against the new lossless sequence: 900/900 RGB images exact; 24/24 transition images exact. Source checks performed in four 225-frame batches. All 900 progress centreline counts nondecreasing, 0 to 888 pixels.
- Native MP4: 1080x1920, 60 fps, 900 frames, 15.000s, silent visual demonstration, H.264 High CRF14 yuv420p, BT.709 limited range. Full decode passed; 900 PSNR comparisons against lossless source passed, minimum 52.94 dB.
- Compared actual decoded RGB of new and historical R11 MP4 for QA only: 897/900 identical; frames 662–664 differ only slightly in lower-right background (237/1338/531 changed pixels; maximum absolute RGB differences 2/4/3). All three corresponding lossless frames exactly identical to fresh original R11 source. Not an encoded-byte identity claim.
- Inspected 13 sampled source states and corresponding decoded contact sheet across entry, settled scenes, transition, light theme and ending. Approved low-contrast lime on Ivory retained. Visual inspection sampled, not full human playback or exhaustive human frame-by-frame inspection. No device/platform test, legacy repository-wide test or CI change.
- Artifact GlyphWire-Renderer-R11-Qualification.mp4, 1,048,779 bytes, SHA-256 053b3e674845cdf6da55f8da077f6360df81f3b13edf86038b29e066e1077ca2. Generated media retained outside Git; per-frame RGB hashes and codec report delivered separately.

## Scope
Reusable visual core qualified against R11. New story configuration and module registry are functional; circuit and calendar only. Map, facility, charts, photo/weather and independent thumbnail modules require implementation/qualification. Verified mixed-WAV input pathway implemented but audio integration not exercised in this silent proof. Existing light-theme contrast and mobile/playback limitations remain. Next: GW-002 source migration, story-specific QA and owner review. No merge, publication, final story approval or blanket production certification.
