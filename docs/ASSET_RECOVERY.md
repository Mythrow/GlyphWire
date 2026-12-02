# Offline asset recovery

Owner approved permanent asset recovery on 2026-12-01. GitHub remains authoritative for production source and approved assets. An offline backup is a verified copy, never a second design authority. Recover the latest active source commit separately; assets alone are not a full renderer checkout.

## Manifest and recovery order

`assets/asset-manifest.json` version 2026-12-01-r1 pins 25 files (2,873,520 bytes), split into core (22), geography (2) and audio (1). All entries use exact size and Git blob identity from the committed tree; all five fonts and the original bed additionally have SHA-256 values from recorded prior byte verification. The pinned upstream font URLs come from brand/fonts.json. The jsDelivr URLs are alternate transport candidates for public non-audio assets, not a guaranteed available mirror. Local EU artwork and derived geography must match our exact committed bytes; never replace them with upstream approximations. No external audio mirror or redistribution is authorized; the audio rights gate remains open. Keep audio only in authorized private storage.

At the start of production:
1. Read the latest active branch and manifest. Verify existing local assets.
2. Recover exact missing files via the GitHub connector or a working checkout if available. A connector returning base64 does not establish local binary availability.
3. Locate the versioned verified private archive in Project Files or personal Library and materialize it to the runtime. Verify against the current GitHub manifest. Never assume a previous runtime persists.
4. If network access is available, allow the pinned HTTPS URLs (repository raw, alternate CDN, and original font repositories). The recovery script rejects nonmatching bytes. Do not download at frame-render time.
5. Stop and report remaining missing assets if all available paths fail; do not silently substitute. Do not overwrite conflicting local files; inspect and isolate them first.

## Commands

From a complete checkout, use the Python standard-library recovery utility:

```sh
python scripts/recover_assets.py verify --groups core
python scripts/recover_assets.py pack --groups core,geography --archive /private/GlyphWire-Assets-2026-12-01-r1.zip
python scripts/recover_assets.py recover --groups core,geography --archive /private/GlyphWire-Assets-2026-12-01-r1.zip
python scripts/recover_assets.py recover --groups core --network
python scripts/test_recover_assets.py -v
```

If authorized to retain the original bed privately, create a separate archive with `--groups audio`; this does not clear publication rights. Verify an offline restoration in an empty directory before calling any archive qualified; retain archive hash and manifest version. Record its actual persistent location/file identity in PROJECT_STATUS.md. Keep previous versions when approved asset bytes change. A manifest update requires an explicit new version and hashes tied to an authoritative source commit. For a standalone bootstrap, use `--root` and `--manifest` with the matching current manifest. The script does not itself access the ChatGPT Library or Project Files; those are materialized by the available file tools.

Recovery is not rendering QA. Native runtime dependencies, exact font identity, 900-frame R11 regression, actual module renders and audio gates remain mandatory. See PRODUCTION.md and verification/2026-11-30-python-preflight.md.

## Actual verification (2026-12-01)

Eight offline unit tests passed using synthetic assets: round-trip ZIP restore and idempotence, missing asset rejection, corrupt input rejection with no partial archive, conflicting local file refusal, manifest mismatch, unsafe path rejection, unexpected archive member rejection, group validation. Local tested script Git blobs e42facbe807a54ac1c2edb2484346c7180274962 and 54bc73285de3b16cc4410174ac8e6204522f1e2f match the committed script/test. No production asset round-trip or network fallback download has been verified. Direct GitHub checkout and DNS lookups for raw, API, codeload, jsDelivr and Google Fonts were unavailable in this runtime. GitHub connector is working. Project/Library searches did not return the prior source bundle. **Actual persistent production asset archive is pending**: no claim that a ZIP of genuine production assets has been built or stored. Keep this distinction until verified. No renderer, design, audio mix, CI or publication changes.

## Persistent recovery bootstrap

Personal Library `/GlyphWire/GlyphWire-Recovery-Bootstrap-2026-12-01-r1.zip` (library ID `libfile_87b7e84be65081918aa02cc021e1216f`). Contains README, exact committed manifest, recovery CLI and tests only; no production asset bytes. Uploaded and rematerialized via Library; byte-for-byte comparison passed, ZIP CRC checks passed, size 6304 bytes, SHA-256 `2141530d062b9d47c672c9bf8495cc8d981555f89ec759927d6c810c424500ff`. This establishes persistent bootstrap availability and a working Library-to-runtime route, not production asset availability. Retrieve by name or ID on future sessions; actual asset ZIP remains pending.

