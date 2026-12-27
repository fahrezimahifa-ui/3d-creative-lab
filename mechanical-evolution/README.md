# Mechanical Evolution

Procedural 77-shot 3D animated film built from scratch in Python, custom Slang GPU path-tracing shaders, and Manifold3D with zero external meshes or textures.

## Overview

- **Format**: 130-second (`2:10`), 77-shot evolutionary short film at 60 FPS (`1920x1080` master; web preview in [`../previews/mechanical-evolution.mp4`](../previews/mechanical-evolution.mp4))
- **Renderer**: Custom hardware-accelerated Slang GPU path tracer (`long_cut/evo/shaders/pt.slang`, `pre.slang`, `post.slang`, `common.slang`) driven via `slangpy`
- **Procedural World & Creature**: Seven evolutionary chapters across desert stone ledges, dynamic sand deformation, ocean swells, kelp reefs, and a towering mechanical colossus authored in Python (`long_cut/film.py`, `long_cut/evo/`)
- **Denoising, Edit & Score**: Intel Open Image Denoise (`pyoidn`) HDR pipeline paired with a beat-locked 138.5 BPM fast cut (`fast_cut/edl.py`, `fast_cut/cut.py`) and synthesized procedural soundtrack (`fast_cut/score.py`, `fast_cut/instruments.py`)

## Quick Start

```bash
pip install -r requirements.txt

# Render a still contact sheet from the long cut
cd long_cut
python film.py still.png 4,56,78,120 960

# Inspect the beat-aligned fast-cut edit decision list
cd ../fast_cut
python edl.py
```

Requires a Vulkan/DX12 ray-tracing capable GPU with `slangpy==0.43.1` and `pyoidn==2.5.1.0`.
