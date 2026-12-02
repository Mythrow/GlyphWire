# Belgium R4 — metadata-only correction

Owner clarified that the second video is Belgium Data Centre. Source commit 2b7bd6e509d1cd4b513dae6e7d1d37bd44877e61. Removed MONTH ONLY/REPORTED DATE/TECHNICAL EXAMPLE captions from dated-calendar and ILLUSTRATIVE FACILITY caption from facility; category TECHNOLOGY instead of ARCHIVE · REVIEW. Original source-record wording, date precision, design, R3 motion and timeline retained. Non-publishable silent visual review; no newly verified news facts.

- Verified 33 Git source/config/test blobs, all 25 pinned assets and 11 Python dependencies. Python 3.13.5, Pillow 12.3.0, CairoSVG 2.8.2, NumPy 2.3.5, fontTools 4.63.0, RAQM 0.10.5, FreeType 2.14.3, FFmpeg 7.1.5.
- Registry geometry checks 2,940/2,940 passed. Targeted Belgium tests: map/projection, calendar precision, facility continuity, native layers 4/4 passed; separate full-composition test timed out, not a pass. Isolated facility/calendar deterministic motion and transparent endpoints passed; settled removed-caption regions have no alpha.
- All 1,500 native lossless RGB PNGs newly rendered from editable source. Committed audit script at 841fe4e compares each frame to the hash-verified R3 lossless QA reference (not render input). All 1,500 pairs passed: 1,499 changed, one identical, changes confined to category and removed caption regions; native dimensions, unique PNG hashes, exact progress widths passed.
- Native 1080×1920, 60 FPS, 25.000000s, 1,500 frames, silent H.264 High CRF14 BT.709 limited single encode. Full FFmpeg decode and all-frame source/encode PSNR passed; minimum 51.94 dB. MP4 SHA-256 488b81a03bb9b31e0a83cd6389c28aff14b2f8c52dfbd2b9311a9f496b666e10; story SHA-256 5e25acd5e772deecd2fa5748bc15f5071286d85135af709b87eddd3005eb97d9. Inspected actual native facility/calendar frames, contact sheets and 25 decoded samples (0,21,48,90,234,360,449,450,462,474,492,660,899,900,930,1050,1199,1200,1212,1224,1242,1380,1410,1481,1499). No obvious unintended regression in sampled states. Complete subjective playback remains owner review. No audio or new global compliance claim.
- Independent thumbnail rendered and inspected; shared facility caption removed, existing category and label preserved, 121px vertical clearances.

Reproduce:
```sh
PYTHONPATH=scripts python -m glyphwire_renderer.cli --story stories/gw-template-belgium-data-centre.json --source-commit 2b7bd6e509d1cd4b513dae6e7d1d37bd44877e61 --out out/belgium-r4/GW-Template-Belgium-Data-Centre-R4.mp4 --workers 4
PYTHONPATH=scripts python scripts/audit_belgium_metadata_revision.py --current out/belgium-r4/lossless --reference path/to/R3/lossless --manifest path/to/R3/regression-all.json --out out/belgium-r4/regression-all.json
```
No merge or publication.

## Owner approval (2026-12-02 IST)

Owner approved the delivered Belgium R4 silent visual video. Exact approved source and video hash are recorded above and in content/templates.json. Approval covers the reviewed visuals/motion, not narration, acoustic alignment, music rights, editorial re-verification, publication or other templates. The timed-out composition test remains unresolved. No rendering changes, merge or publication.
