"""Under. It falls in with wings, and wings are no use here: they swing forward, meet, lock, and become a bow. Then it lights the jets."""
from .direct import *
from . import act1 as A, act2 as A2, storm as S_, worlds, wings as W, flight as FL, shore as SH_
from .drive import NOP, _oc
from . import reef
from .shore import H as Hfar, SEA, coastline
from .mesh import *
from .parts import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
V = A.V; E0 = 42.; _k = W._k; at = W.at; roam = W.roam; N = W.N; LK = W.LK
def ch(ks, f=2., d=.55): return W.ch([(a + E0, v) for a, v in ks], f, d)
C1, C2, C3, C4, C5, C6, C7 = 2.2, 5.7, 7.4, 8.7, 11.3, 13.1, 17.0      # cuts
UP_ = 11.55      # it breaks the surface
TD = 14.15       # feet on the sand

# ---- where it is ------------------------------------------------------------------------------------------------------------------
_P = {}
XB = -128.; CB = float(coastline(XB))
def _deep(): K = np.array([(-.5, 0, 40, -84), (0, 0, 9, -82), (.16, 0, -1.5, -81), (.40, .2, -13, -79.6), (.8, .5, -22, -77.8), (1.4, .8, -27.5, -75.8), (2.2, .7, -30.5, -73.6), (3.5, .2, -32.6, -70.5), (5., -.3, -33.6, -67), (6.5, -.2, -34.2, -63.6), (7.6, 0, -34.5, -61.2), (8.1, .1, -34.6, -59.4), (8.5, .3, -34.5, -53), (8.9, .8, -34.6, -34), (9.3, 1.2, -35.5, 0), (9.7, .6, -37, 46), (10.1, -1.6, -38, 98), (10.5, -1.5, -37, 152), (10.9, .5, -31, 206), (11.2, 1.5, -18, 246), (11.5, 2, 2, 284), (12., 2, 40, 340)], float); return CubicSpline(K[:, 0], K[:, 1:])
def _out(): K = np.array([(11.0, XB - 41, SEA - 27, CB + 128), (11.3, XB - 37, SEA - 13, CB + 114.5), (UP_, XB - 33, SEA + 1, CB + 102.6), (11.9, XB - 27, SEA + 18.5, CB + 85.5), (12.3, XB - 20, SEA + 31, CB + 66.5), (12.7, XB - 13.5, SEA + 35.2, CB + 48), (13.1, XB - 8, SEA + 32.2, CB + 30.5), (13.5, XB - 3.6, SEA + 24.2, CB + 14.5), (13.9, XB, SEA + 14.6, CB + 1.2), (TD, XB, SEA + 10.0, CB - 5.2), (14.6, XB, SEA + 9, CB - 11)], float); return CubicSpline(K[:, 0], K[:, 1:])
def path(e, dry=None):
    dry = e >= C5 if dry is None else dry
    if dry not in _P: _P[dry] = _out() if dry else _deep()
    return np.array(_P[dry](e))
YAW0 = ch([(-1, 0), (1., .10), (2.4, -.08), (4., .05), (5.5, -.04), (7.5, .02), (11.29, 0), (11.31, 0)], .7, .7)
LEAN = ch([(-1, 2.95), (.25, 2.6), (.7, 1.9), (1.4, 1.15), (2.3, .98), (3.6, 1.16), (5.2, 1.20), (7.4, 1.22), (8.2, 1.30), (9.6, 1.34), (10.4, 1.18), (10.8, .80), (11.35, .62), (11.9, .80), (12.4, 1.18), (12.8, 1.15), (13.15, .62), (13.55, -.10), (14.0, -.22), (14.3, .22), (14.8, .10), (15.6, .04)], 1.35, .70) + .02 * roam(131, .45, 1.1) * np.clip((E0 + 14 - _k) / 1.6, 0, 1)
BANK = ch([(-1, .1), (.3, .35), (.9, -.42), (1.8, .26), (2.8, -.16), (4.0, .12), (5.4, -.08), (7.0, .06), (8.3, -.05), (9.0, .22), (9.6, -.42), (10.15, .50), (10.7, -.16), (11.3, .10), (11.75, -.30), (12.15, .62), (12.8, .45), (13.25, -.10), (13.8, .05), (14.2, 0)], 1.0, .62) + .02 * roam(132, .5, 1.2) * np.clip((E0 + 14 - _k) / 1.6, 0, 1)

# ---- how it holds itself: the flight's own channels, carried on ----------------------------------------------------------------------
_on = _k > E0 - 1.
def carry(mod, name, new): setattr(mod, name, np.where(_on, new, getattr(mod, name)))
for _n, _v in dict(
    GLOW=ch([(-1, 1.6), (.18, 1.2), (.30, .2), (.42, .9), (.56, .1), (.75, .55), (.90, 0.), (7.45, 0), (7.55, .45), (7.66, .05), (7.80, .7), (7.92, .15), (8.10, 1.0), (8.45, 1.75), (9.2, 2.0), (11.2, 1.8), (12.2, .8), (12.9, .5), (13.3, 1.2), (13.95, 1.1), (14.2, .35), (14.5, 0)], 4.2, .7),
    eX=ch([(-1, 0), (.6, -.4), (1.1, .5), (1.6, -.55), (2.1, .35), (2.7, -.6), (3.3, .55), (3.9, -.1), (4.6, 0), (5.8, .05), (7.1, 0), (7.6, -.4), (7.9, .4), (8.3, 0), (11.8, 0), (12.6, .15), (14.4, 0), (15.0, -.55), (15.7, .45), (16.4, 0)], 4.6, .78) + .02 * roam(135, .7, 1.9),
    eY=ch([(-1, .3), (.6, -.4), (1.3, -.6), (2.1, .2), (2.7, .1), (3.4, .1), (4.2, .5), (5.2, .55), (7.4, .3), (8.4, .5), (11.6, .6), (13.0, -.4), (14.3, -.3), (15.2, .15), (16.3, .30)], 4.6, .78) + .02 * roam(136, .8, 1.7),
    eI=ch([(-1, .62), (.5, .55), (.8, 1.30), (2.2, 1.20), (2.9, .95), (3.6, 1.12), (5.2, .95), (7.5, .80), (8.3, 1.28), (10, 1.18), (12, 1.0), (14.1, .8), (14.8, 1.15), (16, 1.05)], 3.2, .55) + .012 * roam(137, .9, 2.1),
    eU=ch([(-1, .42), (.4, .60), (.75, .0), (2.2, .04), (2.9, .20), (4.5, .14), (5.8, .24), (7.6, .32), (8.4, .10), (9.6, .20), (12, .08), (14.12, .42), (14.7, .10), (15.6, .12), (16.4, .08)], 3.4, .62), eD=ch([(-1, .30), (.4, .5), (.75, .0), (2.9, .12), (5.8, .20), (7.6, .28), (8.4, .08), (9.6, .18), (12, .04), (14.12, .32), (14.7, .06)], 3.4, .62),
    eB=ch([(-1, 0), (.7, .55), (2.0, .45), (2.7, .1), (3.4, .5), (5.6, .2), (7.6, .04), (8.4, .3), (11.6, .1), (12.4, .5), (14.1, .05), (14.8, .5), (16., .35)], 2.4, .45),
    eT=ch([(-1, 0), (.7, .15), (1.5, -.16), (2.6, -.12), (3.3, .12), (4.2, -.04), (5.6, .03), (7.6, -.06), (8.4, 0), (12.4, .06), (14.2, 0), (14.9, -.22), (15.7, .20), (16.4, .02)], 1.4, .55) + .012 * roam(138, .7, 1.6),
    eN=ch([(-1, -.40), (.8, -.2), (1.6, -.45), (2.6, -.55), (3.8, -.76), (5.2, -.80), (7.4, -.78), (8.2, -.84), (10, -.84), (11.2, -.62), (12.2, -.74), (13.2, -.2), (14.0, .22), (14.25, .30), (14.8, .02), (15.6, -.06), (16.4, -.12)], 1.5, .6) + .012 * roam(139, .6, 1.5),
    eR=ch([(-1, 0), (.8, .08), (1.8, -.08), (3.3, .06), (5, -.03), (7.6, .04), (12, 0), (15.1, .06), (15.8, -.06), (16.5, 0)], 1., .5) + .010 * roam(140, .5, 1.3)).items(): carry(W, _n, _v)
