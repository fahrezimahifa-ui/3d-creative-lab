"""The apex form. Units: head radius = 1. The original creature sits, unscaled in spirit, at the centre of its eye."""
import numpy as np
from .parts import *

CORE = 1 / 40.            # scale of the original body inside the colossal eye
BIG = {PORC: TPORC, ORANGE: TORANGE, GUN: TSTEEL, BRASS: TBRASS, COPPER: TBRASS, SAIL: TSAIL}


class Big:
    """Re-dresses the small creature's parts in weathered, panelled, building-scale materials."""
    def __init__(s, o, ds=9.): s.o = o; s.ds = ds; s.lib = o.lib
    def add(s, name, M, mat=None, tint=(1, 1, 1), ds=None, seed=None):
        m = s.lib[name][1] if mat is None else mat; s.o.add(name, M, BIG.get(m, m), tint, (s.ds if ds is None else ds) * (np.linalg.norm(M[:3, 2]) if BIG.get(m, m) >= TPORC else 1), seed)
    def light(s, *a): s.o.light(*a)


def build_colossus_parts():
    L = {}; A = L.__setitem__; r = np.random.default_rng(3)
    def bolts(n, R, z, s): return around(screw(s).tf(T(R, 0, z)), n)
    # three nested eye rings (outer radii .10, .30, .72), each a machine in its own right
    def eye_ring(r0, r1, n, tooth, seed):
        w = r1 - r0; g = gear(tooth, r1 - w * .10, w * .30, (r0 + w * .55) / (r1 - w * .10), 0, w * .03).tf(T(0, 0, -w * .22)); st = join(ring(r0, r0 + w * .16, -w * .40, w * .34, 144, w * .03), ring(r1 - w * .20, r1 - w * .04, -w * .42, w * .20, 144, w * .03), ring(r0 + w * .05, r1 - w * .08, -w * .46, -w * .34, 144, w * .02), around(box(w * .70, w * .09, w * .34, w * .02).tf(T(r0 + w * .46, 0, -w * .1)), n), around(tube([(r0 + w * .2, 0, w * .12), (r1 - w * .2, w * .55, w * .10)], w * .028, 8), n), around(tube([(r0 + w * .2, w * .55, w * .12), (r1 - w * .2, 0, w * .10)], w * .028, 8), n), bolts(n * 3, r1 - w * .12, w * .20, w * .035), bolts(n * 2, r0 + w * .08, w * .34, w * .03))
        br = join(g, around(cyl(w * .10, -w * .3, w * .22, 24, w * .02).tf(T(r0 + w * .52, 0, 0)), n, ph=np.pi / n), around(gear(16, w * .17, w * .10, .25, 0).tf(T(r0 + w * .52, 0, w * .20)), n, ph=np.pi / n)); return st, br
    for i, (a, b, n, t) in enumerate([(.047, .094, 9, 60), (.115, .27, 12, 96), (.36, .70, 18, 144)]): s, g = eye_ring(a, b, n, t, i); A(f"er{i}", (s, GUN)); A(f"eg{i}", (g, BRASS))
    # porcelain segments that dress each ring
    for i, (a, b, n) in enumerate([(.062, .100, 9), (.18, .30, 12), (.52, .80, 12)]):
        w = b - a; an = np.pi / n * .90; x = np.linspace(-an, an, 26); o = np.concatenate([np.stack([np.cos(x) * b, np.sin(x) * b], 1), np.stack([np.cos(x[::-1]) * a, np.sin(x[::-1]) * a], 1)]); A(f"es{i}", (join(extrude(o, 0, w * .16, w * .04), extrude(np.concatenate([np.stack([np.cos(x * .8) * (b - w * .16), np.sin(x * .8) * (b - w * .16)], 1), np.stack([np.cos(x[::-1] * .8) * (a + w * .2), np.sin(x[::-1] * .8) * (a + w * .2)], 1)]), w * .14, w * .24, w * .03)), PORC))
    # large aperture blades between rings
    for i, (R, w) in enumerate([(.128, .045), (.36, .20)]): n = 40; a = np.linspace(0, 1.5, n); q = w * np.sin(np.linspace(.4, 2.9, n)) ** .5; A(f"eb{i}", (extrude(np.concatenate([np.stack([np.cos(a) * R, np.sin(a) * R], 1), np.stack([np.cos(a) * (R - q), np.sin(a) * (R - q)], 1)[::-1]]), -.002 * R, .002 * R, .001 * R).tf(T(-R, 0, 0)), GUN))
    # crown petal: armour leaf, raised keel, spar frame, fasteners
    def crown(Lg, W, th): return join(leaf(Lg, W, th, .16, 60, 26, back=-.16, sharp=1.15), leaf(Lg * .74, W * .52, th * .9, .14, 40, 16, back=-.10).tf(T(0, th * 1.4 + .012, Lg * .10)), leaf(Lg * .40, W * .24, th, .13, 30, 12).tf(T(0, th * 2.8 + .03, Lg * .20)))
    A("cpetal", (crown(1.85, .43, .035), PORC)); A("cbrow", (crown(1.95, .54, .042), ORANGE))
    A("cpspar", (join(tube([(0, -.03, 0), (0, .01, .5), (0, -.02, 1.35)], np.array([.045, .035, .012]), 10), *[tube([(0, 0, z), (s * .20 * np.sin(np.pi * z / 1.5), -.0, z + .16)], .012, 6) for z in np.linspace(.15, 1.15, 8) for s in (-1, 1)], cyl(.075, -.12, .12, 28, .01).tf(Ry(np.pi / 2))), GUN))
    A("chead", (join(lathe([(.70, .10), (.80, .02), (.84, -.25), (.74, -.55), (.52, -.86), (.26, -1.0), (0, -1.0)], 96, .02), around(box(.10, .10, .55, .02).tf(T(.80, 0, -.22)), 24), around(tube([(.84, 0, .0), (.80, 0, -.45), (.50, 0, -.92)], .026, 8), 24, ph=.13)), GUN)); A("cheadp", (around(leaf(.95, .32, .03, .10, 30, 12).tf(T(.80, 0, .04) @ Rz(-np.pi / 2) @ Rx(np.pi - .42)), 12, ph=.26), PORC)); A("cthroat", (lathe([(.70, .02), (.36, -.16), (.36, -.24), (.12, -.24), (0, -.24)], 96, .01), RUBBER))
    # vertebra / trunk frame
    A("cv", (join(ring(.30, .42, -.13, .13, 64, .02), truss(.20, .5, 3, .018).tf(T(0, 0, -.25)), *[box(.07, .30, .20, .015).tf(Rz(a) @ T(0, .52, 0)) for a in (0, 2.0, 4.28)], around(cyl(.022, -.24, .24, 14, .004).tf(T(.36, 0, 0)), 10), around(ring(.022, .042, -.05, .05, 14, .004).tf(T(.36, 0, 0)), 10)), GUN)); A("cvp", (join(leaf(.74, .62, .035, .30, 30, 18).tf(T(0, .44, -.40) @ Rx(-.14)), *[leaf(.60, .42, .03, .22, 26, 14).tf(Rz(s * 1.25) @ T(0, .43, -.32) @ Rx(-.10)) for s in (-1, 1)]), PORC)); A("cvg", (join(gear(48, .30, .05, .5, 0), gear(20, .12, .09, .2, 0).tf(T(.36, .18, 0))), BRASS))
    a = np.linspace(.25, 2.75, 30); A("crib", (join(tube(np.stack([np.sin(a) * 1.0, np.cos(a) * 1.05 - .1, 0 * a], 1), np.linspace(.075, .030, 30), 10), *[box(.05, .10, .16, .012).tf(T(np.sin(b) * 1.03, np.cos(b) * 1.08 - .1, 0) @ Rz(-b)) for b in np.linspace(.4, 2.6, 9)]), GUN)); A("cribp", (sheet(lambda u, v: np.stack([np.sin(.35 + 1.7 * v) * 1.12, np.cos(.35 + 1.7 * v) * 1.17 - .1, (u - .5) * .30 * np.sin(np.pi * (.12 + .8 * v))], -1), 8, 34, .035), PORC))
    # limbs
    A("cthigh", (join(truss(.17, 1, 7, .022), ring(.13, .24, 0, .06, 40, .01), ring(.13, .22, .94, 1, 40, .01), cyl(.07, 0, 1, 24, .004), *[ring(.15, .205, z, z + .03, 32, .006) for z in (.25, .5, .75)]), GUN)); A("carm", (join(leaf(1.08, .62, .035, .34, 64, 26), leaf(.82, .36, .03, .30, 44, 18).tf(T(0, .10, .10)), leaf(.40, .17, .03, .28, 26, 12).tf(T(0, .155, .16))), PORC)); A("carms", (join(*[tube([(0, -.02, z), (s * .22, .02, z + .05)], .014, 6) for z in np.linspace(.12, .9, 9) for s in (-1, 1)], tube([(0, .0, .03), (0, .02, 1.02)], .024, 8)), GUN))
    A("cshin", (join(truss(.115, 1, 9, .016), ring(.09, .17, 0, .05, 40, .01), ring(.09, .145, .95, 1, 40, .01), cyl(.045, 0, 1, 20, .003)), GUN)); A("cshin2", (lathe([(.06, 0), (.085, 0), (.085, .97), (.10, .97), (.10, 1), (.06, 1)], 36, .006, closed=True), CHROME)); A("cknee", (join(cyl(.20, -.20, .20, 56, .02), gear(56, .30, .07, .3, 7).tf(T(0, 0, .16)), gear(56, .30, .07, .3, 7).tf(T(0, 0, -.16)), bolts(14, .165, .20, .014)).tf(Ry(np.pi / 2)), BRASS)); A("ckneeg", (join(gear(18, .10, .08, .3, 0), cyl(.03, -.08, .08, 14, .004)).tf(Ry(np.pi / 2)), BRASS)); A("ccap", (join(extrude(circle(.27, 48), 0, .05, .015).tf(T(.21, 0, 0) @ Ry(np.pi / 2)), extrude(circle(.27, 48), 0, .05, .015).tf(T(-.26, 0, 0) @ Ry(np.pi / 2)), extrude(circle(.17, 40), 0, .04, .012).tf(T(.25, 0, 0) @ Ry(np.pi / 2)), extrude(circle(.17, 40), 0, .04, .012).tf(T(-.29, 0, 0) @ Ry(np.pi / 2))), PORC))
    A("chip", (join(ball(.36, 4), ring(.30, .46, -.09, .09, 64, .015), around(box(.08, .06, .30, .012).tf(T(.42, 0, 0)), 12)), GUN)); A("chipp", (lathe([(.0, .43), (.22, .42), (.38, .30), (.46, .12), (.42, .10), (.34, .27), (.2, .37), (0, .385)], 64, .01), PORC))
    A("cfoot", (join(lathe([(0, .55), (.10, .55), (.13, .36), (.26, .16), (.30, .05), (.26, 0), (0, 0)], 56, .012), around(box(.05, .06, .30, .01).tf(T(.235, 0, .18) @ Ry(-.55)), 12)), GUN)); A("cclaw", (join(leaf(.72, .26, .10, .34, 34, 16, back=-.20).tf(T(0, .02, .12)), ), PORC)); A("cclawj", (join(cyl(.07, -.12, .12, 28, .01).tf(Ry(np.pi / 2)), tube([(0, 0, 0), (0, .06, .3), (0, .0, .62)], np.array([.06, .05, .015]), 10)), GUN)); A("cring", (join(ring(.27, .34, .10, .17, 56, .012), gear(44, .33, .05, .85, 0).tf(T(0, 0, .22))), BRASS))
    A("cback", (lathe([(.118, -.02), (.105, -.075), (0, -.085)], 72, .004), RUBBER)); A("cglow", (lathe([(.30, 0), (.74, 0)], 96, 0), IRIS))
    A("csword", (leaf(1., .20, .016, .10, 60, 14, sharp=1.05).tf(Rx(-np.pi / 2)), SAIL)); A("cswordk", (join(leaf(.80, .085, .02, .16, 44, 10, sharp=1.05).tf(T(0, .02, -.006) @ Rx(-np.pi / 2)), leaf(.80, .085, .02, .16, 44, 10, sharp=1.05).tf(T(0, .02, .006) @ Rx(-np.pi / 2) @ Rz(np.pi))), PORC))
    A("cspar", (join(tube(np.array([(0, 0, 0), (0, .5, .004), (0, 1.0, .01)]), np.array([.020, .015, .008]), 10), tube(np.array([(.03, 0, .02), (.05, .5, .03), (.01, 1.0, .012)]), .006, 7), *[tube([(0, y, .0), (.04, y + .03, .026)], .004, 5) for y in np.linspace(.03, .93, 20)], *[tube([(0, y, .003), (mix(.12, .19, y), y + .05, .016)], .0045, 6) for y in np.linspace(.08, .88, 12)]), GUN))
    return L


