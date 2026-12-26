"""
01_generate_textures.py
Authors lossless PNG PBR texture maps, masks, reliefs, and a numbered UV checker
for the Futuristic_KATANA Blender 5.3 EEVEE master scene.

Zero external downloads, zero projected photos, 100% self-authored procedural maps
using NumPy, SciPy, OpenCV, and Pillow.
"""

import os
import math
import numpy as np
from scipy.ndimage import gaussian_filter
import cv2
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"c:\Users\LENOVO\Downloads\Side Projects\Futuristic_KATANA\private\textures"
os.makedirs(OUT_DIR, exist_ok=True)


def save_rgb(arr, name):
    arr8 = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(arr8, mode="RGB").save(os.path.join(OUT_DIR, name), compress_level=6)
    print(f"  saved {name} ({arr8.shape[1]}x{arr8.shape[0]} RGB)")


def save_gray(arr, name):
    arr8 = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(arr8, mode="L").save(os.path.join(OUT_DIR, name), compress_level=6)
    print(f"  saved {name} ({arr8.shape[1]}x{arr8.shape[0]} L)")


def height_to_normal(height, strength=2.0, wrap=False):
    """OpenGL tangent-space normal map (+Y up). height in [0,1]."""
    h = height.astype(np.float32)
    if wrap:
        dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
        dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    else:
        dy, dx = np.gradient(h)
        dx *= strength
        dy *= strength
    # Note: image row 0 is top (V=1 in Blender), so +V points UP (-row)!
    nx = -dx
    ny = dy
    nz = np.ones_like(h)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    nx *= inv_len
    ny *= inv_len
    nz *= inv_len
    return np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], axis=-1)


