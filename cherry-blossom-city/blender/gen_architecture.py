import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import clear_scene, make_mat, add_obj_from_bmesh, create_curved_japanese_roof, create_curve_tube, export_glb

def add_box(bm, center, size, mat_idx=0):
    ret = bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    cx, cy, cz = center
    for v in ret["verts"]:
        v.co.x = v.co.x * sx + cx
        v.co.y = v.co.y * sy + cy
        v.co.z = v.co.z * sz + cz
    for f in set(f for v in ret["verts"] for f in v.link_faces):
        f.material_index = mat_idx

def add_cylinder(bm, center, r1, r2, depth, segs=12, mat_idx=0, rot_mat=None):
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                                radius1=r1, radius2=r2, depth=depth)
    c = Vector(center)
    for v in ret["verts"]:
        if rot_mat is not None:
            v.co = rot_mat @ v.co
        v.co += c
    for f in set(f for v in ret["verts"] for f in v.link_faces):
        f.material_index = mat_idx


def build_pagoda(out_path, tiers=5, base_w=11.0, roof_color=(0.04, 0.08, 0.24)):
    """Build an ornate multi-tier Japanese Pagoda with swept kawara roofs, crimson railings,
    warm glowing shoji panels, and a golden sorin spire."""
    clear_scene()
    roof_mat = make_mat("PagodaRoof", roof_color, roughness=0.35, coat=0.30)
    gold_mat = make_mat("PagodaGold", (0.90, 0.68, 0.20), metallic=0.88, roughness=0.26)
    wood_mat = make_mat("PagodaTimber", (0.24, 0.13, 0.08), roughness=0.72)
    red_mat = make_mat("PagodaVermilion", (0.76, 0.12, 0.07), roughness=0.40, coat=0.20)
    plaster_mat = make_mat("PagodaPlaster", (0.94, 0.92, 0.87), roughness=0.78)
    shoji_mat = make_mat("PagodaShojiGlow", (1.0, 0.90, 0.65), roughness=0.45,
                         emission=(1.0, 0.78, 0.38), emission_strength=1.4)
    stone_mat = make_mat("PagodaStoneBase", (0.42, 0.43, 0.45), roughness=0.88)

    bm = bmesh.new()
    # Stone foundation plinth
    add_box(bm, (0, 0, 0.7), (base_w * 1.18, base_w * 1.18, 1.4), mat_idx=5)
    add_box(bm, (0, 0, 1.55), (base_w * 1.08, base_w * 1.08, 0.35), mat_idx=1)

    z = 1.72
    for t in range(tiers):
        scale = 1.0 - t * 0.11
        w = base_w * scale
        h = 3.6 - t * 0.18
        # Core plaster/timber body
        add_box(bm, (0, 0, z + h * 0.5), (w * 0.72, w * 0.72, h), mat_idx=3)
        # Warm backlit shoji windows on all 4 faces
        add_box(bm, (0, 0, z + h * 0.48), (w * 0.74, w * 0.44, h * 0.62), mat_idx=4)
        add_box(bm, (0, 0, z + h * 0.48), (w * 0.44, w * 0.74, h * 0.62), mat_idx=4)
        # Corner timber pillars
        off = w * 0.37
        for sx in (-1, 1):
            for sy in (-1, 1):
                add_cylinder(bm, (sx * off, sy * off, z + h * 0.5), 0.20, 0.18, h, segs=8, mat_idx=1)
        # Red balcony deck + vermilion railing
        bal_w = w * 0.92
        add_box(bm, (0, 0, z + 0.15), (bal_w, bal_w, 0.28), mat_idx=0)
        rail_h = 0.78
        half_b = bal_w * 0.5
        for s in (-1, 1):
            add_box(bm, (0, s * half_b, z + rail_h), (bal_w, 0.12, 0.12), mat_idx=1)
            add_box(bm, (s * half_b, 0, z + rail_h), (0.12, bal_w, 0.12), mat_idx=1)
            # Balcony posts
            for p_i in (-1, 0, 1):
                add_box(bm, (p_i * half_b * 0.9, s * half_b, z + rail_h * 0.5), (0.12, 0.12, rail_h), mat_idx=1)
                add_box(bm, (s * half_b, p_i * half_b * 0.9, z + rail_h * 0.5), (0.12, 0.12, rail_h), mat_idx=1)

        # Curved swept Japanese roof for this tier
        is_top = (t == tiers - 1)
        roof_h = 2.6 * scale if not is_top else 3.8 * scale
        roof_obj = create_curved_japanese_roof(
            f"PagodaRoof_{t}", w * 1.05, w * 1.05, roof_h,
            overhang=1.65 * scale, eave_lift=0.85 * scale,
            ridge_ratio=0.14 if is_top else 0.45,
            roof_mat=roof_mat, trim_mat=gold_mat, under_mat=wood_mat,
            rib_count=10
        )
        roof_obj.location = (0, 0, z + h - 0.15)
        z += h + roof_h * 0.52

    # Golden Sorin spire on top
    spire_base_z = z + 0.9
    spire_h = 6.2 if tiers >= 5 else 4.2
    add_cylinder(bm, (0, 0, spire_base_z + spire_h * 0.5), 0.24, 0.06, spire_h, segs=10, mat_idx=2)
    # 9 golden sorin rings (kurin)
    for r_i in range(9):
        rz = spire_base_z + 0.8 + r_i * (spire_h * 0.085)
        add_cylinder(bm, (0, 0, rz), 0.48 - r_i * 0.025, 0.48 - r_i * 0.025, 0.14, segs=12, mat_idx=2)
    # Lotus jewel top
    add_cylinder(bm, (0, 0, spire_base_z + spire_h + 0.25), 0.34, 0.02, 0.7, segs=10, mat_idx=2)

    add_obj_from_bmesh("PagodaBody", bm, mat=[wood_mat, red_mat, gold_mat, plaster_mat, shoji_mat, stone_mat], smooth=False)
    export_glb(out_path, join_name="PagodaJoined")


