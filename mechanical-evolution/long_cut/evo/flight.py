"""The flight. Flat out over the desert, through a dead wheel, off the edge of the land, up, a long look down, and in."""
from .direct import *
from . import act1 as A, act2 as A2, storm as S_, worlds, rover as R, drive as D, wings as W
from .drive import NOP, _oc
from . import shore as SH_
from .shore import H as Hfar, SEA, ZS, WX, WZ, WR, WY, coastline
from .mesh import *
from .parts import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
V = A.V; F0 = 20.                    # the wings' clock at the first frame of the flight: everything has long clicked into place
_k = W._k; at = W.at
def ch(ks, f=2., d=.55): return W.ch([(a + F0, v) for a, v in ks], f, d)
roam = W.roam
T1, T2, T3, T4, T5 = 2.4, 4.2, 6.6, 9.0, 10.55      # cuts
HIT = 10.95

# ---- where it is ------------------------------------------------------------------------------------------------------------------
_P = {}
def wheel(): return T(WX, WY, WZ) @ Ry(.3) @ Rx(-.12) @ Rz(.2)
FC = 3.45; GAP = (.325, 108.)                                    # when it goes through, and where: the middle of the opening between two spokes (radius, angle in the wheel's own units)
def gap(): M = wheel(); a = np.radians(GAP[1]); return pt(M, GAP[0] * WR * np.cos(a), GAP[0] * WR * np.sin(a), 0), M[:3, 2]
def _low():
    """Low over the dunes, riding the crests, then up and straight through the wheel, and down to the beach."""
    c, n = gap(); f = np.linspace(-.6, 5., 1000); d = 82 * (f - FC); x, z = c[0] + n[0] * d, c[2] + n[2] * d; x = x + 9 * np.sin((f - FC) * 1.7) * np.clip((abs(f - FC) - .35) / 1.2, 0, 1); h = np.max([Hfar(x + q, z) for q in np.linspace(-13, 13, 9)], 0); y = gaussian_filter1d(maximum_filter1d(h, 22), 15) + 6.9
    k = np.clip(1 - np.maximum(FC - .16 - f, 0) / 1.0, 0, 1) * np.clip(1 - np.maximum(f - FC - .16, 0) / 1.1, 0, 1); k = k * k * (3 - 2 * k); return CubicSpline(f, np.stack([x, mix(y, c[1] + n[1] * d, k), z], 1))
def _sea():
    K = [(3.9, -3.5, -63.0, 2529), (4.2, -2, -64.6, 2562), (4.7, 1, -66.4, 2617), (5.2, 4, -67.5, 2671), (5.7, 5, -67.6, 2724), (6.15, 4, -62, 2768), (6.6, 1.5, -34, 2803), (7.1, 0, 14, 2829), (7.6, 0, 52, 2845), (8.1, 0, 70, 2855), (8.5, 0, 74.5, 2861), (8.9, 0, 71.5, 2867), (9.4, 0, 56, 2875), (9.9, 0, 27, 2883), (10.4, 0, -13, 2890), (10.95, 0, -73, 2897), (11.6, 0, -150, 2903), (13., 0, -300, 2910)]
    K = np.array(K, float); return CubicSpline(K[:, 0], K[:, 1:])
def path(f, seg=None):
    s = (0 if f < T2 else 2) if seg is None else (0 if seg == 1 else seg)
    if s not in _P: _P[s] = _low() if s == 0 else _sea()
    return np.array(_P[s](f))
def seg(f): return 0 if f < T1 else 1 if f < T2 else 2

