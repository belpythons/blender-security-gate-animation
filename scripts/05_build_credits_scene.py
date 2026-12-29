"""Build Scene_Credits (1920x1080, 24fps, Frames 1-240) with Linear vertical rolling credits."""
import bpy
import math


CREDITS_BLOCKS = [
    ("TITLE", "PORTAL GATE ANIMATION"),
    ("SUBTITLE", "Sekolah Tinggi Teknologi Bontang (STITEK)"),
    ("SPACE", ""),
    ("HEADER", "PRODUCTION CREDITS"),
    ("ROW", ("Concept Creator & Creative Direction", "Muhammad Ammar Alfarabi (202312056)")),
    ("ROW", ("Visual & Material Research", "Muhammad Ammar Alfarabi (202312056)")),
    ("ROW", ("Cinematography Concept", "Muhammad Ammar Alfarabi (202312056)")),
    ("SPACE", ""),
    ("ROW", ("Production Planning", "Rivaldi (202312050)")),
    ("ROW", ("Scene Layout & Asset Specification", "Rivaldi (202312050)")),
    ("SPACE", ""),
    ("ROW", ("Lead 3D Modeling & Environment", "Belva Pranama Sriwibowo (202312066)")),
    ("ROW", ("Character Rigging & 3D Animation", "Belva Pranama Sriwibowo (202312066)")),
    ("ROW", ("HDRI Lighting & PBR LookDev", "Belva Pranama Sriwibowo (202312066)")),
    ("ROW", ("Camera, Audio SFX, VSE & Final Render", "Belva Pranama Sriwibowo (202312066)")),
    ("SPACE", ""),
    ("HEADER", "ACADEMIC CONTEXT"),
    ("ROW", ("Course", "MUL751 — Visualisasi dan Animasi (2026/2027)")),
    ("ROW", ("Lecturer", "Zelli Ghea Mardi A, M.Kom")),
    ("ROW", ("Department", "Informatics Engineering — USTB")),
    ("SPACE", ""),
    ("HEADER", "TOOLS & ASSETS"),
    ("ROW", ("3D Software", "Blender 5.3")),
    ("ROW", ("HDRI Environment", "Qwantani Late Afternoon (Pure Sky) — Poly Haven (CC0)")),
    ("ROW", ("Brand & Logo", "Universitas Sains dan Teknologi Bontang (USTB)")),
    ("ROW", ("Audio & SFX", "Procedural Audio / Custom SFX & BGM")),
    ("SPACE", ""),
    ("SUBTITLE", "STITEK Bontang"),
    ("TAGLINE", '"The Knowledgeable and Virtue Campus"'),
]


def hex_to_rgba(h: str) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), 1.0)


def make_emissive_text_mat(name: str, hex_color: str) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    n_em = nt.nodes.new("ShaderNodeEmission")
    n_em.inputs["Color"].default_value = hex_to_rgba(hex_color)
    n_em.inputs["Strength"].default_value = 1.0
    n_out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(n_em.outputs["Emission"], n_out.inputs["Surface"])
    return mat


