"""A hand for picking things up: three fingers and a thumb, three joints each, on a palm that turns at the wrist.
The grip is found, not posed: every joint closes until something on its finger touches the stone, then the next joint carries on."""
import numpy as np
from . import mesh as m
from .mesh import *
from .parts import *
from .parts import piston
from .mech import nrm_
LEN = (.205, .160, .105); WID = (.036, .032, .027, .021)
SEMI = np.array([.212, .182, .198])                                    # the stone
P3 = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.]])      # drawn in the plane, stood up along the finger: (x, y, z) -> (y, z, x)


# ---- the stone: a faceted, water-worn lump whose surface is a function of direction, so inside and outside are exact -------------------
_r = np.random.default_rng(21); _k = np.arange(26) + .5; _ph = np.arccos(1 - 2 * _k / 26); _th = np.pi * (1 + 5 ** .5) * _k
_N = np.stack([np.cos(_th) * np.sin(_ph), np.cos(_ph), np.sin(_th) * np.sin(_ph)], 1) + _r.normal(size=(26, 3)) * .22; _N /= np.linalg.norm(_N, axis=1, keepdims=True); _H = _r.uniform(.84, 1.06, 26)
def stoneR(d): return (np.maximum(d @ _N.T, 0) / _H) .__pow__(16).sum(1) ** (-1 / 16) * (1 + .060 * fbm(d * 1.9 + 3.3, 4) + .016 * fbm(d * 8.5 + 9.1, 4))
def inside(p):
    """<1 inside the stone, 1 on its skin."""
    q = p / SEMI; r = np.linalg.norm(q, axis=-1); return r / stoneR(q / r[:, None])
def stone_mesh():
    d, t = ico(6); R = stoneR(d); lo = (np.maximum(d @ _N.T, 0) / _H).__pow__(5).sum(1) ** (-1 / 5); e = np.clip((R - R.mean()) * 3 + 2.2 * fbm(d * 8.5 + 9.1, 4) * .5, -1, 1); return Mesh(d * R[:, None] * SEMI, t, e[t].mean(1), .37, 60)


# ---- parts, along +z from joint to joint; -x is the gripping side ---------------------------------------------------------------------
def _seg(L, a, b):
    g = lambda c: c.tf(P3); metal = join(*[g(extrude([capsule2((0, 0), (L, 0), a, b)], s * .0235 - .0045, s * .0235 + .0045, .0025)) for s in (-1, 1)], *[around(screw(.0065).tf(T(a * .55, 0, .0275)), 4).tf(P3).tf(T(0, 0, 0)) for _ in (0,)], *[around(screw(.0065).tf(T(a * .55, 0, .0275)), 4).tf(P3).tf(Rz(np.pi)) for _ in (0,)])
    rod = join(cyl(a * .42, a * .8, L * .60, 20, .003), cyl(a * .28, L * .55, L - b * .6, 20, .002))
    def f(u, v): w = 1.15; an = (u - .5) * 2 * w; q = (a * (1 - v) + b * v) * 1.22 + .004 * np.sin(np.pi * v); z = a * .95 + (L - a * .95 - b * 1.05) * v; q = q * (1 - .10 * np.clip(abs(v - .5) * 2 - .8, 0, 1) * 5 * .5); return np.stack([q * np.cos(an), q * np.sin(an) * .98, z], -1)
    cover = m.sheet(f, 18, 30, .006); n = max(int(L / .021) - 2, 2); z0, z1 = a * .9, L - b * .9; x = lambda z: -(a + (b - a) * z / L)
    pad = join(*[tube(np.stack([np.full(9, x(z) * .92), np.linspace(-.0205, .0205, 9), np.full(9, z)], 1), .0105 * np.sqrt(np.clip(1 - np.linspace(-1, 1, 9) ** 6 * .5, 0, 1)), 12) for z in np.linspace(z0, z1, n + 2)], box(.040, .016, z1 - z0, .003).tf(Rz(np.pi / 2)).tf(T(x(L / 2) * .80, 0, (z0 + z1) / 2)))
    return metal, rod, cover, pad
