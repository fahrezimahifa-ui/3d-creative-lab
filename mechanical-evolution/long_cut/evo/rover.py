"""After the fall. It cannot rise on these legs. A lost gear rolls past and shows it another way: the legs curl up into wheels."""
import os
from .direct import *
from . import act1 as A, storm as S_, mech, worlds
from .storm import HT, HS, DOWN, body, air, blow, relics, ONE
from .mesh import *
from .parts import *
V = A.V; HIP = A.HIP; PLATE = A.PLATE
_z = np.load(os.path.join(os.path.dirname(__file__), "patch.npz")); PATCH = {k: _z[k] for k in _z.files}
_P = PATCH["v"]["p"]; PX, PZ = _P[..., 0], _P[..., 2]; _dx, _dz = float(PX[1, 0] - PX[0, 0]), float(PZ[0, 1] - PZ[0, 0])
N = 16; LK = 7.4 / N; TH = TAU / N; C0 = V(LK / 2, LK / (2 * np.tan(TH / 2)), 0); RC = C0[1]; TYRE = .285; RO = RC + TYRE      # one shin, sixteen links, one rim


# ---- parts -----------------------------------------------------------------------------------------------------------------
def build():
    L = {}; Ad = L.__setitem__; th = np.linspace(0, TAU, 100, endpoint=False); fl = 1 - .075 * (np.cos(th * 10) > .25); c = np.stack([np.cos(th) * fl, np.sin(th) * fl], 1) * .135; Y90 = Ry(np.pi / 2)
    Ad("wlink", (join(extrude([c, circle(.100, 40, ccw=False)], .070, LK - .070, .008), *[box(.030, .110, .20, .008).tf(T(s * .118, -.02, z)) for s in (-1, 1) for z in (.085, LK - .085)]), GUN))
    Ad("wcore", (cyl(.098, .02, LK - .02, 32, .004), CHROME))
    g = gear(20, .128, .030, .2, 0)
    Ad("wknuck", (join(cyl(.112, -.125, .125, 40, .010).tf(Y90), *[g.tf(T(s * .150, 0, 0) @ Y90) for s in (-1, 1)], *[cyl(.060, .160, .188, 6, .008).tf(Ry(s * np.pi / 2)) for s in (-1, 1)], *[around(screw(.012).tf(T(.088, 0, .166)), 6).tf(Ry(s * np.pi / 2)) for s in (-1, 1)]), BRASS))
    pad = [box(.285, .060, LK * 1.10, .018).tf(T(.1425, .195, LK / 2))]
    for z in (.10, .33): pad.append(box(.275, .075, .085, .016).tf(T(.150, .245, z) @ Ry(.42)))
    Ad("wpad", (join(*pad), RUBBER)); Ad("wclaw", (join(box(.30, .022, .05, .006).tf(T(.15, .152, LK * .28)), box(.30, .022, .05, .006).tf(T(.15, .152, LK * .72))), CHROME))
    Ad("whub", (join(cyl(.215, -.15, .15, 56, .016), ring(.20, .285, -.045, .045, 56, .012), gear(36, .262, .030, .2, 0).tf(T(0, 0, .105)), gear(36, .262, .030, .2, 0).tf(T(0, 0, -.105)), *[cyl(.058, .20, .315, 20, .008).tf(Rz(k * TAU / 8) @ Y90) for k in range(8)], around(screw(.020).tf(T(.165, 0, .150)), 10), cyl(.085, .14, .25, 6, .014), cyl(.13, -.42, -.14, 36, .012)), BRASS))
    Ad("wleaf", (leaf(.60, .44, .030, .16, back=-.10, sharp=1.5), PORC)); Ad("wnut", (join(cyl(.105, 0, .10, 40, .02), ball(.075, 3).tf(T(0, 0, .10) @ S(1, 1, .7))), BRASS))
    Ad("lost", (join(gear(22, .40, .085, .16, 5), ring(.10, .17, -.075, .075, 32, .01)), RUST))
    return L


# ---- time ------------------------------------------------------------------------------------------------------------------
_k = np.arange(-1.5, 17., .005)
def ch(ks, f=2., d=.55, add=0.):
    """A mass on a spring pulled by targets that change at once."""
    tg = np.array([k[1] for k in ks], float)[np.clip(np.searchsorted([k[0] for k in ks], _k, "right") - 1, 0, None)]; tg = np.convolve(np.pad(tg, 8, "edge"), np.ones(17) / 17, "valid"); w = TAU * f; x, v = tg[0], 0.; out = np.empty(len(_k))
    for i in range(len(_k)):
        for _ in range(2): v += (w * w * (tg[i] - x) - 2 * d * w * v) * .0025; x += v * .0025
        out[i] = x
    return out + add
def roam(s, *f): return sum(np.sin(TAU * q * _k + s * 2.4 + 1.7 * i) / (i + 1) for i, q in enumerate(f)) / 1.6
def at(c, t): return float(np.interp(t, _k, c))
def blink(t, *ts): return max([float(np.interp(t - a, [0, .11, .16, .40], [0, 1, 1, 0], )) ** 1.0 * h for a, h in ts] + [0.])

U0 = 15.88; B00, F00, _ = S_.pose(U0); XB, ZB = float(B00[0, 3]), float(B00[2, 3]); YAW0 = float(np.arctan2(B00[0, 2], B00[2, 2]))

