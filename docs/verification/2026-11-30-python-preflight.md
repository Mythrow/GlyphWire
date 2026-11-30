# Python rendering dependency preflight — 2026-11-30

Scope: owner-approved dependency verification only, against production branch commit c2e53cdf5f914ab37f66e93e72957fadff248902. This is not the production renderer qualification demonstration or a GW-002 preview. No previous video or extracted frames were inputs. No browser, npm, dependency downloads or installations were used.

## Observed runtime

Linux x86_64, kernel 6.18.57, glibc 2.41; CPython 3.13.5 (GCC 14.2.0). Five logical CPUs reported, approximately 30 GiB available on runtime filesystem at check. These are runtime observations, not guaranteed future resources.

- Exact observed Python package pins: [requirements-python.txt](../../requirements-python.txt), including CairoSVG's transitive requirements and fontTools used for verification.
- Pillow FreeType 2.14.3, Raqm 0.10.5, HarfBuzz 14.2.1, FriBidi 1.0.16, LittleCMS 2.19; all features reported available. cairocffi reports native Cairo 1.18.4.
- FFmpeg and FFprobe 7.1.5-0+deb13u1 (Debian), libx264 and AAC encoders listed and tested. Pillow uses its own FreeType integration; separate freetype-py 2.5.1 is installed but not required by this test.
- No additional renderer or optional Skia dependency adopted.

## Font and asset checks

Read the retained owner-uploaded glyphwire-offline-linux-x64-ab9d79f.tar.gz without extracting its repository or executing package scripts. Verified the Git blob SHA-1 of brand/fonts.json, brand/tokens.json and stories/gw-002-belgium-data-centre.json against the current GitHub revision. For each approved font, read the original file bytes, verify Git blob identity against brand/fonts.json, inspect fontTools OS/2 usWeightClass, head.macStyle italic flag and best cmap, load directly via Pillow ImageFont.truetype (BytesIO), check nonempty masks, measured advances and bounding boxes for the role-specific text. All passed. No fallback font used. 342 character positions (including spaces and repeats) across 21 role/label strings were checked: GW-002 headline at both sizes, category, topic, subtext, bottom, quote and attribution, example map labels and digits. This does not establish final layout bounds or every possible future glyph.

| Font | SHA-256 of tested bytes |
|---|---|
| Oxanium Medium | d0676de4894cd22591b4bb538dae5b8e06c44e0fb943300a7cff3945fe643689 |
| Oxanium SemiBold | e2d77ec4ee67b0152166adf5d6393360550a012c2066e0d4589053e14a733cdc |
| Space Grotesk SemiBold | 279a5d22b8ab377f41706af566610667db3941b069b50187b98af09ca3b08f91 |
| Montserrat Medium | dae47428bb041f9716604e0e07b5b0c8585b3bdd8183362f75c69fe7bb3cfaf4 |
| Montserrat Medium Italic | b544641c1fde7c5228a26ddade08870a9c1dc7426446828fc8aa8acab2521a45 |

## Graphics checks

CairoSVG rasterized the retained Signal G SVG at 120x120. A separate synthetic 256x256 SVG containing a closed quadratic path, linear gradient, fractional opacity and solid circle rasterized successfully. Repeat rasterization yielded identical PNG bytes; NumPy verified RGBA dimensions, multiple alpha values, >100 unique RGBA values, transparent corner and opaque center. Pillow alpha-composition over the canonical Ink token produced fully opaque pixels. PNG save/reload preserved every pixel exactly. These are functional component checks, not a visual approval or full animation test.

## Codec probe

Ran an internal synthetic codec test (not a story render or review deliverable):

```sh
ffmpeg -hide_banner -loglevel error -y -f lavfi -i 'testsrc2=size=1080x1920:rate=60:duration=1' -f lavfi -i 'sine=frequency=440:sample_rate=48000:duration=1' -c:v libx264 -profile:v high -preset fast -crf 14 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 192k -movflags +faststart -threads 4 -t 1 codec-test.mp4
ffmpeg -v error -xerror -i codec-test.mp4 -f null -
ffprobe -v error -count_frames -show_streams -show_format -of json codec-test.mp4
```

Observed 1080x1920, 60/1 fps, 60 decoded frames, 1.000000 s video/audio/container duration, H.264 High, yuv420p, BT.709 color space, TV range, AAC LC 48 kHz audio. Full decode exit 0. MP4 moov precedes mdat. Test file size 2,798,357 bytes; SHA-256 a5023d45eaf687131f9a6750a4ab68e543066fc53de190be36ba2fdcdfd90ac9. Synthetic tone and test pattern only; no audio mix, actual story animation, lossless sequence comparison or visual inspection certified.

## Offline recovery and next gate

Installed dependencies worked in this runtime without network retrieval. Future runtime must independently recheck versions, native libraries, actual font hashes, SVG/PNG processing and FFmpeg encode/decode. For a compatible network-enabled Linux x86_64 CPython 3.13 environment, the observed pins can be used to prepare a wheelhouse with `python -m pip download --only-binary=:all: -r requirements-python.txt -d wheelhouse`; preserve wheel SHA-256 hashes and provenance and install offline with `python -m pip install --no-index --find-links=wheelhouse -r requirements-python.txt`. Separately provide compatible system Cairo and FFmpeg/FFprobe and verify their versions. This recovery recipe has not been exercised and wheelhouse availability is not asserted. Original authorized assets are in GitHub; recover from matching committed blobs or the retained verified archive. Do not commit private/generated media or substitute fonts.

Dependency preflight passed for this runtime. The next milestone is the committed source-driven 1080x1920/60fps technical demonstration with actual typography/vector/gradient animation, transitions, frame-level checks, encoding comparison and visual inspection. No production renderer, story migration, repository-wide validation or GitHub Actions repair was performed in this step.
