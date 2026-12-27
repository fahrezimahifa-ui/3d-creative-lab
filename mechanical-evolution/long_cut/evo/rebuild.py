"""The rebuild. In the dark, everything it was sinks past it. One petal touches the eye. Then all of it comes back, and closes round it, until the sea is too small.
One tape: e = seconds since the part began (0 .. 18)."""
import numpy as np
from .direct import *
from .mesh import *
from .parts import *
from . import spray as SY, titan as TI, hull, flight as FL, wings as W, mech, worlds, act2 as A2
from .rover import LK, LINK, C0, RC, TH
from .drive import _oc
SEC = 18.; C1, C2, C3, C4, C5, C6, C7 = 3.2, 5.8, 8.4, 10.7, 13.0, 14.2, 16.4
DOWN = -66.; P0 = V(0, -72., -60.); TOUCH = 4.95; Z = TI.SIZE; NOP = [((0, -500, 0), 1, (1, 1, 1), 0)]
XB, CB, SEA = hull.XB, hull.CB, hull.SEA
ch = W.ch; at = W.at
sm = lambda x: float(ease(np.clip(x, 0, 1)))

# ---- the giant comes together --------------------------------------------------------------------------------------------------------------
class Rec:
    """Writes down where every group of parts sits when it is whole."""
    def __init__(s, lib): s.lib = lib; s.lights = []; s.g = None; s.c = {}
    def add(s, n, M, *a, **k): s.c.setdefault(s.g, []).append(np.array(M)[:3, 3])
    def many(s, *a, **k): pass
    def light(s, *a): pass
_CC = {}
def centres(lib, w=.62):
    _C = _CC.setdefault(w, {})
    if not _C:
        r = Rec(lib)
        def f(g): r.g = g; return np.eye(4)
        TI.giant(r, 0., (0, 0, 0), petals=0., wings=w, asm=f, inner=lambda o, C: o.add("hull", C))
        _C.update({g: np.mean(c, 0) / Z for g, c in r.c.items()})
        for i in range(4): _C["hip", i] = TI.HIPS[i]; _C["foot", i] = TI.STANCE[i]
        for s in (0, 1): _C["wingdrum", s] = TI.SHO * [(-1, 1)[s], 1, 1]
    return _C
def plan(g):
    """arrives at, takes, comes from, how far, swirl, tumble"""
    n = g[0]; j = g[-1] if len(g) > 1 else 0; sx = lambda s: (-1., 1.)[s]
    if n == "ring": return (6.75, 7.2)[j], 1.7, V(0, 0, -1), 4.2, (.9, -.9)[j], 2.6
    if n == "iris": return 7.75, 1.9, V(0, .1, -1), 5., .5, 2.
    if n == "skull": return 8.3, 2.0, V(0, .15, -1), 6., -.4, 1.
    if n == "neck": return 9.75, 1.7, V(0, 1, -.75), 6., 0., .6
    if n == "spine": return 9.95, 1.7, V(0, 1, -.35), 7.5, 0., .5
    if n == "keel": return 8.85, 2.2, V(0, -1, 0), 6., .5, .5
    if n == "frame": return 8.98 + .10 * (6 - j), 1.9, V(0, .16, -1), 7.5, 0., .0
    if n == "hip": return (10.12, 10.27, 10.55, 10.67)[j], 2.3, V((-1, 1)[j % 2], .50, 0), 7., .30, 2.0
    if n == "plank": s, k = g[1:]; return 9.45 + .075 * k + .04 * s, 2.0, V(.62 * sx(s), -1., (6 - k) * .085), 5.6, .15, .7
    if n == "shell": return (10.7, 10.83, 8.45, 11.09, 11.22)[j], 1.8, V((1, 1, 0, -1, -1)[j], (.9, .85, -1., .85, .9)[j], (-.35, -.35, 0, -.35, -.35)[j]), 5., .35, 1.6
    if n == "leg": i, k = g[1:]; return 10.62 + .094 * k + .05 * i + .16 * (i // 2), 1.9, V((-.30, .30)[i % 2], -1, (.42, -.42)[i // 2]), 7., .75, 1.1
    if n == "foot": return 12.62 + .06 * j, 2.0, V((-1, 1)[j % 2], -.22, .35) if j < 2 else V((-1, 1)[j % 2], -.22, -.15), 6., .15, 1.2
    if n == "wingdrum": return 10.75 + .08 * j, 2.0, V(sx(j), .9, -.1), 6., .6, 2.2
    if n == "wing": s, k = g[1:]; return 11.05 + .105 * k + .05 * s, 1.9, V(.25 * sx(s), 1, -.15), 6.5, .35, .9
    if n == "jet": return 12.3 + .12 * j, 2.0, V((-.1, .1)[j], .15, -1), 6., .3, 2.6
    if n == "brow": return 11.5, 1.9, V(0, 1, .35), 5., .4, .8
    if n == "petal": a = .5 + (j if j < 12 else j - 11.5) * (TAU - 1.) / 11; return 11.75 + .055 * (j * 7 % 23), 1.9, V(np.sin(a), np.cos(a), .12 + .6 * (1 - np.cos(a))), 5., .25, 1.4
    return None
def lift(e):
    """Where the whole thing hangs in the water. Every part that locks gives it a push; at the end the jets take it up."""
    y = 1.2 * np.sin(e * .55) + 1.6 * sm((e - 6) / 6) + 34 * max(e - 13.35, 0) ** 2.1 * .9; yaw = .10 * np.sin(e * .31 + .4) + .05 * n1(e * .5, 3); B = T(*(P0 + V(.8 * n1(e * .3, 1), y, .8 * n1(e * .3, 2)))) @ Ry(yaw) @ Rx(.05 * np.sin(e * .47) - .10 * sm((e - 12.8) / 1.2)) @ Rz(.04 * np.sin(e * .39 + 1)); r = np.zeros(3)
    for t0, d in ((6.75, (0, .4, -1)), (7.2, (0, 0, -1)), (7.75, (0, 0, 1)), (8.3, (0, 0, 1.6)), (8.85, (0, 1.8, 0)), (10.12, (1.4, 0, 0)), (10.27, (-1.4, 0, 0)), (10.55, (1.2, 0, 0)), (10.67, (-1.2, 0, 0)), (12.3, (0, 0, 1)), (12.55, (0, 1, 0)), (12.7, (0, .8, 0))):
        a = e - t0
        if a > 0: r += np.array(d) * .5 * np.exp(-3.2 * a) * np.sin(7.5 * a)
    return T(*r) @ B
def asm(o, e, near=1.): return flight(centres(o.lib))(e)
def flight(C): return lambda e: _flight(C, e)
def overfloor(c, off, turn=0.):
    """What comes from below cannot come out of the ground: near the sea floor its way bends outward, along it, and keeps its length."""
    L = max(c[1] + 6.7, .7); y = off[1]
    if y >= 0: return off
    y1 = -L * np.tanh(-y / L); return V(off[0], y1, off[2]) + Ry(turn)[:3, :3] @ nrm(V(c[0] + 1e-3, 0, c[2] - 4.5)) * (y1 - y)
def above(X, c, off, s, k, own=6.):
    p = X @ np.append((c + off) * Z, 1.); f = float(np.ravel(hull.hC(np.array([p[0]]), np.array([p[2]])))[0]) + DOWN + 1.5 + own * s; q = p[1] - f; up = .5 * (np.sqrt(q * q + 9.) - q) * k; return off + X[:3, :3].T @ V(0, up, 0) / Z
def _flight(C, e):
    X_ = lift(e)
    def f(g):
        if g[0] == "leg" and g[2] == 16: g = ("foot", g[1])      # the ankle comes with its foot
        p = plan(g)
        if p is None or e >= p[0] + .5: return np.eye(4)
        j_ = g[-1] if len(g) > 1 else 0; t0, dur, d, far, sw, tm = p; x = (t0 - e) / dur; c = C[g]
        if x <= 0: a = -x * dur; return T(*(nrm(d) * .012 * np.exp(-9 * a) * np.sin(40 * a) ** 2))      # seated: it rings, outward only, and is still
        if x > 1.75 + .25 * (sum(map(ord, g[0])) % 5) / 5: return None
        r = far * 1.3 * x ** 2.0 / (1 + .30 * x ** 2) + .16 * sm((t0 - e) / .24); w = max(x - .50, 0) * 1.45; a = sw * w ** 1.5 * 1.5; h = sum((k + 1) * 1.7 * (q if isinstance(q, int) else 0) for k, q in enumerate(g)); s = mix(1., .10, sm((x - .25) / 1.4)); s = s * sm((1.75 - x) * 6 + .1)
        off = Ry(a)[:3, :3] @ (nrm(d) * r) + V(np.sin(h), np.cos(h * 1.3), np.sin(h * .7 + 1)) * 1.1 * w ** 1.4; off = overfloor(c, off, 1.2 * (j_ * .618 % 1 - .5) if g[0] == 'leg' else 0.); ax = nrm(V(np.sin(h * 2.1), np.cos(h * 1.7), np.sin(h + 2)) + nrm(d) * 1.2); M = np.eye(4); M[:3, :3] = Rot.from_rotvec(ax * tm * w ** 1.4).as_matrix(); off = above(X_, c, off, s, sm((x - .05) / .3), 1.5 if g[0] == 'foot' else 6.) if d[1] < 0 or g[0] == 'petal' else off; return T(*(c + off)) @ M @ S(max(s, .01)) @ T(*-c)
    return f
LOCKS = [(plan(g)[0], g, k) for g, k in [(("ring", 0), .5), (("ring", 1), .5), (("iris",), .8), (("skull",), 1.), (("keel",), 1.2)] + [(("hip", i), 1.2) for i in range(4)] + [(("plank", s, k), .35) for s in (0, 1) for k in range(0, 13, 2)] + [(("leg", i, k), .4) for i in range(4) for k in range(0, 16, 4)] + [(("foot", i), .9) for i in range(4)] + [(("wing", s, k), .35) for s in (0, 1) for k in range(1, 15, 3)] + [(("jet", s), 1.) for s in (0, 1)]]
def sparks(o, e, X):
    """At the moment a part locks: a breath of air pressed out of the joint, and a short warm light."""
    C = centres(o.lib); n = 90; r = np.random.default_rng(5)
    for t0, g, k in LOCKS:
        a = e - t0; d = r.normal(size=(n, 3)); q = r.random(n)
        if not -.02 < a < 1.6: continue
        c = pt(X, *C[g]); a = max(a, 0); d = d / np.linalg.norm(d, axis=1, keepdims=True); p = c + d * (k * 5.0 * (1 + .3 * q[:, None])) * (.55 + .6 * (1 - np.exp(-3 * a))); p[:, 1] += 5. * a * (.5 + q); s = .19 * (q ** 3 * 2.0 + .2) * min(a * 14, 1) * np.clip((1.6 - a) * 2, 0, 1) + 1e-5; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, :3, 3] = p
        for i in range(3): M[:, i, i] = s * (1.1, .85, 1.)[i]
        o.many("bub", M)
        if a < .5: o.light(c + nrm(c - X[:3, 3] + 1e-3) * k * 4.5, .5, AMBER * 20 * k * np.exp(-9 * a))

