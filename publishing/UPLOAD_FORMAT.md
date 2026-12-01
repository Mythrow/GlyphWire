# GlyphWire — standard video upload format

Owner approved 2026-12-01, including shared final asset filename convention. Authoritative metadata and upload-package standard. Prepare metadata alongside production; publish promptly after all gates and owner approval. No scheduled posts. Editorial policy: ../docs/EDITORIAL_POLICY.md; production QA: ../docs/PRODUCTION.md; channel settings and playlist names: channel-settings.md and playlists.md.

## Final asset filenames

Both final upload assets use the identical stem:
- Video: GW-XXX-{topic name}.mp4
- Thumbnail: GW-XXX-{topic name}.png

XXX is the stable registered story number, padded to at least three digits; topic name is the same concise, filesystem-safe topic slug for both assets. Recommended implementation: preserve recognizable topic words, use hyphens between words, avoid unsafe path characters; e.g. GW-002-Belgium-Data-Centre.mp4 and GW-002-Belgium-Data-Centre.png. No final/revision/thumbnail suffix on final upload assets. Preview names carry revision identifiers separately; retain source commit, approved revision, output hashes, reproduction manifest and review history. Do not promote a preview or rename unapproved media as final. Example is naming only, not GW-002 release approval.

## Titles

Prefer 40–75 characters, within platform limits. Direct factual headline, Title Case, specific organization/person/country/event, no emoji, channel suffix, title hashtags or clickbait. Breaking News prefix only when genuinely warranted. Never use unsupported wording or fabricated news examples as actual metadata.

## Description template

[One or two sentences describing the verified news development.]

[Additional context or significance where necessary, including attributed uncertainty or corrections.]

Sources:
• [Publication or institution] — [Original source URL]
• [Publication or institution] — [Original source URL]

GlyphWire — The World in Motion.

#GlyphWire #[RelevantNewsCategory] #[RelevantTopic] #[RelevantEntity] #Shorts

Use actual original URLs and publication/institution names supporting the story; not invented links. Include applicable sources, not a fixed number. Explicitly owner-reported stories retain approved provenance exception; do not invent external links or claim independent verification. Shorts external URLs may be non-clickable; retain for transparency. Use 3–5 relevant hashtags, including brand, category, topic/entity, #Shorts and #BreakingNews only when applicable (adjust others to fit). No unrelated trending tags.

## Video tags

Approximately 10–15 relevant comma-separated tags, including brand, subject, relevant entity/place, category and useful spelling variations/abbreviations. Avoid irrelevant tags and keyword stuffing. Prioritize title, thumbnail and description; tags have limited discovery value.

## Thumbnail guidelines

1080 × 1920 PNG, 9:16, original Signal G, approved fonts/palette and visual system, concise headline approximately 3–8 words, relevant hero, dark theme primary with light where appropriate. Independent programmatically rendered editable composition using approved pipeline, committed source first. Complement the title rather than mechanically repeat it. Exact thumbnail artwork requires separate owner visual approval. Confirm channel-specific Shorts thumbnail upload/selection availability before release; do not assume a custom PNG can be set through every interface. Disclose any limitation and obtain approval of the supported alternative if needed.

## Playlist assignment and upload settings

Every published Short belongs to Latest News and all genuinely relevant topic playlists from playlists.md: World News, World Affairs, Business & Economy, Technology & Innovation, Science & Space. Use approved channel defaults: News & Politics, English video/metadata, not made for kids, Standard YouTube License, recording location blank unless genuinely applicable, comments on/basic moderation, embedding and likes enabled. Declare paid promotion where applicable. Assess altered/synthetic content disclosure per video, including narration and generated elements; follow current YouTube requirements rather than assuming a blanket yes/no. Private during upload, Public promptly when ready; never schedule.

## Copy-ready upload dashboard

Deliver a reusable in-chat dashboard for each approved release with content ID, title, full description (including source URLs and hashtags), comma-separated tags, exact playlist names and copy controls for these fields. Provide actual verified working links for final MP4 and approved PNG named as above, native format/duration and real revision/QA status. Include actual upload settings and per-story disclosure decisions. Pre-publication checklist: final video and thumbnail approved, facts refreshed, source attribution verified, rights/disclosures checked, YouTube processing complete, immediate publication. Mark only verified/owner-confirmed checks complete; placeholders permitted solely in clearly labeled examples. Preserve metadata and approval records in GitHub; do not store private rendered media or credentials. Record real upload/publication timestamps and URL when confirmed; no fabricated release.

Platform reference for current rules (recheck where necessary): https://support.google.com/youtube/answer/146402 (tags), https://support.google.com/youtube/answer/13748639 (link sharing), https://support.google.com/youtube/answer/72431 (thumbnails). Assess disclosure using current official YouTube Help.
