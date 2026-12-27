"""Part library and the immediate-mode rig. Body frame: +z forward, +y up, body radius 1."""
import numpy as np
from .mesh import *
from .gpu import INST

PORC, BRASS, GUN, CHROME, ORANGE, COPPER, RUBBER, CORNEA, IRIS, GRAIN, ROCK, DUNE, BEACH, OCEAN, BASALT, TPORC, TSTEEL, DROP, MOSS, EMIT, SAIL, SEABED, TSAIL, FOAM, TBRASS, BUBBLE, TORANGE, LAMP, RUST = range(29)
GLASS = {CORNEA, DROP, BUBBLE}
AMBER = np.array([1.0, .47, .09])


class Out:
    """Collects instances. The same call sequence is evaluated at shutter open and close, so motion blur is exact."""
    def __init__(s, lib): s.lib = lib; s.m, s.M, s.k, s.t, s.sd = [], [], [], [], []; s.lights = []; s.arr = []; s.nth = {}
    def add(s, name, M, mat=None, tint=(1, 1, 1), ds=1., seed=None):
        i, dm = s.lib[name]; k = s.nth[name] = s.nth.get(name, 0) + 1; s.m.append(i); s.M.append(M[:3]); s.k.append(dm if mat is None else mat); s.t.append((tint[0], tint[1], tint[2], ds)); s.sd.append((i * .381966 + k * .618034) % 1 if seed is None else seed)     # by part and occurrence, so stones and wear marks look the same in every shot
    def many(s, name, Ms, mat=None, tint=(1, 1, 1), ds=1., seeds=None): i, dm = s.lib[name]; s.arr.append((i, np.asarray(Ms)[:, :3], dm if mat is None else mat, tint, ds, seeds))
    def light(s, p, r, c): s.lights.append((tuple(p), r, tuple(c), 0))
    def mats(s): return np.concatenate([np.array(s.M).reshape(-1, 12)] + [a[1].reshape(-1, 12) for a in s.arr]) if s.M else np.concatenate([a[1].reshape(-1, 12) for a in s.arr])


def pack(o0, o1):
    n = len(o0.m); tot = n + sum(len(a[1]) for a in o0.arr); A = np.zeros(tot, INST); A["a"] = o0.mats(); A["b"] = o1.mats(); A["mesh"][:n] = o0.m; A["mat"][:n] = o0.k; A["seed"][:n] = o0.sd
    if n: A["tint"][:n] = o0.t
    k = n
    for i, M, mat, tint, ds, sd in o0.arr: q = slice(k, k + len(M)); A["mesh"][q] = i; A["mat"][q] = mat; A["tint"][q] = (*tint, ds); A["seed"][q] = np.arange(len(M)) * .618 % 1 if sd is None else sd; k += len(M)
    A["mask"] = np.where(np.isin(A["mat"], list(GLASS) + [OCEAN, EMIT]), 2, 1); return A


def ease(x): x = np.clip(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10)
def seg(t, a, b): return float(np.clip((t - a) / (b - a), 0, 1))
def sm(t, a, b): return float(ease((t - a) / (b - a)))
def snap(t, a, b, over=.18):
    """Forceful mechanical move: fast attack, overshoot, settle."""
    x = np.clip((t - a) / (b - a), 0, 1); return float(1 - np.exp(-6.2 * x) * np.cos(9.5 * x) * (1 - x) - 0 * over) if x < 1 else 1.
def mix(a, b, k): return a + (b - a) * k
def rot_to(M, x=0, y=0, z=0): return M @ T(x, y, z)


