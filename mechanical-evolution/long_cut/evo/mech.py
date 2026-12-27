"""Mechanisms for the transformations: telescopes that extend one stage at a time and lock, decks of blades that ratchet open singly.
Kept apart from parts.py so that a change here does not rebuild the baked worlds."""
import numpy as np
from . import parts
from .parts import *
SEQ = [False]                                   # inside a transformation the telescopes run stage by stage
FULL = {5: 5.3, 6: 7.4}
_bone = parts.bone


def clicks(t, a, b, n, hold=.34):
    """0..1 in n strokes, each followed by a moment at rest."""
    x = float(np.clip((t - a) / (b - a), 0, 1)) * n; k = np.floor(x)
    return 1. if k >= n else (k + float(ease((x - k) / (1 - hold)))) / n


def bone(o, A, B, up, r, n, l0, collar=True, taper=.86):
    if not SEQ[0] or n not in FULL: return _bone(o, A, B, up, r, n, l0, collar, taper)
    D = B - A; L = np.linalg.norm(D); F = look(A, D, up); Lf = max(FULL[n], L); l_ = max(l0, Lf / n * 1.12); e = (Lf - l_) / (n - 1); ls = min(l_, L); E = L - ls; z = 0.
    for i in range(n):
        q = 1. if i == 0 else float(np.clip((E - (i - 1) * e) / e, 0, 1)); z += 0 if i == 0 else q * e; ri = r * taper ** i; o.add(f"tel{i % 6}", F @ T(0, 0, z) @ S(ri, ri, ls), seed=.1 * i)
        nx = float(np.clip((E - i * e) / e, 0, 1)) if i < n - 1 else 1.                 # the clamp at this mouth opens while the next stage slides through it, then twists shut
        if collar: o.add("collar", F @ T(0, 0, z + ls - ri * .5) @ Rz(np.pi * .75 * nx) @ S(ri * (1 + .55 * np.sin(np.pi * nx) ** .7)))
    return F, L
parts.bone = bone


def fan(o, M, n, spread, L, unfold=1., wave=None, side=1, w=1., start=0., hub=True, twist=0., mem=None, curl=0., deck=None, turn=0.):
    """As parts.fan. `deck` 0..1: the leading blade travels and leaves the others behind it, one by one; `unfold` may be a function of the blade."""
    if hub: o.add("fanhub", M @ Rz(turn) @ S(L * .14))
    for i in range(n):
        f = i / max(n - 1, 1); g = f if deck is None else min(f, deck); a = start + side * spread * g; Li = L * (.70 + .30 * np.sin(np.pi * (f * .72 + .22))); wv = 0. if wave is None else wave(f); u = unfold(f) if callable(unfold) else unfold
        Q = M @ Rz(-a) @ T(0, .05 * L, .004 * L * i) @ Rx(wv) @ Ry(twist * side); X = Q @ S(side * w * Li, Li, Li); fl = 1. if deck is None else .30; o.add("bl_spar", X @ T(0, 0, .004 * (deck is not None)) @ S(1, .52, 1)); o.add("bl_mem", X @ S(1, .52, fl), mat=mem, seed=f); o.add("bl_hinge", X @ T(0, .52, 0) @ Rz(np.pi * u) @ S(1.6 * (1 + .5 * np.sin(np.pi * np.clip(u, 0, 1)))))
        W = X @ T(0, .52, .004) @ Rx(curl + wv * .6) @ Rz(np.pi * .985 * (1 - u)) @ S(1.25, .50, 1); o.add("bl_spar", W @ T(0, 0, .004 * (deck is not None))); o.add("bl_mem", W @ S(1, 1, fl), mat=mem, seed=f + .3); o.add("bl_hinge", X @ S(1.8))


def bolts(o, Q, out, turn):
    """The two hinge bolts of a shell plate backing out of their threads."""
    for s in (-1, 1): o.add("lidpin", Q @ T(s * (.20 + .30 * out), .01, 0) @ Ry(s * np.pi / 2) @ Rz(turn * s) @ S(.95))


class stagewise:
    def __enter__(s): s.k = SEQ[0]; SEQ[0] = True
    def __exit__(s, *a): SEQ[0] = s.k