# ---- distress: 0 .. 5.6 ----------------------------------------------------------------------------------------------------
dY = ch([(-1, 0), (.10, .06), (.62, -.04), (1.05, .10), (1.42, .46), (1.78, .58), (2.02, -.10), (2.40, .02), (2.95, .06), (3.4, .02), (4.02, .08), (4.46, .02), (4.80, .34), (5.15, .24), (5.45, .10)], 1.9, .50) + .018 * roam(1, .62, 1.4, 2.3)
dP = ch([(-1, 0), (.12, -.10), (.60, .04), (1.05, -.14), (1.42, -.26), (1.78, -.32), (2.00, .22), (2.42, .12), (2.90, .02), (3.40, .10), (3.85, .04), (4.20, -.08), (4.52, .04), (4.78, -.24), (5.2, -.12), (5.5, .02)], 1.8, .50) + .014 * roam(2, .8, 1.7, 2.9)
dA = ch([(-1, 0), (.10, .20), (.60, -.24), (1.02, .08), (1.50, -.10), (1.80, .10), (2.10, .02), (2.66, .16), (3.05, .24), (3.42, .05), (3.80, -.26), (4.18, .20), (4.55, -.18), (4.82, .02), (5.3, .06)], 1.9, .58) + .012 * roam(3, .5, 1.2)
dR = ch([(-1, 0), (.12, .06), (.60, -.10), (1.05, .05), (1.42, .13), (1.62, -.10), (1.82, .12), (2.02, -.14), (2.5, -.04), (3.05, .10), (3.6, -.05), (3.95, -.10), (4.2, .13), (4.55, -.07), (4.85, .04)], 1.8, .46) + .014 * roam(4, .7, 1.6, 2.7)
dLX = ch([(-1, .3), (.08, .75), (.34, .55), (.55, -.80), (.80, -.55), (1.00, .20), (1.42, 0), (2.06, -.1), (2.70, .85), (3.02, .70), (3.24, .45), (3.42, .10), (3.58, -.25), (3.74, -.55), (3.92, -.85), (4.16, .80), (4.52, -.80), (4.76, 0)], 7., .78)
dLY = ch([(-1, .5), (.08, .10), (.55, .20), (1.00, .85), (1.42, .30), (2.02, -.55), (2.70, .35), (3.02, .0), (3.42, -.25), (3.9, -.10), (4.16, .60), (4.52, -.10), (4.76, .30)], 7., .78)
dI = ch([(-1, .80), (.10, .95), (1.0, 1.05), (1.45, .70), (2.05, .82), (2.72, .95), (4.16, .78), (4.72, 1.12), (5.1, 1.0)], 4.5, .55)
dU = ch([(-1, .25), (.10, .02), (.62, .10), (1.42, .40), (2.04, .52), (2.45, .46), (2.72, .12), (3.4, .20), (4.2, .10), (4.72, -.02)], 4., .70); dL = ch([(-1, .22), (.10, .02), (1.42, .42), (2.04, .34), (2.72, .08), (4.2, .16), (4.72, -.02)], 4., .70)
dF = [ch([(a + dt, v * m) for a, v in ((-1, -.05), (.10, -.55), (.62, -.30), (1.02, -.70), (1.45, .10), (2.02, .55), (2.55, .62), (2.78, -.10), (3.5, .05), (4.18, .20), (4.74, -.85), (5.2, -.55))], 2.3 * r, .26) for dt, m, r in ((0, 1, 1), (.05, .9, 1.12))]
dO = ch([(-1, .22), (.1, .34), (1.45, .12), (2.05, .02), (2.74, .22), (4.2, .16), (4.74, .55), (5.2, .42)], 2.6, .45)
SLIP = [ch([(-1, 0), (1.46, .0), (1.62, .28), (1.80, .55), (1.98, 1.)], 2.6, .7), ch([(-1, 0), (1.55, .22), (1.72, .40), (1.94, 1.)], 2.4, .7)]
FALLS = 5.30
def lying(t):
    u = U0 + max(t, -1.4); B, f, _ = S_.pose(min(u, U0)); br = .035 * np.sin((u - DOWN) * 3.4) - .035 * np.sin((U0 - DOWN) * 3.4); B = T(0, at(dY, t) + br, 0) @ B @ Ry(.45 * at(dA, t)) @ Rx(at(dP, t)) @ Rz(.8 * at(dR, t)); f = [np.array(q) for q in f]
    for i in (0, 1):
        d = nrm((f[i] - B[:3, 3]) * V(1, 0, 1)); q = f[i] + d * .75 * at(SLIP[i], t); q[1] = HT(q[0], q[2]) - .09; f[i] = q
    return B, f
GP = [(1.0, (-2.6, 0, 52.8)), (1.45, (-2.2, 0, 56.6)), (1.9, (-1.7, 0, 61.3)), (2.35, (-1.6, 0, 66.2)), (2.75, (-1.9, 0, 70.8)), (3.05, (-1.3, 0, 74.6)), (3.35, (.6, 0, 77.6)), (3.65, (3.1, 0, 78.95)), (3.95, (5.6, 0, 79.2)), (4.35, (8.3, 0, 79.0)), (4.8, (11.0, 0, 78.4)), (5.6, (14.8, 0, 77.2))]
_gt = np.arange(.9, 5.7, .01); _gp = np.array([path3(q, GP) for q in _gt]); _gs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_gp, axis=0), axis=1))])
def lost_gear(t):
    q = V(*[np.interp(t, _gt, _gp[:, k]) for k in range(3)]); e = V(*[np.interp(t + .03, _gt, _gp[:, k]) for k in range(3)]); w = V(*[np.interp(t - .03, _gt, _gp[:, k]) for k in range(3)]); d = nrm(e - w) if np.linalg.norm(e - w) > 1e-6 else V(1, 0, 0); hop = .05 * abs(np.sin(t * 9)); q[1] = .5 * (HT(q[0], q[2]) + HT(q[0] + .15, q[2])) + .385 + hop; s = np.interp(t, _gt, _gs)
    M = look(q, np.cross(V(0, 1, 0), d)) @ Ry(.10 * np.sin(t * 4.)) @ Rx(.10 * np.sin(t * 5.1)); return M @ Rz(-s / .40), q


