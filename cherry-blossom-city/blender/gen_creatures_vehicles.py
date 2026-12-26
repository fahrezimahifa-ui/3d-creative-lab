import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import clear_scene, make_mat, add_obj_from_bmesh, create_curve_tube, set_smooth, export_glb

def build_koi_fish(out_path):
    """Build a sculpted leaping Japanese Kohaku/Sanke Koi fish (~2.4m visual scale) with arched body,
    sweeping translucent rayed dorsal, pectoral, pelvic & flowing forked caudal fins."""
    clear_scene()
    white_scales = make_mat("KoiWhite", (0.98, 0.96, 0.93), roughness=0.22, coat=0.75)
    orange_patch = make_mat("KoiOrange", (0.96, 0.26, 0.06), roughness=0.20, coat=0.78)
    black_patch = make_mat("KoiBlack", (0.04, 0.04, 0.05), roughness=0.22, coat=0.70)
    fin_translucent = make_mat("KoiFin", (0.98, 0.92, 0.88), roughness=0.28, alpha=0.82)

    bm = bmesh.new()
    # Fuselage spine along +Y (head at +1.15, tail base at -1.05) with dynamic leap arch!
    segs_len = 22
    segs_rad = 18
    rings = []
    for i in range(segs_len + 1):
        t = i / segs_len  # 0 = nose tip, 1 = tail peduncle
        y = 1.15 - t * 2.20
        # Graceful jumping S-curve in X and Z
        z_arch = math.sin(t * math.pi) * 0.24
        x_sway = math.sin(t * math.pi * 1.35) * 0.16
        # Koi torpedo profile: broad rounded head/shoulders, tapering smoothly to tail
        if t < 0.25:
            u = t / 0.25
            rx = 0.24 * math.sin(u * math.pi * 0.5) ** 0.72
            rz = 0.28 * math.sin(u * math.pi * 0.5) ** 0.72
        else:
            u = (t - 0.25) / 0.75
            rx = 0.24 * ((1.0 - u) ** 1.35) + 0.025
            rz = 0.28 * ((1.0 - u) ** 1.05) + 0.035

        ring = []
        for j in range(segs_rad):
            a = j * math.tau / segs_rad
            vx = x_sway + math.cos(a) * rx
            vz = z_arch + math.sin(a) * rz
            ring.append(bm.verts.new(Vector((vx, y, vz))))
        rings.append((ring, t))

    nose = bm.verts.new(Vector((0.0, 1.22, -0.01)))
    tail_end = bm.verts.new(Vector((math.sin(math.pi * 1.35) * 0.16, -1.10, 0.0)))
    for j in range(segs_rad):
        nj = (j + 1) % segs_rad
        f = bm.faces.new((nose, rings[0][0][nj], rings[0][0][j]))
        f.material_index = 1  # orange crown (tancho/kohaku nose)
        ft = bm.faces.new((tail_end, rings[-1][0][j], rings[-1][0][nj]))
        ft.material_index = 0

    for i in range(segs_len):
        r0, t0 = rings[i]
        r1, _ = rings[i + 1]
        for j in range(segs_rad):
            nj = (j + 1) % segs_rad
            f = bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
            ang = j * math.tau / segs_rad
            # Authentic Sanke/Kohaku orange & black saddle markings on dorsal side (sin(ang) > -0.15)
            dorsal = math.sin(ang)
            if dorsal > -0.20 and (t0 < 0.22 or (0.38 < t0 < 0.64) or (0.76 < t0 < 0.90)):
                f.material_index = 1
            elif dorsal > 0.10 and (0.28 < t0 < 0.36 or 0.65 < t0 < 0.73):
                f.material_index = 2
            else:
                f.material_index = 0

    # Flowing forked caudal tail fin
    tail_base = Vector((math.sin(math.pi * 1.35) * 0.16, -1.04, 0.0))
    for lobe in (-1, 1):
        v0 = bm.verts.new(tail_base + Vector((0, 0.02, 0.02 * lobe)))
        v1 = bm.verts.new(tail_base + Vector((0.08, -0.32, 0.26 * lobe)))
        v2 = bm.verts.new(tail_base + Vector((0.18, -0.68, 0.42 * lobe)))
        v3 = bm.verts.new(tail_base + Vector((0.12, -0.45, 0.10 * lobe)))
        v4 = bm.verts.new(tail_base + Vector((0, -0.12, 0.0)))
        f1 = bm.faces.new((v0, v1, v2, v3))
        f2 = bm.faces.new((v0, v3, v4))
        f1.material_index = 3
        f2.material_index = 3

    # Tall arched dorsal fin along spine
    d_prev_b = None
    d_prev_t = None
    for k in range(8):
        t = 0.26 + k * 0.072
        y = 1.15 - t * 2.20
        z_arch = math.sin(t * math.pi) * 0.24
        x_sway = math.sin(t * math.pi * 1.35) * 0.16
        rz = 0.28 * ((1.0 - (t - 0.25) / 0.75) ** 1.05) + 0.03
        fin_h = 0.32 * math.sin((k / 7.0) * math.pi * 0.85 + 0.2)
        vb = bm.verts.new(Vector((x_sway, y, z_arch + rz * 0.92)))
        vt = bm.verts.new(Vector((x_sway + 0.05, y - 0.10, z_arch + rz + fin_h)))
        if d_prev_b is not None:
            f = bm.faces.new((d_prev_b, vb, vt, d_prev_t))
            f.material_index = 3
        d_prev_b, d_prev_t = vb, vt

    # Sweeping pectoral fins (left & right)
    for side in (-1, 1):
        p0 = bm.verts.new(Vector((side * 0.20, 0.56, 0.02)))
        p1 = bm.verts.new(Vector((side * 0.58, 0.34, -0.14)))
        p2 = bm.verts.new(Vector((side * 0.54, 0.02, -0.18)))
        p3 = bm.verts.new(Vector((side * 0.22, 0.26, -0.04)))
        f = bm.faces.new((p0, p1, p2, p3) if side > 0 else (p3, p2, p1, p0))
        f.material_index = 3

    # Dark eyes
    for side in (-1, 1):
        ret_e = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.045)
        for v in ret_e["verts"]:
            v.co += Vector((side * 0.17, 0.84, 0.12))
        for f in set(f for v in ret_e["verts"] for f in v.link_faces):
            f.material_index = 2

    add_obj_from_bmesh("KoiFish", bm, mat=[white_scales, orange_patch, black_patch, fin_translucent], smooth=True)
    export_glb(out_path)