_ew = [ch([(a + dt, v * m) for a, v in ((-1, .9), (.3, 1.0), (1.0, -.2), (2.0, .2), (2.8, -.4), (3.6, .0), (5.5, .15), (7.6, -.3), (8.5, .85), (10.5, .95), (11.7, .9), (12.6, .3), (13.4, -.2), (14.15, .7), (14.7, -.4), (15.4, .05), (16.4, -.1))], 1.7 * r, .26) + .06 * roam(141 + int(m * 10), 1.6, 4.1) for dt, m, r in ((0, 1, 1), (.06, .9, 1.13))]
W.eW = [np.where(_on, a, b) for a, b in zip(_ew, W.eW)]
for _n, _v in dict(
    FQ=ch([(-1, 1.), (1.6, .7), (12, 1.6), (13.3, 1.9), (14.2, 1.2)], 1.2, .9), AMP=ch([(-1, .04), (.8, .16), (2.2, .10), (3.0, .0), (12.2, .0), (12.7, .40), (13.5, .62), (14.1, .30), (14.5, .02)], 1.5, .85),
    DC=ch([(-1, -.12), (.25, .3), (.8, .70), (1.6, .42), (2.6, .30), (3.4, .05), (12.0, .05), (12.5, .30), (13.4, .42), (14.1, .22), (14.7, -.10), (15.4, -.30)], 1.3, .7), FOLD=ch([(-1, .90), (.2, .92), (.75, .30), (1.5, .42), (2.4, .10), (3.2, .0), (12.4, -.04), (13.9, .0), (14.35, .22), (15.1, .90), (16.0, .88)], 1.35, .66),
    INC=ch([(-1, -.05), (1., .2), (3., .0), (12., .0), (12.6, .3), (13.4, .55), (14.1, .3), (14.8, 0)], 1.5, .65), PIT=ch([(-1, 1.3), (.7, .7), (1.5, 1.0), (2.8, 1.40), (4.2, 1.52), (12.0, 1.5), (12.6, 1.05), (13.2, .55), (14.0, .30), (14.7, .20)], 1.2, .8),
    AIL=ch([(-1, 0), (.5, .4), (1.0, -.5), (1.9, .3), (2.8, 0), (12.2, 0), (12.7, -.4), (13.2, .25), (13.8, -.15), (14.4, 0)], 1.5, .6), TRAIL=ch([(-1, -.012), (.6, .045), (1.4, -.05), (2.3, .03), (3.3, -.030), (4.4, .022), (5.6, -.02), (7.4, .012), (8.4, -.016), (10.6, .02), (11.4, -.03), (12.2, .02), (13.0, .01)], 1.0, .45)).items(): carry(FL, _n, _v)
FL.PH = np.cumsum(np.maximum(FL.FQ, .1)) * .005 * TAU; FL.STR = np.where(_on, FL.AMP * np.sin(FL.PH + .38 * np.sin(FL.PH)), FL.STR); _up = np.gradient(FL.STR, _k)
FL.UPS = np.where(_on, gaussian_filter1d(np.clip(_up / 9., 0, 1), 6), FL.UPS); FL.LOAD = np.where(_on, gaussian_filter1d(np.clip(-_up / 9. + .10 + .5 * np.clip(-np.gradient(FL.FOLD, _k) / 6, 0, 1), -.6, 1.), 5), FL.LOAD)

# ---- two wings, one bow --------------------------------------------------------------------------------------------------------------
_j = np.arange(N); _t = _j / (N - 1.)
def tips(psi): c = np.cumsum(np.stack([np.cos(psi), np.sin(psi)], 1) * LK, 0); return np.concatenate([[[0, 0]], c])
def bowline(gapx=.34, p0=.62, soft=3.1):
    """Sweep of every link so that a wing leaves the shoulder outward, bends forward and ends on the centre line."""
    f = lambda P: 3.32 + tips(p0 + (P - p0) * (1 - np.exp(-_j / soft)))[-1, 0] - gapx; a, b = 1.6, 3.0
    for _ in range(50): m = .5 * (a + b); a, b = (m, b) if f(m) > 0 else (a, m)
    return p0 + (a - p0) * (1 - np.exp(-_j / soft))
PSI = bowline(); XY = tips(PSI) + (3.32, -1.32)
RAKE = -np.interp(_j, [0, 1, 3, 7, 15], [.0, .05, .20, .42, .78])                    # planks lie back along the hull
def _keel():
    R = np.zeros(N)
    for j in range(N):
        s = np.array([np.cos(PSI[j]), np.sin(PSI[j])]); q = np.array([s[1], -s[0]]); c = .5 * (XY[j] + XY[j + 1]); l = W.LEN(_t[j]) + .1
        g = lambda a: c[0] + q[0] * np.cos(a) * np.cos(RAKE[j]) * l + s[0] * np.sin(RAKE[j]) * l + .46; a, b = np.pi / 2 - .4, 2.6
        for _ in range(40): m = .5 * (a + b); a, b = (m, b) if g(m) > 0 else (a, m)
        R[j] = a
    return R
KEEL = np.minimum(_keel(), np.interp(_j, [0, 2, 5, 8], [1.75, 2.05, 2.6, 2.85]))
SW = ch([(-1, 0), (2.55, .10), (3.0, .34), (3.55, .60), (4.15, .86), (4.75, 1.0), (11.98, .80), (12.3, 0)], 1.9, .80)      # the arms come round
PL = ch([(-1, 0), (3.1, .3), (3.7, .75), (4.3, 1.0), (11.86, .5), (12.1, 0)], 1.7, .8)                                          # the planks lie back
def rolls(i, w):
    """Each plank drops on its own hinge, bow first, and stops against the one before."""
    e = w - E0; a = 4.55 + (N - 1 - _j) * .105 + .05 * i; d = np.clip((e - a) / .50, 0, 1); k = d * d * (3 - 2 * d) + .06 * np.sin(np.pi * np.clip((e - a - .42) / .3, 0, 1)) * -1.; u = np.clip((e - 11.80 - .012 * _j) / .32, 0, 1); return k * (1 - u * u * (3 - 2 * u))
