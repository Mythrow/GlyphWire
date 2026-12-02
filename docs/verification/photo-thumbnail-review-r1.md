# Photo and independent thumbnail R1 review — 2026-12-01

Owner authorized continuation after selecting minimal weather icon. Active unmerged production branch. Review source and provenance committed before rendering at 2bdd61bf5fb74a3e62ad25e858ab8ba6b57d8738. Existing canonical renderer source unchanged; local renderer file Git blobs matched the current renderer tree. The two new review source blobs matched GitHub before rendering: scripts/review_photo_thumbnails.py 9ed121339653d4238bd4cc85998e7600db72962b; stories/gw-technical-photo-review.json 0461ae6b7161ebb414191a15f5d3d8fd9b87894b. All 25 core/geography/audio manifest assets and 11 pinned Python dependencies verified; Python 3.13, Pillow 12.3.0, CairoSVG 2.8.2, NumPy 2.3.5, FreeType 2.14.3, RAQM 0.10.5. No previous exported images used as rendering inputs.

## Actual photographic asset

NASA original portrait download https://images-assets.nasa.gov/image/S69-31741/S69-31741~orig.jpg failed. Instead use a distinctly identified archival *scientific composite* for the crop geometry review. The locally available exact 1000×872 JPEG from scikit-image 0.26.0 data/hubble_deep_field.jpg is a genuine Hubble XDF image; package documentation describes it as NASA public-domain imagery. NASA source https://science.nasa.gov/asset/hubble/hubble-extreme-deep-field-xdf/ and ESA source https://esahubble.org/images/heic1214a/ identify exposure composite and attribution. Follow ESA/Hubble attribution requirements conservatively. Full credit: NASA, ESA, G. Illingworth, D. Magee, and P. Oesch (University of California, Santa Cruz), R. Bouwens (Leiden University), and the HUDF09 Team. Preview crops display shortened NASA / ESA / HUDF09 credit and ARCHIVE PHOTO; complete credit retained here and in provenance. This is not the full-resolution NASA master and not a current news story. Original packaged file hash/bytes and source/rights metadata in assets/editorial/hubble-xdf-review-provenance.json; Library recovery verified byte-identically (ASSET_RECOVERY.md). No claims about a human portrait crop or fabricated photo.

## Review results

Run `PYTHONPATH=scripts python scripts/review_photo_thumbnails.py --out out/photo-thumbnail-review` with restored asset. Eight native 1080×1920 RGB photo frames (rectangular 21,42,120,170; circular 201,222,300,350) pass exact protected-region comparison against freshly rendered no-hero control. Both layers have transparent phase endpoints and deterministic settled holds. Actual editorial module crop is 840×600; circular crop 640×640; no upscaling. Both comparison frames and eight sampled states visually inspected; no obvious clipping or unintended overlap in these states. Existing module geometry uses a rectangular photo or circular image mask, original fonts, archive context label and credit. Actual person-specific framing remains unreviewed.

Six native independent thumbnail examples rendered from committed source and data, with individually serialized configuration, all passing measured headline-to-hero and hero-to-label 40px minimum gap and centered hero geometry. Photo rectangle/circle, key figure, fluid comparison bars, green area trend and approved minimal weather. Static thumb compositions contain no progress bar, no extracted frame; DESIGN REVIEW and technical example labels intentionally prevent confusion with news content. The existing separately committed Belgium thumbnail configuration was rendered fresh and matched prior approved Belgium PNG RGB pixel-for-pixel. Original region coordinates unchanged. Six-candidate sheet visually inspected; actual small-preview legibility and YouTube crop behavior still require testing. No general new thumbnail style or full video approval.

| Review artifact | SHA-256 |
| --- | --- |
| Editorial photo frame 120 | fa36e5ae1d9d6df1993acc000160a8df676d597f6d35750847c9b1623d979ebc |
| Circular photo frame 300 | 70d06319c3e8e6125e21bbd8300b4879834efa5c6c0d7d8142e98a3adfa03087 |
| Photo comparison sheet | 0bf69033ad0739839ac01bd5c41ae57d32111feaddf93b4246725b4d40563eef |
| Photo motion sample sheet | 138eb83b9322d83d2c25949b51308c15f779f8769ff4737f0a5bb7d075987f67 |
| Thumbnail comparison sheet | 228c890d69237d8965ddaabe4bba03013f30e9d3a66333c6de6f260c8aa8267c |

No full animated MP4, light-theme/complete animation/codec/audio review, human portrait approval, or story-specific thumbnail approval. No merge or publication. Next photo/layout review, human portrait asset, story registry and template reconstructions, full qualification and benchmark.
