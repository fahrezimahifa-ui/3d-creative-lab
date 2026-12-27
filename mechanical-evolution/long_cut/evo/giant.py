"""Part H. A second wave, bigger. This time it is not afraid."""
from .direct import *
from . import spray as SY
from . import mech, worlds, hull as HU, flight as FL, shore as SH_, wings as W, act2 as A2
from . import titan as TI, broken as BR, surge as SG
from .shore import H as Hfar, SEA, coastline
from .drive import NOP, _oc
from .worlds import P3
from .mesh import *
from .parts import *
XB, CB = HU.XB, HU.CB; GZ = CB + 150.; FLOOR = float(Hfar(XB, GZ)[()]); GIANT = V(XB, FLOOR, GZ)
_k = np.arange(-2., 24., .005)
def ch(ks, f=.6, d=.7):
    """A heavy thing on a spring: always a little late, always arriving."""
    a = np.array([k[0] for k in ks]); v = np.array([k[1] for k in ks], float); tg = v[np.clip(np.searchsorted(a, _k, "right") - 1, 0, len(v) - 1)]; w = TAU * f; x, u = v[0], 0.; out = np.empty(len(_k)); h = .005
    for i in range(len(_k)): u += (w * w * (tg[i] - x) - 2 * d * w * u) * h; x += u * h; out[i] = x
    return out
at = lambda c, h: float(np.interp(h, _k, c))
C1, C2, C3, C4, C5, C6, C7, C8 = 2.9, 5.3, 8.1, 9.8, 12.9, 14.3, 17.0, 20.0
SLAM = 8.75      # the thrust
# ---- the great wave: agent F's surge(), much higher, and opened at the giant ----------------------------------------------------------------------------
_smo = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
_v = np.interp(_k, [-2, 0, 5.3, SLAM + .1, SLAM + 1.2, 24], [84, 84, 90, 92, 150, 140]); _FR = -np.cumsum(_v) * .005; _FR += GZ + 330 - np.interp(SLAM, _k, _FR)
def front(h): return float(np.interp(h, _k, _FR))
def gap(h, z=None):
    """Half width of the opening. The blow runs out to sea; toward the land the two halves keep drifting apart, like water behind a rock."""
    s_ = 0. if z is None else z - GZ; a = np.maximum(h - SLAM - .30 - np.maximum(s_, 0) / 520., 0); g = 86. * (1 - np.exp(-1.7 * a)) + 9 * a; return g * (1 + np.clip(-s_, 0, 400) * .0022) * np.exp(-np.maximum(s_, 0) / 1500.)
def split(h): g = float(gap(h, front(h))); return (XB, g) if g > .5 else None
def wave(h, H0=175., curl=.6):
    v = SG.surge(h, front(h), H0, curl)["surge"]
    if h < SLAM + .28: return v
    p = v["p"].reshape(SG.NX, SG.NS, 3).astype(float); X, Y, Z = p[..., 0], p[..., 1], p[..., 2]; th, fo = v["edge"].reshape(X.shape).astype(float), v["uv"].reshape(X.shape).astype(float); g = gap(h, Z); sd = np.sign(X - XB); zz = Z - front(h) * .6      # the torn shapes travel with the water
    a = np.abs(X - XB) + np.clip(g / 60, 0, 1) * (17 * noise(P3(zz / 105, sd * 3, h * .45)) + 7 * noise(P3(zz / 38, Y / 55 + sd, h * .9)) + 2.6 * noise(P3(zz / 13, Y / 17, h * 1.7))); on = _smo(0, 60, g); w = 30 + .22 * g; k = _smo(0, 1, (a - g) / w); open_ = 1 - on * (1 - k); up = np.maximum(Y - SEA, 0); tall = np.clip(up / H0, 0, 1)
    n1 = noise(P3(zz / 62, sd * 5, h * .8)); n2 = noise(P3(zz / 21, sd * 7, h * 1.5)); past = np.maximum(a - g - w, 0); edge_ = on * _smo(.45, 1., k) * np.exp(-(past / 42) ** 2); fall = edge_ * np.clip(.35 + 1.1 * n1 + .5 * n2, 0, 1)
    over = edge_ * tall * (26 + 26 * n1 + 9 * n2); X2 = X - sd * over; Y2 = np.minimum(Y, SEA) + up * open_ * (1 + .10 * edge_ - .26 * fall) - 7 * on * (1 - _smo(0, .10, k)); wall_ = on * _smo(.02, .2, k) * (1 - _smo(.80, 1., k)); toe = on * np.exp(-((k - .05) / .07) ** 2) * (up > 4)
    st = noise(P3(zz / 24 + Y / 70, Y / 95 + h * .5, sd + 4.)); f2 = np.clip(fo * (1 - .75 * wall_) + wall_ * np.clip(.16 + .75 * st, 0, .55) + edge_ * tall * np.clip(.18 + .8 * n2 + .5 * st, 0, .8) + .85 * toe, 0, 1)
    t2 = np.clip(np.maximum(th * open_, wall_ * (.24 + .42 * k * tall + .25 * n1)) + .55 * edge_ * tall, 0, 1); return bake_grid(X2, Y2, Z, t2 + 8., f2)[0]
