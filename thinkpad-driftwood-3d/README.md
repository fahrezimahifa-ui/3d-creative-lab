# ThinkPad X9 Driftwood V6 — 3D Hero Sculpture

Photorealistic matte dry-cedar driftwood and ThinkPad X9 14 interactive studio sculpture built with **Hunyuan3D-2mv**, **Blender 5.3 (`bpy`)**, 2K procedural bark/moss PBR maps, and a custom **Three.js WebGL2** shader studio. This sculpture powers the 360-degree entry portal of [fahrezi-portfolio-3d.vercel.app](https://fahrezi-portfolio-3d.vercel.app/).

## Highlights

- **Multi-View Reconstruction & Sculpting**: Hunyuan3D-2mv Colab notebook (`colab/hunyuan3d2mv_driftwood_v6.ipynb`) paired with headless Blender 5.3 procedural cradle assembly (`blender/build_scene_v6.py`) and 2K bark roughness/AO/normal synthesis (`blender/prep_v6_bark_maps.py`).
- **Interactive Shader Studio (`web/index.html`)**: 7 studio camera presets plus live toggles for Fresnel rim light, organic subsurface scattering (SSS), selective ACES bloom, planar water reflection, Voronoi water caustics, volumetric light shafts, and sunlit pollen motes.
- **Production Optimization**: Draco + WebP compressed variant reaches **3.15 MB** and renders at 72 FPS adaptive Retina DPR on integrated GPUs.

## Local Preview

```bash
cd web
python -m http.server 8080
```

Open `http://127.0.0.1:8080/` in your browser.