def tileable_fbm(h, w, octaves=((4, 4, 1.0), (8, 8, 0.5), (16, 16, 0.25), (32, 32, 0.125)), seed=42):
    """Fast seamless periodic multi-octave noise via FFT-filtered random field."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), dtype=np.float32)
    fy = np.fft.fftfreq(h)[:, None] * h
    fx = np.fft.fftfreq(w)[None, :] * w
    for cy, cx, amp in octaves:
        raw = rng.standard_normal((h, w)).astype(np.float32)
        F = np.fft.fft2(raw)
        gauss = np.exp(-0.5 * ((fy / max(cy, 0.5)) ** 2 + (fx / max(cx, 0.5)) ** 2))
        layer = np.fft.ifft2(F * gauss).real.astype(np.float32)
        std = layer.std()
        if std > 1e-6:
            layer /= std
        out += amp * layer
    mn, mx = out.min(), out.max()
    return (out - mn) / max(mx - mn, 1e-6)


def fbm_nonwrap(h, w, scales=((64, 1.0), (24, 0.5), (9, 0.25), (3, 0.12)), seed=7):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), dtype=np.float32)
    for sigma, amp in scales:
        raw = rng.standard_normal((h, w)).astype(np.float32)
        layer = gaussian_filter(raw, sigma=sigma, mode="nearest")
        std = layer.std()
        if std > 1e-6:
            layer /= std
        out += amp * layer
    mn, mx = out.min(), out.max()
    return (out - mn) / max(mx - mn, 1e-6)


def anisotropic_noise(h, w, sy, sx, seed=11):
    rng = np.random.default_rng(seed)
    raw = rng.standard_normal((h, w)).astype(np.float32)
    layer = gaussian_filter(raw, sigma=(sy, sx), mode="wrap")
    std = layer.std()
    if std > 1e-6:
        layer /= std
    return layer


def build_blade_maps():
    """
    4096 x 1024 lengthwise UV atlas for the katana blade.
    u = 0.0 -> tip (kissaki)
    u = 1.0 -> habaki / tang shoulder
    v = 0.0 (image bottom row, h-1) -> cutting edge (ha)
    v = 1.0 (image top row, row 0) -> spine (mune)
    NOTE: PIL row 0 maps to UV V=1.0!
    """
    print("[1/9] Blade Damascus steel + bo-hi + midare hamon (4096x1024)...")
    W, H = 4096, 1024
    u = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, H, dtype=np.float32)[:, None]  # row 0 -> V=1 (spine)

    # Low-frequency flowing Damascus warp following lengthwise curvature
    w1 = fbm_nonwrap(H, W, scales=((85, 1.0), (35, 0.55), (14, 0.25)), seed=101)
    w2 = fbm_nonwrap(H, W, scales=((50, 1.0), (18, 0.45), (7, 0.22)), seed=202)
    w_fine = anisotropic_noise(H, W, sy=3.5, sx=48.0, seed=303)
    w_micro = anisotropic_noise(H, W, sy=1.4, sx=95.0, seed=404)

    # Long flowing folded layers: compress near transitions (shinogi v=0.62 and hamon v=0.28)
    compress = 1.0 + 0.55 * np.exp(-((v - 0.62) / 0.14) ** 2) + 0.45 * np.exp(-((v - 0.26) / 0.14) ** 2)
    phase = (
        v * 34.0 * compress
        + np.sin(u * 20.0 + w1 * 5.2) * 2.4
        + np.sin(u * 52.0 - w2 * 3.8 + v * 10.0) * 1.15
        + (w1 - 0.5) * 14.0
        + (w2 - 0.5) * 5.5
    )
    # Damascus ridges that occasionally split and rejoin
    dam_raw = 0.5 + 0.5 * np.sin(phase * math.pi)
    dam_sharp = np.power(np.clip(dam_raw, 0, 1), 0.72)
    dam_layers = 0.5 + 0.5 * np.sin(phase * math.pi * 0.5 + w2 * 2.0)
    dam = 0.65 * dam_sharp + 0.35 * dam_layers
    dam = np.clip(dam + w_fine * 0.045, 0.0, 1.0)

    # Subtle blade profile zones
    # Spine bevel (mune) top 0.90..1.00, flat shinogi-ji 0.62..0.90, main ji 0.28..0.62, ha edge 0.00..0.28
    mune_mask = np.clip((v - 0.90) / 0.06, 0, 1)
    shinogi_line = np.exp(-((v - 0.635) / 0.009) ** 2)

    # Bo-hi fuller (upper recessed channel): v centered at 0.735, stops cleanly before tip & habaki
    bohi_u_fade = np.clip((u - 0.135) / 0.055, 0, 1) * np.clip((0.915 - u) / 0.055, 0, 1)
    bohi_groove = np.exp(-((v - 0.735) / 0.036) ** 2) * bohi_u_fade
    bohi_crimson = np.exp(-((v - 0.735) / 0.017) ** 2) * np.clip((u - 0.145) / 0.045, 0, 1) * np.clip((0.900 - u) / 0.055, 0, 1)

    # Add fine tapered glowing core inside bo-hi (no white blown center, stays rich deep crimson)
    bohi_crimson = np.clip(bohi_crimson * (0.86 + 0.14 * np.sin(u * 38.0 + w1 * 3.0)), 0, 1)

    # Base color: dark forged steel (#1C1E23 -> #3C4048 on Damascus bright layers), ZERO red!
    dark_c = np.array([0.085, 0.092, 0.108], dtype=np.float32)
    mid_c = np.array([0.235, 0.246, 0.268], dtype=np.float32)
    silver_c = np.array([0.520, 0.540, 0.575], dtype=np.float32)

    col = dark_c[None, None, :] * (1.0 - dam[:, :, None]) + mid_c[None, None, :] * dam[:, :, None]
    # Shinogi ridge + upper mune catch crisp silver tone
    col = col * (1.0 - 0.55 * mune_mask[:, :, None]) + silver_c[None, None, :] * (0.55 * mune_mask[:, :, None])
    col = col + silver_c[None, None, :] * (0.26 * shinogi_line[:, :, None])
    # Slightly darken the recessed bo-hi trough for natural steel depth even with emission OFF
    col *= (1.0 - 0.42 * bohi_groove[:, :, None])
    # Very slight darkening along ha zone to keep red embedded in dark steel
    ha_base_dark = np.clip(1.0 - v / 0.28, 0, 1)
    col *= (1.0 - 0.28 * ha_base_dark[:, :, None])
    col = np.clip(col + w_micro[:, :, None] * 0.015, 0.03, 0.85)

    # Roughness: crisp polished upper ridge & edge bevel, etched satin Damascus bands
    rough = 0.26 + 0.14 * (1.0 - dam) + 0.025 * w_micro
    rough = rough * (1.0 - 0.50 * mune_mask) + 0.13 * mune_mask
    rough = rough * (1.0 - 0.35 * ha_base_dark) + 0.12 * ha_base_dark
    rough = np.clip(rough - 0.05 * shinogi_line + 0.06 * bohi_groove, 0.09, 0.48)

    # Metalness
    metal = np.clip(0.95 - 0.08 * (1.0 - dam) - 0.06 * bohi_groove + 0.04 * mune_mask, 0.82, 1.0)

    # Normal height: delicate Damascus etching + crisp bo-hi groove + fine polish streaks
    height = 0.50 + 0.16 * dam - 0.36 * bohi_groove + 0.08 * shinogi_line + 0.018 * w_micro
    norm = height_to_normal(height, strength=3.4, wrap=False)

    # === Lower Crimson Hamon Band (blade_crimson_mask.png) ===
    # Irregular undulating midare-hamon rising up to v ~ 0.22..0.38, following Damascus grain!
    # Preserves generous dark steel gap between v~0.38 and bo-hi at v~0.735!
    hamon_wave = (
        0.215
        + 0.065 * np.sin(u * 26.0 + w1 * 4.5)
        + 0.042 * np.sin(u * 61.0 - w2 * 5.0)
        + 0.028 * (dam - 0.5) * 2.2
        + 0.022 * (w2 - 0.5) * 2.5
    )
    # Taper softly right at the very tip point (u < 0.015) and habaki seat (u > 0.96)
    tip_taper = np.clip((u - 0.002) / 0.025, 0.25, 1.0)
    hamon_h = hamon_wave * np.clip(0.75 + 0.35 * (1.0 - u), 0.72, 1.15)
    # Normalize height along blade width: lower near edge
    rel = v / np.maximum(hamon_h, 0.06)
    # Core deep garnet glow below undulating border
    garnet_body = np.clip(1.0 - np.power(np.clip(rel, 0, 1.5), 2.1), 0, 1) * 0.78
    # Irregular blazing border edge tracing the Damascus contour (nioi-guchi!)
    border_wave = np.exp(-((v - hamon_h) / 0.024) ** 2) * (0.45 + 0.55 * dam)
    # Fine branching scarlet filaments nested inside the lower zone following grain
    fil_noise = np.power(np.clip(np.sin(phase * math.pi * 1.45 + w2 * 3.2) * 0.5 + 0.5, 0, 1), 3.6)
    filaments = fil_noise * np.clip(1.0 - rel * 0.85, 0, 1) * 0.72
    # Crisp hairline highlight along actual cutting edge (ha, v -> 0)
    ha_hairline = np.exp(-(v / 0.030) ** 2) * (0.78 + 0.22 * (0.5 + 0.5 * np.sin(u * 48.0 + w1 * 2.0)))
    # Also kissaki (tip) subtle red edge wrapping gently upward along u < 0.08
    kissaki_edge = np.exp(-(v / 0.022) ** 2) * np.clip((0.12 - u) / 0.12, 0, 1) * 0.55

    # Stop cleanly before habaki shoulder (u > 0.96)
    habaki_fade = np.clip((0.975 - u) / 0.035, 0, 1)
    # Mask out upper steel gap firmly so zero accidental red leaks past v=0.49!
    upper_clamp = np.clip((0.49 - v) / 0.06, 0, 1)

    crimson_mask = np.clip((garnet_body * 0.72 + border_wave * 0.68 + filaments + ha_hairline * 0.92 + kissaki_edge) * habaki_fade * tip_taper * upper_clamp, 0, 1)
    # Store a separate subtle filament/hot-thread mask in G channel if artist wants finer control, L PNG for simplicity
    hot_mask = np.clip((ha_hairline * 0.85 + border_wave * 0.55 * dam + bohi_crimson * 0.70) * habaki_fade, 0, 1)

    save_rgb(col, "blade_color.png")
    save_gray(rough, "blade_rough.png")
    save_gray(metal, "blade_metal.png")
    save_rgb(norm, "blade_normal.png")
    save_gray(bohi_crimson, "blade_bohi_mask.png")
    save_gray(crimson_mask, "blade_crimson_mask.png")
    save_gray(hot_mask, "blade_hot_filaments.png")


def build_saya_maps():
    print("[2/9] Scabbard twill weave + helix filament masks (2048x1024)...")
    W, H = 2048, 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # Diagonal 2x2 carbon/lacquer twill weave
    freq = 0.24
    d1 = xx * freq + yy * freq
    d2 = xx * freq - yy * freq
    warp = 0.5 + 0.5 * np.sin(d1 * math.pi)
    weft = 0.5 + 0.5 * np.sin(d2 * math.pi)
    checker = ((np.floor((xx * freq + yy * freq) * 0.5) % 2) > 0.5).astype(np.float32)
    weave_h = checker * (0.45 + 0.55 * warp) + (1.0 - checker) * (0.45 + 0.55 * weft)
    weave_h = gaussian_filter(weave_h, sigma=0.75, mode="wrap")
    wear = tileable_fbm(H, W, octaves=((3, 6, 1.0), (8, 16, 0.45), (20, 40, 0.2)), seed=19)

    base = 0.036 + 0.028 * weave_h + 0.012 * (wear - 0.5)
    col = np.stack([base * 0.96, base * 0.98, base * 1.05], axis=-1)
    rough = np.clip(0.20 + 0.14 * (1.0 - weave_h) + 0.07 * wear, 0.14, 0.44)
    norm = height_to_normal(weave_h * 0.7 + wear * 0.15, strength=2.6, wrap=True)

    save_rgb(col, "saya_weave_color.png")
    save_gray(rough, "saya_weave_rough.png")
    save_rgb(norm, "saya_weave_normal.png")

    # Interlaced double-helix glowing filament mask for recessed glass windows (1024x512)
    hw, hh = 1024, 512
    u = np.linspace(0.0, 1.0, hw, dtype=np.float32)[None, :]
    v = np.linspace(-1.0, 1.0, hh, dtype=np.float32)[:, None]
    n_jit = gaussian_filter(np.random.default_rng(77).standard_normal((hh, hw)).astype(np.float32), sigma=(3, 10))
    helix = np.zeros((hh, hw), dtype=np.float32)
    for k, (amp, cycles, ph, width) in enumerate([
        (0.46, 3.0, 0.0, 0.075),
        (0.46, 3.0, math.pi, 0.075),
        (0.26, 5.0, 0.8, 0.048),
        (0.26, 5.0, 0.8 + math.pi, 0.048),
        (0.62, 2.0, 1.4, 0.038),
    ]):
        yc = amp * np.sin(u * cycles * 2.0 * math.pi + ph) + 0.025 * n_jit
        strand = np.exp(-((v - yc) / width) ** 2)
        helix = np.maximum(helix, strand * (0.95 if k < 2 else 0.65))
    # Subtle soft ambient red plasma bed behind threads
    bed = np.exp(-(v / 0.78) ** 2) * 0.28
    # End fade for clean window edges
    fade_u = np.clip(u / 0.06, 0, 1) * np.clip((1.0 - u) / 0.06, 0, 1)
    helix_mask = np.clip((helix + bed) * fade_u, 0, 1)
    save_gray(helix_mask, "saya_helix_mask.png")


def build_gold_wave_maps():
    print("[3/9] Antique gold Seigaiha ocean wave relief (2048x1024)...")
    W, H = 2048, 1024
    # Build crisp seamless concentric Seigaiha arcs tiling nicely!
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    tile_x = 128.0
    tile_y = 64.0
    height = np.zeros((H, W), dtype=np.float32)
    # Paint back-to-front rows so upper waves cleanly overlap lower ones (painter's order!)
    n_rows = int(H // tile_y) + 3
    n_cols = int(W // tile_x) + 3
    for r in range(-1, n_rows):
        cy = r * tile_y
        x_off = (r % 2) * (tile_x * 0.5)
        for c in range(-1, n_cols):
            cx = c * tile_x + x_off
            dx = xx - cx
            dy = yy - cy
            # wrap horizontally for seamless cylinder wrap
            dx = np.where(dx > W * 0.5, dx - W, np.where(dx < -W * 0.5, dx + W, dx))
            dist = np.sqrt(dx * dx + dy * dy)
            R_max = tile_x * 0.54
            inside = dist <= R_max
            # Concentric wave ridges (5 ridges per fan)
            rings = 0.5 + 0.5 * np.cos((dist / R_max) * 5.0 * 2.0 * math.pi)
            dome = np.clip(1.0 - (dist / R_max) ** 2, 0, 1)
            fan_h = 0.18 + 0.55 * np.power(rings, 0.65) + 0.27 * dome
            # Rim bevel highlight
            rim = np.exp(-((dist - R_max * 0.94) / 3.5) ** 2) * 0.28
            height = np.where(inside, np.clip(fan_h + rim, 0, 1), height)
    # Subtle micro hammered wear
    ham = tileable_fbm(H, W, octaves=((18, 36, 1.0), (42, 84, 0.5)), seed=33)
    height = gaussian_filter(height, sigma=0.9, mode="wrap")
    height = np.clip(height * 0.90 + ham * 0.10, 0, 1)
    wear = np.clip(np.power(height, 1.35) * 1.15 - 0.12, 0, 1)
    norm = height_to_normal(height, strength=7.5, wrap=True)
    save_gray(height, "gold_wave_height.png")
    save_gray(wear, "gold_wear_mask.png")
    save_rgb(norm, "gold_wave_normal.png")


def build_cord_and_wrap_maps():
    print("[4/9] Crimson braided sageo + black ito weave + crimson samegawa (1024x1024)...")
    S = 1024
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)

    # Kumihimo herringbone braid for crimson sageo cord
    u = xx / S * 10.0
    v = yy / S * 10.0
    chev = np.abs(((u) % 2.0) - 1.0)
    strand_phase = (v + chev * 1.65) * math.pi * 2.0
    strand_h = np.power(np.clip(0.5 + 0.5 * np.sin(strand_phase), 0, 1), 0.55)
    # Fine silk fiber striations along strand angle
    fiber = 0.5 + 0.5 * np.sin((v * 8.0 + chev * 13.2) * math.pi * 2.0)
    valley = np.power(np.clip(1.0 - np.abs(np.sin(strand_phase * 0.5)), 0, 1), 2.5)
    h_cord = np.clip(strand_h * 0.80 + fiber * 0.20 - valley * 0.30, 0, 1)
    h_cord = gaussian_filter(h_cord, sigma=0.7, mode="wrap")
    n_f = tileable_fbm(S, S, octaves=((12, 12, 1.0), (28, 28, 0.5)), seed=44)

    # Target #40070D deep wine red with brighter fibers (#7A131C), dark creases (#1A0205)
    c_dark = np.array([0.075, 0.008, 0.014], dtype=np.float32)
    c_mid = np.array([0.255, 0.025, 0.042], dtype=np.float32)
    c_hi = np.array([0.460, 0.068, 0.092], dtype=np.float32)
    col = c_dark[None, None, :] * (1.0 - h_cord[:, :, None]) + c_mid[None, None, :] * h_cord[:, :, None]
    col = col + (c_hi - c_mid)[None, None, :] * np.power(h_cord, 3.0)[:, :, None] * (0.6 + 0.4 * n_f[:, :, None])
    rough = np.clip(0.68 - 0.16 * h_cord + 0.08 * n_f, 0.42, 0.88)
    norm = height_to_normal(h_cord, strength=6.5, wrap=True)
    save_rgb(col, "cord_weave_color.png")
    save_gray(rough, "cord_weave_rough.png")
    save_rgb(norm, "cord_weave_normal.png")

    # Black woven ito cord for handle wrap (matte cotton/silk braid)
    ito_h = np.clip(
        0.52 * (0.5 + 0.5 * np.sin((u * 1.4 + chev * 1.8) * math.pi * 2.0))
        + 0.48 * (0.5 + 0.5 * np.sin((v * 2.8) * math.pi * 2.0)),
        0, 1
    )
    ito_h = gaussian_filter(ito_h, sigma=0.75, mode="wrap")
    ito_b = 0.022 + 0.036 * ito_h + 0.008 * (n_f - 0.5)
    ito_col = np.stack([ito_b * 0.96, ito_b * 0.97, ito_b * 1.04], axis=-1)
    save_rgb(ito_col, "ito_weave_color.png")
    save_rgb(height_to_normal(ito_h, strength=5.0, wrap=True), "ito_weave_normal.png")

    # Crimson pebbled samegawa/fabric diamond insets (NON-emissive!)
    rng = np.random.default_rng(55)
    pts_y = rng.integers(0, S, size=1800)
    pts_x = rng.integers(0, S, size=1800)
    peb = np.zeros((S, S), dtype=np.float32)
    cv_img = np.zeros((S, S), dtype=np.float32)
    for py, px in zip(pts_y, pts_x):
        rad = int(rng.integers(7, 13))
        val = float(rng.uniform(0.75, 1.0))
        cv2.circle(cv_img, (int(px), int(py)), rad, val, -1, lineType=cv2.LINE_AA)
    peb = gaussian_filter(cv_img, sigma=2.2, mode="wrap")
    peb = (peb - peb.min()) / max(peb.max() - peb.min(), 1e-6)
    s_col = np.zeros((S, S, 3), dtype=np.float32)
    s_col[:, :, 0] = 0.14 + 0.34 * peb
    s_col[:, :, 1] = 0.015 + 0.035 * peb
    s_col[:, :, 2] = 0.022 + 0.040 * peb
    save_rgb(s_col, "samegawa_red_color.png")
    save_rgb(height_to_normal(peb, strength=5.5, wrap=True), "samegawa_red_normal.png")


def build_wood_and_floor_maps():
    print("[5/9] Dark stained wood + worn floorboards (2048x2048)...")
    S = 2048
    y = np.linspace(0, 1, S, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, S, dtype=np.float32)[None, :]
    n1 = tileable_fbm(S, S, octaves=((3, 18, 1.0), (8, 42, 0.5), (16, 84, 0.25)), seed=61)
    n2 = tileable_fbm(S, S, octaves=((12, 120, 1.0), (24, 240, 0.45)), seed=62)
    rings = 0.5 + 0.5 * np.sin((y * 28.0 + n1 * 7.5 + np.sin(x * 2 * math.pi) * 0.6) * math.pi * 2.0)
    grain = np.clip(0.55 * rings + 0.30 * n1 + 0.15 * n2, 0, 1)
    pores = np.power(n2, 2.2)

    # Dark stained charcoal-walnut with warm undertones
    w_dark = np.array([0.042, 0.030, 0.023], dtype=np.float32)
    w_warm = np.array([0.118, 0.082, 0.058], dtype=np.float32)
    col = w_dark[None, None, :] * (1.0 - grain[:, :, None]) + w_warm[None, None, :] * grain[:, :, None]
    col *= (1.0 - 0.25 * pores[:, :, None])
    rough = np.clip(0.36 + 0.24 * (1.0 - grain) + 0.16 * pores, 0.28, 0.78)
    norm = height_to_normal(grain * 0.55 - pores * 0.45, strength=3.6, wrap=True)
    save_rgb(col, "wood_dark_color.png")
    save_gray(rough, "wood_dark_rough.png")
    save_rgb(norm, "wood_dark_normal.png")

    # Floorboards (8 horizontal planks with subtle height & tone variation + bevel seams)
    n_planks = 8
    plank_id = np.clip(np.floor(y * n_planks).astype(np.int32), 0, n_planks - 1)
    plank_v = (y * n_planks) % 1.0
    rng = np.random.default_rng(66)
    p_tone = rng.uniform(0.76, 1.18, size=n_planks).astype(np.float32)[plank_id]
    p_shift = rng.uniform(0, 1, size=n_planks).astype(np.float32)[plank_id]
    seam_h = np.minimum(plank_v, 1.0 - plank_v)
    seam_mask = np.clip(seam_h / 0.018, 0, 1)
    # Staggered vertical plank end joints
    joint_x = (x + p_shift) % 1.0
    seam_v = np.clip(np.minimum(joint_x, 1.0 - joint_x) / 0.008, 0, 1)
    seam = np.minimum(seam_mask, seam_v)

    f_col = col * p_tone[:, :, None] * (0.35 + 0.65 * seam[:, :, None]) * 0.80
    f_rough = np.clip(rough * 1.05 + (1.0 - seam) * 0.28, 0.30, 0.88)
    f_h = (grain * 0.45 - pores * 0.35) * seam - (1.0 - seam) * 0.8
    save_rgb(f_col, "floor_color.png")
    save_gray(f_rough, "floor_rough.png")
    save_rgb(height_to_normal(f_h, strength=4.5, wrap=True), "floor_normal.png")


def build_plaster_maps():
    print("[6/9] Charcoal mineral plaster wall maps (2048x2048)...")
    S = 2048
    broad = tileable_fbm(S, S, octaves=((3, 3, 1.0), (7, 7, 0.55), (15, 15, 0.28)), seed=71)
    fine = tileable_fbm(S, S, octaves=((36, 36, 1.0), (88, 88, 0.6), (180, 180, 0.3)), seed=72)
    trowel = np.sin(broad * 14.0 + fine * 1.5) * 0.5 + 0.5

    # Target shadowed charcoal #252527 display -> linear/albedo dark neutral slate-charcoal
    b = 0.088 + 0.052 * broad + 0.018 * (trowel - 0.5) + 0.014 * (fine - 0.5)
    col = np.stack([b * 0.96, b * 0.99, b * 1.06], axis=-1)
    rough = np.clip(0.74 + 0.18 * fine - 0.08 * trowel, 0.62, 0.95)
    norm = height_to_normal(broad * 0.35 + trowel * 0.20 + fine * 0.45, strength=2.4, wrap=True)
    save_rgb(col, "plaster_color.png")
    save_gray(rough, "plaster_rough.png")
    save_rgb(norm, "plaster_normal.png")


def build_stone_slab_maps():
    print("[7/9] Basalt/slate stone slab tabletop + chipped edge (2048x2048)...")
    S = 2048
    broad = tileable_fbm(S, S, octaves=((2, 2, 1.0), (5, 5, 0.6), (12, 12, 0.3)), seed=81)
    med = tileable_fbm(S, S, octaves=((18, 18, 1.0), (42, 42, 0.55)), seed=82)
    pits = tileable_fbm(S, S, octaves=((85, 85, 1.0), (190, 190, 0.6)), seed=83)
    pit_mask = np.power(np.clip(1.0 - pits * 1.25, 0, 1), 2.5)

    # Dark mineral slate/basalt with subtle grey mineral mottling
    b = 0.052 + 0.055 * broad + 0.025 * med - 0.024 * pit_mask
    col = np.stack([b * 0.95, b * 0.98, b * 1.06], axis=-1)

    # CRITICAL: Broad waviness + roughness pools so red reflection splits into short irregular pools!
    rough = np.clip(0.20 + 0.26 * med + 0.12 * (1.0 - broad) + 0.30 * pit_mask, 0.14, 0.82)
    h = 0.50 + 0.24 * broad + 0.14 * med - 0.32 * pit_mask
    norm = height_to_normal(h, strength=4.2, wrap=True)
    save_rgb(col, "stone_color.png")
    save_gray(rough, "stone_rough.png")
    save_rgb(norm, "stone_normal.png")

    # Separate rougher fractured rock edge texture (1024x1024)
    E = 1024
    eb = tileable_fbm(E, E, octaves=((4, 4, 1.0), (10, 10, 0.7), (26, 26, 0.45), (64, 64, 0.3)), seed=89)
    # Angular terrace cleavage planes
    facets = np.floor(eb * 5.5) / 5.5 * 0.45 + eb * 0.55
    ec = 0.065 + 0.085 * facets
    e_col = np.stack([ec * 0.95, ec * 0.98, ec * 1.05], axis=-1)
    save_rgb(e_col, "stone_edge_color.png")
    save_gray(np.clip(0.68 + 0.24 * (1.0 - facets), 0.62, 0.95), "stone_edge_rough.png")
    save_rgb(height_to_normal(facets, strength=9.5, wrap=True), "stone_edge_normal.png")


def build_lantern_maps():
    print("[8/9] Paper lantern washi fiber + bamboo rib mask (1024x1024)...")
    S = 1024
    y = np.linspace(0, 1, S, dtype=np.float32)[:, None]
    washi = tileable_fbm(S, S, octaves=((18, 18, 1.0), (54, 54, 0.6), (120, 120, 0.35)), seed=91)
    # 13 crisp horizontal bamboo ribs around the lantern body
    rib_freq = 13.0
    rib_dist = np.abs(((y * rib_freq) % 1.0) - 0.5)
    ribs = np.clip(1.0 - rib_dist / 0.11, 0, 1)
    ribs = np.power(ribs, 1.6)
    # Soft vertical fade: warm glowing center fading into darker top/bottom bands
    vert_glow = np.exp(-((y - 0.52) / 0.36) ** 2)
    emit_mask = np.clip(vert_glow * (1.0 - 0.82 * ribs) * (0.88 + 0.22 * washi), 0.03, 1.0)
    # Base paper color (warm cream-red paper that reads rich even with emission off)
    col = np.zeros((S, S, 3), dtype=np.float32)
    col[:, :, 0] = (0.42 + 0.14 * washi) * (1.0 - 0.72 * ribs)
    col[:, :, 1] = (0.065 + 0.03 * washi) * (1.0 - 0.75 * ribs)
    col[:, :, 2] = (0.055 + 0.025 * washi) * (1.0 - 0.75 * ribs)
    save_rgb(col, "lantern_paper_color.png")
    save_gray(emit_mask, "lantern_rib_mask.png")


def build_uv_checker():
    print("[9/9] Numbered UV Checker (2048x2048)...")
    S = 2048
    grid = 16
    cell = S // grid
    img = Image.new("RGB", (S, S), (28, 28, 32))
    draw = ImageDraw.Draw(img)
    palette = [
        (74, 124, 168), (188, 126, 72), (82, 152, 108), (168, 86, 98),
        (132, 102, 162), (76, 154, 152), (176, 154, 78), (112, 122, 138),
    ]
    try:
        font = ImageFont.truetype("arial.ttf", 34)
        font_sm = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
        font_sm = font

    for r in range(grid):
        for c in range(grid):
            x0, y0 = c * cell, r * cell
            col = palette[(r * 3 + c) % len(palette)] if (r + c) % 2 == 0 else (46, 48, 54)
            draw.rectangle([x0, y0, x0 + cell - 1, y0 + cell - 1], fill=col)
            # sub-grid cross
            mx, my = x0 + cell // 2, y0 + cell // 2
            draw.line([(x0, my), (x0 + cell, my)], fill=(230, 230, 235), width=1)
            draw.line([(mx, y0), (mx, y0 + cell)], fill=(230, 230, 235), width=1)
            # border
            draw.rectangle([x0, y0, x0 + cell - 1, y0 + cell - 1], outline=(245, 245, 248), width=2)
            # circle for anisotropy check
            draw.ellipse([x0 + 14, y0 + 14, x0 + cell - 14, y0 + cell - 14], outline=(240, 240, 200), width=2)
            label = f"{chr(65 + (r % 16))}{c + 1}"
            draw.text((x0 + 18, y0 + 18), label, fill=(255, 255, 255), font=font)
            draw.text((x0 + cell - 34, y0 + cell - 30), "^", fill=(255, 230, 120), font=font_sm)
    img.save(os.path.join(OUT_DIR, "uv_checker_numbered.png"), compress_level=6)
    print("  saved uv_checker_numbered.png (2048x2048 RGB)")


def write_texture_notes():
    notes = """# Futuristic_KATANA — Authored Texture Notes

