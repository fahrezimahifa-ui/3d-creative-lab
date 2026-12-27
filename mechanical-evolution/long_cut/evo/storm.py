"""After the relief. It walks on, hears something, looks back, runs; the storm takes it on the crest and throws it down the far side."""
import os
from .direct import *
from .worlds import hB
from . import act1 as A
from .act1 import HIP, PLATE, strider, tremble, V
from .act2 import C1, relics, bolt, H as H0
from .mesh import *
_D = np.load(os.path.join(os.path.dirname(__file__), "dunetop.npz")); _H = _D["H"]
def HT(x, z):
    """The sand as it is modelled, ripples and all."""
    a, b = (x - float(_D["x0"])) / float(_D["dx"]), (z - float(_D["z0"])) / float(_D["dz"]); i, j = int(np.floor(a)), int(np.floor(b))
    if not (0 <= i < _H.shape[0] - 1 and 0 <= j < _H.shape[1] - 1): return float(hB(x, z))
    a -= i; b -= j; return float((_H[i, j] * (1 - a) + _H[i + 1, j] * a) * (1 - b) + (_H[i, j + 1] * (1 - a) + _H[i + 1, j + 1] * a) * b)
def HS(x, z, r=5.): return float(np.mean(hB(x, z + np.linspace(-r, r, 7))))

SUN = (-.75, .30, .42); SCOL = (17, 11.0, 6.2)
DAY = dict(zenith=(.030, .125, .29), horizon=(.56, .58, .56), haze=.017, hazeG=.80, ground=(.30, .20, .12), sunSize=.02, horizonPow=3.3, moonR=.075, moonDir=(.62, .36, 1), moonLight=(1, .25, -.2), moonGain=.50)
STORM = dict(DAY, zenith=(.050, .055, .070), horizon=(.60, .36, .18), moonGain=0.)
FD = dict(fogCol=[.95, .74, .52], fogD=.0009, fogAmb=[.30, .30, .33], fogH=22., fogG=.22, fogMax=900., sandCol=[.70, .42, .22], ripple=1., bounces=5, tileA=60., tileB=17., puffShade=.55, marchN=40.)
GD = dict(exposure=1.02, contrast=1.58, sat=1.26, gain=[1.02, 1.0, .96], lift=[.001, .003, .010], vig=.55, bloom=.085)
ONE = {p: 1. for p in PLATE}

# ---- one clock for the desert, in seconds ---------------------------------------------------------------------------------
HIT = 11.0; FALL = 12.0; DOWN = 12.62      # the wall reaches it; it goes over; it meets the sand
_u = np.arange(-6, 20, .01); _v = np.interp(_u, [2.45, 3.05, 7.05, 7.55, 8.0, 8.35, HIT, HIT + .12, HIT + .5, FALL, DOWN, DOWN + .35, DOWN + 1.0, DOWN + 1.75], [5.2, 0, 0, .99, 4., 9.2, 9.2, 11.5, 6.0, 6.4, 8.6, 6.4, 2.2, 0]); _z = np.cumsum(_v) * .01; _z += 14 - np.interp(0, _u, _z)
_w = np.interp(_u, [3.2, 3.9, 7.45, 7.9], [1 / 1.05, 1 / .9, 1 / .9, 1 / .60]); _p = np.cumsum(_w) * .01
def Z(u): return float(np.interp(u, _u, _z))
def X(u): return .5 * np.sin(Z(u) * .10) * (u < 99) * (1 - key(u, (10., 0), (HIT, 1))) + 3.4 * key(u, (HIT, 0), (DOWN + .3, 1))
HOME = [(-2.15, 5.4), (2.05, 5.4), (-2.3, -4.6), (2.2, -4.6)]; OFF = (.02, .52, .77, .27)
def feet(u, D=.60):
    out, sw = [], []
    for o_, h in zip(OFF, HOME):
        ph = float(np.interp(u, _u, _p)) + o_; k = np.floor(ph); f = ph - k
        def pin(k): tm = float(np.interp(k - o_ + D * .5, _p, _u)); x, z = X(tm) + h[0], Z(tm) + h[1]; return V(x, HT(x, z) - .09, z)
        if f < D: out.append(pin(k)); sw.append(0.)
        else: x = (f - D) / (1 - D); q0, q1 = pin(k), pin(k + 1); q = mix(q0, q1, ease(x)); q[1] += 2.5 * min(np.linalg.norm(q1 - q0) / 2, 1) * np.sin(np.pi * x) ** .8; out.append(q); sw.append(np.sin(np.pi * x) * min(np.linalg.norm(q1 - q0) / 2, 1))
    if 3.05 < u < 8.: out, sw = pacing(u, out, sw)
    return out, sw
# ---- 3.0 to 10.4 s: hearing it, seeing it, running from it ------------------------------------------------------------------
# Nothing here is posed. Intentions arrive as sudden targets, unevenly; every part of the body follows them with its own weight, so moves
# overlap, overshoot and never brake to a stop between two of them. Order of arrival: eye, feelers, body, feet.
_g = np.arange(2.4, 11.2, .005)
def follow(ks, f, d, add=None):
    """A mass on a spring, pulled by targets that change at once. d under 1 swings past. add: a push that varies in time."""
    tg = np.array([k[1] for k in ks], float)[np.clip(np.searchsorted([k[0] for k in ks], _g, "right") - 1, 0, None)]; tg = np.convolve(np.pad(tg, 6, "edge"), np.ones(13) / 13, "valid"); w = TAU * f; x, v = tg[0], 0.; out = np.empty(len(_g)); add = np.zeros(len(_g)) if add is None else add
    for i in range(len(_g)):
        for _ in range(2): v += (w * w * (tg[i] - x) - 2 * d * w * v + add[i]) * .0025; x += v * .0025
        out[i] = x
    return out
