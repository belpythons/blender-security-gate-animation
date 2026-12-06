import bpy
import math
import os

PROJECT_ROOT = r"d:\gim\blender\portal_project"
TEX_DIR = os.path.join(PROJECT_ROOT, "exports", "textures")
BLENDS_DIR = os.path.join(PROJECT_ROOT, "blends")


def srgb_channel_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = srgb_channel_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_channel_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_channel_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def hex_to_srgb_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        alpha,
    )


def clear_scene():
    bpy.context.scene.timeline_markers.clear()
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for datablock_coll in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.lights,
        bpy.data.cameras,
        bpy.data.armatures,
        bpy.data.actions,
        bpy.data.images,
    ):
        for item in list(datablock_coll):
            try:
                datablock_coll.remove(item, do_unlink=True)
            except Exception:
                pass


def ensure_collections(names=None):
    if names is None:
        names = [
            "jalan",
            "pos & palang",
            "mobil",
            "satpam",
            "dekorasi",
            "kamera",
            "lampu",
        ]
    scene_col = bpy.context.scene.collection
    cols = {}
    for name in names:
        col = bpy.data.collections.get(name)
        if col is None:
            col = bpy.data.collections.new(name)
            scene_col.children.link(col)
        cols[name] = col
    return cols


def configure_render_and_timeline():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = 384
    scene.frame_current = 1

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100

    # Color management
    scene.view_settings.view_transform = "Filmic"
    scene.view_settings.look = "Medium Contrast"
    scene.view_settings.exposure = 0.0

    # EEVEE settings (Blender 3.6 LTS)
    eevee = scene.eevee
    eevee.use_gtao = True
    eevee.gtao_distance = 0.6
    eevee.use_bloom = True
    eevee.bloom_threshold = 1.2
    eevee.bloom_intensity = 0.08
    eevee.use_soft_shadows = True
    eevee.shadow_cube_size = "1024"
    eevee.shadow_cascade_size = "2048"
    eevee.taa_render_samples = 32
    eevee.taa_samples = 16


def generate_barrier_stripes_png():
    os.makedirs(TEX_DIR, exist_ok=True)
    filepath = os.path.join(TEX_DIR, "barrier_stripes.png")
    w, h = 512, 128
    img = bpy.data.images.get("barrier_stripes.png")
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new("barrier_stripes.png", width=w, height=h, alpha=False)

    red = hex_to_srgb_rgba("#C8372D")
    white = hex_to_srgb_rgba("#F2F2F2")

    pixels = [0.0] * (w * h * 4)
    period = 64.0
    for y in range(h):
        for x in range(w):
            phase = ((x + y * 0.85) % period) / period
            col = red if phase < 0.5 else white
            idx = (y * w + x) * 4
            pixels[idx : idx + 4] = col

    img.pixels.foreach_set(pixels)
    img.filepath_raw = filepath
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