# ---- the small one, and what is left of it ----------------------------------------------------------------------------------------------------
GLOW = ch([(0, .42), (.5, .20), (.9, .34), (1.5, .10), (2.1, .16), (2.7, .035), (TOUCH, .02), (TOUCH + .10, .55), (TOUCH + .55, .45), (TOUCH + 1.1, 1.25), (6.6, 1.0), (30, 1.)], 1.6, .8)
LIDU = ch([(0, .30), (1.3, .52), (2.7, .72), (4.2, .80), (TOUCH + .05, .84), (TOUCH + .35, .45), (TOUCH + .9, .06), (30, .08)], 1.1, .9)
IRI = ch([(0, .5), (2.5, .2), (TOUCH, .12), (TOUCH + .3, .9), (TOUCH + 1., .62), (30, .7)], 1.2, .7)
def small(o, C, e, lost=1.):
    """At its true size: the body, the eye, the feelers. Before the giant closes round it, it tumbles slowly."""
    k = sm((6.4 - e) / 3.4); R = Rz(.55 * k + .10 * np.sin(e * .9) * k) @ Rx(-.34 * k + .08 * np.sin(e * .7 + 1) * k) @ Ry(.35 * k * np.cos(e * .5)); B = C @ R; lid = float(np.clip(at(LIDU, e), 0, 1)); g = max(float(at(GLOW, e)), .01); b = max(np.exp(-((e - 8.05) / .16) ** 2), np.exp(-((e - 12.95) / .16) ** 2)); lid = max(lid, .95 * b)
    mech.core(o, B, float(np.clip(at(IRI, e), .05, 1)), (lid, lid * .7), g, e * .9, [0, 0, 0, .10, 0, 0], .10 - .4 * lid, which=(1, 2, 3, 4, 5)); antennae(o, B, L=2.0, up=mix(.78, .30, k), bend=(.8, .25), wig=(.12 * np.sin(e * 1.1), .12 * np.sin(e * .9 + 1))); return B
def heart(e): return lift(e) @ S(Z) @ T(*TI.HEAD0) @ T(0, 0, .30) @ S(1 / Z)
_R = np.random.default_rng(12); NP = 74; _D = _R.normal(size=(NP, 3)); _H = _R.random((NP, 6))
_H[37, 2] = (_H[37, 2] + .35) % 1      # this chain would drift through a feather
HEARTCAM = [(0, (3.2, 1.0, 9.5)), (1.2, (9.0, 3.6, 17.)), (2.6, (17., 7.0, 27.))]; _CL = []
def drift(i, e): h = _H[i]; an = i * 2.39996 + .5 * h[0]; r = 5.2 + 17 * ((i + .5) / NP) ** .75 + 13. * sm((e - 5.35) / 1.5); v = (.55, .75, .5, 1.25, .6, .9, .55, 1.5)[i % 8] * (.8 + .4 * h[1]); return heart(0.)[:3, 3] + V(np.cos(an) * r, 13 * (h[2] - .38) * 1.5 - v * e + 1.6, np.sin(an) * r)
def clear_():
    """Pieces that would come between the camera and the heart in the third shot."""
    if not _CL:
        def near(i):
            for t in np.linspace(0, 2.2, 23):
                e = C2 + t; h = heart(e)[:3, 3]; c = h + path3(t, HEARTCAM); p = drift(i, e); u = np.clip((p - h) @ (c - h) / ((c - h) @ (c - h)), 0, 1.1)
                if np.linalg.norm(p - h - u * (c - h)) < 6.5: return True
            return False
        _CL.append({i for i in range(NP) if near(i)})
    return _CL[0]