def nested_head(o, M, st):
    """st: k0,k1,k2 assembly of the rings, ap giant aperture, crown opening list, gear phase, iris, lid, glow, core_scale."""
    b = Big(o, 9.); g = st.get("gear", 0.); C = M @ T(0, 0, st.get("corez", -.02)) @ S(CORE); op = [st.get("cp", .9)] * 6
    core(o, C, st.get("iris", 1), st.get("lid", (0, 0)), st.get("glow", 1), g * 3, op=op, brow_up=st.get("cbrow", .5)); tilt = [.0, .9, -.7]
    for i, (n, a) in enumerate([(9, .085), (12, .27), (12, .70)]):
        k = st.get(f"k{i}", 1.); q = ease(min(k * 1.6, 1)); sc = mix([.30, .30, .36][i], 1, q); sp = (1 - k) * (2.4 - i * .5) * (1 if i % 2 else -1); R = M @ T(0, 0, mix([-.10, -.42, -1.0][i], [0, -.02, -.06][i], q)) @ Rx((1 - q) * tilt[i] * 1.6) @ Rz(sp + g * [.5, -.28, .12][i]) @ S(sc if k > 0 else 1e-4); b.add(f"er{i}", R); b.add(f"eg{i}", R @ Rz(-g * [1.4, .9, .5][i]))
        for j in range(n): # porcelain segments fly in along their radius and seat, one after another
            s = ease((k * 1.9 - .55 - .5 * j / n) / .40); b.add(f"es{i}", R @ Rz(j * TAU / n) @ T((1 - s) * a * .8, 0, a * (.09 + (1 - s) * .5)) @ Ry((1 - s) * 1.9) @ S(max(s, 1e-3) if s < .15 else 1), seed=j * .37 % 1)
    q = ease(st.get("k0", 1.) * 2.2 - 1.); o.add("cback", M @ T(0, 0, -.06 * (1 - q)) @ S(q + 1e-3))
    for i, (Rr, n, z) in enumerate([(.128, 11, -.012), (.36, 13, -.04)]):
        k = st.get(f"k{i + 1}", 1.); ph = mix(.95, .02, np.clip(st.get("ap", 1.), 0, 1)); s = ease(k * 2 - .8)
        for j in range(n): b.add(f"eb{i}", M @ T(0, 0, z + .0011 * Rr * j * 3) @ Rz(j * TAU / n + g * .03) @ T(Rr, 0, 0) @ Rz(ph) @ Rx(.012) @ S(max(s, 1e-4)))
    h = st.get("shell", 1.)
    if h > 0:
        o.add("cglow", M @ T(0, 0, -.150) @ S(max(ease(h * 1.5), 1e-3)), tint=AMBER * 5.5 * st.get("glow", 1.) * h, seed=.4, ds=1.); H = M @ T(0, 0, (1 - ease(h)) * -.6) @ S(max(ease(h * 1.5), 1e-3)); b.add("chead", H); b.add("cheadp", H @ Rz((1 - ease(h)) * 1.4)); b.add("cthroat", H @ T(0, 0, -.12))
    cr = st.get("crown", 1.)
    if cr > 0:
        N_ = 9
        for j in range(N_):
            f = st["crownf"](j) if "crownf" in st else ease(cr * 1.8 - .8 * abs(j if j <= N_ / 2 else N_ - j) / (N_ / 2)); ang = mix(2.75, st.get("flare", 1.7) + .16 * np.cos(j * TAU / N_), f); L_ = [1.45, 1.35, 1.12, .84, .62, .62, .84, 1.12, 1.35][j] * st.get("crownL", 1.); P = M @ Rz(-j * TAU / N_) @ T(0, .80, -.10) @ Rx(-ang + .0) @ Rz(np.pi) @ S(min(1, .02 + f * 1.6) * L_); b.add("cbrow" if j == 0 else "cpetal", P, seed=j * .21, tint=(1, 1, 1) if j == 0 else st.get("petal", (1, 1, 1))); b.add("cpspar", P)
    fk = st.get("face", 1.)
    if fk > 0: o.light((M @ np.array([0, 0, .42, 1]))[:3], np.linalg.norm(M[:3, 0]) * .05, AMBER * 14 * st.get("glow", 1.) * fk)


