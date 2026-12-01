# Global headline clearance — source revision and QA

2026-12-01. Starting head e8c7c69b282b11304e9296e0a9203f39731ffe06. The owner accepted the four previously reviewed Belgium module frames and requested greater separation from the header, then explicitly approved applying this globally. Implementation choice: 28px within the proposed 24–32px adjustment; revised samples await owner visual review. No additional design/audio/editorial changes.

## Committed editable source

- 1f57488b68d2eda680d55069f35a9efa1bd07c52: canonical headline origin y=248 instead of y=220 in layout_guard.py; renderer uses this same origin for opening and persistent states. Historical reference_r11_layout=True is explicitly selected only by the historical qualification entry point; default production remains y248. 56% settled scale, text font/colour/motion, category, logo, hero layouts, background and progress unchanged. Updated measured collision reservations, and added qualify_headline_shift.py.
- 4f3375b4f683daa643d513a869ca7a4e4b531a56: added two targeted layout tests. Initial synthetic separated-layout fixture had a topic beginning at frame 222, before headline shrink finished at 234; new conservative headline bounds correctly reject this overlap. Retain the old timing as explicit rejection test, while the synthetic valid fixture starts at 234. No actual story timing changed. The final test suite passed.

Local modified source blobs matched committed source. Asset recovery verification: 25/25 exact. All renders generated afresh from committed editable source and authentic fonts; no prior PNG or MP4 used as rendering input.

## Exact reference regression

Ran scripts/qualify_headline_shift.py for 15 disjoint 60-frame ranges, four workers, 0–899 inclusive with exact index coverage. Both historical and current RGB rendered natively at 1080×1920, with historical RGB SHA-256 compared to the verified 50baa7a reference record (SHA-256 5b1a9128614e11df2f31f962ba09496c670538641cfce182a24cf90d59b17d81). All 900 historical frames matched. All 900 new frames matched the historical pixels outside the union of measured old/new headline reservations; frame 0 is wholly identical (before visible headline). All 24 wipe frames passed. The new headline reservation translates exactly 28px vertically; all other reservations are unchanged. This is intentional regional regression, not whole-frame equality of old and new layout.

Reproduce from root (example bounded range):
```sh
python scripts/qualify_headline_shift.py --baseline /path/to/GlyphWire-R11-Regression-50baa7a.json --out /path/to/0-60.json --start 0 --stop 60 --workers 4
```
Run each 60-frame range and verify exactly indices 0–899, identical baseline identity and anchors, with no duplicates. Evidence: private Library /GlyphWire/GlyphWire-Headline-Regression-1f57488.json (libfile_3a45dbbed97c819180a3f4969b6d5511), 215264 bytes, SHA-256 f6a36295b7018e4e9b6272ca54bda3a2762e284ea442979922e0b9554b25d36a; saved and rematerialized byte-identically.

## Sample and unit QA

Revised 12 actual Belgium technical fixture native frames (21,60,120,175,201,260,299,300,415,441,500,595); compared fresh old/new render of each and verified no pixel changes outside allowed headline regions. Inspected native frames 60,120,299,500 and 12-frame review sheet. No obvious clipping or new overlap in samples; greater header clearance achieved. All 23 layout guard (11), adaptive text (5), reusable renderer (4), flag integration (3) tests passed on final test source. Two additional full-composition checks for instruments and Belgium passed (25 total), with existing geometry, animation continuity and protected region checks. No claim of exhaustive visual inspection of every Belgium frame. Full animated template video/audio QA, light/quote/thumbnail review, registry and remaining modules are still pending. If future longer or two-line headlines collide with earlier topics or full-width heroes, the layout guard rejects the story rather than silently moving the hero. No final MP4 or publication approved; no merge.