# ---- from legs to wheels: its own clock, 0 .. 12.4 ----------------------------------------------------------------------------
OFFS = (0., .55, .28, .85)
CAR = (2.18, 1.95)                               # where the wheels stand, half track and half base
yaw_ = YAW0
def cw(p): return Ry(yaw_)[:3, :3] @ V(*p)
def tau(i, w): return w - OFFS[i]
def curl(i, w):
    """Every hinge of leg i: from the toe inward, each a little after the last."""
    q = (tau(i, w) + .25 - np.arange(N - 1, -1, -1) * .200) / 1.25; q = np.clip(q, 0, 1); e = q * q * q * (q * (q * 6 - 15) + 10); a = TH * e; a[0] = 0.; return a
CLOSE = -.25 + 15 * .200 + 1.25 - .22             # the last hinge seats
def chain2(i, w):
    a = np.cumsum(curl(i, w)); d = np.stack([np.cos(a), np.sin(a)], 1) * LK; return np.concatenate([[[0, 0]], np.cumsum(d, 0)]), a
def flat(i, w):
    """Where the shin lies on the sand: frame at the knee, x along the leg, y the way it curls."""
    sx, sz = HIP[i]; c = -sx * sz; k = key(tau(i, w), (-1.3, 0), (.9, 1)); ang = np.radians(mix(28., 41., k)); d = cw((sx * np.cos(ang), 0, sz * np.sin(ang))); K = V(XB, 0, ZB) + d * mix(4.3, 3.35, k); K[1] = HT(K[0], K[2]) + .20 + 2.6 * (1 - k) ** 1.3
    E = K + d * 6.6; E[1] = HT(E[0], E[2]) + .16; b = c * np.cross(V(0, 1, 0), d); Q = K + d * 2.2 + b * 1.9; Q[1] = HT(Q[0], Q[2]) + .18; rise = key(tau(i, w), (1.2, 0), (4.4, 1)); Km = K + d * 1.7; Km[1] = HT(Km[0], Km[2]) + .20      # as it gets shorter it settles on the ground that is left under it
    x = nrm(mix(E - K, Km - K, rise)); Q = mix(Q, K + d * 1. + b * 1.5, rise); Q[1] = HT(Q[0], Q[2]) + .19; n = np.cross(x, Q - K); n = nrm(n); y = np.cross(n, x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, n, K; return M, c
TILT = 6.0
def tilt(i, w): return float(np.clip(at(TL, tau(i, w)), 0, 1.12))
TL = ch([(-1, 0), (TILT, 1.)], .52, .78)
RISE = 8.45
rY = ch([(-1, 0), (.2, .10), (2.6, .04), (4.6, .12), (6.2, .02), (7.6, -.08), (RISE, 1.0)], .95, .42); rP = ch([(-1, 0), (.3, .06), (1.8, -.04), (3.4, .05), (5.5, 0), (7.5, .06), (RISE - .05, -.13), (RISE + .5, .05), (9.3, -.05), (9.9, .05), (10.5, -.10)], 1.5, .42) + .012 * roam(5, .6, 1.3)
rR = ch([(-1, 0), (.5, .05), (1.9, -.06), (3.3, .05), (5., -.03), (RISE + .04, .12), (RISE + .36, -.07), (9.4, .04), (10., -.03)], 1.6, .38) + .010 * roam(6, .5, 1.1); rA = ch([(-1, 0), (.4, -.10), (1.6, .12), (3.0, -.08), (5., .06), (7.6, 0), (9.2, -.10), (9.8, .10), (10.3, 0)], 1.4, .6)
SPIN = ch([(-1, 0), (9.35, .35), (9.75, -.25), (10.15, .3), (10.55, 1.6), (10.85, 6.), (11.2, 14.)], 1.6, .8)
STEER = ch([(-1, 0), (9.2, -.42), (9.68, .40), (10.15, 0)], 2.0, .5)
STEER = STEER * .55      # further and the tyres meet their own arms
def contact(p, ax, wd=.285, ro=RO):
    """Height at which a wheel of this lean only touches the sand: every point of both its rims is asked."""
    e1 = nrm(np.cross(ax, (0, 1., 0)) + V(1e-6, 0, 0)); e2 = np.cross(ax, e1); an = np.arange(20) * TAU / 20; h = -9.
    for s in (-wd, wd):
        for q in an: d = ax * s + ro * (e1 * np.cos(q) + e2 * np.sin(q)); h = max(h, HT(p[0] + d[0], p[2] + d[2]) - d[1])
    return h
def wheel(i, w):
    """The ring's frame (x, y in its plane, origin at its root), where its hub is, how far it stands."""
    M, c = flat(i, w); sx, sz = HIP[i]; q = tau(i, w); s = at(HUB, q); k = tilt(i, w)
    if k <= 1e-4: return M, c, s, 0.
    Hf = M @ T(*C0); lean = float(k); st = at(STEER, w) * (sz > 0); R = Ry(yaw_ + st); N_ = c * -sx * R[:3, 0]; x = V(0, 1., 0); G_ = np.eye(4); G_[:3, 0], G_[:3, 1], G_[:3, 2] = x, np.cross(N_, x), N_; g = V(XB, 0, ZB) + cw((sx * CAR[0], 0, sz * CAR[1])); G_[:3, 3] = g; H_ = mlerp(Hf, G_, min(lean, 1.)); ov = lean - min(lean, 1.)
    if ov: H_[:3, :3] = Rot.from_rotvec(cw((0, 0, -sx * ov * .7))).as_matrix() @ H_[:3, :3]
    b = ease(min(k * 1.6, 1)); H_[1, 3] = mix(Hf[1, 3], contact(H_[:3, 3], H_[:3, 2]) - .11, b); return H_ @ T(*-C0), c, s, k
HUB = ch([(-1, 0), (CLOSE + .12, 1.)], 1.05, .78)
_kk = np.cumsum(SPIN) * .005
def hull(w):
    """The body: half buried, then lifted between its wheels."""
    r = at(rY, w); g = np.mean([HT(*(V(XB, 0, ZB) + cw((a * CAR[0], 0, b * CAR[1])))[[0, 2]]) for a in (-1, 1) for b in (-1, 1)]); fr, bk = [np.mean([HT(*(V(XB, 0, ZB) + cw((a * CAR[0], 0, b)))[[0, 2]]) for a in (-1, 1)]) for b in (CAR[1], -CAR[1])]; k = np.clip(r, 0, 1); y = mix(float(B00[1, 3]), g + 2.18, r); pt_ = mix(-.17, np.arctan2(bk - fr, 2 * CAR[1]), k)
    return T(XB, y, ZB) @ Ry(yaw_ + at(rA, w)) @ Rx(pt_ + at(rP, w)) @ Rz(mix(.10, 0, k) + at(rR, w))
def click(q, a, d=.20): x = np.clip((q - a) / d, 0, 1); return float(1 - (1 - x) ** 3 * np.cos(4.2 * x)) if x < 1 else 1.
EPS = 1e-3
import os
LIFT, ARC, PW, CV = .75, (1.6, 1.12), .36, .8
def rolling_leg(o, B, i, w, plate=0.):
    q = tau(i, w); M, c, s, k = wheel(i, w); p2, a2 = chain2(i, w); sx, sz = HIP[i]; roll = np.interp(w, _k, _kk) * (k > .5); H = A.hip(B, i)
    Q0 = M @ T(*C0) @ Rz(roll * c * -sx) @ T(*-C0) if k > .5 else M
    for j in range(N):
        X = Q0 @ T(p2[j, 0], p2[j, 1], 0) @ Rz(a2[j]) @ LINK; tp = mix([1., .97, .94, .91, .88, .86][min(int(j / N * 6), 5)], 1., key(q, (.3, 0), (CLOSE, 1))); Z_ = X @ S(tp, tp, 1); o.add("wlink", Z_, seed=.1 * (j % 7)); o.add("wcore", Z_); pd = click(q, CLOSE + .95 + .055 * ((j * 5) % N), .26); o.add("wknuck", X @ S(tp) @ Rx(a2[j] * 2)); pr = max(pd, EPS)
        for sd in (-1, 1): Y = X @ S(sd, 1, 1) @ T(-.10 * (1 - pr), -.075 * (1 - pr), 0); o.add("wpad", Y @ S(mix(.35, 1, pr), mix(.45, 1, pr), mix(.62, 1, pr)) if pd > 0 else Y @ S(EPS)); o.add("wclaw", X @ S(sd, 1, 1) @ S(pr, 1, 1) if pd > 0 else X @ S(EPS))
    # hub, spokes, porcelain cap
    D = Q0 @ T(*(C0 * s)); O_ = D @ Ry(0. if c < 0 else np.pi); inner = -O_[:3, 2]; hb = key(q, (CLOSE - 1.2, 0), (CLOSE - .3, 1)); o.add("whub", O_ @ S(max(hb, EPS)))
    for m in range(8):
        e = click(q, CLOSE + .42 + .085 * ((m * 3) % 8), .24); an = m * TAU / 8 - np.pi / 2; F = D @ Rz(an) @ Ry(np.pi / 2); L = max((RC - .10 - .20) * e, EPS); o.add("pist", F @ T(0, 0, .18) @ S(.052, .052, max(L * .56, EPS))); o.add("prod", F @ T(0, 0, .18) @ S(.030, .030, L)); o.add("pend", F @ T(0, 0, .18 + L) @ S(.050 if e > 0 else EPS))
    for m in range(6): e = click(q, CLOSE + 1.45 + .07 * m, .42); o.add("wleaf", O_ @ T(0, 0, .175) @ Rz(m * TAU / 6 + .2) @ T(0, .085, 0) @ Rx(mix(0., -np.pi / 2 + .10, e)) @ S(max(e, EPS) if e > 0 else EPS), seed=.13 * m)
    o.add("wnut", O_ @ T(0, 0, .165) @ S(max(hb, EPS)))
    # the foot: claws close and the ankle is drawn into the last link
    ft = key(q, (.2, 0), (CLOSE - .9, 1)); tip = Q0 @ T(p2[N, 0], p2[N, 1], 0) @ Rz(a2[N - 1]) @ LINK; Fo = tip @ T(0, 0, mix(.10, -.12, ft)) @ Rx(-np.pi / 2) @ Rx(np.pi); sc = 1.35 * mix(1., .50, ft) * (1 if q < CLOSE else EPS); o.add("ankle", Fo @ S(sc))
    for a in (np.pi / 2, np.pi / 2 + 2.09, np.pi / 2 - 2.09): o.add("claw", Fo @ Ry(-a) @ T(.06 * sc, 0, 0) @ Rz(mix(-.15, -1.35, ft)) @ S(sc))
    # the thigh: telescopes home and becomes the axle arm
    lift = LIFT * key(q, (3.72, 0), (4.30, 1)) * (1 - ease(np.clip((k - .12) / .88, 0, 1))); J = D[:3, 3] + inner * (.36 + lift); o.add('prod', O_ @ T(0, 0, -.30 - lift) @ S(.10, .10, lift + EPS)); o.add('pist', O_ @ T(0, 0, -.30 - lift * .55) @ S(.15, .15, lift * .55 + EPS)); up = nrm(mix(V(0, 1, 0), V(0, 1, 0) + .4 * cw((sx, 0, 0)), k)); F, l1, _ = mech.limb(o, H, J, up, .205, 5, .62, .90); o.add("coxa", F @ S(1.5)); o.add("yoke", F @ S(1.45)); o.add("joint", O_ @ T(0, 0, -.36 - lift) @ Ry(np.pi / 2) @ S(1.25))
    # spring and damper between body and arm
    e = click(w, 8.0 + .1 * i, .4); a = pt(B, sx * .66, .34, sz * .46 - .06); b = J - F[:3, 2] * .30 + F[:3, 1] * .24; b = mix(a + (b - a) * .02, b, e); piston(o, a, b, .070 if e > 0 else EPS, up=(0, 0, 1)); L = np.linalg.norm(b - a); o.add("coil", look(a, b - a, (0, 0, 1)) @ T(0, 0, L * .16) @ S(*((2.0, 2.0, L * .70) if e > .02 else (EPS,) * 3)))
    # the shell plate: rides on the arm, then swings over the wheel as its mudguard
    p = next(p for p, m in PLATE.items() if m == i); C = mech.armour(F, .145, .10); C[:3, 3] += inner * .12 * ease(np.clip(k, 0, 1)); g = click(w, 9.55 + .16 * (0, 1, 2, 3)[i], .8); g = float(ease(np.clip((w - 8.45 - .15 * i) / .95, 0, 1))) + .06 * np.sin(np.clip((w - 10.40 - .15 * i) / .45, 0, 1) * np.pi) * 0; hub = D[:3, 3]; R = Ry(yaw_ + (at(STEER, w) if sz > 0 else 0.)) @ (np.eye(4) if sz > 0 else Ry(np.pi)); Fe = np.eye(4); Fe[:3, :3] = (R @ Rx(-.20 + np.pi * 0 + .42))[:3, :3]; cen = hub + V(0, .80, 0) - inner * .05; Fe[:3, 3] = cen - Fe[:3, :3] @ V(0, -np.sin(2.62), -np.cos(2.62))
    X = mlerp(C, Fe, g, V(0, ARC[0], 0) + inner * (ARC[1] if i else CV)); mech.plate(o, X, p); st_ = click(w, 9.35 + .12 * i, .3)
    # two swing arms hold the plate from the axle all the way over, on the inner side of the tyre
    st_ = key(w, (8.18 + .15 * i, 0), (8.46 + .15 * i, 1)); sg = 1. if X[:3, 0] @ inner > 0 else -1.; b0 = hub + inner * .44; r_ = .034 if st_ > 0 else EPS
    for zz in (.25, .95): t_ = pt(X, sg * PW, -np.sin(2.62) + .90 * np.cos((zz - .6) * .9), -np.cos(2.62) + zz - .6); v = (t_ - b0) * max(st_, .01); L = np.linalg.norm(v); F_ = look(b0, v, inner); o.add("prod", F_ @ S(r_, r_, L)); o.add("pist", F_ @ S(r_ * 1.5, r_ * 1.5, L * .5)); o.add("pend", F_ @ T(0, 0, L) @ S(r_ * 2 if st_ > 0 else EPS))
    return J, D[:3, 3], k
LINK = np.array([[0, 0, 1, 0], [0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.]])      # link z runs along the leg, link y points out of the ring, link x along the axle
LINK[:3, :3] = np.stack([V(0, 0, 1), V(0, -1, 0), V(1, 0, 0)], 1)
eLX = ch([(-1, 0), (.3, -.7), (1.1, .7), (2.0, .5), (2.7, -.6), (3.8, .3), (5, -.4), (7.6, 0), (8.5, .1), (9.2, .65), (9.7, -.65), (10.2, 0)], 6., .8); eLY = ch([(-1, 0), (.3, -.2), (4., -.3), (7.6, -.2), (8.4, .2), (9.2, -.45), (10.2, .1)], 6., .8)
eF = [ch([(a + dt, v * m) for a, v in ((-1, -.6), (.4, -.2), (1.4, .1), (2.6, -.25), (4., .1), (6., -.2), (7.6, .1), (RISE + .05, .75), (RISE + .4, -.45), (9.2, .0), (9.9, -.2), (10.7, .7))], 2.1 * r, .22) for dt, m, r in ((0, 1, 1), (.06, .9, 1.13))]
eO = ch([(-1, .4), (7.8, .2), (RISE + .1, .5), (9.1, .16)], 2.2, .4)
def rover(o, w, iris=1., bk=0.):
    B = hull(w); mech.core(o, B, iris, (max(.04, bk), max(.03, .9 * bk)), 1., w * 1.8, [0, 0, 0, .10, 0, 0], at(eO, w), which=(3,), look2=(at(eLX, w), at(eLY, w))); out = [rolling_leg(o, B, i, w) for i in range(4)]; sw = key(w, (10.2, 0), (11.2, .3)); antennae(o, B, L=2.0, up=.95 - sw, bend=(.8, .25), wig=(at(eF[0], w), at(eF[1], w))); return B, out


# ---- the sand that remembers ---------------------------------------------------------------------------------------------------
_nz = {}
def nf(k, s):
    if (k, s) not in _nz: _nz[k, s] = noise(np.stack([PX * k, np.full(PX.shape, s), PZ * k], -1).reshape(-1, 3)).reshape(PX.shape)
    return _nz[k, s]
def near(pts, box=3.):
    """Distance to a polyline and which point of it is nearest, only where it matters."""
    pts = np.asarray(pts, float); lo, hi = pts.min(0) - box, pts.max(0) + box; ax, az = PX[:, 0], PZ[0]; i0, i1 = np.searchsorted(ax, [lo[0], hi[0]]); j0, j1 = np.searchsorted(az, [lo[1], hi[1]]); q = (slice(i0, i1), slice(j0, j1)); x, z = PX[q], PZ[q]; best = np.full(x.shape, 1e9); arg = np.zeros(x.shape); sd = np.zeros(x.shape)
    for n, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        e = b - a; L = max(e @ e, 1e-12); u = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / L, 0, 1); d = np.hypot(x - a[0] - u * e[0], z - a[1] - u * e[1]); m = d < best; best[m] = d[m]; arg[m] = (n + u)[m]; sd[m] = np.sign((x - a[0]) * e[1] - (z - a[1]) * e[0])[m]
    return q, best, arg, sd