def wreckage(o, e, H):
    """Feathers rock down like leaves, links and wheels go straight. All of it passes the body slowly, on all sides, none of it close."""
    c0 = heart(0.)[:3, 3]; fade = sm((8.0 - e) / 1.6)
    if fade <= 0: return
    for i in range(NP):
        h = _H[i]; an = i * 2.39996 + .5 * h[0]; r = 5.2 + 17 * ((i + .5) / NP) ** .75 + 13. * sm((e - 5.35) / 1.5); kind = i % 8; v = (.55, .75, .5, 1.25, .6, .9, .55, 1.5)[kind] * (.8 + .4 * h[1]); y = 13 * (h[2] - .38) * 1.5 - v * e + 1.6; p = c0 + V(np.cos(an) * r, y, np.sin(an) * r * 1.0)
        if e >= C2 and i in clear_(): continue
        w = (e + 20 * h[3]) * (.35 + .3 * h[4]); rock = np.sin(e * 1.25 + h[5] * 6); s = max(fade, .01); Q = T(*p) @ Ry(an + w * .6) @ Rz(.7 * rock if kind in (0, 2, 4, 6) else w) @ Rx(.6 + .5 * np.sin(e * .8 + h[0] * 6) + (w if kind in (3, 7) else 0)) @ S(s)
        if kind in (0, 2, 6):      # a feather, torn off at its hinge
            Q = Q @ T(rock * .7, -1.2, 0)
            for q in range(4): l = (.72 + .25 * h[1]) * 1.05; o.add("ftip" if q == 3 else "fvane", Q @ S(.50 * (1 - .06 * q), l, 1), seed=.1 * i + .2 * q); o.add("fttrim" if q == 3 else "ftrim", Q @ S(.50 * (1 - .06 * q), l, 1)); Q = Q @ T(0, l * .86, .016) @ Rx(-.09)
            o.add("bl_hinge", T(*p) @ S(.01))
        elif kind == 4: o.add("fscale", Q @ S(.75, 1.0, 1), seed=h[0]); o.add("fscalein", Q @ S(.75, 1.0, 1))
        elif kind in (1, 5):      # a length of the chain it was made of
            n = 3 + int(h[1] * 6); F = Q @ T(-.25 * n * LK, 0, 0)
            for q in range(n): o.add("wlink", F, seed=.1 * q); o.add("wcore", F); o.add("wknuck", F); F = F @ T(0, 0, LK) @ Rx((-.36, .30)[i % 2] * (.4 + h[2]) + .05 * np.sin(e + q))
        elif kind == 3:
            o.add("whub", Q); [o.add("wleaf", Q @ T(0, 0, .24) @ Rz(m * TAU / 6 + .2) @ T(0, .11, 0) @ Rx(-.5 - .4 * h[1]), seed=.13 * m) for m in range(6) if m != i % 6]; o.add("wnut", Q @ T(0, 0, .23)); [(o.add("pist", Q @ Rz(m * TAU / 8) @ Ry(np.pi / 2) @ T(0, 0, .18) @ S(.075, .075, .5)), o.add("prod", Q @ Rz(m * TAU / 8) @ Ry(np.pi / 2) @ T(0, 0, .18) @ S(.045, .045, .75 + .3 * h[m % 6]))) for m in range(8) if m != i % 5]
        else:
            o.add("cclaw", Q @ S(.55)); o.add("cclawj", Q @ S(.55)); o.add("g24", Q @ T(1.2, .6, 0) @ S(.35))
def petal(o, e):
    """The one from the desert. It rocks down through the dark and lays itself against the eye."""
    E = heart(min(e, TOUCH)) ; Ee = heart(e); k = sm((6.4 - e) / 3.4); tgt = pt(Ee, .06, .10, 1.13); a = e - TOUCH
    if a < 0: u = -a; p = tgt + V(1.15 * np.sin(u * 1.75) * min(u, 1.3) / 1.3, .95 * u, .35 * u + .5 * np.sin(u * 1.2) * min(u, 1.)); rk = np.cos(u * 1.75) * min(u * 1.6, 1.)
    else: p = tgt + V(-.55 * (1 - np.exp(-.9 * a)) - .25 * a * a * .5, -.10 * a - .42 * a * a, .30 * a); rk = .5 * np.sin(a * 1.5)
    R = Ry(.3 + .25 * np.sin(e * .9)) @ Rz(.55 * rk + .35) @ Rx(-.25 + .5 * rk * .5); M = T(*p) @ R @ T(0, -.26, 0) @ S(.54); o.add("ti_petal", M, mat=SAIL, tint=(1.75, 1.02, .24)); o.light(p + V(.3, .55, .9), .12, AMBER * 2.6)
    return p

# ---- the water ---------------------------------------------------------------------------------------------------------------------------------
class Low:
    """Draws the reef's floor further down."""
    def __init__(s, o): s.o = o
    def add(s, n, M, *a, **k): s.o.add(n, T(0, DOWN, 0) @ M, *a, **k)
    def many(s, n, Ms, *a, **k): Ms = np.array(Ms); Ms[:, 1, 3] += DOWN; s.o.many(n, Ms, *a, **k)
    def light(s, *a): pass
BED = ("w_bed", "w_ribs", "w_cols", "w_talus", "w_rocks", "w_gravel", "w_garden")
_AB = []
def keep():
    """What must stay free: the machine, everything that flies to it, and every camera and its line of sight."""
    L = [];  h0 = heart(6.)[:3, 3]
    for q in ((-7.6, 4.6, 12.6), (-1.7, .9, 7.), (2.7, .75, 4.7), (3.2, 1., 9.5), (9., 3.6, 17.), (17., 7., 27.)): L.append((h0 + V(*q), h0, 9.))
    for q in ((4.6, -2.3, 5.4), (6.3, -2.2, 3.4), (7.4, -1.5, 1.2)): L.append((P0 + V(*q) * Z, P0, 24.))
    for q in ((66, -30, 34), (62, -34, 62), (44, -36, 90)): L.append((P0 + V(*q), P0 + V(0, -14, 0), 26.))
    for q in ((13., 8., 50.), (6., 12., 60.)): L.append((P0 + V(*q), P0, 20.))
    return L
def tracks(lib):
    """Where the parts of the machine are while they travel: x, y, z and half their size."""
    C = centres(lib); f_ = flight(C); L = []
    for e in np.arange(5.6, 12.8, .12):
        X = lift(e); f = f_(e)
        for g, c in C.items():
            if plan(g) is None: continue
            M = f(g)
            if M is None: continue
            k = float(np.linalg.norm(M[:3, 0])); p = X @ np.append((M[:3, :3] @ c + M[:3, 3]) * Z, 1.); L.append((*p[:3], 5.5 * k + .8))
    L += [(*drift(i, e), 3.) for e in np.arange(0, 8.1, .4) for i in range(NP)]      # and the torn pieces that sink
    return np.array(L)
