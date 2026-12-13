# Cover-style concept: science glassware still life (Erlenmeyer flask, beaker, round flask, test tubes in a rack).
# Everything is a lathe-spun profile plus a Volume Absorption material for the coloured liquids. Units: 1 = 1 m (real lab sizes).
# Run: blender -b --python covers/10_glassware_still_life/scene.py -- --out out.png --samples 128 --res 1600 1000
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import bpy, bmesh
import bl_common as C

args = C.parse_args(res=(800, 500), samples=128)
sc = C.setup(args, bg=(0, 0, 0))
if args.engine == "cycles":
    sc.cycles.max_bounces = 16; sc.cycles.transmission_bounces = 16; sc.cycles.glossy_bounces = 8
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False

def mat_glass(name="glass", tint=(0.92, 0.97, 1.0, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = tint; b.inputs['Roughness'].default_value = 0.02
    b.inputs['IOR'].default_value = 1.47; b.inputs['Transmission Weight'].default_value = 1.0
    return m

def mat_liquid(name, color, density=6.0):
    """Clear water-like surface; the colour comes from volume absorption, so thick liquid looks darker."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Roughness'].default_value = 0.0
    b.inputs['IOR'].default_value = 1.33; b.inputs['Transmission Weight'].default_value = 1.0
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    va = nt.nodes.new('ShaderNodeVolumeAbsorption')
    va.inputs['Color'].default_value = color; va.inputs['Density'].default_value = density
    nt.links.new(va.outputs[0], out.inputs['Volume'])
    return m

def lathe(name, profile, steps=96, thick=0.0, mat=None, loc=(0, 0, 0)):
    """profile: list of (r, z) from the bottom centre outward and up, spun around Z."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in profile]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.tau, steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = C.link(bpy.data.objects.new(name, me))
    for p in me.polygons: p.use_smooth = True
    if thick:
        sm = ob.modifiers.new("solid", 'SOLIDIFY'); sm.thickness = thick; sm.offset = -1
    sub = ob.modifiers.new("sub", 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    if mat: me.materials.append(mat)
    ob.location = loc
    return ob

def erlenmeyer(loc, liquid=None, fill=0.35, s=1.0):
    p = [(0.0, 0.0), (0.055, 0.0), (0.062, 0.006), (0.064, 0.016), (0.030, 0.105), (0.017, 0.125), (0.017, 0.165), (0.020, 0.170)]
    lathe("erlenmeyer", [(r * s, z * s) for r, z in p], thick=0.0016 * s, mat=mat_glass(), loc=loc)
    if liquid:
        h = 0.016 + (0.105 - 0.016) * fill
        rr = 0.064 - (0.064 - 0.030) * (h - 0.016) / (0.105 - 0.016)
        lp = [(0.0, 0.0018), (0.053, 0.0018), (0.059, 0.007), (0.0615, 0.016), (rr - 0.002, h), (0.0, h)]
        lathe("erl_liq", [(r * s, z * s) for r, z in lp], mat=liquid, loc=loc)

def beaker(loc, liquid=None, fill=0.5, s=1.0):
    p = [(0.0, 0.0), (0.040, 0.0), (0.043, 0.004), (0.043, 0.112), (0.046, 0.116)]
    lathe("beaker", [(r * s, z * s) for r, z in p], thick=0.0015 * s, mat=mat_glass(), loc=loc)
    if liquid:
        h = 0.112 * fill
        lathe("bk_liq", [(r * s, z * s) for r, z in [(0, 0.0016), (0.0405, 0.0016), (0.0412, 0.004), (0.0412, h), (0, h)]], mat=liquid, loc=loc)
    tm = C.pmat("tick", (0.95, 0.95, 0.95), 0.4)
    for i in range(1, 6):  # white graduation marks on the front
        bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0], loc[1] - 0.0442 * s, loc[2] + 0.018 * i * s))
        t = bpy.context.object; t.scale = ((0.012 if i % 2 else 0.007) * s, 0.0006 * s, 0.0008 * s); t.data.materials.append(tm)

