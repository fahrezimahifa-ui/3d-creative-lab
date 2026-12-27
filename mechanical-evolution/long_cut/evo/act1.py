"""0-18 s. A mote wakes on a grain-of-sand plain; a crack in the rock is a canyon."""
from .direct import *
from .worlds import gA, edgeN, edgeF, GAP
G = lambda x, z: float(gA(x, z))
HIP = [(-1, 1), (1, 1), (-1, -1), (1, -1)]
def hip(B, i, w=PIV[0], y=PIV[1], z=.42): sx, sz = HIP[i]; return pt(B, sx * w, y, sz * z - .1)
def pole(B, i, up=1., out=1.2, fz=.75): sx, sz = HIP[i]; return B[:3, :3] @ V(sx * out, up, sz * fz)

DAWN = dict(zenith=(.10, .19, .36), horizon=(.95, .60, .38), haze=.018, hazeG=.80, ground=(.12, .09, .07), sunSize=.02, horizonPow=3.4, moonR=.052, moonDir=(-.36, .34, 1), moonLight=(1, .25, -.2), moonGain=.62)
FR = dict(fogCol=[.95, .80, .66], fogD=.0013, fogAmb=[.30, .33, .42], fogH=30., fogG=.72, fogMax=420., bounces=5)
EARLY = dict(DAWN, zenith=(.030, .130, .29), horizon=(.50, .62, .66), haze=.016, horizonPow=3.6)
FE = dict(FR, fogCol=[.90, .82, .70], fogD=.0042, fogAmb=[.10, .22, .30], fogH=5., fogG=.80, fogNoise=.8, fogScale=.35, bounces=6)
GE = dict(exposure=1.12, contrast=1.56, sat=1.24, gain=[1.02, 1.0, .97], lift=[.000, .004, .012], vig=.55, bloom=.085)
SUN1 = (.70, .54, -.26); SC1 = (18, 11.8, 6.6)
FW = dict(FE, fogD=.0021, fogH=16., fogNoise=.7, fogScale=.10, fogAmb=[.24, .25, .27]); FC = dict(FE, fogD=.0030, fogH=9., fogAmb=[.24, .25, .27])      # the same air, seen further
SUNW, SUNR, SUNE = (.69, .30, .55), (.24, .44, .80), (.70, .50, .30); SC2 = (17, 11.2, 6.2)
GR = dict(exposure=1.08, contrast=1.42, sat=1.26, gain=[1.03, 1.0, .95], lift=[.004, .003, .008], vig=.45)


ROLLS = {}      # leg -> degrees its knee rolls round the line from hip to foot, to keep clear of the shell
def rolled(p, h, f, a):
    if not a: return p
    d = np.asarray(f, float) - h; return Rot.from_rotvec(d / np.linalg.norm(d) * np.radians(a)).apply(p)
def small_leg(o, B, i, P, toes=.6, L1=.95, L2=1.25, up=1., rl=0.): return leg(o, hip(B, i), P, rolled(pole(B, i, up), hip(B, i), P, rl), L1, L2, toes=toes)


def wake(t):  # shared between the first two shots; seconds of film time
    lidu = key(t, (0, 1), (1.45, 1), (1.75, .72), (2.0, .72), (2.12, .95), (2.3, .22, "out"), (3.45, .22), (3.52, 1.), (3.62, .10), (4.55, .10), (4.61, 1), (4.70, .08)); lidl = key(t, (0, 1), (1.45, 1), (1.75, .80), (2.12, .95), (2.3, .12, "out"), (3.45, .12), (3.52, .95), (3.62, .06), (4.55, .06), (4.61, .95), (4.70, .05))
    iris = key(t, (0, 0), (1.5, .0), (2.25, .15), (2.5, 1.02, "snap"), (2.85, .72), (3.6, .85), (4.8, .95), (5.1, .6), (5.4, 1.)); glow = key(t, (0, .0), (1.2, .12), (1.45, .5), (2.4, 1.)); tick = sum(snap(t, a, a + .16) * d for a, d in ((.35, .16), (.62, .16), (.86, .16), (1.05, .20), (1.2, .22))) + max(t - 1.3, 0) * .55
    sh = lambda k: .06 * np.sin(t * 60 + k) * np.exp(-((t - 1.15) / .09) ** 2) + .05 * np.sin(t * 47 + k * 2) * np.exp(-((t - .66) / .06) ** 2); op = [0] + [sh(k) + key(t, (1.1, 0), (1.35 + .06 * k, .16, "snap"), (1.75, .05), (3.0, .05), (3.25 + .04 * k, .02), (3.8, .08)) for k in range(5)]; return lidu, lidl, iris, glow, tick, op


# where it wakes: seated on the pebbles, one foot braced on the stone beside it
X0, Z0, REST = .30, -12.50, 1.36
_TOP = np.load(__import__("os").path.join(__import__("os").path.dirname(__file__), "top.npz"))
def top(x, z, r=2):
    """Height of the stones themselves, not of the ground under them."""
    a, b = int(round((x - float(_TOP["x0"])) / float(_TOP["d"]))), int(round((z - float(_TOP["z0"])) / float(_TOP["d"]))); H_ = _TOP["H"]
    if not (r <= a < H_.shape[0] - r and r <= b < H_.shape[1] - r): return G(x, z)
    return float(np.sort(H_[a - r:a + r + 1, b - r:b + r + 1].ravel())[-6]) + .03
def nest(i, un=0.):
    sx, sz = HIP[i]; q = pt(T(X0, 0, Z0) @ Ry(.28), sx * (mix(1.62, 1.74, un) if sz > 0 else mix(1.72, 1.78, un) if sx > 0 else 1.95), 0, sz * (mix(1.22, 1.34, un) if sz > 0 else mix(.62, .66, un)))
    if i == 0: q = V(mix(-.42, -.50, un), 0, mix(-10.95, -10.85, un))
    q[1] = top(q[0], q[2]) if i == 0 else min(top(q[0], q[2]), G(q[0], q[2]) + .45); return q
# ---- 0 to 5.2 s: waking, getting up, finding the stone. One performance over two shots. -------------------------------------------
# As in the desert: intentions are sudden and uneven, every part follows with its own weight, nothing brakes to a stop in between.
_w = np.arange(-.3, 5.8, .005)
_pace = np.interp(_w, [0, 1.7, 2.05, 2.2, 2.4, 2.9, 3.3, 3.5, 3.7, 4.15, 4.3, 4.65, 4.9], [.56, .58, .85, .85, .58, .58, .70, .95, .68, .68, .85, .72, .60])      # heavy with sleep, quick only where it is startled or throws itself up
def pull(ks, f, d, add=None):
    tg = np.array([k[1] for k in ks], float)[np.clip(np.searchsorted([k[0] for k in ks], _w, "right") - 1, 0, None)]; tg = np.convolve(np.pad(tg, 6, "edge"), np.ones(13) / 13, "valid"); w = TAU * f * (_pace if f < 3 else np.ones(len(_w))); x, v = tg[0], 0.; out = np.empty(len(_w)); add = np.zeros(len(_w)) if add is None else add
    for i in range(len(_w)):
        for _ in range(2): v += (w[i] * w[i] * (tg[i] - x) - 2 * d * w[i] * v + add[i]) * .0025; x += v * .0025
        out[i] = x
    return out
def on(ch, t): return float(np.interp(t, _w, ch))
def wander(s, *f): return sum(np.sin(TAU * q * _w + s * 2.4 + 1.7 * i) / (i + 1) for i, q in enumerate(f)) / 1.6
CLICKS = ((.28, .5), (.46, .7), (.62, .8), (.80, 1.), (1.02, 1.2), (1.20, .9), (1.36, 1.2))      # the works catching, one tooth after another
_kick = sum(k * np.exp(-((_w - a) / .014) ** 2) for a, k in CLICKS); _alt = sum((-1) ** i * k * np.exp(-((_w - a) / .014) ** 2) for i, (a, k) in enumerate(CLICKS))
def shudder(t, a, b, hz): return np.interp(t, [a, a + .07, b - .13, b], [0, 1, .8, 0]) * np.sin(TAU * hz * (t - a))
_sh = shudder(_w, 1.74, 2.08, 7.) + 1.15 * shudder(_w, 3.96, 4.36, 6.6)
# tries, falls back; tries again; shakes the sleep off; the light hits it; looks left, right; gathers, stands, staggers, shakes, turns to the stone
wHY = pull([(-1, 1.34), (.12, 1.29), (.44, 1.47), (.70, 1.32), (.90, 1.60), (1.06, 1.24), (1.34, 1.58), (1.58, 1.40), (1.74, 1.46), (2.10, 1.66), (2.26, 1.40), (2.46, 1.52), (2.66, 1.42), (2.84, 1.30), (3.10, 1.38), (3.26, 1.27), (3.44, 1.88), (3.70, 1.60), (4.00, 1.62), (4.18, 1.50), (4.34, 1.78), (4.62, 1.58), (4.92, 1.44), (5.2, 1.54)], 2.5, .50, 15 * _kick)
wPI = pull([(-1, .26), (.10, .33), (.44, .10), (.70, .27), (.90, -.06), (1.06, .36), (1.34, -.10), (1.58, .16), (1.74, .22), (2.09, -.34), (2.28, -.06), (2.46, -.14), (2.66, .02), (2.84, .22), (3.10, .06), (3.28, .22), (3.45, -.28), (3.70, -.05), (4.02, .08), (4.34, -.07), (4.64, .10), (4.92, .26)], 2.2, .50, -11 * _kick)
wRO = pull([(-1, .02), (.12, .05), (.44, -.10), (.70, .07), (.90, -.14), (1.06, .15), (1.34, -.10), (1.56, .13), (1.74, 0), (2.12, .06), (2.42, .19), (2.64, -.17), (2.86, .05), (3.28, -.03), (3.46, .12), (3.68, -.22), (3.92, .06), (4.32, .12), (4.60, -.24), (4.94, -.20)], 2.0, .45, 14 * _alt) + .10 * _sh
wYA = pull([(-1, .30), (.90, .42), (1.06, .22), (1.34, .20), (1.58, .38), (1.76, .30), (2.42, -.04), (2.66, .58), (2.92, .30), (3.46, .38), (3.68, .16), (3.92, .32), (4.18, .22), (4.30, .70), (4.46, 1.10), (4.64, 1.38), (4.94, 1.30)], 2.1, .58) + .08 * np.interp(_w, [1, 6], [1, 1]) * np.roll(_sh, 6)
wSX = pull([(-1, 0), (.52, .05), (.70, -.03), (.90, .10), (1.06, -.08), (1.34, .07), (1.58, -.06), (2.09, 0), (2.42, -.15), (2.64, .16), (2.84, 0), (3.46, .08), (3.66, .20), (3.86, -.06), (4.20, -.02), (4.30, .32), (4.46, .60), (4.80, .46), (4.96, .62)], 1.8, .55)
wSZ = pull([(-1, 0), (.52, -.05), (.70, .05), (.90, -.10), (1.06, .13), (1.34, -.10), (1.6, .03), (2.09, -.26), (2.27, .02), (2.46, -.06), (2.84, .06), (3.06, -.10), (3.34, -.10), (3.46, -.24), (3.66, -.10), (3.86, .04), (4.30, .26), (4.46, .50), (4.78, .40), (4.94, .62)], 1.8, .55)
_aw = np.interp(_w, [.2, .9], [.3, 1]); wHY += .016 * _aw * wander(1, 1.15, 2.3, .43); wPI += .014 * _aw * wander(2, .9, 2.1, 3.3); wRO += .016 * _aw * wander(3, .7, 1.7, 2.9); wHY = 1.29 + np.logaddexp(0, (wHY - 1.29) * 30) / 30      # the stones are in the way below
wEX = pull([(-1, 0), (2.34, -.9), (2.64, .85), (2.96, .1), (3.42, .1), (3.62, -.6), (3.90, .2), (4.20, 1.), (4.50, .75), (4.66, .2), (4.92, -.1)], 8.5, .80); wEY = pull([(-1, -.2), (2.12, .5), (2.36, .15), (2.58, .3), (2.80, -.7), (3.02, .2), (3.42, .6), (3.60, -.3), (3.92, 0), (4.16, -.25), (4.66, -.5), (4.90, -.8)], 8., .80)
_ac = lambda ch: np.convolve(np.pad(np.gradient(np.gradient(ch, .005), .005), 10, "edge"), np.ones(21) / 21, "valid")
_md = [(-1, 0), (.90, -.12), (1.34, -.30), (1.58, .1), (2.09, -.62), (2.30, -.15), (2.62, -.4), (2.84, .3), (3.45, -.5), (3.70, .1), (4.16, -.45), (4.60, -.1), (4.92, .35)]
wFE = [np.clip(pull([(a + dt, v * k) for a, v in _md], 2.4 * r, .24, np.clip(_ac(.45 * wSZ + sg * 1.0 * wYA - .5 * wHY), -75, 75)), -.95, .85) for dt, k, r, sg in ((0., 1., 1., 1), (.045, .92, 1.13, -1))]
def dawn_body(t): return T(X0 + on(wSX, t), G(0, -12) + on(wHY, t), Z0 + on(wSZ, t)) @ Ry(on(wYA, t)) @ Rx(on(wPI, t)) @ Rz(on(wRO, t))
def dawn_eye(t):
    """lids, opening, glow, wheels, shell"""
    lu = key(t, (.80, 1), (.96, .90), (1.14, 1), (1.30, 1), (1.50, .56), (1.60, .58), (1.80, 1), (2.03, 1), (2.14, .02), (2.22, .02), (2.36, .30), (2.52, .05), (2.56, .05), (2.67, 1), (2.70, 1), (2.90, .06), (3.10, .16), (3.36, .16), (3.50, .02), (3.92, .06), (4.08, .92), (4.24, .92), (4.44, .03), (5.2, .10)); ll = key(t, (1.30, 1), (1.50, .70), (1.60, .72), (1.80, 1), (2.03, 1), (2.14, .02), (2.22, .02), (2.36, .24), (2.52, .04), (2.56, .04), (2.67, .95), (2.70, .95), (2.90, .04), (3.92, .05), (4.08, .85), (4.24, .85), (4.44, .02), (5.2, .05))      # one real blink, as it looks across; the rest is sleep, light and sand
    ir = key(t, (1.30, 0), (1.50, .22), (2.06, .25), (2.18, 1.06, "snap"), (2.34, .70), (2.60, .84), (2.84, 1.0), (3.4, .70), (3.5, 1.04), (4.0, .80), (4.36, .62), (4.62, 1.04), (5.2, .82)); gl = key(t, (.2, 0), (.5, .10), (.9, .30), (1.4, .55), (2.1, .75), (2.2, 1.)); tk = sum(snap(t, a, a + .13) * .20 * k for a, k in CLICKS) + max(t - 1.36, 0) * .75
    j = on(np.abs(_sh), t); op = [0] + [on(wOP[k], t) + .09 * j * (.5 + .5 * np.sin(t * 50 + 2 * k)) for k in range(5)]; return lu, ll, ir, gl, tk, op
