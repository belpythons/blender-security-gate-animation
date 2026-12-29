"""Assemble Scene_Master_VSE, pack & save .blend, and render 11 preview PNGs to previews/."""
import os
import bpy


ROOT_DIR = r"d:\gim\blender\final-blender-uas"
PREVIEWS_DIR = os.path.join(ROOT_DIR, "previews")
AUDIO_DIR = os.path.join(ROOT_DIR, "assets", "audio")


def assemble_vse() -> dict[str, tuple[int, int]]:
    vse = bpy.data.scenes.get("Scene_Master_VSE") or bpy.data.scenes.new("Scene_Master_VSE")
    if bpy.context.window:
        bpy.context.window.scene = vse
    vse.render.resolution_x = 1920
    vse.render.resolution_y = 1080
    vse.render.resolution_percentage = 100
    vse.render.fps = 24
    vse.render.use_sequencer = True

    if vse.sequence_editor is None:
        vse.sequence_editor_create()
    seq = vse.sequence_editor
    strips = seq.strips if hasattr(seq, "strips") else seq.sequences
    strips_all = seq.strips_all if hasattr(seq, "strips_all") else seq.sequences_all
    for s in list(strips_all):
        strips.remove(s)

    intro_path = os.path.join(ROOT_DIR, "Intro STITEK.mp4")
    outro_path = os.path.join(ROOT_DIR, "Outro STITEK.mp4")
    bgm_path = os.path.join(ROOT_DIR, "Coffee_on_the_Balcony.mp3")

    # 1. Intro STITEK.mp4 (video + audio) at Frame 1
    intro_vid = strips.new_movie("Intro_Video", intro_path, channel=2, frame_start=1)
    intro_aud = strips.new_sound("Intro_Audio", intro_path, channel=1, frame_start=1)
    intro_end = intro_vid.frame_final_end

    # 2. Scene_3D (340 frames) starting right after Intro
    s3d_start = intro_end
    s3d_strip = strips.new_scene("Scene_3D_Strip", bpy.data.scenes["Scene_3D"], channel=2, frame_start=s3d_start)
    s3d_end = s3d_strip.frame_final_end

    # Procedural SFX synced to Shot 1-6 inside Scene_3D
    sfx_events = [
        ("SFX_Ambience", "ambience_afternoon.wav", 3, s3d_start, 0.45),
        ("SFX_Car_Arrive", "car_arrive_brake.wav", 4, s3d_start, 0.85),
        ("SFX_Door_Open", "car_door_open.wav", 5, s3d_start + 64, 0.80),
        ("SFX_Door_Close", "car_door_close.wav", 5, s3d_start + 108, 0.80),
        ("SFX_Barrier", "barrier_beep_motor.wav", 6, s3d_start + 125, 0.90),
        ("SFX_Car_Depart", "car_depart.wav", 4, s3d_start + 224, 0.85),
    ]
    for name, fname, ch, fstart, vol in sfx_events:
        fpath = os.path.join(AUDIO_DIR, fname)
        if os.path.exists(fpath):
            st = strips.new_sound(name, fpath, channel=ch, frame_start=fstart)
            st.volume = vol

    # 3. Scene_Credits (240 frames) right after Scene_3D
    cred_start = s3d_end
    cred_strip = strips.new_scene("Scene_Credits_Strip", bpy.data.scenes["Scene_Credits"], channel=2, frame_start=cred_start)
    cred_end = cred_strip.frame_final_end

    # Soft BGM Coffee_on_the_Balcony.mp3 spanning Scene_3D + Scene_Credits with fade
    if os.path.exists(bgm_path):
        bgm = strips.new_sound("BGM_Coffee", bgm_path, channel=7, frame_start=s3d_start)
        bgm.frame_final_end = cred_end
        bgm.volume = 0.0
        bgm.keyframe_insert("volume", frame=s3d_start)
        bgm.volume = 0.22
        bgm.keyframe_insert("volume", frame=s3d_start + 24)
        bgm.keyframe_insert("volume", frame=cred_end - 24)
        bgm.volume = 0.0
        bgm.keyframe_insert("volume", frame=cred_end)

    # 4. Hard Cut to Outro STITEK.mp4 right after Scene_Credits
    outro_start = cred_end
    outro_vid = strips.new_movie("Outro_Video", outro_path, channel=2, frame_start=outro_start)
    outro_aud = strips.new_sound("Outro_Audio", outro_path, channel=1, frame_start=outro_start)
    vse.frame_start = 1
    vse.frame_end = outro_vid.frame_final_end - 1

    ranges = {
        "Intro": (1, intro_end - 1),
        "Scene_3D": (s3d_start, s3d_end - 1),
        "Scene_Credits": (cred_start, cred_end - 1),
        "Outro": (outro_start, vse.frame_end),
    }
    print("VSE Timeline Ranges:", ranges)
    return ranges