def cutspray(o, h, H0, n=20000, seed=91):
    """The edges tear: water thrown off the top of both walls, falling into the opening and blown back."""
    r = np.random.default_rng(seed); life = 2.6; ph = r.random(n) * life; b = np.floor((h - ph) / life) * life + ph; a = h - b; sd = np.where(r.random(n) < .5, -1., 1.); z0 = r.random(n) ** 1.6 * 420 - 30; zf = np.interp(b, _k, _FR) + z0; g = np.array(gap(h, zf)); cl = np.clip(.3 + 1.6 * noise(P3(zf / 26, sd * 3, b * .8)), 0, 1); up = H0 * np.where(r.random(n) < .7, r.uniform(.72, .96, n), r.uniform(.05, .7, n)) * np.exp(-np.maximum(z0, 0) / 900); p = np.stack([XB + sd * (g + 12 + r.uniform(-9, 9, n)), SEA + up, zf], 1); v = np.stack([-sd * r.uniform(4, 34, n), r.uniform(-4, 22, n), r.uniform(-95, -10, n)], 1)
    SY.flecks(o, "drop", b, np.where((g > 25) & (r.random(n) < cl), a, -1.), p, v, 11., .62, life, r, drag=.5, stretch=.035, tint=(1.0, 1.1, 1.16))
# ---- the giant's part ---------------------------------------------------------------------------------------------------------------------------------
YAW = ch([(-2, 0.), (1.1, .12), (2.0, .75), (3.3, 1.75), (4.6, 2.75), (5.6, np.pi)], .34, .95)
WO = ch([(-2, 0.), (4.9, .25), (5.6, .62), (6.5, 1.), (8.35, .86), (SLAM, 1.05), (9.6, 1.), (12.5, .8), (14.4, .62)], .5, .75)
SWP = ch([(-2, 0.), (6.6, .5), (7.4, 1.15), (SLAM - .12, -1.05), (9.9, -.25), (13., 0.)], 1.0, .7)      # + back, - forward
FLP = ch([(-2, 0.), (5.0, .1), (6.4, .30), (7.5, .52), (SLAM - .12, -.02), (10.2, .22), (13., .10)], .9, .65)
TLT = ch([(-2, 0.), (4.9, .5), (6.2, .85), (SLAM - .2, 1.15), (10.4, .75), (13., .55)], .6, .8)
CRO = ch([(-2, -.67), (.35, 0.), (7.3, -5.), (SLAM - .1, 4.), (9.6, 0.)], .75, .6)
PIT = ch([(-2, .036), (4., .03), (7.2, -.12), (SLAM - .05, .16), (9.8, .02), (13., 0)], .7, .65)
LKY = ch([(-2, 0.), (.7, .55), (2.2, .35), (4., .2), (6., .0), (10.4, -.35), (11.8, .3), (13., 0)], .55, .8)
LKX = ch([(-2, -.162), (.35, -.05), (2.4, .10), (6., .16), (9., .02), (13., .1), (14.3, 0)], .5, .8)
IR = ch([(-2, .8), (1.0, .72), (3., .9), (6.8, .62), (9.2, 1.05), (12.9, 1.1)], 1.2, .7)
JET = ch([(-2, 0.), (8.0, 0.), (8.12, .34), (8.45, .55), (SLAM - .12, 1.0), (9.55, .8), (9.95, .34), (10.6, .24), (11.8, .20), (12.7, .16), (13.1, 0.)], 1.6, .8)
BL = [(.35, 1.1), (4.1, 1.1), (11.1, 1.2)]
def lids(h, bl=BL):
    k = max([0.] + [float(ease(np.clip((h - a) / (.42 * d), 0, 1)) - ease(np.clip((h - a - .50 * d) / (.50 * d), 0, 1))) for a, d in bl]); return (.12 + .88 * k, .06 + .80 * k)
STEP = [(round(.6 + .5 * k, 2), (0, 2, 3, 1)[k % 4]) for k in range(12)]      # small slow steps, so the legs never cross
SD = 1.0; LEAD = 1.9      # a step takes SD s and lands where the body will be LEAD s after it started
STANCE = [(q[0] * TI.SIZE, q[2] * TI.SIZE) for q in TI.STANCE]; BODY = TI.FLOOR * TI.SIZE
def feet(h):
    out = []; q = np.array(STANCE)
    for i in range(4):
        y0 = 0.; p = None; lift = 0.; mine = [a for a, j in STEP if j == i]; ys = [0.] + [at(YAW, a + LEAD) if k < len(mine) - 1 else np.pi for k, a in enumerate(mine)]; y = 0.
        for k, a in enumerate(mine):
            u = np.clip((h - a) / SD, 0, 1); y = mix(y, ys[k + 1], float(ease(u))); lift = max(lift, 7.5 * np.sin(np.pi * u) ** 1.3)
        r = Ry(np.pi + y)[:3, :3] @ V(q[i][0], 0, q[i][1]); x, z = GIANT[0] + r[0], GIANT[2] + r[2]; out.append(V(x, float(Hfar(x, z)[()]) + .25 + lift, z))
    return out
def me(o, h, **k):
    BR.add(o)
    f = feet(h); p = GIANT + V(1.2 * np.sin(h * .8), BODY + at(CRO, h) - .8 + .8 * np.sin(h * 1.25), 0); a = dict(yaw=np.pi + at(YAW, h), pitch=at(PIT, h) + .01 * np.sin(h * 1.1), roll=.014 * np.sin(h * .9 + 1), feet=f, wings=float(np.clip(at(WO, h), 0, 1.08)), sweep=at(SWP, h), flap=at(FLP, h) + .03 * np.sin(h * 1.3), petals=1. - .12 * at(JET, h) * 0, look=(at(LKY, h) + .03 * np.sin(h * .7), at(LKX, h)), iris=at(IR, h), lid=lids(h), glow=1.15 + .25 * np.sin(h * 2.1) * .5, jets=max(at(JET, h), 0)); a.update(k); TI.TILT[0] = a.pop('tilt', at(TLT, h)); r = TI.giant(o, 60. + h, p, **a); r["p"] = p; glass(o, r, h); shutters(o, r, h); return r