# ---- modelling -----------------------------------------------------------------------------------------------------------
def petal_mesh(w0=.50, a0=2.62, a1=.92, r=1., th=.075, nu=30, nv=44, tip=.55):
    """Shell plate: a lune from the rear hinge (polar a0) to the front lip (polar a1), hinge at the origin, opening about x."""
    def f(u, v):
        th_ = a0 + (a1 - a0) * v; prof = np.sin(np.pi * (v * .80 + .13)) ** .55; prof = prof * np.where(v > .8, np.sqrt(np.maximum(1 - ((v - .8) / .2) ** 2 * (1 - tip ** 2), 0)), 1); ph = (u - .5) * 2 * w0 * prof / np.maximum(np.sin(th_), .5) * .92
        rr = r + .022 * np.cos((u - .5) * np.pi) + .010 * np.cos(v * 34) * (v < .32); return np.stack([rr * np.sin(th_) * np.sin(ph), rr * np.sin(th_) * np.cos(ph), rr * np.cos(th_)], -1)
    m = sheet(f, nu, nv, th); return m.tf(T(0, -np.sin(a0) * r, -np.cos(a0) * r))


def blade_iris():
    n = 40; a = np.linspace(0, 1.95, n); w = .150 * np.sin(np.linspace(.35, 2.95, n)) ** .5; r = .50 - .02 * a; o = np.concatenate([np.stack([np.cos(a) * (r + .035), np.sin(a) * (r + .035)], 1), np.stack([np.cos(a) * (r - w), np.sin(a) * (r - w)], 1)[::-1]]); return extrude(o, -.006, .006, .003).tf(T(-.5, 0, 0))


def leaf(L, W, th, bulge=.12, n=44, m=20, notch=0., back=.0, sharp=1.35):
    """Long almond plate along +z, convex toward +y: leg fairings, crown petals, armour."""
    def f(u, v): s = np.sin(np.pi * np.clip(v, 0, 1) ** .8) ** (1 / sharp); s = np.maximum(s, .10); x = (u - .5) * W * s; y = bulge * W * (1 - (2 * u - 1) ** 2) * s + back * L * (v - .5) ** 2; return np.stack([-x, y, v * L], -1)
    return sheet(f, m, n, th)


def blade_mem(L, w0, w1, camber=.03):
    def f(u, v): x = mix(w0, w1, v ** .9) * (u - .12) * np.where(v > .86, np.sqrt(np.maximum(1 - ((v - .86) / .14) ** 2 * .82, 0)), 1); return np.stack([x, v * L, camber * L * np.sin(np.pi * u) * v], -1)
    m = sheet(f, 14, 40, .006 * L); return m


def tel(r, L, wall=.22, lip=True): # one telescoping stage, along +z
    ms = [lathe([(r * (1 - wall), 0), (r, 0), (r, L), (r * (1 - wall), L)], 28, r * .08, closed=True)]
    if lip: ms += [ring(r * .9, r * 1.16, L - r * .55, L, 28, r * .07), ring(r * .9, r * 1.10, 0, r * .4, 28, r * .06)]
    return join(*ms)


def truss(r, L, n, bar, seg=6, tw=0.):
    """Triangulated lattice tube along +z."""
    ms = []; A = [np.array([np.cos(a), np.sin(a), 0]) * r for a in np.arange(4) / 4 * TAU + TAU / 8]
    for a in A: ms.append(tube([a, a + [0, 0, L]], bar, seg))
    for i in range(n):
        z0, z1 = i * L / n, (i + 1) * L / n
        for k in range(4): p, q = A[k], A[(k + 1) % 4]; ms.append(tube([p + [0, 0, z0], q + [0, 0, z1]] if (i + k) % 2 else [q + [0, 0, z0], p + [0, 0, z1]], bar * .62, 5)); ms.append(tube([p + [0, 0, z1], q + [0, 0, z1]], bar * .62, 5))
    return join(*ms)


def around(m, n, ax="z", ph=0): R = dict(x=Rx, y=Ry, z=Rz)[ax]; return join(*[m.tf(R(i * TAU / n + ph)) for i in range(n)])


