# Historical snapshot — not current instructions

Archived from the pre-consolidation documentation. Current authority: ../../DECISIONS.md, ../../PRODUCTION.md and ../../PROJECT_STATUS.md. The original history remains in Git commit 00704253b473d8bd947ca6d2fab874db62455f28.

# GlyphWire — current status

## Current handoff — 2026-11-30 (read first)

- Active review branch: `glyphwire/production-foundation`, PR #9. Core creative format approved (Meta glasses); Kokoro narration for that proof owner-approved. No publication approval. Caption-free, light theme supported, higher-detail unboxed map direction accepted. Current light review must use original brand accents for text and graphics; final light-theme, quote and thumbnail approval pending.
- Immediate blocker: Belgium previews were repeatedly patched from compressed MP4s; latest owner reports grainy text and background banding. Editable Belgium composition is not in Git; do not treat raster previews as source. Next action: reconstruct the approved design as a retained native Remotion composition, pin assets and fonts, implement full-height independent text layers, stable span colours and single shared hero, then render once from source and perform the regression gate in PRODUCTION.md. No rebuilt video or implementation is claimed by this documentation commit.
- Native code gaps verified by inspection: `LetterReveal.tsx` has entrance only (no reverse-stagger API); `TopicShort.tsx` is still legacy topic/hero renderer with no native Belgium map/quote/calendar composition, no light theme and default logo tile; `mix_audio.py` rejects the approved >1 voice gain and lacks ducking. Config/audio.json contains approved +3/-11/-14 dB targets. Rights/loop endpoint unresolved. No dependency lockfile in current tree; validation has no native frame render or full visual regression gate. CI failures previously reported; current CI result not asserted.
- Registry contains only GW-001 tariff prototype; Meta and Belgium reviews not registered, no actual publication. Register real stories with evidence; do not infer approvals. Editorial sourcing policy and launch schedule remain open. See DECISIONS.md.
- Source-first production is now mandatory; no video patches, no frozen replacements, no unrequested image substitutes. Document missing source/assets/QA honestly. Retain editable code and manifest in GitHub per story. Keep private audio and generated media outside Git.

## Historical milestones (superseded where the current handoff differs)

### Production foundation (review branch)

- Approved identity and creative rules: [DECISIONS.md](DECISIONS.md).
- Existing tariff proof: 24 seconds, four topic heroes; original timings are carried forward as provisional, not acoustically verified. Source article and narration are not committed; ten partner placeholders remain unresolved. Not a release.
- The new TopicShort composition consumes structured story props. The legacy lower-third renderer is retained as LegacyShort. Existing TariffShort remains available as a visual reference.
- Content registry, validation tests, audio tooling and CI configuration are in place in this branch. No actual narration, soundtrack mix, full render, mobile QA, source verification or publication has been performed by this change.
- Next: validate CI and compare reference frames; obtain tariff source/narration and partner list, confirm music rights, loop boundaries and mix level, generate the approved voice, align actual cue timings, render and obtain owner approval.
- Open editorial/creative questions remain in DECISIONS.md. No change to approved brand, narration identity, music or publishing authority.

## Visual refinement prototype (2026-11-27)

Owner approved borrowing Bharat Mode's motion craft while preserving GlyphWire's original frame. Enhanced tariff hero geometry is now implemented in Hero.tsx and heroArt.ts; TariffBaseline preserves the original hero version, TariffShort uses the enhanced version. Both use identical headline, logo, label, progress, story timing, size and margins. Four hero scenes have layered formation, line drawing, pulses, scan trails and dial detail; no new factual labels or guessed flags/rates. Timings remain provisional. No actual Remotion render, real audio alignment or final owner visual approval asserted. Compare reference frames and verify CI/build before merge.

Browser proof inspected separately in chat; US flag crop and radar contrast adjusted in source. Native Remotion validation remains outstanding.

Latest visual review candidate: aligned header, stronger two-line headline, licensed circular flags. No final visual approval or actual narration sync yet.

## Adaptive news storytelling (2026-11-27)
Owner approved opening hero alongside headline, persistent headline, sources in description only, no outro, and broad adaptive storytelling/module direction. Further questions and map design choices remain open. NEWS_VISUAL_SYSTEM.md records implementation guidance and review candidates. Existing Remotion tariff previews are not yet migrated to this system; native build/CI remains unresolved. Visual showcase prepared separately for owner review, not a publishable story.

Owner selected both quotation, number, photography and weather variants, and all three adaptive geographic modes. Decisions recorded; individual module designs, precise map data/boundary choices and production implementation remain pending. No production code changes in this documentation update.

