"""It needs to get there faster. The rear wheels unroll into legs that stand it up, the front ones into two arms, a feather slides out of every link, and it goes."""
from .direct import *
from . import act1 as A, act2 as A2, storm as S_, mech, worlds, rover as R, drive as D
from .rover import HIP, PLATE, LINK, CAR, RC, RO, C0, N, LK, TH, EPS, click
from .drive import HH, Hfar, day, clear_air, NOP, _oc, wrecks, SEA, ZS
from .mesh import *
from .parts import *
V = A.V; W0 = 14.95                     # this clock starts where the drive stopped
_k = np.arange(-1.5, 100., .005)
def ch(ks, f=2., d=.55):
    """As rover.ch, on a longer tape."""
    tg = np.array([k[1] for k in ks], float)[np.clip(np.searchsorted([k[0] for k in ks], _k, "right") - 1, 0, None)]; tg = np.convolve(np.pad(tg, 8, "edge"), np.ones(17) / 17, "valid"); w = TAU * f; x, v = tg[0], 0.; out = np.empty(len(_k))
    for i in range(len(_k)):
        for _ in range(2): v += (w * w * (tg[i] - x) - 2 * d * w * v) * .0025; x += v * .0025
        out[i] = x
    return out
def roam(s, *f): return sum(np.sin(TAU * q * _k + s * 2.4 + 1.7 * i) / (i + 1) for i, q in enumerate(f)) / 1.6
def at(c, t): return float(np.interp(t, _k, c))
blink = R.blink


# ---- parts: a feather that telescopes, and the porcelain scales that cover its root ---------------------------------------------------
def build():
    L = {}; Ad = L.__setitem__; n = 44
    def vane(tip):
        def f(u, v):
            w = (1 - .06 * v) if not tip else np.sqrt(np.clip(1 - np.clip((v - .30) / .70, 0, 1) ** 2.3, .003, 1)); lead = -.36 * w; trail = .64 * w * (1 - .22 * tip * v); x = mix(lead, trail, u); z = .050 * np.sin(np.pi * np.clip(u, 0, 1)) + .0035 * np.cos((v * 1.0 + .22 * np.abs(u - .36)) * TAU * 11); return np.stack([x, v, z], -1)
        return sheet(f, 22, n * 2, .011)
    def trim(tip):
        y = np.linspace(0, 1 if not tip else .93, 24); w = np.ones_like(y) if not tip else np.sqrt(np.clip(1 - np.clip((y - .30) / .70, 0, 1) ** 2.3, .003, 1)); r = np.linspace(.024, .020 if not tip else .006, 24); m = [tube(np.stack([0 * y, y, 0 * y + .052], 1), r, 10), tube(np.stack([-.36 * w, y, 0 * y + .004], 1), .011 if not tip else np.linspace(.011, .005, 24), 8)]
        if not tip: m += [box(1.0, .035, .030, .008).tf(T(.13, .965, .030)), box(.10, .10, .060, .012).tf(T(0, .955, .050)), *[screw(.018).tf(T(x, .965, .046)) for x in (-.26, .22, .48)]]
        else: m += [box(.95, .030, .026, .007).tf(T(.13, .02, .030))]
        return join(*m)
    Ad("fvane", (vane(0), SAIL)); Ad("ftip", (vane(1), SAIL)); Ad("ftrim", (trim(0), BRASS)); Ad("fttrim", (trim(1), BRASS))
    def scale_(u, v): w = np.sqrt(np.clip(1 - np.clip((v - .45) / .55, 0, 1) ** 2.6, .004, 1)) * np.sqrt(np.clip(.35 + v * 3.2, 0, 1)); return np.stack([(u - .5) * w, v, .07 * np.sin(np.pi * u) * (1 - .5 * v)], -1)
    Ad("fscale", (sheet(scale_, 20, 36, .030), PORC)); Ad("fscalein", (join(tube(np.stack([0 * np.linspace(.05, .9, 14), np.linspace(.05, .9, 14), .025 + 0 * np.linspace(0, 1, 14)], 1), np.linspace(.030, .014, 14), 8), cyl(.075, -.10, .06, 24, .010), gear(16, .095, .030, .2, 0).tf(T(0, 0, -.06)), screw(.036).tf(T(0, 0, .06))), BRASS))
    Ad("nozzle", (join(lathe([(.30, .02), (.40, .02), (.44, .16), (.40, .34), (.34, .34), (.37, .16), (.32, .08)], 64, .012, closed=True), around(box(.030, .10, .26, .008).tf(T(0, .43, .18)), 16)), GUN)); return L


# ---- where it stands ---------------------------------------------------------------------------------------------------------------------
Q0 = D.st(D._B, W0); HUB0 = D.st(D._hub, W0); Y0 = float(Q0[3]); Wy = Ry(Y0); X0, YB0, ZB0 = float(Q0[0]), float(Q0[1]), float(Q0[2]); FW, SD = Wy[:3, 2], Wy[:3, 0]; UP = V(0, 1., 0); BK = -FW      # the wheels unroll backward, away from the edge
def g_(x, z): return HH(x, z) if np.ndim(z) == 0 and z < 249 else Hfar(x, z)[()]
def flat_(p): return V(X0, 0, ZB0) + SD * p[0] + FW * p[1]
def contact(x, z): a = np.linspace(-1.15, 1.15, 13); return float(np.max(HH(x + a * FW[0], z + a * FW[2]) + np.sqrt(RO * RO - a * a))) - .09
TOE = []
for _i in (2, 3): _h = flat_((HIP[_i][0] * CAR[0], -CAR[1])); _h[1] = HUB0[_i]; _s = np.arctan2(float(HH(*(_h - FW)[[0, 2]]) - HH(*(_h + FW * .3)[[0, 2]])), 1.3); TOE.append((_h - (BK * np.cos(_s) + UP * np.sin(_s)) * LK / 2 - (UP * np.cos(_s) - BK * np.sin(_s)) * RC, _s))
CEN = .5 * (TOE[0][0] + TOE[1][0]); GY = float(HH(CEN[0], CEN[2]))

# ---- the clock ----------------------------------------------------------------------------------------------------------------------------
RU = 2.35; LAG = (0., .22)                                      # rear wheels begin to unroll
J0, JD, JL = .55, .20, 1.15                                     # first hinge, step from hinge to hinge, how long one takes
END = RU + J0 + 14 * JD + JL                                    # last hinge straight  (6.85)
LIFT = RU + 2.55                                                 # front wheels leave the sand
FU = 8.4; FD, FL = .14, 1.15                                 # front arms begin to unroll from the shoulder outward  (.. 11.5)
OPEN = 11.35                                                     # the feathers swing out
CR, GO = 14.75, 16.25                                          # crouch, and the jump
SNAP = .24; OFF = GO + SNAP                                    # feet leave the ground

