# First Light

Deterministic 40-second orbital shipyard 3D short film authored completely in Three.js WebGL2, custom GLSL shaders, and Python procedural audio DSP.

![First Light — Sunrise Departure](./thumbnail.png)

## Overview

- **Format**: 40-second (`0:40`), 60 FPS vertical theatrical short film (`1080x1350`, 2,400 deterministic frames; web preview in [`../previews/first-light.mp4`](../previews/first-light.mp4))
- **Procedural 3D World**: Orbital drydock trusses, docking clamps, gantry cranes, arc-welding drones, planetary limb (`src/world/yard/`), and modular starship `FL-01 FIRST LIGHT` (`src/world/ship/`)
- **Cinematography & Post**: Frame-pure `renderFrame(t)` timeline (`src/film/`) synchronized to 32 cues (`cues.json`), HDR `EffectComposer`, selective `UnrealBloomPass`, and ACES Filmic grading (`src/film/post.js`)
- **Procedural Audio**: Original 48 kHz theatrical score and foley synthesized from scratch in Python (`src/audio/score.py`, `src/audio/sfx.py`, `src/audio/dsp.py`)

## Selected Stills

| Weld Macro | Yard Reveal | Launch Ignition |
| :---: | :---: | :---: |
| ![Weld Macro](./stills/01_weld_macro.png) | ![Yard Reveal](./stills/02_yard_reveal.png) | ![Launch Ignition](./stills/05_launch_ignition.png) |

## Quick Start

```bash
npm install

# Capture deterministic stills
npm run still

# Export cue sheet or contact sheet
npm run cues
npm run contact

# Render full 60 FPS sequence via Playwright
npm run render
```