## Native 60fps migration (2026-11-27)
Owner approved 1080 × 1920 at 60fps for all previews and final videos. Review branch migrates compositions and actual story cue frames, keeps existing motion at continuous reference ticks, updates validation and sets PNG intermediate captures/high-quality CRF. Native Remotion build and visual regression checks still pending; standalone preview is separately rendered and is not proof of native Remotion success.

Owner approved constructive entrances and deconstructive exits, with meaningful transformations and shared object continuity preferred. V7 standalone news review tests staged bracket/silhouette removal, line retraction, and a recording-indicator callout returning to the glasses before the court graphic constructs. Native adaptive Remotion module implementation and validation remain outstanding; this is a documentation update, not a claim of production implementation.

Owner accepted V7 centered typography and constructive/deconstructive glyph motion and authorized adaptive supporting information treatments and optical header alignment. V8 standalone proof retains V7 glyph geometry, demonstrates takeaway, attributed paraphrase and key-data hierarchy; no invented direct quote. Native module implementation and font/Remotion validation remain outstanding.

Owner approved V8 visual direction and requested narration/music for the same preview. Visuals approved for this review, not publication. Actual approved voice synthesis, soundtrack mixing, timing and audio QA must be verified before reporting completion.

## V9 timeline refinement (2026-11-27)
Owner requested smaller, matching date typography in the V8 court timeline. The permanent paired-date rule is recorded in DECISIONS.md and NEWS_VISUAL_SYSTEM.md. A standalone edited V9 preview was shared in chat; it is not a native Remotion render or an approved final design. Native timeline implementation and visual QA remain pending.

## Audio-only Work handoff (2026-11-27)
Owner reports dedicated Work Kokoro environment ready; story-specific synthesis, WhisperX availability and independent QA remain unverified here. AUDIO_HANDOFF.md defines the scene-based ZIP and evidence requirements. Regular chat retains timing/mix/render duties. Approved music is available in the owner's Library as news-bed-128bpm.mp3; verify bytes per use. This documentation update does not implement a native aligner/validator, certify audio rights, approve a final mix or publish a story.

## Narrator review and HTML listening gate (2026-11-27)
Owner reports dissatisfaction with the Kokoro narration and absence of HTML review. Mandatory playable HTML review before final audio handoff is now documented. Female Qwen3-TTS auditions requested; no new voice selected, no Qwen setup or samples verified in this update. Final narration on hold pending selection and repeatability approval. Kokoro configuration unchanged; Bharat Mode repository/reference untouched.

Owner refined the audition sequence: compare distinct female identities in a shared normal speaking tone first, then test delivery styles on shortlisted voices. The audio handoff documents this staged approval; actual audition generation and selection are still pending.

## Narrator selection resolved (2026-11-28)
Owner rejected the Qwen female audition results and reaffirmed the original Kokoro af_jessica voice. Auditions are closed and the temporary narrator-selection hold is lifted; the original synthesis configuration is unchanged. Earlier audition status above is historical. Next: recover or generate the five-scene Meta glasses preview narration using the approved Kokoro settings, deliver a playable HTML preview for owner approval, then complete the verified alignment/QA ZIP and video integration. Existing audio is not automatically approved; actual synthesis, listening review and alignment must be verified. No changes to Bharat Mode or music configuration.

## Typography correction preview (2026-11-28)
The synchronized Meta camera glasses standalone proof inherited nonconforming headline and label fonts from flattened V8. The corrected review MP4 reconstructs those text layers using authentic Space Grotesk Bold and JetBrains Mono Medium outlines from upstream static TTFs (Git blobs f8eb245d1ec7fd02d77f5a9b55ef6afc4c9ed1c1 and dc2e5d08677d603b6755dc6c34fc8ad9aa6fc8a5); remaining body text is inherited from the previous preview and visually matched to Inter, not source-font verified. Paired dates use Space Grotesk Bold at the same 42px size for this review, not a new permanent typography decision. The existing video graphics and AAC stream were retained; 1080×1920, 60fps, 1350 frames, 22.5s, full decode passed and audio stream hash matched. Text reveal timings were reconstructed; not a native Remotion rerender. Owner video review, native font preflight implementation and render QA remain pending. No publication or further owner approval asserted.

## Typography redesign (2026-11-28)
Owner approved Oxanium, Space Grotesk and Montserrat with the role weights/sizes in brand/tokens.json and quotation-only genuine italics. Brand tokens, font loader and existing template font references updated. Native adaptive modules and native font-loading/CI/visual QA remain pending; legacy templates do not implement every new text role. Standalone Meta glasses review preview is separately reconstructed with actual selected font outlines and existing graphics/audio; no publication approval asserted.