wOP = [np.clip(pull([(-1, 0), (.90 + .02 * k, .07), (1.06, .01), (1.36 + .03 * k, .11), (1.62, .04), (2.10 + .025 * k, .22), (2.34, .05), (2.84, .01), (3.45 + .03 * k, .20), (3.72, .07), (4.36 + .03 * k, .17), (4.62, .08)], 3.6 + .3 * k, .32, 14 * _kick), 0, .32) for k in range(5)]
FEND = T(X0 + .52, 0, Z0 + .47) @ Ry(1.30)
def dawn_feet(t):
    """Every footfall by hand: scrabbling, standing up, catching itself, turning; the last one already goes for the stone."""
    out = []
    for i in range(4):
        sx, sz = HIP[i]; n0, n1 = nest(i, 0.), nest(i, 1.); e = pt(FEND, sx * 1.76, 0, sz * 1.34); e[1] = top(e[0], e[2])
        def by(dx, dz): q = n1 + V(dx, 0, dz); q[1] = top(q[0], q[2]) if i == 0 else min(top(q[0], q[2]), G(q[0], q[2]) + .45); return q
        L = {0: [(3.03, 3.27, n1), (4.42, 4.68, e)], 1: [(.92, 1.10, by(-.22, .16)), (1.40, 1.60, n0), (2.70, 2.90, by(-.10, -.12)), (3.14, 3.36, n1), (3.56, 3.76, by(.20, .22)), (4.20, 4.46, e)], 2: [(1.46, 1.64, by(.05, -.12)), (2.86, 3.08, n0), (3.36, 3.58, n1), (3.74, 3.92, by(-.18, -.16)), (4.54, 4.80, e)], 3: [(1.96, 2.14, by(-.12, .10)), (3.24, 3.46, n1), (3.66, 3.86, by(.34, -.06)), (4.30, 4.56, e)]}[i]
        q, air = n0, 0.
        for a, b, to in L:
            x = float(np.clip((t - a) / (b - a), 0, 1))
            if x <= 0: continue
            k = 1 - (1 - x) ** 2.1; far = np.linalg.norm(to - q); out_ = nrm(V(sx, 0, sz * .6)) * .30 * min(far, 1.) * np.sin(np.pi * x); air = np.sin(np.pi * x ** .8) if x < 1 else 0.; q = mix(q, to, k) + out_ + V(0, (.16 + .34 * min(far / 1.2, 1)) * air, 0)
        if i == 0 and t > 4.96: x = ease((t - 4.96) / .5); q = mix(q, V(STONE[0, 3] - .15, STONE[1, 3] + .95, STONE[2, 3] + .1), .8 * x); air = min(4 * x, 1)
        out.append((q, air))
    return out
def dawn(o, t):
    B = dawn_body(t); lu, ll, ir, gl, tk, op = dawn_eye(t); j = on(np.abs(_sh), t)
    core(o, B, ir, (lu, ll), gl, tk, op, brow_up=max(op[1] * .8, 0) + .10 * key(t, (2.05, 0), (2.2, 1)) + .10 * j, look2=(on(wEX, t), on(wEY, t))); spill(o, B, gl * ir, t)
    for a_, n_ in ((.92, 90), (1.36, 80), (1.80, 160), (2.10, 60), (3.46, 110), (4.02, 260)): shed(o, B, t, a_, n_)
    st = key(t, (3.0, 0), (3.6, 1))
    for i, (f, air) in enumerate(dawn_feet(t)): leg(o, hip(B, i), f, rolled(pole(B, i, mix(.45, 1., st) if i < 2 else mix(.55, .8, st)), hip(B, i), f, key(t, (3.48, 0), (3.58, 30), (3.76, 30), (3.92, 0), (4.24, 0), (4.40, 24), (4.62, 24), (4.95, 0)) if i == 0 else 0.), .95, 1.25, toes=mix(mix(.35, .6, st), .15, air))
    e2 = flow(t, (1.98, 0), (2.25, .55), (2.9, .45), (3.36, .55), (3.62, 1.)); antennae(o, B, L=mix(.75, 1.2, e2), up=mix(.25, .95, e2), bend=(mix(1.9, .65, e2), mix(.3, .2, e2)), wig=(on(wFE[0], t) * mix(.5, 1, e2), on(wFE[1], t) * mix(.5, 1, e2))); stone(o); return B, j
def loose(t, k): return V(*[k * np.mean([on(ch, t + q) for q in np.linspace(-.45, .45, 9)]) for ch in (wSX, wHY, wSZ)])      # the operator follows late, and not all the way
@shot("wake", 0, 3.0, "macro")
def s1(o, t, T_):
    g = G(0, -12); B, j = dawn(o, t); motes(o, V(X0, g + 1.45, Z0), t); m = loose(t, .35) - V(0, .35 * 1.42, 0)
    e = path3(t, [(0, (X0 + 1.00, g + 1.40, Z0 + 2.25)), (1.4, (X0 + .88, g + 1.44, Z0 + 2.80)), (2.1, (X0 + .74, g + 1.44, Z0 + 3.35)), (3, (X0 + .62, g + 1.42, Z0 + 3.75))]); a = V(X0 + .16, g + 1.42, Z0 + .5) + m + V(key(t, (0, .16), (2.2, .0)), .06, 0)
    return dict(cam=cam(e, a, key(t, (0, 29), (3, 34)), pt(B, .12, 0, .86), .036, shake=.0022 + .004 * j, t=t), sky=sky(SUN1, SC1, **EARLY), frame=FE, grade=dict(GE, fade=key(t, (0, 0), (.42, 1.)), exposure=key(t, (0, .95), (2.0, 1.12), (2.12, 1.30), (2.5, 1.12))))


def spill(o, B, g, t):
    """The eye lights what is in front of it."""
    if g > .01: o.light(pt(B, 0, -.05, 1.25), .10, AMBER * 26 * g); o.light(pt(B, 0, .1, .30), .10, AMBER * 7 * g)
def shed(o, B, t, t0, n):
    """Sand that settled on the shell overnight slides off when it moves."""
    for s, sd in ((-1, 0), (1, 1)): debris(o, "peb", t, t0, n, pt(B, s * .55, .95, .1), (s * .5, .25, .5), (.42, .10, .45, .22), 7.5, .020, 200 + sd + int(t0 * 10), life=1.1, tint=(1.1, .85, .6), drag=.6)
def motes(o, c, t, n=420):
    r = np.random.default_rng(12); p = r.uniform(-1, 1, (n, 3)) * [3.6, 1.8, 3.6]; ph = r.uniform(0, 6.28, (n, 3)); p = p + .16 * np.sin(ph + t * r.uniform(.4, 1.3, (n, 3))) + V(-.10, .05, .06) * t; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; s = .0035 + .008 * r.random(n) ** 3
    for i in range(3): M[:, i, i] = s
    M[:, :3, 3] = p + c + V(.4, .5, 1.4); o.many("drop", M, mat=FOAM, tint=(1, .86, .62))
STONE = T(2.72, G(2.72, -11.42) + .375, -11.42) @ Ry(.6) @ Rx(.12)
STONE_R = Ry(.6) @ Rx(.12); SSEED = .48
def stone(o, W=None): o.add("stone", STONE if W is None else W, seed=SSEED, ds=1.6)


def wisps(o, c, t, R=(8., 2.6, 8.), n=46, size=.42, seed=5, v=(-.55, .10, .28), eye=None, glow=1.):
    """Clockwork seeds on the morning air, each with an ember at its heart."""
    r = np.random.default_rng(seed); R = np.asarray(R, float); u = r.random((n, 3)); ph = r.random((n, 4)) * TAU; sz = size * (.45 + 1.0 * r.random(n) ** 2)
    for k in range(n):
        f = (u[k] + np.asarray(v) * t / (2 * R)) % 1; p = np.asarray(c, float) + (f - .5) * 2 * R + V(.25 * np.sin(t * .9 + ph[k, 0]), .16 * np.sin(t * 1.3 + ph[k, 1]), .25 * np.cos(t * .8 + ph[k, 2])); s = sz[k] * float(np.clip(np.minimum(f, 1 - f).min() * 9, .001, 1))
        if eye is not None: s *= float(np.clip((np.linalg.norm(p - eye) - 1.3) / 1.2, .001, 1))
        X = T(*p) @ Rx(.35 * np.sin(t * 1.1 + ph[k, 0])) @ Rz(.25 + .3 * np.sin(t * .9 + ph[k, 3])) @ Ry(t * (.5 + u[k, 0]) + ph[k, 1]) @ S(s); o.add("wispf", X, tint=(1., .93, .82)); o.add("wispb", X); o.add("lamp", X @ T(0, -1.06, 0) @ S(.085), tint=(7. * glow, 2.7 * glow, .55 * glow))
def abyss(o):
    """Far below there is a floor, not a sky."""
    for k in range(5): o.add("chunk", T(-70 + 35 * k, -66 - (k % 2), 4) @ Ry(k * 1.3) @ S(34, 7, 30), seed=.1 * k, ds=30.)
    for x in (-78, 82): o.add("chunk", T(x, -37, 4) @ S(16, 42, 26), seed=.6, ds=30.)      # where it ends
def elders(o):
    """What stands on the horizon before we know what it is."""
    for n_, x, z, r_, up_, yw, ln, sp in (("g60", 16, 118, 44, .34, .18, -.10, .2), ("g40", -44, 150, 40, .05, -.5, .2, .4), ("g60", -96, 18, 30, .30, 1.35, .14, .1), ("g60", -92, -66, 40, .22, .95, -.12, .3)): o.add(n_, T(x, G(x, z) + up_ * r_, z) @ Ry(yw) @ Rx(ln) @ Rz(sp) @ S(r_, r_, r_), mat=RUST, ds=r_ * .7)


@shot("first steps", 3.0, 5.7, "macro")
def s2(o, t, T_):
    t = t + 3.0; g = G(0, -12); B, j = dawn(o, t); motes(o, V(X0, g + 1.3, Z0), t); m = loose(t, .45)
    e = path3(t, [(3.0, (3.7, g + .78, -7.8)), (4.2, (4.35, g + .94, -7.9)), (5.7, (4.75, g + 1.10, -8.2))]); a = V(X0 + .28 + m[0] * 1.3 + key(t, (4.2, 0), (5.2, .30)), g + .70 + m[1], Z0 + m[2])
    elders(o); wisps(o, (0, g + 2.6, -13.5), t, (7, 2.2, 7), 34, .34, eye=np.asarray(e))
    return dict(cam=cam(e, a, 33, pt(B, .1, .1, .7), .040, shake=.003 + .004 * j, t=t), sky=sky(SUN1, SC1, **EARLY), frame=FE, grade=GE)


