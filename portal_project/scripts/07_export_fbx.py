import bpy
import os

PROJECT_ROOT = r"d:\gim\blender\portal_project"
MASTER_BLEND = os.path.join(PROJECT_ROOT, "blends", "animasi_portal.blend")
OUT_FBX = os.path.join(PROJECT_ROOT, "exports", "portal_assets.fbx")


def export_unity_fbx():
    if os.path.exists(MASTER_BLEND) and os.path.normpath(bpy.data.filepath) != os.path.normpath(MASTER_BLEND):
        bpy.ops.wm.open_mainfile(filepath=MASTER_BLEND)

    os.makedirs(os.path.dirname(OUT_FBX), exist_ok=True)

    if bpy.context.active_object and bpy.context.active_object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")

    bpy.ops.object.select_all(action="DESELECT")

    export_collections = {"jalan", "pos & palang", "mobil", "satpam", "dekorasi"}
    count = 0
    for col_name in export_collections:
        col = bpy.data.collections.get(col_name)
        if not col:
            continue
        for obj in col.objects:
            if obj.type in ("MESH", "ARMATURE", "EMPTY"):
                obj.select_set(True)
                count += 1

    bpy.ops.export_scene.fbx(
        filepath=OUT_FBX,
        use_selection=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        object_types={"ARMATURE", "EMPTY", "MESH"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        bake_anim_simplify_factor=0.5,
        path_mode="COPY",
        embed_textures=True,
    )
    print(f"Exported {count} objects to {OUT_FBX} ({os.path.getsize(OUT_FBX)} bytes)")


if __name__ == "__main__":
    export_unity_fbx()
