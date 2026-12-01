# Background review R6 — source-rendered options (2026-12-01)

Review candidates only. Four dark Ink variants of the same R5 continuity beat (frame 480, 8.000 s). Preserve the original header, logo, headline, topic, quotation, circuit and progress. Replace only the background provider with restrained independent vector geometry: contour currents, open signal arcs, diagonal traces and layered facets. No repeated logo wallpaper, fog, isolated vertical scan bars or generated images. The original R5 renderer is unchanged; the wrapper is frame-indexed and can be reused for animated sequences. No new permanent palette or motion rule. Light-theme adaptation exists in the layer but is not part of this review.

Original source: scripts/python_motion_demo.py (Git blob 69606ea99e59bbb09904058305a489370781f893), stories/python-technical-demo.json (8869234cab97df70a75f31e65bec500233756679). Original asset identities and runtime pins: brand/fonts.json, brand/tokens.json, requirements-python.txt and docs/verification/2026-11-30-python-preflight.md. No dependencies or assets from another project.

Render from this committed source with the verified dependencies and assets:

```sh
python scripts/background_review.py --frame 480 --source-commit "$(git rev-parse HEAD)" --out out/background-review
```

The script checks full native dimensions, exact solid foreground core pixels against an independently rendered R5 reference, repeat determinism and time-varying background states. Visual inspection and QA evidence are required before delivery. No video requested or rendered. Owner review pending.
