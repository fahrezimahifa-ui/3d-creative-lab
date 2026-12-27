"""Segment 10 (F), the wave. Clock f: seconds since the beach was his (hull clock e = 17 + f)."""
import numpy as np
from .direct import *
from . import act2 as A2, worlds, wings as W, flight as FL, hull as H, surge as G, spray as SY
from .mesh import *
from .parts import *
from .worlds import P3, noise, fbm
from .hull import Hfar, SEA
from scipy.ndimage import gaussian_filter1d
V = A2.V; F0 = H.E0 + 17.; _k = W._k; at = W.at; roam = W.roam; N = W.N; LK = W.LK; XB, CB = H.XB, H.CB
def ch(ks, f=2., d=.55): return W.ch([(a + F0, v) for a, v in ks], f, d)
_fk = _k - F0; _s = np.clip(_fk / .35, 0, 1); _s = _s * _s * (3 - 2 * _s); FEND = 20.
def carry(mod, name, ks, f=2., d=.6, life=0.):
    old = getattr(mod, name); new = ch([(-1., float(np.interp(F0 + .2, _k, old)))] + ks, f, d) + life; setattr(mod, name, old * (1 - _s) + new * _s)
HIT = 16.9; BRK = 18.75                      # the wave arrives; the wings go
# ---- the great wave: where its foot is, as a distance to the place where it stands and takes it -----------------------------------------
_wf = np.array([0., 5., 6., 7.5, 9., 10., 11., 12., 13., 14., 15., 16., 16.9, 17.9, 18.7, 19.4, 20.5]); _wd = np.array([5200., 3900, 3500, 2900, 2050, 1480, 980, 620, 370, 205, 98, 34, 0, -5., -16, -44, -90])
from scipy.interpolate import PchipInterpolator
_wp = PchipInterpolator(_wf, _wd); HW = 62.
# ---- where it goes ----------------------------------------------------------------------------------------------------------------------
_P0 = W.trunk(F0)[:3, 3].copy(); SEAW = .16          # the heading that looks out to sea
def _cs(ks): a = np.array(ks, float); return PchipInterpolator(a[:, 0], a[:, 1:])
YAW = ch([(-1, 0), (4.55, .0), (5.05, -.9), (5.7, SEAW - H.HEAD), (10.05, SEAW - H.HEAD), (10.45, -1.5), (10.95, .16), (12.2, .10), (13.6, .22), (14.25, .30), (14.62, -.9), (15.15, SEAW - H.HEAD - .02), (30, SEAW - H.HEAD)], 1.25, .92)
_rz = np.cumsum(ch([(-1, 0), (10.15, 0), (10.6, 9.), (11.2, 14.5), (12.6, 15.), (13.5, 12.5), (14.2, 6.), (14.75, .0), (30, 0)], 1.1, .95)) * .005
_sl = np.interp(_fk, [16.88, 17.05, 17.4, 17.9, 18.3, 18.7], [0, .9, 2.4, 4.2, 6.2, 9.2]); _sl = gaussian_filter1d(_sl, 12)          # the water pushes it back up the beach
_ss1 = gaussian_filter1d(np.interp(_fk, [4.6, 5.8], [0, 1]), 40)
RX = _P0[0] + .8 * _ss1 + .10 * _rz; RZ = _P0[2] + .35 * _ss1 - _rz - _sl
_h0 = float(_P0[1] - Hfar(_P0[0], _P0[2])[()])
HGT = ch([(-1, _h0), (1.35, _h0), (1.75, _h0 + .30), (2.55, _h0 - .42), (3.5, _h0 - .30), (3.9, _h0 - .06), (4.6, _h0 - .35), (5.3, _h0 - .35), (6.3, _h0 - .02), (9.0, _h0 - .05), (10.1, _h0 - .60), (10.8, _h0 - 1.25), (13.4, _h0 - 1.25), (14.4, _h0 - 1.0), (15.2, _h0 - .75), (16.3, _h0 - 1.25), (16.85, _h0 - 1.55), (17.2, _h0 - 1.75), (17.9, _h0 - 1.45), (18.5, _h0 - 1.6), (30, _h0 - 1.6)], 1.6, .62)
def lean_(): return ch([(-1, 0), (1.35, 0), (1.75, -.05), (2.55, .10), (3.6, .06), (3.95, .20), (4.7, .06), (5.8, -.03), (9.2, -.06), (10.0, -.10), (10.7, .12), (12.6, .15), (13.7, .06), (14.3, -.08), (15.2, .06), (16.4, .30), (16.85, .36), (17.05, .12), (17.5, .26), (18.3, .02), (18.7, -.35), (30, -.8)], 1.5, .6)
LEANF = lean_(); _shk = np.interp(_fk, [.10, .32, .85, 1.35], [0, 1, .85, 0]); _shp = np.cumsum(np.interp(_fk, [0, .3, .9, 1.4], [2.4, 3.5, 3.4, 2.2])) * .005 * TAU; SHK = _shk * np.sin(_shp); SHL = np.interp(_k - .045, _k, SHK)      # like a dog: the head first, everything else a moment later
_trem = np.interp(_fk, [16.9, 17.0, 18.6, 19.], [0, 1, 1.4, 0])
BNK = .10 * SHL + ch([(-1, 0), (5.1, -.05), (5.8, .02), (10.5, .10), (11.1, -.02), (14.6, -.10), (15.2, .02), (17.3, -.05), (17.8, .06), (18.4, -.12), (30, -.4)], 1.4, .6) + .010 * roam(201, .5, 1.1) + .012 * _trem * roam(202, 5.3, 8.1)
# ---- steps: every foot is either planted on its spot or on its way to the next ----------------------------------------------------------
_hipx = {2: -2.18, 3: 2.18}                    # in the trunk's frame; the ground point under a hip at rest is where the toe wants to be
def root(f): return float(np.interp(f, _fk, RX)), float(np.interp(f, _fk, RZ)), H.HEAD + float(np.interp(f, _fk, YAW))
def spot(i, f, fwd=0., wide=1.): x, z, y = root(f); s, c = np.sin(y), np.cos(y); lx, lz = _hipx[i] * wide, .56 + fwd; return np.array([x + c * lx + s * lz, z - s * lx + c * lz])
def _toe0(i): return pt(W.trunk(F0), *H.toe(i, F0))[[0, 2]]
def steps_():
    """(lift, land, x, z, height) for each foot"""
    S = {2: [], 3: []}; q = lambda i, a, b, ref, fwd, h, wide=1.: S[i].append((a, b, *spot(i, ref, fwd, wide), h))
    q(2, 4.62, 4.98, 5.02, .1, .9); q(3, 4.92, 5.30, 5.45, .1, 1.0); q(2, 5.24, 5.62, 5.95, .0, .8); q(3, 5.56, 5.92, 6.2, .0, .6)                # it turns to the sea
    q(3, 9.85, 10.14, 10.24, .0, .9); q(2, 10.10, 10.42, 10.52, .8, 1.2)
    t = 10.38; i = 3; T_ = .30
    while t < 14.05:      # running: one foot always about to land under it
        v = float(np.interp(t + T_ * 1.2, _k - F0, np.gradient(_rz, .005))); q(i, t, t + T_ * 1.18, t + T_ * 1.18 + .055, -.25, .75 + .035 * v, .84); t += T_; i = 5 - i
    q(i, 14.10, 14.42, 14.50, .5, 1.1, .9); i = 5 - i; q(i, 14.38, 14.72, 14.78, .2, 1.1, 1.); i = 5 - i; q(i, 14.68, 15.02, 15.15, .1, 1., 1.15); i = 5 - i; q(i, 14.98, 15.34, 15.6, .1, .9, 1.2); i = 5 - i; q(i, 15.36, 15.70, 16.4, -.9, .7, 1.25); i = 5 - i; q(i, 15.80, 16.12, 16.5, .7, .6, 1.25); return S
STEPS = steps_()
def foot(i, f):
    """Toe on the ground plan, its height over the ground, how far through the step it is (0 planted)."""
    p = _toe0(i); 
    for a, b, x, z, h in STEPS[i]:
        n = np.array([x, z])
        if f >= b: p = n; continue
        if f > a: u = (f - a) / (b - a); k = u * u * (3 - 2 * u); k = .35 * u + .65 * k; return p + (n - p) * k, h * np.sin(np.pi * u ** .85) ** 1.15, u
        break
    y = float(np.interp(f, _fk, _sl)); return p - np.array([0, y]), 0., 0.      # planted; when the wave pushes, both soles plough backwards together
_KN = np.zeros(N); _j = np.arange(N); _t = _j / (N - 1.); _KN[1:] = np.exp(-((_j[1:] - 7.8) / 3.4) ** 2) * .26; _SP = np.zeros(N); _SP[1:] = .33 * np.cos(np.pi * (_j[1:] + .5) / N * 1.12)
MIX = np.clip(_fk / 4.6, 0, 1); MIX = MIX * MIX * (3 - 2 * MIX); PIV = V(-.48, 0, 0); _cc = np.linspace(0, 1.75, 90)
_ZZ = np.zeros(N); _ZZ[1:] = -np.cos(TAU * (_j[1:] - .5) / (N - 1.)) * .30          # folded twice, back and forward: that is how it crouches
ZIG = np.interp(_fk, [15.0, 16.3], [0, .12]); ZIG = gaussian_filter1d(ZIG, 25)
def _table(m, zz=0.):
    B_ = _cc[:, None] * ((1 - m) * _SP + m * ((1 - zz) * _KN + zz * _ZZ))[None]; a = np.cumsum(B_, 1); return B_, np.sum(np.cos(a), 1) * LK + .48, np.sum(np.sin(a), 1) * LK
