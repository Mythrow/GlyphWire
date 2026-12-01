# R9 text motion review candidate — 2026-12-01

Owner requested to see a 500 ms character entrance and 30 ms character stagger in the approved R8 demo. Change only the two entrance values for every text role using the shared reveal mechanism. At 60 fps use 30 frames and 1.8 frames respectively; evaluate at native integer output frame indices without rounding the stagger itself. Existing rise distance, easing, exit timings, layout, colours, background, 4× hero sampling, graphic motion, scene boundaries and 15-second silent duration are unchanged. R8 remains approved baseline; R9 is a review candidate, not a permanent timing decision.

Reproduce from this committed revision with original assets and dependencies (requirements-python.txt and R8 verification record):
```sh
python scripts/render_video_r9.py --source-commit "$(git rev-parse HEAD)" --out out/r9/GlyphWire-Python-Technical-Demo-R9.mp4
```
Optional --reference may reference the R8 lossless sequence solely for regression QA, after generating new source frames. Otherwise fresh R8 frames are rendered for comparison. Protected-region checks on every frame, settled-frame and wipe comparisons, full decode and PSNR checks; visual QA pending. No previous exported media used as a render input.
