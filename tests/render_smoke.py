"""Smoke test: render every cover at a tiny size (Eevee, few samples) on each given Blender and check the PNG.

    python tests/render_smoke.py --blender C:/blender-5.2.4/blender.exe C:/blender-5.3.0/blender.exe

Pass = the PNG exists, has the requested size, and is not blank (pixel std-dev > 2 on a 0-255 scale).
Without --blender it uses the BLENDER env var, then `blender` on PATH.
"""
import argparse, os, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COVERS = sorted(d for d in os.listdir(os.path.join(ROOT, "covers")) if os.path.exists(os.path.join(ROOT, "covers", d, "scene.py")))


def blender_version(exe):
    out = subprocess.run([exe, "--version"], capture_output=True, text=True).stdout
    return out.split()[1] if out else "?"


def check(exe, name, res, samples, tmp):
    png = os.path.join(tmp, f"{name}.png")
    t = time.time()
    p = subprocess.run([exe, "-b", "--factory-startup", "--python", os.path.join(ROOT, "covers", name, "scene.py"), "--",
                        "--out", png, "--samples", str(samples), "--res", str(res[0]), str(res[1]), "--engine", "eevee"],
                       capture_output=True, text=True)
    sec = time.time() - t
    if not os.path.exists(png):
        return False, f"no PNG (exit {p.returncode}): {(p.stdout + p.stderr)[-300:]}", sec
    im = Image.open(png)
    if im.size != tuple(res):
        return False, f"size {im.size} != {tuple(res)}", sec
    std = float(np.asarray(im.convert("RGB"), np.float32).std())
    return std > 2.0, f"std={std:.1f}", sec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--blender", nargs="+", default=[os.environ.get("BLENDER", "blender")])
    ap.add_argument("--res", type=int, nargs=2, default=[256, 320])
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args()
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for exe in a.blender:
            v = blender_version(exe)
            for name in COVERS:
                ok, msg, sec = check(exe, name, a.res, a.samples, tmp)
                bad += not ok
                print(f"{'PASS' if ok else 'FAIL'}  Blender {v}  {name:36s} {sec:5.1f}s  {msg}")
    print(f"{len(COVERS) * len(a.blender) - bad}/{len(COVERS) * len(a.blender)} passed")
    sys.exit(1 if bad else 0)
