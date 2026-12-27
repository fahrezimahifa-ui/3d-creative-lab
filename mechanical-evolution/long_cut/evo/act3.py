"""30-60 s. The tide leaves, then returns as a wall. What rebuilds itself afterwards is no longer small."""
from .direct import *
from .worlds import hD, wave_mesh, Ocean, ocean_grid, ocean_mesh, P3
from .mesh import fbm
from .act1 import HIP, V
from .act2 import sailer, debris_trail, bubbles
from .colossus import *
from .parts import core      # adrift it is only a flower: no hips
Gd = lambda x, z: float(hD(x, z))
ASH = dict(zenith=(.055, .085, .125), horizon=(.42, .42, .42), haze=.020, hazeG=.78, ground=(.05, .05, .05), sunSize=.02, horizonPow=3.2, moonR=.27, moonDir=(.42, .34, -1), moonLight=(-.9, .35, -.15), moonGain=.55, moonGlow=(1, .34, .10), moonCrack=.35, cloudCover=.50, cloudDens=5., cloudTint=(1, .95, .9), cloudDark=(.10, .115, .135), cloudScale=.42)
FS = dict(fogCol=[.80, .84, .88], fogD=.00042, fogAmb=[.20, .23, .27], fogH=26., fogG=.70, fogMax=1600., ripple=1., wetY=.10, deep=[.010, .050, .056], bounces=4, tileA=173., tileB=29., foamAmt=0.)
GS = dict(exposure=1.25, contrast=1.34, sat=1.08, gain=[1.0, 1.0, 1.02], lift=[.002, .004, .009], vig=.5)
_ow = Ocean((173., 29.), V=12., amp=.8, seed=9); _wf = _ow.fields(3.)


def cape(o, B, t, feet, shield=0., glow=1., iris=.9, lid=(.15, .08), spin=0., lamp=.8, tail=1., wig=(0, 0), ant=2.6, tb=(.02, 0)):
    """The ray ashore: wings furled along the back; `shield` rakes them forward over the body."""
    return sailer(o, B, 1, mix(.10, .62, shield), mix(.9, .55, shield), spin, wave=lambda s: (lambda f: mix(.12 + .05 * f, .75 - .3 * f, shield)), wing=.96, tail=tail, tailbend=tb, back=mix(1.06, .35, shield), iris=iris, lid=lid, glow=glow, lamp=lamp, ant=ant, wig=wig, feet=feet)
def crawl(t): return T(0, 0, -5.0 + key(t, (30.0, 0), (32.0, 4.0, "lin"), (32.3, 4.2, "out")))
def turned(q, c, turn, i):
    """The feet come round with the body, one after another."""
    if not turn: return q
    u = 1. if turn > 1 else float(ease(np.clip(turn / .86 * 1.6 - .2 * i, 0, 1))); d = (Ry(turn * u if turn > 1 else .86 * u)[:3, :3] @ V(q[0] - c[0], 0, q[2] - c[2])); x, z = c[0] + d[0], c[2] + d[2]; return V(x, Gd(x, z) + .40 * np.sin(np.pi * u), z)
def crawler(o, t, turn=0., shield=0., press=0., **k):
    P = crawl(t); z = P[2, 3]; f, sw = gait(crawl, t, .62, .62, (0, .5, .55, .05), [(-1.9, 1.75), (1.9, 1.75), (-1.75, -2.0), (1.75, -2.0)], .55, Gd); f = [turned(q, P[:3, 3], turn, i) for i, q in enumerate(f)]; B = T(.10 * np.sin(t * 10) * (t < 32.2), Gd(0, z) + 1.45 - .55 * press + .06 * np.sin(t * 20) * (t < 32.2), z) @ Ry(turn) @ Rx(.04 + .05 * np.sin(t * 10) * (t < 32.2)) @ Rz(k.pop("tilt", 0.)); return B, cape(o, B, t, f, shield, spin=t * 3, **k)


@shot("the sea is gone", 30.0, 32.9, "shore")
def s20(o, t, T_):
    t = t + 30.0; tn = key(t, (32.25, 0), (32.75, 1)); B, _ = crawler(o, t, turn=.86 * tn, wig=(.1 * np.sin(t * 7) + .5 * key(t, (32.1, 0), (32.2, 1), (32.5, .2)), .1 * np.sin(t * 6)), lid=(key(t, (32.0, .15), (32.15, 0)), .05), iris=key(t, (32.0, .9), (32.2, .5), (32.8, 1.05)), tilt=key(t, (32.0, 0), (32.2, -.16), (32.35, 0))); zf = key(t, (30.0, -1150), (32.9, -640, "lin")); H_ = 150 * key(t, (30.6, .02), (32.9, 1)); v, _ = wave_mesh(t, zf, max(H_, 2), .1, 1.); g = Gd(0, 0)
    e = path3(t, [(30.0, (-2.6, g + 1.15, 5.6)), (32.0, (-3.1, g + 1.30, 7.4)), (32.9, (-3.2, g + 1.35, 7.9))]); a = path3(t, [(30.0, (.3, g + 1.9, -5)), (32.9, (1.6, g + 3.5, -5))]); lv = float(np.exp(-(t - 30.) / .42)); wet = float(np.exp(-(t - 30.) / .7)); pour(o, [pt(B, x_, y_, z_) for x_, y_, z_ in ((-.9, .1, .3), (.9, .1, .3), (0, -.7, .4), (-1.4, .5, -1.6), (1.4, .5, -1.6), (0, -.2, -2.4))], t, 1500, 90, .030 * wet + 1e-6, 2.0, .28, mat=FOAM); debris(o, 'drop', t, 29.93, 700, (0, g + .3, -4.4), (0, 3.4, .9), (3.0, 1.5, 2.2, .10), 11, .030, 91, life=1.1, mat=FOAM); return dict(dyn=dict(wave=v), water=_wf, cam=cam(e, a, 46, pt(B, 0, 0, 0), .012, shake=.003, t=t), sky=sky((-.70, .26, -.66), (9.5, 8.2, 6.6), **dict(ASH, cloudWind=(t * .02, 0, t * .03))), frame=dict(FS, deep=[.006, .030, .036]), grade=dict(GS, exposure=1.35 + 3.2 * lv ** 1.6), puffs=puffs([((x_, g + .9 + .5 * (t - 30), z_), 3.2 + 2.2 * (t - 30), (.86, .95, .97), .34 * lv * k_, 1.1) for x_, z_, k_ in ((-2.6, -5.6, 1), (2.8, -5.2, 1), (0, -8, .9), (.3, -1.6, .45))]))


