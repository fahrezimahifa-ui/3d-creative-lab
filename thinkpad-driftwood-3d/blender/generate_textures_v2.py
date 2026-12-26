"""Generate V2 high-detail companion PBR maps:
- alu_normal.png & alu_rough_v2.png (anodized grain + subtle palmrest micro-wear)
- butterfly_forewing_normal.png / rough.png & hindwing equivalents (embossed veins + powdery scales)
- studio_paper_normal.png (fine matte plaster/paper micro-relief)
- driftwood_ao.png (micro-cavity crevice occlusion matching driftwood_bump.png)
- pool_floor_albedo.png & pool_floor_normal.png (warm sandstone-slate submerged basin bed)
"""
import math
import os
import numpy as np
from PIL import Image, ImageFilter

TEX_DIR = r"c:\Users\LENOVO\Downloads\3D_V2 Hero Pages\thinkpad-driftwood-3d\textures"


def height_to_normal(height_01, strength=6.0):
    dx = np.roll(height_01, -1, axis=1) - np.roll(height_01, 1, axis=1)
    dy = np.roll(height_01, -1, axis=0) - np.roll(height_01, 1, axis=0)
    nx = -dx * strength
    ny = dy * strength
    nz = np.ones_like(height_01)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    rgb = np.stack([
        (nx / nlen * 0.5 + 0.5) * 255.0,
        (ny / nlen * 0.5 + 0.5) * 255.0,
        (nz / nlen * 0.5 + 0.5) * 255.0,
    ], axis=-1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def tileable_noise(h, w, gh, gw, seed=0):
    rng = np.random.default_rng(seed)
    grid = rng.random((gh, gw), dtype=np.float32)
    y = np.linspace(0, gh, h, endpoint=False, dtype=np.float32)
    x = np.linspace(0, gw, w, endpoint=False, dtype=np.float32)
    yi = np.floor(y).astype(np.int32)
    xi = np.floor(x).astype(np.int32)
    yf = y - yi; xf = x - xi
    uy = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    ux = xf * xf * xf * (xf * (xf * 6 - 15) + 10)
    y1 = (yi + 1) % gh; x1 = (xi + 1) % gw
    a = grid[yi[:, None], xi[None, :]] + (grid[yi[:, None], x1[None, :]] - grid[yi[:, None], xi[None, :]]) * ux[None, :]
    b = grid[y1[:, None], xi[None, :]] + (grid[y1[:, None], x1[None, :]] - grid[y1[:, None], xi[None, :]]) * ux[None, :]
    return a + (b - a) * uy[:, None]


def gen_alu_v2():
    print("Generating V2 anodized aluminum normal + palmrest micro-wear roughness...")
    H = W = 1024
    rng = np.random.default_rng(2027)
    n_broad = tileable_noise(H, W, 6, 6, 11)
    n_mid = tileable_noise(H, W, 24, 24, 22)
    n_streak = tileable_noise(H, W, 256, 18, 33)  # fine brushed direction!
    bead = rng.normal(0.0, 0.025, (H, W)).astype(np.float32)

    height = np.clip(0.5 + (n_mid - 0.5) * 0.14 + (n_streak - 0.5) * 0.16 + bead, 0.0, 1.0)
    height_to_normal(height, strength=3.4).save(os.path.join(TEX_DIR, "alu_normal.png"))

    # Subtle satin wear variation (palmrest smears slightly glossier, outer bead-blasted slightly rougher)
    rough = np.clip(0.32 + (n_broad - 0.5) * 0.11 + (n_mid - 0.5) * 0.06 + (n_streak - 0.5) * 0.05 + bead * 0.6, 0.20, 0.48)
    Image.fromarray((rough * 255).astype(np.uint8), mode="L").save(os.path.join(TEX_DIR, "alu_rough_v2.png"))


def gen_butterfly_maps(prefix):
    print(f"Generating V2 normal + roughness for {prefix}...")
    img = Image.open(os.path.join(TEX_DIR, f"{prefix}.png")).convert("RGBA")
    arr = np.array(img, dtype=np.float32) / 255.0
    luma = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    alpha = arr[..., 3]

    # Dark veins sit proud (raised hollow ribs!) over papery white scale membrane
    vein_mask = np.clip((0.76 - luma) / 0.45, 0.0, 1.0) * alpha
    S = luma.shape[0]
    scale_micro = tileable_noise(S, S, 128, 128, seed=91 if "fore" in prefix else 97)
    height = np.clip(0.45 + vein_mask * 0.42 + (scale_micro - 0.5) * 0.12 * alpha, 0.0, 1.0)
    height_to_normal(height, strength=8.5).save(os.path.join(TEX_DIR, f"{prefix}_normal.png"))

    # Powdery matte scales (0.78-0.86) vs slightly satin raised veins (0.42-0.52)
    rough = np.clip(0.82 - vein_mask * 0.36 + (scale_micro - 0.5) * 0.08, 0.34, 0.92)
    Image.fromarray((rough * 255).astype(np.uint8), mode="L").save(os.path.join(TEX_DIR, f"{prefix}_rough.png"))


def gen_driftwood_ao():
    print("Generating V2 driftwood micro-cavity AO map...")
    bump = np.array(Image.open(os.path.join(TEX_DIR, "driftwood_bump.png")).convert("L"), dtype=np.float32) / 255.0
    # Soft local blurred neighborhood comparison yields realistic wood crevice AO!
    blur_sm = np.array(Image.fromarray((bump * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), dtype=np.float32) / 255.0
    blur_lg = np.array(Image.fromarray((bump * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22)), dtype=np.float32) / 255.0
    cavity = np.clip(1.0 - np.maximum(0.0, blur_sm - bump) * 2.2 - np.maximum(0.0, blur_lg - bump) * 1.4, 0.0, 1.0)
    ao = np.clip(0.28 + 0.72 * np.power(bump * 0.55 + cavity * 0.45, 0.85), 0.18, 1.0)
    Image.fromarray((ao * 255).astype(np.uint8), mode="L").save(os.path.join(TEX_DIR, "driftwood_ao.png"))


def gen_studio_and_pool():
    print("Generating V2 studio paper normal + sandstone submerged basin floor...")
    S = 1024
    n1 = tileable_noise(S, S, 16, 16, 301)
    n2 = tileable_noise(S, S, 64, 64, 302)
    n3 = tileable_noise(S, S, 192, 192, 303)
    h_paper = np.clip(0.5 + (n1 - 0.5) * 0.25 + (n2 - 0.5) * 0.35 + (n3 - 0.5) * 0.40, 0.0, 1.0)
    height_to_normal(h_paper, strength=2.6).save(os.path.join(TEX_DIR, "studio_paper_normal.png"))

    # Submerged fine sandstone-slate mineral pool floor (subtle ripples + warm pebbles/grain)
    b1 = tileable_noise(S, S, 8, 8, 401)
    b2 = tileable_noise(S, S, 32, 32, 402)
    b3 = tileable_noise(S, S, 96, 96, 403)
    bh = np.clip(0.52 * b1 + 0.30 * b2 + 0.18 * b3, 0.0, 1.0)
    # Warm travertine-taupe wet mineral tone (matches studio cyclorama seamlessly!)
    c_lo = np.array([112, 100, 86], dtype=np.float32)
    c_hi = np.array([168, 155, 138], dtype=np.float32)
    rgb = (c_lo * (1.0 - bh[..., None]) + c_hi * bh[..., None]).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgb, mode="RGB").save(os.path.join(TEX_DIR, "pool_floor_albedo.png"))
    height_to_normal(bh, strength=5.0).save(os.path.join(TEX_DIR, "pool_floor_normal.png"))


def main():
    gen_alu_v2()
    gen_butterfly_maps("butterfly_forewing")
    gen_butterfly_maps("butterfly_hindwing")
    gen_driftwood_ao()
    gen_studio_and_pool()
    print("ALL V2 TEXTURES GENERATED.")


if __name__ == "__main__":
    main()
