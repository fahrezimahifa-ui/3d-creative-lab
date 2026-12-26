"""ThinkPad X9 14 Driftwood 3D — V6 Multi-View Photo-Projected Hybrid (Blender 5.3.1)

Combines:
- Clean wood-only Hunyuan3D-2mv 360° mesh (blender/assets/driftwood_v6_mv.glb, 4.35 MB)
- Dual-face (Front + Flipped-Back) 2K edge-dilated bark PBR atlas + normal + roughness + AO
  extracted directly from colab/v6_views/{01_front,04_back}_driftwood.png (93.29% mirror IoU!)
- Real 3D bark micro-displacement along vertex normals from extracted height atlas
- Zero-daylight mossy bolster nest kissing the ThinkPad X9 14 lower bevel (verified from BOTH
  hero and low FAHREZI portfolio camera angle!)
- Exact PnP-locked ThinkPad X9 14, veined Pieris butterfly, compact starburst pine-tufts,
  baby's breath, blush/cream wildflowers, coral buds, cognac amber & smoky-teal crystals.
"""
import json
import math
import os
import random
import sys
import warnings

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = r"c:\Users\LENOVO\Downloads\3D_V2 Hero Pages\thinkpad-driftwood-3d"
TEX_DIR = os.path.join(ROOT, "textures")
V6_TEX_DIR = os.path.join(TEX_DIR, "v6")
MV_GLB = os.path.join(ROOT, "blender", "assets", "driftwood_v6_mv.glb")
RENDER_DIR = os.path.join(ROOT, "renders")
BLEND_PATH = os.path.join(ROOT, "blender", "thinkpad_driftwood_v6.blend")
GLB_PATH = os.path.join(ROOT, "web", "thinkpad_driftwood_v6.glb")
os.makedirs(RENDER_DIR, exist_ok=True)


def get_cli_mode():
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if "--mode" in args:
            i = args.index("--mode")
            if i + 1 < len(args):
                return args[i + 1]
    return "eevee_check"


def ensure_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def set_smooth(mesh, smooth=True):
    if len(mesh.polygons) > 0:
        mesh.polygons.foreach_set("use_smooth", [smooth] * len(mesh.polygons))
        mesh.update()


def new_material(name):
    mat = bpy.data.materials.new(name)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (1020, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (480, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf, out


def load_image(path_or_name, colorspace="sRGB"):
    path = path_or_name if os.path.isabs(path_or_name) else os.path.join(TEX_DIR, path_or_name)
    img = bpy.data.images.load(path, check_existing=True)
    try: img.colorspace_settings.name = colorspace
    except Exception: pass
    try: img.pack()
    except Exception: pass
    return img


def set_bsdf(bsdf, name, value):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = value


def add_fresnel_rim(nt, bsdf, color_in, rim_color, strength=0.20, power=0.24):
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-40, 480)
    lw.inputs["Blend"].default_value = power
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = strength; mul.location = (90, 480)
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.blend_type = "MIX"; mix.location = (230, 260)
    nt.links.new(mul.outputs["Value"], mix.inputs["Factor"])
    if isinstance(color_in, tuple):
        mix.inputs[6].default_value = color_in
    else:
        nt.links.new(color_in, mix.inputs[6])
    mix.inputs[7].default_value = rim_color
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])


def catmull_rom_chain(pts, samples_per_seg=18):
    pts = [Vector(p) for p in pts]; n = len(pts); out = []
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[0] + (pts[0] - pts[1])
        p1 = pts[i]; p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[-1] + (pts[-1] - pts[-2])
        steps = samples_per_seg if i < n - 2 else samples_per_seg + 1
        for s in range(steps):
            t = s / float(samples_per_seg); t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3))
    return out


def parallel_transport_frames(points):
    n = len(points); tangents = []
    for i in range(n):
        t = (points[1] - points[0]) if i == 0 else ((points[-1] - points[-2]) if i == n - 1 else (points[i + 1] - points[i - 1]))
        tangents.append(t.normalized())
    ref = Vector((0, 1, 0)) if abs(tangents[0].y) < 0.85 else Vector((0, 0, 1))
    normal = (ref - tangents[0] * ref.dot(tangents[0])).normalized()
    normals = [normal]; binormals = [tangents[0].cross(normal).normalized()]
    for i in range(1, n):
        n_cur = tangents[i - 1].rotation_difference(tangents[i]) @ normals[-1]
        n_cur = (n_cur - tangents[i] * n_cur.dot(tangents[i])).normalized()
        normals.append(n_cur); binormals.append(tangents[i].cross(n_cur).normalized())
    return tangents, normals, binormals