class Deep:
    """Heads of living rock cut out of the approved reef and set again: standing on the floor, climbing the slopes, stacked into spires that go up into the light."""
    def __init__(s, lib):
        g = np.random.default_rng(31); R = hull.garden(); FP = tracks(lib); T_, TK, M_, F_, U_, SO = [], [], [], [], [], []; W_ = keep(); src = np.argsort(-R.R)[:60]; C2D = []
        near = {int(t): np.where(np.linalg.norm((R.P - R.C[t]) / [R.R[t] * 1.35, R.H[t] * 1.5, R.R[t] * 1.35], axis=1) < 1)[0] for t in src}
        def free(c, r, h):
            top = c + V(0, h, 0); d = np.hypot(FP[:, 0] - c[0], FP[:, 2] - c[2])
            if ((d < r * 1.15 + FP[:, 3]) & (FP[:, 1] - FP[:, 3] < top[1] + 1)).any(): return False
            for a, b, w in W_:
                for u in np.linspace(0, 1.05, 8):
                    q = a + (b - a) * u
                    if np.hypot(q[0] - c[0], q[2] - c[2]) < r + w and q[1] - w < top[1]: return False
            d = np.hypot(c[0] - P0[0], c[2] - P0[2]); return not (d < 66 + r and top[1] > -112.) and not (d < 30 + r and top[1] > -122.)
        def put(c, k, hk, dens, yaw):
            t = int(g.choice(src)); A = T(*c) @ Ry(yaw) @ S(k, k * hk, k) @ T(*-(R.C[t] - V(0, .12 * R.H[t], 0))); T_.append(A @ R.TM[t]); TK.append(R.K[t]); ix = near[t]; ix = ix[g.random(len(ix)) < dens]; B = np.array(R.M[ix]); P = B[:, :3, 3] @ A[:3, :3].T + A[:3, 3]; Q = (Ry(yaw)[:3, :3] @ B[:, :3, :3]) * k * .92; B[:, :3, :3] = Q; B[:, :3, 3] = P; M_.append(B); F_.append(R.F[ix]); U_.append(R.U[ix]); SO.append(R.soft[ix] * R.S[ix] * k); return R.R[t] * k, R.H[t] * k * hk
        n = 0
        for _ in range(5200):      # the floor and the slopes
            a = g.uniform(0, TAU); d = 24 + 165 * g.random() ** .8; x, z = P0[0] + np.cos(a) * d, P0[2] + np.sin(a) * d; k = g.uniform(.9, 2.0) * (1 + .5 * (d > 90)); y = float(hull.hC(x, z)) + DOWN; c = V(x, y - .5, z); r = 7. * k
            if any(np.hypot(x - q[0], z - q[1]) < .62 * (r + q[2]) for q in C2D) or not free(c, r, 9. * k): continue
            C2D.append((x, z, r)); put(c, k, g.uniform(.8, 1.5), .62 if d < 90 else .34, g.uniform(0, TAU)); n += 1
            if n >= 120: break
        m = 0
        for x, z, tall, k in ((-62, -128, 78, 2.6), (-104, -92, 66, 2.9), (34, -150, 88, 2.8), (92, -118, 70, 2.7), (-24, -196, 96, 3.4), (-138, -40, 74, 3.2), (128, -52, 80, 3.0), (-96, 6, 52, 2.4), (-150, -150, 100, 3.8), (84, -205, 100, 3.8), (-70, -72, 34, 1.9), (70, -96, 36, 1.9)):      # spires, one behind the other
            y = float(hull.hC(x, z)) + DOWN - 2; c = V(x, y, z)
            if not free(c, 8 * k, tall): continue
            u = 0.
            while u < tall: q = 1 - .55 * (u / tall) ** 1.3; rr, hh = put(V(x + g.normal() * 1.6 * k, y + u, z + g.normal() * 1.6 * k), k * q, g.uniform(1.25, 1.9), .40, g.uniform(0, TAU)); u += hh * .85; m += 1
        s.TM, s.TK = np.array(T_), np.array(TK); s.M, s.F, s.U, s.soft = np.concatenate(M_), np.concatenate(F_), np.concatenate(U_).astype("f4"), np.concatenate(SO); s.n = (n, m, len(s.M)); kx = []
        for _ in range(4000):      # tall kelp, in groves
            a = g.uniform(0, TAU); d = 34 + 130 * g.random(); x, z = P0[0] + np.cos(a) * d, P0[2] + np.sin(a) * d
            if worlds.noise(np.array([[x / 30, z / 30, 8.]]))[0] < .08: continue
            k = g.uniform(.7, 2.1); c = V(x, float(hull.hC(x, z)) + DOWN - .2, z)
            if free(c, 5 * k, 24 * k): kx.append((*c, k, g.uniform(0, TAU)))
            if len(kx) >= 420: break
        s.kp = np.array(kx); s.hub = s.TM[:n][np.argsort(-s.TM[:n, 1, 1])[:16], :3, 3] + V(0, 1, 0) * s.TM[:n][np.argsort(-s.TM[:n, 1, 1])[:16], 1, 1][:, None] * 1.5
        def off_(h):      # no shoal may swim into a lens or into the machine
            for a, b, w in W_:
                u = np.clip(np.dot(h - a, b - a) / np.dot(b - a, b - a), 0, 1)
                if np.linalg.norm(h - a - (b - a) * u) < 24: return False
            return True
        s.hub = np.array([h for h in s.hub if off_(h)])
    def draw(s, o, e):
        d = (.40, .43, .47)      # the stone is old and dark down here: the machine stays the brightest thing
        for j in np.unique(s.TK): o.many(f"tower{j}", s.TM[s.TK == j], mat=SEABED, tint=d)
        M = s.M.copy(); ph = e * 1.1 + M[:, 0, 3] * .13 + M[:, 2, 3] * .09; M[:, 0, 1] += s.soft * np.sin(ph); M[:, 2, 1] += s.soft * np.sin(ph * .8 + 1)
        for j in np.unique(s.F): q = s.F == j; o.many(f"reef{j}", M[q], mat=SEABED, tint=(.62, .60, .60), seeds=s.U[q])
        x, y, z, k, a = s.kp.T; sw = .16 * np.sin(e * .8 + z * .05 + x * .03) + .05 * np.sin(e * 1.7 + x * .2); K = np.zeros((len(x), 4, 4)); K[:, 3, 3] = 1; c, q = np.cos(a) * k, np.sin(a) * k; K[:, 0, 0] = c; K[:, 0, 2] = q; K[:, 2, 0] = -q; K[:, 2, 2] = c; K[:, 1, 1] = k; K[:, 0, 1] = .5 * sw * k; K[:, 2, 1] = sw * k; K[:, :3, 3] = np.stack([x, y, z], 1)
        for j in range(3): o.many(f"kelp{j}", K[j::3], mat=SEABED, tint=(.55, .62, .58))
        for j, c in enumerate(s.hub): hull.shoal(o, e + j, c, 34, (4.5, 1.8, 4.5), 40 + j, .55 + .12 * (j % 3), None, ((1.0, .34, .06), (.10, .30, 1.0), (1.0, .74, .05), (.75, .16, .62))[j % 4])
def deep(o, e, kelp=True):
    [o.add(k, T(0, DOWN, 0), tint=(.50, .50, .52)) for k in BED]; hull.wreck(Low(o))
    if not _AB: _AB.append(Deep(o.lib))
    _AB[0].draw(o, e); hull.shoal(o, e, (-34, -98, -96), 260, (10, 4, 10), 3, 1.0); hull.shoal(o, e * .8 + 5, (30, -62, -120), 240, (14, 5, 9), 8, 1.1)
UPL = lambda e: float(np.interp(e, [0, .5, 3.2, TOUCH, TOUCH + .5, TOUCH + 2.2, 9., 13.], [.010, .10, .23, .21, .24, .50, .70, .84]))      # how much light is left, and how it comes back
def black(e, warm=0., expo=1.55, sun=1., **g):
    """The same blue water as before, a long way further down: the bars of light still reach it, hardly anything else does."""
    w = hull.deep_(e, exposure=expo, **g); up = UPL(e); w["sky"]["sunCol"] = [25 * .40 * sun * up, 20.5 * .42 * sun * up, 15.5 * .48 * sun * up] if "sunCol" in w["sky"] else w["sky"].get("sunCol"); f = w["frame"]; f.update(fogD=.0036, waterAbs=[.0026, .0021, .0017], fogCol=[.10, .46, .86], fogAmb=[.00015 * up, .0009 * up, .0028 * up], deep=[.0003 * up, .0022 * up, .0060 * up], caustic=.9); w["grade"].update(contrast=1.44, sat=1.40, vig=.60); return w
def snow(o, c, e): hull.motes(o, c, e, 1500, 34); hull.motes(o, c + V(3, 1, 2), e * .8 + 9, 700, 12)
def leak(o, e, H, n=420):
    """Air still leaves the body, in threads."""
    r = np.random.default_rng(4); ph = r.random(n) * 3.; a = (e + 6 - ph) % 3.; k = r.integers(0, 3, n); S_ = np.array([(.62, .1, -.5), (-.5, -.5, .1), (.1, .55, -.6)]); p = np.einsum("ij,nj->ni", H[:3, :3], S_[k]) + H[:3, 3]; p = p + np.stack([.16 * np.sin(a * 5 + k) + .25 * a * (r.random(n) - .5), 2.2 * a, .16 * np.cos(a * 4.3 + k) + .25 * a * (r.random(n) - .5)], 1); s = .035 * (r.random(n) ** 3 * 2 + .3) * np.clip(a * 5, 0, 1) * np.clip((3 - a) * 2, 0, 1) * (r.random(n) < np.interp(e, [0, 3, 8], [1, .4, .2])) + 1e-5; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1
    for i in range(3): M[:, i, i] = s
    M[:, :3, 3] = p; o.many("bub", M)
def wet(r, e, c): return dict(**r, **hull.roof(200 + e, c[0], c[2]), hide=BED)
def spread(e): return .62 * (1 - sm((e - 13.0) / 1.3)) + .012 * np.sin(e * 1.3)
def big(o, e, petals=0., iris=.7, lid=None, glow=None, **k):
    X = lift(e); p = X[:3, 3]; R = Rot.from_matrix(X[:3, :3]).as_euler("YXZ"); g = float(np.clip((e - 7.5) / 1.6, 0, 1)); r = TI.giant(o, e, p, *R, petals=petals, iris=iris, lid=lid or (.12, .06), glow=g if glow is None else glow, wings=max(spread(e), 0.), flap=.05 + .05 * np.sin(e * .8), asm=asm(o, e), inner=lambda o_, C: small(o_, C, e), claws=.65, **k)
    if e >= C3: glass(o, r["head"], e + 42., g)      # the dome is on before the hull comes
    return r, X @ S(Z)