def horns(o, M, k=1., L=5.2, sweep=-1.3, wig=(0, 0), lamp=1.):
    b = Big(o, 9.)
    for i, s in enumerate((-1, 1)):
        Q = M @ T(s * .42, .74, -.25) @ Ry(s * .34 + wig[i] * .3) @ Rx(-1.75 + wig[i] * .3); b.add("asock", Q @ S(1.2)); E = chain(b, Q, 26, max(L * k, .05), .085, .016, (-sweep * k, -s * .55), ds=9.) if False else chain(b, Q, 26, max(L * k, .05), .085, .016, (-sweep * k, s * .75)); o.add("lamp", E @ S(.07), tint=AMBER * 14 * lamp); o.light(E[:3, 3], .07 * np.linalg.norm(M[:3, 0]), AMBER * 30 * lamp)


def cleg(o, H, P, pole, L1, L2, fwd, k=1., toes=.5, arm=1., gear=0., s=1.):
    """k extends the telescopes; arm seats the thigh armour; s = units per head radius."""
    b = Big(o, 9. / s); H, P, pole = (np.asarray(v, float) for v in (H, P, pole)); A_ = P + np.array([0, .62 * s, 0]); K = ik(H, A_, L1, L2, pole); F = look(H, K - H, pole); l1 = np.linalg.norm(K - H); G = look(K, A_ - K, pole); l2 = np.linalg.norm(A_ - K); W = 2.0 * s
    b.add("chip", F @ S(1.9 * s)); [b.add("chipp", F @ Ry(q) @ S(2.0 * s)) for q in (np.pi / 2, -np.pi / 2)]; b.add("cthigh", F @ S(W, W, l1), ds=9.); b.add("cknee", look(K, K - H, pole) @ S(1.75 * s)); b.add("ccap", look(K, K - H, pole) @ S(1.75 * s)); b.add("ckneeg", F @ T(0, .72 * s, l1 - .30 * s) @ Rx(gear) @ S(1.75 * s))
    for r, z, sc in ((0, .02, 1.), (np.pi, .10, .72)): Q = F @ Rz(r) @ T(0, mix(1.5, .30, arm) * s, l1 * z) @ Rx((1 - arm) * .8) @ S(1.95 * s * sc, 1.9 * s, l1 * .93 * sc); b.add("carm", Q, seed=r); b.add("carms", Q)
    b.add("cshin", G @ S(W * .95, W * .95, l2 * .56), ds=9.); o.add("cshin2", G @ T(0, 0, l2 * .40) @ S(W * .9, W * .9, l2 * .60)); b.add("cshin", G @ T(0, 0, l2 * .72) @ S(W * .62, W * .62, l2 * .28), ds=9.); Q = G @ T(0, .24 * s, l2 * .03) @ S(1.25 * s, 1.2 * s, l2 * .60); b.add("carm", Q, seed=.5); b.add("carms", Q)
    for q in (-1, 1): piston(b, H + (K - H) * .22 + F[:3, 0] * q * .42 * s - F[:3, 1] * .2 * s, K + (A_ - K) * .13 + G[:3, 0] * q * .34 * s, .075 * s, pole)
    Fo = look(P, fwd); b.add("cfoot", Fo @ Rx(-np.pi / 2) @ S(1.5 * s)); b.add("cring", Fo @ Rx(-np.pi / 2) @ Rz(gear) @ S(1.5 * s))
    for a in (0, .95, -.95, 2.4, -2.4): Q = Fo @ Ry(a) @ T(0, .26 * s, .34 * s) @ Rx(mix(1.25, .20, toes)) @ S(1.55 * s); b.add("cclaw", Q, seed=a); b.add("cclawj", Q)
    return K