# feelings
eX = ch([(-1, 0), (.25, -.75), (.62, -.35), (.95, .25), (1.35, .10), (1.85, .55), (2.2, .65), (3.0, .3), (4.2, -.5), (5.3, .35), (6.3, -.1), (7.2, -.75), (8.6, -.8), (9.7, .75), (11.0, .7), (11.7, -.6), (12.4, .5), (13.1, 0), (14.7, -.1), (15.4, 0)], 5., .78) + .02 * roam(1, .7, 1.9)
eY = ch([(-1, .7), (.25, .45), (.62, .2), (.95, .35), (1.35, .70), (1.80, -.55), (2.3, -.75), (3.4, -.3), (4.6, -.6), (6.2, .1), (7.2, .15), (9.7, .2), (11.7, .3), (13.1, .15), (14.8, -.25), (15.5, .45), (16.2, .8), (17., .2)], 5., .78) + .02 * roam(2, .8, 1.7)
eI = ch([(-1, 1.22), (.3, 1.28), (1.35, 1.12), (1.75, .84), (3., .98), (4.8, 1.12), (7.2, .95), (9.8, 1.1), (11.6, 1.24), (13.6, 1.0), (14.9, .74), (16.2, .62), (16.8, .95)], 3.2, .55) + .012 * roam(3, .9, 2.1)
eU = ch([(-1, .0), (.3, -.02), (1.4, .05), (1.72, .36), (2.6, .22), (4.8, .06), (7., .16), (11.6, .0), (13.4, .14), (14.8, .40), (15.6, .46), (16.5, .30), (17.4, .16)], 3.4, .62); eD = ch([(-1, .02), (1.72, .26), (2.6, .14), (4.8, .06), (7., .1), (11.6, .02), (14.8, .30), (16.5, .30)], 3.4, .62)
eB = ch([(-1, .5), (.25, .62), (1.3, .44), (1.72, .08), (2.5, .22), (4.7, .48), (6.3, .26), (8.0, .34), (11.6, .55), (13.3, .30), (14.7, .06), (16.2, .02), (16.7, .0)], 2.4, .45)
eW = [ch([(a + dt, v * m) for a, v in ((-1, -.45), (.25, -.75), (1.0, -.35), (1.72, .55), (2.5, .1), (4.7, -.45), (6.2, .15), (7.6, -.2), (9.6, .2), (11.6, -.7), (13.2, -.1), (14.7, .45), (15.6, .30), (16.35, .85), (17.5, .7))], 2.1 * r, .24) + .05 * roam(7 + int(m * 10), 1.6, 3.1) for dt, m, r in ((0, 1, 1), (.06, .9, 1.13))]
eT = ch([(-1, 0), (.25, .22), (.75, .06), (1.05, -.10), (1.7, -.05), (2.1, -.20), (3.2, .10), (4.6, -.06), (5.8, .07), (7.2, .22), (8.6, .16), (9.7, -.20), (11.2, -.12), (11.8, .12), (12.5, -.10), (13.2, 0), (14.8, 0)], 1.5, .55) + .012 * roam(8, .7, 1.6)
eN = ch([(-1, -.18), (.3, -.10), (.95, -.16), (1.35, -.24), (1.72, .12), (2.2, .20), (3.2, .06), (4.6, .10), (5.8, -.05), (6.6, .06), (7.4, 0), (9.7, -.04), (11.6, -.12), (13.2, -.03), (14.7, .16), (15.8, .06), (16.3, -.34), (16.9, -.20)], 1.5, .52) + .012 * roam(9, .6, 1.5)
eR = ch([(-1, 0), (.3, .05), (1.0, -.04), (1.75, .03), (2.9, .06), (3.6, -.06), (4.5, .06), (5.5, -.05), (6.5, .05), (7.5, -.06), (9.6, .06), (11.4, -.04), (12.2, .05), (13.4, -.02), (14.8, .0)], 1.0, .5) + .010 * roam(10, .5, 1.3)
sx_ = .05 * roam(11, .33, .9); sz_ = .06 * roam(12, .29, .8)        # finding its balance

BOW = ch([(-1, 0), (END - .2, .16), (END + .75, .05), (8.4, .15), (9.8, .06), (11.2, .16), (12.5, .07), (13.6, .13), (CR, .55), (CR + .55, .68), (CR + 1.0, .78)], .85, .55) + .012 * roam(13, .45, 1.2)
def bow(w):
    """How far the legs are bent. The jump is that bend let go all at once."""
    if w < GO: return at(BOW, w)
    b = at(BOW, GO); x = np.clip((w - GO) / SNAP, 0, 1); return b * np.sqrt(1 - x * x)
_pat = np.exp(-((np.arange(N) - 7.6) / 2.9) ** 2); _pat[0] = 0
def rear_bends(i, w):
    j = np.arange(N); q = np.clip((w - RU - LAG[i - 2] - J0 - (N - 1 - j) * JD) / JL, 0, 1); e = ease(q); b = TH * (1 - e) + bow(w) * .56 * _pat * e; b[0] = 0; return b, float(np.sum(TH * e[1:]))
def fk(b):
    a = np.cumsum(b); d = np.stack([np.cos(a), np.sin(a)], 1) * LK; return np.concatenate([[[0, 0]], np.cumsum(d, 0)]), a
def rear(i, w):
    """The ring's frame while it unrolls like a carpet and the strip it leaves tips up into a leg: toe held, everything above it follows."""
    P, s0 = TOE[i - 2]; b, sg = rear_bends(i, w); p2, a = fk(b); k = ease(np.clip((sg - 1.15) / 3.7, 0, 1)); ph0 = mix(s0, np.pi / 2, k); v = p2[N]; be = np.arctan2(v[1], v[0]); L = np.hypot(*v); st = float(ease(np.clip((sg - 3.4) / 2.4, 0, 1)))
    dz = .10 + .25 * bow(w); ths = np.pi - be + np.arcsin(np.clip(dz / max(L, 1), -1, 1)); ph1 = -ths - a[N - 1] - np.pi / 2; ph1 = (ph1 - ph0 + np.pi) % TAU - np.pi + ph0; ph = mix(ph0, ph1, st); th = -(np.pi / 2 + ph) - a[N - 1]; ex = UP * np.cos(th) + BK * np.sin(th); ey = np.cross(-SD, ex); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = ex, ey, -SD; toe = P - UP * .10 * st; M[:3, 3] = toe - ex * v[0] - ey * v[1]; return M, p2, a, st, toe
REAR_, FRONT_ = V(-.48, 0, 0), V(-.70, 0, 0)      # a hub ends just past the head of its limb, so the first link plugs into it
HS_ = (END - .55, END + .75)                                    # the hub comes home to the head of the leg
def rear_hub(i, w): M, p2, a, st, toe = rear(i, w); s = 1 - ease(np.clip((w - LAG[i - 2] - HS_[0]) / (HS_[1] - HS_[0]), 0, 1)); return pt(M, *mix(REAR_, C0, s)), s

def ground_body(w):
    """Body carried by the rear legs."""
    h = .5 * (rear_hub(2, w)[0] + rear_hub(3, w)[0]); k = ease(np.clip((w - RU - .2) / (END + .3 - RU), 0, 1)); hy0 = .5 * (HUB0[2] + HUB0[3]); up = mix(YB0 - hy0, .62, k); y = h[1] + up; y = YB0 + (y - YB0) if w > RU else YB0
    zf = -CAR[1] + (-LK / 2) - .0; z = mix(0., float((CEN - V(X0, 0, ZB0)) @ FW) + .50, ease(np.clip((w - RU - .35) / 4.3, 0, 1))); return V(X0, 0, ZB0) + FW * (z + at(sz_, w) * k) + SD * at(sx_, w) * k + UP * y, k
_e = 2e-3; PL = ground_body(OFF)[0]; VL = (ground_body(OFF - _e)[0] - ground_body(OFF - 3 * _e)[0]) / (2 * _e); VY = float(VL[1])
def fly(a):
    """After the feet have left: straight up like something thrown, then over, and away toward the water."""
    y = VY * a + 4. * a * a if a < 1.0 else VY + 4 + (VY + 8) * (1 - np.exp(-2.4 * (a - 1.0))) / 2.4; z = 3.0 * a ** 2 if a < .55 else 3.0 * .55 ** 2 + 3.3 * (a - .55) + 26 * (a - .55) ** 2 + 20. * (a - .55) ** 3; return UP * y + FW * z + V(1, 0, 0) * 2.4 * ease(np.clip((a - .5) / 2.5, 0, 1))