_us = np.linspace(DOWN - .05, DOWN + 1.75, 26); _slide = np.array([(S_.X(q), S_.Z(q)) for q in _us])
def ground_(D):
    v = PATCH["v"].copy(); x0 = np.minimum(np.minimum(PX - PX[0, 0], PX[-1, 0] - PX), np.minimum(PZ - PZ[0, 0], PZ[0, -1] - PZ)); D = D * np.clip(x0 / .8, 0, 1); v["p"][..., 1] += D; gx, gz = np.gradient(D, _dx, _dz); n = v["n"]; ny = np.maximum(n[..., 1], .2); m = np.stack([n[..., 0] / ny - gx, np.ones_like(D), n[..., 2] / ny - gz], -1); v["n"] = m / np.linalg.norm(m, axis=-1, keepdims=True); k = np.clip(np.abs(D) * 9 + np.hypot(gx, gz) * 1.2, 0, 1); v["edge"] = v["edge"] * (1 - .85 * k) + .12 * k * nf(2.6, 7.); v["uv"] = 2 + (v["uv"] - 2) * (1 - k) * (1 - .92 * np.clip(x0 / 3.2 + .5 * nf(.7, 21.), 0, 1)); return v.ravel()
def fall_marks(rise=0., heave=0.):
    """The furrow it ploughed coming down, and the sand heaped round it."""
    D = np.zeros(PX.shape); q, d, a, sd = near(_slide, 4.); rm = np.clip(a / 3, 0, 1) * np.clip((len(_us) - 1.02 - a) / 2.5 + .25, 0, 1); wv = 1 + .22 * nf(.55, 2.)[q] + .10 * nf(1.7, 3.)[q]; dd = d * wv; D[q] += rm * (-.34 * np.exp(-(dd / .85) ** 4) + (.30 + .16 * nf(.8, 11.)[q]) * np.exp(-((dd - 1.42) / .40) ** 2))
    x, z = PX - XB, PZ - ZB; ca, sa = np.cos(yaw_), np.sin(yaw_); x, z = x * ca - z * sa, x * sa + z * ca; r = np.hypot(x, z * .92); an = np.arctan2(x, z); R = 1.20 + .10 * np.sin(an * 2 + .6); hi = .47 - .17 * np.cos(an) ** 3 * (np.cos(an) > 0) + .09 * np.sin(an * 2 + 1) + .20 * nf(.8, 3.); wd = 1.55 + .55 * nf(.6, 9.); out = np.clip((r - R) / wd, 0, 1); h = np.where(r < R, hi * (.55 + .45 * np.clip(r / R, 0, 1) ** 2), hi * (1 - out) ** 1.55 * (1 + .9 * out)); D += h * (1 - .82 * rise) * (1 + .20 * heave * np.exp(-((r - 1.1) / .5) ** 2)) - rise * .42 * np.exp(-(r / 1.05) ** 2) + .035 * nf(2.3, 5.) * np.clip(1.6 - r / 2., 0, 1); return D
