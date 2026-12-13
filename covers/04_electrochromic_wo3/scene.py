# Cover-style concept inspired by the 2018 review "Electrochromic Metal Oxides: Recent Progress and Prospect" (doi:10.1002/aelm.201800185).
# Li+ ions enter the open channels of a WO3 network (corner-sharing WO6 octahedra); electrons turn W6+ into W5+
# and the oxide goes deep blue (LixWO3). A window switches between clear and blue with voltage.
# Atom part: 1 = 1 nm. WO3 is monoclinic P2_1/n at room temperature (a 7.30, b 7.54, c 7.68 A; COD 1528915),
# drawn here as a pseudo-cubic ReO3 type (a ~ 0.375 nm) with +-8 deg octahedral tilts.
# Run: blender -b --python covers/04_electrochromic_wo3/scene.py -- --out out.png --samples 64 --res 1600 2120
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import bpy
from mathutils import Vector, Matrix
import bl_common as C

args = C.parse_args(res=(540, 715))
sc = C.setup(args)
sc.cycles.transmission_bounces = 12; sc.cycles.max_bounces = 12
rng = np.random.default_rng(8)
# ---------- procedural sky (dusk) ----------
wd = sc.world; nt = wd.node_tree; N = nt.nodes
sky = N.new('ShaderNodeTexSky')
try: sky.sky_type = 'MULTIPLE_SCATTERING'
except TypeError: pass
sky.sun_elevation = math.radians(1.5); sky.sun_rotation = math.radians(200)
bgn = N['Background']; nt.links.new(sky.outputs[0], bgn.inputs[0]); bgn.inputs[1].default_value = 0.10

A = 0.375; NX, NY, NZ = 9, 6, 5
# ---------- materials ----------
def oct_mat(name, rgb, tr, emit, ec=(0.15, 0.35, 1.0)):
    return C.pmat(name, rgb, rough=0.06, trans=tr, ior=1.9, coat=0.5, emit=(ec, emit))
