# GlyphWire — unified production architecture

Owner approved 2026-12-01. One rules-led renderer, one current story contract, reusable visual modules. Historical videos are technical qualification cases, not alternate production standards. DECISIONS.md retains the approval; this document defines how authorities and implementations relate, not new visual preferences.

| Scope | Authority |
|---|---|
| Owner policy and exceptions | DECISIONS.md |
| Brand palette, font identities, nominal roles, native frame | brand/tokens.json, brand/fonts.json |
| Current composition, type treatment and visual semantics | NEWS_VISUAL_SYSTEM.md and the approved R11 source/config |
| Global animation | config/motion-r11.json; executable R11 reference for detailed behavior |
| Narration and mixing | AUDIO_HANDOFF.md, config/audio.json |
| Mandatory production/QA | PRODUCTION.md |
| Renderer implementation and executable contract | RENDERER.md, scripts/glyphwire_renderer/ |
| Current facts, evidence and stage | content/registry.json and story source/release records |
| Technical test cases | content/templates.json |
| Actual engineering status and planned work | PROJECT_STATUS.md and ROADMAP.md respectively |

Owner-approved later specific rules supersede older conflicting rules. Preserve the R11 reference composition and its 56% headline settle, despite historical 40px nominal persistent role, except for the owner-approved global spacing revision (R3 origin y360, measured content clearance; historical y220/y248 QA only). Preserve approved R8 edge sampling, 200ms/30ms text reveal, directional exit, 900ms Signal G with sequential arcs and continuous signal, approved backgrounds and brand palette. Old 30Hz reference motion, legacy Remotion scripts, hardcoded scene timings, layout and older source IDs are historical only; never use them to choose a production default. No second renderer or cross-project dependency. If two current owner decisions genuinely conflict, identify them and obtain a decision; never silently invent a new visual rule.

## Unified story and module contract

All new story configurations use the shared Python schema and deterministic native frame timeline. Story data contains factual text/semantic spans, verified scene cues, theme/background choice, hero tracks, module inputs, and authorized asset references. Narrative content is distinct from brand rules. Each module accepts explicit validated data and returns a correctly sized independent layer; only trusted registered module code may execute, no arbitrary imports or eval. Modules may use story-appropriate native dimensions/anchors within the layout contract, retaining safe text gutters, collision checks and the approved antialiasing method. Full-width geography is allowed; do not shrink every module to the historical 780×680 demo box. Existing circuit/calendar reference tracks must reproduce their approved pixels exactly. No visual redesign by migration. Reuse actual editable shapes from earlier source where compatible, never exported frames. Original-source imports, paths and permissions must be verified; no network at render time.

Use genuine pinned fonts and measured ink bounds, wrap and fit text under approved role limits without changing settled reference composition, and fail closed on unsupported glyphs or unavoidable overlaps. Do not make light-theme contrast alterations or set final quote/thumbnail treatments without review. Demo-only radar/dial/calendar patterns must not masquerade as factual values/dates; real values, relationships, locations and dates require explicit source data. No unknown placeholder flags in official news.

## Qualification sequence

1. Consolidate contradictory documentation and establish shared contracts without changing approved design.
2. Extend adaptive module dimensions, validated data, layout/text measurement and narration-led timing; preserve the frozen R11 regression baseline.
3. Port reusable flag/network/radar/dial/connection and map/facility/calendar modules; qualify additional chart/photo/weather capabilities separately. Render both technical cases using the same production entry point, with explicit demo provenance for missing historical facts. Use GW-Template-* identifiers exclusively.
4. Complete audio integration with approved narration from Work, real alignment and verified rights/loop/mix. Independent thumbnail composition uses the same brand/font engine; exact visual review required.
5. Verify all affected frame states and actual native previews, compare approved design, measure each production stage and report real bottlenecks. Template benchmarks do not establish real-news publication readiness or a guaranteed 30/60-minute turnaround.
6. Only after qualification begin official GW-001 selection and production, subject to normal editorial and release gates.

Open owner decisions are limited to unresolved visual treatments (light contrast, quotation and thumbnail artwork beyond the accepted R3 Belgium example) and the disposition of the music if rights cannot be confirmed. Engineering choices that preserve approved rules need no renewed design approval. Current status is tracked in PROJECT_STATUS.md; this architecture approval is not proof of implementation, qualification, publication, or authorization to merge.
