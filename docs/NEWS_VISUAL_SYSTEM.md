# GlyphWire — visual implementation system

Owner decisions: DECISIONS.md. Exact palette and typography: brand/tokens.json and brand/fonts.json. Production gates: PRODUCTION.md.

## Frame and text
- Native 1080×1920/60fps, 96px gutters. Signal G animated 120px at top/right 96, no plate in light theme; category ink optically aligned to ring centre y156. Continuous 8px lime progress at bottom 96. Opening centered one/two-line headline with hero; scale one fixed composition using the approved R11 56% settled scale. Owner-approved R3 headline layer origin is y=360 (112px lower than rejected y248, 140px below historical R11). Reserve at least 120px between header/logo reservation and measured animated headline ink, and at least 40px between independent headline, topic, hero and support blocks. Canonical constants in layout_guard.py; balanced_layout.py resolves actual glyph bounds and hero dimensions once per story, centers standalone heroes and shifts blocks down only as necessary; wrapped lines are a single block. Graphic bottom cannot exceed y1660 and text y1720. Reject impossible compositions rather than clip or alter timing. Header/logo and R11 typography, animation and artwork remain unchanged. The old y220/y248 anchors are historical QA only. R3 spacing and the reviewed Belgium frames received owner visual approval on 2026-12-01. The historical nominal 40px role remains in brand tokens for reference; do not force 40px in the approved R11 composition or change R11 sizing without owner approval. Center topic/support lines; local labels anchored.
- Dark Ink / light Ivory; original Signal Lime, Wire Cyan, Alert Coral for semantic highlights (text itself), no alternate light accent palette during current review; neutral blends for illustration depth. No underline emphasis. Contrast concerns disclosed: measured solid-swatch ratios on Ivory are Lime 1.41:1, Cyan 2.01:1, Coral 2.75:1, and Ink 18.0:1; actual background/animated contrast still needs visual review. No alternate colour treatment adopted pending owner decision. Use only approved role weights/styles and true italic for verified quote, 32px minimum.
- Full-frame independent text, no clipping; include glyph ink/descenders, overhang and the full reveal/exit travel in bounds. Use the approved R11 reference motion values below. Preserve word layout, assign span colour before opacity, directional staggered exit. No continuous captions.
- Supporting text is adaptive: takeaway, attributed paraphrase (no quotation marks), verified direct quote or key data. Prefer 6–12 words, 1–2 lines. Large central graphic; smaller italic quote below with upright attribution. Paired dates comparable; scheduled dates calendar-led. No unsupported values/days.

## Programmatic design exploration

Follow the all-visuals policy in DECISIONS.md and the static preview gate in PRODUCTION.md. Background variations, glyph patterns, layouts, storyboards, thumbnails and individual frames are implemented as editable layers/configuration and rendered by the approved GlyphWire pipeline. For multiple options, render actual representative states using the canonical brand tokens and authentic fonts; keep the options separate and unapproved until owner review. Reuse the same source implementation for animation after approval. AI-generated concept imagery is not a substitute for actual source renders; an image or design request does not authorize AI image tools. Explicit owner exceptions and any rendering blockers are handled under PRODUCTION.md.

## Approved background family

See DECISIONS.md for owner approval and [R7 source and QA](verification/background-review-r7.md) for exact implementation and review history. Select a restrained full-frame pattern appropriate to the news subject; add new reusable styles as needed rather than enforcing a fixed style count. Preserve a clear foreground area and keep glyph/graphic activity subtle and subordinate. Avoid cloud-like glow, repeated logos and conspicuous scan bars. The R7B video uses editorial ribbons. Preserve that background in the foreground edge-quality correction; do not reopen its design. Actual data/geography must not be misrepresented by decorative graphics.

## R11 approved visual and motion reference (2026-12-01)

The owner approved the corrected R11 video, including the new logo animation and text timing. Reuse the R8 4× source-layer sampling method for Pillow hero primitives per PRODUCTION.md. The authoritative executable reference is scripts/render_video_r11.py at source commit 72b65de170629fb0671b415f573d538b1513baf5, using scripts/render_video_r7_b.py, scripts/python_motion_demo.py and stories/python-technical-demo.json without altering them. R11 overrides only the shared glyph entrance/stagger and logo animation; all other observed R8 motion values remain unchanged. The table records the approved defaults and demo-specific intervals; adapt story hold duration and specialised modules to narration/editorial context. Historical generic motion tokens in brand/tokens.json are not the R11 motion profile; do not use them to override it. The reusable renderer's canonical motion config is config/motion-r11.json; retain reproducibility of historical runners.

