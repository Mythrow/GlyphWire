# R7 background approval and foreground edge-quality issue — 2026-12-01

## Owner decisions
R6 was rejected as unsuitable for news Shorts. Owner accepted the four R7 static news-oriented directions (world contours, editorial ribbons, data pulse, broadcast panels) and subsequently said the R7B video background looks good. The historical video selected B editorial ribbons without the owner choosing a particular option beforehand; that specific background is now accepted. Keep the library extensible, preserve exact R7B background in the next graphic correction. Do not infer full video/engine approval. Foreground pixelation explicitly remains an open issue.

## Exact recovered source and historical render
The R7 static previews and R7B animation were previously generated locally before remote source synchronization, contrary to the mandatory source-retention gate. Preserve that chronology: this commit recovers the actual editable sources, not a claim that earlier output was committed before rendering.
- scripts/background_review_r7.py: Git blob 184ddc1f7a4f6888a8fd36782d25137a6af3f345.
- scripts/render_video_r7_b.py: Git blob ccbb878d15c1317ab886447208626b08e768aff2.
- scripts/python_motion_demo.py: Git blob 69606ea99e59bbb09904058305a489370781f893.
- stories/python-technical-demo.json: Git blob 8869234cab97df70a75f31e65bec500233756679.
- brand/tokens.json: Git blob fbf37369839318eb955de03be7ff8b7f306af97d.
- brand/fonts.json: Git blob f0a3bd462e22b66f71e22c344013f8eff0ff974f.
Original fonts/logo retained. Dependencies per requirements-python.txt and preflight record. No previous exported media used as source.

Historical static review frame 480 / 8s: 1080×1920, four options, 36,393 solid foreground pixels matched per option, repeat determinism and time variation passed (prior local QA). PNG SHA-256 A d967c18cabad9a3d8c7ce5f728e33f20640115692dea461b3bd8c33729c8b63c; B 2bfd39831c3b12d68f6350c54fbafb4c08b8c9c0c767ebe4994be05ff66972f3; C 409385ed33c8de15e3bdfd6a53aa513475df4a49b805a5849b5bc0e0fca1508a; D 897b0377006a36369aa29e47a249d26fff13ef7fb7108030bf915cba28313a61.
Historical R7B video: 1,054,605 bytes, SHA-256 7f64030e8ff34e20e51a4cc1c70bbb6e2645dc3df28ea0a50d73a580763c1e3b, rechecked actual file hash. 900 retained lossless PNGs counted. Prior QA reports 1080×1920, 60/1 fps, 900 decoded frames, 15s, H.264 High, yuv420p, BT.709 primaries/transfer/matrix, TV range, silent. No PSNR or full visual QA recorded for R7B. Current check regenerated frame 480 directly from recovered R7B editable source and compared its RGB array with both retained lossless frame 000480.png and static option B PNG: both pixel-identical. This is sampled provenance confirmation, not exhaustive regression verification.
Reproduction commands (fresh output directories, matching assets and installed dependencies):
```sh
python scripts/background_review_r7.py --frame 480 --source-commit "$(git rev-parse HEAD)" --out out/r7-static
python scripts/render_video_r7_b.py --source-commit "$(git rev-parse HEAD)" --out out/r7b/GlyphWire-Python-Technical-Demo-R7B.mp4
```
Historical R7B runner does not implement full PSNR gate; next correction must include it and complete visual checks.

## Foreground pixelation diagnosis and pending corrective work
Owner supplied an 84×78 WebP crop showing jagged lime circle edges. Its viewing scale/compression is unknown; it is QA reference only. Inspected actual retained source: hero_circuit and hero_calendar draw circles/arcs/lines/polygons/rounded rectangles directly into 780×680 RGBA layers with Pillow ImageDraw at final layer pixel density. A fresh steady circuit layer at local frame 426 was examined: upper-left node crop (x64:161, y85:181) contains only four RGBA values: transparent black (3341 pixels), transparent Ink (4256), lime alpha 235 (413, node fill), and opaque lime (1302, ring/path). No fractional coverage levels for ring edges. The native source itself has binary edge coverage; raising output resolution metadata or bitrate cannot remove this source defect. Encoded yuv420p chroma sampling and review-player scaling may additionally affect saturated edges; relative contributions have not been isolated.
Next: antialias editable vector paths with CairoSVG or source-layer supersampling and alpha-aware downsampling, preserving anchors, stroke geometry, exact palette, animation and approved background. Inspect native source and encoded crops and relevant transitions; run full frame/codec and regression QA. This commit does not implement a correction or render a new video. No CI changes, no merge.