def body(w):
    if w <= OFF: c, k = ground_body(w); lean = 0.; bank = 0.
    else: a = w - OFF; c = PL + fly(a); k = 1.; d = fly(a + .02) - fly(a - .02) if a > .02 else V(0, 1, 0); lean = 1.02 * ease(np.clip((a - .30) / 1.15, 0, 1)); bank = -.34 * np.sin(np.clip((a - .5) / 2.2, 0, 1) * np.pi)
    B = np.eye(4); B[:3, 3] = c; return B @ Wy @ Rx(Q0[4] * (1 - k) + lean) @ Rz(Q0[5] * (1 - k) + at(eR, w) * (.3 + .7 * k) + bank) @ Ry(at(eT, w)) @ Rx(at(eN, w)), k
def trunk(w):
    """The body without the head's opinions: what shoulders and wings hang from."""
    if w <= OFF: c, k = ground_body(w); lean = 0.; bank = 0.
    else: a = w - OFF; c = PL + fly(a); k = 1.; lean = 1.02 * ease(np.clip((a - .30) / 1.15, 0, 1)); bank = -.34 * np.sin(np.clip((a - .5) / 2.2, 0, 1) * np.pi)
    B = np.eye(4); B[:3, 3] = c; return B @ Wy @ Rx(Q0[4] * (1 - k) + lean + .5 * at(eN, w) * k) @ Rz(Q0[5] * (1 - k) + at(eR, w) * (.3 + .7 * k) + bank) @ Ry(.45 * at(eT, w))


# ---- a link chain, drawn ---------------------------------------------------------------------------------------------------------------------
def links(o, F, a2, pad):
    for j in range(N):
        X = F[j] @ LINK; o.add("wlink", X, seed=.1 * (j % 7)); o.add("wcore", X); o.add("wknuck", X @ Rx((a2[j] - a2[0]) * .5)); pr = max(pad(j), EPS)
        for sd in (-1, 1): Y = X @ S(sd, 1, 1) @ T(-.10 * (1 - pr), -.075 * (1 - pr), 0); o.add("wpad", Y @ S(mix(.35, 1, pr), mix(.45, 1, pr), mix(.62, 1, pr)) if pr > .02 else X @ S(EPS)); o.add("wclaw", X @ S(sd, 1, 1) @ S(pr, 1, 1) if pr > .02 else X @ S(EPS))
def hub_(o, O_, Dm, spoke, cap, sc=1.):
    """Hub, eight rams, six petals. cap 1: petals flat as on the wheel; 0: a closed bud; between: a nozzle."""
    o.add("whub", O_ @ S(sc)); L = RC - .30
    for m in range(8): e = spoke(m); F = Dm @ Rz(m * TAU / 8 - np.pi / 2) @ Ry(np.pi / 2); l = max(L * e, EPS); r = 1. if e > .01 else EPS; o.add("pist", F @ T(0, 0, .18) @ S(.052 * r, .052 * r, max(l * .56, EPS))); o.add("prod", F @ T(0, 0, .18) @ S(.030 * r, .030 * r, l)); o.add("pend", F @ T(0, 0, .18 + l) @ S(.050 * r))
    for m in range(6): o.add("wleaf", O_ @ T(0, 0, .175 * sc) @ Rz(m * TAU / 6 + .2) @ T(0, .085 * sc, 0) @ Rx(mix(0., -np.pi / 2 + .10, cap(m))) @ S(sc), seed=.13 * m)
    o.add("wnut", O_ @ T(0, 0, .165 * sc) @ S(sc))
def arm(o, B, i, hub, inner, up, lift=0.):
    """Axle arm, spring strut and shell plate, as on the car."""
    sx, sz = HIP[i]; H = A.hip(B, i); J = hub + inner * (.36 + lift); rl = 1. if lift > .02 else EPS; q = look(hub + inner * .30, inner, B[:3, 2]); o.add('prod', q @ S(.10 * rl, .10 * rl, lift + EPS)); o.add('pist', q @ S(.15 * rl, .15 * rl, lift * .55 + EPS)); F, _, _ = mech.limb(o, H, J, up, .205, 5, .62, .90); o.add("coxa", F @ S(1.5)); o.add("yoke", F @ S(1.45)); Oj = np.eye(4); Oj[:3, :3] = look(J, inner, B[:3, 2])[:3, :3] @ Ry(np.pi / 2)[:3, :3]; Oj[:3, 3] = J; o.add("joint", Oj @ S(1.25))
    a = pt(B, sx * .66, .34, sz * .46 - .06); b = J - F[:3, 2] * .30 + F[:3, 1] * .24; piston(o, a, b, .070, up=B[:3, 1]); L = np.linalg.norm(b - a); o.add("coil", look(a, b - a, B[:3, 1]) @ T(0, 0, L * .16) @ S(2., 2., L * .70)); return F, J

# ---- rear wheels to legs ----------------------------------------------------------------------------------------------------------------------
_KF = None
def LEGX(i, w): return 0.      # the flight has its own idea of what legs do
def rear_leg(o, B, i, w):
    sx = HIP[i][0]; r = w - RU - LAG[i - 2]; out = SD * sx
    if w <= OFF: M, p2, a2, st, toe = rear(i, w); hs = rear_hub(i, w)[1]
    else:      # carried now: the leg hangs from the body and streams behind it, each link a little later than the one above
        T0 = trunk(OFF); M0 = rear(i, OFF)[0]; Rl = np.linalg.inv(T0) @ M0; M = trunk(w) @ Rl; a = w - OFF; st = 1.; hs = 0.; tr = .10 * np.sin(a * 5.2 + .4 * i) * np.exp(-a * .7); lag = 1.02 * ease(np.clip((a - .30) / 1.15, 0, 1)) - 1.02 * ease(np.clip((a - .62) / 1.15, 0, 1)); b = np.zeros(N); b[1:] = ( -lag * .9 + tr) / 15. ; b[1:] += .045 * np.sin(a * 7 - np.arange(1, N) * .4) * np.exp(-a * .8) * min(a * 6, 1); b[1:] += LEGX(i, w); p2, a2 = fk(b)
    F = [M @ T(p2[j, 0], p2[j, 1], 0) @ Rz(a2[j]) for j in range(N)]; links(o, F, a2, lambda j: 1.); D_ = M @ T(*mix(REAR_, C0, hs)); O_ = D_ if sx < 0 else D_ @ Ry(np.pi); hub = D_[:3, 3]; inner = -O_[:3, 2]
    hub_(o, O_, D_, lambda m: 1 - click(r, .05 + .10 * ((m * 3) % 8), .30), lambda m: 1 - click(r, .0 + .07 * m, .42) * .92 + .42 * click(w, 10.3 + .09 * m, .6))
    root = M[:3, 3]; v = root - hub; L = np.linalg.norm(v); q = look(hub, v if L > .05 else M[:3, 0], inner); kr = 1. if L > .16 else EPS; o.add("pist", q @ S(.075 * kr, .075 * kr, max(L * .6, EPS))); o.add("prod", q @ S(.048 * kr, .048 * kr, max(L, EPS))); o.add("pend", T(*root) @ S(.10))      # the one spoke that never lets go
    ft = 1 - ease(np.clip((st - .10) / .65, 0, 1)); tip = F[N - 1] @ T(LK, 0, 0); P = tip[:3, 3] + F[N - 1][:3, 0] * .02; Fo = np.eye(4); Yk = M[:3, 0] * -1 if w > OFF else UP; fx_ = FOOTX(w); Fw_ = FW if fx_ is None else nrm(mix(M[:3, 1] * 0 + trunk(w)[:3, 2], fx_[1], fx_[0])); Yk = Yk if fx_ is None else nrm(mix(Yk, fx_[2], fx_[0])); Fo[:3, :3] = look((0, 0, 0), nrm(Fw_ - Yk * (Fw_ @ Yk) + 1e-6 * SD), Yk)[:3, :3]; Fo[:3, 3] = P; sc = 1.62 * mix(1, .35, ft) if ft < .985 else EPS; o.add("ankle", Fo @ S(sc)); point = (0. if w <= OFF else ease(np.clip((w - OFF) / .35, 0, 1))) * (1. if fx_ is None else 1 - fx_[0])
    for an in (np.pi / 2, np.pi / 2 + 2.09, np.pi / 2 - 2.09): o.add("claw", Fo @ Ry(-an) @ T(.06 * sc, 0, 0) @ Rz(mix(-.06, -1.25, max(ft, point))) @ S(sc))
    Tb = trunk(w); G, J = arm(o, B, i, hub, inner, nrm(UP + .4 * out) if w < 19.9 else nrm(Tb[:3, 1] + .4 * sx * Tb[:3, 0]))
    p = next(p for p, m in PLATE.items() if m == i); kd = ease(np.clip((r - .2) / 1.5, 0, 1)); rear_plate(o, w, i, p, hub, inner, kd, B); return hub, inner
