"""Set up 6 cameras bound to Timeline Markers and animate Shots 1-6 (Frames 1-340)."""
import bpy
import math
from mathutils import Vector


def look_at(obj: bpy.types.Object, target: tuple[float, float, float]) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def create_cameras(scene: bpy.types.Scene, col: bpy.types.Collection) -> None:
    # Clear existing markers
    scene.timeline_markers.clear()

    cam_specs = [
        ("CAM_01_WideIn", 1, 35.0, (-1.5, -10.5, 2.2), (1.2, 0.0, 1.0), None),
        ("CAM_02_Interact", 61, 50.0, (-2.5, 1.8, 1.5), (1.2, -1.0, 1.15), None),
        ("CAM_03_Barrier", 121, 40.0, (-2.2, -3.5, 1.7), (1.5, 0.2, 1.2), None),
        ("CAM_04_Salute", 171, 65.0, (1.2, -2.5, 1.6), (2.1, -0.8, 1.65), 4.0),
        ("CAM_05_Depart", 221, 35.0, (-2.8, 4.5, 2.0), (1.0, 0.0, 1.0), None),
        ("CAM_06_Outro", 281, 35.0, (4.5, 11.0, 2.8), (1.0, 12.0, 0.8), None),
    ]

    for name, frame, lens, loc, target, fstop in cam_specs:
        cam_data = bpy.data.cameras.new(name + "_Data")
        cam_data.lens = lens
        if fstop is not None:
            cam_data.dof.use_dof = True
            cam_data.dof.aperture_fstop = fstop
            cam_data.dof.focus_distance = (Vector(loc) - Vector(target)).length
        cam_obj = bpy.data.objects.new(name, cam_data)
        cam_obj.location = loc
        look_at(cam_obj, target)
        col.objects.link(cam_obj)

        marker = scene.timeline_markers.new(f"M_{name}", frame=frame)
        marker.camera = cam_obj

    scene.camera = bpy.data.objects["CAM_01_WideIn"]


def set_key(obj, data_path: str, frame: int, value, interp: str = "BEZIER") -> None:
    if isinstance(value, (tuple, list)):
        setattr(obj, data_path, value)
        for idx in range(len(value)):
            obj.keyframe_insert(data_path=data_path, index=idx, frame=frame)
    else:
        setattr(obj, data_path, value)
        obj.keyframe_insert(data_path=data_path, frame=frame)


def animate_car() -> None:
    car_root = bpy.data.objects["CAR_ROOT"]
    car_body = bpy.data.objects["CAR_BODY"]
    door = bpy.data.objects["Door_Driver"]
    wheels = [bpy.data.objects[n] for n in ("Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR")]
    wheel_radius = 0.32

    # Shot 1: Y = -14.0 -> -2.25 (frame 1-55), hold until 225, accelerate to +5.5 (225-280), exit to +18.0 (281-340)
    car_root.location = (0.0, -14.0, 0.0)
    car_root.rotation_euler = (0.0, 0.0, 0.0)
    car_root.keyframe_insert("location", frame=1)
    car_root.keyframe_insert("rotation_euler", frame=1)

    car_root.location = (0.0, -2.25, 0.0)
    car_root.keyframe_insert("location", frame=55)
    car_root.keyframe_insert("location", frame=225)
    car_root.keyframe_insert("rotation_euler", frame=225)

    car_root.location = (0.0, 5.5, 0.0)
    car_root.keyframe_insert("location", frame=280)
    car_root.keyframe_insert("rotation_euler", frame=280)

    # Gentle right curve as it leaves in Shot 6
    car_root.location = (1.6, 18.0, 0.0)
    car_root.rotation_euler = (0.0, 0.0, math.radians(-10.0))
    car_root.keyframe_insert("location", frame=340)
    car_root.keyframe_insert("rotation_euler", frame=340)

    # Wheel spin synced to distance traveled
    y_keyframes = [(1, -14.0), (55, -2.25), (225, -2.25), (280, 5.5), (340, 18.0)]
    for w in wheels:
        for fr, yval in y_keyframes:
            dist = yval - (-14.0)
            w.rotation_euler = (-dist / wheel_radius, 0.0, 0.0)
            w.keyframe_insert("rotation_euler", frame=fr)

    # Suspension brake pitch at frames 50-58
    for fr, deg in ((1, 0.0), (49, 0.0), (54, 1.5), (58, 0.0), (224, 0.0), (232, -1.2), (242, 0.0)):
        car_body.rotation_euler = (math.radians(deg), 0.0, 0.0)
        car_body.keyframe_insert("rotation_euler", frame=fr)

    # Driver Door open/close in Shot 2 (frames 65-80 open 50 deg, 108-120 close)
    for fr, deg in ((1, 0.0), (65, 0.0), (80, 50.0), (108, 50.0), (120, 0.0)):
        door.rotation_euler = (0.0, 0.0, math.radians(deg))
        door.keyframe_insert("rotation_euler", frame=fr)