# ---- how it holds itself ------------------------------------------------------------------------------------------------------------
LEAN = ch([(-1, 1.16), (1.0, 1.20), (2.3, 1.42), (3.3, 1.10), (4.1, 1.18), (5.0, 1.24), (5.75, .62), (6.4, .16), (7.4, .20), (8.45, .55), (8.75, 1.5), (9.05, 2.35), (9.6, 2.80), (10.3, 2.95)], .95, .72) + .015 * roam(31, .6, 1.5)
BANK = ch([(-1, .12), (.5, -.30), (1.35, .34), (2.0, -.10), (2.45, -.34), (2.86, .52), (3.62, -.42), (4.05, .10), (4.7, -.26), (5.3, .24), (6.0, .04), (7.0, -.05), (7.9, .06), (8.6, 0)], 1.25, .72) + .02 * roam(32, .5, 1.2)
YAW = ch([(-1, .0), (4.2, 0.), (6.6, .10), (7.5, -.10), (8.4, .12), (9.2, .05)], .7, .7)
_ow = {n: getattr(W, n) for n in ("DIH", "SWP", "TW", "GLOW", "eX", "eY", "eI", "eU", "eD", "eB", "eT", "eN", "eR")}; _oW = W.eW
_new = dict(
    DIH=ch([(-1, -.34), (.35, -.10), (.75, -.50), (1.25, -.12), (1.65, -.50), (2.3, -.70), (3.4, -.30), (3.9, -.62), (4.4, -.20), (4.85, -.52), (5.3, -.22), (5.75, .42), (6.1, -.55), (6.5, .52), (6.9, -.45), (7.35, .46), (7.85, -.10), (8.3, .72), (8.7, -.30), (9.0, -.92), (9.6, -1.10)], 1.5, .62) + .02 * roam(33, .7, 1.7),
    SWP=ch([(-1, -.5), (5.7, -.1), (7.4, .25), (8.6, -.3), (9.2, -.7)], 1.2, .65),
    TW=ch([(-1, 2.3), (.4, 2.0), (.8, 2.5), (1.3, 2.0), (1.8, 2.5), (5.5, 2.3), (5.8, .6), (6.15, 1.3), (6.5, .1), (6.95, 1.0), (7.4, -.3), (7.9, .3), (8.4, -.2), (8.8, 1.8), (9.2, 2.6)], 1.6, .6),
    GLOW=ch([(-1, 1.2), (2.3, 1.4), (3.4, 1.1), (4.3, 1.25), (5.75, 1.6), (6.9, 1.0), (7.5, .55), (8.4, .42), (8.75, 1.0), (9.0, 1.6)], 2.2, .6) + .03 * roam(34, 2.1, 5.),
    eX=ch([(-1, .1), (.5, -.45), (.95, -.1), (1.5, .35), (2.2, .1), (4.4, -.3), (5.0, .3), (6.4, 0), (7.25, -.35), (7.75, .30), (8.2, .05), (8.6, 0)], 5., .78) + .02 * roam(35, .7, 1.9),
    eY=ch([(-1, .35), (.5, .1), (1.0, .45), (2.0, .3), (5.5, .2), (6.0, .6), (6.75, .35), (7.0, -.35), (7.4, -.75), (8.1, -.62), (8.6, -.2), (9.0, .3)], 5., .78) + .02 * roam(36, .8, 1.7),
    eI=ch([(-1, 1.0), (.5, 1.12), (1.5, .95), (2.2, .82), (5.0, 1.15), (6.9, 1.0), (7.15, 1.34), (7.9, 1.20), (8.35, .74), (9.0, .62)], 3.2, .55) + .012 * roam(37, .9, 2.1),
    eU=ch([(-1, .20), (.6, .06), (1.6, .16), (2.3, .30), (5.0, .04), (6.9, .10), (7.15, -.02), (8.0, .06), (8.35, .38), (9.0, .42)], 3.4, .62), eD=ch([(-1, .16), (.6, .06), (1.6, .14), (2.3, .22), (5.0, .03), (7.15, 0.), (8.0, .04), (8.35, .28), (9.0, .30)], 3.4, .62),
    eB=ch([(-1, .05), (.6, .22), (1.5, .08), (4.8, .30), (6.6, .15), (7.1, .60), (8.0, .45), (8.4, .06), (9.0, .0)], 2.4, .45),
    eT=ch([(-1, 0), (.5, -.12), (1.2, .10), (2.2, 0), (4.6, -.12), (5.2, .12), (6.2, 0), (7.2, -.10), (7.8, .12), (8.5, 0)], 1.4, .55) + .012 * roam(38, .7, 1.6),
    eN=ch([(-1, -.72), (.6, -.80), (1.4, -.70), (2.3, -.84), (3.5, -.62), (4.3, -.74), (5.6, -.70), (6.1, -.28), (6.8, -.05), (7.05, .30), (7.5, .46), (8.2, .40), (8.6, -.10), (9.1, -.40)], 1.5, .6) + .012 * roam(39, .6, 1.5),
    eR=ch([(-1, 0), (1., .05), (2., -.04), (4.8, .05), (6.9, -.04), (7.6, .06), (8.4, -.03)], 1.0, .5) + .010 * roam(40, .5, 1.3))
