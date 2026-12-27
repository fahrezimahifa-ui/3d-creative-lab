"""The giant: the same small machine grown up, wearing everything it has been. A boat for a breast, wheels for hips, its legs, its wings, and gold petals round the face.
Drawn in head radii (y up, z ahead) and scaled by SIZE. The small one sits, at its true size, in the middle of the eye.

build(world) adds its own parts. giant(o, t, p, ...) draws it and says where head, eye, feet, nozzles and wing tips are.
asm(group) -> 4x4 (in head radii, applied before the body frame) or None lets the rebuild move or hide every group: see GROUPS."""
import numpy as np
from .direct import *
from .mesh import *
from .parts import *
from . import parts as P_, mech
from .rover import LK, LINK, N as NW, C0, RC, TH
SIZE = 7.6; FLOOR = 6.75      # one head radius in metres; height of the body centre over the soles, standing
TILT = [0.]      # turns the open wing about its span, so it can show its feathers to a camera ahead or behind
CORE_ = 1 / SIZE; NL = 17; NW_ = 15; E_ = 1e-4
BIG = {PORC: TPORC, ORANGE: TORANGE, GUN: TSTEEL, BRASS: TBRASS, COPPER: TBRASS, SAIL: TSAIL}
GOLD = (1.22, .66, .13); PLANK = (1.08, .86, .56)
V = lambda *a: np.array(a, float)
HIPS = [V(-1.30, -.18, .92), V(1.30, -.18, .92), V(-1.30, -.18, -1.02), V(1.30, -.18, -1.02)]; STANCE = [V(-1.95, -FLOOR, 1.95), V(1.95, -FLOOR, 1.30), V(-2.0, -FLOOR, -2.05), V(2.0, -FLOOR, -1.45)]
HEAD0 = V(0, 1.62, 2.02); SHO = V(.74, 1.02, -.30); PETALS = 23
GROUPS = "heart; ring k (0-2: eye rings); iris; skull; brow; shell k (0-4); petal k (0-22); neck; frame k (0-6); plank s k (0-1, 0-12); keel; spine; hip i; leg i j (0-16); foot i; wingdrum s; wing s j (0-14); jet s"