def spine(o, M, n, step, scale0=1., scale1=.35, bend=lambda f: (0, 0), hoops=1., spikes=0., grow=1.):
    """As parts.spine, but the vertebrae leave the stack one after another. `grow` 0..1."""
    Q = M
    for i in range(n):
        f = i / max(n - 1, 1); k = float(ease(np.clip(grow * (n + 1.5) - i, 0, 2.5) / 2.5)); b = bend(f); s = mix(scale0, scale1, f); Q = Q @ Rx(b[0] * k) @ Ry(b[1] * k) @ T(0, 0, -step * s * k); X = Q @ S(s * mix(.55, 1, k)); o.add("vert", X @ Rz((1 - k) * 2.2)); o.add("vball", X @ T(0, 0, .5 * step * k)); o.add("hoop", X @ S(1, 1, hoops + .02))
        if spikes > 0: o.add("spike", X @ T(0, .5, 0) @ Rx(-np.pi / 2 - .5) @ S(1, 1, spikes * k + 1e-3)); [o.add("spike", X @ T(sd * .5, .1, 0) @ Ry(sd * np.pi / 2) @ Rx(-.4) @ S(1, 1, spikes * .8 * k + 1e-3)) for sd in (-1, 1)]


# ---- joints and limbs, second build ------------------------------------------------------------------------------------------
# The legs leave the body on brackets, through a gap the shell keeps open for them; plates ride above the thigh on posts; pistons work on
# the inside of the knee. Nothing here shares space with anything it is not bolted to.
WIDE = 1.6                                       # how much stouter every leg is than parts.leg
AZ = {1: 50., 2: 98., 3: 180., 4: -98., 5: -50.}     # where each shell plate sits round the body, degrees from the top
SHELL = {1: "plateA", 2: "plateB", 3: "petal", 4: "plateB", 5: "plateA"}
PIV = (.95, -.84)                                # hip pivot, outside the shell


def petal_frame(M, i, a): return M @ Rz(-np.radians(AZ[i])) @ T(0, np.sin(2.62), np.cos(2.62)) @ Rx(-a)
def plate(o, X, p, seed=None):
    n = SHELL[p]; o.add(n, X, seed=.17 * p if seed is None else seed); o.add({"petal": "petalin"}.get(n, n + "in"), X)
def petals(o, M, op, which=range(1, 6), scale=1.):
    for i in which: Q = petal_frame(M, i, op[i]); plate(o, Q @ S(scale), i); o.add("hinge", Q)


def gears_(o, M, ph, s):
    """The side train of parts.gears at a size that turns inside the closed shell."""
    Q = M @ T(s * .765, -.02, -.10) @ Ry(np.pi / 2 * s) @ S(.70); a = ph * s; p = np.array([0, .56]); p2 = np.array([.36, -.30]) / np.hypot(.36, .30) * .64; th = np.arctan2(p2[1], p2[0]); o.add("sidep", Q @ T(0, 0, .055)); o.add("g40", Q @ Rz(a)); o.add("g16", Q @ T(*p, 0) @ Rz(-a * 40 / 16 + np.pi / 16 + np.pi / 2 * (1 + 40 / 16))); o.add("g24", Q @ T(*p2, 0) @ Rz(-a * 40 / 24 + th * (1 + 40 / 24) + np.pi + np.pi / 24)); [o.add("axle", Q @ T(*q, 0)) for q in ((0, 0), p, p2)]


def core(o, M, iris=1., lid=(0, 0), glow=1., gear=0., op=None, brow_up=0., which=range(1, 6), look2=(0, 0), mounts=True):
    o.add("hull", M); o.add("rearhub", M @ Rz(gear * .5)); [gears_(o, M, gear, s) for s in (-1, 1)]; eye(o, M, iris, lid, glow, look2=look2); petals(o, M, op if op is not None else [0] * 6, which); brow(o, M, brow_up)
    if mounts:
        for sx in (-1, 1):
            for z in (.32, -.52): d = np.array([sx * PIV[0], PIV[1], 0.]) / np.hypot(*PIV); o.add("hiparm", M @ look(d * .66 + [0, 0, z * .82], d * np.hypot(*PIV) - d * .66 + [0, 0, z * .18], (0, 0, 1)))
    o.light((M @ np.array([0, 0, .78, 1]))[:3], .16 * np.linalg.norm(M[:3, 0]), AMBER * 3.2 * glow * iris * (1 - .5 * (lid[0] + lid[1])))


