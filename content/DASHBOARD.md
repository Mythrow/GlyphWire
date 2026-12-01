# GlyphWire production and release dashboard

Owner approved 2026-12-01. Reusable HTML dashboard for the canonical registry and historical publication log, refreshed whenever requested. Not a scheduling calendar. Use the active branch and exact current commit, not a prior chat snapshot. Template: dashboard.html. Deliver a functioning rendered HTML page or equivalent interactive in-chat dashboard, not raw HTML source alone.

## Lifecycle and evidence

Detected → Verified → Selected → In production → Under review → Approved → Uploaded → Published. Record explicit evidence and actual timestamps for each stage. Retain deferred/rejected records to prevent repeated research; historical preview proofs are not eligible releases unless independently reassessed and approved. Keep legacy registry statuses and schemaVersion 1 until compatible schema evolution is validated; no mass migration inferred. Optional workflow.stage values: detected, verified, selected, in_production, under_review, deferred, rejected, historical_preview. Existing publication.ownerApproved, uploadedAt and publishedAt/youtubeUrl remain authoritative for approved/uploaded/published states; do not mark these based on workflow.stage alone. Unknown stage remains the literal existing status (e.g. Draft). A preview does not imply verified facts or owner approval. New stage updates require supporting evidence. Publication dates must be actual confirmed dates, not guesses. No new scheduled state.

## Dashboard data

At request time read registry.json and relevant release/source/analytics records at verified head. Show total registered, published, awaiting production (explicit selected or unapproved draft), approved for upload (approved with explicit owner approval, not yet uploaded/published), searchable story rows, status, title, notes, and actual calendar counts by IST publication date. Show owner-confirmed vs independent verification where available. Optional workflow.detectedAt, productionStartedAt, productionCompletedAt, priorityScore (0–100), format (simple_breaking/standard), stage and stageEvidence; retain real timestamp precision with timezone. Show actual production duration and detection-to-publication duration only with valid start/end timestamps; compare latter against 30/60 minutes where format known. Optional analytics may be populated in the presentation snapshot from actual verified records, not invented or duplicated as another authoritative database. Missing values are null/unavailable. Calendar counts only published records with a valid confirmed date; if a published URL exists but date is missing, count publication overall and disclose missing calendar date. No future planned posts.

## Refresh procedure

1. Verify active branch and read registry.json, relevant records and this document at current head.
2. Prepare a presentation snapshot without mutating canonical data: registry items plus optional verified workflow/analytics fields, sourceCommit, capturedAt. Never fabricate stage evidence. 
3. For standalone HTML, replace the exact JSON placeholder `__GLYPHWIRE_DATA__` in dashboard.html with serialized snapshot JSON, escaping < as \\u003c and U+2028/U+2029 as Unicode escapes. The result is a self-contained HTML document; no network or background polling required. Alternatively render the same dashboard in chat with current data and working controls. Display capture time and source commit. Never claim live synchronization.
4. Verify the generated dashboard against registry counts, publication dates, missing values, filters and current commit. Provide working output where requested. Record actual stage changes in GitHub, not the HTML snapshot.

Initial state retains GW-001 historical unverified proof and GW-002 draft. No publication or completed production inferred. Template implementation is distinct from production rendering; it does not create news visuals or replace native video QA.
