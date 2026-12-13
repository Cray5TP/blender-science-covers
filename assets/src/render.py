"""Builds data.js from analysis/results.json, then renders hero.png and results.png. GIFs: python gif.py (needs ffmpeg)."""
import json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
SIZES = {"hero": (1280, 640), "results": (1280, 620)}
HERO = ["02_ceria_nanozyme", "05_twisted_bilayer_graphene", "06_magnetron_sputtering", "09_gaa_nanosheet_transistor",
        "04_electrochromic_wo3", "08_sodium_cathode_p2", "03_zno_magnetic_polaron", "10_glassware_still_life"]

def data():
    d = json.load(open(HERE.parent.parent / "analysis" / "results.json"))
    d["hero"] = HERO
    (HERE / "data.js").write_text("const D = " + json.dumps(d) + ";", encoding="utf-8")

if __name__ == "__main__":
    data()
    with sync_playwright() as p:
        b = p.chromium.launch(); page = b.new_page(device_scale_factor=2)
        for n, (w, h) in SIZES.items():
            page.set_viewport_size({"width": w, "height": h})
            page.goto((HERE / f"{n}.html").as_uri()); page.wait_for_load_state("networkidle"); page.evaluate("document.fonts.ready")
            page.screenshot(path=str(OUT / f"{n}.png"), clip={"x": 0, "y": 0, "width": w, "height": h}); print("wrote", OUT / f"{n}.png")
        b.close()
