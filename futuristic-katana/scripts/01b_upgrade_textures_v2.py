"""
01b_upgrade_textures_v2.py
V2 master richness upgrade for key hero textures:
- Blade: bolder swirling silver-on-charcoal Damascus hada + dramatic fiery midare-hamon
  flame crests + crisp deep ruby bo-hi + glowing kissaki tip contour (zero red in Base Color).
- Gold Seigaiha: bolder, deeper-carved concentric ocean waves for unambiguous 4K relief.
- Sageo Cord: richer wine-crimson silk braid with sharper chevron threads & deeper valleys.
- Stone Slab: sharper pitted basalt micro-relief & higher wet/dry roughness pool contrast.
- Lantern: crisper dark bamboo ribs and richer vermilion-to-wine vertical gradient.
"""

import os
import math
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

OUT_DIR = r"c:\Users\LENOVO\Downloads\Side Projects\Futuristic_KATANA\private\textures"


def save_rgb(arr, name):
    arr8 = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(arr8, mode="RGB").save(os.path.join(OUT_DIR, name), compress_level=6)
    print(f"  v2 saved {name} ({arr8.shape[1]}x{arr8.shape[0]} RGB)")


def save_gray(arr, name):
    arr8 = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(arr8, mode="L").save(os.path.join(OUT_DIR, name), compress_level=6)
    print(f"  v2 saved {name} ({arr8.shape[1]}x{arr8.shape[0]} L)")


def height_to_normal(height, strength=2.0, wrap=False):
    h = height.astype(np.float32)
    if wrap:
        dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
        dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    else:
        dy, dx = np.gradient(h)
        dx *= strength
        dy *= strength
    nx, ny, nz = -dx, dy, np.ones_like(h)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    return np.stack([nx * inv * 0.5 + 0.5, ny * inv * 0.5 + 0.5, nz * inv * 0.5 + 0.5], axis=-1)


def fbm_nonwrap(h, w, scales=((85, 1.0), (32, 0.55), (12, 0.25), (4, 0.12)), seed=101):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), dtype=np.float32)
    for sigma, amp in scales:
        layer = gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), sigma=sigma, mode="nearest")
        std = layer.std()
        if std > 1e-6:
            layer /= std
        out += amp * layer
    mn, mx = out.min(), out.max()
    return (out - mn) / max(mx - mn, 1e-6)


def tileable_fbm(h, w, octaves=((4, 4, 1.0), (10, 10, 0.55), (26, 26, 0.28)), seed=42):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), dtype=np.float32)
    fy = np.fft.fftfreq(h)[:, None] * h
    fx = np.fft.fftfreq(w)[None, :] * w
    for cy, cx, amp in octaves:
        F = np.fft.fft2(rng.standard_normal((h, w)).astype(np.float32))
        gauss = np.exp(-0.5 * ((fy / max(cy, 0.5)) ** 2 + (fx / max(cx, 0.5)) ** 2))
        layer = np.fft.ifft2(F * gauss).real.astype(np.float32)
        std = layer.std()
        if std > 1e-6:
            layer /= std
        out += amp * layer
    mn, mx = out.min(), out.max()
    return (out - mn) / max(mx - mn, 1e-6)


def aniso(h, w, sy, sx, seed=11):
    rng = np.random.default_rng(seed)
    layer = gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), sigma=(sy, sx), mode="wrap")
    return layer / max(layer.std(), 1e-6)