def mantle(o, M, n, spread, L, unfold, wave, side, start, w=1., curl=0.):
    b = Big(o, 9.); b.add("fanhub", M @ S(L * .11))
    for i in range(n):
        f = i / (n - 1); u = unfold(f) if callable(unfold) else unfold; a = start + side * spread * f; Li = L * (.60 + .40 * np.sin(np.pi * (f * .66 + .24))); wv = wave(f); Q = M @ Rz(-a) @ T(0, .06 * L, .006 * L * i) @ Rx(wv); X = Q @ S(side * Li, Li, Li); b.add("cspar", X @ S(1, .5, 1)); b.add("bl_mem", X @ S(w, .5, 1), seed=f, ds=9); b.add("bl_hinge", X @ T(0, .5, 0) @ S(1.9)); b.add("bl_hinge", X @ S(1.9))
        W = X @ T(0, .49, .006) @ Rx(curl + wv * .8) @ Rz(np.pi * .985 * (1 - u)); b.add("csword", W @ S(1.0, .80, 1), seed=f + .3, ds=9, tint=(.62, .46, .34)); b.add("cswordk", W @ S(1, .80, 1), seed=f)


def colossus(o, M, st):
    """M places the pelvis-to-shoulder keel centre; its scale converts head radii to world units. Feet are given in world space."""
    s = np.linalg.norm(M[:3, 0]); b = Big(o, 9.); br = st.get("breath", 0.); g = st.get("gear", 0.); grow = st.get("grow", 1.)
    # arched trunk: nine frames from tail to shoulder
    n = 9; fr = []
    for i in range(n):
        f = i / (n - 1); z = mix(-3.6, 3.4, f); y = 1.0 * np.sin(np.pi * (f * .9 + .06)) - .2; pitch = -np.cos(np.pi * (f * .9 + .06)) * .42; X = M @ T(0, y * grow, z * grow) @ Rx(-pitch * -1) @ S(1.55 * (.70 + .42 * np.sin(np.pi * (f * .8 + .12)))); fr.append(X); b.add("cv", X @ S(1, 1, 1.6)); b.add("cvp", X); b.add("cvg", X @ T(0, 0, .3) @ Rz(g * (1 if i % 2 else -1)))
        for q in (-1, 1): e = 1 + .03 * np.sin(br + f * 2); Y = X @ T(0, -.22, 0) @ S(q * .92 * e, 1.05, 1); b.add("crib", Y); b.add("cribp", Y @ T(0, 0, .0))
    for z, r, k_, x in ((-1.2, 1.0, 1, 0), (.35, .62, -1.6, .12), (1.45, .55, 1.8, -.1)): b.add("g60", M @ T(x, -.15, z) @ Ry(np.pi / 2) @ Rz(g * k_) @ S(r)); b.add("g40", M @ T(x + .22, -.15, z) @ Ry(np.pi / 2) @ Rz(g * k_) @ S(r * .8))
    # tail
    spine(b, M @ T(0, -.1, -3.8), 12, .52, 1.5, .28, bend=lambda f: (st.get("tail", -.05), st.get("tailx", 0.) * np.sin(f * 4)), hoops=1.0, spikes=.8)
    # neck: from the shoulder up, forward, and down to the hanging head
    nk = 13; Q = M @ T(0, .15, 3.7) @ Rx(-st.get("nk0", .95)); up_ = st.get("neck", 1.)
    for i in range(nk):
        f = i / (nk - 1); Q = Q @ Rx(mix(st.get("nk1", -.02), st.get("nk2", .27), f)) @ Ry(st.get("nky", 0.) / nk) @ Rz(st.get("nkz", 0.) / nk) @ T(0, 0, .60 * up_); X = Q @ S(mix(1.35, .95, f)); b.add("cv", X); b.add("cvp", X); b.add("cvg", X @ T(0, 0, .25) @ Rz(g * (1 if i % 2 else -1)))
    Hd = Q @ T(0, -.05, 1.25) @ Rx(st.get("hx", 0.)) @ Ry(st.get("hy", 0.)) @ Rz(st.get("hz", 0.)) @ S(st.get("hs", 1.45)); nested_head(o, Hd, st); horns(o, Hd, st.get("horn", 1.), wig=st.get("wig", (0, 0)), sweep=st.get("hsweep", -1.3))
    # legs
    Ks = []
    for i, (sx, z) in enumerate([(-1, 2.9), (1, 2.9), (-1, -2.7), (1, -2.7)]):
        H = (M @ np.array([sx * 1.15, .1, z, 1]))[:3]; pole = M[:3, :3] @ np.array([sx * .75, .55, .7 if z > 0 else -.8]) / s; fw = M[:3, 2].copy(); fw[1] = 0; Ks.append(cleg(o, H, st["feet"][i], pole, st.get("L1", 8.2) * s, st.get("L2", 10.6) * s, fw, toes=st.get("toes", [.5] * 4)[i], arm=st.get("arm", 1.), gear=g * 2 + i, s=s))
    # mantle
    mw = st.get("mwave", lambda sd: (lambda f: 0.)); sp = st.get("mspread", 1.)
    for sd in (-1, 1): B = M @ T(sd * .55, 1.25, .6) @ Rx(-st.get("mpitch", .25)) @ Ry(sd * st.get("mfold", .22)) @ Rz(-sd * .04); mantle(o, B, st.get("mn", 12), st.get("marc", 2.05) * sp, st.get("mL", 13.5), st.get("munfold", 1.), mw(sd), sd, sd * st.get("mstart", .05), w=.62)
    return dict(head=Hd, knees=Ks)