def build_parts():
    L = {}; A = L.__setitem__
    # core
    A("hull", (join(lathe([(0, -.86), (.34, -.86), (.42, -.74), (.62, -.60), (.70, -.42), (.70, -.30), (.64, -.27), (.64, -.18), (.72, -.15), (.72, .12), (.66, .15), (.66, .24), (.73, .27), (.73, .36), (.60, .50), (.30, .50), (0, .40)], 72, .02), around(box(.10, .05, .30, .015).tf(T(0, .735, -.01)), 14), around(screw(.032).tf(T(0, 0, 0) @ Rx(-np.pi / 2)).tf(T(0, .73, .315)), 18)), GUN))
    A("bezel", (join(ring(.50, .66, .46, .60, 72, .016), gear(64, .635, .055, .80, 0, .006).tf(T(0, 0, .56)), ring(.50, .60, .60, .67, 72, .014)), BRASS))
    A("socket", (lathe([(0, .44), (.52, .44), (.52, .50), (.47, .50), (.47, .47), (0, .47)], 60, .005), RUBBER))
    d = lathe([(0, 0), (.12, .012), (.3, .012), (1, -.02)], 64, .0); A("iris", (d, IRIS)); A("ap", (blade_iris(), GUN))
    a = np.linspace(0, 1.12, 26); A("cornea", (lathe([(np.sin(x) * .565, np.cos(x) * .565 - .565 * np.cos(1.12)) for x in a[::-1]], 72, 0.), CORNEA))
    def lid(u, v): th = (u - .5) * 2.72; ph = .02 + v * 1.50; r = .655; return np.stack([r * np.sin(th), r * np.cos(th) * np.sin(ph), r * np.cos(th) * np.cos(ph)], -1)
    A("lid", (sheet(lid, 36, 26, .045), PORC)); A("lidpin", (join(cyl(.085, -.05, .06, 24, .012), screw(.06).tf(T(0, 0, .06))), BRASS))
    A("petal", (petal_mesh(), PORC)); A("petalin", (join(*[tube(petal_mesh(w0=.50, r=.955).p.reshape(-1, 3)[[i * 44 + j for j in range(3, 41, 3)]], .018, 8) for i in (7, 15, 22)]), GUN))
    A("brow", (petal_mesh(w0=.40, a0=2.2, a1=.62, r=1.06, th=.085, tip=.35), ORANGE)); A("hinge", (join(cyl(.05, -.17, .17, 18, .01).tf(Ry(np.pi / 2)), box(.12, .09, .16, .012).tf(T(0, -.03, -.03))), BRASS)); A("rearhub", (join(cyl(.40, -.93, -.80, 48, .02), gear(30, .33, .07, .2, 6).tf(T(0, 0, -.96)), around(screw(.03).tf(Ry(np.pi) @ T(.30, 0, .93)), 8)), BRASS))
    for n, (z, r) in dict(g40=(40, .40), g16=(16, .16), g24=(24, .24), g12=(12, .12), g60=(60, .60)).items(): A(n, (gear(z, r, .075, spokes=0 if z < 20 else 5), BRASS if z != 24 else COPPER))
    A("axle", (cyl(.03, -.07, .07, 16, .006), CHROME)); A("sidep", (join(extrude([capsule2((0, 0), (.0, .52), .13, .08), circle(.05, 20, ccw=False), circle(.045, 20, (0, .52), False)], -.018, .018, .006), extrude([capsule2((0, 0), (.36, -.30), .13, .07), circle(.05, 20, ccw=False)], -.017, .017, .006)), GUN))
    # antenna / limbs
    fil, tip = [], []      # clockwork dandelion seed: brass weight on a stem under a parasol of filaments
    for k in range(34):
        q = k * 2.39996; e = .30 + 1.05 * ((k + .5) / 34) ** .6; u = np.linspace(0, 1, 9); rr = .04 + .96 * u * np.sin(e); yy = .96 * u * np.cos(e) + .10 * u * u; P_ = np.stack([rr * np.cos(q), yy, rr * np.sin(q)], 1); fil.append(tube(P_, np.linspace(.011, .0055, 9), 5)); d_ = P_[-1] - P_[-2]; d_ /= np.linalg.norm(d_)
        for m_ in range(5): w_ = m_ * TAU / 5; s_ = np.cross(d_, (.3, .2, .9)); s_ /= np.linalg.norm(s_); v_ = np.cross(d_, s_); g_ = d_ * .10 + (s_ * np.cos(w_) + v_ * np.sin(w_)) * .085; tip.append(tube(np.stack([P_[-1] + g_ * f_ for f_ in (0, .5, 1.)]), np.array([.0045, .0035, .002]), 4))
    A("wispf", (join(*fil, *tip), FOAM)); A("wispb", (join(lathe([(0, -1.32), (.028, -1.26), (.062, -1.10), (.050, -.98), (.016, -.90), (.012, -.05), (.05, -.03), (.06, .02), (.03, .06), (0, .07)], 20, .006)), BRASS))
    A("aseg", (cyl(1, 0, 1.04, 14, .0), GUN)); A("atip", (ball(1, 3), BRASS)); A("lamp", (ball(1, 3), LAMP)); A("asock", (join(lathe([(0, 0), (.12, 0), (.12, .05), (.07, .13), (.045, .13), (.045, .2), (0, .2)], 28, .01)), BRASS))
    A("coil", (spring(.055, 1, 9, .011, 8, 18), CHROME)); A("coxa", (join(ball(.155, 3), ring(.12, .185, -.05, .05, 36, .012)), BRASS)); A("yoke", (join(box(.05, .26, .22, .012).tf(T(.12, 0, .02)), box(.05, .26, .22, .012).tf(T(-.12, 0, .02))), GUN))
    for i in range(6): A(f"tel{i}", (tel(1., 1., .2).tf(S(1, 1, 1)) if False else lathe([(.8, 0), (1, 0), (1, 1), (.8, 1)], 28, .02, closed=True), GUN if i % 2 == 0 else CHROME))
    A("collar", (join(ring(.82, 1.28, -.45, .45, 28, .07), around(screw(.16).tf(T(1.25, 0, 0) @ Ry(np.pi / 2)), 6)), BRASS))
    A("knee", (join(cyl(.115, -.085, .085, 32, .012).tf(Ry(np.pi / 2)), gear(18, .125, .045, .2, 0).tf(T(.105, 0, 0) @ Ry(np.pi / 2)), gear(18, .125, .045, .2, 0).tf(T(-.105, 0, 0) @ Ry(np.pi / 2))), BRASS)); A("fork", (join(*[extrude([capsule2((0, 0), (0, .30), .10, .06), circle(.04, 16, ccw=False)], -.013, .013, .005).tf(T(s * .075, 0, 0) @ CYC) for s in (-1, 1)]), GUN))
    A("pist", (lathe([(.6, 0), (1, 0), (1, 1), (.6, 1)], 20, .03, closed=True), GUN)); A("prod", (cyl(1, 0, 1, 18, .0), CHROME)); A("pend", (join(ball(1.25, 2), ring(.8, 1.7, -.4, .4, 20, .1).tf(Ry(np.pi / 2))), BRASS))
    A("foot", (join(lathe([(0, .10), (.06, .10), (.095, .03), (.12, -.035), (.10, -.06), (0, -.06)], 32, .012)), RUBBER)); A("toe", (extrude([capsule2((0, 0), (.21, 0), .036, .014)], -.018, .018, .007).tf(Rx(-np.pi / 2)), GUN)); A("fair", (leaf(1., .30, .035, .30), PORC)); A("fairrib", (join(tube([(0, .02, .08), (0, .055, .5), (0, .02, .92)], .014, 8), box(.13, .03, .05, .008).tf(T(0, .03, .25)), box(.13, .03, .05, .008).tf(T(0, .03, .75))), GUN))
    # fan blades
    A("bl_mem", (blade_mem(1, .15, .235), SAIL)); A("bl_spar", (join(tube(np.array([(0, 0, 0), (0, .5, .002), (0, 1.0, .006)]), np.array([.013, .010, .006]), 10), *[tube([(0, y, .003), (mix(.12, .19, y), y + .05, .016)], .0036, 6) for y in np.linspace(.08, .88, 9)]), GUN)); A("bl_hinge", (join(cyl(.022, -.022, .022, 20, .004), gear(14, .032, .012, .3, 0).tf(T(0, 0, .024))), BRASS)); A("fanhub", (join(cyl(.16, -.05, .05, 40, .012), gear(36, .20, .04, .3, 0).tf(T(0, 0, .055)), around(screw(.022).tf(T(.115, 0, .05)), 8)), BRASS))
    # spine
    A("vert", (join(ring(.30, .42, -.10, .10, 40, .02), *[box(.06, .20, .16, .014).tf(Rz(a) @ T(0, .44, 0)) for a in (0, 2.1, 4.2)]), GUN)); A("hoop", (lathe([(.44, -.17), (.52, -.13), (.54, .02), (.50, .17), (.45, .17), (.47, .0)], 56, .012, closed=True), PORC)); A("vball", (ball(.24, 3), BRASS)); A("spike", (lathe([(0, 0), (.06, 0), (.045, .1), (0, .5)], 16, .008), CHROME))
    return L