_IK = {}
def ik(i, w):
    w = min(w, F0 + 18.84)      # once it is off its feet the hips keep the pose they had; nothing reaches for the ground any more
    k = (i, round(w, 5))
    if k in _IK: return _IK[k]
    f = w - F0; M0 = W.trunk(w) @ H.REL[i]; p, up, u = foot(i, f); g = float(Hfar(p[0], p[1])[()]); tg = np.linalg.inv(M0) @ np.array([p[0], g + H.SOLE + up, p[1], 1.]); tg = tg[:3] - PIV; L = float(np.linalg.norm(tg)); B_, X_, Y_ = _table(float(np.interp(w, _k, MIX)), float(np.interp(w, _k, ZIG))); D = np.hypot(X_, Y_); m_ = int(np.argmin(D)); L2 = float(np.clip(L, D[m_] + 2e-3, D[0] - 1e-3)); q = int(np.argmax(D < L2)); q = max(q, 1); s = (D[q - 1] - L2) / (D[q - 1] - D[q] + 1e-9); b = B_[q - 1] + s * (B_[q] - B_[q - 1]); v = np.array([X_[q - 1] + s * (X_[q] - X_[q - 1]), Y_[q - 1] + s * (Y_[q] - Y_[q - 1]), 0.]); a_, c_ = v / np.linalg.norm(v), tg / L; ax = np.cross(a_, c_); sn = np.linalg.norm(ax); R = np.eye(4)
    if sn > 1e-8: ax /= sn; an = np.arctan2(sn, a_ @ c_); K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); R[:3, :3] = np.eye(3) + np.sin(an) * K_ + (1 - np.cos(an)) * K_ @ K_
    r = (T(*PIV) @ R @ T(*-PIV), b[1:], L - D[0], u, up); _IK[k] = r
    if len(_IK) > 4000: _IK.pop(next(iter(_IK)))
    return r
def own(w): return F0 <= w < F0 + 40
LOOSE = np.interp(_fk, [18.85, 19.25], [0, 1])            # off its feet: the legs trail
_rear, _rleg, _lx, _fx = W.rear, W.rear_leg, W.LEGX, W.FOOTX; _CUR = [None, 0]
def rear(i, w):
    M, *r = _rear(i, w)
    if _CUR[0] is not None and w == W.OFF: M = M @ ik(i, _CUR[0])[0]
    return (M, *r)
def rear_leg(o, B, i, w):
    if not own(w): return _rleg(o, B, i, w)
    _CUR[:] = [w, i]
    try: return _rleg(o, B, i, w)
    finally: _CUR[0] = None
def legs(i, w):
    if not own(w): return _lx(i, w)
    b = ik(i, w)[1]; l = float(np.interp(w, _k, LOOSE)); j = _j[1:]; return b if l <= 0 else b * (1 - .8 * l) + l * (.10 * np.sin((w - F0) * 6 - j * .45 + 2.2 * i) + .05 * np.sin((w - F0) * 11 + j * .8))
def footx(w):
    if not own(w): return _fx(w)
    i = _CUR[1]; f = w - F0; y = H.HEAD + float(np.interp(f, _fk, YAW)); u = ik(i, w)[3] if i else 0.; p = .75 * np.sin(np.pi * u) * (1 - u * .9) - .25 * np.sin(np.pi * np.clip((u - .6) / .4, 0, 1)); d = np.array([np.sin(y), 0, np.cos(y)])
    s = float(np.clip(f / .5, 0, 1)) if f < .5 else 1.; d = nrm(mix(H.DIR, d, s)); up = nrm(V(0, 1, -.036) + d * p); l = float(np.interp(w, _k, LOOSE)); return 1. - l, d, up
W.rear, W.rear_leg, W.LEGX, W.FOOTX = rear, rear_leg, legs, footx
# ---- body -------------------------------------------------------------------------------------------------------------------------------
_vz = np.gradient(_rz, .005); BOB = gaussian_filter1d(.32 * np.clip(_vz / 14, 0, 1) * np.cos((_fk - 10.38) / .30 * TAU - .9), 6); _sway = .055 * np.clip(_vz / 14, 0, 1) * np.sin((_fk - 10.38) / .30 * np.pi)
def _sw(f):
    """Swept away: from BRK on the water has it."""
    a = max(f - 18.85, 0.); b = max(f - 18.72, 0.); return b, V(1.5 * a, 11.5 * b * b / (b + .08) + 1.1 * a + 4. * a * a, -14 * a - 16 * a * a), .9 * a + 1.8 * a * a
_G0 = [float(_P0[1] - _h0), float(Hfar(_P0[0], _P0[2])[()])]
def stand(w):
    x, z = float(np.interp(w, _k, RX)), float(np.interp(w, _k, RZ)); y = float(Hfar(x, z)[()]) + at(HGT, w) + at(BOB, w); f = w - F0; a, d, r = _sw(f); B = H.frame_(0, V(x, y, z) + d, H.HEAD + at(YAW, w) + .05 * at(SHL, w), at(BNK, w) + at(_sway, w), at(H.LEAN, w) * 0 + _LE + at(LEANF, w)); return B if a <= 0 else B @ Rx(-r) @ Rz(.7 * r)