def lock(w): e = w - E0; return key(e, (5.0, 0), (5.55, .5), (6.0, .5), (6.35, 1), (11.72, 1), (11.88, 0))
FV = gaussian_filter1d(np.clip(np.abs(np.gradient(FL.FOLD, _k)) / 1.2, 0, 1), 14)      # scales ride up while the wing changes shape
_fw = FL.wingx
def wingx(i, w):
    if w < E0 - 1.: return _fw(i, w)
    X = _fw(i, w); lg = .010 * _j; k = np.clip(np.interp(w - lg, _k, SW), 0, 1.02); pl = np.clip(np.interp(w - .5 * lg, _k, PL), 0, 1.02); ro = rolls(i, w); sx = 1. if W.HIP[i][0] > 0 else -1.; e = w - E0; run = np.interp(e, [8., 9.], [0, 1]) * np.interp(e, [11.4, 11.7], [1, 0])
    X["psi"] = mix(X["psi"], PSI, k); X["th"] = mix(X["th"], .012 * np.sin(e * 31 - _j * .8 + sx) * _t * run + .02 * np.sin(e * 1.7 - _j * .3) * _t * (1 - run), k); X["a"] = mix(X["a"], RAKE, pl); X["roll"] = KEEL * ro; X["tw"] = mix(X["tw"], -.16 * np.ones(N), pl); X["flex"] = mix(X["flex"], .10 * (1 - ro) * np.sin(e * 2.1 - _j * .3) - .10 * ro, pl)
    X["ha"] = mix(X["ha"], .05, pl); X["hb"] = mix(X["hb"], .10, pl); X["lay"] = mix(X["lay"], .04, pl); X["lift"] = mix(X["lift"], .06, pl); X["ca"] = mix(X["ca"], RAKE * .8, pl); bp = 4 * np.clip(ro, 0, 1) * (1 - np.clip(ro, 0, 1)); fv = np.interp(w - lg, _k, FV); X["hb"] = X["hb"] + .42 * bp + .34 * fv; X["lift"] = X["lift"] + .30 * bp + .22 * fv; return X
W.WINGX = wingx

# ---- standing in the world -------------------------------------------------------------------------------------------------------------
DIR = nrm(V(.22, 0, -1.)); HEAD = float(np.arctan2(DIR[0], DIR[2]))      # ashore it travels the other way
def frame_(e, p, yaw, bank, lean): B = np.eye(4); B[:3, 3] = p; return B @ Ry(yaw) @ Rz(bank) @ Rx(lean)
SQ = ch([(-1, 0), (13.4, .10), (TD - .05, .16), (TD + .08, 1.0), (TD + .55, .56), (TD + 1.0, .68), (TD + 2.2, .60)], 1.9, .55)      # how deep the knees go
def bend(i, w):
    """A leg that stands: forward from the hip, back again below."""
    c = float(np.interp(w - .02 * (i - 2), _k, SQ)); j = np.arange(1, N); return .33 * c * np.cos(np.pi * (j + .5) / N * 1.12)
_lg = W.LEGX
def standing(e): return float(ease(np.clip((e - 13.25) / .75, 0, 1)))
def legs(i, w):
    if w < E0 - 1.: return _lg(i, w)
    e = w - E0; s = standing(e); return mix(_lg(i, w), bend(i, w), s) if s > 0 else _lg(i, w)
W.LEGX = legs
_T0 = W.trunk; REL = {i: np.linalg.inv(_T0(W.OFF)) @ W.rear(i, W.OFF)[0] for i in (2, 3)}
SOLE = .25
def toe(i, w): b = np.zeros(N); b[1:] = legs(i, w); p, a = W.fk(b); return pt(REL[i] @ T(p[N - 1, 0], p[N - 1, 1], 0) @ Rz(a[N - 1]), LK, 0, 0)
SKID = lambda e: 4.6 * (1 - np.exp(-np.maximum(e - TD, 0) * 3.4))
def plant(e): return float(ease(np.clip((e - TD + .55) / .55, 0, 1)))
def stand(w):
    e = w - E0; Rs = Rz(at(W.eR, w) * (1 - plant(e)))
    if e < C5: B = frame_(e, path(e), at(YAW0, w), at(BANK, w), at(LEAN, w))
    else:
        B = frame_(e, path(min(e, 14.5)), HEAD - .12 * float(ease(np.clip((13.6 - e) / 1.6, 0, 1))), at(BANK, w), at(LEAN, w)) @ Rs; g = float(ease(np.clip((e - TD + .55) / .55, 0, 1)))
        if g > 0:      # the ground decides where the body is: both toes on it, sliding, then still
            q = B[:3, :3] @ (.5 * (toe(2, w) + toe(3, w))); x, z = XB + DIR[0] * SKID(e), CB - 13.5 + DIR[2] * SKID(e); fall = max(TD - e, 0); y = float(Hfar(x, z)[()]) + SOLE + 21. * fall - 2. * fall ** 2; x -= 8 * fall; z += 36 * fall; B[:3, 3] = mix(B[:3, 3], V(x, y, z) - q, g)
    return B @ Rs if e < C5 else B
_b, _tr = W.body, W.trunk
def body(w): return _b(w) if w < E0 - 1. else (stand(w) @ Rz(at(W.eR, w) * plant(w - E0)) @ Ry(at(W.eT, w)) @ Rx(at(W.eN, w)), 1.)
def trunk(w): return _tr(w) if w < E0 - 1. else stand(w) @ Ry(.3 * at(W.eT, w) * (1 - plant(w - E0)))
W.body, W.trunk = body, trunk
def footx(w): e = w - E0; return None if e < C5 or w < E0 - 1 else (standing(e), DIR, nrm(V(0, 1, -.036)))
W.FOOTX = footx
def prow(o, W_, w):
    """Where the wingtips meet: a ram slides out of each last link, the collars close over both, the pin turns."""
    k = float(np.clip((w - E0 - 4.2) / .7, 0, 1)); k = float(ease(k)) * (1 - float(ease(np.clip((w - E0 - 11.84) / .22, 0, 1)))); L = lock(w); Tk = trunk(w)
    for i in (0, 1):
        F = W_[i]["F"][-1]; P = pt(F, LK * .55, 0, 0); s = F[:3, 0]; q = look(P, s, Tk[:3, 2]); g = max(k, EPS_); o.add("tubeA", q @ S(.30 * g, .30 * g, max(.42 * k, EPS_))); o.add("pist", q @ S(.12 * g, .12 * g, max(1.05 * k, EPS_))); o.add("prod", q @ S(.075 * g, .075 * g, max(1.42 * k, EPS_)))
        for m, z in enumerate((.42, .86)): o.add("cuff", q @ T(0, 0, z * k) @ Rz(2.2 * L * (1 if i else -1) + m) @ S(.30 * g))
        for m in range(3): o.add("claw", q @ T(0, 0, 1.0 * k) @ Rz(m * TAU / 3) @ Rx(-.0) @ Ry(-np.pi / 2 + mix(.85, .10, L)) @ S(.80 * g))
EPS_ = 1e-4
def me(o, e, *bl): w = E0 + e; B, W_ = W.machine(o, w, *[(E0 + b[0], b[1]) for b in bl]); prow(o, W_, w); return B, W_

