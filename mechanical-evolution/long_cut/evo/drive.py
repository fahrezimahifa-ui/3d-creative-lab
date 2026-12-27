"""It drives. Out of the hollow, over a crest in front of the golden flower, up the last dune: and there is the sea, terribly far away."""
import os
from .direct import *
from . import act1 as A, act2 as A2, storm as S_, mech, worlds, rover as R
from .rover import ch, at, blink, roam, HIP, PLATE, LINK, CAR, RC, RO, C0, N, LK, _k
from .worlds import hB, dune_forms, _track, _ss, _ridge, noise, P3, fbm, Ocean
from .mesh import *
from .parts import *
from scipy.interpolate import RegularGridInterpolator, CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
V = A.V; ONE = S_.ONE; C4 = A2.C4
_d = np.load(os.path.join(os.path.dirname(__file__), "drive.npz")); _hf = RegularGridInterpolator((_d["x"].astype(float), _d["z"].astype(float)), _d["y"].astype(float), bounds_error=False, fill_value=None); _hc = RegularGridInterpolator((_d["cx"].astype(float), _d["cz"].astype(float)), _d["cy"].astype(float), bounds_error=False, fill_value=None)

# ---- the far country: from the last crest down to the water ------------------------------------------------------------------------
Z0, ZS, SEA = 246., 2650., -75.
def _far_h(x, z):
    w = z + 20 * noise(P3(x / 95, z / 170, 5.)) + 5 * noise(P3(x / 33, z / 60, 8.)) + .22 * (np.sqrt(x * x + 260) - 16.1); u = (w / 64.) % 1.; up = np.clip(u / .74, 0, 1); a = np.where(u < .74, up ** 1.55, np.clip(1 - (u - .74) / .26, 0, 1) ** 1.12) - .05 * np.exp(-((u - .74) / .035) ** 2); amp = 10.5 * (.75 + .55 * noise(P3(x / 120, z / 150, 1.))); h = a * amp + 3.5 * fbm(P3(x / 170, z / 170, 2.), 2)
    f = _ss(255, 420, z); b1 = z * .94 + x * .34 + 40 * noise(P3(x / 150, z / 240, 11.)) + 9 * noise(P3(x / 47, z / 80, 12.)); b2 = z * .55 - x * .84 + 30 * noise(P3(x / 170, z / 140, 14.)); q1 = _ridge(b1, 128., 30.) * (.45 + .85 * _ss(-.3, .35, noise(P3(x / 210, z / 170, 15.)))); q2 = _ridge(b2, 190., 34.) * .8 * _ss(-.15, .3, noise(P3(x / 170, z / 210, 16.))); tall = np.maximum(q1, q2) + .18 * np.minimum(q1, q2)
    base = -40 * _ss(250, 760, z) - 27 * np.clip((z - 600) / (ZS - 600), 0, 1); k = np.interp(z, [250, 420, 900, 1700, 2350, ZS], [0, .9, 1., .85, .50, .0]); near = np.where(z < 325, 1., 0.); D = np.zeros_like(h)
    if near.any(): m = near > 0; D[m] = dune_forms(x[m], z[m], _TR)[0]
    big = 5 * noise(P3(x / 420, z / 380, 71.)); coast = ZS + 90 * noise(P3(x / 330, 0 * z, 72.)) + 26 * noise(P3(x / 90, 0 * z, 73.)); land = h * mix(1., np.clip(k, .25, 1), f) * mix(1, .55, _ss(1500, 2400, z)) + D + 24 * tall * f * k + base + big * f; dd = np.maximum(z - 230, 1.); L = 9.5 - .0375 * dd + .16 * np.maximum(np.abs(x) - .42 * dd, 0) - 11; ex = np.maximum(land - L, 0); land = mix(land, np.minimum(land, L) + 11 * (1 - np.exp(-ex / 11)), _ss(258, 330, z)); s = _ss(coast - 330, coast - 60, z); beach = SEA + (coast - z) * .032; return land * (1 - s) + np.minimum(beach, land + 1e3) * s, coast