def build(world):
    L = {}; Ad = L.__setitem__; Y90 = Ry(np.pi / 2)
    # a leg link of a machine this size: a boxed frame round a chromed column, side rails, bolted flanges
    fr = [ring(.150, .245, 0, .055, 40, .010), ring(.150, .245, .945, 1., 40, .010), ring(.160, .205, .30, .35, 32, .006), ring(.160, .205, .65, .70, 32, .006), around(box(.050, .075, .90, .010).tf(T(.205, 0, .5)), 6, ph=.26), around(screw(.014).tf(T(.222, 0, 1.0)), 12), around(screw(.014).tf(T(.222, 0, 0.) @ Ry(np.pi)), 12)]
    Ad("ti_link", (join(*fr, *[tube([(.17 * np.cos(a), .17 * np.sin(a), .06), (.185 * np.cos(a + .52), .185 * np.sin(a + .52), .5), (.17 * np.cos(a), .17 * np.sin(a), .94)], .014, 6) for a in np.arange(6) * TAU / 6]), GUN))
    Ad("ti_core", (join(cyl(.125, 0, 1, 40, .004), *[ring(.120, .140, z, z + .02, 40, .004) for z in (.12, .22, .46, .52, .78, .88)]), CHROME))
    Ad("ti_knuck", (join(cyl(.215, -.205, .205, 56, .012).tf(Y90), *[gear(30, .235, .035, .2, 0, .010).tf(T(s * .235, 0, 0) @ Y90) for s in (-1, 1)], *[cyl(.11, .25, .31, 6, .010).tf(Ry(s * np.pi / 2)) for s in (-1, 1)], *[around(screw(.018).tf(T(.165, 0, .252)), 10).tf(Ry(s * np.pi / 2)) for s in (-1, 1)]), BRASS))
    Ad("ti_guard", (join(sheet(lambda u, v: np.stack([.33 * np.sin((u - .5) * 2.3) * (1 - .12 * v), .30 * np.cos((u - .5) * 2.3) + .05 * np.sin(np.pi * v), v * 1.02 - .03 + .10 * (u - .5) ** 2], -1), 30, 26, .030), *[box(.10, .035, .10, .010).tf(T(x, .345 - .30 * x * x * 4, z)) for x in (-.13, .13) for z in (.15, .80)]), PORC))
    Ad("ti_rail", (join(*[tube([(s * .27, -.02, .0), (s * .30, -.05, .5), (s * .27, -.02, 1.)], .022, 8) for s in (-1, 1)], *[box(.05, .10, .06, .008).tf(T(s * .275, -.02, z)) for s in (-1, 1) for z in (.12, .5, .88)]), COPPER))
    # the frames of the hull, and the keel they stand on
    a = np.linspace(-2.05, 2.05, 46); r_ = .92 + .10 * np.cos(a * 2)
    Ad("ti_frame", (join(tube(np.stack([np.sin(a) * r_, -np.cos(a) * (1.02 + .20 * np.exp(-(a / .30) ** 2)), 0 * a], 1), .052, 10), *[box(.09, .13, .20, .014).tf(T(np.sin(b) * (.92 + .10 * np.cos(2 * b)), -np.cos(b) * (1.02 + .20 * np.exp(-(b / .30) ** 2)), 0) @ Rz(b)) for b in np.linspace(-1.9, 1.9, 13)], *[tube([(s * .78, .28, 0), (s * .40, .10, 0), (s * .16, -.05, 0)], .036, 8) for s in (-1, 1)], ring(.10, .20, -.09, .09, 40, .012)), GUN))
    kz = np.linspace(-1.75, 2.05, 40); ky = lambda z: -1.26 + .11 * np.clip((z - .6) / 1.45, 0, 1) ** 2.2 * 9 + .22 * np.clip((-z - .8), 0, 1) ** 2
    Ad("ti_keel", (join(tube(np.stack([0 * kz, ky(kz), kz], 1), np.interp(kz, [-1.75, -1.3, 1.6, 2.05], [.05, .105, .105, .045]), 14), *[box(.26, .10, .12, .016).tf(T(0, ky(z), z)) for z in np.linspace(-1.4, 1.6, 11)], *[around(screw(.020).tf(T(.09, 0, .052)), 4).tf(T(0, ky(z) - .0, z) @ Rx(np.pi / 2)) for z in np.linspace(-1.4, 1.6, 11)]), BRASS))
    # hull plank: a long board, ribbed, with a metal lip and nails
    def pl(u, v): return np.stack([(u - .5) * (1 - .16 * v ** 3), v, .035 * np.sin(np.pi * u) + .10 * np.sin(np.pi * v) + .004 * np.cos(u * 40)], -1)
    Ad("ti_plank", (sheet(pl, 24, 60, .035), SAIL)); y = np.linspace(.02, .98, 30); Ad("ti_ptrim", (join(tube(np.stack([-.5 * (1 - .16 * y ** 3), y, .10 * np.sin(np.pi * y)], 1), .022, 8), *[box(1.0, .045, .05, .008).tf(T(0, q, .035 + .10 * np.sin(np.pi * q))) for q in (.04, .5, .94)], *[screw(.022).tf(T(x, q, .066 + .10 * np.sin(np.pi * q))) for x in (-.36, 0, .36) for q in (.04, .5, .94)]), BRASS))
    # the face: a deep barrel round the iris, and the gold ring the petals are hinged on
    Ad("ti_bezel", (join(lathe([(.745, .56), (.80, .70), (.93, .70), (1.00, .60), (1.02, .38), (.96, .30), (.90, .36), (.78, .36)], 128, .016, closed=True), around(box(.05, .09, .20, .012).tf(T(1.005, 0, .47)), 32), around(screw(.020).tf(T(.865, 0, .70)), 32)), BRASS))
    Ad("ti_barrel", (join(lathe([(.755, .56), (.765, .10), (.60, -.02), (.60, -.06), (.79, .06), (.79, .56)], 112, .008, closed=True), around(box(.022, .05, .42, .006).tf(T(.745, 0, .30)), 48)), GUN)); Ad("ti_back", (lathe([(.62, -.02), (.0, -.06)], 72, .004), RUBBER)); Ad("ti_glow", (lathe([(.545, .075), (.745, .11)], 128, 0), IRIS))
    def lid_(u, v): az = (u - .5) * 2.75; el = v * .46; return np.stack([.735 * np.cos(el) * np.sin(az), .735 * np.sin(el), .735 * np.cos(el) * np.cos(az)], -1)
    Ad("ti_lid", (sheet(lid_, 60, 14, .010), PORC))
    Ad("ti_ring", (join(ring(1.03, 1.17, .30, .48, 128, .016), gear(96, 1.20, .055, .92, 0, .016).tf(T(0, 0, .36)), around(cyl(.045, -.09, .09, 20, .010).tf(Y90).tf(T(1.17, 0, .50) @ Rz(np.pi / 2)), PETALS)), BRASS))
    def petal_(u, v): w = .235 * np.clip(.42 + 2.4 * v, 0, 1) * np.sqrt(np.clip(1 - np.clip((v - .42) / .58, 0, 1) ** 1.9, .002, 1)); return np.stack([(u - .5) * 2 * w, v * 1., .10 * np.sin(np.pi * v * .9) - .10 * np.abs(2 * u - 1) ** 2 * np.sin(np.pi * v) + .008 * np.cos((u - .5) * 34) * np.sin(np.pi * v)], -1)
    Ad("ti_petal", (sheet(petal_, 40, 60, .022), PORC)); Ad("ti_pspar", (join(tube(np.array([(0, 0, -.03), (0, .4, .055), (0, .86, .04)]), np.array([.032, .024, .008]), 8), *[tube([(0, q, .03), (s * .13, q + .13, .02)], .009, 6) for q in np.linspace(.12, .66, 7) for s in (-1, 1)], cyl(.040, -.13, .13, 20, .006).tf(Y90)), GUN))
    Ad("ti_jet", (join(lathe([(.36, -.55), (.44, -.50), (.47, -.05), (.60, .42), (.575, .44), (.43, .02), (.36, -.02)], 96, .010, closed=True), around(box(.030, .09, .50, .010).tf(T(0, .535, .17) @ Rx(-.22)), 24), ring(.40, .52, -.30, -.18, 72, .012), around(tube([(.46, 0, -.42), (.56, 0, -.20), (.53, 0, .05)], .020, 6), 12)), GUN)); Ad("ti_jetin", (join(around(leaf(.40, .15, .014, .2, 20, 8).tf(T(0, .02, -.05) @ Rx(-np.pi / 2) @ Rz(.5)), 14), ball(.12, 3)), COPPER))
    return L