_nW = [ch([(a + dt, v * m) for a, v in ((-1, .9), (.5, .65), (1.2, 1.0), (2.2, .85), (4.6, .7), (5.3, .95), (6.2, .5), (6.8, .2), (7.15, -.45), (7.7, -.15), (8.3, .25), (8.75, .9))], 2.0 * r, .24) + .07 * roam(41 + int(m * 10), 2.6, 5.1) for dt, m, r in ((0, 1, 1), (.06, .9, 1.13))]
# ---- the wings, as a bird has them ------------------------------------------------------------------------------------------------------
FQ = ch([(-1, 1.9), (.75, 1.1), (1.3, 2.1), (2.35, 2.3), (3.0, 1.2), (3.6, 1.9), (4.2, 1.3), (5.6, 1.9), (6.9, 1.7), (7.7, 1.3), (8.5, 1.)], 1.2, .9); PH = np.cumsum(np.maximum(FQ, .1)) * .005 * TAU
AMP = ch([(-1, .62), (.65, .20), (1.25, .66), (2.95, .10), (3.50, .85), (4.15, .22), (5.0, .14), (5.65, .95), (6.8, .74), (7.5, .46), (8.2, .20), (8.7, .04)], 1.5, .85)
DC = ch([(-1, .16), (.65, .30), (1.25, .12), (2.62, .12), (2.86, .70), (3.44, .56), (3.66, .40), (4.2, .26), (5.0, .20), (5.7, .22), (7.5, .30), (8.2, .62), (8.75, .10), (9.2, -.12)], 1.5, .7)
FOLD = ch([(-1, .10), (.65, .02), (1.3, .10), (2.62, .20), (2.86, 1.02), (3.53, -.06), (4.2, .10), (5.0, .0), (5.6, .06), (7.6, .0), (8.3, .04), (8.62, .62), (9.0, .84), (10., .90)], 1.9, .62)
INC = ch([(-1, .10), (3.4, .06), (3.6, .40), (4.0, .10), (5.65, .50), (6.4, .18), (8.4, .10), (8.8, -.05)], 1.7, .6)
PIT = ch([(-1, 1.12), (1.0, 1.18), (2.3, 1.36), (3.3, 1.10), (4.1, 1.12), (5.0, 1.20), (5.7, .72), (6.4, .16), (7.4, .10), (8.4, .30), (8.8, .95), (9.2, 1.30)], 1.2, .8)
AIL = ch([(-1, 0), (.3, -.5), (.75, .1), (1.15, .6), (1.6, -.1), (2.15, -.7), (2.6, .9), (3.1, 0), (3.50, -.9), (3.85, .4), (4.3, -.3), (5.1, .4), (5.6, 0), (7.1, .16), (7.8, -.18), (8.5, 0)], 1.6, .6)      # one wing longer than the other: that is how it turns
_st = np.sin(PH + .38 * np.sin(PH)); STR = AMP * _st; _up = np.gradient(STR, _k)          # the down stroke is the quick one
UPS = gaussian_filter1d(np.clip(_up / 9., 0, 1), 6); LOAD = gaussian_filter1d(np.clip(-_up / 9. + .10 + .5 * np.clip(-np.gradient(FOLD, _k) / 6, 0, 1), -.6, 1.), 5)
_j = np.arange(W.N); _t = _j / (W.N - 1.); _sj = lambda a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((_t - a) / (b - a), 0, 1)); _el, _wr = _sj(.08, .50), _sj(.50, .93)
def wingx(i, w):
    if w < 19.9: return None
    sx = 1. if W.HIP[i][0] > 0 else -1.; g = lambda c, lag=0.: np.interp(w - lag, _k, c); lg = .013 * _j; al = sx * g(AIL, lg * .6); f = w - F0; fo = np.clip(g(FOLD, lg * .7) + .62 * g(UPS, .02 + lg * .7) * (1 - np.clip(g(FOLD), 0, 1)) - .20 * al, -.12, 1.0)
    psi = .12 - .80 * fo + _el * (.10 + 1.50 * fo) + _wr * (-.34 - 1.85 * fo)                                     # upper arm back, forearm forward, hand back
    D = g(DC, lg) + al * .16 + g(STR, lg) * (.62 + .62 * _t); L = g(LOAD, .03 + lg); th = D + .42 * L * _t ** 2.2 + fo * (.12 * _el - .26 * _wr) + .018 * np.sin(f * 11 - _j * .7) * _t
    full = .02 + .10 * _t + 1.02 * _t ** 1.55 + .16 * np.clip(L, 0, 1) * _t ** 3; tight = .02 + .12 * _t ** 1.6; F_ = np.clip(fo, 0, 1); a = mix(full, tight, F_) - psi * mix(.55, 1., F_) + .30 * np.exp(-((_j - 1) / 1.5) ** 2) + .016 * np.sin(f * 15 + _j * 1.7) * _t
    tw = (g(INC, lg) + .42 * g(UPS, lg) - .22 * np.clip(L, 0, 1) - .22 * al) * (.45 + .75 * _t); fx = np.clip((.62 * L + .06) * (.25 + .85 * _t) + .055 * np.sin(f * 27 - _j * .95 + sx) * (.3 + _t) * (1 - .5 * F_) + .05 * np.sin(f * 41 + _j * 2.3) * _t ** 2, -.45, .80)
    lift = .05 + .16 * np.clip(g(UPS, .05 + .022 * _j), 0, 1) + .10 * np.clip(np.sin(f * 7.5 - _j * .55), 0, 1) * np.clip(1 - F_, 0, 1); return dict(psi=psi, th=th, a=a, ha=.20 * F_, hb=.24 * F_ + np.minimum(.42 * np.abs(tw), .28) + .22 * np.clip(L, 0, 1), lay=.085 * F_, ca=mix(mix(.04, .80, _t ** 1.5), a, mix(.75, 1., F_)), tw=tw, flex=fx, lift=lift, wd=np.where(_j == 1, .42, np.where(_j == 2, .74, 1.)), pitch=float(g(PIT)), flip=FLIP)
FLIP = False
W.WINGX = wingx
_on = _k > 19.4
for _n, _v in _new.items(): setattr(W, _n, np.where(_on, _v, _ow[_n]))
W.eW = [np.where(_on, a, b) for a, b in zip(_nW, _oW)]
def stand(w):
    f = w - F0; s = seg(f); p = path(f, s); v = path(f + .02, s) - path(f - .02, s); yaw = float(np.arctan2(v[0], v[2]) * float(np.clip(np.hypot(v[0], v[2]) / 1.2, 0, 1))) + at(YAW, w); B = np.eye(4); B[:3, 3] = p + V(0, -.42 * float(np.interp(w - .05, _k, STR)), 0); return B @ Ry(yaw) @ Rz(at(BANK, w)) @ Rx(at(LEAN, w)) @ Rz(at(W.eR, w))
