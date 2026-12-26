# City After Dark

Procedural nine-shot 3D short film rendered entirely from Python and custom Slang GPU ray-tracing shaders, with zero imported meshes or external textures.

![City After Dark — Crimson Twilight Skyline](./docs/01-skyline.jpg)

## Overview

- **Format**: 60-second (`1:00`), 9-shot night-to-morning short film at 24 FPS (`1920x1080` master; web preview in [`../previews/city-after-dark.mp4`](../previews/city-after-dark.mp4))
- **Renderer**: Custom hardware-accelerated inline ray-tracing path tracer authored in Slang (`city/shaders/pt.slang`, `facade.slang`, `mats.slang`, `sky.slang`, `post.slang`) via `slangpy`
- **Procedural World**: Riverfront skyline, fleet wakes, wet rain-rippled asphalt boulevards, illuminated arcades, roof terraces, flora, vehicles, and crowds built completely in Python (`city/city.py`, `city/kit/`)
- **Denoising & Post**: Intel Open Image Denoise 2 clean-auxiliary half-float HDR pipeline (`city/oidn.py`) followed by GPU filmic tone mapping, glare, split toning, and grain (`city/post.py`)

## Selected Stills

| Skyline (`S01`) | Rain Boulevard (`S05`) | Waterfront (`S03`) |
| :---: | :---: | :---: |
| ![Skyline](./docs/01-skyline.jpg) | ![Rain Boulevard](./docs/05-rain-boulevard.jpg) | ![Waterfront](./docs/03-waterfront.jpg) |

## Quick Start

```bash
pip install -r requirements.txt

# Render a single still frame (e.g., Shot 05 at 1.5s)
python render_film.py --still S05:1.5

# Render all 9 shots at 1080p (resumable per frame)
python render_film.py
```

Requires a Vulkan/DX12 ray-tracing capable GPU with `slangpy==0.43.1` and Intel Open Image Denoise (`OpenImageDenoise.dll`, shipped with Blender 5.x or set via `OIDN_DIR`).
