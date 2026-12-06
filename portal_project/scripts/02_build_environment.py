import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

PROJECT_ROOT = r"d:\gim\blender\portal_project"
BLENDS_DIR = os.path.join(PROJECT_ROOT, "blends")


def get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def clear_collection_objects(col_name):
    col = bpy.data.collections.get(col_name)
    if not col:
        return
    for obj in list(col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def get_mat_slot(mat_slots, mat_name):
    if mat_name not in mat_slots:
        mat_slots[mat_name] = len(mat_slots)
    return mat_slots[mat_name]


def add_box(bm, mat_slots, center, size, mat_name, bevel=0.0):
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.scale(bm, verts=verts, vec=size)
    bmesh.ops.translate(bm, verts=verts, vec=center)
    vset = set(verts)
    if bevel > 0.0:
        edges = [e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        res = bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect="EDGES")
        for g in res.get("verts", []):
            vset.add(g)
    m_idx = get_mat_slot(mat_slots, mat_name)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = m_idx
    return verts


def finalize_obj(name, bm, mat_slots, col, location=(0, 0, 0), smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for mat_name, _ in sorted(mat_slots.items(), key=lambda kv: kv[1]):
        mesh.materials.append(bpy.data.materials[mat_name])
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    col.objects.link(obj)
    return obj


def create_rounded_rect_loop(bm, cx, cy, z, half_x, half_y, radius, seg_per_corner=4):
    corners = [
        (cx + half_x - radius, cy + half_y - radius, 0.0),
        (cx - half_x + radius, cy + half_y - radius, math.pi * 0.5),
        (cx - half_x + radius, cy - half_y + radius, math.pi),
        (cx + half_x - radius, cy - half_y + radius, math.pi * 1.5),
    ]
    verts = []
    for ox, oy, start_ang in corners:
        for s in range(seg_per_corner + 1):
            ang = start_ang + (math.pi * 0.5) * (s / seg_per_corner)
            verts.append(bm.verts.new((ox + math.cos(ang) * radius, oy + math.sin(ang) * radius, z)))
    return verts


def add_rounded_prism(bm, mat_slots, cx, cy, z0, z1, half_x, half_y, radius, mat_name, seg_per_corner=4):
    v_bot = create_rounded_rect_loop(bm, cx, cy, z0, half_x, half_y, radius, seg_per_corner)
    v_top = create_rounded_rect_loop(bm, cx, cy, z1, half_x, half_y, radius, seg_per_corner)
    faces = [bm.faces.new(list(reversed(v_bot))), bm.faces.new(v_top)]
    n = len(v_bot)
    for i in range(n):
        ni = (i + 1) % n
        faces.append(bm.faces.new((v_bot[i], v_bot[ni], v_top[ni], v_top[i])))
    m_idx = get_mat_slot(mat_slots, mat_name)
    for f in faces:
        f.material_index = m_idx


def build_ground_and_roads(col_jalan):
    # 1. Tanah rumput
    bm = bmesh.new()
    ms = {}
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=55.0)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(2.0, 2.0, -0.055))
    m_idx = get_mat_slot(ms, "rumput")
    for f in bm.faces:
        f.material_index = m_idx
    finalize_obj("tanah", bm, ms, col_jalan)

    # 2. Aspal jalan lurus + belokan (+X) digabung rapi tanpa z-fighting
    bm = bmesh.new()
    ms = {}
    # Jalan lurus top di Z = 0.0
    v1 = bm.verts.new((-2.1, -16.0, 0.0))
    v2 = bm.verts.new((2.1, -16.0, 0.0))
    v3 = bm.verts.new((2.1, 26.0, 0.0))
    v4 = bm.verts.new((-2.1, 26.0, 0.0))
    f_top = bm.faces.new((v1, v2, v3, v4))
    res = bmesh.ops.extrude_face_region(bm, geom=[f_top])
    ext_v = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=ext_v, vec=(0.0, 0.0, -0.05))

    # Jalan belok kanan (+X) top di Z = -0.004 supaya 100% bebas z-fighting
    steps = 16
    half_w = 2.1
    p0 = Vector((0.0, -3.5))
    p1 = Vector((0.0, -9.2))
    p2 = Vector((16.5, -10.5))
    left_v, right_v = [], []
    for i in range(steps + 1):
        t = i / steps
        pos = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
        tang = (2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)).normalized()
        nr = Vector((-tang.y, tang.x))
        right_v.append(bm.verts.new((pos.x + nr.x * half_w, pos.y + nr.y * half_w, -0.004)))
        left_v.append(bm.verts.new((pos.x - nr.x * half_w, pos.y - nr.y * half_w, -0.004)))
    top_f = [bm.faces.new((left_v[i], right_v[i], right_v[i + 1], left_v[i + 1])) for i in range(steps)]
    res = bmesh.ops.extrude_face_region(bm, geom=top_f)
    ext_v = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=ext_v, vec=(0.0, 0.0, -0.048))

    m_idx = get_mat_slot(ms, "aspal")
    for f in bm.faces:
        f.material_index = m_idx
    finalize_obj("aspal", bm, ms, col_jalan)

    # 3. Garis tepi jalan putih
    bm = bmesh.new()
    ms = {}
    add_box(bm, ms, (-1.96, 11.25, 0.003), (0.08, 29.5, 0.006), "garis putih")
    add_box(bm, ms, (1.96, 11.25, 0.003), (0.08, 29.5, 0.006), "garis putih")
    finalize_obj("garis jalan", bm, ms, col_jalan)

    # 4. Tulisan STOP
    bm = bmesh.new()
    ms = {}
    v1 = bm.verts.new((-1.4, -0.6, 0.0))
    v2 = bm.verts.new((1.4, -0.6, 0.0))
    v3 = bm.verts.new((1.4, 0.6, 0.0))
    v4 = bm.verts.new((-1.4, 0.6, 0.0))
    f = bm.faces.new((v1, v2, v3, v4))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        loop[uv_layer].uv = uv
    f.material_index = get_mat_slot(ms, "marka stop")
    finalize_obj("tulisan stop", bm, ms, col_jalan, location=(0.0, 1.35, 0.008))

    # 5. Trotoar kiri + pulau pos jaga
    bm = bmesh.new()
    ms = {}
    add_box(bm, ms, (-3.05, 5.0, 0.075), (1.9, 40.0, 0.15), "beton", bevel=0.03)
    finalize_obj("trotoar", bm, ms, col_jalan)

    bm = bmesh.new()
    ms = {}
    cx, cy, rx, ry, segs = 3.6, 0.1, 1.45, 2.4, 24
    vb, vt = [], []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        sx = math.copysign(abs(ca) ** 0.45, ca) * rx + cx
        sy = math.copysign(abs(sa) ** 0.45, sa) * ry + cy
        vb.append(bm.verts.new((sx, sy, 0.0)))
        vt.append(bm.verts.new((sx, sy, 0.15)))
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((vb[i], vb[ni], vt[ni], vt[i]))
    top_e = [e for e in bm.edges if all(v.co.z > 0.1 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=top_e, offset=0.03, segments=1, affect="EDGES")
    m_idx = get_mat_slot(ms, "beton")
    for f in bm.faces:
        f.material_index = m_idx
    finalize_obj("pulau pos", bm, ms, col_jalan, smooth=True)


def build_guard_booth(col_pos, origin=(3.6, 0.0, 0.15)):
    """Bangun 1 objek utuh 'pos jaga' dengan origin di dasar tengah pos."""
    bm = bmesh.new()
    ms = {}

    # Lis bawah hijau tua
    add_rounded_prism(bm, ms, 0.0, 0.0, 0.0, 0.20, 0.92, 1.42, 0.45, "hijau tua")
    # Dinding krem (bawah, atas, belakang, samping kanan, pilar sudut kiri)
    add_rounded_prism(bm, ms, 0.0, 0.0, 0.20, 1.00, 0.88, 1.38, 0.42, "dinding pos")
    add_rounded_prism(bm, ms, 0.0, 0.0, 1.85, 2.15, 0.88, 1.38, 0.42, "dinding pos")
    add_box(bm, ms, (0.0, 1.25, 1.42), (1.76, 0.25, 0.86), "dinding pos")
    add_box(bm, ms, (0.78, 0.35, 1.42), (0.20, 1.90, 0.86), "dinding pos")
    add_box(bm, ms, (-0.78, -0.82, 1.42), (0.20, 0.28, 0.86), "dinding pos")
    add_box(bm, ms, (-0.78, 0.95, 1.42), (0.20, 0.65, 0.86), "dinding pos")
    # Kaca jendela melengkung depan
    add_rounded_prism(bm, ms, 0.0, -0.05, 1.00, 1.85, 0.82, 1.28, 0.38, "kaca pos")
    # Rangka vertikal jendela
    for mx, my in ((-0.55, -1.28), (0.55, -1.28), (0.83, -0.65)):
        add_box(bm, ms, (mx, my, 1.42), (0.06, 0.06, 0.88), "hijau tua")
    # Pintu pos menghadap -X
    add_box(bm, ms, (-0.86, 0.15, 1.08), (0.12, 0.88, 1.75), "hijau tua")
    add_box(bm, ms, (-0.89, 0.15, 1.04), (0.08, 0.74, 1.66), "dinding pos")
    add_box(bm, ms, (-0.91, 0.15, 1.42), (0.06, 0.44, 0.52), "kaca pos")
    # Atap hijau tua
    add_rounded_prism(bm, ms, 0.0, 0.0, 2.15, 2.48, 1.04, 1.54, 0.48, "hijau tua")
    add_rounded_prism(bm, ms, 0.0, 0.0, 2.46, 2.55, 0.92, 1.42, 0.42, "hijau tua")

    return finalize_obj("pos jaga", bm, ms, col_pos, location=origin, smooth=True)


def build_barrier_portal(col_pos, box_loc=(2.1, 0.5, 0.0), post_loc=(-2.1, 0.5, 0.0), arm_len=4.30):
    bx, by, bz = box_loc
    px, py, pz = post_loc

    # 1. Boks palang (beton + tutup hijau tua)
    bm = bmesh.new()
    ms = {}
    add_box(bm, ms, (0.0, 0.0, 0.48), (0.40, 0.40, 0.96), "beton", bevel=0.025)
    add_box(bm, ms, (0.0, 0.0, 0.98), (0.42, 0.42, 0.08), "hijau tua")
    box_obj = finalize_obj("boks palang", bm, ms, col_pos, location=(bx, by, bz))

    # 2. Lampu indikator palang
    bm = bmesh.new()
    ms = {}
    ret1 = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.065)
    bmesh.ops.translate(bm, verts=ret1["verts"], vec=(0.0, -0.21, 0.78))
    ret2 = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.065)
    bmesh.ops.translate(bm, verts=ret2["verts"], vec=(-0.21, 0.0, 0.78))
    m_idx = get_mat_slot(ms, "lampu status")
    for f in bm.faces:
        f.material_index = m_idx
    light_obj = finalize_obj("lampu palang", bm, ms, col_pos, location=(bx, by, bz), smooth=True)

    # 3. Tiang penyangga kiri
    bm = bmesh.new()
    ms = {}
    add_box(bm, ms, (0.0, 0.0, 0.44), (0.34, 0.34, 0.88), "beton", bevel=0.02)
    add_box(bm, ms, (0.0, 0.0, 0.89), (0.36, 0.36, 0.06), "hijau tua")
    post_obj = finalize_obj("tiang kiri", bm, ms, col_pos, location=(px, py, pz))

    # 4. Batang palang (origin di pangkal kanan (bx, by, bz + 0.90) untuk rotasi sumbu Y 0 -> +80 deg)
    bm = bmesh.new()
    ms = {}
    add_box(bm, ms, (-arm_len * 0.5 + 0.10, 0.0, 0.0), (arm_len, 0.06, 0.10), "strip palang")
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            u = (co.x + arm_len - 0.10) / 1.2
            v = (co.z + 0.05) / 0.10 if abs(f.normal.y) > 0.5 else (co.y + 0.03) / 0.06
            loop[uv_layer].uv = (u, v)
    # Hub engsel langsung digabung ke objek palang supaya Outliner ringkas
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.085, radius2=0.085, depth=0.14
    )
    bmesh.ops.rotate(bm, verts=ret["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90.0), 3, "X"))
    bmesh.ops.translate(bm, verts=ret["verts"], vec=(0.0, -0.16, 0.0))
    hub_idx = get_mat_slot(ms, "hijau tua")
    hub_v = set(ret["verts"])
    for f in bm.faces:
        if all(v in hub_v for v in f.verts):
            f.material_index = hub_idx
    arm_obj = finalize_obj("palang", bm, ms, col_pos, location=(bx, by, bz + 0.90))
    return box_obj, light_obj, post_obj, arm_obj


def build_fence_unit(col, name, length=2.4, location=(0, 0, 0)):
    bm = bmesh.new()
    ms = {}
    for rz in (0.25, 1.15):
        add_box(bm, ms, (0.0, 0.0, rz), (length, 0.05, 0.05), "besi pagar")
    n = max(2, int(length / 0.35) + 1)
    for i in range(n):
        px = -length * 0.5 + length * (i / (n - 1))
        thick = 0.07 if i in (0, n - 1) else 0.035
        add_box(bm, ms, (px, 0.0, 0.65), (thick, thick, 1.30), "besi pagar")
    return finalize_obj(name, bm, ms, col, location=location)


def build_tree_unit(col, name, location=(0, 0, 0), foliage_mat="daun terang"):
    bm = bmesh.new()
    ms = {}
    ret_t = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=7, radius1=0.22, radius2=0.14, depth=1.5)
    bmesh.ops.translate(bm, verts=ret_t["verts"], vec=(0.0, 0.0, 0.75))
    t_idx = get_mat_slot(ms, "batang kayu")
    t_set = set(ret_t["verts"])
    for f in bm.faces:
        if all(v in t_set for v in f.verts):
            f.material_index = t_idx

    f_idx = get_mat_slot(ms, foliage_mat)
    for ox, oy, oz, rad in ((0.0, 0.0, 2.25, 0.95), (0.45, 0.25, 1.95, 0.65), (-0.4, -0.2, 2.0, 0.70)):
        ret_f = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rad)
        bmesh.ops.translate(bm, verts=ret_f["verts"], vec=(ox, oy, oz))
        f_set = set(ret_f["verts"])
        for f in bm.faces:
            if all(v in f_set for v in f.verts):
                f.material_index = f_idx
    return finalize_obj(name, bm, ms, col, location=location)


