# GW-Templates — narration qualification handoff V1

Private technical qualification only. Belgium first; Tariffs remains a visual-review candidate. Neither template may be published or assigned GW-001. These are proposed exact narration scripts for listening review, not owner-approved recordings. Read [AUDIO_HANDOFF.md](../docs/AUDIO_HANDOFF.md) and [audio.json](../config/audio.json). Use branch `glyphwire/production-foundation`, latest head. No repository writes from Work.

## Canonical candidate scripts

- [Belgium R4](GW-Template-Belgium-Data-Centre-narration-v1.json): 4 scenes, approved silent visual template.
- [Tariffs R3](GW-Template-Tariffs-narration-v1.json): 4 scenes, educational hypothetical, full visual approval pending.

Generate exact text fields in scene order, not the metadata. Provisional frames are reference only: do not force audio into them or adjust speed. Preserve canonical spelling and punctuation; log separate pronunciation-only synthesis input and normalization if required. No new claims or ad libs.

## Work task

Use local Kokoro-82M af_jessica only, American English (a), speed 1.0. Do not reopen Qwen auditions. Produce one 24 kHz mono PCM16 WAV per scene, no music or SFX. Verify actual model/voice and runtime provenance. Pay special attention to Charleroi, the year and the hypothetical percentage. Natural news delivery, consistent identity, no clipping.

First return actual self-contained playable HTML listening previews, one per story, with real embedded WAVs, exact text, measured durations, scene players and continuous narration from the same files with documented pauses, seek and 0–100 volume; provide WAV fallback. Follow listening and independent offline ASR/QA requirements in AUDIO_HANDOFF.md. Request owner listening approval before finalizing; preserve approved audio bytes. Do not treat visual approval as audio approval.

After listening approval, return separate `GW-Template-Belgium-Data-Centre-narration.zip` and `GW-Template-Tariffs-narration.zip` packages with all required audio, genuine WhisperX alignment, script, durations, checksums, transcript QA, alignment log and QA notes. No invented word timings; alignment must bind to actual WAV SHA-256 and exact transcript. Report incomplete checks rather than fabricating passes. Keep audio outside Git.

## Return to regular production chat

Verify ZIP payload and hashes, exact wording, scene IDs, audio identity/format and measured alignments, then derive narration-led scene/cue offsets and explicit pauses. Preserve approved graphic and typography source; adjust only necessary timing in a new revision. Existing 24s/25s durations are provisional, not forced speech targets. Mix with authorized original 128 BPM bed per config/audio.json, subject to music rights and measured loop endpoint, with +3 dB voice / -11 dB bed / -14 dB under speech. No release until rights, facts and QA are resolved. New native full renders and owner audio/video review required. No scheduling or publication.

## Received approved handoff (2026-12-02 IST)

Both V1 narration recordings owner-approved and received. See [template-audio-v1.json](template-audio-v1.json) for exact ZIP, mix and timing hashes and [integration evidence](../docs/verification/template-audio-integration-v1.md) for scope. No new generation or alignment required for these exact WAV bytes. Private mix candidates and narration-led editable stories prepared; mix listening and native AV rendering/QA remain pending.