def build_teahouse_pavilion(out_path):
    """Build the hero walk-through Waterfront Teahouse Pavilion (14m x 10m) matching 00:12 and 00:14:
    teal-green curved tiled roof, open interior with tatami deck, wood columns, coffered rafters,
    parted front golden sliding fusuma screens, and open rear viewing terrace overlooking the koi pond."""
    clear_scene()
    roof_teal = make_mat("TeahouseTealRoof", (0.05, 0.34, 0.36), roughness=0.34, coat=0.32)
    gold_mat = make_mat("TeahouseGold", (0.90, 0.70, 0.22), metallic=0.82, roughness=0.30)
    wood_warm = make_mat("TeahouseCedar", (0.34, 0.17, 0.09), roughness=0.68)
    wood_dark = make_mat("TeahouseDarkBeam", (0.16, 0.09, 0.05), roughness=0.72)
    red_lacq = make_mat("TeahouseVermilion", (0.78, 0.12, 0.07), roughness=0.36, coat=0.25)
    fusuma_gold = make_mat("FusumaGoldScreen", (0.94, 0.84, 0.56), roughness=0.58,
                           emission=(0.95, 0.82, 0.48), emission_strength=0.22)
    plaster = make_mat("TeahousePlaster", (0.95, 0.93, 0.88), roughness=0.80)
    stone = make_mat("TeahouseStone", (0.40, 0.41, 0.43), roughness=0.88)

    # Dimensions: X width = 14.0m, Y depth = 10.0m, Floor Z = 0.0 (positioned at y=1.8 in Three.js)
    W, D, H = 14.0, 10.0, 4.4
    bm = bmesh.new()

    # Stone foundation skirt below veranda (down to -2.2m so it sits deep in water)
    add_box(bm, (0, 0, -1.15), (W + 1.2, D + 1.2, 2.3), mat_idx=5)
    # Warm wooden veranda (engawa) deck
    add_box(bm, (0, 0, 0.08), (W + 1.6, D + 1.6, 0.24), mat_idx=0)
    # Recessed inner tatami platform border
    add_box(bm, (0, 0, 0.21), (W - 1.4, D - 1.8, 0.06), mat_idx=1)

    # Outer wooden structural pillars along front (+Y), back (-Y), and sides (+X/-X)
    pillar_xs = [-6.4, -3.2, 3.2, 6.4]
    pillar_ys = [-4.4, 4.4]
    for px in pillar_xs:
        for py in pillar_ys:
            add_box(bm, (px, py, H * 0.5), (0.32, 0.32, H), mat_idx=0)
            # Stone column base shoes
            add_box(bm, (px, py, 0.24), (0.46, 0.46, 0.18), mat_idx=5)
    # Side mid-pillars
    for sx in (-6.4, 6.4):
        add_box(bm, (sx, 0.0, H * 0.5), (0.32, 0.32, H), mat_idx=0)

    # Top perimeter header beams (kamoi / nageshi)
    add_box(bm, (0, 4.4, H - 0.18), (W, 0.36, 0.36), mat_idx=1)
    add_box(bm, (0, -4.4, H - 0.18), (W, 0.36, 0.36), mat_idx=1)
    add_box(bm, (-6.4, 0, H - 0.18), (0.36, D - 0.8, 0.36), mat_idx=1)
    add_box(bm, (6.4, 0, H - 0.18), (0.36, D - 0.8, 0.36), mat_idx=1)

    # Exposed interior coffered wooden ceiling beams & sun-slat pergola eaves (casts dramatic diagonal slat shadows on tatami at 00:13-00:14!)
    for cx in (-5.6, -4.2, -2.8, -1.4, 0.0, 1.4, 2.8, 4.2, 5.6):
        add_box(bm, (cx, 0, H - 0.08), (0.14, D - 0.5, 0.24), mat_idx=1)
    for cy in (-3.6, -2.4, -1.2, 0.0, 1.2, 2.4, 3.6):
        add_box(bm, (0, cy, H + 0.02), (W - 0.6, 0.12, 0.18), mat_idx=1)
    # West & East slatted shoji sun louvers to cast golden afternoon stripe shadows across the tatami floor!
    for sz in (0.6, 1.1, 1.6, 2.1, 2.6, 3.1, 3.6):
        add_box(bm, (-6.4, 0.0, sz), (0.14, D - 1.2, 0.07), mat_idx=1)
    for sy in (-3.2, -2.0, -0.8, 0.4, 1.6, 2.8):
        add_box(bm, (-6.4, sy, 2.1), (0.14, 0.08, 3.4), mat_idx=1)

    # Front (+Y) decorative parted golden fusuma sliding doors (leaving wide 5.6m center opening for camera!)
    for sx in (-4.8, 4.8):
        # Gold painted screen panel
        add_box(bm, (sx, 4.35, 2.05), (2.95, 0.08, 3.65), mat_idx=3)
        # Wooden kumiko lattice frame bars
        for kz in (0.35, 1.35, 2.35, 3.35, 3.85):
            add_box(bm, (sx, 4.35, kz), (3.02, 0.12, 0.07), mat_idx=1)
        for kx in (-1.45, -0.5, 0.5, 1.45):
            add_box(bm, (sx + kx, 4.35, 2.05), (0.07, 0.12, 3.68), mat_idx=1)
    # Transom lattice (ranma) across top of front and back openings
    add_box(bm, (0, 4.38, 4.02), (W - 0.8, 0.10, 0.45), mat_idx=1)
    add_box(bm, (0, -4.38, 4.02), (W - 0.8, 0.10, 0.45), mat_idx=1)

    # Side walls (+X / -X): white plaster upper band + warm cedar lower wainscot + shoji lattice windows
    for sx in (-6.4, 6.4):
        add_box(bm, (sx, 0, 0.85), (0.18, D - 1.2, 1.3), mat_idx=0)
        add_box(bm, (sx, 0, 2.65), (0.10, D - 1.6, 2.3), mat_idx=3)
        add_box(bm, (sx, 0, 4.00), (0.20, D - 1.2, 0.45), mat_idx=4)

    # Front & side red veranda railings (leaving center entry & rear pond deck open!)
    for sx in (-5.0, 5.0):
        add_box(bm, (sx, 5.1, 0.88), (4.2, 0.10, 0.10), mat_idx=2)
        add_box(bm, (sx, 5.1, 0.48), (4.2, 0.08, 0.08), mat_idx=2)
        for bx in (-1.9, -0.6, 0.6, 1.9):
            add_box(bm, (sx + bx, 5.1, 0.52), (0.10, 0.10, 0.82), mat_idx=2)
    for sx in (-7.1, 7.1):
        add_box(bm, (sx, 0, 0.88), (0.10, D + 0.2, 0.10), mat_idx=2)
        for by in (-4.4, -2.2, 0.0, 2.2, 4.4):
            add_box(bm, (sx, by, 0.52), (0.10, 0.10, 0.82), mat_idx=2)

    add_obj_from_bmesh("TeahouseStructure", bm,
                       mat=[wood_warm, wood_dark, red_lacq, fusuma_gold, plaster, stone], smooth=False)

    # Grand Sweeping Teal Glazed Kawara Roof (matching 00:12!)
    roof = create_curved_japanese_roof(
        "TeahouseTealRoof", W + 0.6, D + 0.4, height=4.1,
        overhang=2.4, eave_lift=1.25, ridge_ratio=0.58,
        roof_mat=roof_teal, trim_mat=gold_mat, under_mat=wood_warm, rib_count=22
    )
    roof.location = (0, 0, H - 0.1)

    export_glb(out_path)