_LE = 0.
_Bt = W.trunk(F0); _Fr = H.frame_(0, _Bt[:3, 3], H.HEAD, 0, 0); _LE = float(np.arctan2(-(_Fr[:3, :3].T @ _Bt[:3, :3])[1, 2], (_Fr[:3, :3].T @ _Bt[:3, :3])[2, 2]))
_b, _tr = W.body, W.trunk
def trunk(w): return _tr(w) if not own(w) else stand(w)
def body(w): return _b(w) if not own(w) else (stand(w) @ Rz(at(W.eR, w)) @ Ry(at(W.eT, w)) @ Rx(at(W.eN, w)), 1.)
W.body, W.trunk = body, trunk
# ---- face -------------------------------------------------------------------------------------------------------------------------------
carry(W, "eT", [(1.4, .0), (3.6, .05), (3.95, -.16), (4.35, .22), (4.8, -.55), (5.4, -.30), (6.0, .0), (7.5, .06), (10.0, -.02), (10.3, .45), (10.9, .0), (11.45, -.62), (11.95, .0), (13.15, .0), (13.75, .55), (14.2, .35), (14.6, -.45), (15.2, 0), (30, 0)], 1.6, .62, .012 * roam(211, .6, 1.5) + .16 * SHK)
carry(W, "eN", [(1.35, -.05), (1.75, -.24), (2.5, .16), (3.5, .10), (3.9, .52), (4.4, .46), (4.8, .30), (5.6, -.02), (7.5, -.10), (9.5, -.14), (10.4, .10), (11.5, -.08), (12.4, -.02), (13.6, -.30), (14.2, -.38), (15.2, -.22), (16.0, -.10), (16.7, .16), (17.0, .30), (17.8, .22), (18.4, .34), (30, .2)], 1.7, .62, .012 * roam(212, .6, 1.5))
carry(W, "eR", [(1.5, 0), (2.5, .06), (3.6, 0), (4.0, .12), (4.45, -.08), (4.9, .0), (7.5, .05), (10.4, -.10), (11.4, .06), (13.7, -.10), (15.0, 0), (17.2, .10), (17.7, -.08), (18.3, .14), (30, 0)], 1.6, .55, .010 * roam(213, .5, 1.3) + .27 * SHK)
carry(W, "eX", [(1.4, 0), (3.4, .1), (3.85, -.2), (4.3, .3), (4.7, -.5), (5.4, -.2), (6., 0), (9.3, .05), (9.7, -.08), (10.1, .05), (10.4, .5), (11.3, -.4), (11.9, .1), (13.5, .45), (14.3, .2), (15.2, 0), (17.4, .15), (18, -.2), (18.5, .1)], 5., .78, .02 * roam(214, .7, 1.9))
carry(W, "eY", [(1.4, .2), (2.4, -.1), (3.5, -.2), (3.85, -.62), (4.5, -.55), (5.1, -.1), (6., .15), (9.2, .10), (10.2, .22), (10.8, .1), (13.5, .55), (14.4, .62), (15.4, .5), (16.7, .35), (17.2, .2), (18.4, .45)], 5., .78, .02 * roam(215, .8, 1.7))
carry(W, "eI", [(1.5, 1.05), (2.5, .92), (3.8, 1.18), (5.2, 1.05), (9.1, 1.0), (9.75, .74), (10.4, .64), (12, .72), (13.6, .60), (15, .70), (16.8, .56), (18, .66), (30, .7)], 3.0, .55, .012 * roam(216, .9, 2.1))
carry(W, "eU", [(.12, .30), (1.2, .28), (1.55, .06), (2.05, .50), (2.6, .84), (3.3, .72), (3.75, .04), (4.3, .16), (5.1, .06), (9.0, .10), (9.6, -.02), (10.2, .0), (11.5, .02), (13.6, -.03), (15.2, .10), (16.6, .24), (16.95, .55), (17.4, .30), (18.4, .10)], 2.6, .7)
carry(W, "eD", [(.12, .26), (1.2, .24), (1.55, .04), (2.05, .40), (2.6, .66), (3.3, .56), (3.75, .02), (4.3, .08), (9.0, .06), (9.6, .0), (15.2, .06), (16.6, .18), (16.95, .45), (17.4, .24), (18.4, .06)], 2.6, .7)
carry(W, "eB", [(1.5, .30), (2.4, .02), (3.4, .05), (3.85, .5), (5, .35), (9.1, .30), (9.7, .62), (11, .5), (13.6, .66), (15.3, .3), (16.7, .05), (18, .45)], 2.4, .5)
_ew = [ch([(-1, float(np.interp(F0 + .2, _k, W.eW[m])))] + [(a + dt, v * q) for a, v in ((1.4, -.1), (1.8, .15), (2.6, -.55), (3.5, -.45), (3.8, .65), (4.4, .25), (4.9, .7), (6, .35), (9.1, .3), (9.7, -.55), (10.6, -.9), (12, -.7), (13.6, .3), (14.4, -.2), (15.4, -.7), (16.8, -1.), (18.2, -.6))], 1.8 * r, .28) + .06 * roam(217 + m, 1.6, 4.1) + .5 * np.interp(_k - .07, _k, SHK) + .10 * np.clip(_vz / 14, 0, 1) * np.sin((_fk - .1) / .30 * TAU) for m, (dt, q, r) in enumerate(((0, 1, 1), (.06, .9, 1.13)))]
W.eW = [a * (1 - _s) + b * _s for a, b in zip(W.eW, _ew)]
carry(W, "GLOW", [(11.7, 0), (12.3, .35), (12.45, .1), (13.0, .7), (13.5, .5), (14.0, .85), (14.5, .25), (15.2, 0), (30, 0)], 3., .7)
# ---- wings ------------------------------------------------------------------------------------------------------------------------------
carry(FL, "FOLD", [(.0, .88), (.25, .70), (1.0, .72), (1.45, .93), (4.0, .90), (10.6, .84), (11.8, .74), (12.6, .30), (13.5, .02), (14.1, .10), (14.8, .30), (15.4, .12), (16.2, .0), (30, 0)], 1.25, .72)
carry(FL, "DC", [(.3, -.12), (1.4, -.30), (1.75, -.20), (2.5, -.38), (4, -.28), (10.6, -.22), (12.2, .12), (12.9, .42), (13.5, .55), (14.2, .46), (14.9, .20), (16, .10), (30, .1)], 1.4, .68)
carry(FL, "AMP", [(10.8, .02), (12.6, .10), (13.0, .34), (13.9, .42), (14.4, .12), (15, 0), (30, 0)], 1.4, .8); carry(FL, "FQ", [(12, 1.3), (13.2, 1.5), (30, 1.3)], 1.2, .9)
carry(FL, "INC", [(12, .05), (13.2, .32), (14.2, .2), (15, 0), (30, 0)], 1.4, .7); carry(FL, "PIT", [(10.7, .30), (12.6, .55), (13.6, .45), (14.6, .20), (15.4, .06), (16.5, .02), (30, 0)], 1.2, .8); carry(FL, "AIL", [(11.6, 0), (12.3, .3), (13., -.25), (13.7, .2), (14.4, -.2), (15.2, 0), (30, 0)], 1.4, .6, .22 * np.interp(_k - .03, _k, SHK))
FL.PH = np.cumsum(np.maximum(FL.FQ, .1)) * .005 * TAU; _of = _k >= F0; FL.STR = np.where(_of, FL.AMP * np.sin(FL.PH + .38 * np.sin(FL.PH)), FL.STR); _up = np.gradient(FL.STR, _k)
FL.UPS = np.where(_of, gaussian_filter1d(np.clip(_up / 9., 0, 1), 6), FL.UPS); FL.LOAD = np.where(_of, gaussian_filter1d(np.clip(-_up / 9. + .10 + .5 * np.clip(-np.gradient(FL.FOLD, _k) / 6, 0, 1), -.6, 1.), 5), FL.LOAD); H.FV = gaussian_filter1d(np.clip(np.abs(np.gradient(FL.FOLD, _k)) / 1.2, 0, 1), 14)
SW = ch([(-1, 0), (14.75, 0), (15.05, .25), (15.45, .62), (15.9, .92), (16.25, 1.), (30, 1.)], 1.7, .85); PL = ch([(-1, 0), (15.35, .15), (15.8, .75), (16.25, 1.), (30, 1.)], 1.7, .85)
DEAD = np.interp(_fk, [18.2, 19.3], [0, 1])
_wx = W.WINGX
def wingx(i, w):
    if not own(w): return _wx(i, w)
    X = H._fw(i, w); f = w - F0; lg = .010 * _j; sx = 1. if W.HIP[i][0] > 0 else -1.; k = np.clip(np.interp(w - lg - .03 * i, _k, SW), 0, 1.02); pl = np.clip(np.interp(w - .5 * lg, _k, PL), 0, 1.02); d = np.clip((f - 15.72 - (N - 1 - _j) * .040 - .05 * i) / .40, 0, 1); ro = d * d * (3 - 2 * d); ro = ro - .06 * np.sin(np.pi * np.clip((d - .8) / .2, 0, 1)); hit = float(np.interp(f, [16.88, 17.02, 17.6, 18.6, 19.], [0, 1, .75, 1.5, 0])); buf = hit * (.05 * np.sin(f * 41 - _j * .9 + sx) + .035 * np.sin(f * 67 + _j * 1.7)) * _t
    X["psi"] = mix(X["psi"], H.PSI, k) + .03 * hit * _t * np.sin(f * 23 + sx) ; X["th"] = mix(X["th"], .02 * np.sin(f * 1.7 - _j * .3) * _t + .20 * _t * np.clip(np.interp(f, [16.88, 17.1, 18.6], [0, .5, 1.]), 0, 1) * (1. if i else .6), k) + buf; X["a"] = mix(X["a"], H.RAKE, pl); X["roll"] = H.KEEL * ro; X["tw"] = mix(X["tw"], -.16, pl); X["flex"] = mix(X["flex"], .10 * (1 - ro) * np.sin(f * 2.1 - _j * .3) - .10 * ro, pl) + 1.4 * buf + .16 * hit * _t
    X["ha"] = mix(X["ha"], .05, pl); X["hb"] = mix(X["hb"], .10, pl); X["lay"] = mix(X["lay"], .04, pl); X["lift"] = mix(X["lift"], .06, pl) + .22 * hit * np.abs(np.sin(f * 29 - _j)) * _t; X["ca"] = mix(X["ca"], H.RAKE * .8, pl); bp = 4 * np.clip(ro, 0, 1) * (1 - np.clip(ro, 0, 1)); fv = np.interp(w - lg, _k, H.FV); X["hb"] = X["hb"] + .42 * bp + .34 * fv; X["lift"] = X["lift"] + .30 * bp + .22 * fv
    de = float(np.interp(w, _k, DEAD))
    if de > 0: X["psi"] = X["psi"] - sx * 0 - de * (.9 * _t + .5 * np.sin(f * 5 - _j * .5 + i) * _t); X["th"] = X["th"] + de * (.7 * np.sin(f * 4.2 - _j * .45 + 2 * i) - .3) * _t
    return X
W.WINGX = wingx
# ---- what the wave takes: feathers one by one at their hinges, then the wings --------------------------------------------------------------
_r = np.random.default_rng(12); _ord = np.array([(.9 * _j + _r.uniform(-3.2, 3.2, N)) for _ in (0, 1)]); TORN = np.full((2, N), 99.)
for _i in (0, 1):
    _o = np.argsort(-_ord[_i]); _o = _o[_o > 0]; _n = len(_o); TORN[_i, _o] = 17.42 + (np.arange(_n) / _n) ** .8 * 1.42 + _r.uniform(-.03, .03, _n) + .03 * _i
TORN[0, 1] = 99.; TORN[1, 2] = 99.                 # two hold on
_VT = _r.normal(size=(2, N, 3)); _WT = _r.normal(size=(2, N, 3)); _TP = {}
class Tape:
    """Keeps what is drawn instead of drawing it."""
    def __init__(s): s.L = []; s.lights = []
    def add(s, *a, **k): s.L.append((a, k))
    def many(s, *a, **k): pass
    def light(s, *a, **k): pass
def rigid(c, p, rv): M = np.eye(4); M[:3, :3] = Rot.from_rotvec(rv).as_matrix(); M[:3, 3] = p - M[:3, :3] @ c; return M
def over_(p, c0, h):
    """Rides over the sand instead of going through it; no jump at the start, wherever it began."""
    g = float(Hfar(p[0], p[2])[()]); lo = g + min(h, float(c0[1] - Hfar(c0[0], c0[2])[()])); u = p[1] - lo; return V(p[0], lo + (.5 * (u + np.sqrt(u * u + .25)) if u < 6 else u), p[2])
import os
_PF = os.path.join(os.path.dirname(__file__), "torn.npz"); PATHS = dict(np.load(_PF)) if os.path.exists(_PF) else dict(c=np.zeros((2, N, 3)), v=np.zeros((2, N, 3)), a=np.zeros((2, N, 3)), r=np.zeros((2, N, 3)))
def flight_(a, v, g, rv):
    """A feather in the water, a seconds after it let go: thrown off its hinge, then carried by the flow. Every path was searched for and checked against the machine and the camera (work/paths.py)."""
    k = (1 - np.exp(-2.5 * a)) / 2.5; return v * k + g * a * a, rv * (a - .55 * k)
def drift(i, j, a): return flight_(a, PATHS["v"][i, j], PATHS["a"][i, j], PATHS["r"][i, j])
def torn_pose(i, j, a): d, rv = drift(i, j, a); c = PATHS["c"][i, j]; return rigid(c, c + d, rv)
_feath, _links, _wing = W.feathers, W.links, W.wing; _WI = [None]; _busy = [False]
def cutF(o, F, a2, pad):
    if _WI[0] is not None and not _busy[0]:
        i, w = _WI[0]; f = w - F0; a = f - BRK - .16 * i
        if a > 0: jb = (1, 2)[i]; c = F[jb][:3, 3].copy(); sd = -1. if i == 0 else 1.; D = rigid(c, mix(c + V(sd * (3 * a + 4 * a * a), 3.5 * a - 1. * a * a, -9 * a - 15 * a * a), over_(c + V(sd * (3 * a + 4 * a * a), 3.5 * a - 1. * a * a, -9 * a - 15 * a * a), c, 4.5), float(ease(np.clip(a / .2, 0, 1)))), np.array([.9, .5 * sd, 1.1 * sd]) * (1.6 * a + a * a)); F[jb:] = [D @ q for q in F[jb:]]
    return _links(o, F, a2, pad)
