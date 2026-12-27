"""The country it flies over: tall crescent dunes with sharp crests, pale hardpan between them, grass and boulders, a wet beach, basalt standing in the surf. Only the flight sees it."""
import os, hashlib
from .direct import *
from . import worlds
from .worlds import P3, noise, _ss
from .mesh import *
from .parts import *
from scipy.interpolate import RegularGridInterpolator
ZS, SEA = 2650., -75.
WX, WZ, WR, WY = -150., 1700., 96., -34.
STACKS = ((74., 2712., 17., 44., 5), (98., 2690., 11., 19., 6), (62., 2742., 6., 11., 7), (-88., 2745., 21., 58., 8), (-66., 2722., 7., 14., 9), (-122., 2716., 12., 25., 10), (205., 2790., 30., 72., 11), (-260., 2800., 34., 66., 12), (150., 2720., 9., 16., 13))      # x, z, radius, height, seed
def coastline(x): x = np.asarray(x, float); return ZS + 90 * noise(P3(x / 330, 0 * x, 72.)) + 26 * noise(P3(x / 90, 0 * x, 73.))
def ridge(w, x, lam, H, sd):
    """Rows of dunes: a steep slip face turned from the sun, a crisp crest, a long back. Every row swells and dies along its length."""
    n = np.floor(w / lam); q = w - n * lam; A = H * np.clip(.58 + 1.0 * noise(P3(x / 175. + n * 7.31, n * 3.7, sd)), .10, 1.30); s = A / .60; up = np.clip(q / s, 0, 1); t = np.clip((q - s) / (lam - s), 0, 1); return A * np.where(q < s, up ** 1.12, (1 - t) ** 1.45 * (1 - .10 * np.sin(np.pi * t))), np.where(q < s, 1., 0.) * _ss(.06, .25, up)
