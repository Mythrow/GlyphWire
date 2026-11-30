# GlyphWire — operational production contract

Owner policy: DECISIONS.md. Exact parameters: brand/tokens.json, brand/fonts.json, config/audio.json. No previous exported video is a revision source.

## Workflow
1. Read current handoff and owner decisions. Register real events once with stable GW ID/event key, original URLs or explicitly owner-reported provenance, claims, dates and status. External-source fact-check policy remains open; do not claim it passed.
2. Prepare exact narration and structured story/visual beats. Story dictates modules; opening hero with headline and persistent headline, no captions or outro, citations in description. Preserve unrelated approved elements on revisions.
3. Use AUDIO_HANDOFF.md: Work audio-only generates exact scene WAVs, private playable HTML for owner listening approval, then verified ZIP with genuine WhisperX alignment, independent ASR, hashes/durations. Verify handoff and derive global cues; never fabricate timing.
4. Mix approved source bed using config/audio.json, verified last full bar end and speech intervals bound to combined voice SHA-256. Rights and audible QA required. No publication if unresolved.
5. Render from committed editable source, run technical checks and inspect actual lossless/encoded frames and full motion. Owner approves final video; manual upload only. Record source/output hashes, metadata and status in publishing/ and content registry.
6. Record confirmed upload/schedule/publication and equal-age analytics; missing values null.

## Commands and native template
Node 22, Python 3.11+, FFmpeg/ffprobe. Install npm dependencies; exact resolved dependency tree recorded by render runner. Use npm run validate, npm run typecheck, python -m unittest discover -s scripts -p 'test_mix_audio.py'. npm start opens Studio. NativeShort uses stories/design-proof.json (non-news technical demo). Use:
```sh
npm run render:native -- stories/design-proof.json out/design-proof.mp4
```
For new stories create tracked stories/<key>.json conforming to src/news/model.ts, committed hero/module code and original asset provenance. The generic vector/map hero accepts projected source geometry; supply accurate geodata/camera and rights per story. The renderer checks pinned local font files against Git blob hashes and actual glyph coverage, validates planned frame state, and runs validation/typecheck before rendering. Actual browser glyph ink bounds are checked by the composition. Remotion captures lossless PNGs, FFmpeg encodes once with BT.709/High Profile/CRF 14 and faststart. The runner checks per-frame encoded PSNR against the same-format lossless source, with a conservative 32 dB floor as an engineering guard, not a guarantee of visual quality. It retains the frames and report for inspection in out/. The QA JSON records source commit, inputs, font SHA-256, dependencies, command and output hash. It explicitly leaves visual inspection pending. Keep private media in authorized durable locations outside Git, use private/ relative paths and record hashes. No fallback to earlier MP4s. Legacy tariff commands are historical.

## Audio mixer
```sh
python scripts/mix_audio.py --voice public/private/narration.wav --speech-intervals private/speech.json --out public/private/mix.wav --duration 24 --loop-end VERIFIED_SECONDS
```
Replace VERIFIED_SECONDS with measured last full bar endpoint. speech.json contains audio_sha256 of the actual assembled voice and ordered intervals [{start,end}] in global seconds from verified alignment. Use config defaults; no guessed intervals or automatic clipping claims. 80ms attack, 150ms release and merge gaps up to 230ms are engineering defaults subject to listening QA. Outputs a WAV and QA JSON with hashes/gains; verify actual listening, peaks/loudness and rights. Private assets remain outside Git.

## Mandatory source-first rendering and regression gate (2026-11-30)

Applies to EVERY visual preview, revision and final export, including experiments. Every video must be rendered natively using Remotion. No alternative renderer or substitute still/animation is permitted. If Remotion cannot run, block delivery and report the exact prerequisite. Previously exported MP4s, rasterized frames and screenshots are reference/QA material only, never the editable input to a new revision. Do not patch, recolour, erase, crop, retime, freeze or composite earlier video frames to implement design changes. Legitimate licensed editorial footage is a separate source asset, not a previous GlyphWire export. If the original source is missing, recover it or rebuild it from the approved design and retain it before rendering; if that cannot be done, report the blocker rather than delivering a patched preview.