def wing(o, B, i, w):
    if not own(w): return _wing(o, B, i, w)
    _WI[0] = (i, w)
    try: return _wing(o, B, i, w)
    finally: _WI[0] = None
def pose_at(i, j):
    """The feather's thirteen pieces at the moment it lets go."""
    if (i, j) not in _TP:
        w = F0 + TORN[i, j]; q = _WI[0]; _busy[0] = True; t = Tape(); 
        try: _WI[0] = (i, w); g = _grab(i, w); _TP[(i, j)] = g[j]
        finally: _WI[0] = q; _busy[0] = False
    return _TP[(i, j)]
def _grab(i, w):
    t = Tape(); G_ = {}
    def fe(o, F, i_, w_, X_=None): q = Tape(); _feath(q, F, i_, w_, X_); n = len(q.L) // N; [G_.__setitem__(j, q.L[j * n:(j + 1) * n]) for j in range(N)]
    old = W.feathers; W.feathers = fe
    try: _wing(t, W.body(w)[0], i, w)
    finally: W.feathers = old
    return G_
STUMP = ("bl_hinge", "prod", "pist")
def feathers(o, F, i, w, X_=None):
    if not own(w) or w < F0 + 17.: return _feath(o, F, i, w, X_)
    t = Tape(); _feath(t, F, i, w, X_); n = len(t.L) // N; f = w - F0
    for j in range(N):
        g = t.L[j * n:(j + 1) * n]; a = f - TORN[i, j]
        if a <= 0:
            lo = np.clip(1 + a / .22, 0, 1)      # it works loose first: the hinge gives, the feather flutters on it
            if lo > 0 and j: lo = 4 * lo * (1 - lo) * (1. if j > 8 else .35); c = g[0][0][1][:3, 3]; D = rigid(c, c, _WT[i, j] / 3 * lo * .30 + np.array([.10, .16, .08]) * lo * np.sin(f * 55 + j)); g = [(((q[0], D @ q[1]) + q[2:], k) if q[0] not in STUMP else (q, k)) for q, k in g]
            for q, k in g: o.add(*q, **k)
            continue
        D = torn_pose(i, j, a)
        for (q, k), (q0, k0) in zip(g, pose_at(i, j)):
            if q[0] in STUMP: o.add(*q, **k)
            else: o.add(q[0], D @ q0[1], *q[2:], **k)
W.links, W.wing, W.feathers = cutF, wing, feathers
def me(o, f, *bl):
    w = F0 + f; B, W_ = W.machine(o, w, *[(F0 + b[0], b[1]) for b in bl]); H.prow(o, W_, w); return B, W_

