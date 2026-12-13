"""Optional photo-style finish for a render: grade -> bloom -> lens fringing -> vignette -> film grain.

    python covers/_common/post_fx.py in.png out.png [strength 0..1, default 1] [seed]

Pure numpy + Pillow. Strength scales every step; seed changes the grain.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter


def post(src, dst, k=1.0, seed=3):
    im = Image.open(src).convert("RGB"); W, H = im.size
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = (a @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    # 1) grade: teal in the shadows, amber in the highlights, gentle S-curve
    sh = np.clip(1 - lum * 2, 0, 1); hi = np.clip(lum * 2 - 1, 0, 1)
    a = a + k * (sh * np.array([-0.025, 0.010, 0.030]) + hi * np.array([0.035, 0.012, -0.030]))
    a = np.clip(a, 0, 1); a = np.clip(a + k * 0.18 * (a - a * a) * (2 * a - 1), 0, 1)
    # 2) bloom: only the bright parts, blurred wide, screen-blended
    bright = np.clip((a - 0.72) / 0.28, 0, 1) * a
    bimg = Image.fromarray((bright * 255).astype(np.uint8))
    bloom = sum(np.asarray(bimg.filter(ImageFilter.GaussianBlur(r * W / 1000))).astype(np.float32) / 255.0 for r in (6, 18, 45)) / 3
    a = 1 - (1 - a) * (1 - k * 0.55 * bloom)
    # 3) lateral chromatic aberration: red slightly outward, blue slightly inward toward the edges
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H / 2; s = k * 0.0018
    def shift(ch, f):
        X = np.clip(cx + (xx - cx) * (1 + f), 0, W - 1).astype(np.int32); Y = np.clip(cy + (yy - cy) * (1 + f), 0, H - 1).astype(np.int32)
        return ch[Y, X]
    a[..., 0] = shift(a[..., 0], s); a[..., 2] = shift(a[..., 2], -s)
    # 4) vignette
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / np.sqrt(2)
    a *= (1 - k * 0.38 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None]
    # 5) film grain, strongest in the midtones
    rng = np.random.default_rng(seed)
    g = rng.normal(0, 1, (H, W)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255 - 0.5
    a += (k * 0.045 * g * (1 - np.abs(lum[..., 0] * 2 - 1)))[..., None]
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst, quality=95)


if __name__ == "__main__":
    post(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0, int(sys.argv[4]) if len(sys.argv) > 4 else 3)
    print("saved", sys.argv[2])