# ---------------------------------------------------------------------------
# V6 MATERIALS (2K Dual-Face Photo-Projected Bark Atlas + Deep Crevice AO!)
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    m, nt, bsdf, out = new_material("Mat_Driftwood")
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-1220, 0)

    img_col = nt.nodes.new("ShaderNodeTexImage"); img_col.location = (-860, 260)
    img_col.image = load_image(os.path.join(V6_TEX_DIR, "v6_bark_albedo.jpg"), "sRGB")
    img_col.extension = "EXTEND"
    nt.links.new(tc.outputs["UV"], img_col.inputs["Vector"])

    img_ao = nt.nodes.new("ShaderNodeTexImage"); img_ao.location = (-860, 560)
    img_ao.image = load_image(os.path.join(V6_TEX_DIR, "v6_bark_ao.jpg"), "Non-Color")
    img_ao.extension = "EXTEND"
    nt.links.new(tc.outputs["UV"], img_ao.inputs["Vector"])

    # Chalky, matte, sun-bleached cedar fidelity (warm umber crevices, ZERO metallic glare!)
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.location = (-560, 260)
    hsv.inputs["Hue"].default_value = 0.499
    hsv.inputs["Saturation"].default_value = 1.06
    hsv.inputs["Value"].default_value = 0.96
    nt.links.new(img_col.outputs["Color"], hsv.inputs["Color"])

    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.location = (-410, 260)
    bc.inputs["Bright"].default_value = 0.025
    bc.inputs["Contrast"].default_value = -0.14
    nt.links.new(hsv.outputs["Color"], bc.inputs["Color"])

    mix_b = nt.nodes.new("ShaderNodeMix"); mix_b.data_type = "RGBA"
    mix_b.blend_type = "MULTIPLY"; mix_b.inputs["Factor"].default_value = 0.14
    mix_b.location = (-250, 280)
    nt.links.new(bc.outputs["Color"], mix_b.inputs[6])
    nt.links.new(img_ao.outputs["Color"], mix_b.inputs[7])

    # Gentle warm-umber ray-traced AO (never crushes crevices to black obsidian!)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.location = (-580, 740)
    ao.samples = 6; ao.inputs["Distance"].default_value = 0.50
    ao_r = nt.nodes.new("ShaderNodeValToRGB"); ao_r.location = (-340, 740)
    ao_r.color_ramp.elements[0].position = 0.22; ao_r.color_ramp.elements[0].color = (0.36, 0.28, 0.22, 1.0)
    ao_r.color_ramp.elements[1].position = 0.85; ao_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"; mix_ao.inputs["Factor"].default_value = 0.42
    mix_ao.location = (-60, 280)
    nt.links.new(mix_b.outputs[2], mix_ao.inputs[6])
    nt.links.new(ao_r.outputs["Color"], mix_ao.inputs[7])

    add_fresnel_rim(nt, bsdf, mix_ao.outputs[2], rim_color=(0.86, 0.78, 0.66, 1.0), strength=0.02, power=0.34)

    img_r = nt.nodes.new("ShaderNodeTexImage"); img_r.location = (-860, -100)
    img_r.image = load_image(os.path.join(V6_TEX_DIR, "v6_bark_rough.jpg"), "Non-Color")
    img_r.extension = "EXTEND"
    nt.links.new(tc.outputs["UV"], img_r.inputs["Vector"])
    nt.links.new(img_r.outputs["Color"], bsdf.inputs["Roughness"])

    img_n = nt.nodes.new("ShaderNodeTexImage"); img_n.location = (-860, -400)
    img_n.image = load_image(os.path.join(V6_TEX_DIR, "v6_bark_normal.png"), "Non-Color")
    img_n.extension = "EXTEND"
    nt.links.new(tc.outputs["UV"], img_n.inputs["Vector"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.location = (-160, -360)
    nrm.inputs["Strength"].default_value = 0.72
    nt.links.new(img_n.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    set_bsdf(bsdf, "Specular IOR Level", 0.08)
    set_bsdf(bsdf, "Sheen Weight", 0.0)
    mats["wood"] = m

    # ThinkPad X9 14 Thunder Grey Aluminum
    m, nt, bsdf, out = new_material("Mat_ThinkPad_Alu")
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    ir = nt.nodes.new("ShaderNodeTexImage"); ir.location = (-520, -40)
    ir.image = load_image("alu_rough_v2.png", "Non-Color"); nt.links.new(tc.outputs["UV"], ir.inputs["Vector"])
    mr_a = nt.nodes.new("ShaderNodeMapRange"); mr_a.location = (-240, -40)
    mr_a.inputs["To Min"].default_value = 0.25; mr_a.inputs["To Max"].default_value = 0.37
    nt.links.new(ir.outputs["Color"], mr_a.inputs["Value"]); nt.links.new(mr_a.outputs["Result"], bsdf.inputs["Roughness"])
    inm = nt.nodes.new("ShaderNodeTexImage"); inm.location = (-520, -320)
    inm.image = load_image("alu_normal.png", "Non-Color"); nt.links.new(tc.outputs["UV"], inm.inputs["Vector"])
    nrm_a = nt.nodes.new("ShaderNodeNormalMap"); nrm_a.location = (-180, -320); nrm_a.inputs["Strength"].default_value = 0.05
    nt.links.new(inm.outputs["Color"], nrm_a.inputs["Color"]); nt.links.new(nrm_a.outputs["Normal"], bsdf.inputs["Normal"])
    add_fresnel_rim(nt, bsdf, (0.31, 0.295, 0.280, 1.0), rim_color=(0.68, 0.64, 0.59, 1.0), strength=0.20, power=0.22)
    set_bsdf(bsdf, "Metallic", 0.78); set_bsdf(bsdf, "Anisotropic", 0.14); set_bsdf(bsdf, "Specular IOR Level", 0.52)
    set_bsdf(bsdf, "Coat Weight", 0.06); set_bsdf(bsdf, "Coat Roughness", 0.36)
    mats["alu"] = m

    m, nt, bsdf, out = new_material("Mat_ThinkPad_Hinge")
    set_bsdf(bsdf, "Base Color", (0.38, 0.37, 0.36, 1.0))
    set_bsdf(bsdf, "Metallic", 0.90); set_bsdf(bsdf, "Roughness", 0.28); set_bsdf(bsdf, "Anisotropic", 0.55)
    mats["hinge"] = m

    m, nt, bsdf, out = new_material("Mat_ThinkPad_Bezel")
    set_bsdf(bsdf, "Base Color", (0.015, 0.016, 0.018, 1.0))
    set_bsdf(bsdf, "Metallic", 0.08); set_bsdf(bsdf, "Roughness", 0.35)
    mats["bezel"] = m

    m, nt, bsdf, out = new_material("Mat_ThinkPad_Screen")
    set_bsdf(bsdf, "Base Color", (0.005, 0.006, 0.008, 1.0))
    set_bsdf(bsdf, "Metallic", 0.03); set_bsdf(bsdf, "Roughness", 0.030)
    set_bsdf(bsdf, "IOR", 1.54); set_bsdf(bsdf, "Specular IOR Level", 0.62)
    set_bsdf(bsdf, "Coat Weight", 0.80); set_bsdf(bsdf, "Coat Roughness", 0.014)
    mats["screen"] = m

    m, nt, bsdf, out = new_material("Mat_ThinkPad_Keycap")
    img_k = nt.nodes.new("ShaderNodeTexImage"); img_k.location = (-360, 120)
    img_k.image = load_image("thinkpad_keyboard_color.png", "sRGB"); img_k.extension = "EXTEND"
    nt.links.new(img_k.outputs["Color"], bsdf.inputs["Base Color"])
    set_bsdf(bsdf, "Metallic", 0.02); set_bsdf(bsdf, "Roughness", 0.42); set_bsdf(bsdf, "Specular IOR Level", 0.46)
    mats["keycap"] = m

    m, nt, bsdf, out = new_material("Mat_ThinkPad_Trackpad")
    set_bsdf(bsdf, "Base Color", (0.24, 0.232, 0.222, 1.0))
    set_bsdf(bsdf, "Metallic", 0.56); set_bsdf(bsdf, "Roughness", 0.22)
    set_bsdf(bsdf, "Coat Weight", 0.42); set_bsdf(bsdf, "Coat Roughness", 0.16)
    mats["trackpad"] = m

    m, nt, bsdf, out = new_material("Mat_ThinkPad_Logo")
    img_l = nt.nodes.new("ShaderNodeTexImage"); img_l.location = (-380, 120)
    img_l.image = load_image("thinkpad_logo.png", "sRGB"); img_l.extension = "CLIP"
    nt.links.new(img_l.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(img_l.outputs["Alpha"], bsdf.inputs["Alpha"])
    set_bsdf(bsdf, "Metallic", 0.45); set_bsdf(bsdf, "Roughness", 0.36)
    mats["logo"] = m

    m, nt, bsdf, out = new_material("Mat_Camera_Lens")
    set_bsdf(bsdf, "Base Color", (0.01, 0.02, 0.06, 1.0))
    set_bsdf(bsdf, "Metallic", 0.15); set_bsdf(bsdf, "Roughness", 0.025); set_bsdf(bsdf, "Coat Weight", 1.0)
    mats["lens"] = m

    # CC0 Sphagnum Moss & Botanicals
    m, nt, bsdf, out = new_material("Mat_moss_pad")
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-660, 0); mp.inputs["Scale"].default_value = (1.8, 1.8, 1.8)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    im = nt.nodes.new("ShaderNodeTexImage"); im.location = (-400, 220)
    im.image = load_image("v3_moss_albedo.jpg", "sRGB"); im.projection = "BOX"
    nt.links.new(mp.outputs["Vector"], im.inputs["Vector"]); nt.links.new(im.outputs["Color"], bsdf.inputs["Base Color"])
    ir = nt.nodes.new("ShaderNodeTexImage"); ir.location = (-400, -60)
    ir.image = load_image("v3_moss_rough.jpg", "Non-Color"); ir.projection = "BOX"
    nt.links.new(mp.outputs["Vector"], ir.inputs["Vector"]); nt.links.new(ir.outputs["Color"], bsdf.inputs["Roughness"])
    inm = nt.nodes.new("ShaderNodeTexImage"); inm.location = (-400, -340)
    inm.image = load_image("v3_moss_normal.jpg", "Non-Color"); inm.projection = "BOX"
    nt.links.new(mp.outputs["Vector"], inm.inputs["Vector"])
    nrm_m = nt.nodes.new("ShaderNodeNormalMap"); nrm_m.location = (-100, -340); nrm_m.inputs["Strength"].default_value = 1.4
    nt.links.new(inm.outputs["Color"], nrm_m.inputs["Color"]); nt.links.new(nrm_m.outputs["Normal"], bsdf.inputs["Normal"])
    set_bsdf(bsdf, "Subsurface Weight", 0.16); set_bsdf(bsdf, "Subsurface Scale", 0.016); set_bsdf(bsdf, "Sheen Weight", 0.0)
    mats["moss_pad"] = m

    for key, col, rgh in [
        ("moss_dark",   (0.048, 0.068, 0.010, 1.0), 0.88),
        ("moss_mid",    (0.112, 0.164, 0.022, 1.0), 0.82),
        ("moss_bright", (0.235, 0.302, 0.042, 1.0), 0.78),
        ("moss_gold",   (0.355, 0.315, 0.052, 1.0), 0.80),
    ]:
        m, nt, bsdf, out = new_material(f"Mat_{key}")
        add_fresnel_rim(nt, bsdf, col, rim_color=(0.40, 0.48, 0.12, 1.0), strength=0.28, power=0.26)
        set_bsdf(bsdf, "Roughness", rgh)
        set_bsdf(bsdf, "Subsurface Weight", 0.24); set_bsdf(bsdf, "Subsurface Scale", 0.018)
        set_bsdf(bsdf, "Sheen Weight", 0.0); set_bsdf(bsdf, "Specular IOR Level", 0.18)
        mats[key] = m

    m, nt, bsdf, out = new_material("Mat_Needle_Green")
    add_fresnel_rim(nt, bsdf, (0.042, 0.108, 0.020, 1.0), rim_color=(0.28, 0.44, 0.10, 1.0), strength=0.32, power=0.28)
    set_bsdf(bsdf, "Roughness", 0.54); set_bsdf(bsdf, "Subsurface Weight", 0.42); set_bsdf(bsdf, "Subsurface Scale", 0.018)
    set_bsdf(bsdf, "Thin Wall", True); set_bsdf(bsdf, "Specular IOR Level", 0.24)
    mats["needle"] = m

    m, nt, bsdf, out = new_material("Mat_Stem_Olive")
    set_bsdf(bsdf, "Base Color", (0.075, 0.080, 0.028, 1.0)); set_bsdf(bsdf, "Roughness", 0.78)
    mats["stem"] = m

    m, nt, bsdf, out = new_material("Mat_Dry_Twig")
    set_bsdf(bsdf, "Base Color", (0.085, 0.052, 0.026, 1.0)); set_bsdf(bsdf, "Roughness", 0.86)
    mats["twig"] = m

    for key, col, rgh in [
        ("petal_white", (0.86, 0.82, 0.72, 1.0), 0.50),
        ("petal_blush", (0.82, 0.50, 0.48, 1.0), 0.48),
        ("petal_cream", (0.86, 0.78, 0.62, 1.0), 0.52),
        ("petal_coral", (0.76, 0.18, 0.10, 1.0), 0.44),
        ("petal_amber", (0.72, 0.36, 0.06, 1.0), 0.34),
        ("stamen_gold", (0.86, 0.58, 0.10, 1.0), 0.65),
    ]:
        m, nt, bsdf, out = new_material(f"Mat_{key}")
        set_bsdf(bsdf, "Base Color", col); set_bsdf(bsdf, "Roughness", rgh)
        set_bsdf(bsdf, "Subsurface Weight", 0.56); set_bsdf(bsdf, "Subsurface Scale", 0.022)
        set_bsdf(bsdf, "Thin Wall", True); set_bsdf(bsdf, "Specular IOR Level", 0.30)
        mats[key] = m

    for key, prefix in [("bf_fore", "butterfly_forewing"), ("bf_hind", "butterfly_hindwing")]:
        m, nt, bsdf, out = new_material(f"Mat_{key}")
        img_w = nt.nodes.new("ShaderNodeTexImage"); img_w.location = (-520, 220)
        img_w.image = load_image(f"{prefix}.png", "sRGB"); img_w.extension = "CLIP"
        nt.links.new(img_w.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(img_w.outputs["Alpha"], bsdf.inputs["Alpha"])
        img_wr = nt.nodes.new("ShaderNodeTexImage"); img_wr.location = (-520, -60)
        img_wr.image = load_image(f"{prefix}_rough.png", "Non-Color"); img_wr.extension = "CLIP"
        nt.links.new(img_wr.outputs["Color"], bsdf.inputs["Roughness"])
        img_wn = nt.nodes.new("ShaderNodeTexImage"); img_wn.location = (-520, -340)
        img_wn.image = load_image(f"{prefix}_normal.png", "Non-Color"); img_wn.extension = "CLIP"
        nw = nt.nodes.new("ShaderNodeNormalMap"); nw.location = (-160, -340); nw.inputs["Strength"].default_value = 0.85
        nt.links.new(img_wn.outputs["Color"], nw.inputs["Color"]); nt.links.new(nw.outputs["Normal"], bsdf.inputs["Normal"])
        set_bsdf(bsdf, "Subsurface Weight", 0.44); set_bsdf(bsdf, "Subsurface Scale", 0.015)
        set_bsdf(bsdf, "Thin Wall", True); set_bsdf(bsdf, "Sheen Weight", 0.0); set_bsdf(bsdf, "Specular IOR Level", 0.24)
        set_bsdf(bsdf, "Emission Color", (0.86, 0.84, 0.79, 1.0)); set_bsdf(bsdf, "Emission Strength", 0.08)
        mats[key] = m

    m, nt, bsdf, out = new_material("Mat_Butterfly_Body")
    set_bsdf(bsdf, "Base Color", (0.022, 0.020, 0.018, 1.0)); set_bsdf(bsdf, "Roughness", 0.76)
    mats["bf_body"] = m

    def build_crystal_mat(name, base_col, vol_col, density, em_col, em_str, r_min, r_max, ior, disp):
        m, nt, bsdf, out = new_material(name)
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-780, -180)
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-560, -180)
        nz.inputs["Scale"].default_value = 6.5; nz.inputs["Detail"].default_value = 6.0; nz.inputs["Roughness"].default_value = 0.65
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.location = (-300, -140)
        mr.inputs["To Min"].default_value = r_min; mr.inputs["To Max"].default_value = r_max
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        set_bsdf(bsdf, "Base Color", base_col)
        set_bsdf(bsdf, "Transmission Weight", 0.94); set_bsdf(bsdf, "IOR", ior)
        set_bsdf(bsdf, "Transmission Dispersion Scale", disp); set_bsdf(bsdf, "Transmission Dispersion Abbe Number", 38.0)
        set_bsdf(bsdf, "Coat Weight", 0.95); set_bsdf(bsdf, "Coat Roughness", 0.014)
        set_bsdf(bsdf, "Specular IOR Level", 0.85)
        if em_str > 0:
            set_bsdf(bsdf, "Emission Color", em_col); set_bsdf(bsdf, "Emission Strength", em_str)
        vol = nt.nodes.new("ShaderNodeVolumeAbsorption"); vol.location = (420, -280)
        vol.inputs["Color"].default_value = vol_col
        dm = nt.nodes.new("ShaderNodeMapRange"); dm.location = (180, -340)
        dm.inputs["To Min"].default_value = density * 0.50; dm.inputs["To Max"].default_value = density * 1.55
        nt.links.new(nz.outputs["Fac"], dm.inputs["Value"]); nt.links.new(dm.outputs["Result"], vol.inputs["Density"])
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
        return m

    mats["crystal_teal"] = build_crystal_mat(
        "Mat_Crystal_Teal", (0.38, 0.58, 0.54, 1.0), (0.06, 0.18, 0.17, 1.0), 4.6, (0.02, 0.08, 0.07, 1.0), 0.02, 0.024, 0.14, 1.56, 0.40
    )
    mats["crystal_amber"] = build_crystal_mat(
        "Mat_Crystal_Amber", (0.94, 0.42, 0.04, 1.0), (0.46, 0.12, 0.01, 1.0), 6.2, (0.95, 0.34, 0.02, 1.0), 0.14, 0.010, 0.055, 1.58, 0.48
    )
    m, nt, bsdf, out = new_material("Mat_Crystal_Slate")
    set_bsdf(bsdf, "Base Color", (0.14, 0.19, 0.19, 1.0)); set_bsdf(bsdf, "Metallic", 0.16)
    set_bsdf(bsdf, "Roughness", 0.20); set_bsdf(bsdf, "Transmission Weight", 0.40); set_bsdf(bsdf, "IOR", 1.55)
    set_bsdf(bsdf, "Coat Weight", 0.65); set_bsdf(bsdf, "Coat Roughness", 0.05)
    mats["crystal_slate"] = m

    m, nt, bsdf, out = new_material("Mat_Studio_Cyce")
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-780, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-580, 0)
    mp.inputs["Scale"].default_value = (6.0, 6.0, 6.0); nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ip = nt.nodes.new("ShaderNodeTexImage"); ip.location = (-340, 140)
    ip.image = load_image("studio_paper_albedo.png", "sRGB"); nt.links.new(mp.outputs["Vector"], ip.inputs["Vector"])
    hsv_c = nt.nodes.new("ShaderNodeHueSaturation"); hsv_c.location = (-40, 140)
    hsv_c.inputs["Hue"].default_value = 0.496; hsv_c.inputs["Saturation"].default_value = 1.24; hsv_c.inputs["Value"].default_value = 0.86
    nt.links.new(ip.outputs["Color"], hsv_c.inputs["Color"]); nt.links.new(hsv_c.outputs["Color"], bsdf.inputs["Base Color"])
    ipn = nt.nodes.new("ShaderNodeTexImage"); ipn.location = (-340, -180)
    ipn.image = load_image("studio_paper_normal.png", "Non-Color"); nt.links.new(mp.outputs["Vector"], ipn.inputs["Vector"])
    nmc = nt.nodes.new("ShaderNodeNormalMap"); nmc.location = (-60, -180); nmc.inputs["Strength"].default_value = 0.20
    nt.links.new(ipn.outputs["Color"], nmc.inputs["Color"]); nt.links.new(nmc.outputs["Normal"], bsdf.inputs["Normal"])
    set_bsdf(bsdf, "Roughness", 0.97); set_bsdf(bsdf, "Specular IOR Level", 0.06)
    mats["cyce"] = m
    return mats


# ---------------------------------------------------------------------------
# THINKPAD X9 14 AURA EDITION (exact PnP-locked!)
# ---------------------------------------------------------------------------
def add_box_planar_uv(bm, scale=0.42):
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            co = lp.vert.co
            lp[uv_layer].uv = (co.x * scale, co.y * scale) if (az >= ax and az >= ay) else ((co.y * scale, co.z * scale) if ax >= ay else (co.x * scale, co.z * scale))


def make_rounded_plate(name, width, depth, thickness, radius, mat, col, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel_w=0.016):
    bm = bmesh.new(); segs = 6; hw, hd = width * 0.5 - radius, depth * 0.5 - radius; pts = []
    for cx, cy, a0 in [(hw, hd, 0.0), (-hw, hd, math.pi * 0.5), (-hw, -hd, math.pi), (hw, -hd, math.pi * 1.5)]:
        for s in range(segs + 1):
            a = a0 + (s / float(segs)) * (math.pi * 0.5)
            pts.append((cx + math.cos(a) * radius, cy + math.sin(a) * radius))
    bot = [bm.verts.new((x, y, -thickness * 0.5)) for x, y in pts]
    top = [bm.verts.new((x, y,  thickness * 0.5)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        jn = (i + 1) % n
        bm.faces.new((bot[i], bot[jn], top[jn], top[i])).smooth = True
    bm.faces.new(list(reversed(bot))).smooth = False; bm.faces.new(top).smooth = False
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.z - e.link_faces[1].normal.z) > 0.5]
    if bevel_w > 0 and edges:
        bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=3, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add_box_planar_uv(bm, 0.42)
    mesh = bpy.data.meshes.new(name + "_Mesh"); bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh); obj.data.materials.append(mat)
    obj.location = loc; obj.rotation_euler = rot
    if parent: obj.parent = parent
    link_obj(obj, col); return obj