@shot("wall of water", 32.9, 35.25, "shore")
def s21(o, t, T_):
    t = t + 32.9; zf = key(t, (32.9, -520), (35.25, -48, "lin")); u = key(t, (33.2, 0), (35.25, 1)); H_ = 128 + 26 * u; v, _ = wave_mesh(t, zf, H_, .15 + 1.0 * u, 1.); br = .5 * key(t, (33.08, 0), (33.55, 1)) + .5 * clicks(t, 33.35, 34.15, 3, .2); q = .05 * max(t - 33.6, 0) * np.sin(t * 57); B, _ = crawler(o, max(t, 32.9), turn=2.75, shield=br * .7, press=br, tilt=q, wig=(.8 * u + .1 * np.sin(t * 33), .8 * u), lid=(mix(0, .55, br), mix(0, .4, br)), iris=mix(1.05, .3, br)); g = Gd(0, 0)
    debris_trail(o, t, lambda a: V(0, g + .1, 6 - 0 * a), 500, 61, V(0, 5, -14) * (.3 + u), 6, .05, 1.4, tint=(.5, .5, .5)) if False else None; e = path3(t, [(32.9, (4.6, g + 1.0, 17.0)), (35.25, (3.0, g + .9, 13.0))]); a = path3(t, [(32.9, (.6, g + 4.5, -6)), (34.2, (.2, g + 9.0, -6)), (35.25, (0, g + 12., -6))])
    W_ = [((x + 9 * np.sin(x), 7 + 5 * np.sin(x * .7), zf + 26 + 6 * np.cos(x)), 20 + 9 * abs(np.sin(x * 1.3)), (.62, .72, .76), .010 + .016 * u, .55) for x in range(-190, 191, 24)] + [((x, H_ * (1.0 + .05 * np.sin(x)), zf - 14), 26 + 8 * np.sin(x * .9), (.80, .87, .90), .010 + .012 * u, .45) for x in range(-210, 211, 35)]
    r = np.random.default_rng(66); n = 16000; T1 = 1.5; a_ = (r.random(n) * T1 + t) % T1; x = r.uniform(-230, 230, n); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; s = (r.random(n) ** 3 * .9 + .10) * np.clip(1.2 - a_ / T1, 0, 1); M[:, :3, 3] = np.stack([x + r.normal(size=n) * 5 * a_, H_ * (.99 + .06 * np.sin(x * .05 + 1)) + r.normal(size=n) * 3 + r.uniform(2, 20, n) * a_ - 13 * a_ * a_, zf + 8 + r.uniform(-34, 26, n) * a_], 1)     # spindrift torn from the crest
    for i in range(3): M[:, i, i] = s
    o.many("drop", M, mat=FOAM, tint=(.95, .98, 1)); return dict(dyn=dict(wave=v), water=_wf, cam=cam(e, a, 68, pt(B, 0, 0, 0), .006, shake=.004 + .020 * u, t=t, f=6.), sky=sky((-.42, .40, -.80), (10, 9.2, 8.0), **dict(ASH, cloudWind=(t * .02, 0, t * .03))), frame=dict(FS, fogD=.0005), grade=dict(GS, exposure=key(t, (32.9, 1.5), (34.9, 1.35), (35.25, .5, "in"))), puffs=puffs(W_))


# ---- 35.25-37.2: almost over --------------------------------------------------------------------------------------------------------
ABY = dict(zenith=(.004, .010, .016), horizon=(.003, .007, .011), ground=(.001, .002, .003), haze=0., sunSize=.05)
def beat(t): return sum(np.exp(-((t - a) / .07) ** 2) + .6 * np.exp(-((t - a - .20) / .07) ** 2) for a in (35.95, 36.65))
def loose(o, t, dy=0., pull=0.):
    """What is left of it, adrift. `pull` draws every piece home."""
    r = np.random.default_rng(3); q = 1 - pull
    for k, (nm, s_) in enumerate([("petal", 1), ("petal", 1), ("tel0", .3), ("tel1", .3), ("g40", 1.), ("bl_mem", 3.), ("bl_spar", 3.), ("g24", 1), ("foot", 1), ("bl_mem", 2.6), ("hoop", .8), ("vert", .8), ("hoop", .6), ("g16", 1.), ("tel2", .25), ("coil", .8)]): p = r.normal(size=3) * [2.6, 1.5, 1.6] + [0, .3, -1.6]; p[2] = min(p[2], .7); w = r.normal(size=3); a = (p + V(.05, -.16 * r.random(), 0) * (t - 35) + V(0, dy, 0)) * q; o.add(nm, T(*a) @ Rz(pull * 1.6) @ Rx(w[0] * 2 + .22 * t * w[1]) @ Ry(w[2] * 2 + .16 * t) @ (S(.09, .09, 1.) if nm.startswith("tel") else S(s_)) @ S(max(1 - pull ** 4, 1e-4)))
@shot("almost over", 35.25, 37.2, "void")
def s22(o, t, T_):
    t = t + 35.25; h = beat(t); wake_ = key(t, (36.95, 0), (37.2, 1)); gl = .10 + 1.0 * h + 1.1 * wake_; B = T(0, -.25 * (t - 35.25), 0) @ Rz(.55 + .06 * (t - 35)) @ Rx(-.12 + .05 * np.sin(t)) @ Ry(.25); core(o, B, mix(.62, .9, wake_) + .08 * h, (mix(.42, .12, wake_), mix(.35, .08, wake_)), gl, 0, [0, .55, 1.2, .3, .9, .2], .4, which=(1, 3, 5)); loose(o, t)
    o.light((1.9, 2.3, -2.6), .5, V(.30, .62, .85) * 9.); o.light((-2.6, -.6, -1.8), .4, V(.16, .36, .55) * 5.)      # the last daylight, from far above and behind
    snowfield_(o, V(0, 0, 0), t); return dict(cam=cam((.55, .05 - .16 * (t - 35.25), 4.6 - .55 * (t - 35.25)), (.0, -.18 * (t - 35.25), 0), 36, 3.6 - .5 * (t - 35.25), .05, shake=.003, t=t), sky=sky((.2, 1, -.35), (.9, 1.5, 1.9), **ABY), frame=dict(FS, fogCol=[.06, .15, .19], fogD=.05, fogH=1e6, fogAmb=[.0015, .004, .006], fogMax=30.), grade=dict(exposure=1.5, contrast=1.3, sat=1.1, fade=key(t, (35.25, 0), (35.55, 0), (36.1, 1)), vig=.6))
def snowfield_(o, c, t):
    from .act2 import snowfield; snowfield(o, c, t, 700, 6, 6, .010)