class Pen:
    """Adds parts in head radii; a group may be moved, or missing."""
    def __init__(s, o, X, asm, ds=1.): s.o = o; s.X = X; s.asm = asm; s.lib = o.lib; s.G = np.eye(4); s.on = True; s.ds = ds
    def group(s, *g):
        m = s.asm(g) if s.asm else np.eye(4); s.on = m is not None; s.G = s.X @ m if s.on else None; return s.on
    def add(s, name, M, mat=None, tint=(1, 1, 1), ds=None, seed=None):
        k = s.lib[name][1] if mat is None else mat; big = BIG.get(k, k); W = s.G @ M if s.on else s.X @ T(0, -300, 0) @ S(E_); z = np.linalg.norm(M[:3, 2]); s.o.add(name, W, big, tint, (30. * z if big >= TPORC and big != RUST else 6.) * s.ds if ds is None else ds, seed)
    def light(s, p, r, c):
        if s.on: s.o.light((s.G @ np.array([*p, 1.]))[:3], r * SIZE, np.asarray(c, float))
    def at(s, *p): return (s.X @ np.array([*p, 1.]))[:3]


def curve(H, P, L, pole, n):
    """n links of nearly equal length from hip to ankle, bent once, softly."""
    d = np.linalg.norm(P - H); K = ik(H, P, max(L, d * 1.022) * .47, max(L, d * 1.022) * .53, pole); u = np.linspace(0, 1, 200)[:, None]; A_, B_ = mix(H, K, .30), mix(K, P, .78)
    q = np.concatenate([H + (A_ - H) * u, ((1 - u) ** 3) * A_ + 3 * (1 - u) ** 2 * u * mix(A_, K, .85) + 3 * (1 - u) * u * u * mix(B_, K, .85) + u ** 3 * B_, B_ + (P - B_) * u]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, s[-1], n + 1), s, q[:, i]) for i in range(3)], 1)