def build_lid_with_notch(name, width, height, thick, radius, notch_w, notch_h, mat, col, parent):
    bm = bmesh.new(); segs = 5; hw, hh = width * 0.5, height * 0.5
    def arc(cx, cy, r, a0, a1):
        return [(cx + math.cos(a0 + (a1 - a0) * s / segs) * r, cy + math.sin(a0 + (a1 - a0) * s / segs) * r) for s in range(segs + 1)]
    nw, slope = notch_w * 0.5, 0.085
    outline = arc(hw - radius, -hh + radius, radius, -math.pi * 0.5, 0.0) + arc(hw - radius, hh - radius, radius, 0.0, math.pi * 0.5)
    outline += [(nw + slope, hh), (nw, hh + notch_h), (-nw, hh + notch_h), (-nw - slope, hh)]
    outline += arc(-hw + radius, hh - radius, radius, math.pi * 0.5, math.pi) + arc(-hw + radius, -hh + radius, radius, math.pi, math.pi * 1.5)
    back = [bm.verts.new((x, y, thick * 0.5)) for x, y in outline]
    front = [bm.verts.new((x, y, -thick * 0.5)) for x, y in outline]
    n = len(outline)
    for i in range(n):
        jn = (i + 1) % n
        bm.faces.new((front[i], front[jn], back[jn], back[i])).smooth = True
    bm.faces.new(front).smooth = False; bm.faces.new(list(reversed(back))).smooth = False
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.z - e.link_faces[1].normal.z) > 0.5]
    bmesh.ops.bevel(bm, geom=edges, offset=0.011, segments=2, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add_box_planar_uv(bm, 0.42)
    mesh = bpy.data.meshes.new(name + "_Mesh"); bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh); obj.data.materials.append(mat); obj.parent = parent
    link_obj(obj, col); return obj


def build_laptop(col, mats):
    root = bpy.data.objects.new("ThinkPad_Root", None)
    root.location = (0.181, -1.097, -0.758)
    root.rotation_euler = (math.radians(11.67), math.radians(3.21), math.radians(-25.11))
    root.scale = (1.0, 1.0, 1.0)
    link_obj(root, col)

    W, D, T = 3.118, 2.123, 0.072
    make_rounded_plate("TP_Base", W, D, T, 0.095, mats["alu"], col, root, (0, 0, 0), bevel_w=0.018)
    make_rounded_plate("TP_EngineHub", W - 0.14, 0.56, 0.092, 0.085, mats["hinge"], col, root, (0, D * 0.5 - 0.30, -T * 0.5 - 0.032), bevel_w=0.036)
    for fx, fy in [(-1.24, -0.82), (1.24, -0.82)]:
        make_rounded_plate(f"TP_Foot_{fx:.1f}", 0.28, 0.055, 0.020, 0.02, mats["bezel"], col, root, (fx, fy, -T * 0.5 - 0.008), bevel_w=0.005)
    make_rounded_plate("TP_Port_L_TB4", 0.02, 0.095, 0.026, 0.008, mats["bezel"], col, root, (-W * 0.5 + 0.002, 0.50, -0.002), bevel_w=0.002)
    make_rounded_plate("TP_Port_L_HDMI", 0.02, 0.145, 0.032, 0.006, mats["bezel"], col, root, (-W * 0.5 + 0.002, 0.22, -0.002), bevel_w=0.002)
    make_rounded_plate("TP_Port_R_TB4", 0.02, 0.095, 0.026, 0.008, mats["bezel"], col, root, (W * 0.5 - 0.002, 0.50, -0.002), bevel_w=0.002)
    bm_j = bmesh.new(); bmesh.ops.create_cone(bm_j, cap_ends=True, segments=16, radius1=0.018, radius2=0.018, depth=0.022)
    bmesh.ops.rotate(bm_j, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi * 0.5, 3, "Y"), verts=bm_j.verts)
    mj = bpy.data.meshes.new("TP_Port_R_Audio_Mesh"); bm_j.to_mesh(mj); bm_j.free()
    oj = bpy.data.objects.new("TP_Port_R_Audio", mj); oj.data.materials.append(mats["bezel"])
    oj.parent = root; oj.location = (W * 0.5 - 0.002, 0.26, -0.002); link_obj(oj, col)

    kw, kd, ky = 2.74, 1.05, 0.34
    make_rounded_plate("TP_KeyWell", kw + 0.04, kd + 0.04, 0.015, 0.032, mats["bezel"], col, root, (0, ky, T * 0.5 - 0.003), bevel_w=0.004)
    with open(os.path.join(TEX_DIR, "keyboard_layout.json"), "r", encoding="utf-8") as f:
        keys = json.load(f)
    bm_k = bmesh.new(); uv_k = bm_k.loops.layers.uv.new("UVMap")
    z_bot, z_top = T * 0.5 + 0.001, T * 0.5 + 0.023
    for k in keys:
        u0, u1, v0, v1 = k["u0"], k["u1"], k["v0"], k["v1"]
        x0, x1 = (u0 - 0.5) * kw, (u1 - 0.5) * kw; y1, y0 = ky + (0.5 - v0) * kd, ky + (0.5 - v1) * kd; ins = 0.008
        b0 = bm_k.verts.new((x0, y0, z_bot)); b1 = bm_k.verts.new((x1, y0, z_bot))
        b2 = bm_k.verts.new((x1, y1, z_bot)); b3 = bm_k.verts.new((x0, y1, z_bot))
        t0 = bm_k.verts.new((x0 + ins, y0 + ins, z_top)); t1 = bm_k.verts.new((x1 - ins, y0 + ins, z_top))
        t2 = bm_k.verts.new((x1 - ins, y1 - ins, z_top)); t3 = bm_k.verts.new((x0 + ins, y1 - ins, z_top))
        ft = bm_k.faces.new((t0, t1, t2, t3)); ft.smooth = False
        ft.loops[0][uv_k].uv = (u0, 1.0 - v1); ft.loops[1][uv_k].uv = (u1, 1.0 - v1)
        ft.loops[2][uv_k].uv = (u1, 1.0 - v0); ft.loops[3][uv_k].uv = (u0, 1.0 - v0)
        for va, vb, vc, vd in [(b0, b1, t1, t0), (b1, b2, t2, t1), (b2, b3, t3, t2), (b3, b0, t0, t3)]:
            fs = bm_k.faces.new((va, vb, vc, vd)); fs.smooth = False
            for lp in fs.loops: lp[uv_k].uv = (0.004, 0.004)
    bmesh.ops.recalc_face_normals(bm_k, faces=bm_k.faces)
    mk = bpy.data.meshes.new("TP_Keys_Mesh"); bm_k.to_mesh(mk); bm_k.free()
    ok = bpy.data.objects.new("TP_Keycaps", mk); ok.data.materials.append(mats["keycap"]); ok.parent = root; link_obj(ok, col)

    make_rounded_plate("TP_PadFrame", 1.32, 0.82, 0.008, 0.032, mats["bezel"], col, root, (0, -0.58, T * 0.5 - 0.003), bevel_w=0.002)
    make_rounded_plate("TP_Touchpad", 1.295, 0.795, 0.010, 0.028, mats["trackpad"], col, root, (0, -0.58, T * 0.5 - 0.001), bevel_w=0.003)

    bm_lg = bmesh.new(); uv_lg = bm_lg.loops.layers.uv.new("UVMap"); lw, lh = 0.54, 0.135
    flg = bm_lg.faces.new((bm_lg.verts.new((-lw * 0.5, -lh * 0.5, 0)), bm_lg.verts.new((lw * 0.5, -lh * 0.5, 0)),
                           bm_lg.verts.new((lw * 0.5, lh * 0.5, 0)), bm_lg.verts.new((-lw * 0.5, lh * 0.5, 0))))
    flg.loops[0][uv_lg].uv = (0, 0); flg.loops[1][uv_lg].uv = (1, 0); flg.loops[2][uv_lg].uv = (1, 1); flg.loops[3][uv_lg].uv = (0, 1)
    mlg = bpy.data.meshes.new("TP_Logo_Mesh"); bm_lg.to_mesh(mlg); bm_lg.free()
    olg = bpy.data.objects.new("TP_Logo", mlg); olg.data.materials.append(mats["logo"])
    olg.parent = root; olg.location = (1.10, -0.78, T * 0.5 + 0.0035); link_obj(olg, col)

    bm_h = bmesh.new(); bmesh.ops.create_cone(bm_h, cap_ends=True, segments=32, radius1=0.040, radius2=0.040, depth=2.32)
    bmesh.ops.rotate(bm_h, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi * 0.5, 3, "Y"), verts=bm_h.verts)
    mh = bpy.data.meshes.new("TP_Hinge_Mesh"); bm_h.to_mesh(mh); bm_h.free(); set_smooth(mh, True)
    oh = bpy.data.objects.new("TP_Hinge", mh); oh.data.materials.append(mats["hinge"])
    oh.parent = root; oh.location = (0, D * 0.5 - 0.03, T * 0.5 + 0.012); link_obj(oh, col)

    lid_pivot = bpy.data.objects.new("TP_Lid_Pivot", None); lid_pivot.parent = root
    lid_pivot.location = (0, D * 0.5 - 0.02, T * 0.5 + 0.02); lid_pivot.rotation_euler = (math.radians(78.99), 0.0, 0.0)
    link_obj(lid_pivot, col)

    LH, LT = 2.18, 0.042
    lid_holder = bpy.data.objects.new("TP_Lid_Holder", None); lid_holder.parent = lid_pivot
    lid_holder.location = (0, LH * 0.5 + 0.02, 0); link_obj(lid_holder, col)

    build_lid_with_notch("TP_Lid_Shell", W, LH, LT, 0.086, 0.72, 0.026, mats["alu"], col, lid_holder)
    build_lid_with_notch("TP_Lid_Bezel", W - 0.036, LH - 0.036, 0.014, 0.072, 0.66, 0.020, mats["bezel"], col, lid_holder)
    bpy.data.objects.get("TP_Lid_Bezel").location = (0, 0.002, LT * 0.5 + 0.002)

    sw, sh = W - 0.115, LH - 0.145
    bm_s = bmesh.new()
    bm_s.faces.new((bm_s.verts.new((-sw * 0.5, -sh * 0.5, 0)), bm_s.verts.new((sw * 0.5, -sh * 0.5, 0)),
                    bm_s.verts.new((sw * 0.5, sh * 0.5, 0)), bm_s.verts.new((-sw * 0.5, sh * 0.5, 0))))
    ms = bpy.data.meshes.new("TP_Screen_Mesh"); bm_s.to_mesh(ms); bm_s.free()
    os_obj = bpy.data.objects.new("TP_Screen", ms); os_obj.data.materials.append(mats["screen"])
    os_obj.parent = lid_holder; os_obj.location = (0, 0.012, LT * 0.5 + 0.0105); link_obj(os_obj, col)

    for dx, rad, m_use in [(-0.15, 0.014, mats["lens"]), (0.0, 0.020, mats["lens"]), (0.15, 0.009, mats["bezel"])]:
        bm_d = bmesh.new(); bmesh.ops.create_cone(bm_d, cap_ends=True, segments=16, radius1=rad, radius2=rad, depth=0.012)
        md = bpy.data.meshes.new(f"TP_CamDot_{dx:.2f}"); bm_d.to_mesh(md); bm_d.free()
        od = bpy.data.objects.new(f"TP_CamDot_{dx:.2f}", md); od.data.materials.append(m_use)
        od.parent = lid_holder; od.location = (dx, LH * 0.5 - 0.018, LT * 0.5 + 0.009); link_obj(od, col)
    bpy.context.view_layer.update()
    return root