# ---- 37.2-42.3: the reconstruction -----------------------------------------------------------------------------------------------------
R0 = 37.2; PGOLD = (1.12, .70, .26)
SEAT = (38.36, 39.20, 40.02)      # each ring locks, and the camera waits a breath to see it
def dist(t): return float(np.exp(key(t, *[(a, np.log(d)) for a, d in ((37.2, 4.0), (37.75, 4.45), (38.0, 4.8), (38.42, 12.5), (38.68, 13.6), (39.24, 37.), (39.50, 40.), (40.04, 92.), (40.26, 99.), (40.9, 172.))])))
@shot("reconstruction", 37.2, 40.9, "void")
def s23(o, t, T_):
    t = t + R0; d = dist(t); near_ = key(t, (37.2, 1), (37.7, 0)); loose(o, t, .49, key(t, (37.2, 0), (37.66, 1, "in"))); o.light((1.9, 2.8, -2.6), .5, V(.30, .62, .85) * 9. * near_); o.light((-2.6, -.1, -1.8), .4, V(.16, .36, .55) * 5. * near_); st = dict(gear=key(t, (37.3, 0), (40.9, 9.0, "lin")), glow=key(t, (37.2, 1.25), (38.2, 1.1)) + 1.1 * sum((t > a) * np.exp(-max(t - a, 0) * 5) for a in SEAT), petal=PGOLD, crownf=lambda j: key(t, (40.10 + .055 * min(j, 9 - j), 0), (40.46 + .055 * min(j, 9 - j), 1.04), (40.60 + .055 * min(j, 9 - j), 1)), iris=1., lid=(.05, .03), cp=key(t, (37.2, .62), (37.42, .30), (37.75, 1.0, "snap"), (38.2, 1.), (38.6, .62)), cbrow=.4, k0=key(t, (37.60, 0), (38.40, 1, "lin")), k1=key(t, (38.44, 0), (39.24, 1, "lin")), k2=key(t, (39.26, 0), (40.06, 1, "lin")), ap=key(t, (38.6, 0), (39.3, .15), (40.0, 1.)), shell=key(t, (39.50, 0), (40.02, 1)), crown=key(t, (39.75, 0), (40.75, 1, "lin")), corez=mix(.012, -.006, key(t, (38.2, 0), (39, 1))), flare=key(t, (39.75, 1.6), (40.9, 2.02)), face=.6 * key(t, (39.6, 0), (40.4, 1))); M = S(40) @ T(0, 0, -.0) @ Rz(.68 * (1 - key(t, (37.2, 0), (39, 1)))); nested_head(o, M @ T(0, 0, -.78 * 0), st)
    # struts burst from the small body and carry the first ring outward
    k = key(t, (37.35, 0), (37.85, 1, "snap")); C = M @ S(CORE)
    for i in range(9): a = i * TAU / 9 + .2; q = V(np.cos(a), np.sin(a), 0); A_ = pt(C, *(q * .72 + [0, 0, -.1])); E_ = pt(C, *(q * mix(.8, 1.6 + 1.1 * key(t, (37.8, 0), (38.4, 1)), k) + [0, 0, -.25])); bone(o, A_, E_, V(0, 0, 1), .055, 4, .2); o.add("pend", T(*E_) @ S(.07))
    horns(o, M, key(t, (40.0, 0), (40.9, 1.)))
    az = key(t, (37.2, -.10), (38.7, -.46), (40.9, .42)); el = key(t, (37.2, .12), (38.8, .22), (40.9, -.20)); e = V(np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)) * d + V(0, 0, .5); look_ = V(0, key(t, (39.6, 0), (40.9, 16)), 0); up = V(0, 1, 0); f = min(d * .045, 1.); warm = key(t, (37.2, 1), (40.5, .0)); o.light(V(d * .95, d * .42, d * .10), d * .10, V(1.0, .66, .36) * 9.); o.light(V(-d * .9, d * .30, -d * .22), d * .14, V(.35, .7, 1.) * 15.); o.light(V(-d * .35, -d * .9, d * .5), d * .10, V(.9, .55, .3) * 1.6)
    n_ = e / np.linalg.norm(e); rt = np.cross([0, 1., 0], n_); rt /= np.linalg.norm(rt); u_ = np.cross(n_, rt); on = key(t, (37.25, 0), (37.9, 1)); o.light((-rt * .80 + u_ * .80 + n_ * .42) * d, d * .24, V(1., .95, .88) * 14. * on); o.light((rt * .95 - u_ * .25 + n_ * .20) * d, d * .16, V(1., .62, .32) * 11. * on)   # a soft key and a warm kicker travel with the camera
    o.light(V(-3.4, 3.6, 5.2), .6, V(1., .90, .78) * 26. * key(t, (37.35, 0), (37.8, 1), (39.6, 1), (40.2, .3)))   # keeps the small body readable inside every ring
    r = np.random.default_rng(9); n = 1500; q = r.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); rr = np.exp(r.uniform(np.log(2.), np.log(420), n)); a = rr * mix(1.0, .55, .5) ; M_ = np.zeros((n, 4, 4)); M_[:, 3, 3] = 1; s_ = rr * .0028 * r.uniform(.4, 1.6, n)
    for i in range(3): M_[:, i, i] = s_
    M_[:, :3, 3] = q * rr[:, None] * [1.4, 1, 1] * (1 - .05 * (t - 37)) ; o.many("chunk", M_)
    return dict(cam=cam(e, look_, key(t, (37.2, 36), (40.9, 46)), d - f * 2, d * .010 * key(t, (37.2, 1.2), (39, .6)), shake=.004, t=t, f=2.), sky=sky((-.35, .78, -.52), (5.2, 7.4, 9.4), **ABY), frame=dict(FS, fogCol=[.045, .11, .145], fogD=.13 / d, fogH=1e6, fogAmb=[.007, .016, .022], fogMax=d * 3.2, fogNoise=.6, fogScale=.10 / d), grade=dict(exposure=key(t, (37.2, .95), (37.55, 1.45)), contrast=1.32, sat=1.15, vig=.55, lift=[0, .002, .006]))


# ---- apex staging ------------------------------------------------------------------------------------------------------------------------
_oa = Ocean((420., 71.), V=24., amp=4.0, seed=12, chop=1.25); _g = ocean_grid(6000., 3.0); SC = 10.; HIPY = 186.
STORM = dict(zenith=(.050, .080, .115), horizon=(.27, .25, .235), haze=.007, hazeG=.80, ground=(.03, .035, .04), sunSize=.02, horizonPow=3.4, cloudCover=.60, cloudDens=5.5, cloudTint=(1, .90, .76), cloudDark=(.046, .058, .074), cloudScale=.36, moonR=.42, moonDir=(-.55, .40, -1), moonLight=(.9, .3, -.2), moonGain=.30, moonGlow=(1, .34, .1), moonCrack=.22)
FA = dict(fogCol=[.86, .88, .90], fogD=.00030, fogAmb=[.11, .13, .155], fogH=60., fogG=.74, fogMax=3200., deep=[.008, .042, .050], wetY=1., waterY=0., bounces=4, tileA=420., tileB=71., foamAmt=.55, ripple=1.)
GA = dict(exposure=1.2, contrast=1.52, sat=1.18, gain=[1.02, 1.0, .98], lift=[.001, .003, .008], vig=.45)
FEET = [V(-31, -13, 40), V(31, -13, 26), V(-31, -13, -36), V(31, -13, -50)]
def ring_h(X, Z, c, a, sp, w, A, dec=.8): r = np.hypot(X - c[0], Z - c[2]); q = r - a * sp; return A * np.exp(-a * dec) * (np.exp(-(q / w) ** 2) - .55 * np.exp(-((q + w * 1.7) / (w * 1.4)) ** 2)) * (a > 0), r
def sea(o, t, feet, extra=None, cx=0., cz=0., flat=None):
    fl = _oa.fields(t)
    def ex(X, Z):
        e = np.zeros_like(X); fo = np.zeros_like(X); th = np.zeros_like(X); damp = 1.
        for f in feet:
            r = np.hypot(X - f[0], Z - f[2]); wet = np.clip((4 - f[1]) / 10, 0, 1); near = r < 95
            if wet <= 0 or not near.any(): continue
            rn = r[near]; q = np.arctan2(Z[near] - f[2], X[near] - f[0]); w = q + .55 * np.log(rn + 4) - .35 * t; n1 = fbm(P3(np.cos(w) * 1.7 + f[0], np.sin(w) * 1.7 + rn / 26, f[2] * .1), 3); n2 = fbm(P3(X[near] / 11 + t * .25, Z[near] / 11, 6. + t * .3), 3)
            fo[near] += wet * (np.exp(-((rn - 6) / 5) ** 2) * np.clip(.42 + 1.1 * n2, 0, .8) + np.exp(-(rn / 44) ** 2) * np.clip(1.9 * n1 + .5 * n2 - .02, 0, .62)); e[near] += wet * (1.5 * np.exp(-((rn - 6) / 4.5) ** 2) * (.7 + n2) + .75 * np.sin(rn * .42 - t * 5.2) * np.exp(-rn / 26) * np.clip(rn / 10, 0, 1))
        if extra: a, b, c, damp = extra(X, Z); e += a; fo += b; th += c
        return e, np.clip(fo, 0, 1), th, damp
    return dict(dyn=dict(ocean=ocean_mesh(_oa, fl, _g[0] + cx, _g[1] + cz, 0., ex)), water=fl)
