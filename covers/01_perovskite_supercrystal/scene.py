# Cover-style concept: collective emission (superfluorescence) of a CsPbBr3 perovskite nanocrystal superlattice.
# Units: 1 = 1 nm. Structure: cubic CsPbBr3 Pm-3m, a = 0.587 nm (COD 1533063).
# Corner-sharing PbBr6 octahedra, Cs in the voids.
# Run: blender -b --python covers/01_perovskite_supercrystal/scene.py -- --out out.png --samples 64 --res 1600 2120
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import bpy
from mathutils import Vector
import bl_common as C

args = C.parse_args(res=(540, 714))
sc = C.setup(args, bg=(0.002, 0.004, 0.006))
sc.cycles.transmission_bounces = 12; sc.cycles.max_bounces = 12

A = 0.587; NCELL = 12; EDGE = NCELL * A          # one nanocrystal edge ~ 7 nm
PITCH = EDGE + 2.0                                # ligand shell gap ~ 2 nm

# ---------- materials ----------
def nc_mat():
    # glass-like crystal whose emission strength is read per instance ("glow")
    m = bpy.data.materials.new("nc"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (0.55, 0.30, 0.03, 1); b.inputs['Roughness'].default_value = 0.12
    b.inputs['Transmission Weight'].default_value = 0.85; b.inputs['IOR'].default_value = 2.1
    b.inputs['Coat Weight'].default_value = 0.2
    b.inputs['Emission Color'].default_value = (0.25, 1.0, 0.35, 1)
    g = C.inst_attr(nt, 'glow'); mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1.0
    nt.links.new(g, mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    return m
NCM = nc_mat()
OCT = C.pmat("oct", (0.10, 0.70, 0.45), rough=0.08, trans=0.35, ior=1.9, coat=0.8, emit=((0.15, 1.0, 0.45), 0.9))
BR = C.pmat("br", (0.85, 0.55, 0.25), rough=0.25, coat=0.6)
CS = C.pmat("cs", (0.55, 0.35, 0.85), rough=0.3, coat=0.6, emit=((0.6, 0.3, 1.0), 1.2))
SUB = C.pmat("sub", (0.012, 0.014, 0.02), rough=0.18, coat=0.3)

# ---------- superlattice: a wide array of nanocrystals ----------
proto = C.rounded_box("nc_proto", (EDGE, EDGE, EDGE), EDGE * 0.09, seg=3, mat=NCM)
nx, ny = 23, 34
X, Y = np.meshgrid((np.arange(nx) - nx // 2) * PITCH, np.arange(ny) * PITCH - 3 * PITCH, indexing='ij')
P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, EDGE / 2)], 1)
rng = np.random.default_rng(7)
P[:, :2] += rng.normal(0, 0.18, (len(P), 2))     # slight disorder, like real self-assembly
rot = np.zeros_like(P); rot[:, 2] = rng.normal(0, 0.03, len(P))
# collective-emission wavefront: bright ring spreading from a centre, brightest on the ring
cen = np.array([0.0, 10 * PITCH]); r = np.linalg.norm(P[:, :2] - cen, axis=1)
R0 = 5.0 * PITCH; glow = 0.02 + 5.0 * np.exp(-((r - R0) / (0.9 * PITCH)) ** 2) + 0.8 * (r < R0) * np.exp(-r / (5 * PITCH))
glow *= 1 + rng.normal(0, 0.08, len(P))
# the hero crystal was lifted out of the array, leaving a gap
hole = np.argmin(np.linalg.norm(P[:, :2] - np.array([0, 2 * PITCH]), axis=1))
keep = np.ones(len(P), bool); keep[hole] = False
C.instances("array", P[keep], proto, attrs={'glow': glow[keep]}, rot=rot[keep])
hp = P[hole].copy()
bpy.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, 0)); fl = bpy.context.active_object; fl.data.materials.append(SUB)

# ---------- hero nanocrystal: atomic structure (octahedra) ----------
HC = Vector((hp[0] + 0.6, hp[1] - 1.5, 15.5))
def hero():
    n = NCELL; idx = np.arange(n)
    I, J, K = np.meshgrid(idx, idx, idx, indexing='ij')
    pb = (np.stack([I, J, K], -1).reshape(-1, 3) - (n - 1) / 2) * A
    groups = []
    for p in pb:
        groups.append(np.array([p + np.array(d) * A / 2 for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]))
    cs = (np.stack(np.meshgrid(np.arange(n - 1), np.arange(n - 1), np.arange(n - 1), indexing='ij'), -1).reshape(-1, 3) - (n - 2) / 2) * A
    o1 = C.hulls("oct", groups, OCT, shrink=0.06)     # Br sits on the octahedron corners, so no separate spheres
    o3 = C.spheres("cs", cs, 0.15, CS, sub=3)
    par = bpy.data.objects.new("hero", None); C.link(par)
    for o in (o1, o3): o.parent = par
    par.location = HC; par.rotation_euler = (math.radians(24), math.radians(-14), math.radians(33))
hero()
# green light spilling down from the hero crystal into its empty slot
C.point("hero_glow", (HC.x, HC.y, HC.z - 4.5), 600, (0.35, 1.0, 0.45), r=2.5)

# ---------- lights ----------
C.area("key", (-40, -30, 60), (0, 20, 0), 350, (1.0, 0.93, 0.85), 30)
C.area("rim", (10, 260, 40), (0, 40, 0), 25000, (0.35, 0.55, 1.0), 80, spread=60)
C.area("fill", (45, -40, 10), tuple(HC), 1200, (0.6, 0.8, 1.0), 20)

# ---------- camera ----------
C.camera((HC.x + 2.5, HC.y - 11.5, HC.z + 5.5), (HC.x - 0.2, HC.y + 4, HC.z - 3.2), 50, focus=tuple(HC), fstop=1.2)
sc.view_settings.exposure = -1.3                  # keep the crystal from blowing out to white
C.render(args.out)
