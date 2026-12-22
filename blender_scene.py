"""Construct a fully keyframed, native Blender scene per take. Never renders on import."""

import bpy, bmesh
from mathutils import Matrix, Vector
from collections import defaultdict
from story import *
import core

A = Matrix.Rotation(pi / 2, 4, "X")
PROJECT = Path(__file__).resolve().parent
CACHE = PROJECT / "build"
TEX = CACHE / "studio"
SOURCES = PROJECT / "assets"


def srgb(a):
    if isinstance(a, str):
        a = [v / 255 for v in bytes.fromhex(a)]
    return tuple(v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in a[:3]) + (1.0,)


def image_node(nodes, path):
    node = nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(Path(path).resolve()), check_existing=True)
    node.extension = "EXTEND"
    return node


def newmat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return mat, nt, nt.nodes, nt.links.new, out


@lru_cache(None)
def material(c, fx):
    mat, nt, n, link, out = newmat("Set " + c + " " + str(fx))
    base = srgb(c)
    mat.diffuse_color = base
    if fx == 1:
        d = n.new("ShaderNodeEmission")
        d.inputs[0].default_value = base
        d.inputs[1].default_value = 1.12
        link(d.outputs[0], out.inputs[0])
        return mat
    d = n.new("ShaderNodeBsdfPrincipled")
    d.inputs["Base Color"].default_value = base
    d.inputs["Roughness"].default_value = 0.63
    link(d.outputs[0], out.inputs[0])
    if fx in (5, 6, 7, 8, 9):
        uv = n.new("ShaderNodeTexCoord")
        mul = n.new("ShaderNodeMixRGB")
        mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 0.38
        mul.inputs[1].default_value = base
        if fx in (5, 6, 7):
            tx = image_node(n, SOURCES / "textures" / ("grass_col.jpg" if fx == 5 else "concrete_col.jpg"))
            tx.extension = "REPEAT"
            vec = n.new("ShaderNodeVectorMath")
            vec.operation = "MULTIPLY"
            vec.inputs[1].default_value = (9, 9, 9)
            link(uv.outputs["Generated"], vec.inputs[0])
            link(vec.outputs[0], tx.inputs["Vector"])
        if fx == 8:
            tx = n.new("ShaderNodeTexBrick")
            tx.inputs["Scale"].default_value = 11
            tx.inputs["Mortar Size"].default_value = 0.021
            tx.inputs["Color1"].default_value = srgb("ffc488")
            tx.inputs["Color2"].default_value = srgb("ba6a4f")
            tx.inputs["Mortar"].default_value = srgb("ffecd2")
            link(uv.outputs["Generated"], tx.inputs[0])
            mul.inputs[0].default_value = 0.73
        if fx == 9:
            tx = n.new("ShaderNodeTexWave")
            tx.bands_direction = "Z"
            tx.inputs["Scale"].default_value = 5
            tx.inputs["Distortion"].default_value = 4.7
            link(uv.outputs["Generated"], tx.inputs[0])
            mul.inputs[0].default_value = 0.22
        link(tx.outputs["Color"], mul.inputs[2])
        link(mul.outputs[0], d.inputs["Base Color"])
    return mat


@lru_cache(None)
def costume(who, part, face):
    g = rig(who)[part]
    mat, nt, n, link, out = newmat(who + " " + part + " " + face)
    d = n.new("ShaderNodeBsdfPrincipled")
    d.inputs["Roughness"].default_value = 0.73
    tex = SOURCES / "avatars_classic" / who / g["texture"]
    if part == "Head" and face != "smile":
        tex = SOURCES / "generated" / "faces_classic" / (face + ".png")
    img = image_node(n, tex)
    if part == "Head":
        mix = n.new("ShaderNodeMixRGB")
        mix.inputs[1].default_value = srgb(g["color"])
        link(img.outputs["Alpha"], mix.inputs[0])
        link(img.outputs["Color"], mix.inputs[2])
        link(mix.outputs[0], d.inputs["Base Color"])
    else:
        link(img.outputs["Color"], d.inputs["Base Color"])
    if part.startswith("acc"):
        tp = n.new("ShaderNodeBsdfTransparent")
        blend = n.new("ShaderNodeMixShader")
        link(img.outputs["Alpha"], blend.inputs[0])
        link(tp.outputs[0], blend.inputs[1])
        link(d.outputs[0], blend.inputs[2])
        link(blend.outputs[0], out.inputs[0])
    else:
        link(d.outputs[0], out.inputs[0])
    return mat