def stamp(D, p, a, wx, wz, yaw, ridge=.35):
    q, d, _, _ = near([p, (p[0] + 1e-3, p[1])], 2.2); x, z = PX[q] - p[0], PZ[q] - p[1]; c, s = np.cos(yaw), np.sin(yaw); x, z = x * c - z * s, x * s + z * c; e = np.sqrt((x / wx) ** 2 + (z / wz) ** 2); D[q] += a * (-np.exp(-e ** 4) + ridge * np.exp(-((e - 1.35) / .32) ** 2) * (1 + .5 * nf(1.9, 4.)[q]))
def track(D, pts, a, w, ridge=.5, fade_=None):
    if len(pts) < 2: return
    q, d, g, sd = near(pts, 1.4); d = d * (1 + .12 * nf(2.1, 6.)[q]); e = 1. if fade_ is None else fade_(g); D[q] += a * e * (-np.exp(-(d / w) ** 4) + ridge * np.exp(-((d - 1.55 * w) / (.55 * w)) ** 2) * (1 + .35 * nf(1.6, 8.)[q]))
def sweep(D, i, w):
    """What the curling leg brushes aside."""
    if tau(i, w) < .2: return
    ts = np.arange(.2, min(tau(i, w), CLOSE) + .001, .16) + OFFS[i]; tip = []
    for q in np.append(ts, min(w, CLOSE + OFFS[i])): M, c = flat(i, q); p2, _ = chain2(i, q); tip.append(pt(M, p2[N, 0], p2[N, 1], 0)[[0, 2]])
    track(D, tip, .075, .20, .9, lambda g: np.clip(g / 2, 0, 1)); q_ = min(w, CLOSE + OFFS[i]); M, c = flat(i, q_); p2, _ = chain2(i, q_); track(D, [pt(M, *p, 0)[[0, 2]] for p in p2], .055 * key(tau(i, w), (0, 0), (.9, 1)), .23, .8)