# ---------------------------------------------------------------------------
# V6 MULTI-VIEW DRIFTWOOD + DUAL-FACE PHOTO PROJECTION + MICRO-DISPLACEMENT
# ---------------------------------------------------------------------------
def _laptop_sdf_and_grad(lp, hx, hy, z_lo, z_hi, r=0.14):
    cx, cy, cz = 0.0, 0.0, 0.5 * (z_lo + z_hi)
    ez = 0.5 * (z_hi - z_lo)
    px, py, pz = lp.x - cx, lp.y - cy, lp.z - cz
    qx, qy, qz = abs(px) - (hx - r), abs(py) - (hy - r), abs(pz) - (ez - r)
    ox, oy, oz = max(qx, 0.0), max(qy, 0.0), max(qz, 0.0)
    out_len = math.sqrt(ox * ox + oy * oy + oz * oz)
    in_dist = min(max(qx, qy, qz), 0.0)
    sd = out_len + in_dist - r
    if out_len > 1e-6:
        gx, gy, gz = math.copysign(ox / out_len, px), math.copysign(oy / out_len, py), math.copysign(oz / out_len, pz)
    else:
        if pz < 0.14:
            gx, gy, gz = 0.0, 0.0, -1.0
        elif abs(px) / max(hx, 1e-4) >= abs(py) / max(hy, 1e-4):
            gx, gy, gz = math.copysign(1.0, px), 0.0, 0.0
        else:
            gx, gy, gz = 0.0, math.copysign(1.0, py), 0.0
    return sd, Vector((gx, gy, gz))


def build_driftwood_v6(col, mats, lap_root):
    bpy.ops.import_scene.gltf(filepath=MV_GLB)
    obj = next(o for o in bpy.context.selected_objects if o.type == "MESH")
    obj.name = "Driftwood_Hero"
    obj.data.materials.clear()
    obj.data.materials.append(mats["wood"])
    link_obj(obj, col)

    # First bake raw mesh bounds in local coords so dual-face atlas aligns to 1-2 px!
    verts = obj.data.vertices
    xs = np.array([v.co.x for v in verts], dtype=np.float32)
    ys = np.array([v.co.y for v in verts], dtype=np.float32)
    zs = np.array([v.co.z for v in verts], dtype=np.float32)
    min_x, max_x = float(xs.min()), float(xs.max())
    min_z, max_z = float(zs.min()), float(zs.max())
    span_x = max_x - min_x
    span_z = max_z - min_z

    # Scale & position directly to match reference photo pixel extents AND cradle X9 snugly!
    # Raw MV mesh: X=[-0.999, 0.994] (~1.99), Y=[-0.157, 0.161] (~0.32), Z=[-0.488, 0.479] (~0.97)
    obj.scale = (4.76, 5.45, 4.46)
    obj.location = (0.04, -0.82, 0.14)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    # Apply transform so displacement & saddle SDF work directly in world coordinates
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.transform(bm, matrix=obj.matrix_world, verts=bm.verts)
    obj.location = (0, 0, 0); obj.scale = (1, 1, 1); obj.rotation_euler = (0, 0, 0)
    bm.normal_update()

    # Compute transformed world X, Z bounds for UV projection
    wxs = [v.co.x for v in bm.verts]
    wzs = [v.co.z for v in bm.verts]
    wmin_x, wmax_x = min(wxs), max(wxs)
    wmin_z, wmax_z = min(wzs), max(wzs)
    wspan_x = max(1e-5, wmax_x - wmin_x)
    wspan_z = max(1e-5, wmax_z - wmin_z)

    # Load 2048x1024 height atlas via native Blender image API (row 0 = bottom, V=0!)
    h_bpy = bpy.data.images.load(os.path.join(V6_TEX_DIR, "v6_bark_height.png"), check_existing=True)
    hw, hh = h_bpy.size[0], h_bpy.size[1]
    h_img = np.array(h_bpy.pixels[:], dtype=np.float32).reshape((hh, hw, 4))[:, :, 0]

    mw = lap_root.matrix_world; inv = mw.inverted()

    # 1. Assign razor-sharp dual-face UVs per polygon loop (ZERO stretched seam triangles!)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        is_front = (f.normal.y <= 0.0)
        f.smooth = True
        for lp in f.loops:
            co = lp.vert.co
            u_norm = max(0.0, min(1.0, (co.x - wmin_x) / wspan_x))
            v_norm = max(0.002, min(0.998, (co.z - wmin_z) / wspan_z))
            if is_front:
                u = 0.003 + u_norm * 0.494
            else:
                u = 0.503 + u_norm * 0.494
            lp[uv_layer].uv = (u, v_norm)

    # 2. Real 3D bark micro-displacement from extracted height map (kills soft soapstone clay!)
    disp_amp = 0.064
    for v in bm.verts:
        co = v.co
        # Fade displacement gently near laptop body so micro-relief never clips chassis
        lp = inv @ co
        sd_b, _ = _laptop_sdf_and_grad(lp, 1.59, 1.09, -0.36, 0.14, r=0.14)
        fade = max(0.0, min(1.0, (sd_b - 0.02) / 0.20))
        if fade <= 0.0:
            continue
        u_norm = max(0.0, min(1.0, (co.x - wmin_x) / wspan_x))
        v_norm = max(0.0, min(1.0, (co.z - wmin_z) / wspan_z))
        py = int(round(v_norm * (hh - 1)))
        is_front = (v.normal.y <= 0.0)
        px = int(round((u_norm if is_front else (1.0 + u_norm)) * 0.5 * (hw - 1)))
        px = max(0, min(hw - 1, px)); py = max(0, min(hh - 1, py))
        hval = float(h_img[py, px]) - 0.52
        # Soften displacement slightly on extreme rim silhouette (|ny| small) to keep tips crisp
        rim_w = 0.48 + 0.52 * min(1.0, abs(v.normal.y) * 1.4)
        v.co += v.normal * (hval * disp_amp * fade * rim_w)

    bm.normal_update()

    # 3. Ultra-smooth cosine-bowl concave cradle (wide 0.72 lateral roll = ZERO vertical waterfall cliff!)
    # Never pushes vertices upward through the OLED screen!
    touched = set()
    for v in bm.verts:
        lp = inv @ v.co
        if abs(lp.x) < 2.26 and abs(lp.y) < 1.38 and lp.z > -0.068 and lp.z < 2.42:
            if abs(lp.x) <= 1.58:
                fx = 1.0
            else:
                tx = (2.26 - abs(lp.x)) / 0.68
                fx = tx * tx * (3.0 - 2.0 * tx)
            if abs(lp.y) <= 1.08:
                fy = 1.0
            else:
                ty = (1.38 - abs(lp.y)) / 0.30
                fy = ty * ty * (3.0 - 2.0 * ty)
            w = fx * fy
            if lp.y > 0.78 and lp.z > 0.24:
                target_y = 1.16
                lp.y = lp.y + (target_y - lp.y) * max(w, 0.94 if (abs(lp.x) < 1.60 and lp.y < 1.08) else 0.0)
            else:
                bowl_z = -0.072 - 0.042 * (1.0 - min(1.0, abs(lp.x) / 1.60))
                if lp.z > bowl_z:
                    # Smoothly curl down into the saddle without any sheer vertical wall!
                    ease = w if not (abs(lp.x) < 1.58 and abs(lp.y) < 1.08) else 1.0
                    lp.z = lp.z + (bowl_z - lp.z) * ease
            v.co = mw @ lp
            touched.add(v)

    if touched:
        for _ in range(5):
            deltas = {}
            for v in touched:
                if v.link_edges:
                    avg = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / float(len(v.link_edges))
                    deltas[v] = (avg - v.co) * 0.32
            for v, d in deltas.items():
                v.co += d

    # Edge-safe clamp strictly downward (zero upward spikes, zero residual laptop intersections!)
    for _ in range(8):
        moved = 0
        for e in bm.edges:
            va, vb = e.verts[0], e.verts[1]
            a = inv @ va.co; b = inv @ vb.co
            hit = False
            for k in range(1, 10):
                p = a.lerp(b, k / 10.0)
                if abs(p.x) < 1.59 and abs(p.y) < 1.09 and -0.048 < p.z < 2.36:
                    hit = True; break
            if hit:
                for v_i, l_i in ((va, a), (vb, b)):
                    if abs(l_i.x) < 1.62 and abs(l_i.y) < 1.12 and l_i.z > -0.062:
                        if l_i.y > 0.80 and l_i.z > 0.25:
                            l_i.y = max(l_i.y, 1.16)
                        else:
                            l_i.z = min(l_i.z, -0.072)
                        v_i.co = mw @ l_i
                        moved += 1
        if moved == 0:
            break

    for v in bm.verts:
        lp = inv @ v.co
        if abs(lp.x) < 1.58 and abs(lp.y) < 1.08 and -0.048 < lp.z < 2.36:
            lp.z = -0.075
            v.co = mw @ lp

    edge_hits = 0
    for e in bm.edges:
        a = inv @ e.verts[0].co; b = inv @ e.verts[1].co
        for k in range(1, 10):
            p = a.lerp(b, k / 10.0)
            if (abs(p.x) < 1.555 and abs(p.y) < 1.055 and -0.040 < p.z < 0.14) or \
               (abs(p.x) < 1.555 and abs(p.y - 0.88) < 0.10 and 0.0 < p.z < 2.32):
                edge_hits += 1; break
    print(f"V6_SADDLE_AUDIT: verts={len(bm.verts):,} | touched={len(touched):,} | edge_hits_in_laptop={edge_hits}")
    print(f"V6_WOOD_BOUNDS: X=[{wmin_x:.2f},{wmax_x:.2f}] Z=[{wmin_z:.2f},{wmax_z:.2f}]")

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    set_smooth(obj.data, True)
    return obj