def warm(H, k, r=2.2):
    """Its light in the water."""
    c = pt(H, 0, 0, 1.25); return [(c + H[:3, 2] * (.9 * m), r * (.5 + .5 * m), (1.0, .66, .28), .10 * k / (1 + m), 1.2) for m in range(5)]

# ---- the shots ---------------------------------------------------------------------------------------------------------------------------------
def spread_(e): a = e - TOUCH; return 0. if a <= 0 else (1 - np.exp(-1.5 * a)) * (1 + .10 * np.sin(5. * a) * np.exp(-1.2 * a))
def dawn(o, e, B):
    """The petal's gold goes into the eye, and comes out again over everything that is left."""
    k = spread_(e); a = max(e - TOUCH, 0)
    if k > 0:
        o.light(pt(B, .05, .05, 1.9), .16, AMBER * 9 * k)
        for m, d in enumerate(((3.4, 1.2, 3.2), (-3.6, -.6, 2.6), (.4, -3.2, 2.2), (-1.2, 3.8, 1.2))): o.light(pt(B, *(np.array(d) * (.55 + .75 * k))), .5, AMBER * 26 * k * sm((a - .10 * m) / .6))
        for m, d in enumerate(((-13, -6, -13), (12, -9, -15), (0, -15, 2))): o.light(pt(B, 0, 0, 0) + V(*d) * (.6 + .4 * k), .8, AMBER * 420 * sm((a - .30 - .12 * m) / 1.1))      # it goes on into the reef
def halo(e, B):
    k = spread_(e); c = pt(B, 0, 0, 1.2); return [(c + B[:3, 2] * .5 * m, (.55 + .42 * m) * (.35 + 1.4 * k), (1.0, .64, .24), .055 * k / (1 + .7 * m), 1.3) for m in range(5)] if k > 0 else NOP
@shot("the dark", 0., C1, "reef")
def g1(o, t, T_):
    """It sinks, and all it was sinks with it."""
    e = t; H = heart(e); B = small(o, H, e); deep(o, e); wreckage(o, e, H); snow(o, H[:3, 3], e); leak(o, e, B); h = H[:3, 3]
    c = h + path3(t, [(0, (-7.6, 4.6, 12.6)), (1.6, (-4.6, 2.4, 9.8)), (3.2, (-1.7, .9, 7.0))]); a = h + path3(t, [(0, (1.6, -1.2, 0)), (1.6, (.6, -.3, 0)), (3.2, (.1, .05, 0))])
    o.light(h + V(-2.5, 11, 1.), .9, V(.36, .80, 1.15) * 74 * sm(t / 1.1)); o.light(pt(B, 0, 0, 1.25), .10, AMBER * 1.6 * max(at(GLOW, e), 0)); return wet(dict(cam=hull.look_(c, a, key(t, (0, 46), (3.2, 40)), B[:3, 3], .02, e, .004, 1.1), puffs=puffs(NOP), **black(e)), e, h)
@shot("one petal", C1, C2, "reef")
def g2(o, t, T_):
    """The eye is out. Something golden comes down, and touches it."""
    e = C1 + t; H = heart(e); B = small(o, H, e); deep(o, e); wreckage(o, e, H); snow(o, H[:3, 3], e); leak(o, e, B); q = petal(o, e); h = H[:3, 3]; k = np.clip(at(GLOW, e) - .05, 0, 1.3) * sm((e - TOUCH) * 3)
    c = h + path3(t, [(0, (2.7, .75, 4.7)), (1.6, (2.1, .55, 4.1)), (2.6, (1.5, .5, 4.5))]); a = h + path3(t, [(0, (.15, .75, .4)), (1.7, (.05, .14, .6)), (2.6, (0, .05, .5))])
    o.light(h + V(-2.5, 11, 1.), .9, V(.36, .80, 1.15) * 62); dawn(o, e, B); return wet(dict(cam=hull.look_(c, a, key(t, (0, 38), (2.6, 42)), pt(B, 0, 0, .9), .03, e, .004, 1.1), puffs=puffs(halo(e, B)), **black(e)), e, h)
def lamps(o, e, X, k=1.):
    """Blue from above, and its own gold from inside."""
    c = X[:3, 3]; o.light(c + V(-46, 66, 30), 9., V(.34, .86, 1.25) * 5 * k); o.light(c + V(40, 24, -52), 7., V(.30, .80, 1.25) * 4 * k); g = sm((e - 6) / 2.5); o.light(pt(X, 0, .35, -.2), 1.2, AMBER * 14 * g); o.light(pt(X, 0, -.30, .8), .9, AMBER * 10 * g)
def silt(o, e, X): return [(pt(X, *C), 9., (.30, .62, .80), .010, 1.) for C in ((-3, -5, 1), (3, -5.5, -1), (0, -6, 0))]
@shot("the heart", C2, C3, "reef")
def g3(o, t, T_):
    """Ring by ring something closes round it. Each piece turns until it fits."""
    e = C2 + t; r, X = big(o, e); H = heart(e); h = H[:3, 3]; deep(o, e); wreckage(o, e, H); snow(o, h, e); sparks(o, e, X); lamps(o, e, X, .8); dawn(o, min(e, 99.), H)
    c = h + path3(t, HEARTCAM); a = h + path3(t, [(0, (0, .1, 0)), (1.3, (0, 0, -1)), (2.6, (-.6, -.8, -3))])
    return wet(dict(cam=hull.look_(c, a, key(t, (0, 42), (2.6, 44)), h, .02, e, .004, 1.2), puffs=puffs(warm(H, .8, 2.)), **black(e, sun=1.7, expo=1.75)), e, h)
@shot("the boat, the wheels", C3, C4, "reef")
def g4(o, t, T_):
    """Keel, ribs, planks lapped over each other from the bow; the wheels press in at the sides."""
    e = C3 + t; r, X = big(o, e); H = heart(e); deep(o, e); snow(o, X[:3, 3] + V(20, 0, 20), e); sparks(o, e, X); lamps(o, e, X)
    c = pt(X, *path3(t, [(0, (4.6, -2.3, 5.4)), (1.2, (6.3, -2.2, 3.4)), (2.3, (7.4, -1.5, 1.2))])); a = pt(X, *path3(t, [(0, (.2, .5, .9)), (1.2, (.1, -.2, .2)), (2.3, (0, -.3, -.1))]))
    return wet(dict(cam=hull.look_(c, a, key(t, (0, 46), (2.3, 50)), a, .02, e, .004, 1.3), puffs=puffs(warm(H, .8, 3.) + silt(o, e, X)), **black(e, sun=1.7, expo=1.75)), e, a)
@shot("long legs, wings", C4, C5, "reef")
def g5(o, t, T_):
    """From below: the chains run up out of the dark, link after link, and it grows down to the floor and up to the light."""
    e = C4 + t; r, X = big(o, e); H = heart(e); deep(o, e); snow(o, X[:3, 3] + V(30, -20, 40), e); sparks(o, e, X); lamps(o, e, X, 1.1)
    c = X[:3, 3] + path3(t, [(0, (66, -30, 34)), (1.2, (62, -34, 62)), (2.3, (50, -32, 80))]); a = X[:3, 3] + path3(t, [(0, (0, -6, 0)), (1.2, (0, -12, 0)), (2.3, (0, -9, 0))])
    return wet(dict(cam=hull.look_(c, a, key(t, (0, 58), (2.3, 64)), a, .0, e, .004, 1.3), puffs=puffs(warm(H, 1., 5.) + silt(o, e, X)), **black(e, sun=1.7, expo=1.75)), e, a)