def rear_plate(o, w, i, p, hub, inner, k, B):
    """The mudguard rides up with the hub and ends as the guard of the hip."""
    Rw = Wy if w <= OFF else trunk(w); Fe = np.eye(4); Fe[:3, :3] = (Rw @ Ry(np.pi) @ Rx(.22 + .10 * k))[:3, :3]; cen = hub + Rw[:3, 1] * mix(.80, -.26, ease(np.clip((w - HS_[0]) / 1.2, 0, 1))) - inner * mix(.05, .10, k); Fe[:3, 3] = cen - Fe[:3, :3] @ V(0, -np.sin(2.62), -np.cos(2.62)); mech.plate(o, Fe, p); sg = 1. if Fe[:3, 0] @ inner > 0 else -1.; b0 = hub + inner * .44; r_ = .034
    for zz in (.25, .95): t_ = pt(Fe, sg * .36, -np.sin(2.62) + .90 * np.cos((zz - .6) * .9), -np.cos(2.62) + zz - .6); v = t_ - b0; L = np.linalg.norm(v); F_ = look(b0, v, B[:3, 2]); o.add("prod", F_ @ S(r_, r_, L)); o.add("pist", F_ @ S(r_ * 1.5, r_ * 1.5, L * .5)); o.add("pend", F_ @ T(0, 0, L) @ S(r_ * 2))

# ---- front wheels to wings ---------------------------------------------------------------------------------------------------------------------
SH = (2.62, -1.32, .55)                                          # the shoulder, in the body's frame
_wl = (0., .16)
def zfront(w): return CAR[1] - .45 * ease(np.clip((w - RU - .1) / 2.6, 0, 1))
def lift_(i, w): return float(ease(np.clip((w - LIFT - _wl[i]) / 2.7, 0, 1)))
def flat__(i, w): return float(ease(np.clip((w - LIFT - .75 - _wl[i]) / 2.2, 0, 1)))
def spin(i, w): zg = zfront(w) - CAR[1]; e = np.clip((w - LIFT + .2) / 3.1, 0, 1); fr = -4.2 * (1 - (1 - e) ** 2.4) * ease(np.clip(e * 5, 0, 1)); return (zg + .45) / RO + fr + 4.2
# flight of the wing: how high the arm is held, how far the hand of the wing is swept
DIH = ch([(-1, .10), (FU + .5, .02), (9.6, .20), (10.8, .10), (11.7, .46), (12.75, -.10), (13.35, .62), (14.05, .10), (14.5, .34), (CR + .15, .60), (CR + .9, .86), (GO - .02, -.62), (OFF + .22, .50), (OFF + .58, -.34), (OFF + .95, .22), (OFF + 1.35, .02)], 1.45, .60) + .018 * roam(14, .6, 1.4)
SWP = ch([(-1, 0), (OPEN + .4, .10), (12.4, -.05), (CR + .4, .16), (GO, -.12), (OFF + .3, -.5), (OFF + .8, -.62), (OFF + 1.5, -.80)], 1.3, .62)
TW = ch([(-1, 0), (10.7, -.55), (11.5, -1.0), (12.7, -.60), (13.2, -1.05), (13.9, -.70), (CR + .4, -.25), (GO, .30), (OFF + .3, -.18), (OFF + .6, .12), (OFF + .95, 0)], 1.8, .6) 
def wing_bends(i, w):
    j = np.arange(N); q = np.clip((w - FU - .10 * i - j * FD) / FL, 0, 1); e = ease(q); sw = np.interp(w - np.arange(N) * .012, _k, SWP); rest = .035 * (j < 5) - .030 * (j >= 6) + .055 * sw * (j > 2); b = TH * (1 - e) + rest * e; b[0] = 0.; return b, e
def wing_frame(i, w):
    """Ring frame: on the road, then lifted, tipped flat with its face to the ground, then a shoulder."""
    sx = HIP[i][0]; Tk = trunk(w); k, f = lift_(i, w), flat__(i, w); sp = spin(i, w); gz = zfront(w); hg = flat_((sx * CAR[0], gz)); hg[1] = mix(HUB0[i], contact(hg[0], hg[2]), ease(np.clip((w - RU) / .8, 0, 1)))
    hs = pt(Tk, sx * (SH[0] + .70 + LK / 2), SH[1], SH[2] + RC); h = mix(hg, hs, k) + (SD * sx * 1.7 + FW * 1.1) * max(np.sin(np.pi * k), 0.) ** 1.5; Rr = Rot.from_matrix(mlerp(Wy, Tk, k)[:3, :3]); Rm = Rr.as_matrix() @ (Rz(-sx * f * np.pi / 2) @ Rx(sp))[:3, :3]; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = Rm @ V(0, 1, 0), Rm @ V(0, 0, 1), Rm @ V(1, 0, 0); M[:3, 3] = h; M = M @ T(*-C0); return M, k, f, sx