## Verified production asset backup — 2026-12-01

Owner supplied GitHub source ZIP bearing commit d77b4d2fabc35d893f1053265489348be654669b (146 files; ZIP CRC passed). The archive manifest's Git blob 07f22a1fe0da6bbc22a535f75d5cded93a79af50 matches the authoritative GitHub tree. All 25 manifest entries passed exact size, Git blob and recorded SHA-256 checks. Created both archives with the committed recovery CLI; restored all 25 assets to an empty directory, then uploaded archives to the private personal Library /GlyphWire and rematerialized them. Both recovered ZIPs matched the originals byte-for-byte; all 25 restored assets verified again in a fresh directory. The earlier pending archive status is superseded.

| Library file | Library ID | SHA-256 |
| --- | --- | --- |
| GlyphWire-Assets-2026-12-01-r1.zip (24 core/geography files, 626841 bytes) | libfile_3ea5c2a1dc6081918538470127b53051 | ca690a976a7aeee200a59f94c9b18bbe037f99d8a942f7119982a38b61d73c6c |
| GlyphWire-Private-Audio-2026-12-01-r1.zip (1 audio file, 1266807 bytes) | libfile_d07845e498988191bc2686e9fadc7111 | 58f5449e3de63b09982bb9a773af0c15372e9ef07c82fcca54e022aba426c0 |
| GlyphWire-Source-Snapshot-d77b4d2.zip (2151404 bytes) | libfile_303c85e2c5d48191b3c1d73c0a27addf | b2f5399916b39bb14b544e20738066c061abd2faf83c1337f40ca9b0559528b1 |

The source snapshot was rematerialized and compared byte-for-byte. An initial Library alias GlyphWire-Source-d77b4d2.zip could not be materialized; use the verified Source-Snapshot filename above instead. The snapshot is a recovery base, not the latest GitHub authority; reconcile subsequent commits and validate current manifest before rendering. Do not duplicate or publicly redistribute private audio. The music publication rights/loop endpoint remain unresolved.

Reproduction: `python scripts/recover_assets.py pack --groups core,geography --archive <visual-zip>`; separately pack audio with `--groups audio`. Then `python scripts/recover_assets.py recover --root <empty-dir> --manifest assets/asset-manifest.json --groups core,geography,audio --archive <visual-zip> --archive <audio-zip>`. No new external mirror or network access was required for verified Library recovery. Runtime dependency and renderer checks are recorded in verification/unified-asset-restore.md.

## Current renderer source overlay — 07574f0

The verified d77b4d2 source ZIP is an older recovery base. To avoid manual transfer of changed Python source from the GitHub connector, a private **source-only** overlay is stored at `/GlyphWire/GlyphWire-Renderer-Source-07574f0.zip`, Library ID `libfile_b761d07d33dc8191b6d44664675b5795`, 45,720 bytes, SHA-256 `e7b3a72a0a4a7460c49cd8c582eca2259f16c8eb2d7105daf197d7c5dd526c39`. Contains all 20 renderer Python files plus hero_sampling.py, two applicable tests and two story fixtures (25 exact Git-blob-matched source files), and renderer-overlay-manifest.json. No assets, fonts, audio or generated visuals. ZIP CRC and empty-directory restore verified, then Library upload and byte-identical rematerialization verified. On future sessions retrieve the older complete source snapshot and overlay; check the overlay SHA-256 and every listed file's Git blob/SHA-256, compare paths and blob identities to the current active branch tree, and apply only verified matching files to a clean recovery checkout. Recover changed/missing source and current docs/tests from GitHub before using it; do not infer this overlay is the complete latest repo or a replacement for GitHub. Use the unchanged asset archives separately. Regression evidence is documented in verification/unified-numerical-modules.md.

## Archival photographic review asset (2bdd61b)

The exact 1000×872 `hubble_deep_field.jpg` distributed with scikit-image 0.26.0 is a separately pinned editorial review asset (not a dependency added to the renderer). Restore as `assets/editorial/hubble-xdf-skimage-026.jpg` from `/GlyphWire/Hubble-XDF-skimage-0.26.0.jpg`, Library ID `libfile_4ee7ccc3e024819191badd38a17844d9`, file ID `file_00000000c38481fa93e771c76f8286f7`, 527,940 bytes, SHA-256 `3a19c5dd8a927a9334bb1229a6d63711b1c0c767fb27e2286e7c84a3e2c2f5f4`. Verified exact upload and rematerialization by byte comparison. Alternatively recover the identical packaged data file from the documented installed scikit-image version; check SHA-256 before use. See `assets/editorial/hubble-xdf-review-provenance.json` for full attribution/rights/source. Do not substitute a different size, edit or full-resolution source asset against this hash. Core asset manifest remains unchanged, all 25 files verified. The intended NASA portrait original could not be retrieved; this archival sky image is an explicitly separate review fixture, not a claimed portrait. No new network requirement at render time.