def render_preview(scene: bpy.types.Scene, out_path: str, frame: int | None = None,
                   cam_obj: bpy.types.Object | None = None, samples: int = 32) -> None:
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_sequencer = False
    if hasattr(scene, "cycles"):
        scene.cycles.samples = samples
    if frame is not None:
        scene.frame_set(frame)
    if cam_obj is not None:
        scene.camera = cam_obj
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True, scene=scene.name)


def make_temp_cam(scene: bpy.types.Scene, name: str, loc, target, lens: float = 45.0) -> bpy.types.Object:
    from mathutils import Vector
    cd = bpy.data.cameras.new(name + "_Data")
    cd.lens = lens
    co = bpy.data.objects.new(name, cd)
    co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    return co


def main() -> None:
    os.makedirs(PREVIEWS_DIR, exist_ok=True)
    assemble_vse()

    # Pack resources and save .blend
    bpy.ops.file.pack_all()
    blend_path = os.path.join(ROOT_DIR, "Portal_Gate_Animation_Project.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("Saved:", blend_path)

    s3d = bpy.data.scenes["Scene_3D"]
    if bpy.context.window:
        bpy.context.window.scene = s3d

    # Temporary preview cameras for 01-04
    c_satpam = make_temp_cam(s3d, "_Prev_Satpam", (-0.3, -1.2, 1.30), (2.1, -0.8, 1.05), 45.0)
    c_mobil = make_temp_cam(s3d, "_Prev_Mobil", (-2.6, 2.2, 1.45), (0.0, -2.25, 0.70), 42.0)
    c_palang = make_temp_cam(s3d, "_Prev_Palang", (5.2, -4.8, 2.0), (2.3, 0.2, 1.15), 35.0)
    c_env = make_temp_cam(s3d, "_Prev_Env", (-6.0, -12.0, 5.5), (2.5, 2.0, 1.0), 28.0)

    # Stash timeline marker camera bindings so 01-04 temp cameras are not overridden on frame_set/render
    stashed_markers = [(m, m.camera) for m in s3d.timeline_markers]
    for m, _ in stashed_markers:
        m.camera = None

    # 01: Satpam at frame 185 (Salute)
    render_preview(s3d, os.path.join(PREVIEWS_DIR, "01_obj_satpam.png"), frame=185, cam_obj=c_satpam, samples=12)
    # 02: Mobil at frame 55 (3/4 front view)
    render_preview(s3d, os.path.join(PREVIEWS_DIR, "02_obj_mobil.png"), frame=55, cam_obj=c_mobil, samples=12)
    # 03: Palang & Pos at frame 155
    render_preview(s3d, os.path.join(PREVIEWS_DIR, "03_obj_palang_pos.png"), frame=155, cam_obj=c_palang, samples=12)
    # 04: Environment HDRI overview at frame 55
    render_preview(s3d, os.path.join(PREVIEWS_DIR, "04_env_hdri.png"), frame=55, cam_obj=c_env, samples=12)

    # Restore marker camera bindings & remove temp preview cams
    for m, cam in stashed_markers:
        m.camera = cam
    for co in (c_satpam, c_mobil, c_palang, c_env):
        bpy.data.objects.remove(co, do_unlink=True)

    # 05-10: Shots 1-6 key frames
    shot_previews = [
        ("05_shot1_cam01.png", 45, "CAM_01_WideIn"),
        ("06_shot2_cam02.png", 90, "CAM_02_Interact"),
        ("07_shot3_cam03.png", 145, "CAM_03_Barrier"),
        ("08_shot4_cam04.png", 196, "CAM_04_Salute"),
        ("09_shot5_cam05.png", 250, "CAM_05_Depart"),
        ("10_shot6_cam06.png", 315, "CAM_06_Outro"),
    ]
    for fname, fr, cname in shot_previews:
        render_preview(s3d, os.path.join(PREVIEWS_DIR, fname), frame=fr, cam_obj=bpy.data.objects[cname], samples=12)

    # Restore Scene_3D 1920x1080 & 48 samples
    s3d.render.resolution_x = 1920
    s3d.render.resolution_y = 1080
    if hasattr(s3d, "cycles"):
        s3d.cycles.samples = 48

    # 11: Rolling Credits mid frame (120)
    scred = bpy.data.scenes["Scene_Credits"]
    if bpy.context.window:
        bpy.context.window.scene = scred
    render_preview(scred, os.path.join(PREVIEWS_DIR, "11_rolling_credits_mid.png"), frame=120, samples=12)
    scred.render.resolution_x = 1920
    scred.render.resolution_y = 1080

    # Re-save .blend cleanly
    if bpy.context.window:
        bpy.context.window.scene = bpy.data.scenes["Scene_Master_VSE"]
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("All 11 previews rendered to:", PREVIEWS_DIR)


if __name__ == "__main__":
    main()
