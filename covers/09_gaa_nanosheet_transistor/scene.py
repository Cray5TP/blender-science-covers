# Cover-style concept: a gate-all-around (GAA) nanosheet transistor on a wafer blows apart layer by layer;
# electrons that were crossing the channel burst out as light streaks.
# Units: 1 = 1 nm. Dimensions follow public ratios of 2-3 nm class GAA nodes: 3 nanosheets (thickness 5, width 30,
# vertical pitch 11), gate length 12, spacer 5, gate pitch 44 (CPP), 1.5 nm high-k (HfO2) plus metal gate wrapping the sheet.
# Sheet surface atoms use the real Si(100) surface lattice (0.384 nm). Not any company's drawing.
# The top ~23% of the frame is kept free of atoms and light streaks so a title can sit there.
# Run: blender -b --python covers/09_gaa_nanosheet_transistor/scene.py -- --out out.png --samples 64 --res 1600 2120
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import bl_common as B
args = B.parse_args(res=(800, 1060), samples=48)
rng = np.random.default_rng(11)
sc = B.setup(args, bg=(0.002, 0.005, 0.010))
B.camera(Vector((-105, -150, 92)), Vector((4, 0, 58)), 50, focus=Vector((0, 0, 30)), fstop=2.8)
TOPY = 0.77   # nothing above this screen height (title area)

TS, WS, PITCH, Z0 = 5.0, 30.0, 11.0, 6.0          # sheet thickness, width, vertical pitch, first sheet bottom height
LG, SP, CPP, HK, MG = 12.0, 5.0, 44.0, 1.5, 4.0    # gate length, spacer, gate pitch, high-k, metal thickness
XS = LG/2 + SP                                     # where the sheet enters the source/drain epi
XE = CPP/2 + 6                                     # outer end of the epi

mSi = B.pmat("Si", (0.33, 0.36, 0.42), rough=0.22, metal=0.55, coat=0.6, film=320)
mSiAtom = B.pmat("SiAtom", (0.55, 0.62, 0.75), rough=0.25, metal=0.3, coat=0.5)
mHK = B.pmat("HfO2", (1.0, 0.55, 0.15), rough=0.05, trans=0.6, ior=1.9, emit=((1.0, 0.45, 0.10), 1.5))
mTiN = B.pmat("TiN_W", (0.95, 0.70, 0.36), rough=0.22, metal=1.0)
mSiN = B.pmat("SiN", (0.80, 0.86, 0.92), rough=0.15, trans=0.75, ior=1.6)
mEpiS = B.pmat("SiGe_epi", (0.16, 0.24, 0.40), rough=0.32, metal=0.25, coat=0.5, film=420)
mW = B.pmat("W", (0.62, 0.64, 0.68), rough=0.25, metal=1.0)
mOx = B.pmat("STI", (0.12, 0.16, 0.22), rough=0.15, trans=0.3, coat=0.6)
mSub = B.pmat("substrate", (0.16, 0.18, 0.22), rough=0.25, metal=0.5, film=380)
mE = B.glow_mat("electron", (0.25, 0.75, 1.0), 5)
mEcore = B.pmat("e_core", (0.6, 0.95, 1.0), emit=((0.45, 0.88, 1.0), 10))

