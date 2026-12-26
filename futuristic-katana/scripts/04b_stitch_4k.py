"""
04b_stitch_4k.py
Stitches the 4 overlapping native 16-bit EEVEE tiles with cosine feather blending
into metadata-free 3840 x 2160 16-bit RGB public/01.png and builds QA crops.
"""

import os
import json
import cv2
import numpy as np
from PIL import Image

ROOT = r"c:\Users\LENOVO\Downloads\Side Projects\Futuristic_KATANA"
TILE_DIR = os.path.join(ROOT, "private", "review", "_4k_tiles")
REV_DIR = os.path.join(ROOT, "private", "review")
OUT_PNG = os.path.join(ROOT, "public", "01.png")

with open(os.path.join(TILE_DIR, "meta.json"), "r", encoding="utf-8") as f:
    meta = json.load(f)

W, H, OV = meta["W"], meta["H"], meta["OV"]
acc = np.zeros((H, W, 3), dtype=np.float64)
wsum = np.zeros((H, W, 1), dtype=np.float64)

for t in meta["tiles"]:
    img = cv2.imread(t["path"], cv2.IMREAD_UNCHANGED)
    if img is None:
        raise RuntimeError(f"Missing tile: {t['path']}")
    th, tw = img.shape[:2]
    print(f"  tile '{t['name']}': {tw}x{th} {img.dtype}, min={int(img.min())} mean={img.mean():.1f} max={int(img.max())}")
    x0, x1, y0, y1 = t["x0"], t["x1"], t["y0"], t["y1"]
    col_start = int(round(x0 * W))
    row_start = int(round((1.0 - y1) * H))
    row_end = min(H, row_start + th)
    col_end = min(W, col_start + tw)
    img_c = img[: row_end - row_start, : col_end - col_start].astype(np.float64)

    wy = np.ones((row_end - row_start,), dtype=np.float64)
    wx = np.ones((col_end - col_start,), dtype=np.float64)
    fx = int(OV * W * 1.9)
    fy = int(OV * H * 1.9)
    if x0 > 0.0:
        r = np.linspace(0.0, 1.0, min(fx, len(wx)))
        wx[: len(r)] *= 0.5 - 0.5 * np.cos(r * np.pi)
    if x1 < 1.0:
        r = np.linspace(1.0, 0.0, min(fx, len(wx)))
        wx[-len(r) :] *= 0.5 - 0.5 * np.cos(r * np.pi)
    if y1 < 1.0:
        r = np.linspace(1.0, 0.0, min(fy, len(wy)))
        wy[: len(r)] *= 0.5 - 0.5 * np.cos(r * np.pi)
    if y0 > 0.0:
        r = np.linspace(0.0, 1.0, min(fy, len(wy)))
        wy[-len(r) :] *= 0.5 - 0.5 * np.cos(r * np.pi)

    wt = (wy[:, None] * wx[None, :])[:, :, None]
    acc[row_start:row_end, col_start:col_end] += img_c * wt
    wsum[row_start:row_end, col_start:col_end] += wt

final = np.clip(acc / np.maximum(wsum, 1e-6), 0, 65535).astype(np.uint16)
cv2.imwrite(OUT_PNG, final, [cv2.IMWRITE_PNG_COMPRESSION, 6])
print(f"FINAL 4K 16-BIT PNG: {OUT_PNG} ({final.shape[1]}x{final.shape[0]} {final.dtype}, {os.path.getsize(OUT_PNG)/1048576:.2f} MB)")

# Check zero blank & create visual verification copies
im8 = (cv2.cvtColor(final, cv2.COLOR_BGR2RGB).astype(np.float32) / 65535.0 * 255.0).clip(0, 255).astype(np.uint8)
Image.fromarray(im8).resize((1600, 900), Image.LANCZOS).save(os.path.join(REV_DIR, "_preview_01_4k.jpg"), quality=92)
Image.fromarray(im8[780:1380, 1620:2220]).save(os.path.join(REV_DIR, "_seam_check_center_4k.png"))
Image.fromarray(im8[520:1420, 1200:2900]).save(os.path.join(REV_DIR, "_crop100_01_blade_guard.png"))
Image.fromarray(im8).resize((320, 180), Image.LANCZOS).save(os.path.join(REV_DIR, "_thumb_01_320.png"))
print("Saved _preview_01_4k.jpg, _seam_check_center_4k.png, _crop100_01_blade_guard.png, _thumb_01_320.png")
