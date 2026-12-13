# Cover-style concept inspired by S. B. Ogale 2010 (doi:10.1002/adma.200903891):
# defects and ferromagnetism in dilute-doped metal oxides. Electron clouds bound to oxygen vacancies
# (bound magnetic polarons) overlap, so distant Co spins line up (ferromagnetic); an isolated Co stays random.
# Units: 1 = 1 nm. Structure: wurtzite ZnO P6_3mc, a = 0.32495, c = 0.52069 nm, u = 0.382 (COD 9008877).
# Run: blender -b --python covers/03_zno_magnetic_polaron/scene.py -- --out out.png --samples 64 --res 1600 2120
import os, sys, math
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import bpy, bmesh
from mathutils import Vector
import bl_common as C

args = C.parse_args(res=(540, 715))
sc = C.setup(args, bg=(0.002, 0.003, 0.008))
rng = np.random.default_rng(21)
a, c, u = 0.32495, 0.52069, 0.382
a1 = np.array([a, 0, 0]); a2 = np.array([-a / 2, a * math.sqrt(3) / 2, 0]); a3 = np.array([0, 0, c])
# view the c-plane (0001) from a low angle, four layers deep
ii, jj = np.meshgrid(np.arange(-60, 60), np.arange(-40, 110), indexing='ij'); ii = ii.ravel(); jj = jj.ravel()
zn, ox = [], []
for k in range(-3, 1):
    for f, lst in (((1/3, 2/3, 0), zn), ((2/3, 1/3, 0.5), zn), ((1/3, 2/3, u), ox), ((2/3, 1/3, 0.5 + u), ox)):
        lst.append((ii[:, None] + f[0]) * a1 + (jj[:, None] + f[1]) * a2 + (k + f[2]) * a3)
zn = np.concatenate(zn); ox = np.concatenate(ox)
inbox = lambda P: (np.abs(P[:, 0]) < 13.0) & (P[:, 1] > -6.0) & (P[:, 1] < 30)   # cut a rectangle
zn = zn[inbox(zn)]; ox = ox[inbox(ox)]
top = c * (0.5 + u)
print("Zn", len(zn), "O", len(ox))
# Co doping (~2.5%, spread over the visible front) plus oxygen vacancies near some Co
near = np.where((zn[:, 2] > -0.6) & (zn[:, 1] < 14))[0]
co = rng.choice(near, size=int(len(near) * 0.025), replace=False)
isco = np.zeros(len(zn), bool); isco[co] = True
# polaron centres: surface vacancies in a front-to-back chain, plus a few isolated ones
chain = np.array([(-1.6, 1.4), (-0.4, 2.6), (0.9, 3.6), (0.2, 5.1), (1.6, 6.3), (0.6, 7.9), (2.0, 9.3), (1.1, 11.0)])
lone = np.array([(-3.8, 4.5), (3.9, 2.0), (-3.0, 10.5)])
topO = np.where(ox[:, 2] > top - 0.05)[0]
def nearest_o(xy): return topO[np.argmin(np.linalg.norm(ox[topO, :2] - xy, axis=1))]
vac_idx = [nearest_o(p) for p in np.concatenate([chain, lone])]
vac = ox[vac_idx]; keepO = np.ones(len(ox), bool); keepO[vac_idx] = False
RP = 0.95                                              # polaron radius (electron orbit spread ~1 nm)
# Co inside a polaron: aligned; Co outside: random
dmin = np.min(np.linalg.norm(zn[:, None, :] - vac[None, :len(chain)], axis=2), axis=1)
aligned = isco & (dmin < RP * 1.05)
for v in vac[:len(chain)]:                             # make sure every chain polaron has a Co next to it
    k = np.argmin(np.linalg.norm(zn - v, axis=1) + 10 * (zn[:, 2] < top - 0.6)); isco[k] = True; aligned[k] = True
print("Co", isco.sum(), "aligned", aligned.sum())

