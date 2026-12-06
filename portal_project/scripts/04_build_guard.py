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


def add_cylinder(bm, mat_slots, center, r1, r2, depth, segments, mat_name, rot_euler=None):
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segments, radius1=r1, radius2=r2, depth=depth
    )
    verts = ret["verts"]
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


def add_sphere(bm, mat_slots, center, radius, scale_vec, mat_name, subdiv=2):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    verts = ret["verts"]
    bmesh.ops.scale(bm, verts=verts, vec=scale_vec)
    bmesh.ops.translate(bm, verts=verts, vec=center)
    if mat_name not in mat_slots:
        mat_slots[mat_name] = len(mat_slots)
    m_idx = mat_slots[mat_name]
    vset = set(verts)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = m_idx
    return verts


def finalize_segment(name, bm, mat_slots, col, arm_obj, bone_name, smooth=True):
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
    col.objects.link(obj)

    bpy.context.view_layer.update()
    bone_data = arm_obj.data.bones[bone_name]
    bone_tail_mat = Matrix.Translation(bone_data.tail_local) @ bone_data.matrix_local.to_3x3().to_4x4()
    obj.parent = arm_obj
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    obj.matrix_parent_inverse = bone_tail_mat.inverted()
    return obj


def build_guard_armature(col, location, rot_z_deg):
    """Bangun 17 tulang satpam dalam posisi T-Pose asli (tangan rentang horizontal ±X)."""
    arm_data = bpy.data.armatures.new("rig satpam")
    arm_data.display_type = "STICK"
    arm_obj = bpy.data.objects.new("rig satpam", arm_data)
    arm_obj.location = location
    arm_obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    col.objects.link(arm_obj)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def make_bone(name, head, tail, parent=None, roll_target=Vector((0.0, -1.0, 0.0))):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent:
            b.parent = eb[parent]
        b.align_roll(roll_target)
        return b

    # Badan & kepala (tinggi total ~1.72m)
    make_bone("akar", (0.0, 0.0, 0.0), (0.0, 0.0, 0.20))
    make_bone("pinggul", (0.0, 0.0, 0.84), (0.0, 0.0, 0.96), parent="akar")
    make_bone("perut", (0.0, 0.0, 0.96), (0.0, 0.0, 1.16), parent="pinggul")
    make_bone("dada", (0.0, 0.0, 1.16), (0.0, 0.0, 1.41), parent="perut")
    make_bone("kepala", (0.0, 0.0, 1.42), (0.0, 0.0, 1.68), parent="dada")

    # Tangan Kiri (+X, T-Pose horizontal lurus!)
    make_bone("lengan atas kiri", (0.18, 0.0, 1.35), (0.43, 0.0, 1.35), parent="dada")
    make_bone("lengan bawah kiri", (0.43, 0.0, 1.35), (0.67, 0.0, 1.35), parent="lengan atas kiri")
    make_bone("tangan kiri", (0.67, 0.0, 1.35), (0.79, 0.0, 1.35), parent="lengan bawah kiri")

    # Tangan Kanan (-X, T-Pose horizontal lurus!)
    make_bone("lengan atas kanan", (-0.18, 0.0, 1.35), (-0.43, 0.0, 1.35), parent="dada")
    make_bone("lengan bawah kanan", (-0.43, 0.0, 1.35), (-0.67, 0.0, 1.35), parent="lengan atas kanan")
    make_bone("tangan kanan", (-0.67, 0.0, 1.35), (-0.79, 0.0, 1.35), parent="lengan bawah kanan")

    # Kaki Kiri (+X)
    make_bone("paha kiri", (0.095, 0.0, 0.84), (0.095, 0.0, 0.46), parent="pinggul")
    make_bone("betis kiri", (0.095, 0.0, 0.46), (0.095, 0.0, 0.09), parent="paha kiri")
    make_bone("kaki kiri", (0.095, 0.0, 0.09), (0.095, -0.14, 0.02), parent="betis kiri", roll_target=Vector((0.0, 0.0, 1.0)))

    # Kaki Kanan (-X)
    make_bone("paha kanan", (-0.095, 0.0, 0.84), (-0.095, 0.0, 0.46), parent="pinggul")
    make_bone("betis kanan", (-0.095, 0.0, 0.46), (-0.095, 0.0, 0.09), parent="paha kanan")
    make_bone("kaki kanan", (-0.095, 0.0, 0.09), (-0.095, -0.14, 0.02), parent="betis kanan", roll_target=Vector((0.0, 0.0, 1.0)))

    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"
    return arm_obj


