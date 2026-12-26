import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import clear_scene, make_mat, add_obj_from_bmesh, create_curve_tube, set_smooth, export_glb

def lathe_profile(bm, profile_pts, segs=32, mat_idx=0, offset=(0, 0, 0)):
    """Revolve (radius, z) pairs around Z axis into clean smooth geometry."""
    ox, oy, oz = offset
    rings = []
    for r, z in profile_pts:
        ring = []
        for s in range(segs):
            a = s * math.tau / segs
            ring.append(bm.verts.new(Vector((math.cos(a) * r + ox, math.sin(a) * r + oy, z + oz))))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(segs):
            ns = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
            f.material_index = mat_idx
    return rings


def build_tea_ceremony_set(out_path):
    """Build the ultra-detailed close-up Japanese Tea Ceremony interior centerpiece (matching 00:14!):
    - Low dark-lacquer chabudai table
    - Glossy black & gold kintsugi matcha bowl (chawan) with vibrant frothy green matcha & floating 5-petal sakura
    - Bamboo whisk (chasen) with 28 fine curved prongs & bamboo scoop (chashaku)
    - Black sakura-accented tea caddy (natsume)
    - White glazed lidded porcelain jar (mizusashi)
    - Cast-iron tetsubin kettle with arched handle & spout on warm wooden charcoal brazier (furo)
    - White lacquer plate with 3 sculpted colorful wagashi sweets (pink, lavender, matcha) + kuromoji pick
    - Ceramic incense burner (koro)
    - Two delicate porcelain teacups + hanging translucent glass wind chime (furin)"""
    clear_scene()

    lacquer_dark = make_mat("ChabudaiLacquer", (0.09, 0.045, 0.025), roughness=0.14, coat=0.85)
    kintsugi_black = make_mat("KintsugiBlackGlaze", (0.03, 0.04, 0.07), roughness=0.12, coat=0.90)
    kintsugi_gold = make_mat("KintsugiGoldVein", (0.96, 0.76, 0.22), metallic=0.95, roughness=0.18)
    matcha_green = make_mat("MatchaFoamGreen", (0.20, 0.56, 0.14), roughness=0.42, coat=0.35)
    sakura_pink = make_mat("TeaSakuraPink", (0.98, 0.62, 0.78), roughness=0.45)
    bamboo_mat = make_mat("BambooNatural", (0.76, 0.62, 0.34), roughness=0.58)
    porcelain_white = make_mat("PorcelainWhite", (0.95, 0.94, 0.92), roughness=0.14, coat=0.75)
    cast_iron = make_mat("TetsubinCastIron", (0.045, 0.045, 0.05), metallic=0.55, roughness=0.68)
    brazier_wood = make_mat("BrazierWood", (0.32, 0.14, 0.06), roughness=0.48, coat=0.25)
    ember_glow = make_mat("CharcoalEmber", (1.0, 0.28, 0.04), roughness=0.8,
                          emission=(1.0, 0.32, 0.05), emission_strength=3.8)
    wagashi_pink = make_mat("WagashiPink", (0.96, 0.68, 0.80), roughness=0.55)
    wagashi_lav = make_mat("WagashiLavender", (0.86, 0.80, 0.92), roughness=0.55)
    wagashi_green = make_mat("WagashiMatcha", (0.34, 0.66, 0.24), roughness=0.55)
    glass_furin = make_mat("FurinGlass", (0.82, 0.92, 1.0), roughness=0.06, transmission=0.88, ior=1.48, alpha=0.55)
    red_accent = make_mat("FurinRed", (0.82, 0.12, 0.08), roughness=0.35)

    # 1. Low dark-lacquer chabudai table (width 2.0m, depth 1.35m, top at Z=0.38m)
    bm = bmesh.new()
    ret = bmesh.ops.create_cube(bm, size=1.0)
    for v in ret["verts"]:
        v.co.x *= 2.05
        v.co.y *= 1.36
        v.co.z = v.co.z * 0.065 + 0.35
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.014, segments=3, affect='EDGES')
    # 4 gracefully splayed table legs
    for sx in (-0.82, 0.82):
        for sy in (-0.50, 0.50):
            ret_l = bmesh.ops.create_cube(bm, size=1.0)
            for v in ret_l["verts"]:
                taper = 0.72 if v.co.z < 0 else 1.0
                v.co.x = v.co.x * 0.085 * taper + sx
                v.co.y = v.co.y * 0.085 * taper + sy
                v.co.z = (v.co.z + 0.5) * 0.34
    add_obj_from_bmesh("ChabudaiTable", bm, mat=lacquer_dark, smooth=True)

    table_z = 0.382

    # 2. Hero Kintsugi Matcha Bowl (chawan) centered on table (0, 0, table_z)
    bm_bowl = bmesh.new()
    bowl_profile = [
        (0.001, 0.0),
        (0.082, 0.0),
        (0.088, 0.022),  # foot ring (kodai)
        (0.115, 0.042),
        (0.148, 0.088),
        (0.162, 0.145),
        (0.165, 0.188),  # outer rim
        (0.156, 0.194),  # rounded lip
        (0.146, 0.186),
        (0.138, 0.130),
        (0.105, 0.055),
        (0.001, 0.036),
    ]
    lathe_profile(bm_bowl, bowl_profile, segs=40, mat_idx=0, offset=(0.0, 0.0, table_z))
    # Frothy matcha green tea disc inside bowl
    matcha_profile = [(0.001, 0.142), (0.06, 0.145), (0.12, 0.142), (0.145, 0.146)]
    lathe_profile(bm_bowl, matcha_profile, segs=36, mat_idx=2, offset=(0.0, 0.0, table_z))

    # Sculpted 5-petal pink sakura blossom floating right on the emerald matcha!
    for p_i in range(5):
        a = p_i * math.tau / 5.0 + 0.3
        rot = Matrix.Rotation(a, 3, 'Z')
        pts = [
            Vector((0.0, 0.0, 0.0)),
            Vector((0.015, 0.016, 0.006)),
            Vector((0.036, 0.020, 0.012)),
            Vector((0.044, 0.005, 0.015)),
            Vector((0.038, 0.0, 0.013)),
            Vector((0.044, -0.005, 0.015)),
            Vector((0.036, -0.020, 0.012)),
            Vector((0.015, -0.016, 0.006)),
        ]
        vs = [bm_bowl.verts.new((rot @ p) + Vector((-0.018, 0.012, table_z + 0.149))) for p in pts]
        for k in range(1, len(vs) - 1):
            f = bm_bowl.faces.new((vs[0], vs[k], vs[k + 1]))
            f.material_index = 3

    add_obj_from_bmesh("KintsugiBowl", bm_bowl,
                       mat=[kintsugi_black, kintsugi_gold, matcha_green, sakura_pink], smooth=True)

    # Raised 3D Kintsugi gold lacquer repair veins hugging the exterior of the bowl!
    vein_paths = [
        [(-0.04, 0.165, 0.186), (-0.01, 0.160, 0.135), (0.04, 0.144, 0.088), (0.06, 0.114, 0.042)],
        [(0.04, 0.144, 0.088), (0.11, 0.105, 0.125), (0.148, 0.072, 0.184)],
        [(-0.155, 0.056, 0.185), (-0.132, 0.086, 0.120), (-0.075, 0.108, 0.058)],
        [(0.11, -0.115, 0.184), (0.07, -0.136, 0.110), (0.01, -0.118, 0.046)],
    ]
    for vi, vp in enumerate(vein_paths):
        shifted = [(p[0] * 1.012, p[1] * 1.012, p[2] + table_z) for p in vp]
        create_curve_tube(f"KintsugiVein_{vi}", shifted, [0.0045] * len(shifted),
                          kintsugi_gold, bevel_res=3, segs=6)

    # 3. Bamboo Whisk (chasen) at (0.38, -0.06, table_z)
    bm_whisk = bmesh.new()
    whisk_handle = [(0.001, 0.0), (0.028, 0.0), (0.030, 0.075), (0.035, 0.082), (0.028, 0.085)]
    lathe_profile(bm_whisk, whisk_handle, segs=20, mat_idx=0, offset=(0.38, -0.06, table_z))
    add_obj_from_bmesh("ChasenHandle", bm_whisk, mat=bamboo_mat, smooth=True)
    # 24 delicate curved bamboo whisk tines fanning out
    bm_tines = bmesh.new()
    for t_i in range(24):
        a = t_i * math.tau / 24.0
        ca, sa = math.cos(a), math.sin(a)
        pts = [
            Vector((0.38 + ca * 0.028, -0.06 + sa * 0.028, table_z + 0.08)),
            Vector((0.38 + ca * 0.062, -0.06 + sa * 0.062, table_z + 0.145)),
            Vector((0.38 + ca * 0.058, -0.06 + sa * 0.058, table_z + 0.195)),
            Vector((0.38 + ca * 0.036, -0.06 + sa * 0.036, table_z + 0.215)),
        ]
        # Thin ribbon tine
        tx, ty = -sa * 0.0028, ca * 0.0028
        for k in range(len(pts) - 1):
            v0 = bm_tines.verts.new(pts[k] - Vector((tx, ty, 0)))
            v1 = bm_tines.verts.new(pts[k] + Vector((tx, ty, 0)))
            v2 = bm_tines.verts.new(pts[k+1] + Vector((tx, ty, 0)))
            v3 = bm_tines.verts.new(pts[k+1] - Vector((tx, ty, 0)))
            bm_tines.faces.new((v0, v1, v2, v3))
    add_obj_from_bmesh("ChasenTines", bm_tines, mat=bamboo_mat, smooth=True)

    # Bamboo tea scoop (chashaku) resting diagonally on right
    scoop_pts = [(0.45, -0.22, table_z + 0.012), (0.53, -0.12, table_z + 0.016),
                 (0.61, -0.02, table_z + 0.022), (0.64, 0.02, table_z + 0.042)]
    create_curve_tube("ChashakuScoop", scoop_pts, [0.008, 0.009, 0.010, 0.013], bamboo_mat, bevel_res=3, segs=5)

    # 4. Natsume dark ceramic tea caddy at (0.24, 0.26, table_z)
    bm_nat = bmesh.new()
    nat_prof = [(0.001, 0.0), (0.055, 0.0), (0.068, 0.04), (0.072, 0.115),
                (0.066, 0.155), (0.056, 0.168), (0.001, 0.172)]
    lathe_profile(bm_nat, nat_prof, segs=28, mat_idx=0, offset=(0.24, 0.26, table_z))
    add_obj_from_bmesh("NatsumeCaddy", bm_nat, mat=kintsugi_black, smooth=True)

    # 5. White porcelain lidded mizusashi jar at (0.66, 0.12, table_z)
    bm_jar = bmesh.new()
    jar_prof = [(0.001, 0.0), (0.068, 0.0), (0.088, 0.022), (0.118, 0.075),
                (0.115, 0.125), (0.088, 0.155), (0.095, 0.165), (0.075, 0.180),
                (0.022, 0.192), (0.028, 0.212), (0.001, 0.222)]
    lathe_profile(bm_jar, jar_prof, segs=32, mat_idx=0, offset=(0.66, 0.12, table_z))
    add_obj_from_bmesh("WhitePorcelainJar", bm_jar, mat=porcelain_white, smooth=True)

    # 6. White Wagashi plate + 3 colorful Japanese sweets + kuromoji pick at (-0.54, 0.06, table_z)
    bm_wag = bmesh.new()
    ret = bmesh.ops.create_cube(bm_wag, size=1.0)
    for v in ret["verts"]:
        v.co.x = v.co.x * 0.34 - 0.54
        v.co.y = v.co.y * 0.22 + 0.06
        v.co.z = v.co.z * 0.016 + table_z + 0.008
    for f in bm_wag.faces:
        f.material_index = 0
    # 3 sculpted nerikiri/mochi sweets
    for idx, (ox, oy, m_i) in enumerate([(-0.62, 0.05, 1), (-0.53, 0.07, 2), (-0.44, 0.06, 3)]):
        ret_s = bmesh.ops.create_uvsphere(bm_wag, u_segments=18, v_segments=12, radius=0.042)
        for v in ret_s["verts"]:
            # Subtle 5-lobe nerikiri pleating
            ang = math.atan2(v.co.y, v.co.x)
            pleat = 1.0 + 0.07 * math.cos(ang * 5.0)
            v.co.x = v.co.x * pleat + ox
            v.co.y = v.co.y * pleat + oy
            v.co.z = v.co.z * 0.72 + table_z + 0.042
        for f in set(f for v in ret_s["verts"] for f in v.link_faces):
            f.material_index = m_i
    # Dark kuromoji pick along front edge of plate
    ret_p = bmesh.ops.create_cube(bm_wag, size=1.0)
    for v in ret_p["verts"]:
        v.co.x = v.co.x * 0.24 - 0.52
        v.co.y = v.co.y * 0.012 - 0.02
        v.co.z = v.co.z * 0.008 + table_z + 0.020
    for f in set(f for v in ret_p["verts"] for f in v.link_faces):
        f.material_index = 4
    add_obj_from_bmesh("WagashiTray", bm_wag,
                       mat=[porcelain_white, wagashi_pink, wagashi_lav, wagashi_green, lacquer_dark], smooth=True)

    # 7. Ceramic Incense Burner (koro) at (-0.78, 0.14, table_z)
    bm_inc = bmesh.new()
    inc_prof = [(0.001, 0.0), (0.065, 0.0), (0.095, 0.035), (0.098, 0.088),
                (0.080, 0.115), (0.068, 0.112), (0.065, 0.065), (0.001, 0.060)]
    lathe_profile(bm_inc, inc_prof, segs=24, mat_idx=0, offset=(-0.78, 0.14, table_z))
    add_obj_from_bmesh("IncenseBurner", bm_inc, mat=cast_iron, smooth=True)

    # 8. Two delicate porcelain teacups
    bm_cups = bmesh.new()
    cup_prof = [(0.001, 0.0), (0.032, 0.0), (0.056, 0.045), (0.062, 0.082),
                (0.056, 0.084), (0.048, 0.045), (0.001, 0.018)]
    lathe_profile(bm_cups, cup_prof, segs=24, mat_idx=0, offset=(-0.32, -0.34, table_z))
    lathe_profile(bm_cups, cup_prof, segs=24, mat_idx=0, offset=(0.40, 0.25, table_z))
    add_obj_from_bmesh("PorcelainCups", bm_cups, mat=porcelain_white, smooth=True)

    # 9. Heavy Cast-Iron Tetsubin Kettle resting on Warm Wooden Brazier (furo) behind table (0.48, 0.96, 0.0)
    bx, by = 0.48, 0.98
    bm_fur = bmesh.new()
    furo_prof = [(0.001, 0.0), (0.20, 0.0), (0.24, 0.08), (0.23, 0.28),
                 (0.19, 0.31), (0.16, 0.29), (0.15, 0.24), (0.001, 0.23)]
    lathe_profile(bm_fur, furo_prof, segs=28, mat_idx=0, offset=(bx, by, 0.0))
    # Glowing charcoal embers inside brazier
    ember_prof = [(0.001, 0.25), (0.14, 0.27), (0.15, 0.24)]
    lathe_profile(bm_fur, ember_prof, segs=18, mat_idx=1, offset=(bx, by, 0.0))
    add_obj_from_bmesh("CharcoalBrazier", bm_fur, mat=[brazier_wood, ember_glow], smooth=True)

    # Tetsubin cast-iron kettle seated at z = 0.28
    kz = 0.28
    bm_ket = bmesh.new()
    ket_prof = [(0.001, 0.0), (0.135, 0.0), (0.195, 0.065), (0.205, 0.145),
                (0.165, 0.220), (0.115, 0.248), (0.105, 0.268), (0.028, 0.285),
                (0.032, 0.312), (0.001, 0.322)]
    lathe_profile(bm_ket, ket_prof, segs=32, mat_idx=0, offset=(bx, by, kz))
    add_obj_from_bmesh("TetsubinKettle", bm_ket, mat=cast_iron, smooth=True)
    # Kettle curved spout
    spout_pts = [(bx - 0.17, by, kz + 0.12), (bx - 0.25, by, kz + 0.16), (bx - 0.30, by, kz + 0.22)]
    create_curve_tube("TetsubinSpout", spout_pts, [0.036, 0.025, 0.017], cast_iron, bevel_res=4, segs=6)
    # Kettle arched iron handle
    h_pts = []
    for i in range(11):
        a = -0.15 + (math.pi + 0.30) * (i / 10.0)
        h_pts.append((bx + math.cos(a) * 0.19, by, kz + 0.22 + math.sin(a) * 0.22))
    create_curve_tube("TetsubinHandle", h_pts, [0.014] * len(h_pts), cast_iron, bevel_res=3, segs=6)

    # 10. Translucent Glass Wind Chime (Furin) positioned at (1.05, 1.35, 1.55)
    fx, fy, fz = 1.05, 1.35, 1.55
    bm_furin = bmesh.new()
    furin_prof = [(0.088, 0.0), (0.095, 0.045), (0.088, 0.095), (0.060, 0.132), (0.018, 0.145), (0.001, 0.148)]
    lathe_profile(bm_furin, furin_prof, segs=24, mat_idx=0, offset=(fx, fy, fz))
    # Red glass clapper bead inside
    ret_c = bmesh.ops.create_uvsphere(bm_furin, u_segments=12, v_segments=8, radius=0.018)
    for v in ret_c["verts"]:
        v.co += Vector((fx, fy, fz + 0.04))
    for f in set(f for v in ret_c["verts"] for f in v.link_faces):
        f.material_index = 1
    add_obj_from_bmesh("GlassFurinBell", bm_furin, mat=[glass_furin, red_accent], smooth=True)

    export_glb(out_path)
