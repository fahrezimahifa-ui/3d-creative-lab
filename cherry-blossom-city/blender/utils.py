import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def make_mat(name, color=(0.8, 0.8, 0.8, 1.0), metallic=0.0, roughness=0.5,
             emission=None, emission_strength=0.0, transmission=0.0,
             coat=0.0, alpha=1.0, ior=1.45):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if len(color) == 3:
        color = (*color, 1.0)
    if "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = color
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metallic
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if transmission > 0.0:
        for k in ("Transmission Weight", "Transmission"):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = transmission
                break
    if coat > 0.0:
        for k in ("Coat Weight", "Clearcoat"):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = coat
                break
    if alpha < 1.0:
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "blend_method"):
            mat.blend_method = 'BLEND'
    if emission is not None and emission_strength > 0.0:
        if len(emission) == 3:
            emission = (*emission, 1.0)
        for k in ("Emission Color", "Emission"):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = emission
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

def set_smooth(obj, smooth=True):
    if obj.type != 'MESH':
        return
    mesh = obj.data
    n = len(mesh.polygons)
    if n > 0:
        mesh.polygons.foreach_set("use_smooth", [smooth] * n)
    mesh.update()

def apply_box_uvs(bm, scale=0.25):
    """Apply clean tri-planar / box-projected UV coordinates so PBR textures wrap cleanly with zero stretching."""
    uv_layer = bm.loops.layers.uv.verify()
    bm.normal_update()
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

def add_obj_from_bmesh(name, bm, mat=None, smooth=True, collection=None, uv_scale=0.25):
    bm.normal_update()
    if not bm.loops.layers.uv:
        apply_box_uvs(bm, scale=uv_scale)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    if collection is None:
        bpy.context.scene.collection.objects.link(obj)
    else:
        collection.objects.link(obj)
    if mat is not None:
        if isinstance(mat, list):
            for m in mat:
                obj.data.materials.append(m)
        else:
            obj.data.materials.append(mat)
    set_smooth(obj, smooth)
    return obj

