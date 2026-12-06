import bpy
import math
import os
import sys
from mathutils import Vector

SCRIPTS_DIR = r"d:\gim\blender\portal_project\scripts"
PROJECT_ROOT = r"d:\gim\blender\portal_project"
BLENDS_DIR = os.path.join(PROJECT_ROOT, "blends")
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


def set_bone_rot(arm, bone_name, frame, rot_deg):
    pb = arm.pose.bones[bone_name]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)


def pose_berdiri(arm, frame):
    """Pose berdiri santai dari rest T-Pose: turunkan kedua lengan ke samping badan."""
    set_bone_rot(arm, "perut", frame, (0, 0, 0))
    set_bone_rot(arm, "dada", frame, (0, 0, 0))
    set_bone_rot(arm, "kepala", frame, (0, 0, 0))
    # Tangan kiri (+X) turun -80 deg, tangan kanan (-X) turun +80 deg
    set_bone_rot(arm, "lengan atas kiri", frame, (4, 0, -80))
    set_bone_rot(arm, "lengan bawah kiri", frame, (6, 0, 0))
    set_bone_rot(arm, "lengan atas kanan", frame, (4, 0, 80))
    set_bone_rot(arm, "lengan bawah kanan", frame, (6, 0, 0))
    for b in ("paha kiri", "betis kiri", "paha kanan", "betis kanan"):
        set_bone_rot(arm, b, frame, (0, 0, 0))


def pose_hormat(arm, frame):
    """Gerakan hormat sederhana: angkat lengan kanan ke depan lalu tekuk siku ke pelipis topi."""
    set_bone_rot(arm, "perut", frame, (0, 0, 0))
    set_bone_rot(arm, "dada", frame, (0, 0, 0))
    set_bone_rot(arm, "kepala", frame, (0, 0, 0))
    set_bone_rot(arm, "lengan atas kiri", frame, (4, 0, -80))
    set_bone_rot(arm, "lengan bawah kiri", frame, (6, 0, 0))
    # T-Pose kanan (-X): rot_x = +78 (ayun ke depan), rot_z = -15 (angkat), siku rot_z = -125 (tekuk ke pelipis topi)
    set_bone_rot(arm, "lengan atas kanan", frame, (78, -10, -15))
    set_bone_rot(arm, "lengan bawah kanan", frame, (15, 0, -125))


def jalan_sederhana(arm, f_start, f_end, jeda=10):
    """Animasi jalan simpel: hanya ayunan kaki & tangan bergantian tanpa bounce/twist rumit."""
    pose_berdiri(arm, f_start)
    f = f_start + jeda // 2
    step = 0
    while f < f_end - 3:
        s = 1.0 if (step % 2 == 0) else -1.0
        set_bone_rot(arm, "paha kiri", f, (s * 22, 0, 0))
        set_bone_rot(arm, "betis kiri", f, (-14 if s > 0 else -4, 0, 0))
        set_bone_rot(arm, "paha kanan", f, (-s * 22, 0, 0))
        set_bone_rot(arm, "betis kanan", f, (-14 if s < 0 else -4, 0, 0))
        # Ayunan lengan simpel
        set_bone_rot(arm, "lengan atas kiri", f, (-s * 16, 0, -80))
        set_bone_rot(arm, "lengan atas kanan", f, (s * 16, 0, 80))
        f += jeda
        step += 1
    pose_berdiri(arm, f_end)