# ---------- materials ----------
ZN = C.pmat("zn", (0.55, 0.58, 0.62), rough=0.3, metal=0.4, coat=0.5)
OXM = C.pmat("o", (0.75, 0.10, 0.08), rough=0.3, coat=0.6)
CO = C.pmat("co", (0.25, 0.35, 1.0), rough=0.15, metal=0.5, coat=0.8, emit=((0.2, 0.35, 1.0), 2.0))
BOND = C.pmat("b", (0.30, 0.32, 0.36), rough=0.35, metal=0.5)
SPIN = C.pmat("spin", (1.0, 0.7, 0.2), rough=0.2, metal=0.6, emit=((1.0, 0.55, 0.1), 3.0))
SPIN2 = C.pmat("spin2", (0.6, 0.65, 0.8), rough=0.3, metal=0.6, emit=((0.4, 0.5, 1.0), 1.2))
def polaron_mat():
    """Cloud that glows at its rim (facing-angle falloff) and is transparent in the middle."""
    m = bpy.data.materials.new("bmp"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    for x in list(N):
        if x.type != 'OUTPUT_MATERIAL': N.remove(x)
    out = next(x for x in N if x.type == 'OUTPUT_MATERIAL')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.2, 0.85, 1.0, 1)
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
    ms = N.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; ms.inputs[1].default_value = 14.0
    tr = N.new('ShaderNodeBsdfTransparent'); add = N.new('ShaderNodeAddShader')
    L(lw.outputs['Facing'], pw.inputs[0]); L(pw.outputs[0], ms.inputs[0]); L(ms.outputs[0], em.inputs['Strength'])
    L(tr.outputs[0], add.inputs[0]); L(em.outputs[0], add.inputs[1]); L(add.outputs[0], out.inputs['Surface'])
    return m
BMP = polaron_mat()
VAC = C.pmat("vac", (0.3, 0.9, 1.0), emit=((0.3, 0.9, 1.0), 25.0))

C.spheres("zn", zn[~isco], 0.085, ZN, sub=3)
C.spheres("co", zn[isco], 0.10, CO, sub=4)
C.spheres("o", ox[keepO], 0.072, OXM, sub=3)
# Zn-O bonds (0.198 nm tetrahedra), only near the camera where they can be seen
nearZ = np.where(zn[:, 1] < 16)[0]; nearO = np.where((ox[:, 1] < 16.3) & keepO)[0]
pairs = []
cell = defaultdict(list)                               # spatial hash for the neighbour search
for k in nearO: cell[tuple((ox[k] // 0.3).astype(int))].append(k)
for z in nearZ:
    p = zn[z]; key = (p // 0.3).astype(int)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for k in cell.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                    if np.linalg.norm(ox[k] - p) < 0.215: pairs.append((p, ox[k]))
print("bonds", len(pairs))
C.bonds("bonds", pairs, 0.022, BOND, seg=6)
# polaron clouds and vacancy light dots
for k, v in enumerate(vac):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=RP * (1.0 if k < len(chain) else 0.85), location=tuple(v + np.array([0, 0, 0.05])), segments=64, ring_count=32)
    o = bpy.context.active_object; o.data.materials.append(BMP); bpy.ops.object.shade_smooth(); o.visible_shadow = False
C.spheres("vac", vac, 0.045, VAC, sub=3)
# spin arrows on Co: aligned ones all point +z (gold), the rest are random (dim blue)
def arrows(name, starts, dirs, L, r, mat):
    bm = bmesh.new()
    for s, d in zip(starts, dirs):
        d = Vector(d).normalized(); s = Vector(s)
        C._cyl(bm, s, s + d * L * 0.62, r, 10)
        C._cyl(bm, s + d * L * 0.62, s + d * L, r * 2.6, 14, r2=0.0005)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); return C.link(bpy.data.objects.new(name, me))
cp = zn[aligned]; arrows("spin_up", cp + np.array([0, 0, 0.12]), [(0.0, 0.0, 1.0)] * len(cp), 1.15, 0.04, SPIN)
lp = zn[isco & ~aligned & (zn[:, 2] > top - 1.2)]
rd = rng.normal(0, 1, (len(lp), 3)); rd[:, 2] = np.abs(rd[:, 2]) + 0.2
arrows("spin_rand", lp + np.array([0, 0, 0.12]), rd, 0.8, 0.03, SPIN2)

# ---------- backdrop, lights, camera ----------
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 60, 0), rotation=(math.radians(90), 0, 0))
bpy.context.active_object.data.materials.append(C.pmat("bg", (0, 0, 0), emit=((0.01, 0.02, 0.05), 1.0)))
C.area("key", (-8, -6, 9), (0, 5, 0), 1500, (1.0, 0.93, 0.85), 5)
C.area("rim", (3, 34, 4), (0, 6, 0), 9000, (0.35, 0.6, 1.0), 12, spread=70)
C.area("top", (2, 6, 14), (0, 6, 0), 1200, (0.7, 0.8, 1.0), 12)
C.camera((-1.3, -5.6, 3.1), (0.6, 7.5, -1.3), 28, focus=(-0.4, 2.6, 0.3), fstop=1.8)
C.render(args.out)
