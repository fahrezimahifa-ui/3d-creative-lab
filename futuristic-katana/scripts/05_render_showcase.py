"""
05_render_showcase.py
Opens private/asset.blend READ-ONLY (NEVER saves over asset.blend!) and renders
a smooth 360-degree look-around showcase MP4 (requested explicitly by the user)
into private/review/lookaround_showcase.mp4 so public/ contains strictly 01.png.
"""

import os
import json
import math
import subprocess
import bpy
from mathutils import Matrix, Vector

ROOT = r"c:\Users\LENOVO\Downloads\Side Projects\Futuristic_KATANA"
BLEND_PATH = os.path.join(ROOT, "private", "asset.blend")
FRAMES_DIR = os.path.join(ROOT, "private", "review", "_showcase_frames")
OUT_MP4 = os.path.join(ROOT, "private", "review", "lookaround_showcase.mp4")
SCRIPT_DIR = os.path.join(ROOT, "private", "scripts")
os.makedirs(FRAMES_DIR, exist_ok=True)

with open(os.path.join(SCRIPT_DIR, "scene_layout.json"), "r", encoding="utf-8") as f:
    CFG = json.load(f)

YAW_RAD = math.radians(CFG["display_transform"]["yaw_deg"])


def display_to_world(pt):
    return Matrix.Rotation(YAW_RAD, 4, "Z") @ Vector(pt)


bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE"
s.render.resolution_x = 1280
s.render.resolution_y = 720
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "8"
s.render.use_compositing = True
s.eevee.taa_render_samples = 12
if hasattr(s.eevee, "ray_tracing_options"):
    s.eevee.ray_tracing_options.resolution_scale = "2"
    s.eevee.ray_tracing_options.use_denoise = True
s.eevee.shadow_pool_size = "512"
s.eevee.shadow_ray_count = 1
s.eevee.shadow_step_count = 6
s.eevee.volumetric_tile_size = "8"
s.eevee.volumetric_samples = 24

piv = bpy.data.objects["Inspection_Pivot"]
icam = bpy.data.objects["Inspection_Camera"]
s.camera = icam
base_z_rot = piv.rotation_euler.z
base_cam_loc = icam.location.copy()

# 96 frames @ 24 fps = 4.0s smooth 360-degree orbit with subtle crane elevation arc & animated light shimmer
n_frames = 96
for i in range(n_frames):
    u = i / n_frames
    # Advance light animation seamlessly along loop 1..192 too!
    light_frame = 1 + int(round(u * 191))
    s.frame_set(light_frame)

    ang = u * 2.0 * math.pi
    piv.rotation_euler.z = base_z_rot + ang
    # Gentle crane wave: stays cleanly inside room & clears tabletop!
    icam.location = (base_cam_loc.x, base_cam_loc.y, base_cam_loc.z + 0.22 * math.sin(ang * 2.0) + 0.14 * (1.0 - math.cos(ang)))
    d = Vector((0.0, 0.0, 0.0)) - icam.location
    icam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()

    fp = os.path.join(FRAMES_DIR, f"frame_{i:04d}.png")
    s.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    if (i + 1) % 20 == 0:
        print(f"Showcase frame {i + 1}/{n_frames}")

# Encode clean H.264 MP4 with ffmpeg (zero modification to asset.blend!)
cmd = [
    "ffmpeg", "-y",
    "-framerate", "24",
    "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
    "-c:v", "libx264",
    "-preset", "slow",
    "-crf", "19",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    OUT_MP4,
]
print("Running ffmpeg:", " ".join(cmd))
subprocess.check_call(cmd)
print(f"SHOWCASE VIDEO SAVED: {OUT_MP4}")
