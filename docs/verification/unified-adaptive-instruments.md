# Unified adaptive typography and instrument module qualification

2026-12-01. Owner authorized continuation after offline assets were restored. Starting head e31a86f6069c9c8bf8729b9e7e75afd72daa390d, recovered renderer/source snapshot d77b4d2fabc35d893f1053265489348be654669b. Changes committed to the active unmerged production branch. No previous MP4 or extracted frame used as input; no alternative rendering engine or fallback font.

## Full reference regression

Used the pinned real fonts and actual source-driven Renderer.frame(f) versus scripts/render_video_r11.py render_frame(f) via scripts/qualify_renderer.py init/check. Native RGB 1080×1920, 60fps, 900 indices 0–899. Frozen reference blob 28a3563191866e96b3a230edcd7c0ef2809b8189 and story blob 5d02752e586e88c1fce366fb49d049a843acfbca. Used four workers and 60-frame batches, with exact index coverage checked, comparing pixels before hashing each RGB image. Each batch wrote its completed frame indices and hashes; no successful comparison inferred for a failed/unfinished batch. The first initial invocation hit its execution limit after saving frames 0–239; completed all other batches independently. All three complete runs passed 900/900 exact RGB including all 24 wipe frames. All per-frame hashes were identical between the three runs.

| Source | Evidence |
| --- | --- |
| Initial restored core (render source unchanged from d77b4d2; current head e31a86f) | 900/900, combined evidence JSON SHA-256 2d481f3812738e49c82370f81f4bce5288c47dca34f024904c11927bb3e3c17a |
| bb32fbd3cbe87ecdcdeebd18b35df747960765fd (adaptive text) | 900/900, SHA-256 d84d4a8ce8b20cce871d93bc91f05cfd3929e372412d92a91fb3cb501c2ad500; Library /GlyphWire/GlyphWire-R11-Regression-bb32fbd.json (libfile_3a57bf3e3de48191adec37b5c6a6c223), rematerialized SHA-256 matched |
| 45ae4e8fa9923d7b60a097fabd9695cad44e2ef7 (instruments) | 900/900, SHA-256 52ac5fb4560ecae7fdad671337f6b9bdad78b6751ccd25f943792b3f0efb5dc4; Library /GlyphWire/GlyphWire-R11-Regression-45ae4e8.json (libfile_46a0716dc8088191b6d7bbe815a7e85b), upload succeeded |

Reproduction of each bounded comparison from checkout root:
```python
# Run with PYTHONPATH=scripts, choose start and stop for each batch.
from qualify_renderer import init, check
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
start, stop = 0, 60
with ProcessPoolExecutor(max_workers=4, initializer=init,
        initargs=(Path('stories/python-technical-demo-r11.json'),)) as pool:
    rows = list(pool.map(check, range(start, stop), chunksize=3))
assert [f for f, h in rows] == list(range(start, stop))
Path(f'{start:03d}-{stop-1:03d}.json').write_text(json.dumps(rows)+'\n')
```
Combine only ranges from the same source and runtime; check exact ordered coverage 0–899 without duplicates, retain source identities and hashes. This checkpoint compares source RGB frames, not new video encoding or audio.

## Adaptive typography (bb32fbd)

Opt-in adaptiveText boolean; existing stories retain the reference size and motion. New preparation uses approved pinned role fonts, measured visible glyph masks and 1–2 line width/height limits, preserves valid layouts, wraps at spaces without changing words/semantic span assignments, fits from approved nominal size down to 32px support/58px opening headline (56% settled), preserves stagger across wrapped support lines, and rejects overflows, overlaps and insufficient adjusted cue timing. Wrapped lines reserve measured envelopes plus 8px internal clearance (implementation choice, not new global spacing approval); no hero auto-relocation. Key figure role remains pending; no redesign of light/quote styles. Real-font adaptive tests 5/5 passed; an additional long unbreakable test headline fitted 76px vs 86px nominal, 42.56px settled. Layout guard tests 9/9, flag full-composition integration 3/3 and reusable renderer 4/4 passed after adaptive changes. Local tested blobs match committed GitHub blobs.

## Native instruments (45ae4e8)

Source ports from src/shorts/heroArt.ts, retaining 820×820 geometry, canonical palette, 4× source SVG sampling and separate real FreeType labels. The illustrative radar visibly labels its schematic, has no simulated detections; the dial explicitly requires decimal bounds, value, unit, scope, source, mode. Test example 35% of 0–100 is synthetic and visibly labelled. Reported data must be verified editorially; URL presence alone is not verification. Dial needle holds fixed after entry, with a subtle hub pulse. New optional continuous elapsed-frame contract avoids phase reset and retains old paths. New internal label placement/sweep and pulse are implementation candidates, not owner-approved final graphics. Five tests passed (unsupported input rejection, internal label fit preflight, continuous phase indices, deterministic layers and entry/exit alpha, full-composition protected areas at 12 selected frames). Module contract tests 3/3 passed after changes. Rendered 12 native full frames from committed test fixture at frames 21,41,42,120,163,175,201,221,222,300,343,355; inspected both settled frames at native resolution and contact sheet of all 12 sampled entry/hold/exit states. No obvious clipping/overlap in inspected samples; empty editorial areas are intentional technical fixture, not final storyboard. No all-frame visual inspection, no full instrument MP4 or codec/audio QA, no owner design approval.

Remaining: map and facility native source ports, dated calendar, numerical/chart/photo/weather modules, independent thumbnail, Python story registry and actual narration-led template timelines, full rendered previews with QA and benchmark. Historic tariffs facts/narration remain incomplete; never invent a news claim from a technical sample. Audio rights and light/quote/thumbnail treatments still pending. No merge, CI modifications, uploads to YouTube or publication.