def animate_barrier() -> None:
    arm = bpy.data.objects["Palang_Arm"]
    # Closed 0 deg (1-125), open 90 deg with slight overshoot (126-155), close back (310-340)
    for fr, deg in ((1, 0.0), (126, 0.0), (150, 93.0), (156, 90.0), (310, 90.0), (340, 0.0)):
        arm.rotation_euler = (0.0, math.radians(deg), 0.0)
        arm.keyframe_insert("rotation_euler", frame=fr)

    # Indicator light emission color: Red (#FF2200) -> Green (#00FF44) at frame 126
    mat_light = bpy.data.materials["MAT_Indicator_Light"]
    bsdf = next(n for n in mat_light.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    em_in = bsdf.inputs["Emission Color"]
    em_in.default_value = (1.0, 0.015, 0.0, 1.0)
    em_in.keyframe_insert("default_value", frame=1)
    em_in.keyframe_insert("default_value", frame=125)
    em_in.default_value = (0.0, 1.0, 0.055, 1.0)
    em_in.keyframe_insert("default_value", frame=126)


def animate_satpam() -> None:
    from mathutils import Euler
    rig = bpy.data.objects["RIG_Satpam"]
    pb = rig.pose.bones
    for b in pb:
        b.rotation_mode = "XYZ"

    def set_bone_arm_euler(bname: str, degs: tuple[float, float, float]) -> None:
        """Apply an armature-space XYZ Euler rotation to a pose bone regardless of bone roll."""
        b = pb[bname]
        r_arm = Euler(tuple(math.radians(d) for d in degs), "XYZ").to_matrix()
        m_bone = b.bone.matrix_local.to_3x3()
        r_local = m_bone.inverted() @ r_arm @ m_bone
        b.rotation_euler = r_local.to_euler("XYZ")

    def key_pose(frame: int, loc=None, rot_z=None, bones: dict[str, tuple[float, float, float]] | None = None):
        if loc is not None:
            rig.location = loc
            rig.keyframe_insert("location", frame=frame)
        if rot_z is not None:
            rig.rotation_euler = (0.0, 0.0, math.radians(rot_z))
            rig.keyframe_insert("rotation_euler", frame=frame)
        if bones:
            for bname, degs in bones.items():
                set_bone_arm_euler(bname, degs)
                pb[bname].keyframe_insert("rotation_euler", frame=frame)

    # In armature space: +Y is back, -Y is front, +X is Left, -X is Right, +Z is Up
    idle_arms = {
        "UpperArm_L": (0.0, 78.0, 0.0),
        "Forearm_L": (0.0, 8.0, 0.0),
        "UpperArm_R": (0.0, -78.0, 0.0),
        "Forearm_R": (0.0, -8.0, 0.0),
        "Spine": (0.0, 0.0, 0.0),
        "Chest": (0.0, 0.0, 0.0),
    }

    # Shot 1: Idle at (2.1, -0.8, 0.15) facing -X (-90 deg)
    key_pose(1, loc=(2.1, -0.8, 0.15), rot_z=-90.0, bones=idle_arms)
    key_pose(60, loc=(2.1, -0.8, 0.15), rot_z=-90.0, bones=idle_arms)

    # Shot 2: Walk closer to car door (1.35, -0.5, 0.05), lean forward (+10 deg), then return
    key_pose(85, loc=(1.35, -0.45, 0.05), rot_z=-75.0, bones={
        **idle_arms,
        "Spine": (10.0, 0.0, 0.0),
    })
    key_pose(100, loc=(1.35, -0.45, 0.05), rot_z=-75.0, bones={
        **idle_arms,
        "Spine": (10.0, 0.0, 0.0),
    })
    key_pose(120, loc=(2.1, -0.2, 0.15), rot_z=-90.0, bones=idle_arms)

    # Shot 3: Left hand presses button near barrier base (126-155)
    key_pose(126, loc=(2.1, -0.2, 0.15), rot_z=-90.0, bones=idle_arms)
    key_pose(136, bones={
        **idle_arms,
        "UpperArm_L": (0.0, 35.0, 50.0),
        "Forearm_L": (0.0, 0.0, 25.0),
    })
    key_pose(155, bones=idle_arms)
    key_pose(170, loc=(2.1, -0.8, 0.15), rot_z=-90.0, bones=idle_arms)

    # Shot 4 & 5: Right-hand Salute (171-185 raise, hold until 265, lower 266-280)
    # Note: R_z(+theta) on (-1,0,0) -> (-cos, -sin, 0) = FORWARD (-Y)
    salute_arms = {
        **idle_arms,
        "UpperArm_R": (0.0, 28.0, 42.0),
        "Forearm_R": (0.0, 68.0, 108.0),
        "Hand_R": (0.0, 0.0, 10.0),
    }
    key_pose(171, loc=(2.1, -0.8, 0.15), rot_z=-90.0, bones=idle_arms)
    key_pose(185, bones=salute_arms)
    key_pose(265, bones=salute_arms)
    key_pose(280, bones=idle_arms)

    # Shape Keys on Satpam_Head: Smile (Shot 2) & Blink (Shot 4)
    head = bpy.data.objects["Satpam_Head"]
    sks = head.data.shape_keys.key_blocks
    for fr, val in ((1, 0.0), (68, 0.0), (80, 0.7), (105, 0.7), (118, 0.0)):
        sks["Smile"].value = val
        sks["Smile"].keyframe_insert("value", frame=fr)
    for fr, val in ((1, 0.0), (194, 0.0), (197, 1.0), (200, 0.0)):
        sks["Blink"].value = val
        sks["Blink"].keyframe_insert("value", frame=fr)


def main() -> None:
    scene = bpy.data.scenes["Scene_3D"]
    if bpy.context.window:
        bpy.context.window.scene = scene
    create_cameras(scene, bpy.data.collections["COL_Cameras"])
    animate_car()
    animate_barrier()
    animate_satpam()
    print("Cameras & Shots 1-6 animation keyed successfully.")


if __name__ == "__main__":
    main()