# ---- anatomy ---------------------------------------------------------------------------------------------------------------
def eye(o, M, iris=1., lid=(0., 0.), glow=1., lids=True, look2=(0, 0)):
    """Aperture eye: nine blades on a ring, amber iris, glass dome, two porcelain lids."""
    o.add("bezel", M); o.add("socket", M); E = M @ T(look2[0] * .05, look2[1] * .05, 0); o.add("iris", E @ T(0, 0, .478) @ S(.485), tint=AMBER * 3.6 * glow, seed=.2)
    ph = mix(.98, .0, np.clip(iris, 0, 1.05))
    for i in range(9): o.add("ap", M @ T(0, 0, .505 + .0009 * i) @ Rz(i * TAU / 9 - ph * .4) @ T(.495, 0, 0) @ Rz(ph) @ Rx(.010) @ T(0, 0, 0))
    o.add("cornea", M @ T(0, 0, .50)); C = M @ T(0, 0, .40)
    if lids:
        o.add("lid", C @ Rx(mix(-1.62, -.02, lid[0]))); o.add("lid", C @ S(1, -1, 1) @ Rx(mix(-1.55, .02, lid[1])) @ S(.985))
        for s in (-1, 1): o.add("lidpin", C @ T(s * .655, 0, 0) @ Ry(s * np.pi / 2))


