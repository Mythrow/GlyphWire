# Content registry

registry.json is the canonical record of ideas and release state. IDs are stable (GW-001 etc.); eventKey identifies the event, not the article. Reuse an existing record for duplicate coverage. Preserve past items. Track statuses idea, draft, preview, approved, uploaded, published; retain legacy scheduled status for compatibility only. Never schedule new posts. Final asset names follow ../publishing/UPLOAD_FORMAT.md. Approved or later requires explicit owner approval; published requires an actual confirmed publication date or URL. External sources and owner-reported provenance must be distinguished; don't invent dates or links. Status is not evidence of source verification. For unpublished ideas, a storyPath may be null. Keep private material outside Git.

Apply ../docs/EDITORIAL_POLICY.md to selection and story source records. Record event and article dates, independent evidence, bias/conflict review and verification outcome separately from registry stage. Existing drafts require reassessment before release.

Owner-approved lifecycle and dashboard: DASHBOARD.md. Maintain existing status values for compatibility, and record explicit workflow evidence separately. Do not infer verification or approval from a legacy draft/preview. Retain deferred/rejected candidates and historical previews without promoting their stage. Refresh from active branch on every dashboard request.

Use ../docs/NEWS_DISCOVERY.md for on-demand candidate discovery and event-level deduplication. A new article about an existing event is not a new story; register a separate story only for a material verified new development. Record actual discovery times, source evidence and scores without inventing verification or selection.

## Production templates

Owner reclassified the two historical tests on 2026-12-01 as GW-Template-Tariffs and GW-Template-Belgium-Data-Centre. Their original records and source links are retained in templates.json, outside the live news registry. Reserve GW-001 onward for actual news candidates; the old provisional IDs are retired references for templates, not aliases of future official stories. Template qualification and creative approval do not establish publication approval. Exclude templates from release counts and calendar. Legacy source paths are retained for reproducibility and existing tests; name new template sources and outputs with GW-Template-* identifiers, never a numbered release ID.