def build_decorations(col_dek):
    # 1. Semua pagar kiri & kanan digabung jadi 1 objek 'pagar'
    bm = bmesh.new()
    ms = {}
    for x_start, x_end, y_pos in ((-9.5, -2.3, 0.5), (4.9, 12.0, 0.5)):
        length = abs(x_end - x_start)
        cx = (x_start + x_end) * 0.5
        for rz in (0.25, 1.15):
            add_box(bm, ms, (cx, y_pos, rz), (length, 0.05, 0.05), "besi pagar")
        n = max(2, int(length / 0.35) + 1)
        for i in range(n):
            px = x_start + (x_end - x_start) * (i / (n - 1))
            thick = 0.07 if i in (0, n - 1) else 0.035
            add_box(bm, ms, (px, y_pos, 0.65), (thick, thick, 1.30), "besi pagar")
    finalize_obj("pagar", bm, ms, col_dek)

    # 2. Semua pohon digabung jadi 1 objek 'pohon'
    bm = bmesh.new()
    ms = {}
    tree_positions = [(-5.8, 3.8, 0.0), (-8.2, -1.5, 0.0), (8.2, 4.5, 0.0), (10.5, -2.0, 0.0), (-6.5, 12.0, 0.0)]
    t_idx = get_mat_slot(ms, "batang kayu")
    for idx, (tx, ty, tz) in enumerate(tree_positions):
        ret_t = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=7, radius1=0.22, radius2=0.14, depth=1.5)
        bmesh.ops.translate(bm, verts=ret_t["verts"], vec=(tx, ty, tz + 0.75))
        t_set = set(ret_t["verts"])
        for f in bm.faces:
            if all(v in t_set for v in f.verts):
                f.material_index = t_idx
        f_idx = get_mat_slot(ms, "daun terang" if idx % 2 == 0 else "daun gelap")
        for ox, oy, oz, rad in ((0.0, 0.0, 2.25, 0.95), (0.45, 0.25, 1.95, 0.65), (-0.4, -0.2, 2.0, 0.70)):
            ret_f = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rad)
            bmesh.ops.translate(bm, verts=ret_f["verts"], vec=(tx + ox, ty + oy, tz + oz))
            f_set = set(ret_f["verts"])
            for f in bm.faces:
                if all(v in f_set for v in f.verts):
                    f.material_index = f_idx
    finalize_obj("pohon", bm, ms, col_dek)

    # 3. Semua semak digabung jadi 1 objek 'semak'
    bm = bmesh.new()
    ms = {}
    bush_specs = [
        (-3.2, 2.2, 0.15, 0.45, "daun terang"),
        (-3.5, 3.0, 0.15, 0.55, "daun gelap"),
        (-3.1, 4.0, 0.15, 0.42, "daun terang"),
        (-3.3, 6.8, 0.15, 0.52, "daun gelap"),
        (-3.1, -1.6, 0.15, 0.48, "daun terang"),
        (-4.5, 1.3, 0.0, 0.55, "daun gelap"),
        (-5.6, 1.2, 0.0, 0.48, "daun terang"),
        (5.6, 1.2, 0.0, 0.52, "daun terang"),
        (6.6, 1.3, 0.0, 0.60, "daun gelap"),
        (7.7, 1.1, 0.0, 0.45, "daun terang"),
    ]
    for bx, by, bz, r, mat in bush_specs:
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        bmesh.ops.scale(bm, verts=ret["verts"], vec=(1.15, 1.1, 0.82))
        bmesh.ops.translate(bm, verts=ret["verts"], vec=(bx, by, bz + r * 0.65))
        m_idx = get_mat_slot(ms, mat)
        vset = set(ret["verts"])
        for f in bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = m_idx
    finalize_obj("semak", bm, ms, col_dek)

    # 4. Gedung latar digabung jadi 1 objek 'gedung belakang'
    bm = bmesh.new()
    ms = {}
    for x, y, sx, sy, sz in ((-10.0, 22.0, 12.0, 7.0, 6.5), (11.0, 24.0, 10.0, 8.0, 8.0), (18.0, 14.0, 9.0, 10.0, 5.5)):
        add_box(bm, ms, (x, y, sz * 0.5 - 0.05), (sx, sy, sz), "gedung")
    finalize_obj("gedung belakang", bm, ms, col_dek)


def build_full_environment():
    col_jalan = get_or_create_collection("jalan")
    col_pos = get_or_create_collection("pos & palang")
    col_dek = get_or_create_collection("dekorasi")
    clear_collection_objects("jalan")
    clear_collection_objects("pos & palang")
    clear_collection_objects("dekorasi")

    build_ground_and_roads(col_jalan)
    build_guard_booth(col_pos, origin=(3.6, 0.0, 0.15))
    build_barrier_portal(col_pos)
    build_decorations(col_dek)


def run():
    build_full_environment()
    os.makedirs(BLENDS_DIR, exist_ok=True)
    blend_path = os.path.join(BLENDS_DIR, "pos_portal.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Environment selesai. Disimpan ke {blend_path}")


if __name__ == "__main__":
    run()