# ---------------------------------------------------------------------------
# RAYCASTED FLORA + ZERO-DAYLIGHT MOSSY CRADLE BOLSTER!
# ---------------------------------------------------------------------------
def raycast_on_obj(obj, origin, direction, max_dist=10.0):
    inv = obj.matrix_world.inverted()
    hit, loc, norm, _ = obj.ray_cast(inv @ Vector(origin), (inv.to_3x3() @ Vector(direction)).normalized(), distance=max_dist)
    if hit: return obj.matrix_world @ loc, (obj.matrix_world.to_3x3() @ norm).normalized()
    return None, None


def is_inside_laptop(world_pt, lap_inv, margin=0.06):
    lp = lap_inv @ Vector(world_pt)
    return abs(lp.x) < (1.56 + margin) and abs(lp.y) < (1.06 + margin) and -0.04 < lp.z < 2.34


def add_curved_blade(bm, base, direction, length, width, arch=0.25):
    d = direction.normalized(); up = Vector((0, 0, 1)) if abs(d.z) < 0.92 else Vector((1, 0, 0))
    side = d.cross(up).normalized(); bd = side.cross(d).normalized()
    if bd.z < 0: bd = -bd
    p1 = base + d * (length * 0.52) + bd * (length * arch * 0.35)
    p2 = base + d * length - bd * (length * arch * 0.35)
    v0l = bm.verts.new(base - side * width * 0.5); v0r = bm.verts.new(base + side * width * 0.5)
    v1l = bm.verts.new(p1 - side * width * 0.38); v1r = bm.verts.new(p1 + side * width * 0.38)
    vt = bm.verts.new(p2)
    bm.faces.new((v0l, v0r, v1r, v1l)).smooth = True; bm.faces.new((v1l, v1r, vt)).smooth = True


def add_tube(bm, pts, r_start, r_end, n_rad=6):
    pts = [Vector(p) for p in pts]
    if len(pts) < 2: return
    _, ns, bs = parallel_transport_frames(pts); rings = []
    for i, p in enumerate(pts):
        t = i / float(len(pts) - 1); r = r_start * (1.0 - t) + r_end * t
        rings.append([bm.verts.new(p + ns[i] * (math.cos(2 * math.pi * j / n_rad) * r) + bs[i] * (math.sin(2 * math.pi * j / n_rad) * r)) for j in range(n_rad)])
    for i in range(len(pts) - 1):
        for j in range(n_rad):
            jn = (j + 1) % n_rad
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j])).smooth = True
    bm.faces.new(rings[-1]).smooth = True


def add_cupped_flower(bm_p, bm_c, pos, normal, radius=0.055, n_petals=5, cup=0.45, twist=0.0):
    n = normal.normalized(); ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u = n.cross(ref).normalized(); v = n.cross(u).normalized()
    for p in range(n_petals):
        a = twist + p * (2.0 * math.pi / n_petals)
        dp = u * math.cos(a) + v * math.sin(a); sp = -u * math.sin(a) + v * math.cos(a); pw = radius * 0.44
        bm_p.faces.new((bm_p.verts.new(pos + dp * (radius * 0.14)), bm_p.verts.new(pos + dp * (radius * 0.56) + n * (radius * cup * 0.45) + sp * pw),
                        bm_p.verts.new(pos + dp * radius + n * (radius * cup * 0.72)), bm_p.verts.new(pos + dp * (radius * 0.56) + n * (radius * cup * 0.45) - sp * pw))).smooth = True
    if bm_c is not None:
        bmesh.ops.create_icosphere(bm_c, subdivisions=1, radius=1.0, matrix=Matrix.Translation(pos + n * (radius * 0.18)) @ Matrix.Scale(radius * 0.22, 4))