_body, _trunk = W.body, W.trunk
def body(w): return _body(w) if w < 19.9 else (stand(w) @ Ry(at(W.eT, w)) @ Rx(at(W.eN, w)), 1.)
def trunk(w): return _trunk(w) if w < 19.9 else stand(w) @ Ry(.3 * at(W.eT, w))
W.body, W.trunk = body, trunk
TRAIL = ch([(-1, -.030), (.6, -.012), (1.5, -.034), (2.4, -.02), (4.6, -.03), (5.8, -.055), (6.6, .02), (7.4, .050), (8.2, .012), (8.8, -.05), (9.4, -.012)], 1.1, .45)
def legs(i, w):
    """Behind it, two long tails."""
    if w < 19.9: return 0.
    j = np.arange(1, W.N); q = np.interp(w - j * .022 - .05 * (i - 2), _k, TRAIL); return q + .020 * np.sin(w * 8.5 - j * .55 + 1.3 * i) * (j / W.N)
W.LEGX = legs
def me(o, f, *bl): return W.machine(o, F0 + f, *[(F0 + b[0], b[1]) for b in bl])

# ---- what it does to the ground and the water ------------------------------------------------------------------------------------------
_q = np.linspace(-1, 1, 760); _gx = (.16 * _q + .84 * np.sign(_q) * np.abs(_q) ** 2.7) * 520.; _GX, _GZ = np.meshgrid(_gx, _gx, indexing="ij")
_h0 = bake_grid(_GX, 0 * _GX - 300., _GZ, 0 * _GX, 0 * _GX); HID = _h0[0]; GI = np.asarray(_h0[1]).ravel().astype("u4")
def swell(u, cx, cz, extra=None):
    """Real waves near the camera, laid over the painted sea and sunk into it at the rim."""
    X, Z = _GX + cx, _GZ + cz; fl = _oc.fields(u); n = _GX.shape; h, dx, dz = np.empty(n), np.empty(n), np.empty(n); L = _oc.tiles[0]; worlds._samp(fl[0][..., 2].astype(float), L, X, Z, h); worlds._samp(_oc.dx, L, X, Z, dx); worlds._samp(_oc.dz, L, X, Z, dz)
    r = np.hypot(_GX, _GZ); k = np.clip((500 - r) / 330, 0, 1); k = k * k * (3 - 2 * k); sh = np.clip((Z - coastline(X) - 22) / 60, 0, 1); k = k * sh; e, foam, th = extra(X, Z) if extra else (0., 0 * X, 0 * X); lw = sum(a_ * np.sin(TAU * (X * cx_ + Z * cz_) / l_ + u * np.sqrt(9.81 * TAU / l_) + p_) for a_, l_, cx_, cz_, p_ in ((.55, 92., .25, .97, 0.), (.36, 57., -.34, .94, 2.), (.26, 38., .52, .85, 4.), (.16, 24., -.10, .99, 1.)))
    y = SEA + mix(-2.4, 1.55, np.clip(k * 3, 0, 1)) + (h * .85 + lw) * k + e; return bake_grid(X + dx * k * .8, y, Z + dz * k * .8, (Z - coastline(X)) / 100., foam + SH_.skirts(X, Z))[0]
def rake(f):
    """The furrow it draws on the water by flying so low."""
    fs = np.linspace(4.9, min(f, 6.25), 60); P = np.array([path(q, 2) for q in fs])
    def ex(X, Z):
        a = np.maximum(f - np.interp(Z, P[:, 2], fs, left=99, right=99), 0); on = (Z < P[-1, 2] + .5) & (Z > P[0, 2]); lo = np.interp(Z, P[:, 2], np.clip(1 - (P[:, 1] - SEA - 7.6) / 13, 0, 1)); x = X - np.interp(Z, P[:, 2], P[:, 0]); w = 1.5 + 11 * a ** .7; g = on * lo * np.clip(a * 14, 0, 1); n = worlds.noise(np.stack([X * .35, Z * .16, 0 * X + 4.], -1))
        e = g * (1.5 * np.exp(-1.3 * a) * np.exp(-((np.abs(x) - w) / (.7 + .7 * a)) ** 2) * (1 + .7 * n) - 1.5 * np.exp(-2.2 * a) * np.exp(-(x / 1.5) ** 2)); fo = g * np.clip(1.25 * np.exp(-((np.abs(x) - w * .75) / (1.0 + 2.2 * a)) ** 2) + .9 * np.exp(-(x / (1.2 + 4 * a)) ** 2), 0, 1.25) * np.exp(-.55 * a) * (1 + .4 * n); return e, fo, np.clip(e * .5, 0, 1)
    return ex
def flecks(o, name, b, a, p, v, g, size, life, r, mat=None, tint=(1, 1, 1), drag=0., stretch=0.):
    """Vectorised: born at time b (a = age), at p with speed v."""
    n = len(a); k = np.maximum(a, 0)[:, None]; kk = (1 - np.exp(-drag * k)) / drag if drag else k; q = p + v * kk; q[:, 1] -= .5 * g * k[:, 0] ** 2; s = size * (r.random(n) ** 2.4 * 1.6 + .25) * ((a > 0) & (a < life)) * np.clip(1.25 - a / life, 0, 1) + 1e-5; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1
    for i in range(3): M[:, i, i] = s
    if stretch: d = v * np.exp(-drag * k) - np.array([0, 1., 0]) * g * k; l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; d = d / l; x = np.cross(d, (.3, .2, 1.)); x /= np.linalg.norm(x, axis=1, keepdims=True); M[:, :3, 0] = x * s[:, None]; M[:, :3, 1] = np.cross(d, x) * s[:, None]; M[:, :3, 2] = d * (s * (1 + stretch * l[:, 0]))[:, None]
    M[:, :3, 3] = q; M[a <= 0, 1, 3] = -1e4; o.many(name, M, mat=mat, tint=tint)