def sand(w):
    k = float(np.clip(at(rY, w), 0, 1.1)); D = fall_marks(k); [sweep(D, i, w) for i in range(4)]
    for i in range(4):
        M, c, s, t_ = wheel(i, w); l = ease(np.clip((t_ - .55) / .45, 0, 1))
        if l > 0: h = pt(M, *C0); stamp(D, (h[0], h[2]), .13 * l, .40, .62, yaw_, .55)
    return ground_(D)
def lying_sand(t):
    B, f = lying(t); D = fall_marks(0., np.clip(at(dY, t) * 1.6, -.5, 1.2)); ts = np.arange(2.3, min(t, 5.6), .05)
    for i in (0, 1): a = F00[i]; track(D, [(a[0], a[2]), (f[i][0], f[i][2] + 1e-3)], .16, .24, .8); 
    for i in (2, 3): stamp(D, (f[i][0], f[i][2]), .10, .28, .28, 0., .6)
    if len(ts) > 1: track(D, [lost_gear(q)[1][[0, 2]] for q in ts], .05, .085, .7)
    return ground_(D)
def lite(): return worlds.LITE[0]


# ---- the shots -----------------------------------------------------------------------------------------------------------------
def weather(o, e, u, T_, w, s, n=4200):
    blow(o, e, u, T_, s * 1.0, 5, n); return body(u, air(u, s), hs=.62, dens=.30 * (s / .66) ** 2, zf=16.5 + 1.2 * w, v=1.2, xc=6., low=.8, soft=0.)
