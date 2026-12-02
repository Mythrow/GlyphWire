# R10 text and logo motion review — 2026-12-01

Owner requested reducing character entrance from R9's 500 ms to 200 ms, retaining the 30 ms stagger, and drawing the three logo signal arcs one by one followed by continuous animation. R10 uses 12 output frames for the entrance and 1.8-frame stagger evaluated at actual frame indices. Original G/dot geometry, path animation, colour and placement unchanged. Three original SVG arcs draw sequentially during frames 18–53 (12 frames / 200 ms each), inner to outer. After entry, a smooth outward brightness pulse repeats every 96 frames (1.6s), with 12-frame spacing, 36-frame raised-cosine pulses and 45% minimum of each arc's original opacity. Blend into the loop over the first 12 frames. No translation, new colour, logo shape change or flash. All other R9 design/timing and R8 4× hero sampling retained. Review candidate; no permanent timing or logo approval implied.

Reproduce using verified original assets, requirements-python.txt and native versions per R8 report:
```sh
python scripts/render_video_r10.py --source-commit "$(git rev-parse HEAD)" --out out/r10/GlyphWire-Python-Technical-Demo-R10.mp4
```
Optional --reference is the previous R9 lossless sequence, used solely for QA after current source rendering. Eight protected regions per frame, including the unchanged body of the logo, plus exact settled-frame and wipe checks outside the signal-arc region. Full encode/decode and PSNR checks. Visual QA pending.