def gears(o, M, ph, k=1.):
    """Side train: 40:16:24:12, meshing ratios respected."""
    for s in (-1, 1):
        Q = M @ T(s * .765, .02, -.12) @ Ry(np.pi / 2 * s); a = ph * s; o.add("sidep", Q @ T(0, 0, .055)); o.add("g40", Q @ Rz(a)); o.add("axle", Q)
        p = np.array([0, .56]); o.add("g16", Q @ T(*p, 0) @ Rz(-a * 40 / 16 + np.pi / 16 + np.pi / 2 * (1 + 40 / 16))); p2 = np.array([.36, -.30]) / np.hypot(.36, .30) * .64; th = np.arctan2(p2[1], p2[0]); o.add("g24", Q @ T(*p2, 0) @ Rz(-a * 40 / 24 + th * (1 + 40 / 24) + np.pi + np.pi / 24)); o.add("axle", Q @ T(*p, 0)); o.add("axle", Q @ T(*p2, 0))


def chain(o, M, n, L, r0, r1, bend, tw=0., name="aseg", tip=None, mat=None, tipmat=None, tint=(1, 1, 1), tr=2.0):
    """Flexible rod from short rigid links. bend = (rx, ry) total curvature, increasing toward the tip."""
    Q = M; l = L / n
    for i in range(n): w = 2 * (i + 1) / (n + 1) / n; Q = Q @ Rx(bend[0] * w) @ Ry(bend[1] * w); r = mix(r0, r1, i / max(n - 1, 1)); o.add(name, Q @ S(r, r, l), mat=mat, seed=.3); Q = Q @ T(0, 0, l)
    if tip: o.add(tip, Q @ S(r1 * tr), mat=tipmat, tint=tint)
    return Q