# ---- water, light -----------------------------------------------------------------------------------------------------------------------------------------------
def feetwater(h):
    f = feet(h); land_ = [(a + SD - .03, i) for a, i in STEP if h > a + SD - .03] + [(-.12, 0)]; s = h - SLAM
    def ex(X, Z):
        e, fo = 0. * X, 0. * X; n = noise(P3(X / 7., Z / 7., h * .35)); n2 = noise(P3(X / 21., Z / 21., 3 + h * .15))
        for q in f: r = np.hypot(X - q[0], Z - q[2]); wet = np.clip((SEA + 4 - q[1]) / 6, 0, 1); fo = np.maximum(fo, wet * (np.exp(-((r - 3.5) / 3.2) ** 2) * (.8 + n) + np.exp(-(r / 19) ** 2) * np.clip(.35 + 1.3 * n + .5 * n2, 0, .8))); e += wet * .35 * np.sin(r * .55 - h * 4.6) * np.exp(-r / 16) * np.clip(r / 5, 0, 1)
        for a0, i in land_:
            a = h - a0; q = f[i]; r = np.hypot(X - q[0], Z - q[2]); R = 4 + 21 * a ** .8; g = np.exp(-1.1 * a); e += 2.6 * g * np.exp(-((r - R) / (1.6 + 2.6 * a)) ** 2) * (1 + .5 * n); fo = np.maximum(fo, g * (np.exp(-((r - R) / (2.4 + 5 * a)) ** 2) + .7 * (r < R)) * (.8 + .7 * n))
        if s > 0:
            r = np.hypot(X - GIANT[0], Z - GIANT[2]); R = 6 + 245 * s ** .85; g = np.exp(-.62 * s); e += 9.5 * _smo(.02, .34, s) * g * np.exp(-((r - R) / (6 + 10 * s)) ** 2) * (1 + .12 * n + .30 * n2) - 3.0 * g * np.exp(-(r / (R * .75 + 1)) ** 4); fo = np.maximum(fo, np.clip(.95 * np.exp(-((r - R) / (6 + 16 * s)) ** 2) * g ** .4 * np.clip(.75 + .9 * n + .5 * n2, 0, 1) + .55 * (r < R) * np.exp(-.55 * s) * np.clip(.15 + 1.5 * n2 + .9 * n, 0, 1), 0, 1.2))
        return e, fo, 0 * X
    return ex
def dyn(h, cx=XB, cz=None, w=True, **k):
    if worlds.LITE[0]: return {}
    d = dict(rest(), swell=FL.swell(260. + h, cx, CB + 100 if cz is None else cz, feetwater(h)))
    d["surge"] = wave(h, **k) if w else SG.HID      # always said: a mesh left out keeps its last shape
    return dict(dyn=d)
def light(h, gold=0., dark=0., **g):
    """dark: the wave takes the light away; gold: it is given back."""
    w = FL.air(160. + h); s, f = w["sky"], w["frame"]; m = lambda a, b, k: lst(mix(V(*a), V(*b), k)); s["cloudCover"] = mix(mix(.50, .68, dark), .34, gold); s["sunCol"] = m(m(s["sunCol"], V(*s["sunCol"]) * .62, dark), (17., 11.6, 6.0), gold); s["zenith"] = m(m(s["zenith"], (.045, .080, .150), dark * .8), (.13, .22, .40), gold); s["horizon"] = m(m(s["horizon"], (.24, .30, .38), dark * .8), (.72, .55, .36), gold); f["fogAmb"] = m(m(f["fogAmb"], (.13, .19, .28), dark), (.36, .34, .33), gold); f["fogD"] = mix(.00042, .00055, dark); w["grade"].update(g); return w
def mistwall(h, H0, n=44, curl=.5, dens=1.):
    """White smoke at the foot, spindrift off the crest."""
    L = SG.mist(h, front(h), H0, curl, span=1150., n=n, dens=dens * .7, split=split(h)); L = [(q[0] - V(0, .06 * H0, 0), q[1] * 1.7, q[2], q[3] * .16, q[4]) if i % 2 == 0 else q for i, q in enumerate(L)]; g = float(gap(h, front(h))); return [q for q in L if abs(q[0][0] - XB) > g * 1.35 + 20] if g > 1 else L
def spindrift(o, h, H0, n=22000, curl=.5, span=640.):
    SG.spindrift(o, h, front, H0, curl, n=n, span=span, size=.42, split=split(h), life=2.4); SG.boil(o, h, front, H0, curl, n=n, span=span, size=.5, split=split(h), life=1.9)