def drum(b, X, s, turn, open_=.35, tyre=True):
    """One of its wheels, closed for good: rim of sixteen links, eight rams, porcelain hub."""
    Q = X @ S(s) @ Rz(turn)
    for j in range(NW):
        F = Q @ Rz(j * TH) @ T(*-C0) @ LINK; b.add("wlink", F, seed=.1 * (j % 7)); b.add("wknuck", F)
        if tyre: [b.add("wpad", F @ S(q, 1, 1)) for q in (-1, 1)]
    for m in range(8): F = Q @ Rz(m * TAU / 8 - np.pi / 2) @ Ry(np.pi / 2); b.add("pist", F @ T(0, 0, .18) @ S(.075, .075, .50)); b.add("prod", F @ T(0, 0, .18) @ S(.045, .045, RC - .30))
    b.add("whub", Q @ S(1.35)); [b.add("wleaf", Q @ T(0, 0, .24) @ Rz(m * TAU / 6 + .2) @ T(0, .11, 0) @ Rx(mix(0, -np.pi / 2 + .1, open_)) @ S(1.35), seed=.13 * m) for m in range(6)]; b.add("wnut", Q @ T(0, 0, .23) @ S(1.35)); b.add("g60", Q @ T(0, 0, -.10) @ S(.86))


def leg(b, i, H, P, X, bow, claw=.25, fwd=V(0, 0, 1)):
    sx = -1. if i % 2 == 0 else 1.; fz = 1. if i < 2 else -1.; out = V(sx, 0, 0); b.group("hip", i); drum(b, T(*H) @ Ry(np.pi / 2 * sx), .60, .12 * i + .25 * P[2]); A_ = P + V(0, .42, 0); pole = V(sx * .55, .15, fz * bow); q = curve(H + V(sx * .52, -.02, 0), A_, 6.62, pole, NL)
    b.add("chip", T(*(H + V(sx * .34, 0, 0))) @ S(.72)); b.add("chipp", T(*(H + V(sx * .36, 0, 0))) @ Ry(np.pi / 2 * sx) @ S(.80))
    for j in range(NL):
        b.group("leg", i, j); d = q[j + 1] - q[j]; l = np.linalg.norm(d); F = look(q[j], d, nrm(out + V(0, 0, .35 * fz))); w = mix(1.16, .70, (j / (NL - 1)) ** .8); b.add("ti_link", F @ S(w, w, l * .97), seed=.1 * j); b.add("ti_core", F @ S(w, w, l)); b.add("ti_knuck", F @ S(w * .92))
        if j in (0, 1, 2, 8, 9, 10): b.add("ti_guard", F @ S(w * 1.02, w * 1.05, l * .90), seed=.21 * j + .1 * i)
        else: b.add("ti_rail", F @ S(w * 1.1, w * 1.1, l)); [b.add('wpad', F @ T(q * .02, .06 * w, 0) @ S(q * .95 * w, 1.0 * w, l / LK * .92)) for q in (-1, 1)]
        if j in (1, 4, 7, 10, 13):
            for s in (-1, 1): a, c = q[j] + F[:3, 0] * s * .30 * w - F[:3, 1] * .16 * w, q[min(j + 2, NL)] + F[:3, 0] * s * .26 * w - F[:3, 1] * .16 * w; piston(b, a, c, .052 * w, F[:3, 1])
    b.group("foot", i); Fo = look(P + V(0, .02, 0), nrm(fwd * [1, 0, 1])); b.add("ti_knuck", T(*A_) @ S(1.25)); b.add("cfoot", Fo @ Rx(-np.pi / 2) @ S(.92, .92, .86)); b.add("cring", Fo @ Rx(-np.pi / 2) @ S(.92))
    for a in (0, .85, -.85, np.pi): Q = Fo @ Ry(a) @ T(0, .13, .20) @ Rx(mix(.10, .75, claw)) @ S(1.02 if a < 3 else .78); b.add("cclaw", Q, seed=.3 * a); b.add("cclawj", Q)
    return P