# ---- what lives down there ------------------------------------------------------------------------------------------------------------------
def kelp(seed, H=24., n=44):
    """One plant: a stem that leans and comes back, long ruffled blades on both sides, each held up by its own float."""
    r = np.random.default_rng(seed); vs, is_, base = [], [], 0; y = np.linspace(0, H, 60); cx = .5 * np.sin(y * .22 + seed) * (y / H); cz = .5 * np.cos(y * .19 + 2 * seed) * (y / H)
    def strip(P, side, w, e):
        nonlocal base
        m = len(P); L, R_ = P - side * w[:, None], P + side * w[:, None]; v = np.zeros(m * 3, worlds.VTX if hasattr(worlds, "VTX") else VTX); tn = np.gradient(P, axis=0); nn = np.cross(tn, side); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; v["p"][0::3], v["p"][1::3], v["p"][2::3] = L, P + nn * w[:, None] * .22, R_; v["n"] = np.repeat(nn, 3, 0); v["n"][0::3] -= .5 * side; v["n"][2::3] += .5 * side; v["n"] /= np.linalg.norm(v["n"], axis=1, keepdims=True); v["edge"] = np.repeat(e, 3); v["uv"] = np.tile([.1, .5, .9], m) * .01 + r.random()
        q = np.array([(a, b, c, b, d, c) for j in range(m - 1) for a, b, c, d in ((3 * j, 3 * j + 1, 3 * j + 3, 3 * j + 4), (3 * j + 1, 3 * j + 2, 3 * j + 4, 3 * j + 5))]).ravel(); vs.append(v); is_.append(q + base); base += 3 * m
    S = np.stack([cx, y, cz], 1)
    for sd in (V(1, 0, 0), V(0, 0, 1)): strip(S, sd * np.ones((60, 1)), np.full(60, .045), 6 + .3 * y / H)
    for k in range(n):
        h = H * (.10 + .88 * (k + r.random() * .6) / n); a = k * 2.4 + r.normal() * .3; l = r.uniform(2.6, 5.0) * (1.15 - .45 * h / H); p0 = np.array([np.interp(h, y, cx), h, np.interp(h, y, cz)]); s = np.linspace(0, 1, 14); d = V(np.cos(a), 0, np.sin(a)); up = .35 + .5 * h / H; P = p0 + np.outer(l * s, d) * .9 + np.outer(l * (up * s - .55 * s ** 2 * (1 - .4 * h / H)), (0, 1, 0)) + np.outer(.09 * np.sin(s * 14 + a) * s, (0, 1, 0)); sv = V(-np.sin(a), .25, np.cos(a)); tw = .5 * np.sin(s * 5 + a); side = np.cos(tw)[:, None] * sv + np.sin(tw)[:, None] * V(0, 1, 0) * .7; side /= np.linalg.norm(side, axis=1, keepdims=True); w = .42 * np.sin(np.pi * np.clip(s * .94 + .05, 0, 1)) ** .7 * (1 + .10 * np.sin(s * 40)); strip(P, side, w, 6 + np.clip(.25 + .74 * h / H * (.6 + .4 * s), 0, .99))
    return np.concatenate(vs), np.concatenate(is_).astype("u4")
def fish():
    """A real body, not a needle: deep in the shoulder, a forked tail."""
    u, v = np.meshgrid(np.linspace(0, TAU, 13), np.linspace(0, 1, 18), indexing="ij"); h = .19 * np.sin(np.pi * np.clip(v * .97 + .015, 0, 1) ** .72) ** .9 + .012; b = h * .42; z = .5 - v * .92; X, Y = np.cos(u) * b, np.sin(u) * h; a = bake_grid(X, Y, z, 0 * X, 0 * X); q = Mesh([(0, 0, -.38), (0, .20, -.66), (0, .03, -.52), (0, -.20, -.66), (0, .10, .08), (0, .26, -.12), (0, .10, -.2)], [(0, 1, 2), (0, 2, 3), (4, 5, 6)]); c = bake(q); return np.concatenate([a[0], c[0]]), np.concatenate([np.asarray(a[1]).ravel(), np.asarray(c[1]).ravel() + len(a[0])]).astype("u4")
def build(): return {**{f"kelp{k}": (kelp(k), SEABED) for k in range(3)}, "fish": (fish(), PORC), **reef.build()}
def hC(x, z): return worlds.hC(np.asarray(x, float), np.asarray(z, float))
_kr = np.random.default_rng(5); _kn = 1250; _kx = _kr.uniform(-85, 85, _kn); _kz = _kr.uniform(-118, 300, _kn); _kc = worlds.noise(np.stack([_kx / 26, _kz / 34, 0 * _kx + 3], 1)); _kk = (np.abs(_kx) > 13 + 5 * np.sin(_kz / 17)) & (_kc > -.12); _kx, _kz = _kx[_kk], _kz[_kk]; _ky = hC(_kx, _kz) - .1; _ks = _kr.uniform(.55, 1.35, len(_kx)); _ka = _kr.uniform(0, TAU, len(_kx)); _kt = np.arange(len(_kx)) % 3
_cr = np.random.default_rng(15); _cn = 1500; _cx, _cz = _cr.normal(size=_cn) * 34, _cr.uniform(-118, -14, _cn); _cc = worlds.noise(np.stack([_cx / 13, _cz / 13, 0 * _cx + 6], 1)); _cq = _cc > .02; _cx, _cz, _cc = _cx[_cq], _cz[_cq], _cc[_cq]; _cs = (.8 + 2.6 * _cr.random(len(_cx)) ** 2) * (.6 + 1.6 * np.clip(_cc, 0, .5)); _cM = np.zeros((len(_cx), 4, 4)); _cM[:] = np.eye(4); _cM[:, :3, :3] = Rot.from_euler("yxz", np.stack([_cr.uniform(0, TAU, len(_cx)), _cr.normal(size=len(_cx)) * .1, _cr.normal(size=len(_cx)) * .1], 1)).as_matrix() * _cs[:, None, None]; _cM[:, :3, 3] = np.stack([_cx, hC(_cx, _cz) - .05, _cz], 1); _ck = np.arange(len(_cx)) % 8
_rn = 460; _rx, _rz = _cr.normal(size=_rn) * 42, _cr.uniform(-122, -10, _rn); _rs = .4 + 4.2 * _cr.random(_rn) ** 4; _rM = np.zeros((_rn, 4, 4)); _rM[:] = np.eye(4); _rM[:, :3, :3] = Rot.random(_rn, 3).as_matrix() * _rs[:, None, None] * [1, .75, 1]; _rM[:, :3, 3] = np.stack([_rx, hC(_rx, _rz) + _rs * .15, _rz], 1)
def forest(o, e, near=None):
    """Kelp bends with the swell, and all of it bows away from what goes past."""
    sw = .16 * np.sin(e * .9 + _kz * .05 + _kx * .03) + .06 * np.sin(e * 1.9 + _kx * .2); lx, lz = .5 * sw, sw
    if near is not None:
        for q, dt in near: d = np.stack([_kx - q[0], _kz - q[2]], 1); r = np.linalg.norm(d, axis=1) + .1; g = .55 * np.exp(-(r / 17) ** 2) * np.exp(-dt * 2.2) * min(dt * 9, 1); lx = lx + g * d[:, 0] / r; lz = lz + g * .5
    c, s = np.cos(_ka) * _ks, np.sin(_ka) * _ks; M = np.zeros((len(_kx), 4, 4)); M[:, 3, 3] = 1; M[:, 0, 0] = c; M[:, 0, 2] = s; M[:, 2, 0] = -s; M[:, 2, 2] = c; M[:, 1, 1] = _ks; M[:, 0, 1] = lx * _ks; M[:, 2, 1] = lz * _ks; M[:, :3, 3] = np.stack([_kx, _ky, _kz], 1)
    for k in range(3): o.many(f"kelp{k}", M[_kt == k], mat=SEABED)
    z = float(path(e)[2]); garden().draw(o, e, z - 75, z + 190)
    for k, c in enumerate(garden().hub):      # small reef fish hang over every tower
        if z - 60 < c[2] < z + 110: shoal(o, e + k, c, 26, (2.6, 1.1, 2.6), 40 + k, .34 + .1 * (k % 3), None, ((1.0, .34, .06), (.10, .30, 1.0), (1.0, .74, .05), (.75, .16, .62))[k % 4])
