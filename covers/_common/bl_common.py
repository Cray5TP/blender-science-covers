"""Shared Blender helpers for the cover scenes.

Scene setup, materials, instanced atoms, bond sticks, coordination polyhedra,
glowing streaks, lights, camera. Every scene imports this as `C`.
"""
import argparse, json, math, os, sys, time

import bmesh
import bpy
import numpy as np
from mathutils import Vector


def parse_args(res=(540, 714), samples=32):
    """Read the arguments after `--` on the Blender command line."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    here = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1])) if "--python" in sys.argv else "."
    p.add_argument("--out", default=os.path.join(here, "preview.png"))
    p.add_argument("--samples", type=int, default=samples)
    p.add_argument("--res", type=int, nargs=2, default=list(res), metavar=("W", "H"))
    p.add_argument("--engine", choices=["cycles", "eevee"], default="cycles")
    p.add_argument("--device", choices=["auto", "cpu"], default="auto", help="auto = best GPU, else CPU")
    return p.parse_args(argv)


def _pick_gpu(sc):
    pr = bpy.context.preferences.addons["cycles"].preferences
    for dev in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            pr.compute_device_type = dev
        except TypeError:
            continue
        pr.get_devices()
        if any(d.type == dev for d in pr.devices):
            for d in pr.devices:
                d.use = d.type == dev
            sc.cycles.device = "GPU"
            return dev
    sc.cycles.device = "CPU"
    return "CPU"


def setup(args, bg=(0.004, 0.008, 0.014)):
    """Empty scene, render engine, color management, dark world."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = args.res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    if args.engine == "eevee":
        sc.render.engine = "BLENDER_EEVEE"
        sc.eevee.taa_render_samples = args.samples
    else:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = args.samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 8
        sc.cycles.transparent_max_bounces = 16
        sc.cycles.transmission_bounces = 8
        if args.device == "cpu":
            sc.cycles.device = "CPU"
        else:
            _pick_gpu(sc)
    wd = bpy.data.worlds.new("w")
    sc.world = wd
    wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1)
    return sc


def pmat(name, rgb, rough=0.35, metal=0.0, emit=None, trans=0.0, ior=1.45, coat=0.0, film=0.0, alpha=1.0, spec=0.5):
    """Principled material from plain numbers. emit = (rgb, strength)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Specular IOR Level"].default_value = spec
    if film:
        b.inputs["Thin Film Thickness"].default_value = film
        b.inputs["Thin Film IOR"].default_value = 1.6
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    return m


def glow_mat(name, rgb, strength):
    """Streak material: bright head (vertex attribute fade=0), transparent tail (fade=1)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links.new
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL":
            N.remove(n)
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "fade"
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*rgb, 1)
    ms = N.new("ShaderNodeMath"); ms.operation = "MULTIPLY"; ms.inputs[1].default_value = strength
    tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
    L(at.outputs["Fac"], inv.inputs[1]); L(inv.outputs[0], pw.inputs[0])
    L(pw.outputs[0], ms.inputs[0]); L(ms.outputs[0], em.inputs["Strength"])
    L(pw.outputs[0], mix.inputs["Fac"]); L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs["Surface"])
    return m


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def spheres(name, P, R, mat, sub=3):
    """Atoms: points + radius attribute -> geometry-nodes instances (tens of thousands stay cheap)."""
    P = np.asarray(P, np.float32).reshape(-1, 3)
    R = np.broadcast_to(np.asarray(R, np.float32), (len(P),))
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", P.ravel())
    at = me.attributes.new("r", "FLOAT", "POINT")
    at.data.foreach_set("value", np.ascontiguousarray(R))
    o = link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    m2p = N.new("GeometryNodeMeshToPoints")
    ico = N.new("GeometryNodeMeshUVSphere")
    ico.inputs["Radius"].default_value = 1.0
    ico.inputs["Segments"].default_value = 16 * sub // 3 + 8
    ico.inputs["Rings"].default_value = 8 * sub // 3 + 4
    ss = N.new("GeometryNodeSetShadeSmooth")
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat
    iop = N.new("GeometryNodeInstanceOnPoints")
    rd = N.new("GeometryNodeInputNamedAttribute"); rd.data_type = "FLOAT"; rd.inputs["Name"].default_value = "r"
    Lk(gi.outputs[0], m2p.inputs["Mesh"]); Lk(m2p.outputs["Points"], iop.inputs["Points"])
    Lk(ico.outputs["Mesh"], ss.inputs["Geometry"]); Lk(ss.outputs["Geometry"], sm.inputs["Geometry"])
    Lk(sm.outputs["Geometry"], iop.inputs["Instance"])
    Lk([s for s in rd.outputs if s.enabled][0], iop.inputs["Scale"])
    Lk(iop.outputs["Instances"], go.inputs[0])
    o.modifiers.new("gn", "NODES").node_group = ng
    return o


