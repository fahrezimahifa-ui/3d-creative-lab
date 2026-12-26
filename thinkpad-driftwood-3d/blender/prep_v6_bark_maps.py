"""Generate edge-dilated dual-face (Front + Back) 2K PBR bark texture atlases
and height maps directly from colab/v6_views/01_front_driftwood.png and
04_back_driftwood.png for V6 driftwood projection & real 3D displacement.
"""
import os
import cv2
import numpy as np
from PIL import Image

ROOT = r"c:\Users\LENOVO\Downloads\3D_V2 Hero Pages\thinkpad-driftwood-3d"
VIEWS_DIR = os.path.join(ROOT, "colab", "v6_views")
OUT_DIR = os.path.join(ROOT, "textures", "v6")
os.makedirs(OUT_DIR, exist_ok=True)


def extract_clean_cropped_bark(path, flip_h=False, out_w=1024, out_h=1024, pad_frac=0.02):
    im = Image.open(path).convert("RGB")
    if flip_h:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    arr = np.array(im, dtype=np.uint8)
    f = arr.astype(np.float32)

    # Detect solid pale studio background from border median
    border = np.concatenate([f[:8].reshape(-1, 3), f[-8:].reshape(-1, 3), f[:, :8].reshape(-1, 3), f[:, -8:].reshape(-1, 3)], axis=0)
    bg = np.median(border, axis=0)
    dist = np.linalg.norm(f - bg, axis=2)
    mask = (dist > 26.0).astype(np.uint8) * 255

    # Remove tiny noise specs & fill interior pinholes
    k3 = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k3, iterations=1)
    num_lbl, lbls, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if num_lbl > 1:
        largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        mask = np.where(lbls == largest, 255, 0).astype(np.uint8)

    # Tight bounding box matching the 3D mesh's (X, Z) extents
    ys, xs = np.where(mask > 128)
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    px = int(bw * pad_frac)
    py = int(bh * pad_frac)
    x0 = max(0, x0 - px); x1 = min(arr.shape[1], x1 + px)
    y0 = max(0, y0 - py); y1 = min(arr.shape[0], y1 + py)

    crop_rgb = arr[y0:y1, x0:x1]
    crop_mask = mask[y0:y1, x0:x1]

    # Erode mask by 2 px before inpainting so pale edge AA pixels get replaced by rich bark color
    solid_fg = cv2.erode(crop_mask, k3, iterations=2)
    hole = (solid_fg == 0).astype(np.uint8) * 255
    # Fast Navier-Stokes / Telea dilation fills background with nearest real bark fiber color (zero white halo!)
    inpainted = cv2.inpaint(crop_rgb, hole, inpaintRadius=7, flags=cv2.INPAINT_TELEA)

    # Stretch slightly onto square tile preserving normalized bbox (matches 0..1 mesh X,Z UV directly!)
    rgb_sq = cv2.resize(inpainted, (out_w, out_h), interpolation=cv2.INTER_LANCZOS4)
    msk_sq = cv2.resize(solid_fg, (out_w, out_h), interpolation=cv2.INTER_LINEAR)

    # Slightly pull shadows up just a hair so PBR albedo stays crisp under Cycles lighting (no double-darkened shadows)
    gray = cv2.cvtColor(rgb_sq, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    # Macro shadow flatten via broad blur ratio
    blur_macro = cv2.GaussianBlur(gray, (0, 0), sigmaX=42.0, sigmaY=42.0)
    # High-frequency bark ridge / fissure relief (0 = deep fissure, 1 = sunlit bark crest)
    hf = gray - cv2.GaussianBlur(gray, (0, 0), sigmaX=14.0, sigmaY=14.0)
    mf = cv2.GaussianBlur(gray, (0, 0), sigmaX=2.2, sigmaY=2.2) - blur_macro
    height = np.clip(0.54 + mf * 1.9 + hf * 2.2, 0.0, 1.0)
    # Keep flat relief outside foreground so edge-bleed stays clean
    fg_w = np.clip((msk_sq.astype(np.float32) / 255.0), 0.0, 1.0)
    height = height * fg_w + 0.50 * (1.0 - fg_w)

    # Lift harsh black photo shadows softly so dry driftwood crevices stay warm dusty umber (never obsidian!)
    lum_boost = np.clip(0.68 / np.maximum(blur_macro, 0.34), 0.90, 1.38)
    alb_f = np.clip(rgb_sq.astype(np.float32) / 255.0 * (0.42 + 0.58 * lum_boost[:, :, None]), 0.0, 1.0)
    # Soft matte shadow lift (gently raises deep blacks without washing sunlit highlights)
    alb_f = np.power(alb_f, 0.86)
    albedo = np.clip(alb_f * 255.0, 0, 255).astype(np.uint8)

    # Soft crevice AO map (gentle dusty depth, never crushed pitch-black)
    ao = np.clip(0.68 + 0.34 * height, 0.62, 1.0)
    ao_u8 = (ao * 255.0).astype(np.uint8)

    # True chalky matte dry-wood roughness (0.86 crevices -> 0.98 bleached ridges)
    rough = np.clip(0.86 + 0.12 * height, 0.84, 0.98)
    rough_u8 = (rough * 255.0).astype(np.uint8)

    # Gentle natural bark normal map (Sobel 2.6 prevents shiny metallic micro-bevel streaks!)
    dx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3) * 2.6
    dy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3) * 2.6
    nx = -dx
    ny = dy  # flipped for OpenGL UV +V up
    nz = np.ones_like(height)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    nrm_rgb = np.stack([(nx * inv_len * 0.5 + 0.5), (ny * inv_len * 0.5 + 0.5), (nz * inv_len * 0.5 + 0.5)], axis=2)
    nrm_u8 = np.clip(nrm_rgb * 255.0, 0, 255).astype(np.uint8)

    return albedo, nrm_u8, rough_u8, ao_u8, (height * 255.0).astype(np.uint8), (x0, y0, x1, y1, arr.shape[1], arr.shape[0])