from . import hand
def frame_(z, x): z = nrm(z); x = nrm(np.asarray(x, float) - z * np.dot(x, z)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = x, np.cross(z, x), z; return M
HG = frame_((.063, -.990, .125), (.882, -.003, -.471)); HG[:3, 3] = STONE[:3, 3] - HG[:3, 2] * .298 - HG[:3, 0] * .006 - HG[:3, 1] * .019      # the palm at the moment of the grip
_GRIP = []
def grip():
    if not _GRIP: _GRIP.append(hand.grip(np.linalg.inv(HG) @ STONE))
    return _GRIP[0]
TREL = 6.10      # the stone leaves the hand
# ---- the stone and the throw, one performance: reaches, unsure; closes its fingers; tugs it out and rocks back; tips its head at it, leans in, leans away,
# weighs it; its eye finds the gap before its body does; goes back over its hind legs and throws with all of itself, and has to catch itself after.
_k = np.arange(-.6, 7.6, .005)
def spring(ks, f, d, add=None, pace=None):
    tg = np.array([k[1] for k in ks], float)[np.clip(np.searchsorted([k[0] for k in ks], _k, "right") - 1, 0, None)]; tg = np.convolve(np.pad(tg, 6, "edge"), np.ones(13) / 13, "valid"); w = TAU * f * (np.ones(len(_k)) if pace is None else pace); x, v = tg[0], 0.; out = np.empty(len(_k)); add = np.zeros(len(_k)) if add is None else add
    for i in range(len(_k)):
        for _ in range(2): v += (w[i] * w[i] * (tg[i] - x) - 2 * d * w[i] * v + add[i]) * .0025; x += v * .0025
        out[i] = x
    return out
def kt(ch, t): return float(np.interp(t, _k, ch))
_kp = np.interp(_k, [0, 1.0, 1.18, 1.35, 1.7, 3.1, 3.4, 4.6, 5.0, 5.62, 5.76, 6.0, 6.3], [.60, .62, 1.0, .9, .56, .56, .66, .60, .62, .70, 1.25, 1.1, .70])
def roam(s, *f): return sum(np.sin(TAU * q * _k + s * 2.4 + 1.7 * i) / (i + 1) for i, q in enumerate(f)) / 1.6
kHY = spring([(-1, 1.50), (.05, 1.58), (.42, 1.46), (.85, 1.52), (1.10, 1.40), (1.24, 1.80), (1.52, 1.58), (1.92, 1.68), (2.24, 1.56), (2.66, 1.72), (3.04, 1.62), (3.42, 1.76), (3.86, 1.70), (4.24, 1.82), (4.66, 1.72), (4.94, 1.62), (5.26, 1.50), (5.60, 1.42), (5.76, 1.86), (6.02, 1.52), (6.36, 1.66)], 2.0, .55, pace=_kp) + .012 * roam(1, .9, 1.9, .43)
kPI = spring([(-1, .24), (.05, .14), (.40, .34), (.85, .26), (1.08, .38), (1.24, -.06), (1.52, .16), (1.90, .06), (2.22, .26), (2.64, -.04), (3.02, .14), (3.36, -.02), (3.86, -.10), (4.22, .02), (4.62, -.09), (4.94, .08), (5.24, -.14), (5.58, -.30), (5.76, .22), (6.04, .26), (6.36, .02)], 1.9, .55, pace=_kp) + .010 * roam(2, .8, 1.7, 2.6)
kRO = spring([(-1, -.18), (.05, -.08), (.44, -.24), (.86, -.12), (1.08, -.18), (1.24, .06), (1.52, -.06), (1.90, .18), (2.36, .10), (2.64, -.15), (3.04, -.06), (3.40, .07), (3.90, -.06), (4.30, .08), (4.68, -.02), (5.24, .13), (5.60, .18), (5.76, -.10), (6.12, .06)], 1.7, .52, pace=_kp) + .012 * roam(3, .6, 1.4, 2.3)
kYA = spring([(-1, 1.28), (.05, 1.16), (.46, 1.28), (.86, 1.20), (1.24, 1.00), (1.56, 1.06), (1.94, .88), (2.34, 1.06), (2.66, .92), (3.06, .98), (3.30, .74), (3.52, .50), (3.86, .28), (4.26, .36), (4.64, .26), (5.24, .22), (5.58, .18), (5.76, .50), (6.10, .28)], 1.8, .60, pace=_kp)
kSZ = spring([(-1, .02), (.40, .06), (1.08, .04), (1.24, -.14), (1.54, -.02), (2.22, .07), (2.64, -.10), (3.04, .02), (3.46, -.06), (3.88, .10), (4.26, .02), (4.64, .08), (4.96, .02), (5.28, -.18), (5.58, -.28), (5.76, .30), (6.06, .40), (6.50, .22)], 1.7, .58, pace=_kp)
kSX = spring([(-1, .06), (.42, .09), (.86, .02), (1.08, .06), (1.24, -.12), (1.54, -.02), (1.92, .06), (2.30, .02), (2.64, -.08), (3.10, .02), (3.86, -.04), (4.28, .06), (5.26, -.08), (5.76, .10), (6.20, .04)], 1.6, .58, pace=_kp)
kBOB = spring([(-1, 0), (1.95, .05), (2.10, -.04), (2.30, .06), (2.46, -.03), (2.66, .02), (2.95, 0)], 2.4, .5); kTURN = spring([(-1, 0), (1.40, .30), (1.86, .52), (2.40, .80), (2.72, 1.)], 1.5, .85)      # the stone, weighed and turned over in two goes
def take_body(t):
    """The robot's body through the whole take."""
    return T(X0 + .52 + kt(kSX, t), G(0, -12) + kt(kHY, t), Z0 + .47 + kt(kSZ, t)) @ Ry(kt(kYA, t)) @ Rx(kt(kPI, t)) @ Rz(kt(kRO, t))
kEX = spring([(-1, .5), (.30, .75), (.62, .40), (1.10, .55), (1.30, .2), (1.56, .8), (2.02, .55), (2.30, .9), (2.62, .55), (2.86, .85), (3.20, -.35), (3.56, .45), (3.80, -.50), (4.20, -.25), (4.56, -.45), (4.98, .25), (5.30, -.30), (5.76, 0)], 6.5, .85); kEY = spring([(-1, -.7), (1.30, -.45), (1.56, -.75), (2.30, -.60), (2.86, -.75), (3.20, .05), (3.56, -.55), (3.80, .15), (4.56, .25), (4.98, -.35), (5.30, .25), (5.9, .05)], 6.5, .85)      # it finds the gap, looks back at the stone, looks again
RLA = -45
def take_feet(t):
    """The three it stands on."""
    F1, F2 = T(X0 + .52, 0, Z0 + .47) @ Ry(1.30), T(X0 + .52, 0, Z0 + .47) @ Ry(.50); r = {}
    def at_(F, i, dx=0., dz=0.): sx, sz = HIP[i]; q = pt(F, sx * (1.76 if F is F1 else 1.72), 0, sz * 1.34) + V(dx, 0, dz); q[1] = top(q[0], q[2]); return q
    L = {1: [(1.26, 1.50, at_(F1, 1, -.14, -.10)), (3.22, 3.56, at_(F2, 1)), (4.34, 4.58, at_(F2, 1, .06, .16)), (5.00, 5.28, at_(F2, 1, -.10, -.20)), (5.74, 5.94, at_(F2, 1, .16, .38)), (6.16, 6.36, at_(F2, 1, .20, .16))],
         2: [(1.86, 2.10, at_(F1, 2, -.08, .08)), (3.74, 4.06, at_(F2, 2)), (5.22, 5.46, at_(F2, 2, -.14, -.12)), (5.92, 6.14, at_(F2, 2, .06, .26))], 3: [(2.58, 2.80, at_(F1, 3, .06, -.12)), (3.46, 3.80, at_(F2, 3)), (4.68, 4.90, at_(F2, 3, .10, -.10)), (6.02, 6.24, at_(F2, 3, .04, .18))]}
    for i, l in L.items():
        q, air, (sx, sz) = at_(F1, i), 0., HIP[i]
        for a, b, to in l:
            x = float(np.clip((t - a) / (b - a), 0, 1))
            if x <= 0: continue
            k = 1 - (1 - x) ** 2.0; far = np.linalg.norm(to - q); air = np.sin(np.pi * x ** .85) if x < 1 else 0.; q = mix(q, to, k) + V(0, (.12 + .34 * min(far / 1.1, 1)) * air, 0)
        r[i] = (q, air)
    return r
def take_hand0(t):
    # wrist: comes down open, waits for the fingers, takes the weight, lifts and turns the stone into the sun
    up = key(t, (1.18, 0), (1.95, 1)); pull = key(t, (1.06, 0), (1.16, .012), (1.24, .05)) if t < 1.24 else .05; dn = key(t, (-.35, 0), (.16, .70), (.34, .60), (.66, 1)); W = HG.copy(); W[:3, 3] += V(-.26, .62, .10) * (1 - dn) + V(.09 * np.sin(t * 7.1 + .5), 0, .07 * np.sin(t * 5.3)) * (1 - dn); tw = (1 - dn) * .5
    H = W @ Rz(tw) @ Rx(.18 * (1 - dn)); lift = V(.16, .60, -.10) * up + V(0, 1, 0) * (pull * (1 - up) + kt(kBOB, t)); q = kt(kTURN, t); H = T(*lift) @ T(*H[:3, 3]) @ Rot4(V(0, 1, 0), 1.25 * q) @ Rot4(V(.57, 0, -.82), -.34 * up) @ T(*-H[:3, 3]) @ H
    return H @ T(.004 * np.sin(t * 41) * np.exp(-max(t - 1.0, 0) * 5) * (t > 1.0), 0, 0)
def take_hand(t):
    """Until 3.2 the hand keeps to the stone; after that it is carried by the body, and swings like a sling."""
    if t <= 3.2: return take_hand0(t)
    L = np.linalg.inv(take_body(3.2)) @ take_hand0(3.2); p0 = L[:3, 3].copy(); R0 = L.copy(); R0[:3, 3] = 0; R0 = mlerp(R0, frame_((0, -1, 0), L[:3, 0]), key(t, (3.2, 0), (5.05, 1)))
    p = path3(t, [(3.2, p0), (3.75, mix(p0, HP[0], .42) + V(0, .13, .06)), (4.40, HP[0]), (4.78, HP[0] + V(.06, -.15, .02)), (5.02, HP[0] + V(-.10, .10, .0)), (5.42, HP[1]), (5.80, HP[2] + V(0, -.03, -.06)), (5.97, HP[3]), (TREL, HP[4]), (6.20, HP[5]), (6.40, HP[6]), (6.9, HP[7])])
    a = float(path3(t, [(3.2, (0,)), (4.40, (.22,)), (4.78, (.12,)), (5.02, (.55,)), (5.42, (2.3,)), (5.80, (HA[0] + .05,)), (5.97, (HA[1],)), (TREL, (HA[2],)), (6.20, (HA[3],)), (6.40, (1.2,)), (6.9, (.5,))])[0])
    return take_body(t) @ T(*p) @ Rx(-a) @ R0
HP = [V(-.20, -.10, 1.75), V(-1.25, .40, 1.15), V(-1.55, .95, .10), V(-1.45, 1.02, .38), V(-1.52, 1.20, .98), V(-1.45, 1.22, 1.28), V(-1.15, .92, 1.55), V(-.60, -.10, 1.75)]; HA = (3.80, 3.50, 2.85, 2.15)
GS = 9.5; _FL = []
def flight(u):
    """The stone in the air, seconds after it left the hand: over the lip, against the far wall, down into the dark."""
    if not _FL:
        S0 = take_hand(TREL) @ np.linalg.inv(HG) @ STONE; p = S0[:3, 3]; zw = 9.0; v = V(1.3, 5.3, 8.7); uh = (zw - p[2]) / v[2]; ph = p + v * uh - V(0, .5 * GS * uh * uh, 0); _FL.append((S0, v, uh, ph, V(.7, .8, -2.5)))
    S0, v, uh, ph, v2 = _FL[0]; w = min(u, uh); q = S0[:3, 3] + v * w - V(0, .5 * GS * w * w, 0); sp = 6.5 * w
    if u > uh: a = u - uh; q = ph + v2 * a - V(0, .5 * GS * a * a, 0); sp += 13. * a
    M = Rot4(V(.9, .25, -.35), sp) @ np.block([[S0[:3, :3], np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]]); M[:3, 3] = q; return M
def take(o, t):
    """One performance, shared by the close-up and the throw."""
    g = G(0, -12); A = grip(); up = key(t, (1.18, 0), (1.95, 1)); tn = key(t, (3.2, 0), (4.45, 1)); wd = key(t, (5.02, 0), (5.72, 1), (5.9, 1), (6.03, 0)); th = key(t, (5.86, 0), (6.06, 1)); B, H = take_body(t), take_hand(t); a0 = hand.OPEN; Q = np.zeros((4, 3)); rel = key(t, (TREL - .035, 0), (TREL + .05, 1))
    for k in range(4):
        d = (.0, .05, .10, .03)[k]; c = [clicks(t, .50 + d + .14 * j, .74 + d + .14 * j, 3, .22) for j in range(3)]; Q[k] = mix(a0 + (A[k] - a0) * c, a0, rel); Q[k][0] += -.05 * np.sin(t * 5 + k) * (1 - c[0]) * (t < .5)
    S_ = STONE if t < .99 else H @ np.linalg.inv(HG) @ STONE if t < TREL else flight(t - TREL); stone(o, S_)
    # it looks at the stone, blinks, and then its gaze climbs slowly to what lies ahead
    lx, ly = kt(kEX, t), kt(kEY, t); li = key(t, (0, .10), (.9, .22), (1.18, .24), (1.32, .02), (1.9, .05), (2.24, .26), (2.60, .22), (2.74, .04), (3.16, .04), (3.26, 1), (3.29, 1), (3.46, .03), (4.5, .03), (5.0, .12), (5.62, .34), (5.76, .30), (5.90, .0)); l2 = key(t, (0, .05), (.9, .14), (1.32, .02), (2.24, .20), (2.60, .16), (2.74, .03), (3.16, .03), (3.26, .95), (3.29, .95), (3.46, .02), (5.0, .06), (5.62, .24), (5.90, .0))      # one blink, as it lets go of the stone with its eye
    hand.draw(o, H, Q); wr = pt(H, 0, 0, -.105); core(o, B, key(t, (0, .95), (.9, .62), (1.5, .62), (2.0, 1.0), (3.6, .95), (4.35, .55), (4.6, 1.02, "snap"), (5.7, .75), (6.1, 1.04)), (li, l2), 1., 6.6 + t * .55 + 1.5 * wd, rattle(t, .3 + wd), .10 + .22 * up + .15 * tn - .30 * wd + .2 * th, look2=(lx, ly)); spill(o, B, 1., t); motes(o, V(2.6, g + .9, -11.), t)
    ft = take_feet(t)
    for i in range(4):
        sx, sz = HIP[i]
        if i == 0: leg(o, hip(B, 0), wr, mix(V(.1, 1., .55), B[:3, :3] @ V(-1.3, .35, -.35), tn), .95, 1.25, foot=False); continue
        f, air = ft[i]
        small_leg(o, B, i, f, up=1. if i < 2 else .8, toes=mix(.65, .2, air), rl=key(t, (0, RLA), (.90, -25), (1.14, 22), (1.5, 22), (2.2, 0)) if i == 2 else 0.)
    wh = whip(take_body, t); e2 = flow(t, (4.3, 0), (4.6, 1)); antennae(o, B, L=1.2, up=.95 - .5 * wd + .1 * e2, bend=(.65 + .1 * np.sin(t * 3) - .45 * e2 + .9 * wd - .6 * th, .2), wig=(.16 * np.sin(t * 7) * (1 - up) + .1 + wh[0], .12 * np.sin(t * 6 + 1) * (1 - e2) + wh[1]))
    c0 = STONE[:3, 3] - V(0, .075, 0); debris(o, "peb", t, .62, 40, c0 - V(0, .16, 0), (0, .35, .1), (.35, .25, .35, .25), 7, .016, 410, life=.8); debris(o, "peb", t, 1.16, 90, c0 + V(-.04, .02, .06), (-.05, .1, .1), (.12, .10, .12, .7), 6, .013, 411, life=1.3, tint=(1.1, .9, .65)); elders(o); return B, H, S_


STAY = [(3.1, (4.42, G(0, -12) + 1.16, -10.02)), (4.7, (4.62, G(0, -12) + 1.30, -9.62)), (5.9, (4.78, G(0, -12) + 1.42, -9.30))]; STAYA = [(3.1, (2.36, G(0, -12) + 1.00, -11.38)), (4.7, (1.55, G(0, -12) + 1.72, -11.50)), (5.9, (1.40, G(0, -12) + 2.02, -11.35))]
@shot("the stone", 100., 104.7, "macro")
def s2b(o, t, T_):
    """It finds something it can hold; then it understands that something is missing ahead."""
    g = G(0, -12); B, H, _ = take(o, t); c0 = STONE[:3, 3] - V(0, .075, 0)
    e = path3(t, [(0, (4.45, g + .66, -9.95)), (1.1, (4.32, g + .62, -10.0)), (2.0, (4.56, g + .98, -9.92)), *STAY]); a = path3(t, [(0, c0 + (-.10, .20, 0)), (1.0, c0 + (-.08, .12, 0)), (2.0, c0 + (-.34, .84, -.04)), *STAYA])
    wisps(o, (0, g + 2.6, -13.5), t + 5.2, (7, 2.2, 7), 34, .34, eye=np.asarray(e)); fo = mix(pt(H, 0, .05, .24), pt(B, .1, 0, .9), key(t, (3.3, 0), (3.9, 1)))
    return dict(cam=cam(e, a, key(t, (0, 31), (1.0, 30), (2.0, 35), (3.1, 32), (4.7, 37)), fo, key(t, (1.2, .030), (2.0, .020)), shake=.0022, t=t), sky=sky(SUN1, SC1, **EARLY), frame=FE, grade=dict(GE, exposure=1.14))


@shot("the gap", 110., 111.8, "macro")
def s2c(o, t, T_):
    """What it sees: the ground stops."""
    abyss(o); g = G(0, -6); e = path3(t, [(0, (.75, g + 1.75, -9.4)), (.9, (.45, g + 2.8, -6.6)), (1.8, (.15, g + 4.6, -3.4))]); a = path3(t, [(0, (.9, g + 1.0, 0)), (.9, (.7, g - .6, 1.6)), (1.8, (.5, g - 5.6, 4.6))]); elders(o); motes(o, V(1., g + 1.6, -5.), t); wisps(o, (0, g + 2.4, 3), t, (11, 3.6, 9), 60, .42, eye=np.asarray(e))
    return dict(cam=cam(e, a, key(t, (0, 44), (1.8, 50)), mix(V(1., g, -.6), V(1., g - 3., 8.6), key(t, (.6, 0), (1.4, 1))), .035, shake=.003, t=t), sky=sky(SUN1, SC2, **EARLY), frame=FC, grade=dict(GE, exposure=.98, sat=1.28))


@shot("the throw", 104.9, 109.85, "macro")
def s2d(o, t, T_):
    """Same place, same eye. It throws the stone to ask the question, and we go with it."""
    abyss(o); g = G(0, -12); t = t + 4.9; B, H, S_ = take(o, t); u = t - TREL; f = lambda x: flight(max(x, 0))[:3, 3]; _, _, uh, ph, _ = (flight(0), _FL[0])[1]
    kE = [*STAY[1:], (TREL + .08, V(4.72, g + 1.55, -9.20)), (TREL + .42, f(.42) + V(2.25, -.30, -1.9)), (TREL + .85, f(.85) + V(1.25, .25, -2.7)), (TREL + 1.35, f(1.35) + V(.55, 1.35, -2.9)), (TREL + uh, V(ph[0] + .50, ph[1] + 3.0, 5.3)), (TREL + uh + .6, V(ph[0] + .45, ph[1] + 1.3, 4.5)), (TREL + uh + 1.6, V(ph[0] + .40, ph[1] + .5, 4.1))]; e = path3(t, kE)
    k = key(t, (TREL - .10, 0), (TREL + .20, 1)); a = mix(path3(t, STAYA), f(u + .03) if u < uh else mix(f(u), ph - V(0, 1.2, 1.), .25 * key(u - uh, (.5, 1), (1.2, .4))), k); c0 = ph
    debris(o, "peb", t, TREL + uh, 70, ph + V(0, 0, .15), (.2, 1.4, -2.6), (1.3, 1.3, .9, .03), GS, .055, 420, life=2.2, tint=(1.15, .9, .65)); debris(o, "peb", t, TREL + uh + .05, 90, ph + V(0, -.1, .2), (0, -.3, -.7), (.5, .5, .3, .6), GS, .035, 421, life=2.2, tint=(1.15, .9, .65))
    wisps(o, (0, g + 2.6, -13.5), t + 5.2, (7, 2.2, 7), 34, .34, eye=np.asarray(e)); h = u - uh; pf = [((ph[0], ph[1] - .2 - .4 * h, ph[2] - .15 - .5 * h), .55 + 1.9 * h ** .6, (1.0, .80, .56), .34 * min(h / .05, 1) * np.exp(-h * 1.7))] if h > 0 else None
    fo = mix(pt(B, .1, 0, .9), S_[:3, 3], k); return dict(cam=cam(e, a, key(t, (4.9, 37.5), (TREL, 39), (TREL + .5, 44), (TREL + uh, 46), (9.85, 40)), fo, key(t, (TREL, .020), (TREL + .4, .030)), shake=.003 + .010 * key(t, (TREL, 0), (TREL + .2, 1), (TREL + uh, .5)), t=t, f=2.5), sky=sky(SUN1, SC1, **EARLY), frame=dict(mlist(FE, FC, k), fogAmb=mix(np.asarray(mlist(FE, FC, k)['fogAmb']), V(.055, .045, .045), key(u, (uh - .6, 0), (uh + 1.0, 1))).tolist()), grade=dict(GE, exposure=mix(1.14, 1.04, k)), puffs=puffs(pf) if pf else None)
def mlist(a, b, k): return {n: (mix(np.asarray(a[n], float), np.asarray(b[n], float), k).tolist() if np.ndim(a[n]) else a[n] if a[n] == b[n] else mix(a[n], b[n], k)) for n in a}


def Rot4(ax, a): M = np.eye(4); M[:3, :3] = Rot.from_rotvec(np.asarray(ax, float) / np.linalg.norm(ax) * a).as_matrix(); return M
OX, OL = .90, 1.6
SW = 1.0      # it swerves round the boulder at the brink
PD, T1 = .50, 11.72      # a walking pace, and the moment it stands at the lip
def run_path(t): z = key(t, (6.4, -11.6), (6.9, -11.25, "in"), (11.22, -2.20, "lin"), (T1, -1.85, "out")); return T(.9 * np.sin(z * .45) * np.clip(-z / 9, 0, 1) + OX * ease((-z - 8.2) / OL) + SW * ease((z + 7.4) / 3.8), 0, z)
OFFS = (0, .5, .5, 0)
def kicks(o, t, T0, n=16):
    """Gravel and dust thrown back by the last few footfalls."""
    L = []
    for i, of in enumerate(OFFS):
        k0 = int(np.floor(T0 / PD + of))
        for k in range(k0 - 2, k0 + 1):
            tm = (k - of) * PD; P = run_path(tm); v = (run_path(tm + .04)[2, 3] - P[2, 3]) / .04; w = float(np.clip(v / 3.2, 0, 1)); q = pt(P, HIP[i][0] * 1.72, 0, HIP[i][1] * 1.32); q[1] = G(q[0], q[2]) + .10
            debris(o, "peb", t if w > .05 else -9., tm, n, q, (HIP[i][0] * 1.1, 1.5, -.3), (.30, .45, .55, .05), 11, .055, 300 + (k * 7 + i) % 97, life=.95)
            a = t - tm
            if w > .05 and 0 <= a < .9: L.append(((q[0], q[1] + .12 + .35 * a, q[2] - .35 * a), .30 + 1.3 * a ** .6, (.92, .76, .54),   .45 * w * (1 - a / .9) ** 1.5))
    return L
def rattle(t, mv): return [0] + [.07 + .04 * mv * np.sin(t / .15 * np.pi + k * 1.9) + .03 * mv * np.sin(t * 47 + k * 2.3) for k in range(5)]
def runner(o, t, extra=0.):
    P = run_path(t); q = run_path(t + .05); d = q[:3, 3] - P[:3, 3]; mv = np.clip(np.linalg.norm(d) / .10, 0, 1); dy = run_path(t + .12)[:3, 3] - run_path(t - .12)[:3, 3]; yaw = np.arctan2(dy[0], dy[2] + .02) * ease(np.linalg.norm(dy) / .3); pa = lambda s: run_path(s) @ Ry(yaw); x, _, z = P[:3, 3]; ph = t / PD * np.pi
    gather = flow(t, (6.10, 0), (6.44, 1), (6.80, 0)); jag = 1 + .40 * np.sin(t * 2.9 + .4) + .22 * np.sin(t * 7.3); B = alive(T(x + .06 * np.sin(ph) * mv * jag, G(x, z) + 1.44 + .115 * (abs(np.sin(ph)) * jag + .25 * np.sin(2 * ph + .6)) * mv - .11 * gather, z + .05 * np.sin(2 * ph + 1.1) * mv * jag) @ Ry(yaw + .05 * np.sin(ph) * mv) @ Rx(.07 * mv + .075 * np.cos(2 * ph - .6) * mv * jag - .06 * gather) @ Rz(.075 * np.sin(ph + .4) * mv * jag), t, 3., .02, .016); f, _ = gait(pa, t, PD, .56, OFFS, [(a * 1.72, b * 1.32) for a, b in HIP], .50, G); return B, f, mv



@shot("the world", 5.7, 8.0, "macro")
def s3(o, t, T_):
    t0_ = T_; t = t + 5.7; B, f, mv = runner(o, t); lookup = flow(t, (5.62, .0), (5.95, .34), (6.32, .27), (6.62, 0)); B = B @ Rx(-lookup) @ Rz(flow(t, (5.70, 0), (6.0, .20), (6.30, .10), (6.6, 0))) @ Ry(flow(t, (5.75, 0), (6.05, .16), (6.38, -.14), (6.7, 0))); ir_ = key(t, (5.7, .55), (6.05, 1.04, 'snap'), (6.6, .85)); core(o, B, ir_, (.08, .05), 1., t * 6, rattle(t, mv), .1 + .3 * key(t, (5.75, 0), (6.0, 1), (6.4, 1), (6.55, 0))); spill(o, B, ir_, t); kk = kicks(o, t, t0_)
    for i in range(4): small_leg(o, B, i, f[i], up=1. if i < 2 else 1.6, rl=-22. if i == 2 else 0.)
    antennae(o, B, L=1.2, up=.9 + .2 * np.sin(t * 21) * mv, bend=(.6 + .4 * mv, .2), wig=np.array((.12 * np.sin(t * 9), .12 * np.sin(t * 8 + 1))) + whip(lambda q: runner(None, q)[0], t)); g = G(0, -12)
    e = path3(t, [(5.7, (-1.7, g + .75, -16.2)), (6.6, (-2.2, g + 2.0, -18.8)), (8.0, (-3.4, g + 7.0, -28.0))]); a = path3(t, [(5.7, (-.2, g + 1.9, -8)), (6.6, (-.4, g + 4.2, -2)), (8.0, (-.8, g + 5.6, 6))])
    elders(o); wisps(o, (-1, g + 4.5, -10), t, (13, 4.2, 17), 95, .50, eye=np.asarray(e))
    return dict(cam=cam(e, a, key(t, (5.7, 38), (8, 50)), pt(B, 0, 0, 0), key(t, (5.7, .05), (8, .05)), shake=.003, t=t), sky=sky(SUNW, SC2, **EARLY), frame=FW, grade=dict(GE, exposure=.98, contrast=1.66, sat=1.40, lift=[-.004, -.001, .006]), puffs=puffs([(p, r * 1.5, c, d * 1.6) for p, r, c, d in kk]) if kk else None)


def footwork(t, start, plan, up=.10, far_=.34):
    """Feet that stand where they stood until they are lifted. plan: foot -> (lift, land, where)"""
    out = []
    for i in range(4):
        q, air = np.array(start[i], float), 0.
        for a, b, to in plan.get(i, ()):
            x = float(np.clip((t - a) / (b - a), 0, 1))
            if x <= 0: continue
            to = np.asarray(to, float); k = 1 - (1 - x) ** 2.0; d = np.linalg.norm(to - q); air = np.sin(np.pi * x ** .85) if x < 1 else 0.; q = mix(q, to, k) + V(0, (up + far_ * min(d / 1.1, 1)) * air, 0)
        out.append((q, air))
    return out
def lip(dx, z): return V(SW + dx, G(SW + dx, z), z)
# it sees the edge too late: sits back on its brakes, slides, tips out over nothing, throws itself back
_rp = np.interp(_k, [1.1, 1.3, 1.8, 2.1], [.8, 1.05, 1.0, .72])
rZ = spring([(-1, 0), (1.18, -.16), (1.44, .40), (1.80, -.34), (2.12, .02), (2.42, -.08)], 1.9, .52, pace=_rp); rY = spring([(-1, 0), (1.16, -.14), (1.40, .06), (1.62, -.08), (1.80, .20), (2.04, -.08), (2.36, .04)], 2.1, .52, pace=_rp)
rPI = spring([(-1, 0), (1.14, -.24), (1.40, .42), (1.78, -.28), (2.08, .16), (2.40, .06)], 1.9, .52, pace=_rp); rRO = spring([(-1, 0), (1.20, .10), (1.44, -.18), (1.66, .16), (1.90, -.12), (2.2, .07)], 1.8, .48, pace=_rp); rYA = spring([(-1, 0), (1.18, .16), (1.50, -.10), (1.84, .14), (2.2, -.05)], 1.7, .55, pace=_rp)
rEY = spring([(-1, -.05), (1.02, -.35), (1.46, -.85), (1.86, -.2), (2.10, -.75)], 7., .85); rEX = spring([(-1, 0), (1.46, .2), (1.86, -.3), (2.14, .25), (2.44, -.1)], 7., .85); BRK = 1.16; RUNR = {0: [(0, 0), (1.09, 0), (1.23, -45), (1.44, -48), (1.49, -60), (1.53, -58), (1.63, 0), (1.84, 0), (1.93, 30)], 1: [(1.60, 0), (1.73, -15), (1.86, 0)], 2: [(1.05, 0), (1.17, -15), (1.42, -15), (1.55, 0)]}
def run_body(u): B = runner(None, u + T1 - 1.70)[0]; return T(0, kt(rY, u), kt(rZ, u)) @ B @ Ry(kt(rYA, u)) @ Rx(kt(rPI, u)) @ Rz(kt(rRO, u))
def run_feet(u):
    if u < BRK: return [(q, 0.) for q in runner(None, u + T1 - 1.70)[1]]
    f0 = runner(None, BRK + T1 - 1.70)[1]
    q = footwork(u, f0, {0: [(1.17, 1.34, lip(-1.55, -1.02)), (1.82, 2.02, lip(-1.6, -1.35))], 1: [(1.25, 1.42, lip(1.6, -.98)), (1.70, 1.90, lip(1.65, -1.30)), (2.24, 2.46, lip(1.6, -1.0))], 2: [(1.33, 1.54, lip(-1.7, -3.0)), (2.04, 2.26, lip(-1.75, -3.35))], 3: [(1.42, 1.64, lip(1.7, -2.95)), (1.94, 2.14, lip(1.75, -3.3))]})
    sl = key(u, (1.36, 0), (1.72, .24)); return [(p + V(0, 0, sl if i < 2 and u < (1.82, 1.70)[i] else sl * (1 - key(u, ((1.82, 1.70)[i], 0), ((2.02, 1.90)[i], 1))) if i < 2 else 0), a_) for i, (p, a_) in enumerate(q)]      # the front feet plough on
@shot("run", 8.0, 10.5, "macro")
def s4(o, t, T_):
    """It runs, and there is no more ground."""
    abyss(o); u = t; t0_, t = T_ + T1 - 9.70, t + T1 - 1.70; B = run_body(u); mv = 1 - key(u, (1.1, 0), (1.5, 1)); fr = key(u, (1.30, 0), (1.46, 1)); core(o, B, key(u, (0, .85), (1.0, .85), (1.16, 1.04, "snap"), (1.9, .80), (2.2, .72)), (.05 + .16 * key(u, (1.12, 0), (1.2, 1), (1.4, 0)), .04), 1., t * 4, rattle(t, .5 * mv + .8 * fr * (1 - key(u, (1.7, 0), (2.2, .7)))), .12 + .28 * fr, look2=(kt(rEX, u), kt(rEY, u))); spill(o, B, 1., t); motes(o, B[:3, 3] * [1, 1, 0] + V(0, 0, -5.) + V(0, 0, .3 * B[2, 3]), t); kk = kicks(o, t, min(t0_, T1 - 1.70 + BRK), 26)
    for i, (f, air) in enumerate(run_feet(u)): small_leg(o, B, i, f, up=1. if i < 2 else 1.6, toes=mix(.6, .2, air), rl=(22. if i == 0 else 0.) + clear(RUNR, i, u))
    antennae(o, B, L=1.2, up=.85 + .10 * np.sin(t * 12) * mv, bend=(.45 - .5 * fr, .2), wig=whip(run_body, u, t0=0.)); g = G(SW, -1.8)
    for s_, z_, a_, n_ in ((-1.55, -.85, 1.30, 34), (1.6, -.80, 1.38, 34), (0., -.62, 1.52, 40), (.9, -.60, 1.74, 18)): debris(o, "peb", u, a_, n_, (SW + s_, g + .05, z_), (0, .6, 1.7), (.6, .35, .5, .25), 12, .065, 470 + n_ + int(s_ * 5), life=1.6)
    for s_, a_ in ((-1.55, 1.30), (1.6, 1.38), (0., 1.45)):
        h = u - a_
        if 0 < h < 1.2: kk.append(((SW + s_, g + .10 + .25 * h, -.95 + .5 * h), .30 + 1.2 * h ** .6, (.92, .76, .54), .55 * (1 - h / 1.2) ** 1.5))
    M_ = np.mean([run_path(t + q)[:3, 3] for q in np.linspace(-.35, .35, 9)], 0); yc = np.mean([G(run_path(t + q)[0, 3], run_path(t + q)[2, 3]) for q in np.linspace(-.5, .3, 9)]) + 1.44; x, z = M_[0], M_[2]; lx = key(u, (0, 0), (1.5, 1), (2.5, 1.25))      # the camera runs alongside, evenly; the robot does not
    e = V(x + mix(4.4, 4.1, lx), yc - .06 + .28 * lx, z + mix(3.2, 2.75, lx)); return dict(cam=cam(e, (x, yc - .12, z + mix(.2, .80, lx)), 40, pt(B, .4, 0, 0), .040, shake=.006, t=t, f=2.5), sky=sky(SUNR, SC2, **EARLY), frame=FC, grade=dict(GE, exposure=.87, sat=1.30), puffs=puffs(kk) if kk else None)


def brink_feet(o, B, k=0.):
    q = [V(SW - 1.6, 0, -1.0), V(SW + 1.6, 0, -.95), V(SW - 1.7, 0, -3.2), V(SW + 1.7, 0, -3.2)]
    for i, f in enumerate(q): f[1] = G(f[0], f[2]); leg(o, hip(B, i), f, rolled(pole(B, i, .8 if i < 2 else .5, 1.3), hip(B, i), f, 55. if i == 0 else 0.), .95, 1.25, toes=.2 if i < 2 else 1.)
DEEPR = {0: [(0, -95)], 1: [(0, -15)]}
def clear(tab, i, t):
    """How far this knee swings aside at this moment, so that nothing on the machine meets anything else."""
    k = tab.get(i); return 0. if not k else float(np.interp(t, [a for a, _ in k], [b for _, b in k]))
_dp = np.interp(_k, [0, 1.35, 1.45, 1.65, 1.85], [.62, .62, 1.1, 1.0, .62])
dLN = spring([(-1, .22), (-.08, .70), (.30, .40), (.58, .72), (.92, 1.05), (1.24, 1.22), (1.44, .02), (1.72, .50), (2.06, .98)], 1.8, .56, pace=_dp); dX = spring([(-1, .04), (-.08, .13), (.34, .02), (.66, .11), (.92, .03), (1.46, .08), (1.80, .14), (2.2, -.02)], 1.6, .55, pace=_dp); dY = spring([(-1, 0), (.9, -.05), (1.44, .22), (1.66, -.04), (2.0, 0)], 2.1, .5, pace=_dp)
dRO = spring([(-1, -.03), (-.08, .15), (.32, -.04), (.62, .10), (.92, -.12), (1.44, .13), (1.76, -.07), (2.10, .10)], 1.7, .5, pace=_dp); dYA = spring([(-1, 0), (-.08, .20), (.30, .02), (.60, .16), (.90, -.18), (1.44, .06), (1.80, .22), (2.2, .02)], 1.6, .55, pace=_dp)
def deep_body(t): L = kt(dLN, t); return T(SW + kt(dX, t), G(0, -1.8) + 1.27 - .06 * L + kt(dY, t), -1.88 + .24 * L) @ Rx(.05 + .44 * L) @ Ry(kt(dYA, t)) @ Rz(kt(dRO, t))
@shot("how deep", 112., 114.4, "macro")
def s4b(o, t, T_):
    """It creeps closer, leans out and looks down; a pebble goes; so, nearly, does it."""
    abyss(o); g = G(0, -1.8); B = deep_body(t); gulp = key(t, (1.42, 0), (1.52, 1)); wh = whip(deep_body, t); li = key(t, (0, .06), (.60, .06), (.71, 1), (.74, 1), (.92, .04))
    core(o, B, key(t, (0, .9), (.9, .62), (1.40, .6), (1.50, 1.05, "snap"), (2.2, .8)), (li, .9 * li), 1., 40 + t * 2, rattle(t, .3 + gulp), .2 + .25 * gulp, look2=(key(t, (.2, .3), (.7, -.3), (1.2, .1), (1.6, .3)), -.8)); spill(o, B, 1., t)
    F = footwork(t, [lip(-1.6, -1.22), lip(1.6, -1.18), lip(-1.7, -3.2), lip(1.7, -3.2)], {0: [(.16, .42, lip(-1.85, -.98)), (1.46, 1.64, lip(-1.70, -1.42)), (1.92, 2.20, lip(-1.6, -1.0))], 1: [(.62, .90, lip(1.55, -.86)), (1.52, 1.72, lip(1.72, -1.40)), (2.18, 2.44, lip(1.6, -1.0))], 2: [(1.60, 1.82, lip(-1.85, -3.42))], 3: [(.40, .64, lip(1.68, -2.95)), (1.74, 1.98, lip(1.75, -3.3))]})
    for i, (f, air) in enumerate(F): leg(o, hip(B, i), f, rolled(pole(B, i, .8 if i < 2 else .5, 1.3), hip(B, i), f, clear(DEEPR, i, t)), .95, 1.25, toes=mix(.3 if i < 2 else 1., .15, air))
    antennae(o, B, L=1.2, up=.9, bend=(mix(.35, .95, gulp), .2), wig=(.10 * np.sin(t * 6) + wh[0], .1 * np.sin(t * 5 + 1) + wh[1])); motes(o, V(SW, g - .6, 1.6), t); debris(o, "peb", t, .40, 26, (SW + .1, g - .05, -.55), (0, .3, .8), (.8, .25, .3, .5), 9.5, .075, 430, life=2.5); debris(o, "peb", t, 1.32, 60, (SW + 1.2, g - .05, -.55), (.1, .3, 1.0), (.5, .25, .4, .35), 9.5, .085, 431, life=2.5)
    c = t * 1.9 / 2.4; e = path3(c, [(0, (SW + 1.7, g + 3.0, -4.3)), (.95, (SW + 1.35, g + 3.9, -2.3)), (1.9, (SW + 1.05, g + 4.1, -.95))]); a = path3(c, [(0, (SW + .1, g - 1.2, 1.4)), (.95, (SW - .05, g - 8.0, 3.8)), (1.9, (SW - 1.5, g - 17.0, 5.2))]); return dict(cam=cam(e, a, key(c, (0, 50), (1.9, 58)), pt(B, 0, .4, .3), .012, shake=.004, t=t, f=2.), sky=sky(SUN1, SC2, **EARLY), frame=dict(FC, fogAmb=mix(V(*FC['fogAmb']), V(.07, .06, .06), key(c, (.4, 0), (1.5, 1))).tolist()), grade=dict(GE, exposure=.98, sat=1.28))


ZH = -.55; FA, FB, PA, PO = 1.4, 0., .8, 2.4
def dangling(t):
    """Falls at 10.1, hangs from its hind feet on the lip."""
    k = key(t, (10.05, 0), (10.42, 1, "in"), (10.6, .93), (10.8, 1)); sw = np.exp(-max(t - 10.4, 0) * 1.6) * np.sin((t - 10.4) * 7.5) * (t > 10.4); g = G(0, -1.8); B0 = T(SW, g + 1.25, -1.85) @ Rx(key(t, (9.3, .30), (9.6, .16), (9.8, .22), (10.0, .30))) @ Rz(key(t, (9.35, 0), (9.55, .25), (9.75, -.12))); B1 = T(.0, g - 1.35, 1.45) @ Rx(1.02 + .16 * sw) @ Rz(.16 * sw); return mlerp(B0, B1, k, (0, .25, .5)), sw


# feels for the other side, pats the air, thinks again, stretches further; the lip breaks under its good foot; it windmills; it goes
_tp = np.interp(_k, [0, 1.45, 1.58, 1.9, 2.1], [.62, .64, 1.15, 1.0, .9])
tZ = spring([(-1, 0), (-.10, -.14), (.26, .24), (.56, .06), (.86, -.06), (1.12, .42), (1.56, .16), (1.76, .02), (1.88, .62)], 1.8, .56, pace=_tp); tY = spring([(-1, 0), (-.10, .10), (.26, -.06), (.86, .10), (1.12, -.08), (1.54, -.34), (1.72, .14), (1.92, -.1)], 2.0, .52, pace=_tp); tX = spring([(-1, 0), (-.10, .14), (.86, -.06), (1.12, .16), (1.54, .26), (1.72, -.20), (1.90, .02)], 1.7, .55, pace=_tp)
tPI = spring([(-1, .20), (-.10, .06), (.26, .34), (.58, .20), (.86, .10), (1.12, .38), (1.54, .30), (1.68, -.30), (1.86, .72)], 1.9, .54, pace=_tp); tRO = spring([(-1, 0), (-.10, .16), (.28, -.10), (.86, .13), (1.12, -.08), (1.54, -.42), (1.72, .24), (1.90, -.06)], 1.8, .48, pace=_tp); tYA = spring([(-1, 0), (-.10, .10), (.86, -.14), (1.14, .16), (1.54, -.24), (1.74, .16), (1.95, 0)], 1.7, .55, pace=_tp)
SLIPR = {1: [(1.48, 0), (1.62, -15), (1.67, -15), (1.80, 0)], 3: [(0, 30)]}
tR = spring([(-1, 0), (.24, .80), (.46, .62), (.60, .86), (.82, .34), (1.08, 1.10), (1.30, .98), (1.42, 1.12), (1.60, .75)], 1.7, .60)
def slip_body(s_):
    g = G(0, -1.8); t = 8.05 + s_; k = key(t, (9.98, 0), (10.44, 1, "in"), (10.62, .93), (10.84, 1)); sw = np.exp(-max(t - 10.42, 0) * 1.3) * np.sin((t - 10.42) * 6.4) * (t > 10.42); B0 = T(SW + kt(tX, s_), g + 1.27 + kt(tY, s_), -1.85 + kt(tZ, s_)) @ Ry(kt(tYA, s_)) @ Rx(kt(tPI, s_)) @ Rz(kt(tRO, s_)); B1 = T(.07 * sw, g - 1.35, 1.45) @ Rx(1.02 + .20 * sw) @ Rz(.20 * sw); return mlerp(B0, B1, k, (0, .25, .5))
@shot("too wide", 9.25, 12.25, "macro")
def s5(o, t, T_):
    abyss(o); s_ = t; t = 8.05 + s_; B = slip_body(s_); g = G(0, -1.8); fall = key(t, (9.98, 0), (10.42, 1)); brk = key(s_, (1.50, 0), (1.62, 1)); li = key(s_, (0, .10), (.66, .10), (.77, 1), (.80, 1), (.98, .06), (1.40, .24), (1.50, .24), (1.58, 0)); wh = whip(slip_body, s_)
    core(o, B, key(s_, (0, .8), (1.46, .72), (1.58, 1.05, "snap")), (li, .8 * li if li > .3 else .0), 1., t * 2, [0] + [.1 + .16 * max(fall, .6 * brk) * (.5 + .5 * np.sin(t * 31 + k)) for k in range(5)], key(s_, (0, .1), (1.4, .02), (1.6, .4)), look2=(key(s_, (0, 0), (.24, -.35), (.66, -.3), (.98, .2), (1.2, -.3), (1.5, -.2), (1.6, .8), (1.75, 0)), key(s_, (0, -.3), (.24, .05), (.82, -.6), (1.1, .1), (1.6, -.8), (1.8, .2))))
    spill(o, B, 1., t); motes(o, V(.6, g + 1.2, 1.6), t); fl = lambda s: V(.30 * np.sin(t * 17 + s), .22 * np.sin(t * 14 + s * 2), .30 * np.cos(t * 15 + s)) * max(fall, .55 * brk) * (1 - .6 * key(t, (10.5, 0), (11.0, 1)))
    r = max(kt(tR, s_), 0) if s_ > .06 else 0.; f0 = mix(lip(-1.6, -1.0), V(SW - 1.05, g + .12, .85), r) + V(0, .50 * np.sin(np.pi * min(r, 1) * .92), 0) + fl(0) * (1 - fall) * brk; f1 = lip(1.6, -.95); dr = key(s_, (1.50, 0), (1.70, 1, "in")); f1 = f1 + V(.10, -.85, .55) * dr + fl(2) * (1 - fall)
    f0 = mix(f0, pt(B, -1.6, -1.3, 1.5) + fl(0), fall); f1 = mix(f1, pt(B, 1.65, -1.3, 1.4) + fl(2), fall); f2, f3 = V(-1.0, G(-1.0, ZH - .6), ZH - .55), V(.9, G(.9, ZH - .5), ZH - .5); H2 = footwork(s_, [lip(-1.6, -1.), lip(1.6, -1.), lip(-1.7, -3.2), lip(1.7, -3.2)], {2: [(.90, 1.14, lip(-1.6, -2.85))], 3: [(.98, 1.22, lip(1.6, -2.8)), (1.60, 1.76, lip(1.95, -2.9))]}); f2 = mix(H2[2][0], f2, fall); f3 = mix(H2[3][0], f3, fall); wd = np.sin(np.pi * fall) * FA; f2 = f2 + V(-wd, .3 * wd, 0); f3 = f3 + V(wd * 1.9, .3 * wd, 0)
    d_ = f3 - hip(B, 3); n_ = np.linalg.norm(d_); f3 = hip(B, 3) + d_ / n_ * np.hypot(n_, 1.0 * key(t, (10.05, 0), (10.18, 1), (10.40, 1), (10.60, 0)))      # it swings past its own hip, never through it
    for i, f in enumerate((f0, f1, f2, f3)): leg(o, hip(B, i), f, rolled(pole(B, i, mix(PA if i == 0 else .8, .8, fall) if i < 2 else mix(.5, -.2, fall), mix(PO if i == 0 else 1.3, 1.3, fall) + (FB * wd if i > 1 else 0)), hip(B, i), f, clear(SLIPR, i, s_)), .95, 1.25, toes=.2 if i < 2 else 1.)
    antennae(o, B, L=1.2, up=mix(.9, .2, fall), bend=(mix(.6, -.9, fall), .2), wig=wh)
    for a_, n_, x_, z_, sz_ in ((.34, 14, -.5, -.6, .10), (1.12, 20, .6, -.6, .10), (1.50, 120, 1.55, -.72, .15), (1.56, 60, 1.7, -.85, .24), (1.92, 110, .1, -.7, .13)): debris(o, "peb", s_, a_, n_, (SW + x_, g - .1, z_), (0, .5, 1.2), (.6 if a_ > 1.4 else .3, .5, .6, .4), 13, sz_, 480 + n_, life=2.4)
    e = path3(s_, [(0, (3.2, g + 1.5, 6.6)), (1.5, (3.05, g + 1.2, 6.1)), (3.0, (3.4, g - .2, 6.9))]); a = path3(s_, [(0, (.8, g + .7, -1.2)), (1.55, (.75, g + .55, -.7)), (2.1, (.5, g + .1, .1)), (2.45, (.1, g - .9, .9)), (3.0, (0, g - 1.1, 1.1))]); L = [((0, g - .6 - 2.5 * fall, .3), 1.2 + 2.2 * fall, (.80, .66, .52), .35 * fall * key(t, (10.1, 1), (11.05, .3)))]
    h = s_ - 1.50
    if h > 0: L.append(((SW + 1.6, g - .1 - .8 * h, -.5 + .4 * h), .35 + 1.3 * h ** .6, (.86, .70, .52), .50 * np.exp(-h * 1.6)))
    return dict(cam=cam(e, a, 40, pt(B, 0, 0, .6), .035, shake=.006 + .012 * brk * np.exp(-max(s_ - 1.6, 0) * 4) + .02 * fall * np.exp(-max(t - 10.2, 0) * 4), t=t, f=3.), sky=sky(SUNE, SC2, **EARLY), frame=FC, grade=dict(GE, exposure=.90, sat=1.28), puffs=puffs(L))


FAB = dict(FC, fogD=.0016, fogH=16., fogAmb=[.13, .13, .15])      # clear air over a deep drop
GB = dict(GE, exposure=1.0, sat=1.30, contrast=1.60)
def tremble(t, a=1.): return a * (.55 + .45 * np.sin(t * 2.1)) * (np.sin(t * 57) + .6 * np.sin(t * 83 + 1)) * .5
def dread(t):
    """An eye that cannot stop looking down: it darts away and is pulled back."""
    c = [(.0, 0., -.85), (.55, .35, -.80), (.95, -.40, -.75), (1.35, -.10, -.95), (1.75, .55, -.15), (2.05, 0., -.95)]; x = (t % 2.45); q = c[0]
    for a, b in zip(c, c[1:] + [(2.45, 0., -.85)]):
        if x >= a[0]: k = key(x, (b[0] - .10, 0), (b[0], 1)); q = (0, mix(a[1], b[1], k), mix(a[2], b[2], k))
    return q[1] + .03 * np.sin(t * 40), q[2] + .03 * np.sin(t * 47)
# ---- first adaptation: shell plates become thigh armour, stacked tubes become stilts ----------------------------------------
PLATE = {1: 1, 5: 0, 2: 3, 4: 2}      # petal -> leg
def ride(F, B, sz, ra=None, rw=None):
    """The armour rides on the outside of the knee, but rolls round the thigh rather than squeeze in between leg and body."""
    m = F[:3, 3] + F[:3, 2] * 1.3 - B[:3, 3]; m = m - F[:3, 2] * np.dot(m, F[:3, 2]); m = m / max(np.linalg.norm(m), .25); w = np.dot(F[:3, 1], m); n = F[:3, 0] * np.tanh(6 * np.dot(F[:3, 0], B[:3, 2])) * sz; ra = RA if ra is None else ra; rw = RW if rw is None else rw; q = float(ease(np.clip((rw - w) / RS, 0, 1))); return look(F[:3, 3], F[:3, 2], F[:3, 1] * np.cos(ra * q) + n * np.sin(ra * q))
RW, RS, RA, RG = .30, 1.0, 1.4, 1.; FG, FA_, FW_ = 1., 0., 0.
def strider(o, B, feet, ext, seat, spin, iris=.9, lid=(.1, .05), L=(5.3, 7.4), poles=None, ant=1.6, brow_=.1, unlock=None, bend=.9, wig=(0, 0), toes=(.6,) * 4, glow=1., extra=None, bolt=None, clamp=None, look2=(0, 0)):
    """ext[i]: telescopes of leg i; seat[p]: plate p has travelled from shell to thigh; unlock[p]: hinge swing before it leaves; bolt[p]: hinge bolts out; clamp[p]: its band closes on the thigh."""
    unlock = unlock or {p: 1. for p in PLATE}; fr = {}
    core(o, B, iris, lid, glow, spin, [0, 0, 0, .10, 0, 0], brow_, which=(3,), look2=look2)
    for i in range(4):
        L1, L2 = mix(.95, L[0], ext[i]), mix(1.25, L[1], ext[i] * .533 if ext[i] < .3 else .16 + (ext[i] - .3) * 1.2); p = rolled(poles[i] if poles else pole(B, i, bend, 1.15, .6), hip(B, i), feet[i], ROLLS.get(i, 0.)); F, Q, K = leg(o, hip(B, i), feet[i], p, L1, L2, r=mix(.085, .145, ext[i]), n=(5, 6), toes=toes[i], k=mix(1, 1.25, ext[i]), steady=True); fr[i] = (ride(F, B, RG) if i > 1 else ride(F, B, FG, FA_, FW_), Q, K)
    for p, i in PLATE.items():
        H_ = petal_frame(B, p, 0); A = petal_frame(B, p, unlock[p] * (1.9 if p in (1, 5) else 1.2)); rr = mix(.085, .145, ext[i]); C = armour(fr[i][0], rr); az = np.radians(AZ[p]); X = mlerp(A, C, ease(seat[p]), B[:3, :3] @ V(np.sin(az), np.cos(az), 0) * .4 + fr[i][0][:3, 1] * 1.0); plate(o, X, p); o.add("hinge", H_); c = seat[p] if clamp is None else clamp[p]
        posts(o, fr[i][0], C, rr, c if seat[p] >= 1 else 0.)
        if bolt is not None: bolts(o, H_, bolt[p], bolt[p] * 22.)
    tips = antennae(o, B, L=ant, up=.95, bend=(.8, .25), wig=wig); return fr, tips


# the plates leave one at a time: bolts back out, the plate cracks open, swings, crosses to the thigh, two bands close on it
PL = {p: 10.96 + .56 * k for k, p in enumerate((1, 5, 2, 4))}
CROSS = 18.3      # the body has pulled itself out and stands across the gap
HANG = [None]
def hang(t):
    """It swings from its hind feet until the new legs stand."""
    q = HANG[0] if HANG[0] is not None else t; w = key(t, (16.2, 1), (17.3, 0)) * (key(q, (10.4, 0), (10.85, 1)) if HANG[0] is None else 1.); a, b = life(q, 5., .055, .045); push = sum(np.exp(-max(q - p_, 0) * 3.2) * np.sin((q - p_) * 9.) * (q > p_) * (1 if p in (1, 2) else -1) for p, a_ in PL.items() for p_ in (a_ + .30, a_ + .78)); return mix(np.eye(4), a, w), mix(np.zeros(3), np.array([.055 * push + .035 * np.sin(q * 2.35), .05 * push, .07 * push + .06 * np.sin(q * 2.05 + .8)]), w), b, w
def chasm_pose_(t):
    B0, sw = dangling(10.85); g = G(0, -1.8); B1 = T(0, g + 1.6, 3.6) @ Rx(.35); B2 = T(0, g + 6.4, 4.4) @ Rx(.10); k1, k2 = key(t, (16.30, 0), (17.30, 1)), key(t, (16.95, 0), (18.3, 1)); B = mlerp(mlerp(B0, B1, k1), B2, k2); j = .05 * np.exp(-max(t - 10.85, 0) * 1.1) * np.sin((t - 10.85) * 6.); kick = sum(.022 * np.exp(-max(t - a - d, 0) * 9) * np.sin((t - a - d) * 34) * (t > a + d) for a in PL.values() for d in (.62, 1.12)) + sum(.05 * np.exp(-max(t - a, 0) * 7) * np.sin((t - a) * 26) * (t > a) for a in LAND); a_, r_, b_, w_ = hang(t); brace = flow(t, (15.36, 0), (15.52, 1), (15.8, 0)) + flow(t, (16.28, 0), (16.44, 1), (16.75, 0)); wt = key(t, (17.2, 1), (18.2, 0)); return a_ @ T(0, -.07 * brace * wt, .05 * brace * wt) @ B @ Rz(j + kick + .012 * tremble(t) + r_[2]) @ Ry(r_[1]) @ Rx(-.55 * (flow(t, (13.1, 0), (13.95, 1), (16.15, 1), (16.95, 0)) if t < 17.6 else 0. + key(t, (17.6, 0), (17.7, 0))) + .6 * kick + r_[0] + .05 * brace * wt)
# What the machine does with its own weight while it hangs: springs in the seconds of the shot that plays (ACT = channels, second).
ACT = [None]; RL0 = 25.; RLA0 = .82; RL1 = 24.
def chasm_pose(t):
    B = chasm_pose_(t)
    if ACT[0] is None: return B
    D, u = ACT[0]; q = {k: kt(v, u) for k, v in D.items()}; s_ = q.get("ST", 0.) * tremble(u, 1.); B = T(q["X"], q["Y"], q["Z"]) @ B @ Ry(q["YA"]) @ Rx(q["PI"] + .020 * s_) @ Rz(q["RO"] + .026 * s_)
    if t > 14.2: return B
    for _ in range(3):      # it hangs from two straight legs: they stop it like ropes
        for i, p, f in ((2, 4, V(-1.0, G(-1.0, ZH - .6), ZH - .55)), (3, 2, V(.9, G(.9, ZH - .5), ZH - .5))):
            x = .30 * key(t, (PL[p] - .22, 0), (PL[p] + .28, 1)); d = f - hip(B, i); n = np.linalg.norm(d); w = .03; ex_ = w * np.log1p(np.exp(min((n - (2.17 + x * 7.63)) / w, 40.))) * (1 - np.clip(q.get("SL", 0.) if i == 2 else 0., 0, 1)); B = T(*(d / n * ex_)) @ B
    return B
def acting_feet(f, B, r):
    """Free hands trail and grope; the left hind foot can lose the lip and scrabble back onto it."""
    if ACT[0] is None: return f
    D, u = ACT[0]; g_ = lambda k: kt(D[k], u) if k in D else 0.
    for i in (0, 1): f[i] = f[i] + B[:3, :3] @ V(g_(f"H{i}X"), g_(f"H{i}Y"), g_(f"H{i}Z")) * (1 - r[i])
    s = max(g_("SL"), 0.); f[2] = f[2] + V(-.10 * s, .10 * np.sin(np.pi * min(s * 2, 1)) - .62 * max(s - .45, 0), .80 * s); return f
def act_whip(D, u, tf, k=1.):
    old = ACT[0], HANG[0]
    def at(q):
        ACT[0] = (D, q); h, t = tf(q); HANG[0] = h; return chasm_pose(t)
    try: return whip(at, u, k)
    finally: ACT[0], HANG[0] = old
def acting(D, u, fn, h=None):
    ACT[0] = (D, u); HANG[0] = h
    try: return fn()
    finally: ACT[0] = HANG[0] = None
def holdc(B, t, h=None, k=.30):
    """Where a camera operator would hold the frame: with the swing, never glued to it."""
    HANG[0] = h
    try: c = chasm_pose_(t)[:3, 3]
    finally: HANG[0] = None
    return c + k * (B[:3, 3] - c)
def warp(a, b, L, slow):
    """The shot's own clock: slow(story) says how long each moment is dwelt on. Returns story(u) and u(story)."""
    s = np.linspace(a, b, 1200); w = np.array([slow(x) for x in s]); u = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2)]); u *= L / u[-1]; return (lambda q: float(np.interp(q, u, s))), (lambda q: float(np.interp(q, s, u)))
