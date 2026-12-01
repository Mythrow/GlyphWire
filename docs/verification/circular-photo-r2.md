# Circular photo R2 review — 2026-12-01

Owner preferred circular photo and requested glyph framing and improved text spacing. Committed source before rendering at 0cac7cf6f932d2245adc04d0ef0b2cda2f01fe9c; review checks updated at 6334fa5c49d9a3b5b282ae1bfd9885e09c2e08ea. Changed photo module Git blob 0794cdfc5454dfd6a83d20fa9dc5376666b2465e, media test 11917cd32d9b1a8627d2b25faaab44d90ea266bf, review script ce6bd7f423ea9a4e3d24ae0bacd3c03253c107e8; local hashes matched. Actual pinned archival photo SHA-256 3a19c5dd8a927a9334bb1229a6d63711b1c0c767fb27e2286e7c84a3e2c2f5f4 verified. Full attribution and recovery unchanged (assets/editorial/hubble-xdf-review-provenance.json). No previous output used as rendering input.

Only circular module changed: original 640px crop unchanged at [124,20]; 888×964 native layer; separate subject/context/credit boxes y730–795, 835–878, 918–955. Exterior decorative partial signal arcs and circuit fragments, exact canonical Lime/Cyan, 120-frame opacity cycle, no rotation or fabricated data. No new global palette, layout, typography or motion changes. These local geometry/opacity choices are review candidates. Actual settled ink bounds (26,13,862,667), (67,734,822,791), (321,846,565,868), (286,924,602,950), giving clearances 67,55,56px. Thumbnail hero region [96,570,984,1534], headline bottom 485, label top 1619, both gaps 85px. No shrink of original photograph.

QA:
- Photo crop/no-upscale and photo integrity/mask tests 2/2 passed.
- review_photo_thumbnails.py: 8 full-frame protected-region checks passed, transparent endpoints, deterministic same-frame output and moving glyphs with stable central photo; six independent thumbnail geometry checks passed.
- Compared regenerated four rectangular photo full frames and five unrelated thumbnails (rectangle, figure, bars, trend, minimal weather) to R1 review PNGs: nine RGB matches exactly.
- Actual 180 portrait hero layers at frame indices 180–359 all rendered and checked for 888×964 RGBA size, empty reserved spacing bands, shared headline clearance, unchanged central image during hold and transparent first/last frame. Four 45-frame batches with exact coverage. The included qualify_portrait_r2.py reproduces the checks with repo-relative paths; actual execution used equivalent local script and saved checked indices per range.
- Inspected native settled circular frame 300 and thumbnail, four-frame entrance/settled/exit sheet. No obvious new clipping/overlap. No full encoded video or complete full-composition pixel checks across all 180; light theme, actual human portrait and platform crop remain unqualified. No approval implied for exact revised design.

Review PNG SHA-256:
- portrait frame 300: df83270e16dfa3997e8643093fdb301c103b4ff9bf018cc94c7ec13575c5bd89
- portrait thumbnail: f754795d8b07dd2b63c43f8d169dad98769893542946f370586621802117e18e
- four-frame contact sheet: 0415606832a95e2a5c62478f74f3410a263c9da1bf6b5e21d81747bab2732ad9

Await owner review. No merge, publication or final video.

## Owner approval

2026-12-02 IST: owner approved revised R2 circular photo and matching thumbnail, and authorized continuing with unified template reconstruction. No renderer change needed. Real-person portrait, light-theme and full-video qualification remain separate gates.
