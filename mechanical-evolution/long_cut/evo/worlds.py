"""Five connected places. Each builder returns {name: (vertices, indices, material)} plus height functions."""
import numpy as np, numba as nb
from .mesh import *
from .mesh import _h1, _ss
from .parts import GRAIN, ROCK, DUNE, BEACH, OCEAN, BASALT, DROP, MOSS, SEABED, FOAM, BUBBLE, TSTEEL, PORC, TPORC


def _smooth(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def P3(x, y, z=0.): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return np.stack([x, y, np.full(x.shape, z)], -1)


def scatter(meshes, pos, scale, seed=0, squash=1., sink=.25, mat=None, up=None):
    """Merge many small stones into one static mesh; uv carries a per-stone random."""
    r = np.random.default_rng(seed); VS, IS = [], []; k = 0; ch = r.integers(0, len(meshes), len(pos)); q = r.normal(size=(len(pos), 4)); q /= np.linalg.norm(q, axis=1, keepdims=True); u = r.random(len(pos))
    if up is not None: h = r.uniform(0, np.pi, len(pos)); q = np.stack([np.cos(h), r.normal(size=len(pos)) * up, np.sin(h), r.normal(size=len(pos)) * up], 1); q /= np.linalg.norm(q, axis=1, keepdims=True); sink = .5     # things that grow keep their heads up
    a, b, c, d = q.T; R = np.stack([1 - 2 * (c * c + d * d), 2 * (b * c - a * d), 2 * (b * d + a * c), 2 * (b * c + a * d), 1 - 2 * (b * b + d * d), 2 * (c * d - a * b), 2 * (b * d - a * c), 2 * (c * d + a * b), 1 - 2 * (b * b + c * c)], -1).reshape(-1, 3, 3)
    for m, (v, i) in enumerate(meshes):
        w = np.flatnonzero(ch == m)
        if not len(w): continue
        p = np.einsum("nij,vj->nvi", R[w], v["p"]) * scale[w][:, None, None]; p[..., 1] *= squash; p += pos[w][:, None]; p[..., 1] += (scale[w] * squash * (1 - 2 * sink))[:, None]; n = np.einsum("nij,vj->nvi", R[w], v["n"]); n[..., 1] /= squash; n /= np.linalg.norm(n, axis=-1, keepdims=True)
        V = np.zeros(p.shape[0] * p.shape[1], VTX); V["p"] = p.reshape(-1, 3); V["n"] = n.reshape(-1, 3); V["uv"] = np.repeat(u[w], len(v)); V["edge"] = np.tile(v["edge"], len(w)); VS.append(V); IS.append((i[None] + (np.arange(len(w)) * len(v))[:, None]).ravel() + k); k += len(V)
    return np.concatenate(VS), np.concatenate(IS).astype("u4")


# ---------------------------------------------------------------------------------------------------------------- macro
KINDS = ("frac", "worn", "frac", "slab", "frac", "frac", "slab", "frac", "worn", "frac")
_st = {}
def stones(sub, base=0, kinds=KINDS):
    k = (sub, base, kinds)
    if k not in _st: _st[k] = [bake_relief(stone(sub, base + j, q)) for j, q in enumerate(kinds)]
    return _st[k]


def lod_scatter(pos, scale, eyes, seed, base=0, lo=1, hi=6, kinds=KINDS, squash=1., sink=.25, px=95.):
    """Stones subdivided by how large they ever appear: eyes are the camera positions of the shots."""
    pos, scale = np.asarray(pos, float), np.asarray(scale, float); d = np.min([np.linalg.norm(pos - e, axis=1) for e in np.asarray(eyes, float)], 0); sub = np.clip(np.ceil(np.log2(np.maximum(scale / np.maximum(d - scale, .3) * px, 1e-3))), lo, hi).astype(int)
    return merge([scatter(stones(int(k), base, kinds), pos[sub == k], scale[sub == k], seed + int(k), squash, sink) for k in np.unique(sub)])


def skirt(cx, cz, rad, n, lo, hi, g, spread=.35):
    """Debris that has come to rest around the foot of something."""
    a = g.uniform(0, TAU, n); r = rad * (1 + spread * np.minimum(np.abs(g.normal(size=n)), 2.2)); return cx + np.cos(a) * r, cz + np.sin(a) * r, lo + (hi - lo) * g.random(n) ** 3


GAP = 9.6
def gA(x, z): return .75 * fbm(P3(np.asarray(x) / 17., np.asarray(z) / 17., 3.3), 3) + .10 * fbm(P3(np.asarray(x) / 2.6, np.asarray(z) / 2.6, 1.), 3)
def edgeN(x): return -.6 + 1.0 * noise(P3(np.asarray(x) / 6., 0 * np.asarray(x), 2.)) + .35 * noise(P3(np.asarray(x) / 1.7, 0 * np.asarray(x), 4.))
def edgeF(x): return GAP + 1.0 * noise(P3(np.asarray(x) / 7., 0 * np.asarray(x), 7.)) + .35 * noise(P3(np.asarray(x) / 1.9, 0 * np.asarray(x), 9.))


def cliff(p, wall, sg):
    """Sedimentary face: beds of unequal hardness standing proud or eaten back, broken into blocks by vertical joints, spalled and cracked."""
    from scipy.ndimage import gaussian_filter
    x, y = p[..., 0], p[..., 1]; h = y + .06 * x + .55 * noise(P3(x / 9., y / 15., sg * 3.)) + .10 * fbm(p / [1.3, 2., 1.3], 2); q = h * .62 + .45 * noise(P3(h * .55, 0 * h, sg * 5.)); a, ga = strata(q, 1. + sg, .14); b, gb = strata(h * 2.9 + 1.1 * noise(P3(h * .9, 0 * h, 8.)), 4. + sg, .22); i = np.floor(q + .07)
    u = x * (.30 + .5 * _h1(i, 7.)) + 9 * _h1(i, 3.) + .35 * noise(P3(x / 1.1, y / .8, 2.)); c, gu = strata(u, 0., .16); bi = np.floor(u); bf = _ss(.84, 1., u - bi); blk = _h1(bi + i * 17., 2.) * (1 - bf) + _h1(bi + 1 + i * 17., 2.) * bf; gu = gu * (_h1(np.floor(u) + i * 5., 9.) > .25)
    d = .80 * fbm(p / [6.5, 5., 6.5], 3) + 1.15 * (a - .5) + .24 * (b - .5) + .45 * (blk - .5) * a - .30 * gu - .16 * ga - .06 * gb + .13 * fbm(p / [.9, .6, .9], 4) + .030 * fbm(p / [.34, .26, .34], 2)
    d = d * wall; r = d - gaussian_filter(d, 7); return d, np.clip(r * 3.2 - (.5 * gu + .55 * ga) * wall, -1, 1)


def macro():
    W = {}; r = np.random.default_rng(5); nx, ns = 2300, 1500
    # slabs: a profile that runs along the ground, rolls over the lip and falls down the wall
    q = np.linspace(-1, 1, nx); X = np.sign(q) * np.abs(q) ** 1.7 * 170
    for nm, sg, ed in (("near", 1, edgeN), ("far", -1, edgeF)):
        s = np.linspace(0, 1, ns); top = s < .62; a = np.where(top, np.maximum(1 - s / .62, 0) ** 2.6 * 190, 0); rr = .9; down = np.where(top, 0, np.maximum((s - .62) / .38, 0) ** 1.25 * 62); e = ed(X)[:, None]; XX = np.repeat(X[:, None], ns, 1); roll = np.clip(down / rr, 0, np.pi / 2); in_ = np.where(down > 0, rr * np.sin(np.minimum(roll, np.pi / 2)), 0); dy = np.where(roll < np.pi / 2, rr * (1 - np.cos(roll)), rr + (down - rr * np.pi / 2)); wall = np.clip(down / 1.6, 0, 1)
        Z = e - sg * (rr + a)[None] + sg * in_[None]; Y = gA(XX, Z) * (1 - .7 * wall[None]) - dy[None]; p = np.stack([XX, Y, Z], -1); d, rel = cliff(p, wall[None], sg); Z = Z + sg * d - sg * wall[None] * (down[None] * .10) * (.6 + noise(P3(XX / 11, Y / 14)) * .8)
        if sg > 0: W[nm] = (*bake_grid(XX, Y, Z, rel), ROCK)
        else: v, i = bake_grid(XX[:, ::-1], Y[:, ::-1], Z[:, ::-1], rel[:, ::-1]); W[nm] = (v, i, ROCK)
    eyes = np.array([(.7, 1.5, -8.9), (2.8, 1.3, -7.2), (-2.2, 2.4, -18.8), (-3.3, 7, -27.2), (3, 1.2, 6), (13.7, 1.3, 3.3), (-10.8, -3, 4.1), (11.4, 1.7, 29.8)])
    def spot(n, cx, cz, sd, lo, hi, seed, pw=3., keep=lambda x, z: True):
        q = np.random.default_rng(seed); x = cx + q.normal(size=n) * sd[0]; z = cz + q.normal(size=n) * sd[1]; ok = ((z < edgeN(x) - .5) | (z > edgeF(x) + .5)) & keep(x, z); x, z = x[ok], z[ok]; return x, z, lo + (hi - lo) * q.random(len(x)) ** pw
    def put(xzs, seed, **k): x, z, sc = xzs; return lod_scatter(np.stack([x, gA(x, z), z], 1), sc, eyes, seed, **k)
    path = lambda x, z: ((x < -4.2) | (x > 7.8) | (z > -.5) | (z < -19.5)) & ((np.hypot((x + 2) / 2.2, (z + 19) / 4.5) > 1))
    W["grains"] = (*put(spot(34000, 0, -14, (6, 6), .05, .20, 1), 1, hi=2), GRAIN); W["grains2"] = (*put(spot(26000, 0, -6, (22, 16), .06, .30, 2), 2, hi=2), GRAIN); W["grains3"] = (*put(spot(16000, 0, 22, (20, 10), .06, .34, 3), 3, hi=4), GRAIN)
    W["grit"] = (*put([np.concatenate(q) for q in zip(spot(30000, 0, -11, (6, 6), .016, .05, 11, 2.), spot(16000, 9, 25, (9, 7), .02, .06, 12, 2.), spot(9000, 8, -1.5, (7, 2.5), .016, .06, 13, 2.))], 14, hi=1), GRAIN)
    mid, far = spot(900, 0, -8, (34, 24), .35, 1.9, 4, 3.5, path), spot(800, 0, 60, (60, 40), .5, 4.5, 5, 3.); W["pebbles"] = (*put(mid, 4, base=40), GRAIN); W["pebfar"] = (*put(far, 5, base=40), GRAIN)
    B = np.array([(-26, -34, 8), (30, -25, 7), (-19, 30, 6.5), (24, 40, 10), (-60, 70, 24), (62, 96, 30), (-20, 150, 38), (100, 40, 26), (-110, 10, 30), (52, -80, 26), (-60, -100, 34), (13.5, 21, 3.4), (-11, 17, 2.6)], float)
    W["boulders"] = (*scatter(stones(7, 80, ("frac", "slab", "frac", "slab", "frac")), np.stack([B[:, 0], gA(B[:, 0], B[:, 1]) + B[:, 2] * .3, B[:, 1]], 1), B[:, 2], 9, 1.32, .5, up=.10), ROCK)
    # rubble and fines that have gathered at the foot of the larger stones
    g = np.random.default_rng(77); sk = [skirt(x, z, s_ * .95, 26, .03, .22 * s_ ** .5, g) for x, z, s_ in zip(*(q[np.hypot(mid[0] - 2, mid[1] + 6) < 34] for q in mid))] + [skirt(x, z, s_ * .85, 160, .08, .16 * s_, g, .22) for x, z, s_ in B]; x, z, s_ = (np.concatenate(q) for q in zip(*sk)); ok = ((z < edgeN(x) - .5) | (z > edgeF(x) + .5)) & (path(x, z) | (s_ < .12)); W["rubble"] = (*put((x[ok], z[ok], s_[ok]), 6, hi=4, base=40), GRAIN)
    # moss sporophytes: hair-thin stalks, tree-sized from down here. edge says which tissue (0-1 along a leaf, 2-3 capsule, 4-5 stalk), uv runs across it
    ms = []; C = np.array([(-7.5, -19), (8.5, -10), (-12, -4), (11, -21), (6.5, 16), (-8, 20), (-16, -26), (18, -14)], float)
    from scipy.interpolate import PchipInterpolator
    cy = np.linspace(0, 1, 34); prof = PchipInterpolator([0, .05, .16, .36, .52, .66, .705, .73, .80, .90, .97, 1.], [.05, .11, .185, .245, .235, .165, .150, .178, .135, .060, .022, .004])(cy); ca = np.arange(40) / 40 * TAU; r2 = np.random.default_rng(6)
    for cx, cz in C:
        for _ in range(9):
            x, z = cx + r.normal() * 1.5, cz + r.normal() * 1.5; h = r.uniform(5, 12.5); b = r.normal(size=2) * h * .13; t = np.linspace(0, 1, 90); wob = .05 * fbm(P3(t * 5, r2.uniform(0, 99)), 2) * t; pth = np.stack([x + b[0] * t ** 2.2 + wob, gA(x, z) - .3 + h * t, z + b[1] * t ** 2.2 - wob], 1); rad = np.interp(t, [0, .05, .94, 1], [.115, .082, .050, .085]) * (1 + .10 * noise(P3(t * 30, r2.uniform(0, 99)))); ta = np.arange(12) / 12 * TAU; tn = np.gradient(pth, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True); e1 = np.cross(tn, [0, 0, 1.]); e1 /= np.linalg.norm(e1, axis=1, keepdims=True); e2 = np.cross(tn, e1); tw = 1 + .10 * np.cos(ta[None] * 5 + t[:, None] * h * 1.6); ms.append(closed_grid(pth[:, None] + (rad[:, None] * tw)[..., None] * (np.cos(ta)[None, :, None] * e1[:, None] + np.sin(ta)[None, :, None] * e2[:, None]), 4 + t[:, None], 0)); _fix(ms, pth)
            M = look(pth[-1], pth[-1] - pth[-2] + [0, 0, 1e-3]) @ Rx(r.uniform(-.2, .7)) @ S(r.uniform(.9, 1.5)); sd = r2.uniform(0, 99); hood = cy > .72; dry = r2.uniform(0, 1); rr = prof[:, None] * (1 + np.where(hood, .05, .028)[:, None] * np.cos(ca[None] * 9 + cy[:, None] * 5) + .10 * noise(np.stack([np.cos(ca)[None] * 1.2 + 0 * cy[:, None], np.sin(ca)[None] * 1.2 + 0 * cy[:, None], cy[:, None] * 2.2 + 0 * ca[None] + sd], -1))); cc = .16 * dry * (cy ** 2)[:, None]; P = np.stack([rr * np.cos(ca), rr * np.sin(ca) + cc, -.2 + 1.5 * cy[:, None] + 0 * rr], -1); Q = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; ms.append(closed_grid(Q.reshape(P.shape), 2 + .999 * cy[:, None], dry)); _fix(ms, M[:3, 3] + np.outer(-.2 + 1.5 * cy, M[:3, 2]) + np.outer(cc[:, 0], M[:3, 1]))
        for k in range(72): # leafy base
            q = r if k < 46 else r2; a = q.uniform(0, TAU); L = q.uniform(.8, 2.1); x, z = cx + q.normal() * 1.3, cz + q.normal() * 1.3; q.uniform(0, .45); ms.append(blade(L, L * r2.uniform(.15, .24), r2).tf_(T(x, gA(x, z) - .1, z) @ Ry(a) @ Rx(-q.uniform(.5, 1.35))))
    W["moss"] = (*merge(ms), MOSS)
    # dew
    def drop(x, z, s, fl=.72): p, t = ico(4); p = p.copy(); p[:, 1] = np.where(p[:, 1] < -.45, -.45 + (p[:, 1] + .45) * .1, p[:, 1]); return Mesh(p * [s, s * fl, s] + [x, float(gA(x, z)) + s * fl * .40, z], t, 0, 0, 80)
    W["dew"] = (*bake(join(*[drop(*q) for q in ((-3.4, -12.6, .34), (3.6, -13.4, .30), (-2.6, -9.2, .5), (4.6, -9.4, .8), (-5.2, -15.0, .55), (3.2, -7.0, .28), (-4.4, -6.4, .42))])), DROP)
    return W


def _fix(ms, axis):
    """Point a lathe-like grid's normals and winding away from its axis."""
    v, i = ms[-1]; c = np.repeat(axis, len(v) // len(axis), 0)
    if np.mean(np.einsum("ij,ij->i", v["n"], v["p"] - c)) < 0: v["n"] *= -1; ms[-1] = (v, i.reshape(-1, 3)[:, ::-1].ravel())


class blade:
    """A single moss leaf: folded along the midrib, arched, with a wavy, nibbled margin."""
    def __init__(s, L, w, r):
        nu, nv = 13, 40; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij"); sd = r.uniform(0, 99); W_ = w * np.sin(np.pi * np.clip(v * .90 + .09, 0, 1)) ** .8 * (1 + .10 * noise(P3(v * 9, np.sign(u) * 3 + sd)) * np.abs(u)); arch = r.uniform(.05, .30); curl = r.uniform(-.25, .25)
        P = np.stack([u * W_ + curl * L * .3 * v ** 2, arch * L * np.sin(np.pi * v * .9) + .30 * W_ * np.abs(u) ** 1.3 + .10 * w * np.sin(v * 21 + sd) * np.abs(u) ** 2 - .16 * L * v ** 4, v * L], -1); s.v, s.i = bake_grid(P[..., 0], P[..., 1], P[..., 2], .999 * v, u * .5 + .5)
    def tf_(s, M): s.v["p"] = s.v["p"] @ M[:3, :3].T.astype("f4") + M[:3, 3].astype("f4"); s.v["n"] = s.v["n"] @ M[:3, :3].T.astype("f4"); return s.v, s.i


def leaf_(L, w):
    def f(u, v): return np.stack([(u - .5) * w * np.sin(np.pi * (v * .9 + .08)) * 2, .10 * L * np.sin(np.pi * v) - .15 * w * (1 - (2 * u - 1) ** 2), v * L], -1)
    return sheet(f, 5, 12, .02 * L)


# --------------------------------------------------------------------------------------------------------------- dunes
LAST = 262.
def hB(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); w = z + 20 * noise(P3(x / 95, z / 170, 5.)) + 5 * noise(P3(x / 33, z / 60, 8.)) + .22 * (np.sqrt(x * x + 260) - 16.1); u = (w / 64.) % 1.; up = np.clip(u / .74, 0, 1); a = np.where(u < .74, up ** 1.55, np.clip(1 - (u - .74) / .26, 0, 1) ** 1.12); a = a - .05 * np.exp(-((u - .74) / .035) ** 2); amp = 10.5 * (.75 + .55 * noise(P3(x / 120, z / 150, 1.)))
    h = a * amp + 3.5 * fbm(P3(x / 170, z / 170, 2.), 2); end = _smooth(LAST + 4, LAST + 70, z + .10 * (np.sqrt(x * x + 260) - 16.1)); return h * (1 - end) - 22 * end


def _lee(x, z):
    """Where along its dune a point of hB lies: 0..1, brink at .74."""
    w = z + 20 * noise(P3(x / 95, z / 170, 5.)) + 5 * noise(P3(x / 33, z / 60, 8.)) + .22 * (np.sqrt(x * x + 260) - 16.1); return (w / 64.) % 1.


def _track():
    """Everything the story stands on, from the same rules act 2 uses: the creature's line, the cameras, the relic footings (x, z, size)."""
    def crest(z0): z = np.arange(z0, z0 + 75, .25); return float(z[np.argmax(hB(0 * z, z))])
    c1 = crest(20.); c2 = crest(c1 + 20); c3 = crest(c2 + 20); c4 = crest(c3 + 20); ride = lambda t: ((lambda z: (6 * np.sin(z * .035), z))(c2 - 40 + (t - 21.95) * 52)); L = []
    L += [(0., z) for z in np.arange(c1 - 16, c1 + 2, .5)] + [(3.4 + q * .2, z) for q in (-2, 2) for z in np.arange(c1 - 1, c1 + 20, .5)] + [ride(t) for t in np.arange(21.9, 23.45, .02)] + [(0., z) for z in np.arange(c4 - 18, c4 + 3, .5)]
    z = c1 - 13; E = [(15 - k, z + 21 - 4 * k + 7 * k * .3) for k in np.linspace(0, 2, 9)] + [(14, z + 17), (13, z + 15)] + [(3.4 - 7.2 + k, c1 + 2.6 + 6.4 + 2 * k) for k in np.linspace(0, 1, 5)] + [(-6.1, c1 + 20.1), (-4.5, c1 + 15)] + [(ride(t)[0] - 9.5, ride(t)[1] + np.interp(t, [21.95, 23.3], [9.5, 5.5])) for t in np.arange(21.95, 23.32, .05)] + [(7.5, c4 - 10), (8.5, c4 - 7)]
    p = ride(22.75); x, q = 3.4, c1 + 2.6; R_ = [(-92, z - 150, 58), (-26, z - 235, 62), (-190, z - 215, 70), (p[0] + 190, p[1] - 20, 56), (p[0] + 100, p[1] - 62, 30), (-72, c4 + 300, 132), (95, c4 + 390, 90), (x + 62, q - 64, 40), (x + 112, q - 58, 46)] + [(-34 + i * 11.5, z - 118 - i * 3, 30 * np.sin(np.pi * (i + 1.6) / 10.5)) for i in range(8)] + [(x + 18 + i * 9, q - 58 + i * 2, 17 + 5 * np.sin(i * .7)) for i in range(6)]
    return np.array(L), np.array(E), np.array(R_, float), (c1, c2, c3, c4)


def _near(P, x, z):
    from scipy.spatial import cKDTree
    return cKDTree(P).query(np.stack([np.ravel(x), np.ravel(z)], 1))[0].reshape(np.shape(x))


def _ridge(u, L, lee): u = (u / L) % 1.; k = lee / L; return np.where(u < 1 - k, np.clip(u / (1 - k), 0, 1) ** 1.45, np.clip((1 - u) / k, 0, 1) ** 1.06)


BANK = (16.0, 13.4, 15.2, 12.2, 13.6, 11.6, 8.6)


def rib_feet(R_, c1):
    """Where the legs of the rib cages cut the surface: (x, z, size, leg radius)."""
    from .colossus import build_colossus_parts
    p = build_colossus_parts()["crib"][0].p; out = []
    for k, (x, z, r) in enumerate(R_[9:]): yaw, lift = (1.35, .45) if k < 8 else (1.1, .40); q = p[np.abs(p[:, 1] + lift) < .06]; lx, lw = q[:, 0].mean(), np.ptp(q[:, 0]) / 2; out += [(x + s_ * r * lx * np.cos(yaw), z - s_ * r * lx * np.sin(yaw), r, r * lw) for s_ in (-1, 1)]
    return out


def sun_shadow(H, dx, dz, sun, reach=4.):
    """How deep each point of a height field lies in shade, for a sun direction: 0 lit .. 1 shaded."""
    from scipy.ndimage import shift
    s_ = np.array(sun, float); hz = np.hypot(s_[0], s_[2]); ux, uz, tn = s_[0] / hz, s_[2] / hz, s_[1] / hz; out = np.zeros_like(H)
    for d in np.concatenate([np.arange(.08, .8, .08), np.arange(.8, reach, .22)]): out = np.maximum(out, shift(H, (-ux * d / dx, -uz * d / dz), order=1, mode="nearest") - H - d * tn)
    return _ss(0, .035, out)


def dune_forms(x, z, tr):
    """What the wind has built away from the path: tall sharp-crested dunes, drifts and scour round the wrecks. Zero on the path, under the cameras and at every footing."""
    L, E, R_, (c1, _, _, c4) = tr; d = _near(np.concatenate([L, E]), x, z); free = _ss(17, 62, d)
    a = z * .94 + x * .34 + 34 * noise(P3(x / 120, z / 210, 11.)) + 9 * noise(P3(x / 41, z / 70, 12.)); b = z * .55 - x * .84 + 26 * noise(P3(x / 140, z / 120, 14.)); q1 = _ridge(a, 104., 25.) * (.55 + .75 * _ss(-.3, .35, noise(P3(x / 160, z / 130, 15.)))); q2 = _ridge(b, 150., 27.) * .8 * _ss(-.15, .3, noise(P3(x / 130, z / 160, 16.))); tall = np.maximum(q1, q2) + .18 * np.minimum(q1, q2)
    sight = 1 - (1 - _ss(48, 95, np.abs(x + .22 * (c1 - z)))) * _ss(c1 + 10, c1 - 20, z) * _ss(c1 - 290, c1 - 190, z) * .74     # a lower gallery keeps the wrecks in view of the first shot
    D = 17 * tall * sight; foot = np.ones_like(D); dr = 0 * D; base = np.ones_like(D)
    for rx, rz, r in R_:
        dx, dz = x - rx, z - rz; m = (np.abs(dx) < r * 2.4) & (np.abs(dz) < r * 2.4)
        if not m.any(): continue
        t = (dx[m] * .80 + dz[m] * .60) / r; n = (-dx[m] * .60 + dz[m] * .80) / r; q = np.hypot(t, n); foot[m] = np.minimum(foot[m], _ss(.10, .75, q)); core = _ss(.03, .16, q); base[m] = np.minimum(base[m], core)
        dr[m] += r * core * (.115 * np.exp(-((n / .20) ** 2)) * _ss(-.02, .22, t) * _ss(1.5, .25, t) + .055 * np.exp(-((np.abs(n) - .30) / .13) ** 2 - (t / .42) ** 2) - .050 * np.exp(-((t + .17) / .10) ** 2 - (n / .30) ** 2))
    for cx, cz, r, wd in rib_feet(R_, c1):
        dx, dz = x - cx, z - cz; m = (np.abs(dx) < r * 1.3) & (np.abs(dz) < r * 1.3)
        if not m.any(): continue
        t, n = dx[m] * .80 + dz[m] * .60, -dx[m] * .60 + dz[m] * .80; lump = 1 + .35 * noise(P3(x[m] / (r * .07), z[m] / (r * .07), 43.)); a_ = wd * 1.9; tail = np.where(t > 0, np.exp(-(t / (r * .42)) ** 2), np.exp(-(t / (a_ * .8)) ** 2)); wn_ = a_ * (1 - .55 * _ss(0, r * .8, t)); hill = 1.15 * wd * tail * np.exp(-np.abs(n / wn_) ** 1.6) * lump - .30 * wd * np.exp(-((t + a_ * 1.7) / (a_ * .6)) ** 2 - (n / (a_ * 1.5)) ** 2); dr[m] = np.where(hill > 0, np.maximum(dr[m], hill), dr[m] + hill)
    # the front row stands behind a crest: a dune banked up its legs, so the drifts are seen where the ribs leave the sand
    bank = 0 * D
    for (cx, cz, r, wd), H in zip(rib_feet(R_, c1)[:14:2], BANK):
        k_ = .16 * H; dx, dz = x - cx + .83 * k_, z - cz - .56 * k_; m = (np.abs(dx) < 5 * H) & (np.abs(dz) < 5 * H)
        if not m.any(): continue
        wob = noise(P3(x[m] / 7.3, z[m] / 6.1, 45.)); big = noise(P3(x[m] / 23., z[m] / 17., 46.)); a, b = dx[m] + 2.6 * big * 3, dz[m] + 5 * noise(P3(x[m] / 21., z[m] / 26., 49.)); t, n = a * .93 + b * .37, -a * .37 + b * .93       # short and steep upwind, long and falling away downwind
        up = np.exp(-(t / (.80 * H)) ** 2); down = np.exp(-(np.maximum(t, 0) / (2.3 * H)) ** 1.5); hill = H * np.where(t > 0, down, up) * np.exp(-np.abs(n / ((1.05 + .30 * big) * H)) ** 1.8) * (1 + .20 * big + .05 * wob)
        bank[m] = (bank[m] ** 5 + np.maximum(hill, 0) ** 5) ** .2      # neighbours run into one another
    for (cx, cz, r, wd), H, g_ in zip(rib_feet(R_, c1)[:14:2], BANK, (1.5, .8, 1.35, .6, 1.2, .75, 1.3)):     # and on it each leg's own drift: steep to the wind, a long tail behind, no two alike
        dx, dz = x - cx + .13 * H, z - cz - .09 * H; m = (np.abs(dx) < 30) & (np.abs(dz) < 30)
        if not m.any(): continue
        a, b = dx[m], dz[m] + 1.6 * noise(P3(x[m] / 8., z[m] / 9., 50.)); t, n = a * .93 + b * .37 + .8 * wd, -a * .37 + b * .93; wid = wd * (1.9 + .10 * np.maximum(t, 0)); bank[m] += 1.75 * wd * g_ * np.where(t > 0, np.exp(-(np.maximum(t, 0) / (wd * 4.6 * (.7 + .4 * g_))) ** 1.35), np.exp(-(t / (wd * 1.25)) ** 2)) * np.exp(-np.abs(n / wid) ** 1.8) * (1 + .5 * noise(P3(x[m] / 6., z[m] / 5., 51.)))
    dr = np.maximum(dr, bank)
    brink = _ss(3.6, 10, _near(L, x, z)) * _ss(2.6, 8, _near(E, x, z)) * np.exp(-((z - c4 - 1.5 - 3 * noise(P3(x / 9, 0 * x, 41.))) / 6.5) ** 2) * (.50 + 1.5 * noise(P3(x / 6.3 + 1.7, 0 * x, 40.)) + .040 * np.minimum(np.abs(x - 3), 40))
    end = _ss(LAST + 60, LAST - 20, z); D = (D * foot + dr * base) * free * end + brink
    fx, fz, fr = R_[4]; keep = np.ones_like(D); wob = 9 * noise(P3(x / 37, z / 33, 48.)); D = D + 0.      # the flower stays in full view of the ride: the tall dunes sink away before its hub
    for ex, ez in ((-7., 84.), (-8.5, 94.2), (-11., 106.), (-13.5, 118.4)):
        ux, uz = fx - ex, fz - ez; far = np.hypot(ux, uz); ux, uz = ux / far, uz / far; s_ = (x - ex) * ux + (z - ez) * uz; n = np.abs(-(x - ex) * uz + (z - ez) * ux); keep = np.minimum(keep, 1 - (1 - _ss(0, 34, n + wob - .98 * fr * np.clip(s_ / far, 0, 1))) * _ss(-5, 15, s_) * _ss(far + 25, far - 15, s_))
    D = np.where(D > 0, D * keep, D)
    return D, free


def ripples(x, z, u):
    """Wind ripples as a complex wave: two trains of different pitch and bearing beat against each other, so crests fork, end and thin out by themselves. Returns relief 0..1 and strength."""
    w = 2.6 * noise(P3(x / 13, z / 11, 21.)) + .6 * noise(P3(x / 4.6, z / 4.1, 22.)) + .13 * noise(P3(x / 1.6, z / 1.4, 28.)); f1 = 5.3 * z + 1.25 * x + 2.1 * w; f2 = 6.9 * z - .55 * x + 2.6 * w + 1.7; m = _ss(-.20, .20, noise(P3(x / 6.5, z / 5.2, 23.))); c = (1 - m) * np.cos(f1) + m * np.cos(f2); s_ = (1 - m) * np.sin(f1) + m * np.sin(f2)
    A = np.hypot(c, s_); t = (np.arctan2(s_, c) / TAU) % 1.; pr = np.where(t < .70, _ss(-.12, 1.04, t / .70) , _ss(1.0, 0., (t - .70) / .30)); st = A * (.52 + .85 * _ss(-.28, .32, noise(P3(x / 9.5, z / 8.2, 24.)))) * (1 - _ss(.60, .725, u) * _ss(1., .94, u)); return pr, st


def dunes():
    from scipy.ndimage import gaussian_filter
    W = {}; tr = _track(); L, E, R_, (c1, c2, c3, c4) = tr
    # ---- the country
    q = np.linspace(-1, 1, 1450); X = (.35 * q + .65 * np.sign(q) * np.abs(q) ** 2.4) * 620; Z = np.linspace(-330, 470, 2050); XX, ZZ = np.meshgrid(X, Z, indexing="ij"); F_, _ = dune_forms(XX, ZZ, tr); u = _lee(XX, ZZ); Y = hB(XX, ZZ) + F_
    x0, x1, z0, z1 = -26., 30., c1 - 48, c4 + 16; ins = _ss(0, 1.6, np.minimum(np.minimum(XX - x0, x1 - XX), np.minimum(ZZ - z0, z1 - ZZ))); pan = _ss(.10, .34, noise(P3(XX / 24, ZZ / 19, 25.)) + .30 * _ss(.25, .02, u)) * _ss(5, 0, F_) * _ss(.80, .70, u); v, i = bake_grid(XX, Y - .55 * ins, ZZ, 0 * XX, pan * .98); i = i.reshape(-1, 3); hid = ins.ravel() >= 1; W["dune"] = (v, i[~hid[i].all(1)].ravel(), DUNE)     # nothing is kept under the fine strip
    # ---- the strip the story crosses, fine enough for the sun to find every ripple
    x = np.arange(x0, x1, .078); z = np.arange(z0, z1, .074); XX, ZZ = np.meshgrid(x, z, indexing="ij"); h = hB(XX, ZZ); u = _lee(XX, ZZ); rim = _ss(0, 1.8, np.minimum(np.minimum(XX - x0, x1 - XX), np.minimum(ZZ - z0, z1 - ZZ))); F_, _ = dune_forms(XX, ZZ, tr)
    pr, st = ripples(XX, ZZ, u); pan = _ss(.10, .34, noise(P3(XX / 24, ZZ / 19, 25.)) + .30 * _ss(.25, .02, u) + .10 * fbm(P3(XX / 2.6, ZZ / 2.2, 26.), 3)) * _ss(9, 24, np.abs(ZZ - c4 + 6)) * _ss(.80, .70, u); st = st * (1 - .88 * pan); big = _ss(.02, .10, pan) * _ss(.75, .30, pan); mg = 2.05 * ZZ + .5 * XX + 5 * noise(P3(XX / 12, ZZ / 10, 27.)); mr = (.5 + .5 * np.sin(mg + .7 * np.sin(mg))) * big
    lee = _ss(.735, .77, u) * _ss(1., .93, u); to = noise(P3(XX / 2.7 + .5 * noise(P3(XX / 5, ZZ / 5, 3.)), ZZ / 17, 29.)); fr = _ss(.0, .30, to) * _ss(.76, .80, u) * (1 - _ss(-.03, .03, (u - .80) - .15 * noise(P3(XX / 3.1, 0 * XX, 30.)) - .07)); ton = lee * (.30 * fr - .10 * np.clip(-to, 0, 1))
    hum = .16 * fbm(P3(XX / 7.5, ZZ / 5.5, 31.), 3); R = .150 * pr * st + .24 * mr + ton + hum - .05 * pan; dc = _near(L, XX, ZZ); de = _near(E, XX, ZZ)
    g = np.random.default_rng(57); n = 9000; sx, sz = g.uniform(x0 + 2, x1 - 2, n), g.uniform(z0 + 2, z1 - 3, n); ix, iz = ((sx - x0) / .078).astype(int), ((sz - z0) / .074).astype(int); k = (pan[ix, iz] + .22 * g.random(n) > .16) & (dc[ix, iz] > 5.2) & (de[ix, iz] > 2.8); sx, sz, ix, iz = sx[k], sz[k], ix[k], iz[k]; sr = .07 + .24 * g.random(len(sx)) ** 5
    for a_, b_, i_, j_, r_ in zip(sx, sz, ix, iz, sr): # scour in front, a collar at the sides, a tapering tail behind
        w_ = int(9 * r_ / .074) + 2; q = (slice(max(i_ - w_, 0), i_ + w_), slice(max(j_ - w_, 0), j_ + w_)); t = ((XX[q] - a_) * .80 + (ZZ[q] - b_) * .60) / r_; n_ = (-(XX[q] - a_) * .60 + (ZZ[q] - b_) * .80) / r_; T_ = np.where(t > 0, np.exp(-(t / 4.2) ** 2), np.exp(-(t / .8) ** 2)) * np.exp(-(n_ / (1.05 - .11 * np.clip(t, 0, 7))) ** 2); S_ = np.exp(-((np.hypot(t + .3, n_) - 1.5) / .5) ** 2) * _ss(1.2, -.6, t); R[q] += r_ * (.62 * T_ - .30 * S_); pr[q] = np.maximum(pr[q], .45 + .2 * T_)
    foot = _ss(3.1, 6.2, dc) * (.55 + .45 * _ss(1.2, 4., de)); full = h + F_ + R * rim; P = h + F_ + (R - .055 * st - .06) * rim * foot
    # the ground a foot stands on stays level, so its ripples keep their shade as a baked mask; each stretch has the sun of its shot
    zone = _ss(80, 86, ZZ), _ss(180, 188, ZZ); sh = [sun_shadow(full, .078, .074, d) for d in ((-.75, .285, .42), (.55, .26, .66), (-.34, .20, .85))]; sh = (sh[0] * (1 - zone[0]) + sh[1] * zone[0]) * (1 - zone[1]) + sh[2] * zone[1]; sh = sh * (1 - foot) * .9
    v, i = bake_grid(XX, P, ZZ, np.clip((pr - .45) * 1.8 * st + mr * .9, -1, 1) * (1 - sh) - 2 * sh, 2 + .98 * pan); v["n"] = bake_grid(XX, full, ZZ)[0]["n"]; W["strip"] = (v, i, DUNE)
    # ---- what lies on it: lag gravel on the pans, stones with sand banked behind them, ledges of bedrock, and iron the wind has carried off the wrecks
    g = np.random.default_rng(51); from scipy.interpolate import RegularGridInterpolator; top = RegularGridInterpolator((x, z), P, bounds_error=False, fill_value=None); pf = RegularGridInterpolator((x, z), pan, bounds_error=False, fill_value=0.); eyes = np.stack([E[:, 0], hB(E[:, 0], E[:, 1]) + 1.7, E[:, 1]], 1)
    def lay(n, need, lo, hi, pw, clear): gx, gz = g.uniform(x0 + 1, x1 - 1, n), g.uniform(z0 + 1, z1 - 2, n); k = (pf((gx, gz)) + .35 * g.random(n) > need) & (_near(L, gx, gz) > clear) & (_near(E, gx, gz) > clear * .55); gx, gz = gx[k], gz[k]; return np.stack([gx, top((gx, gz)), gz], 1), lo + (hi - lo) * g.random(len(gx)) ** pw
    a_, sa = lay(60000, .62, .014, .10, 4, 2.9); b_, sb = np.stack([sx, top((sx, sz)) - .10 * sr, sz], 1), sr; c_, sc = lay(16000, .05, .010, .045, 3, 2.6); W["lag"] = (*lod_scatter(np.concatenate([a_, b_, c_]), np.concatenate([sa, sb, sc]), eyes, 52, base=20, lo=0, hi=4, px=60., sink=.38), GRAIN)
    # loose grains, real ones, wherever a lens comes close enough to count them
    P_, S_ = [], []
    for tr_, n, far in (([(-3.8, 64.5), (-3.3, 64.7), (-2.8, 65.5), (-3.6, 68), (-4.4, 71.2)], 260000, 11.), ([(14.9, 64.5), (14.4, 66.1), (13.4, 66.6)], 40000, 9.), ([(7.5, 227), (7.9, 228.2), (8.4, 230)], 20000, 9.)):
        c = np.array(tr_)[g.integers(0, len(tr_), n)]; q = .9 + (far - .9) * g.random(n) ** .72; a = g.uniform(0, TAU, n); gx, gz = c[:, 0] + np.cos(a) * q, c[:, 1] + np.sin(a) * q; k = (gx > x0 + 1) & (gx < x1 - 1) & (gz > z0 + 1) & (gz < z1 - 1); gx, gz, q = gx[k], gz[k], q[k]; i_, j_ = ((gx - x0) / .078).astype(int), ((gz - z0) / .074).astype(int); coarse = np.clip((pr - .45) * 1.8 * st, -1, 1)[i_, j_]; k = g.random(len(gx)) < .42 + .40 * coarse + .55 * _ss(.02, .32, noise(P3(gx / .9, gz / .7, 44.))); k &= g.random(len(gx)) < _ss(far, far * .45, q + 1.6 * noise(P3(gx / 1.7, gz / 1.7, 47.))) ** 1.5; gx, gz, q, coarse = gx[k], gz[k], q[k], coarse[k]
        sc = np.clip((.0026 + .00062 * q) * np.exp(g.normal(size=len(gx)) * .42) * (1 + .35 * coarse), .0022, .015); P_.append(np.stack([gx, top((gx, gz)) + .12 * sc, gz], 1)); S_.append(sc)
    P_, S_ = np.concatenate(P_), np.concatenate(S_); bv, bt = ico(0); n = len(P_); K = 24; sh_ = np.array([bv * (1 + .30 * g.normal(size=(12, 1))) * g.uniform(.72, 1.25, 3) for _ in range(K)]); nn = sh_ / np.linalg.norm(sh_, axis=2, keepdims=True); c = g.integers(0, K, n); yaw = g.uniform(0, TAU, n); cs, sn = np.cos(yaw), np.sin(yaw)
    def turn(a): return np.stack([a[..., 0] * cs[:, None] + a[..., 2] * sn[:, None], a[..., 1], -a[..., 0] * sn[:, None] + a[..., 2] * cs[:, None]], -1)
    v = np.zeros(n * 12, VTX); v["p"] = (turn(sh_[c]) * S_[:, None, None] + P_[:, None]).reshape(-1, 3); v["n"] = turn(nn[c]).reshape(-1, 3); v["uv"] = np.repeat(4 + .98 * g.random(n), 12); W["grains"] = (v, (bt.ravel()[None] + 12 * np.arange(n)[:, None]).ravel().astype("u4"), DUNE)
    n = 420; gx, gz = g.uniform(-150, 150, n), g.uniform(c1 - 190, c4 + 8, n); d = np.minimum(_near(L, gx, gz), _near(E, gx, gz)); k = (d > 13) & (gz < c4 - 30) & (noise(P3(gx / 34, gz / 30, 33.)) > .12); gx, gz, d = gx[k], gz[k], d[k]; sz = (.35 + 3.4 * g.random(len(gx)) ** 2.5) * _ss(8, 40, d); W["ledges"] = (*lod_scatter(np.stack([gx, hB(gx, gz) + dune_forms(gx, gz, tr)[0] - .15 * sz, gz], 1), sz, eyes, 53, base=80, lo=2, hi=6, kinds=("slab", "slab", "frac", "slab"), squash=.62, sink=.5), ROCK)
    fl = []
    for k in range(5): t = np.linspace(0, TAU, 10)[:-1]; rr = 1 + .45 * noise(P3(np.cos(t) * 1.3, np.sin(t) * 1.3, k * 7.)); m = extrude(np.stack([np.cos(t) * rr, np.sin(t) * rr * .6], 1), -.03, .03, .012).tf(Rx(-np.pi / 2)); m.p[:, 1] += .16 * m.p[:, 0] ** 2 + .05 * noise(m.p * 2.); fl.append(bake(m))
    fx, fz, fs = [], [], []
    for rx, rz, r in R_: k = 60; e = np.abs(g.normal(size=k)) * r * .75; an = .64 + g.normal(size=k) * .8; fx.append(rx + np.cos(an) * e); fz.append(rz + np.sin(an) * e); fs.append(.10 + .035 * r * g.random(k) ** 4)
    k = 260; fx.append(g.uniform(x0 + 1, x1 - 1, k)); fz.append(g.uniform(z0 + 1, z1 - 2, k)); fs.append(.03 + .16 * g.random(k) ** 4); fx, fz, fs = map(np.concatenate, (fx, fz, fs)); k = np.minimum(_near(L, fx, fz), _near(E, fx, fz)) > 4.5; fx, fz, fs = fx[k], fz[k], fs[k]; inn = (fx > x0 + 2) & (fx < x1 - 2) & (fz > z0 + 2) & (fz < z1 - 2); fy = np.where(inn, top((fx, fz)), hB(fx, fz) + dune_forms(fx, fz, tr)[0]); W["flakes"] = (*scatter(fl, np.stack([fx, fy + .02 * fs, fz], 1), fs, 54, up=.28), 28)
    x = np.linspace(-2600, 2600, 80); W["sea"] = (*bake_grid(*[a for a in (np.meshgrid(x, x + 2600, indexing="ij")[0], np.full((80, 80), -9.), np.meshgrid(x, x + 2600, indexing="ij")[1])]), OCEAN)
    # one body per material: rays no longer cross several overlapping ones
    one = {}
    for v, i, m_ in W.values(): one.setdefault(m_, []).append((v, np.asarray(i).ravel()))
    return {("dune" if m_ == DUNE else "m%d" % m_): (*merge(q), m_) for m_, q in one.items()}


# ----------------------------------------------------------------------------------------------------------- underwater
SEA_D = 62.
def hC(x, z): x, z = np.asarray(x, float), np.asarray(z, float); return -SEA_D + 7 * fbm(P3(x / 55, z / 55, 4.), 4) + 1.0 * fbm(P3(x / 9, z / 9, 6.), 3) + .0022 * x * x


def columns(cx, cz, n, R, H, r0, base, seed, tall=1.8, lod=1.):
    """Basalt colony: a lattice of cooling columns whose heights fall away from the centre. Returns baked geometry."""
    rg = np.random.default_rng(seed); ms = []; k = int(R / r0) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            x = r0 * 1.74 * (i + .5 * (j % 2)); z = r0 * 1.51 * j; d = np.hypot(x, z) / R
            if d > 1 + rg.normal() * .15: continue
            h = H * (max(0, 1 - d ** tall) * .85 + .15) * rg.uniform(.72, 1.1); by = base(cx + x, cz + z) if callable(base) else base; sd = int(rg.integers(1 << 30)); v, q = prism(r0 * 1.0, h + 4, sd, lod); M = T(cx + x, by - 4, cz + z) @ Rx(rg.normal() * .012) @ Rz(rg.normal() * .012); v["p"] = v["p"] @ M[:3, :3].T.astype("f4") + M[:3, 3].astype("f4"); v["n"] = v["n"] @ M[:3, :3].T.astype("f4"); ms.append((v, q))
    return merge(ms)


def talus(colonies, ground, seed, dens=1., up=.55):
    """What has fallen off the colonies: drums of broken column and angular blocks, large ones close in, fines further out."""
    g = np.random.default_rng(seed); drums = []
    for k in range(6): v, i = prism(.62, g.uniform(.8, 1.7), 900 + k, 1., 1.); v["p"][:, 1] -= .6; drums.append((v, i))
    big = drums + stones(4, 60, ("crag", "frac", "slab", "crag")); P, S_ = [], []
    for cx, cz, R, H, r0 in colonies:
        for n, lo, hi, sp in ((int(46 * dens), r0 * .30, r0 * 1.15, .10), (int(200 * dens), r0 * .05, r0 * .42, .24)): x, z, sc = skirt(cx, cz, R * .98, n, lo, hi, g, sp); P.append(np.stack([x, ground(x, z), z], 1)); S_.append(sc)
    P, S_ = np.concatenate(P), np.concatenate(S_); b = S_ > np.quantile(S_, .72); return merge([scatter(big, P[b], S_[b], seed, 1., .30), scatter(stones(2, 60), P[~b], S_[~b], seed + 1, 1., .30)])


def giant_ribs(z0, n, step, R, base, seed=2, bury=.18):
    """The remains of something that did not adapt."""
    rg = np.random.default_rng(seed); ms = []
    for i in range(n):
        s = np.sin(np.pi * (i + .8) / (n + .6)) ** .6 * R; z = z0 + i * step
        for sd in (-1, 1):
            if rg.random() < .10: continue
            e = rg.uniform(2.4, 2.9) if rg.random() < .72 else rg.uniform(1.1, 1.9); a = np.linspace(.04, e, 300); p = np.stack([sd * np.sin(a) * s * .92, np.cos(a) * s * 1.05 + s * (1 - bury), a * 0 + z + .22 * s * np.sin(a) ** 2 + rg.normal() * .6], 1); rad = np.interp(a, [.04, .25, 1.4, e - .1, e], [.070, .046, .040, .022, .008]) * R; m = tube(p, rad, 56); c = np.repeat(p, 56, 0); c = np.concatenate([c, p[:1], p[-1:]]); dv = m.p - c; q = m.p / (R * .10) + i * 3.1 + sd; f1 = fbm(q, 3); f2 = fbm(q * 5.1, 3); gr = np.exp(-(noise(q * 1.7 + 5) / .07) ** 2) * (f1 > -.2); po = np.clip(noise(q * 4.3 + 9) - .22, 0, 1); m.p = c + dv * (1 + .38 * f1 + .10 * f2 - .16 * gr - .42 * po)[:, None] * [1, 1, 1.55]; m.uv = np.clip(1.1 * f2 - gr * .8 - po * 2.4, -1, 1); m.ang = 180; ms.append(m)
        v = ico(6); q = v[0] * [.085, .07, .15]; q = q * (1 + .5 * fbm(v[0] * 1.6 + i, 6) - .10 * np.exp(-(noise(v[0] * 3 + i) / .06) ** 2))[:, None]; sp = np.linspace(0, 1, 24); spine_ = tube(np.stack([0 * sp, .05 + .34 * sp, -.16 * sp ** 1.6], 1), np.interp(sp, [0, .15, .8, 1], [.07, .040, .030, .010]), 16); spine_.p *= [.7, 1, 1.9]; spine_.p += .012 * fbm(spine_.p * 14 + i, 3)[:, None]; ms.append(join(Mesh(q, v[1], 0, np.clip(fbm(v[0] * 6 + i, 3) * 1.4, -1, 1), 180), spine_).tf(T(0, s * 1.05 + s * (1 - bury), z) @ S(R)))
    return join(*ms).warp(lambda p: p + [0, base, 0])


def sea():
    W = {}; q = np.linspace(-1, 1, 1100); X = np.sign(q) * np.abs(q) ** 1.6 * 330; Z = np.linspace(-120, 420, 1300); XX, ZZ = np.meshgrid(X, Z, indexing="ij"); W["bed"] = (*bake_grid(XX, hC(XX, ZZ), ZZ), SEABED); rb = giant_ribs(66, 13, 13.5, 27., float(hC(0, 130)) - 1.); W["ribs"] = (*bake_relief(rb), BASALT)
    CL = [(-34, 22, 11, 50, 2.3), (33, 36, 13, 58, 2.5), (-58, 74, 16, 64, 2.7), (60, 104, 17, 60, 2.8), (-46, 158, 15, 52, 2.5), (48, 196, 15, 56, 2.6), (-24, 262, 14, 42, 2.4), (86, 30, 18, 66, 3.)]; W["cols"] = (*merge([columns(cx, cz, 0, R, H, r0, lambda x, z: float(hC(x, z)), s) for s, (cx, cz, R, H, r0) in enumerate(CL)]), BASALT); W["talus"] = (*talus(CL, hC, 21), BASALT)
    r = np.random.default_rng(8); W["ocean"] = _ocean_dummy(); n = 170; x, z = r.normal(size=n) * 70, r.uniform(-60, 330, n); W["rocks"] = (*lod_scatter(np.stack([x, hC(x, z), z], 1), .6 + 5 * r.random(n) ** 3, [(3.8, -53, 90), (3, -53, 97), (0, -50, 60)], 5, base=80, lo=3, kinds=("crag", "slab", "crag", "frac", "crag")), SEABED)
    # gravel and shell drifts, then the garden: everything that grows stands on the bed, low in the swimming lane and taller towards the walls
    g = np.random.default_rng(31); n = 15000; gx, gz = g.normal(size=n) * 34, g.uniform(-30, 260, n); ok = noise(P3(gx / 11, gz / 11, 3.)) > -.02; gx, gz = gx[ok], gz[ok]; W["gravel"] = (*scatter(stones(2, 20), np.stack([gx, hC(gx, gz), gz], 1), .05 + .5 * g.random(len(gx)) ** 4, 7), SEABED)
    n = 1100; gx, gz = g.normal(size=n) * 40, g.uniform(-20, 270, n); ok = (noise(P3(gx / 14, gz / 14, 9.)) > .02) | (np.abs(gx) > 26); gx, gz = gx[ok], gz[ok]; wide = np.clip((np.abs(gx) - 7) / 16, 0, 1); W["garden"] = (*scatter(corals(), np.stack([gx, hC(gx, gz) - .05, gz], 1), (.45 + 1.0 * g.random(len(gx)) ** 2) * (1 + 1.5 * wide), 17, up=.10), SEABED); return W


def _tagged(m, kind, tip): v, i = bake(m); v["edge"] = kind + .999 * np.clip(tip(v["p"]), 0, 1); return v, i


def corals():
    """Seven growth forms, unit sized, rooted at y = 0. edge = 2 + form/8 .. height along it, so the material can pale the growing tips."""
    g = np.random.default_rng(3); out = []; tip = lambda p: p[:, 1] / 1.5
    for k in range(3): # staghorn: forks that bend upward
        ms = []; st = [(np.array([0, -.05, 0]), np.array([g.normal() * .3, 1, g.normal() * .3]), .085, 0)] + [(np.array([0, -.05, 0]), np.array([np.cos(a), .75, np.sin(a)]), .075, 0) for a in np.arange(5) / 5 * TAU + g.uniform(0, 1)]
        while st:
            p, d, r, l = st.pop(); d = d / np.linalg.norm(d); L = g.uniform(.26, .42) * .86 ** l; u = np.linspace(0, 1, 7)[:, None]; b = g.normal(size=3) * .10 + [0, .10, 0]; pt = p + d * L * u + b * u ** 2 * L; ms.append(tube(pt, np.linspace(r, r * .74, 7) * (1 + .10 * g.normal(size=7)), 6))
            if l < 3: [st.append((pt[-1], d + g.normal(size=3) * .55 + [0, .28, 0], r * .74, l + 1)) for _ in range(2)]
        m = join(*ms); m.ang = 70; out.append(_tagged(m, 2, tip))
    for k in range(2): # tube sponges
        ms = []
        for _ in range(9): a, q, h, r = g.uniform(0, TAU), g.uniform(0, .34), g.uniform(.4, 1.25), g.uniform(.07, .13); m = lathe([(r * .55, 0), (r * .85, h * .3), (r * 1.05, h * .7), (r, h), (r * .72, h * .985), (r * .6, h * .5), (0, h * .4)], 18, .008).tf(Rx(-np.pi / 2)); m.p = m.p * (1 + .10 * noise(m.p * 6 + _ * 3)[:, None] * [1, 0, 1]); ms.append(m.tf(T(np.cos(a) * q, 0, np.sin(a) * q) @ Rz(g.normal() * .16) @ Rx(g.normal() * .16)))
        m = join(*ms); m.ang = 60; out.append(_tagged(m, 3, tip))
    p, t = ico(5); w = noise(p * 2.6 + .6 * fbm(p * 2, 2)[:, None]); m = Mesh(p * (1 + .10 * np.abs(np.sin(w * 26)) + .12 * fbm(p * 1.3, 2))[:, None] * [.62, .46, .62] + [0, .16, 0], t, 0, 0, 180); out.append(_tagged(m, 4, lambda q: np.repeat(.5, len(q))))     # brain coral
    for k in range(2): # sea fan: a plane of forking ribs
        ms = []; st = [(np.zeros(3), np.array([0, 1., 0]), .045, 0)]
        while st:
            p, d, r, l = st.pop(); L = g.uniform(.16, .26); pt = np.stack([p, p + d * L * .5 + [0, 0, g.normal() * .015], p + d * L]); ms.append(tube(pt, [r, r * .9, r * .8], 5))
            if l < 6: an = g.uniform(.28, .5); [st.append((pt[-1], np.array([d[0] * np.cos(s_) - d[1] * np.sin(s_), d[0] * np.sin(s_) + d[1] * np.cos(s_) + .05, 0]), r * .74, l + 1)) for s_ in (an, -an * g.uniform(.5, 1.1))]
        m = join(*ms); m.ang = 80; out.append(_tagged(m, 5, tip))
    return out


def _ocean_dummy(R=700., k=2.4): X, Z = ocean_grid(R, k); return (*bake_grid(X, 0 * X, Z), OCEAN)


# --------------------------------------------------------------------------------------------------------------- shore
def hD(x, z): x, z = np.asarray(x, float), np.asarray(z, float); return 1.6 * fbm(P3(x / 120, z / 90, 1.), 3) + .16 * fbm(P3(x / 9, z / 6, 3.), 2) + .010 * np.maximum(z, 0) - .004 * np.maximum(-z, 0)


def shells():
    """Cockle and scallop valves, ribbed, lying cup down or cup up."""
    out = []
    for k, (n, dome) in enumerate(((17, .42), (11, .30), (23, .36))):
        u, v = np.meshgrid(np.linspace(-1.15, 1.15, 70), np.linspace(.02, 1, 16), indexing="ij"); R_ = v * (1 + .03 * np.cos(u * n * 2.4)); X = np.sin(u) * R_; Z = np.cos(u) * R_ - .5; Y = dome * np.sin(np.pi * np.clip(v, 0, 1) ** .7) ** .8 * np.cos(u * .9) + .025 * np.cos(u * n * 2.4) * v
        for sg in (1, -1): q, i = bake_grid(X, Y * sg, Z, .5 * np.cos(u * n * 2.4) * v); out.append((q, i))
    return out


def shore():
    W = {}; q = np.linspace(-1, 1, 1500); f = lambda q, R: (.12 * q + .88 * np.sign(q) * np.abs(q) ** 3) * R; X, Z = f(q, 1500), f(q, 1500); XX, ZZ = np.meshgrid(X, Z, indexing="ij"); W["beach"] = (*bake_grid(XX, hD(XX, ZZ), ZZ), BEACH)
    CL = [(-46, -64, 13, 30, 2.0), (58, -96, 17, 46, 2.3), (-104, -150, 26, 62, 3.2), (150, -210, 34, 84, 4.0), (-28, 30, 8, 9, 1.5), (34, 14, 7, 7, 1.4), (-220, -330, 46, 110, 5.5)]; W["cols"] = (*merge([columns(cx, cz, 0, R, H, r0, lambda x, z: float(hD(x, z)), 30 + s) for s, (cx, cz, R, H, r0) in enumerate(CL)]), BASALT); W["talus"] = (*talus(CL, hD, 22), BASALT)
    W["ribs"] = (*bake_relief(giant_ribs(0, 9, 11, 19., 0., 4, .30).tf(T(82, 0, -40) @ Ry(.95) @ Rz(.10))), BASALT); r = np.random.default_rng(4); n = 340; x, z = r.normal(size=n) * 60, r.normal(size=n) * 70; ok = (np.abs(x) > 9) | (np.abs(z) > 24); x, z = x[ok], z[ok]; rk = .15 + 2.2 * r.random(len(x)) ** 4; W["rocks"] = (*lod_scatter(np.stack([x, hD(x, z), z], 1), rk, [(-2.8, 1.1, 6.3), (3.4, 1, 14.3)], 5, base=80, lo=3, kinds=("crag", "slab", "crag", "frac", "crag")), BASALT)
    # what the tide leaves: shingle in drifts and round the rocks, broken shell; the walking ground stays clear of anything a foot would notice
    g = np.random.default_rng(41); n = 22000; gx, gz = g.normal(size=n) * 17, g.normal(size=n) * 19 - 3; ok = noise(P3(gx / 5.5, gz / 3.2, 4.)) + .35 * noise(P3(gx / 1.3, gz / 1.1, 2.)) > .27; sc = .012 + .085 * g.random(n) ** 5; near = (np.abs(gx) < 5) & (gz < 4.5) & (gz > -14); ok &= ~near | (sc < .035); sk = [skirt(a, b, c * .9, 22, .02, .22 * c, g, .3) for a, b, c in zip(x, z, rk) if c > .3 and np.hypot(a, b) < 80]; gx, gz, sc = (np.concatenate([u[ok], *v]) for u, v in zip((gx, gz, sc), zip(*sk))); W["shingle"] = (*scatter(stones(2, 20), np.stack([gx, hD(gx, gz), gz], 1), sc, 9, .8, .3), GRAIN)
    n = 1500; gx, gz = g.normal(size=n) * 13, g.normal(size=n) * 14; ok = ~((np.abs(gx) < 4.5) & (gz < 4) & (gz > -13)); gx, gz = gx[ok], gz[ok]; W["shells"] = (*scatter(shells(), np.stack([gx, hD(gx, gz) + .004, gz], 1), .03 + .07 * g.random(len(gx)) ** 2, 10, up=.16), GRAIN)
    x = np.linspace(-1, 1, WNX); s = np.linspace(0, 1, WNS); W["wave"] = (*wave_mesh(0., -400., 10., 0.), OCEAN); return W


WNX, WNS = 620, 900
_wv = {}
def wave_mesh(t, z0, H, curl, foam=1.):
    """Tsunami front: a swept profile (back slope, crest, throwing lip, hollow face, toe) with streaked displacement."""
    if "k" not in _wv:
        q = np.linspace(-1, 1, WNX); _wv["X"] = (.45 * q + .55 * np.sign(q) * np.abs(q) ** 2.2) * 950; _wv["s"] = np.linspace(0, 1, WNS); _wv["i"] = grid_index(WNX, WNS); _wv["k"] = 1
    X, s = _wv["X"], _wv["s"]
    Hx = H * (1 + .20 * noise(P3(X / 230, 0 * X, t * .10)) + .07 * noise(P3(X / 60, 0 * X, 3 + t * .22))); c = curl * (1 + .5 * noise(P3(X / 150, 0 * X, 7 + t * .1)))
    # control polyline in (forward, up), arc-parameterised
    K = np.array([(-9., .56), (-4., .62), (-1.6, .78), (-.55, .95), (-.12, 1.0), (.14, .985), (.30, .90), (.24, .80), (.06, .66), (-.05, .48), (-.02, .30), (.12, .13), (.42, .02), (.62, -.03)]); K0 = np.array([(-9., .56), (-4., .60), (-1.9, .72), (-.9, .86), (-.5, .93), (-.28, .95), (-.14, .92), (-.06, .82), (.0, .68), (.06, .50), (.13, .32), (.24, .14), (.44, .02), (.62, -.03)]); u = np.linspace(0, 1, len(K)); from scipy.interpolate import CubicSpline
    ss = np.where(s < .25, s / .25 * .16, .16 + (s - .25) / .75 * .84); A, B = CubicSpline(u, K0)(ss), CubicSpline(u, K)(ss); cc = np.clip(c, 0, 1.25)[:, None, None]; pr = A[None] * (1 - cc) + B[None] * cc
    F_, U_ = pr[..., 0] * Hx[:, None], pr[..., 1] * Hx[:, None]; XX = np.repeat(X[:, None], WNS, 1); arc = ss[None] * 3.2 * H; p = np.stack([XX, arc + 0 * XX + t * H * .55, 0 * XX + t * .6], -1); near = _smooth(.05, .25, s)[None] * _smooth(1., .93, s)[None]; st = fbm(p / [H * .11, H * .55, 9.], 4); chop = fbm(p / [H * .32, H * .30, 5.], 4); d = near * H * (.030 * st + .035 * chop); g = np.gradient(pr, axis=1); nl = np.hypot(g[..., 0], g[..., 1]) + 1e-9; F_ = F_ - g[..., 1] / nl * -d * -1; U_ = U_ + g[..., 0] / nl * d
    lip = np.exp(-((ss - .42) / .07) ** 2)[None]; tear = lip * np.clip(cc[..., 0], 0, 1) * H * .035 * fbm(p / [H * .16, H * .5, 2.], 3); F_ = F_ + tear; U_ = U_ + tear * .5; Z = z0 + F_ + 22 * noise(P3(X / 260, 0 * X, 11.))[:, None]; Y = U_ + float(-.6)
    fo = np.clip(1.15 * lip * (.5 + .9 * st + .5 * cc[..., 0]) + .55 * _smooth(.80, .97, ss)[None] + .14 * near * np.clip(st - .12, 0, 1) * 2.2 + .10 * near, 0, 1) * foam; th = (.16 + .9 * np.exp(-((ss - .47) / .15) ** 2))[None] * np.ones_like(XX) * near; v, _ = bake_grid(XX, Y, Z, th, fo); return v, _wv["i"]


# --------------------------------------------------------------------------------------------------------- open ocean
class Ocean:
    """Two tiling FFT cascades: geometry from the long one, slopes and whitecaps from both."""
    def __init__(s, tiles=(173., 29.), wind=(1., .35), V=17., amp=1., seed=1, g=9.81, chop=1.15):
        s.N = N = 512; s.tiles = tiles; s.c = []; r = np.random.default_rng(seed); s.chop = chop; w = np.array(wind) / np.hypot(*wind)
        for i, L in enumerate(tiles):
            k = 2 * np.pi * np.fft.fftfreq(N, L / N); KX, KZ = np.meshgrid(k, k, indexing="xy"); K = np.hypot(KX, KZ); K[0, 0] = 1e-6; Lp = V * V / g; c = (KX * w[0] + KZ * w[1]) / K; P = np.exp(-1 / (K * Lp) ** 2) / K ** 4 * (np.abs(c) ** 2 * .8 + .2) * np.where(c < 0, .25, 1) * np.exp(-(K * L / N * 1.3) ** 2); lo = 2 * np.pi / tiles[0] * 14
            P *= (K < lo * 1.0) if i == 0 and len(tiles) > 1 and False else 1.; P *= (K > 2 * np.pi / 29. * 2.2) if i == 1 else 1.; P[0, 0] = 0; h0 = (r.normal(size=(N, N)) + 1j * r.normal(size=(N, N))) * np.sqrt(P / 2) * (2 * np.pi / L); s.c.append((KX, KZ, K, h0, np.sqrt(g * K), L))
        t = s.fields(0.)[0]; s.a = amp / t[..., 2].std()

    def fields(s, t):
        out = []; N = s.N; a = getattr(s, "a", 1.); f = np.fft.ifft2
        for KX, KZ, K, h0, w, L in s.c:
            e = np.exp(1j * w * t); H = h0 * e + np.conj(np.roll(h0[::-1, ::-1], (1, 1), (0, 1))) * np.conj(e); H *= N * N * a; h = f(H).real; sx, sz = f(1j * KX * H).real, f(1j * KZ * H).real; J = f(-(KX * KX) / K * H * -1).real + f(-(KZ * KZ) / K * H * -1).real; out.append(np.stack([sx, sz, h, np.clip(J * s.chop - .30, 0, 2)], -1).astype("f4"))
            if len(out) == 1: s.dx, s.dz = f(-1j * KX / K * H).real * -s.chop, f(-1j * KZ / K * H).real * -s.chop
        return out


@nb.njit(parallel=True, fastmath=True, cache=True)
def _samp(T_, L, X, Z, out):
    N = T_.shape[0]
    for i in nb.prange(X.shape[0]):
        for j in range(X.shape[1]):
            u, v = X[i, j] / L * N, Z[i, j] / L * N; a, b = np.floor(u), np.floor(v); fu, fv = u - a, v - b; ia, ib = int(a) % N, int(b) % N; ic, id_ = (ia + 1) % N, (ib + 1) % N; out[i, j] = (T_[ib, ia] * (1 - fu) + T_[ib, ic] * fu) * (1 - fv) + (T_[id_, ia] * (1 - fu) + T_[id_, ic] * fu) * fv


ONX = 1150
def ocean_grid(R, k=3.0): q = np.linspace(-1, 1, ONX); f = (.10 * q + .90 * np.sign(q) * np.abs(q) ** k) * R; return np.meshgrid(f, f, indexing="ij")
_oi = None
def ocean_mesh(oc, flds, X, Z, base, extra=None, flat=None):
    """extra(x, z) -> (height, foam, thickness, damping) for wakes, impacts and rolling fronts."""
    global _oi; h, dx, dz = (np.empty_like(X) for _ in range(3)); L = oc.tiles[0]; _samp(flds[0][..., 2].astype(float), L, X, Z, h); _samp(oc.dx, L, X, Z, dx); _samp(oc.dz, L, X, Z, dz); far = 1 / (1 + (np.hypot(X - X.mean(), Z - Z.mean()) / 2600) ** 2); foam = th = np.zeros_like(X); damp = 1.
    e = 0.
    if extra: e, foam, th, damp = extra(X, Z)
    v, i = bake_grid(X + dx * far * damp, base + h * far * damp + e, Z + dz * far * damp, th, foam)
    if _oi is None: _oi = i
    return v


# ---------------------------------------------------------------------------------------------------------------- apex
def apex():
    """Open storm sea with basalt stacks for scale. Head radius of the colossus is 10 units."""
    W = {}; X, Z = ocean_grid(6000., 3.0); W["ocean"] = (*bake_grid(X, 0 * X, Z), OCEAN); r = np.random.default_rng(12); L = [(-150, 95, 26, 74, 5.), (-205, 160, 34, 120, 6.), (190, 40, 30, 62, 5.), (260, -120, 44, 150, 7.), (-330, -160, 50, 130, 7.), (120, 330, 18, 34, 4.), (-90, 420, 14, 22, 3.6), (420, 260, 46, 118, 7.), (-520, 420, 60, 170, 8.), (640, -520, 70, 220, 9.), (-760, -700, 90, 260, 10.)]
    W["stacks"] = (*merge([columns(cx, cz, 0, R, H, r0, -26., 60 + s, 2.6) for s, (cx, cz, R, H, r0) in enumerate(L)]), BASALT); W["skerries"] = (*talus([(a, b, c * .97, d, e * 1.5) for a, b, c, d, e in L], lambda x, z: 0 * x - 1.2, 23, .7), BASALT); return W


# Surfaces are deformed once per frame; at shutter close only the rigid parts are evaluated again, so these hand back their last result.
LITE = [False]
def _once(f):
    mem = {}
    def g(*a, **k):
        if LITE[0] and "r" in mem: return mem["r"]
        mem["r"] = f(*a, **k); return mem["r"]
    return g
wave_mesh, ocean_mesh, Ocean.fields = _once(wave_mesh), _once(ocean_mesh), _once(Ocean.fields)


def void(): return {"speck": (*bake(Mesh([(0, -1e5, 0), (1, -1e5, 0), (0, -1e5, 1)], [(0, 1, 2)])), BASALT)}