def animate_mobil_sederhana():
    mobil = bpy.data.objects["mobil"]
    pintu = bpy.data.objects["pintu kanan"]
    setir_l = bpy.data.objects["setir kiri"]
    setir_r = bpy.data.objects["setir kanan"]
    roda = [
        bpy.data.objects[n]
        for n in ("roda depan kiri", "roda depan kanan", "roda belakang kiri", "roda belakang kanan")
    ]
    for o in [mobil, pintu, setir_l, setir_r] + roda:
        o.rotation_mode = "XYZ"

    # 1. Mobil maju lurus & berhenti di STOP (F1 -> F72) — keyframe simpel!
    mobil.location = (0.0, 18.0, 0.0)
    mobil.rotation_euler = (0.0, 0.0, 0.0)
    mobil.keyframe_insert("location", frame=1)
    mobil.keyframe_insert("rotation_euler", frame=1)

    mobil.location = (0.0, 3.8, 0.0)
    mobil.keyframe_insert("location", frame=72)
    mobil.keyframe_insert("location", frame=276)
    mobil.keyframe_insert("rotation_euler", frame=72)
    mobil.keyframe_insert("rotation_euler", frame=276)

    # Putaran roda sederhana sesuai jarak (14.2m / 0.30m = 47.3 rad)
    for r in roda:
        r.rotation_euler = (0.0, 0.0, 0.0)
        r.keyframe_insert("rotation_euler", frame=1)
        r.rotation_euler = (47.3, 0.0, 0.0)
        r.keyframe_insert("rotation_euler", frame=72)
        r.keyframe_insert("rotation_euler", frame=276)

    # 2. Pintu buka-tutup sederhana (F156 -> F216)
    for f, deg in ((1, 0.0), (156, 0.0), (176, -55.0), (196, -55.0), (216, 0.0), (384, 0.0)):
        pintu.rotation_euler = (0.0, 0.0, math.radians(deg))
        pintu.keyframe_insert("rotation_euler", frame=f)

    # 3. Mobil jalan melewati portal lalu belok kanan keluar frame pakai sedikit keyframe rapi
    jalur_keluar = [
        (324, (0.0, -3.5, 0.0), 0.0, 71.6),
        (340, (1.6, -6.6, 0.0), 34.0, 83.2),
        (356, (5.5, -8.8, 0.0), 66.0, 98.1),
        (370, (11.0, -10.0, 0.0), 80.0, 116.8),
        (384, (16.5, -10.5, 0.0), 86.0, 135.2),
    ]
    for f, loc, yaw_deg, wheel_rad in jalur_keluar:
        mobil.location = loc
        mobil.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
        mobil.keyframe_insert("location", frame=f)
        mobil.keyframe_insert("rotation_euler", frame=f)
        for r in roda:
            r.rotation_euler = (wheel_rad, 0.0, 0.0)
            r.keyframe_insert("rotation_euler", frame=f)

    # Belok roda depan sederhana
    for f, deg in ((1, 0.0), (318, 0.0), (332, 22.0), (360, 16.0), (384, 4.0)):
        rad = math.radians(deg)
        setir_l.rotation_euler = (0.0, 0.0, rad)
        setir_r.rotation_euler = (0.0, 0.0, rad)
        setir_l.keyframe_insert("rotation_euler", frame=f)
        setir_r.keyframe_insert("rotation_euler", frame=f)


def animate_palang_sederhana():
    palang = bpy.data.objects["palang"]
    palang.rotation_mode = "XYZ"

    # Palang naik 0 -> 80 deg di F240..F264, turun kembali di F360..F384
    for f, deg in ((1, 0.0), (240, 0.0), (264, 80.0), (360, 80.0), (384, 0.0)):
        palang.rotation_euler = (0.0, math.radians(deg), 0.0)
        palang.keyframe_insert("rotation_euler", frame=f)

    # Lampu status berubah Merah -> Hijau di F240
    mat = bpy.data.materials["lampu status"]
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    merah = (0.799, 0.021, 0.021, 1.0)
    hijau = (0.017, 0.799, 0.084, 1.0)

    for sock in ("Base Color", "Emission"):
        bsdf.inputs[sock].default_value = merah
        bsdf.inputs[sock].keyframe_insert("default_value", frame=1)
        bsdf.inputs[sock].keyframe_insert("default_value", frame=239)
        bsdf.inputs[sock].default_value = hijau
        bsdf.inputs[sock].keyframe_insert("default_value", frame=240)
        bsdf.inputs[sock].keyframe_insert("default_value", frame=384)

    for fc in mat.node_tree.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


def animate_satpam_sederhana():
    arm = bpy.data.objects["rig satpam"]
    arm.rotation_mode = "XYZ"

    # Jalur posisi sederhana satpam (aman dari boks palang & bukaan pintu mobil)
    titik = [
        (1, (2.48, -0.20, 0.15), -90.0),
        (72, (2.48, -0.20, 0.15), -90.0),
        (84, (1.65, 0.10, 0.00), -145.0),
        (108, (1.45, 3.65, 0.00), -170.0),
        (112, (1.45, 3.65, 0.00), -90.0),
        (156, (1.45, 3.65, 0.00), -90.0),
        (174, (1.62, 4.32, 0.00), -65.0),
        (196, (1.62, 4.32, 0.00), -65.0),
        (214, (1.48, 3.85, 0.00), -90.0),
        (218, (1.48, 3.85, 0.00), 15.0),
        (238, (1.72, 0.85, 0.00), 145.0),
        (244, (1.72, 0.85, 0.00), 145.0),
        (252, (1.68, 0.02, 0.00), -165.0),
        (260, (2.38, -0.15, 0.15), -110.0),
        (384, (2.38, -0.15, 0.15), -110.0),
    ]
    for f, loc, yaw in titik:
        arm.location = loc
        arm.rotation_euler = (0.0, 0.0, math.radians(yaw))
        arm.keyframe_insert("location", frame=f)
        arm.keyframe_insert("rotation_euler", frame=f)

    # 1. Berdiri siap (F1..F72)
    pose_berdiri(arm, 1)
    pose_berdiri(arm, 72)

    # 2. Jalan ke mobil (F73..F110)
    jalan_sederhana(arm, 73, 110, jeda=12)

    # 3. Hormat sederhana (F112..F144)
    pose_berdiri(arm, 112)
    pose_hormat(arm, 122)
    pose_hormat(arm, 142)
    pose_berdiri(arm, 150)

    # 4. Buka pintu & cek kabin sederhana (F156..F216)
    set_bone_rot(arm, "lengan atas kanan", 158, (55, 0, 50))
    set_bone_rot(arm, "lengan bawah kanan", 158, (18, 0, 0))
    set_bone_rot(arm, "lengan atas kanan", 176, (48, 0, 55))
    # Menunduk sedikit melihat isi mobil
    set_bone_rot(arm, "dada", 184, (16, 0, 0))
    set_bone_rot(arm, "kepala", 184, (12, 0, 0))
    set_bone_rot(arm, "dada", 194, (16, 0, 0))
    set_bone_rot(arm, "kepala", 194, (12, 0, 0))
    set_bone_rot(arm, "dada", 206, (0, 0, 0))
    set_bone_rot(arm, "kepala", 206, (0, 0, 0))
    pose_berdiri(arm, 216)

    # 5. Jalan ke boks palang (F218..F238) & pencet tombol (F240)
    jalan_sederhana(arm, 218, 238, jeda=10)
    set_bone_rot(arm, "lengan atas kanan", 240, (62, 0, 48))
    set_bone_rot(arm, "lengan bawah kanan", 240, (12, 0, 0))
    pose_berdiri(arm, 245)

    # 6. Balik ke samping pos (F245..F260), lambaikan tangan silakan lewat & hormat akhir
    jalan_sederhana(arm, 245, 260, jeda=10)
    # Persilakan lewat (angkat tangan kiri)
    set_bone_rot(arm, "lengan atas kiri", 264, (45, 0, -40))
    set_bone_rot(arm, "lengan bawah kiri", 264, (20, 0, 0))
    # Hormat akhir saat mobil lewat
    pose_hormat(arm, 272)
    pose_hormat(arm, 355)
    pose_berdiri(arm, 374)
    pose_berdiri(arm, 384)