def add_text_obj(name: str, body: str, size: float, loc: tuple[float, float, float],
                 align_x: str, mat: bpy.types.Material, scene: bpy.types.Scene,
                 parent: bpy.types.Object) -> bpy.types.Object:
    curve = bpy.data.curves.new(name + "_Curve", type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align_x
    curve.align_y = "CENTER"
    obj = bpy.data.objects.new(name, curve)
    obj.location = loc
    obj.data.materials.append(mat)
    scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def main() -> None:
    scene = bpy.data.scenes.get("Scene_Credits") or bpy.data.scenes.new("Scene_Credits")
    if bpy.context.window:
        bpy.context.window.scene = scene

    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 240

    try:
        scene.render.engine = "CYCLES"
    except TypeError:
        pass
    if hasattr(scene, "cycles"):
        scene.cycles.samples = 16
        scene.cycles.use_denoising = True

    scene.view_settings.view_transform = "Standard"

    # Dark background #0A0D12
    world = bpy.data.worlds.get("World_Credits") or bpy.data.worlds.new("World_Credits")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    n_bg = nt.nodes.new("ShaderNodeBackground")
    n_bg.inputs["Color"].default_value = hex_to_rgba("#0A0D12")
    n_bg.inputs["Strength"].default_value = 1.0
    n_out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(n_bg.outputs["Background"], n_out.inputs["Surface"])

    # Orthographic camera looking straight down -Z (ortho_scale = 10.0 -> 10m wide x 5.625m tall)
    cam_data = bpy.data.cameras.new("CAM_Credits_Data")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 10.0
    cam_obj = bpy.data.objects.new("CAM_Credits", cam_data)
    cam_obj.location = (0.0, 0.0, 5.0)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    mat_white = make_emissive_text_mat("MAT_Credits_White", "#F5F5F5")
    mat_gold = make_emissive_text_mat("MAT_Credits_Gold", "#E8C574")

    scroll_root = bpy.data.objects.new("Credits_Scroll_Root", None)
    scene.collection.objects.link(scroll_root)

    y_cursor = 0.0
    for idx, (kind, content) in enumerate(CREDITS_BLOCKS):
        if kind == "SPACE":
            y_cursor -= 0.45
        elif kind == "TITLE":
            add_text_obj(f"Cred_{idx}", content, 0.48, (0.0, y_cursor, 0.0), "CENTER", mat_gold, scene, scroll_root)
            y_cursor -= 0.48
        elif kind == "SUBTITLE":
            add_text_obj(f"Cred_{idx}", content, 0.28, (0.0, y_cursor, 0.0), "CENTER", mat_white, scene, scroll_root)
            y_cursor -= 0.38
        elif kind == "TAGLINE":
            add_text_obj(f"Cred_{idx}", content, 0.24, (0.0, y_cursor, 0.0), "CENTER", mat_gold, scene, scroll_root)
            y_cursor -= 0.38
        elif kind == "HEADER":
            add_text_obj(f"Cred_{idx}", content, 0.30, (0.0, y_cursor, 0.0), "CENTER", mat_gold, scene, scroll_root)
            y_cursor -= 0.46
        elif kind == "ROW":
            role, person = content
            add_text_obj(f"Cred_{idx}_L", role, 0.21, (-0.30, y_cursor, 0.0), "RIGHT", mat_white, scene, scroll_root)
            add_text_obj(f"Cred_{idx}_R", person, 0.21, (0.30, y_cursor, 0.0), "LEFT", mat_white, scene, scroll_root)
            y_cursor -= 0.34

    total_height = abs(y_cursor)
    # Screen height in ortho_scale=10.0 at 16:9 is 5.625m (Y in [-2.8125, +2.8125])
    start_y = -3.2
    end_y = total_height + 3.2

    scroll_root.location = (0.0, start_y, 0.0)
    scroll_root.keyframe_insert("location", frame=1)
    scroll_root.location = (0.0, end_y, 0.0)
    scroll_root.keyframe_insert("location", frame=240)

    # Set Linear interpolation (Blender 4.4+/5.x layered action support)
    ad = scroll_root.animation_data
    if ad and ad.action:
        act = ad.action
        fcurves = []
        if hasattr(act, "fcurves"):
            fcurves = list(act.fcurves)
        elif hasattr(act, "layers"):
            for layer in act.layers:
                for strip in layer.strips:
                    if hasattr(strip, "channelbag") and ad.action_slot:
                        cb = strip.channelbag(ad.action_slot)
                        if cb:
                            fcurves.extend(cb.fcurves)
        for fc in fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

    print(f"Scene_Credits built: total_height={total_height:.2f}m, scroll Y {start_y} -> {end_y:.2f}")


if __name__ == "__main__":
    main()
