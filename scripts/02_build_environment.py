"""Build COL_Environment: Road, STOP Markings, Sidewalks, Pos Jaga, Fence, Vegetation & BG Buildings."""
import bpy
import bmesh
import math
from mathutils import Vector


def hex_to_rgba(h: str, a: float = 1.0) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    # Convert sRGB hex to linear
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), a)


def make_pbr_mat(name: str, hex_color: str, roughness: float = 0.7, metallic: float = 0.0,
                 transmission: float = 0.0, ior: float = 1.45, coat: float = 0.0,
                 coat_rough: float = 0.1, emission_hex: str | None = None,
                 emission_strength: float = 0.0, bump_noise_scale: float = 0.0,
                 bump_strength: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    rgba = hex_to_rgba(hex_color)
    mat.diffuse_color = rgba
    if "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = rgba
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metallic
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if emission_hex and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = hex_to_rgba(emission_hex)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if bump_noise_scale > 0.0:
        n_tex = nt.nodes.new("ShaderNodeTexNoise")
        n_tex.inputs["Scale"].default_value = bump_noise_scale
        n_tex.inputs["Detail"].default_value = 6.0
        n_bump = nt.nodes.new("ShaderNodeBump")
        n_bump.inputs["Strength"].default_value = bump_strength
        nt.links.new(n_tex.outputs["Fac"], n_bump.inputs["Height"])
        nt.links.new(n_bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def link_obj(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_box(name: str, size: tuple[float, float, float], loc: tuple[float, float, float],
            col: bpy.types.Collection, mat: bpy.types.Material | None = None,
            bevel: float = 0.0) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    if mat:
        obj.data.materials.append(mat)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return link_obj(obj, col)


def add_capsule_prism(name: str, width_x: float, length_y: float, height_z: float,
                      loc: tuple[float, float, float], col: bpy.types.Collection,
                      mat: bpy.types.Material, bevel: float = 0.03, segs: int = 16) -> bpy.types.Object:
    """Create a stadium/capsule-shaped prism extruded along Z (base at Z=0 local)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    r = width_x * 0.5
    straight_half = max(0.05, length_y * 0.5 - r)
    pts = []
    # Top semicircle (+Y)
    for i in range(segs + 1):
        ang = math.pi * i / segs
        pts.append((r * math.cos(ang), straight_half + r * math.sin(ang), 0.0))
    # Bottom semicircle (-Y)
    for i in range(segs + 1):
        ang = math.pi + math.pi * i / segs
        pts.append((r * math.cos(ang), -straight_half + r * math.sin(ang), 0.0))
    verts = [bm.verts.new(p) for p in pts]
    face = bm.faces.new(verts)
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    top_verts = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top_verts, vec=(0.0, 0.0, height_z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    for p in obj.data.polygons:
        p.use_smooth = True
    return link_obj(obj, col)


def build_road_and_sidewalks(col: bpy.types.Collection) -> None:
    mat_asphalt = make_pbr_mat("MAT_Aspal", "#3A3D40", roughness=0.8, bump_noise_scale=35.0, bump_strength=0.05)
    mat_concrete = make_pbr_mat("MAT_Trotoar", "#B8B4AC", roughness=0.85)
    mat_white = make_pbr_mat("MAT_Marka_Putih", "#EFEFEF", roughness=0.7)

    # Road: 2 lanes (X from -3.5 to +1.85? Actually center island at X=+3.2 width 2.4 -> X=+2.0..+4.4)
    # Left lane (incoming): X in [-1.8, +2.0] (width ~3.8m, center X=0.0), Right lane (outgoing): X in [+4.4, +8.2]
    # Total road width 11.5m centered at X=+3.0, Y from -20 to +25 (length 45m, center Y=+2.5)
    add_box("OBJ_Jalan", (11.6, 45.0, 0.04), (3.0, 2.5, -0.02), col, mat_asphalt)

    # Center island (Pulau Jalan): X=+3.2, Y=0.0, width 2.4, length 5.6, height 0.15
    add_capsule_prism("OBJ_Trotoar_Pulau", 2.4, 5.6, 0.15, (3.2, 0.0, 0.0), col, mat_concrete, bevel=0.03)

    # Outer Sidewalks (left at X=-3.55 width 1.5, right at X=+9.55 width 1.5)
    add_box("OBJ_Trotoar_Kiri", (1.5, 45.0, 0.15), (-3.55, 2.5, 0.075), col, mat_concrete, bevel=0.02)
    add_box("OBJ_Trotoar_Kanan", (1.5, 45.0, 0.15), (9.55, 2.5, 0.075), col, mat_concrete, bevel=0.02)

    # White STOP line & text at Y=-0.5m, Z=0.005m
    add_box("OBJ_Marka_Line_In", (3.2, 0.25, 0.006), (0.0, -0.2, 0.005), col, mat_white)
    add_box("OBJ_Marka_Line_Out", (3.2, 0.25, 0.006), (6.4, -0.2, 0.005), col, mat_white)

    for idx, x_pos in enumerate((0.0, 6.4)):
        txt_data = bpy.data.curves.new(f"OBJ_Marka_STOP_{idx}_Curve", type="FONT")
        txt_data.body = "STOP"
        txt_data.align_x = "CENTER"
        txt_data.align_y = "CENTER"
        txt_data.size = 0.95
        txt_data.extrude = 0.003
        txt_obj = bpy.data.objects.new(f"OBJ_Marka_STOP_{idx}", txt_data)
        txt_obj.location = (x_pos, -1.1, 0.005)
        txt_obj.data.materials.append(mat_white)
        link_obj(txt_obj, col)


def build_pos_jaga(col: bpy.types.Collection) -> None:
    mat_green = make_pbr_mat("MAT_Pos_Hijau", "#2B4C3B", roughness=0.55)
    mat_cream = make_pbr_mat("MAT_Pos_Krem", "#E8DEC8", roughness=0.75)
    mat_glass = make_pbr_mat("MAT_Pos_Kaca", "#C8D6CE", roughness=0.08, transmission=0.8, ior=1.45)
    mat_dark = make_pbr_mat("MAT_Pos_Interior", "#303336", roughness=0.6)
    mat_metal = make_pbr_mat("MAT_Pos_Metal", "#B8BDC2", roughness=0.3, metallic=0.85)

    px, py, pz = 3.2, 0.0, 0.15
    parent = bpy.data.objects.new("OBJ_Pos_Jaga", None)
    parent.location = (px, py, pz)
    link_obj(parent, col)

    # Plinth base (height 0.15)
    plint = add_capsule_prism("Pos_Plint", 2.15, 2.95, 0.15, (0, 0, 0), col, mat_green, bevel=0.02)
    plint.parent = parent

    # Lower cream wall (0.15 to 1.05)
    wall_low = add_capsule_prism("Pos_Dinding_Bawah", 2.05, 2.85, 0.90, (0, 0, 0.15), col, mat_cream, bevel=0.02)
    wall_low.parent = parent

    # Curved glass window band (1.05 to 2.05)
    win = add_capsule_prism("Pos_Jendela", 1.98, 2.78, 1.00, (0, 0, 1.05), col, mat_glass, bevel=0.01)
    win.parent = parent

    # Window mullions (4 vertical green pillars around)
    for idx, (mx, my) in enumerate([(-0.98, -0.7), (-0.98, 0.7), (0.98, -0.7), (0.98, 0.7), (0.0, -1.38), (0.0, 1.38)]):
        mul = add_box(f"Pos_Mullion_{idx}", (0.08, 0.08, 1.02), (mx, my, 1.55), col, mat_green)
        mul.parent = parent

    # Upper cream fascia (2.05 to 2.25)
    wall_top = add_capsule_prism("Pos_Dinding_Atas", 2.08, 2.88, 0.20, (0, 0, 2.05), col, mat_cream, bevel=0.02)
    wall_top.parent = parent

    # Green curved roof (2.25 to 2.60)
    roof = add_capsule_prism("Pos_Atap", 2.35, 3.15, 0.35, (0, 0, 2.25), col, mat_green, bevel=0.08)
    roof.parent = parent

    # Door on left side (-X facing incoming lane)
    door = add_box("Pos_Pintu", (0.08, 0.85, 1.95), (-1.02, 0.0, 1.12), col, mat_green, bevel=0.01)
    door.parent = parent
    handle = add_box("Pos_Pintu_Handle", (0.06, 0.14, 0.04), (-1.08, -0.28, 1.05), col, mat_metal)
    handle.parent = parent

    # Simple Interior Desk & Chair
    desk = add_box("Pos_Interior_Meja", (0.65, 1.25, 0.06), (0.35, 0.0, 0.82), col, mat_cream)
    desk.parent = parent
    chair = add_box("Pos_Interior_Kursi", (0.45, 0.45, 0.55), (-0.15, 0.0, 0.55), col, mat_dark)
    chair.parent = parent


def build_supporting(col: bpy.types.Collection) -> None:
    mat_fence = make_pbr_mat("MAT_Pagar_Besi", "#4A554E", roughness=0.45, metallic=0.6)
    mat_bush1 = make_pbr_mat("MAT_Semak_1", "#5E7A47", roughness=0.85)
    mat_bush2 = make_pbr_mat("MAT_Semak_2", "#738F58", roughness=0.85)
    mat_trunk = make_pbr_mat("MAT_Batang_Pohon", "#5C4636", roughness=0.9)
    mat_grass = make_pbr_mat("MAT_Rumput", "#526B3D", roughness=0.9)
    mat_bg = make_pbr_mat("MAT_BG_Building", "#EDE9E0", roughness=0.9)

    # Grass strips outside sidewalks
    add_box("OBJ_Rumput_Kiri", (16.0, 45.0, 0.12), (-12.3, 2.5, 0.06), col, mat_grass)
    add_box("OBJ_Rumput_Kanan", (16.0, 45.0, 0.12), (18.3, 2.5, 0.06), col, mat_grass)

    # Modular Iron Fence (left & right of gate at Y = 0.5m)
    for side, start_x, count in [("Kiri", -4.4, 5), ("Kanan", 10.4, 5)]:
        sign = -1.0 if side == "Kiri" else 1.0
        for i in range(count):
            cx = start_x + sign * (i * 2.0 + 1.0)
            post = add_box(f"OBJ_Pagar_Post_{side}_{i}", (0.10, 0.10, 1.35), (cx - sign * 0.95, 0.5, 0.80), col, mat_fence)
            rail_t = add_box(f"OBJ_Pagar_RailT_{side}_{i}", (2.0, 0.06, 0.06), (cx, 0.5, 1.30), col, mat_fence)
            rail_b = add_box(f"OBJ_Pagar_RailB_{side}_{i}", (2.0, 0.06, 0.06), (cx, 0.5, 0.30), col, mat_fence)
            for j in range(-3, 4):
                add_box(f"OBJ_Pagar_Bar_{side}_{i}_{j}", (0.04, 0.04, 1.0), (cx + j * 0.25, 0.5, 0.80), col, mat_fence)

    # Bushes along sidewalks
    bush_coords = [(-4.8, -6.0, 0.65), (-4.9, -3.5, 0.75), (-4.7, 2.5, 0.7), (-4.9, 6.5, 0.8),
                   (10.8, -5.0, 0.7), (10.9, -2.0, 0.65), (10.7, 3.0, 0.8), (10.8, 7.5, 0.7)]
    for idx, (bx, by, rad) in enumerate(bush_coords):
        mesh = bpy.data.meshes.new(f"OBJ_Bush_{idx}_Mesh")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad)
        bmesh.ops.scale(bm, vec=(1.2, 1.1, 0.75), verts=bm.verts)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"OBJ_Bush_{idx}", mesh)
        obj.location = (bx, by, 0.12 + rad * 0.45)
        obj.data.materials.append(mat_bush1 if idx % 2 == 0 else mat_bush2)
        for p in obj.data.polygons:
            p.use_smooth = True
        link_obj(obj, col)

    # Stylized Trees
    tree_coords = [(-6.5, -8.5), (-6.8, 4.5), (-6.2, 12.0), (12.2, -7.0), (12.5, 5.5), (12.0, 14.0)]
    for idx, (tx, ty) in enumerate(tree_coords):
        # Trunk
        t_mesh = bpy.data.meshes.new(f"OBJ_Tree_Trunk_{idx}_Mesh")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=0.20, radius2=0.12, depth=2.0)
        bm.to_mesh(t_mesh)
        bm.free()
        trunk = bpy.data.objects.new(f"OBJ_Tree_Trunk_{idx}", t_mesh)
        trunk.location = (tx, ty, 1.12)
        trunk.data.materials.append(mat_trunk)
        for p in trunk.data.polygons:
            p.use_smooth = True
        link_obj(trunk, col)

        # Crown
        c_mesh = bpy.data.meshes.new(f"OBJ_Tree_Crown_{idx}_Mesh")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.25)
        bmesh.ops.scale(bm, vec=(1.05, 1.05, 1.25), verts=bm.verts)
        bm.to_mesh(c_mesh)
        bm.free()
        crown = bpy.data.objects.new(f"OBJ_Tree_Crown_{idx}", c_mesh)
        crown.location = (tx, ty, 3.0)
        crown.data.materials.append(mat_bush2 if idx % 2 == 0 else mat_bush1)
        for p in crown.data.polygons:
            p.use_smooth = True
        link_obj(crown, col)

    # Background Horizon Buildings (Y = 22..35m)
    bg_specs = [
        ("OBJ_BG_Building_1", (10.0, 8.0, 8.5), (-9.0, 26.0, 4.25)),
        ("OBJ_BG_Building_2", (12.0, 9.0, 10.0), (14.5, 29.0, 5.0)),
        ("OBJ_BG_Building_3", (14.0, 7.0, 7.0), (3.0, 34.0, 3.5)),
    ]
    for name, size, loc in bg_specs:
        add_box(name, size, loc, col, mat_bg, bevel=0.05)


def main() -> None:
    col = bpy.data.collections["COL_Environment"]
    build_road_and_sidewalks(col)
    build_pos_jaga(col)
    build_supporting(col)
    print("COL_Environment built successfully.")


if __name__ == "__main__":
    main()
