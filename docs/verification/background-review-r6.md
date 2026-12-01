# Background review R6 — source-rendered options (2026-12-01)

Review candidates only. Four dark Ink variants of the same R5 continuity beat (frame 480, 8.000 s). Preserve the original header, logo, headline, topic, quotation, circuit and progress. Replace only the background provider with restrained independent vector geometry: contour currents, open signal arcs, diagonal traces and layered facets. No repeated logo wallpaper, fog, isolated vertical scan bars or generated images. The original R5 renderer is unchanged; the wrapper is frame-indexed and can be reused for animated sequences. No new permanent palette or motion rule. Light-theme adaptation exists in the layer but is not part of this review.

Original source: scripts/python_motion_demo.py (Git blob 69606ea99e59bbb09904058305a489370781f893), stories/python-technical-demo.json (8869234cab97df70a75f31e65bec500233756679). Original asset identities and runtime pins: brand/fonts.json, brand/tokens.json, requirements-python.txt and docs/verification/2026-11-30-python-preflight.md. No dependencies or assets from another project.

Render from this committed source with the verified dependencies and assets:

```sh
python scripts/background_review.py --frame 480 --source-commit "$(git rev-parse HEAD)" --out out/background-review
```

The script checks full native dimensions, exact solid foreground core pixels against an independently rendered R5 reference, repeat determinism and time-varying background states. Visual inspection and QA evidence are required before delivery. No video requested or rendered. Owner review pending.

## Actual static render QA

Rendered all four candidates from source commit b8c36fcadcf2c1095ea329311d2ef7bcbf224eff. Verified local Git blobs for renderer, wrapper, story, tokens, font manifest and logo against GitHub; original five font identities verified by the R5 renderer. Runtime Pillow 12.3.0, CairoSVG 2.8.2, NumPy 2.3.5, fontTools 4.63.0. Native RGB PNGs at frame 480 (8.000 s). All four matched 36,393 exact solid-colour foreground core pixels against a freshly rendered R5 reference; antialiased and translucent edges may naturally blend differently. Determinism passed and each background differs at frames 480 and 540. Inspected all four native images and comparison board: no repeated logo wallpaper or isolated vertical scan bars in the new background layers, no cloudy gradients. Existing circuit halo glyph details and fine foreground edge aliasing retained; no unrelated artwork changes. All options dark; light-theme implementation and full motion/transition performance not visually verified. No video rendered, no approval or merge.

Output SHA-256:
- A: 736bed976592be0b91617f615052106055456f18e0b4db42e57b6612ae9ee39b
- B: 18def9b56baa81c82d70d9259f1da30bdb9f63443b3028bc557379ac3e1a9c88
- C: e6de341fc811163407cef5cc6adf303fc0948328ff3a29439bf2d5cca5f016f8
- D: 6b739c89046580926e3c44dba5ff4fc0efc3ae4b58ef0e7d9e7cac5a68b6c169