def generate_road_stop_mark_png():
    os.makedirs(TEX_DIR, exist_ok=True)
    filepath = os.path.join(TEX_DIR, "road_stop_mark.png")
    w, h = 512, 256
    img = bpy.data.images.get("road_stop_mark.png")
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new("road_stop_mark.png", width=w, height=h, alpha=True)

    paint = hex_to_srgb_rgba("#ECE9DF", alpha=0.92)
    clear = (0.0, 0.0, 0.0, 0.0)
    pixels = [0.0] * (w * h * 4)

    glyphs = {
        "S": ["01110", "10001", "10000", "01110", "00001", "10001", "01110"],
        "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
        "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
        "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    }

    def set_pixel(px, py, rgba):
        if 0 <= px < w and 0 <= py < h:
            idx = (py * w + px) * 4
            pixels[idx : idx + 4] = rgba

    def draw_rect(x0, y0, x1, y1, rgba):
        for py in range(max(0, y0), min(h, y1)):
            for px in range(max(0, x0), min(w, x1)):
                set_pixel(px, py, rgba)

    for i in range(0, len(pixels), 4):
        pixels[i : i + 4] = clear

    # Solid stop bar near top
    draw_rect(24, 196, 488, 226, paint)

    word = "STOP"
    cell_w, cell_h = 14, 16
    glyph_w = 5 * cell_w
    spacing = 26
    total_w = len(word) * glyph_w + (len(word) - 1) * spacing
    start_x = (w - total_w) // 2
    base_y = 46

    for idx_ch, ch in enumerate(word):
        gx0 = start_x + idx_ch * (glyph_w + spacing)
        for row_idx, row_str in enumerate(glyphs[ch]):
            py0 = base_y + (6 - row_idx) * cell_h
            py1 = py0 + cell_h
            for col_idx, bit in enumerate(row_str):
                if bit == "1":
                    px0 = gx0 + col_idx * cell_w
                    draw_rect(px0, py0, px0 + cell_w, py1, paint)

    img.pixels.foreach_set(pixels)
    img.filepath_raw = filepath
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


def make_principled_mat(
    name,
    base_hex="#CCCCCC",
    roughness=0.5,
    specular=0.5,
    metallic=0.0,
    clearcoat=0.0,
    emission_hex=None,
    emission_strength=0.0,
    alpha=1.0,
):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Blender 3.6 LTS Principled BSDF socket names
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(base_hex, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular"].default_value = specular
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Clearcoat"].default_value = clearcoat
    bsdf.inputs["Alpha"].default_value = alpha

    if emission_hex is not None and emission_strength > 0.0:
        bsdf.inputs["Emission"].default_value = hex_to_linear_rgba(emission_hex, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    else:
        bsdf.inputs["Emission"].default_value = (0.0, 0.0, 0.0, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.0

    if alpha < 1.0:
        mat.blend_method = "BLEND"
        mat.shadow_method = "NONE"

    return mat


def create_material_library(img_stripes, img_stop):
    # Mobil
    make_principled_mat("cat mobil krem", "#DDD2BE", roughness=0.25, specular=0.60, clearcoat=0.50)
    make_principled_mat("kaca mobil", "#1B2228", roughness=0.06, specular=0.90, metallic=0.15)
    make_principled_mat("bumper mobil", "#5C554E", roughness=0.65, specular=0.35)
    make_principled_mat("ban", "#202224", roughness=0.85, specular=0.20)
    make_principled_mat("velg", "#BFC4C8", roughness=0.25, specular=0.50, metallic=0.75)
    make_principled_mat(
        "lampu depan", "#FFF7D6", roughness=0.15, specular=0.70, emission_hex="#FFF7D6", emission_strength=1.5
    )
    make_principled_mat(
        "lampu belakang", "#B02020", roughness=0.20, specular=0.60, emission_hex="#E62828", emission_strength=0.9
    )
    make_principled_mat("interior mobil", "#25282C", roughness=0.85, specular=0.20)

    # Pos & lingkungan
    make_principled_mat("dinding pos", "#E6DCC8", roughness=0.55, specular=0.30)
    make_principled_mat("kaca pos", "#36464D", roughness=0.10, specular=0.80, alpha=0.55)
    make_principled_mat("hijau tua", "#274D35", roughness=0.60, specular=0.25)

    # Satpam
    make_principled_mat("baju satpam", "#D6CBB3", roughness=0.75, specular=0.20)
    make_principled_mat("kulit", "#DBA882", roughness=0.60, specular=0.25)
    make_principled_mat("kulit sabuk", "#3B281E", roughness=0.45, specular=0.40)
    make_principled_mat("emas", "#D4AF37", roughness=0.20, specular=0.50, metallic=0.90)

    # Aspal jalan dengan Noise + Bump ringan
    mat_road = make_principled_mat("aspal", "#494C52", roughness=0.85, specular=0.25)
    nt = mat_road.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-600, -150)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-400, -150)
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-200, -150)
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    make_principled_mat("beton", "#C9BFA9", roughness=0.75, specular=0.25)
    make_principled_mat("besi pagar", "#7A7F78", roughness=0.45, specular=0.50, metallic=0.60)
    make_principled_mat("daun terang", "#6B8C4F", roughness=0.80, specular=0.15)
    make_principled_mat("daun gelap", "#4E6E3B", roughness=0.85, specular=0.15)
    make_principled_mat("batang kayu", "#6B503B", roughness=0.85, specular=0.20)
    make_principled_mat("rumput", "#7B9356", roughness=0.90, specular=0.10)
    make_principled_mat("gedung", "#ECE8DF", roughness=0.85, specular=0.15)
    make_principled_mat("garis putih", "#E2DFD5", roughness=0.80, specular=0.20)
    make_principled_mat("lantai studio", "#D9D4C8", roughness=0.85, specular=0.20)

    # Lampu indikator palang (mulai merah, dianimasikan ke hijau)
    make_principled_mat(
        "lampu status", "#E62828", roughness=0.20, specular=0.50, emission_hex="#E62828", emission_strength=6.0
    )

    # Strip palang
    mat_stripes = bpy.data.materials.new("strip palang")
    mat_stripes.use_nodes = True
    nt = mat_stripes.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    bsdf.inputs["Roughness"].default_value = 0.40
    bsdf.inputs["Specular"].default_value = 0.40
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.location = (-300, 0)
    tex.image = img_stripes
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Marka STOP
    mat_stop = bpy.data.materials.new("marka stop")
    mat_stop.use_nodes = True
    mat_stop.blend_method = "BLEND"
    mat_stop.shadow_method = "NONE"
    nt = mat_stop.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Specular"].default_value = 0.15
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.location = (-300, 0)
    tex.image = img_stop
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])