_TR = None
def country():
    """Baked once: the dunes between here and the water, the beach, and a sea to the horizon."""
    global _TR
    import hashlib, inspect; p = os.path.join("work", "cache", "coast-" + hashlib.md5((inspect.getsource(_far_h) + inspect.getsource(country)).encode()).hexdigest()[:10] + ".npz")
    if os.path.exists(p): q = np.load(p); return {k: q[k] for k in q.files}
    _TR = _track(); q = np.linspace(-1, 1, 1100); X = (.24 * q + .76 * np.sign(q) * np.abs(q) ** 3.0) * 2900; Z = np.concatenate([np.arange(Z0, 700, .85), np.arange(700, 2350, 1.15), np.arange(2350, ZS + 200, 1.6)]); XX, ZZ = np.meshgrid(X, Z, indexing="ij"); Y, co = _far_h(XX, ZZ); Y = Y - .35 * _ss(254, 249, ZZ); wet = _ss(34, 4, co - ZZ); v, i = bake_grid(XX, Y, ZZ, 0 * XX, 0 * XX)
    x = np.sign(q[::3]) * (.10 * np.abs(q[::3]) + .90 * np.abs(q[::3]) ** 4) * 30000; z = np.concatenate([np.arange(ZS - 170, ZS + 330, 2.), ZS + 330 + 32000 * np.linspace(0, 1, 120)[1:] ** 2.6]); x = np.unique(np.concatenate([x, np.arange(-420, 420, 4.)])); XS, ZW = np.meshgrid(x, z, indexing="ij"); cs = ZS + 90 * noise(P3(XS / 330, 0 * ZW, 72.)) + 26 * noise(P3(XS / 90, 0 * ZW, 73.)); d = ZW - cs; f = 0 * d; y = 0 * d
    for n, (c, a_, w_) in enumerate(((4., 1., 7.), (34., .9, 6.), (72., .75, 7.), (118., .5, 8.))): q_ = d - c - 11 * noise(P3(XS / 60., 0 * ZW + n, 74.)) - 4 * noise(P3(XS / 17., 0 * ZW + n, 75.)); br = _ss(-.35, .15, noise(P3(XS / 75., 0 * ZW + 3 * n, 76.)) + .25 * (n == 0)); f = np.maximum(f, a_ * br * np.where(q_ < 0, np.exp(-(q_ / 2.2) ** 2), np.exp(-q_ / w_))); y += (0 if n == 0 else 1.) * br * 1.3 * np.exp(-((q_ - 1) / 4.) ** 2)
    v2, i2 = bake_grid(XS, SEA + y, ZW, np.clip(y * .4, 0, 1), f); g = dict(v=v, i=np.asarray(i).ravel().astype("u4"), sv=v2, si=np.asarray(i2).ravel().astype("u4"), X=X, Z=Z, Y=Y.astype("f4")); os.makedirs(os.path.dirname(p), exist_ok=True); np.savez(p + ".tmp.npz", **g); os.replace(p + ".tmp.npz", p); return g
_G = {}
def Hfar(x, z):
    if not _G: q = country(); _G["f"] = RegularGridInterpolator((q["X"].astype(float), q["Z"].astype(float)), q["Y"].astype(float), bounds_error=False, fill_value=None)
    q = np.stack(np.broadcast_arrays(np.asarray(x, float), z), -1); return _G["f"](q).reshape(q.shape[:-1])