def runoff(o, h, r, n=16000, seed=5, k=1.):
    """The sea is still coming off it."""
    q = np.random.default_rng(seed); life = 2.9; ph = q.random(n) * life; b = np.floor((h - ph) / life) * life + ph; a = h - b; H_ = r["head"]; c = r["p"]; an = q.uniform(0, TAU, n); src = np.stack([c[0] + np.cos(an) * q.uniform(3, 17, n), c[1] + q.uniform(-10, 14, n), c[2] + np.sin(an) * q.uniform(3, 15, n)], 1); st = np.floor(q.random(n) * 46); q2 = np.random.default_rng(seed + 1); sx = q2.uniform(-17, 17, 46); sz = q2.uniform(-13, 13, 46); sy = q2.uniform(-12, 8, 46); on = q.random(n) < .75; i = st.astype(int); src[on] = (np.stack([c[0] + sx[i], c[1] + sy[i], c[2] + sz[i]], 1) + q.normal(size=(n, 3)) * .22)[on]
    g = k * np.exp(-(b + 1.5) * .42) * (.35 + .65 * (q2.random(46)[i] > .3)); a = np.where((q.random(n) < g) & (src[:, 1] - 4.9 * a * a > SEA), a, -1.); SY.flecks(o, "drop", b, a, src, q.normal(size=(n, 3)) * .5, 9.8, .16, life, q, stretch=.10, tint=(1.0, 1.1, 1.2))
def stepspray(o, h):
    for k, (a0, i) in enumerate([(-.12, 0)] + [(a + SD - .05, i) for a, i in STEP]):
        a = h - a0
        if -.05 < a < 3.4:
            f = feet(a0 + .01)[i]; r = np.random.default_rng(300 + k); n = 4200; an = r.uniform(0, TAU, n); vo = r.uniform(2, 17, n); vu = r.uniform(3, 23, n) * r.random(n) ** .5; b = a0 + r.random(n) * .18; SY.flecks(o, "drop", b, h - b, np.stack([f[0] + np.cos(an) * 3.2, 0 * an + SEA + 1.2, f[2] + np.sin(an) * 3.2], 1), np.stack([np.cos(an) * vo, vu, np.sin(an) * vo], 1), 9.8, .15, 3.2, r, drag=.25, stretch=.05, tint=(1.05, 1.15, 1.25))
def birds(o, h, c, n, R, vel, seed, size=1.5, burst=None): FL.flock(o, h, np.asarray(c, float), n, R, vel, seed, size, burst)
def lamp(o, p, rad, E, col, at=(0, 48, 0)):
    """A big soft light that gives the irradiance E at the machine."""
    p = GIANT + V(*p); d2 = float(((p - GIANT - V(*at)) ** 2).sum()); o.light(p, rad, V(*col) * E * (d2 + 4 * rad * rad) / (np.pi * rad * rad))
class Fine:
    """Drops stay drops: nothing thrown may cover more than a small angle, however near the lens it comes."""
    def __init__(s, o, c, k=.0030, rag=9.): s.o, s.c, s.k, s.r = o, np.asarray(c, float), k, rag
    def many(s, name, M, mat=None, tint=(1, 1, 1), **kw):
        z = np.linalg.norm(M[:, :3, 0], axis=1); d = np.linalg.norm(M[:, :3, 3] - s.c, axis=1); M = M.copy(); M[:, :3, :3] *= np.minimum(1, s.k * (s.r if name.startswith('rag') else 1.) * d / np.maximum(z, 1e-9))[:, None, None]; s.o.many(name, M, mat=mat, tint=tint, **kw)
def fire(o, h, r, n=2600):
    """Two long flames: a white heart, gold, orange where they tear."""
    j = max(at(JET, h), 0) / .85; L = []
    if j < .03: return L
    for s, (p, d) in enumerate(r["nozzles"]):
        q = np.random.default_rng(700 + s); d = nrm(np.asarray(d) + V(0, -.10, 0)); x = nrm(np.cross(d, (0, 1, 0))); y = np.cross(x, d); life = .42; ph = q.random(n) * life; b = np.floor((h - ph) / life) * life + ph; a = h - b; u = a / life; LN = 62 * j ** .7; an = q.uniform(0, TAU, n); rr = q.random(n) ** .5 * (1.1 + 3.4 * u ** .8 + .9 * np.sin(an * 3 + h * 40 - u * 9) * u); P = p + d * (u ** .82 * LN * (.72 + .28 * q.random(n)))[:, None] + x * (np.cos(an) * rr)[:, None] + y * (np.sin(an) * rr)[:, None]
        for lo, hi, col in ((0, .30, (26, 19, 9.5)), (.30, .62, (17, 7.6, 1.7)), (.62, 1.01, (7.5, 2.1, .32))):
            m = (u >= lo) & (u < hi); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; sz = np.where(m, (.20 + .42 * u) * q.uniform(.5, 1.2, n) * (1 - u ** 3), 1e-5); M[:, :3, 0] = x * sz[:, None]; M[:, :3, 1] = y * sz[:, None]; M[:, :3, 2] = d * (sz * np.where(m, 9, 1))[:, None]; M[:, :3, 3] = P; o.many("drop", M, mat=EMIT, tint=tuple(V(*col) * j))
        for f, k in ((.12, 1.), (.45, .8), (.8, .5)): o.light(p + d * LN * f, 2.2, V(1., .52, .17) * 520 * k * j * (1 + .12 * np.sin(h * 61 + f * 9 + s)))
        L += [(p + d * LN * f + V(0, 1.5 * f, 0), 2.4 + 7. * f, (1., .86, .66), .10 * j * (1 - .6 * f), 1.) for f in (.2, .42, .64, .88)]
    return L
def glass(o, r, h, k=1.):
    """The eye as an eye: a ring of amber fire round a deep pupil, under a dome of glass."""
    M = r["head"]; o.add("h_iris", M @ T(0, 0, .655) @ Rz(.05 * np.sin(h * .8)) @ S(.745, .745, .74), tint=V(1., .36, .045) * 1.05 * k, seed=.2); o.add("h_rim", M @ T(0, 0, .655) @ S(.745)); o.add("cornea", M @ T(0, 0, .70) @ S(1.36))