# hanging: the swing of the fall, a look down, the flinch, the foot that goes, the haul back, the idea
_hp = np.interp(_k, [0, .9, 1.15, 1.35, 1.95, 2.10, 2.55, 2.9], [.62, .54, .95, .60, .54, 1.05, .74, .54])
DREAD = dict(
    X=spring([(-1, -.10), (-.10, .24), (.34, -.20), (.78, .14), (1.12, -.06), (1.50, .10), (2.02, -.22), (2.28, -.02), (2.62, .12), (3.02, -.05), (3.4, .04)], 1.5, .50, pace=_hp), Y=spring([(-1, -.10), (.10, .06), (.42, -.07), (.80, -.12), (1.12, .24), (1.42, .04), (1.72, .10), (2.02, -.34), (2.26, -.10), (2.42, -.22), (2.62, .14), (2.96, .02), (3.3, .07)], 1.9, .52, pace=_hp), Z=spring([(-1, .06), (.10, -.08), (.50, .10), (.84, .14), (1.12, -.18), (1.50, -.02), (2.02, .14), (2.62, -.12), (3.0, 0)], 1.6, .55, pace=_hp),
    PI=spring([(-1, .16), (-.10, -.16), (.36, .10), (.74, .22), (1.12, -.34), (1.46, -.14), (1.78, -.04), (2.02, .24), (2.26, -.02), (2.44, .14), (2.62, -.22), (2.96, -.02), (3.26, -.10)], 1.7, .52, pace=_hp), RO=spring([(-1, .20), (-.10, -.30), (.34, .26), (.76, -.16), (1.12, .10), (1.46, -.12), (1.78, .06), (2.02, .36), (2.28, .10), (2.44, .24), (2.64, -.16), (3.0, .08), (3.3, -.03)], 1.5, .46, pace=_hp), YA=spring([(-1, -.10), (-.10, .20), (.38, -.18), (.80, .08), (1.12, -.12), (1.44, -.28), (1.80, -.10), (2.02, .18), (2.62, -.06), (2.92, .24), (3.3, .16)], 1.5, .52, pace=_hp),
    SL=spring([(-1, 0), (1.94, .95), (2.20, .42), (2.34, .72), (2.50, 0)], 3.2, .75), ST=spring([(-1, .3), (.9, 1.), (2.6, .6)], 1.5, .8),
    H0X=spring([(-1, 0), (.05, -.30), (.40, .10), (.80, -.12), (1.12, .22), (1.6, -.05), (2.02, -.42), (2.24, .05), (2.46, -.30), (2.70, .06)], 2.2, .5, pace=_hp), H0Y=spring([(-1, 0), (.05, .25), (.40, -.10), (1.12, .42), (1.55, .08), (2.02, .50), (2.24, .10), (2.46, .44), (2.72, .05)], 2.2, .5, pace=_hp), H0Z=spring([(-1, 0), (.40, .12), (1.12, -.35), (1.6, 0), (2.02, .20), (2.5, -.15), (2.8, 0)], 2., .5, pace=_hp),
    H1X=spring([(-1, 0), (.18, .28), (.55, -.06), (1.12, -.18), (1.5, .08), (2.06, .40), (2.32, .02), (2.54, .26), (2.8, 0)], 2.2, .5, pace=_hp), H1Y=spring([(-1, 0), (.18, -.10), (.55, .20), (1.12, .36), (1.5, .04), (2.06, .32), (2.32, .06), (2.54, .30), (2.86, .10)], 2.2, .5, pace=_hp), H1Z=spring([(-1, 0), (.55, .10), (1.12, -.30), (1.6, 0), (2.06, .16), (2.6, -.10)], 2., .5, pace=_hp))