def build_guard_meshes(col, arm_obj):
    # 1. Kepala + wajah + topi pet + lencana emas
    bm = bmesh.new()
    ms = {}
    add_cylinder(bm, ms, (0.0, 0.0, 1.42), 0.055, 0.06, 0.09, 10, "kulit")
    add_sphere(bm, ms, (0.0, 0.0, 1.54), 0.115, (0.95, 1.0, 1.08), "kulit", subdiv=2)
    add_box(bm, ms, (0.0, -0.115, 1.535), (0.025, 0.035, 0.035), "kulit")
    for sx in (-0.042, 0.042):
        add_sphere(bm, ms, (sx, -0.102, 1.555), 0.014, (1.0, 0.6, 1.1), "kulit sabuk", subdiv=1)
        add_box(bm, ms, (sx, -0.105, 1.580), (0.036, 0.015, 0.012), "kulit sabuk")
    for sx in (-0.11, 0.11):
        add_sphere(bm, ms, (sx, 0.0, 1.54), 0.024, (0.5, 0.8, 1.2), "kulit", subdiv=1)
    add_cylinder(bm, ms, (0.0, 0.01, 1.645), 0.112, 0.128, 0.075, 14, "hijau tua")
    add_cylinder(bm, ms, (0.0, 0.015, 1.695), 0.130, 0.124, 0.045, 14, "hijau tua")
    add_cylinder(
        bm, ms, (0.0, -0.09, 1.615), 0.115, 0.110, 0.018, 12, "kulit sabuk", rot_euler=(math.radians(10.0), 0, 0)
    )
    add_box(bm, ms, (0.0, -0.12, 1.655), (0.038, 0.025, 0.038), "emas")
    finalize_segment("kepala", bm, ms, col, arm_obj, "kepala", smooth=True)

    # 2. Badan atas (kemeja krem, kerah, dasi, saku, lencana, pangkat bahu)
    bm = bmesh.new()
    ms = {}
    add_cylinder(bm, ms, (0.0, 0.0, 1.28), 0.152, 0.162, 0.24, 10, "baju satpam")
    add_sphere(bm, ms, (0.0, 0.0, 1.37), 0.148, (1.05, 0.85, 0.35), "baju satpam", subdiv=1)
    add_cylinder(bm, ms, (0.0, 0.0, 1.40), 0.082, 0.095, 0.045, 10, "baju satpam")
    add_box(bm, ms, (0.0, -0.165, 1.27), (0.042, 0.022, 0.22), "hijau tua")
    for sx in (-0.085, 0.085):
        add_box(bm, ms, (sx, -0.158, 1.29), (0.068, 0.018, 0.072), "baju satpam")
    add_box(bm, ms, (0.085, -0.170, 1.335), (0.032, 0.012, 0.022), "emas")
    for sx in (-0.15, 0.15):
        add_box(bm, ms, (sx, 0.0, 1.405), (0.085, 0.065, 0.022), "hijau tua")
    finalize_segment("badan atas", bm, ms, col, arm_obj, "dada", smooth=True)

    # 3. Badan tengah (perut)
    bm = bmesh.new()
    ms = {}
    add_cylinder(bm, ms, (0.0, 0.0, 1.06), 0.140, 0.155, 0.21, 10, "baju satpam")
    add_box(bm, ms, (0.0, -0.150, 1.08), (0.040, 0.020, 0.17), "hijau tua")
    finalize_segment("badan tengah", bm, ms, col, arm_obj, "perut", smooth=True)

    # 4. Pinggul (sabuk, gesper emas, radio HT)
    bm = bmesh.new()
    ms = {}
    add_cylinder(bm, ms, (0.0, 0.0, 0.90), 0.145, 0.145, 0.13, 10, "hijau tua")
    add_cylinder(bm, ms, (0.0, 0.0, 0.955), 0.152, 0.152, 0.045, 12, "kulit sabuk")
    add_box(bm, ms, (0.0, -0.156, 0.955), (0.055, 0.022, 0.048), "emas")
    add_box(bm, ms, (0.165, -0.02, 0.92), (0.040, 0.055, 0.10), "kulit sabuk")
    add_cylinder(bm, ms, (0.165, -0.02, 1.01), 0.008, 0.005, 0.09, 6, "kulit sabuk")
    finalize_segment("pinggul", bm, ms, col, arm_obj, "pinggul", smooth=True)

    # 5. Tangan Kiri & Kanan dalam T-Pose horizontal (±X di Z = 1.35)
    for sisi, sx in (("kiri", 1.0), ("kanan", -1.0)):
        rot_y = (0.0, math.radians(90.0 * sx), 0.0)
        # Lengan atas (bahu + lengan baju pendek + siku kulit)
        bm = bmesh.new()
        ms = {}
        add_sphere(bm, ms, (sx * 0.19, 0.0, 1.35), 0.054, (1.0, 1.0, 1.0), "baju satpam", subdiv=1)
        add_cylinder(bm, ms, (sx * 0.27, 0.0, 1.35), 0.052, 0.047, 0.15, 10, "baju satpam", rot_euler=rot_y)
        add_cylinder(bm, ms, (sx * 0.385, 0.0, 1.35), 0.043, 0.039, 0.10, 10, "kulit", rot_euler=rot_y)
        finalize_segment(f"lengan atas {sisi}", bm, ms, col, arm_obj, f"lengan atas {sisi}", smooth=True)

        # Lengan bawah (kulit)
        bm = bmesh.new()
        ms = {}
        add_cylinder(bm, ms, (sx * 0.55, 0.0, 1.35), 0.039, 0.033, 0.24, 10, "kulit", rot_euler=rot_y)
        finalize_segment(f"lengan bawah {sisi}", bm, ms, col, arm_obj, f"lengan bawah {sisi}", smooth=True)

        # Telapak tangan
        bm = bmesh.new()
        ms = {}
        add_sphere(bm, ms, (sx * 0.72, 0.0, 1.35), 0.042, (1.25, 0.95, 0.75), "kulit", subdiv=1)
        finalize_segment(f"tangan {sisi}", bm, ms, col, arm_obj, f"tangan {sisi}", smooth=True)

    # 6. Kaki Kiri & Kanan
    for sisi, sx in (("kiri", 1.0), ("kanan", -1.0)):
        bm = bmesh.new()
        ms = {}
        add_cylinder(bm, ms, (sx * 0.095, 0.0, 0.65), 0.068, 0.080, 0.39, 10, "hijau tua")
        finalize_segment(f"paha {sisi}", bm, ms, col, arm_obj, f"paha {sisi}", smooth=True)

        bm = bmesh.new()
        ms = {}
        add_cylinder(bm, ms, (sx * 0.095, 0.0, 0.28), 0.055, 0.066, 0.37, 10, "hijau tua")
        finalize_segment(f"betis {sisi}", bm, ms, col, arm_obj, f"betis {sisi}", smooth=True)

        bm = bmesh.new()
        ms = {}
        add_cylinder(bm, ms, (sx * 0.095, 0.0, 0.08), 0.058, 0.056, 0.12, 10, "kulit sabuk")
        add_box(bm, ms, (sx * 0.095, -0.055, 0.035), (0.105, 0.21, 0.07), "kulit sabuk")
        finalize_segment(f"sepatu {sisi}", bm, ms, col, arm_obj, f"kaki {sisi}", smooth=False)


def build_guard(col_name="satpam", location=(2.48, -0.20, 0.15), rot_z_deg=-90.0, clear_col=True):
    col_satpam = get_or_create_collection(col_name)
    if clear_col:
        clear_collection_objects(col_name)

    arm_obj = build_guard_armature(col_satpam, location=location, rot_z_deg=rot_z_deg)
    build_guard_meshes(col_satpam, arm_obj)
    return arm_obj


def run():
    build_guard(col_name="satpam", location=(2.48, -0.20, 0.15), rot_z_deg=-90.0, clear_col=True)
    print("Satpam T-Pose selesai dibangun.")


if __name__ == "__main__":
    run()
