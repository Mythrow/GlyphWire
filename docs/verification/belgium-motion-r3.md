# Belgium motion correction R3 — full silent review

Owner identified continuous foreground motion, place-label entrance, facility detail/entrance and calendar entrance regressions in R2. Corrective source committed at d18c24e43c281c99c57b048384e82c972cb5e02c. The full R3 video was rendered directly from that committed renderer and unchanged story (no prior exported media input). Production and visual docs strengthened at 23517a28def74f9d056d8ab15ffa9a2dadbefbdd. The audit script is committed there; Belgium test expectations updated at 8f6791fe432728bdb3eeac3ddaf3ebb1711e9494 to require foreground motion while protecting stable equipment, not to remove tests.

## Executed checks
- 25/25 pinned assets and 11/11 Python dependency pins verified. All 22 renderer Python modules and hero sampling source matched Git blobs. Story SHA-256 c8ea8b51c7e42d8af9a99ed8d8cac9864e21ae7e72285e83ad1ef2028a4524f4.
- All 1,500 native RGB lossless PNGs generated in this run. One H.264 High CRF14 BT.709 limited-range encode; FFmpeg full decode and ffprobe 1080×1920, 60/1 FPS, 1,500 frames, duration 25.000000, video-only. Minimum all-frame PSNR 51.81 dB. MP4 SHA-256 bc3901bfa0034294f94cc9300a65e5cc5300f2adc872e629ea62df488bea3ea6; 2,964,187 bytes.
- All 1,500 PNG pairs compared against prior R2 lossless source PNGs as QA references only; 1,450 differing frames, differences confined to revised hero bounds, 50 identical frames. Native RGB dimensions, 1,500 distinct PNG hashes and exact progress width passed. Audit executed in consecutive batches with scripts/audit_belgium_motion_revision.py.
- scripts/test_belgium_modules.py: five tests passed, including deterministic independent layer movement, unchanged interior equipment across response boundary, correct month-only calendar data, geography identity/projection, 14 full-composition control comparisons. Earlier 451 camera-label checks and isolated hold-motion checks documented in preceding review.
- Visually inspected map/facility/calendar source contact sheets and 30 decoded frames: 0,21,48,60,84,234,300,330,431,449,450,462,474,492,660,690,899,900,1050,1181,1199,1206,1212,1224,1242,1260,1380,1410,1481,1499. Character reveals, staged assembly, retained facility across beats and calendar cell reveal seen; no obvious unintended clipping/overlap in samples. Isolated hold-motion tests establish actual foreground movement, not subjective quality throughout playback. Continuous owner playback review remains necessary.
- Known remaining limitation: illustrative facility provenance caption is still uniform-opacity, not per-character. No new universal compliance claim for all modules, light-theme qualification, thumbnail revision, audio, or publication approval.

## Reproduce
```sh
PYTHONPATH=scripts python -m glyphwire_renderer.cli --story stories/gw-template-belgium-data-centre.json --source-commit d18c24e43c281c99c57b048384e82c972cb5e02c --out out/belgium/GW-Template-Belgium-Data-Centre-R3.mp4 --workers 4
PYTHONPATH=scripts python scripts/test_belgium_modules.py -v
# Previous R2 lossless directory is a QA reference only.
PYTHONPATH=scripts python scripts/audit_belgium_motion_revision.py --current out/belgium/lossless --reference path/to/R2/lossless --out out/belgium/regression.json
```

No merge or publication. Await owner motion review before audio qualification.