## Creative format approved (2026-11-28)
Owner explicitly approved the entire format of `glyphwire-meta-glasses-approved-typography-preview.mp4`. This supersedes prior pending creative-format review status. Owner-approved narration and integrated visual/audio direction establish the creative reference; no publication approval, external story verification, fixed music gains or rights clearance is inferred. The preview is a standalone reconstructed MP4, not an editable native production composition.

### Next priorities
1. Reproduce the approved format in reusable editable Remotion source, including adaptive scene modules, correct font loading, fixed-layout character reveals, reverse exits, and story-specific cue timings. Save editable source per story; historical note superseded by the strict prohibition in PRODUCTION.md.
2. Diagnose failing GitHub validation workflows, run typecheck and native render/visual/audio QA; keep PR #9 open until validated. At review, the latest five validation runs reported failure (latest checked head 076d2341b2a585af1bd20dfd49eb2cb788bce114). Root cause not yet investigated.
3. Confirm reproducible music loop/mix settings and usage rights; verify source claims and define non-owner-reported fact-check policy.
4. Set editorial cadence, selection policy, caption/light-variant choices if desired, thumbnail and upload metadata template, publishing schedule, and analytics review. Register each real story and obtain explicit final release approval. Registry currently contains only GW-001 tariff proof; do not infer a Meta glasses release.
5. Refine quotation, number, geography, photo and weather treatments when stories require them. Core typography/brand and 9:16 format are no longer pending decisions.

## Next design review (2026-11-28)
Owner approved skipping continuous captions and supporting a light variant. Next candidate story: Google confirms a halt to Belgian data centre construction on 28 November (AFP and Guardian coverage); geographic, genuine quotation and thumbnail treatments pending review. No story publication approval. Effective mix inferred from the approved Meta preview against original stems: approximately voice 141% (+3 dB), music 35.5% (-9 dB), ducked music 17.8% (-15 dB). These are measured estimates relative to sources, not yet owner-approved fixed production mixer settings. No rights or native render validation implied.

## Belgium preview feedback (2026-11-28)
Owner requested music 2 dB below prior reference and 3 dB duck depth rather than 6 dB. Voice +3 dB (141.3%), music -11 dB (28.2%), ducked music -14 dB (20.0%). config/audio.json is authoritative. Rights and loop verification remain pending. Owner rejected the Belgium light preview's crude low-resolution map, box-like map mask, static logo, overly basic visuals and changed accent colours. Preserve exact Signal Lime #A3E635, Wire Cyan #38BDF8 and Alert Coral #FF625C in both themes; light uses Ivory background and Ink body text. Use high-contrast text treatment as necessary, without silently redefining the brand palette; exact treatment awaits review. Use accurate higher-detail geographic data with verified provenance/licensing and suitable projection, continuous camera movement without rectangular map panels, anchored non-overlapping labels, animated original Signal G and layered story-specific visuals. No new preview design is approved by this feedback.
The rejected thumbnail was a separately composed graphic, not an AI-generated image or frame capture. No publication approval. Audio settings changed in config; native mixer integration and visual corrections/QA remain pending.

## Belgium V2 review (2026-11-29)
Owner feedback on Belgium light-theme V2 (2026-11-29): the higher-detail full-frame map direction is accepted; retain accurate geographic source, unboxed continuous camera and non-overlapping labels. Light theme uses only the animated Signal G mark, without dark tile. Semantic emphasis must colour the text itself (headline, topic, supporting text, risk words, quotes and dates), not substitute decorative underlines; avoid partial underline fragments. Keep original accent hues in graphics and logo; contrast-safe text-only variants may be proposed for light backgrounds, subject to owner review. Central story graphics must be substantial, complete and layered correctly; draw infrastructure paths under equipment or route around it, never accidentally cross over equipment. In quotation scenes keep the central hero large and centered, put a smaller genuine italic quote below with separate upright attribution, avoid oversized duplicate quotation marks and decorative separators. For a scheduled date use animated calendar rather than clock; never imply a specific day not verified by reporting. The map direction is approved; the revised quote, calendar and light-theme styling still need visual review.
V3 visual review requested. Native Remotion integration, narration and publication approval remain pending; existing approved audio target settings unchanged.

Current source-first rules recorded 2026-11-30; native implementation and CI fixes are separate pending engineering work.
