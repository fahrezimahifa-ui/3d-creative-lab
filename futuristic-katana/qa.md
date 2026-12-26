# Futuristic_KATANA QA Report

## 1. Environment & Engine Configuration
- **Blender Version**: Blender 5.3.1 (hash `6dba84d904e6`, built 2026-12-08)
- **Active Render Engine**: `BLENDER_EEVEE` (used from first lighting test through final delivery; Cycles never used)
- **Hardware**: AMD Ryzen 5 3500U with Radeon Vega 8 Graphics (2 GB integrated VRAM, 9.9 GB RAM)
- **View Transform / Look / Exposure**: `AgX` / `AgX - Punchy` / Exposure `-0.38`, Gamma `1.0`
- **Resolution & Timing**: `3840 × 2160`, `100%`, `24 fps`, frames `1–192`, saved on frame `73` with `Hero_Camera` active and transform-locked
- **Compositor**: Native `CompositorNodeTree` (`Katana_Compositor`) with subtle `Fog Glow` glare on hottest crimson filaments only (`Threshold 1.75`, `Size 0.65`, `Strength 0.34`, `Mix -0.76`)
- **Saved EEVEE Settings in `asset.blend`**:
  - `taa_samples = 24`, `taa_render_samples = 64`
  - `use_raytracing = True`, `ray_tracing_method = "SCREEN"`, `resolution_scale = "2"`, `use_denoise = True`
  - `use_shadows = True`, `shadow_pool_size = "1024"`, `shadow_ray_count = 1`, `shadow_step_count = 6`, `shadow_resolution_scale = 1.0`
  - `use_overscan = True`, `overscan_size = 5.0`
  - `gi_irradiance_pool_size = "16"`, `gi_cubemap_resolution = "512"`, `gi_visibility_resolution = "16"`
  - `volumetric_start = 0.2`, `volumetric_end = 9.0`, `volumetric_tile_size = "8"`, `volumetric_samples = 32`, `use_volumetric_shadows = True`
  - `clamp_surface_direct = 18.0`, `clamp_surface_indirect = 8.0`

## 2. Light Probe Setup
- **`Probe_Room_Volume`** (`VOLUME`): Centered `(0.0, 0.0, 0.78)`, scale `(2.32, 2.32, 1.38)` fitting cleanly inside the `±2.60 m` room walls and `-0.78..+2.35 m` floor/ceiling bounds. Resolution `10 × 10 × 6`, `capture_indirect = True`, `capture_emission = False` (dynamic red emission and spill lights isolated via `CTRL_Animation["Emission Master"] = 0.0` during bake). Baked with `PROBES_BAKED_OK`.
- **`Probe_Display_Sphere`** (`SPHERE`): Centered at display center `(0, 0, 0.28)` rotated `44°`, `BOX` influence & custom `BOX` parallax fitted to room dimensions `(2.58, 2.58, 1.56)` so window lattice and timber reflections remain stable when leaving frame.
- **`Probe_Rear_Sphere`** (`SPHERE`): Centered `(0.0, -1.35, 0.65)` covering reverse 180° orbit reflections.

## 3. Measured Geometry & Texture Budgets
From `private/review/metrics.json` (evaluated depsgraph including curves, bevels, and modifiers):
- **Display objects (`01_Blade`–`06_Stand`)**: `178,008` evaluated triangles across `124` objects (V2 upgrade: curved *katana-kake* uprights, bolder openwork `tsuba`, multi-part sculpted `menuki`, micro-rivets, recessed glass-domed circular lens, 6-turn braided `sageo` cord)
- **Room & architecture (`07_Room`)**: `36,986` evaluated triangles across `317` objects (V2 upgrade: `15×11` *kumiko* lattice, 11-pad instanced pine needle bonsai, lantern tassel, sharper fractured basalt rim)
- **Other (controls/haze)**: `12` evaluated triangles
- **Packed lossless textures**: `37` PNGs packed inside `private/asset.blend` (`0` unpacked external dependencies)
- **Estimated uncompressed GPU texture footprint**: `~394.0 MB`
- **Master `.blend` file size**: `~37.5 MB` (fully self-contained)

## 4. Verification Matrix