_GD = []
def garden():
    if not _GD:
        es = np.arange(.3, 11.5, .03); p = np.array([path(a, False) for a in es]); W_ = [p]
        for a, b, off in ((0, 2.3, ((8.5, 0, 10), (7.5, -3, 9))), (2.2, 5.8, ((7.6, 4.6, 10.2), (6.6, 8, 11.8), (3.2, 9.6, 12.2), (-2.8, 9.4, 11.2))), (5.7, 7.5, ((3, 3, 8), (0, 3, 10))), (7.4, 8.8, ((7.6, 2.6, -7), (6.2, 4.6, -10))), (8.7, 11.4, ((6, 7.6, 2), (-3.6, 5.6, -8.6), (-4.4, 1.6, -11), (6.4, 2.6, -4)))): W_ += [p[(es >= a) & (es <= b)] + q for q in off]
        W_.append(np.array([(8.5, -17, -63), (9.4, -23.5, -62), (8.6, -29.6, -62.2), (7.2, -31.8, -62.6)])); _GD.append(reef.Reef(np.concatenate(W_), hC))
    return _GD[0]
def shoal(o, e, c, n, R, seed, size=.8, near=None, hue=(1.0, .80, .46), vel=(0, 0, 0)):
    """A turning school. It splits around whatever comes through."""
    r = np.random.default_rng(seed); q = r.normal(size=(n, 3)) * R; ph = r.random(n) * TAU; a = .5 * e + q[:, 1] * .06; ca, sa = np.cos(a), np.sin(a); P = np.stack([q[:, 0] * ca - q[:, 2] * sa, q[:, 1] + .8 * np.sin(e * 1.3 + q[:, 0] * .2), q[:, 0] * sa + q[:, 2] * ca], 1) + np.asarray(c, float) + np.asarray(vel, float) * e; f = np.stack([-sa * q[:, 0] - ca * q[:, 2], .6 * np.cos(e * 1.3 + ph), ca * q[:, 0] - sa * q[:, 2]], 1); f = FL.nrm3(f)
    if near is not None: d = P - np.asarray(near); l = np.linalg.norm(d, axis=1, keepdims=True); g = np.exp(-(l / 13) ** 2); P = P + d / l * 12 * g; f = FL.nrm3(f + d / l * 3 * g)
    u = FL.nrm3(np.cross((0, 1., 0), f)); f = FL.nrm3(f + u * (np.sin(e * 15 + ph)[:, None] * .20)); u = FL.nrm3(np.cross((0, 1., 0), f)); v = np.cross(f, u); s = (size * (.6 + .8 * r.random(n)))[:, None]; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, :3, 0] = u * s; M[:, :3, 1] = v * s; M[:, :3, 2] = f * s; M[:, :3, 3] = P; o.many("fish", M, mat=PORC, tint=hue)
def wreck(o):
    """The same dead machines, further down."""
    for x, z, r, yw, ln, sp, up, n in ((-30, -34, 15, .5, .34, .3, .42, "g60"), (27, -8, 11, -.6, -.5, .7, .36, "g40"), (24, 40, 19, .9, .22, .4, .40, "g60"), (-38, 118, 24, -.5, .16, .2, .42, "g60"), (36, 168, 20, .7, .30, .9, .35, "g40"), (-7, -101, 9, .2, 1.25, .2, .10, "g40"), (12, 20, 5, .4, 1.3, .2, .12, "g24")): o.add(n, T(x, float(hC(x, z)) + up * r, z) @ Ry(yw) @ Rx(ln) @ Rz(sp) @ S(r, r, r), mat=RUST, ds=r, tint=(.62, .66, .56))
SUNW = (.30, .80, .42)
def deep_(e, up=0., **g):
    """Clear water: turquoise under the roof, blue where it goes on, and the sun coming down in bars."""
    return dict(sky=sky(SUNW, (25, 20.5, 15.5), zenith=(.22, .40, .60), horizon=(.50, .60, .66), haze=.01, ground=(.01, .05, .07), sunSize=.02), frame=dict(fogCol=[.10, .50, .94], fogD=.0040, fogAmb=[.0008, .014, .046], fogH=1e6, fogG=.68, fogMax=300., underwater=1., waterY=0., waterAbs=[.0056, .0040, .0030], caustic=1., deep=[.003, .042, .092], bounces=5, tileA=60., tileB=17., marchN=20., spare=[2., 0.]), grade=dict(dict(exposure=1.8, contrast=1.52, sat=1.38, gain=[1.07, .99, .99], lift=[.0, .002, .006], vig=.5), **g))
class Null:
    def __init__(s): s.lights = []
    def add(s, *a, **k): pass
    def many(s, *a, **k): pass
    def light(s, *a, **k): pass
_SK = {}
def skel(e):
    """Where every link of both wings, and both jets, are at a moment (kept, on a grid of 1/40 s)."""
    k = int(round(e * 40))
    if k not in _SK: w = E0 + k / 40; n = Null(); W_ = [W.wing(n, W.body(w)[0], i, w) for i in (0, 1)]; _SK[k] = (np.array([[F[:3, 3] for F in q["F"]] for q in W_]), np.array([q["hub"] for q in W_]), -W.trunk(w)[:3, 1], W.trunk(w)[:3, 3])
    return _SK[k]
def bub(o, e, n, seed, src, life, rate, size, rise=5., spread=1.2, vel=0., tmin=-1., tmax=99., drag=2.2, pw=3., eye=None):
    """Air. src: 'wing' tears off the links, 'jet' is blown out of the turbines, 'body' leaks from the seams."""
    r = np.random.default_rng(seed); ph = r.random(n) * life; b = np.floor((e - ph) / life) * life + ph; a = e - b; ks = np.clip(b, -.4, 20.); u = np.unique(np.round(ks * 40).astype(int)); P = np.zeros((n, 3)); D = np.zeros((n, 3)); jj, ii = r.integers(1, N, n), r.integers(0, 2, n)
    kk = np.round(ks * 40).astype(int)
    for q in u: m = kk == q; F, H_, ax, tr = skel(q / 40); P[m] = F[ii[m], jj[m]] if src == "wing" else H_[ii[m]] + ax * .9 if src == "jet" else tr; D[m] = ax
    d = r.normal(size=(n, 3)); kdr = ((1 - np.exp(-drag * a)) / drag)[:, None]; g = np.clip((b - tmin) * 8, 0, 1) * (b < tmax) * (r.random(n) < (rate(b) if callable(rate) else rate)); p = P + D * vel * kdr * r.uniform(.4, 1.1, (n, 1)) + d * spread * (.12 + kdr) ; p[:, 1] += rise * np.maximum(a - .1, 0) * (.7 + .6 * r.random(n)); p += np.stack([np.sin(a * 9 + ph * 40), 0 * a, np.cos(a * 8 + ph * 31)], 1) * .12 * np.minimum(a, 1)[:, None]; s = size * (r.random(n) ** pw * 2.2 + .22) * np.clip(a * 10, 0, 1) * np.clip((life - a) * 4, 0, 1) * g; s = np.where(p[:, 1] > -.7, 0, s) * (1. if eye is None else np.clip((np.linalg.norm(p - eye, axis=1) - 2.2) / 4., 0, 1)) + 1e-5; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, 0, 0] = s * 1.15; M[:, 1, 1] = s * .85; M[:, 2, 2] = s; M[:, :3, 3] = p; o.many("bub", M)