def at(ch, u): return float(np.interp(u, _g, ch))
def fade(a, b, c, d): return np.interp(_g, [a, b, c, d], [0, 1, 1, 0])
def drift(s, *f): return sum(np.sin(TAU * q * _g + s * 2.4 + 1.7 * i) / (i + 1) for i, q in enumerate(f)) / 1.6      # never repeats within the scene
_alive = fade(3.1, 3.5, 7.1, 7.5); _nerve = np.interp(_g, [3.1, 3.4, 5.6, 6.3, 7.2, 7.6], [0, .6, .7, 1.25, 1.3, 0]); _ph = np.interp(_g, _u, _p)
_YT = [(0, 0), (3.40, .10), (3.80, .04), (3.98, -.20), (4.12, -.10), (4.30, -.40), (4.46, -.24), (4.62, -.80), (4.94, -1.50), (5.30, -2.35), (5.62, -2.98), (6.08, -2.82), (6.36, -3.02), (6.76, -1.75), (6.95, -.25), (7.12, 0), (8.86, -.16), (8.98, -.36), (9.36, -.24), (9.50, .07), (9.86, 0)]
YAW = follow(_YT, 1.75, .62) * np.interp(_g, [6.7, 6.8], [1, 0]) + follow(_YT, 2.9, .60) * np.interp(_g, [6.7, 6.8], [0, 1])
HGT = follow([(0, 0), (3.32, .30), (3.43, -.75), (3.72, -.35), (3.97, -.62), (4.28, -.30), (4.46, -.70), (4.62, -.45), (5.02, -.20), (5.34, -.55), (5.66, -.15), (5.90, .30), (6.34, -.95), (6.52, -.50), (6.74, -.85), (6.90, .85), (7.13, -.45), (7.32, -.20), (7.62, -.95), (8.0, -.70)], 2.3, .50) + .10 * _alive * drift(1, 1.15, 2.3, .43)
PIT = follow([(0, 0), (2.92, .09), (3.32, -.17), (3.60, -.05), (3.94, -.14), (4.32, .02), (4.72, -.05), (5.12, .03), (5.62, -.13), (5.88, -.24), (6.34, -.03), (6.50, -.20), (6.74, .14), (6.93, -.16), (7.13, .18), (7.5, .05), (8.1, 0)], 2.1, .48) + .016 * _alive * drift(2, .9, 2.1, 3.3)
ROL = follow([(0, 0), (3.36, -.07), (3.62, .06), (3.96, -.09), (4.30, .05), (4.46, -.06), (4.60, .13), (5.08, .05), (5.38, .12), (5.78, -.05), (5.95, .05), (6.34, -.08), (6.74, .20), (6.96, -.13), (7.25, .06), (7.6, 0), (8.92, .11), (9.42, -.10), (9.74, 0)], 1.9, .42) + .020 * _alive * drift(3, .7, 1.7, 2.9)
SHZ = follow([(0, 0), (2.95, .42), (3.32, -.75), (3.62, -.30), (3.96, -.45), (4.4, 0), (5.60, -.25), (6.02, .75), (6.34, 1.35), (6.70, .55), (6.95, .25), (7.3, 0)], 1.7, .55) + .08 * _alive * drift(4, .55, 1.3)
SHX = follow([(0, 0), (3.36, -.22), (3.62, .30), (3.96, -.38), (4.4, .22), (5.0, -.25), (5.7, .18), (6.2, -.20), (6.72, .34), (7.05, 0)], 1.5, .55) + .10 * _alive * drift(5, .47, 1.05)
# the eye looks at places in the world; what the body has not turned yet, the eye makes up for
GAZ = follow([(0, 0), (3.33, .55), (3.62, .16), (3.73, .62), (3.94, -.70), (4.10, -.18), (4.20, -.95), (4.42, -.55), (4.60, -1.9), (5.0, -2.9), (6.60, -2.2), (6.74, -.6), (6.90, 0), (7.72, .16), (8.02, -.10), (8.44, .12), (8.84, -.80), (9.14, -.66), (9.24, -.86), (9.40, .10), (9.78, -.12), (10.1, 0)], 8.5, .80)
GAY = follow([(0, .25), (3.33, .50), (3.62, .20), (3.94, .30), (4.12, .05), (4.22, .38), (5.0, .5), (5.9, .85), (6.74, .2), (6.92, -.10), (8.84, .25), (9.14, .42), (9.40, -.15)], 8., .80)
_acc = lambda c: np.gradient(np.gradient(c, .005), .005)
_ya, _za, _ha = _acc(YAW), _acc(SHZ + np.interp(_g, _u, _z)), _acc(HGT)
_smooth = lambda a: np.convolve(np.pad(a, 10, "edge"), np.ones(21) / 21, "valid")
_mood = [(0, 0), (3.30, -.62), (3.62, -.38), (3.96, -.60), (4.5, -.40), (5.72, -.58), (6.36, -.72), (6.76, .10), (7.2, .34), (8.86, .14), (9.42, .38)]
FEEL = [follow([(a + dt, v * s) for a, v in _mood], 2.4 * r, .24, np.clip(_smooth(.45 * _za + sg * 1.0 * _ya - .5 * _ha), -75, 75)) for dt, s, r, sg in ((0., 1., 1., 1), (.045, .92, 1.13, -1))]
FEEL = [np.clip(c, -.95, .85) for c in FEEL]

