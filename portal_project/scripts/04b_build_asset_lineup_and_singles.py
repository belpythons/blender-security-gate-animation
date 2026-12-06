import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

SCRIPTS_DIR = r"d:\gim\blender\portal_project\scripts"
BLENDS_DIR = r"d:\gim\blender\portal_project\blends"
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import importlib
s01 = importlib.import_module("01_setup_materials_lighting")
s02 = importlib.import_module("02_build_environment")
s03 = importlib.import_module("03_build_car")
s04 = importlib.import_module("04_build_guard")
importlib.reload(s01)
importlib.reload(s02)
importlib.reload(s03)
importlib.reload(s04)


def add_showcase_camera(col_cam, loc, target, lens=40.0, name="kamera utama"):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = loc
    cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    col_cam.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj
    return cam_obj


def add_studio_floor(col, size=24.0, cx=0.0):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(cx, 0.0, -0.005))
    mesh = bpy.data.meshes.new("lantai")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(bpy.data.materials["lantai studio"])
    obj = bpy.data.objects.new("lantai", mesh)
    col.objects.link(obj)
    return obj


def save_clean_blend(filename):
    os.makedirs(BLENDS_DIR, exist_ok=True)
    path = os.path.join(BLENDS_DIR, filename)
    bpy.ops.wm.save_as_mainfile(filepath=path, copy=False)
    # Hapus file backup .blend1 jika terbentuk
    bak = path + "1"
    if os.path.exists(bak):
        try:
            os.remove(bak)
        except Exception:
            pass
    print(f"Tersimpan: {path}")


def build_single_satpam_tpose():
    cols = s01.setup_base(["satpam", "lantai & lampu", "kamera"])
    s01.setup_world_and_lights(cols["lantai & lampu"])
    add_studio_floor(cols["lantai & lampu"], size=6.0, cx=0.0)
    s04.build_guard(col_name="satpam", location=(0.0, 0.0, 0.0), rot_z_deg=0.0, clear_col=True)
    add_showcase_camera(cols["kamera"], (0.0, -3.6, 1.05), (0.0, 0.0, 0.88), lens=42.0, name="kamera satpam")
    save_clean_blend("satpam_tpose.blend")


def build_single_mobil():
    cols = s01.setup_base(["mobil", "lantai & lampu", "kamera"])
    s01.setup_world_and_lights(cols["lantai & lampu"])
    add_studio_floor(cols["lantai & lampu"], size=8.0, cx=0.0)
    s03.build_car(col_name="mobil", location=(0.0, 0.0, 0.0), clear_col=True)
    add_showcase_camera(cols["kamera"], (3.8, -4.6, 1.9), (0.0, 0.0, 0.65), lens=42.0)
    save_clean_blend("mobil.blend")


def build_single_pos_portal():
    cols = s01.setup_base(["jalan", "pos & palang", "dekorasi", "kamera", "lampu"])
    s02.build_full_environment()
    add_showcase_camera(cols["kamera"], (-2.2, -8.5, 2.6), (1.0, 1.2, 1.1), lens=35.0)
    save_clean_blend("pos_portal.blend")


def build_aset_model_berjajar():
    """Satu file showcase berisi semua model berjajar rapi dari kiri ke kanan (Satpam T-Pose di ujung kiri)."""
    cols = s01.setup_base([
        "satpam t-pose",
        "mobil",
        "palang",
        "pos jaga",
        "dekorasi",
        "lantai & lampu",
        "kamera",
    ])
    s01.setup_world_and_lights(cols["lantai & lampu"])
    add_studio_floor(cols["lantai & lampu"], size=28.0, cx=2.0)

    # 1. Satpam (T-Pose menghadap -Y) di X = -6.8
    s04.build_guard(col_name="satpam t-pose", location=(-6.8, 0.0, 0.0), rot_z_deg=0.0, clear_col=True)

    # 2. Mobil Sedan Krem di X = -3.8
    s03.build_car(col_name="mobil", location=(-3.8, 0.0, 0.0), clear_col=True)

    # 3. Palang Portal lengkap di X = +0.5 (tiang kiri -1.1, boks kanan +2.0, batang 3.2m)
    s02.build_barrier_portal(
        cols["palang"],
        box_loc=(2.0, 0.0, 0.0),
        post_loc=(-1.1, 0.0, 0.0),
        arm_len=3.20,
    )

    # 4. Pos Jaga di X = +4.4
    s02.build_guard_booth(cols["pos jaga"], origin=(4.4, 0.0, 0.0))

    # 5. Properti Dekorasi (Pagar, Pohon, Semak, Marka STOP) berjajar di kanan
    s02.build_fence_unit(cols["dekorasi"], "pagar", length=2.4, location=(7.4, 0.0, 0.0))
    s02.build_tree_unit(cols["dekorasi"], "pohon", location=(10.2, 0.0, 0.0), foliage_mat="daun terang")

    bm_s = bmesh.new()
    ms_s = {}
    for ox, r, mat in ((0.0, 0.50, "daun terang"), (0.65, 0.42, "daun gelap")):
        ret = bmesh.ops.create_icosphere(bm_s, subdivisions=1, radius=r)
        bmesh.ops.scale(bm_s, verts=ret["verts"], vec=(1.15, 1.1, 0.82))
        bmesh.ops.translate(bm_s, verts=ret["verts"], vec=(ox, 0.0, r * 0.65))
        m_idx = s02.get_mat_slot(ms_s, mat)
        vset = set(ret["verts"])
        for f in bm_s.faces:
            if all(v in vset for v in f.verts):
                f.material_index = m_idx
    s02.finalize_obj("semak", bm_s, ms_s, cols["dekorasi"], location=(11.8, 0.0, 0.0))

    # Marka STOP di atas potongan aspal kecil supaya tulisan putihnya terlihat jelas
    bm_a = bmesh.new()
    ms_a = {}
    s02.add_box(bm_a, ms_a, (0.0, 0.0, 0.005), (3.0, 1.4, 0.01), "aspal")
    s02.finalize_obj("potongan aspal", bm_a, ms_a, cols["dekorasi"], location=(0.45, -1.65, 0.0))

    bm_m = bmesh.new()
    ms_m = {}
    v1 = bm_m.verts.new((-1.3, -0.55, 0.0))
    v2 = bm_m.verts.new((1.3, -0.55, 0.0))
    v3 = bm_m.verts.new((1.3, 0.55, 0.0))
    v4 = bm_m.verts.new((-1.3, 0.55, 0.0))
    f = bm_m.faces.new((v1, v2, v3, v4))
    uv_layer = bm_m.loops.layers.uv.new("UVMap")
    for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        loop[uv_layer].uv = uv
    f.material_index = s02.get_mat_slot(ms_m, "marka stop")
    s02.finalize_obj("tulisan stop", bm_m, ms_m, cols["dekorasi"], location=(0.45, -1.65, 0.014))

    add_showcase_camera(cols["kamera"], (2.5, -24.5, 4.3), (2.5, 0.0, 1.15), lens=30.0, name="kamera utama")
    save_clean_blend("aset_model.blend")


def run():
    build_single_satpam_tpose()
    build_single_mobil()
    build_single_pos_portal()
    build_aset_model_berjajar()
    print("Semua file .blend model satuan & berjajar selesai dibuat!")


if __name__ == "__main__":
    run()