def land(x, z):
    """Height and how much of it is bare hardpan."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); co = coastline(x); w1 = z + .20 * x + 40 * noise(P3(x / 190, z / 290, 21.)) + 9 * noise(P3(x / 52, z / 100, 22.)); w2 = .60 * z - .80 * x + 34 * noise(P3(x / 210, z / 200, 24.)) + 7 * noise(P3(x / 45, z / 60, 25.))
    a, s1 = ridge(w1, x, 112., 17., 23.); b, s2 = ridge(w2, x + z, 176., 15., 26.); b = b * _ss(-.25, .25, noise(P3(x / 260, z / 230, 27.))); h = np.maximum(a, b) + .16 * np.minimum(a, b); slip = np.where(a > b, s1, s2)
    r = np.hypot((x - WX) / 1.0, (z - WZ)); near = _ss(105, 38, r); tame = _ss(ZS - 150, ZS - 420, z) * (1 - .82 * near); big = 6 * noise(P3(x / 480, z / 420, 28.)); base = -40. - 27. * np.clip((z - 600) / (ZS - 700), 0, 1)
    dr = 8.5 * np.exp(-((x - WX - 10) / 52) ** 2 - ((z - WZ + 13) / np.where(z < WZ - 13, 34, 15)) ** 2)      # what has blown up against the wheel
    q = (z * .97 + x * .24 + 7 * noise(P3(x / 38, z / 46, 29.))) / 15.; u = q - np.floor(q); sec = np.where(u < .24, u / .24, ((1 - u) / .76) ** 1.3) * .95 * np.clip(.4 + noise(P3(x / 60, z / 70, 30.)), 0, 1.1) * (1 - slip)
    fore = _ss(ZS - 330, ZS - 180, z) * (3.6 * np.clip(noise(P3(x / 34, z / 22, 31.)) + .30, 0, 1) + 1.1 * noise(P3(x / 12, z / 10, 32.)) * .5 + 4.5 * np.exp(-((co - z - 95) / 26) ** 2) * np.clip(.55 + noise(P3(x / 40, 0 * z, 33.)), 0, 1.2))
    g = base + big + h * tame + sec * np.clip(tame + .25, 0, 1) + dr + fore; d = co - z; beach = SEA + d * .036 + .25 * noise(P3(x / 26, z / 14, 34.)) * _ss(4, 30, d) + .22 * np.maximum(0, np.sin(x / 6.5 + 2.5 * noise(P3(x / 30, 0 * z, 35.)))) * np.exp(-((d - 17) / 6) ** 2); k = _ss(112, 48, d)
    pan = _ss(1.9, .35, h + 1.1 * noise(P3(x / 24, z / 24, 36.))) * _ss(-.15, .25, noise(P3(x / 120, z / 95, 37.)) + .5 * near) * (1 - k) * _ss(ZS - 190, ZS - 330, z); return g * (1 - k) + np.minimum(beach, g + 1e3) * k, .92 * pan
def _grid():
    def ax(c, half, st, far, n): i = np.arange(c - half, c + half, st); e = np.linspace(0, 1, n)[1:]; return np.concatenate([(c - half) - (far * e ** 2.4)[::-1], i, c + half + far * e ** 2.4])
    X = ax(-90., 230., .80, 3200., 260); Z = np.concatenate([1330 - 1500 * np.linspace(0, 1, 260)[1:][::-1] ** 2., np.arange(1330, 1800, .72), np.arange(1800, 2330, 1.15), np.arange(2330, 2860, .80)]); return X, Z
def country():
    import inspect; p = os.path.join("work", "cache", "flyland-" + hashlib.md5("".join(inspect.getsource(f) for f in (ridge, land, _grid, country, coastline)).encode()).hexdigest()[:10] + ".npz")
    if os.path.exists(p): q = np.load(p); return {k: q[k] for k in q.files}
    X, Z = _grid(); XX, ZZ = np.meshgrid(X, Z, indexing="ij"); Y, pan = land(XX, ZZ); v, i = bake_grid(XX, Y, ZZ, 0 * XX, np.clip(pan, 0, .98))
    x = np.unique(np.concatenate([np.sign(np.linspace(-1, 1, 420)) * np.abs(np.linspace(-1, 1, 420)) ** 4 * 30000, np.arange(-460, 460, 3.)])); z = np.concatenate([np.arange(ZS - 190, ZS + 330, 2.), ZS + 330 + 32000 * np.linspace(0, 1, 140)[1:] ** 2.6]); XS, ZW = np.meshgrid(x, z, indexing="ij"); v2, i2 = bake_grid(XS, 0 * XS + SEA, ZW, (ZW - coastline(XS)) / 100., skirts(XS, ZW)); g = dict(v=v, i=np.asarray(i).ravel().astype("u4"), sv=v2, si=np.asarray(i2).ravel().astype("u4"), X=X, Z=Z, Y=Y.astype("f4")); os.makedirs(os.path.dirname(p), exist_ok=True); np.savez(p + ".tmp.npz", **g); os.replace(p + ".tmp.npz", p); return g
def skirts(X, Z):
    """White water around everything that stands in the sea."""
    f = 0. * X; n = noise(P3(X / 9., Z / 9., 41.))
    for x, z, r, h, sd in STACKS: d = np.hypot(X - x, Z - z) - r * 1.02; f = np.maximum(f, np.exp(-np.maximum(d, 0) / (2.4 + .22 * r)) * (.95 + .45 * n))
    return f
_G = {}
def H(x, z):
    if not _G: q = country(); _G["f"] = RegularGridInterpolator((q["X"].astype(float), q["Z"].astype(float)), q["Y"].astype(float), bounds_error=False, fill_value=None)
    q = np.stack(np.broadcast_arrays(np.asarray(x, float), z), -1); return _G["f"](q).reshape(q.shape[:-1])

# ---- what stands and grows on it ----------------------------------------------------------------------------------------------------------
def tuft(seed, n=15):
    """Dune grass: a fistful of bent blades."""
    r = np.random.default_rng(seed); VV, II = [], []
    for k in range(n):
        a = r.uniform(0, TAU); l = r.uniform(.55, 1.15); b = r.uniform(.25, .95); w = .020 * r.uniform(.7, 1.3); rt = V_(np.cos(a), 0, np.sin(a)) * r.uniform(0, .22); s = np.linspace(0, 1, 5); d = V_(np.cos(a + .4), 0, np.sin(a + .4)) + V_(.55, 0, -.25); c = rt + np.outer(b * s ** 2 * l * .6, d) + np.outer(l * (s - .30 * b * s ** 2), (0, 1, 0)); sd = V_(-np.sin(a), 0, np.cos(a)); L, R_ = c - sd * (w * (1 - s) ** .7)[:, None], c + sd * (w * (1 - s) ** .7)[:, None]; v = np.zeros(10, VTX); v["p"][0::2] = L; v["p"][1::2] = R_; nn = np.cross(np.gradient(c, axis=0), sd); nn /= np.linalg.norm(nn, axis=1, keepdims=True); v["n"] = np.repeat(nn + (0, .35, 0), 2, 0); v["n"] /= np.linalg.norm(v["n"], axis=1, keepdims=True)
        q = np.array([(2 * j, 2 * j + 1, 2 * j + 2, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)]).ravel(); VV.append(v); II.append(q + 10 * k)
    return np.concatenate(VV), np.concatenate(II).astype("u4")
def V_(*a): return np.array(a, float)
def _pts(n, seed, x0, x1, z0, z1): r = np.random.default_rng(seed); return r.uniform(x0, x1, n), r.uniform(z0, z1, n), r
def dress():
    """Static meshes: grass, stones, boulders, sea stacks, drift on the beach."""
    p = os.path.join("work", "cache", "flydress-" + hashlib.md5(open(__file__, "rb").read()).hexdigest()[:10] + ".npz"); K = ("grass", "stones", "boulders", "stacks")
    if os.path.exists(p): q = np.load(p); return {k: (q[k + "v"], q[k + "i"]) for k in K}
    W = {}; T_ = [tuft(i) for i in range(6)]; P, S_ = [], []
    for n, sd, box in ((60000, 1, (-340, 160, 1350, 1800)), (90000, 2, (-300, 300, 2330, 2640))): x, z, r = _pts(n, sd, *box); h, pan = land(x, z); c = noise(P3(x / 19, z / 19, 51.)) + .5 * noise(P3(x / 5, z / 5, 52.)); d = coastline(x) - z; k = (c > (.42 if sd == 1 else .20)) & (d > 62) & ((pan > .04) | (sd == 2) | (r.random(n) < .10)) & (np.hypot(x - WX, z - WZ) > 8); P.append(np.stack([x, h, z], 1)[k]); S_.append((r.uniform(.5, 1.5, n) * (1. if sd == 1 else 1.25))[k])
    P, S_ = np.concatenate(P), np.concatenate(S_); W["grass"] = worlds.scatter(T_, P, S_, 5, 1., .5, up=.06)
    x, z, r = _pts(26000, 3, -340, 160, 1350, 1800); x2, z2, r2 = _pts(16000, 4, -260, 260, 2440, 2700); x, z = np.concatenate([x, x2]), np.concatenate([z, z2]); h, pan = land(x, z); s = .05 + .42 * r.random(len(x)) ** 6; k = (noise(P3(x / 14, z / 14, 53.)) > .15) & ((pan > .15) | (z > 2500)) & (coastline(x) - z > 3); W["stones"] = worlds.scatter([bake(rock(2, j, .85, .5, 8)) for j in range(6)], np.stack([x, h, z], 1)[k], s[k], 6, .75, .3)
    x, z, r = _pts(900, 5, -340, 170, 1340, 1800); x2, z2, r2 = _pts(420, 7, -240, 260, 2450, 2715); x, z = np.concatenate([x, x2]), np.concatenate([z, z2]); h, pan = land(x, z); s = .5 + 3.2 * np.random.default_rng(8).random(len(x)) ** 4; k = (noise(P3(x / 40, z / 40, 54.)) > .22) & ((pan > .1) | (z > 2500)); W["boulders"] = worlds.scatter([bake(rock(5, 20 + j, .8, .55, 9)) for j in range(6)], np.stack([x, np.maximum(h, SEA - .4), z], 1)[k], s[k], 9, .8, .32)
    W["stacks"] = worlds.merge([worlds.columns(x, z, 0, r, h, max(r * .095, .95), SEA - 3., sd, 2.6, .25) for x, z, r, h, sd in STACKS])
    np.savez(p + ".tmp.npz", **{k + a: b for k, (v, i) in W.items() for a, b in (("v", v), ("i", np.asarray(i).ravel().astype("u4")))}); [os.remove(os.path.join("work", "cache", f)) for f in os.listdir(os.path.join("work", "cache")) if f.startswith("flydress-") and not f.endswith(".tmp.npz")]; os.replace(p + ".tmp.npz", p); q = np.load(p); return {k: (q[k + "v"], q[k + "i"]) for k in K}
def wheel_parts():
    """What makes a flat gear a machine: flanges, rivets, ribbed spokes, a bolted hub, cables that have let go. In the wheel's own units."""
    m = []
    for s in (-1, 1):
        a, b = sorted((s * .050, s * .072)); m += [ring(.462, .478, a, b, 160, .002), ring(.548, .562, a, b, 160, .002), ring(.150, .172, *sorted((s * .05, s * .085)), 64, .003), ring(.075, .115, *sorted((s * .05, s * .105)), 48, .004)]
        m += [cyl(.0052, *sorted((s * .054, s * .0635)), 7, .0015).tf(Rz(k * TAU / n) @ T(r, 0, 0)) for r, n in ((.492, 120), (.532, 120)) for k in range(n)] + [cyl(.011, *sorted((s * .05, s * .078)), 6, .002).tf(Rz(k * TAU / 16) @ T(.133, 0, 0)) for k in range(16)]
        for i in range(5):
            R_ = Rz(i * TAU / 5); m += [box(.29, .007, .020, .0015).tf(R_ @ T(.317, y, s * .064)) for y in (-.017, .017)] + [box(.006, .034, .014, .001).tf(R_ @ T(x, 0, s * .062)) for x in np.arange(.19, .46, .03)] + [cyl(.0035, *sorted((s * .054, s * .064)), 6, .001).tf(R_ @ T(x, 0, 0)) for x in np.arange(.205, .46, .03)]
    m += [cyl(.062, -.16, .135, 40, .004)]
    for i in (0, 2, 4):      # cables hang in the other openings, never in the one it takes
        a0, a1 = (i + .22) * TAU / 5, (i + .80) * TAU / 5
        for k in range(3): p0, p1 = .465 * np.array([np.cos(a0 + k * .11), np.sin(a0 + k * .11)]), .465 * np.array([np.cos(a1 - k * .09), np.sin(a1 - k * .09)]); s = np.linspace(0, 1, 30)[:, None]; q = p0 * (1 - s) + p1 * s; g = np.array([-np.sin(.2), -np.cos(.2)]); q = q + g * (4 * s * (1 - s)) * (.035 + .02 * k); m.append(tube(np.concatenate([q, 0 * s + .03 - .03 * k], 1), .0016, 6))
    return join(*m)
def bank(lib, ms, static, dyn):
    q = country(); static = []; L = [("w_far", q["v"], q["i"], DUNE), ("w_sea", q["sv"], q["si"], OCEAN)]; D = dress(); L += [("w_grass", *D["grass"], SAIL), ("w_stones", *D["stones"], GRAIN), ("w_boulders", *D["boulders"], ROCK), ("w_stacks", *D["stacks"], BASALT)]
    for n, v, i, m in L: lib[n] = (len(ms), m); static.append(n); ms.append((v, i))
    lib["wheeldet"] = (len(ms), RUST); ms.append(bake(wheel_parts())); return lib, ms, static, dyn