# Footfalls while it is not walking: foot, lift, touch, turn of the ring it stands on, where on that ring (a step out of place)
PACE = [(1, 3.36, 3.56, 0., (.25, -1.0)), (0, 3.52, 3.76, .04, (.35, -.75)), (3, 3.98, 4.16, -.12, (.45, -.25)),
        (0, 4.60, 4.90, -1.05, (0, 0)), (3, 4.70, 5.00, -1.15, (0, 0)), (1, 4.90, 5.18, -1.45, (0, 0)), (2, 5.00, 5.28, -1.50, (0, 0)),
        (0, 5.16, 5.46, -2.45, (0, 0)), (3, 5.27, 5.56, -2.50, (0, 0)), (1, 5.48, 5.76, -2.90, (0, 0)), (2, 5.58, 5.88, -2.95, (0, 0)), (0, 5.78, 6.06, -3.0, (.3, .2)), (3, 5.98, 6.20, -2.9, (.2, -.2)),
        (1, 6.06, 6.27, -2.88, (.2, -1.0)), (0, 6.30, 6.48, -3.0, (.2, -1.25)), (2, 6.42, 6.60, -2.9, (0, -.7)),
        (1, 6.74, 6.92, -1.50, (0, 0)), (2, 6.79, 6.96, -1.50, (0, 0)), (0, 6.90, 7.07, -1.45, (0, 0)), (3, 6.94, 7.11, -1.45, (0, 0)),
        (1, 7.04, 7.25, None, None), (2, 7.12, 7.36, None, None), (0, 7.18, 7.42, None, None), (3, 7.06, 7.27, None, None)]
CX, CZ = X(3.2), Z(3.2) + .3
def ring(i, y, d): r = pt(Ry(y), HOME[i][0] + np.sign(HOME[i][0]) * d[0], 0, HOME[i][1] - .3 + d[1]); return V(CX + r[0], HT(CX + r[0], CZ + r[2]) - .09, CZ + r[2])
def pacing(u, q, sw):
    """Lay the nervous footwork over the walk (q: where the walk would have the feet). A foot stands where it stood until it is lifted."""
    for i in range(4):
        cur, s = q[i], None
        for j, a, b, y, d in PACE:
            if j != i or u < a: continue
            to = q[i] if y is None else ring(i, y, d); k = (u - a) / (b - a)
            if k >= 1: cur = to; s = None if y is None else 0.; continue
            e = 1 - (1 - np.clip(k, 0, 1)) ** 2.2 if y is not None else ease(k); lift = np.sin(np.pi * k ** .8); n = min(np.linalg.norm(to - cur) / 3, 1); m = mix(cur, to, e); m[1] = max(m[1], HT(m[0], m[2]) - .09) + (.5 + 1.25 * n) * lift; cur = m; s = lift
        q[i] = cur
        if s is not None: sw[i] = s
    return q, sw
def stance(u):
    """Body and feet from the walk to the last staggering step."""
    ph = float(np.interp(u, _u, _p)); v = float(np.interp(u, _u, _v)); mv = min(v / 5.2, 1); run = float(np.clip((v - 5.2) / 4, 0, 1)); x, z = X(u), Z(u); g = HS(x, z); b = np.sin(ph * TAU * 2)
    un = float(np.interp(u, [-1, 2.0, 2.6, 7.7, 8.2, 10.0, 10.4], [.75, .75, 0, 0, 1, 1, 0])); jag = 1 + .45 * un * np.sin(u * 3.1 + .6) + .25 * un * np.sin(u * 7.7); st_ = np.sin(ph * TAU)      # no two strides alike
    B = T(x + (.25 + .12 * un) * st_ * mv * jag + at(SHX, u), g + 6.5 + at(HGT, u) + (.20 + .10 * run + .10 * un) * b * mv * jag, z + at(SHZ, u) + .22 * un * np.sin(ph * TAU * 2 + 1.1) * jag) @ Ry((.03 + .05 * un) * st_ * mv + at(YAW, u)) @ Rx(.06 + (.04 + .045 * un) * np.sin(ph * TAU * 2 - .7 * un) * mv * jag + .20 * run + at(PIT, u)) @ Rz((.05 + .05 * un) * np.sin(ph * TAU + .5 * un) * mv * jag + at(ROL, u))
    return B, *feet(u)
def eyes(u): return float(np.clip((at(GAZ, u) - at(YAW, u)) * 1.7, -1, 1)), float(np.clip(at(GAY, u) + 1.2 * (at(PIT, u)), -.8, .85))
_nv = drift(6, .83, 1.9, 3.1) * _alive; _sq = np.clip(drift(7, .61, 1.37), 0, 1) * _alive      # a nervous eye never holds one width
def feel(u): return at(FEEL[0], u), at(FEEL[1], u)
def blink(u, *ts): return max([float(np.interp(u - a, [0, .045, .07, .15 + .03 * (i % 2)], [0, 1, 1, 0])) * h for i, (a, h) in enumerate(ts)] + [0])
def scuffs(o, u):
    P = []
    for n, (i, a, b, y, d) in enumerate(PACE):
        q = ring(i, y or 0., d or (0, 0)) if y is not None else feet(b)[0][i]; s = 1.6 if a > 6.7 else .8; k = u - b; debris(o, "peb", u, b - .02, 26, q + V(0, .12, 0), (0, 1.5 * s, 1.2 * (a > 7)), (.9 * s, .7, .9 * s, .06), 15, .024, 1500 + n, life=.8, tint=(1., .72, .48))
        if 0 < k < .9: P.append((q + V(0, .15 + .3 * k, 0), .28 + .9 * s * k ** .6, (.98, .72, .48), .55 * s * (1 - k / .9) ** 1.5, 1.2))
    return P
