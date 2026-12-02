# Synchronized template AV-V1 review

Source commit `44b346deae2e86df6cfc74edbd496558f48cf87a`; both exact approved V1 narration handoff mixes match production/template-audio-v1.json. All 22 renderer files and hero sampling matched Git blobs, story blobs aa8e0e6 and 405134d, brand/motion/audio/asset metadata matched; 25 pinned assets, 11 Python dependency pins verified. Retimed layouts and 2,525 timeline indices passed; comparison to original story configs removing timing fields confirmed exact remaining fields. Belgium map camera duration shortened as previously committed; no visual redesign. The frame-generation batch wrapper invoked the unchanged committed CLI init/worker functions, no earlier MP4 or frame input. All 2,525 RGB PNGs individually checked for native size, unique hashes and exact progress-bar width. Used unchanged CLI encode once per full source sequence with verified mixed WAV input. Complete decode, frame count, 60fps, 1080×1920, High profile BT.709 limited metadata, AAC stereo 48kHz and all-frame PSNR verified. Audio decoded to float PCM; compared against supplied mixed WAV, allowed AAC padding at end (32/320 samples Tariffs/Belgium). Correlations >0.99996, signal-to-error ratio 42.70/41.33dB; five half-second windows per video showed zero estimated lag (8-sample step), decoded peaks -1.50/-3.17dBFS. Not an independent full subjective listening test. 

Visually reviewed all three encoded sample sheets per video (29 Tariffs, 30 Belgium), native source sheets covering entrances, holds, exits and scene boundaries; no obvious unintended overlap or clipping in sampled states. Earlier timed-out Belgium full-composition test rerun from exact Git blob 5857f62, all 5 Belgium tests passed (54.850s); exact module-contract blob e43bbfd, all 3 passed (8.301s). No other test suite claimed. Full subjective AV playback approval remains pending. Music rights unresolved; no looping needed; both are non-publishable templates. No merge.

## Reproduce
Restore exact private mixes and assets per production/template-audio-v1.json and ASSET_RECOVERY.md. From repository root:
```sh
PYTHONPATH=scripts python -m glyphwire_renderer.cli --story stories/gw-template-tariffs-audio-v1.json --source-commit 44b346deae2e86df6cfc74edbd496558f48cf87a --out out/tariffs/GW-Template-Tariffs-AV-V1.mp4 --audio /path/to/tariffs/mix.wav --audio-sha256 30fa2d4cb6e9f401cdb26f69472eb4d69bf391be4411a0c13e4329cd54b3ab76 --workers 4
PYTHONPATH=scripts python -m glyphwire_renderer.cli --story stories/gw-template-belgium-data-centre-audio-v1.json --source-commit 44b346deae2e86df6cfc74edbd496558f48cf87a --out out/belgium/GW-Template-Belgium-Data-Centre-AV-V1.mp4 --audio /path/to/belgium/mix.wav --audio-sha256 b677e6b4accee603fb30f8cddd5d4a12dce30191fea34a326cd48a15a0b9ee2c --workers 4
PYTHONPATH=scripts python scripts/test_module_contract.py -v
PYTHONPATH=scripts python scripts/test_belgium_modules.py -v
```
Private binaries remain outside Git. Exact output and evidence hashes, sample indices and numerical results: production/template-av-v1.json.

## Owner visual feedback and header check (2026-12-02 IST)

Owner reported both AV-V1 videos look good and asked about header-category typography (2026-12-02 IST). Header QA: canonical header role Oxanium 500/32px normal; renderer uses header role with no size override, x96 and optical centre y156, normal theme ink and canonical glyph entrance. Current local tokens, font manifest, renderer, typography and Oxanium-Medium.ttf matched committed Git blobs; font OS/2 weight 500. Both exact AV-V1 MP4 SHA-256 hashes matched manifest; inspected decoded header crops at 3s (TRADE and TECHNOLOGY), consistent with approved style. Distinguish central topic role Oxanium 600/36px. No design correction required. Record positive visual review only; separate subjective mix approval and music rights not inferred.

## Final design approval with header colour correction (2026-12-02 IST)

Owner approved both template designs with Signal Lime dark-theme category and Ink light-theme category. AV-V1 files remain the original neutral-header review exports; canonical shared renderer now implements the approved correction. No new full video encode or audio-mix approval inferred. Publication rights remain unresolved.
