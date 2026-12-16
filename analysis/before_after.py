"""Before/after for a science cover: the plain Python scene file vs the cover Blender renders from it.

  python analysis/before_after.py --blender /path/to/blender      (renders covers/02_ceria_nanozyme at 540 x 710, CPU)
"""
import os
import re
import subprocess
import sys
import tempfile
import time
import textwrap
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

KO = "--ko" in sys.argv  # Korean twin: crops the panels of the English image (no re-render) -> before-after.ko.png
W, PAD, PH = 1600, 40, 620  # canvas width, padding, panel image height
BG, PANEL, FG, DIM = (24, 24, 27), (39, 39, 42), (244, 244, 245), (161, 161, 170)


def _font(size, bold=False):
    if KO:  # Noto Sans KR 가변 글꼴(기본이 Thin이라 굵기 지정), 없으면 아래 폴백
        try:
            f = ImageFont.truetype("C:/Windows/Fonts/NotoSansKR-VF.ttf", size)
            f.set_variation_by_name("Bold" if bold else "Regular")
            return f
        except OSError:
            pass
    if KO:  # Hangul-capable system font (Windows: Malgun Gothic)
        for n in ("malgunbd.ttf" if bold else "malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"):
            try:
                return ImageFont.truetype(n, size)
            except OSError:
                pass
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name), size)


def grid(imgs, cols=2, w=380, h=300):
    """Tile images into a grid of cells (each fitted into w x h on white)."""
    rows = -(-len(imgs) // cols)
    g = Image.new("RGB", (cols * w, rows * h), "white")
    for i, im in enumerate(imgs):
        im = im.convert("RGB")
        im.thumbnail((w - 8, h - 8))
        g.paste(im, ((i % cols) * w + (w - im.width) // 2, (i // cols) * h + (h - im.height) // 2))
    return g


def compose(before, after, cap_before, cap_after, out):
    """Two labelled panels on a dark background, a short caption under each."""
    pw = (W - 3 * PAD) // 2
    ims = []
    for im in (before, after):
        im = im.convert("RGB")
        im.thumbnail((pw - 24, PH - 24))
        ims.append(im)
    ph = max(im.height for im in ims) + 24
    canvas = Image.new("RGB", (W, PAD + 70 + ph + 120), BG)
    d = ImageDraw.Draw(canvas)
    for k, (im, label, cap, col) in enumerate(zip(ims, (("이전", "이후") if KO else ("Before", "After")), (cap_before, cap_after),
                                                  ((239, 120, 70), (52, 211, 153)))):
        x = PAD + k * (pw + PAD)
        d.text((x, PAD), label, font=_font(34, True), fill=col)
        d.rounded_rectangle((x, PAD + 70, x + pw, PAD + 70 + ph), 12, fill=PANEL)
        canvas.paste(im, (x + (pw - im.width) // 2, PAD + 70 + (ph - im.height) // 2))
        d.multiline_text((x, PAD + 70 + ph + 18), "\n".join(textwrap.wrap(cap, 44 if KO else 62)), font=_font(19), fill=DIM, spacing=6)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)

ROOT = Path(__file__).resolve().parents[1]
SCENE = ROOT / "covers" / "02_ceria_nanozyme" / "scene.py"


def code_image(lines=26, size=(760, 640)):
    img = Image.new("RGB", size, (30, 30, 33))
    d = ImageDraw.Draw(img)
    mono = ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSansMono.ttf"), 14)
    for i, line in enumerate(SCENE.read_text(encoding="utf-8").splitlines()[:lines]):
        d.text((14, 12 + i * 22), f"{i + 1:>3}  {line[:88]}", font=mono, fill=(220, 220, 224))
    d.text((14, 12 + lines * 22 + 8), "...", font=mono, fill=(161, 161, 170))
    return img


def main_ko():
    """Reuse the two panels already in assets/before-after.png (same numbers: 121 lines, 4 s)."""
    en = Image.open(ROOT / "assets" / "before-after.png")
    pw = (W - 3 * PAD) // 2
    y = PAD + 70
    ph = 620
    compose(en.crop((PAD, y, PAD + pw, y + ph)), en.crop((2 * PAD + pw, y, 2 * PAD + 2 * pw, y + ph)),
            "입력: scene.py, 평범한 Python 121줄(앞 26줄만 표시), Blender 창 없음",
            "그 파일에 blender -b를 돌린 결과: 표지, 540 x 710, 샘플 16, CPU, 시동 포함 4초",
            ROOT / "assets" / "before-after.ko.png")


def main():
    if KO:
        return main_ko()
    a = sys.argv[1:]
    exe = a[a.index("--blender") + 1] if "--blender" in a else os.environ.get("BLENDER", "blender")
    out = Path(tempfile.mkdtemp()) / "cover.png"
    t0 = time.perf_counter()
    r = subprocess.run([exe, "-b", "--factory-startup", "--python", str(SCENE), "--", "--out", str(out), "--samples", "16",
                        "--res", "540", "710", "--device", "cpu"], capture_output=True, text=True, check=True)
    secs = time.perf_counter() - t0
    n = len(SCENE.read_text(encoding="utf-8").splitlines())
    compose(code_image(), Image.open(out),
            f"Input: scene.py, {n} lines of plain Python (first 26 shown), no Blender window",
            f"Output of blender -b on that file: the cover, 540 x 710, 16 samples, CPU, {secs:.0f} s incl. startup",
            ROOT / "assets" / "before-after.png")


if __name__ == "__main__":
    main()