def fallen(u):
    """From the blow to the last of the slide."""
    B0, f0, sw = stance(min(u, HIT)); x, z = X(u), Z(u); d = u - HIT; g = HS(x, z, 2.); gt = HT(x, z)
    y = key(u, (HIT, B0[1, 3]), (HIT + .22, HS(*[X(HIT + .22), Z(HIT + .22)], 2.) + 6.0), (HIT + .62, HS(X(HIT + .62), Z(HIT + .62), 2.) + 4.7), (FALL, HS(X(FALL), Z(FALL), 2.) + 4.3)) if u < FALL else 0.
    if u >= FALL: y0 = HS(X(FALL), Z(FALL), 2.) + 4.3; ge = HT(X(DOWN), Z(DOWN)) + .78; w = (u - FALL) / (DOWN - FALL); y = y0 + (ge - y0) * w ** 1.9 if u < DOWN else gt + .78 + .42 * np.sin(np.pi * np.clip((u - DOWN) / .42, 0, 1)) - .10 * key(u, (DOWN + .4, 0), (DOWN + 1.5, 1))
    pit = flow(u, (HIT, .28), (HIT + .16, .46), (HIT + .55, .30), (FALL, .55), (DOWN, .98), (DOWN + .30, .30), (DOWN + .8, .30), (DOWN + 1.7, -.16)); roll = flow(u, (HIT, 0), (HIT + .2, -.14), (HIT + .6, .10), (FALL, .10), (DOWN, -.16), (DOWN + .5, .10), (DOWN + 1.7, .10)); yaw = flow(u, (HIT, 0), (HIT + .3, .22), (FALL, .05), (DOWN + .4, .30), (DOWN + 1.7, .12))
    lie_ = key(u, (DOWN + .9, 0), (DOWN + 1.5, 1)); br = lie_ * (.035 * np.sin((u - DOWN) * 3.4) + .018 * np.sin((u - DOWN) * 7.9 + 1)); tryu = flow(u, (DOWN + 2.35, 0), (DOWN + 2.62, 1), (DOWN + 2.86, -.25), (DOWN + 3.1, 0)); tw_ = lie_ * sum(np.exp(-max(u - q, 0) * 9) * np.sin((u - q) * 31) * (u > q) for q in (DOWN + 1.72, DOWN + 2.05, DOWN + 2.9))
    y += br + .16 * max(tryu, -.1); pit += -.13 * tryu + .5 * br + .02 * tw_; roll += .05 * tryu + .03 * tw_; yaw += .05 * tryu
    B = T(x, y, z) @ Ry(yaw) @ Rx(pit) @ Rz(roll + .05 * np.sin(u * 31) * np.exp(-max(u - HIT, 0) * 3)); W = T(x, 0, z) @ Ry(yaw); f = []
    def gr(p, up=0.): return V(p[0], HT(p[0], p[2]) - .09 + up, p[2])
    catch = {0: (HIT + .04, HIT + .32, V(-1.7, 0, 6.6)), 1: (HIT + .26, HIT + .60, V(2.3, 0, 5.4))}      # it throws two feet out to save itself
    for i in range(4):
        sx, sz = HIP[i]; rest = gr(pt(W, sx * (6.6 + .5 * (i == 0)), 0, LP[3] - .8 * (i == 1))) if i < 2 else gr(pt(W, sx * (6.0 + .7 * (i == 3)), 0, LP[4] + 1.0 * (i == 2)))
        if i < 2:
            a, b, h = catch[i]; q1 = gr(V(X(b), 0, Z(b)) + h); k = seg(u, a, b); q = mix(f0[i], q1, ease(k)) + V(0, 1.7 * np.sin(np.pi * k) * (1 if k > 0 else 0), 0) if u < b else q1
            c = key(u, (FALL - .30 + .16 * i, 0), (DOWN + .12, 1)); q = mix(q, rest, c) + V(0, (1.0 if i == 0 else .7) * np.sin(np.pi * c), 0)
        else:
            c = key(u, (HIT + (.10 if i == 2 else .34), 0), (HIT + (.62 if i == 2 else .86), 1)); fly = pt(W, sx * 5.4, 0, -6.6); fly[1] = max(y + 1.4 + .5 * (i == 2), HT(fly[0], fly[2])); dn = key(u, (DOWN - .30, 0), (DOWN + .22 + .14 * (i == 3), 1, "in")); q = mix(mix(f0[i], fly, c), rest, dn); q[1] = max(q[1], HT(q[0], q[2]) - .09)
        f.append(q)
    return B, f, [.5] * 4
RL = [2.4, 1., 2.4, 1., .8, .8]      # how the thigh plates roll clear of the body when it lies among its legs
LP = [2., .8, 1.4, 4.4, -7.]      # how the legs splay: knees out, up, apart; feet ahead, behind
def legs_out(B, u):
    """Falling, the knees go up and wide in the world, not with the body, so nothing sweeps across it."""
    k = key(u, (HIT, 0), (HIT + .45, 1)); y = np.arctan2(B[0, 2], B[2, 2]); W = Ry(y)[:3, :3]; return [mix(A.pole(B, i, 1.25, 1.15, .6), W @ V(HIP[i][0] * LP[0], LP[1], HIP[i][1] * LP[2]), k) for i in range(4)]
def pose(u): return stance(u) if u < HIT else fallen(u)
def robot(o, u, **m):
    B, f, sw = pose(u); m = dict(dict(ant=2.0, bend=1.25, toes=[mix(.9, .15, s) for s in sw], wig=(.10 * np.sin(u * 5), .10 * np.sin(u * 5 + 1))), **m); keep = A.RA, A.RG, A.FA_, A.FG, A.FW_, A.RW; k_ = key(u, (HIT, 0), (HIT + .4, 1)); A.RA, A.RG, A.FA_, A.FG, A.FW_, A.RW = [mix(a, b, k_) for a, b in zip(keep, RL)]
    A.ROLLS[3] = -40 * key(u, (12.02, 0), (12.28, 1), (12.76, 1), (13.15, 0))      # tumbling, the hind legs pass each other instead of meeting
    try: fr, tips = strider(o, B, f, [1.] * 4, ONE, u * 2.2, poles=legs_out(B, u) if u > HIT else None, **m)
    finally: A.RA, A.RG, A.FA_, A.FG, A.FW_, A.RW = keep; A.ROLLS.clear()
    return B, f, fr