OPEN = 12.95
def opened(e): return np.array([sm((e - OPEN - .030 * (j * 5 % 23)) / .62) * (1 + .06 * np.exp(-max(e - OPEN - .6 - .03 * (j * 5 % 23), 0) * 5) * np.sin(max(e - OPEN - .6, 0) * 12)) for j in range(23)])
@shot("the flower opens", C5, C6, "reef")
def g6(o, t, T_):
    """The gold opens round its face. It looks up, and the jets take."""
    e = C5 + t; j = sm((e - 13.45) / .5); r, X = big(o, e, petals=opened(e), iris=mix(.5, .95, sm((e - 13.1) / .6)), lid=(mix(.75, .05, sm((e - 13.05) / .55)), mix(.5, .03, sm((e - 13.05) / .55))), look=(0., .10 * sm((e - 13.2) / .8)), jets=j, glow=mix(1., 1.7, j)); E = r["head"]; deep(o, e, False); snow(o, r["eye"] + V(6, 0, 20), e); lamps(o, e, X, 1.15)
    q = heart(C5)[:3, 3]; h = lift(e)[:3, 3] - lift(C5)[:3, 3]; c = q + path3(t, [(0, (13., -2.5, 33.)), (.6, (10., -4., 37.)), (1.2, (6., -5.5, 43.))]) + h * .55; a = q + h * .92 + V(0, 1.2, 0)
    L = warm(E @ S(Z), 1., 6.) + [(n + d * (6 + 9 * m), 4 + 3 * m, (1., .80, .5), .10 * j / (1 + .5 * m), 1.) for n, d in r["nozzles"] for m in range(4)]
    return wet(dict(cam=hull.look_(c, a, key(t, (0, 48), (1.2, 56)), r["eye"], .0, e, .004 + .006 * j, 2.), puffs=puffs(L), **black(e, sun=1.7, expo=1.75)), e, a)

# ---- it rises ------------------------------------------------------------------------------------------------------------------------------------
ZG = CB + 150.; LAND = 17.30; SHO_Y = lambda x, z: float(np.asarray(FL.Hfar(x, z)))
def feet0():
    F = [V(XB - s[0] * Z, 0, ZG - s[2] * Z) for s in TI.STANCE]; return [V(f[0], SHO_Y(f[0], f[2]) + .25, f[2]) for f in F]
BASE = SHO_Y(XB, ZG) + TI.FLOOR * Z
def ground(e):
    """Body centre, feet and turn while it comes in. It faces the beach."""
    F = feet0(); d = LAND - e; z = 15. * sm(d / 1.7) + .35 * max(-d, 0) * 0; k = np.exp(-max(-d, 0) * 3.2) * np.sin(max(-d, 0) * 5.0) if d < 0 else 0.; p = V(XB - 3.0 * sm(d / .8) + 1.2 * np.sin((e - SEC) * .8) * sm((e - 16.9) / .8), BASE - 1.6 - 3.4 * k + 1.4 * sm(d / .7), ZG + z); u = np.clip(1 - d / 1.25, 0, 1); f = F[0] + V(0, 1, 0) * (24. * np.sin(np.pi * min(u, 1)) ** .85 * (1 - .25 * u) if u < 1 else 0) + V(0, 0, 1) * 21. * (1 - ease(u)); F = [f, F[1], F[2], F[3]]
    return p, F, dict(yaw=np.pi, pitch=.035 - .03 * k, roll=.0118 + .030 * sm(d / .8) - .02 * k, look=(.03 * np.sin((e - SEC) * .7), -.162 + .05 * k), claws=(mix(.25, .85, sm(d / .35)), .25, .25, .25))
def last(e=SEC):
    """The pose of the hand-over: giant(o, e, **last())."""
    p, F, k = ground(e); return dict(p=p, feet=F, wings=0., petals=1., iris=.8, lid=(.12, .06), glow=1.15, jets=0., **k)
RISE0 = 14.65; ZR = CB + 222.
def rise(e):
    a = max(e - 14.0, 0); y = np.interp(e, *_RY) ; return V(XB - 30, y, ZR - 7 * a), dict(yaw=np.pi - .18 + .05 * a, pitch=-.16 + .07 * a, roll=.05 * np.sin(e * 1.3), look=(.10 - .06 * a, .12 - .10 * a), petals=mix(.45, 1., sm((e - 15.2) / 1.1)), iris=.9, lid=(.05, .03), glow=1.35, wings=0., jets=.55 * np.exp(-max(e - 15.4, 0) * 2.5))
_t = np.linspace(13.5, 17., 141); _RY = (_t, np.interp(_t, [13.5, 14.1, 14.5, 14.85, 15.45, 16.4, 17.], [SEA - 44, SEA - 38, SEA - 33, SEA - 22, SEA + 3, SEA + 42, SEA + 52]))
from scipy.ndimage import gaussian_filter1d as _gf
_RY = (_t, _gf(_RY[1], 7, mode="nearest"))
def shed(o, e, pose, n, seed, life, t0, size=.085, fall=9.8, k=1.):
    """Water running off a body as big as a hill: it takes its time."""
    C = np.array([c for g, c in centres(o.lib, 0.).items() if g[0] not in ("heart", "ring", "iris", "petal", "brow", "neck")]); r = np.random.default_rng(seed); ph = r.random(n) * life; b = np.floor((e - ph) / life) * life + ph; w = np.where(np.isin(np.arange(len(C)), np.argsort(-C[:, 1])[:60]), 2.5, 1.); ix = r.choice(len(C), n, p=w / w.sum()); d = r.normal(size=(n, 3)); P = np.zeros((n, 3)); v = np.zeros((n, 3)); kk = np.round(b * 20).astype(int)
    for q in np.unique(kk):
        m = kk == q; X0, X1 = pose(q / 20), pose(q / 20 - .05); P[m] = (C[ix[m]] + d[m] * .20) @ X0[:3, :3].T + X0[:3, 3]; v[m] = (P[m] - ((C[ix[m]] + d[m] * .20) @ X1[:3, :3].T + X1[:3, 3])) / .05
    a = np.where((b > t0) & (P[:, 1] > SEA + .5) & (r.random(n) < k * np.exp(-np.maximum(b - t0 - .8, 0) / 2.2)), e - b, -1.); y = P[:, 1] + v[:, 1] * a * .6 - .5 * fall * a * a; a = np.where(y < SEA - .2, -1., a); SY.flecks(o, "drop", b, a, P, v * [.6, .6, .6] + d * .8, fall, size, life, r, drag=.15, stretch=.07, tint=(1.05, 1.16, 1.26))
def falls(o, e, pose, t0, n, seed, k=1., life=2.6, size=.62):
    """Long falls: every edge of the body has its own, it runs for a while, thins to strands, tears. Seldom from the face."""
    C = [(g, c) for g, c in centres(o.lib, 0.).items() if g[0] in ("frame", "plank", "hip", "wing", "jet", "leg", "shell") and not (g[0] == "leg" and g[2] > 9)]; r = np.random.default_rng(seed); src = np.array([c for g, c in C]) + r.normal(size=(len(C), 3)) * .10; q = r.random(len(C)); w = np.where(np.array([g[0] for g, c in C]) == "leg", .5, 1.4) * (.15 + q ** 2); ix = r.choice(len(C), n, p=w / w.sum()); ph = r.random(n) * life; b = np.floor((e - ph) / life) * life + ph; P = np.zeros((n, 3)); v = np.zeros((n, 3)); kk = np.round(b * 20).astype(int); d = r.normal(size=(n, 3)) * [.10, .03, .10]
    for m_ in np.unique(kk): m = kk == m_; X0, X1 = pose(m_ / 20), pose(m_ / 20 - .05); L = src[ix[m]] + d[m]; P[m] = L @ X0[:3, :3].T + X0[:3, 3]; v[m] = (P[m] - (L @ X1[:3, :3].T + X1[:3, 3])) / .05
    a = np.where((b > t0) & (P[:, 1] > SEA + 1) & (r.random(n) < k * np.exp(-np.maximum(b - t0 - 1.2, 0) / 2.4)), e - b, -1.); a = np.where(P[:, 1] + v[:, 1] * a * .5 - 4.9 * a * a < SEA + .5, -1., a); FL.flecks(o, "ti_strand", b, a, P, v * [.5, .5, .5] + r.normal(size=(n, 3)) * .25, 9.8, size, life, r, mat=FOAM, drag=.05, stretch=.42)