def pour(o, u, t0, src, n, seed, v=(0, .4, 0), sp=(.5, .5, .5, .35), size=.026, life=1.0): debris(o, "peb", u, t0, n, src, v, sp, 11, size, seed, life=life, tint=(1., .72, .48))


@shot("distress", 0., 5.6, "dunes")
def ra1(o, t, T_):
    """It looks for help, tries to get up, cannot. Then something small goes by without any effort at all."""
    B, f = lying(t); u = U0 + t; bk = blink(t, (.40, .9), (2.12, 1.), (4.00, 1.)); tr = A.tremble(t, .5 * (t < 2.6) + .15); keep = A.RA, A.RG, A.FA_, A.FG, A.FW_, A.RW; A.RA, A.RG, A.FA_, A.FG, A.FW_, A.RW = S_.RL
    try: A.strider(o, B, f, [1.] * 4, ONE, 15.88 * 2.2 + t * .6, poles=S_.legs_out(B, U0), ant=2.0, bend=1.25, toes=[.9 - .5 * float(np.clip(at(dY, t) * 2, 0, 1))] * 2 + [.9] * 2, iris=at(dI, t) + .02 * tr, lid=(float(np.clip(max(at(dU, t), bk), 0, 1)), float(np.clip(max(at(dL, t), .9 * bk), 0, 1))), brow_=at(dO, t), look2=(-float(np.clip(at(dLX, t), -1, 1)) + .03 * tr, float(np.clip(at(dLY, t), -1, 1))), wig=(at(dF[0], t) + .05 * tr, at(dF[1], t) - .05 * tr))
    finally: A.RA, A.RG, A.FA_, A.FG, A.FW_, A.RW = keep
    G, g = lost_gear(t); o.add("lost", G if 1.06 < t < 5.6 else T(0, -60, 0) @ S(EPS), tint=(1., .86, .7))
    for a, i in ((1.62, 0), (1.72, 1), (1.98, 0), (2.02, 1)): q = f[i]; pour(o, t, a, q + V(0, .1, 0), 160, 60 + i + int(a * 10), (0, 1.6, .5), (.8, .7, .8, .10), .034, .9)
    for k in range(4): q = pt(B, (-.7, .7, -.2, .5)[k], .5, (.4, .3, .8, -.2)[k]); pour(o, t, (1.44, 1.52, 1.70, 2.02)[k], q, 220, 80 + k, (0, .5, .5), (.5, .4, .4, .5), .026, 1.1)
    for k in range(10): q = lost_gear(2.5 + .15 * k)[1] - V(0, .36, 0); pour(o, t, 2.5 + .15 * k, q, 34, 100 + k, (.5, .8, .3), (.4, .3, .4, .10), .022, .6)
    P = []
    x, z = XB, ZB; ez = path3(t, [(0, (x + .5, 0, z + 8.4)), (1.4, (x - .3, 0, z + 7.6)), (2.7, (x - .5, 0, z + 7.3)), (3.9, (x + .4, 0, z + 6.6)), (4.7, (x + .55, 0, z + 5.2)), (5.6, (x + .2, 0, z + 4.6))]); e = V(ez[0], HT(ez[0], ez[2]) + path3(t, [(0, (1.25,) * 3), (2.6, (.95,) * 3), (4.6, (1.15,) * 3), (5.6, (1.5,) * 3)])[0], ez[2]); c = B[:3, 3]; a = path3(t, [(0, (x - .05, 0, z)), (2.6, (x - .55, 0, z)), (3.7, (x + .55, 0, z)), (4.7, (x + .05, 0, z)), (5.6, (x + .05, 0, z))]); a[1] = 1.95 + .35 * (c[1] - 1.95) + .15 + .10 * t / 5.6; relics(o); s = mix(.64, .52, t / 5.6); fl = pt(B, 0, 0, .9)
    r = dict(cam=cam(e, a, key(t, (0, 38), (2.4, 37), (3.6, 40), (4.9, 33), (5.6, 31)), fl, .020, shake=.004 + .012 * np.exp(-abs(t - 2.05) * 7), t=t, f=2.2), **weather(o, e, u, T_, t, s), puffs=puffs(P or [(V(0, -50, 0), .1, (1, 1, 1), 0.)]))
    if not lite(): r["dyn"] = dict(patch=lying_sand(t))
    return r


