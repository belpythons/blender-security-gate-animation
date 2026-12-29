"""Build COL_Props (OBJ_Palang_Portal) and COL_Hero (OBJ_Satpam + RIG_Satpam, OBJ_Mobil_Sedan)."""
import bpy
import bmesh
import math
from mathutils import Vector, Matrix


def hex_to_rgba(h: str, a: float = 1.0) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), a)


def make_mat(name: str, hex_color: str, roughness: float = 0.6, metallic: float = 0.0,
             specular: float = 0.5, sheen: float = 0.0, sss: float = 0.0,
             coat: float = 0.0, coat_rough: float = 0.1, transmission: float = 0.0,
             ior: float = 1.45, emission_hex: str | None = None,
             emission_strength: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    rgba = hex_to_rgba(hex_color)
    mat.diffuse_color = rgba
    for key, val in [
        ("Base Color", rgba),
        ("Roughness", roughness),
        ("Metallic", metallic),
        ("Specular IOR Level", specular),
        ("Sheen Weight", sheen),
        ("Subsurface Weight", sss),
        ("Coat Weight", coat),
        ("Coat Roughness", coat_rough),
        ("Transmission Weight", transmission),
        ("IOR", ior),
        ("Emission Strength", emission_strength),
    ]:
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = val
    if emission_hex and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = hex_to_rgba(emission_hex)
    return mat


def link_obj(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def create_box(name: str, size: tuple[float, float, float], loc: tuple[float, float, float],
               col: bpy.types.Collection, mat: bpy.types.Material, bevel: float = 0.0,
               offset: tuple[float, float, float] = (0.0, 0.0, 0.0)) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if offset != (0.0, 0.0, 0.0):
        bmesh.ops.translate(bm, vec=offset, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return link_obj(obj, col)


def create_cylinder(name: str, radius: float, depth: float, loc: tuple[float, float, float],
                    col: bpy.types.Collection, mat: bpy.types.Material, segs: int = 16,
                    rot_euler: tuple[float, float, float] = (0.0, 0.0, 0.0)) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return link_obj(obj, col)


# ---------------------------------------------------------------------------
# 1. OBJ_Palang_Portal (COL_Props)
# ---------------------------------------------------------------------------
def build_palang_portal(col: bpy.types.Collection) -> None:
    mat_base = make_mat("MAT_Palang_Base", "#CBBBA0", roughness=0.7)
    mat_white = make_mat("MAT_Palang_White", "#F2F2F2", roughness=0.35)
    mat_red = make_mat("MAT_Palang_Red", "#D93829", roughness=0.35)
    mat_metal = make_mat("MAT_Palang_Metal", "#50555A", roughness=0.35, metallic=0.8)
    mat_light = make_mat("MAT_Indicator_Light", "#FF2200", roughness=0.2,
                         emission_hex="#FF2200", emission_strength=5.0)

    root = bpy.data.objects.new("OBJ_Palang_Portal", None)
    root.location = (0.0, 0.0, 0.0)
    link_obj(root, col)

    # Base pillar at (1.85, 0.5, 0.15)
    base = create_box("Palang_Base", (0.35, 0.35, 1.05), (1.85, 0.5, 0.15 + 0.525), col, mat_base, bevel=0.025)
    base.parent = root

    # Indicator light on front (-Y) face of base
    light = create_cylinder("Palang_Light", 0.075, 0.04, (1.85, 0.5 - 0.175, 0.90),
                            col, mat_light, segs=16, rot_euler=(math.radians(90), 0.0, 0.0))
    light.parent = root

    # Hinge bracket
    hinge = create_cylinder("Palang_Hinge", 0.06, 0.12, (1.85, 0.32, 0.95),
                            col, mat_metal, segs=12, rot_euler=(math.radians(90), 0.0, 0.0))
    hinge.parent = root

    # Barrier Arm: origin at (1.85, 0.32, 0.95), extending 3.2m along -X
    arm_mesh = bpy.data.meshes.new("Palang_Arm_Mesh")
    bm = bmesh.new()
    seg_len = 0.40
    num_segs = 8  # 8 * 0.40 = 3.20m
    for i in range(num_segs):
        x0 = -i * seg_len
        ret = bmesh.ops.create_cube(bm, size=1.0)
        verts = ret["verts"]
        bmesh.ops.scale(bm, vec=(seg_len, 0.05, 0.09), verts=verts)
        bmesh.ops.translate(bm, vec=(x0 - seg_len * 0.5, 0.0, 0.0), verts=verts)
        # Assign material index to faces
        for v in verts:
            for f in v.link_faces:
                f.material_index = 0 if i % 2 == 0 else 1
    bm.to_mesh(arm_mesh)
    bm.free()

    arm = bpy.data.objects.new("Palang_Arm", arm_mesh)
    arm.location = (1.85, 0.32, 0.95)
    arm.data.materials.append(mat_red)
    arm.data.materials.append(mat_white)
    arm.parent = root
    link_obj(arm, col)

    # Rest post at X = -1.55, Y = 0.32, Z = 0.15
    rest = create_box("Palang_Rest", (0.16, 0.16, 0.78), (-1.55, 0.32, 0.15 + 0.39), col, mat_base, bevel=0.015)
    rest.parent = root
    rest_pad = create_box("Palang_Rest_Pad", (0.20, 0.18, 0.05), (-1.55, 0.32, 0.91), col, mat_metal)
    rest_pad.parent = root


# ---------------------------------------------------------------------------
# 2. OBJ_Mobil_Sedan (COL_Hero)
# ---------------------------------------------------------------------------
def build_mobil_sedan(col: bpy.types.Collection) -> None:
    mat_paint = make_mat("MAT_Car_Krem", "#E6D5B8", roughness=0.25, metallic=0.1, coat=0.4, coat_rough=0.1)
    mat_glass = make_mat("MAT_Car_Glass", "#22282B", roughness=0.05, transmission=0.85, ior=1.45)
    mat_bumper = make_mat("MAT_Car_Bumper", "#5A5650", roughness=0.55)
    mat_tire = make_mat("MAT_Car_Tire", "#1E1E1E", roughness=0.85)
    mat_rim = make_mat("MAT_Car_Rim", "#C8CCD0", roughness=0.3, metallic=0.85)
    mat_interior = make_mat("MAT_Car_Interior", "#B8A68A", roughness=0.75)
    mat_dark = make_mat("MAT_Car_Dash", "#2A2B2E", roughness=0.7)
    mat_headlight = make_mat("MAT_Car_Headlight", "#FFF5DF", roughness=0.1, emission_hex="#FFF5DF", emission_strength=0.6)
    mat_taillight = make_mat("MAT_Car_Taillight", "#D92626", roughness=0.2, emission_hex="#FF2222", emission_strength=0.5)
    mat_driver = make_mat("MAT_Driver_Dummy", "#3A404A", roughness=0.7)

    car_root = bpy.data.objects.new("CAR_ROOT", None)
    car_root.location = (0.0, -14.0, 0.0)
    link_obj(car_root, col)

    car_body = bpy.data.objects.new("CAR_BODY", None)
    car_body.location = (0.0, 0.0, 0.0)
    car_body.parent = car_root
    link_obj(car_body, col)

    # Lower chassis (4.0m long x 1.70m wide x 0.58m tall, Z = 0.28..0.86)
    chassis = create_box("Car_Chassis", (1.68, 3.92, 0.56), (0.0, 0.0, 0.56), col, mat_paint, bevel=0.10)
    chassis.parent = car_body

    # Cabin upper (set back slightly, Y=-0.15, length 1.95m, width 1.46m, Z=0.84..1.42)
    cabin_roof = create_box("Car_Cabin_Roof", (1.42, 1.75, 0.10), (0.0, -0.15, 1.38), col, mat_paint, bevel=0.04)
    cabin_roof.parent = car_body

    # Glass greenhouse (slightly inset)
    greenhouse = create_box("Car_Glass_Cabin", (1.38, 1.88, 0.50), (0.0, -0.12, 1.10), col, mat_glass, bevel=0.05)
    greenhouse.parent = car_body

    # Pillars
    for px in (-0.67, 0.67):
        for py in (-0.98, 0.72):
            pil = create_box(f"Car_Pillar_{px}_{py}", (0.07, 0.09, 0.52), (px, py, 1.10), col, mat_paint)
            pil.parent = car_body
        # B-pillar only on left (-X) since right (+X) has openable door
        if px < 0:
            bpil = create_box("Car_Pillar_B_L", (0.07, 0.09, 0.52), (px, -0.15, 1.10), col, mat_paint)
            bpil.parent = car_body

    # Bumpers & Grille
    b_front = create_box("Car_Bumper_F", (1.72, 0.16, 0.18), (0.0, 1.98, 0.36), col, mat_bumper, bevel=0.04)
    b_front.parent = car_body
    b_rear = create_box("Car_Bumper_R", (1.72, 0.16, 0.18), (0.0, -1.98, 0.36), col, mat_bumper, bevel=0.04)
    b_rear.parent = car_body
    grille = create_box("Car_Grille", (0.75, 0.05, 0.22), (0.0, 1.97, 0.58), col, mat_dark, bevel=0.02)
    grille.parent = car_body

    # Headlights & Taillights
    for sx in (-0.58, 0.58):
        hl = create_cylinder(f"Car_Headlight_{sx}", 0.11, 0.06, (sx, 1.96, 0.64), col, mat_headlight,
                             segs=14, rot_euler=(math.radians(90), 0.0, 0.0))
        hl.parent = car_body
        tl = create_box(f"Car_Taillight_{sx}", (0.22, 0.05, 0.12), (sx, -1.96, 0.66), col, mat_taillight, bevel=0.01)
        tl.parent = car_body

    # Side Mirrors
    for sx in (-0.90, 0.90):
        mir = create_box(f"Car_Mirror_{sx}", (0.14, 0.10, 0.09), (sx, 0.58, 0.90), col, mat_bumper, bevel=0.02)
        mir.parent = car_body

    # Interior (Dashboard, Steering Wheel, Seats)
    dash = create_box("Car_Dash", (1.32, 0.35, 0.24), (0.0, 0.55, 0.78), col, mat_dark)
    dash.parent = car_body
    steer = create_cylinder("Car_Steering", 0.16, 0.03, (0.36, 0.38, 0.88), col, mat_dark,
                            segs=14, rot_euler=(math.radians(65), 0.0, 0.0))
    steer.parent = car_body
    for sx in (-0.36, 0.36):
        seat = create_box(f"Car_Seat_{sx}", (0.44, 0.44, 0.58), (sx, -0.05, 0.72), col, mat_interior, bevel=0.03)
        seat.parent = car_body
    rear_seat = create_box("Car_Seat_Rear", (1.20, 0.44, 0.55), (0.0, -0.72, 0.72), col, mat_interior, bevel=0.03)
    rear_seat.parent = car_body

    # OBJ_Driver_Dummy (seated at X = +0.36, Y = -0.02)
    drv_root = bpy.data.objects.new("OBJ_Driver_Dummy", None)
    drv_root.location = (0.36, -0.02, 0.65)
    drv_root.parent = car_body
    link_obj(drv_root, col)
    d_torso = create_box("Driver_Torso", (0.34, 0.22, 0.46), (0.0, 0.0, 0.26), col, mat_driver, bevel=0.04)
    d_torso.parent = drv_root
    d_head = create_cylinder("Driver_Head", 0.11, 0.22, (0.0, 0.02, 0.60), col, mat_driver, segs=12)
    d_head.parent = drv_root
    for ax in (-0.18, 0.18):
        d_arm = create_box(f"Driver_Arm_{ax}", (0.08, 0.34, 0.08), (ax, 0.18, 0.30), col, mat_driver, bevel=0.02)
        d_arm.parent = drv_root

    # Door_Driver (on +X side facing Pos Jaga, pivot at front hinge (0.85, 0.55, 0.62))
    door_pivot = bpy.data.objects.new("Door_Driver", None)
    door_pivot.location = (0.85, 0.55, 0.62)
    door_pivot.parent = car_body
    link_obj(door_pivot, col)

    door_panel = create_box("Door_Driver_Panel", (0.06, 0.90, 0.54), (0.0, -0.45, -0.05), col, mat_paint, bevel=0.02)
    door_panel.parent = door_pivot
    door_frame = create_box("Door_Driver_Frame", (0.04, 0.86, 0.46), (0.0, -0.45, 0.42), col, mat_glass, bevel=0.01)
    door_frame.parent = door_pivot

    # 4 Wheels (radius 0.32m, width 0.22m, origin at wheel center)
    wheel_coords = [
        ("Wheel_FL", -0.78, 1.25, 0.32),
        ("Wheel_FR", 0.78, 1.25, 0.32),
        ("Wheel_RL", -0.78, -1.25, 0.32),
        ("Wheel_RR", 0.78, -1.25, 0.32),
    ]
    for wname, wx, wy, wz in wheel_coords:
        w_root = bpy.data.objects.new(wname, None)
        w_root.location = (wx, wy, wz)
        w_root.parent = car_root
        link_obj(w_root, col)

        tire = create_cylinder(wname + "_Tire", 0.32, 0.22, (0, 0, 0), col, mat_tire,
                               segs=20, rot_euler=(0.0, math.radians(90), 0.0))
        tire.parent = w_root
        rim = create_cylinder(wname + "_Rim", 0.19, 0.23, (0, 0, 0), col, mat_rim,
                              segs=16, rot_euler=(0.0, math.radians(90), 0.0))
        rim.parent = w_root


# ---------------------------------------------------------------------------
# 3. OBJ_Satpam + RIG_Satpam (COL_Hero)
# ---------------------------------------------------------------------------
def build_satpam(col: bpy.types.Collection) -> None:
    mat_shirt = make_mat("MAT_Satpam_Shirt", "#D8CFAF", roughness=0.85, specular=0.2, sheen=0.1)
    mat_green = make_mat("MAT_Satpam_Green", "#244032", roughness=0.85, specular=0.2, sheen=0.1)
    mat_tie = make_mat("MAT_Satpam_Tie", "#2B4C3B", roughness=0.8, specular=0.2, sheen=0.1)
    mat_skin = make_mat("MAT_Satpam_Skin", "#E2B49A", roughness=0.65, sss=0.1)
    mat_hair = make_mat("MAT_Satpam_Hair", "#2B211B", roughness=0.75)
    mat_gold = make_mat("MAT_Satpam_Gold", "#D4AF37", roughness=0.25, metallic=0.9)
    mat_leather = make_mat("MAT_Satpam_Leather", "#2E2018", roughness=0.45, specular=0.4)
    mat_ht = make_mat("MAT_Satpam_HT", "#1D1F21", roughness=0.5)
    mat_eye = make_mat("MAT_Satpam_Eye", "#181412", roughness=0.2)

    # Create Armature RIG_Satpam in T-Pose (facing -Y)
    arm_data = bpy.data.armatures.new("RIG_Satpam_Data")
    arm_obj = bpy.data.objects.new("RIG_Satpam", arm_data)
    arm_obj.location = (2.1, -0.8, 0.15)
    arm_obj.rotation_euler = (0.0, 0.0, math.radians(-90.0))  # Facing -X toward incoming lane
    link_obj(arm_obj, col)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name: str, head: tuple[float, float, float], tail: tuple[float, float, float],
                 parent_name: str | None = None, connected: bool = False):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = connected
        return b

    add_bone("Root", (0, 0, 0), (0, -0.25, 0))
    add_bone("Pelvis", (0, 0, 0.90), (0, 0, 1.04), "Root")
    add_bone("Spine", (0, 0, 1.04), (0, 0, 1.24), "Pelvis", True)
    add_bone("Chest", (0, 0, 1.24), (0, 0, 1.44), "Spine", True)
    add_bone("Neck", (0, 0, 1.44), (0, 0, 1.52), "Chest", True)
    add_bone("Head", (0, 0, 1.52), (0, 0, 1.74), "Neck", True)

    # Left Arm (+X in local space when facing -Y)
    add_bone("Shoulder_L", (0.05, 0, 1.40), (0.18, 0, 1.40), "Chest")
    add_bone("UpperArm_L", (0.18, 0, 1.40), (0.45, 0, 1.40), "Shoulder_L", True)
    add_bone("Forearm_L", (0.45, 0, 1.40), (0.70, 0, 1.40), "UpperArm_L", True)
    add_bone("Hand_L", (0.70, 0, 1.40), (0.82, 0, 1.40), "Forearm_L", True)

    # Right Arm (-X in local space when facing -Y)
    add_bone("Shoulder_R", (-0.05, 0, 1.40), (-0.18, 0, 1.40), "Chest")
    add_bone("UpperArm_R", (-0.18, 0, 1.40), (-0.45, 0, 1.40), "Shoulder_R", True)
    add_bone("Forearm_R", (-0.45, 0, 1.40), (-0.70, 0, 1.40), "UpperArm_R", True)
    add_bone("Hand_R", (-0.70, 0, 1.40), (-0.82, 0, 1.40), "Forearm_R", True)

    # Legs
    for side, sx in (("L", 0.11), ("R", -0.11)):
        add_bone(f"Thigh_{side}", (sx, 0, 0.90), (sx, 0, 0.50), "Pelvis")
        add_bone(f"Shin_{side}", (sx, 0, 0.50), (sx, 0, 0.10), f"Thigh_{side}", True)
        add_bone(f"Foot_{side}", (sx, 0, 0.10), (sx, -0.14, 0.02), f"Shin_{side}", True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Helper to attach modular body mesh parts cleanly via ARMATURE modifier + Vertex Group
    def attach_part(name: str, bone_name: str, size: tuple[float, float, float],
                    local_pos: tuple[float, float, float], mat: bpy.types.Material,
                    shape: str = "BOX", bevel: float = 0.02) -> bpy.types.Object:
        if shape == "CYL":
            obj = create_cylinder(name, size[0], size[2], local_pos, col, mat, segs=14)
        else:
            obj = create_box(name, size, local_pos, col, mat, bevel=bevel)
        obj.parent = arm_obj
        vg = obj.vertex_groups.new(name=bone_name)
        vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
        mod = obj.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_obj
        return obj

    # Torso & Shirt
    attach_part("Satpam_Pelvis", "Pelvis", (0.32, 0.20, 0.18), (0, 0, 0.96), mat_green, bevel=0.03)
    attach_part("Satpam_Spine", "Spine", (0.30, 0.19, 0.24), (0, 0, 1.14), mat_shirt, bevel=0.03)
    attach_part("Satpam_Chest", "Chest", (0.36, 0.22, 0.24), (0, 0, 1.34), mat_shirt, bevel=0.03)
    attach_part("Satpam_Tie", "Chest", (0.06, 0.03, 0.28), (0, -0.115, 1.28), mat_tie, bevel=0.005)
    attach_part("Satpam_Neck", "Neck", (0.055, 0.055, 0.12), (0, 0, 1.48), mat_skin, shape="CYL")

    # Head with Shape Keys (Basis, Smile, Blink)
    head_mesh = bpy.data.meshes.new("Satpam_Head_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.115)
    bmesh.ops.scale(bm, vec=(0.95, 1.0, 1.12), verts=bm.verts)
    bm.to_mesh(head_mesh)
    bm.free()
    head_obj = bpy.data.objects.new("Satpam_Head", head_mesh)
    head_obj.data.materials.append(mat_skin)
    for p in head_obj.data.polygons:
        p.use_smooth = True
    link_obj(head_obj, col)
    head_obj.location = (0, 0, 1.63)
    head_obj.parent = arm_obj
    vg_head = head_obj.vertex_groups.new(name="Head")
    vg_head.add([v.index for v in head_obj.data.vertices], 1.0, "REPLACE")
    mod_head = head_obj.modifiers.new("Armature", "ARMATURE")
    mod_head.object = arm_obj

    # Shape Keys: Basis, Smile, Blink
    head_obj.shape_key_add(name="Basis")
    sk_smile = head_obj.shape_key_add(name="Smile")
    for i, v in enumerate(head_obj.data.vertices):
        if v.co.y < -0.05 and v.co.z < -0.02:
            sk_smile.data[i].co.z += 0.008 * abs(v.co.x) * 8.0
    sk_blink = head_obj.shape_key_add(name="Blink")
    for i, v in enumerate(head_obj.data.vertices):
        if v.co.y < -0.05 and 0.01 < v.co.z < 0.05:
            sk_blink.data[i].co.z -= 0.004

    # Hair, Eyes, Mouth
    attach_part("Satpam_Hair", "Head", (0.21, 0.21, 0.12), (0, 0.02, 1.69), mat_hair, bevel=0.04)
    for ex in (-0.042, 0.042):
        attach_part(f"Satpam_Eye_{ex}", "Head", (0.016, 0.016, 0.025), (ex, -0.105, 1.64), mat_eye, shape="CYL")

    # Modular Accessories
    # Acc_Topi_Pet -> Head
    attach_part("Acc_Topi_Pet_Crown", "Head", (0.23, 0.24, 0.09), (0, -0.01, 1.75), mat_green, bevel=0.03)
    attach_part("Acc_Topi_Pet_Visor", "Head", (0.20, 0.12, 0.02), (0, -0.13, 1.71), mat_leather, bevel=0.005)
    attach_part("Acc_Topi_Pet_Badge", "Head", (0.04, 0.02, 0.04), (0, -0.135, 1.75), mat_gold, bevel=0.005)

    # Acc_Lencana_Dada -> Chest
    attach_part("Acc_Lencana_Dada", "Chest", (0.045, 0.02, 0.055), (0.09, -0.12, 1.35), mat_gold, bevel=0.005)

    # Acc_Sabuk_HT -> Pelvis
    attach_part("Acc_Sabuk", "Pelvis", (0.335, 0.215, 0.045), (0, 0, 1.00), mat_leather, bevel=0.008)
    attach_part("Acc_Sabuk_Gesper", "Pelvis", (0.06, 0.02, 0.05), (0, -0.115, 1.00), mat_gold, bevel=0.004)
    attach_part("Acc_Sabuk_HT", "Pelvis", (0.04, 0.06, 0.12), (0.18, -0.02, 0.98), mat_ht, bevel=0.008)
    attach_part("Acc_Sabuk_HT_Ant", "Pelvis", (0.01, 0.01, 0.10), (0.18, 0.0, 1.08), mat_ht, shape="CYL")

    # Arms (T-Pose along X)
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        attach_part(f"Satpam_UpperArm_{side}", f"UpperArm_{side}", (0.27, 0.09, 0.09), (sgn * 0.315, 0, 1.40), mat_shirt, bevel=0.02)
        attach_part(f"Satpam_Forearm_{side}", f"Forearm_{side}", (0.25, 0.08, 0.08), (sgn * 0.575, 0, 1.40), mat_shirt, bevel=0.02)
        attach_part(f"Satpam_Hand_{side}", f"Hand_{side}", (0.12, 0.07, 0.05), (sgn * 0.76, 0, 1.40), mat_skin, bevel=0.015)

    # Legs & Boots
    for side, sx in (("L", 0.11), ("R", -0.11)):
        attach_part(f"Satpam_Thigh_{side}", f"Thigh_{side}", (0.13, 0.13, 0.40), (sx, 0, 0.70), mat_green, bevel=0.025)
        attach_part(f"Satpam_Shin_{side}", f"Shin_{side}", (0.11, 0.11, 0.40), (sx, 0, 0.30), mat_green, bevel=0.02)
        attach_part(f"Satpam_Boot_{side}", f"Foot_{side}", (0.12, 0.24, 0.10), (sx, -0.05, 0.05), mat_leather, bevel=0.02)


def main() -> None:
    build_palang_portal(bpy.data.collections["COL_Props"])
    col_hero = bpy.data.collections["COL_Hero"]
    build_mobil_sedan(col_hero)
    build_satpam(col_hero)
    print("Props & Hero assets built successfully.")


if __name__ == "__main__":
    main()
