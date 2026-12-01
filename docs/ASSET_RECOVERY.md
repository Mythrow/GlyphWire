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