def build_flora_and_nest(col, mats, wood_obj, lap_root):
    rng = random.Random(2026); mw = lap_root.matrix_world; lap_inv = mw.inverted()
    bm_pad = bmesh.new(); bms_m = [bmesh.new() for _ in range(4)]; mkeys = ["moss_dark", "moss_mid", "moss_bright", "moss_gold"]
    anchors = []

    # 1. ORGANIC ZERO-DAYLIGHT MOSSY CRADLE NEST (smooth rounded bolsters + lush left bank curtain!)
    nest_pts_local = []
    for ix in np.linspace(-1.38, 1.38, 13):
        for iy in np.linspace(-0.84, 0.82, 7):
            is_rim = (abs(ix) > 0.90 or iy < -0.44 or iy > 0.44)
            z_top = -0.068 + rng.uniform(-0.024, 0.014)
            thick = rng.uniform(0.14, 0.22)
            rad = rng.uniform(0.10, 0.16) * (0.95 if is_rim else 1.25)
            lp_c = Vector((float(ix) + rng.uniform(-0.10, 0.10), float(iy) + rng.uniform(-0.09, 0.09), z_top - thick * 0.58))
            wc = mw @ lp_c
            m = Matrix.Translation(wc) @ Matrix.Diagonal((rad * 1.15, rad * 1.05, thick * 0.62, 1.0))
            res = bmesh.ops.create_icosphere(bm_pad, subdivisions=2, radius=1.0, matrix=m)
            for v in res["verts"]:
                v.co += Vector((rng.uniform(-0.022, 0.022), rng.uniform(-0.022, 0.022), rng.uniform(-0.022, 0.018)))
                vlp = lap_inv @ v.co
                if vlp.z > -0.050 and abs(vlp.x) < 1.58 and abs(vlp.y) < 1.08:
                    vlp.z = -0.052
                    v.co = mw @ vlp
            if is_rim:
                nest_pts_local.append(Vector((float(ix), float(iy), z_top)))

    # Flattened velvety inner-left moss slope blanket (zero round green berry spheres!)
    for ix in np.linspace(-2.08, -1.62, 6):
        for iz in np.linspace(-0.04, 0.94, 8):
            iy = rng.uniform(-0.84, -0.08)
            wc = mw @ Vector((float(ix), iy, float(iz)))
            nest_pts_local.append(Vector((float(ix), iy, float(iz))))
            rad = rng.uniform(0.036, 0.064)
            m = Matrix.Translation(wc) @ Matrix.Diagonal((rad * 1.15, rad * 0.44, rad * 1.10, 1.0))
            bmesh.ops.create_icosphere(bm_pad, subdivisions=1, radius=1.0, matrix=m)

    # Dense organic moss blades curling up around the bevel & inner-left bank (strictly clears OLED!)
    for lp_a in nest_pts_local:
        n_blades = 44 if lp_a.x < -1.55 else 42
        for _ in range(n_blades):
            off_l = Vector((rng.uniform(-0.20, 0.20), rng.uniform(-0.20, 0.20), rng.uniform(-0.06, 0.02)))
            base_l = lp_a + off_l
            base_w = mw @ base_l
            if lp_a.x < -1.55:
                out_dir_l = Vector((rng.uniform(-0.35, 0.55), rng.uniform(-0.75, -0.15), rng.uniform(0.35, 0.95))).normalized()
            else:
                out_dir_l = Vector((
                    (0.55 * math.copysign(1.0, base_l.x) if abs(base_l.x) > 1.08 else rng.uniform(-0.5, 0.5)),
                    (-0.68 if base_l.y < -0.52 else (0.68 if base_l.y > 0.52 else rng.uniform(-0.4, 0.4))),
                    rng.uniform(0.28, 0.96),
                )).normalized()
            out_dir_w = (mw.to_3x3() @ out_dir_l).normalized()
            ln = rng.uniform(0.085, 0.165)
            tip_l = lap_inv @ (base_w + out_dir_w * ln)
            # Strict clearance around top deck AND entire raised OLED screen face
            if abs(tip_l.x) < 1.62 and abs(tip_l.y) < 1.12 and tip_l.z > -0.028:
                continue
            bm_s = bms_m[rng.choices([0, 1, 2, 3], weights=[0.28, 0.34, 0.26, 0.12])[0]]
            add_curved_blade(bm_s, base_w, out_dir_w, ln, rng.uniform(0.022, 0.042), arch=rng.uniform(0.32, 0.78))

    # 2. Lush raycasted driftwood moss banks matching reference photo
    moss_zones = [
        (-3.65, -2.55, -1.65, -0.45, 32, 28, 1.00),
        (-2.45, -1.25, -1.75, -0.25, 76, 32, 1.18),
        (-1.25,  0.65, -1.85, -0.45, 58, 28, 1.12),
        ( 0.65,  2.35, -1.85, -0.45, 58, 28, 1.12),
        ( 2.35,  3.65, -1.65, -0.35, 72, 32, 1.18),
        ( 3.25,  4.25, -1.45, -0.45, 28, 26, 0.98),
    ]
    for x0, x1, y0, y1, npads, tmult, sc in moss_zones:
        for _ in range(npads):
            hit, nrm = raycast_on_obj(wood_obj, (rng.uniform(x0, x1), rng.uniform(y0, y1), 4.0), (0, 0, -1), 9.0)
            if hit is None or nrm.z < -0.10 or is_inside_laptop(hit, lap_inv, 0.06): continue
            anchors.append((hit, nrm, sc, tmult))
            rad = rng.uniform(0.088, 0.148) * sc
            m = Matrix.Translation(hit - nrm * (rad * 0.25)) @ Matrix.Diagonal((rad * 1.18, rad * 1.05, rad * 0.48, 1.0))
            res = bmesh.ops.create_icosphere(bm_pad, subdivisions=1, radius=1.0, matrix=m)
            for v in res["verts"]: v.co += Vector((rng.uniform(-0.022, 0.022), rng.uniform(-0.022, 0.022), rng.uniform(-0.015, 0.026)))

    bmesh.ops.recalc_face_normals(bm_pad, faces=bm_pad.faces)
    mpad = bpy.data.meshes.new("Moss_Cushions_Mesh"); bm_pad.to_mesh(mpad); bm_pad.free()
    opad = bpy.data.objects.new("Moss_Cushions", mpad); opad.data.materials.append(mats["moss_pad"]); link_obj(opad, col)

    for hit, nrm, sc, tmult in anchors:
        for _ in range(tmult):
            ang = rng.uniform(0, 2 * math.pi); dist = rng.uniform(0.0, 0.24) * sc
            ref = Vector((1, 0, 0)) if abs(nrm.x) < 0.85 else Vector((0, 1, 0))
            u = nrm.cross(ref).normalized(); v = nrm.cross(u).normalized()
            p = hit + u * (math.cos(ang) * dist) + v * (math.sin(ang) * dist)
            h2, n2 = raycast_on_obj(wood_obj, p + Vector((0, 0, 0.45)), (0, 0, -1), 1.2)
            base = (h2 if h2 is not None else p) - Vector((0, 0, 0.01))
            if is_inside_laptop(base, lap_inv, 0.08): continue
            up = n2 if n2 is not None else nrm
            bm_s = bms_m[rng.choices([0, 1, 2, 3], weights=[0.24, 0.34, 0.28, 0.14])[0]]
            for _ in range(rng.randint(4, 6)):
                ba = rng.uniform(0, 2 * math.pi); tilt = rng.uniform(0.28, 0.92)
                db = (up * (1.0 - tilt * 0.42) + u * (math.cos(ba) * tilt) + v * (math.sin(ba) * tilt)).normalized()
                ln = rng.uniform(0.068, 0.148) * sc
                if is_inside_laptop(base + db * ln, lap_inv, 0.06): continue
                add_curved_blade(bm_s, base, db, ln, rng.uniform(0.022, 0.038), arch=rng.uniform(0.32, 0.72))
    for i, bm_m in enumerate(bms_m):
        mm = bpy.data.meshes.new(f"Moss_Tufts_{i}_Mesh"); bm_m.to_mesh(mm); bm_m.free(); set_smooth(mm, True)
        om = bpy.data.objects.new(f"Moss_Tufts_{i}", mm); om.data.materials.append(mats[mkeys[i]]); link_obj(om, col)

    # Compact rounded starburst pine-tufts (144 fine needles/head)
    bm_stems = bmesh.new(); bm_needles = bmesh.new()
    starbursts = [
        (-3.28, -0.95, 0.42, 0.42), (-2.90, -0.92, 0.38, 0.40), (-2.55, -0.88, 0.34, 0.36), (-3.52, -0.98, 0.38, 0.34),
        (-1.98, -0.78, 0.56, 0.44), (-1.62, -0.66, 0.66, 0.48), (-1.38, -0.56, 0.52, 0.42),
        (-1.82, -0.88, 0.42, 0.40), (-2.24, -0.82, 0.46, 0.40),
        ( 2.48, -0.88, 0.48, 0.42), ( 2.86, -0.78, 0.58, 0.44), ( 3.18, -0.88, 0.46, 0.36),
        ( 2.32, -0.96, 0.38, 0.34), ( 3.42, -0.86, 0.40, 0.32), ( 2.68, -1.02, 0.34, 0.32),
    ]
    for sx, sy, sh, tr in starbursts:
        hit, _ = raycast_on_obj(wood_obj, (sx, sy, 4.0), (0, 0, -1), 9.0)
        if hit is None or is_inside_laptop(hit, lap_inv, 0.08): continue
        lx, ly = rng.uniform(-0.10, 0.10), rng.uniform(-0.10, 0.12)
        p0 = hit - Vector((0, 0, 0.04)); p1 = hit + Vector((lx * 0.4, ly * 0.4, sh * 0.48)); p2 = hit + Vector((lx, ly, sh))
        if is_inside_laptop(p2, lap_inv, 0.22): p2.x += -0.42 if p2.x < 0 else 0.42
        add_tube(bm_stems, catmull_rom_chain([p0, p1, p2], 5), 0.015, 0.008, 6)
        for _ in range(144):
            phi = rng.uniform(0.0, 2.0 * math.pi); elev = rng.uniform(-0.45, 1.25)
            d = Vector((math.cos(phi) * math.cos(elev), math.sin(phi) * math.cos(elev), math.sin(elev))).normalized()
            add_curved_blade(bm_needles, p2, d, tr * rng.uniform(0.58, 1.05), rng.uniform(0.014, 0.024), arch=rng.uniform(0.24, 0.52))

    bm_white = bmesh.new(); bm_blush = bmesh.new(); bm_cream = bmesh.new()
    bm_coral = bmesh.new(); bm_amber_p = bmesh.new(); bm_gold = bmesh.new()
    bb_bases = [
        (-3.45, -0.88, 0.42), (-2.88, -0.84, 0.52), (-2.32, -0.78, 0.56), (-1.82, -0.72, 0.62),
        (-1.48, -0.58, 0.66), (-1.28, -0.54, 0.58), (-2.05, -0.82, 0.48),
        ( 2.52, -0.78, 0.48), ( 2.88, -0.72, 0.58), ( 3.32, -0.82, 0.48), ( 3.72, -0.88, 0.42), ( 4.02, -0.88, 0.38),
    ]
    for bx, by, bh in bb_bases:
        hit, _ = raycast_on_obj(wood_obj, (bx, by, 4.0), (0, 0, -1), 9.0)
        if hit is None or is_inside_laptop(hit, lap_inv, 0.10): continue
        dm = Vector((rng.uniform(-0.24, 0.24), rng.uniform(-0.14, 0.18), 1.0)).normalized()
        tm = hit + dm * bh; mm = hit + dm * (bh * 0.5)
        add_tube(bm_stems, catmull_rom_chain([hit, mm, tm], 4), 0.008, 0.004, 5)
        for _ in range(rng.randint(7, 9)):
            anc = hit.lerp(tm, rng.uniform(0.42, 0.96))
            st = anc + Vector((rng.uniform(-0.32, 0.32), rng.uniform(-0.20, 0.20), rng.uniform(0.14, 0.32)))
            if is_inside_laptop(st, lap_inv, 0.16): continue
            add_tube(bm_stems, [anc, st], 0.0045, 0.0022, 4)
            for _ in range(rng.randint(4, 6)):
                fp = st + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.08, 0.08), rng.uniform(-0.06, 0.10)))
                if is_inside_laptop(fp, lap_inv, 0.14): continue
                add_cupped_flower(bm_white, bm_gold, fp, Vector((rng.uniform(-0.5, 0.5), -0.8, 0.5)).normalized(), rng.uniform(0.036, 0.060), 5, 0.52, rng.uniform(0, 6.28))

    for px, py in [(-1.55, -1.12), (-1.42, -1.04), (-1.75, -1.02), (-1.35, -1.24), (-1.82, -1.22),
                   (2.42, -1.08), (2.62, -1.02), (2.82, -1.12), (2.32, -1.16), (3.02, -0.98), (3.18, -0.92)]:
        hit, nrm = raycast_on_obj(wood_obj, (px, py, 3.0), (0, 0, -1), 8.0)
        if hit is None or is_inside_laptop(hit, lap_inv, 0.24): continue
        for _ in range(rng.randint(2, 4)):
            off = Vector((rng.uniform(-0.10, 0.10), rng.uniform(-0.08, 0.08), rng.uniform(0.05, 0.15)))
            if is_inside_laptop(hit + off, lap_inv, 0.18): continue
            add_cupped_flower(bm_blush if rng.random() < 0.72 else bm_cream, bm_gold, hit + off, (nrm + Vector((rng.uniform(-0.35, 0.35), -0.55, 0.45))).normalized(), rng.uniform(0.065, 0.105), 5, 0.42, rng.uniform(0, 6.28))

    for bx, by, bz in [(-3.62, -0.78, 2.15), (-3.32, -0.62, 1.98), (-3.85, -0.72, 1.88)]:
        hit, _ = raycast_on_obj(wood_obj, (bx, by, 3.0), (0, 0, -1), 8.0)
        base = hit if hit is not None else Vector((bx, by, 1.25)); top = Vector((bx, by, bz))
        add_tube(bm_stems, [base, base.lerp(top, 0.5) + Vector((-0.05, 0, 0.08)), top], 0.008, 0.005, 5)
        bmesh.ops.create_icosphere(bm_coral, subdivisions=2, radius=0.052, matrix=Matrix.Translation(top))
    for i in range(6):
        add_cupped_flower(bm_amber_p, bm_gold, Vector((-4.15, -1.32, 1.52)), Vector((-0.15, -0.85, 0.45)), 0.22, 5, 0.65, i * 0.2)

    bm_twigs = bmesh.new()
    for tx, ty, tz, dx, dy, dz, ln in [(-3.65, -1.32, 1.00, -0.7, -0.2, -0.5, 0.48), (-3.25, -1.24, 0.72, -0.5, -0.3, -0.6, 0.42),
                                       (3.12, -1.16, -0.45, 0.5, -0.2, -0.5, 0.44), (3.44, -1.04, 0.42, 0.7, -0.1, -0.2, 0.42)]:
        p0 = Vector((tx, ty, tz)); d = Vector((dx, dy, dz)).normalized()
        pts = [p0, p0 + d * (ln * 0.5) + Vector((0, -0.05, -0.04)), p0 + d * ln + Vector((0.04, 0.02, 0.05))]
        add_tube(bm_twigs, catmull_rom_chain(pts, 4), 0.011, 0.003, 5)
        for s_idx in range(1, 6):
            st = s_idx / 6.0; sp = p0.lerp(pts[-1], st)
            for ss in (-1, 1):
                add_curved_blade(bm_twigs, sp, (Vector((d.y * ss, -d.x * ss, 0.25)) + d * 0.35).normalized(), 0.095 * (1.0 - st * 0.4), 0.022, 0.3)

    for name, bm_b, mk in [("Flora_Stems", bm_stems, "stem"), ("Flora_Needles", bm_needles, "needle"), ("Flora_BabysBreath", bm_white, "petal_white"),
                           ("Flora_BlushFlowers", bm_blush, "petal_blush"), ("Flora_CreamFlowers", bm_cream, "petal_cream"),
                           ("Flora_CoralBuds", bm_coral, "petal_coral"), ("Flora_AmberOrchid", bm_amber_p, "petal_amber"),
                           ("Flora_Stamens", bm_gold, "stamen_gold"), ("Flora_DryTwigs", bm_twigs, "twig")]:
        m = bpy.data.meshes.new(name + "_Mesh"); bm_b.to_mesh(m); bm_b.free(); set_smooth(m, True)
        o = bpy.data.objects.new(name, m); o.data.materials.append(mats[mk]); link_obj(o, col)


def make_cambered_wing(name, width, height, uv_mode, side_sign, mat, col, parent):
    bm = bmesh.new(); uv_l = bm.loops.layers.uv.new("UVMap"); nx, ny = 10, 10; grid = []
    for iy in range(ny + 1):
        v = iy / float(ny); row = []
        for ix in range(nx + 1):
            u = ix / float(nx); x = side_sign * u * width
            y = (v - (0.18 if uv_mode == "fore" else 0.78)) * height
            camber = (math.sin(u * math.pi) * 0.032 + math.sin(v * math.pi) * 0.018 * u) if uv_mode == "fore" else (math.sin(u * math.pi) * 0.022 - math.sin(v * math.pi) * 0.012 * u)
            row.append((bm.verts.new((x, y, camber)), u, v))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            v00, u00, w00 = grid[iy][ix]; v10, u10, w10 = grid[iy][ix + 1]
            v11, u11, w11 = grid[iy + 1][ix + 1]; v01, u01, w01 = grid[iy + 1][ix]
            verts = (v00, v10, v11, v01) if side_sign > 0 else (v00, v01, v11, v10)
            uvs = ((u00, w00), (u10, w10), (u11, w11), (u01, w01)) if side_sign > 0 else ((u00, w00), (u01, w01), (u11, w11), (u10, w10))
            f = bm.faces.new(verts); f.smooth = True
            for lp, uv in zip(f.loops, uvs): lp[uv_l].uv = uv
    mesh = bpy.data.meshes.new(name + "_Mesh"); bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh); obj.data.materials.append(mat); obj.parent = parent; link_obj(obj, col); return obj


