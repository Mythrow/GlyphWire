# R11 motion-only recovery candidate

R10 rejected. Reuse exact committed R8/R9 composition and original assets. R11 wrapper changes entrance to 12 frames (200ms) and retains 1.8-frame (30ms) stagger. Original G stroke/dot entry is unchanged; three original SVG arcs draw in sequence during frames 18–53, 12 frames each. After entrance, a 90-frame (1.5s) outward travelling opacity emphasis with 18-frame ramp, no geometry or colour changes. This is a proposed logo motion, not yet approved. All other layout, story, background, 4× hero sampling, wipe and exits unchanged. No prior exported inputs. Original source files remain untouched. Reproduce with pinned original dependencies and assets:

```sh
python scripts/render_video_r11.py --source-commit "$(git rev-parse HEAD)" --out out/r11/GlyphWire-Python-Technical-Demo-R11.mp4
```

Fresh source comparisons for every frame outside logo and protected regions; settled/wipe checks, full decode and PSNR. Actual rendering and visual QA pending. Do not deliver an unverified substitute.