def build_treehouse_unit(out_path):
    """Build an ultra-detailed sculpted circular Japanese Treehouse Pavilion matching 00:18:
    scalloped timber plank platform with carved underside ribs, golden rim trim, vermilion circular railing,
    backlit kumiko shoji timber cabin, and an authentic swept curved teal-and-gold Japanese kawara roof!"""
    clear_scene()
    deck_wood = make_mat("TreehouseCedar", (0.36, 0.17, 0.08), roughness=0.66)
    dark_wood = make_mat("TreehouseDarkBeam", (0.18, 0.09, 0.05), roughness=0.74)
    red_lacq = make_mat("TreehouseVermilion", (0.82, 0.11, 0.06), roughness=0.34, coat=0.28)
    gold_trim = make_mat("TreehouseGold", (0.92, 0.72, 0.22), metallic=0.88, roughness=0.24)
    shoji_mat = make_mat("TreehouseShoji", (1.0, 0.90, 0.62), roughness=0.42,
                         emission=(1.0, 0.76, 0.34), emission_strength=1.45)
    roof_teal = make_mat("TreehouseTealRoof", (0.04, 0.32, 0.36), roughness=0.32, coat=0.35)

    bm = bmesh.new()
    plat_r = 4.8
    # Circular cambered wooden deck with flared underside skirt
    add_cylinder(bm, (0, 0, 0.0), plat_r * 0.84, plat_r, 0.62, segs=24, mat_idx=0)
    # 12 radial structural timber bracket ribs underneath platform (clearly visible from below at 00:18!)
    for i in range(12):
        a = i * math.tau / 12.0
        rot = Matrix.Rotation(a, 3, 'Z')
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co.x = (v.co.x + 0.5) * (plat_r * 0.86)
            v.co.y *= 0.22
            v.co.z = v.co.z * 0.36 - 0.38
            v.co = rot @ v.co
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = 1

    # Golden deck perimeter band
    add_cylinder(bm, (0, 0, 0.26), plat_r + 0.08, plat_r + 0.08, 0.16, segs=24, mat_idx=3)

    # Vermilion curved railing posts & handrails around deck rim
    for i in range(16):
        a0 = i * math.tau / 16.0
        a1 = (i + 1) * math.tau / 16.0
        r_rail = plat_r - 0.18
        px, py = math.cos(a0) * r_rail, math.sin(a0) * r_rail
        add_box(bm, (px, py, 0.82), (0.14, 0.14, 1.05), mat_idx=2)
        if i % 2 == 0:
            add_cylinder(bm, (px, py, 1.42), 0.10, 0.02, 0.22, segs=8, mat_idx=3)
        # Top & mid rail segments
        mid_a = (a0 + a1) * 0.5
        seg_len = 2.0 * r_rail * math.sin(math.pi / 16.0) + 0.06
        rot_r = Matrix.Rotation(mid_a + math.pi * 0.5, 3, 'Z')
        for rz in (0.72, 1.24):
            ret = bmesh.ops.create_cube(bm, size=1.0)
            for v in ret["verts"]:
                v.co.x *= seg_len
                v.co.y *= 0.12
                v.co.z *= 0.12
                v.co = rot_r @ v.co + Vector((math.cos(mid_a) * r_rail, math.sin(mid_a) * r_rail, rz))
            for f in set(f for v in ret["verts"] for f in v.link_faces):
                f.material_index = 2

    # Warm Glowing Backlit Shoji Pavilion Core + Intricate Cedar Kumiko Mullion Grid (00:18!)
    hw, hd, hh = 5.4, 4.4, 2.8
    add_box(bm, (0, 0, 0.32 + hh * 0.5), (hw, hd, hh), mat_idx=4)
    # Corner & mid structural columns + horizontal kumiko bars framing glowing shoji panels!
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (sx * hw * 0.5, sy * hd * 0.5, 0.32 + hh * 0.5), (0.24, 0.24, hh + 0.1), mat_idx=1)
        for kx in (-1.35, 0.0, 1.35):
            add_box(bm, (kx, sx * (hd * 0.5 + 0.03), 0.32 + hh * 0.5), (0.10, 0.10, hh), mat_idx=1)
        for kz in (0.95, 1.72, 2.48, 3.08):
            add_box(bm, (0, sx * (hd * 0.5 + 0.03), kz), (hw + 0.12, 0.10, 0.10), mat_idx=1)
        for ky in (-1.1, 0.0, 1.1):
            add_box(bm, (sx * (hw * 0.5 + 0.03), ky, 0.32 + hh * 0.5), (0.10, 0.10, hh), mat_idx=1)
        for kz in (0.95, 1.72, 2.48, 3.08):
            add_box(bm, (sx * (hw * 0.5 + 0.03), 0, kz), (0.10, hd + 0.12, 0.10), mat_idx=1)

    add_obj_from_bmesh("TreehouseCabin", bm,
                       mat=[deck_wood, dark_wood, red_lacq, gold_trim, shoji_mat], smooth=False)

    # Authentic Sweeping Curved Japanese Kawara Roof perched on top of the Treehouse Cabin!
    roof = create_curved_japanese_roof(
        "TreehouseRoof", hw + 0.4, hd + 0.4, height=2.55,
        overhang=1.45, eave_lift=0.85, ridge_ratio=0.52,
        roof_mat=roof_teal, trim_mat=gold_trim, under_mat=deck_wood, rib_count=12
    )
    roof.location = (0, 0, 0.32 + hh - 0.12)

    export_glb(out_path, join_name="TreehouseUnitJoined")


