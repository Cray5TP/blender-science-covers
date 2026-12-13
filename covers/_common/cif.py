"""Tiny CIF reader (numpy only): cell, symmetry operators, atom sites -> Cartesian coordinates (angstrom).
shortcut: handles bracketed uncertainties and occupancies only; no magnetic or modulated structures. Use gemmi for those."""
import re, math, shlex
import numpy as np


def _num(s):
    s = re.sub(r"\(.*?\)", "", s)
    return float(s) if s not in ("?", ".") else 0.0


def read(path):
    lines = [l.strip() for l in open(path, encoding="utf-8", errors="replace")]
    cell, ops, sites = {}, [], []
    i = 0
    while i < len(lines):
        l = lines[i]
        m = re.match(r"_cell_(length_[abc]|angle_(alpha|beta|gamma))\s+(\S+)", l)
        if m: cell[m.group(1)] = _num(m.group(3))
        if l == "loop_":
            keys = []; i += 1
            while i < len(lines) and lines[i].startswith("_"): keys.append(lines[i].split()[0]); i += 1
            rows = []
            while i < len(lines) and lines[i] and not lines[i].startswith(("_", "loop_", "#", "data_")):
                rows.append(lines[i]); i += 1
            if any(k in ("_symmetry_equiv_pos_as_xyz", "_space_group_symop_operation_xyz") for k in keys):
                k = next(j for j, x in enumerate(keys) if x.endswith("_xyz"))
                ops += [shlex.split(r)[k] if len(keys) > 1 else r.strip("'\"") for r in rows]
            elif "_atom_site_fract_x" in keys:
                ix = {x: j for j, x in enumerate(keys)}
                for r in rows:
                    f = shlex.split(r)
                    typ = f[ix["_atom_site_type_symbol"]] if "_atom_site_type_symbol" in ix else f[ix["_atom_site_label"]]
                    el = re.match(r"[A-Z][a-z]?", typ).group(0)
                    occ = _num(f[ix["_atom_site_occupancy"]]) if "_atom_site_occupancy" in ix else 1.0
                    sites.append((f[ix["_atom_site_label"]], el, np.array([_num(f[ix[k]]) for k in ("_atom_site_fract_x", "_atom_site_fract_y", "_atom_site_fract_z")]), occ))
            continue
        i += 1
    a, b, c = cell["length_a"], cell["length_b"], cell["length_c"]
    al, be, ga = (math.radians(cell["angle_" + k]) for k in ("alpha", "beta", "gamma"))
    v = math.sqrt(1 - math.cos(al)**2 - math.cos(be)**2 - math.cos(ga)**2 + 2*math.cos(al)*math.cos(be)*math.cos(ga))
    M = np.array([[a, b*math.cos(ga), c*math.cos(be)],
                  [0, b*math.sin(ga), c*(math.cos(al) - math.cos(be)*math.cos(ga))/math.sin(ga)],
                  [0, 0, c*v/math.sin(ga)]])   # columns = lattice vectors
    return M, ops or ["x,y,z"], sites


def _apply(op, p):
    x, y, z = p
    return np.array([eval(t, {"x": x, "y": y, "z": z}) for t in op.lower().replace(" ", "").split(",")])


def unit_cell(path):
    """Unit-cell atoms after applying symmetry: [(label, element, fractional, occupancy)], lattice matrix."""
    M, ops, sites = read(path)
    out = []
    for lab, el, f, occ in sites:
        seen = []
        for op in ops:
            q = _apply(op, f) % 1.0
            if any(np.abs(((q - s) + 0.5) % 1.0 - 0.5).max() < 1e-3 for s in seen): continue
            seen.append(q); out.append((lab, el, q, occ))
    return out, M


def supercell(path, n):
    uc, M = unit_cell(path)
    atoms = []
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                for lab, el, f, occ in uc:
                    atoms.append((lab, el, M @ (f + (i, j, k)), occ))
    return atoms, M


if __name__ == "__main__":   # self-check: MOF-5 cell has 424 atoms (Zn32 O104 C192 H96); P2 oxide site counts
    import os, collections
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    uc, M = unit_cell(os.path.join(D, "07_mof_co2_capture", "data", "cod_1516287_MOF5.cif"))
    cnt = collections.Counter(e for _, e, _, _ in uc); print("MOF-5", dict(cnt)); assert cnt == {"Zn": 32, "O": 104, "C": 192, "H": 96}
    uc, M = unit_cell(os.path.join(D, "08_sodium_cathode_p2", "data", "cod_4002260_P2_NaNiMnO2.cif"))
    cnt = collections.Counter(l for l, _, _, _ in uc); print("P2", dict(cnt)); assert cnt["O1"] == 4 and cnt["Mn1"] == 2
    print("ok")