def calm(D, k, h=.8): return {n: v * (1. if n in ('SL', 'ST') else h if n[0] == 'H' else k) for n, v in D.items()}
DREAD = calm(DREAD, .60)
DEX = spring([(-1, .3), (.22, -.25), (.62, .05), (1.20, .30), (1.50, .60), (1.94, -.45), (2.24, -.2), (2.50, 0), (2.80, .62), (3.12, .50), (3.34, .68)], 6., .85); DEY = spring([(-1, .5), (.22, .2), (.62, -.85), (1.20, -.35), (1.50, .10), (1.94, -.9), (2.50, .35), (2.80, -.05), (3.12, -.25)], 6., .85)
# unlocking: every plate is worked loose - load, stick, crack, recoil - and the clock dwells on the sticking
LU, LT = 5.0, 2.4
US, UU = warp(10.85, 14.13, LU, lambda s: 1 + sum(.60 * np.exp(-((s - a - .43) / .07) ** 2) - .42 * np.exp(-((s - a - .62) / .07) ** 2) for a in PL.values()))
TS, TU = warp(14.13, 15.60, LT, lambda s: float(np.interp(s, [14.13, 14.37, 14.8, 15.3, 15.48, 15.6], [1.0, 1.35, 1.05, .72, .85, 1.3])))
def _work():
    c = {k: [(-1, v)] for k, v in dict(X=.02, Y=.05, Z=0, PI=-.08, RO=-.02, YA=.10, ST=0, H0X=0, H0Y=0, H0Z=0, H1X=0, H1Y=0, H1Z=0).items()}
    for k, v in (('RO', .12), ('PI', .10), ('Y', -.08), ('YA', -.06), ('X', .08), ('H0Y', .14), ('H1Y', .10)): c[k].append((-.12, v))
    for n, (p, a) in enumerate(PL.items()):
        s = 1 if p in (1, 2) else -1; A = (1., .85, 1.15, .95)[n]; l, m, r = UU(a + .20), UU(a + .36), UU(a + .50)
        for k, L_, M_, R_ in (("RO", -.14 * s, -.23 * s, .26 * s), ("YA", .10 * s, .17 * s, -.17 * s), ("PI", -.10, -.19, .20), ("Y", .07, .14, -.19), ("X", .06 * s, .10 * s, -.17 * s), ("Z", -.05, -.09, .12)): c[k] += [(l, L_ * A), (m, M_ * A), (r, R_ * A)]
        c["ST"] += [(l, .5), (m, 1.3), (r, .15)]
        for h in (0, 1): c[f"H{h}X"] += [(l + .05, (.12, -.10)[h]), (r + .03, (-.26, .24)[h] * A)]; c[f"H{h}Y"] += [(l + .05 + .06 * h, -.06), (r + .05, .30 * A), (r + .22, .05)]; c[f"H{h}Z"] += [(m, .12), (r + .04, -.24 * A)]
    e = UU(13.52); c["PI"] += [(e, -.04), (UU(13.80), -.20)]; c["RO"] += [(e, .07), (UU(13.80), -.10)]; c["Y"] += [(e, .05), (UU(13.84), .12)]; c["YA"] += [(e, .02), (UU(13.78), .16)]; c["X"] += [(e, .05), (UU(13.80), -.05)]; c["Z"] += [(e, .02), (UU(13.80), -.10)]
    pc = np.ones(len(_k)) * .62
    for a in PL.values(): pc += .55 * np.exp(-((_k - UU(a + .56)) / .10) ** 2)
    return {k: spring(v, 1.5 if k in ("RO", "YA", "X") else 1.8, .50, pace=pc) for k, v in c.items()}
