# Reusable Python renderer — R11 extraction candidate

Owner authorized implementation 2026-12-01. Extracted actual approved R11 geometry and text/logo/background source into a per-story Renderer instance with explicit timeline, registry and independent text/graphic layers. Historical scripts and original brand tokens remain untouched. Canonical new-renderer motion configuration: config/motion-r11.json (frame values, 60fps). The reference story is stories/python-technical-demo-r11.json; its schemaVersion 1 has ordered beats with theme/background/text cues, keyed non-overlapping hero tracks, optional chrome-only theme wipes, headline and duration. All content/times are editable; unsupported hero names and invalid overlaps fail closed. No arbitrary imports or eval from story JSON. Current hero registry: circuit and calendar. Future map, numerical chart, photography, weather and independent thumbnail modules require source-specific implementation and qualification; no placeholders presented as finished modules. Audio support accepts an already verified mixed PCM WAV of matching duration and hash, not narration generation or mixing.

Run from repository root after verifying requirements-python.txt, native libs and authorized assets:
```sh
PYTHONPATH=scripts python -m glyphwire_renderer.cli --story stories/python-technical-demo-r11.json --source-commit "$(git rev-parse HEAD)" --out out/qualification/reference.mp4
python scripts/qualify_renderer.py --out out/qualification/r11-exact-rgb.json
```
Use a fresh output directory, or --frame 480 and PNG output for a source-rendered frame. Retain the reference R11 source, not old exported media, for regression. Full native-frame RGB identity is required for the reference story. Source/encoded visual review and codec QA remain mandatory; inspect actual output and record coverage. No story migration, publication or CI repair implied. Initial source committed for verification; qualification status belongs in PROJECT_STATUS.md.