@lru_cache(None)
def display(label):
    mat, nt, n, link, out = newmat("DISPLAY " + label)
    d = n.new("ShaderNodeEmission")
    d.inputs[0].default_value = srgb("121a23")
    tx = n.new("ShaderNodeTexImage")
    tx.name = "SCREEN"
    tx.extension = "EXTEND"
    link(d.outputs[0], out.inputs[0])
    return mat


def attach_screens():
    for m in bpy.data.materials:
        if not m.name.startswith("DISPLAY "):
            continue
        name = m.name[8:]
        p = TEX / (name + ".png")
        node = m.node_tree.nodes["SCREEN"]
        if not p.is_file():
            raise FileNotFoundError(str(p))
        node.image = bpy.data.images.load(str(p), check_existing=True)
        node.image.reload()
        shader = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
        m.node_tree.links.new(node.outputs["Color"], shader.inputs["Color"])


def model(name, verts, faces, uv=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if uv is not None:
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set(
            "uv",
            np.array(
                [(uv[l.vertex_index][0], 1.0 - uv[l.vertex_index][1]) for l in mesh.loops], dtype="f"
            ).ravel(),
        )
    return mesh


@lru_cache(None)
def geometry(kind, id, face, dim):
    if kind == "cast":
        who, part = id
        g = rig(who)[part]
        mesh = model(who + " " + part, [(-x, y, -z) for x, y, z in g["verts"]], g["faces"], g["uvs"])
        for p in mesh.polygons:
            p.use_smooth = part == "Head" or part.startswith("acc")
        if len(g.get("normals", [])) == len(g["verts"]):
            mesh.normals_split_custom_set_from_vertices([(-x, y, -z) for x, y, z in g["normals"]])
        mat = costume(who, part, face)
    elif kind == "panel":
        mesh = model(
            "Display " + id,
            [(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)],
            [(0, 1, 2, 3)],
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
        mat = display(id)
    else:
        c, fx, r = id
        mat = material(c, fx)
        bm = bmesh.new()
        if kind in ["cube", "soft"]:
            bmesh.ops.create_cube(bm, size=1)
            if kind == "soft":
                for v in bm.verts:
                    v.co = Vector([v.co[i] * dim[i] for i in range(3)])
                bmesh.ops.bevel(
                    bm, geom=list(bm.edges), offset=min(r, min(dim) * 0.48), segments=3, affect="EDGES"
                )
        if kind == "orb":
            bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=0.5)
            for f in bm.faces:
                f.smooth = True
        if kind == "cyl":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.5, radius2=0.5, depth=1)
            bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(pi / 2, 3, "X"), verts=list(bm.verts))
            for f in bm.faces:
                f.smooth = len(f.verts) == 4
        mesh = bpy.data.meshes.new(kind + " " + c)
        bm.to_mesh(mesh)
        bm.free()
    mesh.materials.append(mat)
    return mesh


def add_obj(scene, name, data):
    ob = bpy.data.objects.new(name, data)
    scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    return ob


def animate(obj, keys):
    if len(keys) == 1:
        obj.matrix_world = keys[0][1]
        return
    # quaternion continuity and only key the channels that move
    data = []
    last = None
    for f, m in keys:
        loc, q, sz = m.decompose()
        if last is not None and q.dot(last) < 0:
            q.negate()
        last = q
        data.append([f, *loc, *q, *sz])
    a = np.array(data)
    for name, i, j in [("location", 1, 4), ("rotation_quaternion", 4, 8), ("scale", 8, 11)]:
        setattr(obj, name, a[0, i:j].tolist())
        if np.max(np.ptp(a[:, i:j], axis=0)) < 1e-6:
            continue
        for row in a:
            setattr(obj, name, row[i:j].tolist())
            obj.keyframe_insert(data_path=name, frame=int(row[0]))


def light(scene, name, pos, target, power, size, color):
    lamp = bpy.data.lights.new(name, "AREA")
    lamp.energy = power
    lamp.color = color
    lamp.shape = "DISK"
    lamp.size = size
    obj = add_obj(scene, name, lamp)
    obj.location = A @ Vector(pos)
    obj.rotation_quaternion = (A @ Vector(target) - obj.location).to_track_quat("-Z", "Y")