WORK = calm(_work(), .62)
def _fire():
    c = dict(X=[(-1, -.04), (.10, .08)], Y=[(-1, .10), (.15, .02)], Z=[(-1, -.08), (.10, .10), (TU(14.22), -.20)], PI=[(-1, -.16), (.10, .06), (TU(14.22), -.22)], RO=[(-1, -.08), (.12, .14), (TU(14.24), .24)], YA=[(-1, .14), (.10, -.06), (TU(14.24), -.22)], ST=[(-1, .3), (TU(14.2), 1.), (TU(14.42), .3)])
    for i in range(5):
        q = TU(14.37 + 1.13 * (i + .45) / 5); s = 1 if i % 2 == 0 else -1; A = (1.25, .8, 1., .75, .9)[i]; c["Z"].append((q, (-.04 - .13 * s) * A)); c["PI"].append((q, .11 * s * A)); c["RO"].append((q, (.02 - .15 * s) * A)); c["Y"].append((q, (-.02 - .10 * s) * A)); c["YA"].append((q, (.02 + .09 * s) * A)); c["X"].append((q, .09 * s * A))
    q = TU(15.50); c["Z"].append((q, -.16)); c["Y"].append((q, .14)); c["PI"].append((q, -.14)); c["RO"].append((q, .14)); return {k: spring(v, 1.8, .50, pace=np.full(len(_k), .80)) for k, v in c.items()}
