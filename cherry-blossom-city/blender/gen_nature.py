import os
import sys
import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import clear_scene, make_mat, add_obj_from_bmesh, create_curve_tube, set_smooth, export_glb

def build_giant_sakura_tree(out_path):
    """Build the colossal central cherry blossom tree with gnarled roots, trunk, spreading boughs,
    mossy terraced mound, sacred shimenawa rope, and mossy boulders."""
    clear_scene()
    bark_mat = make_mat("SakuraBark", (0.25, 0.16, 0.11), roughness=0.88)
    moss_mat = make_mat("MossHill", (0.27, 0.42, 0.13), roughness=0.90)
    moss_dark = make_mat("MossRock", (0.19, 0.31, 0.10), roughness=0.86)
    rope_mat = make_mat("ShimenawaStraw", (0.76, 0.60, 0.30), roughness=0.84)
    shide_mat = make_mat("ShidePaper", (0.98, 0.97, 0.95), roughness=0.65)
    stone_mat = make_mat("GraniteStone", (0.45, 0.44, 0.40), roughness=0.85)

    # 1. Mossy circular terraced island mound (base at Z = -0.8, peaks to Z = 8.2 under trunk)
    bm = bmesh.new()
    rings = 16
    segs = 40
    verts_grid = []
    rng = random.Random(77)
    for r_i in range(rings + 1):
        t = r_i / rings  # 0 at center, 1 at outer rim
        rad = t * 33.0
        row = []
        for s_i in range(segs):
            ang = s_i * math.tau / segs
            wobble = 1.0 + 0.08 * math.sin(ang * 5.0 + t * 3.0) + 0.05 * math.cos(ang * 9.0)
            x = math.cos(ang) * rad * wobble
            y = math.sin(ang) * rad * wobble
            # Gentle organic terraced dome matching 00:16
            h = 8.4 * ((1.0 - t) ** 1.45) - 0.6
            h += 0.45 * math.sin(ang * 7.0) * t * (1.0 - t) * 4.0
            if t > 0.88:
                h -= (t - 0.88) * 14.0
            row.append(bm.verts.new(Vector((x, y, h))))
        verts_grid.append(row)
    for r_i in range(rings):
        for s_i in range(segs):
            ns = (s_i + 1) % segs
            bm.faces.new((verts_grid[r_i][s_i], verts_grid[r_i][ns], verts_grid[r_i+1][ns], verts_grid[r_i+1][s_i]))
    add_obj_from_bmesh("MossyRootMound", bm, mat=moss_mat, smooth=True)

    # 2. Colossal gnarled main trunk (Blender Z is up -> exported Y up)
    trunk_pts = [
        (0.0, 0.0, 2.5),
        (0.4, -0.5, 9.0),
        (1.1, -0.2, 16.5),
        (0.3, 0.8, 24.5),
        (-0.8, 0.4, 33.0),
        (-0.3, -0.5, 42.0),
        (0.2, 0.0, 49.5),
    ]
    trunk_rads = [8.6, 7.2, 5.8, 5.1, 4.5, 3.6, 2.4]
    create_curve_tube("MainTrunk", trunk_pts, trunk_rads, bark_mat, bevel_res=6, segs=10, twist_noise=0.42, seed=11)

    # 3. 10 colossal twisting surface roots radiating out over the mossy hill (matching 00:02, 00:16, 00:28)
    for i in range(10):
        ang = i * (math.tau / 10.0) + rng.uniform(-0.14, 0.14)
        length = rng.uniform(23.0, 31.5)
        r_pts = []
        r_rads = []
        steps = 8
        for k in range(steps):
            t = k / (steps - 1)
            dist = 4.2 + t * (length - 4.2)
            swirl = math.sin(t * math.pi * 1.4 + i) * 0.22
            a = ang + swirl
            rx = math.cos(a) * dist
            ry = math.sin(a) * dist
            # Hug the mound surface and arch slightly like gnarled giant roots
            mound_t = min(1.0, dist / 33.0)
            ground_z = 8.4 * ((1.0 - mound_t) ** 1.45) - 0.3
            arch = math.sin(t * math.pi) * 1.35 * (1.0 - t * 0.4)
            rz = ground_z + arch + (1.0 - t) * 2.2
            if k == steps - 1:
                rz = max(-0.4, ground_z - 0.6)
            r_pts.append((rx, ry, rz))
            r_rads.append(max(0.55, 3.3 * ((1.0 - t) ** 1.15)))
        create_curve_tube(f"GiantRoot_{i}", r_pts, r_rads, bark_mat, bevel_res=5, segs=8, twist_noise=0.22, seed=100 + i)

        # Secondary root fork branching off the main root
        if i % 2 == 0:
            fa = ang + (0.36 if i % 4 == 0 else -0.36)
            f_pts = [r_pts[2]]
            f_rads = [1.55]
            for k in range(1, 5):
                t = k / 4.0
                dist = 11.5 + t * 14.5
                a = fa + math.sin(t * 2.5) * 0.12
                mound_t = min(1.0, dist / 33.0)
                gz = 8.4 * ((1.0 - mound_t) ** 1.45) - 0.3
                f_pts.append((math.cos(a) * dist, math.sin(a) * dist, gz + math.sin(t * math.pi) * 0.6))
                f_rads.append(max(0.35, 1.45 * (1.0 - t * 0.72)))
            create_curve_tube(f"SubRoot_{i}", f_pts, f_rads, bark_mat, bevel_res=4, segs=6, twist_noise=0.14, seed=200 + i)

    # 4. 8 massive primary spreading boughs + 24 secondary canopy limbs (visible in 00:18, 00:20)
    bough_specs = [
        # (start_z, azim_deg, reach, end_z, start_rad)
        (25.0,  22, 33.0, 44.0, 2.9),
        (27.5,  72, 35.0, 49.0, 3.0),
        (29.0, 128, 34.0, 48.0, 2.8),
        (26.0, 178, 32.0, 45.0, 2.7),
        (30.5, 228, 36.0, 52.0, 3.1),
        (28.0, 282, 34.0, 47.0, 2.9),
        (33.0, 332, 33.0, 54.0, 2.7),
        (41.0,  45, 26.0, 65.0, 2.5),
        (43.0, 165, 27.0, 67.0, 2.4),
        (44.0, 285, 25.0, 66.0, 2.4),
    ]
    for idx, (sz, deg, reach, ez, srad) in enumerate(bough_specs):
        ang = math.radians(deg)
        pts = []
        rads = []
        for k in range(6):
            t = k / 5.0
            r_dist = 2.5 + t * reach
            curve_a = ang + math.sin(t * math.pi) * (0.18 if idx % 2 == 0 else -0.18)
            bx = math.cos(curve_a) * r_dist
            by = math.sin(curve_a) * r_dist
            # Dramatic spreading sweep like 00:18
            bz = sz + (ez - sz) * (t ** 0.85) + math.sin(t * math.pi) * 3.8
            pts.append((bx, by, bz))
            rads.append(max(0.55, srad * ((1.0 - t * 0.78) ** 0.95)))
        create_curve_tube(f"Bough_{idx}", pts, rads, bark_mat, bevel_res=5, segs=7, twist_noise=0.18, seed=300 + idx)

        # Two sub-branches per primary bough reaching into the blossom dome
        for sub in (-1, 1):
            base_pt = Vector(pts[3])
            sa = ang + sub * 0.45
            s_pts = [tuple(base_pt)]
            s_rads = [rads[3] * 0.72]
            for k in range(1, 5):
                t = k / 4.0
                p = base_pt + Vector((
                    math.cos(sa) * t * 14.5,
                    math.sin(sa) * t * 14.5,
                    t * 10.5 + math.sin(t * math.pi) * 2.0
                ))
                s_pts.append(tuple(p))
                s_rads.append(max(0.28, rads[3] * 0.68 * (1.0 - t * 0.75)))
            create_curve_tube(f"Twig_{idx}_{sub}", s_pts, s_rads, bark_mat, bevel_res=4, segs=5, twist_noise=0.08, seed=400 + idx * 3 + sub)

    # 5. Sacred braided Shimenawa rope around trunk at Z=13.5m + white zig-zag Shide streamers
    rope_pts = []
    rope_rads = []
    r_count = 36
    for i in range(r_count + 1):
        a = i * math.tau / r_count
        rad_t = 6.75 + 0.25 * math.sin(a * 3.0)
        rope_pts.append((math.cos(a) * rad_t + 0.6, math.sin(a) * rad_t - 0.3, 13.6 + 0.45 * math.sin(a * 4.0)))
        rope_rads.append(0.72 + 0.16 * math.sin(a * 12.0))
    create_curve_tube("TrunkShimenawa", rope_pts, rope_rads, rope_mat, bevel_res=4, segs=6, twist_noise=0.06, seed=505)

    # Hanging Shide zig-zag paper strips around the Shimenawa
    bm_shide = bmesh.new()
    for i in range(14):
        a = i * math.tau / 14.0
        cx = math.cos(a) * 7.25 + 0.6
        cy = math.sin(a) * 7.25 - 0.3
        cz = 13.0
        # 4-segment zig-zag ribbon facing outward
        nx, ny = math.cos(a), math.sin(a)
        tx, ty = -ny, nx
        for seg in range(4):
            z0 = cz - seg * 0.55
            z1 = z0 - 0.55
            off0 = (0.18 if seg % 2 == 0 else -0.18)
            off1 = (-off0)
            w = 0.24
            v0 = bm_shide.verts.new(Vector((cx + tx * (off0 - w), cy + ty * (off0 - w), z0)))
            v1 = bm_shide.verts.new(Vector((cx + tx * (off0 + w), cy + ty * (off0 + w), z0)))
            v2 = bm_shide.verts.new(Vector((cx + tx * (off1 + w), cy + ty * (off1 + w), z1)))
            v3 = bm_shide.verts.new(Vector((cx + tx * (off1 - w), cy + ty * (off1 - w), z1)))
            bm_shide.faces.new((v0, v1, v2, v3))
    add_obj_from_bmesh("TrunkShide", bm_shide, mat=shide_mat, smooth=False)

    # 6. Sculpted mossy boulders nestled between roots
    bm_rocks = bmesh.new()
    for i in range(18):
        a = i * math.tau / 18.0 + rng.uniform(-0.15, 0.15)
        dist = rng.uniform(11.0, 25.0)
        mound_t = min(1.0, dist / 33.0)
        gz = 8.4 * ((1.0 - mound_t) ** 1.45) - 0.1
        rx, ry = math.cos(a) * dist, math.sin(a) * dist
        rad = rng.uniform(1.1, 2.5)
        ret = bmesh.ops.create_icosphere(bm_rocks, subdivisions=2, radius=rad)
        for v in ret["verts"]:
            n = 0.8 + 0.35 * math.sin(v.co.x * 1.3 + i) * math.cos(v.co.y * 1.7)
            v.co.x *= n * rng.uniform(0.95, 1.35)
            v.co.y *= n * rng.uniform(0.95, 1.35)
            v.co.z *= n * 0.65
            v.co += Vector((rx, ry, gz + rad * 0.25))
    add_obj_from_bmesh("MossyBoulders", bm_rocks, mat=moss_dark, smooth=True)

    export_glb(out_path, join_name="GiantSakuraTree")