def build_torii_gate(out_path):
    """Build an authentic Myojin-style vermilion Torii gate spanning the canal (~19m wide, 16m tall)
    with canted columns, black-capped upturned kasagi lintel, gold rings, central plaque, braided shimenawa & shide."""
    clear_scene()
    vermilion = make_mat("ToriiVermilion", (0.84, 0.10, 0.06), roughness=0.32, coat=0.35)
    black_cap = make_mat("ToriiBlackSlate", (0.06, 0.06, 0.08), roughness=0.42, coat=0.20)
    gold_mat = make_mat("ToriiGold", (0.92, 0.72, 0.20), metallic=0.90, roughness=0.22)
    rope_mat = make_mat("ToriiShimenawa", (0.78, 0.62, 0.32), roughness=0.84)
    shide_mat = make_mat("ToriiShide", (0.98, 0.98, 0.96), roughness=0.60)

    bm = bmesh.new()
    span = 16.4   # between pillars (straddles 15m canal cleanly)
    H = 14.5

    # Two subtly canted cylindrical columns (hashira) + black stone bases (kamebara) + gold rings
    for side in (-1, 1):
        tilt = Matrix.Rotation(side * 0.035, 3, 'Y')
        bx = side * (span * 0.5)
        # Column
        add_cylinder(bm, (bx - side * 0.22, 0, H * 0.48), 0.74, 0.60, H * 0.96, segs=18, mat_idx=0, rot_mat=tilt)
        # Black base shoe
        add_cylinder(bm, (bx, 0, 0.95), 0.96, 0.84, 1.9, segs=16, mat_idx=1)
        # Gold bands (kazari)
        for gz in (2.0, 6.5, 10.6, 13.4):
            add_cylinder(bm, (bx - side * (gz / H) * 0.45, 0, gz), 0.76 - gz * 0.008, 0.76 - gz * 0.008, 0.22, segs=18, mat_idx=2)
        # Top capital block (daiwa)
        add_cylinder(bm, (bx - side * 0.48, 0, H - 0.55), 0.78, 0.82, 0.48, segs=18, mat_idx=1)

    # Lower penetrating crossbeam (nuki) with protruding ends & black wedges
    add_box(bm, (0, 0, H - 3.0), (span + 4.8, 0.62, 0.95), mat_idx=0)
    for side in (-1, 1):
        add_box(bm, (side * (span * 0.5 + 2.45), 0, H - 3.0), (0.28, 0.68, 1.05), mat_idx=1)

    # Central plaque strut (gakuzuka) + ornate black-and-gold plaque frame
    add_box(bm, (0, 0, H - 1.75), (1.35, 0.55, 2.35), mat_idx=0)
    add_box(bm, (0, 0.34, H - 1.75), (1.75, 0.16, 2.35), mat_idx=2)
    add_box(bm, (0, 0.40, H - 1.75), (1.42, 0.12, 2.02), mat_idx=1)

    # Curved upturned top lintel (kasagi) + thick black slate top cap (shimaki)
    segs = 20
    top_w = span + 7.6
    for layer, (z_off, h_l, depth_l, m_i, extra_w) in enumerate([
        (H - 0.42, 0.72, 1.05, 0, 0.0),    # red lower beam
        (H + 0.18, 0.66, 1.38, 1, 0.8),    # wider black upper upturned cap
    ]):
        prev = None
        for i in range(segs + 1):
            u = -1.0 + 2.0 * (i / segs)
            x = u * (top_w + extra_w) * 0.5
            # Graceful upward Myojin curve at tips
            curve_z = z_off + (abs(u) ** 2.6) * 1.45
            w_end = 1.0 + (abs(u) ** 2.0) * 0.16
            ring = [
                bm.verts.new(Vector((x, -depth_l * 0.5 * w_end, curve_z - h_l * 0.5))),
                bm.verts.new(Vector((x,  depth_l * 0.5 * w_end, curve_z - h_l * 0.5))),
                bm.verts.new(Vector((x,  depth_l * 0.55 * w_end, curve_z + h_l * 0.5))),
                bm.verts.new(Vector((x, -depth_l * 0.55 * w_end, curve_z + h_l * 0.5))),
            ]
            if prev is not None:
                for k in range(4):
                    nk = (k + 1) % 4
                    f = bm.faces.new((prev[k], prev[nk], ring[nk], ring[k]))
                    f.material_index = m_i
            else:
                f = bm.faces.new((ring[3], ring[2], ring[1], ring[0]))
                f.material_index = m_i
            if i == segs:
                f = bm.faces.new((ring[0], ring[1], ring[2], ring[3]))
                f.material_index = m_i
            prev = ring

    add_obj_from_bmesh("ToriiBody", bm, mat=[vermilion, black_cap, gold_mat], smooth=True)

    # Braided Shimenawa rope hanging under the nuki crossbeam (00:10!)
    r_pts = []
    r_rads = []
    for i in range(19):
        u = -1.0 + 2.0 * (i / 18.0)
        x = u * (span * 0.45)
        sag = -0.95 * (1.0 - u * u)
        r_pts.append((x, 0.35, H - 3.65 + sag))
        r_rads.append(0.46 * (1.0 - 0.52 * abs(u)) + 0.05 * math.sin(i * 2.4))
    create_curve_tube("ToriiShimenawaRope", r_pts, r_rads, rope_mat, bevel_res=4, segs=6, twist_noise=0.04, seed=9)

    # Crisp white Shide zig-zag paper streamers hanging from Shimenawa
    bm_s = bmesh.new()
    for sx in (-4.8, -2.4, 0.0, 2.4, 4.8):
        u = sx / (span * 0.45)
        z_top = H - 3.95 - 0.95 * (1.0 - u * u)
        for seg in range(4):
            z0 = z_top - seg * 0.42
            z1 = z0 - 0.42
            o0 = 0.14 if seg % 2 == 0 else -0.14
            o1 = -o0
            w = 0.20
            v0 = bm_s.verts.new(Vector((sx + o0 - w, 0.40, z0)))
            v1 = bm_s.verts.new(Vector((sx + o0 + w, 0.40, z0)))
            v2 = bm_s.verts.new(Vector((sx + o1 + w, 0.40, z1)))
            v3 = bm_s.verts.new(Vector((sx + o1 - w, 0.40, z1)))
            bm_s.faces.new((v0, v1, v2, v3))
    add_obj_from_bmesh("ToriiShide", bm_s, mat=shide_mat, smooth=False)

    export_glb(out_path, join_name="ToriiJoined")


