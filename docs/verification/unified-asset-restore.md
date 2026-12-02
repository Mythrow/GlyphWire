# Unified asset restoration and renderer regression checkpoint

2026-12-01; tested source archive d77b4d2fabc35d893f1053265489348be654669b. See ../ASSET_RECOVERY.md for persistent asset and source backup identities. No prior MP4 or extracted raster used as input.

- Source ZIP CRC passed; 146 files; manifest Git blob matched GitHub. Verified 25/25 assets; both production backups created, persisted in personal Library and restored byte-identically; fresh empty-directory asset restoration verified all 25. Source snapshot rematerialized byte-identically. The first source alias was not materializable; use the verified Source-Snapshot archive.
- CPython 3.13.5; all 11 package versions in requirements-python.txt matched. Pillow FreeType 2.14.3, RAQM 0.10.5, HarfBuzz 14.2.1, FriBidi 1.0.16; native Cairo 1.18.4; FFmpeg 7.1.5. Authentic font identity preflight and glyph coverage in real Renderer initialization passed.
- `python scripts/test_recover_assets.py -v`: 8/8 passed.
- `python scripts/test_layout_guard.py -v`: 9/9 passed.
- `PYTHONPATH=scripts python scripts/test_renderer_integration.py -v`: 3/3 passed, including actual full-frame composition of both flag modules at 10 selected frames, reference layout gate and collision rejection. This checks protected regions and determinism, not visual approval.
- `PYTHONPATH=scripts python scripts/test_reusable_renderer.py -v`: 4/4 passed.
- `PYTHONPATH=scripts python scripts/test_module_contract.py -v`: 3/3 passed.
- Full `python scripts/qualify_renderer.py --out /mnt/data/gw-r11-qualification.json --workers 4` exceeded the 200-second execution limit; no full 900-frame result was produced. Do not count this run as passed. Follow-up direct comparison of reusable Renderer.frame(f) against render_video_r11.render_frame(f), with Pillow ImageChops.difference, passed exact RGB equality for 38 selected frames: 0,20,54,156,234,300,480,635,636,653, every wipe frame 654–677 inclusive,678,720,882,899. Total 13.96 s. All 24 wipe frames matched. Selected-frame evidence JSON SHA-256 26dd452657f9292ceba120531c1f132d37d57112e461ed901c2784dc85dc7e9f. This is partial regression coverage, not a full pass.
- Next: complete all-frame R11 regression (use bounded resumable ranges with complete index coverage and source-identity binding if necessary), adaptive text, remaining source modules, visual review, template rebuilding and timing. No new MP4, thumbnail, audio mix, publication or merge. No visual certification claimed from numerical comparisons alone.