@shot("rolling up", 0., 3.75, "dunes")
def ra2(o, w, T_):
    """From above: four long legs lie down on the sand and roll themselves up."""
    B, W = rover(o, w, bk=blink(w, (1.7, 1.))); u = U0 + 5.6 + w
    for i in range(4):
        for k in range(7): q = OFFS[i] + .30 + .50 * k; M, c = flat(i, q); p2, _ = chain2(i, q); pour(o, w, q, pt(M, p2[N, 0], p2[N, 1], 0), 60, 200 + i * 9 + k, tuple(M[:3, 1] * .9 + V(0, .9, 0)), (.5, .4, .5, .3), .026, .7)
    e = path3(w, [(0, (XB - 1.6, 29.5, ZB - 1.4)), (2.1, (XB - .6, 24.0, ZB - 1.0)), (3.8, (XB + .5, 18.6, ZB - .7))]); a = V(XB + .15, 1.5, ZB + .25); relics(o); s = mix(.40, .34, w / 4.2)
    cm = cam(e, a, 38, B[:3, 3], .012, shake=.0025, t=w, f=1.4, roll=mix(-.16, .22, w / 4.2)); cm["up"] = (0, 0, 1); r = dict(cam=cm, **weather(o, V(XB, 3., ZB), u, T_, 5.6 + w, s, 3000), puffs=puffs([(V(0, -50, 0), .1, (1, 1, 1), 0.)])); r["frame"].update(fogD=r["frame"]["fogD"] * .35)
    if not lite(): r["dyn"] = dict(patch=sand(w))
    return r


@shot("the wheel", 3.35, 7.45, "dunes")
def ra3(o, t, T_):
    """One leg, close: the last links close, the hub slides home, spokes fire, the tread opens, and it stands up."""
    w = 3.35 + t; B, W = rover(o, w); u = U0 + 5.6 + w; J, c, k = W[0]; h = pt(wheel(0, w)[0], *C0); h0 = pt(flat(0, 6.)[0], *C0)
    for n, a in enumerate((CLOSE, CLOSE + .5, CLOSE + 1.0, TILT + .35, TILT + .8, TILT + 1.25)): pour(o, w, a, h + V(0, -.1 if n < 3 else -RO * .97, 0), 260, 300 + n, (0, .8, 0), (.9, .5, .9, .35), .024, .9)
    e = path3(t, [(0, h0 + V(-1.9, 2.15, 3.1)), (1.4, h0 + V(-2.4, 2.05, 2.8)), (2.9, h0 + V(-3.0, 1.95, 2.5)), (4.1, h0 + V(-3.7, 1.05, 2.2))]); a = mix(h0 + V(.15, .0, -.1), h + V(0, .05, 0), key(t, (.6, 0), (3.6, 1))); relics(o); s = mix(.34, .28, t / 4.2)
    r = dict(cam=cam(e, a, key(t, (0, 40), (4.2, 44)), h + V(0, .1, 0), .020, shake=.004 + .010 * np.exp(-abs(w - CLOSE) * 9), t=t, f=2.2), **weather(o, e, u, T_, 5.6 + w, s), puffs=puffs([(V(0, -50, 0), .1, (1, 1, 1), 0.)]))
    if not lite(): r["dyn"] = dict(patch=sand(w))
    return r


@shot("on wheels", 7.45, 11.4, "dunes")
def ra4(o, t, T_):
    """It lifts itself out of its own grave, tries the steering, and is delighted."""
    w = 7.45 + t; B, W = rover(o, w, iris=1. + .06 * np.exp(-abs(w - 9.) * 3), bk=blink(w, (8.12, 1.), (9.46, .9))); u = U0 + 5.6 + w; P = []
    for k in range(8): q = pt(B, (-.7, .7, -.3, .4, -.8, .8, 0, .2)[k], -.3 + .1 * (k % 3), (.5, .4, .8, -.4, -.3, 0, .9, -.8)[k]); pour(o, w, RISE + .02 + .09 * k, q, 260, 400 + k, (0, .3, .2), (.45, .4, .45, .5), .028, 1.2)
    for i in range(4):
        h = W[i][1]
        for m in range(4): a_ = 10.55 + .18 * m; pour(o, w, a_, h + V(0, -RO + .1, -.3), 160, 500 + i * 5 + m, tuple(cw((0, 1.8, -4.2))), (.6, .7, .9, .2), .032, .9)
        z = w - 10.6
        if 0 < z < .9: P.append((h + V(0, -RO + .3 + .4 * z, 0) + cw((0, 0, -.8 - 2.2 * z)), .4 + 1.5 * z ** .6, (1.6, 1.08, .62), .7 * min(z * 5, 1) * (1 - z / .9) ** 1.2, 1.1))
    e = path3(t, [(0, (XB - 1.7, 0, ZB + 7.0)), (1.5, (XB - .6, 0, ZB + 7.6)), (2.8, (XB + 1.4, 0, ZB + 8.2)), (4.0, (XB + 2.9, 0, ZB + 8.2))]); e[1] = HT(e[0], e[2]) + 1.05; a = V(XB - .1, 1.4 + .55 * (B[1, 3] - .4), ZB + .2); relics(o); s = mix(.28, .20, t / 4.)
    r = dict(cam=cam(e, a, key(t, (0, 43), (4., 40)), pt(B, 0, 0, .8), .020, shake=.004 + .008 * np.exp(-abs(w - RISE - .3) * 5), t=t, f=2.4), **weather(o, e, u, T_, 5.6 + w, s), puffs=puffs(P or [(V(0, -50, 0), .1, (1, 1, 1), 0.)]))
    if not lite(): r["dyn"] = dict(patch=sand(w))
    return r
