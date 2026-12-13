# Cover-style concept: CeO2 nanozyme. Surface oxygen vacancies (Ce3+) catch reactive oxygen (H2O2)
# and turn it into water and oxygen.
# Units: 1 = 1 nm. Structure: fluorite CeO2 Fm-3m, a = 0.5411 nm (COD 9009008). Ce on an fcc lattice, O on the tetrahedral sites.
# Particle shape: {111} octahedron truncated by {100} faces, ~5 nm across.
# Run: blender -b --python covers/02_ceria_nanozyme/scene.py -- --out out.png --samples 64 --res 1600 2120
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import bpy
from mathutils import Vector, Euler
import bl_common as C

args = C.parse_args(res=(540, 710))
sc = C.setup(args, bg=(0.02, 0.004, 0.03))
rng = np.random.default_rng(11)
A = 0.5411
# ---------- carve the fluorite lattice ----------
n = 8; g = np.arange(-n, n + 1)
I, J, K = np.meshgrid(g, g, g, indexing='ij'); base = np.stack([I, J, K], -1).reshape(-1, 3).astype(float)
fcc = np.array([(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)])
ce = (base[:, None, :] + fcc[None]).reshape(-1, 3) * A
o = np.concatenate([(base[:, None, :] + fcc[None] + s).reshape(-1, 3) * A for s in (0.25, 0.75)])
o = np.unique(np.round(o / (A / 4)).astype(int), axis=0) * (A / 4)
R111, R100 = 3.55, 2.45
inside = lambda p, pad=0.0: (np.abs(p).sum(1) <= R111 + pad) & (np.abs(p).max(1) <= R100 + pad)
ce = ce[inside(ce)]
o = o[inside(o, 0.3)]
dCeO = A * math.sqrt(3) / 4                           # Ce-O bond length 0.234 nm
D = np.linalg.norm(o[:, None, :] - ce[None], axis=2)
o = o[(D < dCeO + 0.02).sum(1) >= 2]                  # keep oxygen bonded to at least two Ce
D = np.linalg.norm(o[:, None, :] - ce[None], axis=2)
# surface oxygen vacancies: remove some surface O -> neighbouring Ce become Ce3+ (glowing)
onN = (D < dCeO + 0.02).sum(1)
surf_o = np.where(onN < 4)[0]
# favour the camera-facing surface (-y, +z) so the vacancies are visible
w = np.clip(-o[surf_o, 1] * 0.6 + o[surf_o, 2] * 0.4 + 1.5, 0.05, None); w /= w.sum()
vac = rng.choice(surf_o, size=int(len(surf_o) * 0.10), replace=False, p=w)
ce3 = np.unique(np.where(D[vac] < dCeO + 0.02)[1])
keep_o = np.ones(len(o), bool); keep_o[vac] = False
is3 = np.zeros(len(ce), bool); is3[ce3] = True
print("Ce", len(ce), "O", keep_o.sum(), "vac", len(vac), "Ce3+", is3.sum())

# ---------- materials ----------
CE4 = C.pmat("ce4", (0.88, 0.88, 0.86), rough=0.28, coat=0.7)
CE3 = C.pmat("ce3", (1.0, 0.55, 0.15), rough=0.2, coat=0.7, emit=((1.0, 0.45, 0.08), 1.8))
OX = C.pmat("ox", (0.80, 0.07, 0.06), rough=0.25, coat=0.8)
HY = C.pmat("hy", (0.95, 0.96, 1.0), rough=0.2, coat=0.8)
ROS = C.glow_mat("ros", (1.0, 0.15, 0.35), 9)
CLEAN = C.glow_mat("clean", (0.2, 0.85, 1.0), 7)
VAC = C.pmat("vac", (0.3, 0.8, 1.0), rough=0.1, trans=1.0, ior=1.0, emit=((0.25, 0.75, 1.0), 2.5))

coll = bpy.data.collections.new("np"); sc.collection.children.link(coll)
def into(ob):
    for c in ob.users_collection: c.objects.unlink(ob)
    coll.objects.link(ob); return ob
into(C.spheres("ce4", ce[~is3], 0.135, CE4, sub=4))
into(C.spheres("ce3", ce[is3], 0.135, CE3, sub=4))
into(C.spheres("o", o[keep_o], 0.098, OX, sub=4))
into(C.spheres("vac", o[vac], 0.045, VAC, sub=3))      # vacancy marker: small blue light dot

ROT = Euler((math.radians(18), math.radians(-28), math.radians(12)))
# hero particle plus blurred copies behind it (same collection reused)
def place_np(loc, rot, s=1.0):
    e = bpy.data.objects.new("npi", None); e.instance_type = 'COLLECTION'; e.instance_collection = coll
    e.location = loc; e.rotation_euler = rot; e.scale = (s, s, s); C.link(e); return e