# ---- the storm ------------------------------------------------------------------------------------------------------------
def front(u): return key(u, (0, -330), (3.5, -235, "lin"), (5.4, -185, "lin"), (7.6, -88, "lin"), (HIT, 53, "lin"), (HIT + 2, 175, "lin"))
_r = np.random.default_rng(8); _J = _r.uniform(-1, 1, (64, 4))
def wall(u, n=(17, 13, 10), dens=1., xc=0., hs=1., zf=None):
    """A wall of rolling sand a hundred metres high: small hard billows at its foot, big ones above, leaning over."""
    zf = front(u) if zf is None else zf; L = []; k = 0
    for row, m in enumerate(n):
        for i in range(m):
            j = _J[k]; k += 1; w = (i - (m - 1) / 2) / m; R = (27, 44, 60)[row] * (1 + .28 * j[0]); y = (8, 52, 118)[row] * hs + 7 * j[1] + (row > 0) * 7 * np.sin(w * 5 + 1.3); roll = u * (.55, .32, .2)[row] + j[3] * 3
            p = (xc + w * (360, 470, 560)[row] + 7 * j[2], y + 2.5 * np.sin(roll), zf + (0, -20, -52)[row] - 52 * (2 * w) ** 2 + 9 * j[3] + 3.5 * np.cos(roll)); c = ((.86, .55, .31), (.96, .66, .40), (.98, .72, .47))[row]; L.append((p, R, tuple(np.multiply(c, 1 + .10 * j[2])), (.30, .17, .11)[row] * dens, 1.0))
    if len(n) == 3 and n[0] == 17:      # the body of the storm behind its face, so no sky shows between the billows
        for i in range(7): w = (i - 3) / 7; L.append(((xc + w * 420, 34 * hs + 4 * np.sin(i * 2.1), zf - 52 - 52 * (2 * w) ** 2), 62, (.90, .60, .35), .16 * dens, .85))
    return L
FLASH = ((1.2, 70, 60, .5), (3.95, -60, 40, .8), (4.05, -50, 44, .5), (5.55, -70, 46, 1.2), (5.63, -66, 40, .8), (6.35, 52, 52, 1.5), (6.43, 48, 46, .8), (6.95, -14, 40, 1.9), (7.03, -10, 44, 1.1), (8.7, 60, 40, .75), (8.78, 56, 44, .45), (9.75, -46, 38, .40), (9.84, -42, 42, .22), (HIT + .9, 30, 34, .35))
def lightning(o, u, draw=True):
    zf = front(u)
    for k, (a, lx, ly, I) in enumerate(FLASH):
        if not a - .5 < u < a + .6: continue
        fl = np.exp(-max(u - a, 0) / .06) * (u >= a) * I; o.light((lx, ly, zf + 12), 13, V(.70, .80, 1.) * (300 * fl + 1e-4))
        if draw and fl > .05 and k % 2 == 1: bolt(o, (lx * .9 - 10, 82, zf + 10), (lx * .9 + 14, 0, zf + 22), 40 + k, .30, (24 * fl, 30 * fl, 42 * fl))
def air(u, s=0.):
    """Sky and air on the way from the clear morning to the inside of the storm."""
    m = lambda a, b: mix(np.asarray(a, float), np.asarray(b, float), s); return dict(sky=sky(SUN, m(SCOL, (11, 6.6, 3.4)), **{k: m(DAY[k], STORM[k]) for k in DAY}), frame=dict(FD, fogD=mix(.0009, .0100, s ** 1.5), fogCol=lst(m(FD["fogCol"], (.95, .62, .34))), fogAmb=lst(m(FD["fogAmb"], (.20, .165, .145))), wind=[8, 0, 60], fogNoise=.4 + .9 * s, fogScale=.040, fogMax=mix(900., 320., s)), grade=dict(GD, exposure=mix(1.02, 1.10, s), sat=mix(1.26, 1.20, s), contrast=mix(1.58, 1.70, s)))
def blow(o, e, u, T_, s, seed=5, n=4200): grit(o, e, u, T_, n, (30, 15, 34), (9, -1, 62), .030, seed, s); grit(o, e, u, T_, 1800, (60, 7, 60), (7, -.5, 50), .045, seed + 1, s)
def body(u, w, hs=1., dens=1., xc=0., zf=None, v=None, low=0., fine=1., soft=1.):
    """The storm as one body (its field lives in the shader), and the sand the wind drags along the ground."""
    z = front(u) - 30 if zf is None else zf; v = (front(u) - front(u - 1 / 60)) if v is None else v / 60
    w["frame"].update(storm0=[z, hs, .55 * dens, float(u)], storm1=[xc, v, fine, low], marchN=16., spare=[soft, 0.]); return w
def steps(o, u, n=22):
    """Sand thrown and breathed out by every foot that comes down."""
    P = []; run = u > 7.6
    for i, (o_, h) in enumerate(zip(OFF, HOME)):
        k = np.floor(float(np.interp(u, _u, _p)) + o_)
        for j in (k, k - 1):
            tl = float(np.interp(j - o_, _p, _u)); tm = float(np.interp(j - o_ + .3, _p, _u)); x, z = X(tm) + h[0], Z(tm) + h[1]; mv = np.interp(tl, _u, _v) > .8 and tl < HIT; q = V(x, HT(x, z) + .05, z); a = u - tl
            debris(o, "peb", u, tl if mv else 1e3, n, q, (0, 1.6 + 1.3 * run, .6 + 1.8 * run), (.9, .7, .9, .06), 15, .030, 700 + i * 7 + int(j) % 5, life=.9, tint=(1., .72, .48))
            if mv and 0 < a < 1.1: P.append((q + V(0, .15 + .3 * a, .8 * a), .30 + 1.1 * a ** .6, (.98, .72, .48), .75 * (1 - a / 1.1) ** 1.5, 1.2))
    return P