def _tip(L, a, b):
    metal = join(*[extrude([capsule2((0, 0), (L * .62, 0), a, b)], s * .0225 - .004, s * .0225 + .004, .0025).tf(P3) for s in (-1, 1)], cyl(a * .4, a * .6, L * .7, 18, .003))
    p, t = ico(4); q = p * [.0265, .0265, .046]; q[:, 0] = np.where(q[:, 0] > .012, .012 + (q[:, 0] - .012) * .3, q[:, 0]); rib = .0011 * np.sin(q[:, 2] * 900) * np.clip(-p[:, 0] * 2, 0, 1); q[:, 0] -= rib; pad = Mesh(q + [-.004, 0, L * .80], t, 0, 0, 50)
    def f(u, v): an = (u - .5) * 2 * 1.2; q = (.0275 - .010 * v ** 2.5); return np.stack([q * np.cos(an) + .001, q * np.sin(an), L * .42 + (L * .78) * v], -1)
    return metal, m.sheet(f, 16, 26, .005), pad
def build():
    L = {}
    for i in range(2): a, b, c, d = _seg(LEN[i], WID[i], WID[i + 1]); L[f"fm{i}"] = (a, GUN); L[f"fr{i}"] = (b, CHROME); L[f"fc{i}"] = (c, PORC); L[f"fp{i}"] = (d, RUBBER)
    a, b, c = _tip(LEN[2], WID[2], WID[3]); L["fm2"] = (a, GUN); L["fc2"] = (b, BRASS); L["fp2"] = (c, RUBBER)
    L["knk"] = (join(cyl(.92, -1.02, 1.02, 40, .06).tf(Rx(np.pi / 2)), *[cyl(.62, 1.0, 1.16, 6, .04).tf(Rx(s * np.pi / 2)) for s in (-1, 1)], *[ring(.70, .98, 1.0, 1.07, 40, .02).tf(Rx(s * np.pi / 2)) for s in (-1, 1)]), BRASS)
    out = rrect(.205, .275, .055, 8); L["palm"] = (join(extrude([out, circle(.030, 28, ccw=False)], -.030, .050, .008), *[extrude([rrect(.050, .070, .012, 4, (0, 0))], .040, .078, .005).tf(T(x, y, 0)) for x, y in BASE[:, :2]], cyl(.052, -.075, -.025, 40, .008)), GUN)
    L["palmr"] = (join(extrude([offset(out, .007), offset(out, -.022)[::-1]], -.012, .010, .004), *[screw(.010).tf(T(x, y, .050)) for x in (-.03, .03) for y in (-.105, .105)], ring(.050, .068, -.070, -.048, 44, .005), around(screw(.007).tf(T(.059, 0, -.048)), 10), ball(.050, 4).tf(T(0, 0, -.105)), ring(.047, .078, -.155, -.105, 44, .007), around(screw(.008).tf(T(.078, 0, -.130) @ Ry(np.pi / 2)), 8)), BRASS)
    L["palmp"] = (join(extrude([rrect(.120, .205, .035, 7)], .049, .064, .006), *[tube([(x, -.085, .064), (x, .085, .064)], .0055, 10) for x in np.linspace(-.045, .045, 6)]), RUBBER)
    def f(u, v): x, y = (u - .5) * .185, (v - .5) * .255; return np.stack([x, -y, -.040 - .030 * np.clip(1 - (abs(u - .5) * 2) ** 3.2, 0, 1) * np.clip(1 - (abs(v - .5) * 2) ** 3.2, 0, 1)], -1)
    s_ = m.sheet(f, 40, 50, .007); keep = np.linalg.norm(s_.p[s_.t].mean(1)[:, :2], axis=1) > .074; L["palmc"] = (Mesh(s_.p, s_.t[keep], s_.e[keep], s_.uv, s_.ang), PORC); L["stone"] = (stone_mesh(), GRAIN); return L
