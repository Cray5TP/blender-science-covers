# Cover-style concept: CO2 swirls into a giant MOF-5 crystal and gets trapped in its pores.
# Real framework: MOF-5 Zn4O(BDC)3, COD 1516287 (public domain, bundled in data/). Units: 1 = 1 angstrom.
# The top ~23% of the frame is kept free of atoms and light streaks so a title can sit there.
# Run: blender -b --python covers/07_mof_co2_capture/scene.py -- --out out.png --samples 64 --res 1600 2120
import os, sys, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import bpy
from mathutils import Vector
import cif
import bl_common as B

args = B.parse_args(res=(800, 1060), samples=48)
random.seed(5); rng = np.random.default_rng(5)
sc = B.setup(args, bg=(0.002, 0.006, 0.012))
NC, NCZ = 5, 3        # 5x5 cells wide, only 3 deep: more layers behind the pores would hide the lattice
atoms, M = cif.supercell(os.path.join(HERE, "data", "cod_1516287_MOF5.cif"), (NC, NC, NCZ))
A = M[0, 0]; el = np.array([e for _, e, _, _ in atoms]); X = np.array([p for _, _, p, _ in atoms])
# cut the crystal faces cleanly at the node (Zn4O) planes: node planes are at a/4 + k*a/2
lo, hi = A/4 - 2.4, A/4 + (2*NC - 1)*A/2 + 2.4
hiz = A/4 + (2*NCZ - 1)*A/2 + 2.4
keep = np.all((X[:, :2] >= lo) & (X[:, :2] <= hi), 1) & (X[:, 2] >= lo) & (X[:, 2] <= hiz); el, X = el[keep], X[keep]
X = X - np.array([(lo + hi)/2, (lo + hi)/2, hiz])   # top face at z=0, centre at x=y=0
L = hi - lo; print("atoms", len(X), "crystal edge A", round(L, 1))
cl = Vector((-20, -55, 95)); look = Vector((0, 34, 0))
B.camera(cl, look, 30, focus=Vector((0, 2 * A / 2, 6)), fstop=2.2)
TOPY = 0.77   # nothing above this screen height (title area)
# neighbour search with a cell hash
def pairs(i_sel, j_sel, rmax):
    idx = {}
    for j in np.nonzero(j_sel)[0]: idx.setdefault(tuple((X[j] // 2.5).astype(int)), []).append(j)
    out = []
    for i in np.nonzero(i_sel)[0]:
        c = (X[i] // 2.5).astype(int)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in idx.get((c[0]+dx, c[1]+dy, c[2]+dz), ()):
                        if j != i and np.linalg.norm(X[i] - X[j]) < rmax: out.append((i, j))
    return out
isC, isO, isH, isZn = el == 'C', el == 'O', el == 'H', el == 'Zn'
bl = [(i, j) for i, j in pairs(isC, isC, 1.6) if i < j] + pairs(isC, isO, 1.45) + pairs(isC, isH, 1.15)
zno = pairs(isZn, isO, 2.1)
tet = {}
for i, j in zno: tet.setdefault(i, []).append(X[j])
mZn = B.pmat("ZnO4", (0.08, 0.50, 0.60), rough=0.10, trans=0.2, ior=1.5, coat=0.7, emit=((0.15, 0.75, 0.85), 0.6))
mC = B.pmat("C", (0.10, 0.11, 0.13), rough=0.28, coat=0.5)
mO = B.pmat("O", (0.85, 0.16, 0.12), rough=0.3, coat=0.4)
mH = B.pmat("H", (0.92, 0.93, 0.95), rough=0.35)
mBond = B.pmat("bond", (0.42, 0.45, 0.50), rough=0.3, metal=0.3, coat=0.5)
B.hulls("ZnO4", [np.array(v) for v in tet.values() if len(v) == 4], mZn)
B.spheres("C", X[isC], 0.55, mC); B.spheres("H", X[isH], 0.34, mH)
B.spheres("O", X[isO], 0.55, mO)
B.bonds("bonds", [(X[i], X[j]) for i, j in bl], 0.30, mBond)
print("ZnO4 tetra", sum(1 for v in tet.values() if len(v) == 4), "bonds", len(bl))

# ---- CO2 (O=C=O, C-O 1.16 angstrom) ----
mCO2c = B.pmat("CO2_C", (0.18, 0.18, 0.20), rough=0.25, coat=0.6)
mCO2o = B.pmat("CO2_O", (1.0, 0.30, 0.12), rough=0.25, emit=((1.0, 0.32, 0.08), 1.6))
mTrail = B.glow_mat("trail", (1.0, 0.40, 0.08), 3.5)
mTrap = B.pmat("CO2_trap", (0.6, 0.9, 1.0), rough=0.2, emit=((0.35, 0.85, 1.0), 4.0))
cC, cO, trails, trapC, trapO = [], [], [], [], []
def co2(p, d, store_c, store_o):
    d = Vector(d).normalized(); p = Vector(p)
    store_c.append(p); store_o += [p + d*1.16, p - d*1.16]
# vortex: CO2 spirals down into a pore entrance on the top face.
# The crystal is centred on 0 with an even number of nodes (2*NC), so the centre lies between nodes = on a pore axis.
PX, PY = 0.0, 2 * A/2    # pore the vortex enters (2 rows in from the centre)
H0, R0, TURNS, NMOL = 46, 40, 2.2, 900
def spiral(s):   # s=0 high and wide -> s=1 pore entrance
    r = R0 * (1 - s)**1.25 + 2.0
    th = 2*math.pi*TURNS*s + 0.6
    z = H0 * (1 - s)**1.1 + 1.5
    return Vector((PX + r*math.cos(th), PY + r*math.sin(th), z))
for k in range(NMOL):
    s = rng.random()**1.25   # more molecules on the outer rings so the entrance does not clump
    p = spiral(s) + Vector(rng.normal(0, 1, 3)) * (1.2 + 5.0*(1 - s))
    t = (spiral(min(s + 0.004, 1)) - spiral(max(s - 0.004, 0))).normalized()
    if p.z < 1.0 or B.screen(p).y > TOPY: continue
    co2(p, Vector(rng.normal(0, 1, 3)), cC, cO)
    trails.append((p + t*1.6, t, 3 + 16*(1 - s)*rng.random() + 4*s, 0.32))
# trapped CO2: near the real adsorption sites beside Zn4O nodes ("cup" sites), within three layers of the top
zno_count = {}   # mu4-O (node centre oxygen) = O bonded to four Zn
for i, j in zno: zno_count[j] = zno_count.get(j, 0) + 1
node_centers = np.array([X[j] for j, n in zno_count.items() if n == 4])
print("Zn4O nodes", len(node_centers))
for c in node_centers:
    if c[2] < -2.2*A/2 or math.hypot(c[0] - PX, c[1] - PY) > 40 or rng.random() > 0.8: continue
    for _ in range(2):
        dvec = rng.normal(0, 1, 3); dvec /= np.linalg.norm(dvec)
        p = c + dvec * 5.6   # ~5.6 angstrom from the node centre (cup-site distance)
        co2(p, Vector(rng.normal(0, 1, 3)), trapC, trapO)
B.spheres("co2C", [tuple(v) for v in cC], 0.36, mCO2c); B.spheres("co2O", [tuple(v) for v in cO], 0.42, mCO2o)
B.spheres("trapC", [tuple(v) for v in trapC], 0.36, mTrap); B.spheres("trapO", [tuple(v) for v in trapO], 0.42, mTrap)
B.streaks("trails", trails, mTrail)
print("CO2 storm", len(cC), "trapped", len(trapC))
# light below the entrance (the pull)
B.point("core", (PX, PY, -A*0.75), 60000, (0.45, 0.85, 1.0), 3)
B.point("core2", (PX, PY, -A*1.4), 60000*0.6, (0.35, 0.7, 1.0), 3)
# lights
B.area("key", (-120, -90, 160), (0, 0, -20), 4.0e5, (1.0, 0.86, 0.72), 60, 40)
B.area("rim", (90, 160, 60), (0, 0, -10), 9.0e5, (0.40, 0.62, 1.0), 30, 120)
B.area("fill", (160, -80, -60), (0, 0, -30), 6.0e4, (0.5, 0.7, 1.0), 120, 120)
B.area("storm", (-40, -60, 160), (0, 0, 60), 1.0e5, (1.0, 0.7, 0.45), 30, 30)
B.render(args.out)