def build_butterfly(col, mats):
    root = bpy.data.objects.new("Butterfly_Root", None)
    root.location = Vector((-2.50, -1.86, 1.18))
    root.scale = (1.02, 1.02, 1.02)
    root.rotation_euler = (math.radians(72.0), math.radians(-14.0), math.radians(18.0))
    link_obj(root, col)

    bm_b = bmesh.new()
    bmesh.ops.create_icosphere(bm_b, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0, 0.02, 0)) @ Matrix.Diagonal((0.036, 0.088, 0.040, 1.0)))
    bmesh.ops.create_icosphere(bm_b, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0, 0.125, 0.008)) @ Matrix.Diagonal((0.030, 0.028, 0.028, 1.0)))
    add_tube(bm_b, [(0, -0.04, -0.005), (0, -0.13, -0.016), (0, -0.22, -0.012), (0, -0.28, -0.002)], 0.028, 0.010, 10)
    for sx in (-1, 1):
        apts = [Vector((sx * 0.010, 0.145, 0.020)), Vector((sx * 0.055, 0.215, 0.055)), Vector((sx * 0.105, 0.285, 0.082))]
        add_tube(bm_b, catmull_rom_chain(apts, 4), 0.004, 0.0028, 6)
        bmesh.ops.create_icosphere(bm_b, subdivisions=1, radius=1.0, matrix=Matrix.Translation(apts[-1]) @ Matrix.Diagonal((0.007, 0.014, 0.007, 1.0)))
    mb = bpy.data.meshes.new("Butterfly_Body_Mesh"); bm_b.to_mesh(mb); bm_b.free(); set_smooth(mb, True)
    ob = bpy.data.objects.new("Butterfly_Body", mb); ob.data.materials.append(mats["bf_body"]); ob.parent = root; link_obj(ob, col)
    for side, sgn, dihed, sweep in [("L", -1.0, 14.0, 4.0), ("R", 1.0, 20.0, -3.0)]:
        pf = bpy.data.objects.new(f"BF_Wing_Fore_{side}_Pivot", None); pf.parent = root
        pf.location = (sgn * 0.024, 0.045, 0.016); pf.rotation_euler = (math.radians(8.0), math.radians(-sgn * dihed), math.radians(sweep)); link_obj(pf, col)
        make_cambered_wing(f"BF_Forewing_{side}", 0.44, 0.42, "fore", sgn, mats["bf_fore"], col, pf)
        ph = bpy.data.objects.new(f"BF_Wing_Hind_{side}_Pivot", None); ph.parent = root
        ph.location = (sgn * 0.022, -0.018, 0.006); ph.rotation_euler = (math.radians(2.0), math.radians(-sgn * (dihed - 7.0)), math.radians(sweep)); link_obj(ph, col)
        make_cambered_wing(f"BF_Hindwing_{side}", 0.34, 0.34, "hind", sgn, mats["bf_hind"], col, ph)


def make_fractured_crystal_mesh(name, radius, seed, squash=(1.0, 1.0, 1.0), n_cuts=10):
    rng = random.Random(seed); bm = bmesh.new()
    for si in range(2 if radius > 0.20 else 1):
        bmt = bmesh.new(); r_s = radius * (1.0 if si == 0 else rng.uniform(0.55, 0.72))
        bmesh.ops.create_icosphere(bmt, subdivisions=2, radius=r_s * 1.28)
        for _ in range(n_cuts):
            th = rng.uniform(0, 2 * math.pi); ph = math.acos(rng.uniform(-1, 1))
            n = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph))).normalized()
            bmesh.ops.bisect_plane(bmt, geom=bmt.verts[:] + bmt.edges[:] + bmt.faces[:], plane_co=n * (r_s * rng.uniform(0.70, 1.05)), plane_no=n, clear_outer=True)
        res = bmesh.ops.convex_hull(bmt, input=bmt.verts[:], use_existing_faces=False)
        unused = [e for e in res.get("geom_unused", []) if e.is_valid]
        if unused: bmesh.ops.delete(bmt, geom=unused, context="VERTS")
        bmesh.ops.scale(bmt, vec=squash, verts=bmt.verts[:])
        if si > 0:
            off = Vector((rng.uniform(-0.35, 0.35) * radius, rng.uniform(-0.25, 0.25) * radius, rng.uniform(-0.28, 0.28) * radius))
            rot = Euler((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))).to_matrix().to_4x4()
            bmesh.ops.transform(bmt, matrix=Matrix.Translation(off) @ rot, verts=bmt.verts[:])
        bmesh.ops.bevel(bmt, geom=bmt.edges[:], offset=r_s * 0.038, segments=1, affect="EDGES", clamp_overlap=True)
        vmap = {v: bm.verts.new(v.co) for v in bmt.verts}
        for f in bmt.faces:
            try: bm.faces.new([vmap[v] for v in f.verts]).smooth = False
            except ValueError: pass
        bmt.free()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh"); bm.to_mesh(mesh); bm.free(); set_smooth(mesh, False); return mesh


def build_crystals(col, mats):
    rng = random.Random(777)
    amber_specs = [
        ("Amber_Hero_Bottom",     (-0.22, -1.72, -1.66), 0.34, (1.10, 0.92, 1.08), (18, 24, 32), False),
        ("Amber_Bottom_Left1",    (-1.48, -1.62, -1.32), 0.24, (1.05, 0.90, 1.12), (42, -18, 15), False),
        ("Amber_Bottom_Left2",    (-1.90, -1.52, -1.00), 0.16, (1.18, 0.85, 0.96), (12, 48, 65), False),
        ("Amber_Float_Right",     ( 2.94, -1.34, -1.68), 0.20, (1.15, 0.92, 1.04), (28, -32, 40), True),
        ("Amber_Float_Right_Sm",  ( 3.08, -1.24, -1.98), 0.08, (0.95, 0.88, 1.22), (65, 12, -25), True),
        ("Amber_Float_Left1",     (-3.16, -1.42, -0.78), 0.13, (0.92, 0.85, 1.28), (22, 54, -18), True),
        ("Amber_Float_Left2",     (-3.10, -1.38, -1.10), 0.10, (1.12, 0.86, 0.95), (-30, 18, 50), True),
        ("Amber_Top_Left_Hollow", (-3.92, -1.58,  1.48), 0.20, (1.22, 0.90, 0.90), (15, -24, 35), False),
        ("Amber_Behind_Screen",   (-1.62, -0.68,  0.14), 0.19, (0.95, 0.86, 1.24), (-18, 22, 10), False),
        ("Amber_Belly_Right",     ( 1.04, -1.58, -1.78), 0.16, (1.08, 0.92, 0.95), (35, 10, -40), False),
        ("Amber_Mid_Left_Glow",   (-2.26, -1.52, -0.60), 0.14, (1.02, 0.92, 1.18), (48, -12, 30), False),
    ]
    for i, (nm, pos, r, sq, rot, is_flt) in enumerate(amber_specs):
        o = bpy.data.objects.new(nm, make_fractured_crystal_mesh(nm, r, 1000 + i * 17, sq, 10))
        o.data.materials.append(mats["crystal_amber"]); o.location = pos
        o.rotation_euler = [math.radians(a) for a in rot]; o["floating"] = is_flt; link_obj(o, col)

    teal_specs = [
        ("Teal_Left_Cluster1", (-3.18, -1.58,  0.12), 0.24, (1.08, 0.90, 1.15), (24, -18, 42), False),
        ("Teal_Left_Cluster2", (-2.52, -1.52,  0.10), 0.22, (0.98, 0.94, 1.10), (-32, 22, 12), False),
        ("Teal_Left_Cluster3", (-3.68, -1.52, -0.49), 0.20, (1.16, 0.88, 0.98), (15, 42, -20), False),
        ("Teal_Left_Cluster4", (-2.44, -1.58, -0.52), 0.19, (1.05, 0.92, 1.05), (-18, -36, 25), False),
        ("Teal_Right_Bulge1",  ( 3.24, -1.48, -1.18), 0.28, (1.12, 0.92, 1.08), (30, 18, -35), False),
        ("Teal_Right_Bulge2",  ( 3.58, -1.42, -0.88), 0.22, (0.95, 0.90, 1.16), (-24, 34, 15), False),
        ("Teal_Right_Bulge3",  ( 2.88, -1.52, -1.32), 0.20, (1.15, 0.88, 0.95), (48, -12, 28), False),
        ("Teal_Under_Belly1",  ( 0.56, -1.58, -1.92), 0.18, (1.28, 0.94, 0.82), (12, 22, -14), False),
        ("Teal_Under_Belly2",  (-0.78, -1.56, -1.76), 0.18, (1.12, 0.92, 0.90), (-16, 40, 32), False),
        ("Teal_Float_Left1",   (-3.72, -1.44, -0.44), 0.18, (0.88, 0.82, 1.24), (18, 36, -24), True),
        ("Teal_Float_Left2",   (-4.06, -1.38,  0.34), 0.12, (1.02, 0.86, 1.18), (-28, 12, 48), True),
        ("Teal_Float_Right1",  ( 3.92, -1.32, -1.12), 0.14, (1.10, 0.88, 1.05), (-14, 28, 52), True),
        ("Teal_Back_Left",     (-2.52, -0.05, -0.22), 0.22, (1.05, 0.90, 1.12), (22, 16, -20), False),
        ("Teal_Back_Right",    ( 3.15, -0.10, -0.58), 0.24, (1.12, 0.92, 1.02), (-18, -24, 30), False),
    ]
    for i, (nm, pos, r, sq, rot, is_flt) in enumerate(teal_specs):
        o = bpy.data.objects.new(nm, make_fractured_crystal_mesh(nm, r, 2000 + i * 23, sq, 10))
        o.data.materials.append(mats["crystal_teal"]); o.location = pos
        o.rotation_euler = [math.radians(a) for a in rot]; o["floating"] = is_flt; link_obj(o, col)

    bm_spl = bmesh.new()
    for x0, x1, y0, y1, z0, z1, cnt in [(-4.85, -3.15, -1.15, -0.35, -0.75, 1.05, 22), (3.55, 4.75, -1.05, -0.35, -1.65, -0.25, 12)]:
        for _ in range(cnt):
            p = Vector((rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1)))
            bmt = bmesh.new(); bmesh.ops.create_icosphere(bmt, subdivisions=1, radius=rng.uniform(0.025, 0.072))
            for v in bmt.verts: v.co.x *= rng.uniform(0.55, 1.35); v.co.y *= rng.uniform(0.45, 1.15); v.co.z *= rng.uniform(0.60, 1.65)
            bmesh.ops.transform(bmt, matrix=Matrix.Translation(p) @ Euler((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))).to_matrix().to_4x4(), verts=bmt.verts)
            vmap = {v: bm_spl.verts.new(v.co) for v in bmt.verts}
            for f in bmt.faces: bm_spl.faces.new([vmap[v] for v in f.verts]).smooth = False
            bmt.free()
    mspl = bpy.data.meshes.new("Floating_Splinters_Mesh"); bm_spl.to_mesh(mspl); bm_spl.free()
    ospl = bpy.data.objects.new("Floating_Slate_Splinters", mspl); ospl.data.materials.append(mats["crystal_slate"])
    ospl["floating"] = True; link_obj(ospl, col)