### Source retention and revision isolation
- Before rendering, save complete versioned editable source in GitHub: story props/script, composition and module source, cue data, theme and role settings, render entry point, dependency lock or exact resolved versions, and asset manifest with provenance, licence, revision and SHA-256. Private/generated media stay outside Git; document durable authorized asset locations and hashes, never credentials. A temporary runtime path alone is not durable. Use a story-specific path and stable story ID; keep prior approved revision retrievable.
- Start each revision from the last approved/reviewed editable version, identify requested changes and preserve unrelated layout, fonts, motion, timing, graphics and audio. Do not replace a moving scene with a still or silently redesign. Record source commit, exact render command, inputs and output hash in a revision record. Reopen and verify the committed source and required assets before delivery. If current source or asset access is unavailable, disclose which prerequisite failed.
- Use native 1080 × 1920, 60fps, deterministic vector/text composition and full-frame independent layers. Capture lossless PNG/RGB frames (or equivalent lossless pipeline); one final H.264 High Profile encode, CRF 14 default (12–14 review range), explicit BT.709 metadata and compatible yuv420p MP4 with faststart. 12–20 Mbps is a reference, not a hard minimum; inspect actual quality. Never upscale, interpolate or re-encode a lossy review as a design revision. Inspect encoded chroma edges and gradients, not only lossless frames. Record actual encoder settings and metadata.
- Resolve genuine approved font weights/styles and glyph coverage before rendering; use measured glyph ink bounds including ascenders, descenders, accents, punctuation, italic overhang and the full 18px reveal travel. Text layers have overflow visible and sufficient clearance to the bottom of the frame; no fixed-height clipping, destructive masks or raster erasure. Safe margins still apply. Assign semantic colour per glyph/span before opacity/transform, never infer colour from rendered pixels or change it mid-reveal. Highlight with text colour, no decorative underlines. Use one persistent keyed hero across related beats; ensure no duplicate outgoing/incoming instance or overlap. Keep smooth fixed-layout letter reveal/reverse exit, continuous progress and logo motion. For dates use calendar rather than clock. Follow NEWS_VISUAL_SYSTEM.md and brand/tokens.json.
- QA before sharing: verify font/asset preflight, run repository validation/typecheck and relevant regression tests; record actual results. Inspect lossless and encoded frames at native resolution including settled states, all entrances/exits, scale/colour changes and every frame of known defect intervals. Programmatically check all frame indices for expected layer bounds, immutable span colours, hero uniqueness, continuous timing/progress and complete frame count when source instrumentation is available; visually inspect contact sheets and native crops throughout, including gradients, thin coloured text, clipping, duplicates, edges, banding, flicker and mobile legibility. Compare unchanged regions/roles against reference and confirm requested fixes did not regress prior ones. Decode entire final video/audio, verify duration, resolution, cadence, playable metadata, audio identity when unchanged and output hash. Do not equate decoding or sparse visual samples with frame-by-frame visual review. Document coverage, limitations and remaining defects. Reject failing outputs; do not assert a test passed without evidence.
- Deliver only the requested artifact (MP4 for video review, not an AI image/storyboard unless asked). Review-only visual renders may have provisional narration cues or music-only audio with explicit disclosure; source retention, visual quality and playback gates still apply. Final production additionally requires verified narration/audio, source facts and owner approval. Never mark a patched historical MP4 as an eligible new preview.

The new NativeShort and render runner implement a subset of these gates: schema/model tests, font identity and coverage, browser glyph bounds, render provenance and technical decode checks. Actual rendered-frame visual inspection, complete cross-layer collision/gradient/colour regression automation and native validation remain mandatory and are not claimed complete. The Belgium raster-derived revisions are historical references only. The retained GW-002 native source must pass the full native and visual QA gate before a new preview can be delivered.

## GW-002 Belgium source review

The source and facts are retained at stories/gw-002-belgium-data-centre.json and its .sources.json companion; the map and facility modules are src/news/BelgiumArt.tsx and assets/belgium/. The thumbnail is a separate Remotion still composition (BelgiumThumbnail), not a frame extraction. From a clean checkout of the current review branch, install pinned dependencies and commit the resulting lockfile before rendering. Then:

```sh
npm ci
npm run validate
npm run typecheck
npm run prepare:belgium-audio
npm run render:native -- stories/gw-002-belgium-data-centre.json out/gw-002-native-r1.mp4
npm run render:belgium-thumbnail
```

The prepared audio is a private music-only stem directly from the verified original 33-second bed, first 25 seconds at the approved -11 dB gain, without looping or narration. Confirm actual audio/playback QA; source usage rights remain unverified for publication. Inspect the actual thumbnail at native resolution and verify font provenance, geometry, readability and approved styling before delivery. No artifact has passed these native render gates yet.