OCLR = oct_mat("oclear", (0.80, 0.90, 0.88), 0.85, 0.0, (0.6, 0.85, 0.9))
OBLU = oct_mat("oblue", (0.01, 0.05, 0.45), 0.0, 0.35, (0.05, 0.2, 1.0))
OX = C.pmat("ox", (0.75, 0.10, 0.08), rough=0.25, coat=0.6)
LI = C.pmat("li", (1.0, 0.75, 0.2), rough=0.2, emit=((1.0, 0.62, 0.12), 3.0))
LIS = C.glow_mat("lis", (1.0, 0.62, 0.12), 10)
FRAME = C.pmat("frame", (0.04, 0.045, 0.05), rough=0.35, metal=0.9)
def pane_mat():
    """Window glass: blue -> clear along x, with a ragged boundary (the ion front)."""
    m = bpy.data.materials.new("pane"); m.use_nodes = True; t = m.node_tree; Nn = t.nodes; Lk = t.links.new
    b = next(n for n in Nn if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.01; b.inputs['IOR'].default_value = 1.52
    tc = Nn.new('ShaderNodeTexCoord'); sp = Nn.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Generated'], sp.inputs[0])
    nz = Nn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 6
    Lk(tc.outputs['Generated'], nz.inputs['Vector'])
    ad = Nn.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.10
    Lk(nz.outputs['Fac'], ad.inputs[0]); Lk(sp.outputs['X'], ad.inputs[2])
    rp = Nn.new('ShaderNodeValToRGB'); Lk(ad.outputs[0], rp.inputs[0])
    rp.color_ramp.elements[0].position = 0.50; rp.color_ramp.elements[0].color = (0.03, 0.12, 0.70, 1)
    rp.color_ramp.elements[1].position = 0.62; rp.color_ramp.elements[1].color = (0.90, 0.96, 1.0, 1)
    Lk(rp.outputs[0], b.inputs['Base Color'])
    return m
PANE = pane_mat()

# ---------- window (large, seen at an angle) ----------
pane = C.rounded_box("pane", (30, 0.35, 20), 0.05, seg=2, mat=PANE)
pane.location = (2, 14, 7); pane.rotation_euler = (0, 0, math.radians(-24))
for nm, loc, sz in (("fb", (2, 14, -3.2), (31, 0.8, 0.5)), ("fl", (-13, 14, 7), (0.6, 0.8, 21))):
    f = C.rounded_box(nm, sz, 0.05, seg=2, mat=FRAME); f.location = loc; f.rotation_euler = pane.rotation_euler
    f.matrix_world = Matrix.Translation(Vector((2, 14, 7))) @ Matrix.Rotation(math.radians(-24), 4, 'Z') @ Matrix.Translation(Vector(loc) - Vector((2, 14, 7)))

# ---------- WO3 octahedral network (front, hero) ----------
I, J, K = np.meshgrid(np.arange(NX), np.arange(NY), np.arange(NZ), indexing='ij')
wpos = np.stack([I, J, K], -1).reshape(-1, 3).astype(float)
cen = (np.array([NX, NY, NZ]) - 1) / 2
blue_frac = 1 - np.clip((wpos[:, 0] + rng.normal(0, 0.7, len(wpos)) - 3.2) / 2.0, 0, 1)   # left side (ions entered) is blue
groups_b, groups_c, oset = [], [], {}
for p, bf, (i, j, k) in zip(wpos, blue_frac, wpos.astype(int)):
    s = 1 if (i + j + k) % 2 == 0 else -1
    R = Matrix.Rotation(math.radians(8 * s), 3, 'Z') @ Matrix.Rotation(math.radians(5 * s), 3, 'X')
    c = (p - cen) * A
    vs = [np.array(c) + np.array(R @ Vector(d)) * A / 2 for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
    (groups_b if bf > 0.5 else groups_c).append(np.array(vs))
    for v in vs: oset[tuple(np.round(v / 0.05).astype(int))] = v      # shared corner oxygens, de-duplicated
lat = bpy.data.objects.new("lattice", None); C.link(lat)
objs = [C.hulls("oct_b", groups_b, OBLU, shrink=0.04), C.hulls("oct_c", groups_c, OCLR, shrink=0.04),
        C.spheres("o", np.array(list(oset.values())), 0.038, OX, sub=3)]
# Li+: sits in the open voids on the blue side, plus incoming streaks
voids = (np.stack(np.meshgrid(np.arange(NX - 1), np.arange(NY - 1), np.arange(NZ - 1), indexing='ij'), -1).reshape(-1, 3) + 0.5 - cen) * A
vb = voids[(voids[:, 0] / A + cen[0]) < 3.6 + rng.normal(0, 0.6, len(voids))]
li = vb[rng.random(len(vb)) < 0.55]
objs.append(C.spheres("li", li, 0.05, LI, sub=3))
items = []
for v in voids[(voids[:, 0] / A + cen[0] > 3.0) & (voids[:, 0] / A + cen[0] < 5.0)][::5]:
    items.append((tuple(v), (1, 0, 0), rng.uniform(0.5, 1.2), 0.015))
for _ in range(26):   # ions flying in from the electrolyte side (left)
    p = np.array([-cen[0] * A - rng.uniform(0.2, 2.2), rng.uniform(-1.2, 1.2), rng.uniform(-1.0, 1.0)])
    items.append((tuple(p), (1, rng.normal(0, 0.1), rng.normal(0, 0.1)), rng.uniform(0.6, 1.6), rng.uniform(0.012, 0.022)))
objs.append(C.streaks("li_s", items, LIS))
for o in objs: o.parent = lat
lat.location = (0.2, 0.0, 0.0); lat.rotation_euler = (math.radians(16), math.radians(-8), math.radians(50))
# ---------- lights and camera ----------
C.area("sunwarm", (-30, 40, 6), (0, 0, 0), 30000, (1.0, 0.72, 0.45), 6, spread=60)
C.area("key", (-5, -6, 6), (0, 0, 0), 900, (0.95, 0.95, 1.0), 4)
C.area("rimblue", (5, 5, -2), (0, 0, 0), 600, (0.3, 0.5, 1.0), 4)
C.camera((1.0, -5.0, -0.9), (0.0, 1.0, 0.9), 40, focus=(0, -0.9, 0.0), fstop=4.0)
C.render(args.out)
