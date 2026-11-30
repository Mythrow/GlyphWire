# GlyphWire — current owner-approved decisions

Last consolidated: 2026-11-30. Historical decisions and original wording are retained in archive/2026-11-30/DECISIONS.md and Git history. Unresolved items below are not approvals.

## Identity and editorial
- GlyphWire, YouTube Shorts only. Quick informative modern-futuristic programmatic motion graphics; normally 15–30s, up to about 60s if needed. Topics: Latest News, World News, World Affairs, Business, Technology, Science.
- Any number of news/wire sources or owner-supplied reports; owner-reported stories explicitly identified by owner need no external fact-check. Other-source verification policy remains open. No invented facts, sources, dates, flags, numbers or claims.
- First meaningful hero begins with opening headline; headline shrinks and persists. Adaptive central content, one dominant message, optional topics, story-led flow, no separate intro/outro. Source attribution in description only; speaker identity and factual context may be in-frame. No continuous narration captions.
- Manual owner approval/upload; eventual automation is a goal, not current permission. Design approval is not publication approval.

## Visual system
- Signal G, lime only, animated, top-right 120px with 96px top/right gutters; left category optically aligned to ring centre. Continuous lime progress, 8px high and 96px side/bottom margins. Native 1080×1920, 60fps; no upscale or interpolation.
- Exact original palette and typography roles in brand/tokens.json. Oxanium 500/32 header, Space Grotesk 600 opening 80–96 shrinking as one layer to 40, Oxanium 600/36 topic, Oxanium 500/60 subtext, Montserrat 500/48 bottom text; genuine Montserrat 500 italic for direct quotations only, upright Montserrat 500/32 attribution; Oxanium 600 adaptive figures and 500/32 secondary labels. 32px minimum. Inter/JetBrains Mono superseded.
- Dark Ink theme; support light variant. Current light review: Ivory background, Ink normal text, exact original Lime/Cyan/Coral text and graphics, no alternate accent colours; neutral blends allowed for illustration shading. Report contrast concerns, do not silently replace tokens. Highlight text itself, not decorative underlines. Light-theme logo has no dark tile.
- Center headlines, supporting text and topics; local labels anchor to visual. Equal paired dates share size, weight, baseline and spacing; semantic status colours. Scheduled date uses animated calendar, not clock. No invented day.
- Character reveal 18px rise/fade, 2 output frames stagger, 16 output frames duration, approved Bézier (0.2,0.8,0.2,1); reverse-stagger exits, stable layout, smooth scaling. Construct/deconstruct visuals with meaningful continuity; shared object persists, quiet dissolve only when unrelated; no bounce/spin except semantic radar motion. End settled.
- Supporting information adaptive: takeaway, unquoted attributed paraphrase, verified verbatim quote, or key data. Large central hero with smaller genuine italic quote below and separate upright attribution in current quote review. Detailed complete layered illustrations; no unintended line overlap or duplicate graphic. Higher-detail full-width unboxed maps with continuous camera and anchored non-overlapping labels accepted. Genuine geographic data and appropriate projection; story-specific boundary policy.
- Approved capabilities: typography/portrait quotes, large numbers/compact data, Equal Earth overview/regional/globe geography, circular portrait/editorial photography, minimal/detailed weather. Individual artwork/modules remain subject to review.
- Meta glasses integrated preview format approved 2026-11-28; approved narration separate. Belgium map direction accepted, final light theme, quote and thumbnail remain pending. Neither story is approved for publication.

## Audio
- Kokoro-82M af_jessica, American English (a), speed 1.0. Qwen auditions rejected and closed. Work handles narration only with mandatory playable HTML listening gate, exact scene WAVs, genuine WhisperX alignment and independent ASR/QA before final handoff. No substitute voice.
- Owner supplied 128 BPM bed, last complete bar (1.875s) before one-hit ending for loop, verified endpoint required. Approved gains are in config/audio.json: voice +3 dB, music -11 dB, ducked -14 dB (3 dB depth). Rights and loop endpoint unresolved.

## Production
- **Rendering engine (owner approved 2026-11-30, supersedes Remotion-only rule):** use an independent browser-free Python pipeline: Pillow/FreeType for genuine typography and composition, CairoSVG for vector artwork, FFmpeg for encoding/audio/QA, NumPy where needed. Remotion is retained in Git for source recovery and historical comparison, not required for production. No browser-dependent renderer, raster patching or Adobe workflow. Skia may be evaluated separately but is not an adopted dependency. GlyphWire is self-contained; no external project code, assets or configuration are required. Implementation and qualification remain pending; the engine approval is not a render or design approval.
- Every preview/revision/final must be built from retained editable source and original authorized assets, never a previous GlyphWire MP4 or extracted frames. If source missing recover/rebuild or stop with a blocker. Full-frame independent layers, no clipping, immutable semantic glyph colours, single persistent hero; no regression in unrelated approved elements. Lossless frame capture, single high-quality H.264 export, full technical and visual QA; see PRODUCTION.md. Historical raster proofs are reference only.
- Original brand and story content stay separate from technical QA. No claim of native implementation, final approval or publication merely from a preview.

## Open decisions
External-source fact-check policy; precise article access alternatives; thread model choice (historical setting recorded in archive); editorial cadence/publishing schedule; final light-theme, quote and thumbnail styling; exact module artwork and map boundary treatment; music rights/loop endpoint; historical tariff partner list/source. Typography, narrator, frame, caption policy, gain targets and core creative format are not open.