_G = ocean_grid_ = worlds.ocean_grid(700., 2.4)
def roof(e, x, z, extra=None): f = _oc.fields(60 + e); return dict(water=f, dyn=dict(ocean=worlds.ocean_mesh(_oc, f, _G[0] + x, _G[1] + z, 0., extra)))
def look_(e, a, fov, foc, ap, t, shake=.003, fr=2., up=None): return FL.cam_(e, a, fov, foc, ap, t, shake, fr, up)
def motes(o, c, e, n=900, R=26): A2.snowfield(o, c, e, n, R, 5, .014)

# ---- the shots ----------------------------------------------------------------------------------------------------------------------------------
@shot("under", 0., C1, "reef")
def h1(o, t, T_):
    """From below: the roof breaks, and it comes through in a sleeve of its own air. The jets choke. Nothing holds it."""
    e = t; B, W_ = me(o, e, (1.75, .9)); p = path(e); forest(o, e); wreck(o); motes(o, p, e); shoal(o, e, (-17, -20, -52), 260, (6, 2.6, 6), 3, .8)
    bub(o, e, 5200, 1, "wing", 1.5, lambda b: np.clip(1.25 - b * .62, .06, 1), .125, 5.5, 1.5, 0., .05); bub(o, e, 2600, 2, "jet", 1.4, lambda b: np.clip(1.2 - b * .7, .1, 1), .17, 5.5, 1.3, 6., .1); bub(o, e, 1400, 3, "body", 1.6, lambda b: np.clip(1.1 - b * .5, .1, 1), .20, 5., 1.6, 0., .05)
    def ex(X, Z): r = np.hypot(X, Z + 81); a = max(e - .14, 0); return (2.4 * np.exp(-((r - 2 - a * 9) / 1.8) ** 2) * np.exp(-a * 1.2) - 4.5 * np.exp(-(r / 3.4) ** 2) * np.exp(-a * 2.6) * (a > 0), np.zeros_like(X), np.zeros_like(X), 1.)
    c = path3(t, [(0, (8.5, -17., -63.)), (.7, (9.4, -23.5, -62.0)), (1.5, (8.6, -29.6, -62.2)), (2.2, (7.2, -31.8, -62.6))]); a = path3(t, [(0, (0, -2.0, -81)), (.45, p * [1, 0, 1] + V(0, -11, 0)), (1.1, (0.7, -24.2, -76.5)), (2.2, (.7, -30.2, -73.4))]); w = deep_(e, exposure=key(t, (0, 1.55), (2.2, 1.9)))
    return dict(**roof(e, 0, -80, ex), cam=look_(c, a, key(t, (0, 62), (2.2, 52)), B[:3, 3], .0, e, .006), puffs=puffs([((0, -3 - 9 * min(t, 1.2), -80), 3.2 + 2 * t, (.9, 1.0, 1.05), .16 * float(np.exp(-t * 1.4)), 1.)]), **w)
@shot("two wings, one bow", C1, C2, "reef")
def h2(o, t, T_):
    """Wings are no use here. It looks at one, then the other. Then link after link they come round in front of it, and meet."""
    e = C1 + t; B, W_ = me(o, e, (3.55, .85)); p = path(e); Tk = trunk(E0 + e); forest(o, e); wreck(o); motes(o, p, e); shoal(o, e, (-26, -26, -44), 300, (7, 3, 6), 4, .8); bub(o, e, 1500, 1, "wing", 1.5, .30, .055, 4.6, .6); bub(o, e, 420, 3, "body", 1.6, .35, .08, 4.6, .5)
    c = p + path3(t, [(0, (7.6, 4.6, 10.2)), (1.1, (6.6, 8.0, 11.8)), (2.2, (3.2, 9.6, 12.2)), (3.5, (-2.8, 9.4, 11.2))]); a = p + path3(t, [(0, (.0, -.1, .6)), (1.2, (0, -.3, 1.8)), (3.5, (0, -.6, 2.4))])
    return dict(**roof(e, 0, -70), cam=look_(c, a, key(t, (0, 56), (1.1, 62), (2.3, 56), (3.5, 48)), pt(B, 0, 0, .7), .012, e, .004), puffs=puffs(NOP), **deep_(e, exposure=1.9))
@shot("it holds", C2, C3, "reef")
def h3(o, t, T_):
    """Close: the collars slide over, the claws shut, and the last planks fall into place behind them."""
    e = C2 + t; B, W_ = me(o, e, (6.9, .8)); p = path(e); Tk = trunk(E0 + e); forest(o, e); wreck(o); motes(o, p, e, 700, 14); bub(o, e, 1100, 1, "wing", 1.5, .35, .035, 3.6, .35); bow = pt(Tk, 0, 5.3, .55); k = np.exp(-max(e - 6.28, 0) * 9) * (e > 6.28)
    c = path3(t, [(0, pt(Tk, 3.6, 7.6, -1.1)), (.9, pt(Tk, 2.1, 8.5, -1.5)), (1.7, pt(Tk, .5, 9.6, -2.0))]); a = path3(t, [(0, pt(Tk, .5, 4.4, .75)), (.9, pt(Tk, .1, 4.5, .4)), (1.7, pt(Tk, 0, 2.4, 0))])
    return dict(**roof(e, 0, -65), cam=look_(c, a, key(t, (0, 40), (1.7, 44)), mix(bow, B[:3, 3], key(t, (.85, 0), (1.35, 1))), .035, e, .003 + .010 * k, 4.), puffs=puffs(NOP), **deep_(e, exposure=1.9))
@shot("light it", C3, C4, "reef")
def h4(o, t, T_):
    """Behind it, low. The jets cough air, once, twice. Then the water behind it turns to light."""
    e = C3 + t; B, W_ = me(o, e, (7.72, .5)); p = path(e); c = path(e) + path3(t, [(0, (7.4, 2.4, -6.6)), (.6, (7.8, 3.0, -7.4)), (1.3, (6.2, 4.6, -10.0))]); forest(o, e); wreck(o); motes(o, p, e, 900, 18); g = lambda b: np.interp(b, [7.45, 7.5, 7.62, 7.72, 7.82, 7.95, 8.1, 8.4], [0, .5, .12, .7, .2, .4, .9, 1.]); bub(o, e, 8000, 5, "jet", 1.1, g, .070, 3.2, 1.5, 26., 7.45, pw=4., eye=c); k = key(t, (.62, 0), (1.05, 1))
    H_ = skel(e)[1]; ax = skel(e)[2]; L = [(H_[i] + ax * (1.6 + 2.6 * m), 1.0 + .9 * m, (1.0, .92, .80), .30 * k / (1 + .5 * m), 1.) for i in (0, 1) for m in range(5)]
    a = p + path3(t, [(0, (.4, -.2, -1.5)), (1.3, (0, .2, 3.0))]); return dict(**roof(e, 0, -60), cam=look_(c, a, key(t, (0, 50), (1.3, 62)), B[:3, 3], .006, e, .003 + .009 * k, 7.), puffs=puffs(L if k > .01 else NOP), **deep_(e, exposure=mix(1.9, 1.7, k)))