BASE = np.array([[.092, -.094, .078, -.20], [.092, 0, .078, 0.], [.092, .094, .078, .20], [-.092, .012, .078, np.pi]])     # x, y, z of each root joint and the way it faces


# ---- the grip -------------------------------------------------------------------------------------------------------------------------
OPEN = np.radians([-78., 14., 12.])
def frames(k, th):
    x, y, z, f = BASE[k]; F = T(x, y, z) @ Rz(f); out = []
    for L, a in zip(LEN, th): F = F @ Ry(-a); out.append(F); F = F @ T(0, 0, L)
    return out
_S = {}
def _pts():
    if not _S:
        L = build(); r = np.random.default_rng(1)
        for i in range(3):
            hard = np.concatenate([L[n][0].p for n in ([f"fm{i}", f"fr{i}"] if i < 2 else ["fm2"])]); soft = L[f"fp{i}"][0].p; kn = L['knk'][0].p * [WID[i], .036, WID[i]]; _S[i] = (np.concatenate([hard[r.permutation(len(hard))[:600]], kn[r.permutation(len(kn))[:400]]]), soft[r.permutation(len(soft))[:1400]])
        _S["palm"] = np.concatenate([L["palmp"][0].p, L["palm"][0].p])
    return _S
def gap(k, th, W, only=None):
    """How far finger k is from the stone, in stone radii. W: stone in the hand's frame. Rubber may give by a hair."""
    s = _pts(); I = np.linalg.inv(W); g = 9.
    for i, F in enumerate(frames(k, th)):
        if only is not None and i < only: continue
        for p, give in zip(s[i], (0., .010)): M = I @ F; g = min(g, float(inside(p @ M[:3, :3].T + M[:3, 3]).min()) - 1 + give)
    return g
def grip(W):
    """Joint angles at which every finger lies on the stone."""
    R = np.zeros((4, 3))
    for k in range(4):
        th = OPEN.copy()
        for j, top in enumerate(np.radians([60., 95., 105.])):
            a = th[j]; st = np.radians(1.)
            while a < top:
                q = th.copy(); q[j] = a + st
                if gap(k, q, W, j) < 0: break
                a += st
            lo, hi = a, a + st
            for _ in range(9):
                q = th.copy(); q[j] = (lo + hi) / 2; lo, hi = ((lo + hi) / 2, hi) if gap(k, q, W, j) >= 0 else (lo, (lo + hi) / 2)
            th[j] = lo
        R[k] = th
    return R
def draw(o, H, A):
    """H: palm frame, +z toward the fingertips. A: angles (4, 3)."""
    for n in ("palm", "palmr", "palmp", "palmc"): o.add(n, H, seed=.31)
    for k in range(4):
        Fs = frames(k, A[k])
        for i, F in enumerate(Fs):
            X = H @ F; o.add("knk", X @ S(WID[i], .036, WID[i]))
            for n in (("fm", "fr", "fc", "fp") if i < 2 else ("fm", "fc", "fp")): o.add(f"{n}{i}", X, seed=.13 * k + .29 * i, tint=(2.5, 2.5, 2.6) if n == "fm" else (1, 1, 1))
        x, y, z, f = BASE[k]; B = H @ T(x, y, z) @ Rz(f); X = H @ Fs[0]; Y = H @ Fs[1]
        piston(o, (B @ np.array([.030, 0, -.075, 1]))[:3], (X @ np.array([.050, 0, LEN[0] * .46, 1]))[:3], .0095); piston(o, (X @ np.array([.052, 0, LEN[0] * .60, 1]))[:3], (Y @ np.array([.046, 0, LEN[1] * .45, 1]))[:3], .0075)