def stream(o, f, s, n, seed, life, name, sz, jet, ylim, **kw):
    """Everything the jets tear loose underneath: always the same number of grains, each reborn along the path."""
    r = np.random.default_rng(seed); ph = r.random(n) * life; b = np.floor((f - ph) / life) * life + ph; a = f - b; fs = np.linspace(f - life - .05, f + .02, 48); Q = np.array([path(q, s) for q in fs]); P = np.stack([np.interp(b, fs, Q[:, i]) for i in range(3)], 1); gy = Hfar(P[:, 0], P[:, 2] - 4) if s < 2 else np.full(n, SEA + 1.3); ok = (P[:, 1] - gy < ylim) & ((s < 2) | (P[:, 2] > 2690)); sd = np.where(r.random(n) < .5, -1., 1.); d = r.normal(size=(n, 3)); p = np.stack([P[:, 0] + sd * 2.6 + d[:, 0] * 1.0, gy + .1, P[:, 2] - 4.5 + d[:, 2] * 1.5], 1); v = np.stack([sd * jet[0] * r.uniform(.1, 1.2, n) + d[:, 0] * 1.5, jet[1] * r.uniform(.15, 1.15, n), jet[2] * r.uniform(.2, 1., n)], 1); flecks(o, name, b, np.where(ok, a, -1.), p, v, kw.pop("g", 10.), sz, life, r, **kw)
def wash(f, s, col, dens, n=15, step=.075, ylim=14., size=1.):
    """The cloud that stands up behind it."""
    L = []
    for m in range(n):
        b = np.floor(f / step) * step - m * step; a = f - b; p = path(b, s); g = float(Hfar(p[0], p[2] - 5)[()]) if s < 2 else SEA + 1.2; k = np.clip(1 - (p[1] - g - 5) / ylim, 0, 1) * (1. if s < 2 or p[2] > 2690 else 0.) * np.clip(1 - a / (n * step), 0, 1) * min(a * 5, 1)
        for sd in (-1, 1): L.append((V(p[0] + sd * (2.4 + 5 * a), g + .3 + 3.4 * a, p[2] - 9 - 6 * a), size * (2.9 + 6.5 * a), col, dens * k / (1 + 1.5 * a), 1.6))
    return L

# ---- the shots -----------------------------------------------------------------------------------------------------------------------------
def out(r, **dyn):
    if not worlds.LITE[0]: r["dyn"] = dict(**dyn)
    return r
def snap_(b, t, d=.0): return t
NAIL = [None]
def crown(f):
    """What the sea does when something falls into it from that high."""
    a = f - HIT; c = path(HIT, 2)
    def ex(X, Z):
        if a <= 0: return 0 * X, 0 * X, 0 * X
        dx, dz = X - c[0], Z - c[2]; r = np.hypot(dx, dz); an = np.arctan2(dz, dx); n = worlds.noise(np.stack([np.cos(an) * 2.6, np.sin(an) * 2.6, 0 * r + 2.], -1)); n2 = worlds.noise(np.stack([X * .5, Z * .5, 0 * r + 7.], -1)); R1 = 2.2 + 15 * (1 - np.exp(-1.5 * a)); fi = worlds.noise(np.stack([np.cos(an) * 9, np.sin(an) * 9, a * .8 + 0 * r], -1)); e = 2.0 * np.sin(np.pi * np.clip(a / 1.5, 0, 1) ** .50) * np.exp(-((r - R1) / (.55 + 1.5 * a)) ** 2) * (1 + .5 * n + .5 * n2 + 1.0 * fi * np.exp(-1.6 * a)) * np.exp(-.7 * a) - 5.5 * np.exp(-1.3 * a) * np.exp(-(r / (R1 * .8)) ** 4) + .8 * np.exp(-.8 * a) * np.sin((r - R1) * .7) * np.exp(-np.maximum(r - R1, 0) / 9) * (r > R1); fo = 1.0 * np.exp(-((r - R1) / (1.4 + 2.4 * a)) ** 2) + .62 * (r < R1) * np.exp(-.35 * a); return e, fo * (1 + .3 * n2), np.clip(e / 9, 0, 1)
    return ex
def splash(o, f):
    c = path(HIT, 2) * V(1, 0, 1) + V(0, SEA + 1.4, 0)
    for n, seed, v0, v1, u0, u1, r0, sz, sp, life in ((17000, 1, 6, 17, 7, 31, 1.9, .036, .20, 2.4), (13000, 2, .1, 3.4, 12, 56, 1.1, .040, .50, 2.4), (12000, 3, 14, 38, 2, 13, 2.4, .032, .14, 1.8), (1600, 4, 3, 18, 9, 36, 1.8, .058, .22, 2.4)):
        r = np.random.default_rng(900 + seed); an = r.uniform(0, TAU, n); j = 1 + .55 * np.sin(an * 7 + seed) * np.sin(an * 3 + 2.); vo, vu = r.uniform(v0, v1, n) * j, r.uniform(u0, u1, n) * j; b = HIT + r.random(n) * sp; p = c + np.stack([np.cos(an) * r0, 0 * an, np.sin(an) * r0], 1) * r.random(n)[:, None] ** .5; flecks(o, "drop", b, f - b, p, np.stack([np.cos(an) * vo, vu, np.sin(an) * vo], 1), 24., sz, life, r, drag=.5, stretch=.05, tint=(1.05, 1.18, 1.30))