_CP = {}
def tail(e):
    if "c" not in _CP: fs = np.arange(7.5, 12., .004); _CP["c"] = CubicSpline(fs, gaussian_filter1d(np.array([path(a, False) for a in fs]), 11, axis=0))
    return _CP["c"](e)
@shot("boost", C4, C5, "reef")
def h5(o, t, T_):
    """Everything it has. Through the forest, through the ribs of something that did not adapt, toward the light."""
    e = C4 + t; B, W_ = me(o, e); p = path(e); near = [(path(max(e - d, 8.)), d) for d in (.0, .12, .28, .5, .8)]; forest(o, e, near); wreck(o); motes(o, p, e, 2200, 30); bub(o, e, 11000, 5, "jet", .75, 1., .085, 2.0, 2.2, 34., 7.5, pw=4.); bub(o, e, 4200, 1, "wing", .5, .85, .045, 1.5, .8, 6., 8.4, eye=tail(e))
    for c_, sd in (((9, -33, 62), 6), ((-10, -40, 128), 7), ((8, -34, 188), 8)): shoal(o, e, c_, 260, (6.5, 3.2, 6), sd, .85, p)
    c = tail(e - .012) + path3(t, [(0, (6.0, 7.6, 2.0)), (.45, (2.6, 9.6, -2.6)), (.85, (-3.6, 5.6, -8.6)), (1.3, (-4.4, 1.6, -11.0)), (1.75, (3.0, 1.2, -10.2)), (2.15, (6.4, 2.6, -4.0)), (2.6, (3.6, -3.6, -7.0))]); a = p + V(0, 0, 1.) * key(t, (0, 1.5), (.9, 6.), (1.7, 7.), (2.2, 1.), (2.6, 2.)); bk = at(BANK, E0 + e - .08); H_ = skel(e)[1]; L = []
    for m in range(18): b = e - .022 * m - (e % .022); L.append((path(b) - V(0, .6, 3.0), 1.5 + 9. * (e - b), (.95, 1.0, 1.02), .085 * np.exp(-3.4 * (e - b)), 1.5))
    k = key(t, (2.05, 0), (2.6, 1, "in")); return dict(**roof(e, 0, p[2] + 60), cam=look_(c, a, key(t, (0, 60), (.7, 80), (1.7, 80), (2.2, 66), (2.6, 78)), B[:3, 3], .0, e, .004, 9., nrm(V(-np.sin(.45 * bk), 1, 0))), puffs=puffs(L), **deep_(e, exposure=mix(1.75, 2.3, k)))

# ---- and out -----------------------------------------------------------------------------------------------------------------------------------------
XO = np.array([XB - 33, SEA, CB + 102.6])
def ring(e):
    a = e - UP_
    def ex(X, Z):
        dx, dz = X - XO[0], Z - XO[2]; r = np.hypot(dx, dz); an = np.arctan2(dz, dx); n = worlds.noise(np.stack([np.cos(an) * 2.6, np.sin(an) * 2.6, 0 * r + 2.], -1)); n2 = worlds.noise(np.stack([X * .5, Z * .5, 0 * r + 7.], -1))
        if a <= 0: q = np.clip((a + .25) / .25, 0, 1); return 2.0 * q ** 2 * np.exp(-(r / 5.) ** 2) * (1 + .2 * n2), .8 * q * np.exp(-(r / 4.5) ** 2), .6 * q * np.exp(-(r / 5.) ** 2)      # the sea lifts before it opens
        R1 = 2.4 + 17 * (1 - np.exp(-1.5 * a)); fi = worlds.noise(np.stack([np.cos(an) * 9, np.sin(an) * 9, a * .8 + 0 * r], -1)); h = 1.0 * np.exp(-((r - R1) / (1.5 + 2.2 * a)) ** 2) * (1 + .5 * n + .25 * n2) * np.exp(-1.1 * a) - 3.0 * (1 - np.exp(-6 * a)) * np.exp(-1.3 * a) * np.exp(-(r / (R1 * .8)) ** 4); fo = np.exp(-((r - R1) / (1.6 + 2.6 * a)) ** 2) + .8 * (r < R1) * np.exp(-.35 * a); return h, fo * (1 + .3 * n2), np.clip(h / 6, 0, 1)
    return ex
def burst(o, e):
    """The water it brings up with it, and the crown it leaves standing."""
    v0_ = (path(UP_ + .02) - path(UP_ - .02)) / .04
    for n, sd, vo0, vo1, vu0, vu1, r0, k, sz, sp, life in ((30000, 1, 1, 9, 8, 36, 2.6, .35, .034, .16, 2.4), (22000, 2, 4, 17, 5, 26, 3.2, .15, .030, .22, 2.2), (20000, 3, .2, 3.5, 16, 52, 2.0, .66, .031, .34, 2.4), (2600, 4, 1, 12, 8, 38, 2.2, .4, .055, .22, 2.4)):
        r = np.random.default_rng(700 + sd); an = r.uniform(0, TAU, n); j = 1 + .55 * np.sin(an * 7 + sd) * np.sin(an * 3 + 2.); vo = r.uniform(vo0, vo1, n) * j; vu = r.uniform(vu0, vu1, n) * (.55 + .45 * j); b = UP_ - .03 + r.random(n) * sp; q = XO + V(0, 1.4, 0) + np.stack([np.cos(an) * r0, 0 * an, np.sin(an) * r0], 1) * r.random(n)[:, None] ** .5; v = np.stack([np.cos(an) * vo, vu, np.sin(an) * vo], 1) + k * v0_ * [1, 0, 1]; FL.flecks(o, "drop", b, e - b, q, v, 22., sz, life, r, drag=.4, stretch=.05, tint=(1.05, 1.18, 1.30))
def drip(o, e, n=9000, seed=9, life=1.5, k=1.):
    """Water running off everything it has."""
    r = np.random.default_rng(seed); ph = r.random(n) * life; b = np.floor((e - ph) / life) * life + ph; kk = np.round(np.clip(b, UP_ - .1, 20) * 40).astype(int); P = np.zeros((n, 3)); v = np.zeros((n, 3)); ii, jj = r.integers(0, 2, n), r.integers(0, N, n); bd = r.random(n) < .3; d = r.normal(size=(n, 3))
    for q in np.unique(kk): m = kk == q; F, H_, ax, tr = skel(q / 40); F1, _, _, t1 = skel(q / 40 - .05); P[m] = np.where(bd[m, None], tr, F[ii[m], jj[m]]); v[m] = np.where(bd[m, None], tr - t1, F[ii[m], jj[m]] - F1[ii[m], jj[m]]) / .05
    P = P + d * np.where(bd, .7, .30)[:, None]; g = (b > UP_) * (r.random(n) < k * np.exp(-np.maximum(b - UP_, 0) / 1.15)); gy = np.where(P[:, 2] > CB, SEA + 1.4, Hfar(P[:, 0], P[:, 2]) + .02); a = np.where(g > 0, e - b, -1); y = P[:, 1] + v[:, 1] * a * .55 - 9 * a * a; a = np.where(y < gy, -1, a); FL.flecks(o, "drop", b, a, P, v * [.62, .5, .62] + d * .7, 18., .026, life, r, drag=.5, stretch=.05, tint=(1.05, 1.15, 1.25))