def shutters(o, r, h):
    """The jets close when they are not needed."""
    j = float(np.clip(1 - max(at(JET, h), 0) / .12, 0, 1)) ** .5
    for s, (p, d) in enumerate(r["nozzles"]):
        d = nrm(np.asarray(d)); M = look(p - d * .5, d, (0, 1, 0))
        for i in range(9): o.add("h_leaf", M @ Rz(i * TAU / 9 + s * .2) @ T(0, 0, -.04 * (i % 3)) @ T(0, 4.0, 0) @ Rx(.10) @ S(1, 1e-3 + j, 1), tint=(.10, .095, .09), seed=.11 * i)
def clear(L, c):
    """Mist thins out right at the lens, so it drifts past instead of closing the picture."""
    return [(q[0], q[1], q[2], q[3] * (.12 + .88 * float(_smo(.5 * q[1], 2.1 * q[1], np.linalg.norm(np.asarray(q[0]) - c)))), *q[4:]) for q in L]
def rest():
    """Moving meshes of the part before that must not stay on screen."""
    import sys; w = sys.modules.get("evo.wave"); return dict(w.park()) if w is not None and hasattr(w, "park") else {}
def eyeat(x, z, up): return V(x, float(Hfar(x, z)[()]) + up, z)
def shore_(x, d, up): z = float(coastline(x)) - d; return eyeat(x, z, up)
def shk(h): return .0016 + .012 * np.exp(-max(h - SLAM - .02, 0) * 2.4) * (h > SLAM)
_look = HU.look_
def small(o, C, h, lid, turn=0., up=0., glow=1.):
    """The one who woke up on the sand. It never left."""
    M = C @ T(0, .05 * np.sin(h * 1.1), 1.15) @ Ry(turn) @ Rx(up) @ Rz(.03 * np.sin(h * .8)); o.light(pt(C, 2.1, 1.9, 2.6), .35, V(9., 6.6, 4.2) * 3.0); o.light(pt(C, -1.9, .3, 1.6), .3, V(2.2, 3.6, 5.2) * 2.4); mech.core(o, M, 1.0, lid, glow * 2.2, h * 2., [0, .26, .30, .22, .30, .26], .45, which=(1, 2, 3, 4, 5), mounts=False)
def build(world):
    if world != "flyland": return {}
    t = np.linspace(0, 1, 26); P = np.stack([.035 * np.sin(t * 3.1), t * .40, .05 * t * t], 1); st = tube(P, .0075 * (1 - .35 * t), 10)
    def lf(u, v): w = .036 * np.sin(np.pi * np.clip(v, 0, 1) ** .75) ** .9 + 1e-4; x = (u - .5) * 2; return np.stack([x * w, .10 * np.sin(v * 1.9) + .012 * x * x, .17 * v], -1)
    tt = np.linspace(0, 1, 40); prof = [(mix(.52, 1.0, q), .05 * np.sin(np.pi * q) - .02 * q) for q in tt]
    def leaf(u, v): w = 1.34 * (1 - v) + .04; return np.stack([(u - .5) * 2 * w * 1.12, -4.02 * v, .16 * (1 - ((u - .5) * 2) ** 2) + .5 * v], -1)
    return dict(h_leaf=(sheet(leaf, 12, 16, .05), GUN), h_iris=(lathe(prof, 160, 0.), IRIS), h_rim=(join(tube(np.array([(.52 * np.cos(q), .52 * np.sin(q), .012) for q in np.linspace(0, TAU, 90)]), np.full(90, .016), 8), tube(np.array([(1.0 * np.cos(q), 1.0 * np.sin(q), .01) for q in np.linspace(0, TAU, 120)]), np.full(120, .03), 8)), GUN), fl_stem=(st, SAIL), fl_leaf=(sheet(lf, 14, 26, .0016), SAIL))
def flower(o, h, F, op):
    """Echo of the great flower in the dunes: the same gold leaves round the same dark heart, a hand high."""
    sw = .11 * np.sin(h * 1.9) + .05 * np.sin(h * 3.3 + 1) - .05; G = T(*F) @ Rz(sw) @ Rx(.6 * sw); o.add("fl_stem", G, tint=(.34, .46, .16))
    for y, a, s in ((.03, .6, 1.25), (.05, 3.5, 1.1), (.13, 2.0, .8), (.17, 5.0, .7)): o.add("fl_leaf", G @ T(0, y, 0) @ Ry(a) @ Rx(-.25 - .13 * np.sin(h * 2.6 + a)) @ S(s), tint=(.36, .50, .17))
    H_ = G @ T(.0, .405, .05) @ Ry(np.pi) @ Rx(-.55 + .3 * sw) @ Rx(np.pi / 2 * 0) ; H_ = H_ @ S(.062)
    n = 13
    for j in range(n):
        k = op[1] if j == n - 1 else op[0]; a = (j + 1) * TAU / n; an = mix(1.62, .16 + .16 * (j % 2), k) + .025 * np.sin(h * 2.1 + j); o.add("ti_petal", H_ @ Rz(-a) @ T(0, .42, .05 - .05 * (j % 2)) @ Rx(-an) @ S(.80, 1.25 + .10 * (j % 3), 1.), tint=(1.5, .92, .22), seed=.09 * j)
    o.add("drop", H_ @ T(0, 0, .0) @ S(.52, .52, .20), mat=ORANGE, tint=(.55, .42, .22)); [o.add("drop", H_ @ T(q * .9 * np.cos(i * 2.4), q * .9 * np.sin(i * 2.4), .20 * (1 - (q / .52) ** 2) ** .5) @ S(.045), mat=BRASS, tint=(1.1, .8, .3)) for i in range(34) for q in [.50 * ((i + .5) / 34) ** .5]]
    o.add("cvg", H_ @ T(0, 0, .02) @ Rz(h * .3) @ S(.42)); o.add("ti_glow", H_ @ T(0, 0, .10) @ S(.30), tint=AMBER * 2.2, seed=.4)
