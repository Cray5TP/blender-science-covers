# Cover-style concept: plasma ring of a magnetron sputtering source.
# A magnet behind a round metal target traps electrons, so the Ar plasma glows as a ring ("racetrack") and the
# target erodes into a groove below it. Ejected metal atoms rise to the substrate above and build a thin film.
# Look: dark vacuum-equipment photo with glowing plasma and vertical light.
# Run: blender -b --python covers/06_magnetron_sputtering/scene.py -- --out out.png --samples 64 --res 1600 1600
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import bpy, bmesh
from mathutils import Vector
import bl_common as C

args = C.parse_args(res=(1080, 1080), samples=48)
sc = C.setup(args, bg=(0.0, 0.0, 0.0))
rng = np.random.default_rng(11)
R0 = 3.2; RT = 1.9                       # target radius, racetrack radius
# ---------- target: surface of revolution with the racetrack groove ----------
def target():
    nr, na = 220, 256; r = np.linspace(0, R0, nr)
    zz = 0.35 - 0.16 * np.exp(-((r - RT) / 0.42) ** 2)              # groove
    zz[-6:] = np.linspace(zz[-7], 0.0, 6)                           # rounded edge
    bm = bmesh.new(); rows = []
    for k in range(na):
        a = 2 * math.pi * k / na
        rows.append([bm.verts.new((ri * math.cos(a), ri * math.sin(a), zi)) for ri, zi in zip(r, zz)])
    for k in range(na):
        A, B = rows[k], rows[(k + 1) % na]
        for i in range(nr - 1): bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    me = bpy.data.meshes.new("target"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = C.link(bpy.data.objects.new("target", me))
    m = bpy.data.materials.new("ti"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (0.62, 0.60, 0.58, 1); b.inputs['Metallic'].default_value = 1.0
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 12
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.18; mr.inputs['To Max'].default_value = 0.42
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    o.data.materials.append(m); return o
target()
# copper backing plate and a grounded shield ring
bpy.ops.mesh.primitive_cylinder_add(radius=R0 + 0.15, depth=0.5, location=(0, 0, -0.25), vertices=128)
bpy.context.active_object.data.materials.append(C.pmat("cu", (0.95, 0.55, 0.35), rough=0.25, metal=1.0))
bpy.ops.mesh.primitive_torus_add(major_radius=R0 + 0.55, minor_radius=0.22, location=(0, 0, 0.05), major_segments=128, minor_segments=24)
bpy.context.active_object.data.materials.append(C.pmat("ss", (0.7, 0.7, 0.72), rough=0.2, metal=1.0)); bpy.ops.object.shade_smooth()
# ---------- plasma ring: two glowing tori whose edges fade out ----------
def plasma_mat(col, k, blend):
    m = bpy.data.materials.new("pl"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    for x in list(N):
        if x.type != 'OUTPUT_MATERIAL': N.remove(x)
    out = next(x for x in N if x.type == 'OUTPUT_MATERIAL')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = blend
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5
    ms = N.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; ms.inputs[1].default_value = k
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1)
    tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader')
    L(lw.outputs['Facing'], inv.inputs[1]); L(inv.outputs[0], pw.inputs[0]); L(pw.outputs[0], ms.inputs[0]); L(ms.outputs[0], em.inputs['Strength'])
    L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs['Surface'])
    return m
for rr, mr_, col, k in ((RT, 0.30, (0.85, 0.35, 1.0), 7), (RT, 0.75, (0.55, 0.25, 1.0), 1.4)):
    bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=mr_, location=(0, 0, 0.42 + mr_ * 0.5), major_segments=160, minor_segments=32)
    t = bpy.context.active_object; t.scale.z = 0.55; t.data.materials.append(plasma_mat(col, k, 0.4)); bpy.ops.object.shade_smooth(); t.visible_shadow = False
C.point("plasma", (0, 0, 0.7), 700, (0.75, 0.35, 1.0), r=1.8)
# ---------- sputtered metal atoms leaving the groove, roughly cosine-spread, heading to the substrate ----------
AT = C.glow_mat("at", (0.85, 0.9, 1.0), 12); items = []
for _ in range(260):
    a = rng.uniform(0, 2 * math.pi); r = RT + rng.normal(0, 0.18)
    p = Vector((r * math.cos(a), r * math.sin(a), 0.4))
    d = Vector((rng.normal(0, 0.35), rng.normal(0, 0.35), 1.0)).normalized()
    h = rng.uniform(0.8, 6.0); items.append((tuple(p + d * h), tuple(d), rng.uniform(0.3, 1.0), rng.uniform(0.008, 0.02)))
C.streaks("atoms", items, AT)
# substrate holder (above, only partly visible)
bpy.ops.mesh.primitive_cylinder_add(radius=3.6, depth=0.3, location=(0, 0, 7.4), vertices=128)
bpy.context.active_object.data.materials.append(C.pmat("holder", (0.5, 0.5, 0.52), rough=0.3, metal=1.0))
# ---------- chamber: stainless cylinder with window ports ----------
bpy.ops.mesh.primitive_cylinder_add(radius=9, depth=16, location=(0, 0, 4), vertices=128, end_fill_type='NOTHING')
ch = bpy.context.active_object; ch.data.materials.append(C.pmat("cham", (0.55, 0.55, 0.57), rough=0.28, metal=1.0)); bpy.ops.object.shade_smooth()
for a in (40, 140, 220, 320):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.3, minor_radius=0.18, location=(9 * math.cos(math.radians(a)) * 0.98, 9 * math.sin(math.radians(a)) * 0.98, 3.0),
                                     rotation=(0, math.radians(90), math.radians(a)))
    bpy.context.active_object.data.materials.append(C.pmat("port", (0.6, 0.6, 0.62), rough=0.2, metal=1.0))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.5)); bpy.context.active_object.data.materials.append(C.pmat("floor", (0.3, 0.3, 0.31), rough=0.35, metal=1.0))
C.camera((0.0, -7.8, 5.4), (0.0, 0.4, 0.6), 30, focus=(0, -RT, 0.4), fstop=4.0)
C.render(args.out)