def build_floating_island(out_path):
    """Build a sculpted conical rocky floating island with stratified basalt cliff underside
    and lush grassy top rim."""
    clear_scene()
    rock_mat = make_mat("FloatingRockBasalt", (0.28, 0.23, 0.20), roughness=0.90)
    grass_mat = make_mat("IslandMossTop", (0.30, 0.48, 0.16), roughness=0.86)

    bm = bmesh.new()
    rng = random.Random(42)
    rings = 18
    segs = 32
    radius_top = 18.0
    depth_bot = 36.0
    grid = []

    for r_i in range(rings + 1):
        t = r_i / rings  # 0 at top center -> 0.32 at rim -> 1.0 at bottom tip
        row = []
        for s_i in range(segs):
            ang = s_i * math.tau / segs
            crag = (0.88
                    + 0.14 * math.sin(ang * 5.0 + t * 4.0)
                    + 0.08 * math.cos(ang * 9.0 - t * 7.0)
                    + 0.05 * math.sin(ang * 13.0))
            if t <= 0.30:
                u = t / 0.30
                rad = radius_top * u * (0.94 + 0.06 * crag)
                z = 1.6 * (1.0 - u * u) + 0.3 * math.sin(ang * 4.0) * u
            else:
                u = (t - 0.30) / 0.70  # 0 at rim, 1 at bottom point
                # Dramatic tapered inverted rocky cone with jagged cliff ledges
                ledge = 1.0 + 0.12 * math.sin(u * math.pi * 6.0)
                rad = radius_top * ((1.0 - u) ** 0.85) * crag * ledge
                z = -u * depth_bot + math.sin(ang * 7.0) * (1.0 - u) * 0.9
            row.append(bm.verts.new(Vector((math.cos(ang) * rad, math.sin(ang) * rad, z))))
        grid.append(row)

    # Bottom tip vertex
    tip = bm.verts.new(Vector((0.0, 0.0, -depth_bot - 1.2)))
    top_center = bm.verts.new(Vector((0.0, 0.0, 1.8)))

    for s_i in range(segs):
        ns = (s_i + 1) % segs
        f_top = bm.faces.new((top_center, grid[0][s_i], grid[0][ns]))
        f_top.material_index = 1
        f_bot = bm.faces.new((tip, grid[rings][ns], grid[rings][s_i]))
        f_bot.material_index = 0

    for r_i in range(rings):
        mat_idx = 1 if r_i < 6 else 0
        for s_i in range(segs):
            ns = (s_i + 1) % segs
            f = bm.faces.new((grid[r_i][s_i], grid[r_i+1][s_i], grid[r_i+1][ns], grid[r_i][ns]))
            f.material_index = mat_idx

    # Add 5 dramatic hanging rock spires around the underside
    for k in range(5):
        a = k * math.tau / 5.0 + 0.4
        ox, oy = math.cos(a) * 10.5, math.sin(a) * 10.5
        sp_h = rng.uniform(12.0, 20.0)
        sp_r = rng.uniform(2.5, 4.0)
        ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8,
                                    radius1=0.25, radius2=sp_r, depth=sp_h)
        for v in ret["verts"]:
            v.co.x += math.sin(v.co.z * 0.5 + k) * 0.4
            v.co += Vector((ox, oy, -sp_h * 0.5 - 3.0))
        for f in bm.faces:
            if f.material_index not in (0, 1):
                f.material_index = 0

    add_obj_from_bmesh("FloatingIslandRock", bm, mat=[rock_mat, grass_mat], smooth=False)
    export_glb(out_path)