def setup_world_and_lights(lights_col):
    scene = bpy.context.scene
    world = bpy.data.worlds.get("World")
    if world is None:
        world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (300, 0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.location = (80, 0)
    bg.inputs["Strength"].default_value = 0.45

    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.location = (-200, 0)
    sky.sky_type = "NISHITA"
    sky.sun_disc = False
    sky.sun_elevation = math.radians(20.0)
    sky.sun_rotation = math.radians(135.0)
    sky.air_density = 1.1
    sky.dust_density = 1.4
    sky.ozone_density = 1.0

    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Cahaya matahari sore
    sun_data = bpy.data.lights.new(name="matahari", type="SUN")
    sun_data.color = hex_to_linear_rgba("#FFE6C2")[:3]
    sun_data.energy = 3.0
    sun_data.angle = math.radians(2.5)
    sun_obj = bpy.data.objects.new(name="matahari", object_data=sun_data)
    sun_obj.location = (-8.0, -8.0, 12.0)
    sun_obj.rotation_euler = (math.radians(62.0), math.radians(12.0), math.radians(-38.0))
    lights_col.objects.link(sun_obj)

    # Lampu isi halus (tanpa bayangan)
    area_data = bpy.data.lights.new(name="lampu bantu", type="AREA")
    area_data.shape = "RECTANGLE"
    area_data.size = 6.0
    area_data.size_y = 6.0
    area_data.color = hex_to_linear_rgba("#DCE8FF")[:3]
    area_data.energy = 40.0
    area_data.use_shadow = False
    area_obj = bpy.data.objects.new(name="lampu bantu", object_data=area_data)
    area_obj.location = (9.0, 7.0, 5.5)
    area_obj.rotation_euler = (math.radians(60.0), 0.0, math.radians(135.0))
    lights_col.objects.link(area_obj)


def setup_base(collection_names=None):
    clear_scene()
    cols = ensure_collections(collection_names)
    configure_render_and_timeline()
    img_stripes = generate_barrier_stripes_png()
    img_stop = generate_road_stop_mark_png()
    create_material_library(img_stripes, img_stop)
    if "lampu" in cols:
        setup_world_and_lights(cols["lampu"])
    return cols


def run():
    setup_base()
    print("Setup material, tekstur, dan pencahayaan selesai.")


if __name__ == "__main__":
    run()
