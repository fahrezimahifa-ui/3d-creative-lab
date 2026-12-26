"""
06_analyze_review.py
Builds side-by-side contact sheets, silhouette comparison overlay vs reference,
and quantitative loop seam diff (frame 1 vs frame 193) + hero landmark inspection.
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"c:\Users\LENOVO\Downloads\Side Projects\Futuristic_KATANA"
REV_DIR = os.path.join(ROOT, "private", "review")
REF_PATH = r"C:\Users\LENOVO\.gemini\antigravity\brain\dbbcdacb-de67-4dfe-91c7-b33b535350cd\.user_uploaded\media_1798275403988_05378835.jpg"


def get_font(sz=18):
    try:
        return ImageFont.truetype("arial.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def build_orbit_sheet():
    imgs = []
    for deg in (0, 45, 90, 135, 180, 225, 270, 315):
        p = os.path.join(REV_DIR, f"orbit_{deg:03d}.png")
        if os.path.exists(p):
            imgs.append((f"{deg:03d} deg", Image.open(p).convert("RGB").resize((480, 270), Image.LANCZOS)))
    if len(imgs) < 8:
        return
    sheet = Image.new("RGB", (480 * 4, 270 * 2 + 64), (16, 17, 20))
    dr = ImageDraw.Draw(sheet)
    fn = get_font(20)
    for i, (lbl, im) in enumerate(imgs):
        r, c = divmod(i, 4)
        x, y = c * 480, r * (270 + 32)
        sheet.paste(im, (x, y + 28))
        dr.text((x + 12, y + 4), lbl, fill=(230, 234, 240), font=fn)
    out = os.path.join(REV_DIR, "_sheet_orbit_8views.png")
    sheet.save(out)
    print(f"Saved {out}")


def build_detail_sheet():
    names = [
        ("Guard Openwork", "closeup_guard.png"),
        ("Reverse Knot", "closeup_reverse_knot.png"),
        ("Stand Contacts", "closeup_stand_contacts.png"),
        ("Saya Windows", "closeup_saya_windows.png"),
        ("Blade Detail", "closeup_blade_detail.png"),
        ("Emission OFF", "view_emission_off.png"),
        ("Overhead Room", "view_overhead.png"),
        ("Low Underside", "view_low.png"),
        ("High Angle", "view_high.png"),
    ]
    tiles = []
    for lbl, fnm in names:
        p = os.path.join(REV_DIR, fnm)
        if os.path.exists(p):
            tiles.append((lbl, Image.open(p).convert("RGB").resize((480, 270), Image.LANCZOS)))
    if not tiles:
        return
    cols = 3
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (480 * cols, (270 + 32) * rows), (16, 17, 20))
    dr = ImageDraw.Draw(sheet)
    fn = get_font(18)
    for i, (lbl, im) in enumerate(tiles):
        r, c = divmod(i, cols)
        x, y = c * 480, r * (270 + 32)
        sheet.paste(im, (x, y + 28))
        dr.text((x + 12, y + 4), lbl, fill=(230, 234, 240), font=fn)
    out = os.path.join(REV_DIR, "_sheet_details.png")
    sheet.save(out)
    print(f"Saved {out}")


def build_side_by_side_and_overlay():
    hp = os.path.join(REV_DIR, "hero_draft.png")
    if not (os.path.exists(hp) and os.path.exists(REF_PATH)):
        return
    ref = Image.open(REF_PATH).convert("RGB").resize((1280, 720), Image.LANCZOS)
    hero = Image.open(hp).convert("RGB").resize((1280, 720), Image.LANCZOS)

    # 50/50 overlay with landmark crosshairs
    ov = Image.blend(ref, hero, 0.5)
    dr = ImageDraw.Draw(ov)
    fn = get_font(16)
    landmarks = {
        "Tip": (64, 425), "Belly": (270, 495), "Guard": (1200, 349),
        "Handle": (1610, 248), "Mouth": (185, 645), "Lens": (1130, 554),
        "Loop": (1390, 423), "Medallion": (990, 696), "Lantern": (1380, 112),
    }
    sx, sy = 1280 / 1672.0, 720 / 941.0
    for nm, (lx, ly) in landmarks.items():
        px, py = int(lx * sx), int(ly * sy)
        dr.line([(px - 12, py), (px + 12, py)], fill=(0, 255, 180), width=2)
        dr.line([(px, py - 12), (px, py + 12)], fill=(0, 255, 180), width=2)
        dr.text((px + 8, py - 18), nm, fill=(0, 255, 180), font=fn)
    ov.save(os.path.join(REV_DIR, "silhouette_overlay.png"))

    # Stacked side-by-side (Ref top / Render bottom) for sharp visual diffing
    cmp_im = Image.new("RGB", (1280, 720 * 2 + 56), (12, 13, 16))
    dc = ImageDraw.Draw(cmp_im)
    f2 = get_font(22)
    dc.text((14, 4), "REFERENCE (1672x941 target framing)", fill=(220, 224, 232), font=f2)
    cmp_im.paste(ref, (0, 28))
    dc.text((14, 720 + 32), "OUR BLENDER 5.3 EEVEE RENDER (frame 73)", fill=(255, 130, 120), font=f2)
    cmp_im.paste(hero, (0, 720 + 56))
    cmp_im.save(os.path.join(REV_DIR, "_compare_ref_vs_hero.png"))
    print("Saved silhouette_overlay.png and _compare_ref_vs_hero.png")


def check_loop_seam():
    p1 = os.path.join(REV_DIR, "loop_f001.png")
    p193 = os.path.join(REV_DIR, "loop_f193.png")
    p73 = os.path.join(REV_DIR, "loop_f073.png")
    if not (os.path.exists(p1) and os.path.exists(p193)):
        return
    a = np.asarray(Image.open(p1).convert("RGB"), dtype=np.float32)
    b = np.asarray(Image.open(p193).convert("RGB"), dtype=np.float32)
    diff = np.abs(a - b)
    mean_diff = float(diff.mean())
    max_diff = float(diff.max())
    vis = np.clip(diff * 20.0, 0, 255).astype(np.uint8)
    Image.fromarray(vis).save(os.path.join(REV_DIR, "loop_seam_diff.png"))
    msg = f"Loop seam f001 vs f193: mean_abs_diff={mean_diff:.4f}/255, max_abs_diff={max_diff:.2f}/255"
    if os.path.exists(p73):
        c = np.asarray(Image.open(p73).convert("RGB"), dtype=np.float32)
        msg += f" | f001 vs f073 motion_delta={float(np.abs(a-c).mean()):.4f}/255 (max {float(np.abs(a-c).max()):.2f})"
    print(msg)
    with open(os.path.join(REV_DIR, "loop_seam_report.txt"), "w", encoding="utf-8") as f:
        f.write(msg + "\n")


if __name__ == "__main__":
    build_orbit_sheet()
    build_detail_sheet()
    build_side_by_side_and_overlay()
    check_loop_seam()
