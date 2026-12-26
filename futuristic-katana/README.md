# Futuristic Katana — Procedural Blender 5.3 & EEVEE Ray Tracing

A 100% procedural cyber-Japanese katana, luminous scabbard (*saya*), curved *katana-kake* display stand, and enclosed 360-degree Japanese studio room built entirely from code in **Blender 5.3.1 (`bpy`)** and rendered with **EEVEE Screen-Space Ray Tracing** + **AgX Punchy** color management.

## Highlights

- **Zero External Assets**: Every mesh (`215,006` evaluated triangles across `441` objects) and all `37` lossless PBR texture maps (Damascus forged steel, crimson filament masks, pierced *sukashi* guard, pebbled *samegawa*, woven *ito* wrap, braided *sageo* cord, gold wave reliefs, basalt stone, plaster, and timber) are procedurally authored in Python (`scripts/`).
- **Self-Contained Master File**: `asset.blend` packs all `37` textures internally, baked `Probe_Room_Volume` + reflection spheres, locked `Hero_Camera`, and `Katana_Compositor` selective Fog Glow.
- **4K Border-Tiled Rendering**: Includes `04_render_hero_4k.py` + `04b_stitch_4k.py` to render seamless `3840 × 2160` 16-bit stills even on 2 GB VRAM integrated GPUs, plus `05_render_showcase.py` for the 360-degree look-around turntable.

## Contents

- `asset.blend` — Self-contained Blender 5.3.1 scene (EEVEE active, 37 packed textures)
- `scripts/` — Full procedural texture synthesis, scene sculpting, probe baking, 4K tile rendering, and QA scripts
- `renders/` — 1440p hero render, macro close-ups (blade, pierced guard, scabbard capsules), emission-off material check, and 8-view orbit contact sheet
- `qa.md` & `metrics.json` — Measured triangle/object/VRAM budgets and full verification matrix
