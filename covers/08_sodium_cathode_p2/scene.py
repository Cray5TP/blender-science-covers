# Cover-style concept: a P2-type layered oxide cathode for sodium-ion batteries, Na2/3(Ni1/3Mn2/3)O2, cracks open;
# light leaks through the gap and Na+ ions erupt. Hexagonal plate like a real P2 particle. Units: 1 = 1 angstrom.
# Real structure: COD 4002260 (public domain, bundled in data/). MO6 octahedra (Mn purple, Ni teal), O at the corners,
# Na between layers filled at random according to site occupancy.
# The top ~23% of the frame is kept free of atoms and light streaks so a title can sit there.
# Run: blender -b --python covers/08_sodium_cathode_p2/scene.py -- --out out.png --samples 64 --res 1600 2120
import os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import bpy
from mathutils import Vector, Matrix, Euler
import cif
import bl_common as B

args = B.parse_args(res=(800, 1060), samples=48)
rng = np.random.default_rng(3)
sc = B.setup(args, bg=(0.003, 0.004, 0.010))
B.camera(Vector((-25, -120, 62)), Vector((0, 0, 52)), 35, focus=Vector((0, -10, 25)), fstop=2.5)
TOPY = 0.77   # nothing above this screen height (title area)
NA, NCZ, RP = 40, 4, 42
atoms, M = cif.supercell(os.path.join(HERE, "data", "cod_4002260_P2_NaNiMnO2.cif"), (NA, NA, NCZ))
ctr = M @ np.array([NA/2, NA/2, 0])
def hexd(p):   # hexagon distance (regular hexagonal plate)
    x, y = p[0], p[1]; return max(abs(x), abs(x/2 + y*math.sqrt(3)/2), abs(x/2 - y*math.sqrt(3)/2))
TM, O, NAp = [], [], []
seen = set()
for lab, el, p, occ in atoms:
    q = p - ctr
    if hexd(q) > RP: continue
    if el in ('Mn', 'Ni'):
        k = tuple(np.round(q, 2))
        if k in seen: continue           # Mn and Ni share one site (occupancy 2/3 and 1/3): place once, pick the element by occupancy
        seen.add(k); TM.append((q, 'Ni' if rng.random() < 1/3 else 'Mn'))
    elif el == 'O': O.append(q)
    elif el == 'Na':
        if rng.random() < occ: NAp.append(q)
O = np.array(O); NAp = np.array(NAp)
ztm = max(q[2] for q, _ in TM); NAp = NAp[(NAp[:, 2] < ztm) & (NAp[:, 2] > 0.5)]   # no Na exposed on the plate top and bottom: only between layers
zmax = M[2, 2]*NCZ; print("TM", len(TM), "O", len(O), "Na", len(NAp), "thick A", round(zmax, 1))
# crack: a jagged surface through the middle (splits whole octahedra = breaks along bonds); the halves move apart and twist slightly
def side(p):
    return p[0] + 3.5*math.sin(p[1]*0.21) + 2.5*math.sin(p[2]*0.37 + 1.0) + 0.10*p[1] > 0
GAP = 9.0
Mside = {False: Matrix.Translation((-GAP, -1.5, 0)) @ Euler((0, 0.05, 0.035)).to_matrix().to_4x4(),
         True: Matrix.Translation((GAP, 1.5, 1.0)) @ Euler((0.02, -0.06, -0.03)).to_matrix().to_4x4()}
def mv(p, s=None):
    s = side(p) if s is None else s; return np.array(Mside[s] @ Vector(p))