sc.view_layers[0].layer_collection.children[coll.name].exclude = True   # hide the original, show only the instances
place_np(Vector((0, 0, 0)), ROT)
for loc, s in (((-9, 26, 7), 1.0), ((10, 38, -6), 1.0), ((7, 18, 9), 0.9), ((-12, 44, -9), 1.0), ((-6.5, -9, -5.5), 0.55)):
    place_np(loc, Euler(tuple(rng.uniform(0, 6, 3))), s)

# ---------- molecules: H2O2 arrives, H2O and O2 leave (real bond lengths and angles) ----------
def mol(atoms, loc, rot):
    M = Euler(rot).to_matrix()
    for el, p in atoms:
        pp = Vector(loc) + M @ Vector(p)
        C.spheres("m" + el, [tuple(pp)], 0.098 if el == 'O' else 0.06, OX if el == 'O' else HY, sub=4)
def h2o2():
    oo = 0.1475; oh = 0.0965; ang = math.radians(94.8); dih = math.radians(111.5)
    O1 = np.array([0, 0, 0]); O2 = np.array([oo, 0, 0])
    H1 = O1 + oh * np.array([math.cos(ang), math.sin(ang), 0])          # O-O-H angle 94.8 deg
    H2 = O2 + oh * np.array([-math.cos(ang), math.sin(ang) * math.cos(dih), math.sin(ang) * math.sin(dih)])  # dihedral 111.5 deg
    return [('O', O1), ('O', O2), ('H', H1), ('H', H2)]
def h2o():
    a = math.radians(104.5) / 2; d = 0.0958
    return [('O', (0, 0, 0)), ('H', (d * math.sin(a), d * math.cos(a), 0)), ('H', (-d * math.sin(a), d * math.cos(a), 0))]
def o2(): return [('O', (0, 0, 0)), ('O', (0.121, 0, 0))]
for v, kind, rr in (((-2.9, -1.6, 1.9), 'h2o2', (0.3, 1.2, 0.4)), ((2.6, -2.2, 2.4), 'h2o2', (1.1, 0.2, 2.0)),
                    ((-3.6, -0.8, -1.2), 'h2o2', (2.0, 0.7, 0.1)), ((3.3, -1.0, -0.3), 'h2o', (0.4, 0.9, 1.7)),
                    ((1.2, -2.6, 3.4), 'o2', (0.2, 0.6, 0.9)), ((-1.4, -3.4, -2.7), 'h2o', (1.2, 0.3, 0.5)),
                    ((-4.6, -4.2, 3.6), 'h2o2', (0.9, 1.4, 0.2)), ((4.2, -4.8, 1.0), 'o2', (1.6, 0.1, 0.4))):
    mol({'h2o2': h2o2, 'h2o': h2o, 'o2': o2}[kind](), v, rr)
# streaks: reactive oxygen (red tails) fly in, cleaned products (cyan tails) fly out
def ring_items(nn, inward, r0, r1, seed):
    rr = np.random.default_rng(seed); items = []
    for _ in range(nn):
        d = rr.normal(0, 1, 3); d[1] -= 0.9; d /= np.linalg.norm(d)
        head = d * (r0 if inward else r1)
        items.append((tuple(head), tuple(-d if inward else d), rr.uniform(1.5, 3.8), rr.uniform(0.012, 0.03)))
    return items
C.streaks("ros", ring_items(30, True, 3.9, 0, 3), ROS)
C.streaks("clean", ring_items(20, False, 0, 5.2, 9), CLEAN)

# ---------- backdrop: magenta -> navy gradient plane far behind ----------
bg = bpy.data.materials.new("bg"); bg.use_nodes = True; nt = bg.node_tree; N = nt.nodes
for x in list(N):
    if x.type != 'OUTPUT_MATERIAL': N.remove(x)
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); ramp = N.new('ShaderNodeValToRGB'); em = N.new('ShaderNodeEmission')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], ramp.inputs[0])
ramp.color_ramp.elements[0].color = (0.10, 0.01, 0.06, 1); ramp.color_ramp.elements[1].color = (0.015, 0.02, 0.10, 1)
e = ramp.color_ramp.elements.new(0.45); e.color = (0.32, 0.03, 0.22, 1)
nt.links.new(ramp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 0.6
nt.links.new(em.outputs[0], next(x for x in N if x.type == 'OUTPUT_MATERIAL').inputs[0])
bpy.ops.mesh.primitive_plane_add(size=150, location=(0, 90, 0), rotation=(math.radians(90), 0, 0))
bpy.context.active_object.data.materials.append(bg)

# ---------- lights and camera ----------
C.area("key", (-14, -16, 14), (0, 0, 0), 1100, (0.95, 0.95, 1.0), 8)
C.area("rim", (10, 14, 8), (0, 0, 0), 3500, (0.45, 0.6, 1.0), 6)
C.area("rim2", (-10, 12, -6), (0, 0, 0), 1800, (1.0, 0.3, 0.6), 6)
C.camera((3.0, -21.0, 4.5), (0.9, 0, -1.6), 85, focus=(0, -2.4, 0.5), fstop=2.8)
C.render(args.out)