# ---- shots ------------------------------------------------------------------------------------------------------------------------------------------------------
@shot("it stands", 0., C1, "flyland")
def g1(o, t, T_):
    """Low over the wash, looking up: the foot has just come down. Far out behind it the sea has a second line."""
    h = t; r = me(o, h); runoff(o, h, r); stepspray(o, h); birds(o, h, (XB - 50, SEA + 50, GZ - 20), 30, (40, 12, 30), (7, .8, -4), 18); q = float(coastline(XB + 30)); c = path3(t, [(0, (XB + 44, SEA + 3.2, q + 26)), (1.4, (XB + 40, SEA + 3.6, q + 33)), (2.9, (XB + 30, SEA + 5.0, q + 42))]); a = path3(t, [(0, GIANT + V(3, 34, 0)), (1.3, GIANT + V(5, 41, 0)), (2.9, GIANT + V(14, 43, 40))])
    return dict(hide=BR.HIDE, cam=_look(c, a, key(t, (0, 56), (2.9, 50)), r["p"], 0., h, .0016 + .010 * np.exp(-max(h + .12, 0) * 2.2), 5.), water=_oc.fields(260. + h), puffs=puffs(mistwall(h, 150., 24, .1, .5)), **light(h, dark=.25 * _smo(1.2, 2.9, h)), **dyn(h, H0=mix(120., 150., h / C1), curl=.05))
@shot("not this time", C1, C2, "flyland")
def g2(o, t, T_):
    """Level with its face, high above the water, as it comes round to look at the wave."""
    h = C1 + t; r = me(o, h); runoff(o, h, r, 9000); stepspray(o, h); e = r["eye"]; birds(o, h, (XB + 60, e[1] - 16, GZ + 90), 30, (40, 12, 40), (-8, .5, -7), 22); c = V(*r["p"]) + path3(t, [(0, (-46, 18, -78)), (1.2, (-66, 20, -72)), (2.4, (-88, 25, -58))]); a = mix(V(*e), r["p"], .35) + V(0, 3, 0) + V(12, 0, 30.) * key(t, (0, .2), (2.4, 1))
    return dict(hide=BR.HIDE, cam=_look(c, a, key(t, (0, 44), (2.4, 50)), e, .0, h, .002, 2.), water=_oc.fields(260. + h), puffs=puffs(mistwall(h, 165., 30, .2, .7)), **light(h, dark=mix(.25, .5, t / 2.4)), **dyn(h, H0=mix(150., 175., t / 2.4), curl=.2))
@shot("wide open", C2, C3, "flyland")
def g3(o, t, T_):
    """Far back on the beach with a long lens: the wings go up in front of the wall of water, one feather after another."""
    h = C2 + t; r = me(o, h); lamp(o, (-70, 118, -120), 9, 2.4, (1., .74, .46)); lamp(o, (85, 60, -130), 12, 1.1, (.55, .78, 1.)); lamp(o, (30, 150, 70), 8, 3.4, (1., .72, .40), (0, 65, -10)); runoff(o, h, r, 5000); stepspray(o, h); spindrift(o, h, 195.); birds(o, h, (XB - 70, SEA + 26, GZ - 60), 46, (70, 10, 30), (9, 1.6, -14), 31, 1.3); c = path3(t, [(0, shore_(XB - 14, 96, 1.7)), (1.4, shore_(XB - 10, 100, 1.5)), (2.8, shore_(XB - 4, 104, 1.8))]); a = GIANT + path3(t, [(0, (0, 42, 0)), (1.4, (1, 54, 0)), (2.8, (1, 70, 0))])
    return dict(hide=BR.HIDE, cam=_look(c, a, key(t, (0, 31), (2.8, 40)), r["p"], 0., h, .0018, 3.), water=_oc.fields(260. + h), puffs=puffs(mistwall(h, 190., 36)), **light(h, dark=mix(.40, .45, t / 2.8)), **dyn(h, H0=mix(175., 205., t / 2.8), curl=mix(.2, .6, t / 2.8)))
def slamspray(o, h):
    for n, seed, v0, v1, u0, u1, sz, tn in ((15000, 1, 30, 150, 3, 26, .38, (1.05, 1.12, 1.2)), (11000, 2, 10, 60, 12, 58, .38, (1.05, 1.12, 1.2)), (6000, 3, 60, 210, 1, 12, .30, (1.05, 1.12, 1.2)), (5000, 4, 25, 120, 3, 40, .30, (.62, .44, .26))):
        r = np.random.default_rng(500 + seed); an = r.uniform(0, TAU, n); j = 1 + .4 * np.sin(an * 9 + seed) * np.sin(an * 4 + 1); b = SLAM - .06 + r.random(n) * .45; vo = r.uniform(v0, v1, n) * j; SY.flecks(o, "drop", b, h - b, np.stack([GIANT[0] + np.cos(an) * 9, 0 * an + SEA + 1.5, GIANT[2] + np.sin(an) * 9], 1), np.stack([np.cos(an) * vo, r.uniform(u0, u1, n), np.sin(an) * vo], 1), 13., sz, 4.2, r, drag=.45, stretch=.03, tint=tn)
    # the standing wall of the ring, torn off its crest all the way round
    n = 20000; r = np.random.default_rng(577); an = r.uniform(0, TAU, n); b = SLAM + .02 + r.random(n) * 1.5; s = b - SLAM; R = 6 + 150 * s ** .85; cl = np.clip(.5 + .7 * np.sin(an * 13 + 2) * np.sin(an * 5) + .3 * np.sin(an * 31), .1, 1.2); vo = 118 * r.uniform(.55, 1.12, n) * np.exp(-.5 * s); SY.flecks(o, "drop", b, h - b, np.stack([GIANT[0] + np.cos(an) * R, 0 * an + SEA + 3, GIANT[2] + np.sin(an) * R], 1), np.stack([np.cos(an) * vo, r.uniform(6, 40, n) * cl * np.exp(-.6 * s), np.sin(an) * vo], 1), 15., .36, 1.8, r, drag=.8, stretch=.03, tint=(1.05, 1.12, 1.2))