FIRE = calm(_fire(), .80)
REACH = ((14.37, 15.50), (15.42, 16.42)); LAND = (15.50, 16.42)
def ratchet(t, a, b):
    """Stage after stage, each one felt, but the leg never stops running out."""
    return .42 * clicks(t, a, b, 5, .12) + .58 * float(ease((t - a) / (b - a)) * .6 + seg(t, a, b) * .4)
def chasm_feet(t, B):
    zf = [float(edgeF(-2.1)) + 1.1, float(edgeF(2.0)) + 1.2]; tg = [V(-2.1, G(-2.1, zf[0]), zf[0]), V(2.0, G(2.0, zf[1]), zf[1])]; cu = [pt(B, s * mix(1.55, 2.3, u), mix(-1.3, -1.9, u), mix(1.5, 2.3, u)) for s, u in ((-1, key(t, (PL[5] - .22, 0), (PL[5] + .28, 1))), (1, key(t, (PL[1] - .22, 0), (PL[1] + .28, 1))))]; r = [ratchet(t, a, b) for a, b in REACH]; cock = [key(t, (a - .42, 0), (a - .08, 1)) for a, _ in REACH]; f = [mix(c + V(s_ * .75 * ck, .10 * ck, .55 * ck), q, k) + V(0, 1.7 * np.sin(np.pi * k), 0) for c, q, k, ck, s_ in zip(cu, tg, r, cock, (-1, 1))]; h0, h1 = V(-1.0, G(-1.0, ZH - .6), ZH - .55), V(.9, G(.9, ZH - .5), ZH - .5); st = [key(t, (17.0, 0), (17.35, 1)), key(t, (17.40, 0), (17.75, 1))]; n0, n1_ = NEAR0(); f += [mix(h0, n0, st[0]) + V(0, .9 * np.sin(np.pi * st[0]), 0), mix(h1, n1_, st[1]) + V(0, .9 * np.sin(np.pi * st[1]), 0)]; return acting_feet(f, B, r), r
def NEAR0(): return V(-2.3, G(-2.3, -1.9), -1.9), V(2.2, G(2.2, -1.8), -1.8)
def chasm_strider(o, t, **mood):
    ROLLS[2] = key(t, (12.75, 0), (13.15, -40), (13.6, -40), (14.1, 0)); ROLLS[0] = RL0 * (key(t, (TS(RLA0), 0), (TS(RLA0 + .30), 1)) if ACT[0] is not None else 0.)
    if ACT[0] is not None and 'SL' in ACT[0][0]: ROLLS[0] = RL1 * key(ACT[0][1], (.55, 1), (1.05, 0), (2.35, 0), (2.75, 1))      # turns the knee gear out of the sun's mirror
    try: return chasm_strider_(o, t, **mood)
    finally: ROLLS.clear()
def chasm_strider_(o, t, **mood):
    B = chasm_pose(t); f, r = chasm_feet(t, B); bo = {p: key(t, (a, 0), (a + .30, 1)) for p, a in PL.items()}; un = {p: .0 + key(t, (a + .28, 0), (a + .38, .16), (a + .50, .16), (a + .72, 1.05), (a + .80, 1)) for p, a in PL.items()}; se = {p: key(t, (a + .74, 0), (a + 1.12, 1)) for p, a in PL.items()}; cl = {p: key(t, (a + 1.08, 0), (a + 1.42, 1)) for p, a in PL.items()}
    rd = {i: .30 * key(t, (PL[p] - .22, 0), (PL[p] + .28, 1)) for p, i in PLATE.items()}; ex = [mix(rd[i], 1, k) for i, k in enumerate([*r, ratchet(t, 16.70, 18.10), ratchet(t, 16.80, 18.25)])]      # each thigh runs out one stage to receive its plate
    spin = 2.2 * sum(clicks(t, a, a + 1.42, 4) for a in PL.values()) + key(t, (13.95, 0), (14.35, 1), (18.3, 26, "lin")); dx_, dy_ = dread(t); w_ = key(t, (13.6, 1), (13.9, 0)); eye_ = (dx_ * w_, mix(-.75 if t > 15.6 else 0., dy_, w_))
    with stagewise(): return B, strider(o, B, f, ex, se, spin, **{**dict(iris=key(t, (10.85, .60), (13.4, .62), (14.1, .85)) + .025 * tremble(t), lid=(key(t, (10.85, .0), (11.2, .30), (13.8, .30), (14.4, .08)), key(t, (10.85, 0), (11.2, .25), (14.4, .05))), ant=key(t, (10.85, 1.2), (14.0, 1.3), (17.0, 2.0)), unlock=un, bolt=bo, clamp=cl, brow_=key(t, (11, .3), (11.3, -.0), (14.1, .1)), bend=mix(.6, 1.25, ex[2]), toes=(key(t, (15.38, .1), (15.53, 1)), key(t, (16.30, .1), (16.45, 1)), 1., 1.), look2=eye_, wig=whip(chasm_pose, t, .8) + .05 * np.array([tremble(t), tremble(t + 1)])), **mood})


@shot("dread", 120., 123.5, "macro")
def s6a(o, t, T_):
    """Hanging by two feet: it looks down, it flinches, a foot goes, it claws its way back, and it looks at its own leg."""
    abyss(o); elders(o); g = G(0, -1.8); h = 8.65 + t; li = max(.02, key(t, (1.36, 0), (1.52, 1), (1.56, 1), (1.76, 0))); wh = act_whip(DREAD, t, lambda q: (8.65 + q, 10.86))
    ir = key(t, (0, 1.02), (.6, .94), (1.06, .90), (1.16, 1.08, "snap"), (1.8, .92), (1.96, 1.10, "snap"), (2.6, .94), (2.85, .80), (3.1, .98)) + .02 * tremble(t)
    def go():
        with stagewise(): return chasm_strider(o, 10.86, iris=ir, lid=(li, .8 * li), look2=(kt(DEX, t) + .03 * tremble(t), kt(DEY, t)), brow_=key(t, (0, .42), (2.6, .42), (2.95, .12)) + .04 * tremble(t), wig=(.06 * tremble(t) + wh[0], .06 * tremble(t + 1.) + wh[1]), ant=1.25)[0]
    B = acting(DREAD, t, go, h); c = holdc(B, 10.86, h)
    o.light(pt(B, .9, .9, 3.0), .5, V(1., .62, .34) * 22.); motes(o, c - V(0, 1.4, -1), t)
    for a_, n_, sz_, sd_ in ((.15, 34, .055, 440), (1.14, 26, .06, 441), (1.96, 70, .085, 442), (2.24, 40, .07, 443), (2.40, 34, .06, 444)): debris(o, "peb", t, a_, n_, (-.75 if a_ > 1.5 else .2, g + .05, -.45), (0, .1, .7), (.45, .2, .25, 1.0), 9.5, sz_, sd_, life=2.4)
    k = t * 2.2 / 3.5; e = c + path3(k, [(0, (1.75, -2.85, 2.55)), (1.1, (1.45, -2.65, 2.35)), (2.2, (1.10, -2.35, 2.10))]); a = c + V(.05, .02, .45); return dict(cam=cam(e, a, key(k, (0, 42), (2.2, 38)), pt(B, 0, 0, .95), .022, shake=.005 + .010 * np.exp(-max(t - 1.96, 0) * 5) * (t > 1.96), t=t, f=2.5, roll=.06), sky=sky((.52, .40, .76), SC2, **EARLY), frame=FAB, grade=dict(GB, exposure=1.06))


@shot("unlock", 10.85, 15.85, "macro")
def s6(o, t, T_):
    """It takes itself apart, plate by plate, and every one of them costs it something."""
    abyss(o); u = t; t = US(u); wh = act_whip(WORK, u, lambda q: (None, US(min(max(q, 0), LU))), .9); B, _ = acting(WORK, u, lambda: chasm_strider(o, t, wig=wh)); c = holdc(B, t, None, .35); k = 10.85 + 3.28 * u / LU
    e = c + path3(k, [(10.85, (3.45, .85, 2.05)), (12.1, (3.30, 1.10, 1.20)), (13.2, (3.05, 1.15, 1.20)), (14.13, (3.65, 1.35, 1.45))]); a = c + path3(k, [(10.85, (.35, .15, .2)), (12.1, (.45, .22, -.10)), (13.2, (.50, .05, .1)), (14.13, (.3, .1, .4))])
    for n_, a_ in enumerate(PL.values()): debris(o, "peb", t, a_ + .52, 26, ((-.9, .8)[n_ % 2], G(0, -1.8), -.55), (0, .2, .5), (.4, .2, .2, 1.0), 12, .07, 14 + n_)
    return dict(cam=cam(e, a, 38, pt(B, .75, .1, 0), .030, shake=.004 + .010 * sum(np.exp(-(u - UU(x + .50)) * 7) for x in PL.values() if u > UU(x + .50)), t=u, f=2.), sky=sky((.70, .52, .26), SC2, **EARLY), frame=FAB, grade=GB)


@shot("telescopes", 14.13, 16.53, "macro")
def s6b(o, t, T_):
    """Along the leg as it fires across the gap; each stage kicks back through the whole machine."""
    abyss(o); u = t; t = TS(u); wh = act_whip(FIRE, u, lambda q: (None, TS(min(max(q, 0), LT))), .9); B, (fr, _) = acting(FIRE, u, lambda: chasm_strider(o, t, wig=wh)); g = G(0, -1.8); k = 14.13 + 1.47 * u / LT; e = path3(k, [(14.13, V(-3.3, g + .95, -.1)), (14.9, V(-4.1, g + 1.45, -.2)), (15.60, V(-5.0, g + 1.9, .0))]); a = path3(k, [(14.13, V(-.75, g - 1.1, 1.9)), (14.9, V(-1.0, g - .95, 2.9)), (15.60, V(-1.1, g - .55, 3.9))])
    zf = float(edgeF(-2.1)); debris(o, "peb", t, 15.50, 50, (-2.1, G(-2.1, zf + .6), zf + .4), (0, 1.3, -1.2), (.7, .8, .6, .3), 15, .10, 15); elders(o)
    for i in range(5): debris(o, "peb", t, 14.40 + .226 * i, 16, (-.9 + .4 * i, g + .02, -.5), (0, .2, .5), (.3, .2, .2, .6), 12, .065, 60 + i)
    return dict(cam=cam(e, a, key(k, (14.13, 50), (15.60, 60)), key(k, (14.13, 3.6), (15.4, 6.0)), .016, shake=.005 + .02 * np.exp(-abs(t - 15.52) * 9), t=u, f=2.5), sky=sky((-.55, .50, -.30), SC2, **EARLY), frame=FAB, grade=dict(GB, exposure=1.02))


@shot("reach", 15.60, 18.02, "macro")
def s7(o, t, T_):
    abyss(o); t = t + 15.60; B, (fr, tips) = chasm_strider(o, t); g = G(0, -1.8); debris(o, "peb", t, 15.50, 40, (-2.1, G(-2.1, GAP + .6), GAP + .4), (0, 1.2, -1.2), (.7, .8, .6, .3), 15, .10, 15); debris(o, "peb", t, 16.40, 40, (2.0, G(2, GAP + .6), GAP + .4), (0, 1.2, -1.2), (.7, .8, .6, .3), 15, .10, 16)
    e = path3(t, [(15.60, (9.8, g + 1.2, .6)), (16.8, (12.5, g + .9, 2.4)), (18.02, (15.5, g + 2.2, 5.2))]); a = path3(t, [(15.60, (0, g + .1, 4.0)), (16.8, (0, g + 1.2, 4.7)), (18.02, (0, g + 3.3, 4.6))]); elders(o); wisps(o, (-12, g + 3., 4), t, (10, 5, 12), 60, .50, eye=np.asarray(e)); return dict(cam=cam(e, a, 45, pt(B, 0, 0, 0), .05, shake=.005, t=t, f=2.), sky=sky((.62, .40, .52), SC2, **dict(EARLY, moonDir=(-1, .30, .14))), frame=FAB, grade=GB)


# ---- crossing: every footfall is placed by hand, on rock ---------------------------------------------------------------------------
STEP = {0: ((.40, .95, 15.3), (3.55, 4.10, 20.2)), 2: ((1.25, 2.10, 11.5),), 1: ((2.20, 2.75, 16.9),), 3: ((2.85, 3.70, 12.0),)}      # leg: (lifts, lands, where)
SX = (-2.1, 2.0, -2.3, 2.2)
def cross_feet(u):
    fc, _ = chasm_feet(CROSS, chasm_pose(CROSS)); f = []; air = []
    for i in range(4):
        q = fc[i]; w = 0.
        for a, b, z in STEP[i]:
            n = V(SX[i], G(SX[i], z), z); x = seg(u, a, b)
            if x > 0: k = ease(x); L_ = abs(n[2] - q[2]); q = mix(q, n, k) + V(0, (1.1 + .13 * L_) * np.sin(np.pi * x) ** .8 * (x < 1), 0); w = np.sin(np.pi * x)
        f.append(q); air.append(w)
    return f, air