def build_sakura_cluster_and_toro(out_cluster_path, out_toro_path):
    """Build (1) a lush sculpted 5-petal multi-blossom sakura branch cluster for close-up & canopy instancing,
    and (2) an authentic carved Japanese granite stone lantern (toro)."""
    # --- 1. Sculpted 5-petal Sakura Blossom Cluster (Delicate Luminous Pastel Bouquets!) ---
    clear_scene()
    petal_light = make_mat("SakuraPetalLight", (1.0, 0.87, 0.92), roughness=0.58,
                           emission=(1.0, 0.78, 0.88), emission_strength=0.22)
    petal_deep = make_mat("SakuraPetalDeep", (1.0, 0.72, 0.83), roughness=0.55,
                          emission=(0.98, 0.62, 0.76), emission_strength=0.18)
    center_mat = make_mat("SakuraCenter", (0.94, 0.34, 0.52), roughness=0.52,
                          emission=(0.90, 0.30, 0.48), emission_strength=0.14)
    twig_mat = make_mat("SakuraTwig", (0.28, 0.17, 0.12), roughness=0.85)

    bm = bmesh.new()
    rng = random.Random(314)

    def add_five_petal_flower(bm_target, center_pos, normal_dir, scale, mat_idx):
        rot = Vector((0, 0, 1)).rotation_difference(normal_dir.normalized()).to_matrix().to_4x4()
        rot = rot @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z')
        for p_i in range(5):
            pa = p_i * math.tau / 5.0
            p_rot = Matrix.Rotation(pa, 4, 'Z')
            local_pts = [
                Vector((0.0, 0.0, 0.0)),
                Vector((0.26, 0.24, 0.07)),
                Vector((0.52, 0.08, 0.15)),
                Vector((0.44, 0.0, 0.13)),
                Vector((0.52, -0.08, 0.15)),
                Vector((0.26, -0.24, 0.07)),
            ]
            verts = [bm_target.verts.new(center_pos + (rot @ (p_rot @ (lp * scale)))) for lp in local_pts]
            f1 = bm_target.faces.new((verts[0], verts[1], verts[2], verts[3]))
            f2 = bm_target.faces.new((verts[0], verts[3], verts[4], verts[5]))
            f1.material_index = mat_idx
            f2.material_index = mat_idx
        c_pts = [
            Vector((0.10, 0.0, 0.04)),
            Vector((0.0, 0.10, 0.04)),
            Vector((-0.10, 0.0, 0.04)),
            Vector((0.0, -0.10, 0.04)),
        ]
        cv = [bm_target.verts.new(center_pos + (rot @ (cp * scale))) for cp in c_pts]
        f_c = bm_target.faces.new((cv[0], cv[1], cv[2], cv[3]))
        f_c.material_index = 2

    # Arrange 24 delicate smaller 5-petal sakura blossoms into an airy cloud-like branch bouquet (Vega 8 optimized!)
    for i in range(24):
        phi = math.acos(1.0 - 2.0 * (i + 0.5) / 24.0)
        theta = math.pi * (1.0 + 5.0 ** 0.5) * i
        rad = rng.uniform(0.30, 1.38)
        pos = Vector((
            math.sin(phi) * math.cos(theta) * rad * 1.18,
            math.sin(phi) * math.sin(theta) * rad * 1.18,
            math.cos(phi) * rad * 0.88
        ))
        nrm = (pos + Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), 0.45))).normalized()
        sc = rng.uniform(0.42, 0.62)
        m_i = 0 if (i % 3 != 0) else 1
        add_five_petal_flower(bm, pos, nrm, sc, m_i)

    add_obj_from_bmesh("SakuraBlossomCluster", bm, mat=[petal_light, petal_deep, center_mat, twig_mat], smooth=True)
    export_glb(out_cluster_path)

    # --- 2. Traditional Carved Granite Stone Toro Lantern ---
    clear_scene()
    stone = make_mat("ToroGranite", (0.56, 0.54, 0.48), roughness=0.88)
    moss_cap = make_mat("ToroMoss", (0.34, 0.46, 0.18), roughness=0.90)
    glow = make_mat("ToroFireGlow", (1.0, 0.86, 0.55), roughness=0.3, emission=(1.0, 0.72, 0.28), emission_strength=3.5)

    bm = bmesh.new()
    # Profile lathe segments (hexagonal carved stone toro, total height ~2.8m)
    profile = [
        (0.0, 0.78, 0),
        (0.24, 0.72, 0),
        (0.36, 0.48, 0),
        (0.42, 0.28, 0),
        (1.38, 0.24, 0),   # pillar shaft
        (1.52, 0.58, 0),   # chudai middle platform
        (1.68, 0.62, 0),
        (1.72, 0.38, 2),   # firebox glowing core
        (2.12, 0.38, 2),
        (2.16, 0.92, 1),   # wide curved stone pagoda umbrella roof (kasa)
        (2.38, 0.76, 1),
        (2.58, 0.36, 1),
        (2.74, 0.16, 0),   # hoju lotus bud finial
        (2.90, 0.02, 0),
    ]
    sides = 6
    rings = []
    for z, r, m_i in profile:
        ring = []
        for s in range(sides):
            a = s * math.tau / sides
            ring.append(bm.verts.new(Vector((math.cos(a) * r, math.sin(a) * r, z))))
        rings.append((ring, m_i))
    for k in range(len(rings) - 1):
        r0, m0 = rings[k]
        r1, m1 = rings[k + 1]
        for s in range(sides):
            ns = (s + 1) % sides
            f = bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
            f.material_index = m0

    # Add 6 stone corner mullions framing the glowing firebox
    for s in range(sides):
        a = s * math.tau / sides
        px, py = math.cos(a) * 0.46, math.sin(a) * 0.46
        ret = bmesh.ops.create_cube(bm, size=0.10)
        for v in ret["verts"]:
            v.co.z *= 4.4
            v.co += Vector((px, py, 1.92))
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = 0

    add_obj_from_bmesh("StoneToroLantern", bm, mat=[stone, moss_cap, glow], smooth=False)
    export_glb(out_toro_path)