# ---- the shots --------------------------------------------------------------------------------------------------------------
@shot("onward", 0., 2.6, "macro")
def st1(o, t, T_):
    """Lighter by one fear. It sets off through the pebbles as if nothing could happen any more."""
    u = 16.0 + t; P = A.walk_path(u); z = P[2, 3]; g = A.G(0, z); C = 1.05; far = lambda x, z: max(z, float(A.edgeF(x)) + 1.1); f, sw = gait(A.walk_path, u, C, .60, OFF, [(-2.15, 5.4), (2.05, 5.4), (-2.3, -4.6), (2.2, -4.6)], 2.6, A.G, hold=far); b = np.sin(u / C * TAU * 2); s = np.sin(u / C * TAU); gl = flow(t, (.45, 0), (.85, 1), (1.35, .55), (1.62, .8), (1.95, 0)); jag = 1 + .38 * np.sin(t * 2.7 + .9) + .20 * np.sin(t * 6.9); sk = np.sin(u / C * TAU + .5) * jag
    B = alive(T(.36 * s * jag, g + 6.5 + .28 * b * jag, z + .18 * np.sin(u / C * TAU * 2 + 1.1) * jag) @ Ry(.07 * s + .42 * gl) @ Rx(.02 + .065 * np.sin(u / C * TAU * 2 - .6) * jag - .16 * gl) @ Rz(.085 * sk + .12 * gl), t, 8., .07, .014); bk = key(t, (1.62, 0), (1.70, 1), (1.82, 0))
    strider(o, B, f, [1.] * 4, ONE, u * 1.6, iris=.95, lid=(max(.20, bk), max(.10, .9 * bk)), ant=2.0, brow_=.16, bend=1.25, toes=[mix(.9, .15, q) for q in sw], wig=(.24 * np.sin(u / C * TAU * 2 - 1.2) * jag + .08 * np.sin(u * 7), .24 * np.sin(u / C * TAU * 2 - 1.7) * jag + .08 * np.sin(u * 6.3)), look2=(key(t, (.38, 0), (.45, .8), (.8, .5), (1.18, .35), (1.24, -.3), (1.40, -.2), (1.46, .6), (1.72, .4), (1.80, -.15), (2.1, 0)), .45 * gl))
    e = path3(t, [(0, (.9, g + 4.2, z + 12.0)), (2.6, (1.5, g + 4.5, z + 9.8))]); a = pt(B, 0, 0, 0) * V(1, 0, 1) + V(.1, g + 5.9, .8); A.elders(o); wisps_(o, (2, g + 5, z + 3), t, e); A.motes(o, V(3, g + 4, z + 5), t)
    return dict(cam=cam(e, a, 47, pt(B, 0, 0, .9), .035, shake=.005, t=t, f=1.6), sky=sky((-.62, .36, .58), A.SC2, **dict(A.EARLY, moonDir=(.36, .42, -1), moonR=.07)), frame=dict(A.FAB, fogH=30.), grade=dict(A.GB, exposure=1.02))
def wisps_(o, c, t, e): A.wisps(o, c, t, (11, 4, 11), 70, .5, eye=np.asarray(e, float))


@shot("out on the sand", 0., 2.4, "dunes")
def st2(o, u, T_):
    """The stones end and the sand begins. Behind it the horizon has grown a little too thick."""
    bk = key(u, (.9, 0), (.98, 1), (1.1, 0)); B, f, _ = robot(o, u, iris=.95, lid=(max(.18, bk), max(.10, .9 * bk)), brow_=.14, wig=(.24 * np.sin(float(np.interp(u, _u, _p)) * TAU * 2 - 1.2) + .08 * np.sin(u * 7), .24 * np.sin(float(np.interp(u, _u, _p)) * TAU * 2 - 1.7) + .08 * np.sin(u * 6.3)), look2=(key(u, (.3, .3), (.37, -.25), (.8, -.2), (.98, .5), (1.5, .4), (1.57, .0), (2.0, .1), (2.07, .6)), .25)); x, z = X(u), Z(u); g = HS(x, z)
    P = steps(o, u); relics(o); lightning(o, u, False); blow(o, (4, g + 3, z), u, T_, .05)
    ez = path3(u, [(0, (6.6, 0, 29.0)), (2.4, (5.2, 0, 38.0))]); e = V(ez[0], HT(ez[0], ez[2]) + mix(1.5, 1.9, u / 2.4), ez[2]); a = path3(u, [(0, (.7, g + 6.2, z + 1)), (2.4, (.9, g + 6.5, z + 0))]); w = body(u, air(u, .0), hs=.62, low=.35)
    return dict(cam=cam(e, a, 50, pt(B, 0, 0, 0), .018, shake=.004, t=u), **w, puffs=puffs(P))


@shot("tremor", 0., 1.1, "dunes")
def st3(o, t, T_):
    """A foot comes down. The sand around it goes on shaking by itself."""
    u = 2.20 + t; B, f, _ = robot(o, u); q = f[0]; x, z = X(9) * 0 + q[0], q[2]; P = steps(o, u)
    r = np.random.default_rng(3); n = 5200; an = r.uniform(0, TAU, n); d = .25 + 2.6 * r.random(n) ** .7; gx, gz = f3(u)[0] + np.cos(an) * d, f3(u)[2] + np.sin(an) * d; am = key(t, (.34, 0), (.44, 1), (.55, .4), (.63, 1.3), (.87, 1.0)); ph = (u * (7.5 + 3 * r.random(n)) + r.random(n)) % 1; h = am * (.05 + .22 * r.random(n) ** 2) * 4 * ph * (1 - ph); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; s = .006 + .019 * r.random(n) ** 3
    R_ = Rot.from_rotvec(r.normal(size=(n, 3)) * (1 + 0 * u)).as_matrix(); M[:, :3, :3] = R_ * s[:, None, None]; M[:, :3, 3] = np.stack([gx, np.array([HT(a, b) for a, b in zip(gx, gz)]) + s * .6 + h, gz], 1); o.many("peb", M, tint=(1., .74, .50))
    c = f3(u); e = c + V(1.7 - .15 * t, .62, 2.7 - .1 * t); e[1] = HT(e[0], e[2]) + .55; return dict(cam=cam(e, c + V(.1, .42, 0), 36, c + V(0, .12, .1), .022, shake=.004 + .010 * am, t=u, f=9.), **body(u, air(u), hs=.62, low=.35 + .3 * am), puffs=puffs(P))
def f3(u): x = X(3.2) + HOME[0][0]; q = feet(2.7)[0][0]; return q