def HH(x, z):
    """The ground as it is really drawn."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); q = np.stack([x, z], -1); inn = (x > -24) & (x < 28.5) & (z > 9.5) & (z < 251); return np.where(inn, _hf(q).reshape(x.shape), _hc(q).reshape(x.shape))[()]
def coast_bank(lib, ms, static, dyn):
    """The desert as cached, cut behind the last crest, with the far country joined on."""
    for k in ("w_dune", "w_m28"):
        j = lib[k][0]; v, i = ms[j]; t = i.reshape(-1, 3); ms[j] = (v, t[~(v["p"][:, 2][t] > 250.5).all(1)].ravel())
    q = country(); static = [s for s in static if s != "w_m13"]
    for n, v, i, m in (("w_far", q["v"], q["i"], DUNE), ("w_sea", q["sv"], q["si"], OCEAN)): lib[n] = (len(ms), m); static.append(n); ms.append((v, i))
    return lib, ms, static, dyn

# ---- the road, and what the ground does to four wheels ------------------------------------------------------------------------------
_rd = CubicSpline(*np.array([(73.9, 3.28), (74.9, 3.4), (80, 3.8), (90, 2.6), (103, -1.6), (118, -5.0), (135, -6.0), (155, -4.4), (175, -1.2), (195, 1.9), (212, 2.0), (226, .8), (236, 0.), (246, -.6)]).T)
ZEND = 234.6; _z = np.arange(74., 245., .01); _s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_z), np.diff(_rd(_z))))]); LEN = float(np.interp(ZEND, _z, _s) - np.interp(R.ZB, _z, _s))
DT = 1 / 600.
def _sim():
    kv = [(0, 0), (.25, .6), (.7, 6.), (1.3, 11.5), (2.2, 16.), (3.2, 20.), (4.2, 21.), (5.4, 16.), (6.3, 13.), (7., 14.5), (8.2, 19.)]; f = PchipInterpolator(*np.array(kv).T); t = np.arange(0, 16., DT); v = f(np.clip(t, 0, 8.2)); s = np.cumsum(v) * DT; STOP = 17.; a = 0.
    vv = v[0]; S = np.empty(len(t)); q = 0.
    for i in range(len(t)):
        left = LEN - q; vm = np.sqrt(max(0, 2 * 12.5 * left)); vv = min(v[i], vm) if left > .35 else max(vv - 9 * DT * (.3 + vv), 0) ; q += vv * DT; S[i] = q
    S = gaussian_filter1d(S, 40, mode="nearest"); z = np.interp(S + np.interp(R.ZB, _z, _s), _s, _z); x = _rd(z); yaw = np.arctan(_rd(z, 1)); yaw = gaussian_filter1d(yaw, 30, mode="nearest"); vs = np.gradient(S, DT); cy, sy = np.cos(yaw), np.sin(yaw); W = []
    for sx, sz in HIP:
        wx, wz = x + sx * CAR[0] * cy + sz * CAR[1] * sy, z - sx * CAR[0] * sy + sz * CAR[1] * cy; h = np.full(len(t), -99.)
        for a in np.linspace(-1.15, 1.15, 13): h = np.maximum(h, HH(wx + a * sy, wz + a * cy) + np.sqrt(RO * RO - a * a))
        W.append(gaussian_filter1d(h, 5, mode="nearest") - .09)      # where the hub would ride if it never left the sand
    W = np.array(W); g = 15.; hx = np.array([h[0] for h in HIP]) * CAR[0]; hz = np.array([h[1] for h in HIP]) * CAR[1]; y = W[:, 0].mean() + .845; p = r = 0.; vy = vp = vr = 0.; hub = W[:, 0].copy(); vh = np.zeros(4); out = np.empty((len(t), 7)); air_ = np.empty((len(t), 4)); acc = gaussian_filter1d(np.gradient(vs, DT), 30); lat = gaussian_filter1d(vs * np.gradient(yaw, DT), 40); vW = np.gradient(W, DT, axis=1)
    for i in range(len(t)):
        c = y - .845 + hx * r - hz * p; vc = vy + hx * vr - hz * vp; vh = vh - g * 1.1 * DT; hub = hub + vh * DT; lo, hi = c - .42, c + .50; k = hub < lo; hub = np.where(k, lo, hub); vh = np.where(k, vc, vh); on = hub <= W[:, i] + 2e-3; hub = np.where(on, W[:, i], hub); vh = np.where(on, vW[:, i], vh); e = c - hub
        F = np.where(on, np.maximum(0, g - 62 * e - 6.2 * (vc - vh) + 420 * np.maximum(-e - .34, 0) - 9 * np.where(e < -.34, np.minimum(vc - vh, 0), 0)), 0.); gr = on.mean()
        vy += (F.mean() - g) * DT; pf = np.clip(-(W[:, i] * hz).sum() / (hz @ hz), -.40, .17) - .0062 * acc[i]; rf = (W[:, i] * hx).sum() / (hx @ hx) + .0045 * lat[i]; g2 = gr ** 1.5; vp += (72 * np.clip(pf - p, -.5, .5) * g2 - (8.6 * g2 + 1.1) * vp) * DT; vr += (72 * np.clip(rf - r, -.5, .5) * g2 - (8.6 * g2 + 1.1) * vr) * DT; y += vy * DT; p += vp * DT; r += vr * DT; out[i] = (x[i], y, z[i], yaw[i], p, r, vs[i]); air_[i] = hub
    return t, out, air_, W.T
_t, _B, _hub, _gr = _sim(); _roll = np.cumsum(_B[:, 6]) * DT / (RO - .09)
_sl = np.interp(_t, [0, .3, .8, 1.3], [17., 15., 5., 0.]); _roll = _roll + np.cumsum(np.maximum(_sl - _B[:, 6] / RO, 0)) * DT; _steer = np.clip(np.arctan(2 * CAR[1] * gaussian_filter1d(np.gradient(_B[:, 3], DT), 60) / np.maximum(_B[:, 6], 3.)) * 2.2, -.34, .34)
def st(a, t): i = np.clip(t / DT, 0, len(_t) - 1.001); j = int(i); return a[j] + (a[j + 1] - a[j]) * (i - j)
def tz(z): return float(np.interp(z, _B[:, 2], _t))
def body_at(t): q = st(_B, t); return T(q[0], q[1], q[2]) @ Ry(q[3]) @ Rx(q[4]) @ Rz(q[5]), q


def drive_leg(o, B, i, hub, Rw, roll, plate_=0.):
    """One finished wheel with its axle arm, spring and mudguard."""
    sx, sz = HIP[i]; c = -sx * sz; N_ = c * -sx * Rw[:, 0]; x = Rw[:, 1]; G = np.eye(4); G[:3, 0], G[:3, 1], G[:3, 2], G[:3, 3] = x, np.cross(N_, x), N_, hub; p2, a2 = R.chain2(i, 16.); Q0 = G @ Rz(roll * c * -sx) @ T(*-C0)
    for j in range(N):
        X = Q0 @ T(p2[j, 0], p2[j, 1], 0) @ Rz(a2[j]) @ LINK; o.add("wlink", X, seed=.1 * (j % 7)); o.add("wcore", X); o.add("wknuck", X @ Rx(a2[j] * 2)); [(o.add("wpad", X @ S(sd, 1, 1)), o.add("wclaw", X @ S(sd, 1, 1))) for sd in (-1, 1)]
    D = Q0 @ T(*C0); O_ = D @ Ry(0. if c < 0 else np.pi); inner = -O_[:3, 2]; o.add("whub", O_); L = RC - .30
    for m in range(8): F = D @ Rz(m * TAU / 8 - np.pi / 2) @ Ry(np.pi / 2); o.add("pist", F @ T(0, 0, .18) @ S(.052, .052, L * .56)); o.add("prod", F @ T(0, 0, .18) @ S(.030, .030, L)); o.add("pend", F @ T(0, 0, .18 + L) @ S(.050))
    for m in range(6): o.add("wleaf", O_ @ T(0, 0, .175) @ Rz(m * TAU / 6 + .2) @ T(0, .085, 0) @ Rx(-np.pi / 2 + .10), seed=.13 * m)
    o.add("wnut", O_ @ T(0, 0, .165)); H = A.hip(B, i); J = hub + inner * .36; up = nrm(V(0, 1, 0) + .4 * sx * B[:3, 0]); F, _, _ = mech.limb(o, H, J, up, .205, 5, .62, .90); o.add("coxa", F @ S(1.5)); o.add("yoke", F @ S(1.45)); Oj = np.eye(4); Oj[:3, :3] = Rw; Oj[:3, 3] = J; o.add("joint", Oj @ Rx(np.pi / 2) @ S(1.25))
    a = pt(B, sx * .66, .34, sz * .46 - .06); b = J - F[:3, 2] * .30 + F[:3, 1] * .24; piston(o, a, b, .070, up=(0, 0, 1)); L = np.linalg.norm(b - a); o.add("coil", look(a, b - a, (0, 0, 1)) @ T(0, 0, L * .16) @ S(2., 2., L * .70))
    p = next(p for p, m in PLATE.items() if m == i); Fe = np.eye(4); Fe[:3, :3] = Rw @ (np.eye(3) if sz > 0 else Ry(np.pi)[:3, :3]) @ Rx(.22 + plate_)[:3, :3]; cen = hub + Rw[:, 1] * .80 - inner * .05; Fe[:3, 3] = cen - Fe[:3, :3] @ V(0, -np.sin(2.62), -np.cos(2.62)); mech.plate(o, Fe, p); sg = 1. if Fe[:3, 0] @ inner > 0 else -1.; b0 = hub + inner * .44; r_ = .034
    for zz in (.25, .95): t_ = pt(Fe, sg * .36, -np.sin(2.62) + .90 * np.cos((zz - .6) * .9), -np.cos(2.62) + zz - .6); v = t_ - b0; L = np.linalg.norm(v); F_ = look(b0, v, inner); o.add("prod", F_ @ S(r_, r_, L)); o.add("pist", F_ @ S(r_ * 1.5, r_ * 1.5, L * .5)); o.add("pend", F_ @ T(0, 0, L) @ S(r_ * 2))
    return hub, inner


def car(o, t, iris=1., lid=(.04, .03), look2=(0, 0), brow=.16, wig=(0., 0.), up=.7, bend=(.8, .25), turn=0., nod=0.):
    """The whole machine at a moment of the drive."""
    B, q = body_at(t); B = B @ Ry(turn) @ Rx(nod); W = []; hy = st(_hub, t); ro = st(_roll, t); se = st(_steer, t)
    for i, (sx, sz) in enumerate(HIP):
        h = V(q[0], 0, q[2]) + (Ry(q[3]) @ np.array([sx * CAR[0], 0, sz * CAR[1], 0]))[:3]; h[1] = hy[i]; tr = np.clip(hy[i] - (q[1] - .845), -.6, .6); Rw = (Ry(q[3] + (se if sz > 0 else -.25 * se)) @ Rz(sx * tr * .16 + q[5] * .5))[:3, :3]; W.append(drive_leg(o, B, i, h, Rw, ro + .7 * i))
    mech.core(o, B, iris, lid, 1., ro * .6, [0, 0, 0, .10, 0, 0], brow, which=(3,), look2=look2); antennae(o, B, L=2.0, up=up, bend=bend, wig=wig); return B, q, W


# ---- light, dust and tracks -----------------------------------------------------------------------------------------------------------
_oc = Ocean((60., 17.), V=8., amp=.55, seed=4)
def day(u, s, sun=None, **g):
    w = S_.air(u, s); w = body(u, w, s) if s > .02 else w
    if sun is not None: w["sky"]["sunDir"] = lst(nrm(sun))
    w["grade"].update(g); return w
def body(u, w, s): return S_.body(u, w, hs=.62, dens=.30 * (s / .66) ** 2, zf=34., v=1.2, xc=6., low=.8, soft=0.)
def rooster(o, t, T0, n=900, seed=3, k=1.):
    """Sand thrown by the driven wheels: every grain has its own moment of birth, so none ever jumps inside an exposure."""
    r = np.random.default_rng(seed); life = r.uniform(.55, 1.05, n); ph = r.random(n) * life; b = np.floor((T0 - ph) / life) * life + ph; a = np.maximum(t - b, 0); wh = r.integers(0, 4, n); i = np.clip(b / DT, 0, len(_t) - 1).astype(int); q = _B[i]; sx = np.where(wh % 2, 1, -1) * CAR[0] + r.normal(size=n) * .13; sz = np.where(wh < 3, -1, 1) * CAR[1] - .55; cy, sy = np.cos(q[:, 3]), np.sin(q[:, 3]); x, z = q[:, 0] + sx * cy + sz * sy, q[:, 2] - sx * sy + sz * cy
    hb = _hub[i, np.where(wh < 3, 2 + wh % 2, wh % 2)]; gr = _gr[i, np.where(wh < 3, 2 + wh % 2, wh % 2)]; on = (hb - gr) < .10; slip = np.interp(b, _t, _sl); sp = np.maximum(q[:, 6], slip * .55); vb = -sp * r.uniform(.05, .42, n) + q[:, 6] * .25; vu = np.sqrt(sp) * r.uniform(.35, 1.25, n); vx = r.normal(size=n) * .75; P = np.stack([x + (vb * sy + vx * cy) * a, gr - RO + .16 + vu * a - 6.5 * a * a, z + (vb * cy - vx * sy) * a], 1); s = .030 * (r.random(n) ** 2.4 * 1.7 + .25) * (on & (b > 0) & (sp > 1.2) & (r.random(n) < k)) + 1e-5
    M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; w = r.normal(size=(n, 3)); w /= np.linalg.norm(w, axis=1, keepdims=True); M[:, :3, :3] = Rot.from_rotvec(w * (a * r.uniform(2, 11, n))[:, None]).as_matrix() * s[:, None, None]; M[:, :3, 3] = P; o.many("peb", M, tint=(1., .72, .48))
def plume(t, k=1., col=(1.12, .80, .50), n=9, dt=.11):
    """Dust that hangs behind it, born wherever a wheel really touched."""
    P = []; j0 = int(np.floor(t / dt))
    for j in range(j0, j0 - n, -1):
        b = j * dt; a = t - b
        if b < .1 or a > n * dt: continue
        q = st(_B, b); hb, gr = st(_hub, b), st(_gr, b)
        for w, sx in ((2, HIP[2][0]), (3, HIP[3][0])):
            if hb[w] - gr[w] > .15: continue
            p = V(q[0], 0, q[2]) + (Ry(q[3]) @ np.array([sx * CAR[0], 0, -CAR[1] - .7, 0]))[:3]; p[1] = gr[w] - RO + .30 + .9 * a; f = a / (n * dt); P.append((p, .30 + 1.5 * a ** .7, col, .62 * k * min(q[6] / 14 + .25, 1) * min(a * 9, 1) * (1 - f) ** 1.5, 1.1))
    return P
def landing(o, t, tl, seed=1):
    for i in range(4):
        q = st(_B, tl[i // 2]); p = V(q[0], 0, q[2]) + (Ry(q[3]) @ np.array([HIP[i][0] * CAR[0], 0, HIP[i][1] * CAR[1], 0]))[:3]; p[1] = st(_gr, tl[i // 2])[i] - RO + .1
        debris(o, "peb", t, tl[i // 2], 340, p, (0, 3.4, 6.), (2.6, 1.3, 2.6, .10), 12, .034, seed * 10 + i, life=1.2, tint=(1., .72, .48))


# ---- what the tyres leave behind: two ribbons laid on the sand, shown up to the front wheels ---------------------------------------------
def _tracks():
    n = np.arange(0, len(_t), 1); q = _B[n]; sd = np.concatenate([[0], np.cumsum(np.hypot(np.diff(q[:, 0]), np.diff(q[:, 2])))]); u = np.arange(0, sd[-1], .062); tm = np.interp(u, sd, _t[n]); j = np.clip(tm / DT, 0, len(_t) - 1).astype(int); off = np.linspace(-.52, .52, 17); VV, II, TT = [], [], []; b = 0
    for sx in (-1, 1):
        k = 0 if HIP[0][0] == sx else 1; cy, sy = np.cos(_B[j, 3]), np.sin(_B[j, 3]); hit = gaussian_filter1d(((_hub[j, k] - _gr[j, k]) < .06).astype(float), 3); o_ = sx * CAR[0] + off; X = _B[j, 0][:, None] + o_ * cy[:, None] + CAR[1] * sy[:, None]; Z = _B[j, 2][:, None] - o_ * sy[:, None] + CAR[1] * cy[:, None]
        a = np.abs(off); wb = noise(P3(X * 1.7, Z * 1.7, 81.)); cut = np.exp(-(a / .30) ** 6); chev = np.clip(np.sin((u[:, None] - .55 * a) * TAU / .235) * 2.2, -1, 1) * cut; prof = .020 + .016 * chev + (.075 + .035 * wb) * np.exp(-((a - .37) / .075) ** 2) - .16 * _ss(.42, .52, a); Y = HH(X, Z) + prof * hit[:, None] - .14 * (1 - hit[:, None])
        v, i = bake_grid(X, Y, Z, .30 * chev - .25 * cut, 0 * X + 2.); VV.append(v); II.append(np.asarray(i).ravel() + b); b += len(v); TT.append(np.repeat(tm, len(off)))
    return np.concatenate(VV), np.concatenate(II).astype("u4"), np.concatenate(TT)
TRK = _tracks(); HID = TRK[0].copy(); HID["p"][:, 1] = -300.
def tracks(t): v = TRK[0].copy(); v["p"][TRK[2] > t, 1] = -300.; return v
def lite(): return worlds.LITE[0]

# ---- how it feels about all this: springs, on the same clock as the drive -------------------------------------------------------------------
eX = ch([(-1, 0), (.2, .25), (.9, -.15), (1.7, .1), (2.6, -.1), (3.0, .75), (3.5, .55), (3.9, 0), (4.5, -.1), (5.5, .35), (5.95, -.40), (6.5, .15), (7., 0), (9.4, -.2), (9.9, .1), (10.6, 0), (12.6, -.55), (13.2, .55), (13.75, .25), (14.2, .0)], 5., .75)
eY = ch([(-1, 0), (.2, -.2), (1.0, .1), (2.9, .35), (3.6, -.1), (4.3, -.35), (4.7, .1), (6.1, .15), (7., 0), (9.6, .15), (10.3, .10), (12.6, .05), (13.7, -.75), (14.35, .80), (15., .7)], 5., .75)
eI = ch([(-1, 1.), (.4, 1.08), (3.3, 1.2), (4.4, .82), (5., 1.06), (9., .92), (10.35, 1.28), (11.4, 1.1), (12.5, .90), (14.35, 1.22)], 3.6, .5) + .012 * roam(3, .9, 2.1)
eU = ch([(-1, .04), (.2, .24), (1.2, .06), (3.3, -.02), (4.35, .34), (4.9, .05), (5.4, .14), (9., .30), (10.2, .02), (12.4, .26), (13.6, .34), (14.3, .0)], 3.6, .6); eD = ch([(-1, .03), (.2, .16), (4.35, .28), (4.9, .04), (5.3, .16), (9., .20), (10.2, .02), (12.4, .16), (14.3, .02)], 3.6, .6)
eB = ch([(-1, .16), (.3, .02), (1.2, .22), (3.4, .52), (4.4, .05), (4.95, .34), (6.2, .24), (9., .10), (10.3, .55), (11.6, .3), (12.5, .06), (13.6, .02), (14.3, .50)], 2.6, .42)
eW = [ch([(a + dt, v * m) for a, v in ((-1, -.2), (.35, .75), (1.4, .55), (2.6, .62), (3.35, -.35), (3.9, -.70), (4.42, .85), (4.9, .45), (5.6, .62), (6.3, .48), (9., .55), (9.8, .15), (10.35, -.75), (11.2, -.35), (12.5, .2), (13.6, .55), (14.3, -.7), (15, -.45))], 2.2 * r, .24) + .05 * roam(7 + int(m * 10), 1.6, 3.1) for dt, m, r in ((0, 1, 1), (.06, .9, 1.13))]
eT = ch([(-1, 0), (.3, .05), (1.2, -.05), (3.0, .16), (3.9, -.02), (5.5, .10), (6., -.10), (7., 0), (9.6, -.06), (10.3, .03), (12.6, -.20), (13.2, .22), (13.8, .06), (14.4, 0)], 1.7, .55) + .010 * roam(8, .7, 1.7)
eN = ch([(-1, 0), (9.2, .0), (10.3, -.10), (11.4, -.04), (12.6, .03), (13.7, .20), (14.35, -.24), (15., -.18)], 1.7, .5) + .010 * roam(9, .6, 1.5)
def _sm(a, b, k=.05): return .5 * (a + b + np.sqrt((a - b) ** 2 + k * k))      # a soft 'not below'
def me(o, t, *bl):
    br = _sm(at(eB, t), .16, .04); lo = -1.5 * (br - .15) + .03; b = blink(t, *bl); return car(o, t, at(eI, t), (float(np.clip(max(at(eU, t), b), 0, 1)), float(np.clip(max(at(eD, t), .9 * b), 0, 1))), (at(eX, t), at(eY, t)), br, (_sm(at(eW[0], t), lo), _sm(at(eW[1], t), lo)), up=.78, turn=at(eT, t), nod=at(eN, t))
_c = np.stack([gaussian_filter1d(_B[:, k], 110 if k != 1 else 80, mode="nearest") for k in range(4)], 1)
def follow(t, side, up, fwd, clear=.7):
    """A camera place that rides along with the machine but does not feel every bump."""
    q = st(_c, t); p = V(q[0], q[1], q[2]) + (Ry(q[3]) @ np.array([side, 0, fwd, 0]))[:3]; p[1] = max(q[1] + up, HH(p[0], p[2]) + clear); return p
NOP = [(V(0, -50, 0), .1, (1, 1, 1), 0.)]
def out(r, t, patch=None):
    if not lite(): r["dyn"] = dict(r.get("dyn", {}), track=tracks(t), **({} if patch is None else dict(patch=patch)))
    return r
def wrecks(o):
    """More of the ones that stopped, all the way down to the water: something for the distance to be measured by."""
    for x, z, r, yw, ln, sp, up, n in ((-92, 560, 52, .5, .10, .2, .20, "g60"), (64, 800, 34, -.6, -.22, .7, .10, "g40"), (-58, 1130, 46, .9, .16, 0, .25, "g60"), (120, 1420, 80, -.35, .08, .4, .16, "g60"), (-150, 1700, 96, .3, -.12, .2, .22, "g60"), (70, 2060, 38, 1.0, .30, .1, .05, "g40"), (-76, 2440, 42, .4, .12, .5, .10, "g60")): o.add(n, T(x, float(Hfar(x, z)[()]) + up * r, z) @ Ry(yw) @ Rx(ln) @ Rz(sp) @ S(r, r, r), mat=RUST, ds=r, tint=(.80, .66, .52))
    for i in range(9): r = 34 * np.sin(np.pi * (i + 1.4) / 11.); x, z = 40 + i * 15, 1010 + i * 7; [o.add("crib", T(x, float(Hfar(x, z)[()]) + r * .42, z) @ Ry(1.25) @ Rx(.07 * np.sin(i * 5)) @ S(q * r, r, r * 1.3), mat=RUST, ds=r, tint=(.95, .82, .66)) for q in (-1, 1)]
def clear_air(u, **g):
    w = S_.air(u, 0.); w["sky"]["sunDir"] = lst(nrm((-.40, .24, .86))); w["frame"].update(fogD=.00016, fogH=60., fogMax=6000., fogCol=[.80, .80, .80], fogAmb=[.30, .38, .50], deep=[.012, .085, .110], foamAmt=.3); w["grade"].update(g); return w


# ---- the shots ----------------------------------------------------------------------------------------------------------------------------
@shot("setting off", 0., 2.45, "dunes")
def d1(o, t, T_):
    """The wheels dig, throw sand in our face, find grip, and it is gone over the rise."""
    B, q, W = me(o, t + .02, (1.5, .9)); u = 40. + t; s = mix(.20, .12, t / 2.45); rooster(o, t, T_, 1500, 3); q0 = st(_c, 0.); k = key(t, (.35, 0), (2.45, 1)); e = path3(t, [(0, (q0[0] - 4.3, 0, q0[2] - 4.6)), (.8, (q0[0] - 3.9, 0, q0[2] - 4.3)), (1.6, (q0[0] - 2.6, 0, q0[2] - 1.6)), (2.45, (q0[0] - 1.0, 0, q0[2] + 5.))]); e[1] = HH(e[0], e[2]) + mix(.75, 1.7, k)
    a = mix(W[2][0] + V(.8, .55, .9), follow(t, 0, .1, 1.), key(t, (.1, 0), (1.3, 1))); R.relics(o); r = dict(cam=cam(e, a, key(t, (0, 44), (2.45, 36)), W[2][0] if t < .5 else B[:3, 3], .014, shake=.006 + .010 * np.exp(-max(t - .3, 0) * 1.5), t=t, f=3.), puffs=puffs(plume(t, 1.1) or NOP), **S_.air(u, s)); R.blow(o, e, u, T_, s * .8, 5, 3000); return out(r, t, R.sand(11.4) if not lite() else None)

@shot("the golden flower", 2.62, 5.0, "dunes")
def d2(o, t, T_):
    """Over the crest with all four wheels in the air, and the great flower behind it."""
    t = t + 2.62; B, q, W = me(o, t, (4.38, .8)); u = 44. + t; rooster(o, t, T_, 1100, 4); landing(o, t, LAND, 5); c = st(_c, t); f = t - 2.62; e = path3(f, [(0, (-14.2, 0, 119.)), (.8, (-15.4, 0, 131.)), (1.6, (-16.2, 0, 145.)), (2.4, (-14.6, 0, 156.5))]); e[1] = path3(f, [(0, (6.0, 0, 0)), (.8, (4.6, 0, 0)), (1.6, (3.2, 0, 0)), (2.4, (5.0, 0, 0))])[0]; e[1] = max(e[1], HH(e[0], e[2]) + 1.)
    a = V(*c[:3]) + V(4.0, 1.5, 1.6); A2.relics(o, True); return out(dict(cam=cam(e, a, key(f, (0, 50), (1.1, 46), (2.4, 48)), B[:3, 3], .008, shake=.004 + .014 * np.exp(-max(t - LAND[0], 0) * 5) * (t > LAND[0]), t=t, f=2.2, roll=mix(-.05, .05, f / 2.4)), puffs=puffs(plume(t) or NOP), **S_.air(u, .10)), t)

@shot("wheels are wonderful", 5.35, 7.35, "dunes")
def d3(o, t, T_):
    """Its face, close, at full speed. It has forgotten the storm."""
    t = t + 5.35; B, q, W = me(o, t, (5.62, .9), (6.75, .8)); u = 47. + t; f = t - 5.35; rooster(o, t, T_, 1100, 5); e = follow(t, *path3(f, [(0, (3.4, .5, 6.4)), (1., (1.6, .75, 6.0)), (2., (-1.0, 1.0, 5.6))]), clear=.9); a = B[:3, 3] * .55 + (V(*st(_c, t)[:3]) + V(0, .15, 0)) * .45; A2.relics(o, True)
    return out(dict(cam=cam(e, a, key(f, (0, 44), (2., 40)), pt(B, 0, 0, .9), .016, shake=.007, t=t, f=4., roll=mix(.05, -.05, f / 2.)), puffs=puffs(plume(t) or NOP), **S_.air(u, .05)), t)

@shot("the last dune", 9.0, 11.7, "coast")
def d4(o, t, T_):
    """Up and over the edge, and it stands on its brakes. Something out there."""
    t = t + 9.0; f = t - 9.; B, q, W = me(o, t, (9.35, .9), (11.2, .9)); u = 50. + t; rooster(o, t, T_, 1300, 6); e = path3(f, [(0, (3.6, 0, 243.6)), (1.0, (3.1, 0, 242.6)), (1.9, (2.0, 0, 241.3)), (2.7, (1.1, 0, 240.2))]); e[1] = path3(f, [(0, (8.9, 0, 0)), (1., (9.2, 0, 0)), (1.9, (10., 0, 0)), (2.7, (10.5, 0, 0))])[0]; e[1] = max(e[1], HH(e[0], e[2]) + .8); c = V(*st(_c, t)[:3]); a = mix(c + V(0, .4, 0), pt(B, 0, .12, .5), key(f, (.9, 0), (2.4, 1))); A2.relics(o, True); 
    for i in (0, 1): debris(o, "peb", t, tz(231.), 420, W[i][0] + V(0, -RO + .15, .8), (0, 1.2, 4.2), (.7, .7, 1.4, .75), 9, .030, 60 + i, life=1.3, tint=(1., .72, .48))
    return out(dict(cam=cam(e, a, key(f, (0, 42), (2.7, 33)), pt(B, 0, 0, .9), .016, shake=.004 + .010 * np.exp(-abs(t - 10.2) * 3), t=t, f=2.4), puffs=puffs(plume(t) or NOP), **S_.air(u, .0)), t)

_dt = np.arange(0, 6.2, .005); _dv = PchipInterpolator([0, .4, .8, 1.2, 1.7, 2.4, 3.6, 4.4, 4.95, 5.4, 6.2], [3.6, 6.5, 19., 90, 330, 660, 800, 520, 160, 60, 40])(_dt); _dz = 225.6 + np.cumsum(_dv) * .005; _dz = 225.6 + (_dz - 225.6) * ((ZS + 6 - 225.6) / (np.interp(5.4, _dt, _dz) - 225.6)) ** np.clip((_dz - 260) / 300, 0, 1)
_zz = np.arange(220., 2900., 2.)
def dx_(z): return np.interp(z, [220, 234, 246, 330], [-3.9, -3.7, -3.0, 0]) + 34 * np.sin((z - 330) / 420.) * _ss(300, 1300, z) * _ss(2700, 1700, z)
_env = None
def dy_(z):
    global _env
    if _env is None:
        h = np.max([np.where(_zz < 250, HH(dx_(_zz) + k, np.minimum(_zz, 250.)), Hfar(dx_(_zz) + k, _zz)) for k in (-9, -4, 0, 4, 9)], 0); from scipy.ndimage import maximum_filter1d; h = np.maximum(h, SEA); _env = gaussian_filter1d(maximum_filter1d(h, 70), 75, mode="nearest") + np.interp(_zz, [220, 300, 700, 2300, 2700], [4, 6., 8., 10., 7.])
    y = np.interp(z, _zz, _env); k = _ss(238, 330, z); return y * k + np.interp(z, [220, 226, 236, 260, 330], [11.6, 11.9, 13.2, 14.6, 15.]) * (1 - k)
def drone(f): z = float(np.interp(f, _dt, _dz)); return V(float(dx_(z)), float(dy_(z)), z)
@shot("how far", 11.7, 17.1, "coast")
def d5(o, t, T_):
    """Over its shoulder: a thread of light on the horizon. Then all the way there, dune after dune after dune."""
    f = t; t = 11.7 + min(f, 2.); B, q, W = me(o, t, (12.3, .8)); u = 53. + f; e = drone(f); g = drone(min(f + .22, 6.1)); v = max((g[2] - drone(max(f - .02, 0))[2]) / .24, 1.); d = nrm(drone(min(f + .45, 6.1)) - drone(max(f - .1, 0)) + V(0, 0, 1e-3)); far = nrm(V(.03, mix(-.045, -.012, _ss(3.6, 5.2, f)), 1.)); k = _ss(1.2, 2.4, f) * _ss(5.1, 4.2, f); a = e + nrm(mix(far, V(d[0], d[1] * .55 - .075, d[2]), k)) * 60; bank = -(drone(min(f + .06, 6.1))[0] - 2 * e[0] + drone(max(f - .06, 0))[0]) / .0036 * .0009; wrecks(o)
    r = dict(cam=cam(e, a, key(f, (0, 40), (1.3, 42), (2.5, 66), (4.2, 64), (5.4, 50)), pt(B, 0, 0, 0) if f < .95 else 120., key(f, (.35, .006), (.9, 0.)), shake=.0009, t=f, f=2.4, roll=float(np.clip(bank, -.19, .19))), water=_oc.fields(u), puffs=puffs(NOP), **clear_air(u)); return out(r, 12.)

@shot("too far", 12.35, 14.95, "coast")
def d6(o, t, T_):
    """It measures the horizon from end to end, looks down at its new wheels, and then up."""
    t = t + 12.35; f = t - 12.35; B, q, W = me(o, t, (13.42, 1.)); u = 60. + t; e = path3(f, [(0, (2.9, 0, 241.2)), (1.3, (1.9, 0, 240.6)), (2.6, (.9, 0, 239.6))]); e[1] = path3(f, [(0, (10.5, 0, 0)), (1.3, (10.3, 0, 0)), (2.6, (9.9, 0, 0))])[0]; e[1] = max(e[1], HH(e[0], e[2]) + .7); a = pt(B, 0, .10, .3) * V(1, .7, 1) + V(0, .3 * st(_c, t)[1] + .05, 0); A2.relics(o, True); return out(dict(cam=cam(e, a, key(f, (0, 36), (2.6, 32)), pt(B, 0, 0, .9), .018, shake=.004, t=t, f=2.), puffs=puffs(NOP), **S_.air(u, .0)), t)


def _land():
    a = (_hub - _gr) < .03; j = int(tz(128.) / DT); return tuple(_t[j + int(np.argmax(a[j:, k].any(1)))] for k in ((0, 1), (2, 3)))
LAND = _land()
