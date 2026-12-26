"""
04_render_hero_4k.py
Renders 4 overlapping ~1997 x 1123 native border-cropped tiles of the 3840 x 2160
hero frame 73 in Blender 5.3.1 EEVEE (safe inside AMD Vega 8 2GB VRAM / Windows TDR).
Pair with 04b_stitch_4k.py to feather-blend seamlessly into 16-bit RGB public/01.png.
"""

import os
import json
import bpy

ROOT = r"c:\Users\LENOVO\Downloads\Side Projects\Futuristic_KATANA"
BLEND_PATH = os.path.join(ROOT, "private", "asset.blend")
TILE_DIR = os.path.join(ROOT, "private", "review", "_4k_tiles")
os.makedirs(TILE_DIR, exist_ok=True)

W, H = 3840, 2160
OV = 0.025
TILES = [
    ("bl", 0.0, 0.5 + OV, 0.0, 0.5 + OV),
    ("br", 0.5 - OV, 1.0, 0.0, 0.5 + OV),
    ("tl", 0.0, 0.5 + OV, 0.5 - OV, 1.0),
    ("tr", 0.5 - OV, 1.0, 0.5 - OV, 1.0),
]

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE"
s.render.resolution_x = W
s.render.resolution_y = H
s.render.resolution_percentage = 100
s.render.use_border = True
s.render.use_crop_to_border = True
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "16"
s.render.image_settings.compression = 15
s.render.use_compositing = True

# Safe 1080p-class Vega 8 settings per tile (prevents AMD TDR timeout!)
s.eevee.taa_render_samples = 32
if hasattr(s.eevee, "ray_tracing_options"):
    s.eevee.ray_tracing_options.resolution_scale = "2"
    s.eevee.ray_tracing_options.use_denoise = True
s.eevee.shadow_pool_size = "512"
s.eevee.shadow_ray_count = 1
s.eevee.shadow_step_count = 6
s.eevee.volumetric_tile_size = "8"
s.eevee.volumetric_samples = 32
s.eevee.overscan_size = 6.0

s.frame_set(73)
s.camera = bpy.data.objects["Hero_Camera"]

meta = {"W": W, "H": H, "OV": OV, "tiles": []}
for name, x0, x1, y0, y1 in TILES:
    s.render.border_min_x = x0
    s.render.border_max_x = x1
    s.render.border_min_y = y0
    s.render.border_max_y = y1
    tp = os.path.join(TILE_DIR, f"tile_{name}.png")
    s.render.filepath = tp
    print(f"Rendering 4K tile '{name}' ({x0:.3f}..{x1:.3f}, {y0:.3f}..{y1:.3f})...")
    bpy.ops.render.render(write_still=True)
    meta["tiles"].append({"name": name, "path": tp, "x0": x0, "x1": x1, "y0": y0, "y1": y1})

with open(os.path.join(TILE_DIR, "meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
print("ALL 4 NATIVE 4K TILES RENDERED.")