def build_arched_bridge(out_path):
    """Build an authentic arched vermilion Japanese drum bridge (Taiko-bashi, 18.5m span, 4.0m wide)
    with cambered planks, curved timber stringers, vermilion railings, and golden giboshi post finials."""
    clear_scene()
    red_mat = make_mat("BridgeVermilion", (0.84, 0.11, 0.07), roughness=0.35, coat=0.28)
    deck_mat = make_mat("BridgeTimberDeck", (0.46, 0.25, 0.13), roughness=0.72)
    dark_wood = make_mat("BridgeUnderBeam", (0.20, 0.11, 0.06), roughness=0.78)
    gold_mat = make_mat("BridgeGiboshiGold", (0.92, 0.72, 0.22), metallic=0.90, roughness=0.22)

    bm = bmesh.new()
    span = 18.8
    width = 4.2
    arch_h = 2.65
    segs = 28

    def arch_z(u):
        # u in [-1, 1], smooth parabolic arch
        return arch_h * (1.0 - u * u)

    # Individual stepped timber deck planks + dark structural beams
    for i in range(segs):
        u = -1.0 + (2.0 * (i + 0.5) / segs)
        x = u * (span * 0.5)
        z = arch_z(u)
        slope = -2.0 * arch_h * u / (span * 0.5)
        ang = math.atan(slope)
        rot = Matrix.Rotation(-ang, 3, 'Y')
        plank_len = (span / segs) * 0.94
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co.x *= plank_len
            v.co.y *= width
            v.co.z *= 0.16
            v.co = rot @ v.co + Vector((x, 0, z))
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = 1

    # Twin curved under-girders + twin curved vermilion side railings (top + mid rail)
    for side in (-1, 1):
        ry = side * (width * 0.5 - 0.12)
        for rail_z, rh, rw, m_i in [
            (-0.32, 0.42, 0.26, 2),  # dark structural curved beam
            (0.62, 0.10, 0.10, 0),   # mid red rail
            (1.12, 0.16, 0.16, 0),   # top red handrail
        ]:
            prev = None
            for i in range(segs + 1):
                u = -1.0 + 2.0 * (i / segs)
                x = u * (span * 0.5)
                z = arch_z(u) + rail_z
                ring = [
                    bm.verts.new(Vector((x, ry - rw * 0.5, z - rh * 0.5))),
                    bm.verts.new(Vector((x, ry + rw * 0.5, z - rh * 0.5))),
                    bm.verts.new(Vector((x, ry + rw * 0.5, z + rh * 0.5))),
                    bm.verts.new(Vector((x, ry - rw * 0.5, z + rh * 0.5))),
                ]
                if prev is not None:
                    for k in range(4):
                        nk = (k + 1) % 4
                        f = bm.faces.new((prev[k], prev[nk], ring[nk], ring[k]))
                        f.material_index = m_i
                prev = ring

        # Vertical posts + golden Giboshi finials
        for p_i in range(9):
            u = -1.0 + 2.0 * (p_i / 8.0)
            px = u * (span * 0.5)
            pz = arch_z(u)
            is_major = (p_i in (0, 2, 4, 6, 8))
            pw = 0.20 if is_major else 0.11
            ph = 1.32 if is_major else 1.10
            add_box(bm, (px, ry, pz + ph * 0.5), (pw, pw, ph), mat_idx=0)
            if is_major:
                # Ornate bronze/gold giboshi cap
                add_cylinder(bm, (px, ry, pz + ph + 0.14), 0.13, 0.15, 0.24, segs=10, mat_idx=3)
                add_cylinder(bm, (px, ry, pz + ph + 0.34), 0.14, 0.02, 0.22, segs=10, mat_idx=3)

    add_obj_from_bmesh("ArchedBridge", bm, mat=[red_mat, deck_mat, dark_wood, gold_mat], smooth=False)
    export_glb(out_path)


