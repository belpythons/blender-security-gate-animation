import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix, Euler

PROJECT_ROOT = r"d:\gim\blender\portal_project"
BLENDS_DIR = os.path.join(PROJECT_ROOT, "blends")


def get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def clear_collection_objects(col_name):
    col = bpy.data.collections.get(col_name)
    if not col:
        return
    for obj in list(col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def create_empty(name, col, location=(0, 0, 0), parent=None):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.25
    emp.location = location
    col.objects.link(emp)
    if parent is not None:
        emp.parent = parent
    return emp


def add_box(bm, mat_slots, center, size, mat_name, rot_euler=None):
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.scale(bm, verts=verts, vec=size)
    if rot_euler is not None:
        bmesh.ops.rotate(bm, verts=verts, cent=(0, 0, 0), matrix=Euler(rot_euler, "XYZ").to_matrix())
    bmesh.ops.translate(bm, verts=verts, vec=center)

    if mat_name not in mat_slots:
        mat_slots[mat_name] = len(mat_slots)
    m_idx = mat_slots[mat_name]
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = m_idx
    return verts


def add_quad_prism(bm, mat_slots, p_front_bot, p_front_top, p_back_bot, p_back_top, x0, x1, mat_name):
    pts_yz = [p_front_bot, p_back_bot, p_back_top, p_front_top]
    v_l = [bm.verts.new((x0, y, z)) for (y, z) in pts_yz]
    v_r = [bm.verts.new((x1, y, z)) for (y, z) in pts_yz]
    faces = [
        bm.faces.new((v_l[0], v_l[3], v_l[2], v_l[1])),
        bm.faces.new((v_r[0], v_r[1], v_r[2], v_r[3])),
    ]
    for i in range(4):
        ni = (i + 1) % 4
        faces.append(bm.faces.new((v_l[i], v_l[ni], v_r[ni], v_r[i])))

    if mat_name not in mat_slots:
        mat_slots[mat_name] = len(mat_slots)
    m_idx = mat_slots[mat_name]
    for f in faces:
        f.material_index = m_idx


def finalize_obj(name, bm, mat_slots, col, location=(0, 0, 0), parent=None, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    for mat_name, _ in sorted(mat_slots.items(), key=lambda kv: kv[1]):
        mesh.materials.append(bpy.data.materials[mat_name])

    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def build_wheel(name, col, location, parent, flip_x=False):
    bm = bmesh.new()
    mat_slots = {"ban": 0, "velg": 1}

    ret_tire = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.30, radius2=0.30, depth=0.20
    )
    bmesh.ops.rotate(bm, verts=ret_tire["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90.0), 3, "Y"))
    tset = set(ret_tire["verts"])
    for f in bm.faces:
        if all(v in tset for v in f.verts):
            f.material_index = 0

    rim_x = -0.02 if flip_x else 0.02
    ret_rim = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.18, radius2=0.18, depth=0.18
    )
    bmesh.ops.rotate(bm, verts=ret_rim["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90.0), 3, "Y"))
    bmesh.ops.translate(bm, verts=ret_rim["verts"], vec=(rim_x, 0, 0))
    rset = set(ret_rim["verts"])
    for f in bm.faces:
        if all(v in rset for v in f.verts):
            f.material_index = 1

    hub_x = -0.105 if flip_x else 0.105
    ret_hub = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.055, radius2=0.055, depth=0.03
    )
    bmesh.ops.rotate(bm, verts=ret_hub["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90.0), 3, "Y"))
    bmesh.ops.translate(bm, verts=ret_hub["verts"], vec=(hub_x, 0, 0))
    hset = set(ret_hub["verts"])
    for f in bm.faces:
        if all(v in hset for v in f.verts):
            f.material_index = 1

    return finalize_obj(name, bm, mat_slots, col, location=location, parent=parent, smooth=True)


def build_car_body(col, car_root):
    bm = bmesh.new()
    ms = {}

    # Lantai & sill bawah
    add_box(bm, ms, (0.0, 0.0, 0.28), (1.42, 3.88, 0.12), "cat mobil krem")
    add_box(bm, ms, (-0.75, 0.0, 0.31), (0.20, 1.85, 0.16), "cat mobil krem")
    add_box(bm, ms, (0.75, 0.0, 0.30), (0.20, 1.85, 0.14), "cat mobil krem")

    # Kap mesin depan (ruang roda lapang tanpa clipping)
    add_quad_prism(bm, ms, (-1.94, 0.34), (-1.94, 0.68), (-0.55, 0.34), (-0.55, 0.80), -0.64, 0.64, "cat mobil krem")
    add_quad_prism(bm, ms, (-1.94, 0.63), (-1.94, 0.68), (-0.55, 0.63), (-0.55, 0.80), -0.82, 0.82, "cat mobil krem")
    add_box(bm, ms, (0.0, -1.78, 0.46), (1.64, 0.32, 0.32), "cat mobil krem")
    add_box(bm, ms, (0.0, -0.71, 0.50), (1.64, 0.34, 0.38), "cat mobil krem")

    # Bagasi belakang
    add_quad_prism(bm, ms, (0.95, 0.34), (0.95, 0.84), (1.94, 0.34), (1.94, 0.76), -0.64, 0.64, "cat mobil krem")
    add_quad_prism(bm, ms, (0.95, 0.63), (0.95, 0.84), (1.94, 0.63), (1.94, 0.76), -0.82, 0.82, "cat mobil krem")
    add_box(bm, ms, (0.0, 1.78, 0.48), (1.64, 0.32, 0.32), "cat mobil krem")
    add_box(bm, ms, (-0.76, 0.67, 0.58), (0.14, 0.42, 0.48), "cat mobil krem")
    add_box(bm, ms, (0.76, 0.67, 0.58), (0.14, 0.42, 0.48), "cat mobil krem")
    add_box(bm, ms, (-0.77, -0.04, 0.58), (0.12, 1.04, 0.48), "cat mobil krem")

    # Atap & pilar
    add_box(bm, ms, (0.0, 0.25, 1.33), (1.36, 1.18, 0.08), "cat mobil krem")
    for sx in (-0.66, 0.66):
        add_box(bm, ms, (sx, -0.43, 1.06), (0.08, 0.09, 0.62), "cat mobil krem", rot_euler=(math.radians(-30.0), 0, 0))
        add_box(bm, ms, (sx, 0.98, 1.08), (0.09, 0.12, 0.58), "cat mobil krem", rot_euler=(math.radians(32.0), 0, 0))
    for sx in (-0.71, 0.71):
        add_box(bm, ms, (sx, 0.48, 1.06), (0.08, 0.09, 0.52), "cat mobil krem")
    for sx in (-0.68, 0.68):
        add_box(bm, ms, (sx, 0.27, 1.30), (0.08, 1.12, 0.06), "cat mobil krem")

    # Kaca gelap (inset rapi tanpa menyinggung pilar atau atap)
    add_box(bm, ms, (0.0, -0.44, 1.05), (1.18, 0.025, 0.50), "kaca mobil", rot_euler=(math.radians(-30.0), 0, 0))
    add_box(bm, ms, (0.0, 0.99, 1.07), (1.16, 0.025, 0.48), "kaca mobil", rot_euler=(math.radians(32.0), 0, 0))
    add_box(bm, ms, (-0.70, 0.06, 1.03), (0.025, 0.72, 0.36), "kaca mobil")
    add_box(bm, ms, (-0.70, 0.72, 1.03), (0.025, 0.32, 0.34), "kaca mobil")
    add_box(bm, ms, (0.70, 0.72, 1.03), (0.025, 0.32, 0.34), "kaca mobil")

    # Bumper, grille, lampu, spion, gagang
    add_box(bm, ms, (0.0, -1.98, 0.30), (1.68, 0.14, 0.16), "bumper mobil")
    add_box(bm, ms, (0.0, 1.98, 0.32), (1.68, 0.14, 0.16), "bumper mobil")
    add_box(bm, ms, (0.0, -1.96, 0.50), (0.72, 0.06, 0.14), "bumper mobil")
    for sx in (-0.58, 0.58):
        add_box(bm, ms, (sx, -1.95, 0.56), (0.28, 0.06, 0.13), "lampu depan")
        add_box(bm, ms, (sx, 1.95, 0.62), (0.28, 0.06, 0.13), "lampu belakang")
        add_box(bm, ms, (sx * 1.517, -0.60, 0.84), (0.14, 0.09, 0.08), "cat mobil krem")
    add_box(bm, ms, (-0.84, 0.25, 0.72), (0.04, 0.14, 0.04), "bumper mobil")

    # Interior setir kanan Indonesia (tanpa pengemudi)
    add_box(bm, ms, (0.0, -0.45, 0.68), (1.28, 0.26, 0.24), "interior mobil")
    add_box(bm, ms, (-0.34, -0.28, 0.76), (0.06, 0.20, 0.06), "interior mobil", rot_euler=(math.radians(-22.0), 0, 0))
    ret_sw = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.14, radius2=0.14, depth=0.035)
    bmesh.ops.rotate(bm, verts=ret_sw["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(68.0), 3, "X"))
    bmesh.ops.translate(bm, verts=ret_sw["verts"], vec=(-0.34, -0.20, 0.80))
    sw_set = set(ret_sw["verts"])
    m_int = ms["interior mobil"]
    for f in bm.faces:
        if all(v in sw_set for v in f.verts):
            f.material_index = m_int

    for sx in (-0.34, 0.34):
        add_box(bm, ms, (sx, 0.08, 0.45), (0.42, 0.44, 0.14), "interior mobil")
        add_box(bm, ms, (sx, 0.26, 0.74), (0.40, 0.12, 0.48), "interior mobil", rot_euler=(math.radians(10.0), 0, 0))
        add_box(bm, ms, (sx, 0.29, 1.03), (0.20, 0.10, 0.14), "interior mobil")

    add_box(bm, ms, (0.0, 0.72, 0.46), (1.18, 0.42, 0.16), "interior mobil")
    add_box(bm, ms, (0.0, 0.88, 0.74), (1.16, 0.14, 0.46), "interior mobil", rot_euler=(math.radians(12.0), 0, 0))

    return finalize_obj("bodi mobil", bm, ms, col, location=(0, 0, 0), parent=car_root, smooth=False)


def build_car_door_right(col, car_root):
    """Engsel pilar-A di (+0.78, -0.54, 0.58). Rotasi lokal Z = -55 deg membuka keluar ke +X."""
    bm = bmesh.new()
    ms = {}

    add_box(bm, ms, (-0.01, 0.485, 0.0), (0.10, 0.97, 0.46), "cat mobil krem")
    add_box(bm, ms, (-0.055, 0.485, 0.0), (0.025, 0.88, 0.38), "interior mobil")
    add_box(bm, ms, (0.055, 0.80, 0.14), (0.04, 0.14, 0.04), "bumper mobil")

    # Rangka kaca atas pintu
    add_box(bm, ms, (-0.04, 0.11, 0.44), (0.05, 0.06, 0.50), "cat mobil krem", rot_euler=(math.radians(-28.0), 0, 0))
    add_box(bm, ms, (-0.04, 0.94, 0.44), (0.05, 0.06, 0.48), "cat mobil krem")
    add_box(bm, ms, (-0.06, 0.59, 0.67), (0.05, 0.76, 0.05), "cat mobil krem")

    # Kaca pintu inset bersih tanpa menabrak rangka (bebas shimmer!)
    add_box(bm, ms, (-0.04, 0.56, 0.43), (0.020, 0.66, 0.38), "kaca mobil")

    return finalize_obj("pintu kanan", bm, ms, col, location=(0.78, -0.54, 0.58), parent=car_root, smooth=False)


def build_car(col_name="mobil", location=(0.0, 3.8, 0.0), clear_col=True):
    col_mobil = get_or_create_collection(col_name)
    if clear_col:
        clear_collection_objects(col_name)

    car_root = create_empty("mobil", col_mobil, location=location)
    build_car_body(col_mobil, car_root)
    build_car_door_right(col_mobil, car_root)

    steer_fl = create_empty("setir kiri", col_mobil, location=(-0.78, -1.25, 0.30), parent=car_root)
    steer_fr = create_empty("setir kanan", col_mobil, location=(0.78, -1.25, 0.30), parent=car_root)
    build_wheel("roda depan kiri", col_mobil, (0, 0, 0), steer_fl, flip_x=True)
    build_wheel("roda depan kanan", col_mobil, (0, 0, 0), steer_fr, flip_x=False)
    build_wheel("roda belakang kiri", col_mobil, (-0.78, 1.25, 0.30), car_root, flip_x=True)
    build_wheel("roda belakang kanan", col_mobil, (0.78, 1.25, 0.30), car_root, flip_x=False)
    return car_root


def run():
    build_car(col_name="mobil", location=(0.0, 3.8, 0.0), clear_col=True)
    print("Mobil selesai dibangun.")


if __name__ == "__main__":
    run()