def upgrade_blade():
    print("[1/5] Blade V2: high-craft flowing Damascus + fiery midare-hamon (4096x1024)...")
    W, H = 4096, 1024
    u = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, H, dtype=np.float32)[:, None]

    w1 = fbm_nonwrap(H, W, scales=((90, 1.0), (34, 0.6), (13, 0.28)), seed=111)
    w2 = fbm_nonwrap(H, W, scales=((44, 1.0), (16, 0.5), (6, 0.22)), seed=222)
    w_polish = aniso(H, W, sy=1.2, sx=110.0, seed=333)
    w_fine = aniso(H, W, sy=3.2, sx=46.0, seed=444)

    # Flowing layered Damascus contours compressing gracefully near shinogi (0.64) and hamon (0.34)
    compress = 1.0 + 0.60 * np.exp(-((v - 0.64) / 0.14) ** 2) + 0.50 * np.exp(-((v - 0.30) / 0.15) ** 2)
    phase = (
        v * 28.0 * compress
        + np.sin(u * 18.0 + w1 * 6.0) * 2.8
        + np.sin(u * 48.0 - w2 * 4.4 + v * 9.0) * 1.35
        + (w1 - 0.5) * 15.5
        + (w2 - 0.5) * 6.5
    )
    dam_a = np.power(np.clip(0.5 + 0.5 * np.sin(phase * math.pi), 0, 1), 0.65)
    dam_b = np.power(np.clip(0.5 + 0.5 * np.sin(phase * math.pi * 0.45 + w2 * 2.4), 0, 1), 0.78)
    # Sharper alternating bright silver crests & deep forged charcoal troughs (still low-glare natural!)
    dam = np.clip(0.62 * dam_a + 0.38 * dam_b + w_fine * 0.04, 0, 1)
    dam_crest = np.power(dam, 1.75)

    mune_mask = np.clip((v - 0.90) / 0.055, 0, 1)
    shinogi_line = np.exp(-((v - 0.635) / 0.011) ** 2)
    yokote_line = np.exp(-((u - 0.095) / 0.004) ** 2) * np.clip((v - 0.02) / 0.15, 0, 1) * np.clip((0.92 - v) / 0.1, 0, 1)

    bohi_u_fade = np.clip((u - 0.12) / 0.05, 0, 1) * np.clip((0.925 - u) / 0.05, 0, 1)
    bohi_groove = np.exp(-((v - 0.735) / 0.038) ** 2) * bohi_u_fade
    bohi_crimson = np.exp(-((v - 0.735) / 0.019) ** 2) * np.clip((u - 0.135) / 0.045, 0, 1) * np.clip((0.91 - u) / 0.055, 0, 1)
    bohi_crimson = np.clip(bohi_crimson * (0.85 + 0.15 * np.sin(u * 34.0 + w1 * 3.5)), 0, 1)

    # Bolder silver-on-charcoal Base Color (ZERO red!) so Damascus reads unmistakably at hero distance!
    c_dark = np.array([0.075, 0.080, 0.092], dtype=np.float32)
    c_mid = np.array([0.285, 0.298, 0.322], dtype=np.float32)
    c_crest = np.array([0.560, 0.580, 0.618], dtype=np.float32)
    c_silver = np.array([0.740, 0.765, 0.810], dtype=np.float32)

    col = c_dark[None, None, :] * (1.0 - dam[:, :, None]) + c_mid[None, None, :] * dam[:, :, None]
    col += (c_crest - c_mid)[None, None, :] * (dam_crest * 0.85)[:, :, None]
    col = col * (1.0 - 0.62 * mune_mask[:, :, None]) + c_silver[None, None, :] * (0.62 * mune_mask[:, :, None])
    col += c_silver[None, None, :] * (0.42 * shinogi_line + 0.22 * yokote_line)[:, :, None]
    col *= (1.0 - 0.48 * bohi_groove[:, :, None])
    ha_dark = np.clip(1.0 - v / 0.30, 0, 1)
    col *= (1.0 - 0.22 * ha_dark[:, :, None])
    col = np.clip(col + w_polish[:, :, None] * 0.018, 0.03, 0.92)

    # Roughness: etched dark valleys rougher (0.42) so they diffuse slate light; crests sharper (0.14)!
    rough = 0.44 - 0.24 * dam + 0.028 * w_polish
    rough = rough * (1.0 - 0.62 * mune_mask) + 0.10 * mune_mask
    rough = rough * (1.0 - 0.35 * ha_dark) + 0.11 * ha_dark
    rough = np.clip(rough - 0.06 * shinogi_line + 0.08 * bohi_groove, 0.08, 0.52)

    metal = np.clip(0.92 - 0.22 * (1.0 - dam) - 0.08 * bohi_groove + 0.08 * mune_mask, 0.64, 1.0)
    height = 0.50 + 0.26 * dam - 0.40 * bohi_groove + 0.11 * shinogi_line + 0.06 * yokote_line + 0.02 * w_polish
    norm = height_to_normal(height, strength=4.6, wrap=False)

    # === Dramatic Flame-Crest Midare-Hamon (v2) ===
    hamon_wave = (
        0.265
        + 0.085 * np.sin(u * 23.0 + w1 * 5.0)
        + 0.055 * np.sin(u * 55.0 - w2 * 5.5)
        + 0.038 * (dam - 0.5) * 2.4
        + 0.026 * (w2 - 0.5) * 2.6
    )
    # Taller lush wave crests near mid-blade & tip, tapering smoothly into habaki
    hamon_h = np.clip(hamon_wave * np.clip(0.84 + 0.28 * (1.0 - u), 0.78, 1.18), 0.12, 0.45)
    rel = v / np.maximum(hamon_h, 0.06)

    garnet_body = np.clip(1.0 - np.power(np.clip(rel, 0, 1.5), 1.85), 0, 1) * 0.84
    border_wave = np.exp(-((v - hamon_h) / 0.028) ** 2) * (0.50 + 0.50 * dam)
    # Secondary jagged inner nioi-guchi filaments echoing the flowing grain!
    fil1 = np.power(np.clip(0.5 + 0.5 * np.sin(phase * math.pi * 1.35 + w2 * 3.4), 0, 1), 3.0)
    filaments = fil1 * np.clip(1.0 - rel * 0.80, 0, 1) * 0.85
    # Crisp glowing hairline cutting edge (ha) wrapping sharply right up to kissaki tip!
    ha_hairline = np.exp(-(v / 0.026) ** 2) * (0.85 + 0.15 * np.sin(u * 42.0 + w1 * 2.2))
    kissaki_edge = np.exp(-(v / 0.032) ** 2) * np.clip((0.16 - u) / 0.16, 0, 1) * 0.85

    habaki_fade = np.clip((0.975 - u) / 0.038, 0, 1)
    upper_clamp = np.clip((0.52 - v) / 0.07, 0, 1)
    crimson_mask = np.clip((garnet_body * 0.74 + border_wave * 0.82 + filaments + ha_hairline * 0.96 + kissaki_edge) * habaki_fade * upper_clamp, 0, 1)
    hot_mask = np.clip((ha_hairline * 0.90 + border_wave * 0.72 * dam + bohi_crimson * 0.78 + kissaki_edge * 0.70) * habaki_fade, 0, 1)

    save_rgb(col, "blade_color.png")
    save_gray(rough, "blade_rough.png")
    save_gray(metal, "blade_metal.png")
    save_rgb(norm, "blade_normal.png")
    save_gray(bohi_crimson, "blade_bohi_mask.png")
    save_gray(crimson_mask, "blade_crimson_mask.png")
    save_gray(hot_mask, "blade_hot_filaments.png")