PADS = 7.6                                                     # treads fold away along the front rings
HF = (8.65, 9.60)                                              # hub to shoulder
LEN = lambda t: 2.7 + 2.35 * np.sin(np.clip(t * 1.12, 0, 1) * np.pi / 2) ** 2.2 - .55 * np.clip((t - .86) / .14, 0, 1)
FAN = lambda t: mix(.04, 1.12, t ** 1.7)
def WINGX(i, w): return None      # in flight the wing has a shoulder that pitches, an elbow, a wrist, and feathers that give
def FOOTX(w): return None      # when it comes down again: how far the claws are spread, which way the toes point, what they stand on
def born(i, j): return FU + .10 * i + j * FD + .62
def feathers(o, F, i, w, X_=None):
    sx = HIP[i][0]; us = -sx; far_ = np.clip((w - OPEN) / 1., 0, 1); fl = at(DIH, w)
    for j in range(N):
        t = j / (N - 1); L = F[j]; s, q, u = L[:3, 0], -L[:3, 1], L[:3, 2] * us; n = nrm(u - .15 * s); s1 = nrm(s - n * (s @ n)); b = born(i, j); e = ease(np.clip((w - b) / .55, 0, 1)) * (j > 0); x = ease(np.clip((w - b - .30) / 1.15, 0, 1)); op = click_((w - OPEN - .055 * (N - 1 - j)) / 1.15); tw = at(TW, w - .012 * j) * (.3 + .7 * t); a = mix(1.44, FAN(t) + .012 * np.sin(9 * w + j * .8) * min(op, 1) - .10 * at(SWP, w) * 0, op); 
        if X_ is not None and "roll" in X_:      # the hinge under the feather lets it hang from the link: q turns down, u turns out
            dn = -X_["up"]; dn = nrm(dn - s * (s @ dn)); ph = X_["roll"][j]; sg = 1. if u @ dn < 0 else -1.; q, u = q * np.cos(ph) + dn * np.sin(ph), u * np.cos(ph) + sg * q * np.sin(ph); n = nrm(u - .15 * s); s1 = nrm(s - n * (s @ n))
        ha = hb = 0.      # the posts under feather and scale slide out when the wing folds or twists
        if X_ is not None: ha, hb = X_["ha"][j], X_["hb"][j]; a, tw = X_["a"][j], X_["tw"][j]
        n2 = nrm(n + q * tw * .5); q2 = nrm(q - n2 * (q @ n2)); s2 = np.cross(q2, n2); s2 = s2 if s2 @ s1 > 0 else -s2; d = q2 * np.cos(a) + s2 * np.sin(a)
        X = np.eye(4); X[:3, 1], X[:3, 2] = d, n2; X[:3, 0] = np.cross(d, n2); X[:3, 3] = pt(L, LK * .5, -.10, 0) + u * (.205 + ha); m = -1. if X[:3, 0] @ s < 0 else 1.; Lf = LEN(t); l = Lf / 3.58; wd = mix(.92, .72, t); g = e if e > .01 else EPS; X = X @ S(-m, 1, 1)
        if X_ is not None:      # four telescoping lengths, each a little bent on the one before
            fx = X_["flex"][j] * (1. if n2 @ X_["up"] > 0 else -1.) / 4; cv = -.045 * t; wd = wd * X_["wd"][j]; P = X @ T(0, .10, 0) @ Rx(fx * .5 + X_["lay"][j])
            for k in range(4): W_ = wd * (1 - .07 * k); Y = P @ S(*((W_, l, 1.) if j else (EPS, EPS, EPS))); o.add("ftip" if k == 3 else "fvane", Y, ds=1., seed=.07 * j + .2 * k, tint=(1.08, .92, .70)); o.add("fttrim" if k == 3 else "ftrim", Y); P = P @ T(0, l * .86, .013) @ Rx(fx * (.55 + .30 * k)) @ Rz(cv)
        else:
          for k in range(4): W_ = wd * (1 - .07 * k); Y = X @ T(0, .10 + k * l * .86 * x, .013 * k) @ S(W_ * mix(.35, 1, e) if e > .01 else EPS, l * g, 1. if e > .01 else EPS); o.add("ftip" if k == 3 else "fvane", Y, ds=1., seed=.07 * j + .2 * k, tint=(1.08, .92, .70)); o.add("fttrim" if k == 3 else "ftrim", Y)
        o.add("bl_hinge", X @ T(0, .04, -.02) @ S(3.2 * g)); o.add("prod", look(pt(L, LK * .5, -.10, 0), u, s) @ S(.045 * g, .045 * g, .21 + ha))
        cb = b + .75; ce = ease(np.clip((w - cb) / .6, 0, 1)) * (j > 0); cg = ce if ce > .01 else EPS; ca = mix(1.44, mix(.04, .80, t ** 1.5), click_((w - OPEN - .30 - .05 * (N - 1 - j)) / 1.1)) if X_ is None else X_["ca"][j]; d = q2 * np.cos(ca) + s2 * np.sin(ca); C = np.eye(4); C[:3, 1], C[:3, 2] = d, n2; C[:3, 0] = np.cross(d, n2); C[:3, 3] = pt(L, LK * .5, -.02, 0) + u * (.43 + hb); C = C if X_ is None else C @ Rx(X_["lift"][j] + X_["lay"][j] + 1.5 * max(X_["flex"][j] * (1. if n2 @ X_["up"] > 0 else -1.) / 4, 0.)); C = C @ S(.70 * cg, mix(1.55, 1.15, t) * cg, cg); o.add("fscale", C, seed=.11 * j); o.add("fscalein", C); o.add("pist", look(pt(L, LK * .5, -.02, 0), u, s) @ S(.040 * cg, .040 * cg, .40 + hb))
def click_(x): x = float(np.clip(x, 0, 1)); return float(ease(x) + .055 * np.sin(np.pi * x) * np.sin(2 * np.pi * x) * -1.)
GLOW = ch([(-1, 0), (CR + .1, .10), (CR + .55, .35), (CR + 1.05, .6), (GO - .08, 1.55), (OFF + .5, 1.15), (OFF + 1.5, 1.0)], 2.2, .6)
def wing(o, B, i, w):
    M, k, f, sx = wing_frame(i, w); b, e = wing_bends(i, w); Tk = trunk(w); r = w - RU; a2 = np.cumsum(b); lay = ease(np.clip((w - FU + .2) / 1.4, 0, 1)); F = []; Q = M
    dv = np.interp(w - np.arange(N) * .020, _k, DIH); base = M @ Ry(sx * dv[0] * lay * .75) @ Rx(-0. * sx)
    Q = base; X_ = WINGX(i, w)
    if X_ is not None: a2 = X_["psi"]; R_ = Tk[:3, :3] @ Rx(-X_["pitch"])[:3, :3]; base = M.copy(); base[:3, :3] = R_ @ Tk[:3, :3].T @ M[:3, :3]; X_["up"] = R_[:, 1]; Q = base @ Rz(a2[0]) @ Ry(-sx * X_["th"][0]) if X_["flip"] else base @ Rz(a2[0]) @ Ry(sx * X_["th"][0])
    for j in range(N):
        if X_ is not None:
            if j: Q = Q @ T(LK, 0, 0) @ Rz(a2[j] - a2[j - 1]) @ Ry((-sx if X_["flip"] else sx) * (X_["th"][j] - X_["th"][j - 1]))
        elif j: Q = Q @ T(LK, 0, 0) @ Rz(b[j]) @ Ry(sx * (dv[j] - .30 * dv[0]) * .055 * e[j] * (j < 13))
        F.append(Q)
    links(o, F, a2, lambda j: 1 - click(w - PADS - .10 * i, .055 * ((j * 5) % N), .28)); s = 1 - ease(np.clip((w - HF[0] - .1 * i) / (HF[1] - HF[0]), 0, 1)); rise = .74 * float(ease(np.clip((w - 8.15 - .1 * i) / .6, 0, 1)) - ease(np.clip((w - 9.80 - .1 * i) / .75, 0, 1))); D_ = M @ T(*mix(FRONT_, C0, s)) @ T(0, 0, -sx * rise);      # the hub lifts clear of the ring, crosses over it, and sits down on the shoulder
    O_ = D_ if sx > 0 else D_ @ Ry(np.pi); hub = D_[:3, 3]; inner = -O_[:3, 2]; c0 = w - 6.95 - .1 * i; th = ease(np.clip((w - 10.2) / .9, 0, 1)); gl = max(at(GLOW, w), 0); O2 = O_ @ Rz(TH_(w) * 1.)
    hub_(o, O2, D_, lambda m: 1 - click(c0, .30 + .085 * ((m * 3) % 8), .30), lambda m: mix(1., mix(.10, .30, ease(np.clip(gl * 1.6, 0, 1))), click(w - 9.55 - .1 * i, .07 * m, .45)), mix(1, 1.5, th))
    o.add("nozzle", O2 @ T(0, 0, .22) @ S(max(th, EPS) * 1.5)); root = M[:3, 3]; v = root - hub; L = np.linalg.norm(v); q = look(hub, v if L > .05 else M[:3, 0], inner); kr = 1. if L > .16 else EPS; o.add("pist", q @ S(.075 * kr, .075 * kr, max(L * .6, EPS))); o.add("prod", q @ S(.048 * kr, .048 * kr, max(L, EPS))); o.add("pend", T(*root) @ S(.10))
    sd = Tk[:3, 0] * sx; upv = nrm(mix(UP + .4 * sd, Tk[:3, 1] + .2 * sd, k)); G, J = arm(o, B, i, hub, inner, upv, max(mix(.74, .50, lay) * f - rise, 0.)); p = next(p for p, m in PLATE.items() if m == i); g = 1 - float(ease(np.clip((r - .15 - .25 * i) / 1.25, 0, 1))); fr = Tk[:3, 2]; C = mech.armour(G @ Rz(np.sign(-(G[:3, 0] @ fr)) * np.pi * .5 * 1.0), .145, .10); Rw = Wy; Fe = np.eye(4); Fe[:3, :3] = (Rw @ Rx(.22))[:3, :3]; cen = hub + Rw[:3, 1] * .80 - inner * .05; Fe[:3, 3] = cen - Fe[:3, :3] @ V(0, -np.sin(2.62), -np.cos(2.62)); X = mlerp(C, Fe, g, V(0, R.ARC[0], 0) + inner * R.CV); mech.plate(o, X, p)
    st_ = 1 - key(r - .25 * i, (1.40, 0), (1.75, 1)); sg = 1. if X[:3, 0] @ inner > 0 else -1.; b0 = hub + inner * .44; r_ = .034 if st_ > 0 else EPS
    for zz in (.25, .95): t_ = pt(X, sg * .36, -np.sin(2.62) + .90 * np.cos((zz - .6) * .9), -np.cos(2.62) + zz - .6); v = (t_ - b0) * max(st_, .01); L = np.linalg.norm(v); F_ = look(b0, v, B[:3, 2]); o.add("prod", F_ @ S(r_, r_, L)); o.add("pist", F_ @ S(r_ * 1.5, r_ * 1.5, L * .5)); o.add("pend", F_ @ T(0, 0, L) @ S(r_ * 2 if st_ > 0 else EPS))
    feathers(o, F, i, w, X_); jet(o, O_, w, gl, i); return dict(F=F, hub=hub, O=O_, J=J, e=e)