| Check | Status | Actual Evidence / Notes |
|---|---|---|
| Single 3840 × 2160 16-bit RGB PNG (`public/01.png`) | **PASS** | V2: `3840 × 2160`, `uint16` RGB, `33.64 MB`, rendered from frame 73 in EEVEE via 4 overlapping ~2015×1134 native border tiles (`04_render_hero_4k.py` + `04b_stitch_4k.py`) to avoid AMD Vega 8 2 GB VRAM TDR timeout. Center cross seam checked in `_seam_check_center_4k.png` with zero visible seam. Blender metadata chunks stripped. |
| No captions / signatures / clues in `public/` | **PASS** | `public/` contains strictly `01.png` rewritten cleanly without EXIF/Blender filename text chunks. |
| All 3D forms modeled from scratch (no scans/photos/premade assets) | **PASS** | 100% authored in `02_build_scene.py` and procedural NumPy/SciPy/CV2/PIL textures in `01_generate_textures.py`. |
| Packed `.blend` with EEVEE active & hero cam locked | **PASS** | `BLENDER_EEVEE`, `Hero_Camera` active and locked, `100%` output resolution, `24 fps`, frames `1–192`, saved on frame `73`, `37/37` packed images. |
| Static Light Probe bake verified after save/reopen | **PASS** | `PROBES_BAKED_OK` with `Emission Master = 0.0` during bake; reopened cleanly during handoff copy test. |
| 360° complete enclosed room & 8 orbit views | **PASS** | Visually inspected `orbit_000`..`orbit_315`, `view_overhead`, `view_low`, `view_high`. Zero missing walls, camera collisions, or abrupt set boundaries. |
| Openwork pierced guard (`sukashi`), wrap & menuki | **PASS** | Inspected `closeup_guard.png` and `_crop100_01_blade_guard.png`: actual see-through openings between curved scroll ribs, separate overlapping woven black `ito` bands over pebbled non-emissive crimson `samegawa`, sculpted gold `menuki`. |
| Reverse cord knot & stand upright clearance | **PASS** | Caught upright-cord collision in Cycle 4 `closeup_reverse_knot.png`; moved `Stand_Upright_R` to `dx = +0.338` and closed knot loops (`closed=True`). Re-verified clean clearance in Cycle 5 & 4K crop. |
| Support contacts grounded flush | **PASS** | Stand feet flush at `Z = 0.000`; exact blade/saya saddle heights computed mathematically (`L: 0.2215 / 0.0826 m`, `R: 0.3063 / 0.1654 m`). |
| Neutral light (Emission OFF) craftsmanship | **PASS** | Inspected `view_emission_off.png`: clean Damascus dark steel, antique gold wave reliefs, matte black wrap, deep wine-red cord, textured stone & plaster all hold up with every crimson emitter and spill light disabled. |
| Loop periodicity (frames 1 vs 193) | **PASS** | Measured `mean_abs_diff = 0.0011 / 255`, `max_abs_diff = 1.00 / 255` (`f001` vs `f073` delta `0.1390 / 255`, max `18.00`), confirming live restrained periodic motion with zero seam jump. |
| Static camera & objects when animation disabled | **PASS** | Zero keyframes on camera, sword, scabbard, cord, stand, bonsai, or lantern; only shader values and local light energies carry periodic drivers. |
| Handoff disposable copy test | **PASS** | Edited `Tsuba_Stud_0` scale, independently recolored `MAT_Sageo_Cord` without altering lights, reduced `Lantern Variation` to `0.015`, saved and reopened verified (`BLENDER_EEVEE`, all packed textures intact). |
| UV checker inspection | **PASS (with note)** | Fixed missing UVs on `Saya_GlassShell`, `Saya_Lens_Bezel`, `Saya_Lens_Core`, `Stand_Medallion_Bezel`, and `Stand_Sakura_Medallion`. Note: `Katana_Blade` intentionally maps a `4096 × 1024` lengthwise Damascus atlas across the slender blade, so it reads horizontally compressed on a square 1:1 checker. |
| Compositor glare check & thumbnail legibility | **PASS** | Inspected `_preview_01_4k.jpg`, `_crop100_01_blade_guard.png`, and `_thumb_01_320.png`: subtle glow limited to hottest filaments; blade grain, glass rims, and gold wave reliefs stay sharp. |
| Three live interactive EEVEE viewport loops | **NOT TESTED** | Executed headless (`--background`); verified mathematically and numerically via frame `1/73/192/193` renders and pixel seam diff rather than interactive GUI playback. |
| Look-around showcase video (extra user request) | **PASS** | Prompt body forbade preview movies, while the closing user message explicitly requested a look-around showcase video. Kept `public/` strictly limited to `01.png` and `asset.blend` static/clean; rendered read-only V2 96-frame 360° orbit MP4 (`1280 × 720`, `24 fps`, H.264 `yuv420p`, `5.45 MB`, `11.4 Mb/s`) into `private/review/lookaround_showcase.mp4`. |

## 5. Assumptions About Unseen Areas
- **Rear wall (`-Y`)**: Closed sliding dark wood *fusuma* doors with timber threshold, low stained-wood bench, and folded charcoal-indigo textile to give the 180° reverse orbit a quiet, intentional composition.
- **Right return wall (`+X`)**: Shallow built-in *tansu* cabinet with 4 staggered sliding wood panels, recessed lacquer pulls, and one low sculpted stoneware ceramic vessel.
- **Scabbard reverse side**: Twill-weave body, bronze collars, and wrapped *sageo* continue cleanly around the back; luminous glass capsules sit only on the front presentation side matching the reference composition.
- **Table underside**: Finished dark slate stone underside supported by solid timber pedestal legs, apron rails, and lower stretcher grounded flush at floor `Z = -0.78 m`.

## 6. Remaining Limitations & Hardware Notes
1. **AMD Vega 8 Single-Pass 4K TDR Limit**: Full-frame single-pass `3840 × 2160` EEVEE ray-traced rendering triggered a Windows AMD driver timeout (`Shadow buffer full`) on this 2 GB integrated GPU. Rendering `public/01.png` as 4 overlapping `~2015 × 1134` border-cropped EEVEE tiles eliminated the timeout completely with zero visible seam. Artists on discrete GPUs (`>= 6 GB` VRAM) can render `asset.blend` straight at full `3840 × 2160` `64` samples in one pass.
2. **Damascus Upper Blade Contrast**: In the hero camera angle, the upper dark forged Damascus layers are subtle beneath the cool sheen and bright red *bo-hi* line, most visible at full 4K zoom (`_crop100_01_blade_guard.png`) and neutral light (`view_emission_off.png`).
3. **Minor Deprecation Warnings in Blender 5.3**: Scripts use `Material.use_nodes`, `World.use_nodes`, and `Scene.compositing_node_group` which emit harmless Blender 6.0 deprecation notices without affecting behavior.
4. **Handoff Note on Frame 193**: Set `frame_end = 192` as required; frame 193 wraps via modulo arithmetic for seamless seam inspection.