## Renderer and template source overlay — 27529cb

Private Library `/GlyphWire/GlyphWire-Renderer-Source-27529cb.zip`, Library ID `libfile_500bd4fd1da88191bfbe7a675d6293d1`, file ID `file_000000004b1482088fff17c384e34877`, 55,075 bytes, SHA-256 `5e6c9b7412b0bd4851ec778d4d6dd0c2033f6a4ac0c466fd8b4a11d140849d75`. Includes 31 Git-blob-matched source files (all 22 renderer Python modules plus hero_sampling.py, two template validation/render scripts, both story and thumbnail JSONs, both registry JSONs), and an internal manifest of SHA-256, Git blob and byte lengths. No fonts/assets/audio/generated media. ZIP integrity, every stored file SHA-256, upload and byte-identical Library rematerialization verified. Use with original verified source snapshot and authorized assets; reconcile current branch changes (including later template registry status updates) before execution. GitHub remains authoritative. QA JSON `/GlyphWire/GlyphWire-Template-Reconstruction-27529cb.json`, Library ID `libfile_ab89bb040ea88191aec40dbcba5b7795`, file ID `file_0000000084cc8208b0ddcb4997424ac8`, 8,650 bytes SHA-256 `dbfaf9c700b5f54f436fd2e062bf355b90e8d3add640957e524e70613e3277eb`, upload and byte-identical restore verified.


## Template AV source and mix recovery — 029efc6 (2026-12-02)

Fresh-session recovery succeeded despite unavailable direct GitHub DNS/checkout and missing previous runtime files. The original verified d77b4d2 source snapshot, core/geography asset ZIP, private bed ZIP and 27529cb renderer overlay were rematerialized; their ZIP SHA-256 values matched the recorded backups. Reconciled the renderer and configuration files against the current GitHub tree, preserving exact Git blobs. All 25 current pinned assets and all 11 installed Python dependency pins verified. Both original owner-approved narration ZIPs were recovered from their root Library copies (the project-folder aliases did not materialize). Archive and payload checksums, canonical scripts, aligned word binding, assembled voice and speech-interval hashes matched production/template-audio-v1.json; recreated both exact mixes from the pinned original bed with the committed no-loop gain/fade method. Reconstructed both retimed story configs and verified their exact Git blobs and SHA-256. No narration, motion, timing or design changes.

| Private Library recovery file | Library ID | SHA-256 |
| --- | --- | --- |
| GlyphWire-Renderer-Source-029efc6.zip (40 source/config/test files; 69,456 bytes) | libfile_e4bffb9af95481919f36332e84eb2e0b | 9932328c83a4a3ec8ba350502ee97e016eee3bdee0d296ea69c1b587dd3c3672 |
| GlyphWire-Template-AV-V1-Verified-Mixes.zip (both exact original 48 kHz stereo PCM16 mixes; 7,123,527 bytes) | libfile_c0d46d81c0608191b70b8f6feaa272c5 | c609cbe5f4bded05b111a48ae731f63b35d0faa1376691c97246fa589597d474 |

Both archives reside in /GlyphWire, passed ZIP integrity checks, were uploaded and rematerialized via their Library IDs, and matched the original archives byte-for-byte. The source-only overlay includes an internal file hash manifest, no fonts or private audio. Restore over a clean verified d77b4d2 snapshot, reconcile with the latest authoritative GitHub commit and current manifest, and verify all files before use. The separate private mix archive contains tariffs/mix.wav (SHA-256 30fa2d4cb6e9f401cdb26f69472eb4d69bf391be4411a0c13e4329cd54b3ab76) and belgium-data-centre/mix.wav (SHA-256 b677e6b4accee603fb30f8cddd5d4a12dce30191fea34a326cd48a15a0b9ee2c). These are the unchanged AV-V1 mix inputs for the header-colour revision. Do not redistribute or commit private audio to Git. This recovery checkpoint is not a video render, playback or publication approval; music rights remain unresolved.
