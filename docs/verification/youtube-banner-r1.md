# YouTube channel banner R1

Owner confirmed @GlyphWire and applied original Signal G profile picture on 2026-12-01. Banner is a proposed design, not an approved/uploaded banner. Original mark and verified Space Grotesk 600 and Montserrat 500; exact brand palette; landscape editorial ribbons. Proposed tagline “News in Motion” is not an approval. YouTube help https://support.google.com/youtube/answer/10456525 specifies 2560×1440 recommended, 2048×1152 minimum and 1235×338 safe text/logo area at minimum size; scaled conservative centered 1540×422 safe rectangle, x510–2050, y509–931. Keep essential identity inside with additional breathing room. Max 6 MB. TV full canvas; narrow and wide centered strips illustrative crop checks, not actual device screenshots. No AI image or raster-derived source.

Reproduce after restoring approved dependencies and original authorized assets:
```sh
python scripts/render_youtube_banner.py --out out/channel/GlyphWire-YouTube-Banner-R1.png
``

Source committed before rendering; actual visual and file QA pending.

## Actual render and crop QA

Rendered from committed source 89b9e549a8a984d9df2f1bbc3e0c695c84653a0e; script blob ef8826511d868de8bf299e56a9e07809f380e564 verified locally. Original brand tokens, font manifest, logo and both font blobs matched GitHub; no synthetic fonts. Pillow 12.3.0, CairoSVG 2.8.2, Raqm 0.10.5. Upload PNG: GlyphWire-YouTube-Banner-R1.png, 2560×1440 RGB, 73,651 bytes, SHA-256 10f3b13259df66ca178fff21fd659e22e88f3a6c08448ea9d8cbd86ef795ea32. Identity ink bounds [747,615,1805,824] entirely inside conservative safe rectangle [510,509,2050,931], with 237px left, 245px right, 106px top and 107px bottom clearance. PNG reopened successfully. Full artwork and separate crop board visually inspected: full TV canvas, centered 2560×422 wide strip, illustrative 1856×422 intermediate strip and 1540×422 mobile safe strip; no clipping of identity. Device simulations are not live YouTube device screenshots. Generated PNGs outside Git; no upload, final design/tagline approval, or merge implied. Owner review pending.
