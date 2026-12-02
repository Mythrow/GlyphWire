# Approved GlyphWire YouTube banner — R4

Owner approved 2026-12-01. Tagline: **The World in Motion**. Channel: [@GlyphWire](https://www.youtube.com/@GlyphWire). This is the approved editable master. Owner confirmed uploading the banner to YouTube on 2026-12-01; live channel appearance has not been independently verified.

- Source: ../../scripts/render_youtube_banner_r4.py (portable recovery of original local R4 source; identical render function, corrected device-review and safe-overlay helpers only).
- Original 2560×1440 RGB PNG: GlyphWire-YouTube-Banner-R4.png; 70,782 bytes; SHA-256 1ceb3e0029e74f959884eee6c59215bbd741fae178441b150364e79fa3e4f732.
- Original identity ink bounds [790,579,1761,839], within conservative all-device safe area [510,509,2050,931].
- Original approved logo assets: [Signal G](../logo/glyphwire-mark.svg), [transparent Signal G](../logo/glyphwire-mark-transparent.svg), [avatar](../logo/glyphwire-avatar.svg). All three already retained. No logo change.
- Canonical assets: ../tokens.json and ../fonts.json. Approved Space Grotesk 600 152px wordmark; Montserrat 500 36px tagline; original SVG at 270px before transparent-margin trim.
- Exact approved background and layout preserved. Original R2–R4 local previews preceded GitHub source retention; recovery does not retroactively establish source-first compliance. Earlier device-review boards stretched crop previews; corrected helper uses aspect-preserving illustrative crops. The upload artwork was never stretched.
- Original PNG remains available as the delivered review artifact outside Git; the editable master is retained here. The PNG itself is not checked into Git: the runtime cannot resolve GitHub, and the available connector has no local-file upload handoff. The committed master reproduces it byte-for-byte, as verified below.

Reproduce from repository root after restoring the pinned dependencies and original assets (Pillow 12.3.0, CairoSVG 2.8.2, Raqm 0.10.5 and original font files per manifest):

```sh
python scripts/render_youtube_banner_r4.py --out out/channel/GlyphWire-YouTube-Banner-R4.png
```

Compare the output SHA-256 to the approved original above; inspect all device crops. Keep R1 historical; no new banner or tagline changes without owner approval. No live device check or Short publication implied.

## Verified recovery and reproduction

After source commit 1c03a32e96b8101f8bd3ed54b7757601c213d2be, the local portable source blob matched GitHub exactly (05675f3932ab7886813a8d9e4f941b00db2f0bc4). Executed the committed reproduction command and compared the newly rendered PNG with the approved original using cmp: byte-for-byte identical; SHA-256 1ceb3e0029e74f959884eee6c59215bbd741fae178441b150364e79fa3e4f732. The corrected aspect-preserving TV/desktop/tablet/mobile review was inspected; all identity content is visible. Safe-area overlay corrected to show only the conservative valid rectangle. No change to the approved upload artwork. Device crops are simulations, not live platform screenshots.