def roundflask(loc, liquid=None, s=1.0):
    p = [(0.0, 0.0)]
    for i in range(1, 15):
        a = -math.pi / 2 + i * (math.pi * 0.86) / 14
        p.append((0.055 * math.cos(a), 0.055 + 0.055 * math.sin(a)))
    p += [(0.014, 0.115), (0.014, 0.175), (0.017, 0.18)]
    lathe("roundflask", [(r * s, z * s) for r, z in p], thick=0.0015 * s, mat=mat_glass(), loc=loc)
    if liquid:
        lp = [(0.0, 0.0018)]
        for i in range(1, 8):
            a = -math.pi / 2 + i * (math.pi * 0.42) / 7
            lp.append((0.0535 * math.cos(a), 0.055 + 0.0535 * math.sin(a)))
        lp.append((0.0, lp[-1][1]))
        lathe("rf_liq", [(r * s, z * s) for r, z in lp], mat=liquid, loc=loc)

def testtube(loc, liquid, fill=0.5, s=1.0):
    p = [(0.0, 0.0)] + [(0.008 * math.sin(i * math.pi / 16), 0.008 - 0.008 * math.cos(i * math.pi / 16)) for i in range(1, 9)] + [(0.008, 0.15), (0.0092, 0.152)]
    lathe("tube", [(r * s, z * s) for r, z in p], thick=0.0008 * s, mat=mat_glass(), loc=loc)
    h = 0.15 * fill
    lp = [(0.0, 0.001)] + [(0.0071 * math.sin(i * math.pi / 16), 0.008 - 0.0071 * math.cos(i * math.pi / 16)) for i in range(1, 9)] + [(0.0071, h), (0, h)]
    lathe("tube_liq", [(r * s, z * s) for r, z in lp], mat=liquid, loc=loc)

def sweep(color, rough):
    """Seamless studio floor: a grid whose back edge bends up into a wall."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=4, location=(0, 0.6, 0))
    pl = bpy.context.object
    for v in pl.data.vertices:
        if v.co.y > 0.3: v.co.z = (v.co.y - 0.3) ** 2 * 1.6
    for p in pl.data.polygons: p.use_smooth = True
    pl.data.materials.append(C.pmat("sweep", color, rough))

def rack(x0, x1, y=0.0):
    """Brushed-steel test tube rack: two plates on side legs."""
    st = C.pmat("steel", (0.62, 0.63, 0.65), 0.35, 1.0)
    w = (x1 - x0) + 0.03; cx = (x0 + x1) / 2
    for z in (0.085, 0.012):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, y, z)); o = bpy.context.object
        o.scale = (w, 0.03, 0.002); o.data.materials.append(st)
        bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.0008; bv.segments = 2
    for x in (cx - w / 2 + 0.002, cx + w / 2 - 0.002):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.0435)); o = bpy.context.object
        o.scale = (0.002, 0.03, 0.087); o.data.materials.append(st)

BLUE = (0.10, 0.35, 0.95, 1); AMBER = (0.95, 0.55, 0.08, 1); GREEN = (0.15, 0.85, 0.45, 1); PINK = (0.95, 0.25, 0.55, 1)
sweep((0.006, 0.008, 0.014), 0.3)
erlenmeyer((0.0, 0.0, 0), mat_liquid("blue", BLUE, 40), fill=0.38, s=1.25)
beaker((-0.17, 0.08, 0), mat_liquid("amber", AMBER, 22), fill=0.55)
roundflask((0.17, 0.10, 0), mat_liquid("green", GREEN, 22))
for i, (c, f) in enumerate([(PINK, .55), (BLUE, .35), (AMBER, .7)]):
    testtube((0.30 + i * 0.03, -0.04, 0.012), mat_liquid(f"t{i}", c, 160), fill=f)
rack(0.30, 0.36, -0.04)
# key light is a tall strip softbox: a round light shows up as a white blade inside the flask walls
key = C.area("key", (-0.6, -0.5, 0.7), (0, 0, 0.1), 55, (1, 1, 1), 1.4 * 0.18, 1.4 * 1.1)
C.area("rim", (0.5, 0.7, 0.5), (0, 0, 0.1), 90, (0.6, 0.75, 1.0), 0.9)
C.camera((0.12, -1.05, 0.30), (0.06, 0.05, 0.08), 55, focus=(0.06, 0.05, 0.08), fstop=5.6)
C.render(args.out)