All textures in this directory are original procedural lossless PNG assets authored via `scripts/01_generate_textures.py` using NumPy, SciPy, OpenCV, and Pillow. No photographs, scans, or premade assets were used.

## Color-Space Tagging
- **sRGB (Color)**: `blade_color.png`, `saya_weave_color.png`, `cord_weave_color.png`, `ito_weave_color.png`, `samegawa_red_color.png`, `wood_dark_color.png`, `floor_color.png`, `plaster_color.png`, `stone_color.png`, `stone_edge_color.png`, `lantern_paper_color.png`, `uv_checker_numbered.png`
- **Non-Color (Data)**: All `*_rough.png`, `*_metal.png`, `*_normal.png`, `*_height.png`, `*_mask.png`, `blade_hot_filaments.png`

## Editing Guide
- **Blade Damascus & Crimson Accents**: `blade_color.png` deliberately contains zero red illumination so turning off emission shows clean forged layered steel. Edit `blade_bohi_mask.png` (upper recessed channel), `blade_crimson_mask.png` (lower midare-hamon band), and `blade_hot_filaments.png` (hottest fine threads) independently.
- **Scabbard Glass Windows**: `saya_helix_mask.png` drives the interlaced internal glowing filament pattern inside both recessed crimson capsules.
- **Antique Gold Relief**: `gold_wave_normal.png` and `gold_wear_mask.png` define raised Seigaiha concentric waves vs oxidized dark bronze crevices.
- **Cord & Wrap (Never Emit)**: `cord_weave_color.png` and `samegawa_red_color.png` stay deep wine-red under neutral light and are never wired to emission.
- **Stone Slab**: `stone_rough.png` breaks the red light spill into irregular mineral pools; `stone_edge_*.png` gives the fractured perimeter a dry matte rock face.
- **Normal Convention**: OpenGL tangent-space (+Y up).
- **UV Padding**: Blade atlas leaves generous margins around the kissaki/tang; verify with `uv_checker_numbered.png`.
"""
    with open(os.path.join(OUT_DIR, "TEXTURE_NOTES.md"), "w", encoding="utf-8") as f:
        f.write(notes)
    print("  saved TEXTURE_NOTES.md")


if __name__ == "__main__":
    build_blade_maps()
    build_saya_maps()
    build_gold_wave_maps()
    build_cord_and_wrap_maps()
    build_wood_and_floor_maps()
    build_plaster_maps()
    build_stone_slab_maps()
    build_lantern_maps()
    build_uv_checker()
    write_texture_notes()
    print("ALL TEXTURES GENERATED SUCCESSFULLY.")