def build_japanese_crane(out_path):
    """Build an articulated Japanese Red-Crowned Crane (Tancho) matching 00:24 & 00:26:
    separate pivotable LeftWing / RightWing hierarchies with layered white coverts & jet-black primary feathers
    so Three.js animates lifelike wingbeats in real time!"""
    clear_scene()
    white_feather = make_mat("CraneWhite", (0.98, 0.98, 0.99), roughness=0.58)
    black_feather = make_mat("CraneBlack", (0.04, 0.04, 0.055), roughness=0.62)
    red_crown = make_mat("CraneRedCrown", (0.86, 0.08, 0.08), roughness=0.45)
    beak_mat = make_mat("CraneBeak", (0.76, 0.68, 0.42), roughness=0.38)

    root = bpy.data.objects.new("CraneRoot", None)
    bpy.context.scene.collection.objects.link(root)

    # 1. Body + Long Outstretched Neck + Head + Red Crown + Beak + Trailing Legs (facing +Y)
    bm = bmesh.new()
    # Streamlined avian torso along Y (-1.15 to +0.85)
    segs_y, segs_r = 14, 14
    rings = []
    for i in range(segs_y + 1):
        t = i / segs_y
        y = 0.85 - t * 2.0
        rx = 0.34 * math.sin(t * math.pi) ** 0.8 + 0.03
        rz = 0.28 * math.sin(t * math.pi) ** 0.8 + 0.03
        ring = []
        for j in range(segs_r):
            a = j * math.tau / segs_r
            ring.append(bm.verts.new(Vector((math.cos(a) * rx, y, math.sin(a) * rz))))
        rings.append((ring, t))
    for i in range(segs_y):
        r0, t0 = rings[i]
        r1, _ = rings[i + 1]
        for j in range(segs_r):
            nj = (j + 1) % segs_r
            f = bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
            f.material_index = 1 if t0 > 0.78 else 0  # black tail bustle plumes!

    # Long slender outstretched crane neck + head + crimson crown
    neck_pts = [
        (0.0, 0.72, 0.05, 0.15, 0),
        (0.0, 1.15, 0.14, 0.10, 1),  # black throat/neck stripe
        (0.0, 1.65, 0.18, 0.085, 1),
        (0.0, 2.08, 0.19, 0.105, 0), # head
        (0.0, 2.20, 0.22, 0.095, 2), # vivid red crown
        (0.0, 2.34, 0.17, 0.055, 3), # beak base
        (0.0, 2.74, 0.13, 0.008, 3), # long sharp crane bill
    ]
    n_rings = []
    for x, y, z, r, m_i in neck_pts:
        ring = []
        for j in range(10):
            a = j * math.tau / 10.0
            ring.append(bm.verts.new(Vector((x + math.cos(a) * r, y, z + math.sin(a) * r))))
        n_rings.append((ring, m_i))
    for i in range(len(n_rings) - 1):
        r0, m0 = n_rings[i]
        r1, m1 = n_rings[i + 1]
        for j in range(10):
            nj = (j + 1) % 10
            f = bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
            f.material_index = m1

    # Twin long trailing dark crane legs extending behind tail
    for side in (-0.11, 0.11):
        ret_l = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.025, radius2=0.018, depth=1.55)
        rot_x = Matrix.Rotation(math.pi * 0.5, 3, 'X')
        for v in ret_l["verts"]:
            v.co = rot_x @ v.co + Vector((side, -1.65, -0.05))
        for f in set(f for v in ret_l["verts"] for f in v.link_faces):
            f.material_index = 1

    body_obj = add_obj_from_bmesh("CraneBody", bm, mat=[white_feather, black_feather, red_crown, beak_mat], smooth=True)
    body_obj.parent = root

    # 2. Separate Articulated Left & Right Wings (pivoted at shoulder X = ±0.24, Y = 0.20, Z = 0.08)
    for side, wname in ((1.0, "RightWing"), (-1.0, "LeftWing")):
        bm_w = bmesh.new()
        # Broad cambered airfoil wing spanning 2.8m from shoulder with fanned primary feather tips
        span = 2.85
        segs_span = 12
        chord_pts = 5
        w_grid = []
        for i in range(segs_span + 1):
            u = i / segs_span
            wx = side * u * span
            # Slight graceful sweep back + natural upward cambered arch
            sweep_y = -0.35 * (u ** 1.6)
            chord = (1.05 * (1.0 - 0.55 * (u ** 1.4)))
            camber_z = 0.12 * math.sin(u * math.pi)
            row = []
            for k in range(chord_pts):
                v_t = k / (chord_pts - 1)  # 0 = leading edge, 1 = trailing edge
                wy = 0.42 + sweep_y - v_t * chord
                wz = camber_z + 0.07 * math.sin(v_t * math.pi) * (1.0 - u * 0.5)
                row.append(bm_w.verts.new(Vector((wx, wy, wz))))
            w_grid.append((row, u))

        for i in range(segs_span):
            r0, u0 = w_grid[i]
            r1, _ = w_grid[i + 1]
            for k in range(chord_pts - 1):
                f = bm_w.faces.new((r0[k], r1[k], r1[k+1], r0[k+1]) if side > 0 else (r0[k+1], r1[k+1], r1[k], r0[k]))
                # Iconic Tancho pattern: white inner/leading wing, bold black trailing secondary feathers!
                if k >= 2 and u0 > 0.12:
                    f.material_index = 1
                else:
                    f.material_index = 0

        # 6 individually fanned finger-like white/black primary wingtip feathers!
        for f_i in range(6):
            ang = -0.35 + f_i * 0.14
            fl = 0.62 - abs(f_i - 2) * 0.07
            base_v = Vector((side * span * 0.96, 0.06 - f_i * 0.11, 0.03))
            tip_v = base_v + Vector((side * math.cos(ang) * fl, math.sin(ang) * fl - 0.12, 0.08))
            v0 = bm_w.verts.new(base_v + Vector((0, 0.045, 0)))
            v1 = bm_w.verts.new(base_v + Vector((0, -0.045, 0)))
            v2 = bm_w.verts.new(tip_v + Vector((0, -0.015, 0)))
            v3 = bm_w.verts.new(tip_v + Vector((0, 0.015, 0)))
            f = bm_w.faces.new((v0, v3, v2, v1) if side > 0 else (v1, v2, v3, v0))
            f.material_index = 0 if f_i < 2 else 1

        w_obj = add_obj_from_bmesh(wname, bm_w, mat=[white_feather, black_feather], smooth=True)
        w_obj.location = (side * 0.24, 0.18, 0.08)
        w_obj.parent = root

    export_glb(out_path)