def build_machiya_variants(out_path):
    """Build 4 distinct detailed Japanese machiya townhouse & pavilion archetypes in one GLB
    so Three.js can instance hundreds across the entire 360-degree city with crisp curved roofs & warm glowing windows."""
    clear_scene()
    indigo_roof = make_mat("MachiyaIndigoRoof", (0.04, 0.08, 0.25), roughness=0.38, coat=0.25)
    teal_roof = make_mat("MachiyaTealRoof", (0.06, 0.30, 0.34), roughness=0.38, coat=0.25)
    gold_trim = make_mat("MachiyaGold", (0.86, 0.66, 0.22), metallic=0.80, roughness=0.30)
    wood_dark = make_mat("MachiyaTimber", (0.19, 0.11, 0.07), roughness=0.76)
    plaster = make_mat("MachiyaPlaster", (0.94, 0.91, 0.85), roughness=0.82)
    window_glow = make_mat("MachiyaWindowGlow", (1.0, 0.88, 0.56), roughness=0.40,
                           emission=(1.0, 0.76, 0.32), emission_strength=1.25)
    stone = make_mat("MachiyaStone", (0.38, 0.39, 0.41), roughness=0.88)

    specs = [
        # (name, w, d, h1, h2, roof_mat, floors)
        ("Machiya_Indigo_2F", 7.2, 6.2, 3.2, 2.8, indigo_roof, 2),
        ("Machiya_Teal_2F",   6.6, 5.8, 3.0, 2.6, teal_roof,   2),
        ("Machiya_Shop_1F",   8.0, 5.6, 3.6, 0.0, indigo_roof, 1),
        ("Machiya_TempleHall",11.5, 9.0, 4.6, 0.0, teal_roof,  1),
    ]

    for idx, (name, w, d, h1, h2, rmat, floors) in enumerate(specs):
        parent = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(parent)
        bm = bmesh.new()
        # Stone plinth
        add_box(bm, (0, 0, 0.25), (w + 0.3, d + 0.3, 0.5), mat_idx=3)
        # Ground floor dark timber + glowing windows
        add_box(bm, (0, 0, 0.5 + h1 * 0.5), (w, d, h1), mat_idx=0)
        # Warm glowing lower shoji windows front & back
        for sy in (-1, 1):
            add_box(bm, (0, sy * (d * 0.5 + 0.02), 0.5 + h1 * 0.45), (w * 0.72, 0.08, h1 * 0.55), mat_idx=2)
        if floors == 2:
            # Upper plaster story + glowing shoji
            z2 = 0.5 + h1
            add_box(bm, (0, 0, z2 + h2 * 0.5), (w * 0.94, d * 0.94, h2), mat_idx=1)
            for sy in (-1, 1):
                add_box(bm, (0, sy * (d * 0.47 + 0.02), z2 + h2 * 0.52), (w * 0.62, 0.08, h2 * 0.48), mat_idx=2)
            # Lower eave skirt (hisashi)
            eave = create_curved_japanese_roof(
                name + "_Eave", w + 0.2, d + 0.2, height=0.85,
                overhang=0.85, eave_lift=0.22, ridge_ratio=0.75,
                roof_mat=rmat, trim_mat=gold_trim, under_mat=wood_dark, rib_count=0
            )
            eave.location = (0, 0, z2 - 0.15)
            eave.parent = parent
            top_z = z2 + h2 - 0.15
        else:
            top_z = 0.5 + h1 - 0.15

        body = add_obj_from_bmesh(name + "_Body", bm, mat=[wood_dark, plaster, window_glow, stone], smooth=False)
        body.parent = parent

        roof = create_curved_japanese_roof(
            name + "_Roof", w, d, height=2.4 if floors == 2 else 2.8,
            overhang=1.15, eave_lift=0.52, ridge_ratio=0.60,
            roof_mat=rmat, trim_mat=gold_trim, under_mat=wood_dark, rib_count=0
        )
        roof.location = (0, 0, top_z)
        roof.parent = parent

    export_glb(out_path)