def wing(b, s, open_, sweep, flap, t, B_):
    """Shoulder drum, fifteen links, a feather and a scale on each. Folded it lies along the back, open it is a hundred and fifty metres of it."""
    sx = -1. if s == 0 else 1.; o_ = float(np.clip(open_, 0, 1.05)); f = np.arange(NW_) / (NW_ - 1.); e = lambda a, c: float(ease(np.clip((o_ - a) / (c - a), 0, 1))); k0, k1, k2 = e(0, .55), e(.15, .85), e(.35, 1.)      # shoulder first, then elbow, then the hand of the wing
    b.group("wingdrum", s); D = T(sx * SHO[0], SHO[1], SHO[2]) @ Ry(sx * np.pi / 2 * .62) @ Rx(-.55); drum(b, D, .36, .3 + 1.6 * o_, .1, False); b.add("chipp", D @ T(0, 0, .02) @ S(.55))
    # the plane of the wing: a along the span, c toward the trailing edge, n its upper face
    fold = np.stack([nrm(V(sx * .20, .34, -.92)), nrm(V(sx * .28, -.90, -.33)), V(0, 0, 0)], 1); fold[:, 1] = nrm(fold[:, 1] - fold[:, 0] * (fold[:, 0] @ fold[:, 1])); fold[:, 2] = np.cross(fold[:, 0], fold[:, 1]) * sx
    dv = .30 + flap; sp = np.stack([nrm(V(sx * np.cos(dv), np.sin(dv), -.10 - .55 * sweep)), nrm(V(0, .06 - np.sin(TILT[0]), -np.cos(TILT[0]))), V(0, 0, 0)], 1); sp[:, 1] = nrm(sp[:, 1] - sp[:, 0] * (sp[:, 0] @ sp[:, 1])); sp[:, 2] = np.cross(sp[:, 0], sp[:, 1]) * sx
    h = np.array([1., 1., sx]); Rf, Ro = Rot.from_matrix(fold * h), Rot.from_matrix(sp * h); Rq = (Rot.from_rotvec((Ro * Rf.inv()).as_rotvec() * k0) * Rf).as_matrix() * h; a_, c_, n_ = Rq.T
    seg = np.array([0] * 5 + [1] * 4 + [2] * 6); lk = np.array([.44] * 5 + [.46] * 4 + [.44] * 6); pf = np.array([-.10, 2.75, .20])[seg] + np.where(seg == 1, 0, .05 * (np.arange(NW_) % 5)); po = np.interp(f, [0, .3, .55, 1.], [-.38, -.12, .06, .30]) + .10 * sweep; kk = np.where(seg == 0, k0, np.where(seg == 1, k1, k2)); psi = mix(pf, po, kk)
    lay = np.interp(np.arange(NW_), [0, 4, 5, 8, 9, 14], [0, 0, .20, .20, .40, .40]) * (1 - k1); q = pt(D, 0, 0, .34); tips = []; droop = (.030 * flap - .012) * o_ * np.arange(NW_)
    for j in range(NW_):
        b.group("wing", s, j); wv = .02 * np.sin(t * 1.1 - j * .45 + sx) * f[j]; g = droop[j] + wv; aa = a_ * np.cos(g) + n_ * np.sin(g); nn = n_ * np.cos(g) - a_ * np.sin(g); d = aa * np.cos(psi[j]) + c_ * np.sin(psi[j]); tr = nrm(c_ * np.cos(psi[j]) - aa * np.sin(psi[j])); base = q + nn * lay[j]; F = look(base, d, nn); w = mix(1.0, .56, f[j]); l = lk[j] * (1.0 + .02 * o_)
        b.add("ti_link", F @ S(w * .80, w * .80, l * .97), seed=.1 * j); b.add("ti_core", F @ S(w * .8, w * .8, l)); b.add("ti_knuck", F @ S(w * .74)); m = base + d * l * .5
        # feather: along the trailing edge when open, stacked down the flank when folded
        ang = mix(.62 + .010 * j, mix(1.52, .10, f[j] ** 1.35), kk[j]) - (0 if kk[j] > .5 else 0); fd = nrm(mix(nrm(c_ * .55 + a_ * .84), nrm(tr * np.sin(ang) + d * np.cos(ang)), kk[j])); L = (2.15 + 1.95 * np.sin(np.clip(f[j] * 1.1, 0, 1) * np.pi / 2) ** 1.6 - .5 * np.clip((f[j] - .85) / .15, 0, 1)) * mix(.52, 1.0, kk[j]); X = np.eye(4); fl = -.10 * flap * f[j]; n2 = nrm(nn - fd * (nn @ fd)); up_ = n2; X[:3, 1], X[:3, 2] = fd, up_; X[:3, 0] = np.cross(fd, up_); X[:3, 3] = m - nn * (.12 + .012 * (j % 2)) + tr * .08; mm = -1. if X[:3, 0] @ d < 0 else 1.; X = X @ S(-mm, 1, 1)
        if j:
            Y = X @ Rx(fl); wd = mix(.74, .60, f[j]) * mix(.62, 1., kk[j])
            for r in range(4): l4 = L / 3.58; b.add("ftip" if r == 3 else "fvane", Y @ S(wd * (1 - .06 * r), l4, 1.4), seed=.07 * j + .2 * r, tint=(1.06, .80, .50)); b.add("fttrim" if r == 3 else "ftrim", Y @ S(wd * (1 - .06 * r), l4, 1.4)); Y = Y @ T(0, l4 * .86, .016) @ Rx(-.035 * (1 + r) * o_ + fl * .5)
            for r, (z, sc) in enumerate(((.0, .78), (.34, .60))): C = X @ T(0, z * .9 - .02, .30 + .035 * r + .10 * (1 - kk[j])) @ Rx(-.05) @ S(sc * mix(.78, .62, f[j]) * mix(.70, 1, kk[j]), 1.12 * mix(1, .8, f[j]) * mix(.7, 1, kk[j]), 1.3); b.add("fscale", C, seed=.11 * j + .3 * r); b.add("fscalein", C)
            b.add("prod", look(m - nn * .12, nn, d) @ S(.045, .045, .44)); b.add("bl_hinge", X @ S(3.0))
            tips = [Y]
        q = q + d * l
    return b.at(*pt(tips[0], 0, 0, 0))