def smoke(e, pose, t0, k=1., seed=2, n=26):
    """The fine water that stays behind in the air."""
    r = np.random.default_rng(seed); L = []; C = [(-1.0, .1, 1.), (1.0, .1, 1.), (-1.1, 0, -.9), (1.1, 0, -.9), (0, -.6, 0), (0, .2, -1.6), (-.6, .2, -2.6), (.6, .2, -2.6)]
    for m in range(n):
        lf = 1.7; ph = r.random() * lf; b = np.floor((e - ph) / lf) * lf + ph; a = e - b; c = C[m % 8]; w = r.normal(size=3) * 2.5
        if b < t0: continue
        p = pt(pose(b), *c) + w; y = p[1] - 4.2 * a * a - 1.5 * a; L.append((V(p[0] + 1.5 * a, max(y, SEA + 2), p[2]), 3.2 + 4.5 * a, (.90, .95, 1.), .050 * k * np.sin(np.pi * min(a / lf, 1)) * np.exp(-max(e - t0 - 1.5, 0) * .35), 1.2))
    return L
def mat_(p, k): return T(*p) @ Ry(k["yaw"]) @ Rx(k["pitch"]) @ Rz(k["roll"]) @ S(Z)
_ut = np.linspace(C6 - 1, RISE0 + 3, 900); _UP = (_ut, _gf(np.interp(_ut, [C6 - 1, C6 - .1, RISE0 - .05, RISE0 + .25, RISE0 + .9, RISE0 + 1.8], [13., 13., 25.6, 25.6, 9., 0.]), .13 / (_ut[1] - _ut[0]), mode="nearest"))      # it never stops moving at the top
def bulge(e):
    """First the sea is lifted, a hill of it. Then it splits over the crown and slides off, in tongues."""
    p, k = rise(e); cx, cz = p[0], p[2] - 6.; a = e - RISE0
    def ex(X, Z_):
        dx, dz = (X - cx) / 1.25, Z_ - cz; r = np.hypot(dx, dz); th = np.arctan2(dz, dx); n = worlds.noise(np.stack([X * .06, Z_ * .06, 0 * X + e * .5], -1)); q = max(a, 0); up = float(np.interp(e, *_UP)); y = up * np.exp(-(r / 36) ** 2.4) * (1 + .14 * n) - .22 * up * np.exp(-((r - 62) / 20) ** 2); R = 30 + 15 * q; y = y + 6.5 * np.exp(-.45 * q) * sm(q / .5) * np.exp(-((r - R) / 8.5) ** 2) * (1 + .35 * n) - 4. * sm(q / .6) * np.exp(-(r / 20) ** 2) * np.exp(-.4 * q)
        n2 = worlds.noise(np.stack([X * .33, Z_ * .33, 0 * X + 7. + e * .7], -1)); n3 = worlds.noise(np.stack([X * .95, Z_ * .95, 0 * X + 3. + e], -1)); lace = np.clip(.50 - 1.5 * np.abs(n2 + .45 * n3) + .5 * n, 0, 1); run = worlds.noise(np.stack([np.cos(th) * 7, np.sin(th) * 7, r * .035 - e * 1.6], -1)); st = np.clip(run * 3.0 + .6 * n3 + .3 * n2 + .02, 0, 1) * np.exp(-((r - 26) / 17) ** 2) * np.clip((up - 6) / 10, 0, 1)
        fo = 1.2 * np.exp(-((r - R * .9) / (6 + 6 * q)) ** 2) * sm(q / .42) * lace + 1.1 * np.exp(-(r / (22 + 7 * q)) ** 2) * sm(q / .42) * np.clip(lace * .8 + .55 * np.exp(-(r / 24.) ** 2), 0, 1) + 1.05 * st; return y, np.clip(fo, 0, 1.25) - 4., np.clip(.15 * np.clip((y - 1) / 34., 0, 1) ** .7 * (1 + 1.3 * n + .9 * n2 + 1.2 * run), 0, 1)
    return ex
def mist(c, a, n, R, sp, sz, dn, up=3.): return [(c + V(np.cos(m * TAU / n + .3 * (m % 3)) * (R + sp * (1 - np.exp(-1.3 * a))) * (.8 + .1 * (m % 4)), 2 + up * a * (1 + .4 * (m % 3)), np.sin(m * TAU / n + .3 * (m % 3)) * (R + sp * (1 - np.exp(-1.3 * a)))), sz * (1 + 1.1 * a), (.92, .96, .99), dn * min(a * 7, 1) * np.exp(-1.0 * a), 1.1) for m in range(n)]
def crownjets(o, e, t0, c, n, seed, r0, vo, vu, sz, life, sp=.25):
    r = np.random.default_rng(seed); an = r.uniform(0, TAU, n); j = 1 + .5 * np.sin(an * 7 + seed) * np.sin(an * 3 + 2.); o_ = r.uniform(.15, 1, n) * vo * j; u = r.random(n) ** .8 * vu * (.5 + .5 * j); b = t0 + r.random(n) * sp; q = c + np.stack([np.cos(an) * r0, 0 * an + .6, np.sin(an) * r0], 1); SY.flecks(o, "drop", b, e - b, q, np.stack([np.cos(an) * o_, u, np.sin(an) * o_], 1), 9.8, sz, life, r, drag=.12, stretch=.055, tint=(1.05, 1.16, 1.28))
try: from . import broken
except ImportError: broken = None
def build(world):
    """A strand of falling water: some twenty threads, thick at the head, torn at the tail. z is the way it falls."""
    r = np.random.default_rng(3); ms = []
    for q in range(22): x, y = r.normal(size=2) * [.42, .13]; z0, L = r.uniform(-.55, .1), r.uniform(.5, 1.1); z = np.linspace(0, 1, 9); ms.append(tube(np.stack([x + .05 * np.sin(z * 5 + q), y + .04 * np.sin(z * 7 + 2 * q), z0 + L * z], 1), r.uniform(.012, .040) * np.clip(np.sin(np.pi * np.clip(z * .9 + .08, 0, 1)), .12, 1), 5))
    tt = np.linspace(0, 1, 40); prof = [(mix(.52, 1.0, q), .05 * np.sin(np.pi * q) - .02 * q) for q in tt]
    def leaf(u, v): w = 1.34 * (1 - v) + .04; return np.stack([(u - .5) * 2 * w * 1.12, -4.02 * v, .16 * (1 - ((u - .5) * 2) ** 2) + .5 * v], -1)
    ring = lambda a, z, n, w: tube(np.array([(a * np.cos(q), a * np.sin(q), z) for q in np.linspace(0, TAU, n)]), np.full(n, w), 8)
    return dict(ti_strand=(join(*ms), FOAM), g_iris=(lathe(prof, 160, 0.), IRIS), g_rim=(join(ring(.52, .012, 90, .016), ring(1., .01, 120, .03)), GUN), g_leaf=(sheet(leaf, 12, 16, .05), GUN))
try: from . import surge as SG_
except ImportError: SG_ = None
def shore_(o, r):
    if not worlds.LITE[0]:      # F's wave is gone: say so, or the last one stays in the picture
        if SG_: r["dyn"]["surge"] = SG_.HID
        try: from . import wave; r["dyn"] = {**wave.park(), **r["dyn"]}
        except ImportError: pass
    if broken and "stumps" in o.lib: broken.add(o); r["hide"] = broken.HIDE
    return r
class Fine:
    """Thrown water may not cover more than a small angle, however near the lens it comes."""
    def __init__(s, o, c, k=.022): s.o, s.lib, s.c, s.k = o, o.lib, np.asarray(c, float), k
    def many(s, name, M, mat=None, tint=(1, 1, 1), **kw): z = np.linalg.norm(M[:, :3, 0], axis=1); d = np.linalg.norm(M[:, :3, 3] - s.c, axis=1); M = M.copy(); M[:, :3, :3] *= np.minimum(1, s.k * d / np.maximum(z, 1e-9))[:, None, None]; s.o.many(name, M, mat=mat, tint=tint, **kw)
def glass(o, M, h, k=1.):
    """The eye of part H (giant.glass): a ring of amber fire round a deep pupil, under a dome of glass."""
    o.add("g_iris", M @ T(0, 0, .655) @ Rz(.05 * np.sin(h * .8)) @ S(.745, .745, .74), tint=V(1., .36, .045) * 1.05 * k, seed=.2); o.add("g_rim", M @ T(0, 0, .655) @ S(.745)); o.add("cornea", M @ T(0, 0, .70) @ S(1.36))