def pour(o, src, t, n, seed, size=.5, drop=120., sx=4., v0=(0, 0, 0), mat=None):
    """Water shedding from the machine: falling strands of stretched drops."""
    r = np.random.default_rng(seed); T0 = np.sqrt(2 * drop / 26.); a = (r.random(n) * T0 + t) % T0; k = r.integers(0, len(src), n); p = np.asarray(src)[k] + r.normal(size=(n, 3)) * [sx, 1.5, sx] + np.asarray(v0) * a[:, None]; p[:, 1] -= 13. * a * a; s = size * (r.random(n) ** 2 + .3); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, 0, 0] = s * .5; M[:, 1, 1] = s * (1 + a * 3.2); M[:, 2, 2] = s * .5; M[:, :3, 3] = p; o.many("drop", M, mat=mat, tint=(.9, .95, 1))
EYE = [None]
def spray(o, c, t, t0, n, seed, up=60., out=42., size=.9, g=26., ring_=8., life=4.):
    r = np.random.default_rng(seed); th = r.random(n) * TAU; q = r.integers(0, 26, n); jet = r.random(26); th = np.where(r.random(n) < .55, q * TAU / 26 + r.normal(size=n) * .07 + jet[q], th); a = np.maximum(t - t0 - .30 * r.random(n) ** 2.2, 0); k = r.random(n) ** 1.5; hv = out * (.18 + 1.15 * r.random(n) ** 1.3) * (1.15 - .75 * k); vv = np.stack([np.cos(th) * hv, up * (.10 + 1.15 * k) * (.6 + .6 * jet[q]), np.sin(th) * hv], 1); dr = .55; p = np.asarray(c) + np.stack([np.cos(th), 0 * th, np.sin(th)], 1) * (ring_ * (.3 + .9 * r.random(n)))[:, None] + vv * ((1 - np.exp(-dr * a)) / dr)[:, None]; p[:, 1] -= .5 * g * a * a * .85; s = size * (r.random(n) ** 3 * 2 + .18) * (a > 0) * (p[:, 1] > -3) * np.clip((np.linalg.norm(p - EYE[0], axis=1) - 22) / 70, 0, 1) + 1e-5; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1
    for i in range(3): M[:, i, i] = s * (1.5 if i == 1 else 1)
    M[:, :3, 3] = p; o.many("drop", M, tint=(.95, .98, 1))
def birds(o, c, t, n=70, R=60, seed=3, s=1.1, v=(16, 0, 5)):
    r = np.random.default_rng(seed); p = np.asarray(c) + r.normal(size=(n, 3)) * [R, R * .28, R * .7] + np.asarray(v) * t + np.stack([np.sin(t * .8 + r.random(n) * 6), np.sin(t * 1.3 + r.random(n) * 6), np.cos(t * .7 + r.random(n) * 6)], 1) * 5; fl = np.sin(t * 13 + r.random(n) * 6); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; h = np.arctan2(v[0], v[2]); c_, s_ = np.cos(h), np.sin(h); M[:, 0, 0] = c_ * s; M[:, 0, 2] = s_ * s; M[:, 1, 1] = s * fl * 1.8; M[:, 2, 0] = -s_ * s; M[:, 2, 2] = c_ * s; M[:, :3, 3] = p; o.many("bird", M)
def scatter_birds(o, c, t, t0, n=70, R=26., seed=21, s=1.1):
    """A roost bursting off the shoulders the moment they move."""
    r = np.random.default_rng(seed); a = np.maximum(t - t0 - .45 * r.random(n), 0); d = r.normal(size=(n, 3)) * [1, .5, 1]; d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 1] = abs(d[:, 1]) + .25; p = np.asarray(c) + r.normal(size=(n, 3)) * [R, 5, R * .5] + d * (62 * a - 6 * a * a)[:, None] * r.uniform(.6, 1.2, n)[:, None] + np.stack([np.sin(a * 5 + seed + d[:, 2] * 9), .6 * np.cos(a * 6 + d[:, 0] * 9), 0 * a], 1) * np.minimum(a, 1)[:, None] * 3
    h = np.arctan2(d[:, 0], d[:, 2]); c_, s_ = np.cos(h), np.sin(h); fl = np.sin(t * 24 + r.random(n) * 6); k = s * np.clip(a * 8, .001, 1); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, 0, 0] = c_ * k; M[:, 0, 2] = s_ * k; M[:, 1, 1] = k * fl * 1.8; M[:, 2, 0] = -s_ * k; M[:, 2, 2] = c_ * k; M[:, :3, 3] = p; o.many("bird", M)
def knee_mist(t, d=.0034, z0=0.):
    """Low cloud drifting past the knees: the thing is tall enough to have weather."""
    return [((x + 9 * t % 60, y, z + z0), r_, (.86, .90, .96), d * k, 2.6) for x, y, z, r_, k in ((-95, 74, 20, 74, 1.), (55, 88, -30, 80, .8), (10, 62, 60, 58, .7), (130, 70, 10, 70, .8))]
def gild(o, r, k=1.):
    """The eye gilds its own petals."""
    o.light(pt(r["head"], 0, 0, 1.5), 8, AMBER * 26 * k)
def drips(o, knees, feet, t, n=2600, seed=87, size=.20):
    """Seawater still running down the shins and letting go in strings."""
    src = [mix(np.asarray(K), np.asarray(f), u) for K, f in zip(knees, feet) for u in (.05, .22, .40, .58)]; pour(o, src, t, n, seed, size, 60., 1.6, mat=FOAM)
