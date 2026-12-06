import bpy
import os
import struct
import zlib

PROJECT_ROOT = r"d:\gim\blender\portal_project"
FRAMES_DIR = os.path.join(PROJECT_ROOT, "render", "_frames")
VIDEO_VISUAL = os.path.join(PROJECT_ROOT, "render", "portal_visual_only.mp4")
BGM_IN = os.path.join(PROJECT_ROOT, "audio", "Under_the_Open_Canopy.mp3")
SFX_IN = os.path.join(PROJECT_ROOT, "audio", "sfx_portal_full.wav")
VIDEO_FINAL = os.path.join(PROJECT_ROOT, "render", "portal_final.mp4")


def verify_all_pngs(frame_files):
    """Pastikan seluruh 384 PNG valid CRC32 + zlib agar 0% kemungkinan frame hitam/korup."""
    bad = []
    for fname in frame_files:
        p = os.path.join(FRAMES_DIR, fname)
        try:
            data = open(p, "rb").read()
            assert data[:8] == b"\x89PNG\r\n\x1a\n"
            pos = 8
            idat = bytearray()
            iend = False
            while pos < len(data):
                ln = struct.unpack(">I", data[pos : pos + 4])[0]
                ct = data[pos + 4 : pos + 8]
                body = data[pos + 8 : pos + 8 + ln]
                crc = struct.unpack(">I", data[pos + 8 + ln : pos + 12 + ln])[0]
                assert (zlib.crc32(ct + body) & 0xFFFFFFFF) == crc
                if ct == b"IDAT":
                    idat.extend(body)
                elif ct == b"IEND":
                    iend = True
                pos += 12 + ln
            assert iend
            zlib.decompress(bytes(idat))
        except Exception as e:
            bad.append((fname, str(e)))
    if bad:
        raise RuntimeError(f"Ada PNG korup sebelum encoding VSE: {bad}")
    print(f"Semua {len(frame_files)} PNG lolos verifikasi CRC32 + zlib (0 korup).")


def configure_mp4_output(scene, filepath, with_audio=False):
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = 384
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"

    # Setting H.264 rock-solid untuk Windows Media Player / VLC / browser (bebas flicker)
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.ffmpeg.gopsize = 12
    scene.render.ffmpeg.use_max_b_frames = True
    scene.render.ffmpeg.max_b_frames = 0

    if with_audio:
        scene.render.ffmpeg.audio_codec = "AAC"
        scene.render.ffmpeg.audio_bitrate = 192
        scene.render.ffmpeg.audio_channels = "STEREO"
        scene.render.ffmpeg.audio_mixrate = 48000
    else:
        scene.render.ffmpeg.audio_codec = "NONE"
    scene.render.filepath = filepath


def mix_vse():
    frame_files = sorted(f for f in os.listdir(FRAMES_DIR) if f.endswith(".png"))
    if len(frame_files) != 384:
        raise RuntimeError(f"Expected 384 PNG frames in {FRAMES_DIR}, found {len(frame_files)}")
    verify_all_pngs(frame_files)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    if not scene.sequence_editor:
        scene.sequence_editor_create()
    seq = scene.sequence_editor

    # 1. Rakit portal_visual_only.mp4 dari urutan PNG yang sudah terverifikasi
    img_strip = seq.sequences.new_image(
        name="Portal_Frames",
        filepath=os.path.join(FRAMES_DIR, frame_files[0]),
        channel=1,
        frame_start=1,
    )
    for fname in frame_files[1:]:
        img_strip.elements.append(fname)

    configure_mp4_output(scene, VIDEO_VISUAL, with_audio=False)
    bpy.ops.render.render(animation=True)
    print(f"Saved visual-only MP4: {VIDEO_VISUAL}")

    # 2. Gabungkan audio non-destruktif Under_the_Open_Canopy.mp3 + sfx_portal_full.wav
    bgm = seq.sequences.new_sound(name="BGM_Open_Canopy", filepath=BGM_IN, channel=2, frame_start=1)
    bgm.frame_final_end = 385
    bgm.volume = 0.0
    bgm.keyframe_insert(data_path="volume", frame=1)
    bgm.volume = 0.28
    bgm.keyframe_insert(data_path="volume", frame=24)
    bgm.keyframe_insert(data_path="volume", frame=348)
    bgm.volume = 0.0
    bgm.keyframe_insert(data_path="volume", frame=384)

    sfx = seq.sequences.new_sound(name="SFX_Portal_Full", filepath=SFX_IN, channel=3, frame_start=1)
    sfx.frame_final_end = 385
    sfx.volume = 0.85

    configure_mp4_output(scene, VIDEO_FINAL, with_audio=True)
    bpy.ops.render.render(animation=True)
    print(f"Saved final MP4 with audio: {VIDEO_FINAL}")


if __name__ == "__main__":
    mix_vse()