def upgrade_gold_seigaiha():
    print("[2/5] Gold Seigaiha V2: bolder sculpted overlapping ocean wave arcs (2048x1024)...")
    W, H = 2048, 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    tile_x = 256.0  # 2x larger wave fans so they read as sculpted museum waves on hero collars!
    tile_y = 128.0
    height = np.zeros((H, W), dtype=np.float32)
    n_rows = int(H // tile_y) + 3
    n_cols = int(W // tile_x) + 3
    for r in range(-1, n_rows):
        cy = r * tile_y
        x_off = (r % 2) * (tile_x * 0.5)
        for c in range(-1, n_cols):
            cx = c * tile_x + x_off
            dx = xx - cx
            dy = yy - cy
            dx = np.where(dx > W * 0.5, dx - W, np.where(dx < -W * 0.5, dx + W, dx))
            dist = np.sqrt(dx * dx + dy * dy)
            R = tile_x * 0.55
            inside = dist <= R
            rings = 0.5 + 0.5 * np.cos((dist / R) * 4.5 * 2.0 * math.pi)
            fan_h = 0.10 + 0.62 * np.power(rings, 0.55) + 0.28 * np.clip(1.0 - (dist / R) ** 2, 0, 1)
            rim = np.exp(-((dist - R * 0.94) / 6.0) ** 2) * 0.34
            groove = np.exp(-((dist - R * 0.985) / 3.5) ** 2) * 0.30
            height = np.where(inside, np.clip(fan_h + rim - groove, 0, 1), height)
    ham = tileable_fbm(H, W, octaves=((18, 36, 1.0), (42, 84, 0.5)), seed=33)
    height = gaussian_filter(height, sigma=1.1, mode="wrap")
    height = np.clip(height * 0.92 + ham * 0.08, 0, 1)
    wear = np.clip(np.power(height, 1.45) * 1.25 - 0.18, 0, 1)
    norm = height_to_normal(height, strength=10.5, wrap=True)
    save_gray(height, "gold_wave_height.png")
    save_gray(wear, "gold_wear_mask.png")
    save_rgb(norm, "gold_wave_normal.png")


def upgrade_cord():
    print("[3/5] Sageo Cord V2: richer wine-crimson twisted kumihimo silk braid (1024x1024)...")
    S = 1024
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    u = xx / S * 8.0
    v = yy / S * 8.0
    chev = np.abs((u % 2.0) - 1.0)
    strand_phase = (v + chev * 1.8) * math.pi * 2.0
    strand_h = np.power(np.clip(0.5 + 0.5 * np.sin(strand_phase), 0, 1), 0.48)
    fiber = 0.5 + 0.5 * np.sin((v * 10.0 + chev * 18.0) * math.pi * 2.0)
    valley = np.power(np.clip(1.0 - np.abs(np.sin(strand_phase * 0.5)), 0, 1), 2.2)
    h = np.clip(strand_h * 0.78 + fiber * 0.22 - valley * 0.36, 0, 1)
    h = gaussian_filter(h, sigma=0.65, mode="wrap")
    n_f = tileable_fbm(S, S, octaves=((14, 14, 1.0), (32, 32, 0.5)), seed=144)

    # Lush deep crimson silk catching cool light (#40070D shadow-mid -> #8F111E raised fibers!)
    c_dark = np.array([0.065, 0.004, 0.008], dtype=np.float32)
    c_mid = np.array([0.360, 0.018, 0.032], dtype=np.float32)
    c_hi = np.array([0.640, 0.055, 0.078], dtype=np.float32)
    col = c_dark[None, None, :] * (1.0 - h[:, :, None]) + c_mid[None, None, :] * h[:, :, None]
    col += (c_hi - c_mid)[None, None, :] * np.power(h, 2.6)[:, :, None] * (0.65 + 0.35 * n_f[:, :, None])
    rough = np.clip(0.66 - 0.22 * h + 0.08 * n_f, 0.36, 0.86)
    save_rgb(col, "cord_weave_color.png")
    save_gray(rough, "cord_weave_rough.png")
    save_rgb(height_to_normal(h, strength=8.5, wrap=True), "cord_weave_normal.png")


def upgrade_stone():
    print("[4/5] Stone Slab V2: crisp pitted mineral pools + broken specular sparkle (2048x2048)...")
    S = 2048
    broad = tileable_fbm(S, S, octaves=((3, 3, 1.0), (7, 7, 0.65), (16, 16, 0.35)), seed=181)
    med = tileable_fbm(S, S, octaves=((24, 24, 1.0), (54, 54, 0.55)), seed=182)
    pits = tileable_fbm(S, S, octaves=((110, 110, 1.0), (240, 240, 0.65)), seed=183)
    pit_m = np.power(np.clip(1.0 - pits * 1.32, 0, 1), 2.2)

    b = 0.038 + 0.052 * broad + 0.026 * med - 0.022 * pit_m
    col = np.stack([b * 0.94, b * 0.98, b * 1.07], axis=-1)
    # Sharper alternating glossy mineral veins vs dry pitted slate so crimson splits into broken sparks!
    rough = np.clip(0.14 + 0.34 * med + 0.14 * (1.0 - broad) + 0.36 * pit_m, 0.10, 0.88)
    h = 0.50 + 0.28 * broad + 0.18 * med - 0.38 * pit_m
    save_rgb(col, "stone_color.png")
    save_gray(rough, "stone_rough.png")
    save_rgb(height_to_normal(h, strength=5.8, wrap=True), "stone_normal.png")


def upgrade_lantern():
    print("[5/5] Lantern V2: razor-crisp dark bamboo ribs & warm glowing vermilion core...")
    S = 1024
    y = np.linspace(0, 1, S, dtype=np.float32)[:, None]
    washi = tileable_fbm(S, S, octaves=((20, 20, 1.0), (62, 62, 0.6), (140, 140, 0.35)), seed=191)
    rib_dist = np.abs(((y * 15.0) % 1.0) - 0.5)
    ribs = np.power(np.clip(1.0 - rib_dist / 0.14, 0, 1), 1.4)
    vert_glow = np.exp(-((y - 0.50) / 0.32) ** 2)
    emit_mask = np.clip(vert_glow * (1.0 - 0.90 * ribs) * (0.86 + 0.20 * washi), 0.02, 1.0)
    col = np.zeros((S, S, 3), dtype=np.float32)
    col[:, :, 0] = (0.38 + 0.14 * washi) * (1.0 - 0.84 * ribs)
    col[:, :, 1] = (0.032 + 0.02 * washi) * (1.0 - 0.85 * ribs)
    col[:, :, 2] = (0.026 + 0.015 * washi) * (1.0 - 0.85 * ribs)
    save_rgb(col, "lantern_paper_color.png")
    save_gray(emit_mask, "lantern_rib_mask.png")


if __name__ == "__main__":
    upgrade_blade()
    upgrade_gold_seigaiha()
    upgrade_cord()
    upgrade_stone()
    upgrade_lantern()
    print("V2 HERO TEXTURES UPGRADED.")