_rot = np.cumsum(np.interp(_k, [8.9, CR, GO, GO + 1.], [0., .8, 26., 34.]) * (_k > 8.9)) * .005
def TH_(w): return float(np.interp(w, _k, _rot))
def jet(o, O_, w, gl, i):
    """What comes out of the turbine: thousands of burning streaks, white where they leave the mouth, red where they die."""
    k = np.clip((gl - .28) / .9, 0, 1.3); o.light(pt(O_, 0, 0, .9), .30, AMBER * (90 * k * (1 + .12 * np.sin(w * 71 + i)) + 1e-4)); q = max(min(k * 1.4, 1), EPS); o.add("drop", O_ @ T(0, 0, .42 + .25 * q) @ S(.16 * q, .16 * q, .50 * q), mat=EMIT, tint=(30., 17., 6.))
    for n, seed, r0, sp, l0, l1, sz, c in ((900, 1, .15, .018, .03, .075, .016, (34., 20., 8.)), (1500, 2, .25, .045, .05, .13, .013, (19., 8., 1.9)), (700, 3, .30, .11, .10, .30, .011, (9., 2.9, .5))):
        r = np.random.default_rng(90 + 10 * i + seed); life = r.uniform(l0, l1, n) * mix(.5, 1.15, min(k, 1)); a = (w + r.random(n) * life) % life; an = r.uniform(0, TAU, n); rd = r.random(n) ** .6; z = .30 + a * r.uniform(30, 52, n); rr = rd * (r0 * (1 - .35 * a / life) + z * sp); p = np.stack([np.cos(an) * rr, np.sin(an) * rr, z], 1); P = p @ O_[:3, :3].T + O_[:3, 3]; s = sz * (r.random(n) + .5) * (r.random(n) < k * 1.2) * np.clip(1.2 - a / life, .05, 1) + 1e-5; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, :3, :3] = O_[:3, :3] * s[:, None, None]; M[:, :3, 2] *= 14; M[:, :3, 3] = P; o.many("drop", M, mat=EMIT, tint=c)

_sm = D._sm
def machine(o, w, *bl, glow=1.):
    B, k = body(w); W_ = {i: wing(o, B, i, w) for i in (0, 1)}; W_.update({i: rear_leg(o, B, i, w) for i in (2, 3)}); br = _sm(at(eB, w), .16, .04); lo = -1.5 * (br - .15) + .03; b = blink(w, *bl); mech.core(o, B, at(eI, w), (float(np.clip(max(at(eU, w), b), 0, 1)), float(np.clip(max(at(eD, w), .9 * b), 0, 1))), glow, 2.2 * w + TH_(w) * .3, [0, 0, 0, .10, 0, 0], br, which=(3,), look2=(at(eX, w), at(eY, w))); antennae(o, B, L=2.0, up=.78, bend=(.8, .25), wig=(_sm(at(eW[0], w), lo), _sm(at(eW[1], w), lo))); return B, W_


# ---- the ground answers ----------------------------------------------------------------------------------------------------------------------------
BC = (float(CEN[0]), float(CEN[2]) + .1)
_ra = np.concatenate([[.05], np.linspace(.4, 12, 90), 12 + 22 * np.linspace(0, 1, 50)[1:] ** 1.2]); _an = np.linspace(0, TAU, 300)
_BR, _BA = np.meshgrid(_ra, _an, indexing="ij"); _BX, _BZ = BC[0] + _BR * np.cos(_BA), BC[1] + _BR * np.sin(_BA)
_zc = np.minimum(_BZ, 249.); _BY = np.where(_BZ < 249, HH(_BX, _zc), Hfar(_BX, np.maximum(_BZ, 246.5))); _n1 = noise(np.stack([_BX * .55, _BZ * .55, 0 * _BX + 3.], -1)); _n2 = noise(np.stack([_BX * 1.9, _BZ * 1.9, 0 * _BX + 9.], -1)); _n3 = noise(np.stack([np.cos(_BA) * 3.1, np.sin(_BA) * 3.1, _BR * .16], -1))
def blast(w):
    """Sand pushed out in a ring: first by the turbines, then all at once."""
    a = w - GO - .06; h = np.zeros_like(_BR); g = np.clip((w - CR - .5) / 1.3, 0, 1)
    if g > 0: R1 = 2.2 + 1.7 * g + .5 * _n3; h += .24 * g * np.exp(-((_BR - R1) / (.55 + .2 * _n1)) ** 2) * (1 + .5 * _n2)
    if a > 0: R2 = 3.4 + 17 * (1 - np.exp(-1.35 * a)) + 1.0 * _n3; h = h * np.exp(-a * 3) + (1.25 * np.exp(-1.5 * a) + .10) * min(a * 7, 1) * np.where(_BR < R2, np.exp(-((_BR - R2) / (1.5 + .6 * _n1)) ** 2), np.exp(-((_BR - R2) / .55) ** 2)) * (1 + .30 * _n2 + .3 * _n1)
    h *= np.clip((33 - _BR) / 8, 0, 1); return bake_grid(_BX, _BY - .10 + h, _BZ, np.clip(h * .35 * _n2, 0, 1), 2. + 0 * h)[0]
