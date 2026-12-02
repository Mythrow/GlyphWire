# Numerical graphics module qualification — 2026-12-01

Owner authorized continuation from approved R3 layout (8c23198c68c0ff8eef957bf8b9f386030e077f82). Source committed before rendering at 07574f0cbb6e59a931b8c5f639c53916c9c4eaa9. Restored verified d77b4d2 source snapshot and reconciled all renderer files to GitHub blob identities; 25/25 asset hashes and all 11 Python requirement versions matched. CPython 3.13.5, Pillow 12.3.0, RAQM 0.10.5, FreeType 2.14.3, CairoSVG 2.8.2, NumPy 2.3.5. No previous export used as rendering input.

## New reusable modules and implementation decisions

- Key figure: native 888×520, approved adaptive Oxanium SemiBold role, measured fixed size 72–176px candidate per track (sample 176), exact Decimal values and precision, 42-frame eased count from zero and faster reference exit. This is visual interpolation, not additional reported data.
- Comparison bars: native 888×800, 2–4 explicitly named nonnegative values on a common zero baseline, explicit maximum, true proportional lengths, unboxed thin tracks, exact value labels appear when growth completes. 
- Trend line: native 888×730, 2–6 strictly chronological ISO dates, explicit min/max and date period, actual elapsed-day spacing, straight connecting segments with markers at supplied observations only, three labelled value ticks and first/last date labels, latest exact value after reveal. No smoothing, forecast or extrapolation.
- Shared validated mode/source/scope/unit/period; visible TECHNICAL EXAMPLE for synthetic fixture. URL presence is not verification. Values restricted to finite canonical decimal strings, up to four decimals/14 characters, no negative zero. Real-font ink bounds verified before render; overcrowded labels fail closed. New optional entry_frames contract enforces existing R11 42-frame entrance for these new modules only. 
- Dark uses approved Lime key figure/trend and Cyan bars, neutral labels; light variants use existing Ink for data marks for readability. These are implementation proposals, not owner-approved artwork or a global light-theme palette revision. No spacing, header, logo, typography token, existing artwork or motion changed.

## Actual test and visual evidence

`PYTHONPATH=scripts python scripts/test_numerical_modules.py -v`: 7/7 passed in 20.690s. Exact and monotonic decimal counters (including negatives and trailing decimals), invalid input rejection, proportionate zero-based bars, actual date spacing, invalid date/order/range rejection, measured label and entry duration rejection, all 540 frame positions geometry, both-theme native RGBA layer dimensions/determinism/transparent endpoints, 15 full-frame samples against no-hero control with no differences outside registered hero bounds. Existing `PYTHONPATH=scripts python scripts/test_module_contract.py -v`: 3/3 passed in 6.961s.

From committed fixture stories/gw-technical-numerical-review.json rendered 12 dark native 1080×1920 frames at 21,42,120,170,201,222,300,350,381,402,480,530; inspected 12-frame contact sheet and settled full-resolution frames 120,300,480. Also rendered the same story with each beat theme set to light at frames 120,300,480, inspected all three. No obvious clipping, misalignment or overlap in inspected samples. The independent review fixture intentionally omits narration/supporting copy; no real-world claims. The trend endpoint is explicitly labelled, other points have markers and their exact values/dates in the editable configuration (not individual in-frame labels). No full numerical MP4, full animation playback/codec/audio QA or exhaustive visual inspection claimed.

| Review artifact | SHA-256 |
| --- | --- |
| Dark frame 120 | 22001c2cdb16a62ac724fd2085ce67bb3d0f6a8a896a3a3ae0ecb30151ee6aa0 |
| Dark frame 300 | 8b396eb9c6b0013b9d1d72cb5b0f050a5edcf4b1f8ec8c752e54ec8714a6ad37 |
| Dark frame 480 | d5764f632ba7f45735e610c3083654949488d3cc46d238e3f32e97ab50692de1 |
| Contact sheet | ea06441ab2e3e0a61d7558ad58ba6c3642b5388558cf642761e89868415dbddf |
| Light frame 120 | 4ba7227c7329c9fa3cae812427c65b206dca9040c506ec438ef824401c9795d3 |
| Light frame 300 | f1867dc69af600eba69c6a6458beecb42156f6ce05995fba5c46ba0a6ad77bf2 |
| Light frame 480 | 2da80028ef9280f9956570510f3c9560e11a6c1b5d420d02a8f3cadc4d41b93f |

Reproduce dark sample from root:
```sh
PYTHONPATH=scripts python -m glyphwire_renderer.cli --story stories/gw-technical-numerical-review.json --source-commit 07574f0cbb6e59a931b8c5f639c53916c9c4eaa9 --frame 120 --out out/numerical/frame-120.png
```
For light samples load same JSON, set each beat theme to light before initializing Renderer, then call frame(index) and save PNG. This is the source-driven variant, not raster recolouring.

## Full approved R3 reference regression

Restored prior R3 evidence /GlyphWire/GlyphWire-R11-Balanced-Layout-a2b5383.json, SHA-256 3209dd645a3cc4873c14da27fd6e28aafdb839036b1afde7ae826d1e3ef12b4a. All 900 freshly rendered reference RGB frames (native 1080×1920, 60fps) matched prior R3 current hashes, including 24 wipes. Four workers, five disjoint completed ranges [0,120), [120,360), [360,600), [600,840), [840,900); exact ordered coverage and equality checked. Reproduce by loading the prior evidence JSON rows as index->row[2], rendering Renderer('stories/python-technical-demo-r11.json').frame(f) using default approved R3 layout, comparing hashlib.sha256(im.tobytes()).hexdigest() for each 0–899. No prior raster inputs. Evidence /GlyphWire/GlyphWire-R3-Regression-07574f0.json, Library ID libfile_b34c32d4d43c8191b30c1f8991f85d86, 98,208 bytes, SHA-256 e8caddaa66f27acd932f47f60ae390694e0347a321d477c4bc66ef35701ba9ca; upload and byte-identical rematerialization verified. Source-only overlay persisted and verified (ASSET_RECOVERY.md).

Owner visual review pending. Next photo/weather modules, additional thumbnail coverage, registry, both template reconstructions, full playback/audio QA and benchmarking. No merge, publication, CI modification or final video.