BASE = dict(petal=(1.06, .90, .62), neck=1., arm=1., flare=2.0, toes=[.8] * 4, wig=(0, 0))
def keel(t, x=0., y=HIPY, z=0., pitch=0., roll=0., yaw=0.): return T(x, y + 1.2 * np.sin(t * 1.4), z) @ Ry(yaw) @ Rx(pitch) @ Rz(roll) @ S(SC)
def ripple_w(t, amp=.05, sp=1.6): return lambda sd: (lambda f: amp * np.sin(t * sp - f * 4 + sd))


@shot("frames and limbs", 40.9, 42.35, "apex")
def s24(o, t, T_):
    t = t + 40.9; g = lambda a, b, m="io": key(t, (a, 0), (b, 1, m)); leg_ = [g(40.9 + .10 * i, 41.45 + .16 * i, "in") for i in (0, 1, 2, 3)]; rise = key(t, (40.84, -26), (41.56, 112, "out"), (42.35, 172)); feet = [mix(f * [.35, 0, .55] + V(0, rise + 16, 0), f, k) for f, k in zip(FEET, leg_)]; M = keel(t, y=rise, pitch=.10 * (1 - g(41, 42.3))); fold = g(41.0, 42.0)
    colossus(o, M, dict(BASE, feet=feet, gear=t * 5, neck=mix(.25, 1, g(40.9, 42.1)), nk0=mix(.1, .95, g(41, 42.2)), nk2=mix(.05, .27, g(41, 42.2)), arm=g(41.3, 42.2), horn=mix(.3, 1, fold), L1=mix(4.4, 8.2, fold), L2=mix(5.0, 10.6, fold), mspread=mix(.05, .55, g(41.5, 42.35)), munfold=lambda f: key(t, (41.45 + .35 * f, 0), (42.0 + .35 * f, 1)), mpitch=mix(.9, .25, fold), glow=1.2, toes=[mix(0, .9, k) for k in leg_], crown=1., flare=1.9)); fs = [.34, .50, .72, .95]; hits = [41.45 + .16 * i for i in range(4)]
    def ex(X, Z):
        e = 0
        for f, h in zip(FEET, hits): a, r = ring_h(X, Z, f, t - h, 58, 12, 11, .7); e = e + a
        r = np.hypot(X, Z); up = 34 * np.exp(-(r / 62) ** 2) * (1 - g(40.95, 41.7)) - 7 * np.exp(-(r / 34) ** 2) * g(41.1, 41.6) * (1 - g(41.6, 42.3)); return e + up, np.clip(np.abs(e) * .10, 0, 1) + .8 * np.exp(-(r / 80) ** 2), 0 * X, 1.
    EYE[0] = V(-180, 8, 240); [spray(o, f * [1, 0, 1], t, h, 9000, 70 + i, 74, 44, .22) for i, (f, h) in enumerate(zip(FEET, hits))]; spray(o, (0, 6, 0), t, 40.86, 26000, 69, 120, 74, .20, 30., 44.); pour(o, [pt(M, x, -1, z) for x in (-1, 1) for z in (-3, -1, 1, 3)], t, 1600, 80, .55, 110.); fl = sum(np.exp(-max(t - a, 0) / .06) * (t >= a) for a in (41.02, 41.12, 41.78, 41.9)); e = path3(t, [(40.9, (-150, 9, 215)), (42.35, (-205, 7, 262))]); a = path3(t, [(40.9, (0, 62, 0)), (41.5, (0, 112, 0)), (42.35, (0, 158, 0))])
    if fl > .01: o.light((180, 420, -260), 30, V(.65, .78, 1.) * 260 * fl)
    return dict(**sea(o, t, feet, ex), cam=cam(e, a, 58, focus=300, shake=.004 + .010 * max(np.exp(-abs(t - h) * 6) for h in hits), t=t, f=5.), sky=sky((.42, .30, -.86), (4.2, 5.0, 6.2), **dict(STORM, zenith=(.022, .034, .052), cloudDark=(.032, .042, .055), flashP=(2., 3.2, -3.), flash=22 * fl, horizon=(.17, .20, .24), haze=.02)), frame=dict(FA, fogD=.00050, fogAmb=[.05, .065, .085], fogH=130.), grade=dict(GA, exposure=1.4, fade=key(t, (42.2, 1), (42.33, 0, "lin"))), puffs=puffs([((x, 14 + 20 * max(t - 40.9, 0), z), 40 + 34 * max(t - 40.9, 0), (.85, .9, .95), .022 * np.exp(-max(t - 40.9, 0) * 1.5)) for x, z in ((-34, 0), (34, 20), (0, -40))] + [((f[0], 8 + 10 * max(t - h, 0), f[2]), 22 + 40 * max(t - h, 0), (.85, .9, .95), .030 * (t > h) * np.exp(-max(t - h, 0) * 1.2)) for f, h in zip(FEET, hits)]))


GOLD = (15, 10.2, 6.0)
@shot("reveal", 42.35, 45.7, "apex")
def s25(o, t, T_):
    t = t + 42.35; op = key(t, (43.85, 0), (45.3, 1)); M = keel(43. + max(t - 43.6, 0), y=mix(176, HIPY, op)); up = key(t, (43.55, 0), (44.55, 1)); ig = key(t, (43.5, 0), (43.56, .55), (43.62, .2), (43.72, 1, "out")); look_ = key(t, (43.72, 0), (44.5, 1)); r = colossus(o, M, dict(BASE, feet=FEET, gear=t * 1.6, nk0=mix(.62, 1.02, up), nk2=mix(.31, .235, up), hx=mix(.55, .0, up), mspread=mix(.16, 1., op), munfold=lambda f: key(t, (43.75 + .6 * f, .06), (44.75 + .6 * f, 1)), mpitch=mix(.75, .16, op), mwave=ripple_w(t, .04), glow=.02 + 3.6 * ig, iris=mix(.05, 1., ig), ap=mix(.0, 1., key(t, (43.5, 0), (43.85, 1))), lid=(mix(1., .16, ig), mix(1., .10, ig)), flare=mix(2.75, 1.85, look_), hy=mix(.75, -.22, look_), horn=1.))
    if ig > .01: gild(o, r, ig)
    scatter_birds(o, pt(M, 0, 3.2, 0), t, 43.95); birds(o, (-90, 105, 90), t - 42, 80, 40); pour(o, [pt(M, x, -1.2, z) for x in (-1, 1) for z in (-3, -1, 1, 3)] + [pt(r["head"], 0, -.9, 0)], t, 5200, 81, .40, 150., mat=FOAM); pour(o, [pt(M, s_ * 3.2, .4, z) for s_ in (-1, 1) for z in (-1.5, .5)], t, 2600, 84, .34, 160., 9., mat=FOAM)
    e = path3(t, [(42.35, (-128, 5, 306)), (44.2, (-94, 5.5, 250)), (45.7, (-72, 6, 218))]); a = path3(t, [(42.35, (0, 46, 0)), (43.0, (0, 62, 0)), (44.6, (3, 146, 0)), (45.7, (4, 171, 0))]); return dict(**sea(o, t, FEET), cam=cam(e, a, 76, focus=270, shake=.0016, t=t), sky=sky((.29, .50, -.82), GOLD, **dict(STORM, cloudWind=(t * .03, 0, t * .02))), frame=dict(FA, fogD=.00020), grade=dict(GA, exposure=key(t, (43.45, 1.02), (44.3, 1.45)), contrast=1.68), puffs=puffs([((x, 20, z), r_, (.9, .9, .9), .0007, 1.3) for x, z, r_ in ((-120, -160, 130), (90, -190, 140), (10, -90, 90), (240, -60, 120))] + knee_mist(t)))