def build_canal_boat(out_path):
    """Build a traditional Japanese wooden canal boat (Yakatabune, ~6.4m long) with upturned prow,
    dark curved canopy roof, vermilion rails, and warm glowing cabin lanterns."""
    clear_scene()
    hull_wood = make_mat("BoatHullWood", (0.28, 0.15, 0.08), roughness=0.68)
    roof_dark = make_mat("BoatCanopyIndigo", (0.05, 0.09, 0.22), roughness=0.40, coat=0.25)
    red_trim = make_mat("BoatRedRail", (0.80, 0.12, 0.07), roughness=0.38)
    gold_mat = make_mat("BoatGold", (0.90, 0.70, 0.22), metallic=0.85, roughness=0.25)
    lantern_glow = make_mat("BoatLanternGlow", (1.0, 0.85, 0.50), roughness=0.35,
                            emission=(1.0, 0.68, 0.25), emission_strength=3.2)

    bm = bmesh.new()
    # Curved hull along Y (-3.2 to +3.2)
    segs = 14
    prev = None
    for i in range(segs + 1):
        u = -1.0 + 2.0 * (i / segs)
        y = u * 3.2
        w_half = 1.05 * (1.0 - 0.78 * (u * u))
        sheer_z = 0.52 + 0.42 * (u * u)
        keel_z = -0.22 + 0.36 * (u * u)
        ring = [
            bm.verts.new(Vector((0.0, y, keel_z))),
            bm.verts.new(Vector((w_half * 0.75, y, keel_z + 0.12))),
            bm.verts.new(Vector((w_half, y, sheer_z))),
            bm.verts.new(Vector((-w_half, y, sheer_z))),
            bm.verts.new(Vector((-w_half * 0.75, y, keel_z + 0.12))),
        ]
        if prev is not None:
            for k in range(5):
                nk = (k + 1) % 5
                f = bm.faces.new((prev[k], prev[nk], ring[nk], ring[k]))
                f.material_index = 0
        prev = ring

    # Deck planks + 4 cabin corner posts + curved roof canopy
    ret_d = bmesh.ops.create_cube(bm, size=1.0)
    for v in ret_d["verts"]:
        v.co.x *= 1.65
        v.co.y *= 3.8
        v.co.z = v.co.z * 0.10 + 0.36
    for f in set(f for v in ret_d["verts"] for f in v.link_faces):
        f.material_index = 0

    for sx in (-0.75, 0.75):
        for sy in (-1.45, 1.45):
            ret_p = bmesh.ops.create_cube(bm, size=1.0)
            for v in ret_p["verts"]:
                v.co.x = v.co.x * 0.09 + sx
                v.co.y = v.co.y * 0.09 + sy
                v.co.z = v.co.z * 1.45 + 1.08
            for f in set(f for v in ret_p["verts"] for f in v.link_faces):
                f.material_index = 2

    # Curved pitched boat canopy roof
    r_prev = None
    for i in range(9):
        u = -1.0 + 2.0 * (i / 8.0)
        y = u * 1.95
        lift = (u * u) * 0.16
        ring = [
            bm.verts.new(Vector((-1.15, y, 1.72 + lift))),
            bm.verts.new(Vector((-0.55, y, 2.02 + lift))),
            bm.verts.new(Vector((0.0, y, 2.22 + lift))),
            bm.verts.new(Vector((0.55, y, 2.02 + lift))),
            bm.verts.new(Vector((1.15, y, 1.72 + lift))),
        ]
        if r_prev is not None:
            for k in range(4):
                f = bm.faces.new((r_prev[k], r_prev[k+1], ring[k+1], ring[k]))
                f.material_index = 1
        r_prev = ring

    # Glowing paper lanterns hanging at front & back eaves
    for sy in (-1.85, 1.85):
        for sx in (-0.65, 0.65):
            ret_l = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.16)
            for v in ret_l["verts"]:
                v.co.z *= 1.35
                v.co += Vector((sx, sy, 1.48))
            for f in set(f for v in ret_l["verts"] for f in v.link_faces):
                f.material_index = 4

    add_obj_from_bmesh("CanalBoat", bm, mat=[hull_wood, roof_dark, red_trim, gold_mat, lantern_glow], smooth=True)
    export_glb(out_path)