_hb = bake_grid(_BX, _BY - .10, _BZ, 0 * _BX, 2. + 0 * _BX); HID = _hb[0].copy(); HID["p"][:, 1] = -300.; BI = np.asarray(_hb[1]).ravel().astype("u4")
_sr = np.random.default_rng(21); _ns = 460; _sa = _sr.uniform(0, TAU, _ns); _sd = 1.0 + 11.5 * _sr.random(_ns) ** .75; _ssz = .035 + .24 * _sr.random(_ns) ** 5.5; _sx = BC[0] + _sd * np.cos(_sa); _sz = BC[1] + _sd * np.sin(_sa); _ok = (np.minimum(np.abs(_sx - TOE[0][0][0]), np.abs(_sx - TOE[1][0][0])) > .60) | (_sz < 231.5); _ssz = np.where(_ok, _ssz, .02)
_sy = np.where(_sz < 249, HH(_sx, np.minimum(_sz, 249.)), Hfar(_sx, np.maximum(_sz, 246.5))) + _ssz * .35; _sq = Rot.from_rotvec(_sr.normal(size=(_ns, 3)) * 1.6); _sv = _sr.normal(size=(_ns, 3)); _su = _sr.random((_ns, 4))
def stones(o, w):
    """Small rocks that lay there. They start to jump while the turbines wind up, and then they are gone."""
    tb = GO + .05 + _sd / 34. + .03 * _su[:, 0]; a = np.maximum(w - tb, 0); g = np.clip((w - CR - .35) / 1.4, 0, 1) * np.clip(1.35 - _sd / 9, .1, 1); ph = (w * (6 + 5 * _su[:, 1]) + _su[:, 2]) % 1; hop = g ** 1.6 * (.05 + .25 * _su[:, 3] ** 2) * 4 * ph * (1 - ph) * (a <= 0); k = np.clip(1.25 - _sd / 13, .15, 1) * (1.15 - 2.2 * np.clip(_ssz - .06, 0, .3)); vo = k * (13 + 9 * _su[:, 1]); vu = k * (5 + 11 * _su[:, 3]); dx, dz = np.cos(_sa), np.sin(_sa); y = _sy + hop + vu * a - 8.5 * a * a; x = _sx + (dx * vo + _sv[:, 0]) * a; z = _sz + (dz * vo + _sv[:, 2]) * a
    M = np.zeros((_ns, 4, 4)); M[:, 3, 3] = 1; M[:, :3, :3] = (Rot.from_rotvec(_sv * (a * 5 + .25 * hop)[:, None]) * _sq).as_matrix() * _ssz[:, None, None]; M[:, :3, 3] = np.stack([x, y, z], 1); o.many("peb", M, tint=(.80, .60, .44))
def sprays(o, w):
    c = V(BC[0], GY + .15, BC[1])
    for n, seed, v0, v1, up0, up1, sz, sp, life in ((3200, 1, 9, 30, 1., 7., .034, .22, 1.5), (2200, 2, 3, 11, 9., 25., .032, .30, 2.4), (900, 3, 12, 34, 3., 13., .060, .16, 1.9)):
        r = np.random.default_rng(700 + seed); an = r.uniform(0, TAU, n); jt = 1 + .5 * np.sin(an * 7 + seed) * np.sin(an * 3 + 1); vo, vu = r.uniform(v0, v1, n) * jt, r.uniform(up0, up1, n) * jt; b = GO + .04 + r.random(n) * sp; a = np.maximum(w - b, 0); d = (1 - np.exp(-1.1 * a)) / 1.1; r0 = r.uniform(.6, 3.0, n); P = c + np.stack([np.cos(an) * (r0 + vo * d), vu * d - 7.5 * a * a, np.sin(an) * (r0 + vo * d)], 1); s = sz * (r.random(n) ** 2.5 * 1.5 + .25) * ((a > 0) & (a < life)) + 1e-5; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; q = r.normal(size=(n, 3)); M[:, :3, :3] = Rot.from_rotvec(q * (a * 4)[:, None]).as_matrix() * s[:, None, None]; M[:, :3, 3] = P; M[a <= 0, 1, 3] = -1e4; o.many("peb", M, tint=(1., .72, .48))
    n = 1500; r = np.random.default_rng(31); g = np.clip((w - CR - .45) / 1.2, 0, 1) * (w < GO + .3); life = r.uniform(.35, .75, n); ph = r.random(n) * life; b = np.floor((w - ph) / life) * life + ph; a = w - b; an = r.uniform(0, TAU, n); v = r.uniform(4, 13, n) * (.4 + .6 * g); r0 = r.uniform(1.0, 2.6, n); P = c + np.stack([np.cos(an) * (r0 + v * a), r.uniform(.2, 2.2, n) * a - 3 * a * a, np.sin(an) * (r0 + v * a)], 1); P[:, 1] += .0; s = .022 * (r.random(n) ** 2 * 1.4 + .3) * (r.random(n) < g) + 1e-5; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1
    for q in range(3): M[:, q, q] = s
    M[:, :3, 3] = P; o.many("peb", M, tint=(1., .74, .50))
def dust(w, k_=1.):
    """Clouds: a skirt that runs out along the ground, a column that stands where it stood."""
    P = []; c = V(BC[0], GY, BC[1]); g = np.clip((w - CR - .5) / 1.2, 0, 1); a = w - GO - .05; col = (1.12, .82, .52)
    if g > 0 and a < .35:
        for m in range(10): an = m * TAU / 10 + .3; cyc = (w * 1.5 + m * .37) % 1; rr = 2.4 + 3.6 * cyc; P.append((c + V(np.cos(an) * rr, .25 + .4 * cyc, np.sin(an) * rr), .5 + 1.1 * cyc, col, .55 * g * np.sin(np.pi * cyc) * (1 - np.clip(a / .35, 0, 1)), 1.6))
    if a > 0:
        for m in range(26): an = m * TAU / 26 + .13 * np.sin(m * 5.); rr = (2.2 + (17 + 5 * np.sin(m * 3.7)) * (1 - np.exp(-1.15 * a))) * (1. if m % 2 else .72); P.append((c + V(np.cos(an) * rr, .35 + 1.5 * (1 - np.exp(-1.2 * a)) * (1 + .6 * (m % 2 == 0)), np.sin(an) * rr), .6 + 2.7 * (1 - np.exp(-1.1 * a)), col, .62 * min(a * 9, 1) * np.exp(-.95 * a), 1.7))
        for m in range(9): h = (.6 + m * 1.05) * (1 - np.exp(-1.7 * a)) * 1.25; P.append((c + V(.5 * np.sin(m * 2.1), .4 + h, .5 * np.cos(m * 2.6)), .8 + (2.8 - .13 * m) * (1 - np.exp(-1.5 * a)), col, .60 * min(a * 7, 1) * np.exp(-1.15 * a) * (1 - .06 * m), .9))
    return [(q[0], q[1] * (1.5 if k_ > 1.5 else 1.), q[2], q[3] * k_, *q[4:]) for q in P]


# ---- seeds on the wind ---------------------------------------------------------------------------------------------------------------------------------
SEED = [(-.55, (-3.4, 11.6, 232.2), (3.3, .35, 5.4), .52), (.05, (3.9, 12.9, 230.6), (-2.2, 1.3, 9.6), .36), (.25, (-3.9, 11.9, 231.5), (2.0, .5, 6.6), .50), (-.1, (1.0, 15.0, 229.), (-.6, 1.2, 10.4), .40), (.65, (-1.4, 12.6, 230.8), (.7, .5, 7.0), .42), (.6, (5.4, 13.6, 230.5), (-2.8, 1.1, 8.8), .46), (1.0, (-6.6, 13.2, 229.), (3.4, 1.7, 10.), .38)]
def seeds(o, w):
    for m, (a, p, v, s) in enumerate(SEED): q = w - a; x = V(*p) + V(*v) * q + V(.35 * np.sin(q * 2.1 + m), .28 * np.sin(q * 2.9 + 2 * m), 0); X = T(*x) @ Rx(.45 + .3 * np.sin(q * 2.2 + m)) @ Rz(.3 * np.sin(q * 1.7 + m)) @ Ry(q * 1.4 + m) @ S(s * float(np.clip(q * 5 + 3, EPS, 1))); o.add("wispf", X, tint=(1., .93, .82)); o.add("wispb", X); o.add("lamp", X @ T(0, -1.06, 0) @ S(.085), tint=(7., 2.7, .55))