# ---- the sea without the sea: its floor, what lay on it, and the water that leaves -------------------------------------------------------
from .shore import coastline, STACKS
BED = 30; _cl = lambda x: coastline(np.clip(x, -900, 900))
def bed(x, z):
    """Height of the floor, how deep a pool stands there, how well it has drained."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); d = z - _cl(x); base = np.where(d < 200, Hfar(np.clip(x, -1400, 1400), np.minimum(z, _cl(x) + 200)), 0); far = Hfar(np.clip(x, -1400, 1400), _cl(x) + 200.); base = np.where(d < 200, base, far - .010 * (d - 200) - 3. * (1 - np.exp(-(d - 200) / 500)))
    r = np.clip((d - 14) / 90, 0, 1); r = r * r * (3 - 2 * r); r2 = np.clip((z - 2860) / 120, 0, 1); n1 = fbm(P3(x / 210, d / 95, 81.), 3); n2 = fbm(P3(x / 46, d / 20, 84.), 3); ch_ = np.abs(noise(P3(x / 120 + .4 * n1, d / 420, 87.))); m = 1.5 * n1 + .55 * n2; m = np.where(z < 2872, np.maximum(m + .5, 0) * .9, m * mix(1., 1.7, r2)) * r; m -= r2 * 2.6 * np.exp(-(ch_ / .07) ** 2)
    lev = mix(.18, -.55, r2) * r - .04; h = m; pool = np.maximum(lev - h, 0) * (d > 26); h = np.maximum(h, np.where(d > 26, lev, -9)); return base + h + .07, pool, np.clip(.5 + .55 * m, 0, 1)
def _bedmesh():
    q = np.linspace(-1, 1, 760); X1 = XB + 170 * q + 3400 * np.sign(q) * np.abs(q) ** 3.4; s = np.linspace(0, 1, 860); D = -16 + 230 * s + 5200 * s ** 3.6; X, D = np.meshgrid(X1, D, indexing="ij"); Z = _cl(X) + D; Y, p, dr = bed(X, Z); e = 5. * noise(P3(X / 13., Z / 13., 3.)) + 2. * noise(P3(X / 3.6, Z / 3.6, 5.)) + D + 4.; Y = np.where(D < 14, Y - .24 * np.clip(-e / 4, -.1, 1), Y); return bake_grid(X, Y, Z, dr, p)
_TQ = np.linspace(0, 1, 330); _TD = -1.5 + 60 * _TQ + 7000 * _TQ ** 4.2; _TX = np.linspace(-1, 1, 560); _TX = XB + 130 * _TX + 3300 * np.sign(_TX) * np.abs(_TX) ** 3
_rl = PchipInterpolator([0, 1.9, 2.55, 3.05, 3.4, 3.9, 4.5, 5.2, 6., 7., 8., 9.5, 12, 20], [-4., -7., -19., -26.5, -25., -14., 8., 46., 135., 420., 900., 1800., 3300., 5200.])
_EX, _ES = np.meshgrid(np.linspace(-1, 1, 160), np.linspace(0, 1, 60), indexing="ij"); _EI = np.asarray(grid_index(160, 60)).ravel().astype("u4")
MIRROR = 31; from . import parts as _parts; _parts.GLASS.add(MIRROR)      # it is glass: throws no shadow on the iris under it
def eyewave(M, h, f):
    """The glass of the eye as a mirror: beach, sky and the wave (h: its size on the glass, 0..1), bent as a ball bends them. The picture itself is made in the shader."""
    R_ = .47; a = _EX * np.pi; r = _ES * R_; X, y = r * np.cos(a), r * np.sin(a); z = EZ - .30 * (X * X + y * y); v = bake_grid(X, y, z, .5 + .5 * y / R_, X / R_ + 4. * round(h * 250))[0].copy(); v["n"][:] = (0, 0, 1); v["p"] = v["p"] @ M[:3, :3].T + M[:3, 3]; v["n"] = v["n"] @ M[:3, :3].T; return v
def tide(f):
    """The edge of the sea: one last thin run up over its feet, and then it goes, and does not stop."""
    X, Q = np.meshgrid(_TX, _TD, indexing="ij"); d0 = float(_rl(f)) + 3.4 * noise(P3(X / 24., 0 * X + .10 * f, 91.)) + 1.2 * noise(P3(X / 6., 0 * X + .3 * f, 92.)) + np.clip(float(_rl(f)) / 9, 0, 60) * noise(P3(X / 210., 0 * X, 93.)); D = d0 + Q; Z = _cl(X) + D; q = np.maximum(Q, 0); g = Hfar(np.clip(X, -1400, 1400), np.minimum(Z, _cl(X) + 200.)) if d0.min() < 200 else bed(X, Z)[0]; g0 = Hfar(X[:, :1], (_cl(X) + d0)[:, :1]) if d0.max() < 190 else bed(X[:, :1], (_cl(X) + d0)[:, :1])[0]
    if d0.min() < 200: g = np.where(D > 30, bed(X, Z)[0], g)
    v = float(_rl(f + .02) - _rl(f - .02)) / .04; far_ = SEA - np.clip(float(_rl(f)) / 60, 0, 9.); y = far_ + (g0 - far_) * np.exp(-q / (9. + .12 * max(float(_rl(f)), 0))); film = g + .03 + .20 * (1 - np.exp(-q / 5.)); w = .05 * noise(P3(X / 3.2, Z / 1.7 - 1.3 * f, f * .6)) + .10 * noise(P3(X / 9, Z / 4.5 - 1.1 * f, f * .4)) * np.clip(q / 9, 0, 1); y = np.maximum(y, film) + w * np.clip(q / 3, 0, 1); y = np.where(Q < 0, g - .15, y)
    st = noise(P3(X / 1.6, Z / 11., 95.)) ; fo = np.clip(1.15 * np.exp(-q / 1.3) + .85 * np.exp(-q / (5 + .05 * abs(v))) * (.4 + .9 * st) + .40 * np.exp(-q / 30) * (.3 + st) * min(abs(v) / 20, 1), 0, 1); return dict(tide=bake_grid(X, y, Z, np.maximum(q, 0) / 100., fo)[0])
_TI = np.asarray(grid_index(len(_TX), len(_TD))).ravel().astype("u4"); _TH = None
def rock_mesh(seed):
    u, v = np.meshgrid(np.linspace(0, TAU, 44), np.linspace(0, np.pi, 24), indexing="ij"); d = np.stack([np.cos(u) * np.sin(v), np.cos(v), np.sin(u) * np.sin(v)], -1); n = 1 + .55 * noise(P3(*(np.moveaxis(d, -1, 0) * 1.1 + seed * 7))) + .28 * np.abs(noise(P3(*(np.moveaxis(d, -1, 0) * 2.6 + seed * 3)))) + .08 * noise(P3(*(np.moveaxis(d, -1, 0) * 7 + seed))); P = d * n[..., None] * (1., .62, .85); return bake_grid(P[..., 0], P[..., 1], P[..., 2], 0 * u, .3 + .1 * seed + 0 * u)
def build(world):
    if world != "flyland": return {}
    from . import reef; return {**{f"brock{k}": (rock_mesh(k), SEABED if k % 2 else ROCK) for k in range(4)}, **{f"bcoral{k}": (c, SEABED) for k, c in enumerate(reef.forms())}, **{f"bkelp{k}": (H.kelp(k), SEABED) for k in range(3)}, "bfish": (H.fish(), PORC), "bedmesh": (_bedmesh(), BED)}
def moving(world):
    global _TH, _EH, _FH
    if world != "flyland": return {}
    if _TH is None: _TH = tide(3.)["tide"].copy(); _TH["p"][:, 1] = -950.; _EH = eyewave(np.eye(4), .1, 0.); _EH["p"][:, 1] = -960.; _FH = froth_hid()
    return dict(tide=(_TH, _TI, OCEAN), eyew=(_EH, _EI, MIRROR), froth=(_FH, _FI, G.SURGE))
_br = np.random.default_rng(61)
def _place(n, d0, d1, sx, pw=1.):
    x = XB + _br.normal(size=n) * sx; d = d0 + (d1 - d0) * _br.random(n) ** pw; z = _cl(x) + d; k = np.ones(n, bool)
    for q in STACKS: k &= np.hypot(x - q[0], z - q[1]) > q[2] * 1.2 + 1
    x, z = x[k], z[k]; y, p, dr = bed(x, z); return x, y, z, p
def _mats(x, y, z, s, tilt, sy=1.): M = np.zeros((len(x), 4, 4)); M[:, 3, 3] = 1; M[:, :3, :3] = Rot.from_euler("yxz", np.stack([_br.uniform(0, TAU, len(x)), _br.normal(size=len(x)) * tilt, _br.normal(size=len(x)) * tilt], 1)).as_matrix() * (s[:, None, None] * np.array([1, sy, 1])); M[:, :3, 3] = np.stack([x, y, z], 1); return M
_x, _y, _z, _p = _place(2600, 14, 1500, 130, 1.5); _s1 = .25 + 3.2 * _br.random(len(_x)) ** 5 + .0010 * (_z - CB) ; ROCKS = _mats(_x, _y + .10 * _s1, _z, _s1, .25)
_c = np.array([(XB - 30 + _br.normal() * 60, CB + d) for d in np.linspace(60, 900, 34)]); _q = _c[_br.integers(0, len(_c), 900)] + _br.normal(size=(900, 2)) * (7, 8); _y2, _p2, _ = bed(_q[:, 0], _q[:, 1]); _s2 = 1.0 + 2.6 * _br.random(900) ** 2; CORAL = _mats(_q[:, 0], _y2 - .05, _q[:, 1], _s2, .22)
for _S in STACKS: CORAL[np.hypot(CORAL[:, 0, 3] - _S[0], CORAL[:, 2, 3] - _S[1]) < _S[2] * 1.15, 1, 3] = -400
_x, _y, _z, _p = _place(420, 26, 800, 90, 1.4); KELP = _mats(_x, _y + .12, _z, .30 + .35 * _br.random(len(_x)), .0); KELP[:, :3, :3] = KELP[:, :3, :3] @ (Rx(1.50)[:3, :3] * np.array([1., 1., .10])[None])      # it lies the way the water went
_x, _y, _z, _p = _place(1700, 5, 420, 34, 1.5); _x = _x - 26 * np.clip((_z - CB) / 70, 0, 1); _y = bed(_x, _z)[0]; FISH_ = np.stack([_x, _y, _z], 1); _fs = .8 + 1.1 * _br.random(len(_x)) ** 2; _fa = _br.uniform(0, TAU, len(_x)); _fp = _br.random(len(_x)); _fc = _br.integers(0, 4, len(_x))
CKIND = (0, 1, 2, 5, 8, 9, 11)
def floor_things(o, f, lane=None):
    """Rocks, broken coral, weed combed flat, and the fish."""
    k = _br_k; o.add("bedmesh", np.eye(4))
    for m in range(4): o.many(f"brock{m}", ROCKS[m::4], tint=((.62, .54, .46), (.8, .7, .6), (.50, .45, .40), (.7, .66, .6))[m])
    for m, q_ in enumerate(CKIND): o.many(f"bcoral{q_}", CORAL[m::7], tint=((.36, .46, .42), (.34, .44, .44), (.50, .56, .44), (.36, .46, .38))[m % 4])
    for m in range(3): o.many(f"bkelp{m}", KELP[m::3], tint=(.62, .52, .26))
    T_ = f * (1.1 + .9 * _fp) + 9 * _fp; u = T_ % 1.; hop = np.clip(1 - u / .42, 0, 1) * (u < .42) * (_fp < .75); h = 4 * (u / .42) * (1 - u / .42) * (u < .42) * (_fp < .75) * (.15 + .45 * _fp) * _fs; bend_ = np.sin(f * (24 + 12 * _fp) + 20 * _fp) * (.12 + .5 * hop); a = _fa + np.floor(T_) * 1.3 + bend_ + 1.3 * (u / .42 * (u < .42) + (u >= .42)); s = _fs; c_, s_ = np.cos(a), np.sin(a); ro = 1.45 + .25 * np.sin(f * 31 + 9 * _fp) * hop; cr, sr = np.cos(ro), np.sin(ro); M = np.zeros((len(s), 4, 4)); M[:, 3, 3] = 1; M[:, 0, 2] = s_ * s; M[:, 2, 2] = c_ * s; M[:, 0, 0] = c_ * cr * s; M[:, 1, 0] = sr * s; M[:, 2, 0] = -s_ * cr * s; M[:, 0, 1] = -c_ * sr * s; M[:, 1, 1] = cr * s; M[:, 2, 1] = s_ * sr * s; M[:, :3, 3] = FISH_ + np.stack([0 * h, h + .07 * s, 0 * h], 1)
    for m, t in enumerate(((.80, .84, .90), (1.0, .55, .22), (.62, .74, .92), (.95, .84, .52))): o.many("bfish", M[_fc == m], mat=PORC, tint=t)
_br_k = 0

# ---- light and helpers --------------------------------------------------------------------------------------------------------------------
Z0 = float(np.interp(HIT, _fk, RZ)) + 25.; SX = float(np.interp(HIT, _fk, RX))
def front(f): return Z0 + float(_wp(f))
def curl(f): return float(np.interp(f, [12, 14.5, 16.2, 17.2, 18.6], [.25, .45, .85, 1.0, 1.10]))
def shade(f): return float(ease(np.clip((f - 13.3) / 1.5, 0, 1)))
def lit(f, **g):
    w = FL.air(157. + f); k = shade(f); w["frame"].update(fogD=mix(.00026, .00016, k), fogCol=lst(mix(V(.80, .83, .86), V(.20, .38, .46), k)), fogAmb=lst(mix(V(.30, .37, .48), V(.20, .34, .42), k))); w["grade"].update(sat=w["grade"].get("sat", 1.) * mix(1.04, 1.14, k), exposure=w["grade"].get("exposure", 1.) * mix(1., 1.55, k), contrast=w["grade"].get("contrast", 1.) * mix(1., 1.24, k)); w["grade"].update(g); return w
def pocket(v, c, f):
    """Water parts round whatever stands in it: pushed off a rounded bow in front of the shield, closing again behind."""
    P = v["p"]; k = float(np.interp(f, [16.6, 16.9, 18.45, 18.95], [1, 1, 1, .0])); 
    if k <= 0: return v
    v = v.copy(); P = v["p"].astype(float); dx = P[:, 0] - c[0]; dy = P[:, 1] - c[1]; r = np.hypot(dx * 1.0, dy * .72); n = .5 * noise(P3(P[:, 0] / 1.7, P[:, 1] / 1.7 - f * 5, f * 1.6)); lim = c[2] - np.maximum(r - 4.6, 0) ** 1.35 * 1.05 * (1 / k) + n; m = (P[:, 2] < lim) & (r < 60); v["p"][m, 2] = lim[m]; v["uv"][m] = np.clip(v["uv"][m] + .85 * np.exp(-np.maximum(r[m] - 5, 0) / 5.) + .25, 0, 1); return v
_FA, _FR = 620, 250; _fa_, _fr_ = np.meshgrid(np.linspace(0, TAU, _FA), np.linspace(0, 1, _FR) ** 1.25 * 25. + .02, indexing="ij"); _FI = np.asarray(grid_index(_FA, _FR)).ravel().astype("u4"); _fs1 = lambda a, b, x: ease(np.clip((x - a) / (b - a), 0, 1))
def froth_hid(): v = bake_grid(_fr_ * np.cos(_fa_), _fr_ * np.sin(_fa_), 0 * _fr_, 0 * _fr_, 0 * _fr_)[0].copy(); v["p"][:, 1] -= 970.; return v
def _lim(c, r): return c[2] - np.maximum(r - 4.6, 0) ** 1.35 * 1.05
def _facez(P, c):
    """The foremost water at every (x, y) round the shield, as a smooth map."""
    from scipy.ndimage import gaussian_filter, minimum_filter; h = .8; n = 116; m = (np.abs(P[:, 0] - c[0]) < 46) & (np.abs(P[:, 1] - c[1]) < 46); a = np.floor((P[m, 0] - c[0]) / h + n / 2).astype(int); b = np.floor((P[m, 1] - c[1]) / h + n / 2).astype(int); Z = np.full((n, n), 1e6); k = (a >= 0) & (a < n) & (b >= 0) & (b < n); np.minimum.at(Z, (a[k], b[k]), P[m, 2][k]); Z = minimum_filter(Z, (3, 1)); E_ = Z > 9e5; Z = np.where(E_, minimum_filter(Z, (1, 5)), Z); Z = np.minimum(Z, c[2] + 40); return gaussian_filter(Z, 1.0), h, n
def _at(Z, x, y, c): from scipy.ndimage import map_coordinates; Q, h, n = Z; return map_coordinates(Q, [(x - c[0]) / h + n / 2 - .5, (y - c[1]) / h + n / 2 - .5], order=1, mode="nearest")
def _thru(f): a = np.maximum(f - 18.6, 0.); return 7. * a * a / (a + .15) + 9. * a * a
def froth(v, c, f):
    """Water that has met the shield and is thrown aside: lobes that are born at its rim, grow and stream outward, with dark green seams between them. Fine, because the camera stands right next to it."""
    k = float(np.interp(f, [16.45, 16.8], [0, 1])); c = np.array(c, float) - V(0, 0, float(_thru(f)))      # the shield is gone: what stood against it comes through
    if _TH is None: moving("flyland")      # a helper process may start with this very shot
    if k <= 0: return v, _FH
    v = v.copy(); P = v["p"].astype(float); Z = _facez(P, c); base = lambda x, y, r: np.maximum(_lim(c, r), _at(Z, x, y, c)); rv = np.hypot(P[:, 0] - c[0], (P[:, 1] - c[1])); q = np.hypot(P[:, 0] - c[0], (P[:, 1] - c[1]) * .72); m = rv < 23; lo = base(P[m, 0], P[m, 1], q[m]) + 2.6 * k * _fs1(23, 17, rv[m]); w = _fs1(23, 17, rv[m]); z0 = P[m, 2]; v["p"][m, 2] = np.where(z0 < lo, z0 + (lo - z0) * w, z0)
    ca, sa = np.cos(_fa_), np.sin(_fa_); x, y = c[0] + _fr_ * ca, c[1] + _fr_ * sa; r = np.hypot(_fr_ * ca, _fr_ * sa * .72); z = base(x, y, r); s_ = _fr_ - 13. * f; b = 0.; nn = 0.
    for A, L_, w_, ev in ((1.5, 5.2, 1., .5), (3.3, 2.6, .55, .8), (7.2, 1.25, .30, 1.3), (15., .62, .15, 2.0)): q_ = np.abs(noise(P3(ca * A + 3.1 * A, sa * A + s_ / L_ * .35, s_ / L_ + .15 * f * ev))); b = b + w_ * q_; nn += w_
    g_ = _fs1(18.35, 18.62, f); ce = g_ * _fs1(12, 5, _fr_); b = b / nn * 2.6
    if g_ > 0: X_, Y_ = _fr_ * ca, _fr_ * sa; b2 = sum(w_ * np.abs(noise(P3(X_ / L_ + 7 * L_, Y_ / L_ - f * 2.2, f * ev))) for L_, w_, ev in ((3.4, 1., .9), (1.6, .5, 1.6), (.75, .25, 2.6))) / 1.75 * 2.6; b = b * (1 - ce) + b2 * ce
    b = np.clip(b, 0, 1.25); st = noise(P3(ca * 11, sa * 11, s_ / 7. + 9.)) + .6 * noise(P3(ca * 27, sa * 27, s_ / 5. + 3.)); st = st * (1 - ce); amp = (.18 + 1.45 * np.maximum(_fs1(3.8, 11, _fr_), .9 * ce)) * k; e = _fs1(16, 25, _fr_); Q = np.stack([x, y, z], -1); n = np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; n *= np.where(n[..., 2:] > 0, -1., 1.); Q = Q + n * (amp * (b - .28))[..., None]; Q[..., 2] += 3.2 * e ** 2 + (1 - k) * 2.5
    fo = np.clip(.24 + .85 * b + .42 * st * _fs1(16, 5, _fr_) + .25 * np.exp(-((_fr_ - 4.8) / 1.2) ** 2), 0, 1); th = _fs1(.62, .10, b) * np.maximum(_fs1(3, 9, _fr_), ce) * (1 - e); fo = fo * (1 - .75 * e) + 2.; return v, bake_grid(Q[..., 0], Q[..., 1], Q[..., 2], th, fo)[0]
def glow_(o, f, side=1.):
    """What comes through the crest falls on it: a cool key from the wave, a warm edge from the last open sky behind."""
    k = shade(f); p = rel(min(f, 19.))
    for d, r_, c in (((side * 9., 12., 9.), 2.4, (.62, 1.0, .95)), ((side * 13., 7., -9.), 2.0, (.95, .92, .80)), ((-side * 10., 10., -8.), 1.6, (1., .70, .40))): o.light(p + V(*d), r_, np.array(c) * (KEY_ * k + 1e-4))
KEY_ = 38.
def shieldpoint(f): Tk = W.trunk(F0 + f); return pt(Tk, 0, -1.6, 7.0)
def wave_(o, f, puff=1., spray=1., near=None, wide=1., fine=None):
    """The wave of this moment with everything that flies off it."""
    z = front(f); c = curl(f); G.FINE = fine; d = G.surge(f * 1., z, HW, c, xc=SX, wide=wide); G.FINE = None
    if near is not None: d["surge"], d["froth"] = froth(d["surge"], near, f)
    if spray: G.spindrift(o, f, front, HW, c, n=int(12000 * spray), x0=SX, size=.075); G.boil(o, f, front, HW, c, n=int(16000 * spray), x0=SX, size=.065)
    return d, (G.mist(f, z, HW, c, x0=SX, dens=puff) if puff else [])
PEND = []
class Lens:
    """Holds the drops back until the camera is known: none of them hangs right in front of the glass."""
    def __init__(s, o): s.o = o; s.lights = o.lights; s.L = []; PEND[:] = [s]
    def many(s, n, M, *a, **k): s.L.append((n, np.array(M), a, k)) if n in ("drop", "peb") or n.startswith("rag") else s.o.many(n, M, *a, **k)
    def __getattr__(s, n): return getattr(s.o, n)
    def flush(s, e):
        for n, M, a, k in s.L: d = np.linalg.norm(M[:, :3, 3] - e, axis=1); q = np.clip((d - 3.5) / 7., 1e-3, 1); q *= np.minimum(1, (.055 if n[0] == "r" else .00135) * d / (np.linalg.norm(M[:, :3, 0], axis=1) + 1e-9)); M[:, :3, :3] *= q[:, None, None]; s.o.many(n, M, *a, **k)
def park():
    """A moving mesh stays where the last shot left it, so whatever a shot does not use is put away by hand."""
    if _TH is None: moving("flyland")
    return dict(swell=FL.HID, surge=G.HID, tide=_TH, eyew=_EH, froth=_FH)
def out(r, f, tide_=False, sea=False, hide=(), **dyn):
    if PEND: PEND.pop().flush(np.asarray(r["cam"]["p"] if "p" in r["cam"] else r["cam"]["eye"], float))
    r["hide"] = tuple(hide) + (() if sea else ("w_sea",)); r.setdefault("water", _oc.fields(247. + f))
    if not worlds.LITE[0]: r["dyn"] = {**park(), **(tide(f) if tide_ else {}), **dyn}
    return r
_oc = H._oc; NOP = getattr(H, "NOP", [(V(0, -500, 0), 1., (1, 1, 1), 0., 1.)])
def look_(c, a, fov, foc, ap, f, shake=.003, fr=2., up=None): return FL.cam_(c, a, fov, foc, ap, 17. + f, shake, fr, up)
def gnd(x, z): return float(Hfar(x, z)[()])
def rel(f): return W.trunk(F0 + f)[:3, 3].copy()
def shed(o, f, n=15000):
    """The shake: water leaves every link along the way it is moving."""
    r = np.random.default_rng(301); b = .10 + 1.25 * r.random(n) ** .85; kk = np.round(b * 40).astype(int); P = np.zeros((n, 3)); v = np.zeros((n, 3)); ii, jj, bd = r.integers(0, 2, n), r.integers(1, N, n), r.random(n) < .42; d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
    for q in np.unique(kk): m = kk == q; F, _, _, tr = H.skel(17 + q / 40); F1, _, _, t1 = H.skel(17 + (q - 1) / 40); P[m] = np.where(bd[m, None], tr, F[ii[m], jj[m]]); v[m] = np.where(bd[m, None], 0, (F[ii[m], jj[m]] - F1[ii[m], jj[m]]) * 40)
    c = rel(.5); P = P + d * np.where(bd, .85, .35)[:, None]; out_ = P - c; out_[:, 1] *= .4; out_ /= np.linalg.norm(out_, axis=1, keepdims=True) + 1e-6; g = np.interp(b, [.1, .35, .9, 1.35], [.3, 1, .9, .1]); s = np.abs(np.interp(b, _fk, np.gradient(SHK, .005))) / 22; v = v * .7 + out_ * (r.uniform(1.5, 8.5, n) * g * (.4 + s))[:, None] + V(0, 1, 0) * r.uniform(0, 3.4, n)[:, None]; a = f - b; gy = Hfar(P[:, 0], P[:, 2]); y = P[:, 1] + v[:, 1] * a - 5.5 * a * a; SY.flecks(o, "drop", b, np.where((y < gy) | (r.random(n) > .35 + g), -1, a), P, v, 11., .021, 1.6, r, drag=.35, stretch=.055, tint=(1.05, 1.13, 1.20), grow=7.5, keep=.17, cap=.36)
def drips(o, f): H.drip(SY._Split(o, 6., None, .6, .16), 17. + f, 2600, 11, 1.5, 9.)
def kick(o, f):
    """Wet sand and spray thrown up by every footfall."""
    n = 170; q = 0
    for i in (2, 3):
        for m, (a, b, x, z, h) in enumerate(STEPS[i]):
            if b < 9 or b > 16.5: continue
            r = np.random.default_rng(400 + 40 * i + m); t = f - b - .02 * r.random(n); an = r.uniform(0, TAU, n); vo = r.uniform(.6, 4.2, n); y = float(np.interp(b, _fk, np.gradient(_rz, .005))) * .16; FL.flecks(o, "peb", b, t, np.stack([x + np.cos(an) * .4, 0 * an + gnd(x, z) + .05, z + np.sin(an) * .4], 1), np.stack([np.cos(an) * vo, r.uniform(1.5, 6.5, n), np.sin(an) * vo + y], 1), 9.8, .045, 1.1, r, drag=.3, stretch=.02, tint=(.50, .38, .27))

# ---- the shots -------------------------------------------------------------------------------------------------------------------------
A1, A2_, A3, A4, A5, A6, A7, A8, A9 = 0., 3.0, 5.9, 9.0, 10.5, 13.1, 14.55, 16.35, 19.25
def path_(t, ks): a = np.array([[k[0], *k[1]] for k in ks], float); return V(*[CubicSpline(a[:, 0], a[:, m], bc_type="natural")(t) for m in (1, 2, 3)])
from scipy.interpolate import CubicSpline
def ks_(t, *ks): a = np.array(ks, float); return float(PchipInterpolator(a[:, 0], a[:, 1])(np.clip(t, a[0, 0], a[-1, 0])))
@shot("shake it off", A1, A2_, "flyland")
def f1(o, t, T_):
    """Like a dog out of a river. Then the longest breath it has taken all day."""
    o = Lens(o); f = A1 + t; B, _ = me(o, f, (1.42, .26)); shed(o, f); drips(o, f); p = rel(f); g = gnd(XB, CB - 18)
    c = V(XB, g, CB - 18) + path_(t, [(0, (-7.8, 6.0, -12.8)), (1.0, (-6.6, 5.9, -11.6)), (2.0, (-5.0, 6.5, -9.8)), (3.0, (-3.4, 7.0, -8.4))]); a = B[:3, 3] + V(0, ks_(t, (0, -1.0), (1.2, -.9), (3., .1)), 0); br = []
    for m in range(8): q = np.clip((f - 2.0 - .05 * m) / 1.1, 0, 1); sd = -1 if m % 2 else 1; br.append((B[:3, 3] + V(sd * (1.7 + 2.2 * q), -.5 + .9 * q, -.8 - 1.4 * q), .25 + .9 * q, (.92, .95, 1.), .20 * np.sin(np.pi * q), .8))
    return out(dict(cam=look_(c, a, ks_(t, (0, 44), (1.2, 40), (3., 32)), pt(B, 0, 0, .7), .02, f, .004, 5.), puffs=puffs(br), **lit(f)), f, sea=True, swell=FL.swell(247. + f, H.XO[0], CB + 82, H.ring(17 + f)))
@shot("the water leaves", A2_, A3, "flyland")
def f2(o, t, T_):
    """It feels it before it sees it: the water round its feet has somewhere to be."""
    o = Lens(o); f = A2_ + t; B, _ = me(o, f, (4.62, .24)); drips(o, f); floor_things(o, f); g = gnd(XB, CB - 18)
    c = V(XB, g, CB - 18) + path_(t, [(0, (5.6, 1.15, -4.6)), (.8, (5.9, 1.4, -5.4)), (1.8, (6.6, 3.9, -12.2)), (2.4, (4.6, 6.4, -18.0)), (2.9, (2.4, 8.6, -23.0))]); lo = V(XB + .6, g + .7, CB - 15.); hi = B[:3, 3] + V(0, -.5, 1.); a = mix(lo, hi, ks_(t, (0, 0), (.35, .05), (1.0, .52), (1.7, .94), (2.2, 1), (2.9, 1)))
    return out(dict(cam=look_(c, a, ks_(t, (0, 58), (.8, 57), (2.0, 43), (2.9, 33)), mix(lo, B[:3, 3], ks_(t, (0, 0), (1.2, 1))), .015, f, .005, 3.), puffs=puffs(NOP), **lit(f)), f, True)
DRONE = [(0, (XB + 6.0, -61.2, CB - 31)), (.55, (XB - 1.0, -61.0, CB - 9)), (1.05, (XB - 17, -67.0, CB + 24)), (1.6, (XB - 33, -72.0, CB + 74)), (2.2, (XB - 40, -72.2, CB + 134)), (2.7, (XB - 39, -66., CB + 180)), (3.1, (XB - 36, -59., CB + 208))]
@shot("where the sea was", A3, A4, "flyland")
def f3(o, t, T_):
    """After it, over its shoulder and out, low and fast, over everything that was under water a moment ago; and there is a line where the sky begins."""
    f = A3 + t; me(o, f); floor_things(o, f); C0_ = float(coastline(-150.))
    c = path_(t, DRONE); c[1] = max(c[1], bed(c[0], c[2])[0] + 3.6); v = path_(min(t + .25, 3.35), DRONE) - c; h = np.hypot(v[0], v[2]); d = V(v[0] / h, 0, v[2] / h) * ks_(t, (0, 1), (1.6, 1), (3.1, .6)) + V(0, 0, 1) * ks_(t, (0, .0), (1.6, .3), (3.1, 1.)); d = nrm(d) + V(0, ks_(t, (0, -.12), (.6, -.24), (1.3, -.20), (2.2, -.16), (3.1, -.09)), 0); bank = float(np.clip(-(v[0] / h) * .9, -.4, .4)) * ks_(t, (0, .3), (.5, 1), (2., .6), (3.1, .1)); s = np.cross(V(0, 1, 0), d); up = nrm(V(0, 1, 0) + nrm(s) * bank)
    dy, m = G.surge(f, front(f + ks_(t, (0, .6), (1.6, 1.15), (3.1, 1.75))), HW * ks_(t, (0, 1.1), (1.6, 1.2), (3.1, 1.32)), .35, xc=SX, wide=2.2), []; return out(dict(cam=look_(c, c + d * 50, ks_(t, (0, 58), (.7, 72), (2.1, 68), (3.1, 48)), c + d * 60, .0, f, .003, 5., up), puffs=puffs(NOP), **lit(f)), f, True, **dy)
EZ = .60
@shot("in its eye", A4, A5, "flyland")
def f4(o, t, T_):
    """The line, again, very small, in the glass. It grows."""
    f = A4 + t; B, _ = me(o, f); floor_things(o, f); e = pt(B, 0, 0, .9); c = pt(B, *path_(t, [(0, (-1.05, .34, 3.0)), (.8, (-.92, .28, 2.45)), (1.5, (-.72, .22, 2.05))])); W2 = f + 2.6      # what the glass shows is nearer than the clock says
    d = G.surge(f, Z0 + 1300., HW, .4, xc=SX, wide=2.4); d["eyew"] = eyewave(B, .10 + .62 * (t / 1.5) ** 1.35, f); return out(dict(cam=look_(c, e + V(0, .02, 0), ks_(t, (0, 40), (1.5, 33)), pt(B, 0, 0, 1.0), .012, f, .002, 4.), puffs=puffs(NOP), **lit(f)), f, True, **d)
@shot("run from it", A5, A6, "flyland")
def f5(o, t, T_):
    """Everything it has. It looks back once, which is a mistake."""
    o = Lens(o); f = A5 + t; B, _ = me(o, f); floor_things(o, f); kick(o, f); p = rel(f); q = rel(min(f + .10, 13.4)); g = lambda x, z: gnd(x, z)
    x, z = q[0] + ks_(t, (0, 12.5), (.5, 11.8), (1.3, 9.6), (2.6, 10.5)), q[2] - ks_(t, (0, 17.), (.5, 16.6), (1.3, 15.), (2.6, 13.)); c = V(x, g(x, z) + ks_(t, (0, 2.6), (1.3, 1.9), (2.6, 2.6)), z); d, m = wave_(o, f, .8, .6)
    return out(dict(cam=look_(c, p + V(.9, ks_(t, (0, -1.4), (2.6, 1.2)), 0), ks_(t, (0, 44), (1.2, 45), (2.6, 54)), p, .008, f, .009, 6.), puffs=puffs(m or NOP), **lit(f)), f, **d)
@shot("the shadow", A6, A7, "flyland")
def f6(o, t, T_):
    """The wings come out and for two beats it might even work. Then the light goes."""
    o = Lens(o); f = A6 + t; B, _ = me(o, f); floor_things(o, f); kick(o, f); glow_(o, f); p = rel(f); x, z = p[0] + ks_(t, (0, 13.5), (1.45, 15.5)), p[2] - ks_(t, (0, 9.), (1.45, 13.5)); c = V(x, gnd(x, z) + ks_(t, (0, 2.6), (1.45, 1.5)), z); d, m = wave_(o, f, .6, 1.)
    return out(dict(cam=look_(c, p + V(-1.5, ks_(t, (0, 1.0), (1.45, 5.5)), 3.), ks_(t, (0, 54), (1.45, 64)), p, .0, f, .007, 5.), puffs=puffs(m or NOP), **lit(f)), f, **d)
@shot("the shield", A7, A8, "flyland")
def f7(o, t, T_):
    """There is no more beach. It turns round and puts everything it has in front of it."""
    o = Lens(o); f = A7 + t; B, _ = me(o, f, (15.62, .22)); floor_things(o, f); kick(o, f); glow_(o, f, -1.); p = rel(f); c = p + path_(t, [(0, (-11.5, -5.6, -9.5)), (.9, (-13.0, -5.7, -6.5)), (1.8, (-14.0, -5.6, -2.0))]); c[1] = max(c[1], gnd(c[0], c[2]) + 1.1); d, m = wave_(o, f, .5, 1.0, fine=.09)
    return out(dict(cam=look_(c, p + V(0, ks_(t, (0, 2.2), (1.8, 3.6)), ks_(t, (0, 3.), (1.8, 6.))), ks_(t, (0, 62), (1.8, 70)), p, .0, f, .006 + .006 * t, 6.), puffs=puffs(m or NOP), **lit(f)), f, hide=("w_grass",), **d)
def shieldspray(o, f, n=92000):
    """Where the water meets the planks it has nowhere to go but out."""
    r = np.random.default_rng(311); life = .85; ph = r.random(n) * life; b = np.floor((f - ph) / life) * life + ph; a = f - b; ok = (b > HIT - .05); c = np.array([shieldpoint(q) for q in np.linspace(HIT - .1, 19., 40)]); q = np.stack([np.interp(b, np.linspace(HIT - .1, 19., 40), c[:, m]) for m in range(3)], 1); an = r.uniform(0, TAU, n); rr = 5.0 * r.random(n) ** .4; k = 1 + 1.6 * np.exp(-np.maximum(b - HIT, 0) * 7); P = q + np.stack([np.cos(an) * rr, np.sin(an) * rr * 1.05, -.12 * rr ** 1.6 + .6 - _thru(b)], 1); v = np.stack([np.cos(an) * r.uniform(6, 22, n) * k, np.sin(an) * r.uniform(5, 19, n) * k + 3, -r.uniform(2, 20, n)], 1); SY.flecks(o, "drop", b, np.where(ok, a, -1), P, v, 14., .019, life, r, mat=FOAM, tint=(1.5, 1.62, 1.68), drag=.9, stretch=.050, grow=17., keep=.065, cap=.75)
def hitcam(f):
    c = rel(min(f, 18.9)) + path_(f - A8, [(0, (13.0, -3.8, -2.0)), (.6, (13.2, -3.4, -3.8)), (1.6, (14.2, -2.4, -7.0)), (2.9, (10.5, -1.4, -15.0))]); c[1] = max(c[1], gnd(c[0], c[2]) + 1.3); return c
@shot("the hit", A8, A9, "flyland")
def f8(o, t, T_):
    """It holds. For a second it really holds. Then it is taken off it one feather at a time."""
    o = Lens(o); f = A8 + t; B, _ = me(o, f, (16.80, .34)); floor_things(o, f); glow_(o, f); shieldspray(o, f); p = rel(min(f, 18.9)); s = shieldpoint(min(f, 18.8)); imp = np.exp(-max(f - HIT, 0) * 5) * (f > HIT); c = hitcam(f); d, m = wave_(o, f, .22, .8, near=s, fine=.07)
    for q in range(14): an = q * TAU / 14; u = (f * 1.7 + q * .37) % 1; m.append((s + V(np.cos(an) * (4.6 + 6 * u), np.sin(an) * (4.6 + 5 * u), -1.5 - 7 * u), 1.0 + 2.6 * u, (.93, .96, .98), .13 * (f > HIT) * (1 - u) * min(u * 6, 1), 1.1))
    for q in range(18):      # the water's edge on the sand boils
        sd = -1 if q % 2 else 1; u = (f * 1.3 + q * .29) % 1; rr = 3. + (q // 2) * 1.9; x = s[0] + sd * rr; z = s[2] - max(rr - 4.6, 0) ** 1.35 * 1.05 - .6 - 1.5 * u; m.append((V(x, gnd(x, z) + .5 + 1.1 * u, z), .9 + 1.5 * u, (.93, .96, .98), .20 * float(np.interp(f, [16.7, 17.0], [.3, 1])) * np.sin(np.pi * u), 1.2))
    kv = ks_(t, (0, 0), (1.6, 0), (2.3, .6), (2.9, 1)); vd = nrm(s - c); vr = nrm(np.cross(vd, (0, 1, 0))); vu = np.cross(vr, vd); veil = []
    for q in range(16): u = (f * .9 + q * .618) % 1; an = q * 2.4; rr = 2.2 + 5.2 * ((q * .38) % 1); veil.append((c + vd * (6.5 + 7 * ((q * .27) % 1)) + vr * (np.cos(an) * rr - 2.4) + vu * (np.sin(an) * rr * .6 - .6 + 2.2 * u), 1.7 + 1.5 * u, (1.05, 1.14, 1.17), .12 * kv * np.sin(np.pi * u) + 1e-5, .9))
    ke = ks_(t, (0, 0), (2.50, 0), (2.72, .45), (2.9, 1.))      # and then it is over the lens as well
    if ke > 0:
        for q in range(14): an = q * 2.4; rr = .5 + 3.4 * ((q * .38) % 1); veil.append((c + vd * (3.6 + 2.6 * ((q * .27) % 1)) + vr * (np.cos(an) * rr * 1.5 - 5.5 * (1 - ke)) + vu * (np.sin(an) * rr * .8 - 1.2 * (1 - ke)), 1.3 + 1.0 * ke, (1.25, 1.36, 1.38), .30 * ke, .7))
        r = np.random.default_rng(909); n = 26000; ph = r.random(n) * .30; a = np.mod(f - ph, .30); b = f - a; q = c + vd * r.uniform(5, 12, (n, 1)) + vr * (r.uniform(-9, 3, (n, 1)) - 2.) + vu * r.uniform(-5, 3, (n, 1)); v = -vd * r.uniform(6, 16, (n, 1)) + vr * r.uniform(8, 24, (n, 1)) + vu * r.uniform(0, 9, (n, 1)); SY.flecks(o, "drop", b, np.where(r.random(n) < ke, a, -1.), q, v, 9., .05, .30, r, stretch=.03, tint=(1.4, 1.5, 1.55), grow=7., keep=.6, cap=.45)
    m = (m[:62 - len(veil)] if kv > 0 else m) + (veil if kv > 0 else [])
    return out(dict(cam=look_(c, mix(p, s, .5) + V(0, ks_(t, (0, 2.), (1.2, 1.), (2.9, .2)), 0), ks_(t, (0, 62), (.6, 58), (1.6, 54), (2.9, 60)), p, .0, f, .005 + .035 * imp + .006 * (f > HIT), 8.), puffs=puffs(m[-62:]), **lit(f)), f, hide=("w_grass",), **d)
@shot("inside the wave", A9, FEND, "flyland")
def f9(o, t, T_):
    """And then there is only the inside of it."""
    f = A9 + t; w = H.deep_(0.); T0 = V(SX, 300., Z0); r = np.random.default_rng(77); n = 9000; dr = V(0, 0, 0); q = (r.random((n, 3)) - .5) * (26, 16, 26); q[:, 2] = (q[:, 2] - 19 * t + 13) % 26 - 13; sp = np.stack([np.sin(q[:, 2] * .4 + 5 * t + r.random(n)), np.cos(q[:, 0] * .4 + 4 * t), 0 * q[:, 0]], 1) * .9; dk = ks_(t, (0, .62), (.35, .52), (.65, .34), (.82, .13), (.96, .03), (1.15, .012))
    B0 = me_free(o, f, T0 + V(1.0 * np.sin(2.4 * t), -.4 + .9 * t, -1.6 + 2.6 * t), (Ry(np.pi - .75 + 1.15 * t) @ Rx(-.35 + .5 * np.sin(2.6 * t)) @ Rz(-.5 + 1.5 * t))[:3, :3]); P = T0 + V(0, 0, -9.) + q + sp; s = (.006 + .022 * r.random(n) ** 5) * np.clip(np.linalg.norm(q + sp, axis=1) - 1.0, 0, 1); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = s; M[:, :3, 3] = P; o.many("drop", M, mat=FOAM, tint=(.55, .95, 1.0)); [o.light(T0 + V(*q_), 1.2, np.array(c_) * (70 * dk + 1e-4)) for q_, c_ in (((5, 7, -4), (.45, 1., .95)), ((-6, 3, 2), (.4, .9, 1.)), ((1, -5, -3), (1., .55, .2)))]
    pf = [(T0 + V(6 * np.cos(m * 2.4), 4.5 * np.sin(m * 1.9), ((m * 2.7 - 16 * t) % 26) - 14), 2.4 + .8 * np.sin(m), (.35, .60, .64), .16 * dk, .8) for m in range(30)]; w["frame"].update(waterY=330., fogAmb=lst(V(.0008, .014, .040) * 1.6 * dk), fogD=.034, fogCol=[.020, .15, .20]); w["grade"].update(exposure=1.9 * dk, contrast=1.35)
    roll = .5 * np.sin(2.2 * t) + 1.1 * t; r_ = dict(cam=look_(T0 + V(.5 * np.sin(4 * t), .3, -9.5), T0 + V(0, 0, 4), 64, T0, .0, f, .02, 6., V(np.sin(roll), np.cos(roll), 0)), puffs=puffs(pf), water=_oc.fields(247. + f), hide=("w_sea", "w_far", "w_stones", "w_boulders", "w_stacks", "w_grass", "w_swell"), **w); r_["dyn"] = park(); return r_
def me_free(o, f, p, R=None):
    """The robot as it is at that moment, put somewhere else and turned (R: where its body looks)."""
    B = W.body(F0 + f)[0]; A = np.eye(4); A[:3, :3] = R @ B[:3, :3].T; me(_Shift(o, T(*p) @ A @ T(*-B[:3, 3])), f); return p
class _Shift:
    def __init__(s, o, D): s.o = o; s.D = D; s.lights = o.lights
    def add(s, n, M, *a, **k): s.o.add(n, s.D @ M, *a, **k)
    def many(s, n, M, *a, **k): s.o.many(n, s.D @ np.array(M), *a, **k)
    def light(s, p, *a, **k): s.o.light((s.D @ np.array([*p, 1.]))[:3], *a, **k)