def mist(f):
    a = f - HIT; L = []; c = path(HIT, 2) * V(1, 0, 1) + V(0, SEA + 1., 0); w = (.86, .93, .97)
    if a > 0:
        for m in range(18): an = m * TAU / 18; rr = 2 + 17 * (1 - np.exp(-1.4 * a)); L.append((c + V(np.cos(an) * rr, 1 + 3.2 * a, np.sin(an) * rr), 1.2 + 4.2 * (1 - np.exp(-1.6 * a)), w, .75 * min(a * 10, 1) * np.exp(-.9 * a), 1.2))
        for m in range(9): L.append((c + V(np.sin(m * 2.1), (1 + 2.7 * m) * (1 - np.exp(-2.6 * a)), np.cos(m * 2.6)), 1.1 + 2.6 * (1 - np.exp(-2. * a)), w, .80 * min(a * 10, 1) * np.exp(-1.2 * a), .8))
    return L
def cam_(e, a, fov, foc, ap, f, shake=.003, fr=3., up=None, **k):
    c = cam(e, a, fov, foc, ap, shake=shake, t=f, f=fr, **k)
    if up is not None: c["up"] = up
    return c
def floor_(e, c=1.): e = np.array(e, float); e[1] = max(e[1], float(Hfar(e[0], e[2])[()]) + c); return e

def relics(o):
    """The wheel, and the others that stopped between here and the water."""
    M = wheel() @ S(WR, WR, WR); o.add("g60", M, mat=RUST, ds=WR, tint=(.80, .66, .52)); o.add("wheeldet", M, mat=RUST, ds=WR, tint=(.74, .60, .47))
    for x, z, r, yw, ln, sp, up, n in ((-40, 1560, 30, .9, .34, .3, .10, "g40"), (-262, 1540, 40, -.7, -.20, .7, .16, "g60"), (30, 1790, 52, .6, .10, .4, .20, "g60"), (70, 2060, 38, 1.0, .30, .1, .05, "g40"), (-76, 2440, 42, .4, .12, .5, .10, "g60"), (46, 2606, 13, .3, 1.1, .5, .12, "g40"), (-212, 1622, 15, 1.2, .9, 0, .2, "g24")): o.add(n, T(x, float(Hfar(x, z)[()]) + up * r, z) @ Ry(yw) @ Rx(ln) @ Rz(sp) @ S(r, r, r), mat=RUST, ds=r, tint=(.80, .66, .52))
    for i in range(9): r = 34 * np.sin(np.pi * (i + 1.4) / 11.); x, z = 40 + i * 15, 1610 + i * 7; [o.add("crib", T(x, float(Hfar(x, z)[()]) + r * .42, z) @ Ry(1.25) @ Rx(.07 * np.sin(i * 5)) @ S(q * r, r, r * 1.3), mat=RUST, ds=r, tint=(.95, .82, .66)) for q in (-1, 1)]
def air(u, **g):
    """Clear morning, with weather in it: broken cloud over the sea, haze that gives distance, sand running along the ground."""
    w = S_.air(u, 0.); w["sky"].update(sunDir=lst(nrm((-.40, .24, .86))), cloudCover=.47, cloudDens=5.5, cloudTint=[1., .93, .84], cloudDark=[.20, .23, .30], cloudScale=.30, cloudWind=[.05 * u, 0., .03 * u]); w["frame"].update(fogD=.00042, fogH=46., fogY=SEA, fogMax=7000., fogCol=[.86, .84, .82], fogAmb=[.30, .37, .48], deep=[.012, .085, .110], foamAmt=.3, waterY=SEA, spare=[0., 1.], storm0=[0., 1., 0., float(u)], storm1=[0., 0., 1., .50]); w["grade"].update(g); return w
def flock(o, u, c, n, R, vel, seed, size=1.1, burst=None):
    """Sea birds: they were sitting on it."""
    r = np.random.default_rng(seed); p0 = np.asarray(c) + r.normal(size=(n, 3)) * np.asarray(R); v = np.asarray(vel) + r.normal(size=(n, 3)) * (2.2, 1.0, 2.2); a = u if burst is None else np.maximum(u - burst - .25 * r.random(n), 0)
    if burst is not None: v = v + nrm3(p0 - np.asarray(c)) * r.uniform(6, 15, (n, 1)) + (0, 5., 0)
    a = np.broadcast_to(a, (n,)); p = p0 + v * a[:, None] + np.stack([np.sin(u * 1.1 + r.random(n) * 6), .6 * np.sin(u * 1.6 + r.random(n) * 6), np.cos(u * .9 + r.random(n) * 6)], 1); h = np.arctan2(v[:, 0], v[:, 2]); fl = np.sin(u * TAU * r.uniform(2.4, 3.4, n) + r.random(n) * 6); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; c_, s_ = np.cos(h) * size, np.sin(h) * size; M[:, 0, 0] = c_; M[:, 0, 2] = s_; M[:, 2, 0] = -s_; M[:, 2, 2] = c_; M[:, 1, 1] = size * (fl * 2.4 + .4); M[:, :3, 3] = p; o.many("bird", M, mat=PORC, tint=(.9, .92, .95))