# ---- the shots ---------------------------------------------------------------------------------------------------------------------------------------------
def lite(): return worlds.LITE[0]
def out(r, w):
    if not lite(): tk = D.tracks(16.); w > GO + .06 and tk["p"].__setitem__((np.hypot(tk["p"][:, 0] - BC[0], tk["p"][:, 2] - BC[1]) < 3.4 + 17 * (1 - np.exp(-1.35 * (w - GO - .06))), 1), -300.); r["dyn"] = dict(track=tk, **(dict(blast=blast(w)) if w > CR + .5 else {}))
    return r
def grains(o, w, t0, src, n, seed, v=(0, .4, 0), sp=(.5, .5, .5, .35), size=.026, life=1.): R.pour(o, w, t0, src, n, seed, v, sp, size, life)
def rel(w): return V(*trunk(w)[:3, 3])
def cam_(o, e, a, fov, foc, ap, w, shake=.004, f=2., **k): return cam(e, a, fov, foc, ap, shake=shake, t=w, f=f, **k)
def over(e, c=.7): e = np.array(e, float); e[1] = max(e[1], float(g_(e[0], e[2])) + c); return e

@shot("an idea on the wind", 0., 2.6, "coast")
def w1(o, t, T_):
    """Seeds sail past it, over the edge and out, without touching the ground at all. Oh."""
    w = t; B, W_ = machine(o, w, (.78, .8), (1.66, 1.)); seeds(o, w); u = 63. + w; e = over(path3(t, [(0, (-.9, 9.15, 240.0)), (1.3, (-.5, 9.35, 239.5)), (2.6, (.15, 9.8, 239.0))])); a = pt(B, 0, .30, .3) + V(-.15, .25 - .15 * t / 2.6, 0); A2.relics(o); return out(dict(cam=cam_(o, e, a, key(t, (0, 45), (2.6, 37)), pt(B, 0, 0, .9), .016, w), puffs=puffs(NOP), **S_.air(u, 0.)), w)

@shot("the wheels let go", 2.45, 7.0, "coast")
def w2(o, t, T_):
    """The rear wheels roll out flat like two carpets, and the carpets stand up."""
    w = 2.45 + t; B, W_ = machine(o, w, (4.9, 1.)); u = 63. + w; A2.relics(o)
    for i in (0, 1):
        for m in range(9): q = RU + J0 + .15 + m * .30; P, s = TOE[i]; grains(o, w, q, P + BK * (.1 + .16 * m) + V(0, .1, 0), 90, 800 + 10 * i + m, (0, .9, .2), (.4, .4, .4, .25), .024, .8)
        for m in range(4): grains(o, w, LIFT + .1 + .16 * m, W_[i]["hub"] + V(0, -RO + .1, 0), 120, 840 + 10 * i + m, (0, -.2, 0), (.35, .2, .35, .4), .024, 1.1)
    c = rel(w); e = over(path3(t, [(0, (-7.2, 9.0, 229.4)), (1.5, (-8.6, 9.3, 230.2)), (2.9, (-11.2, 10.2, 233.4)), (4.55, (-12.2, 11.4, 238.6))])); a = path3(t, [(0, (-1.7, 9.1, 232.7)), (1.5, (-1.5, 10.0, 232.7)), (2.9, (-1.0, 12.3, 232.9)), (4.55, (-.3, 13.6, 233.0))]); return out(dict(cam=cam_(o, e, a, key(t, (0, 38), (4.55, 50)), mix(W_[2][0], c, key(t, (.8, 0), (2.8, 1))), .014, w, .003), puffs=puffs(NOP), **S_.air(u, 0.)), w)

@shot("the arms reach out", 7.0, 11.3, "coast")
def w3(o, t, T_):
    """Up at the shoulder: treads fold, the hub comes home, and the ring opens outward link by link. Every link has a feather in it."""
    w = 7.0 + t; B, W_ = machine(o, w, (8.3, .9)); u = 63. + w; A2.relics(o); c = rel(w); sh = W_[0]["F"][0][:3, 3]; tip = W_[0]["F"][8][:3, 3]; e = over(c + path3(t, [(0, (-6.4, -.6, 5.6)), (1.4, (-6.6, -.5, 5.4)), (3.0, (-8.6, -1.2, 5.6)), (4.3, (-10.6, -2.0, 6.2))])); a = c + path3(t, [(0, (-1.9, -.7, .7)), (1.4, (-2.6, -.8, .6)), (3.0, (-4.2, -.8, .1)), (4.3, (-4.8, -.6, -.4))]); return out(dict(cam=cam_(o, e, a, key(t, (0, 40), (4.3, 50)), mix(sh, tip, key(t, (1.4, 0), (3.6, 1))), .014, w, .004), puffs=puffs(NOP), **S_.air(u, 0.)), w)

@shot("wings", 11.1, 14.6, "coast")
def w4(o, t, T_):
    """From behind: the whole of it opens against the sky and the sea."""
    w = 11.1 + t; B, W_ = machine(o, w); u = 63. + w; wrecks(o); c = rel(w); e = over(c + path3(t, [(0, (6.4, -3.6, -12.6)), (1.7, (1.6, -4.6, -14.2)), (3.5, (-5.2, -4.6, -12.6))]), .8); a = c + path3(t, [(0, (-.8, .7, 0)), (1.6, (0, 1.1, 0)), (3.5, (.5, 1.0, 0.))]); return out(dict(cam=cam_(o, e, a, key(t, (0, 56), (3.5, 67)), c, .006, w, .003), water=_oc.fields(u), puffs=puffs(NOP), **clear_air(u)), w)

@shot("thrust", 14.5, 17.35, "coast")
def w5(o, t, T_):
    """It bends its knees. The turbines wind up, the small stones begin to dance, and then it leaves."""
    w = 14.5 + t; B, W_ = machine(o, w, (14.95, .8)); u = 63. + w; A2.relics(o); stones(o, w); sprays(o, w); c = rel(min(w, OFF)); a_ = max(w - OFF, 0); e = over(path3(t, [(0, (3.6, 9.2, 243.2)), (1.6, (2.7, 9.0, 242.4)), (2.85, (2.4, 9.1, 243.0))]), .75); a = V(X0, 0, CEN[2]) + UP * path3(t, [(0, (14.2,) * 3), (1.3, (12.6,) * 3), (GO - 14.5, (12.4,) * 3), (OFF - 14.5 + .20, (15.6,) * 3), (2.45, (23.,) * 3), (2.85, (26.,) * 3)])[0]
    return out(dict(cam=cam_(o, e, a, key(t, (0, 62), (1.7, 56), (2.3, 72)), B[:3, 3], .008, w, .0025 + .006 * np.clip(at(GLOW, w), 0, 1) + .040 * np.exp(-max(w - GO, 0) * 2.6) * (w > GO), 7.), puffs=puffs(dust(w) or NOP), **S_.air(u, .0)), w)

@shot("gone", 16.78, 19.7, "coast")
def w6(o, t, T_):
    """From high above: the crown of sand opens, it comes straight up at us, past, and away over the desert."""
    w = 16.78 + t; B, W_ = machine(o, w); u = 63. + w; wrecks(o); stones(o, w); sprays(o, w); p = B[:3, 3]; q = body(max(w - .015, 16.7))[0][:3, 3]; e = path3(t, [(0, (-9.5, 45., 226.)), (.9, (-9., 46., 226.5)), (2.75, (-7., 50., 231.))]); a = mix(q, V(BC[0], GY + 4, BC[1]), .35 * key(t, (0, 1), (.85, 0))); return out(dict(cam=cam_(o, e, a, key(t, (0, 58), (.8, 60), (2.75, 40)), p, .0, w, .004), water=_oc.fields(u), puffs=puffs(dust(w, 3.4) or NOP), **clear_air(u)), w)