@shot("what was that", 0., 2.7, "dunes")
def st4(o, t, T_):
    """It heard that. The feelers go up, the eye hunts, and slowly, not wanting to, it turns round."""
    u = 3.15 + t; al = key(u, (3.32, 0), (3.40, 1)); see = key(u, (4.9, 0), (5.3, 1)); rack = key(t, (1.30, 0), (2.2, 1)); tr = tremble(u, al * (.22 + .35 * see)); bk = blink(u, (3.335, 1.), (3.97, .85), (4.27, 1.)); lx, ly = eyes(u); w0, w1 = feel(u)
    B, f, _ = robot(o, u, iris=mix(.92, 1.06, al) - .20 * np.exp(-max(u - 3.34, 0) / .16) * al + .03 * at(_nv, u) + .02 * tr, lid=(max(mix(.20, .03, al), bk, .30 * at(_sq, u)), max(mix(.12, .03, al), .9 * bk, .34 * at(_sq, u))), brow_=.12 + .22 * al + .08 * at(_nv, u) + .10 * see, look2=(lx + .03 * tr, ly), wig=(w0 + .06 * tr + .1 * np.sin(u * 6) * (1 - al), w1 - .06 * tr))
    c0 = V(X(4.), HS(X(4.), Z(4.)) + 6.0, Z(4.)); c = c0 + .55 * (V(at(SHX, u - .07), at(HGT, u - .07) + .5, at(SHZ, u - .07))); e = c0 + .18 * (c - c0) + path3(t, [(0, (-.9, -.75, 5.6)), (1.4, (-1.5, -.60, 5.0)), (2.0, (-1.9, -.35, 6.0)), (2.7, (-2.3, .10, 7.6))]); a = c + path3(t, [(0, (.05, .12, .3)), (1.6, (0, .10, .2)), (2.7, (-.1, .75, .1))]); lightning(o, u, False); blow(o, e, u, T_, .10 + .25 * key(t, (1.2, 0), (2.7, 1))); relics(o)
    w = body(u, air(u, .05 * see), hs=.80, low=.55); P = scuffs(o, u); return dict(puffs=puffs(P or [(c0 - V(0, 50, 0), .1, (1, 1, 1), 0.)]), cam=cam(e, a, key(t, (0, 38), (1.5, 33), (2.7, 36)), mix(pt(B, 0, 0, .95), c0 + V(0, 0, -160.), rack ** 3), .030, shake=.004 + .004 * al, t=t, f=2.), **w)


@shot("the wall", 0., 2.6, "dunes")
def st5(o, t, T_):
    """What it heard."""
    u = 5.62 + t; tr = tremble(u, .6); tn = key(u, (6.72, 0), (6.98, 1)); lx, ly = eyes(u); w0, w1 = feel(u); bk = blink(u, (6.36, 1.), (6.96, .9)); B, f, _ = robot(o, u, iris=.60 + .35 * tn + .02 * tr, lid=(max(.02, bk), max(.02, .9 * bk)), brow_=.42, look2=(lx + .04 * tr, ly), wig=(w0 + .08 * tr, w1 - .08 * tr)); x, z = X(5), Z(5); g = HS(x, z)
    ex = path3(t, [(0, (.9, 0, 39.4)), (2.6, (.3, 0, 41.6))]); e = V(ex[0], HT(ex[0], ex[2]) + 1.7, ex[2]); a = path3(t, [(0, (.6, g + 8.6, z)), (1.6, (.5, g + 10.6, z)), (2.6, (.4, g + 9.0, z))]) + .22 * V(at(SHX, u - .1), at(HGT, u - .1), 0); relics(o); lightning(o, u); s = key(t, (0, .0), (2.6, .14)); blow(o, e, u, T_, .15 + .3 * t / 2.6); P = steps(o, u) + scuffs(o, u)
    return dict(cam=cam(e, a, 54, pt(B, 0, 0, 0), .012, shake=.004 + .004 * t, t=t, f=2.5), **body(u, air(u, s), hs=1.35, low=.8), puffs=puffs(P))


@shot("run for it", 0., 1., "dunes")
def st6(o, t, T_):
    """Every leg at once. It looks back, and should not have."""
    u = 7.80 + t; tr = tremble(u, .6); gl = key(u, (8.86, 0), (8.98, 1), (9.34, 1), (9.46, 0)); lx, ly = eyes(u); w0, w1 = feel(u); bk = blink(u, (8.38, .8), (8.83, 1.), (9.40, 1.), (10.08, .7)); jt = np.sin(float(np.interp(u, _u, _p)) * TAU * 2 - 1.2); B, f, _ = robot(o, u, iris=mix(.98, .60, gl) + .02 * tr, lid=(max(.03, bk), max(.05, .9 * bk)), brow_=.40, look2=(lx, ly), wig=(w0 + .20 * jt + .05 * np.sin(u * 21), w1 + .20 * np.sin(float(np.interp(u, _u, _p)) * TAU * 2 - 1.6) + .05 * np.sin(u * 23))); x, z = X(u), Z(u); g = HS(x, z); P = steps(o, u, 40); relics(o); lightning(o, u)
    ez = z + key(t, (0, 14.5), (2.8, 12.2)); ex = key(t, (0, .8), (2.8, -1.2)); e = V(ex, float(np.mean([HT(ex, q) for q in np.linspace(ez - 2, ez + 2, 9)])) + 2.0, ez); a = V(x + .4, g + mix(6.3, 6.0, t / 2.8), z); s = key(t, (0, .10), (2.8, .42)); blow(o, e, u, T_, .3 + .6 * t / 2.8)
    return dict(cam=cam(e, a, 54, pt(B, 0, 0, .5), .014, shake=.012, t=u, f=5.), **body(u, air(u, s), hs=1.2, low=1.), puffs=puffs(P))