def create_curve_tube(name, points, radii, mat, bevel_res=5, segs=8, twist_noise=0.0, seed=1, uv_scale=0.14):
    """Create a smooth tapered organic tube mesh along 3D points with gnarled bark displacement & clean UVs."""
    rng = random.Random(seed)
    curve_data = bpy.data.curves.new(name=name + "_curve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = segs
    curve_data.bevel_depth = 1.0
    curve_data.bevel_resolution = bevel_res
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new('POLY' if len(points) < 3 else 'NURBS')
    spline.points.add(len(points) - 1)
    for i, (pt, rad) in enumerate(zip(points, radii)):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
        spline.points[i].radius = rad
    if spline.type == 'NURBS':
        spline.use_endpoint_u = True
        spline.order_u = min(4, len(points))

    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    mesh_obj = bpy.context.active_object
    mesh_obj.name = name

    bm = bmesh.new()
    bm.from_mesh(mesh_obj.data)
    bm.normal_update()
    if twist_noise > 0.0:
        for v in bm.verts:
            ang = math.atan2(v.co.y, v.co.x)
            flute = (math.sin(ang * 7.0 + v.co.z * 0.42) * 0.45
                     + math.cos(ang * 13.0 - v.co.z * 0.78) * 0.35
                     + math.sin(ang * 3.0 + v.co.z * 0.18) * 0.20)
            jitter = (rng.random() - 0.5) * 0.25 + flute * 0.75
            v.co += v.normal * (jitter * twist_noise)
    apply_box_uvs(bm, scale=uv_scale)
    bm.normal_update()
    bm.to_mesh(mesh_obj.data)
    bm.free()

    if mat is not None:
        mesh_obj.data.materials.append(mat)
    set_smooth(mesh_obj, True)
    mesh_obj.select_set(False)
    return mesh_obj

def create_curved_japanese_roof(name, width, depth, height, overhang=0.8, eave_lift=0.45,
                                ridge_ratio=0.55, roof_mat=None, trim_mat=None,
                                under_mat=None, rib_count=10):
    """Build an authentic concave swept Japanese hip-and-gable (irimoya) kawara roof with clean slope-aligned UVs."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    nx = 10
    ny = 6
    hw = width * 0.5 + overhang
    hd = depth * 0.5 + overhang

    def roof_pt(u, v, side_y):
        x_scale = ridge_ratio + (1.0 - ridge_ratio) * (v ** 0.85)
        x = u * hw * x_scale
        y = side_y * hd * v
        z_curve = height * ((1.0 - v) ** 1.68)
        corner = (abs(u) ** 2.4) * (v ** 2.0) * eave_lift
        z = z_curve + corner
        return Vector((x, y, z))

    thickness = max(0.12, height * 0.065)
    u_tile_rep = max(2.0, (width + overhang * 2) * 0.45)
    v_tile_rep = max(1.5, (depth * 0.5 + overhang) * 0.45)

    for side_y in (1.0, -1.0):
        grid_top = []
        grid_bot = []
        for j in range(ny + 1):
            v = j / ny
            row_t, row_b = [], []
            for i in range(nx + 1):
                u = -1.0 + 2.0 * (i / nx)
                p = roof_pt(u, v, side_y)
                row_t.append(bm.verts.new(p))
                row_b.append(bm.verts.new(p - Vector((0, 0, thickness))))
            grid_top.append(row_t)
            grid_bot.append(row_b)

        for j in range(ny):
            v0, v1 = (j / ny) * v_tile_rep, ((j + 1) / ny) * v_tile_rep
            for i in range(nx):
                u0, u1 = (i / nx) * u_tile_rep, ((i + 1) / nx) * u_tile_rep
                a, b, c, d = grid_top[j][i], grid_top[j][i+1], grid_top[j+1][i+1], grid_top[j+1][i]
                verts_f = (a, b, c, d) if side_y < 0 else (d, c, b, a)
                uvs_f = ((u0, v0), (u1, v0), (u1, v1), (u0, v1)) if side_y < 0 else ((u0, v1), (u1, v1), (u1, v0), (u0, v0))
                f = bm.faces.new(verts_f)
                f.material_index = 0
                for lp, uv in zip(f.loops, uvs_f):
                    lp[uv_layer].uv = uv

                ab, bb, cb, db = grid_bot[j][i], grid_bot[j][i+1], grid_bot[j+1][i+1], grid_bot[j+1][i]
                fb = bm.faces.new((db, cb, bb, ab) if side_y < 0 else (ab, bb, cb, db))
                fb.material_index = 2
                for lp in fb.loops:
                    lp[uv_layer].uv = (lp.vert.co.x * 0.3, lp.vert.co.y * 0.3)

        for i in range(nx):
            a, b, c, d = grid_top[ny][i], grid_top[ny][i+1], grid_bot[ny][i+1], grid_bot[ny][i]
            fe = bm.faces.new((a, b, c, d) if side_y > 0 else (d, c, b, a))
            fe.material_index = 1
            for lp in fe.loops:
                lp[uv_layer].uv = (lp.vert.co.x * 0.3, lp.vert.co.z * 0.3)

    # Hip end triangles/quads on +X and -X with aligned tile UVs
    for side_x in (-1.0, 1.0):
        grid_t, grid_b = [], []
        for j in range(ny + 1):
            v = j / ny
            row_t, row_b = [], []
            for k in range(7):
                t = -1.0 + 2.0 * (k / 6.0)
                p_front = roof_pt(side_x, v, 1.0)
                p_back = roof_pt(side_x, v, -1.0)
                p = p_back.lerp(p_front, (t + 1.0) * 0.5)
                p.x += side_x * (1.0 - t * t) * 0.12 * v * hw * 0.15
                row_t.append(bm.verts.new(p))
                row_b.append(bm.verts.new(p - Vector((0, 0, thickness))))
            grid_t.append(row_t)
            grid_b.append(row_b)
        for j in range(ny):
            v0, v1 = (j / ny) * v_tile_rep, ((j + 1) / ny) * v_tile_rep
            for k in range(6):
                u0, u1 = (k / 6.0) * u_tile_rep * 0.7, ((k + 1) / 6.0) * u_tile_rep * 0.7
                a, b, c, d = grid_t[j][k], grid_t[j][k+1], grid_t[j+1][k+1], grid_t[j+1][k]
                vf = (a, b, c, d) if side_x > 0 else (d, c, b, a)
                uf = ((u0, v0), (u1, v0), (u1, v1), (u0, v1)) if side_x > 0 else ((u0, v1), (u1, v1), (u1, v0), (u0, v0))
                f = bm.faces.new(vf)
                f.material_index = 0
                for lp, uv in zip(f.loops, uf):
                    lp[uv_layer].uv = uv
                ab, bb, cb, db = grid_b[j][k], grid_b[j][k+1], grid_b[j+1][k+1], grid_b[j+1][k]
                fb = bm.faces.new((db, cb, bb, ab) if side_x > 0 else (ab, bb, cb, db))
                fb.material_index = 2
        for k in range(6):
            a, b, c, d = grid_t[ny][k], grid_t[ny][k+1], grid_b[ny][k+1], grid_b[ny][k]
            fe = bm.faces.new((a, b, c, d) if side_x < 0 else (d, c, b, a))
            fe.material_index = 1

    # Raised main ridge beam (mune) with ornate upturned ends (shachihoko flair)
    ridge_hw = hw * ridge_ratio + 0.22
    ridge_r = max(0.09, height * 0.075)
    r_segs = 10
    prev_ring = None
    for s in range(r_segs + 1):
        u = -1.0 + 2.0 * (s / r_segs)
        rx = u * ridge_hw
        rz = height + ridge_r * 0.65 + (abs(u) ** 3.0) * eave_lift * 0.58
        ring = []
        for a_i in range(6):
            ang = a_i * math.tau / 6.0
            ring.append(bm.verts.new(Vector((rx, math.cos(ang) * ridge_r, rz + math.sin(ang) * ridge_r * 1.2))))
        if prev_ring is not None:
            for a_i in range(6):
                ni = (a_i + 1) % 6
                f = bm.faces.new((prev_ring[a_i], prev_ring[ni], ring[ni], ring[a_i]))
                f.material_index = 1
        prev_ring = ring

    # Raised kawara tile ribs running down front & back slopes
    if rib_count > 0:
        rib_r = max(0.028, width * 0.0085)
        for side_y in (1.0, -1.0):
            for r_i in range(rib_count):
                u = -0.92 + 1.84 * (r_i / max(1, rib_count - 1))
                prev_pts = None
                for j in range(6):
                    v = j / 5.0
                    p = roof_pt(u, v, side_y) + Vector((0, 0, rib_r * 0.45))
                    ring = [
                        bm.verts.new(p + Vector((-rib_r, 0, 0))),
                        bm.verts.new(p + Vector((0, 0, rib_r * 1.35))),
                        bm.verts.new(p + Vector((rib_r, 0, 0))),
                    ]
                    if prev_pts is not None:
                        for k in range(2):
                            f = bm.faces.new((prev_pts[k], prev_pts[k+1], ring[k+1], ring[k]) if side_y > 0 else (ring[k], ring[k+1], prev_pts[k+1], prev_pts[k]))
                            f.material_index = 0
                    prev_pts = ring

    mats = [
        roof_mat or make_mat("RoofDarkIndigo", (0.04, 0.09, 0.24), roughness=0.34, coat=0.35),
        trim_mat or make_mat("RoofGoldTrim", (0.88, 0.68, 0.22), metallic=0.88, roughness=0.25),
        under_mat or make_mat("RoofTimberUnder", (0.26, 0.14, 0.08), roughness=0.72),
    ]
    return add_obj_from_bmesh(name, bm, mat=mats, smooth=True)

def join_all_meshes(merged_name="MergedAsset"):
    """Join all MESH objects in the scene into a single multi-material mesh to cut draw calls dramatically."""
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if len(meshes) <= 1:
        return
    bpy.ops.object.select_all(action='DESELECT')
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    bpy.context.active_object.name = merged_name

def export_glb(filepath, join_name=None):
    if join_name:
        join_all_meshes(join_name)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format='GLB',
        use_selection=False,
        export_apply=True,
        export_materials='EXPORT',
        export_normals=True,
        export_texcoords=True,
        export_yup=True,
    )
    print(f"[GLB EXPORTED] {filepath}")
