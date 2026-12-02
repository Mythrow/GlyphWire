# Circular flag glyph R2 — review checkpoint

Owner: glyphs should be the central theme; authorized integration around circular flags. Source dd557c1ea7f747aba1545b3fd568988e67b618d2 committed before render. Flag source Git blob 54de4f9525ed835593a69f3a9e9645684267610b; updated contract test at cadfe5336cd7b6308aada6ca58d4b3eca2924e38, blob e43bbfd42770ec250cb978a38fdf8c0d7fa4cd6c. Both verified locally. Restored source overlay 27529cb SHA-256 5e6c9b7412b0bd4851ec778d4d6dd0c2033f6a4ac0c466fd8b4a11d140849d75 and original asset archives. 25/25 pinned assets verified. Python 3.13.5, Pillow 12.3.0, CairoSVG 2.8.2, NumPy 2.3.5, fontTools 4.63.0. Original shared renderer and 4x SVG source sampling.

Local implementation decisions: partial cyan/lime arcs, ticks and angular terminal fragments, gap 12px for small flags, 34px for centre network flag, 15px for connection flags; 120-frame opacity pulse. No changes to original artwork, ring/spoke/connection geometry, native bounds or global layout. Glyphs are decorative, not reported data. Prior phase-local particle motion preserved; elapsed timing is used only for the new glyph pulse.

Actual QA:
- Initial old test fixture lacked phase fields and failed with KeyError enterEnd. Updated fixture supplies start/enterEnd/exitStart/end/exitOffset; rerun 3/3 contract tests passed.
- validate_template_registry.py passed all 2,940 geometry indices and both thumbnail plans.
- Native affected tariff frame indices 21,42,90,360,530,1011,1032,1200,1430: nine fresh RGB frame comparisons to newly rendered controls with flag_glyphs disabled. Changed bounding boxes confined to native hero bounds; all visible flag interior disks (radius minus 2px) RGB identical. Control frames 90,360,660,900,1200 matched prior R1 samples. Radar 660 and dial 900 had no changes.
- Belgium full frames 90,360,660,1050,1380 and independent thumbnail matched prior R1 RGB exactly. Revised tariff thumbnail differences confined to hero region.
- Inspected two settled frames, nine entrance/hold/exit samples and native tariff thumbnail. No obvious clipping or overlap. This is sampled visual QA, not full-length frame-by-frame rendering or playback QA. Light-theme visuals and other supported flag combinations not separately inspected. Prior R1 encoded excerpts do not qualify new R2 flag motion.

Reproduce native frames: `PYTHONPATH=scripts python -m glyphwire_renderer.cli --story stories/gw-template-tariffs.json --source-commit dd557c1ea7f747aba1545b3fd568988e67b618d2 --frame 360 --out out/flag-network.png` (frame 1200 for connection). Thumbnail: `PYTHONPATH=scripts python -m glyphwire_renderer.thumbnail --config stories/gw-template-tariffs-thumbnail-review.json --out out/tariff-thumbnail.png`. No previous output used as rendering input. Exact visual review pending, no publication or merge.

## Owner approval

2026-12-02 IST: owner approved the reviewed R2 circular flag designs and authorized continuing to full template qualification. No source geometry change required. Approval does not establish complete video QA or publication eligibility.
