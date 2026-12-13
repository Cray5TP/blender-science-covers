"""Measure every cover: render time, lines of code, object counts. Writes analysis/results.json and renders/NN_name.png.

    python analysis/measure.py --blender C:/blender-5.2.4/blender.exe [--long-side 1600] [--samples 64] [--budget 180]

Each cover is rendered with Cycles (GPU if found). If it takes longer than --budget seconds it is killed and
re-rendered with Eevee, and the result says so. Times are Blender's own render time (scene build excluded) and
wall time (process start to PNG written, build included).
"""
import argparse, json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COVERS = sorted(d for d in os.listdir(os.path.join(ROOT, "covers")) if os.path.exists(os.path.join(ROOT, "covers", d, "scene.py")))


def loc(path):
    """Code lines: not blank, not a pure comment."""
    return sum(1 for l in open(path, encoding="utf-8") if l.strip() and not l.strip().startswith("#"))


def default_res(path):
    m = re.search(r"parse_args\(res=\((\d+),\s*(\d+)\)", open(path, encoding="utf-8").read())
    return int(m.group(1)), int(m.group(2))


def run(exe, name, res, samples, engine, out, timeout):
    t = time.time()
    try:
        p = subprocess.run([exe, "-b", "--factory-startup", "--python", os.path.join(ROOT, "covers", name, "scene.py"), "--",
                            "--out", out, "--samples", str(samples), "--res", str(res[0]), str(res[1]), "--engine", engine],
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    stats = next((json.loads(l[6:]) for l in p.stdout.splitlines() if l.startswith("STATS ")), None)
    if stats is None:
        raise RuntimeError(f"{name}: no STATS line\n{p.stdout[-600:]}{p.stderr[-600:]}")
    stats["wall_seconds"] = round(time.time() - t, 1)
    return stats


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--blender", required=True)
    ap.add_argument("--long-side", type=int, default=1600)
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--budget", type=int, default=180)
    ap.add_argument("--machine", default="unknown")
    a = ap.parse_args()
    ver = subprocess.run([a.blender, "--version"], capture_output=True, text=True).stdout.split()[1]
    os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
    rows = []
    for name in COVERS:
        scene = os.path.join(ROOT, "covers", name, "scene.py")
        w, h = default_res(scene)
        k = a.long_side / max(w, h)
        res = (round(w * k), round(h * k))
        out = os.path.join(ROOT, "renders", name + ".png")
        engine, note = "cycles", ""
        st = run(a.blender, name, res, a.samples, "cycles", out, a.budget)
        if st is None:
            engine, note = "eevee", f"Cycles passed {a.budget} s, re-rendered with Eevee"
            st = run(a.blender, name, res, a.samples, "eevee", out, a.budget)
        row = {"cover": name, "engine": engine, "samples": a.samples, "res": list(res), "render_seconds": st["seconds"],
               "wall_seconds": st["wall_seconds"], "objects": st["objects"], "instances": st["instances"],
               "loc": loc(scene), "note": note}
        rows.append(row)
        print(row, flush=True)
    res = {"machine": a.machine, "blender": ver, "long_side": a.long_side,
           "samples": a.samples, "date": time.strftime("%Y-%m-%d"), "covers": rows,
           "common_module_loc": loc(os.path.join(ROOT, "covers", "_common", "bl_common.py"))}
    json.dump(res, open(os.path.join(ROOT, "analysis", "results.json"), "w"), indent=2)
    print("wrote analysis/results.json")