# ---- power ------------------------------------------------------------------------------------------------------------------------------------
HIT = 46.75
@shot("footfall", 45.7, 47.65, "apex")
def s26(o, t, T_):
    t = t + 45.7; k = key(t, (45.7, .22), (HIT, 1, "in")); up_ = np.sin(np.pi * mix(.30, 1, (k - .22) / .78)); f0 = mix(V(-31, -13, 10), V(-31, -13, 64), k) + V(0, 58 * up_, 0); feet = [f0] + FEET[1:]; j = np.exp(-max(t - HIT, 0) * 3) * (t > HIT); M = keel(t, z=6 + 10 * k, y=HIPY - 3 * j, pitch=.05 * k); r = colossus(o, M, dict(BASE, feet=feet, gear=t * 3, mspread=.92, mpitch=.2, mwave=ripple_w(t, .05), glow=1.5, hx=.25, toes=[mix(.05, .9, key(t, (HIT - .25, 0), (HIT + .1, 1)))] + [.8] * 3)); gild(o, r); drips(o, r["knees"][1:], feet[1:], t); c = V(-31, 0, 64)
    def ex(X, Z):
        a, r = ring_h(X, Z, c, t - HIT, 62, 7, 7.5, .9); b, _ = ring_h(X, Z, c, t - HIT - .22, 50, 6, 7, .9); fg = np.ones_like(X); near = (np.abs(a) + np.abs(b)) > .02     # a torn crown, not a row of humps
        if near.any(): x_, z_ = X[near] - c[0], Z[near] - c[2]; q_, r_ = np.arctan2(z_, x_), r[near]; w1 = fbm(P3(q_ * 7, r_ / 40, 4.), 3); w2 = fbm(P3(x_ / 5, z_ / 5, 9.), 3); fg[near] = np.clip(.62 + 1.1 * w1 + .75 * w2, .05, 1.7)
        a, b = a * fg, b * fg; dip = -9 * np.exp(-(r / 15) ** 2) * np.exp(-max(t - HIT, 0) * 2.2) * (t > HIT); return a + b + dip, (np.clip(np.abs(a) * .20, 0, 1) + .75 * np.exp(-(r / 34) ** 2) * (t > HIT)) * np.clip(fg * 1.1 - .12, 0, 1), np.clip(a * .09, 0, 1), 1.
    pour(o, [f0 + V(0, 6, 0), f0 + V(6, 5, 4), f0 + V(-6, 5, 4), r["knees"][0]], t, 1500, 82, .42, max(f0[1] + 14, 8), 5.); EYE[0] = V(-76, 6, 106); spray(o, c, t, HIT, 34000, 83, 92, 60, .15, 30., 10.); spray(o, c, t, HIT + .03, 18000, 84, 46, 88, .13, 30., 13.); ps = [((c[0] + np.cos(q) * (10 + 46 * a_), 6 + 16 * a_, c[2] + np.sin(q) * (10 + 46 * a_)), 13 + 24 * a_, (.92, .95, .98), .085 * np.exp(-a_ * 3.2)) for a_ in [max(t - HIT, 0)] for q in np.arange(6) * TAU / 6] if t > HIT else [((0, -500, 0), 1, (1, 1, 1), 0)] * 6
    e = path3(t, [(45.7, (-74, 5.5, 104)), (47.65, (-77, 7.5, 109))]); a = path3(t, [(45.7, (-12, 178, 44)), (46.05, (-14, 160, 44)), (HIT - .12, (-25, 48, 42)), (47.65, (-24, 58, 36))]); return dict(**sea(o, t, feet, ex, -40, 60), cam=cam(e, a, 76, focus=70, shake=.0025 + .045 * j, t=t, f=9.), sky=sky((.55, .24, -.80), GOLD, **dict(STORM, cloudWind=(t * .03, 0, t * .02))), frame=dict(FA, fogD=.00022), grade=dict(GA, exposure=1.42), puffs=puffs(ps))


@shot("drivetrain", 47.65, 49.1, "apex")
def s27(o, t, T_):
    t = t + 47.65; w = key(t, (47.65, 0), (49.1, 1)); f = [V(-31, -13, 64), mix(V(31, -13, 14), V(31, 30, 56), w)] + FEET[2:]; M = keel(t, z=14 + 6 * w, pitch=.05); r = colossus(o, M, dict(BASE, feet=f, gear=t * 4.2, mspread=.9, mpitch=.2, glow=1.5, breath=t * 3, mwave=ripple_w(t, .05))); K = r["knees"][1]; drips(o, r["knees"], f, t, 1800, 88, .10); pour(o, [K, K + V(0, -8, 0)], t, 2600, 85, .075, 130., 6.); hipw = pt(M, 1.15, .1, 2.9); e = K + path3(t, [(47.65, (19, 3, 27)), (49.1, (27, -5, 25))]); a = mix(K, hipw, .16) + V(0, 0, 0); birds(o, (120, 60, -60), t - 47, 60, 40, 4)
    return dict(**sea(o, t, f), cam=cam(e, a, 52, K, .16, shake=.004, t=t, f=2.), sky=sky((.80, .34, .46), GOLD, **STORM), frame=FA, grade=dict(GA, exposure=1.15))


# ---- 49.1-54: the storm obeys -----------------------------------------------------------------------------------------------------------------
SL = 51.45      # the slam
def front(t): return 690 - 152 * (t - 49.1) if t < SL else 333 - 152 * .55 * (1 - np.exp(-(t - SL) / .55))
def rad(t): x = max(t - SL, 0); return 420. * min(x, 1.) ** .80 + 230. * max(x - 1., 0)     # the shock reaches the wave before the cut
def wall(t, A=185.):
    zf, Rp = front(t), rad(t); from .mesh import noise as nz
    def ex(X, Z):
        q = Z - zf + 26 * nz(np.stack([X / 230, 0 * X, 0 * X + t * .15], -1)); hump = np.where(q < 0, np.exp(-np.abs(q / 46) ** 1.35), .52 * np.exp(-(q / 90) ** 2) + .48 * np.exp(-(q / 520) ** 2)); A_ = A * (1 + .22 * nz(np.stack([X / 190, 0 * X + 3, 0 * X + t * .2], -1)) + .08 * nz(np.stack([X / 40, Z / 60, 0 * X + t * .5], -1))); r = np.hypot(X, Z - 40); m = 1.0 if Rp <= 0 else np.clip((r - Rp + 70) / 170, 0, 1); m = m * m * (3 - 2 * m) if Rp > 0 else m; rim = 0 if Rp <= 0 else mix(20, 42, min(Rp / 200, 1)) * np.exp(-((r - Rp) / 26) ** 2) * np.exp(-Rp / 900); h = hump * A_ * m + rim; st = nz(np.stack([X / 26, Z / 12, 0 * X + t * .8], -1)); fo = np.clip((np.exp(-((q + 6) / 22) ** 2) * (.75 + .8 * st) + .30 * (q < 20) * (q > -80) * np.clip(st + .15, 0, 1)) * m, 0, 1) + (np.clip(rim / 40, 0, 1) * np.clip(.60 + 1.0 * st, 0, 1) if Rp > 0 else 0) + (.42 * np.clip(st + .1, 0, 1) * (r < Rp) * np.exp(-Rp / 700) if Rp > 0 else 0); th = np.exp(-((q + 8) / 24) ** 2) * m; damp = 1. if Rp <= 0 else mix(.10, 1., m); return h, fo, th, damp
    return ex