def main():
    f_alb, f_nrm, f_rgh, f_ao, f_h, f_bb = extract_clean_cropped_bark(
        os.path.join(VIEWS_DIR, "01_front_driftwood.png"), flip_h=False, pad_frac=0.0
    )
    b_alb, b_nrm, b_rgh, b_ao, b_h, b_bb = extract_clean_cropped_bark(
        os.path.join(VIEWS_DIR, "04_back_driftwood.png"), flip_h=True, pad_frac=0.0
    )

    # Pack into single 2048x1024 dual-face atlas: left half = FRONT [0..0.5], right half = BACK [0.5..1.0]
    for name, f_img, b_img, ext in [
        ("v6_bark_albedo", f_alb, b_alb, "jpg"),
        ("v6_bark_normal", f_nrm, b_nrm, "png"),
        ("v6_bark_rough",  f_rgh, b_rgh, "jpg"),
        ("v6_bark_ao",     f_ao,  b_ao,  "jpg"),
        ("v6_bark_height", f_h,   b_h,   "png"),
    ]:
        atlas = np.concatenate([f_img, b_img], axis=1)
        out_p = os.path.join(OUT_DIR, f"{name}.{ext}")
        im = Image.fromarray(atlas)
        if ext == "jpg":
            im.save(out_p, quality=94, optimize=True)
        else:
            im.save(out_p)
        print(f"Saved {out_p} ({atlas.shape[1]}x{atlas.shape[0]}, {os.path.getsize(out_p)/1024:.0f} KB)")

    # Save exact aspect ratio metadata so Blender UV projection maps 1:1 with zero stretch
    print(f"FRONT bbox={f_bb} | BACK(flipped) bbox={b_bb}")


if __name__ == "__main__":
    main()