def build_studio(col, mats):
    bm = bmesh.new(); uv_l = bm.loops.layers.uv.new("UVMap")
    w_half, nx, profile = 52.0, 20, []; floor_z = -3.02
    for i in range(10): profile.append((-18.0 + (i / 9.0) * 30.0, floor_z))
    r_cove, cy_c, cz_c = 6.2, 12.0, floor_z + 6.2
    for i in range(1, 13):
        a = -math.pi * 0.5 + (i / 12.0) * (math.pi * 0.5)
        profile.append((cy_c + math.cos(a) * r_cove, cz_c + math.sin(a) * r_cove))
    for i in range(1, 7): profile.append((cy_c + r_cove, cz_c + i * 2.8))
    rows = [[(bm.verts.new((-w_half + (ix / float(nx)) * 2.0 * w_half, py, pz)), ix / float(nx), pid / float(len(profile) - 1)) for ix in range(nx + 1)] for pid, (py, pz) in enumerate(profile)]
    for r in range(len(rows) - 1):
        for c in range(nx):
            v00, u00, w00 = rows[r][c]; v10, u10, w10 = rows[r][c + 1]
            v11, u11, w11 = rows[r + 1][c + 1]; v01, u01, w01 = rows[r + 1][c]
            f = bm.faces.new((v00, v10, v11, v01)); f.smooth = True
            f.loops[0][uv_l].uv = (u00, w00); f.loops[1][uv_l].uv = (u10, w10); f.loops[2][uv_l].uv = (u11, w11); f.loops[3][uv_l].uv = (u01, w01)
    m = bpy.data.meshes.new("Studio_Cyclorama_Mesh"); bm.to_mesh(m); bm.free()
    oc = bpy.data.objects.new("Studio_Cyclorama", m); oc.data.materials.append(mats["cyce"]); link_obj(oc, col)

    world = bpy.context.scene.world or bpy.data.worlds.new("StudioWorld"); bpy.context.scene.world = world
    with warnings.catch_warnings(): warnings.simplefilter("ignore", DeprecationWarning); world.use_nodes = True
    wnt = world.node_tree; wnt.nodes.clear()
    env_n = wnt.nodes.new("ShaderNodeTexEnvironment"); env_n.image = load_image("studio_softbox.hdr", "Non-Color")
    bg_n = wnt.nodes.new("ShaderNodeBackground"); bg_n.inputs["Strength"].default_value = 0.34
    out_n = wnt.nodes.new("ShaderNodeOutputWorld")
    wnt.links.new(env_n.outputs["Color"], bg_n.inputs["Color"]); wnt.links.new(bg_n.outputs["Background"], out_n.inputs["Surface"])

    m_flag, fnt, fbsdf, fout = new_material("Mat_Screen_Flag"); fnt.nodes.remove(fbsdf)
    em_f = fnt.nodes.new("ShaderNodeEmission"); em_f.inputs["Color"].default_value = (0.50, 0.49, 0.48, 1.0); em_f.inputs["Strength"].default_value = 0.78
    fnt.links.new(em_f.outputs["Emission"], fout.inputs["Surface"])
    bm_fl = bmesh.new()
    bm_fl.faces.new((bm_fl.verts.new((-24.0, -8.5, -2.5)), bm_fl.verts.new((-13.91, -8.5, -2.5)),
                     bm_fl.verts.new((-5.90, -8.5, 4.8)), bm_fl.verts.new((-24.0, -8.5, 4.8))))
    mfl = bpy.data.meshes.new("Screen_Flag_Mesh"); bm_fl.to_mesh(mfl); bm_fl.free()
    ofl = bpy.data.objects.new("Screen_Spec_Flag", mfl); ofl.data.materials.append(m_flag)
    ofl.visible_camera = False; ofl.visible_diffuse = False; ofl.visible_shadow = False; ofl.visible_transmission = False; ofl.visible_glossy = True
    link_obj(ofl, col)

    def add_area(name, loc, target, energy, color, sx, sy=None, spread_deg=85, vis_glossy=True):
        ld = bpy.data.lights.new(name, type="AREA"); ld.energy = energy; ld.color = color
        ld.shape = "RECTANGLE" if sy else "DISK"; ld.size = sx
        if sy: ld.size_y = sy
        try: ld.spread = math.radians(spread_deg)
        except Exception: pass
        lo = bpy.data.objects.new(name, ld); lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        try: lo.visible_glossy = vis_glossy
        except Exception: pass
        link_obj(lo, col); return lo

    add_area("Key_Softbox_UL", (-6.2, -6.2, 7.6), (0.3, -1.0, -0.4), 680, (1.0, 0.96, 0.895), 5.6, 4.8, spread_deg=82)
    add_area("Fill_Cool_R", (8.2, -4.2, 3.0), (0.4, -1.0, 0.0), 210, (0.94, 0.96, 1.0), 5.2, 5.8, spread_deg=98, vis_glossy=False)
    add_area("Rim_Back_Top", (0.2, 5.2, 5.8), (0.0, -0.9, 0.2), 340, (1.0, 0.965, 0.91), 9.2, 3.4, spread_deg=78)
    add_area("Bounce_Warm_Low", (-0.4, -3.6, -2.5), (0.0, -1.0, -1.4), 105, (1.0, 0.84, 0.62), 5.2, 3.2, spread_deg=118, vis_glossy=False)
    add_area("Cyce_Spot_Center", (0.0, 1.2, 4.8), (0.0, 18.2, 0.8), 2950, (1.0, 0.945, 0.86), 13.5, 8.0, spread_deg=100, vis_glossy=False)
    add_area("Cyce_Fill_Right", (8.5, 2.2, 3.6), (6.5, 18.2, 0.4), 1080, (1.0, 0.945, 0.86), 9.6, 6.8, spread_deg=108, vis_glossy=False)


def setup_compositor_bloom():
    s = bpy.context.scene
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ng = bpy.data.node_groups.new("Comp_V6_Bloom", "CompositorNodeTree")
        ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        s.compositing_node_group = ng
        rl = ng.nodes.new("CompositorNodeRLayers"); gl = ng.nodes.new("CompositorNodeGlare")
        if "Type" in gl.inputs:
            try: gl.inputs["Type"].default_value = "Fog Glow"
            except Exception: pass
        if "Threshold" in gl.inputs: gl.inputs["Threshold"].default_value = 1.65
        if "Strength" in gl.inputs: gl.inputs["Strength"].default_value = 0.20
        if "Size" in gl.inputs: gl.inputs["Size"].default_value = 0.60
        out = ng.nodes.new("NodeGroupOutput")
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"]); ng.links.new(gl.outputs["Image"], out.inputs["Image"])


def make_camera(name, loc, target, lens=49.0, fstop=5.6, use_dof=True, col=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0; cd.clip_start = 0.05; cd.clip_end = 120.0
    if use_dof:
        cd.dof.use_dof = True; cd.dof.focus_distance = (Vector(target) - Vector(loc)).length; cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new(name, cd); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    link_obj(co, col); return co


def build_cameras(col):
    cams = {
        "hero":      make_camera("Cam_Hero", (0.0, -20.5, 0.05), (0.0, -0.6, -0.05), 68.0, 5.6, True, col),
        "low":       make_camera("Cam_Portfolio_Low", (0.0, -17.5, -0.78), (0.0, -1.0, -0.25), 58.0, 8.0, False, col),
        "orbit_l":   make_camera("Cam_3Q_Left", (-8.8, -11.4, 2.0), (0.0, -0.8, -0.15), 42.0, 8.0, False, col),
        "orbit_r":   make_camera("Cam_3Q_Right", (9.2, -11.0, 2.2), (0.0, -0.8, -0.15), 42.0, 8.0, False, col),
        "back":      make_camera("Cam_Back", (0.8, 13.8, 2.2), (0.0, -0.8, -0.15), 42.0, 8.0, False, col),
        "laptop":    make_camera("Cam_Laptop", (-0.55, -5.25, 1.38), (0.18, -1.10, -0.68), 48.0, 5.6, True, col),
    }
    bpy.context.scene.camera = cams["hero"]
    return cams


def configure_render(res_x, res_y, samples):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"
    s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.032
    s.cycles.use_denoising = True
    try: s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    s.cycles.max_bounces = 8; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 4
    s.cycles.transmission_bounces = 8; s.cycles.transparent_max_bounces = 8; s.cycles.volume_bounces = 0
    s.render.resolution_x = res_x; s.render.resolution_y = res_y
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    try: s.view_settings.view_transform = "ACES 2.0"
    except Exception: s.view_settings.view_transform = "AgX"
    s.view_settings.exposure = 0.72; s.view_settings.gamma = 1.0


def render_cam(cam, filename, res_x, res_y, samples):
    s = bpy.context.scene; s.camera = cam; s.render.resolution_x = res_x; s.render.resolution_y = res_y
    if s.render.engine == "CYCLES": s.cycles.samples = samples
    elif hasattr(s, "eevee") and hasattr(s.eevee, "taa_render_samples"): s.eevee.taa_render_samples = samples
    s.render.filepath = os.path.join(RENDER_DIR, filename)
    print(f"Rendering {filename} ({res_x}x{res_y} @ {samples} spp)...")
    bpy.ops.render.render(write_still=True)


def export_glb():
    print(f"Exporting V6 GLB -> {GLB_PATH}...")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.data.objects:
        if any(c.name in {"STUDIO_COL", "CAM_COL"} for c in obj.users_collection): continue
        if obj.type in ("MESH", "EMPTY"): obj.select_set(True)
    def set_flat(mname, rgba=None, img_sub=None):
        mat = bpy.data.materials.get(mname)
        if not mat or not mat.node_tree: return
        nt = mat.node_tree; bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf: return
        for lk in list(bsdf.inputs["Base Color"].links): nt.links.remove(lk)
        if img_sub:
            inode = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and img_sub in n.image.name), None)
            if inode: nt.links.new(inode.outputs["Color"], bsdf.inputs["Base Color"])
        elif rgba: bsdf.inputs["Base Color"].default_value = rgba
    # V6 driftwood uses native UV 2K dual-face atlas (exports straight to glTF with zero BOX projection hacks!)
    set_flat("Mat_Driftwood", img_sub="v6_bark_albedo")
    set_flat("Mat_ThinkPad_Alu", rgba=(0.31, 0.295, 0.280, 1.0))
    set_flat("Mat_moss_pad", rgba=(0.08, 0.11, 0.025, 1.0))
    set_flat("Mat_moss_dark", rgba=(0.048, 0.068, 0.010, 1.0))
    set_flat("Mat_moss_mid", rgba=(0.112, 0.164, 0.022, 1.0))
    set_flat("Mat_moss_bright", rgba=(0.235, 0.302, 0.042, 1.0))
    set_flat("Mat_moss_gold", rgba=(0.355, 0.315, 0.052, 1.0))
    set_flat("Mat_Needle_Green", rgba=(0.042, 0.108, 0.020, 1.0))
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=False, export_texcoords=True, export_normals=True,
                              export_materials="EXPORT", export_image_format="AUTO", export_extras=True)
    print(f"V6 GLB exported: {os.path.getsize(GLB_PATH)/1024/1024:.2f} MB")


def main():
    mode = get_cli_mode()
    print(f"=== ThinkPad X9 14 Driftwood V6 Multi-View Photo-Projected Hybrid (mode={mode}) ===")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col_wood = ensure_collection("DRIFTWOOD_COL"); col_lap = ensure_collection("LAPTOP_COL")
    col_flora = ensure_collection("FLORA_COL"); col_bf = ensure_collection("BUTTERFLY_COL")
    col_crys = ensure_collection("CRYSTALS_COL"); col_studio = ensure_collection("STUDIO_COL")
    col_cams = ensure_collection("CAM_COL")

    mats = build_materials()
    lap_root = build_laptop(col_lap, mats)
    wood_obj = build_driftwood_v6(col_wood, mats, lap_root)
    build_flora_and_nest(col_flora, mats, wood_obj, lap_root)
    build_butterfly(col_bf, mats)
    build_crystals(col_crys, mats)
    build_studio(col_studio, mats)
    cams = build_cameras(col_cams)
    setup_compositor_bloom()

    total_v = sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH")
    total_t = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"V6 SCENE BUILT: {len(bpy.data.objects)} objects | {total_v:,} verts | {total_t:,} tris")
    configure_render(1600, 900, 44)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Saved .blend -> {BLEND_PATH}")

    if mode == "full":
        render_cam(cams["hero"], "v6_hero_final.png", 1600, 900, 44)
        render_cam(cams["low"], "v6_portfolio_low.png", 1280, 720, 28)
        render_cam(cams["orbit_l"], "v6_orbit_left.png", 960, 540, 24)
        render_cam(cams["orbit_r"], "v6_orbit_right.png", 960, 540, 24)
        render_cam(cams["back"], "v6_back_view.png", 960, 540, 20)
        render_cam(cams["laptop"], "v6_closeup_laptop.png", 960, 720, 28)
        export_glb()
    elif mode == "eevee_check":
        bpy.context.scene.render.engine = "BLENDER_EEVEE"
        render_cam(cams["hero"], "v6_hero_final.png", 1280, 720, 24)
        render_cam(cams["low"], "v6_portfolio_low.png", 1280, 720, 24)
        render_cam(cams["orbit_r"], "v6_orbit_right.png", 960, 540, 20)
        render_cam(cams["back"], "v6_back_view.png", 960, 540, 20)


if __name__ == "__main__":
    main()