def shutters(o, r, jets):
    """giant.shutters: the jets close when they are not needed."""
    j = float(np.clip(1 - jets / .12, 0, 1)) ** .5
    for s, (p, d) in enumerate(r["nozzles"]):
        d = nrm(np.asarray(d)); M = look(p - d * .5, d, (0, 1, 0))
        for i in range(9): o.add("g_leaf", M @ Rz(i * TAU / 9 + s * .2) @ T(0, 0, -.04 * (i % 3)) @ T(0, 4.0, 0) @ Rx(.10) @ S(1, 1e-3 + j, 1), tint=(.10, .095, .09), seed=.11 * i)
@shot("the sea opens", C6, C7, "flyland")
def g7(o, t, T_):
    """The lens is a swimmer's. The horizon lifts, tears, and what comes out of it goes up and up, past the top of the picture."""
    e = C6 + t; p, k = rise(e); r = TI.giant(o, e + 42., p, **k); pose = lambda q: mat_(*rise(q)); a = max(e - RISE0, 0); f = V(p[0], SEA, p[2] - 6); glass(o, r["head"], e + 42.); shutters(o, r, k["jets"]); falls(o, e, pose, RISE0, 15000, 11, 1., size=.60)
    FL.flock(o, e, V(XB - 40, SEA + 32, ZR + 14), 46, (44, 7, 22), (4, 1.6, -5), 18, .85, RISE0 - .35)
    c = V(XB + 8, SEA, CB + 158) + path3(t, [(0, (0, 4.6, 0)), (1.1, (-2.5, 4.8, -3)), (2.2, (-7, 6.6, -9))]); at_ = path3(t, [(0, V(XB - 27, SEA + 11, ZR)), (.7, V(XB - 28, SEA + 15, ZR - 4)), (1.4, V(XB - 28, SEA + 22, ZR - 9)), (2.2, V(XB - 27, SEA + 25, ZR - 14))]); q = np.exp(-a * 1.2) * (a > 0)
    w_ = Fine(o, c); shed(w_, e, pose, 14000, 3, 2.2, RISE0, size=.12, k=.8)
    for m, (r0, vo, vu, sz, sp) in enumerate(((26, 7, 15, .15, .5), (30, 11, 10, .14, .8))): crownjets(w_, e, RISE0 + .02, f, 9000, 40 + m, r0, vo, vu, sz, 3.5, sp)
    return shore_(o, FL.out(dict(cam=hull.look_(c, at_, key(t, (0, 58), (2.2, 60)), at_, .0, e, .003 + .007 * q, 3.), water=_oc.fields(242. + e), puffs=puffs((mist(f, a, 18, 26, 22, 6., .030, 2.) + smoke(e, pose, RISE0, 1.)) if a > 0 else NOP), **hull.dusk(142. + e)), **({} if worlds.LITE[0] else dict(swell=FL.swell(242. + e, XB - 18, CB + 188, bulge(e))))))
def step(e):
    a = max(e - LAND, 0); f = feet0()[0]; F = ground(e)[1]
    def ex(X, Z_):
        y = 0 * X; fo = 0 * X; n = worlds.noise(np.stack([X * .2, Z_ * .2, 0 * X + e * .6], -1))
        for i, q in enumerate(F):
            r = np.hypot(X - q[0], Z_ - q[2])
            if q[1] < SEA + 1: fo = fo + .8 * np.exp(-((r - 4.5) / 3.) ** 2) * (.7 + .6 * n)
        r = np.hypot(X - f[0], Z_ - f[2]); R = 7 + 19 * a; g = min(a * 9, 1); y = y + g * (4.4 * np.exp(-1.0 * a) * np.exp(-((r - R) / 3.4) ** 2) * (1 + .3 * n) - 3.0 * np.exp(-(r / 7.) ** 2) * np.exp(-1.6 * a)); fo = fo + g * (1.2 * np.exp(-((r - R * .85) / 4.5) ** 2) + .9 * np.exp(-(r / (R * .8)) ** 2) * (.6 + .7 * n)); return y, np.clip(fo, 0, 1.25), np.clip(y * .2, 0, 1)
    return ex

def afloat(sw, c, over):
    """The lens floats: it goes up and down with the water it is in, and is never under it."""
    p = np.asarray(sw["p"], float).reshape(-1, 3); d2 = (p[:, 0] - c[0]) ** 2 + (p[:, 2] - c[2]) ** 2; k = d2 < 90; w = np.exp(-d2[k] / 14.); y = p[k, 1]; m = (w * y).sum() / w.sum(); return V(c[0], max(c[1], m + over + .5 * max(float(y[d2[k] < 9].max()) - m, 0)), c[2])
_SW = {}
def sea8(e):
    k = round(e, 4)
    if k not in _SW: _SW.clear(); _SW[k] = FL.swell(242. + e, XB + 14, CB + 120, step(e))
    return _SW[k]
@shot("the foot", C7, SEC, "flyland")
def g8(o, t, T_):
    """In the shallows. First its shadow, then the foot, as big as the machine that started all this many times over; then the water it threw; then who it belongs to."""
    e = C7 + t; k = last(e); r = TI.giant(o, e + 42., **k); pose = lambda q: mat_(ground(q)[0], ground(q)[2]); falls(o, e, pose, 13., 12000, 5, 1., size=.55); glass(o, r["head"], e + 42.); shutters(o, r, k["jets"]); f = feet0()[0]; a = max(e - LAND, 0); w = V(f[0], SEA + .3, f[2])
    c = V(f[0] - 7, SEA, f[2] - 31) + path3(t, [(0, (0, 2.9, 0)), (.75, (.8, 2.9, .4)), (1.1, (1.2, 4.6, -1.)), (1.6, (.5, 6.0, -5.))]); sw_ = sea8(e); c = afloat(sw_, c, 1.9); L = pt(r["head"], 0, 0, .5); at_ = path3(t, [(0, f + V(-1, 24, 3)), (.45, f + V(-1, 17, 2)), (.75, f + V(-1, 14, 2)), (1.15, f + V(-3, 25, 3)), (1.6, mix(f + V(0, 38, 4), L, .55))]); q = np.exp(-a * 3.) * (a > 0)
    w_ = Fine(o, c); shed(w_, e, pose, 9000, 5, 2.4, 14., .12, k=1.4)
    for m, (r0, vo, vu, sz, sp) in enumerate(((6.5, 14, 19, .15, .12), (8, 20, 9, .13, .15), (5, 5, 25, .14, .15))): crownjets(w_, e, LAND - .05, w, 9000, 60 + m, r0, vo, vu, sz, 3.6, sp)
    foot_spray(w_, e, w)
    return shore_(o, FL.out(dict(cam=hull.look_(c, at_, key(t, (0, 62), (.8, 63), (1.6, 78)), at_, .0, e, .003 + .015 * q, 5.), water=_oc.fields(242. + e), puffs=puffs((mist(w, a, 16, 7, 14, 3.2, .10, 3.) if a > 0 else []) + smoke(e, pose, 13., .7)), **hull.dusk(142. + e)), **({} if worlds.LITE[0] else dict(swell=sw_))))
def foot_spray(o, e, w):
    """The crown itself: big torn rags of white water, low and wide, in tongues."""
    n = 2600; r = np.random.default_rng(77); an = r.uniform(0, TAU, n); j = 1 + .5 * np.sin(an * 7 + 1) * np.sin(an * 3 + 2.); vo = r.uniform(3, 15, n) * j; vu = r.uniform(3, 21, n) * (.55 + .45 * j); b = LAND - .04 + r.random(n) * .16; SY.flecks(o, "drop", b, e - b, w + np.stack([np.cos(an) * 6, 0 * an, np.sin(an) * 6], 1), np.stack([np.cos(an) * vo, vu, np.sin(an) * vo], 1), 9.8, .42, 3., r, drag=.2, stretch=.06, keep=1., cap=3.2)