def atlens(o, h, c):
    """What the blow throws past the glass: water first, then sand."""
    for n, sd, t0, sz, col in ((1500, 1, .36, .050, (1.05, 1.12, 1.2)), (1100, 2, .46, .034, (.60, .42, .25))):
        r = np.random.default_rng(800 + sd); d = nrm(V(c[0], 0, c[2]) - V(GIANT[0], 0, GIANT[2])); b = SLAM + t0 + r.random(n) ** 1.7 * .55; sp = r.uniform(34, 78, n); p = c - d * 26 + r.normal(size=(n, 3)) * V(8, 3.4, 8) + V(0, -1.2, 0); SY.flecks(o, "drop", b, h - b, p, d * sp[:, None] + r.normal(size=(n, 3)) * V(5, 3, 5) + V(0, 3.5, 0), 7., sz, 1.5, r, drag=.25, stretch=.05, tint=col)
def slammist(h, n=18):
    a = h - SLAM; L = []
    if a > 0:
        for m in range(n): an = m * TAU / n + .1; R = 8 + 150 * (1 - np.exp(-.95 * a)); L.append((GIANT + V(np.cos(an) * R, 7 + 8 * a, np.sin(an) * R), 9 + 22 * (1 - np.exp(-1.1 * a)), (.93, .95, .96), .105 * min(a * 8, 1) * np.exp(-.8 * a), 1.3))
    return L
@shot("thrust again", C3, C4, "flyland")
def g4(o, t, T_):
    """At its feet, a hand over the water. It draws its wings back, takes fire, and gives everything at once."""
    h = C3 + t; r = me(o, h); L = fire(o, h, r); c = GIANT + path3(t, [(0, (-60, 0, 46)), (.6, (-63, 0, 43)), (1.05, (-68, 0, 44)), (1.7, (-78, 0, 40))]); c[1] = SEA + 7.5 + 7.5 * _smo(.62, 1.15, t); q = Fine(o, c); slamspray(q, h); atlens(Fine(o, c, .0045), h, c); a = GIANT + path3(t, [(0, (0, 44, -6)), (.62, (0, 47, -4)), (1.05, (0, 47, 8)), (1.7, (0, 46, 16))])
    lamp(o, (-40, 110, 120), 9, 4.2, (1., .74, .44)); lamp(o, (-120, 30, 40), 14, 1.5, (.42, .68, 1.)); lamp(o, (40, 120, -90), 9, 5., (1., .66, .32), (0, 60, 0)); sh = .0016 + (.004 * _smo(0, .6, t) if h < SLAM else 0) + .030 * np.exp(-max(h - SLAM - .02, 0) * 2.6) * (h > SLAM)
    return dict(hide=BR.HIDE, cam=_look(c, a, key(t, (0, 60), (.6, 55), (1.0, 66), (1.7, 70)), r["p"], 0., h, sh, 9.), water=_oc.fields(260. + h), puffs=puffs(clear((L + slammist(h) + mistwall(h, 205., 36))[:64], c)), **light(h, dark=.35 * (1 - _smo(SLAM, C4, h)), gold=.30 * _smo(SLAM, C4, h)), **dyn(h, H0=210., curl=.75))
@shot("the sea divides", C4, C5, "flyland")
def g5(o, t, T_):
    """In the shallows right behind it: the wall opens, stands up on both sides, and thunders past, and past us."""
    h = C4 + t; r = me(o, h); L = fire(o, h, r); H_ = mix(210., 190., t / 3.1); c = GIANT + path3(t, [(0, (30, 0, -92)), (1.3, (24, 0, -102)), (3.1, (10, 0, -116))]); c[1] = max(SEA + 8.5 + 3.5 * t / 3.1, float(Hfar(c[0], c[2])[()]) + 3); q = Fine(o, c, rag=4.6); slamspray(q, h); cutspray(q, h, H_); spindrift(q, h, H_, 8000); a = GIANT + path3(t, [(0, (-2, 52, 0)), (1.5, (0, 58, 10)), (3.1, (0, 60, 20))])
    lamp(o, (-60, 90, -130), 10, 2.3, (1., .74, .46)); lamp(o, (80, 40, -120), 14, .9, (.5, .75, 1.)); lamp(o, (0, 130, 80), 8, 4., (1., .72, .38), (0, 65, 0)); lamp(o, (-34, 74, -70), 9, 1.6, (1., .80, .55))
    return dict(hide=BR.HIDE, cam=_look(c, a, key(t, (0, 60), (1.4, 66), (3.1, 72)), r["p"], 0., h, .0035 + .02 * np.exp(-max(h - SLAM, 0) * 1.6), 6.), water=_oc.fields(260. + h), puffs=puffs(clear((L + slammist(h, 14) + mistwall(h, 205., 40))[:64], c)), **light(h, dark=.15 * (1 - _smo(.2, 1.4, t)), gold=mix(.30, .70, _smo(.4, 3.0, t))), **dyn(h, H0=H_, curl=mix(.75, .55, t / 3.1)))
