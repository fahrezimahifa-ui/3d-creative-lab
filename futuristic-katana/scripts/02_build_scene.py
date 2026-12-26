"""
02_build_scene.py
Builds the complete, editable Futuristic_KATANA Blender 5.3.1 EEVEE master scene
from scratch — zero premade assets, zero projected photos, zero external dependencies.

Run: blender --background --python 02_build_scene.py
Outputs: c:/Users/LENOVO/Downloads/Side Projects/Futuristic_KATANA/private/asset.blend
"""

import os
import sys
import json
import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

ROOT = r"c:\Users\LENOVO\Downloads\Side Projects\Futuristic_KATANA"
TEX_DIR = os.path.join(ROOT, "private", "textures")
SCRIPT_DIR = os.path.join(ROOT, "private", "scripts")
BLEND_PATH = os.path.join(ROOT, "private", "asset.blend")

with open(os.path.join(SCRIPT_DIR, "scene_layout.json"), "r", encoding="utf-8") as f:
    CFG = json.load(f)

YAW_RAD = math.radians(CFG["display_transform"]["yaw_deg"])
TILT_RAD = math.radians(CFG["katana"]["tilt_deg"])


# ---------------------------------------------------------------------------
# Helpers: Collections, Meshes, Images, Materials, Drivers
# ---------------------------------------------------------------------------
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_col(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def set_smooth(obj, auto_angle_deg=None):
    mesh = obj.data
    if not isinstance(mesh, bpy.types.Mesh):
        return
    vals = [True] * len(mesh.polygons)
    mesh.polygons.foreach_set("use_smooth", vals)
    mesh.update()


def add_bevel_mod(obj, width=0.002, segments=2, angle_limit_deg=30.0):
    m = obj.modifiers.new(name="Bevel", type="BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle_limit_deg)
    m.harden_normals = False
    return m


def add_box_uv(obj, scale=1.0):
    """Simple clean triplanar/cube projection UV directly in bmesh for tiled props/architecture."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (co.x * scale, co.y * scale)
            elif ax >= ay and ax >= az:
                loop[uv_layer].uv = (co.y * scale, co.z * scale)
            else:
                loop[uv_layer].uv = (co.x * scale, co.z * scale)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def bm_to_obj(bm, name, col, mat=None, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, col)
    if mat is not None:
        if len(obj.data.materials) == 0:
            obj.data.materials.append(mat)
        else:
            obj.data.materials[0] = mat
    if smooth:
        set_smooth(obj)
    return obj


def load_img(filename, colorspace="sRGB"):
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def make_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (260, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def tex_node(nt, filename, colorspace="sRGB", loc=(-500, 0), uv_node=None, ext="REPEAT"):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.location = loc
    n.image = load_img(filename, colorspace)
    n.extension = ext
    if uv_node is not None:
        out_sock = uv_node.outputs["UV"] if "UV" in uv_node.outputs else uv_node.outputs["Vector"]
        nt.links.new(out_sock, n.inputs["Vector"])
    return n


def mapping_node(nt, scale=(1, 1, 1), rot=(0, 0, 0), loc=(-800, 0)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (loc[0] - 200, loc[1])
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = loc
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Rotation"].default_value = rot
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    return mp


def add_driver(target_struct, prop, ctrl_obj, expr, var_defs):
    """
    Attach a Blender driver to target_struct.<prop> driven by CTRL_Animation properties.
    var_defs: list of (var_name, data_path_on_ctrl)
    """
    fc = target_struct.driver_add(prop)
    drv = fc.driver
    drv.type = "SCRIPTED"
    for vname, dpath in var_defs:
        var = drv.variables.new()
        var.name = vname
        var.type = "SINGLE_PROP"
        tgt = var.targets[0]
        tgt.id_type = "OBJECT"
        tgt.id = ctrl_obj
        tgt.data_path = dpath
    drv.expression = expr
    return fc


# ---------------------------------------------------------------------------
# Coordinate curves for Blade & Saya (single source of truth for stand contact!)
# ---------------------------------------------------------------------------
# Sword local frame (before tilt/yaw): X runs left (tip) to right (handle).
# Blade sits from x = -0.450 (tip kissaki) to x = +0.355 (habaki shoulder), length 0.805m.
def blade_spine_z(x):
    """Gentle traditional katana sori curvature in sword-local coords (x in [-0.45, +0.36])."""
    t = (x + 0.450) / 0.805  # 0 at tip, 1 at habaki
    # Belly curves slightly downward around t=0.45, rises softly to tip & tang
    return 0.032 * (2.0 * (t - 0.52) ** 2 - 0.25)


def blade_width(x):
    """Blade height (mune to ha) in sword-local coords (slightly bolder display proportions)."""
    t = max(0.0, min(1.0, (x + 0.450) / 0.805))
    if t < 0.095:
        kt = t / 0.095
        return 0.039 * math.pow(kt, 0.56)
    return 0.039 + 0.0075 * t


def blade_thickness(x):
    t = max(0.0, min(1.0, (x + 0.450) / 0.805))
    if t < 0.095:
        return 0.0078 * (0.35 + 0.65 * (t / 0.095))
    return 0.0078 + 0.0024 * t


def blade_local_bounds(x):
    """Return (z_edge_ha, z_spine_mune) in sword-local coords."""
    z_mune = blade_spine_z(x) + 0.020
    w = blade_width(x)
    return (z_mune - w, z_mune)


def saya_center_z(x):
    """Saya center curve parallel to blade, shifted lower so negative space tapers nicely."""
    t = max(0.0, min(1.0, (x + 0.370) / 0.835))
    return -0.138 + 0.024 * (2.0 * (t - 0.50) ** 2 - 0.25)


def saya_half_h(x):
    t = max(0.0, min(1.0, (x + 0.370) / 0.835))
    return 0.0275 - 0.0030 * t


def saya_half_w(x):
    t = max(0.0, min(1.0, (x + 0.370) / 0.835))
    return 0.0175 - 0.0020 * t


def sword_to_display(pt):
    """Transform sword-local point (tilted +10.6 deg around Y, centered at pivot_local) -> display-local."""
    piv = Vector(CFG["katana"]["pivot_local"])
    m = Matrix.Rotation(-TILT_RAD, 4, "Y")  # +X rises up in +Z!
    return piv + (m @ Vector(pt))


def display_to_world(pt):
    m = Matrix.Rotation(YAW_RAD, 4, "Z")
    return m @ Vector(pt)


def sword_to_world(pt):
    return display_to_world(sword_to_display(pt))


# ---------------------------------------------------------------------------
# Animation Controller Empty (single editable control rig)
# ---------------------------------------------------------------------------
def build_controller(col):
    ctrl = bpy.data.objects.new("CTRL_Animation", None)
    ctrl.empty_display_type = "ARROWS"
    ctrl.empty_display_size = 0.14
    ctrl.location = display_to_world((0.0, -0.45, 0.0))
    link_obj(ctrl, col)

    defs = CFG["loop_defaults"]
    props = [
        ("Loop Frames", int(defs["Loop Frames"]), 24, 1200, "Total frames in one seamless light loop"),
        ("Lantern Variation", float(defs["Lantern Variation"]), 0.0, 0.35, "Amplitude of lantern flicker"),
        ("Blade Shimmer", float(defs["Blade Shimmer"]), 0.0, 0.50, "Amplitude of traveling crimson grain shimmer"),
        ("Scabbard Shimmer", float(defs["Scabbard Shimmer"]), 0.0, 0.50, "Amplitude of glass window filament shimmer"),
        ("Crimson Tint", float(defs["Crimson Tint"]), 0.0, 2.0, "Crimson saturation/intensity multiplier"),
        ("Spill Strength", float(defs["Spill Strength"]), 0.0, 3.0, "Live localized red light spill strength"),
        ("Emission Master", 1.0, 0.0, 1.0, "Set to 0.0 to inspect pure neutral-light craftsmanship"),
    ]
    for k, val, mn, mx, desc in props:
        ctrl[k] = val
        ui = ctrl.id_properties_ui(k)
        ui.update(min=mn, max=mx, description=desc)
    return ctrl


# ---------------------------------------------------------------------------
# Materials (100% native EEVEE Principled BSDF, zero baked red in Base Color)
# ---------------------------------------------------------------------------
def build_materials(ctrl):
    mats = {}

    # 1. KATANA BLADE: Forged Damascus + two independent crimson masks + traveling UV wave!
    m, nt, bsdf, _ = make_mat("MAT_Blade_Steel")
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-1350, 0)
    sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ"); sep_uv.location = (-1140, -320)
    nt.links.new(tc.outputs["UV"], sep_uv.inputs["Vector"])

    img_col = tex_node(nt, "blade_color.png", "sRGB", (-780, 360), ext="EXTEND")
    img_met = tex_node(nt, "blade_metal.png", "Non-Color", (-780, 100), ext="EXTEND")
    img_rgh = tex_node(nt, "blade_rough.png", "Non-Color", (-780, -140), ext="EXTEND")
    img_nrm = tex_node(nt, "blade_normal.png", "Non-Color", (-780, -400), ext="EXTEND")
    img_bohi = tex_node(nt, "blade_bohi_mask.png", "Non-Color", (-780, -680), ext="EXTEND")
    img_ham = tex_node(nt, "blade_crimson_mask.png", "Non-Color", (-780, -940), ext="EXTEND")
    img_hot = tex_node(nt, "blade_hot_filaments.png", "Non-Color", (-780, -1180), ext="EXTEND")
    for im in (img_col, img_met, img_rgh, img_nrm, img_bohi, img_ham, img_hot):
        nt.links.new(tc.outputs["UV"], im.inputs["Vector"])

    nrm_map = nt.nodes.new("ShaderNodeNormalMap"); nrm_map.location = (-440, -380)
    nrm_map.inputs["Strength"].default_value = 1.05
    nt.links.new(img_nrm.outputs["Color"], nrm_map.inputs["Color"])

    # Subtle lower Damascus sheen tuned so V2 swirling folded-steel layers gleam unmistakably in hero shot!
    bc = nt.nodes.new("ShaderNodeBrightContrast"); bc.location = (-360, 320)
    bc.inputs["Bright"].default_value = -0.06
    bc.inputs["Contrast"].default_value = 0.36
    nt.links.new(img_col.outputs["Color"], bc.inputs["Color"])
    nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    mr_met = nt.nodes.new("ShaderNodeMapRange"); mr_met.location = (-360, 90)
    mr_met.inputs["From Min"].default_value = 0.64; mr_met.inputs["From Max"].default_value = 1.0
    mr_met.inputs["To Min"].default_value = 0.32; mr_met.inputs["To Max"].default_value = 0.72
    nt.links.new(img_met.outputs["Color"], mr_met.inputs["Value"])
    nt.links.new(mr_met.outputs["Result"], bsdf.inputs["Metallic"])

    mr_rgh = nt.nodes.new("ShaderNodeMapRange"); mr_rgh.location = (-360, -140)
    mr_rgh.inputs["From Min"].default_value = 0.08; mr_rgh.inputs["From Max"].default_value = 0.52
    mr_rgh.inputs["To Min"].default_value = 0.14; mr_rgh.inputs["To Max"].default_value = 0.44
    nt.links.new(img_rgh.outputs["Color"], mr_rgh.inputs["Value"])
    nt.links.new(mr_rgh.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(nrm_map.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Coat Weight"].default_value = 0.14
    bsdf.inputs["Coat Roughness"].default_value = 0.16
    bsdf.inputs["Anisotropic"].default_value = 0.38

    # Periodic traveling crimson shimmer along UV.x (u=1 guard -> u=0 tip)!
    val_t = nt.nodes.new("ShaderNodeValue"); val_t.name = "Phase_T"; val_t.location = (-1350, -620)
    add_driver(val_t.outputs[0], "default_value", ctrl, "((frame - 1) % max(L, 1)) / max(L, 1)", [("L", '["Loop Frames"]')])

    val_amp = nt.nodes.new("ShaderNodeValue"); val_amp.name = "Blade_Shimmer_Amp"; val_amp.location = (-1350, -760)
    add_driver(val_amp.outputs[0], "default_value", ctrl, "s * em", [("s", '["Blade Shimmer"]'), ("em", '["Emission Master"]')])

    # t - (1 - u) moves broad ruby wave from guard (u=1) toward tip (u=0)!
    one_minus_u = nt.nodes.new("ShaderNodeMath"); one_minus_u.operation = "SUBTRACT"; one_minus_u.location = (-1000, -560)
    one_minus_u.inputs[0].default_value = 1.0
    nt.links.new(sep_uv.outputs["X"], one_minus_u.inputs[1])

    diff_tu = nt.nodes.new("ShaderNodeMath"); diff_tu.operation = "SUBTRACT"; diff_tu.location = (-840, -560)
    nt.links.new(val_t.outputs[0], diff_tu.inputs[0])
    nt.links.new(one_minus_u.outputs[0], diff_tu.inputs[1])

    mul_2pi = nt.nodes.new("ShaderNodeMath"); mul_2pi.operation = "MULTIPLY"; mul_2pi.location = (-680, -560)
    mul_2pi.inputs[1].default_value = 2.0 * math.pi
    nt.links.new(diff_tu.outputs[0], mul_2pi.inputs[0])

    cos_n = nt.nodes.new("ShaderNodeMath"); cos_n.operation = "COSINE"; cos_n.location = (-520, -560)
    nt.links.new(mul_2pi.outputs[0], cos_n.inputs[0])

    sub1 = nt.nodes.new("ShaderNodeMath"); sub1.operation = "SUBTRACT"; sub1.location = (-380, -560)
    sub1.inputs[1].default_value = 1.0
    nt.links.new(cos_n.outputs[0], sub1.inputs[0])

    mul24 = nt.nodes.new("ShaderNodeMath"); mul24.operation = "MULTIPLY"; mul24.location = (-240, -560)
    mul24.inputs[1].default_value = 2.4
    nt.links.new(sub1.outputs[0], mul24.inputs[0])

    exp_w = nt.nodes.new("ShaderNodeMath"); exp_w.operation = "EXPONENT"; exp_w.location = (-100, -560)
    nt.links.new(mul24.outputs[0], exp_w.inputs[0])

    # shimmer_gain = 1.0 + amp * exp_w (strictly periodic!)
    mul_amp = nt.nodes.new("ShaderNodeMath"); mul_amp.operation = "MULTIPLY"; mul_amp.location = (40, -640)
    nt.links.new(exp_w.outputs[0], mul_amp.inputs[0])
    nt.links.new(val_amp.outputs[0], mul_amp.inputs[1])

    gain = nt.nodes.new("ShaderNodeMath"); gain.operation = "ADD"; gain.location = (180, -640)
    gain.inputs[0].default_value = 1.0
    nt.links.new(mul_amp.outputs[0], gain.inputs[1])

    # Combine masks: lower hamon + upper bo-hi channel + fine hotter filaments
    add_masks = nt.nodes.new("ShaderNodeMath"); add_masks.operation = "ADD"; add_masks.location = (-400, -820)
    nt.links.new(img_ham.outputs["Color"], add_masks.inputs[0])
    nt.links.new(img_bohi.outputs["Color"], add_masks.inputs[1])

    clamp_m = nt.nodes.new("ShaderNodeMath"); clamp_m.operation = "MINIMUM"; clamp_m.location = (-240, -820)
    clamp_m.inputs[1].default_value = 1.0
    nt.links.new(add_masks.outputs[0], clamp_m.inputs[0])

    # Color ramp: rich molten crimson inside dark steel (zero pink/white blowout under AgX!)
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-80, -860)
    el = cr.color_ramp.elements
    el[0].position = 0.04; el[0].color = (0.06, 0.0005, 0.001, 1.0)
    el[1].position = 0.45; el[1].color = (0.78, 0.003, 0.005, 1.0)
    e2 = cr.color_ramp.elements.new(0.82); e2.color = (1.0, 0.012, 0.008, 1.0)
    e3 = cr.color_ramp.elements.new(0.98); e3.color = (1.0, 0.048, 0.018, 1.0)
    nt.links.new(clamp_m.outputs[0], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])

    # Saturated pure crimson under AgX (zero salmon tip blowout!)
    hot_boost = nt.nodes.new("ShaderNodeMath"); hot_boost.operation = "MULTIPLY_ADD"; hot_boost.location = (-240, -1080)
    hot_boost.inputs[1].default_value = 2.6
    hot_boost.inputs[2].default_value = 2.8
    nt.links.new(img_hot.outputs["Color"], hot_boost.inputs[0])

    str_raw = nt.nodes.new("ShaderNodeMath"); str_raw.operation = "MULTIPLY"; str_raw.location = (-40, -1060)
    nt.links.new(clamp_m.outputs[0], str_raw.inputs[0])
    nt.links.new(hot_boost.outputs[0], str_raw.inputs[1])

    str_mod = nt.nodes.new("ShaderNodeMath"); str_mod.operation = "MULTIPLY"; str_mod.location = (120, -1020)
    nt.links.new(str_raw.outputs[0], str_mod.inputs[0])
    nt.links.new(gain.outputs[0], str_mod.inputs[1])

    val_em = nt.nodes.new("ShaderNodeValue"); val_em.name = "Em_Scale"; val_em.location = (-40, -1200)
    add_driver(val_em.outputs[0], "default_value", ctrl, "em * tint", [("em", '["Emission Master"]'), ("tint", '["Crimson Tint"]')])

    str_final = nt.nodes.new("ShaderNodeMath"); str_final.operation = "MULTIPLY"; str_final.location = (220, -900)
    nt.links.new(str_mod.outputs[0], str_final.inputs[0])
    nt.links.new(val_em.outputs[0], str_final.inputs[1])
    nt.links.new(str_final.outputs[0], bsdf.inputs["Emission Strength"])
    mats["blade"] = m

    # 2. ANTIQUE GOLD / BRONZE (with Seigaiha wave normal & worn patina)
    def build_gold_mat(name, wave=True, wear_scale=1.0, wave_strength=1.0, uv_scale=(2.0, 2.0, 1.0)):
        mg, ng, bg, _ = make_mat(name)
        mp = mapping_node(ng, scale=uv_scale)
        ao = ng.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.015; ao.location = (-480, 260)
        if wave:
            iw = tex_node(ng, "gold_wear_mask.png", "Non-Color", (-520, 40), uv_node=mp)
            inrm = tex_node(ng, "gold_wave_normal.png", "Non-Color", (-520, -240), uv_node=mp)
            nm = ng.nodes.new("ShaderNodeNormalMap"); nm.location = (-200, -240)
            nm.inputs["Strength"].default_value = wave_strength
            ng.links.new(inrm.outputs["Color"], nm.inputs["Color"])
            ng.links.new(nm.outputs["Normal"], bg.inputs["Normal"])
            mix_fac = ng.nodes.new("ShaderNodeMath"); mix_fac.operation = "MULTIPLY"; mix_fac.location = (-220, 120)
            ng.links.new(iw.outputs["Color"], mix_fac.inputs[0])
            ng.links.new(ao.outputs["AO"], mix_fac.inputs[1])
            fac_out = mix_fac.outputs[0]
        else:
            fac_out = ao.outputs["AO"]
        ramp = ng.nodes.new("ShaderNodeValToRGB"); ramp.location = (-40, 180)
        # Deep museum oxidized bronze-black recess -> warm rubbed antique gold crests (#A2855E display!)
        ramp.color_ramp.elements[0].position = 0.34; ramp.color_ramp.elements[0].color = (0.008, 0.005, 0.002, 1.0)
        ramp.color_ramp.elements[1].position = 0.72; ramp.color_ramp.elements[1].color = (0.38, 0.24, 0.105, 1.0)
        e_hi = ramp.color_ramp.elements.new(0.94); e_hi.color = (0.68, 0.46, 0.21, 1.0)
        ng.links.new(fac_out, ramp.inputs["Fac"])
        ng.links.new(ramp.outputs["Color"], bg.inputs["Base Color"])
        bg.inputs["Metallic"].default_value = 0.93
        mr = ng.nodes.new("ShaderNodeMapRange"); mr.location = (-40, -60)
        mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 1.0
        mr.inputs["To Min"].default_value = 0.62; mr.inputs["To Max"].default_value = 0.18
        ng.links.new(fac_out, mr.inputs["Value"])
        ng.links.new(mr.outputs["Result"], bg.inputs["Roughness"])
        return mg

    mats["gold_wave"] = build_gold_mat("MAT_Gold_WaveRelief", wave=True, wave_strength=3.4, uv_scale=(0.85, 1.55, 1.0))
    mats["gold_smooth"] = build_gold_mat("MAT_Gold_Antique", wave=False)

    # 3. DARK GUARD / GUNMETAL BRONZE (tsuba & saya armor collars)
    mdg, ndg, bdg, _ = make_mat("MAT_Dark_BronzeIron")
    mp = mapping_node(ndg, scale=(4.0, 4.0, 1.0))
    ao = ndg.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.02; ao.location = (-420, 220)
    nz = ndg.nodes.new("ShaderNodeTexNoise"); nz.location = (-500, -40)
    nz.inputs["Scale"].default_value = 65.0; nz.inputs["Detail"].default_value = 6.0; nz.inputs["Roughness"].default_value = 0.6
    ndg.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = ndg.nodes.new("ShaderNodeValToRGB"); cr.location = (-120, 180)
    cr.color_ramp.elements[0].position = 0.18; cr.color_ramp.elements[0].color = (0.032, 0.030, 0.032, 1.0)
    cr.color_ramp.elements[1].position = 0.85; cr.color_ramp.elements[1].color = (0.145, 0.125, 0.105, 1.0)
    ndg.links.new(ao.outputs["AO"], cr.inputs["Fac"])
    ndg.links.new(cr.outputs["Color"], bdg.inputs["Base Color"])
    bdg.inputs["Metallic"].default_value = 0.88
    mr = ndg.nodes.new("ShaderNodeMapRange"); mr.location = (-120, -40)
    mr.inputs["To Min"].default_value = 0.24; mr.inputs["To Max"].default_value = 0.44
    ndg.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    ndg.links.new(mr.outputs["Result"], bdg.inputs["Roughness"])
    bump = ndg.nodes.new("ShaderNodeBump"); bump.location = (-60, -240); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.002
    ndg.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    ndg.links.new(bump.outputs["Normal"], bdg.inputs["Normal"])
    mats["dark_metal"] = mdg

    # 4. SAYA DIAGONAL TWILL WEAVE LACQUER
    ms, ns, bs, _ = make_mat("MAT_Saya_Weave")
    mp = mapping_node(ns, scale=(3.6, 1.8, 1.0))
    sc = tex_node(ns, "saya_weave_color.png", "sRGB", (-500, 220), uv_node=mp)
    sr = tex_node(ns, "saya_weave_rough.png", "Non-Color", (-500, -40), uv_node=mp)
    sn = tex_node(ns, "saya_weave_normal.png", "Non-Color", (-500, -300), uv_node=mp)
    nm = ns.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, -280); nm.inputs["Strength"].default_value = 1.55
    ns.links.new(sn.outputs["Color"], nm.inputs["Color"])
    ns.links.new(sc.outputs["Color"], bs.inputs["Base Color"])
    ns.links.new(sr.outputs["Color"], bs.inputs["Roughness"])
    ns.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Metallic"].default_value = 0.18
    bs.inputs["Coat Weight"].default_value = 0.55
    bs.inputs["Coat Roughness"].default_value = 0.14
    mats["saya_weave"] = ms

    # 5. SAYA RECESSED GLASS & INTERLACED FILAMENTS (independent phase offsets!)
    def build_helix_mat(name, phase_offset=0.0):
        mh, nh, bh, _ = make_mat(name)
        tc = nh.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
        ih = tex_node(nh, "saya_helix_mask.png", "Non-Color", (-620, -100), uv_node=tc, ext="EXTEND")
        bh.inputs["Base Color"].default_value = (0.04, 0.002, 0.004, 1.0)
        bh.inputs["Roughness"].default_value = 0.28
        cr = nh.nodes.new("ShaderNodeValToRGB"); cr.location = (-260, -80)
        cr.color_ramp.elements[0].position = 0.06; cr.color_ramp.elements[0].color = (0.22, 0.002, 0.004, 1.0)
        cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1.0, 0.015, 0.012, 1.0)
        e_hot = cr.color_ramp.elements.new(0.96); e_hot.color = (1.0, 0.095, 0.036, 1.0)
        nh.links.new(ih.outputs["Color"], cr.inputs["Fac"])
        nh.links.new(cr.outputs["Color"], bh.inputs["Emission Color"])

        mul_em = nh.nodes.new("ShaderNodeMath"); mul_em.operation = "MULTIPLY"; mul_em.location = (-100, -280)
        mul_em.inputs[1].default_value = 4.4
        nh.links.new(ih.outputs["Color"], mul_em.inputs[0])

        val_d = nh.nodes.new("ShaderNodeValue"); val_d.location = (-320, -380)
        expr = f"(1.0 + s * sin(2*pi*(((frame - 1) % max(L, 1)) / max(L, 1) + {phase_offset:.3f}))) * em * tint"
        add_driver(val_d.outputs[0], "default_value", ctrl, expr, [
            ("s", '["Scabbard Shimmer"]'),
            ("L", '["Loop Frames"]'),
            ("em", '["Emission Master"]'),
            ("tint", '["Crimson Tint"]'),
        ])
        mul_f = nh.nodes.new("ShaderNodeMath"); mul_f.operation = "MULTIPLY"; mul_f.location = (80, -240)
        nh.links.new(mul_em.outputs[0], mul_f.inputs[0])
        nh.links.new(val_d.outputs[0], mul_f.inputs[1])
        nh.links.new(mul_f.outputs[0], bh.inputs["Emission Strength"])
        return mh

    mats["saya_helix_L"] = build_helix_mat("MAT_Saya_Helix_Left", phase_offset=0.18)
    mats["saya_helix_C"] = build_helix_mat("MAT_Saya_Helix_Center", phase_offset=0.61)

    # Steady red accent glass (lens, 4 slanted vents, dotted strips) — jewel crimson anchors under AgX!
    mra, nra, bra, _ = make_mat("MAT_Saya_SteadyRed")
    bra.inputs["Base Color"].default_value = (0.06, 0.001, 0.002, 1.0)
    bra.inputs["Roughness"].default_value = 0.10
    bra.inputs["Coat Weight"].default_value = 0.95
    bra.inputs["Emission Color"].default_value = (0.98, 0.008, 0.010, 1.0)
    add_driver(bra.inputs["Emission Strength"], "default_value", ctrl, "2.1 * em * tint", [
        ("em", '["Emission Master"]'), ("tint", '["Crimson Tint"]')
    ])
    mats["saya_steady_red"] = mra

    # Clear curved outer red-tinted glass shell (specular Fresnel reflection over helix!)
    mgl, ngl, bgl, _ = make_mat("MAT_Saya_CrimsonGlass")
    bgl.inputs["Base Color"].default_value = (0.45, 0.03, 0.04, 1.0)
    bgl.inputs["Roughness"].default_value = 0.045
    bgl.inputs["IOR"].default_value = 1.52
    bgl.inputs["Transmission Weight"].default_value = 0.92
    bgl.inputs["Alpha"].default_value = 0.28
    bgl.inputs["Coat Weight"].default_value = 1.0
    bgl.inputs["Coat Roughness"].default_value = 0.03
    if hasattr(mgl, "surface_render_method"):
        mgl.surface_render_method = "BLENDED"
    elif hasattr(mgl, "blend_method"):
        mgl.blend_method = "BLEND"
    mats["saya_glass"] = mgl

    # 6. CRIMSON BRAIDED CORD (SAGEO) — plush wine-crimson kumihimo silk (#40070D shadows -> bright ruby fibers!)
    mcd, ncd, bcd, _ = make_mat("MAT_Sageo_Cord")
    mp = mapping_node(ncd, scale=(14.0, 2.2, 1.0))
    cc = tex_node(ncd, "cord_weave_color.png", "sRGB", (-500, 220), uv_node=mp)
    cr = tex_node(ncd, "cord_weave_rough.png", "Non-Color", (-500, -40), uv_node=mp)
    cn = tex_node(ncd, "cord_weave_normal.png", "Non-Color", (-500, -300), uv_node=mp)
    hsv_c = ncd.nodes.new("ShaderNodeHueSaturation"); hsv_c.location = (-180, 200)
    hsv_c.inputs["Saturation"].default_value = 1.38; hsv_c.inputs["Value"].default_value = 1.18
    ncd.links.new(cc.outputs["Color"], hsv_c.inputs["Color"])
    nm = ncd.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, -280); nm.inputs["Strength"].default_value = 2.2
    ncd.links.new(cn.outputs["Color"], nm.inputs["Color"])
    ncd.links.new(hsv_c.outputs["Color"], bcd.inputs["Base Color"])
    ncd.links.new(cr.outputs["Color"], bcd.inputs["Roughness"])
    ncd.links.new(nm.outputs["Normal"], bcd.inputs["Normal"])
    bcd.inputs["Sheen Weight"].default_value = 0.24
    bcd.inputs["Sheen Roughness"].default_value = 0.36
    bcd.inputs["Sheen Tint"].default_value = (0.78, 0.08, 0.12, 1.0)
    mats["sageo"] = mcd

    # 7. HANDLE BLACK WOVEN ITO & CRIMSON SAMEGAWA (crisp jet-black braid vs lush ruby rayskin!)
    mi, ni, bi, _ = make_mat("MAT_Tsuka_Ito_Black")
    mp = mapping_node(ni, scale=(8.5, 3.2, 1.0))
    ic = tex_node(ni, "ito_weave_color.png", "sRGB", (-500, 160), uv_node=mp)
    inm = tex_node(ni, "ito_weave_normal.png", "Non-Color", (-500, -140), uv_node=mp)
    hsv_i = ni.nodes.new("ShaderNodeHueSaturation"); hsv_i.location = (-180, 160)
    hsv_i.inputs["Value"].default_value = 0.30
    ni.links.new(ic.outputs["Color"], hsv_i.inputs["Color"])
    nm = ni.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, -140); nm.inputs["Strength"].default_value = 2.35
    ni.links.new(inm.outputs["Color"], nm.inputs["Color"])
    ni.links.new(hsv_i.outputs["Color"], bi.inputs["Base Color"])
    ni.links.new(nm.outputs["Normal"], bi.inputs["Normal"])
    bi.inputs["Roughness"].default_value = 0.80
    bi.inputs["Sheen Weight"].default_value = 0.04
    mats["ito"] = mi

    msm, nsm, bsm, _ = make_mat("MAT_Tsuka_Samegawa_Red")
    mp = mapping_node(nsm, scale=(5.5, 3.4, 1.0))
    smc = tex_node(nsm, "samegawa_red_color.png", "sRGB", (-500, 160), uv_node=mp)
    smn = tex_node(nsm, "samegawa_red_normal.png", "Non-Color", (-500, -140), uv_node=mp)
    hsv_sm = nsm.nodes.new("ShaderNodeHueSaturation"); hsv_sm.location = (-180, 160)
    hsv_sm.inputs["Saturation"].default_value = 1.25; hsv_sm.inputs["Value"].default_value = 1.32
    nsm.links.new(smc.outputs["Color"], hsv_sm.inputs["Color"])
    nm = nsm.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, -140); nm.inputs["Strength"].default_value = 1.65
    nsm.links.new(smn.outputs["Color"], nm.inputs["Color"])
    nsm.links.new(hsv_sm.outputs["Color"], bsm.inputs["Base Color"])
    nsm.links.new(nm.outputs["Normal"], bsm.inputs["Normal"])
    bsm.inputs["Roughness"].default_value = 0.34
    bsm.inputs["Coat Weight"].default_value = 0.40
    mats["samegawa"] = msm

    # 8. DARK STAINED WOOD (stand + room timber + niche + cabinet)
    def build_wood_mat(name, scale=(1.5, 1.5, 1.0), tint=1.0, rough_add=0.0, coat_w=0.14):
        mw, nw, bw, _ = make_mat(name)
        mp = mapping_node(nw, scale=scale)
        wc = tex_node(nw, "wood_dark_color.png", "sRGB", (-520, 220), uv_node=mp)
        wr = tex_node(nw, "wood_dark_rough.png", "Non-Color", (-520, -40), uv_node=mp)
        wn = tex_node(nw, "wood_dark_normal.png", "Non-Color", (-520, -300), uv_node=mp)
        hsv = nw.nodes.new("ShaderNodeHueSaturation"); hsv.location = (-180, 200)
        hsv.inputs["Value"].default_value = tint
        nw.links.new(wc.outputs["Color"], hsv.inputs["Color"])
        nw.links.new(hsv.outputs["Color"], bw.inputs["Base Color"])
        mr = nw.nodes.new("ShaderNodeMath"); mr.operation = "ADD"; mr.use_clamp = True; mr.location = (-180, -40)
        mr.inputs[1].default_value = rough_add
        nw.links.new(wr.outputs["Color"], mr.inputs[0])
        nw.links.new(mr.outputs[0], bw.inputs["Roughness"])
        nm = nw.nodes.new("ShaderNodeNormalMap"); nm.location = (-180, -280); nm.inputs["Strength"].default_value = 1.85
        nw.links.new(wn.outputs["Color"], nm.inputs["Color"])
        nw.links.new(nm.outputs["Normal"], bw.inputs["Normal"])
        bw.inputs["Coat Weight"].default_value = coat_w
        bw.inputs["Coat Roughness"].default_value = 0.34
        return mw

    mats["wood_stand"] = build_wood_mat("MAT_Wood_Stand", scale=(2.8, 2.8, 1.0), tint=0.98, rough_add=-0.06, coat_w=0.12)
    mats["wood_room"] = build_wood_mat("MAT_Wood_RoomTimber", scale=(1.2, 1.2, 1.0), tint=0.22, rough_add=0.26, coat_w=0.0)

    # 9. FLOORBOARDS
    mf, nf, bf, _ = make_mat("MAT_Floor_DarkPlanks")
    mp = mapping_node(nf, scale=(0.65, 0.65, 1.0))
    fc = tex_node(nf, "floor_color.png", "sRGB", (-520, 220), uv_node=mp)
    fr = tex_node(nf, "floor_rough.png", "Non-Color", (-520, -40), uv_node=mp)
    fn = tex_node(nf, "floor_normal.png", "Non-Color", (-520, -300), uv_node=mp)
    nm = nf.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, -280); nm.inputs["Strength"].default_value = 0.95
    nf.links.new(fn.outputs["Color"], nm.inputs["Color"])
    nf.links.new(fc.outputs["Color"], bf.inputs["Base Color"])
    nf.links.new(fr.outputs["Color"], bf.inputs["Roughness"])
    nf.links.new(nm.outputs["Normal"], bf.inputs["Normal"])
    mats["floor"] = mf

    # 10. CHARCOAL MINERAL PLASTER WALLS (deep moody #252527 with crisp mineral mottling!)
    mpl, npl, bpl, _ = make_mat("MAT_Wall_Plaster")
    mp = mapping_node(npl, scale=(0.85, 0.85, 1.0))
    pc = tex_node(npl, "plaster_color.png", "sRGB", (-520, 220), uv_node=mp)
    hsv_pl = npl.nodes.new("ShaderNodeHueSaturation"); hsv_pl.location = (-220, 220)
    hsv_pl.inputs["Value"].default_value = 0.22
    npl.links.new(pc.outputs["Color"], hsv_pl.inputs["Color"])
    pr = tex_node(npl, "plaster_rough.png", "Non-Color", (-520, -40), uv_node=mp)
    pn = tex_node(npl, "plaster_normal.png", "Non-Color", (-520, -300), uv_node=mp)
    nm = npl.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, -280); nm.inputs["Strength"].default_value = 1.65
    npl.links.new(pn.outputs["Color"], nm.inputs["Color"])
    npl.links.new(hsv_pl.outputs["Color"], bpl.inputs["Base Color"])
    npl.links.new(pr.outputs["Color"], bpl.inputs["Roughness"])
    npl.links.new(nm.outputs["Normal"], bpl.inputs["Normal"])
    mats["plaster"] = mpl

    # 11. STONE SLAB TOP & ROUGH CHIPPED EDGE (deep dark basalt slate #1C1E22!)
    mst, nst, bst, _ = make_mat("MAT_Stone_SlabTop")
    mp = mapping_node(nst, scale=(1.15, 1.15, 1.0))
    stc = tex_node(nst, "stone_color.png", "sRGB", (-520, 220), uv_node=mp)
    hsv_st = nst.nodes.new("ShaderNodeHueSaturation"); hsv_st.location = (-220, 220)
    hsv_st.inputs["Value"].default_value = 0.42
    nst.links.new(stc.outputs["Color"], hsv_st.inputs["Color"])
    strg = tex_node(nst, "stone_rough.png", "Non-Color", (-520, -40), uv_node=mp)
    stn = tex_node(nst, "stone_normal.png", "Non-Color", (-520, -300), uv_node=mp)
    rm = nst.nodes.new("ShaderNodeMapRange"); rm.location = (-220, -40)
    rm.inputs["From Min"].default_value = 0.16; rm.inputs["From Max"].default_value = 0.68
    rm.inputs["To Min"].default_value = 0.13; rm.inputs["To Max"].default_value = 0.78
    nst.links.new(strg.outputs["Color"], rm.inputs["Value"])
    nm = nst.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, -300); nm.inputs["Strength"].default_value = 1.95
    nst.links.new(stn.outputs["Color"], nm.inputs["Color"])
    nst.links.new(hsv_st.outputs["Color"], bst.inputs["Base Color"])
    nst.links.new(rm.outputs["Result"], bst.inputs["Roughness"])
    nst.links.new(nm.outputs["Normal"], bst.inputs["Normal"])
    bst.inputs["Specular IOR Level"].default_value = 0.56
    mats["stone_top"] = mst

    mse, nse, bse, _ = make_mat("MAT_Stone_ChippedEdge")
    mp = mapping_node(nse, scale=(2.2, 2.2, 1.0))
    sec = tex_node(nse, "stone_edge_color.png", "sRGB", (-520, 220), uv_node=mp)
    hsv_se = nse.nodes.new("ShaderNodeHueSaturation"); hsv_se.location = (-220, 220)
    hsv_se.inputs["Value"].default_value = 0.52
    nse.links.new(sec.outputs["Color"], hsv_se.inputs["Color"])
    ser = tex_node(nse, "stone_edge_rough.png", "Non-Color", (-520, -40), uv_node=mp)
    sen = tex_node(nse, "stone_edge_normal.png", "Non-Color", (-520, -300), uv_node=mp)
    nm = nse.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, -300); nm.inputs["Strength"].default_value = 1.65
    nse.links.new(sen.outputs["Color"], nm.inputs["Color"])
    nse.links.new(hsv_se.outputs["Color"], bse.inputs["Base Color"])
    nse.links.new(ser.outputs["Color"], bse.inputs["Roughness"])
    nse.links.new(nm.outputs["Normal"], bse.inputs["Normal"])
    mats["stone_edge"] = mse

    # 12. SHOJI TRANSLUCENT PAPER (luminous cool slate-blue paper visible behind dark kumiko!)
    msh, nsh, bsh, _ = make_mat("MAT_Shoji_Paper")
    bsh.inputs["Base Color"].default_value = (0.48, 0.56, 0.66, 1.0)
    bsh.inputs["Roughness"].default_value = 0.86
    bsh.inputs["Subsurface Weight"].default_value = 0.35
    bsh.inputs["Emission Color"].default_value = (0.44, 0.56, 0.72, 1.0)
    nz = nsh.nodes.new("ShaderNodeTexNoise"); nz.location = (-360, -60)
    nz.inputs["Scale"].default_value = 18.0; nz.inputs["Detail"].default_value = 8.0
    mr = nsh.nodes.new("ShaderNodeMapRange"); mr.location = (-120, -60)
    mr.inputs["To Min"].default_value = 1.55; mr.inputs["To Max"].default_value = 2.25
    nsh.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nsh.links.new(mr.outputs["Result"], bsh.inputs["Emission Strength"])
    mats["shoji_paper"] = msh

    # 13. HANGING PAPER LANTERN (deep vermilion #F34F46 with crisp dark bamboo ribs, zero pink blowout!)
    ml, nl, bl, _ = make_mat("MAT_Lantern_Paper")
    tc = nl.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    lc = tex_node(nl, "lantern_paper_color.png", "sRGB", (-560, 180), uv_node=tc)
    lm = tex_node(nl, "lantern_rib_mask.png", "Non-Color", (-560, -140), uv_node=tc)
    nl.links.new(lc.outputs["Color"], bl.inputs["Base Color"])
    bl.inputs["Roughness"].default_value = 0.82
    bl.inputs["Subsurface Weight"].default_value = 0.25
    cr = nl.nodes.new("ShaderNodeValToRGB"); cr.location = (-220, -120)
    cr.color_ramp.elements[0].position = 0.14; cr.color_ramp.elements[0].color = (0.04, 0.0005, 0.0005, 1.0)
    cr.color_ramp.elements[1].position = 0.65; cr.color_ramp.elements[1].color = (0.85, 0.006, 0.004, 1.0)
    e_top = cr.color_ramp.elements.new(0.95); e_top.color = (1.0, 0.022, 0.009, 1.0)
    nl.links.new(lm.outputs["Color"], cr.inputs["Fac"])
    nl.links.new(cr.outputs["Color"], bl.inputs["Emission Color"])

    val_l = nl.nodes.new("ShaderNodeValue"); val_l.location = (-400, -340)
    lant_expr = (
        "(1.0 + v * (0.55*sin(2*pi*(((frame-1)%max(L,1))/max(L,1))) "
        "+ 0.30*sin(4*pi*(((frame-1)%max(L,1))/max(L,1)) + 1.3) "
        "+ 0.25*sin(6*pi*(((frame-1)%max(L,1))/max(L,1)) + 3.1) "
        "- 0.22*(sin(2*pi*(((frame-1)%max(L,1))/max(L,1)) + 2.1)**2))) * 1.55 * em * tint"
    )
    add_driver(val_l.outputs[0], "default_value", ctrl, lant_expr, [
        ("v", '["Lantern Variation"]'),
        ("L", '["Loop Frames"]'),
        ("em", '["Emission Master"]'),
        ("tint", '["Crimson Tint"]'),
    ])
    mul_l = nl.nodes.new("ShaderNodeMath"); mul_l.operation = "MULTIPLY"; mul_l.location = (0, -240)
    nl.links.new(lm.outputs["Color"], mul_l.inputs[0])
    nl.links.new(val_l.outputs[0], mul_l.inputs[1])
    nl.links.new(mul_l.outputs[0], bl.inputs["Emission Strength"])
    mats["lantern_paper"] = ml

    # Bonsai pot & dark bark & fuller deep pine needles
    mbb, nbb, bbb, _ = make_mat("MAT_Bonsai_Bark")
    bbb.inputs["Base Color"].default_value = (0.012, 0.008, 0.006, 1.0)
    bbb.inputs["Roughness"].default_value = 0.90
    nz = nbb.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 55.0; nz.inputs["Detail"].default_value = 10.0
    bp = nbb.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.65; bp.inputs["Distance"].default_value = 0.005
    nbb.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nbb.links.new(bp.outputs["Normal"], bbb.inputs["Normal"])
    mats["bonsai_bark"] = mbb

    mbf, _, bbf, _ = make_mat("MAT_Bonsai_Needles")
    bbf.inputs["Base Color"].default_value = (0.016, 0.032, 0.016, 1.0)
    bbf.inputs["Roughness"].default_value = 0.72
    bbf.inputs["Subsurface Weight"].default_value = 0.12
    mats["bonsai_needles"] = mbf

    mce, _, bce, _ = make_mat("MAT_Ceramic_Dark")
    bce.inputs["Base Color"].default_value = (0.020, 0.021, 0.023, 1.0)
    bce.inputs["Roughness"].default_value = 0.38
    bce.inputs["Coat Weight"].default_value = 0.25
    mats["ceramic"] = mce

    mtxt, _, btxt, _ = make_mat("MAT_Textile_Folded")
    btxt.inputs["Base Color"].default_value = (0.068, 0.074, 0.095, 1.0)
    btxt.inputs["Roughness"].default_value = 0.88
    btxt.inputs["Sheen Weight"].default_value = 0.55
    mats["textile"] = mtxt

    mlaq, _, blaq, _ = make_mat("MAT_Black_Lacquer")
    blaq.inputs["Base Color"].default_value = (0.025, 0.022, 0.022, 1.0)
    blaq.inputs["Roughness"].default_value = 0.24
    blaq.inputs["Coat Weight"].default_value = 0.6
    mats["lacquer"] = mlaq

    # 15. STATIC VOLUMETRIC HAZE (subtle window beam scatter only!)
    mv = bpy.data.materials.new("MAT_Window_Haze")
    mv.use_nodes = True
    ntv = mv.node_tree; ntv.nodes.clear()
    outv = ntv.nodes.new("ShaderNodeOutputMaterial")
    pv = ntv.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.68, 0.78, 0.90, 1.0)
    pv.inputs["Density"].default_value = 0.018
    pv.inputs["Anisotropy"].default_value = 0.76
    ntv.links.new(pv.outputs["Volume"], outv.inputs["Volume"])
    mats["haze"] = mv

    # 16. Deep dark void interior (scabbard inside throat)
    mvd, _, bvd, _ = make_mat("MAT_Saya_InteriorDark")
    bvd.inputs["Base Color"].default_value = (0.008, 0.007, 0.008, 1.0)
    bvd.inputs["Roughness"].default_value = 0.95
    mats["dark_void"] = mvd

    return mats


# ---------------------------------------------------------------------------
# 01_Blade: Sculpted shinogi-zukuri katana blade with real bo-hi & clean UV
# ---------------------------------------------------------------------------
def build_blade(col, mats):
    bm = bmesh.new()
    n_x = 96
    # Cross-section diamond-hexagonal profile (front + back) from cutting edge ha (v=0) up to spine mune (v=1)
    # Using continuous loop around Y (thick) for seamless smooth edges and crisp shinogi ridge!
    # Stations in v from edge -> shinogi_front -> mune_front -> mune_peak -> mune_back -> shinogi_back -> edge
    # We map front & back faces both cleanly onto [0,1]x[0,1] with ZERO overlap if offset?
    # Actually better: pack front face V in [0,1], back face mirrored identically so Damascus pattern wraps continuously across both sides!
    # (Unique asymmetric wear not needed on symmetric Damascus; note in qa.md.)
    x0, x1 = -0.450, 0.355
    prof_v = [0.0, 0.30, 0.635, 0.695, 0.735, 0.775, 0.895, 0.96, 1.0]
    # y multiplier for half-thickness along profile (front side; back is negated)
    prof_y = [0.008, 0.62, 1.00, 0.94, 0.56, 0.94, 0.96, 0.42, 0.0]

    rings = []
    for i in range(n_x + 1):
        u = i / n_x
        x = x0 + (x1 - x0) * u
        z_ha, z_mune = blade_local_bounds(x)
        h_y = blade_thickness(x) * 0.5
        # Bo-hi groove tapers out cleanly near tip (u<0.14) and habaki (u>0.91)
        groove_fade = max(0.0, min(1.0, (u - 0.14) / 0.06)) * max(0.0, min(1.0, (0.91 - u) / 0.06))
        ring = []
        # Front half (edge -> spine)
        for pv, py in zip(prof_v, prof_y):
            z = z_ha + (z_mune - z_ha) * pv
            y_val = py
            if pv in (0.695, 0.735, 0.775):
                y_val = 0.96 * (1.0 - groove_fade) + py * groove_fade
            ring.append(bm.verts.new(sword_to_world((x, -h_y * y_val, z))))
        # Back half (skip spine=last and edge=first to close loop cleanly)
        for pv, py in reversed(list(zip(prof_v[1:-1], prof_y[1:-1]))):
            z = z_ha + (z_mune - z_ha) * pv
            y_val = py
            if pv in (0.695, 0.735, 0.775):
                y_val = 0.96 * (1.0 - groove_fade) + py * groove_fade
            ring.append(bm.verts.new(sword_to_world((x, h_y * y_val, z))))
        rings.append((u, ring))

    n_p = len(rings[0][1])
    uv_layer = bm.loops.layers.uv.verify()
    prof_v_full = prof_v + list(reversed(prof_v[1:-1]))
    for i in range(n_x):
        u0, r0 = rings[i]
        u1, r1 = rings[i + 1]
        for j in range(n_p):
            jn = (j + 1) % n_p
            v0, v1 = r0[j], r1[j]
            v2, v3 = r1[jn], r0[jn]
            f = bm.faces.new((v0, v1, v2, v3))
            pv0, pv1 = prof_v_full[j], prof_v_full[jn]
            f.loops[0][uv_layer].uv = (u0, pv0)
            f.loops[1][uv_layer].uv = (u1, pv0)
            f.loops[2][uv_layer].uv = (u1, pv1)
            f.loops[3][uv_layer].uv = (u0, pv1)

    # Cap tip cleanly (actually edge converges near kissaki!) & tang shoulder
    bm.faces.new(list(reversed(rings[0][1])))
    bm.faces.new(rings[-1][1])
    obj = bm_to_obj(bm, "Katana_Blade", col, mats["blade"], smooth=True)
    # Mark sharp edges on cutting edge (ha), shinogi ridge, and mune spine edges via Edge Split?
    # Better: Weighted Normal or sharp shading only at sharp angle (>45 deg) via Autosmooth/EdgeSplit!
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.split_angle = math.radians(48.0)
    return obj


# ---------------------------------------------------------------------------
# 02_Fittings: Habaki, Seppa, TRUE openwork Tsuba, Fuchi, Menuki, Kashira
# ---------------------------------------------------------------------------
def oval_collar(name, col, x_start, x_end, ry_start, rz_start, ry_end, rz_end, z_center, mat, segs=40, bevel_w=0.0012):
    bm = bmesh.new()
    rings = []
    for k, (xx, ry, rz) in enumerate([(x_start, ry_start, rz_start), (x_end, ry_end, rz_end)]):
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            y = math.cos(a) * ry
            z = z_center + math.sin(a) * rz
            ring.append(bm.verts.new(sword_to_world((xx, y, z))))
        rings.append(ring)
    uv = bm.loops.layers.uv.verify()
    for s in range(segs):
        sn = (s + 1) % segs
        f = bm.faces.new((rings[0][s], rings[1][s], rings[1][sn], rings[0][sn]))
        u0, u1 = s / segs, (s + 1) / segs
        f.loops[0][uv].uv = (u0, 0.0)
        f.loops[1][uv].uv = (u1, 0.0)
        f.loops[2][uv].uv = (u1, 1.0)
        f.loops[3][uv].uv = (u0, 1.0)
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[1])
    obj = bm_to_obj(bm, name, col, mat, smooth=True)
    if bevel_w > 0:
        add_bevel_mod(obj, width=bevel_w, segments=2, angle_limit_deg=35)
    return obj


def build_tsuba_openwork(col, mats):
    """
    TRUE pierced openwork (sukashi) oval tsuba guard!
    Constructed from actual 3D geometry: outer oval rim, inner blade collar ring,
    8 curved sculpted scroll-spoke ribs leaving real empty openings between them,
    and raised decorative antique-gold inner scroll arcs!
    """
    zc = blade_spine_z(0.365) + 0.001
    xc = 0.366
    objs = []

    def add_oval_ring(name, r_out_y, r_out_z, r_in_y, r_in_z, half_thick, mat, segs=48):
        bm = bmesh.new()
        verts_f_o, verts_f_i, verts_b_o, verts_b_i = [], [], [], []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            # subtle organic 4-lobe mokko-gata contour!
            lobe = 1.0 + 0.045 * math.cos(4.0 * a)
            verts_f_o.append(bm.verts.new(sword_to_world((xc - half_thick, ca * r_out_y * lobe, zc + sa * r_out_z * lobe))))
            verts_b_o.append(bm.verts.new(sword_to_world((xc + half_thick, ca * r_out_y * lobe, zc + sa * r_out_z * lobe))))
            verts_f_i.append(bm.verts.new(sword_to_world((xc - half_thick, ca * r_in_y, zc + sa * r_in_z))))
            verts_b_i.append(bm.verts.new(sword_to_world((xc + half_thick, ca * r_in_y, zc + sa * r_in_z))))
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((verts_f_o[s], verts_f_o[sn], verts_f_i[sn], verts_f_i[s]))
            bm.faces.new((verts_b_i[s], verts_b_i[sn], verts_b_o[sn], verts_b_o[s]))
            bm.faces.new((verts_f_o[s], verts_b_o[s], verts_b_o[sn], verts_f_o[sn]))
            bm.faces.new((verts_f_i[sn], verts_b_i[sn], verts_b_i[s], verts_f_i[s]))
        o = bm_to_obj(bm, name, col, mat, smooth=True)
        add_box_uv(o, scale=8.0)
        add_bevel_mod(o, width=0.0014, segments=2, angle_limit_deg=35)
        return o

    # Outer dark bronze rim + thin antique-gold highlight edge ring (V2 bolder antique presence!)
    objs.append(add_oval_ring("Tsuba_OuterRim", 0.053, 0.061, 0.0435, 0.0505, 0.0054, mats["dark_metal"]))
    objs.append(add_oval_ring("Tsuba_OuterGoldLip", 0.0545, 0.0625, 0.0500, 0.0570, 0.0028, mats["gold_smooth"]))
    # Inner hub plate surrounding tang
    objs.append(add_oval_ring("Tsuba_InnerHub", 0.020, 0.029, 0.0095, 0.0195, 0.0048, mats["dark_metal"]))

    # 10 swirling curved S-scroll ribs spanning hub -> rim (ACTUAL SEE-THROUGH OPENINGS!)
    n_scrolls = 10
    for k in range(n_scrolls):
        ang0 = 2.0 * math.pi * k / n_scrolls
        curve = bpy.data.curves.new(f"Tsuba_Scroll_{k}_Curve", type="CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.0034
        curve.bevel_resolution = 4
        curve.resolution_u = 10
        sp = curve.splines.new("NURBS")
        pts = []
        for s in range(6):
            t = s / 5.0
            r_y = 0.018 + (0.046 - 0.018) * t
            r_z = 0.026 + (0.053 - 0.026) * t
            twist = 0.42 * math.sin(t * math.pi) * (1.0 if k % 2 == 0 else -1.0)
            a = ang0 + twist + 0.14 * t
            x_off = math.sin(t * math.pi) * 0.0014 * (1.0 if k % 2 == 0 else -1.0)
            p = sword_to_world((xc + x_off, math.cos(a) * r_y, zc + math.sin(a) * r_z))
            pts.append((p.x, p.y, p.z, 1.0))
        sp.points.add(len(pts) - 1)
        for i, pt in enumerate(pts):
            sp.points[i].co = pt
        sp.use_endpoint_u = True
        o = bpy.data.objects.new(f"Tsuba_Scroll_{k}", curve)
        o.data.materials.append(mats["dark_metal"] if k % 2 == 0 else mats["gold_smooth"])
        link_obj(o, col)
        objs.append(o)

    # Small inner circular cloud pearls floating strictly welded to rib midpoints
    for k in range(n_scrolls):
        a = 2.0 * math.pi * (k + 0.5) / n_scrolls
        p = sword_to_world((xc, math.cos(a) * 0.027, zc + math.sin(a) * 0.032))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.0028)
        for v in bm.verts:
            v.co = p + Vector((v.co.x * 0.85, v.co.y, v.co.z))
        o = bm_to_obj(bm, f"Tsuba_Stud_{k}", col, mats["gold_smooth"])
        add_box_uv(o, scale=12.0)
        objs.append(o)
    return objs


def build_fittings(col, mats):
    zc = blade_spine_z(0.355) + 0.001
    # Habaki (sculpted antique gold sleeve left of tsuba)
    oval_collar("Habaki", col, 0.305, 0.356, 0.0112, 0.0215, 0.0128, 0.0235, zc, mats["gold_wave"], segs=36)
    # Thin brass ridge collar inside habaki mouth
    oval_collar("Habaki_Ring", col, 0.301, 0.307, 0.0116, 0.0222, 0.0118, 0.0226, zc, mats["gold_smooth"], segs=36)
    # Seppa spacers flanking tsuba
    oval_collar("Seppa_Front", col, 0.356, 0.361, 0.014, 0.0245, 0.014, 0.0245, zc, mats["gold_smooth"], segs=40, bevel_w=0.0006)
    oval_collar("Seppa_Back", col, 0.371, 0.376, 0.014, 0.0245, 0.014, 0.0245, zc, mats["gold_smooth"], segs=40, bevel_w=0.0006)
    # Openwork Tsuba
    build_tsuba_openwork(col, mats)
    # Fuchi ferrule at handle start
    oval_collar("Fuchi_Collar", col, 0.376, 0.398, 0.0138, 0.0218, 0.0135, 0.0214, zc, mats["gold_wave"], segs=36)
    # Kashira pommel cap at handle end (curved dome end!)
    oval_collar("Kashira_Cap", col, 0.652, 0.682, 0.0126, 0.0205, 0.0102, 0.0175, zc - 0.006, mats["gold_wave"], segs=36, bevel_w=0.0025)
    oval_collar("Kashira_Rim", col, 0.649, 0.655, 0.0132, 0.0212, 0.0132, 0.0212, zc - 0.0055, mats["gold_smooth"], segs=36)

    # Menuki (V2 multi-part sculpted coiled dragon/cloud relief emblem on BOTH sides!)
    for side, y_sign in [("Front", -1.0), ("Back", 1.0)]:
        xm = 0.502 if y_sign < 0 else 0.525
        zm = zc - 0.003
        bm_mk = bmesh.new()
        for ci, (ox, oz, rad, sy_sc) in enumerate([
            (-0.012, -0.002, 0.0062, 0.42),
            (0.0, 0.002, 0.0074, 0.50),
            (0.013, -0.001, 0.0060, 0.42),
            (-0.004, 0.007, 0.0038, 0.36),
            (0.006, -0.006, 0.0042, 0.36),
        ]):
            sub = bmesh.new()
            bmesh.ops.create_uvsphere(sub, u_segments=12, v_segments=8, radius=rad)
            for v in sub.verts:
                v.co = sword_to_world((xm + ox + v.co.x * 1.15, y_sign * (0.0142 + abs(v.co.y) * sy_sc), zm + oz + v.co.z * 0.90))
            me_tmp = bpy.data.meshes.new("_mk")
            sub.to_mesh(me_tmp); sub.free()
            bm_mk.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
        mo = bm_to_obj(bm_mk, f"Menuki_{side}", col, mats["gold_smooth"], smooth=True)
        add_box_uv(mo, scale=18.0)


# ---------------------------------------------------------------------------
# 03_Wrap: Crimson pebbled samegawa core + separate overlapping black ito bands
# ---------------------------------------------------------------------------
def build_handle_wrap(col, mats):
    zc = blade_spine_z(0.355) + 0.001
    x0, x1 = 0.396, 0.654
    # Tapered slightly curved oval core clad in crimson samegawa
    bm = bmesh.new()
    n_x, segs = 28, 32
    rings = []
    for i in range(n_x + 1):
        t = i / n_x
        x = x0 + (x1 - x0) * t
        zc_t = zc - 0.006 * t * t
        ry = 0.0124 - 0.0009 * t
        rz = 0.0196 - 0.0012 * t
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new(sword_to_world((x, math.cos(a) * ry, zc_t + math.sin(a) * rz))))
        rings.append((t, ring))
    uv = bm.loops.layers.uv.verify()
    for i in range(n_x):
        t0, r0 = rings[i]
        t1, r1 = rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r1[s], r1[sn], r0[sn]))
            f.loops[0][uv].uv = (t0, s / segs)
            f.loops[1][uv].uv = (t1, s / segs)
            f.loops[2][uv].uv = (t1, (s + 1) / segs)
            f.loops[3][uv].uv = (t0, (s + 1) / segs)
    bm.faces.new(list(reversed(rings[0][1])))
    bm.faces.new(rings[-1][1])
    bm_to_obj(bm, "Tsuka_Core_Samegawa", col, mats["samegawa"], smooth=True)

    # 10 pairs of crisp criss-crossing woven black ito bands leaving crimson diamonds on front & back!
    n_wraps = 10
    step_x = (x1 - x0 - 0.014) / n_wraps
    bm_ito = bmesh.new()
    uv_i = bm_ito.loops.layers.uv.verify()
    for k in range(n_wraps):
        xc = x0 + 0.016 + k * step_x
        for direc in (-1.0, 1.0):
            # Each band wraps 195 deg around top-to-bottom diagonally across oval, alternating radial lift so OVER/UNDER reads clearly!
            n_s = 22
            half_band = 0.0052
            band_rings = []
            for s in range(n_s + 1):
                u = s / n_s  # 0 (bottom) -> 1 (top)
                ang = -math.pi * 0.5 + u * math.pi * 2.0  # full wrap around oval
                t_g = max(0.0, min(1.0, (xc - x0) / (x1 - x0)))
                zc_t = zc - 0.006 * t_g * t_g
                # X oscillates cleanly across wrap width forming diamond hishigami crossings!
                x_wave = direc * step_x * 0.52 * math.sin(ang)
                # Alternate lift at crossings so outer band clearly overlaps inner band!
                lift = 0.0014 + (0.0013 if (direc > 0) else 0.0) * abs(math.cos(ang))
                ry = (0.0124 - 0.0009 * t_g) + lift + 0.0011
                rz = (0.0196 - 0.0012 * t_g) + lift + 0.0011
                # Build narrow thick ribbon (4 verts around band cross-section)
                p_c = Vector((xc + x_wave, math.cos(ang) * ry, zc_t + math.sin(ang) * rz))
                out_n = Vector((0.0, math.cos(ang), math.sin(ang))).normalized()
                v_l_o = bm_ito.verts.new(sword_to_world(p_c + Vector((-half_band, 0, 0)) + out_n * 0.0010))
                v_r_o = bm_ito.verts.new(sword_to_world(p_c + Vector((half_band, 0, 0)) + out_n * 0.0010))
                v_r_i = bm_ito.verts.new(sword_to_world(p_c + Vector((half_band * 0.9, 0, 0)) - out_n * 0.0009))
                v_l_i = bm_ito.verts.new(sword_to_world(p_c + Vector((-half_band * 0.9, 0, 0)) - out_n * 0.0009))
                band_rings.append((u, (v_l_o, v_r_o, v_r_i, v_l_i)))
            for s in range(n_s):
                u0, a = band_rings[s]
                u1, b = band_rings[s + 1]
                for side_idx in range(4):
                    sn = (side_idx + 1) % 4
                    f = bm_ito.faces.new((a[side_idx], a[sn], b[sn], b[side_idx]))
                    f.loops[0][uv_i].uv = (u0, side_idx * 0.25)
                    f.loops[1][uv_i].uv = (u0, (side_idx + 1) * 0.25)
                    f.loops[2][uv_i].uv = (u1, (side_idx + 1) * 0.25)
                    f.loops[3][uv_i].uv = (u1, side_idx * 0.25)
    o = bm_to_obj(bm_ito, "Tsuka_Ito_Wrap", col, mats["ito"], smooth=True)
    return o


# ---------------------------------------------------------------------------
# 04_Scabbard: Hollow saya, wave collars, deep helix glass windows, vents, lens
# ---------------------------------------------------------------------------
def build_saya_module_ring(name, col, x0, x1, scale_r, mat, segs=40, bevel_w=0.001):
    bm = bmesh.new()
    rings = []
    for x in (x0, x1):
        zc = saya_center_z(x)
        ry = saya_half_w(x) * scale_r
        rz = saya_half_h(x) * scale_r
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new(sword_to_world((x, math.cos(a) * ry, zc + math.sin(a) * rz))))
        rings.append((x, ring))
    uv = bm.loops.layers.uv.verify()
    for s in range(segs):
        sn = (s + 1) % segs
        f = bm.faces.new((rings[0][1][s], rings[1][1][s], rings[1][1][sn], rings[0][1][sn]))
        f.loops[0][uv].uv = (0.0, s / segs)
        f.loops[1][uv].uv = (1.0, s / segs)
        f.loops[2][uv].uv = (1.0, (s + 1) / segs)
        f.loops[3][uv].uv = (0.0, (s + 1) / segs)
    bm.faces.new(list(reversed(rings[0][1])))
    bm.faces.new(rings[1][1])
    o = bm_to_obj(bm, name, col, mat, smooth=True)
    if bevel_w > 0:
        add_bevel_mod(o, width=bevel_w, segments=2, angle_limit_deg=35)
    return o


def build_saya_window(name_prefix, col, mats, x0, x1, helix_mat, y_side=-1.0):
    """Recessed crimson glass capsule window with glowing interlaced helix threads behind specular curved glass."""
    xm = (x0 + x1) * 0.5
    zc = saya_center_z(xm)
    ry_base = saya_half_w(xm)
    rz_h = 0.0112

    # Stepped clamp collars + V2 antique-gold micro-rivets ringing every clamp flange!
    build_saya_module_ring(f"{name_prefix}_ClampL", col, x0 - 0.014, x0, 1.16, mats["dark_metal"], segs=36, bevel_w=0.0009)
    build_saya_module_ring(f"{name_prefix}_ClampR", col, x1, x1 + 0.014, 1.16, mats["dark_metal"], segs=36, bevel_w=0.0009)
    build_saya_module_ring(f"{name_prefix}_GoldTrimL", col, x0 - 0.018, x0 - 0.013, 1.20, mats["gold_smooth"], segs=36, bevel_w=0.0005)
    build_saya_module_ring(f"{name_prefix}_GoldTrimR", col, x1 + 0.013, x1 + 0.018, 1.20, mats["gold_smooth"], segs=36, bevel_w=0.0005)
    bm_rv = bmesh.new()
    for rx in (x0 - 0.007, x1 + 0.007):
        rzc = saya_center_z(rx)
        for ri in range(6):
            ra = -0.95 + ri * 0.38  # front arc visible in hero & close-ups
            ry = saya_half_w(rx) * 1.18
            rz = saya_half_h(rx) * 1.18
            sub = bmesh.new()
            bmesh.ops.create_icosphere(sub, subdivisions=1, radius=0.0022)
            p_rv = sword_to_world((rx, y_side * math.cos(ra) * ry, rzc + math.sin(ra) * rz))
            bmesh.ops.translate(sub, vec=p_rv, verts=sub.verts)
            me_tmp = bpy.data.meshes.new("_rv")
            sub.to_mesh(me_tmp); sub.free()
            bm_rv.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
    rv_o = bm_to_obj(bm_rv, f"{name_prefix}_Rivets", col, mats["gold_smooth"], smooth=True)
    add_box_uv(rv_o, scale=20.0)

    # Recessed dark window cavity backing on front side
    bm_in = bmesh.new()
    uv_in = bm_in.loops.layers.uv.verify()
    nx, nz = 16, 12
    grid = []
    for i in range(nx + 1):
        u = i / nx
        xx = x0 + (x1 - x0) * u
        zz_c = saya_center_z(xx)
        row = []
        for j in range(nz + 1):
            v = j / nz
            ang = (v - 0.5) * math.pi * 0.85
            yy = y_side * (saya_half_w(xx) * 0.96 + 0.0030 * math.cos(ang))
            zz = zz_c + math.sin(ang) * (rz_h * 0.92)
            row.append(bm_in.verts.new(sword_to_world((xx, yy, zz))))
        grid.append(row)
    for i in range(nx):
        for j in range(nz):
            f = bm_in.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            f.loops[0][uv_in].uv = (i / nx, j / nz)
            f.loops[1][uv_in].uv = ((i + 1) / nx, j / nz)
            f.loops[2][uv_in].uv = ((i + 1) / nx, (j + 1) / nz)
            f.loops[3][uv_in].uv = (i / nx, (j + 1) / nz)
    bm_to_obj(bm_in, f"{name_prefix}_HelixRibbon", col, helix_mat, smooth=True)

    # Curved specular outer glass capsule shell sitting proud (+0.0045m) so oblique angles show optical depth!
    bm_g = bmesh.new()
    grid_g = []
    for i in range(nx + 1):
        u = i / nx
        xx = x0 + (x1 - x0) * u
        zz_c = saya_center_z(xx)
        row = []
        for j in range(nz + 1):
            v = j / nz
            ang = (v - 0.5) * math.pi * 0.92
            yy = y_side * (saya_half_w(xx) * 1.02 + 0.0068 * math.cos(ang))
            zz = zz_c + math.sin(ang) * (rz_h * 1.04)
            row.append(bm_g.verts.new(sword_to_world((xx, yy, zz))))
        grid_g.append(row)
    for i in range(nx):
        for j in range(nz):
            bm_g.faces.new((grid_g[i][j], grid_g[i + 1][j], grid_g[i + 1][j + 1], grid_g[i][j + 1]))
    glass_obj = bm_to_obj(bm_g, f"{name_prefix}_GlassShell", col, mats["saya_glass"], smooth=True)
    add_box_uv(glass_obj, scale=6.0)
    # Add fine top/bottom dark bronze framing rails around the glass capsule
    for sgn in (-1.0, 1.0):
        curve = bpy.data.curves.new(f"{name_prefix}_Rail_{sgn}_C", type="CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.0018
        curve.bevel_resolution = 3
        sp = curve.splines.new("POLY")
        sp.points.add(1)
        p0 = sword_to_world((x0 - 0.006, y_side * (ry_base * 1.08), zc + sgn * rz_h * 1.12))
        p1 = sword_to_world((x1 + 0.006, y_side * (saya_half_w(x1) * 1.08), saya_center_z(x1) + sgn * rz_h * 1.12))
        sp.points[0].co = (p0.x, p0.y, p0.z, 1.0)
        sp.points[1].co = (p1.x, p1.y, p1.z, 1.0)
        ro = bpy.data.objects.new(f"{name_prefix}_Rail_{sgn}", curve)
        ro.data.materials.append(mats["dark_metal"])
        link_obj(ro, col)
    return glass_obj


def build_scabbard(col, mats):
    x0, x1 = -0.370, 0.465
    n_x, segs = 48, 40

    # Hollow oval tube shell with thick walls and real deep shaded throat at left mouth!
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    outer_rings, inner_rings = [], []
    for i in range(n_x + 1):
        t = i / n_x
        x = x0 + (x1 - x0) * t
        zc = saya_center_z(x)
        ry, rz = saya_half_w(x), saya_half_h(x)
        ring_o, ring_i = [], []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring_o.append(bm.verts.new(sword_to_world((x, math.cos(a) * ry, zc + math.sin(a) * rz))))
            if i < 10:  # Real hollow throat extending 17cm deep!
                ring_i.append(bm.verts.new(sword_to_world((x, math.cos(a) * (ry * 0.72), zc + math.sin(a) * (rz * 0.76)))))
        outer_rings.append((t, ring_o))
        if i < 10:
            inner_rings.append(ring_i)

    for i in range(n_x):
        t0, r0 = outer_rings[i]
        t1, r1 = outer_rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r1[s], r1[sn], r0[sn]))
            f.material_index = 0
            f.loops[0][uv].uv = (t0 * 2.0, s / segs)
            f.loops[1][uv].uv = (t1 * 2.0, s / segs)
            f.loops[2][uv].uv = (t1 * 2.0, (s + 1) / segs)
            f.loops[3][uv].uv = (t0 * 2.0, (s + 1) / segs)

    # Inner dark throat wall + back cap
    for i in range(len(inner_rings) - 1):
        r0, r1 = inner_rings[i], inner_rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[sn], r1[sn], r1[s], r0[s]))
            f.material_index = 1
    f_back = bm.faces.new(list(reversed(inner_rings[-1])))
    f_back.material_index = 1
    # Close right end
    bm.faces.new(outer_rings[-1][1])
    # Lip connecting outer & inner rings at mouth x0 (bronze rim added separately!)
    for s in range(segs):
        sn = (s + 1) % segs
        f = bm.faces.new((outer_rings[0][1][sn], inner_rings[0][sn], inner_rings[0][s], outer_rings[0][1][s]))
        f.material_index = 2

    obj = bm_to_obj(bm, "Saya_Body", col, mats["saya_weave"], smooth=True)
    obj.data.materials.append(mats["dark_void"])
    obj.data.materials.append(mats["gold_smooth"])

    # Ornate antique-gold Seigaiha wave collar at left open mouth (koiguchi) & bronze lip ring!
    bm_lip = bmesh.new()
    segs_l = 44
    ro_f, ro_b, ri_f, ri_b = [], [], [], []
    zc0 = saya_center_z(x0)
    ry0, rz0 = saya_half_w(x0), saya_half_h(x0)
    for s in range(segs_l):
        a = 2.0 * math.pi * s / segs_l
        ca, sa = math.cos(a), math.sin(a)
        ro_f.append(bm_lip.verts.new(sword_to_world((x0 - 0.004, ca * ry0 * 1.15, zc0 + sa * rz0 * 1.16))))
        ro_b.append(bm_lip.verts.new(sword_to_world((x0 + 0.072, ca * saya_half_w(x0 + 0.072) * 1.10, saya_center_z(x0 + 0.072) + sa * saya_half_h(x0 + 0.072) * 1.11))))
        ri_f.append(bm_lip.verts.new(sword_to_world((x0 - 0.004, ca * ry0 * 0.74, zc0 + sa * rz0 * 0.78))))
        ri_b.append(bm_lip.verts.new(sword_to_world((x0 + 0.012, ca * ry0 * 0.72, zc0 + sa * rz0 * 0.76))))
    uv_l = bm_lip.loops.layers.uv.verify()
    for s in range(segs_l):
        sn = (s + 1) % segs_l
        f1 = bm_lip.faces.new((ro_f[s], ro_b[s], ro_b[sn], ro_f[sn]))
        f1.loops[0][uv_l].uv = (0.0, s / segs_l)
        f1.loops[1][uv_l].uv = (1.0, s / segs_l)
        f1.loops[2][uv_l].uv = (1.0, (s + 1) / segs_l)
        f1.loops[3][uv_l].uv = (0.0, (s + 1) / segs_l)
        bm_lip.faces.new((ro_f[sn], ri_f[sn], ri_f[s], ro_f[s]))
        bm_lip.faces.new((ri_f[sn], ri_b[sn], ri_b[s], ri_f[s]))
        bm_lip.faces.new((ro_b[s], ri_f[s], ri_f[sn], ro_b[sn])) if False else None
    koig = bm_to_obj(bm_lip, "Saya_Koiguchi_WaveCollar", col, mats["gold_wave"], smooth=True)
    add_bevel_mod(koig, width=0.0014, segments=2, angle_limit_deg=35)

    # Raised bronze lip accent ring on very front mouth rim
    bm_mr = bmesh.new()
    for s in range(44):
        a = 2.0 * math.pi * s / 44
        ca, sa = math.cos(a), math.sin(a)
        # simple extruded square torus
    # Easier: build clean thin collar band
    build_saya_module_ring("Saya_Koiguchi_RimLip", col, x0 - 0.006, x0 + 0.001, 1.18, mats["gold_smooth"], segs=44, bevel_w=0.0012)
    # Remove solid cap inside rim lip by replacing with hollow rim:
    bpy.data.objects.remove(bpy.data.objects["Saya_Koiguchi_RimLip"], do_unlink=True)
    c_rim = bpy.data.curves.new("Saya_Koiguchi_RimLip_C", type="CURVE")
    c_rim.dimensions = "3D"
    c_rim.bevel_depth = 0.0028
    c_rim.bevel_resolution = 4
    sp = c_rim.splines.new("POLY")
    sp.points.add(43)
    for s in range(44):
        a = 2.0 * math.pi * s / 44
        p = sword_to_world((x0 - 0.004, math.cos(a) * ry0 * 1.04, zc0 + math.sin(a) * rz0 * 1.05))
        sp.points[s].co = (p.x, p.y, p.z, 1.0)
    sp.use_cyclic_u = True
    rim_o = bpy.data.objects.new("Saya_Koiguchi_RimLip", c_rim)
    rim_o.data.materials.append(mats["gold_smooth"])
    link_obj(rim_o, col)

    # Right end antique-gold wave end cap (kojiri)
    build_saya_module_ring("Saya_Kojiri_EndCap", col, x1 - 0.036, x1 + 0.008, 1.12, mats["gold_wave"], segs=40, bevel_w=0.0016)

    # Two recessed glowing glass capsule windows with interlaced helix threads (front side visible in hero & orbit!)
    build_saya_window("Saya_Window_Left", col, mats, -0.258, -0.172, mats["saya_helix_L"], y_side=-1.0)
    build_saya_window("Saya_Window_Center", col, mats, -0.022, 0.118, mats["saya_helix_C"], y_side=-1.0)

    # Upper ribbed gunmetal armor bridge with 4 physically slanted crimson slot vents!
    build_saya_module_ring("Saya_ArmorCollar_Mid", col, -0.165, -0.035, 1.08, mats["dark_metal"], segs=36, bevel_w=0.001)
    for vi in range(4):
        vx = -0.145 + vi * 0.025
        vz = saya_center_z(vx) + saya_half_h(vx) * 0.90
        bm_v = bmesh.new()
        bmesh.ops.create_cube(bm_v, size=1.0)
        for v in bm_v.verts:
            # Slanted vent slot facing up-front
            lx = vx + v.co.x * 0.011 + v.co.z * 0.008
            ly = -saya_half_w(vx) * 0.65 + v.co.y * 0.008
            lz = vz + v.co.z * 0.008
            v.co = sword_to_world((lx, ly, lz))
        vo = bm_to_obj(bm_v, f"Saya_VentSlot_{vi}", col, mats["saya_steady_red"], smooth=False)
        add_bevel_mod(vo, width=0.0005, segments=1)

    # Circular recessed red glass lens collar right of center window (landmark x~1130, y~554!)
    xl = 0.180
    zl = saya_center_z(xl)
    build_saya_module_ring("Saya_Lens_Collar", col, xl - 0.024, xl + 0.024, 1.22, mats["dark_metal"], segs=40, bevel_w=0.0014)
    build_saya_module_ring("Saya_Lens_GoldRing", col, xl - 0.026, xl - 0.022, 1.24, mats["gold_smooth"], segs=40, bevel_w=0.0005)
    build_saya_module_ring("Saya_Lens_GoldRingR", col, xl + 0.022, xl + 0.026, 1.24, mats["gold_smooth"], segs=40, bevel_w=0.0005)
    # Deep recessed circular lens: outer bronze cup + concentric ring + deep red core + glossy glass dome!
    p_lens = sword_to_world((xl, -saya_half_w(xl) * 1.22, zl))
    bm_bz = bmesh.new()
    bmesh.ops.create_cone(bm_bz, cap_ends=True, cap_tris=False, segments=36, radius1=0.0175, radius2=0.0165, depth=0.008)
    bmesh.ops.rotate(bm_bz, matrix=Matrix.Rotation(math.pi * 0.5, 3, "X"), verts=bm_bz.verts)
    bmesh.ops.rotate(bm_bz, matrix=Matrix.Rotation(-TILT_RAD, 3, "Y"), verts=bm_bz.verts)
    bmesh.ops.rotate(bm_bz, matrix=Matrix.Rotation(YAW_RAD, 3, "Z"), verts=bm_bz.verts)
    bmesh.ops.translate(bm_bz, vec=p_lens, verts=bm_bz.verts)
    bz_o = bm_to_obj(bm_bz, "Saya_Lens_Bezel", col, mats["gold_smooth"], smooth=True)
    add_box_uv(bz_o, scale=12.0)
    # Recessed dark inner metallic cup inside bezel
    bm_cup = bmesh.new()
    bmesh.ops.create_cone(bm_cup, cap_ends=True, segments=32, radius1=0.0138, radius2=0.0138, depth=0.007)
    bmesh.ops.rotate(bm_cup, matrix=Matrix.Rotation(math.pi * 0.5, 3, "X"), verts=bm_cup.verts)
    bmesh.ops.rotate(bm_cup, matrix=Matrix.Rotation(-TILT_RAD, 3, "Y"), verts=bm_cup.verts)
    bmesh.ops.rotate(bm_cup, matrix=Matrix.Rotation(YAW_RAD, 3, "Z"), verts=bm_cup.verts)
    bmesh.ops.translate(bm_cup, vec=sword_to_world((xl, -saya_half_w(xl) * 1.28, zl)), verts=bm_cup.verts)
    cup_o = bm_to_obj(bm_cup, "Saya_Lens_Cup", col, mats["dark_metal"], smooth=True)
    add_box_uv(cup_o, scale=12.0)
    # Rich recessed ruby cabochon core inside lens
    bm_ld = bmesh.new()
    bmesh.ops.create_uvsphere(bm_ld, u_segments=24, v_segments=14, radius=0.0114)
    for v in bm_ld.verts:
        v.co = sword_to_world((xl + v.co.x, -saya_half_w(xl) * 1.34 + v.co.y * 0.34, zl + v.co.z))
    ld_o = bm_to_obj(bm_ld, "Saya_Lens_Core", col, mats["saya_steady_red"], smooth=True)
    add_box_uv(ld_o, scale=12.0)
    # Curved specular clear glass dome over the ruby core!
    bm_gd = bmesh.new()
    bmesh.ops.create_uvsphere(bm_gd, u_segments=28, v_segments=16, radius=0.0128)
    for v in bm_gd.verts:
        v.co = sword_to_world((xl + v.co.x, -saya_half_w(xl) * 1.36 + v.co.y * 0.42, zl + v.co.z))
    gd_o = bm_to_obj(bm_gd, "Saya_Lens_GlassDome", col, mats["saya_glass"], smooth=True)
    add_box_uv(gd_o, scale=12.0)

    # 3 Dotted accent strips (lower-left, right of lens, far-right before kojiri)
    dotted_groups = [
        ("LowerLeft", -0.140, -0.052, 14, -0.004),
        ("MidRight", 0.215, 0.268, 9, 0.001),
        ("FarRight", 0.355, 0.415, 10, 0.001),
    ]
    for gname, dx0, dx1, count, z_off in dotted_groups:
        # thin dark slot bar behind dots
        bm_bar = bmesh.new()
        bmesh.ops.create_cube(bm_bar, size=1.0)
        xm = (dx0 + dx1) * 0.5
        for v in bm_bar.verts:
            lx = xm + v.co.x * (dx1 - dx0 + 0.010)
            ly = -saya_half_w(xm) * 1.03 + v.co.y * 0.004
            lz = saya_center_z(xm) + z_off + v.co.z * 0.0065
            v.co = sword_to_world((lx, ly, lz))
        bm_to_obj(bm_bar, f"Saya_DotSlot_{gname}", col, mats["dark_metal"], smooth=False)
        for di in range(count):
            t = (di + 0.5) / count
            xx = dx0 + (dx1 - dx0) * t
            bm_d = bmesh.new()
            bmesh.ops.create_cube(bm_d, size=1.0)
            for v in bm_d.verts:
                lx = xx + v.co.x * 0.0028
                ly = -saya_half_w(xx) * 1.11 + v.co.y * 0.0024
                lz = saya_center_z(xx) + z_off + v.co.z * 0.0032
                v.co = sword_to_world((lx, ly, lz))
            bm_to_obj(bm_d, f"Saya_Dot_{gname}_{di}", col, mats["saya_steady_red"], smooth=False)


# ---------------------------------------------------------------------------
# 05_Cord (Sageo): wrapped turns + braided knot + open-air trailing loop!
# ---------------------------------------------------------------------------
def build_sageo_cord(col, mats):
    def make_cord_curve(name, points, depth=0.0056, closed=False):
        c = bpy.data.curves.new(name + "_Curve", type="CURVE")
        c.dimensions = "3D"
        c.bevel_depth = depth
        c.bevel_resolution = 6
        c.resolution_u = 18
        sp = c.splines.new("NURBS")
        sp.points.add(len(points) - 1)
        for i, pt in enumerate(points):
            wp = sword_to_world(pt)
            sp.points[i].co = (wp.x, wp.y, wp.z, 1.0)
        sp.use_cyclic_u = closed
        sp.use_endpoint_u = not closed
        obj = bpy.data.objects.new(name, c)
        obj.data.materials.append(mats["sageo"])
        link_obj(obj, col)
        return obj

    # 6 snug fuller twisted turns wrapped tightly around the saya right of the lens (x ~ 0.246..0.314)
    for k in range(6):
        xc = 0.246 + k * 0.0128
        zc = saya_center_z(xc)
        ry = saya_half_w(xc) + 0.0066
        rz = saya_half_h(xc) + 0.0066
        pts = []
        n = 32
        for s in range(n):
            a = 2.0 * math.pi * s / n
            xo = xc + 0.0028 * math.sin(a + k * 0.7)
            pts.append((xo, math.cos(a) * ry, zc + math.sin(a) * rz))
        make_cord_curve(f"Sageo_WrapTurn_{k}", pts, depth=0.0070, closed=True)

    # Sculpted plump closed braided knot sitting cleanly on TOP of the wrapped turns!
    zk = saya_center_z(0.282) + saya_half_h(0.282) + 0.015
    knot_a = [
        (0.254, 0.002, zk - 0.016),
        (0.252, -0.016, zk + 0.012),
        (0.284, -0.014, zk + 0.028),
        (0.316, 0.004, zk + 0.018),
        (0.300, 0.016, zk + 0.002),
        (0.268, 0.012, zk + 0.004),
        (0.264, 0.002, zk - 0.016),
    ]
    make_cord_curve("Sageo_Knot_A", knot_a, depth=0.0074, closed=True)

    knot_b = [
        (0.258, 0.002, zk - 0.014),
        (0.248, 0.014, zk + 0.020),
        (0.282, -0.004, zk + 0.032),
        (0.310, -0.016, zk + 0.016),
        (0.280, -0.016, zk + 0.002),
        (0.274, 0.000, zk - 0.014),
    ]
    make_cord_curve("Sageo_Knot_B", knot_b, depth=0.0072, closed=True)

    # Iconic fuller open-air crimson loop arching rightwards
    loop_pts = [
        (0.280, -0.006, zk + 0.020),
        (0.328, -0.004, zk + 0.042),
        (0.382, -0.002, zk + 0.062),
        (0.422, 0.002, zk + 0.056),
        (0.406, 0.005, zk + 0.024),
        (0.354, 0.004, zk + 0.014),
        (0.294, 0.003, zk + 0.014),
    ]
    make_cord_curve("Sageo_Loop_Right", loop_pts, depth=0.0069, closed=False)

    ear_l = [
        (0.276, -0.008, zk + 0.018),
        (0.236, -0.012, zk + 0.032),
        (0.204, -0.006, zk + 0.022),
        (0.218, 0.004, zk + 0.008),
        (0.266, 0.006, zk + 0.010),
    ]
    make_cord_curve("Sageo_Loop_Left", ear_l, depth=0.0066, closed=False)


# ---------------------------------------------------------------------------
# 06_Stand (Katana-kake): Grounded flush at Z=0.000, exact saddle contacts!
# ---------------------------------------------------------------------------
def build_stand(col, mats):
    """
    Construct two dark stained-wood uprights placed at display-local X coordinates
    where blade AND scabbard pass directly overhead, with EXACT saddle heights
    computed mathematically from the sword curves!
    """
    # Shift right upright to dx=+0.338 so it clears Sageo wrapped turns (0.254..0.308) with ZERO intersection!
    xs_display = [-0.215, 0.338]
    upright_thick = 0.028
    foot_half_y = 0.088
    foot_h = 0.036
    foot_half_x = 0.026

    # Compute exact display-local Z of blade lower edge & saya bottom directly above each upright!
    def find_sword_x_for_display_x(dx):
        # x_disp = piv.x + sx*cos(tilt) + sz*sin(tilt) -> solve iteratively
        piv = Vector(CFG["katana"]["pivot_local"])
        sx = (dx - piv.x) / math.cos(TILT_RAD)
        return sx

    saddles = {}
    for side, dx in [("L", xs_display[0]), ("R", xs_display[1])]:
        sx = find_sword_x_for_display_x(dx)
        z_ha_s, _ = blade_local_bounds(sx)
        # Blade lower edge point in display coords
        p_blade = sword_to_display((sx, 0.0, z_ha_s))
        # Scabbard underside point in display coords
        z_saya_bot = saya_center_z(sx) - saya_half_h(sx)
        p_saya = sword_to_display((sx, 0.0, z_saya_bot))
        saddles[side] = (p_blade.z, p_saya.z)

        # Broad foot grounded strictly flush at Z = 0.000!
        bm_f = bmesh.new()
        bmesh.ops.create_cube(bm_f, size=1.0)
        for v in bm_f.verts:
            v.co = display_to_world((
                dx + v.co.x * (foot_half_x * 2.0),
                v.co.y * (foot_half_y * 2.0),
                (v.co.z + 0.5) * foot_h,
            ))
        fo = bm_to_obj(bm_f, f"Stand_Foot_{side}", col, mats["wood_stand"], smooth=True)
        add_box_uv(fo, scale=3.2)
        add_bevel_mod(fo, width=0.0025, segments=2)

        # Stepped plinth collar right on top of foot
        bm_p = bmesh.new()
        bmesh.ops.create_cube(bm_p, size=1.0)
        for v in bm_p.verts:
            v.co = display_to_world((
                dx + v.co.x * (foot_half_x * 1.65),
                v.co.y * (foot_half_y * 1.48),
                foot_h + (v.co.z + 0.5) * 0.014,
            ))
        po = bm_to_obj(bm_p, f"Stand_Plinth_{side}", col, mats["wood_stand"], smooth=True)
        add_box_uv(po, scale=3.2)
        add_bevel_mod(po, width=0.0018, segments=2)

        # Graceful curved upright rising from foot top (0.048) to upper saddle cradle (p_blade.z + 0.016 horn tips!)
        zb = p_blade.z
        zs = p_saya.z
        # Side silhouette in (Y, Z) with waist pinch between lower & upper tiers + curved U-saddle cradling blade & scabbard!
        # Lower saddle holds saya directly on front-offset? Both blade & saya share Y=0 plane,
        # so upper horn wraps past saya? Better: graceful front-back offset or split fork arm!
        # LOOK AT REFERENCE: upper saddle cradles blade ABOVE lower crossbar gap; lower horn extends forward (-Y) cradling scabbard!
        # Check: in our coords, blade is directly above scabbard on Y=0 -> so lower saddle cradles scabbard cleanly in Y-groove,
        # and curved rear/main pillar arches cleanly behind scabbard up to blade saddle!
        # V2 Graceful concave-waisted katana-kake upright sculpted via multi-segment curved loft!
        bm_u = bmesh.new()
        def add_block(y0, y1, z0, z1, bevel=0.0022, tx=upright_thick):
            sub = bmesh.new()
            bmesh.ops.create_cube(sub, size=1.0)
            for v in sub.verts:
                v.co = display_to_world((
                    dx + v.co.x * tx,
                    y0 + (v.co.y + 0.5) * (y1 - y0),
                    z0 + (v.co.z + 0.5) * (z1 - z0),
                ))
            bmesh.ops.bevel(sub, geom=list(sub.edges), offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
            me_tmp = bpy.data.meshes.new("_tmp")
            sub.to_mesh(me_tmp); sub.free()
            bm_u.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)

        # Swept concave vertical base pedestal connecting plinth -> lower saddle shelf
        z_bot = foot_h + 0.010
        n_seg = 10
        rings_b = []
        for si in range(n_seg + 1):
            t = si / n_seg
            zz = z_bot + (zs + 0.001 - z_bot) * t
            # Flared base tapering gracefully inward at waist then flaring back to support saya saddle!
            hy_t = 0.056 - 0.018 * math.sin(t * math.pi)
            hx_t = upright_thick * (0.58 - 0.12 * math.sin(t * math.pi))
            ring = [
                bm_u.verts.new(display_to_world((dx - hx_t, -hy_t, zz))),
                bm_u.verts.new(display_to_world((dx + hx_t, -hy_t, zz))),
                bm_u.verts.new(display_to_world((dx + hx_t, hy_t, zz))),
                bm_u.verts.new(display_to_world((dx - hx_t, hy_t, zz))),
            ]
            rings_b.append(ring)
        for si in range(n_seg):
            r0, r1 = rings_b[si], rings_b[si + 1]
            for j in range(4):
                jn = (j + 1) % 4
                bm_u.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
        bm_u.faces.new(list(reversed(rings_b[0])))
        bm_u.faces.new(rings_b[-1])

        # Swept graceful curved rear arch rising behind scabbard up to blade saddle!
        rings_r = []
        for si in range(n_seg + 1):
            t = si / n_seg
            zz = (zs - 0.012) + (zb + 0.001 - (zs - 0.012)) * t
            y_front = 0.020 + 0.010 * math.sin(t * math.pi)
            y_back = 0.054 + 0.008 * math.cos(t * math.pi)
            hx_t = upright_thick * (0.50 - 0.08 * math.sin(t * math.pi))
            ring = [
                bm_u.verts.new(display_to_world((dx - hx_t, y_front, zz))),
                bm_u.verts.new(display_to_world((dx + hx_t, y_front, zz))),
                bm_u.verts.new(display_to_world((dx + hx_t, y_back, zz))),
                bm_u.verts.new(display_to_world((dx - hx_t, y_back, zz))),
            ]
            rings_r.append(ring)
        for si in range(n_seg):
            r0, r1 = rings_r[si], rings_r[si + 1]
            for j in range(4):
                jn = (j + 1) % 4
                bm_u.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
        bm_u.faces.new(list(reversed(rings_r[0])))
        bm_u.faces.new(rings_r[-1])

        # Upper U-saddle shelf & curved cradling horns (exact blade contact at zb!)
        add_block(-0.023, 0.054, zb - 0.017, zb + 0.001, bevel=0.0032)
        add_block(-0.023, -0.008, zb - 0.004, zb + 0.019, bevel=0.0030, tx=upright_thick * 0.92)
        add_block(0.008, 0.029, zb - 0.004, zb + 0.019, bevel=0.0030, tx=upright_thick * 0.92)
        # Lower curved saddle horns cradling scabbard snugly!
        add_block(-0.046, -0.021, zs - 0.004, zs + 0.020, bevel=0.0030, tx=upright_thick * 0.96)
        add_block(0.021, 0.048, zs - 0.004, zs + 0.020, bevel=0.0030, tx=upright_thick * 0.96)

        uo = bm_to_obj(bm_u, f"Stand_Upright_{side}", col, mats["wood_stand"], smooth=True)
        add_box_uv(uo, scale=3.2)
        add_bevel_mod(uo, width=0.0018, segments=2, angle_limit_deg=35)

    # Central horizontal lower crossbar joining Left & Right uprights just above feet!
    z_cb = 0.072
    bm_cb = bmesh.new()
    bmesh.ops.create_cube(bm_cb, size=1.0)
    for v in bm_cb.verts:
        v.co = display_to_world((
            (xs_display[0] + xs_display[1]) * 0.5 + v.co.x * (xs_display[1] - xs_display[0]),
            v.co.y * 0.022,
            z_cb + v.co.z * 0.048,
        ))
    cb = bm_to_obj(bm_cb, "Stand_Crossbar", col, mats["wood_stand"], smooth=True)
    add_box_uv(cb, scale=3.0)
    add_bevel_mod(cb, width=0.0022, segments=2)

    # Inset antique-gold 5-petal SAKURA medallion centered on front face of crossbar!
    xm = (xs_display[0] + xs_display[1]) * 0.5
    p_med = display_to_world((xm, -0.0125, z_cb))
    # Outer dark ring bezel
    bm_bz = bmesh.new()
    bmesh.ops.create_cone(bm_bz, cap_ends=True, segments=32, radius1=0.022, radius2=0.021, depth=0.004)
    bmesh.ops.rotate(bm_bz, matrix=Matrix.Rotation(math.pi * 0.5, 3, "X"), verts=bm_bz.verts)
    bmesh.ops.rotate(bm_bz, matrix=Matrix.Rotation(YAW_RAD, 3, "Z"), verts=bm_bz.verts)
    bmesh.ops.translate(bm_bz, vec=p_med, verts=bm_bz.verts)
    bm_to_obj(bm_bz, "Stand_Medallion_Bezel", col, mats["dark_metal"], smooth=True)
    add_box_uv(bpy.data.objects["Stand_Medallion_Bezel"], scale=12.0)
    # 5 sculpted antique-gold sakura petals + center stamen boss
    bm_sk = bmesh.new()
    for p_i in range(5):
        ang = 2.0 * math.pi * p_i / 5.0 + math.pi * 0.5
        sub = bmesh.new()
        bmesh.ops.create_uvsphere(sub, u_segments=12, v_segments=8, radius=0.0072)
        for v in sub.verts:
            # Flatten into teardrop sakura petal!
            px = v.co.x * 0.85
            py = v.co.y * 0.24 - 0.0026
            pz = v.co.z * 1.25 + 0.0102
            rx = px * math.cos(ang - math.pi * 0.5) - pz * math.sin(ang - math.pi * 0.5)
            rz = px * math.sin(ang - math.pi * 0.5) + pz * math.cos(ang - math.pi * 0.5)
            v.co = display_to_world((xm + rx, -0.0135 + py, z_cb + rz))
        me_tmp = bpy.data.meshes.new("_p")
        sub.to_mesh(me_tmp); sub.free()
        bm_sk.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)
    # Stamen disk
    sub_c = bmesh.new()
    bmesh.ops.create_uvsphere(sub_c, u_segments=14, v_segments=8, radius=0.0042)
    for v in sub_c.verts:
        v.co = display_to_world((xm + v.co.x, -0.0155 + v.co.y * 0.3, z_cb + v.co.z))
    me_tmp = bpy.data.meshes.new("_c")
    sub_c.to_mesh(me_tmp); sub_c.free()
    bm_sk.from_mesh(me_tmp)
    bpy.data.meshes.remove(me_tmp)
    bm_to_obj(bm_sk, "Stand_Sakura_Medallion", col, mats["gold_smooth"], smooth=True)
    add_box_uv(bpy.data.objects["Stand_Sakura_Medallion"], scale=12.0)

    return saddles


# ---------------------------------------------------------------------------
# 07_Room: Complete 360° Atelier + Chipped Basalt Table + Niche + Bonsai + Lantern
# ---------------------------------------------------------------------------
def build_table(col, mats):
    """Freestanding thick stone slab (top flush at Z=0.000!) with chipped fractured perimeter & substantial timber base."""
    W = CFG["slab"]["width"]
    D = CFG["slab"]["depth"]
    T = CFG["slab"]["thickness"]
    floor_z = CFG["room"]["floor_z"]

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=28, use_grid_fill=True)
    rng = random.Random(404)
    for v in bm.verts:
        # Map unit cube [-0.5..0.5] to slab dims, TOP FLUSH at Z=0.000!
        x = v.co.x * W
        y = v.co.y * D
        z = (v.co.z - 0.5) * T
        on_top = v.co.z > 0.49
        on_bot = v.co.z < -0.49
        near_edge = (abs(v.co.x) > 0.47 or abs(v.co.y) > 0.46)
        if not on_top and not on_bot and near_edge:
            # Sharper angular terraced basalt fracture side edge (V2 richness!)
            chip = (
                0.024 * math.sin(x * 11.0 + z * 24.0)
                + 0.015 * math.cos(x * 27.0 - y * 17.0)
                + 0.009 * math.sin(x * 53.0 + z * 41.0)
                + rng.uniform(-0.010, 0.010)
            )
            if abs(v.co.y) >= abs(v.co.x):
                y += math.copysign(chip, v.co.y)
            else:
                x += math.copysign(chip, v.co.x)
        elif on_top and (abs(v.co.y) > 0.465 or abs(v.co.x) > 0.475):
            edge_chip = 0.011 * math.sin(x * 15.0 + y * 11.0) + 0.006 * math.cos(x * 37.0) + rng.uniform(-0.004, 0.004)
            z -= abs(edge_chip)
            if abs(v.co.y) > 0.465:
                y += math.copysign(0.012 * math.sin(x * 13.0), v.co.y)
        v.co = display_to_world((x, y, z))

    slab = bm_to_obj(bm, "Table_Stone_Slab", col, mats["stone_top"], smooth=True)
    slab.data.materials.append(mats["stone_edge"])
    # Assign chipped rock material to side faces, flat mineral slate to top/underside!
    for f in slab.data.polygons:
        f.material_index = 0 if abs(f.normal.z) > 0.72 else 1
    add_box_uv(slab, scale=0.85)

    # Substantial dark timber pedestal legs + stretcher grounded flush at floor_z (-0.78)!
    ped_top = -T
    ped_h = ped_top - floor_z
    for side, sx in [("L", -0.76), ("R", 0.76)]:
        bm_l = bmesh.new()
        bmesh.ops.create_cube(bm_l, size=1.0)
        for v in bm_l.verts:
            v.co = display_to_world((sx + v.co.x * 0.14, v.co.y * 0.62, floor_z + (v.co.z + 0.5) * ped_h))
        lo = bm_to_obj(bm_l, f"Table_Pedestal_{side}", col, mats["wood_room"], smooth=True)
        add_box_uv(lo, scale=1.2)
        add_bevel_mod(lo, width=0.004, segments=2)

    # Apron rails directly under slab underside + lower floor stretcher
    for name, w_x, w_y, z0, z1 in [
        ("Table_Apron_F", 1.56, 0.08, ped_top - 0.12, ped_top),
        ("Table_Apron_B", 1.56, 0.08, ped_top - 0.12, ped_top),
        ("Table_Stretcher", 1.48, 0.12, floor_z + 0.16, floor_z + 0.24),
    ]:
        y_off = -0.24 if "F" in name else (0.24 if "B" in name else 0.0)
        bm_a = bmesh.new()
        bmesh.ops.create_cube(bm_a, size=1.0)
        for v in bm_a.verts:
            v.co = display_to_world((v.co.x * w_x, y_off + v.co.y * w_y, z0 + (v.co.z + 0.5) * (z1 - z0)))
        ao = bm_to_obj(bm_a, name, col, mats["wood_room"], smooth=True)
        add_box_uv(ao, scale=1.2)
        add_bevel_mod(ao, width=0.003, segments=2)


def add_room_box(name, col, cx, cy, cz, sx, sy, sz, mat, uv_scale=0.6, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
    o = bm_to_obj(bm, name, col, mat, smooth=(bevel > 0))
    add_box_uv(o, scale=uv_scale)
    if bevel > 0:
        add_bevel_mod(o, width=bevel, segments=2)
    return o


def build_bonsai(col, mats, pot_center):
    """Sculpted asymmetrical Japanese bonsai with tapered gnarled trunk, branching limbs & layered needle cloud pads!"""
    cx, cy, cz = pot_center
    # Low oval ceramic pot
    bm_p = bmesh.new()
    segs = 32
    rings = []
    prof = [(0.0, 0.088), (0.012, 0.118), (0.056, 0.140), (0.068, 0.146), (0.068, 0.130), (0.048, 0.118)]
    for rz, rr in prof:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm_p.verts.new(Vector((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.78, cz + rz))))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm_p.faces.new((rings[k][s], rings[k + 1][s], rings[k + 1][sn], rings[k][sn]))
    bm_p.faces.new(list(reversed(rings[0])))
    bm_p.faces.new(rings[-1])
    bm_to_obj(bm_p, "Bonsai_Pot", col, mats["ceramic"], smooth=True)

    # Dark soil mound
    bm_so = bmesh.new()
    bmesh.ops.create_uvsphere(bm_so, u_segments=18, v_segments=8, radius=0.115)
    for v in bm_so.verts:
        v.co = Vector((cx + v.co.x, cy + v.co.y * 0.76, cz + 0.052 + max(0.0, v.co.z) * 0.18))
    bm_to_obj(bm_so, "Bonsai_Soil", col, mats["bonsai_bark"], smooth=True)

    # Gnarled sweeping trunk & primary branches using tapered NURBS curves
    def add_branch(name, pts_r):
        c = bpy.data.curves.new(name + "_C", type="CURVE")
        c.dimensions = "3D"
        c.bevel_depth = 1.0
        c.bevel_resolution = 5
        c.resolution_u = 10
        sp = c.splines.new("NURBS")
        sp.points.add(len(pts_r) - 1)
        for i, (px, py, pz, rad) in enumerate(pts_r):
            sp.points[i].co = (cx + px, cy + py, cz + pz, 1.0)
            sp.points[i].radius = rad
        sp.use_endpoint_u = True
        o = bpy.data.objects.new(name, c)
        o.data.materials.append(mats["bonsai_bark"])
        link_obj(o, col)

    add_branch("Bonsai_Trunk", [
        (0.010, 0.00, 0.048, 0.022),
        (0.042, -0.01, 0.105, 0.017),
        (-0.018, 0.01, 0.175, 0.013),
        (-0.068, -0.01, 0.245, 0.010),
        (-0.032, 0.00, 0.305, 0.007),
        (0.008, 0.00, 0.345, 0.004),
    ])
    branches = [
        ("B1", [(-0.018, 0.01, 0.170, 0.010), (-0.115, -0.01, 0.188, 0.007), (-0.185, 0.01, 0.185, 0.004)]),
        ("B2", [(0.032, -0.01, 0.125, 0.010), (0.112, 0.01, 0.155, 0.007), (0.178, -0.01, 0.168, 0.0035)]),
        ("B3", [(-0.055, -0.01, 0.235, 0.008), (-0.145, 0.02, 0.268, 0.005), (-0.195, -0.01, 0.278, 0.003)]),
        ("B4", [(-0.036, 0.00, 0.285, 0.0065), (0.048, -0.01, 0.300, 0.004), (0.105, 0.01, 0.308, 0.0025)]),
    ]
    for bn, pts in branches:
        add_branch(f"Bonsai_{bn}", pts)

    # Fuller layered Japanese pine needle cloud-pad cluster (48 needles/cluster, 18 inst/pad, 11 pads!)
    bm_cl = bmesh.new()
    rng = random.Random(77)
    for ni in range(48):
        ang = rng.uniform(0, 2.0 * math.pi)
        pitch = rng.uniform(0.18, 0.95)
        length = rng.uniform(0.026, 0.044)
        w = 0.0052
        dvec = Vector((math.cos(ang) * math.cos(pitch), math.sin(ang) * math.cos(pitch), math.sin(pitch)))
        side = dvec.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        base = Vector((rng.uniform(-0.024, 0.024), rng.uniform(-0.020, 0.020), rng.uniform(-0.006, 0.008)))
        v0 = bm_cl.verts.new(base - side * w)
        v1 = bm_cl.verts.new(base + side * w)
        v2 = bm_cl.verts.new(base + dvec * length)
        bm_cl.faces.new((v0, v1, v2))
    me_cluster = bpy.data.meshes.new("Bonsai_NeedleCluster_Mesh")
    bm_cl.to_mesh(me_cluster)
    bm_cl.free()
    me_cluster.materials.append(mats["bonsai_needles"])

    pad_centers = [
        (-0.220, 0.00, 0.194, 1.38),
        (-0.155, -0.02, 0.208, 1.25),
        (-0.085, 0.02, 0.214, 1.08),
        (0.180, 0.00, 0.182, 1.32),
        (0.115, 0.02, 0.190, 1.12),
        (-0.195, 0.01, 0.288, 1.30),
        (-0.110, -0.02, 0.302, 1.25),
        (-0.045, 0.01, 0.320, 1.15),
        (0.012, 0.00, 0.356, 1.36),
        (0.095, 0.01, 0.324, 1.15),
        (0.150, -0.01, 0.296, 0.96),
    ]
    for pi, (px, py, pz, sc) in enumerate(pad_centers):
        for j in range(18):
            inst = bpy.data.objects.new(f"Bonsai_Pad_{pi}_{j}", me_cluster)
            inst.location = (cx + px + rng.uniform(-0.042, 0.042) * sc,
                             cy + py + rng.uniform(-0.030, 0.030) * sc,
                             cz + pz + rng.uniform(-0.012, 0.018))
            inst.rotation_euler = (rng.uniform(-0.20, 0.20), rng.uniform(-0.20, 0.20), rng.uniform(0, 6.28))
            inst.scale = (sc * rng.uniform(0.85, 1.25), sc * rng.uniform(0.85, 1.25), rng.uniform(0.62, 0.95))
            link_obj(inst, col)


def build_lantern(col, mats, center, ceil_z):
    """Hanging red chochin paper lantern with bamboo ribs, lacquered end caps, brass wire ring, and cord."""
    lx, ly, lz = center
    rx, rz = 0.074, 0.108

    # Ovoid paper body with clean cylindrical UV for horizontal bamboo rib mask
    bm = bmesh.new()
    segs_u, segs_v = 36, 28
    rings = []
    for j in range(segs_v + 1):
        v = j / segs_v
        ang_v = (v - 0.5) * math.pi * 0.90
        # Slight horizontal bamboo rib corrugation in geometry too!
        rib_bump = 1.0 - 0.022 * abs(math.sin(v * 13.0 * math.pi))
        rad = rx * math.pow(max(0.0, math.cos(ang_v)), 0.72) * rib_bump
        zz = lz + rz * math.sin(ang_v)
        ring = []
        for i in range(segs_u):
            a = 2.0 * math.pi * i / segs_u
            ring.append(bm.verts.new(Vector((lx + math.cos(a) * rad, ly + math.sin(a) * rad, zz))))
        rings.append((v, ring))
    uv = bm.loops.layers.uv.verify()
    for j in range(segs_v):
        v0, r0 = rings[j]
        v1, r1 = rings[j + 1]
        for i in range(segs_u):
            inext = (i + 1) % segs_u
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.loops[0][uv].uv = (i / segs_u, v0)
            f.loops[1][uv].uv = ((i + 1) / segs_u, v0)
            f.loops[2][uv].uv = ((i + 1) / segs_u, v1)
            f.loops[3][uv].uv = (i / segs_u, v1)
    bm_to_obj(bm, "Lantern_PaperBody", col, mats["lantern_paper"], smooth=True)

    # Top & bottom lacquered wood end caps + hanging cord up to niche ceiling
    for sgn, nm in [(1.0, "Top"), (-1.0, "Bot")]:
        bm_c = bmesh.new()
        bmesh.ops.create_cone(bm_c, cap_ends=True, segments=32, radius1=0.044, radius2=0.048, depth=0.022)
        bmesh.ops.translate(bm_c, vec=Vector((lx, ly, lz + sgn * (rz * 0.96))), verts=bm_c.verts)
        co = bm_to_obj(bm_c, f"Lantern_Cap_{nm}", col, mats["lacquer"], smooth=True)
        add_bevel_mod(co, width=0.002, segments=2)

    # Suspension cord + bottom finial tassel stub
    bm_s = bmesh.new()
    cord_h = max(0.05, ceil_z - (lz + rz))
    bmesh.ops.create_cone(bm_s, cap_ends=True, segments=12, radius1=0.003, radius2=0.003, depth=cord_h)
    bmesh.ops.translate(bm_s, vec=Vector((lx, ly, lz + rz + cord_h * 0.5)), verts=bm_s.verts)
    bm_to_obj(bm_s, "Lantern_Cord", col, mats["lacquer"], smooth=True)
    bm_ts = bmesh.new()
    bmesh.ops.create_cone(bm_ts, cap_ends=True, segments=16, radius1=0.010, radius2=0.004, depth=0.036)
    bmesh.ops.translate(bm_ts, vec=Vector((lx, ly, lz - rz - 0.022)), verts=bm_ts.verts)
    bm_to_obj(bm_ts, "Lantern_Tassel", col, mats["lacquer"], smooth=True)


def build_room(col, mats):
    hx = CFG["room"]["half_x"]  # 2.60
    hy = CFG["room"]["half_y"]  # 2.60
    fz = CFG["room"]["floor_z"]  # -0.78
    cz = CFG["room"]["ceil_z"]   # +2.35
    wt = CFG["room"]["wall_thickness"]  # 0.16
    H = cz - fz
    mid_z = (fz + cz) * 0.5

    # Floor & Ceiling (closed tight against walls!)
    add_room_box("Room_Floor", col, 0, 0, fz - 0.05, hx * 2 + wt * 2, hy * 2 + wt * 2, 0.10, mats["floor"], uv_scale=0.38)
    add_room_box("Room_Ceiling", col, 0, 0, cz + 0.05, hx * 2 + wt * 2, hy * 2 + wt * 2, 0.10, mats["wood_room"], uv_scale=0.45)

    # Exposed timber ceiling beams running across X & Y
    for by in [-1.75, -0.58, 0.58, 1.75]:
        add_room_box(f"Room_CeilBeam_X_{by:.2f}", col, 0, by, cz - 0.08, hx * 2, 0.14, 0.16, mats["wood_room"], uv_scale=0.7, bevel=0.005)
    for bx in [-1.60, 0.0, 1.60]:
        add_room_box(f"Room_CeilBeam_Y_{bx:.2f}", col, bx, 0, cz - 0.06, 0.12, hy * 2, 0.12, mats["wood_room"], uv_scale=0.7, bevel=0.004)

    # Corner vertical timber posts & perimeter skirting baseboards (closes all corners cleanly!)
    for ix, sx in enumerate([-hx, hx]):
        for iy, sy in enumerate([-hy, hy]):
            add_room_box(f"Room_CornerPost_{ix}_{iy}", col, sx - math.copysign(0.06, sx), sy - math.copysign(0.06, sy), mid_z, 0.14, 0.14, H, mats["wood_room"], uv_scale=0.8, bevel=0.004)

    # Baseboards around all 4 walls
    add_room_box("Skirt_N", col, 0, hy - 0.02, fz + 0.07, hx * 2, 0.04, 0.14, mats["wood_room"], uv_scale=0.9, bevel=0.003)
    add_room_box("Skirt_S", col, 0, -hy + 0.02, fz + 0.07, hx * 2, 0.04, 0.14, mats["wood_room"], uv_scale=0.9, bevel=0.003)
    add_room_box("Skirt_E", col, hx - 0.02, 0, fz + 0.07, 0.04, hy * 2, 0.14, mats["wood_room"], uv_scale=0.9, bevel=0.003)
    add_room_box("Skirt_W", col, -hx + 0.02, 0, fz + 0.07, 0.04, hy * 2, 0.14, mats["wood_room"], uv_scale=0.9, bevel=0.003)

    # --- HERO WALL (+Y = +2.60) WITH TRUE RECESSED WOODEN NICHE! ---
    # Exact projection-solved niche bounds for yaw=44° / 51mm camera!
    nx0, nx1 = -0.74, 0.38
    nz0, nz1 = 0.38, 0.94
    n_depth = 0.36
    # Wall split around niche aperture (zero boolean ugliness — clean architectural solids!)
    add_room_box("Wall_Hero_Left", col, (-hx + nx0) * 0.5, hy + wt * 0.5, mid_z, nx0 - (-hx), wt, H, mats["plaster"], uv_scale=0.55)
    add_room_box("Wall_Hero_Right", col, (nx1 + hx) * 0.5, hy + wt * 0.5, mid_z, hx - nx1, wt, H, mats["plaster"], uv_scale=0.55)
    add_room_box("Wall_Hero_Bot", col, (nx0 + nx1) * 0.5, hy + wt * 0.5, (fz + nz0) * 0.5, nx1 - nx0, wt, nz0 - fz, mats["plaster"], uv_scale=0.55)
    add_room_box("Wall_Hero_Top", col, (nx0 + nx1) * 0.5, hy + wt * 0.5, (nz1 + cz) * 0.5, nx1 - nx0, wt, cz - nz1, mats["plaster"], uv_scale=0.55)

    # Niche recessed box (back plaster wall + wood liner + proud dark timber frame!)
    n_cx = (nx0 + nx1) * 0.5
    n_cz = (nz0 + nz1) * 0.5
    nw = nx1 - nx0
    nh = nz1 - nz0
    add_room_box("Niche_BackWall", col, n_cx, hy + n_depth, n_cz, nw + 0.16, 0.08, nh + 0.16, mats["plaster"], uv_scale=0.65)
    add_room_box("Niche_FloorShelf", col, n_cx, hy + n_depth * 0.48, nz0 + 0.025, nw + 0.08, n_depth + 0.12, 0.05, mats["wood_room"], uv_scale=1.0, bevel=0.004)
    add_room_box("Niche_Ceiling", col, n_cx, hy + n_depth * 0.48, nz1 - 0.02, nw + 0.08, n_depth + 0.12, 0.04, mats["wood_room"], uv_scale=1.0, bevel=0.003)
    add_room_box("Niche_SideL", col, nx0 + 0.02, hy + n_depth * 0.48, n_cz, 0.04, n_depth + 0.12, nh, mats["wood_room"], uv_scale=1.0, bevel=0.003)
    add_room_box("Niche_SideR", col, nx1 - 0.02, hy + n_depth * 0.48, n_cz, 0.04, n_depth + 0.12, nh, mats["wood_room"], uv_scale=1.0, bevel=0.003)
    # Proud front timber picture-frame molding
    add_room_box("Niche_Trim_T", col, n_cx, hy - 0.025, nz1 + 0.03, nw + 0.18, 0.07, 0.068, mats["wood_room"], uv_scale=1.0, bevel=0.004)
    add_room_box("Niche_Trim_B", col, n_cx, hy - 0.025, nz0 - 0.03, nw + 0.18, 0.07, 0.068, mats["wood_room"], uv_scale=1.0, bevel=0.004)
    add_room_box("Niche_Trim_L", col, nx0 - 0.03, hy - 0.025, n_cz, 0.068, 0.07, nh + 0.04, mats["wood_room"], uv_scale=1.0, bevel=0.004)
    add_room_box("Niche_Trim_R", col, nx1 + 0.03, hy - 0.025, n_cz, 0.068, 0.07, nh + 0.04, mats["wood_room"], uv_scale=1.0, bevel=0.004)

    # Architectural timber posts framing hero wall sections
    for px in [-2.05, 0.90, 1.95]:
        add_room_box(f"Wall_Hero_Post_{px:.2f}", col, px, hy - 0.025, mid_z, 0.085, 0.065, H, mats["wood_room"], uv_scale=0.8, bevel=0.003)
    # Horizontal top frieze rail
    add_room_box("Wall_Hero_Frieze", col, 0, hy - 0.02, 1.98, hx * 2, 0.055, 0.08, mats["wood_room"], uv_scale=0.9, bevel=0.003)

    # Bonsai (niche left) & Hanging Paper Lantern (niche right) — centered cleanly inside frame!
    bonsai_pos = (nx0 + 0.44, hy + 0.19, nz0 + 0.05)
    build_bonsai(col, mats, bonsai_pos)
    lantern_pos = (nx1 - 0.30, hy + 0.17, nz0 + 0.26)
    build_lantern(col, mats, lantern_pos, nz1 - 0.04)

    # --- LEFT WINDOW WALL (-X = -2.60) — SHOJI LATTICE WITH REAL DEPTH! ---
    wy0, wy1 = -1.65, 2.52
    wz0, wz1 = -0.22, 2.02
    add_room_box("Wall_Win_L", col, -hx - wt * 0.5, (-hy + wy0) * 0.5, mid_z, wt, wy0 - (-hy), H, mats["plaster"], uv_scale=0.55)
    add_room_box("Wall_Win_R", col, -hx - wt * 0.5, (wy1 + hy) * 0.5, mid_z, wt, hy - wy1, H, mats["plaster"], uv_scale=0.55)
    add_room_box("Wall_Win_Bot", col, -hx - wt * 0.5, (wy0 + wy1) * 0.5, (fz + wz0) * 0.5, wt, wy1 - wy0, wz0 - fz, mats["plaster"], uv_scale=0.55)
    add_room_box("Wall_Win_Top", col, -hx - wt * 0.5, (wy0 + wy1) * 0.5, (wz1 + cz) * 0.5, wt, wy1 - wy0, cz - wz1, mats["plaster"], uv_scale=0.55)
    # Deep sill & jambs
    add_room_box("Win_Sill", col, -hx - 0.02, (wy0 + wy1) * 0.5, wz0 - 0.025, 0.24, wy1 - wy0 + 0.14, 0.05, mats["wood_room"], uv_scale=1.0, bevel=0.004)
    add_room_box("Win_Header", col, -hx - 0.02, (wy0 + wy1) * 0.5, wz1 + 0.025, 0.24, wy1 - wy0 + 0.14, 0.05, mats["wood_room"], uv_scale=1.0, bevel=0.004)
    add_room_box("Win_Jamb_F", col, -hx - 0.02, wy0 - 0.03, (wz0 + wz1) * 0.5, 0.22, 0.06, wz1 - wz0, mats["wood_room"], uv_scale=1.0, bevel=0.003)
    add_room_box("Win_Jamb_B", col, -hx - 0.02, wy1 + 0.03, (wz0 + wz1) * 0.5, 0.22, 0.06, wz1 - wz0, mats["wood_room"], uv_scale=1.0, bevel=0.003)
    # Translucent shoji paper plane set 0.05m BACK behind mullions (visible_shadow=False so window key beams crisp lattice shadows through it!)
    sp_obj = add_room_box("Win_ShojiPaper", col, -hx - 0.09, (wy0 + wy1) * 0.5, (wz0 + wz1) * 0.5, 0.008, wy1 - wy0, wz1 - wz0, mats["shoji_paper"], uv_scale=1.0)
    sp_obj.visible_shadow = False
    # Dark outer enclosure backing plane behind window light (no void leak when checking outside)
    ob_obj = add_room_box("Win_OuterLightBox", col, -hx - 0.85, (wy0 + wy1) * 0.5, (wz0 + wz1) * 0.5, 0.08, wy1 - wy0 + 1.2, wz1 - wz0 + 1.2, mats["shoji_paper"], uv_scale=1.0)
    ob_obj.visible_shadow = False
    # Denser traditional 3D timber kumiko lattice mullions (15x11 panes casting richer diagonal light!)
    for yi in range(16):
        yy = wy0 + (wy1 - wy0) * (yi / 15.0)
        add_room_box(f"Win_Mullion_V_{yi}", col, -hx - 0.04, yy, (wz0 + wz1) * 0.5, 0.036, 0.018 if yi not in (0, 5, 10, 15) else 0.046, wz1 - wz0, mats["wood_room"], uv_scale=1.2, bevel=0.002)
    for zi in range(12):
        zz = wz0 + (wz1 - wz0) * (zi / 11.0)
        add_room_box(f"Win_Mullion_H_{zi}", col, -hx - 0.04, (wy0 + wy1) * 0.5, zz, 0.036, wy1 - wy0, 0.018 if zi not in (0, 11) else 0.040, mats["wood_room"], uv_scale=1.2, bevel=0.002)

    # --- RIGHT RETURN WALL (+X = +2.60): SHALLOW BUILT-IN CABINET + VESSEL ---
    add_room_box("Wall_Right", col, hx + wt * 0.5, 0, mid_z, wt, hy * 2, H, mats["plaster"], uv_scale=0.55)
    for py in [-1.6, 0.0, 1.6]:
        add_room_box(f"Wall_Right_Post_{py:.1f}", col, hx - 0.025, py, mid_z, 0.065, 0.085, H, mats["wood_room"], uv_scale=0.8, bevel=0.003)
    # Shallow wooden tansu cabinet (depth 0.34m)
    cab_y0, cab_y1 = -1.35, 1.35
    cab_top = 0.04
    add_room_box("Cabinet_Body", col, hx - 0.17, 0, (fz + cab_top) * 0.5, 0.34, cab_y1 - cab_y0, cab_top - fz, mats["wood_room"], uv_scale=0.8, bevel=0.004)
    add_room_box("Cabinet_Counter", col, hx - 0.19, 0, cab_top + 0.018, 0.38, cab_y1 - cab_y0 + 0.06, 0.036, mats["wood_room"], uv_scale=0.9, bevel=0.004)
    # 4 Sliding wood doors with slight depth stagger + dark recessed pulls
    for di in range(4):
        dy = -1.01 + di * 0.675
        ox = hx - 0.35 - (0.014 if di % 2 == 0 else 0.0)
        add_room_box(f"Cabinet_Door_{di}", col, ox, dy, (fz + 0.08 + cab_top - 0.02) * 0.5, 0.022, 0.66, cab_top - fz - 0.12, mats["wood_stand"], uv_scale=0.9, bevel=0.003)
        add_room_box(f"Cabinet_Pull_{di}", col, ox - 0.014, dy + (0.24 if di % 2 == 0 else -0.24), -0.34, 0.012, 0.032, 0.088, mats["lacquer"], uv_scale=1.0, bevel=0.002)
    # Low sculpted ceramic stoneware vessel resting cleanly on cabinet counter
    bm_v = bmesh.new()
    segs = 32
    prof_v = [(0.0, 0.068), (0.02, 0.095), (0.095, 0.128), (0.165, 0.105), (0.195, 0.064), (0.215, 0.072), (0.215, 0.056), (0.17, 0.048)]
    rings = []
    vx, vy, vz = hx - 0.19, 0.48, cab_top + 0.036
    for rz, rr in prof_v:
        ring = [bm_v.verts.new(Vector((vx + math.cos(2 * math.pi * s / segs) * rr, vy + math.sin(2 * math.pi * s / segs) * rr, vz + rz))) for s in range(segs)]
        rings.append(ring)
    for k in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm_v.faces.new((rings[k][s], rings[k + 1][s], rings[k + 1][sn], rings[k][sn]))
    bm_v.faces.new(list(reversed(rings[0])))
    bm_to_obj(bm_v, "Cabinet_CeramicVessel", col, mats["ceramic"], smooth=True)

    # --- REAR WALL (-Y = -2.60, behind hero camera): SLIDING DOORS + BENCH + TEXTILE ---
    add_room_box("Wall_Rear", col, 0, -hy - wt * 0.5, mid_z, hx * 2, wt, H, mats["plaster"], uv_scale=0.55)
    # Timber door frame & threshold track
    add_room_box("Rear_Threshold", col, 0, -hy + 0.04, fz + 0.025, 2.50, 0.10, 0.05, mats["wood_room"], uv_scale=0.9, bevel=0.003)
    add_room_box("Rear_Header", col, 0, -hy + 0.04, 1.48, 2.50, 0.10, 0.09, mats["wood_room"], uv_scale=0.9, bevel=0.003)
    add_room_box("Rear_FrameL", col, -1.24, -hy + 0.04, (fz + 1.48) * 0.5, 0.08, 0.10, 1.48 - fz, mats["wood_room"], uv_scale=0.9, bevel=0.003)
    add_room_box("Rear_FrameR", col, 1.24, -hy + 0.04, (fz + 1.48) * 0.5, 0.08, 0.10, 1.48 - fz, mats["wood_room"], uv_scale=0.9, bevel=0.003)
    # Closed sliding wooden fusuma doors with vertical stiles & recessed pulls
    for si, sx in enumerate([-0.58, 0.58]):
        oy = -hy + (0.045 if si == 0 else 0.072)
        add_room_box(f"Rear_SlidingDoor_{si}", col, sx, oy, (fz + 0.05 + 1.44) * 0.5, 1.20, 0.026, 1.39 - fz, mats["wood_stand"], uv_scale=0.65, bevel=0.003)
        add_room_box(f"Rear_DoorPull_{si}", col, sx + (0.48 if si == 0 else -0.48), oy + 0.018, 0.12, 0.042, 0.012, 0.095, mats["lacquer"], uv_scale=1.0, bevel=0.002)
    # Low timber bench positioned cleanly to right of hero camera cone (so reverse 180° orbit sees composed interior!)
    bx, by = 1.15, -hy + 0.36
    b_top = fz + 0.42
    add_room_box("Rear_Bench_Top", col, bx, by, b_top - 0.025, 1.28, 0.38, 0.05, mats["wood_stand"], uv_scale=1.0, bevel=0.004)
    add_room_box("Rear_Bench_LegL", col, bx - 0.50, by, (fz + b_top - 0.05) * 0.5, 0.06, 0.32, b_top - 0.05 - fz, mats["wood_stand"], uv_scale=1.0, bevel=0.003)
    add_room_box("Rear_Bench_LegR", col, bx + 0.50, by, (fz + b_top - 0.05) * 0.5, 0.06, 0.32, b_top - 0.05 - fz, mats["wood_stand"], uv_scale=1.0, bevel=0.003)
    # Soft folded textile resting cleanly on bench
    for li, (tz, sy_l) in enumerate([(b_top + 0.016, 0.28), (b_top + 0.046, 0.26)]):
        add_room_box(f"Rear_FoldedTextile_{li}", col, bx - 0.22 + li * 0.02, by, tz, 0.38 - li * 0.02, sy_l, 0.032, mats["textile"], uv_scale=2.0, bevel=0.012)

    return bonsai_pos, lantern_pos


# ---------------------------------------------------------------------------
# 08_Lighting & 09_Probes & Static Volumetric Window Haze
# ---------------------------------------------------------------------------
def point_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def build_lighting_and_probes(col_light, col_probe, ctrl, mats, lantern_pos, bonsai_pos):
    hx = CFG["room"]["half_x"]

    # 1. Tight point-like cool window key light beyond dense kumiko mullions -> razor-crisp diagonal beams!
    lk_d = bpy.data.lights.new("Light_Window_Key", type="AREA")
    lk_d.shape = "RECTANGLE"
    lk_d.size = 0.36
    lk_d.size_y = 0.36
    lk_d.color = (0.64, 0.78, 1.0)
    lk_d.energy = 2150.0
    lk_d.spread = math.radians(46.0)
    lk = bpy.data.objects.new("Light_Window_Key", lk_d)
    lk.location = (-hx - 0.72, 0.44, 1.44)
    point_at(lk, (-0.30, 2.60, 0.42))
    link_obj(lk, col_light)

    # 2. Controlled narrow specular strip light angled to carve the razor-thin silver reflection & spine!
    ls_d = bpy.data.lights.new("Light_Blade_RimStrip", type="AREA")
    ls_d.shape = "RECTANGLE"
    ls_d.size = 1.95
    ls_d.size_y = 0.07
    ls_d.color = (0.86, 0.92, 1.0)
    ls_d.energy = 32.0
    ls_d.spread = math.radians(42.0)
    ls = bpy.data.objects.new("Light_Blade_RimStrip", ls_d)
    ls.location = display_to_world((-0.10, -0.78, 0.94))
    point_at(ls, display_to_world((0.02, 0.0, 0.30)))
    link_obj(ls, col_light)

    # 2b. Dedicated Damascus flat-grazing cool-silver reflection card so swirling layers gleam tip to habaki!
    lrf_d = bpy.data.lights.new("Light_Blade_ReflectSoftbox", type="AREA")
    lrf_d.shape = "RECTANGLE"
    lrf_d.size = 2.80
    lrf_d.size_y = 0.72
    lrf_d.color = (0.80, 0.89, 1.0)
    lrf_d.energy = 15.0
    lrf_d.spread = math.radians(64.0)
    lrf = bpy.data.objects.new("Light_Blade_ReflectSoftbox", lrf_d)
    lrf.location = display_to_world((-0.15, -1.25, 0.38))
    point_at(lrf, display_to_world((0.06, 0.0, 0.28)))
    link_obj(lrf, col_light)

    # 2c. Ultra-quiet cool fill keeping charcoal plaster rich #252527 (zero flat washout!)
    laf_d = bpy.data.lights.new("Light_Atelier_CoolFill", type="AREA")
    laf_d.shape = "RECTANGLE"
    laf_d.size = 3.2
    laf_d.size_y = 2.2
    laf_d.color = (0.64, 0.75, 0.90)
    laf_d.energy = 5.0
    laf = bpy.data.objects.new("Light_Atelier_CoolFill", laf_d)
    laf.location = (-0.95, 0.15, 1.45)
    point_at(laf, (-0.35, 2.60, 0.40))
    link_obj(laf, col_light)

    # 3. Gentle cool reverse fill for clean 360° orbit sculpting (never washes out shadows!)
    lr_d = bpy.data.lights.new("Light_Reverse_Fill", type="AREA")
    lr_d.shape = "RECTANGLE"
    lr_d.size = 2.2
    lr_d.size_y = 1.4
    lr_d.color = (0.58, 0.70, 0.88)
    lr_d.energy = 10.5
    lr = bpy.data.objects.new("Light_Reverse_Fill", lr_d)
    lr.location = (0.85, 1.45, 1.55)
    point_at(lr, (-0.35, -1.65, -0.10))
    link_obj(lr, col_light)

    # 4. Dynamic soft red lantern light + subtle niche bounce (linked to CTRL_Animation!)
    lant_expr = (
        "base * (1.0 + v * (0.55*sin(2*pi*(((frame-1)%max(L,1))/max(L,1))) "
        "+ 0.30*sin(4*pi*(((frame-1)%max(L,1))/max(L,1)) + 1.3) "
        "+ 0.25*sin(6*pi*(((frame-1)%max(L,1))/max(L,1)) + 3.1) "
        "- 0.22*(sin(2*pi*(((frame-1)%max(L,1))/max(L,1)) + 2.1)**2))) * em * tint"
    )
    ll_d = bpy.data.lights.new("Light_Lantern_Point", type="POINT")
    ll_d.color = (1.0, 0.04, 0.03)
    ll_d.energy = 9.5
    ll_d.shadow_soft_size = 0.09
    ll = bpy.data.objects.new("Light_Lantern_Point", ll_d)
    ll.location = lantern_pos
    link_obj(ll, col_light)
    add_driver(ll_d, "energy", ctrl, lant_expr.replace("base", "9.5"), [
        ("v", '["Lantern Variation"]'), ("L", '["Loop Frames"]'), ("em", '["Emission Master"]'), ("tint", '["Crimson Tint"]')
    ])

    ln_d = bpy.data.lights.new("Light_Niche_Bounce", type="AREA")
    ln_d.shape = "DISK"
    ln_d.size = 0.30
    ln_d.color = (0.98, 0.025, 0.02)
    ln_d.energy = 3.8
    ln = bpy.data.objects.new("Light_Niche_Bounce", ln_d)
    ln.location = (lantern_pos[0] - 0.10, lantern_pos[1] - 0.14, lantern_pos[2] - 0.02)
    point_at(ln, (bonsai_pos[0] + 0.04, bonsai_pos[1] + 0.18, bonsai_pos[2] + 0.18))
    link_obj(ln, col_light)
    add_driver(ln_d, "energy", ctrl, lant_expr.replace("base", "3.8"), [
        ("v", '["Lantern Variation"]'), ("L", '["Loop Frames"]'), ("em", '["Emission Master"]'), ("tint", '["Crimson Tint"]')
    ])

    # 5. Staggered broken crimson stone pools matching reference (left under tip/foot + faint right!)
    spill_configs = [
        ("Light_Spill_BladeTip", (-0.34, -0.05, 0.16), (-0.36, -0.18, 0.0), 0.34, 0.36, 0.12),
        ("Light_Spill_BladeMid", (-0.08, -0.06, 0.17), (-0.10, -0.16, 0.0), 0.42, 0.18, 0.45),
        ("Light_Spill_SayaL", (-0.21, -0.12, 0.085), (-0.22, -0.22, 0.0), 0.22, 0.40, 0.18),
        ("Light_Spill_SayaC", (0.14, -0.12, 0.115), (0.16, -0.24, 0.0), 0.28, 0.28, 0.61),
    ]
    for nm, loc_s, tgt_s, sz, base_e, ph in spill_configs:
        sd = bpy.data.lights.new(nm, type="AREA")
        sd.shape = "RECTANGLE"
        sd.size = sz
        sd.size_y = 0.05
        sd.color = (1.0, 0.008, 0.010)
        sd.energy = base_e
        sd.spread = math.radians(108.0)
        so = bpy.data.objects.new(nm, sd)
        so.location = sword_to_world(loc_s) if "Blade" in nm else display_to_world(loc_s)
        point_at(so, display_to_world(tgt_s))
        link_obj(so, col_light)
        sp_expr = f"{base_e:.2f} * (1.0 + s * sin(2*pi*(((frame-1)%max(L,1))/max(L,1) + {ph:.2f}))) * sp * em * tint"
        add_driver(sd, "energy", ctrl, sp_expr, [
            ("s", '["Blade Shimmer"]' if "Blade" in nm else '["Scabbard Shimmer"]'),
            ("L", '["Loop Frames"]'),
            ("sp", '["Spill Strength"]'),
            ("em", '["Emission Master"]'),
            ("tint", '["Crimson Tint"]'),
        ])

    # Static restrained volumetric window haze box inside left quadrant (never animated!)
    bm_hz = bmesh.new()
    bmesh.ops.create_cube(bm_hz, size=1.0)
    for v in bm_hz.verts:
        v.co = Vector((-1.35 + v.co.x * 2.3, 0.35 + v.co.y * 3.4, 0.85 + v.co.z * 2.6))
    bm_to_obj(bm_hz, "Volumetric_Window_Haze", col_light, mats["haze"], smooth=False)

    # Dark cold ambient World (keeps shadows crisp & quiet charcoal without flat wash)
    world = bpy.data.worlds.new("Atelier_World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.014, 0.017, 0.024, 1.0)
        bg.inputs["Strength"].default_value = 0.35

    # --- PROBES ---
    # 1. Light Probe Volume covering enclosed atelier clear of solid walls!
    bpy.ops.object.lightprobe_add(type="VOLUME", location=(0.0, 0.0, 0.78))
    pv = bpy.context.active_object
    pv.name = "Probe_Room_Volume"
    pv.scale = (2.32, 2.32, 1.38)  # bounds inside ±2.60 walls, -0.60..+2.16 Z!
    pv.data.resolution_x = 10
    pv.data.resolution_y = 10
    pv.data.resolution_z = 6
    pv.data.intensity = 1.0
    pv.data.capture_indirect = True
    pv.data.capture_emission = False  # isolate moving red emission from static GI bake!
    pv.data.clamp_indirect = 3.0
    link_obj(pv, col_probe)

    # 2. Local Sphere Reflection Probe centered at katana display with box parallax fitted to room!
    bpy.ops.object.lightprobe_add(type="SPHERE", location=display_to_world((0.0, 0.0, 0.28)))
    ps = bpy.context.active_object
    ps.name = "Probe_Display_Sphere"
    ps.data.influence_type = "BOX"
    ps.data.influence_distance = 3.1
    ps.data.falloff = 0.25
    ps.data.use_custom_parallax = True
    ps.data.parallax_type = "BOX"
    ps.data.parallax_distance = 2.60
    ps.scale = (2.58, 2.58, 1.56)
    link_obj(ps, col_probe)

    # 3. Secondary Sphere Probe in rear half for reverse orbit reflections
    bpy.ops.object.lightprobe_add(type="SPHERE", location=(0.0, -1.35, 0.65))
    ps2 = bpy.context.active_object
    ps2.name = "Probe_Rear_Sphere"
    for candidate in ("SPHERE", "ELIPSOID", "ELLIPSOID", "BOX"):
        try:
            ps2.data.influence_type = candidate
            break
        except TypeError:
            continue
    ps2.data.influence_distance = 2.4
    ps2.data.falloff = 0.45
    link_obj(ps2, col_probe)


# ---------------------------------------------------------------------------
# Cameras: Locked Hero Camera + Unkeyed Manual Inspection Orbit Rig
# ---------------------------------------------------------------------------
def build_cameras(col_ctrl):
    # Hero camera (active delivery camera, LOCKED transforms!)
    cd = bpy.data.cameras.new("Hero_Camera")
    cd.lens = CFG["camera"]["focal_mm"]
    cd.sensor_width = CFG["camera"]["sensor_width_mm"]
    cd.clip_start = 0.05
    cd.clip_end = 50.0
    cd.dof.use_dof = CFG["camera"]["use_dof"]
    cd.dof.aperture_fstop = CFG["camera"]["fstop"]
    cam = bpy.data.objects.new("Hero_Camera", cd)
    cam.location = display_to_world(CFG["camera"]["local_pos"])
    tgt = display_to_world(CFG["camera"]["local_target"])
    point_at(cam, tgt)
    cd.dof.focus_distance = (cam.location - tgt).length
    # Lock hero camera transform
    cam.lock_location = (True, True, True)
    cam.lock_rotation = (True, True, True)
    cam.lock_scale = (True, True, True)
    link_obj(cam, col_ctrl)
    bpy.context.scene.camera = cam

    # Unkeyed manual inspection pivot + orbit camera for artist QA
    piv = bpy.data.objects.new("Inspection_Pivot", None)
    piv.empty_display_type = "PLAIN_AXES"
    piv.empty_display_size = 0.25
    piv.location = display_to_world(CFG["orbit_rig"]["pivot_local"])
    piv.rotation_euler = (0.0, 0.0, YAW_RAD)
    link_obj(piv, col_ctrl)

    icd = bpy.data.cameras.new("Inspection_Camera")
    icd.lens = CFG["orbit_rig"]["focal_mm"]
    icd.sensor_width = 36.0
    icd.clip_start = 0.05
    icd.clip_end = 50.0
    icam = bpy.data.objects.new("Inspection_Camera", icd)
    icam.parent = piv
    icam.location = (0.0, -CFG["orbit_rig"]["radius"], CFG["orbit_rig"]["elevation_z"] - CFG["orbit_rig"]["pivot_local"][2])
    point_at(icam, (0.0, 0.0, 0.0))
    link_obj(icam, col_ctrl)
    return cam, piv, icam


# ---------------------------------------------------------------------------
# EEVEE Settings, Color Management, Subtle Compositor Glare
# ---------------------------------------------------------------------------
def configure_eevee():
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x = CFG["render_size"][0]
    s.render.resolution_y = CFG["render_size"][1]
    s.render.resolution_percentage = 100
    s.render.fps = CFG["fps"]
    s.frame_start = CFG["frame_start"]
    s.frame_end = CFG["frame_end"]
    s.frame_set(CFG["frame_hero"])

    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "16"
    s.render.image_settings.compression = 15

    # AgX view transform with punchy shadows matching reference noir contrast!
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Punchy"
    except Exception:
        s.view_settings.look = "None"
    # Save clean baked hero still immediately after updating!
    s.view_settings.exposure = -0.38
    s.view_settings.gamma = 1.0

    # EEVEE native ray tracing, shadows & samples (balanced crisp 4K + stable Vega 8 VRAM!)
    ee = s.eevee
    ee.taa_samples = 24
    ee.taa_render_samples = 64
    ee.use_raytracing = True
    ee.ray_tracing_method = "SCREEN"
    if hasattr(ee, "ray_tracing_options"):
        ee.ray_tracing_options.resolution_scale = "2"
        ee.ray_tracing_options.use_denoise = True
    ee.use_shadows = True
    ee.shadow_pool_size = "1024"
    ee.shadow_ray_count = 1
    ee.shadow_step_count = 6
    ee.shadow_resolution_scale = 1.0
    ee.use_overscan = True
    ee.overscan_size = 5.0
    ee.gi_irradiance_pool_size = "16"
    ee.gi_cubemap_resolution = "512"
    ee.gi_visibility_resolution = "16"
    ee.volumetric_start = 0.2
    ee.volumetric_end = 9.0
    ee.volumetric_tile_size = "8"
    ee.volumetric_samples = 32
    ee.use_volumetric_shadows = True
    ee.clamp_surface_direct = 18.0
    ee.clamp_surface_indirect = 8.0

    # Subtle compositor glare strictly on hottest filaments (keeps steel grain crisp without glare!)
    s.render.use_compositing = True
    try:
        ng = bpy.data.node_groups.new("Katana_Compositor", "CompositorNodeTree")
        s.compositing_node_group = ng
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        gl.location = (280, 0)
        # Handle Blender 4/5 glare properties safely
        if hasattr(gl, "glare_type"):
            gl.glare_type = "FOG_GLOW"
        if "Type" in gl.inputs:
            gl.inputs["Type"].default_value = "Fog Glow"
        if "Threshold" in gl.inputs:
            gl.inputs["Threshold"].default_value = 1.75
        if "Size" in gl.inputs:
            gl.inputs["Size"].default_value = 0.65
        if "Strength" in gl.inputs:
            gl.inputs["Strength"].default_value = 0.34
        if hasattr(gl, "threshold"):
            gl.threshold = 1.75
        if hasattr(gl, "mix"):
            gl.mix = -0.76
        co = ng.nodes.new("NodeGroupOutput")
        ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], co.inputs["Image"])
        print("Compositor configured via compositing_node_group.")
    except Exception as e:
        print("Compositor setup skipped/fallback:", e)


def main():
    clear_scene()
    col_blade = make_col("01_Blade")
    col_fit = make_col("02_Fittings")
    col_wrap = make_col("03_Wrap")
    col_saya = make_col("04_Scabbard")
    col_cord = make_col("05_Cord")
    col_stand = make_col("06_Stand")
    col_room = make_col("07_Room")
    col_light = make_col("08_Lighting")
    col_probe = make_col("09_Probes")
    col_ctrl = make_col("10_Controls")

    ctrl = build_controller(col_ctrl)
    mats = build_materials(ctrl)
    build_blade(col_blade, mats)
    build_fittings(col_fit, mats)
    build_handle_wrap(col_wrap, mats)
    build_scabbard(col_saya, mats)
    build_sageo_cord(col_cord, mats)
    saddles = build_stand(col_stand, mats)
    build_table(col_room, mats)
    bonsai_pos, lantern_pos = build_room(col_room, mats)
    build_lighting_and_probes(col_light, col_probe, ctrl, mats, lantern_pos, bonsai_pos)
    build_cameras(col_ctrl)
    configure_eevee()

    # Save unpacked once? Pack all textures straight into asset.blend!
    bpy.ops.file.pack_all()
    bpy.context.scene.frame_set(CFG["frame_hero"])
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"SAVED MASTER SCENE: {BLEND_PATH}")
    print(f"Stand exact saddle Z contacts (L, R): {saddles}")
    print(f"Lantern center world: {lantern_pos}, Bonsai base world: {bonsai_pos}")


if __name__ == "__main__":
    main()
