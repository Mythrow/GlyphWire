# Technical demo R8 — foreground edge correction

Owner authorized correcting R7B graphic pixelation. Preserve approved editorial ribbons background, text, colors, scene timing, hero anchor and existing editable geometry. The only visual change is source-layer subpixel sampling of circle, line, polygon, arc and calendar shapes. Render hero coordinates directly onto 3120×2720 RGBA (4× in each dimension), using scaled coordinates/strokes and original alpha/animation states. Coverage-average with premultiplied-alpha BOX filter to 780×680 before native composition; no scaling of an exported image or video. No additional dependency; Pillow 12.3.0 and previous exact runtime pins. Keep original 1× sampling default for reproducibility of R7B; R8 runner opts in. Silent non-news proof, 900 frames, 15 s, native 1080×1920/60fps. Same CRF 14 and BT.709 output policy. No new permanent design rule.

Reproduce from the committed source, with original authorized assets and verified dependencies:

```sh
python scripts/render_video_r8.py --source-commit "$(git rev-parse HEAD)" --out out/r8/GlyphWire-Python-Technical-Demo-R8.mp4
```

Optional --reference points to an existing R7B lossless sequence for QA only; it is read after each current frame has been generated and saved, never for rendering. Without it the runner freshly renders the original 1× composition for comparison. All-frame outside-hero exact pixel checks, progress, wipe, source-to-encode PSNR, metadata and full decode are implemented. Actual render and sampled native visual/edge inspection are pending. See requirements-python.txt and the R7 provenance record.