def limb(o, A, B, up, r, n, l0, taper):
    """One leg segment: nested tubes, fluted outside and polished inside, a bolted cuff at every mouth."""
    D = B - A; L = np.linalg.norm(D); F = look(A, D, up); sw = SEQ[0] and n in FULL; Lf = max(FULL.get(n, L), L) if sw else L; ls = min(max(l0, Lf / n * 1.12), L); e = (Lf - ls) / (n - 1); E = L - ls; z = 0.
    for i in range(n):
        q = 1. if i == 0 or not sw else float(np.clip((E - (i - 1) * e) / max(e, 1e-6), 0, 1)); z = z + (0 if i == 0 else q * e) if sw else (L - ls) * i / (n - 1); ri = r * taper ** i; o.add("tubeA" if i % 2 == 0 else "tubeB", F @ T(0, 0, z) @ S(ri, ri, ls), seed=.1 * i)
        nx = float(np.clip((E - i * e) / max(e, 1e-6), 0, 1)) if sw and i < n - 1 else 1.
        if i < n - 1 or i == 0: o.add("cuff", F @ T(0, 0, z + ls - ri * .6) @ Rz(np.pi * .75 * nx) @ S(ri * (1 + .30 * np.sin(np.pi * nx) ** .7)))
    return F, L, ls


def leg(o, H, P, pole, L1, L2, r=.085, n=(3, 4), l0=(.62, .72), toes=.6, fair=None, fwd=(0, 0, 1), k=1., piston_on=True, guard=1., foot=True, steady=False):
    H, P, pole = (np.asarray(v, float) for v in (H, P, pole)); r = r * WIDE; k = k * 1.25; K = ik(H, P, L1, L2, pole); A = P + np.array([0, .10 * k * foot, 0]); N_ = np.cross(P - H, pole); u1, u2 = (np.cross(N_, K - H), np.cross(N_, A - K)) if steady else (pole, pole)      # the outside of the knee, which stays the outside when the thigh swings past upright
    F, l1, s1 = limb(o, H, K, u1, r, n[0], min(l0[0], L1), .87); G, l2, s2 = limb(o, K, A, u2, r * .80, n[1], min(l0[1], L2), .87)
    o.add("coxa", F @ S(k)); o.add("yoke", F @ S(k * .95)); J = look(K, K - H, u1); o.add("joint", J @ S(k)); o.add("fork", F @ T(0, 0, l1) @ Ry(np.pi) @ S(k * 1.15, k * 1.25, k)); o.add("fork", G @ S(k * .98, k * 1.1, k))
    if piston_on:                                # two rams inside the knee
        for s in (-1, 1): piston(o, K - F[:3, 2] * min(.76 * l1, 1.55) - F[:3, 1] * r * 1.45 + F[:3, 0] * r * .75 * s, K + G[:3, 2] * min(.30 * l2, .80) - G[:3, 1] * r * 1.1 + G[:3, 0] * r * .6 * s, r * .24)
    a, b = K - F[:3, 2] * min(.50 * l1, .95) + F[:3, 0] * r * 1.15, K + G[:3, 2] * min(.22 * l2, .55) + G[:3, 0] * r * .95; c = K + F[:3, 0] * (.34 * k); Q = [(1 - u) ** 2 * a + 2 * u * (1 - u) * c + u * u * b for u in np.linspace(0, 1, 9)]       # hydraulic line over the knee
    for p, q in zip(Q[:-1], Q[1:]): o.add("hose", look(p, q - p, F[:3, 0]) @ S(r * .15, r * .15, np.linalg.norm(q - p)))
    for p in (a, b): o.add("pend", T(*p) @ S(r * .17))
    if guard: o.add("shin", G @ T(0, r * .10, min(.24 * l2, .62) + .06 * k) @ S(r * 2.35, r * 2.35, min(.42 * l2, 2.4)), seed=.4)
    if not foot: return F, G, K
    Fo = np.eye(4); Fo[:3, :3] = look((0, 0, 0), np.asarray(fwd, float))[:3, :3]; Fo[:3, 3] = P; o.add("ankle", Fo @ T(0, .06 * k, 0) @ S(k))
    for a in (np.pi / 2, np.pi / 2 + 2.09, np.pi / 2 - 2.09): o.add("claw", Fo @ T(0, .05 * k, 0) @ Ry(-a) @ T(.06 * k, 0, 0) @ Rz(mix(1.15, -.06, toes)) @ S(k))
    return F, G, K