def haze(e):
    a = e - UP_; L = []; w = (.90, .95, .98)
    if a > -.05:
        a = max(a, 0)
        for m in range(16): an = m * TAU / 16; rr = 2 + 13 * (1 - np.exp(-1.6 * a)); L.append((XO + V(np.cos(an) * rr, 1.5 + 3.4 * a, np.sin(an) * rr - 6 * a), 1.6 + 4.4 * (1 - np.exp(-1.6 * a)), w, .62 * min(a * 12 + .1, 1) * np.exp(-.9 * a), 1.2))
        for m in range(12): s = m / 11.; q = path(UP_ + min(a, .55) * s); L.append((q - V(0, 3.0 * a, 0) + V(np.sin(m * 2.1), 0, np.cos(m * 2.6)) * .8, 1.3 + 2.8 * (1 - np.exp(-2. * a)), w, .60 * min(a * 12, 1) * np.exp(-1.5 * a), .9))
    return L
def dusk(e, **g):
    w = FL.air(140. + e, **g); return w
@shot("out", C5, C6, "flyland")
def h6(o, t, T_):
    """The sea swells, and opens. It comes out of it like something thrown, sheds the water, breaks the bow, and has wings again."""
    e = C5 + t; B, W_ = me(o, e, (12.55, .7)); p = path(e); burst(o, e); drip(o, e); FL.flock(o, e, (XO[0] - 30, SEA + 24, CB + 150), 26, (30, 6, 22), (3, .5, -4), 18, .9)
    c = V(XO[0] - 6., SEA, CB) + path3(t, [(0, (-13., 2.9, 79.)), (.5, (-14., 3.2, 77.)), (1.1, (-17., 6., 68.)), (1.8, (-20., 11., 52.))]); a = mix(p + V(0, -1.5, 0), XO + V(0, 6., 0), key(t, (0, .85), (.35, .35), (.8, .0))); k = np.exp(-max(e - UP_, 0) * 3.) * (e > UP_ - .02); w = dusk(e)
    return FL.out(dict(cam=look_(c, a, key(t, (0, 50), (.5, 56), (.95, 40), (1.8, 30)), B[:3, 3] if e > UP_ else XO, .0, e, .0025 + .014 * k, 7.), water=_oc.fields(230. + e), puffs=puffs(haze(e) or NOP), **w), **({} if worlds.LITE[0] else dict(swell=FL.swell(230. + e, XO[0], CB + 82, ring(e)))))
def sandblow(o, e):
    """The jets reach the beach before the feet do."""
    r = np.random.default_rng(55); n = 15000; life = 1.1; ph = r.random(n) * life; b = np.floor((e - ph) / life) * life + ph; a = e - b; P = np.array([path(min(q, TD), True) for q in np.linspace(13., TD, 24)]); q = np.stack([np.interp(b, np.linspace(13., TD, 24), P[:, i]) for i in range(3)], 1); q[:, 2] -= np.where(b > TD, SKID(b) + 5., 3.); gy = Hfar(q[:, 0], q[:, 2]); on = np.clip(1.5 - (q[:, 1] - gy) / 14., 0, 1) * np.interp(b, [13.2, 13.7, 14.2, 14.5], [0, 1, 1, 0]); a = np.where(r.random(n) < on, a, -1); sd = np.where(r.random(n) < .5, -2.6, 2.6); an = r.uniform(0, TAU, n); vo = r.uniform(3, 17, n); FL.flecks(o, "peb", b, a, np.stack([q[:, 0] + sd, gy + .05, q[:, 2]], 1), np.stack([np.cos(an) * vo, r.uniform(1, 9, n) * r.random(n), np.sin(an) * vo], 1), 11., .030, life, r, drag=.8, stretch=.02, tint=(.80, .62, .44))
    n = 5200; r = np.random.default_rng(56); f = r.integers(0, 2, n); b = TD + .02 + r.random(n) ** 1.5 * .75; z = CB - 13.5 - SKID(b); x = XB + DIR[0] * SKID(b) + np.where(f, 1.9, -1.9) + r.normal(size=n) * .25; k = np.exp(-(b - TD) * 3.4); v = np.stack([r.normal(size=n) * 2.6, r.uniform(1.5, 7.5, n) * (.35 + k), -r.uniform(3, 15, n) * (.2 + k)], 1); FL.flecks(o, "peb", b, e - b, np.stack([x, Hfar(x, z) + .04, z], 1), v, 9.8, .040, 1.5, r, drag=.4, stretch=.02, tint=(.62, .48, .35))
def sandmist(e):
    L = []; k = np.interp(e, [13.2, 13.8, 14.2, 15.4], [0, 1, 1, 0]); p = path(min(e, TD)); z = p[2] - 3 if e < TD else CB - 13.5 - float(SKID(e)); g = float(Hfar(XB, z)[()])
    for m in range(16): an = m * TAU / 16 + .2; q = ((e * 1.5 + m * .37) % 1.); rr = 2.5 + 11 * q; L.append((V(XB + np.cos(an) * rr, g + .5 + 1.6 * q, z + np.sin(an) * rr), 1.2 + 3. * q, (1.10, .84, .60), .20 * k * (1 - q) * min(q * 8, 1), 1.4))
    return L
@shot("land", C6, C7, "flyland")
def h7(o, t, T_):
    """Wings wide, jets down, feet out. It takes the beach on both heels, slides, folds, and stands there dripping."""
    e = C6 + t; B, W_ = me(o, e, (14.62, .6), (16.05, .9)); p = B[:3, 3]; drip(o, e, 7000); sandblow(o, e); zf = CB - 18.; g = float(Hfar(XB, zf)[()])
    c = V(XB, g, zf) + path3(t, [(0, (-15.5, 1.7, -9.5)), (.9, (-15.6, 1.8, -10.5)), (1.7, (-15., 2.8, -11.)), (2.8, (-12.4, 4.6, -12.5)), (3.9, (-8.6, 6.4, -13.6))]); a = p + V(0, key(t, (0, -.8), (1.05, -2.2), (2.2, -2.4), (3.9, -.9)), 0)
    return FL.out(dict(cam=look_(FL.floor_(c, 1.), a, key(t, (0, 52), (1.05, 60), (2., 58), (3.9, 44)), pt(B, 0, 0, .7), key(t, (1.4, .0), (3., .02)), e, .0025 + .012 * np.exp(-max(e - TD, 0) * 5) * (e > TD), 7.), water=_oc.fields(230. + e), puffs=puffs(sandmist(e)), **dusk(e)), **({} if worlds.LITE[0] else dict(swell=FL.swell(230. + e, XO[0], CB + 82, ring(e)))))
def clear_lane(v, i):
    """The first ribs of the skeleton are too narrow for it: they have long since fallen. What stands is taken or left whole."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    P = np.round(v["p"].astype(float), 3); _, w = np.unique(P, axis=0, return_inverse=True); w = np.ravel(w); t = np.asarray(i).reshape(-1, 3); q = w[t]; n = w.max() + 1; _, lab = connected_components(coo_matrix((np.ones(len(q) * 2), (np.concatenate([q[:, 0], q[:, 1]]), np.concatenate([q[:, 1], q[:, 2]]))), (n, n)), directed=False); L = lab[w]; F = lane(); k = np.ones(L.max() + 1, bool); near = F.query(v["p"][:, :3].astype(float), distance_upper_bound=9.5)[0] < 9.5; k[np.unique(L[near])] = False
    return v, t[k[L[t[:, 0]]]].ravel()
def lane():
    from scipy.spatial import cKDTree; return cKDTree(np.array([path(e, False) for e in np.arange(8., 11.6, .004)]))