def face(b, M, t, petals_, iris, lid, glow, seat=(1., 1., 1.), inner=None):
    """M: head frame. The small one in the middle, three machines of rings round it, the brow, the shells, the petals."""
    g = t * .5; o = b.o
    if b.group("heart"):
        C = b.G @ M @ T(0, 0, .30) @ S(CORE_)
        if inner is None: mech.core(o, C, iris, lid, max(glow, .05), g * 3, [0, .10, .10, .10, .10, .10], .30, which=(1, 2, 3, 4, 5), mounts=False)
        else: inner(o, C)
        b.light(pt(M, .30, .34, .60), .03, AMBER * 26 * glow + V(5, 5, 5) * glow)
    for i, (sc, sp, z) in enumerate(((2.10, .5, .26), (1.86, -.28, .20), (1.0, .12, .0))[:2]):
        b.group("ring", i); R = M @ T(0, 0, z) @ Rz(sp * g * 2) @ S(sc); b.add(f"er{i}", R); b.add(f"eg{i}", R @ Rz(-g * [1.4, .9][i])); n = (9, 12)[i]; a = (.085, .27)[i]
        for j in range(n): b.add(f"es{i}", R @ Rz(j * TAU / n) @ T(0, 0, a * .09), mat=(BRASS, GUN)[i], seed=j * .37 % 1)
    b.group("iris"); b.add("ti_glow", M @ T(0, 0, .02), tint=AMBER * 5. * glow * (.35 + .65 * iris), seed=.4, ds=1.); b.add("ti_back", M); b.add("ti_barrel", M)
    for j in range(0): b.add("eb1", M @ T(0, 0, .17 + .0009 * j) @ Rz(j * TAU / 26 + g * .05) @ T(.742, 0, 0) @ Rz(mix(.55, .06, np.clip(iris, 0, 1))) @ Rx(.012) @ S(.72))
    b.light(pt(M, 0, 0, 1.15), .10, AMBER * 60 * glow * (1 - .6 * max(lid)))
    b.group("skull"); b.add("chead", M @ T(0, 0, -.10) @ S(1.12)); b.add("ti_bezel", M); b.add("cthroat", M @ T(0, 0, -.25) @ S(1.05)); b.add("ti_ring", M @ Rz(0))
    for s in (-1, 1): b.add("g60", M @ T(s * .98, -.05, -.34) @ Ry(np.pi / 2) @ Rz(g * 2 * s) @ S(.46)); b.add("g40", M @ T(s * 1.05, .42, -.44) @ Ry(np.pi / 2) @ Rz(-g * 3 * s + .1) @ S(.34))
    for s in (0, 1):      # lids: a visor of four shells each, that fan out from behind the rim
        c = float(np.clip(lid[s], 0, 1)) * (1.62 if s == 0 else 1.45); [b.add("ti_lid", M @ T(0, 0, .16) @ S(1 - .012 * q, (1 - .012 * q) * (1 if s == 0 else -1), .84) @ Rx(-1.50 + c * (q + 1) / 4 * 1.0) @ S(1), seed=.2 * q + s) for q in range(4)]
    b.group("brow"); antennae(b, M @ S(1.1) @ T(0, .06, -.30), L=2.5, up=.82, bend=(.85, .25), wig=(.05 * np.sin(t * .9), .05 * np.sin(t * .8 + 1)), r=.034, n=14)
    b.group("brow"); up = .10 + .30 * max(.15 - lid[0], 0); Q = M @ T(0, np.sin(2.2) * 1.30, np.cos(2.2) * 1.30 + .02) @ Rx(-up); b.add("brow", Q @ S(1.36, 1.26, 1.24)); b.add("brow", Q @ T(0, .035, .10) @ S(1.0, 1.26, 1.05), seed=.5); b.add("hinge", Q @ S(2.))
    for m, (a, n, sc) in enumerate(((52, "plateA", 1.18), (100, "plateB", 1.22), (180, "petal", 1.2), (-100, "plateB", 1.22), (-52, "plateA", 1.18))): b.group("shell", m); Q = M @ Rz(-np.radians(a)) @ T(0, np.sin(2.62) * 1.22, np.cos(2.62) * 1.22 - .12) @ Rx(-.02) @ S(sc, sc, 1.05); b.add(n, Q, seed=.17 * m); b.add(n + "in", Q)
    for j in range(PETALS):
        if not b.group("petal", j): b.add("ti_petal", M); b.add("ti_pspar", M); continue
        bk = j >= 12; a = .50 + ((j if not bk else j - 12 + .5)) * (TAU - 1.0) / 11; k = float(petals_[j]) if np.ndim(petals_) else float(petals_); lo = .5 - .5 * np.cos(a); L = (1.72 if bk else 1.42) - .40 * lo; an = mix(mix(1.48, .35, lo), (.02 if bk else .26) + .12 * (1 - lo), k) + .025 * np.sin(t * 1.3 + j) * k      # shut they lie back outside the skull, the lowest hang before the bow, open they stand round the face
        Q = M @ Rz(-a) @ T(0, 1.13 if bk else 1.17, .30 if bk else .44) @ Rx(np.pi / 2 - an) @ Rx(-np.pi / 2) @ S(1.12 if bk else 1., L, 1.); b.add("ti_petal", Q, mat=SAIL if bk else BRASS, seed=.13 * j, tint=(1.45, .95, .30) if bk else (1.10, .98, .80)); b.add("ti_pspar", Q)