def antennae(o, M, L=1.15, up=.9, out=.42, bend=(.7, 0), wig=(0, 0), r=.030, lamp=0., n=9, tr=2.2):
    tips = []
    for k, s in enumerate((-1, 1)):
        Q = M @ T(s * .30, .72, .18) @ Ry(s * out + wig[k] * .4) @ Rx(-up + wig[k] * .5); o.add("asock", Q @ T(0, 0, -.06)); E = chain(o, Q @ T(0, 0, .08), n, L, r, r * .42, (bend[0] + wig[k], bend[1] * s), tip="lamp" if lamp > 0 else "atip", tint=AMBER * 14 * lamp if lamp > 0 else (1, 1, 1), tr=tr * 2.2 if lamp == 0 else tr * 3); tips.append(E[:3, 3])
        if lamp > 0: o.light(E[:3, 3], max(r * 3, .03), AMBER * 60 * lamp)
    return tips


def bone(o, A, B, up, r, n, l0, collar=True, taper=.86):
    """Nested telescope between two points; stages stay stacked when retracted. Returns its frame."""
    D = B - A; L = np.linalg.norm(D); F = look(A, D, up); ls = max(l0, L / n * 1.12) if n > 1 else L
    for i in range(n): z = (L - ls) * i / (n - 1) if n > 1 else 0; ri = r * taper ** i; o.add(f"tel{i % 6}", F @ T(0, 0, z) @ S(ri, ri, ls), seed=.1 * i); (o.add("collar", F @ T(0, 0, z + ls - ri * .5) @ S(ri)) if collar else None)
    return F, L


def piston(o, A, B, r, up=(0, 1, 0), stroke=.55):
    D = B - A; L = np.linalg.norm(D); F = look(A, D, up); o.add("pend", F @ S(r)); o.add("pist", F @ S(r, r, L * stroke)); o.add("prod", F @ T(0, 0, L * .2) @ S(r * .55, r * .55, L * .8)); o.add("pend", F @ T(0, 0, L) @ S(r))


def ik(H, P, L1, L2, pole):
    D = P - H; d = np.linalg.norm(D); d2 = min(max(d, abs(L1 - L2) * 1.0005), (L1 + L2) * .9995); u = D / max(d, 1e-9); a = (L1 ** 2 - L2 ** 2 + d2 ** 2) / (2 * d2); h = np.sqrt(max(L1 ** 2 - a * a, 0)); q = pole - u * np.dot(pole, u); q /= max(np.linalg.norm(q), 1e-9); return H + u * a + q * h


def leg(o, H, P, pole, L1, L2, r=.085, n=(3, 4), l0=(.62, .72), toes=.6, fair=None, fwd=(0, 0, 1), k=1., piston_on=True):
    """Hip H to foot P. `fair` in [0,1] seats a porcelain plate on the thigh; k scales joints."""
    H, P, pole = (np.asarray(v, float) for v in (H, P, pole)); K = ik(H, P, L1, L2, pole); F, l1 = bone(o, H, K, pole, r, n[0], min(l0[0], L1)); G, l2 = bone(o, K, P + np.array([0, .08 * k, 0]), pole, r * .74, n[1], min(l0[1], L2), taper=.84)
    o.add("coxa", F @ S(k)); o.add("yoke", F @ S(k * .9)); o.add("knee", look(K, K - H, pole) @ S(k)); o.add("fork", F @ T(0, 0, l1) @ Ry(np.pi) @ S(k)); o.add("fork", G @ S(k * .92))
    if piston_on: piston(o, H + (K - H) * .16 + F[:3, 1] * r * 1.9, K + (P - K) * .16 + F[:3, 1] * r * 1.2, r * .36 + .004)
    Fo = np.eye(4); f = np.asarray(fwd, float); Fo[:3, :3] = look((0, 0, 0), f)[:3, :3]; Fo[:3, 3] = P; o.add("foot", Fo @ T(0, .06 * k, 0) @ Rx(-np.pi / 2) @ S(k))
    for a in (np.pi / 2, np.pi / 2 + 2.09, np.pi / 2 - 2.09): o.add("toe", Fo @ T(0, .05 * k, 0) @ Ry(-a) @ T(.05 * k, 0, 0) @ Rz(mix(1.15, -.10, toes)) @ S(k))
    return F, G, K