oct_mn, oct_ni, Oused = [], [], []
idx = {}
for j, q in enumerate(O): idx.setdefault(tuple((q // 2.5).astype(int)), []).append(j)
for q, el in TM:
    c = (q // 2.5).astype(int); vs = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                vs += [O[j] for j in idx.get((c[0]+dx, c[1]+dy, c[2]+dz), ()) if np.linalg.norm(O[j] - q) < 2.3]
    if len(vs) != 6: continue      # skip incomplete octahedra at the plate edge
    s = side(q); pts = np.array([mv(v, s) for v in vs])
    (oct_ni if el == 'Ni' else oct_mn).append(pts); Oused += list(pts)
mMn = B.pmat("MnO6", (0.30, 0.20, 0.62), rough=0.12, coat=0.8, trans=0.25, ior=1.7, film=260)
mNi = B.pmat("NiO6", (0.10, 0.55, 0.58), rough=0.12, coat=0.8, trans=0.25, ior=1.7, film=300)
mO = B.pmat("O", (0.85, 0.20, 0.16), rough=0.3, coat=0.4)
mNa = B.pmat("Na", (0.95, 0.62, 0.16), rough=0.25, coat=0.6, emit=((1.0, 0.55, 0.12), 0.25))
mNaHot = B.pmat("Na_out", (0.55, 0.28, 0.05), rough=0.3, emit=((1.0, 0.45, 0.06), 4.5))
mTrail = B.glow_mat("trail", (1.0, 0.42, 0.06), 4.5)
B.hulls("MnO6", oct_mn, mMn); B.hulls("NiO6", oct_ni, mNi)
Ou = np.unique(np.round(np.array(Oused), 3), axis=0); B.spheres("O", Ou, 0.42, mO)
print("octahedra Mn", len(oct_mn), "Ni", len(oct_ni))
# Na inside the crystal: sites near the crack (where it already left) stay empty
stay = [mv(q) for q in NAp if abs(q[0] + 3.5*math.sin(q[1]*0.21) + 2.5*math.sin(q[2]*0.37 + 1.0) + 0.10*q[1]) > 9]
B.spheres("Na_in", np.array(stay), 0.72, mNa)
# erupting Na+: fan out up and forward from the open interlayer channels at the crack, a few from the plate edge too
out, trails = [], []
for i in range(300):
    z = rng.choice(np.unique(np.round(NAp[:, 2], 1)))          # start at a real Na layer height
    y = rng.uniform(-RP*0.75, RP*0.75)
    src = Vector((0, y, z)); d = Vector((rng.normal(0, 0.35), -0.55 + rng.normal(0, 0.35), 1.0 + rng.normal(0, 0.25))).normalized()
    r = rng.uniform(6, 80) * (0.4 + 0.6*rng.random())
    p = src + d*r
    if p.z > 105 or B.screen(p).y > TOPY: continue
    out.append(p); trails.append((p, d, 3 + r*0.35, 0.55))
for i in range(90):                                            # Na leaking from interlayer channels on the plate side
    z = rng.choice(np.unique(np.round(NAp[:, 2], 1))); th = rng.uniform(0, 2*math.pi)
    dr = Vector((math.cos(th), math.sin(th), 0)); src = dr*RP*0.98 + Vector((0, 0, z))
    d = (dr + Vector((0, 0, rng.uniform(0.0, 0.5)))).normalized(); r = rng.uniform(3, 30)
    p = Vector(mv(np.array(src), side(np.array(src)))) + d*r
    if B.screen(p).y > TOPY: continue
    out.append(p); trails.append((p, d, 2 + r*0.4, 0.55))
B.spheres("Na_out", [tuple(p) for p in out], 0.75, mNaHot)
B.streaks("Na_trails", trails, mTrail)
print("Na erupting", len(out))
# light inside the crack: a few strong orange point lights (an emissive sheet looks like flat paper)
for y in (-25, 0, 25):
    B.point(f"crack_pt{y}", (0, y, zmax*0.5), 1.5e4, (1.0, 0.45, 0.10), 2)
B.area("key", (-120, -140, 170), (0, 0, 15), 3.5e5, (0.75, 0.82, 1.0), 60, 40)
B.area("rim", (60, 170, 60), (0, 0, 15), 8e5, (0.45, 0.45, 1.0), 40, 120)
B.area("fill", (150, -80, -40), (0, 0, 15), 5e4, (0.6, 0.5, 1.0), 120, 120)
B.render(args.out)