def _cyl(bm, a, b, r, seg=8, r2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    if d.length < 1e-6:
        return []
    M = d.normalized().to_track_quat("Z", "Y").to_matrix()
    r2 = r if r2 is None else r2
    ring = [(math.cos(2 * math.pi * i / seg), math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    v0 = [bm.verts.new(a + M @ Vector((x * r, y * r, 0))) for x, y in ring]
    v1 = [bm.verts.new(a + M @ Vector((x * r2, y * r2, d.length))) for x, y in ring]
    fs = [bm.faces.new((v0[i], v0[(i + 1) % seg], v1[(i + 1) % seg], v1[i])) for i in range(seg)]
    return v0, v1, fs


def bonds(name, pairs, r, mat, seg=8):
    """Cylinders between point pairs, one mesh."""
    bm = bmesh.new()
    for a, b in pairs:
        _cyl(bm, a, b, r, seg)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def hulls(name, groups, mat, shrink=0.0):
    """Coordination polyhedra (MO6 octahedra, ZnO4 tetrahedra): one convex hull per vertex group."""
    bm = bmesh.new()
    for pts in groups:
        c = np.mean(pts, 0)
        vs = [bm.verts.new(Vector(c + (p - c) * (1 - shrink))) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    bv = o.modifiers.new("bv", "BEVEL")
    bv.width = 0.035; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def streaks(name, items, mat, seg=6):
    """Light streaks: (head position, direction, length, head radius) -> tapering tail. fade 0 (head) .. 1 (tail)."""
    bm = bmesh.new()
    fl = bm.verts.layers.float.new("fade")
    for p, d, ln, r in items:
        d = Vector(d).normalized()
        tail = Vector(p) - d * ln
        res = _cyl(bm, tail, p, r * 0.05, seg, r)
        if not res:
            continue
        v0, v1, _ = res
        for v in v0:
            v[fl] = 1.0
        for v in v1:
            v[fl] = 0.0
        tip = bm.verts.new(Vector(p) + d * r * 0.8)
        tip[fl] = 0.0
        for i in range(seg):
            bm.faces.new((v1[i], v1[(i + 1) % seg], tip))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me))
    o.visible_shadow = False
    return o


def area(name, loc, aim, energy, color, sx, sy=None, spread=180):
    l = bpy.data.lights.new(name, "AREA")
    l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy or sx
    l.energy = energy; l.color = color; l.spread = math.radians(spread)
    o = link(bpy.data.objects.new(name, l))
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def point(name, loc, energy, color, r=0.5):
    l = bpy.data.lights.new(name, "POINT")
    l.energy = energy; l.color = color; l.shadow_soft_size = r
    o = link(bpy.data.objects.new(name, l))
    o.location = loc
    return o


def camera(loc, look, lens, focus=None, fstop=None, roll=0.0):
    """Camera at `loc` looking at `look`; focus + fstop turn on depth of field."""
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens; cam.sensor_width = 36; cam.sensor_fit = "HORIZONTAL"
    cam.clip_start = 0.05; cam.clip_end = 5000
    co = link(bpy.data.objects.new("cam", cam))
    bpy.context.scene.camera = co
    co.location = loc
    co.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if roll:
        co.rotation_euler.rotate_axis("Z", math.radians(roll))
    if focus is not None:
        cam.dof.use_dof = True
        cam.dof.focus_distance = (Vector(focus) - Vector(loc)).length
        cam.dof.aperture_fstop = fstop
    bpy.context.view_layer.update()
    return co


def screen(p):
    """World point -> normalized camera view coordinates (0..1)."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc = bpy.context.scene
    return w2c(sc, sc.camera, Vector(p))


def instances(name, P, proto, attrs=None, rot=None, scale=None):
    """Instance `proto` at every row of P (N,3). attrs={'glow': array} become per-instance float
    attributes that a material reads with inst_attr(). rot (N,3) Euler, scale (N,) or (N,3)."""
    P = np.asarray(P, np.float32).reshape(-1, 3)
    n = len(P)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n)
    me.vertices.foreach_set("co", P.ravel())

    def put(k, v, typ):
        a = me.attributes.new(k, typ, "POINT")
        a.data.foreach_set("vector" if typ == "FLOAT_VECTOR" else "value", np.ascontiguousarray(v, np.float32).ravel())

    for k, v in (attrs or {}).items():
        put(k, np.broadcast_to(np.asarray(v, np.float32), (n,)), "FLOAT")
    put("rot", np.zeros((n, 3)) if rot is None else rot, "FLOAT_VECTOR")
    s = np.ones((n, 3)) if scale is None else np.asarray(scale, np.float32)
    put("scl", s if s.ndim == 2 else np.repeat(s[:, None], 3, 1), "FLOAT_VECTOR")
    o = link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput"); m2p = N.new("GeometryNodeMeshToPoints")
    oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = proto
    iop = N.new("GeometryNodeInstanceOnPoints")

    def nattr(k):
        r = N.new("GeometryNodeInputNamedAttribute")
        r.data_type = "FLOAT_VECTOR"; r.inputs["Name"].default_value = k
        return [s for s in r.outputs if s.enabled][0]

    Lk(gi.outputs[0], m2p.inputs["Mesh"]); Lk(m2p.outputs["Points"], iop.inputs["Points"])
    Lk(oi.outputs["Geometry"], iop.inputs["Instance"])
    Lk(nattr("rot"), iop.inputs["Rotation"]); Lk(nattr("scl"), iop.inputs["Scale"])
    Lk(iop.outputs["Instances"], go.inputs[0])
    o.modifiers.new("gn", "NODES").node_group = ng
    proto.hide_render = True; proto.hide_viewport = True
    return o


def inst_attr(nt, key):
    """Material node that reads a per-instance attribute set by instances()."""
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "INSTANCER"; a.attribute_name = key
    return a.outputs["Fac"]


def rounded_box(name, size, bevel, seg=3, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bevel, segments=seg, affect="EDGES", profile=0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if mat:
        me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def render(out):
    """Render a still and print one STATS line (seconds, object and instance counts)."""
    sc = bpy.context.scene
    sc.render.filepath = out
    sc.render.image_settings.file_format = "PNG"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    dg = bpy.context.evaluated_depsgraph_get()
    inst = sum(1 for i in dg.object_instances if i.is_instance)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("STATS " + json.dumps({
        "out": out, "engine": sc.render.engine, "res": [sc.render.resolution_x, sc.render.resolution_y],
        "seconds": round(time.time() - t, 2), "objects": len(sc.objects), "instances": inst}))
