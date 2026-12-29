"""Initialize Scene_3D: collections, units, Cycles/AgX, local HDRI, Sun_KeyLight, and Compositor."""
import os
import glob
import bpy
import math


def get_or_create_scene(name: str) -> bpy.types.Scene:
    if name in bpy.data.scenes:
        return bpy.data.scenes[name]
    return bpy.data.scenes.new(name)


def clear_scene_objects(scene: bpy.types.Scene) -> None:
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(scene.collection.children):
        scene.collection.children.unlink(col)
    # Clean orphan meshes/lights/cameras/materials/worlds when rebuilding fresh
    for block in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras, bpy.data.armatures):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def ensure_collections(scene: bpy.types.Scene) -> dict[str, bpy.types.Collection]:
    names = ["COL_Hero", "COL_Props", "COL_Environment", "COL_Cameras", "COL_Lighting"]
    cols = {}
    for name in names:
        col = bpy.data.collections.get(name)
        if col is None:
            col = bpy.data.collections.new(name)
        if col.name not in scene.collection.children:
            scene.collection.children.link(col)
        cols[name] = col
    return cols


def configure_cycles_and_color(scene: bpy.types.Scene) -> None:
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.frame_start = 1
    scene.frame_end = 340

    try:
        scene.render.engine = "CYCLES"
    except TypeError as exc:
        print("Render engine warning:", exc)

    if hasattr(scene, "cycles"):
        scene.cycles.samples = 48
        scene.cycles.use_denoising = True
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.refresh_devices()
            for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
                try:
                    prefs.compute_device_type = backend
                    prefs.refresh_devices()
                    if any(d.type != "CPU" for d in prefs.devices):
                        for d in prefs.devices:
                            d.use = True
                        scene.cycles.device = "GPU"
                        break
                except Exception:
                    continue
        except Exception as exc:
            print("Cycles device fallback to CPU:", exc)

    # Color Management: AgX
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError as exc:
        print("View transform warning:", exc)
    for look_name in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            scene.view_settings.look = look_name
            break
        except TypeError:
            continue
    scene.view_settings.exposure = 0.10
    scene.view_settings.gamma = 1.0


def setup_world_hdri(scene: bpy.types.Scene, root_dir: str) -> None:
    hdr_files = sorted(glob.glob(os.path.join(root_dir, "*.hdr")))
    if not hdr_files:
        raise FileNotFoundError(f"No .hdr file found in {root_dir}")
    hdr_path = hdr_files[0]
    print("Using local HDRI:", hdr_path)

    world = scene.world or bpy.data.worlds.new("World_Portal_Gate")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    n_coord = nt.nodes.new("ShaderNodeTexCoord")
    n_map = nt.nodes.new("ShaderNodeMapping")
    n_map.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))

    n_env = nt.nodes.new("ShaderNodeTexEnvironment")
    n_env.image = bpy.data.images.load(hdr_path, check_existing=True)

    n_bg = nt.nodes.new("ShaderNodeBackground")
    n_bg.inputs["Strength"].default_value = 1.0

    n_out = nt.nodes.new("ShaderNodeOutputWorld")

    nt.links.new(n_coord.outputs["Generated"], n_map.inputs["Vector"])
    nt.links.new(n_map.outputs["Vector"], n_env.inputs["Vector"])
    nt.links.new(n_env.outputs["Color"], n_bg.inputs["Color"])
    nt.links.new(n_bg.outputs["Background"], n_out.inputs["Surface"])


def setup_sun_light(col_lighting: bpy.types.Collection) -> None:
    sun_data = bpy.data.lights.new("Sun_KeyLight", type="SUN")
    sun_data.color = (1.0, 0.886, 0.741)  # #FFE2BD
    sun_data.energy = 3.0
    sun_data.angle = math.radians(2.0)

    sun_obj = bpy.data.objects.new("Sun_KeyLight", sun_data)
    sun_obj.location = (8.0, -8.0, 14.0)
    sun_obj.rotation_euler = (math.radians(60.0), 0.0, math.radians(-40.0))
    col_lighting.objects.link(sun_obj)


def setup_compositor(scene: bpy.types.Scene) -> None:
    if hasattr(scene, "use_nodes"):
        scene.use_nodes = True

    nt = getattr(scene, "node_tree", None)
    if nt is None and hasattr(scene, "compositing_node_group"):
        if scene.compositing_node_group is None:
            scene.compositing_node_group = bpy.data.node_groups.new("Comp_Portal_Gate", "CompositorNodeTree")
        nt = scene.compositing_node_group

    if nt is None:
        print("Compositor node tree unavailable; skipping.")
        return

    nt.nodes.clear()
    n_rl = nt.nodes.new("CompositorNodeRLayers")
    n_cb = nt.nodes.new("CompositorNodeColorBalance")
    for inp in n_cb.inputs:
        if inp.name == "Type" and inp.type == "MENU":
            try:
                inp.default_value = "LIFT_GAMMA_GAIN"
            except Exception:
                pass
        elif inp.name == "Lift" and inp.type == "RGBA":
            inp.default_value = (0.98, 0.99, 1.02, 1.0)
        elif inp.name == "Gamma" and inp.type == "RGBA":
            inp.default_value = (1.02, 1.00, 0.97, 1.0)
        elif inp.name == "Gain" and inp.type == "RGBA":
            inp.default_value = (1.04, 1.01, 0.95, 1.0)

    n_glare = nt.nodes.new("CompositorNodeGlare")
    for inp in n_glare.inputs:
        if inp.name == "Type" and inp.type == "MENU":
            try:
                inp.default_value = "FOG_GLOW"
            except Exception:
                pass
        elif inp.name == "Threshold":
            inp.default_value = 1.5
        elif inp.name == "Strength":
            inp.default_value = 0.2

    if hasattr(bpy.types, "CompositorNodeComposite"):
        n_comp = nt.nodes.new("CompositorNodeComposite")
    else:
        if hasattr(nt, "interface") and not any(s.in_out == "OUTPUT" for s in nt.interface.items_tree):
            nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        n_comp = nt.nodes.new("NodeGroupOutput")

    nt.links.new(n_rl.outputs["Image"], n_cb.inputs["Image"])
    nt.links.new(n_cb.outputs["Image"], n_glare.inputs["Image"])
    nt.links.new(n_glare.outputs["Image"], n_comp.inputs[0])


def main(root_dir: str = r"d:\gim\blender\final-blender-uas") -> None:
    # Rename initial default scene to Scene_3D if present
    if "Scene_3D" not in bpy.data.scenes and len(bpy.data.scenes) > 0:
        bpy.data.scenes[0].name = "Scene_3D"
    scene = get_or_create_scene("Scene_3D")
    if bpy.context.window:
        bpy.context.window.scene = scene

    clear_scene_objects(scene)
    cols = ensure_collections(scene)
    configure_cycles_and_color(scene)
    setup_world_hdri(scene, root_dir)
    setup_sun_light(cols["COL_Lighting"])
    setup_compositor(scene)
    print("Scene_3D initialized successfully.")


if __name__ == "__main__":
    main()