def cross_pose(u):
    B0 = chasm_pose(CROSS); z = float(path3(u, [(0, 4.4), (1.2, 6.7), (2.1, 8.0), (2.8, 9.1), (3.6, 10.6), (4.5, 13.4)])); sag = flow(u, (.5, 0), (1.4, .75), (2.2, .50), (2.7, .82), (3.7, 0)); lean = flow(u, (.8, 0), (1.2, 1), (1.75, .55), (2.15, .95), (2.65, -1), (3.2, -.6), (3.6, -1.), (4.15, 0)); w = key(u, (0, 0), (.4, 1), (4.0, 1), (4.5, .0)); buck = sum(np.exp(-max(u - b, 0) * 5) * np.sin((u - b) * 15) * (u > b) for i in STEP for _, b, _ in STEP[i]); g0 = B0[1, 3]; return alive(T(.46 * lean, g0 - sag + (.10 * np.sin(u * 3.) - .13 * buck) * w, z + .10 * np.sin(u * 4.1 + .5) * w) @ Rx(.10 + .07 * sag + .035 * buck * w) @ Ry(.05 * lean * w) @ Rz(-.075 * lean + .03 * buck * w), u, 6., .085 * w, .017 * w)
def crosser(o, u, nod=0., **mood):
    f, air = cross_feet(u); one = {p: 1. for p in PLATE}; lx, ly = dread(u + .3); B = cross_pose(u) @ Rz(.010 * tremble(u)) @ Rx(.008 * tremble(u + 2) + nod); return strider(o, B, f, [1.] * 4, one, 26 + u * 2.2, **{**dict(ant=2.0, wig=whip(cross_pose, u) + np.array([.08 * tremble(u) + .1, .08 * tremble(u + 1)]), bend=1.25, toes=[mix(.95, .15, w) for w in air], clamp=one, look2=(lx, ly), iris=.62, brow_=.35), **mood}), f, B


@shot("don't look down", 130., 132.0, "macro")
def s8f(o, t, T_):
    """Close on the face, out over the middle. It looks ahead. It looks down."""
    u = .30 + t * .60; g = G(0, -1.8); bl = key(t, (.30, 0), (.36, 1), (.44, 0)) + key(t, (1.42, 0), (1.49, 1), (1.60, 0)); dn = flow(t, (.45, 0), (.95, 1), z=.7); up_ = flow(t, (1.46, 0), (1.84, 1), z=.7); lx = .04 * tremble(t) + .45 * up_ + key(t, (.10, 0), (.16, -.40), (.34, -.35), (.40, .10), (.55, 0)); ly = mix(.12, -.95, dn) * (1 - up_) + .1 * up_
    _, f, B = crosser(o, u, nod=.44 * dn * (1 - .75 * up_) - .05, look2=(lx, ly), iris=key(t, (0, .90), (.95, .95), (1.08, .57, "snap"), (1.42, .58), (1.60, .66)) + .025 * tremble(t), lid=(max(key(t, (0, .10), (1.0, .02)), bl), max(.03, .85 * bl)), brow_=key(t, (0, .12), (.9, .15), (1.1, .48)) + .04 * tremble(t), wig=(.14 * tremble(t), .14 * tremble(t + 1)), ant=1.5); spill(o, B, .8, t)
    abyss(o); elders(o); motes(o, B[:3, 3] + V(0, -.6, -1.8), t); C = T(*np.mean([cross_pose(u + q)[:3, 3] for q in np.linspace(-.6, .6, 9)], 0)) @ Rx(.12); e = pt(C, 0, 0, 0) + path3(t, [(0, (1.15, .10, 3.55)), (.9, (1.10, .45, 3.35)), (2.0, (1.00, 1.30, 3.00))]); a = pt(C, 0, 0, 0) + path3(t, [(0, (.10, .10, .5)), (.9, (.10, -.08, .5)), (2.0, (.10, -.42, .60))])
    return dict(cam=cam(e, a, key(t, (0, 36), (2.0, 42)), pt(B, 0, 0, .95), .022, shake=.005, t=t, f=2.5), sky=sky((.55, .46, .70), SC2, **EARLY), frame=FAB, grade=dict(GB, exposure=1.02))


@shot("over", 19.25, 20.70, "macro")
def s8(o, t, T_):
    """From far down in the crack: a small thing on four long legs, and nothing under it."""
    u = t + 1.65; _, f, B = crosser(o, u); g = G(0, -1.8); q = V(SX[1], G(SX[1], float(edgeN(2.))), float(edgeF(SX[1])) - .1); n = NEAR0()[0]; abyss(o); elders(o); debris(o, "peb", t, .15, 90, (n[0], n[1] - .1, float(edgeN(n[0])) + .1), (.6, .3, 1.2), (.8, .5, .6, .5), 9.5, .10, 17, life=3.); debris(o, "peb", t, .95, 60, q, (.2, .3, -1.2), (.7, .5, .5, .4), 9.5, .09, 18, life=3.)
    e = path3(t, [(0, (4.6, g - 7.4, 3.6)), (1.4, (3.3, g - 6.0, 4.4))]); a = path3(t, [(0, (-.1, g + 5.0, 6.4)), (1.4, (0, g + 5.2, 7.4))]); return dict(cam=cam(e, a, 62, pt(B, 0, 0, 0), .010, shake=.003, t=t), sky=sky((.72, .44, .30), SC2, **dict(EARLY, moonDir=(-.45, 1., .25))), frame=dict(FAB, fogAmb=[.17, .17, .19]), grade=dict(GB, exposure=1.10, contrast=1.5))


@shot("cross", 20.70, 23.75, "macro")
def s8b(o, t, T_):
    """The hind legs let go of the near side and come down on the far one."""
    u = t + 2.72; _, f, B = crosser(o, u); g = G(0, -1.8); elders(o); abyss(o)
    for i in (2, 3):
        for a, b, z in STEP[i]: q = V(SX[i], G(SX[i], z), z); debris(o, "peb", u, b - .02, 40, q + V(0, .05, 0), (0, 1.5, .3), (.9, .7, .9, .12), 15, .10, 90 + i); n = NEAR0()[i - 2]; debris(o, "peb", u, a + .05, 26, V(n[0], n[1], float(edgeN(n[0])) - .1), (0, .5, 1.0), (.7, .4, .4, .4), 15, .11, 94 + i)
    e = path3(u, [(2.72, (10.4, g + 1.5, 1.6)), (4.2, (9.6, g + 1.1, 3.4))]); a = path3(u, [(2.72, (0, g + 4.3, 7.4)), (4.2, (0, g + 4.7, 10.2))]); wisps(o, (-12, g + 4., 8), u, (10, 5, 14), 60, .50, eye=np.asarray(e))
    return dict(cam=cam(e, a, 56, pt(B, 0, 0, 0), .03, shake=.004, t=u, f=2.), sky=sky((.62, .40, .52), SC2, **dict(EARLY, moonDir=(-1, .30, .14))), frame=FAB, grade=GB)


@shot("relief", 140., 143.0, "macro")
def s8r(o, t, T_):
    """Solid ground. It dares to look back once, and lets everything go."""
    ex = flow(t, (1.02, 0), (1.62, 1), z=.5); inh = flow(t, (.48, 0), (.98, 1), (1.42, 0)); fear = 1 - key(t, (.5, 0), (1.2, 1)); bk = flow(t, (.02, 0), (.24, 1), (.42, .7), (.64, 0)); hop = flow(t, (2.10, 0), (2.42, 1), z=.5); shk = np.exp(-max(t - 2.02, 0) * 3.4) * np.sin((t - 2.02) * 24) * key(t, (1.98, 0), (2.10, 1)); go = flow(t, (2.40, 0), (3.2, 1), z=.8); g = G(0, -1.8)
    st_ = lambda a, b: (key(t, (a, 0), (b, 1)), np.sin(np.pi * seg(t, a, b))); B = alive(T(.16 * np.sin(t * 1.9) * (1 - .4 * go) + .06 * shk, .22 * inh - .62 * ex + .24 * hop + .10 * go, 1.0 * go) @ cross_pose(4.5) @ Ry(.13 * bk + .08 * hop + .05 * shk) @ Rx(-.10 * inh + .14 * ex - .16 * hop + .07 * go) @ Rz(.010 * tremble(t, fear) + .05 * ex - .10 * hop + .06 * shk), t, 7., .07, .014); f, _ = cross_feet(4.5)
    for i_, a_, b_, dx, dz in ((3, 1.30, 1.58, .35, -.2), (1, 1.80, 2.06, .30, .35), (0, 2.52, 3.02, 0., 3.4), (3, 2.88, 3.36, 0., 3.2)):      # it stands easier, and is off before the breath is over
        k_, l_ = st_(a_, b_); n_ = f[i_] + V(dx, 0, dz); n_[1] = G(n_[0], n_[2]); f[i_] = mix(f[i_], n_, k_) + V(0, (.45 if dz < 1 else 1.6) * l_, 0)
    one = {p: 1. for p in PLATE}; cl = key(t, (.98, 0), (1.25, 1), (2.20, 1), (2.45, 0))
    strider(o, B, f, [1.] * 4, one, 26 + 4.5 * 2.2 + t * .8 - 1.2 * ex, iris=key(t, (0, .58), (.6, .62), (1.0, .75), (2.3, .92), (3, 1.0)), lid=(max(.04, .99 * cl, key(t, (2.3, 0), (2.5, .16))), max(.04, .92 * cl, key(t, (2.3, 0), (2.5, .20)))), poles=None, ant=2.0, brow_=mix(.45, .02, ex) + .16 * hop, bend=1.25, toes=[.95] * 4, clamp=one, wig=(.08 * tremble(t, fear) - .45 * ex + .55 * hop + .35 * shk, .08 * tremble(t + 1, fear) - .40 * ex + .5 * hop - .35 * shk), look2=(.75 * bk, mix(-.75, -.2, key(t, (.5, 0), (.9, 1))) + .3 * hop)); spill(o, B, .8, t); elders(o); abyss(o); motes(o, B[:3, 3] + V(0, -.4, -1.8), t)
    L = []      # the breath: warm vapour from the seams on both sides
    for s_ in (-1, 0, 1):
        for k in range(6):
            a_ = t - 1.10 - .09 * k
            if 0 < a_ < 1.6: v_ = 1 - np.exp(-2.6 * a_); q = (s_ * (.80 + 1.25 * v_), -.62 - .20 * v_ + .28 * a_ ** 2, .75 + .75 * v_) if s_ else (.10 * np.sin(k * 2.), -.80 - .55 * v_, .85 + .9 * v_); L.append((pt(B, *q), .13 + .55 * a_ ** .7, (5.2, 4.7, 4.1), 2.6 * min(a_ / .08, 1) * (1 - a_ / 1.6) ** 1.6))
    for i, q in enumerate(f): debris(o, "peb", t, 1.25, 14, q + V(0, .06, 0), (0, .7, .1), (.6, .3, .6, .15), 11, .05, 450 + i, life=1.)
    c = pt(cross_pose(4.5), 0, 0, 0); e = c + path3(t, [(0, (2.7, -.35, 5.4)), (1.4, (2.35, -.45, 4.9)), (3.0, (1.95, -.40, 4.5))]); a = c + path3(t, [(0, (.10, .12, .3)), (1.4, (.05, -.42, .3)), (3.0, (.05, -.34, .3))]); wisps(o, (0, g + 6.5, 6), t, (9, 4, 7), 50, .42, eye=np.asarray(e))
    return dict(cam=cam(e, a, 41, pt(B, 0, 0, .95), .028, shake=.004, t=t), sky=sky((.66, .40, .62), SC2, **EARLY), frame=FAB, grade=dict(GB, exposure=1.04), puffs=puffs(L) if L else None)


def walk_path(t): return T(0, 0, 4.4 + key(t, (14.6, 0), (15.2, .5), (19.2, 23, "lin")) if t < 15.2 else 4.9 + (t - 15.2) * 5.6)
def walk_strider(o, t, ph0=14.45, glance=0.):
    P = walk_path(t); z = P[2, 3]; C = 1.05; far = lambda x, z: max(z, float(edgeF(x)) + 1.1); f, sw = gait(walk_path, t, C, .60, (0.02, .52, .77, .27), [(-2.15, 5.4), (2.05, 5.4), (-2.3, -4.6), (2.2, -4.6)], 2.6, G, hold=far); g = G(0, z) if z < -2 or z > 11 else mix(G(0, -2), G(0, 11), ease((z + 2) / 13)); b = np.sin(t / C * TAU * 2); B = T(.25 * np.sin(t / C * TAU), g + 6.5 + .22 * b, z) @ Ry(.03 * np.sin(t / C * TAU)) @ Rx(.08 + .04 * b + glance * .5) @ Rz(.05 * np.sin(t / C * TAU) + glance * .45) @ Ry(glance * .5)
    one = {p: 1. for p in PLATE}; return B, strider(o, B, f, [1.] * 4, one, t * 1.5, ant=2.0, wig=(.10 * np.sin(t * 5), .10 * np.sin(t * 5 + 1)), bend=1.25, toes=[mix(.9, .15, s) for s in sw]), f


@shot("giant among pebbles", 23.75, 25.45, "macro")
def s9(o, t, T_):
    t = t + 16.3; B, _, f = walk_strider(o, t, glance=key(t, (16.7, 0), (17.0, 1), (17.45, 1), (17.8, 0))); z = B[2, 3]; g = G(0, z); e = path3(t, [(16.3, (11.9, G(12, 27) + 1.5, 28.7)), (18.0, (10.6, G(11, 27) + 1.8, 31.6))]); a = path3(t, [(16.3, (0, g + 5.0, 12.5)), (18.0, (0, g + 4.6, 21))]); elders(o); wisps(o, (4, g + 4., 18), t, (13, 5, 15), 70, .55, eye=np.asarray(e)); du = key(t, (17.40, 0), (18.0, 1, 'in')); grit(o, e, t, T_, 2600, (22, 11, 22), (-34, 1, 22), .030, 5, key(t, (17.3, 0), (17.8, 1))); return dict(cam=cam(e, a, 46, pt(B, 0, 0, 0), .05, shake=.004 + .006 * du, t=t), sky=sky((-.62, .24, -.45), mix(V(*SC2), V(12, 7.6, 4.2), du), **{**DAWN, **{k_: mix(np.asarray(EARLY[k_], float), np.asarray(DAWN[k_], float), du) for k_ in ('zenith', 'horizon', 'haze', 'horizonPow')}, 'moonDir': (-.86, .42, -.62), 'moonR': .075}), frame=dict(FR, fogCol=[mix(.90, .62, du), mix(.82, .40, du), mix(.70, .235, du)], wind=[-34, 0, 22], fogNoise=1.2 * du, fogScale=.05, fogD=.0019 + .085 * du, fogAmb=[mix(.20, .50, du), mix(.20, .36, du), mix(.22, .26, du)]), grade=dict(GB, exposure=mix(1.0, .80, du), contrast=mix(1.60, 1.42, du), lift=[mix(a_, b_, du) for a_, b_ in zip(GB['lift'], GR['lift'])], sat=mix(1.30, 1.26, du)))