def build_futuristic_assets(out_path):
    """Build sleek neo-futuristic skyline spires, ringed observation tower, geodesic bio-dome,
    sleek silver-and-red Japanese futuristic monorail train car, and pearl-gold blimp/airship."""
    clear_scene()
    glass_teal = make_mat("FutureGlassTeal", (0.06, 0.34, 0.44), metallic=0.25, roughness=0.08, coat=0.90)
    cyan_glow = make_mat("FutureCyanRib", (0.15, 0.92, 0.98), roughness=0.18,
                         emission=(0.15, 0.92, 1.0), emission_strength=2.6)
    steel_silver = make_mat("FutureSteel", (0.82, 0.85, 0.90), metallic=0.82, roughness=0.22)
    gold_ring = make_mat("FutureGold", (0.92, 0.74, 0.25), metallic=0.88, roughness=0.25)
    red_stripe = make_mat("MonorailRedStripe", (0.86, 0.10, 0.08), roughness=0.28, coat=0.50)
    dark_glass = make_mat("MonorailDarkGlass", (0.04, 0.06, 0.09), metallic=0.3, roughness=0.06, coat=0.95)

    # 1. Tapered Curved Aerodynamic Glass Spire (height 88m)
    bm1 = bmesh.new()
    segs_z, segs_r = 18, 12
    rings = []
    for i in range(segs_z + 1):
        t = i / segs_z
        z = t * 88.0
        rad = 7.8 * ((1.0 - t) ** 0.72) + 0.5
        ring = []
        for j in range(segs_r):
            a = j * math.tau / segs_r + t * 0.45  # subtle helical twist
            ring.append(bm1.verts.new(Vector((math.cos(a) * rad, math.sin(a) * rad * 0.72, z))))
        rings.append((ring, t))
    for i in range(segs_z):
        r0, _ = rings[i]
        r1, _ = rings[i + 1]
        for j in range(segs_r):
            nj = (j + 1) % segs_r
            f = bm1.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
            f.material_index = 1 if (j % 4 == 0) else 0
    # Horizontal cyan glowing floor bands
    for k in range(1, 14):
        t = k / 15.0
        z = t * 88.0
        rad = 7.95 * ((1.0 - t) ** 0.72) + 0.55
        ret = bmesh.ops.create_cone(bm1, cap_ends=False, segments=16, radius1=rad, radius2=rad, depth=0.45)
        for v in ret["verts"]:
            v.co.y *= 0.72
            v.co.z += z
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = 1
    add_obj_from_bmesh("SpireGlassTower", bm1, mat=[glass_teal, cyan_glow, steel_silver], smooth=True)

    # 2. Ringed Observation Spire (height 105m)
    bm2 = bmesh.new()
    ret = bmesh.ops.create_cone(bm2, cap_ends=True, segments=16, radius1=4.2, radius2=1.4, depth=105.0)
    for v in ret["verts"]:
        v.co.z += 52.5
    for f in set(f for v in ret["verts"] for f in v.link_faces):
        f.material_index = 2
    for rz, rrad in [(26, 9.2), (48, 8.2), (68, 7.2), (86, 5.5)]:
        ret_r = bmesh.ops.create_cone(bm2, cap_ends=True, segments=24, radius1=rrad, radius2=rrad * 0.92, depth=2.4)
        for v in ret_r["verts"]:
            v.co.z += rz
        for f in set(f for v in ret_r["verts"] for f in v.link_faces):
            f.material_index = 0
        # Glowing cyan rim ring
        ret_c = bmesh.ops.create_cone(bm2, cap_ends=False, segments=24, radius1=rrad + 0.2, radius2=rrad + 0.2, depth=0.65)
        for v in ret_c["verts"]:
            v.co.z += rz
        for f in set(f for v in ret_c["verts"] for f in v.link_faces):
            f.material_index = 1
    add_obj_from_bmesh("RingedObservationTower", bm2, mat=[glass_teal, cyan_glow, steel_silver, gold_ring], smooth=True)

    # 3. Sleek Japanese Futuristic Monorail Train Car (length 11.5m, aligned along +Y)
    bm3 = bmesh.new()
    # Rounded aerodynamic capsule fuselage
    segs_l = 14
    prev = None
    for i in range(segs_l + 1):
        u = -1.0 + 2.0 * (i / segs_l)
        y = u * 5.7
        taper = 1.0 if abs(u) < 0.72 else math.sqrt(max(0.02, 1.0 - ((abs(u) - 0.72) / 0.28) ** 2))
        w = 1.65 * taper
        h = 1.85 * taper
        ring = []
        for j in range(16):
            a = j * math.tau / 16.0
            # Squircle cross-section like Shinkansen / sleek Tokyo monorail
            cx = math.copysign(abs(math.cos(a)) ** 0.65, math.cos(a)) * w
            cz = math.copysign(abs(math.sin(a)) ** 0.65, math.sin(a)) * h + 1.85
            ring.append(bm3.verts.new(Vector((cx, y, cz))))
        if prev is not None:
            for j in range(16):
                nj = (j + 1) % 16
                f = bm3.faces.new((prev[j], prev[nj], ring[nj], ring[j]))
                a = j * math.tau / 16.0
                s = math.sin(a)
                if abs(u) > 0.78 and s > -0.15:
                    f.material_index = 2  # dark wrap-around nose cockpit glass
                elif 0.15 < s < 0.62:
                    f.material_index = 2  # panoramic side windows
                elif -0.18 < s <= 0.15:
                    f.material_index = 1  # iconic bright crimson stripe (00:12!)
                elif s < -0.70:
                    f.material_index = 3  # cyan under-glow rail skirt
                else:
                    f.material_index = 0  # sleek pearl-silver body
        prev = ring
    add_obj_from_bmesh("MonorailCar", bm3, mat=[steel_silver, red_stripe, dark_glass, cyan_glow], smooth=True)

    # 4. Futuristic Pearl-White & Gold Airship Blimp (length 26m along +Y)
    bm4 = bmesh.new()
    ret_b = bmesh.ops.create_uvsphere(bm4, u_segments=22, v_segments=14, radius=1.0)
    for v in ret_b["verts"]:
        v.co.x *= 4.6
        v.co.y *= 13.5
        v.co.z *= 4.4
    for f in bm4.faces:
        f.material_index = 0
    # 4 sleek tail stabilizer fins (gold)
    for ang in (0, math.pi * 0.5, math.pi, math.pi * 1.5):
        ret_f = bmesh.ops.create_cube(bm4, size=1.0)
        rot = Matrix.Rotation(ang, 3, 'Y')
        for v in ret_f["verts"]:
            v.co.x *= 0.25
            v.co.y *= 4.2
            v.co.z = (v.co.z + 0.5) * 3.8 + 2.2
            v.co = rot @ v.co + Vector((0, -9.2, 0))
        for f in set(f for v in ret_f["verts"] for f in v.link_faces):
            f.material_index = 1
    # Underslung glass gondola
    ret_g = bmesh.ops.create_cube(bm4, size=1.0)
    for v in ret_g["verts"]:
        v.co.x *= 2.2
        v.co.y *= 6.5
        v.co.z = v.co.z * 1.6 - 4.8
    for f in set(f for v in ret_g["verts"] for f in v.link_faces):
        f.material_index = 2
    add_obj_from_bmesh("AirshipBlimp", bm4, mat=[steel_silver, gold_ring, glass_teal], smooth=True)

    export_glb(out_path)