def setup_6_kamera_statis():
    """6 kamera statis (tanpa tracking gerak advanced) diikat ke Timeline Markers."""
    scene = bpy.context.scene
    scene.timeline_markers.clear()
    col_cam = bpy.data.collections.get("kamera")
    if col_cam is None:
        col_cam = bpy.data.collections.new("kamera")
        scene.collection.children.link(col_cam)
    for o in list(col_cam.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    daftar_kamera = [
        ("kamera 1", 1, (-1.2, -6.6, 1.85), (0.6, 3.8, 1.05), 36.0),
        ("kamera 2", 73, (-0.3, -2.4, 1.65), (1.35, 2.35, 1.05), 35.0),
        ("kamera 3", 145, (3.35, 3.65, 1.65), (0.85, 3.95, 0.98), 44.0),
        ("kamera 4", 217, (-1.6, -2.9, 1.52), (1.85, 0.70, 1.05), 38.0),
        ("kamera 5", 277, (-3.6, -4.8, 2.05), (1.2, 1.0, 1.00), 34.0),
        # Kamera 6 statis wide shot menampilkan belokan keluar & mobil hilang ke kanan frame
        ("kamera 6", 325, (-5.4, -12.2, 2.65), (3.4, -4.8, 0.90), 32.0),
    ]

    for nama, frame, loc, target, lens in daftar_kamera:
        cam_data = bpy.data.cameras.new(nama)
        cam_data.lens = lens
        cam_data.clip_start = 0.1
        cam_data.clip_end = 250.0
        cam_obj = bpy.data.objects.new(nama, cam_data)
        cam_obj.location = loc
        cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        col_cam.objects.link(cam_obj)

        marker = scene.timeline_markers.new(f"f{frame} {nama}", frame=frame)
        marker.camera = cam_obj
        if frame == 1:
            scene.camera = cam_obj


def run():
    s01.setup_base(["jalan", "pos & palang", "mobil", "satpam", "dekorasi", "kamera", "lampu"])
    s02.build_full_environment()
    s03.build_car(col_name="mobil", location=(0.0, 3.8, 0.0), clear_col=True)
    s04.build_guard(col_name="satpam", location=(2.48, -0.20, 0.15), rot_z_deg=-90.0, clear_col=True)

    animate_mobil_sederhana()
    animate_palang_sederhana()
    animate_satpam_sederhana()
    setup_6_kamera_statis()

    scene = bpy.context.scene
    scene.frame_current = 1
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.ffmpeg.gopsize = 12
    scene.render.ffmpeg.use_max_b_frames = True
    scene.render.ffmpeg.max_b_frames = 0
    scene.render.filepath = os.path.join(PROJECT_ROOT, "render", "portal_visual_only.mp4")

    os.makedirs(BLENDS_DIR, exist_ok=True)
    out_path = os.path.join(BLENDS_DIR, "animasi_portal.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    bak = out_path + "1"
    if os.path.exists(bak):
        try:
            os.remove(bak)
        except Exception:
            pass
    print(f"Animasi master selesai. Disimpan ke {out_path}")


if __name__ == "__main__":
    run()