def stance(t):
    k = key(t, (49.8, 0), (51.0, 1), (SL, 1), (SL + .01, 1)); drop = key(t, (51.12, 0), (SL, 1, "in")); f1 = V(31, -13, 26) + V(0, 62 * k * (1 - drop), 34 * k); return [FEET[0], f1, FEET[2], FEET[3]], k, drop
def apexform(o, t, **kw):
    f, k, dr = stance(t); fl = key(t, (SL - .05, 0), (SL + .40, 1, "snap")); fu = key(t, (49.15, 0), (50.25, 1)); M = keel(t, y=HIPY + 7 * k * (1 - dr) - 5 * dr, z=4 * k, pitch=-.13 * k * (1 - dr) + .07 * dr); st = dict(BASE, feet=f, gear=t * 2 + 14 * key(t, (50, 0), (SL, 1, "in")), mspread=mix(mix(.90, .55, fu), 1.12, fl), munfold=mix(mix(1., .80, fu), 1., fl), mpitch=mix(mix(.20, .45, fu), .02, fl), mfold=mix(mix(.22, .30, fu), .10, fl), mwave=ripple_w(t, .04 + .10 * np.exp(-max(t - SL, 0) * 2.) * (t > SL), 9 if t > SL else 2), glow=1.5 + 2.2 * fl * np.exp(-max(t - SL, 0) * .7), flare=mix(1.9, 1.05, fl), nk0=mix(.95, 1.10, k) - .10 * dr, nk2=mix(.235, .20, k) + .045 * dr, hx=mix(.0, -.10, k) + .22 * dr, hsweep=-1.3 - .5 * fl, L1=8.2, L2=10.6); st.update(kw); r = colossus(o, M, st); gild(o, r); return f, r, fl


@shot("it comes again", 49.1, 50.75, "apex")
def s28(o, t, T_):
    t = t + 49.1; f, r, fl = apexform(o, t); birds(o, (60, 120, -20), t - 49, 80, 50, 5, 1.1, (-20, 0, -14)); e = path3(t, [(49.1, (235, 24, -330)), (50.75, (222, 21, -290))]); a = path3(t, [(49.1, (40, 140, 60)), (50.75, (30, 146, 60))]); zf = front(t); return dict(**sea(o, t, f, wall(t, key(t, (49.1, 175), (50.75, 345, "lin")))), cam=cam(e, a, 74, focus=250, shake=.003, t=t, f=2.), sky=sky((-.50, .30, .82), (11, 9.4, 7.4), **dict(STORM, moonR=0., cloudWind=(t * .05, 0, -t * .05))), frame=dict(FA, fogD=.00035), grade=dict(GA, exposure=1.5), puffs=puffs([((x, 186, zf + 10), 34, (.9, .94, .96), .010, 1.8) for x in (-420, -300, -180, -60, 60, 180, 300, 420)]))


@shot("obey", 50.75, 52.45, "apex")
def s29(o, t, T_):
    t = t + 50.75; f, r, fl = apexform(o, t); c = V(31, 0, 60); j = np.exp(-max(t - SL, 0) * 2.6) * (t > SL); EYE[0] = V(-410, 28, 193); spray(o, c, t, SL, 30000, 86, 110, 80, .30, 28., 10.); spray(o, c, t, SL + .02, 14000, 87, 60, 130, .24, 28., 14.); a_ = max(t - SL, 0); e = path3(t, [(50.75, (-395, 17, 190)), (52.45, (-430, 40, 196))]); a = path3(t, [(50.75, (0, 122, 128)), (52.45, (0, 116, 122))]); ps = [((c[0] + np.cos(q) * (14 + 90 * a_), 8 + 18 * a_, c[2] + np.sin(q) * (14 + 90 * a_)), 15 + 46 * a_, (.92, .95, .98), .055 * np.exp(-a_ * 1.7) * (t > SL)) for q in np.arange(8) * TAU / 8]
    scatter_birds(o, pt(r['head'], 0, -6, -4), t, SL - .1, 60, 30., 23)
    if fl > 0: o.light(pt(r["head"], 0, 0, 1.4), 10, AMBER * 22 * fl * np.exp(-a_ * 1.2))
    return dict(**sea(o, t, f, wall(t)), cam=cam(e, a, 63, focus=400, shake=.002 + .05 * j, t=t, f=9.), sky=sky((.80, .26, .30), GOLD, **dict(STORM, moonR=0., cloudWind=(t * .05, 0, -t * .05))), frame=dict(FA, fogD=.00036), grade=dict(GA, exposure=1.5), puffs=puffs(ps))


@shot("the sky opens", 52.45, 54.3, "apex")
def s30(o, t, T_):
    t = t + 52.45; f, r, fl = apexform(o, t); hole = key(t, (52.45, .8), (54.3, 3.3, "out")); birds(o, (-60, 170, 40), t - 52, 90, 70, 6, 1.2); e = path3(t, [(52.45, (-215, 118, -335)), (54.3, (-165, 62, -365))]); a = path3(t, [(52.45, (6, 128, 40)), (54.3, (4, 205, 40))]); return dict(**sea(o, t, f, wall(t)), cam=cam(e, a, 76, focus=420, shake=.0012, t=t), sky=sky((.30, .56, .78), (21, 16, 10.5), **dict(STORM, cloudCover=.80, cloudDark=(.026, .033, .044), horizon=(.17, .165, .165), holeC=(1.0, 3.6), holeR=hole, swirl=2.2 + .8 * (t - 52), zenith=(.09, .17, .27), moonR=.30, moonDir=(-.02, .60, .80), moonGain=.55, moonCrack=.5, moonGlow=(1, .32, .08))), frame=dict(FA, fogD=.00014, fogH=150., fogAmb=[.05, .065, .085]), grade=dict(GA, exposure=1.12, contrast=1.72))