def nrm_(v): return v / max(np.linalg.norm(v), 1e-9)


def armour(F, r, lift=.17):
    """Where a shell plate rides on the thigh: clear of the tubes and cuffs."""
    return F @ T(0, r * WIDE * 1.36 + lift, .46) @ Rx(.06)
def posts(o, F, C, r, u):
    """Two bands close on the thigh and hold the plate up on posts. u 0..1."""
    for z_, m_ in ((.30, 0), (1.12, .5)):
        q = float(np.clip(u * 1.5 - m_, 0, 1))
        if q <= 0: continue
        R_ = r * WIDE; o.add("cuff", F @ T(0, 0, .46 + z_) @ Rz(np.pi * 1.2 * q) @ S(R_ * (1.0 + .5 * (1 - q)))); y = -.5 + np.sqrt(max(.93 ** 2 - (z_ - .867) ** 2, 0)); p = F[:3, 3] + F[:3, 1] * R_ + F[:3, 2] * (.46 + z_); t_ = (C @ np.array([0, y - .01, z_, 1]))[:3]; o.add("prod", look(p, (t_ - p) * q, F[:3, 0]) @ S(.030, .030, np.linalg.norm(t_ - p) * q))


def extra_parts():
    from . import mesh as m
    from .mesh import cyl, ring, lathe, extrude, tube, ball, box, screw, circle, capsule2, spring, join
    L = {}; A = L.__setitem__; th = np.linspace(0, TAU, 120, endpoint=False); fl = 1 - .075 * (np.cos(th * 10) > .25) * 1.; c = np.stack([np.cos(th) * fl, np.sin(th) * fl], 1)
    A("tubeA", (extrude([c, circle(.78, 40, ccw=False)], 0, 1, .010), GUN)); A("tubeB", (lathe([(.80, 0), (.97, 0), (.97, 1), (.80, 1)], 40, .012, closed=True), CHROME))
    A("cuff", (join(ring(.90, 1.20, -.95, .75, 48, .05), ring(.95, 1.36, -.34, .34, 48, .06), ring(.88, 1.28, .62, .82, 48, .04), around(screw(.13).tf(T(1.33, 0, 0) @ Ry(np.pi / 2)), 8), *[box(.20, .34, .52, .04).tf(Rz(a) @ T(1.36, 0, 0)) for a in (np.pi / 8, np.pi / 8 + np.pi)], *[cyl(.075, -.34, .34, 14, .015).tf(Rz(a) @ T(1.42, 0, 0)) for a in (np.pi / 8, np.pi / 8 + np.pi)]), BRASS))
    g = lambda s: m.gear(24, .165, .05, .2, 0).tf(T(s * .118, 0, 0) @ Ry(np.pi / 2)); A("joint", (join(cyl(.145, -.09, .09, 44, .014).tf(Ry(np.pi / 2)), g(1), g(-1), *[cyl(.10, .14, .175, 6, .010).tf(Ry(s * np.pi / 2)) for s in (-1, 1)], *[around(screw(.018).tf(T(.118, 0, .147)), 6).tf(Ry(s * np.pi / 2)) for s in (-1, 1)]), BRASS))
    A("ap", (blade_iris(), RUBBER))      # blackened, so the pupil stays dark with the sun in its face
    A("hose", (cyl(1, 0, 1.06, 12, 0.), RUBBER)); L_ = np.hypot(*PIV) - .66; A("hiparm", (join(lathe([(0, -.05), (.17, -.05), (.17, .03), (.125, .06), (.105, .18), (.100, L_ - .20), (.135, L_ - .15), (.135, L_ - .06), (0, L_ - .06)], 40, .012), around(screw(.024).tf(T(.145, 0, .03)), 8), *[box(.024, .07, L_ - .26, .008).tf(Rz(a) @ T(0, .115, (L_ - .06) / 2)) for a in np.arange(4) * TAU / 4]), GUN))
    A("ankle", (join(ball(.075, 3).tf(T(0, .085, 0)), ring(.055, .105, .02, .055, 36, .010).tf(Rx(-np.pi / 2)), lathe([(0, .05), (.07, .05), (.115, .0), (.135, -.05), (.11, -.085), (0, -.085)], 40, .012).tf(Rx(-np.pi / 2) @ T(0, 0, .02)), around(screw(.016).tf(T(.085, 0, .035)), 6).tf(Rx(-np.pi / 2))), BRASS))
    A("claw", (join(extrude([capsule2((0, 0), (.15, 0), .046, .034)], -.030, .030, .010).tf(Rx(-np.pi / 2)), extrude([capsule2((.15, 0), (.29, -.03), .036, .012)], -.022, .022, .008), cyl(.026, -.046, .046, 16, .006).tf(T(.15, 0, 0)), box(.09, .022, .066, .008).tf(T(.09, -.040, 0))), GUN))
    # shin guard: unit half pipe along +z over +y, pointed toward the foot
    def f(u, v): w = 1.10 * np.clip(1.18 - .62 * v - .5 * np.maximum(v - .8, 0), 0, 1) * np.sqrt(np.clip(.25 + v * 4, 0, 1)); a = (u - .5) * 2 * w; q = .46 + .05 * np.sin(np.pi * v); return np.stack([-q * np.sin(a), q * np.cos(a), v], -1)
    A("shin", (m.sheet(f, 22, 40, .050), PORC))
    for n, w in (("plateA", .44), ("plateB", .33)): A(n, (petal_mesh(w0=w), PORC)); A(n + "in", (join(*[tube(petal_mesh(w0=w, r=.955).p.reshape(-1, 3)[[i * 44 + j for j in range(3, 41, 3)]], .018, 8) for i in (7, 15, 22)]), GUN))
    from . import hand; L.update(hand.build())
    # sand banked round the fallen body (open at the top), and a length of furrow wall
    def sand(f, sx, sz, n_=72):
        q = np.linspace(-1, 1, n_); X_, Z_ = np.meshgrid(q * sx, q * sz, indexing="ij"); Y_ = f(X_, Z_); ii = (np.arange(n_ - 1)[:, None] * n_ + np.arange(n_ - 1)).ravel(); return Mesh(np.stack([X_, Y_, Z_], -1).reshape(-1, 3), np.concatenate([np.stack([ii, ii + 1, ii + n_], 1), np.stack([ii + 1, ii + n_ + 1, ii + n_], 1)]), 0, 0, 80)
    nz = lambda x, z, k, s_: m.noise(np.stack([x * k, z * k, np.full(x.shape, s_)], -1).reshape(-1, 3)).reshape(x.shape)
    def bank_(x, z): r = np.hypot(x, z * .92); a = np.arctan2(x, z); R = 1.22 + .10 * np.sin(a * 2 + .6); hi = .47 - .20 * np.cos(a) ** 3 * (np.cos(a) > 0) + .10 * np.sin(a * 2 + 1) + .38 * nz(x, z, .9, 3.); out = np.clip((r - R) / (1.55 + .5 * nz(x, z, .7, 9.)), 0, 1); return np.where(r < R, hi * (.55 + .45 * np.clip(r / R, 0, 1) ** 2), hi * (1 - out) ** 1.7) + .07 * nz(x, z, 3.2, 5.) - .22 * np.clip((r - 2.3) / .5, 0, 1)
    A("sandbank", (sand(bank_, 3., 3., 110), DUNE)); A("sandberm", (sand(lambda x, z: .42 * np.exp(-(x / .42) ** 2) * np.clip(1.15 - np.abs(z) ** 2.2, 0, 1) * (1 + .7 * nz(x, z, 1.7, 2.)) - .16 * np.clip(np.hypot(x, z) - .75, 0, 1), 1.1, 1.1), DUNE))
    return L
