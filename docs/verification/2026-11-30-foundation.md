# Local engineering verification — 2026-11-30

Scope: the owner authorized documentation consolidation, native foundation, automated QA and audio mixer changes. GitHub Actions repair and Belgium rebuild/final creative approvals are deferred.

Tested exact Git-blob-matched copies:
- src/news/model.ts: 6be5a30e29782dff6dcf7b065748a65eac14a251
- scripts/native.test.mjs: 1f1f3bba26c752261eaa8bc5c2506281e9351e93
- stories/design-proof.json: 71fa23cb6970be8903b5c714a38d6f6666c2f91e
- scripts/mix_audio.py: c88c0fe9b215840d10e908c29b499417b0f1df0b
- scripts/test_mix_audio.py: 58a8ba7330649e85dd1e12ffb269c051996985bf

Node 22.16.0: 3 native model tests passed after correcting reverse stagger. All 1,440 planned frame states checked. Standalone strict ES2019 TypeScript model check passed. Local palette fixture used exact approved palette values, not full repository checkout.
Python 3.13.5: 3 mixer tests passed. FFmpeg 7.1.5 synthetic integration: 440 Hz bed, 880 Hz voice, 48 kHz stereo, 15 s with speech intervals 2–5 and 9–12 s, synthetic loop end 7.5 s; Fourier projection of 1 s stable windows measured bed -11.00 dB between speech and -14.00 dB during speech, voice +3.00 dB during speech. Peak 0.1592 linear, output 15.0 s. Synthetic tracks only; no actual music/narration rights or loop approval inferred.

Full native Remotion dependency installation/browser/render and repository-wide typecheck/validate were not run: isolated container could not resolve GitHub or install npm dependencies. The new render runner and browser-level checks are implemented but not end-to-end exercised. No CI claim or publication. Before production, render NativeShort design proof from a clean committed checkout and review output against the mandatory gates in PRODUCTION.md.
