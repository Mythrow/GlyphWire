# Browser-independent technical proof R2

Non-news, silent 12-second demonstration, not a publication or Belgium preview. Use the approved dependencies in requirements-python.txt and native library versions in docs/verification/2026-11-30-python-preflight.md. Python 3.13.5 Linux x86_64. Source assets are the repository's original brand/tokens.json, brand/fonts.json, brand/logo/glyphwire-mark-transparent.svg and public/fonts/ files; all original font Git blobs are pinned in brand/fonts.json. Original editable synthetic circuit/calendar vectors in the script. No outside assets, no previous exports, no browser, no network.

From a checkout of the source commit (with approved assets and installed dependencies):

```sh
python scripts/python_motion_demo.py --source-commit "$(git rev-parse HEAD)" --out out/python-technical-demo-r2.mp4
```

Run in a fresh output directory: creates 720 lossless PNGs, then a single silent H.264/BT.709 encode and all-frame PSNR/decode checks. Inspect actual native frames and decoded motion before review. Source-commit argument is a provenance label; caller must independently verify source and asset blobs against Git. Demo-specific choice: a deliberate cut between dark/light after the circuit exits, synthetic quotation clearly marked, no narration, no actual news/event or real speaker. No generic production renderer or migration claimed. Palette is unchanged; original lime text on Ivory may be low contrast and is a known review concern.

R2 corrects the R1 encoder metadata: the initial full render had BT.709 matrix but unspecified primaries and transfer in the H.264 VUI. Set filter metadata plus explicit x264 VUI parameters and assert all three tags. No graphic, text, timing, or palette change; regenerate directly from source, never from the R1 MP4.