def giant(o, t, p, yaw=0., pitch=0., roll=0., feet=None, wings=0., sweep=0., flap=0., petals=1., look=(0., 0.), iris=1., lid=(.10, .05), glow=1., jets=0., asm=None, inner=None, claws=.25):
    """p: body centre, metres. feet: four points on the ground, or None. wings/sweep/flap: a number, or one for each side. look: (yaw, pitch) of the head."""
    X = np.eye(4); X[:3, 3] = p; X = X @ Ry(yaw) @ Rx(pitch) @ Rz(roll) @ S(SIZE); Xi = np.linalg.inv(X); b = Pen(o, X, asm); two = lambda v: (v, v) if np.ndim(v) == 0 else v; br = .012 * np.sin(t * .9)
    fs = STANCE if feet is None else [pt(Xi, *f) for f in feet]; fw = V(0, 0, 1)
    # hull: seven frames on a keel, thirteen planks a side lapped like a boat, gears turning inside
    b.group("keel"); b.add("ti_keel", T(0, 0, 0))
    for i in range(7): b.group("frame", i); z = mix(-1.45, 1.35, i / 6); k = 1 - .10 * abs(i - 3) / 3; b.add("ti_frame", T(0, 0, z) @ S(k + br, 1., 1.)); b.add("cvg", T(0, .12, z + .15) @ Rz(t * (.6 if i % 2 else -.6)) @ S(1.0))
    b.group("spine")
    for z, r, k in ((-.75, .56, 1), (.18, .46, -1.22), (.90, .34, 1.65)): [b.add("g60", T(x, -.28, z) @ Ry(np.pi / 2) @ Rz(t * .5 * k) @ S(r)) for x in (-.16, .16)]
    for s, sx in enumerate((-1., 1.)):
        for k in range(13):
            b.group("plank", s, k); z = mix(1.72, -1.60, k / 12); fr = np.clip((z - .7) / 1.0, 0, 1); kx, ky = .10, -1.27 + .55 * fr ** 2.2; top = V(sx * mix(.96, .62, fr ** 1.5) * (1 + br), mix(.18, .40, fr), z - .10); bot = V(sx * kx, ky, z + .26 + .12 * fr); d = top - bot; l = np.linalg.norm(d); y = d / l; ou = nrm(V(sx, -.55, .55 * fr)); zf = nrm(ou - y * (ou @ y)); Q = np.eye(4); Q[:3, 1], Q[:3, 2] = y, zf; Q[:3, 0] = np.cross(y, zf); Q[:3, 3] = bot + zf * (.10 + .016 * (k % 2)); b.add("ti_plank", Q @ S(.335, l * 1.03, 1.6), tint=PLANK, seed=.17 * k + .4 * s); b.add("ti_ptrim", Q @ S(.335, l * 1.03, 1.6))
    b.group("spine"); [piston(b, V(sx * .92, .24, z), V(sx * .34, .72, z * .6), .06, (0, 0, 1)) for sx in (-1, 1) for z in (-1.2, -.5, .5, 1.1)]; b.add("cvp", T(0, .52, -.95) @ Ry(np.pi) @ S(1.25, 1.1, 1.3)); b.add("cvp", T(0, .62, -.25) @ Ry(np.pi) @ S(1.35, 1.1, 1.3)); b.add("cvp", T(0, .56, -1.6) @ Ry(np.pi) @ S(1.0, 1., 1.2))
    H = T(*HEAD0) @ T(0, br * 1.5, 0) @ T(0, 0, -.55) @ Ry(look[0]) @ Rx(-look[1]) @ T(0, 0, .55); b.group("neck"); nb = V(0, .30, .30); nh = pt(H, 0, 0, -.95)
    for i in range(4): u = (i + .5) / 4; q = mix(nb, nh, u) + V(0, .10 * np.sin(np.pi * u), 0); b.add("cv", P_.look(q, nh - nb, (0, 1, 0)) @ S(1.05 - .06 * i)); b.add("cvg", P_.look(q, nh - nb, (0, 1, 0)) @ T(0, 0, .12) @ Rz(t * (1 if i % 2 else -1)))
    for sx in (-1, 1): piston(b, V(sx * .60, .25, .55), pt(H, sx * .52, -.45, -.55), .055, (0, 1, 0)); piston(b, V(sx * .45, .72, .10), pt(H, sx * .42, .40, -.72), .045, (0, 1, 0))
    face(b, H, t, petals, iris, lid, glow, inner=inner)
    ft = [leg(b, i, HIPS[i], fs[i], X, (1., 1., .9, .9)[i], two(claws)[0] if np.ndim(claws) == 0 else claws[i]) for i in range(4)]
    wo, ws, wf = two(wings), two(sweep), two(flap); tips = [wing(b, s, wo[s], ws[s], wf[s], t, None) for s in (0, 1)]
    nz = []; R = X[:3, :3] / SIZE
    for s, sx in enumerate((-1., 1.)):
        b.group("jet", s); J = T(sx * .52, .30, -1.95) @ Ry(np.pi) @ Rx(.16) @ Ry(-sx * .06) @ S(1.02); b.add("ti_jet", J); b.add("ti_jetin", J @ Rz(t * (2 + 9 * jets))); W_ = X @ J; nz.append((pt(W_, 0, 0, .45), nrm(W_[:3, 2]))); b.add("tubeA", T(sx * .46, .22, -1.55) @ S(.26, .26, .55))
        if jets > .01: b.add("drop", J @ T(0, 0, .10) @ S(.30, .30, .40 + .5 * jets), mat=EMIT, tint=(26. * jets, 15. * jets, 5.5 * jets)); b.light(pt(J, 0, 0, 1.3), .25, AMBER * 420 * jets)
    tk = X @ H; return dict(head=tk, eye=pt(tk, 0, 0, .70), eyedir=nrm(tk[:3, 2]), feet=[b.at(*f) for f in fs], nozzles=nz, tips=tips, X=X)
def stand(p_floor, y=0.): return V(*p_floor) + V(0, FLOOR * SIZE + y, 0)      # body centre for a giant whose soles are at this height