def nrm3(a): return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
def pour(o, f, n=26000):
    """Sand that lay on the wheel for a hundred years comes down when something goes through it that fast."""
    r = np.random.default_rng(77); M = wheel(); an = np.where(r.random(n) < .72, np.radians(78.5) + r.integers(0, 26, n) / 26. * 1.35 + r.normal(size=n) * .006, r.uniform(.3, 2.8, n)); arc = r.random(n) < .80; rr = np.where(arc, .462, r.uniform(.19, .45, n)); sp = np.radians(72.) * r.integers(1, 3, n); an = np.where(arc, an, sp + r.normal(size=n) * .012 + .03); q = np.stack([rr * np.cos(an), rr * np.sin(an), r.uniform(-.05, .05, n)], 1) * WR; P = q @ M[:3, :3].T + M[:3, 3]
    st = r.random(n) < .30; per = 2.6; ph = r.random(n) * per; b = np.where(st, np.floor((f - ph) / per) * per + ph, FC - .10 + r.exponential(.28, n)); v = r.normal(size=(n, 3)) * (.7, .5, .7) + np.where(st, 0., 1.)[:, None] * (M[:3, 2] * 5.0 * r.random(n)[:, None]); flecks(o, "peb", b, f - b, P, v, 9.8, .045, per, r, drag=.35, stretch=.12, tint=(1., .74, .5))
def pourdust(f):
    M = wheel(); L = []
    for m in range(9): a = np.radians(80 + 7.2 * m); p = pt(M, .45 * WR * np.cos(a), .45 * WR * np.sin(a), 0); g = np.clip((f - FC + .1) * 3, 0, 1); L.append((p + V(.5, -3.5 - 6. * max(f - FC, 0), 0), 3.0 + 1.6 * g, (1.35, .88, .50), .035 + .12 * g, .7))
    return L
def plumes(f, p, n=16):
    """Sand smoking off the crests, where the wind lifts it."""
    r = np.random.default_rng(12); L = []
    for m in range(n):
        x, z = p[0] + r.uniform(-90, 90), np.round(p[2] / 60.) * 60 + r.uniform(-20, 260); zz = np.arange(z - 60, z + 60, 2.); h = Hfar(0 * zz + x, zz); k = int(np.argmax(h)); L.append((V(x, h[k] + .7, zz[k] - 3.5), r.uniform(4., 7.5), (1.35, .92, .55), .055, 3.2))
    return L

@shot("flat out", 0., T1, "flyland")
def f1(o, t, T_):
    """Beside its face, then round its shoulder: dunes to the edge of the world, and a dead wheel standing in the way."""
    f = t; B, W_ = me(o, f, (.95, .8)); u = 90. + f; p = path(f); relics(o); e = floor_(p + path3(t, [(0, (-6.4, .9, 11.5)), (.75, (-10.5, 4.6, 9.0)), (1.5, (-14.5, 7.4, -3.5)), (2.4, (-5.5, 5.2, -17.5))]), 1.7); a = p + path3(t, [(0, (.2, -.1, 0)), (.8, (-.6, .6, 0)), (1.6, (.4, .9, 3.)), (2.4, (1.5, 1.8, 16.))])
    stream(o, f, 0, 7500, 1, 1.1, "peb", .050, (8, 13, 24), 16., drag=.6); S_.grit(o, e, u, T_, 1500, (46, 9, 60), (9, -.4, -34), .020, 6, 1.); return out(dict(cam=cam_(e, a, key(t, (0, 50), (1.2, 58), (2.4, 62)), B[:3, 3], .004, f, .0035), puffs=puffs(wash(f, 0, (1.45, .95, .55), .16, size=1.15) + plumes(f, p)), **air(u)))

G0 = 2.4
_CP = {}
def chase(f):
    """The camera goes the same way, a breath later."""
    if "c" not in _CP:
        fs = np.arange(1.8, 4.6, .004); q = np.array([path(a, 0) for a in fs]); _CP["c"] = CubicSpline(fs, gaussian_filter1d(q, 9, axis=0))
    return _CP["c"](f)