| Animation | Approved R11 value at 60 fps | Behaviour |
|---|---|---|
| Character entrance | 12 frames / 200 ms; 1.8-frame / 30 ms stagger | 14 px upward rise and fade, fixed glyph positions and semantic colour; no rounding of fractional stagger |
| Character exit | 10 frames / 166.7 ms; 1-frame / 16.7 ms forward index stagger | 18 px upward fade; outgoing text stops at scene boundary (later glyphs can be truncated by the boundary; not a reverse-stagger implementation) |
| Logo draw | 54 frames / 900 ms | Original G SVG stroke draws, dot fades; original anchor and geometry unchanged |
| Logo signal arc entry | 12 frames / 200 ms each | Three original arcs drawn sequentially, frames 18–53 inclusive (starts at 300, 500 and 700 ms) |
| Logo continuous signal | 90 frames / 1.5 s period; 18-frame / 300 ms ramp | Outward travelling opacity wave, one-third-cycle phase separation; each arc stays visible, opacity varies between 52% and 100% of its original base opacity after ramp; G and dot remain settled |
| Headline shrink | 78 frames / 1300 ms | Scale 100% to 56%, begins frame 156 / 2.6s, completes frame 234 / 3.9s |
| Hero entrance | 42 frames / 700 ms | Anchored activation; circuit has 54-frame / 900 ms entrance window |
| Hero exit | 18 frames / 300 ms | Anchored deconstruction / fade |
| Circuit branch entry | 32.76 frames / 546 ms, 6-frame / 100 ms branch offset | Partial path reveal; endpoint appears above 98% reveal |
| Circuit branch exit | 14.04 frames / 234 ms, 2-frame / 33.3 ms branch offset | Path retracts within overall 18-frame hero exit |
| Circuit path activity | 0.009 path length/frame; 0.54 path length/sec; ~1.852s loop | Three particles per branch with 0.28 path phase separation; fixed geometry |
| Chip pulse | sin(local/10), ~62.83 frames / 1.047s cycle | Alpha 20–32/255 at full hold; no translation |
| Calendar | 42-frame / 700 ms entrance, 18-frame / 300 ms exit | Cell column index changes per 18 frames during entrance; highlight selection per 20 frames / 333.3 ms, sweep 6 px/frame (360 px/s), 820px modulo range (~2.278s cycle) |
| Theme wipe | 24 frames / 400 ms window (654–677 inclusive) | Left-to-right feathered 48px mask; eased interpolation over 23 frame intervals; hero absent, progress persists |
| Hold | Adaptive | Circuit shared across first two beats, remains steady frames 54–635; calendar steady 720–881 |
| Progress | Linear 888px across 899 frame intervals | 0–888px, monotonic, persists through wipe |

Actual easing for eased entrances, exits, scaling and wipe: cubic Bézier (0.2, 0.8, 0.2, 1); exit uses 1-ease, not a separate ease-in curve. Progress is linear. Internal motion is periodic/linear as above. The background used in R11 is editorial ribbons: edge ribbons vary ±8 px at 0.7 rad/s (~8.98s period) and ±6 px at 0.6 rad/s (~10.47s), edge block widths vary ±8 px at 0.9 and 0.8 rad/s (~6.98s and 7.85s). Background variants A/C/D have their own source-defined timing; they are not used in R11. No map zoom, number count-up, photo or weather module timing is established by R11.

## Motion and module selection
Construct, develop, sustain, deconstruct or transform. Keep shared objects as one instance across related beats; no duplicates or overlap. End settled. Avoid bounce/spin except semantically necessary radar; quiet dissolve when genuinely unrelated. Graphics must be substantial, complete, layered correctly and story-specific. Pipes/paths route behind or around equipment. Do not use decorative boxes, fake data, or misleading imagery.

| Module | Inputs | Treatment |
|---|---|---|
| Quote | exact text, speaker/role, source | graphic-led or portrait-led, italic quote, separate attribution |
| Numbers/comparison/chart | verified values, units, scope, baseline | large editorial figure or compact data, honest baselines |
| Map | pinned geodata, projection, coordinates, boundary policy | full-width unboxed continuous camera, anchored labels |
| Timeline/calendar | verified dates and status | sequential milestones, equal paired dates, animated calendar |
| Alert/network/mechanism | verified severity/relationships/components | meaningful staged construction and context |
| Photography/profile | licensed source and identity | circular portrait or editorial photo; label illustrative imagery |
| Weather | observation/forecast, location, valid time, units | minimal icon or detailed atmospheric visual |

Map: Natural Earth public-domain geometry (https://www.naturalearthdata.com/about/), 1:110m world, 1:50m regional, 1:10m or better close-up, appropriate projection (Equal Earth, local, orthographic globe). Pin versions, coordinates and source; review disputed boundaries per story, including India-relevant worldview (https://www.naturalearthdata.com/about/disputed-boundaries-policy/). No unverified precise site markers or remote tile dependency. Higher-detail map direction accepted; exact data/camera implementation story-specific.

## Implementation status
The approved browser-independent Python engine must implement these same design and motion rules. The retained Remotion NativeShort source provides reference code for vector/map layers, calendar, semantic text blocks and persistent hero state; the historical Belgium template adds editable server/cooling art and a full-width regional map with continuous camera and pinned Natural Earth geometry. Port from this source, not exported frames. The reusable Python R11 core is regression-qualified. Flag network/connection and radar/rate-dial source ports have selected-frame integration evidence; opt-in measured text wrapping/fitting and collision checks are implemented. See RENDERER.md for data contracts and verification/unified-adaptive-instruments.md for coverage. Port both GW-Templates as test stories, not separate production engines; the pinned Belgium map/camera, source-derived facility and precision-aware calendar now have selected-frame integration and visual QA evidence (see verification/unified-belgium-modules.md). Numerical key-figure, zero-based comparison bars and dated trend-line modules now have real-font, selected-frame and full R3 reference regression evidence (verification/unified-numerical-modules.md); numerical artwork awaits owner review. Broader geography, photo/weather, broader independent thumbnail qualification and complete end-to-end rendered verification remain pending. See PROJECT_STATUS.md and PRODUCTION.md. Historic tariff motion is archived. No raster patches.

Independent thumbnail alignment uses the same headline/header and gap constants with a settled full-sized headline, one centered native registered hero and a separate location label. No extracted frame or reduced-size module labels. The dark single-facility Belgium thumbnail was accepted by the owner on 2026-12-01 as the reviewed R3 artwork; the historical light two-graphic thumbnail remains unapproved. Other story-specific thumbnail treatments require review. Still frames use the same production renderer and resolved layout as video.