def petals(o, M, op, which=range(1, 6), scale=1.):
    """Rear-hinged shell. op[i] in [0,1] opens plate i; slot 0 (top) belongs to the orange brow."""
    for i in which: Q = petal_frame(M, i, op[i]); o.add("petal", Q @ S(scale), seed=.17 * i); o.add("petalin", Q @ S(scale)); o.add("hinge", Q)
def petal_frame(M, i, a): return M @ Rz(-i * TAU / 6) @ T(0, np.sin(2.62), np.cos(2.62)) @ Rx(-a)
def brow(o, M, up=0.): Q = M @ T(0, np.sin(2.2) * 1.06, np.cos(2.2) * 1.06) @ Rx(-up); o.add("brow", Q); o.add("hinge", Q)


def core(o, M, iris=1., lid=(0, 0), glow=1., gear=0., op=None, brow_up=0., which=range(1, 6), look2=(0, 0)):
    o.add("hull", M); o.add("rearhub", M @ Rz(gear * .5)); gears(o, M, gear); eye(o, M, iris, lid, glow, look2=look2); petals(o, M, op if op is not None else [0] * 6, which); brow(o, M, brow_up)
    o.light((M @ np.array([0, 0, .78, 1]))[:3], .16 * np.linalg.norm(M[:3, 0]), AMBER * 3.2 * glow * iris * (1 - .5 * (lid[0] + lid[1])))


def fan(o, M, n, spread, L, unfold=1., wave=None, side=1, w=1., start=0., hub=True, twist=0., mem=None, curl=0.):
    """Hand-fan of two-section blades. Closed they stack like a deck; `spread` opens the deck, `unfold` swings the outer sections out."""
    if hub: o.add("fanhub", M @ S(L * .14))
    for i in range(n):
        f = i / max(n - 1, 1); a = start + side * spread * f; Li = L * (.70 + .30 * np.sin(np.pi * (f * .72 + .22))); wv = 0. if wave is None else wave(f)
        Q = M @ Rz(-a) @ T(0, .05 * L, .004 * L * i) @ Rx(wv) @ Ry(twist * side); X = Q @ S(side * w * Li, Li, Li); o.add("bl_spar", X @ S(1, .52, 1)); o.add("bl_mem", X @ S(1, .52, 1), mat=mem, seed=f); o.add("bl_hinge", X @ T(0, .52, 0) @ S(1.6))
        W = X @ T(0, .52, .004) @ Rx(curl + wv * .6) @ Rz(np.pi * .985 * (1 - unfold)) @ S(1.25, .50, 1); o.add("bl_spar", W); o.add("bl_mem", W, mat=mem, seed=f + .3)
        o.add("bl_hinge", X @ S(1.8))


def spine(o, M, n, step, scale0=1., scale1=.35, bend=lambda f: (0, 0), hoops=1., spikes=0., ds=1.):
    Q = M; out = []
    for i in range(n):
        f = i / max(n - 1, 1); b = bend(f); s = mix(scale0, scale1, f); Q = Q @ Rx(b[0]) @ Ry(b[1]) @ T(0, 0, -step * s); X = Q @ S(s); out.append(X); o.add("vert", X); o.add("vball", X @ T(0, 0, .5 * step))
        o.add("hoop", X @ S(1, 1, hoops * 1.0 + .02))
        if spikes > 0: o.add("spike", X @ T(0, .5, 0) @ Rx(-np.pi / 2 - .5) @ S(1, 1, spikes)); [o.add("spike", X @ T(sd * .5, .1, 0) @ Ry(sd * np.pi / 2) @ Rx(-.4) @ S(1, 1, spikes * .8)) for sd in (-1, 1)]
    return out