@shot("it hits", 0., 1., "dunes")
def st7(o, t, T_):
    """The wall steps over it."""
    u = 10.42 + t; h = key(u, (HIT - .05, 0), (HIT + .18, 1)); B, f, _ = robot(o, u, iris=mix(1.0, .62, h), lid=(mix(.03, .55, h), mix(.05, .40, h)), brow_=mix(.4, 0, h), look2=(0, -.3), wig=(.35 + .5 * h + .12 * np.sin(u * 37), .35 + .5 * h + .12 * np.sin(u * 41))); P = steps(o, u, 40); relics(o); lightning(o, u, False)
    e = path3(t, [(0, (15.5, HT(15.5, 62) + 3.4, 62.5)), (.6, (15.0, HT(15., 63) + 3.4, 63.5)), (1.7, (14.2, HT(14.2, 66) + 3.2, 66.5))]); z = Z(u); a = V(X(u) + 1.2, mix(HS(0, 55) + 5.0, B[1, 3], .55 * key(t, (.6, 0), (1.7, 1))), z + 1.5); s = mix(.42, 1., h); blow(o, e, u, T_, 1., 5, 6500)
    for i in (0, 1): b = (HIT + .32, HIT + .60)[i]; q = pose(b)[1][i]; debris(o, "peb", u, b - .02, 120, q, (0, 2.4, 3.5), (1.4, 1.1, 1.6, .08), 16, .036, 800 + i, life=1.2, tint=(1., .72, .48))
    return dict(cam=cam(e, a, 47, pt(B, 0, 0, 0), .012, shake=.010 + .024 * h, t=u, f=6.), **body(u, air(u, s), dens=mix(1., .020, h ** .5), low=1., soft=1. - h), puffs=puffs(P))


@shot("into the dune", 0., 1., "dunes")
def st8(o, t, T_):
    """Over the crest, head first, and down the soft side until the sand stops it."""
    u = 11.78 + t; h = 1.; R0 = DOWN + 1.75; dz = key(u, (R0, 0), (R0 + .5, 1)); op = key(u, (R0 + .30, 0), (R0 + .62, .55), (R0 + .74, .0), (R0 + 1.0, .75)); sh = key(u, (DOWN - .2, 0), (DOWN - .05, 1)); lid = mix(.40, 1., sh) * (1 - op)
    B, f, _ = robot(o, u, iris=mix(.62, .80, op), lid=(lid, lid * .92), brow_=.05 + .25 * op, look2=(.3 * op, .5 * op), glow=mix(1., .55, dz) + .3 * op, wig=(.8 - .9 * dz + .10 * np.sin(u * 33) * (1 - .6 * dz), .8 - .6 * dz + .10 * np.sin(u * 37) * (1 - .6 * dz)))
    P = []; c = B[:3, 3]; v = float(np.interp(u, _u, _v)); on = u > DOWN
    for k in range(9):      # the spray it ploughs up on both sides
        ts = DOWN + .02 + .15 * k; a_ = u - ts; q = V(X(ts), HT(X(ts), Z(ts)) + .2, Z(ts)); I = np.interp(ts, _u, _v) / 8.6
        for s_ in (-1, 1): debris(o, "peb", u, ts, 260, q + V(s_ * .8, 0, .5), (s_ * 3.4 * I, 5.0 * I, 4.5 * I), (1.3, 1.5, 1.6, .10), 13, .034, 900 + 2 * k + s_, life=1.5, tint=(1., .72, .48))
        if 0 < a_ < 1.6: P.append((q + V(-.6 + 1.2 * (k % 2), .5 + .5 * a_, 1.0 + 1.6 * a_), .9 + 2.3 * a_ ** .6, (1.35, .98, .64), 2.0 * I * (1 - a_ / 1.6) ** 1.6, 1.1))
    heap(o, u)
    zc = Z(R0); xc = X(R0); e = path3(t, [(0, (xc + 3.4, HT(xc + 3.4, zc + 6.5) + 1.3, zc + 6.5)), (1.6, (xc + 3.3, HT(xc + 3.3, zc + 7.6) + 1.25, zc + 7.6)), (4.1, (xc + 2.1, HT(xc + 2.1, zc + 6.2) + 1.0, zc + 6.2))]); a = mix(c + V(.2, .6, .4), V(xc, HT(xc, zc) + 1.0, zc + .3), key(u, (DOWN + .3, 0), (R0 + .2, 1))); relics(o); s = mix(.80, .66, dz); blow(o, e, u, T_, mix(1., .7, dz), 5, 6000)
    return dict(cam=cam(e, a, key(t, (0, 58), (1.6, 48), (4.1, 37)), pt(B, 0, 0, .9), .022, shake=.012 * (1 - .75 * dz) + .03 * np.exp(-max(u - DOWN, 0) * 5) * on, t=u, f=5.), **body(u, air(u, s), hs=.62, dens=.30, zf=-4 + 5 * t, v=5., xc=6., low=1., soft=0.), puffs=puffs(P))
def lie(x, z, w=1.2):
    """A frame lying on the slope of the sand."""
    M = T(x, 0, z); a, b = (HT(x + w, z) - HT(x - w, z)) / (2 * w), (HT(x, z + w) - HT(x, z - w)) / (2 * w); M[1, 0], M[1, 2] = a, b; M[1, 3] = np.mean([HT(x + p, z + q) - a * p - b * q for p in (-w, 0, w) for q in (-w, 0, w)]); return M
def heap(o, u):
    """Sand banked up against it, and the two low walls of its furrow."""
    for k in range(14):
        ts = DOWN + .02 + .10 * k; z, x = Z(ts), X(ts)
        for s_ in (-1, 1): g = key(u, (ts, 0), (ts + .25, 1)); px, pz = x + s_ * (1.40 + .12 * np.sin(k * 1.7)), z - .1; o.add("sandberm", T(0, -.03, 0) @ lie(px, pz, .6) @ S(max((.95 + .18 * np.sin(k * 2.3 + s_)) * g, 1e-3)))
    g = key(u, (DOWN, 0), (DOWN + .35, .72), (DOWN + 1.75, 1)); x, z = X(u), Z(u); o.add("sandbank", T(0, -.05, 0) @ lie(x, z, 1.6) @ S(max(g, 1e-3)))
