# Cover-style concept: moire superlattice of twisted bilayer graphene.
# Two graphene sheets (a = 0.246 nm, interlayer 0.335 nm) rotated by theta: the AA sites, where atoms sit on top
# of each other, repeat as a large moire pattern. Inspired by "magic-angle" work (Cao et al. 2018, doi:10.1038/nature26160).
# Here theta = 3.2 deg (moire period ~ 4.4 nm) so the pattern is easy to see.
# Technique: an atomic plane running to the horizon, one hot colour - only the AA sites glow gold.
# Run: blender -b --python covers/05_twisted_bilayer_graphene/scene.py -- --out out.png --samples 64 --res 1632 2160
import os, sys, math
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import bpy
import bl_common as C

args = C.parse_args(res=(816, 1080), samples=48)
sc = C.setup(args, bg=(0.0, 0.0, 0.0))
A = 0.246; TH = math.radians(3.2); D = 0.335
def layer(theta, R, cx=0.0, cy=0.0):
    a1 = np.array([A, 0]); a2 = np.array([A / 2, A * math.sqrt(3) / 2])
    n = int(R / A * 1.3) + 2; i, j = np.meshgrid(np.arange(-n, n), np.arange(-n, n), indexing='ij')
    base = i.ravel()[:, None] * a1 + j.ravel()[:, None] * a2
    P = np.concatenate([base, base + (a1 + a2) / 3])        # two sublattices (honeycomb)
    c, s = math.cos(theta), math.sin(theta); P = P @ np.array([[c, s], [-s, c]])
    P = P + [cx, cy]
    keep = (np.abs(P[:, 0]) < 16) & (P[:, 1] > -4) & (P[:, 1] < 34)
    return P[keep]
bot = layer(-TH / 2, 40); top = layer(TH / 2, 40)
# AA degree: in-plane distance from each atom to the nearest atom of the other layer (small = stacked)
def nearest(P, Q, cell=0.3):
    g = defaultdict(list)
    for k, q in enumerate(Q): g[(int(q[0] // cell), int(q[1] // cell))].append(k)
    out = np.full(len(P), 9.0)
    for k, p in enumerate(P):
        gx, gy = int(p[0] // cell), int(p[1] // cell); best = 9.0
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for m in g.get((gx + dx, gy + dy), ()):
                    d = (p[0] - Q[m][0]) ** 2 + (p[1] - Q[m][1]) ** 2
                    if d < best: best = d
        out[k] = math.sqrt(best)
    return out
glow_t = np.clip(1 - nearest(top, bot) / 0.06, 0, 1) ** 2          # 0 (staggered) .. 1 (AA)
glow_b = np.clip(1 - nearest(bot, top) / 0.06, 0, 1) ** 2          # same for the bottom layer
print("atoms", len(top), len(bot))
# material: atom spheres whose gold emission is driven by the per-instance "glow" attribute
def atom_mat(name, base, emit_col, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = 0.22
    b.inputs['Metallic'].default_value = 0.3; b.inputs['Coat Weight'].default_value = 0.4
    b.inputs['Emission Color'].default_value = (*emit_col, 1)
    g = C.inst_attr(nt, 'glow'); mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = k
    nt.links.new(g, mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    return m
MT = atom_mat("top", (0.12, 0.10, 0.08), (1.0, 0.5, 0.1), 30.0)
MB = atom_mat("bot", (0.10, 0.22, 0.30), (0.15, 0.6, 1.0), 4.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=16, ring_count=8); proto = bpy.context.active_object
bpy.ops.object.shade_smooth()
pt = bpy.data.objects.new("pt", proto.data.copy()); C.link(pt); pt.data.materials.append(MT)
pb = bpy.data.objects.new("pb", proto.data.copy()); C.link(pb); pb.data.materials.append(MB)
proto.hide_render = True
r = 0.055
C.instances("top", np.c_[top, np.full(len(top), D)], pt, attrs={'glow': glow_t}, scale=np.full(len(top), r))
C.instances("bot", np.c_[bot, np.zeros(len(bot))], pb, attrs={'glow': glow_b}, scale=np.full(len(bot), r))
# bonds (top layer only, near the camera): C-C 0.142 nm
near = top[top[:, 1] < 7]
pairs = []
g = defaultdict(list)
for k, p in enumerate(near): g[(int(p[0] // 0.2), int(p[1] // 0.2))].append(k)
for k, p in enumerate(near):
    gx, gy = int(p[0] // 0.2), int(p[1] // 0.2)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for m in g.get((gx + dx, gy + dy), ()):
                if m > k and abs(np.hypot(*(near[m] - p)) - 0.142) < 0.01: pairs.append(((p[0], p[1], D), (near[m][0], near[m][1], D)))
C.bonds("bonds", pairs, 0.016, C.pmat("cc", (0.35, 0.3, 0.25), rough=0.3, metal=0.7), seg=6)
# glossy dark floor (reads like an hBN substrate, reflects the bottom layer)
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.25)); bpy.context.active_object.data.materials.append(C.pmat("sub", (0.01, 0.012, 0.02), rough=0.15, coat=0.5))
C.area("rim", (0, 40, 2.5), (0, 8, 0), 160, (1.0, 0.75, 0.5), 20, spread=40)
C.area("cool", (-12, -6, 6), (0, 4, 0), 300, (0.4, 0.6, 1.0), 6)
C.camera((0.6, -4.5, 4.2), (0.0, 7.0, -1.0), 28, focus=(0.2, 2.5, 0.3), fstop=1.4)
C.render(args.out)