# ---- 54.3-60 ------------------------------------------------------------------------------------------------------------------------------------
@shot("still there", 54.3, 56.75, "apex")
def s31(o, t, T_):
    t = t + 54.3; du = key(t, (55.75, 0), (56.75, 1)); tl = key(t, (54.95, 0), (55.35, -.40, "snap"), (56.5, -.34)); lu = key(t, (54.45, .1), (54.55, 1), (54.72, .06), (56.15, .06), (56.22, 1), (56.36, .05)); M = T(0, 210, 0) @ Ry(.10) @ Rx(.10) @ Rz(tl) @ S(14.); op = key(t, (54.4, 1), (55.0, 1.)); st = dict(gear=t * .8, iris=key(t, (54.4, .4), (55.0, 1.), (55.5, .8), (56.2, 1.)), lid=(lu, lu * .9), glow=1.7, cp=mix(.25, .62, key(t, (54.6, 0), (55.0, 1, "snap"))), corez=.004, cbrow=.18 + .25 * key(t, (55.35, 0), (55.5, 1), (56.0, .2)), face=0., ap=1., flare=mix(1.0, 1.7, key(t, (54.3, 0), (55.2, 1))), petal=PGOLD); wg = (.10 * np.sin(t * 3) + key(t, (55.0, 0), (55.3, .3), (55.9, 0)), .10 * np.sin(t * 3 + 1)); nested_head(o, M, st); horns(o, M, 1., wig=wg); d = float(np.exp(key(t, (54.3, np.log(62.)), (56.2, np.log(2.1)), (56.75, np.log(1.85))))); c = pt(M, 0, 0, .0); n = M[:3, 2] / 14.; e = c + n * d + V(.12, .05, 0) * d; o.light(e + V(d * 1.1, d * .55, -d * .75), d * .10, mix(V(1, .74, .5) * 5., V(1, .34, .10) * 7., du))
    return dict(**sea(o, t, FEET), cam=cam(e, c, 40, d - .3, min(d * .006, .03), shake=.0018, t=t), sky=sky((.88, .36, .26), tuple(mix(V(15, 9.6, 5.4), V(17, 6., 2.), du)), **dict(STORM, cloudCover=.55, moonR=0., zenith=tuple(mix(V(*STORM['zenith']), V(*DOOM['zenith']), du)), horizon=tuple(mix(V(*STORM['horizon']), V(*DOOM['horizon']), du)))), frame=dict(FA, fogAmb=[mix(p_, q_, du) for p_, q_ in zip(FA['fogAmb'], (.06, .024, .018))]), grade=dict(GA, exposure=mix(1.35, 1.5, du), contrast=1.5, bloom=.06))


DOOM = dict(STORM, zenith=(.020, .026, .045), horizon=(.30, .15, .085), haze=.012, cloudCover=.34, cloudTint=(1, .72, .5), cloudDark=(.035, .030, .036), moonR=.66, moonLight=(-.85, .55, -.35), moonGain=.85, moonGlow=(1, .30, .07), moonCrack=.72, moonFall=.7, stars=.0)
@shot("evolution never ends", 56.75, 60.0, "apex")
def s32(o, t, T_):
    t = t + 56.75; turn = key(t, (56.9, 0), (58.3, 1)); stir = key(t, (58.2, 0), (59.9, 1, "in")); jit = .02 * stir * np.sin(t * 60); yw = mix(-.34, .12, turn); f = [(Ry(-.30) @ np.array([*q, 1.]))[:3] for q in FEET]; M = keel(t, yaw=yw, y=HIPY - 4 * key(t, (58.0, 0), (58.6, 1)) + 26 * key(t, (58.7, 0), (60.0, 1, "in")), roll=jit * .3); r = colossus(o, M, dict(BASE, feet=[q + V(0, 0, 0) for q in f], gear=t * 1.2 + 26 * stir ** 2, neck=mix(1.9, 2.5, stir), hs=1.7, nky=0., hy=mix(-2.75, .06, turn), nk0=1.52, nk1=-.055, nk2=mix(.27, .24, turn), hx=mix(.10, -.12, turn), mstart=mix(.60, .68, stir), marc=1.75, mspread=mix(.95, 1.12, stir), munfold=1., mpitch=mix(.2, -.05, stir), mwave=lambda s: (lambda u: .05 * np.sin(t * 2 - u * 4) + .03 * stir * np.sin(t * 47 + u * 9)), glow=1.6 + 1.2 * stir, flare=mix(1.9, 1.2, stir), L1=mix(8.2, 9.4, stir), L2=mix(10.6, 12.4, stir), horn=mix(1., 1.35, stir)))
    gild(o, r, .9)
    b = Big(o, 9.); nw = key(t, (58.5, 0), (59.9, 1)) # a second generation of blades deploys behind the first
    for sd in (-1, 1): mantle(o, M @ T(sd * .7, 1.0, -.9) @ Rx(-mix(.9, -.02, nw)) @ Ry(sd * .12), 12, mix(.04, 1.95, nw), mix(5, 19.5, nw), lambda q: key(t, (58.7 + .5 * q, 0), (59.3 + .5 * q, 1)), lambda u: .04 * np.sin(t * 50 + u * 7) * stir, sd, sd * .66, w=.40)
    q = np.random.default_rng(17); 
    def lift(X, Z): d = np.clip((Z - 900) / 2600, 0, 1); return 420 * d ** 1.6 * np.exp(-(X / 2600) ** 2) * mix(.35, 1., key(t, (57, 0), (60, 1))), .55 * d * (.5 + .5 * np.sin(X * .02 + t)), 0 * X, 1.
    L_ = [((x * 260, 760 + 125 * i - 330 * (t - 56.0) * sp, 2300), 12 + 5 * (i % 3), V(1, .36, .09) * 34) for i, (x, sp) in enumerate(zip(q.uniform(-5, 5, 9), q.uniform(.5, 1.1, 9)))]
    for k, (p, s_, c) in enumerate(L_): o.add("vball", T(*p) @ Rz(.35 * q.normal()) @ S(s_ * 1.0, s_ * 34, s_ * 1.0), mat=EMIT, tint=c / 26. * [2.2, 1.4, 1.2]); 
    birds(o, (60, 90, -120), t - 57, 60, 60, 8, 1.2, (-14, 0, -18)); e = path3(t, [(56.75, (-66, 12, -345)), (60.0, (-46, 16, -400))]); a = path3(t, [(56.75, (0, 176, 0)), (60.0, (0, 212, 0))]); return dict(**sea(o, t, f, lift), cam=cam(e, a, 64, focus=380, shake=.0015 + .006 * stir, t=t, f=5.), sky=sky((.34, .30, .89), (17, 6.0, 2.0), **dict(DOOM, sunSize=.045, haze=.004, moonR=mix(.62, .76, (t - 56.75) / 3.25), moonDir=(.16, mix(.36, .31, (t - 56.75) / 3.25), 1), cloudWind=(t * .04, 0, 0))), frame=dict(FA, fogCol=[1, .62, .42], fogD=.00016, fogAmb=[.030, .018, .020], fogH=90., deep=[.004, .016, .022]), grade=dict(GA, exposure=1.6, contrast=1.66, fade=1. if t < 59.70 else 0.))
