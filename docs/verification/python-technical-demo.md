# Browser-independent technical proof R2

Non-news, silent 12-second demonstration, not a publication or Belgium preview. Use the approved dependencies in requirements-python.txt and native library versions in docs/verification/2026-11-30-python-preflight.md. Python 3.13.5 Linux x86_64. Source assets are the repository's original brand/tokens.json, brand/fonts.json, brand/logo/glyphwire-mark-transparent.svg and public/fonts/ files; all original font Git blobs are pinned in brand/fonts.json. Original editable synthetic circuit/calendar vectors in the script. No outside assets, no previous exports, no browser, no network.

From a checkout of the source commit (with approved assets and installed dependencies):

```sh
python scripts/python_motion_demo.py --source-commit "$(git rev-parse HEAD)" --out out/python-technical-demo-r2.mp4
```

Run in a fresh output directory: creates 720 lossless PNGs, then a single silent H.264/BT.709 encode and all-frame PSNR/decode checks. Inspect actual native frames and decoded motion before review. Source-commit argument is a provenance label; caller must independently verify source and asset blobs against Git. Demo-specific choice: a deliberate cut between dark/light after the circuit exits, synthetic quotation clearly marked, no narration, no actual news/event or real speaker. No generic production renderer or migration claimed. Palette is unchanged; original lime text on Ivory may be low contrast and is a known review concern.

R2 corrects the R1 encoder metadata: the initial full render had BT.709 matrix but unspecified primaries and transfer in the H.264 VUI. Set filter metadata plus explicit x264 VUI parameters and assert all three tags. No graphic, text, timing, or palette change; regenerate directly from source, never from the R1 MP4.

## R2 actual execution and verification — 2026-11-30

Source commit: 24bba8e3e04145c634b27ba2fdfa4638b9a17fa2 (retained before rendering). Local source Git blob 73cd15be69f665e78276c43a1b4159190e20f80a matched GitHub; story blob 0b263dbc73b36fbcdc1e3ca8fd1f4bad9dfbe21a; source SHA-256 be96752902472032c9458f561008698383d79b42f995356f1658e23e53093cfc; story SHA-256 f85dc930d5ce3f29e5b4a00e71316fda99a17e7de5179d069411f58be408cf09. Local tokens, font manifest, transparent Signal G SVG and five original TTF blobs were independently matched to the committed asset tree; all five font roles used, real cmap and weight/italic checks, no fallback. Assets recovered from owner-provided offline archive; no external dependencies downloaded. Runtime CPython 3.13.5, Pillow 12.3.0, FreeType 2.14.3, Raqm 0.10.5, CairoSVG 2.8.2, Cairo 1.18.4 (previous preflight), NumPy 2.3.5, fontTools 4.63.0, FFmpeg 7.1.5. See requirements-python.txt and preflight report.

Output: GlyphWire-Python-Technical-Demo-R2.mp4; 709205 bytes; SHA-256 771dd3e4ca1b3cb0941d9ce4389525917d1b19bf6048858cbb877c91a8a99abe. Generated review media is outside Git. Native 1080x1920, 60/1 fps, 720 consecutive decoded frames; exact 12s, PTS step 256 at 1/15360 timebase, H.264 High/yuv420p/limited range, BT.709 matrix, transfer and primaries explicitly verified by ffprobe, MP4 moov before mdat. No audio track by design (silent non-news technical proof). Full decode exit 0. 720 source-to-decoded YUV PSNR comparisons, minimum 53.35 dB (threshold 32 dB). No upscaling, interpolation, browser or MP4 input.

Additional source QA: 720 unique lossless PNG frame hashes; all 720 frame indices checked for monotonic progress centerline (888 lime pixels at final frame) and nine empty-margin/gap regions, 6480 successful region comparisons. Frame indices 90–460 (371 frames) have byte-identical RGB crop of the shared circuit graphic. Text glyph bounds checked throughout source generation, immutable semantic accent mapping, original headline measured and rendered on one shrinking layer. This tests the demo's geometry, not general cross-layer collision detection. R1 and R2 source PNG bytes are identical across 720/720 frames, and decoded raw YUV frame MD5 hashes match 720/720; regenerated R2 RGB samples at 60, 360, 719 also match R1 exactly. R1 was rejected internally because primaries/transfer were unspecified despite CLI flags; R2 was regenerated from committed source after correction, not patched.

Visual inspection: source opening/transition/settled contact sheets and 36 decoded frame samples at indices 0,5,12,24,32,44,60,90,125,126,140,150,165,185,210,235,239,240,252,270,300,360,400,440,459,460,470,479,480,487,495,510,540,570,650,719. Native-size side-by-side source/encoded crops of headline, hero and supporting typography at 60,360,719. Reviewed original logo construction, letter rise/reverse exit, headline shrink, circuit line construction and continuity, quotation italic/upright attribution, calendar and theme cut, gradient, edges and progress. No visible severe grain, obvious clipping, duplicate heroes or large compression artifacts in inspected frames; 8-bit gradients and chroma edges have finite quantization. Lime-on-Ivory contrast approximately 1.41:1 is a known readability concern; original exact brand token retained by owner direction, not silently substituted. Intentional dark-to-light cut at frame 480 after outgoing hero exits, non-news sample quote and calendar date, and silent output are demonstration choices, not new permanent design rules. No full continuous human playback or phone/platform QA; visual inspection is sampled, not an every-frame human visual review. No production story migration, audio mixing, full reusable engine qualification or legacy repository-wide validation claimed.

Result: browser-independent source-to-MP4 technical demonstration succeeded in this runtime; owner visual review and reusable renderer engineering/qualification remain pending. GW-002 remains a draft.

## R3 owner feedback and source revision (review candidate)
Owner requested slower animations and visible scene transitions. This demo revision alone tests 24-frame letter reveals/3-frame stagger, 66-frame logo draw, 90-frame headline shrink, 54-frame hero entry, slower circuit paths and calendar cells; existing approved global motion tokens are unchanged pending review. Total duration 18s (1080 frames), beat starts 0/360/780. Shared circuit remains in place across first transition as outgoing text reverse-staggers and new text rises. Circuit reverses construction at frames 660–719, followed by a feathered left-to-right theme transition at 720–779; calendar constructs from 780. Existing settled geometry, font roles, exact palette, wording and silent status retained. New timing and wipe are demo-specific choices. R2 historical results above apply only to its pinned source commit, not R3.

Render from the R3 source commit with:

```sh
python scripts/python_motion_demo.py --source-commit "$(git rev-parse HEAD)" --out out/python-technical-demo-r3.mp4
```

Use a fresh output directory; actual R3 QA and owner review pending.