def side(w): w["sky"]["sunDir"] = lst(nrm(V(-.86, .40, .32))); return w      # raking light: gold on the petals, the eye itself stays deep
@shot("light on its face", C5, C6, "flyland")
def g6(o, t, T_):
    """The clouds part. It lifts its face into it."""
    h = C5 + t; r = me(o, h, glow=.30, look=(at(LKY, h), mix(.05, -.12, float(ease(np.clip(t / 1.2, 0, 1)))))); runoff(o, h, r, 5000, 9, 5.); e, d = r["eye"], r["eyedir"]; s = nrm(np.cross((0, 1, 0), d)); c = e + d * mix(74, 58, t / 1.4) + s * mix(34, 19, t / 1.4) + V(0, -13, 0); birds(o, h, e + V(0, 18, -40), 26, (50, 14, 20), (7, 1, 2), 52)
    return dict(hide=BR.HIDE, cam=_look(c, e + V(0, 1, 0), 44, e, .0, h, .0016, 1.5), water=_oc.fields(260. + h), puffs=puffs(NOP), **side(light(h, gold=mix(.70, 1., t / 1.4))), **dyn(h, w=False))
BS = [(1.72, .62)]
@shot("still in there", C6, C7, "flyland")
def g7(o, t, T_):
    """Through the lens. Behind the eye of the giant sits the one who woke up on the sand, and it blinks."""
    h = C6 + t; tn = ch_s(t); r = me(o, h, iris=1.1, glow=mix(.30, .07, _smo(.1, 1.2, t)), lid=(.04, .02), inner=lambda o, C: small(o, C, h, lids(t, BS), tn, 0.)); e, d = r["eye"], r["eyedir"]; D = float(np.exp(key(t, (0, np.log(52.)), (1.3, np.log(4.2)), (2.7, np.log(1.9))))); s = nrm(np.cross((0, 1, 0), d)); k = _smo(.7, 2.6, t); c = e + d * D + (s * .05 + V(0, .03, 0)) * D * (1 - k) + (s * .8 + V(0, .38, 0)) * k
    w = side(light(h, gold=1.)); w['sky']['sunCol'] = lst(V(*w['sky']['sunCol']) * mix(1., .16, _smo(.5, 1.5, t)))      # inside, the sun stays behind us
    return dict(hide=BR.HIDE, cam=_look(c, e - d * 3, key(t, (0, 42), (2.7, 35)), e - d * 3 * _smo(.6, 1.4, t), .0, h, .0012, 1.5), water=_oc.fields(260. + h), puffs=puffs(NOP), **w, **dyn(h, w=False))
def ch_s(t): return .16 * np.sin(t * 1.3 + .4) * np.exp(-.2 * t)
@shot("evolution, never ending", C7, C8, "flyland")
def g8(o, t, T_):
    """Evening. The giant, the moon, and something small that was not there before."""
    h = C7 + t; q = np.pi + .13; f = [V(GIANT[0] + v[0], 0, GIANT[2] + v[2]) for v in (Ry(q)[:3, :3] @ V(a, 0, b) for a, b in STANCE)]; f = [V(v[0], float(Hfar(v[0], v[2])[()]) + .25, v[2]) for v in f]; br = np.sin(h * 1.55 + .4)
    TLT_ = 1.0; r = me(o, h, yaw=q + .012 * np.sin(h * .6), feet=f, wings=.80 + .035 * br, sweep=.05 - .06 * br, flap=.50 + .085 * br, tilt=TLT_, pitch=.02, look=(-.10 + .06 * np.sin(h * .7), -.20 + .04 * np.sin(h * .9)), lid=lids(t, [(1.25, .9)]), jets=0., iris=.9); birds(o, h, (XB - 90, SEA + 62, GZ + 60), 22, (50, 14, 30), (6, .5, 2), 61, 1.2); lamp(o, (-70, 40, -120), 9, 1.3, (1., .70, .40), (0, 60, -20))
    F = shore_(XB + 30, 15, -.01); c = path3(t, [(0, F + V(.70, .27, -1.42)), (1.5, F + V(.62, .29, -1.24)), (3., F + V(.54, .32, -1.06))]); c[1] = max(c[1], float(Hfar(c[0], c[2])[()]) + .16); a = V(XB + 12, SEA + 32, GZ); flower(o, h, F, (1., float(ease(np.clip((t - .45) / 2.35, 0, 1))))); w = light(h, gold=.35)
    w["sky"].update(sunDir=lst(nrm(V(-.80, .24, -.50))), sunCol=[12., 7.6, 4.0], moonDir=lst(nrm(V(-.02, .27, 1.))), moonR=.42, moonLight=[-.65, .30, -.60], moonGain=.95, moonGlow=[.9, .62, .40], moonFall=.05, zenith=[.030, .150, .40], horizon=[.90, .55, .28], cloudCover=.30)
    return dict(hide=BR.HIDE, cam=_look(c, a, 58, F + V(0, .4, 0), .0022, h, .0007, 1.), water=_oc.fields(260. + h), puffs=puffs(NOP), **w, **dyn(h, w=False))