def setup(scene, n, layer, ev):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = int(os.getenv("V2_SAMPLES", "16"))
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.use_adaptive_sampling = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = W
    scene.render.resolution_y = H if layer == "FULL" else H // 2
    scene.render.fps = 30
    scene.render.fps_base = 1
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 12
    scene.render.use_motion_blur = False
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.world = bpy.data.worlds.new(scene.name)
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (
        (0.39, 0.72, 1.0, 1) if layer == "TOP" and n in (7, 8, 9) else (0.49, 0.55, 0.7, 1)
    )
    bg.inputs[1].default_value = 1.18 if layer == "TOP" and n in (7, 8, 9) else 0.42
    light(scene, "Key", (-4.1, 7.82, 5.18), (0, 2.94, 0), 675 * (1 - ev * 0.59), 5.45, (1, 0.89, 0.77))
    light(scene, "Fill", (4.5, 5.91, 4.7), (0, 3.24, 0), 469, 4.96, (0.76, 0.854, 1))
    light(scene, "Hair", (0.24, 7.67, -2.367), (0, 3.1, 0), 541, 3.2, (1, 0.812, 0.636))
    if layer == "FULL":
        for z in [-12, -5.6, 9.32, 15.45]:
            light(scene, "Ceiling", (0, 8.6, z), (0, 0, z), 470, 4.2, (1, 0.95, 0.88))


def build(n, layer):
    name = take_name(n, layer)
    scene = bpy.data.scenes.new(name)
    scene.frame_start = CUTS[n - 1]
    scene.frame_end = CUTS[n] - 1
    scene["V2_scene"] = n
    scene["V2_layer"] = layer
    cam = bpy.data.cameras.new(name)
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 32
    cam.clip_start = 0.04
    cam.clip_end = 120
    camera = add_obj(scene, "Camera " + name, cam)
    scene.camera = camera
    tracks = defaultdict(list)
    cams = []
    lenses = []
    for f in schedule(n):
        pose, angle, ev, items, displays = shot(n, layer, f)
        cams.append((f, A @ Matrix(pose.tolist())))
        lenses.append(16 / tan(radians(angle) / 2))
        counts = defaultdict(int)
        for kind, k, m, dims, face in items:
            if kind not in ("cast", "panel") and k[1] == 2:
                continue  # real contact shadows
            dim = tuple(round(v, 5) for v in dims) if kind == "soft" else ()
            ident = (kind, k, face, dim)
            ix = counts[ident]
            counts[ident] += 1
            if dims and not dim:
                m = m @ scale(*dims) if len(dims) == 3 else m @ scale(*dims, 1.0)
            tracks[(ident, ix)].append((f, m))
    setup(scene, n, layer, ev)
    cam.lens = lenses[0]
    if np.ptp(lenses) > 1e-6:
        for key, lens in zip(cams, lenses):
            cam.lens = lens
            cam.keyframe_insert("lens", frame=key[0])
    animate(camera, cams)
    for ((kind, id, face, dim), ix), seq in tracks.items():
        data = geometry(kind, id, face, dim)
        ob = add_obj(scene, name + " " + data.name + " " + str(ix), data)
        if len(seq) != len(schedule(n)):
            frames = {f for f, m in seq}
            last = None
            for f in schedule(n):
                hide = f not in frames
                if last is None or hide != last:
                    ob.hide_render = ob.hide_viewport = hide
                    last = hide
                    ob.keyframe_insert("hide_render", frame=f)
                    ob.keyframe_insert("hide_viewport", frame=f)
        if len(seq) > 1 and all(np.array_equal(seq[0][1], m) for f, m in seq[1:]):
            seq = seq[:1]
        animate(ob, [(f, A @ Matrix(m.tolist())) for f, m in seq])
    scene.frame_set(scene.frame_start)
    return scene


def all_scenes():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    start = bpy.context.scene
    for n, l in TAKES:
        sc = build(n, l)
        print("V2", sc.name, len(sc.objects), "objects", flush=True)
    bpy.context.window.scene = bpy.data.scenes[take_name(1, "FULL")]
    bpy.data.scenes.remove(start)