@shot("through the wheel", G0, T2, "flyland")
def f2(o, t, T_):
    """A dead wheel as tall as a cathedral, one opening between two spokes. It folds, slips through, and throws its wings wide."""
    f = G0 + t; B, W_ = me(o, f); u = 90. + f; p = path(f); relics(o); pour(o, f); lag = key(t, (0, .235), (1.0, .20), (1.8, .25)); e = chase(f - lag) + V(0, 1, 0) * key(t, (0, 4.2), (.95, 1.6), (1.35, 1.8), (1.8, 3.4)) + V(1, 0, 0) * key(t, (0, -3.), (.95, -.8), (1.8, 4.)); a = mix(p, chase(min(f + .25, 4.5)), .45); stream(o, f, 0, 3200, 2, 1.1, "peb", .05, (9, 11, 30), 22., drag=.6)
    flock(o, f, wheel()[:3, 3] + V(8, 58, 0), 46, (34, 4, 3), (5, 3, 5), 5, .95, burst=2.75); g = np.exp(-((f - FC - .1) / .13) ** 2); bk = float(np.interp(F0 + f - .06, _k, BANK)); c = cam_(e, a, key(t, (0, 66), (1.05, 60), (1.45, 74), (1.8, 62)), B[:3, 3], .0, f, .002 + .010 * g, 9., up=nrm(V(-np.sin(.42 * bk), 1., 0))); return out(dict(cam=c, puffs=puffs(wash(f, 0, (1.45, .95, .55), .15, ylim=20., size=1.2) + pourdust(f)), **air(u)))

@shot("where the land ends", T2, T3, "flyland")
def f3(o, t, T_):
    """The beach goes by in one breath. Then nothing under it but water, and it touches that too."""
    f = T2 + t; B, W_ = me(o, f); u = 90. + f; p = path(f); relics(o); e = p + path3(t, [(0, (8.5, 5.4, -17.)), (.8, (3.5, 3.4, -16.)), (1.5, (-9.5, .6, -11.)), (2.4, (-12.5, -11., -15.))]); e[1] = max(e[1], SEA + 3.4, float(Hfar(e[0], e[2])[()]) + 1.6); a = p + path3(t, [(0, (0, -.6, 10.)), (.8, (0, -.8, 6.)), (1.6, (0, .2, 2.)), (2.4, (0, 4., 1.))]); flock(o, f - T2, (34, SEA + 16, 2740), 40, (26, 6, 20), (-3, 1, -5), 8, .9)
    stream(o, f, 2, 7000, 3, 1.0, "drop", .045, (9, 9, 30), 12., drag=.7, stretch=.03, tint=(1.05, 1.18, 1.30)); return out(dict(cam=cam_(e, a, key(t, (0, 62), (1.3, 66), (2.4, 60)), B[:3, 3], .0, f, .003), water=_oc.fields(u), puffs=puffs(wash(f, 2, (1.0, .98, .95), .13, ylim=10.)), **air(u)), **({} if worlds.LITE[0] else dict(swell=swell(u, p[0], p[2] + 60, rake(f)))))

@shot("a long way down", T3, T4, "flyland")
def f4(o, t, T_):
    """Out of speed, out of sky. For one breath it weighs nothing. It looks down."""
    f = T3 + t; B, W_ = me(o, f, (7.62, .95)); u = 90. + f; p = path(f); relics(o); e = p + path3(t, [(0, (4.6, 6.4, 12.5)), (.8, (1.8, 4.0, 8.2)), (1.6, (-2.2, 2.8, 6.8)), (2.4, (-5.4, 2.3, 5.8))]); a = p + path3(t, [(0, (0, .4, 0)), (1., (0, -.1, .4)), (2.4, (0, -.6, .6))])
    return out(dict(cam=cam_(e, a, key(t, (0, 56), (1.4, 44), (2.4, 52)), pt(B, 0, 0, .9), .008, f, .003, 1.6), water=_oc.fields(u), puffs=puffs(NOP), **air(u)), **({} if worlds.LITE[0] else dict(swell=swell(u, p[0], p[2]))))

@shot("let go", T4, T5, "flyland")
def f5(o, t, T_):
    """The wings fold. We go over the edge after it."""
    f = T4 + t; B, W_ = me(o, f); u = 90. + f; p = path(f); relics(o); e = p + path3(t, [(0, (1.6, 11., -5.5)), (.7, (1.2, 13., -4.6)), (1.55, (-.8, 17., -3.0))]); a = p + V(0, -6, 1.0); return out(dict(cam=cam_(e, a, key(t, (0, 60), (1.55, 74)), B[:3, 3], .0, f, .004, 5., up=nrm(V(.25 * t - .1, .25, 1.))), water=_oc.fields(u), puffs=puffs(NOP), **air(u)), **({} if worlds.LITE[0] else dict(swell=swell(u, p[0], p[2] + 5))))

@shot("in", 10.42, 12.3, "flyland")
def f6(o, t, T_):
    """From the water: a spark falls out of the sky, and the sea stands up."""
    f = 10.42 + t; B, W_ = me(o, f); u = 90. + f; c = path(HIT, 2); relics(o); splash(o, f); e = V(c[0], SEA, c[2]) + path3(t, [(0, (17., 3.4, -27.)), (.6, (16., 3.6, -25.5)), (1.9, (13.5, 4.6, -22.5))]); p = path(min(f, HIT - .02)); a = mix(p, V(c[0], SEA + 9., c[2]), key(t, (0, .30), (.52, .75), (1.1, 1.))); k = np.exp(-max(f - HIT, 0) * 2.4) * (f > HIT)
    return out(dict(cam=cam_(e, a, key(t, (0, 62), (.5, 58), (1.9, 54)), V(c[0], SEA + 5, c[2]), .0, f, .0025 + .02 * k, 8.), water=_oc.fields(u), puffs=puffs(mist(f) or NOP), **air(u)), **({} if worlds.LITE[0] else dict(swell=swell(u, c[0], c[2] - 6, crown(f)))))
