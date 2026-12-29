# 3D Creative Lab

Procedural 3D short films, Slang GPU path tracing, Blender 5.3 EEVEE ray-traced lookdev, custom GLSL shaders, and real-time Three.js WebGL2 worlds built by **Fahrezi Baihaki Mahifa**.

Live Portfolio Showcase: [fahrezi-portfolio-3d.vercel.app](https://fahrezi-portfolio-3d.vercel.app/)

---

## Featured Portfolio Works

| # | Project | Pipeline | Highlights | Preview |
| :--- | :--- | :--- | :--- | :--- |
| **01** | [`city-after-dark/`](./city-after-dark/) | Python + Slang Hardware RT (`slangpy`) + Intel OIDN | Nine-shot procedural night-to-morning 3D metropolis film built from code with zero imported meshes, RIS local lighting, wet-asphalt rain ripples, and GPU filmic grading | [`city-after-dark.mp4`](./previews/city-after-dark.mp4) |
| **02** | [`mechanical-evolution/`](./mechanical-evolution/) | Python + Slang GPU Path Tracing + Intel OIDN + Manifold3D | 77-shot procedural desert automaton epic charting evolution across sand treads, articulated jet wings, reef dives, and a giant colossus facing an ocean wave, paired with a beat-locked Python score | [`mechanical-evolution.mp4`](./previews/mechanical-evolution.mp4) |
| **03** | [`yield-open/`](./yield-open/) | Blender Cycles + PyBullet + Python + Slang + OpenTimelineIO | 11-chapter industrial destruction film choreographing glass shards, 6 material studies, 42 snapping aramid cords, and a 240-piece PyBullet flywheel collapse with 404 sound events and 77 GLB models | [`yield-under-load.mp4`](./previews/yield-under-load.mp4) |
| **04** | [`futuristic-katana/`](./futuristic-katana/) | Blender 5.3.1 (`bpy`) + EEVEE Ray Tracing + AgX | 100% procedural cyber-Japanese katana, scabbard, stand & enclosed studio (215K evaluated triangles, 37 packed procedural PBR maps, pierced sukashi tsuba, 4K tiled render & 360° orbit) | [`futuristic-katana.mp4`](./previews/futuristic-katana.mp4) |
| **05** | [`first-light/`](./first-light/) | Three.js WebGL2 + GLSL + UnrealBloom + Python DSP | Deterministic 40-second 60 FPS orbital shipyard starship assembly & sunrise launch short film synced across 32 cues with a synthesized 48 kHz theatrical score | [`first-light.mp4`](./previews/first-light.mp4) |

---

## Additional Lab Archives

| # | Project | Pipeline | Highlights | Preview |
| :--- | :--- | :--- | :--- | :--- |
| **06** | [`cherry-blossom-city/`](./cherry-blossom-city/) | Blender 5.3 (`bpy`) + Three.js WebGL2 + Vite | 360-degree floating Japanese sakura metropolis with 16 procedurally sculpted GLB landmarks, custom sky/water/petal GLSL shaders, Day/Sunset/Night lighting, and 9 teleport zones | [`cherry-blossom-city.mp4`](./previews/cherry-blossom-city.mp4) |
| **07** | [`thinkpad-driftwood-3d/`](./thinkpad-driftwood-3d/) | Blender 5.3 + Hunyuan3D-2mv + Three.js + Draco | Matte dry-cedar driftwood and ThinkPad X9 studio sculpture with 2K procedural bark/moss PBR maps, custom Fresnel/SSS/planar-water shaders, and 72 FPS adaptive Retina rendering | [`thinkpad-driftwood-3d.mp4`](./previews/thinkpad-driftwood-3d.mp4) |

---

## Quick Start

Each project is self-contained inside its subfolder:

### 1. City After Dark (Python + Slang GPU RT)
```bash
cd city-after-dark
pip install -r requirements.txt
python render_film.py --still S05:1.5
```

### 2. Futuristic Katana (Blender 5.3 EEVEE)
```bash
# Open the self-contained master scene with all 37 packed PBR textures:
blender futuristic-katana/asset.blend

# Or rebuild procedurally from scratch via scripts/:
cd futuristic-katana/scripts
python 01_generate_textures.py
blender -b --factory-startup --python 02_build_scene.py
```

### 3. First Light (Three.js WebGL2 + Python DSP)
```bash
cd first-light
npm install
npm run still
```

---

## License

All Rights Reserved — View & Evaluation Only. See [`LICENSE`](./LICENSE), [`NOTICE`](./NOTICE), and [`CITATION.cff`](./CITATION.cff).

Copyright (c) 2026 Fahrezi Baihaki Mahifa. Publicly readable for viewing and evaluation only; copying, redistributing, claiming authorship, or republishing these projects or previews requires written permission. Earlier commits originally published under the MIT License remain subject to those terms only for those historical snapshots.