def box(bm, lo, hi, M=Matrix.Identity(4)):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        v.co = Vector([lo[i] + (v.co[i] + 0.5)*(hi[i] - lo[i]) for i in range(3)]); v.co = M @ v.co
def obj(name, fill, mat, bevel=0.35):
    bm = bmesh.new(); fill(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat); o = B.link(bpy.data.objects.new(name, me))
    if bevel:
        bv = o.modifiers.new("bv", 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
        o.modifiers.new("ws", 'WEIGHTED_NORMAL')
    return o
def epi_pts(x0, x1):   # diamond-shaped {111}-faceted epi cross-section
    yz = [(0, -1), (14, 3), (20, 19), (15, 35), (0, 39), (-15, 35), (-20, 19), (-14, 3)]
    return [Vector((x, y, z)) for x in (x0, x1) for y, z in yz]

# ---- exploded layout: every layer lifts up (with a slight tilt); epi and contacts move outward ----
EX = 1.0
lift = [0, 11*EX, 24*EX, 38*EX]          # 0 = substrate, 1..3 = sheets
tilt = [Euler((0, 0, 0)), Euler((0.03*EX, -0.05*EX, 0.02*EX)), Euler((-0.04*EX, 0.06*EX, -0.03*EX)), Euler((0.05*EX, 0.04*EX, 0.05*EX))]
def M_layer(k, zc):
    return Matrix.Translation((0, 0, lift[k] + zc)) @ tilt[k].to_matrix().to_4x4() @ Matrix.Translation((0, 0, -zc))

# substrate (fin base) + STI
obj("fin", lambda bm: box(bm, (-60, -WS/2, -30), (60, WS/2, 0)), mSub, 0.5)
obj("sti", lambda bm: (box(bm, (-60, -45, -30), (60, -WS/2 - 2, -4)), box(bm, (-60, WS/2 + 2, -30), (60, 45, -4))), mOx, 0.5)
sheets_z = []
for k in (1, 2, 3):
    zb = Z0 + (k-1)*PITCH; zc = zb + TS/2; M = M_layer(k, zc); sheets_z.append((zb, M))
    obj(f"sheet{k}", lambda bm: box(bm, (-XE + 3, -WS/2, zb), (XE - 3, WS/2, zb + TS), M), mSi, 0.6)
    # high-k shell + metal gate ring (wraps the sheet on all four sides)
    def ring(bm, t0, t1):
        y0, y1, z0, z1 = -WS/2 - t0, WS/2 + t0, zb - t0, zb + TS + t0
        Y0, Y1, Z0_, Z1 = -WS/2 - t1, WS/2 + t1, zb - t1, zb + TS + t1
        for lo, hi in (((-LG/2, Y0, Z0_), (LG/2, Y1, z0)), ((-LG/2, Y0, z1), (LG/2, Y1, Z1)),
                       ((-LG/2, Y0, z0), (LG/2, y0, z1)), ((-LG/2, y1, z0), (LG/2, Y1, z1))): box(bm, lo, hi, M)
    obj(f"hk{k}", lambda bm: ring(bm, 0.05, HK), mHK, 0.25)
    obj(f"gate{k}", lambda bm: ring(bm, HK, HK + MG), mTiN, 0.6)
    # SiN spacer rings
    def spacer(bm):
        for s in (-1, 1):
            x0, x1 = sorted((s*LG/2, s*XS))
            y0, y1, z0, z1 = -WS/2 - HK - MG, WS/2 + HK + MG, zb - HK - MG + 1.2, zb + TS + HK + MG - 1.2
            for lo, hi in (((x0, y0, z0), (x1, y1, zb)), ((x0, y0, zb + TS), (x1, y1, z1)), ((x0, y0, zb), (x1, -WS/2, zb + TS)), ((x0, WS/2, zb), (x1, y1, zb + TS))): box(bm, lo, hi, M)
    obj(f"spacer{k}", spacer, mSiN, 0.4)
# gate cap (top, flies highest) + gate contact
ztop = Z0 + 2*PITCH + TS + HK + MG
Mcap = Matrix.Translation((0, 0, 48*EX)) @ Euler((0.06*EX, -0.08*EX, 0.04*EX)).to_matrix().to_4x4()
obj("gatecap", lambda bm: box(bm, (-LG/2, -WS/2 - 12, ztop), (LG/2, WS/2 + 12, ztop + 14), Matrix.Translation((0, 0, 0)) @ Mcap), mTiN, 0.8)
# source/drain epi + tungsten contacts: pushed outward (+-x) and up
for s, nm in ((-1, "source"), (1, "drain")):
    Me = Matrix.Translation((s*22*EX, 0, 6*EX)) @ Euler((0, s*0.10*EX, s*0.04*EX)).to_matrix().to_4x4()
    pts = [Me @ p for p in epi_pts(*sorted((s*XS, s*XE)))]
    B.hulls(nm, [np.array(pts)], mEpiS)
    obj(nm + "_W", lambda bm: box(bm, (min(s*(XS+3), s*(XE-3)), -10, 41), (max(s*(XS+3), s*(XE-3)), 10, 56), Matrix.Translation((0, 0, 4*EX)) @ Me), mW, 0.6)

# sheet surface atoms: Si(100) surface lattice 0.384 nm, on the top and sides (the part outside the gate)
SURF = 0.384
pts = []
for zb, M in sheets_z:
    xs = np.arange(-XE + 3.2, XE - 3.2, SURF); ys = np.arange(-WS/2 + 0.2, WS/2 - 0.1, SURF)
    gx, gy = np.meshgrid(xs, ys); gx, gy = gx.ravel(), gy.ravel()
    keep = np.abs(gx) > LG/2 + HK + MG + 0.4
    for x, y in zip(gx[keep], gy[keep]): pts.append(M @ Vector((x, y, zb + TS + 0.08)))
    zs = np.arange(zb + 0.2, zb + TS - 0.1, SURF)
    for x in xs[np.abs(xs) > LG/2 + HK + MG + 0.4]:
        for z in zs:
            pts.append(M @ Vector((x, -WS/2 - 0.08, z))); pts.append(M @ Vector((x, WS/2 + 0.08, z)))
B.spheres("Si_atoms", [tuple(p) for p in pts], 0.15, mSiAtom, sub=2)
print("Si surface atoms", len(pts))

# ---- electrons: source -> drain along the channel (sheet), plus streaks bursting between layers and toward the drain ----
items, cores = [], []
for zb, M in sheets_z:
    for i in range(int(70)):
        x = rng.uniform(-XE + 6, XE + 4); y = rng.uniform(-WS/2 + 2, WS/2 - 2); z = zb + TS + rng.uniform(0.6, 3.5)
        if abs(x) < LG/2 + HK + MG + 1: continue
        p = M @ Vector((x, y, z)); d = (M.to_3x3() @ Vector((1, rng.normal(0, 0.05), rng.normal(0, 0.05)))).normalized()
        items.append((p, d, rng.uniform(4, 14), rng.uniform(0.12, 0.26))); cores.append(p)
# burst: streaks spreading (mostly up and forward) from the sheet ends (drain side) and the gaps between layers
centers = [M @ Vector((XE - 2, 0, zb + TS/2)) for zb, M in sheets_z] + [M @ Vector((0, 0, zb + TS + 6)) for zb, M in sheets_z]
for i in range(int(240)):
    c = centers[i % len(centers)]
    if i % len(centers) < 3: d = Vector((1.0, rng.normal(0, 0.45), abs(rng.normal(0, 0.45)) + 0.15))   # drain end: fan along the current direction (+x)
    else: d = Vector((rng.normal(0.3, 0.6), rng.normal(0, 0.6), 1.0))   # layer gaps: upward
    d.normalize()
    r = rng.uniform(4, 60)**1.0
    p = c + d*r
    if p.z > 92 or abs(p.y) > 90 or B.screen(p).y > TOPY: continue
    items.append((p, d, rng.uniform(3, 9) + r*0.45, rng.uniform(0.10, 0.30))); cores.append(p)
B.streaks("electrons", items, mE)
B.spheres("e_cores", [tuple(p) for p in cores], 0.16, mEcore, sub=2)
print("electron streaks", len(items))
# flying fragments (high-k and metal debris)
frag = []
for i in range(int(160)):
    c = centers[rng.integers(len(centers))] + Vector(rng.normal(0, 1, 3))*rng.uniform(5, 45)
    if c.z < 2 or B.screen(c).y > TOPY: continue
    frag.append(c)
def frags(bm):
    for c in frag:
        s = rng.uniform(0.4, 1.6); R_ = Euler(rng.uniform(0, 3.14, 3)).to_matrix().to_4x4()
        box(bm, (-s, -s*0.6, -s*0.3), (s, s*0.6, s*0.3), Matrix.Translation(c) @ R_)
obj("frags", frags, mTiN, 0.08)
point_glow = B.point("core_glow", (XE - 4, 0, Z0 + PITCH + lift[2]), 2.5e4, (0.4, 0.85, 1.0), 2)

# ---- wafer plane: the same transistors (not exploded) in rows at real pitch (gate 44 nm, fin row spacing 70 nm) ----
mWafer = B.pmat("wafer", (0.05, 0.06, 0.08), rough=0.12, metal=0.7, film=450)
obj("wafer", lambda bm: box(bm, (-3000, -3000, -32), (3000, 3000, -30)), mWafer, 0)
CR = 135   # empty radius around the hero (nm)
def segs(a0, a1, c, r):    # remove the part of segment [a0,a1] that lies inside the crater (radius r around the origin)
    if abs(c) >= r: return [(a0, a1)]
    h = math.sqrt(r*r - c*c); return [(a0, -h), (h, a1)]
def array_gates(bm):
    for ix in range(-16, 17):
        x0 = ix*CPP
        for y0, y1 in segs(-900, 900, x0, CR):
            box(bm, (x0 - LG/2 - HK - MG, y0, -30), (x0 + LG/2 + HK + MG, y1, ztop - 2))
def array_fins(bm):
    for iy in range(-12, 13):
        yc = iy*70
        for x0, x1 in segs(-16*CPP - 20, 16*CPP + 20, yc, CR):
            box(bm, (x0, yc - WS/2, -30), (x1, yc + WS/2, Z0 + 2*PITCH + TS))
obj("array_gates", array_gates, mTiN, 0.6)
obj("array_fins", array_fins, mEpiS, 0.6)

# lights
B.area("key", (-160, -150, 260), (0, 0, 30), 6e5, (1.0, 0.85, 0.68), 80, 60)
B.area("rim", (220, 260, 120), (0, 0, 30), 1.4e6, (0.35, 0.6, 1.0), 60, 160)
B.area("fill", (-240, -40, 20), (0, 0, 30), 1.2e5, (0.45, 0.65, 1.0), 120, 120)
B.area("under", (0, -60, -10), (0, 0, 60), 3e4, (0.3, 0.75, 1.0), 40, 40)
B.render(args.out)
