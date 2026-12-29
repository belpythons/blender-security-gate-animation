"""Phase 2: Configure Scene_Master_VSE for 1920x1080 24fps MP4 (H.264/AAC) and render final video."""
import os
import bpy


ROOT_DIR = r"d:\gim\blender\final-blender-uas"
OUTPUT_DIR = os.path.join(ROOT_DIR, "output")
OUT_MP4 = os.path.join(OUTPUT_DIR, "Portal_Gate_Animation_Final.mp4")
BLEND_PATH = os.path.join(ROOT_DIR, "Portal_Gate_Animation_Project.blend")


def main() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Switch Scene_3D and Scene_Credits to EEVEE Next ('BLENDER_EEVEE' in Blender 5.3)
    s3d = bpy.data.scenes["Scene_3D"]
    s3d.render.engine = "BLENDER_EEVEE"
    if hasattr(s3d, "eevee"):
        s3d.eevee.taa_render_samples = 16
        if hasattr(s3d.eevee, "use_shadows"):
            s3d.eevee.use_shadows = True
        if hasattr(s3d.eevee, "use_raytracing"):
            s3d.eevee.use_raytracing = False
    sun = bpy.data.objects.get("Sun_KeyLight")
    if sun and sun.data:
        sun.data.energy = 2.5

    scred = bpy.data.scenes["Scene_Credits"]
    scred.render.engine = "BLENDER_EEVEE"
    if hasattr(scred, "eevee"):
        scred.eevee.taa_render_samples = 8

    vse = bpy.data.scenes["Scene_Master_VSE"]
    if bpy.context.window:
        bpy.context.window.scene = vse

    r = vse.render
    r.use_sequencer = True
    r.resolution_x = 1920
    r.resolution_y = 1080
    r.resolution_percentage = 100
    r.fps = 24
    r.fps_base = 1.0
    r.filepath = OUT_MP4

    if hasattr(r.image_settings, "media_type"):
        r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264"
    r.ffmpeg.audio_codec = "AAC"
    r.ffmpeg.constant_rate_factor = "HIGH"

    # Pack & save before rendering
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    print(f"Starting final MP4 render ({vse.frame_start}..{vse.frame_end}) -> {OUT_MP4}")
    bpy.ops.render.render(animation=True, scene=vse.name)

    # Final save with packed resources
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print("Final MP4 render complete:", OUT_MP4)


if __name__ == "__main__":
    main()
