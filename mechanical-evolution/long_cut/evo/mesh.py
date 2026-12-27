"""Procedural modelling kit. Everything returns Mesh(p, t, e, uv, ang); `bake` splits normals into GPU vertices."""
import numpy as np
import manifold3d
from .gpu import VTX

TAU = 2 * np.pi


class Mesh:
    def __init__(s, p, t, e=None, uv=None, ang=38):
        s.p = np.asarray(p, float); s.t = np.asarray(t, int).reshape(-1, 3)
        s.e = np.zeros(len(s.t)) if e is None else np.broadcast_to(np.asarray(e, float), (len(s.t),)).copy()   # per-face bevel flag
        s.uv = np.zeros(len(s.p)) if uv is None else np.broadcast_to(np.asarray(uv, float), (len(s.p),)).copy(); s.ang = ang

    def tf(s, M):
        M = np.asarray(M); q = Mesh(s.p @ M[:3, :3].T + M[:3, 3], s.t if np.linalg.det(M[:3, :3]) > 0 else s.t[:, ::-1], s.e, s.uv, s.ang); return q

    def warp(s, f): return Mesh(f(s.p), s.t, s.e, s.uv, s.ang)


def join(*ms):
    ms = [m for m in ms if m is not None]; o = np.cumsum([0] + [len(m.p) for m in ms])
    return Mesh(np.concatenate([m.p for m in ms]), np.concatenate([m.t + k for m, k in zip(ms, o)]), np.concatenate([m.e for m in ms]), np.concatenate([m.uv for m in ms]), max(m.ang for m in ms))


def bake(m):
    p, t = m.p, m.t; P = p[t]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-14; t, fn, ar, fe = t[ok], fn[ok], ar[ok], m.e[ok]
    # weld by position so hand-built seams still smooth
    key = np.round(p / 1e-5).astype(np.int64); _, wid = np.unique(key, axis=0, return_inverse=True); wid = wid.ravel()
    un = fn / ar[:, None]; c = wid[t].ravel(); f = np.repeat(np.arange(len(t)), 3); order = np.argsort(c, kind="stable"); c2, f2 = c[order], f[order]
    st = np.flatnonzero(np.r_[True, c2[1:] != c2[:-1]]); cnt = np.diff(np.r_[st, len(c2)]); acc = np.zeros((len(c2), 3)); cs = np.cos(np.radians(m.ang))
    mx = cnt.max(); gs = np.repeat(st, cnt); gc = np.repeat(cnt, cnt); loc = np.arange(len(c2)) - gs
    for k in range(min(mx, 64)):
        has = k < gc; j = np.where(has, gs + (loc + k) % gc, 0); w = has & (np.einsum("ij,ij->i", un[f2], un[f2[j]]) > cs); acc += np.where(w[:, None], fn[f2[j]], 0)
    n = np.empty_like(acc); n[order] = acc; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
    v = np.empty(len(n), VTX); v["p"] = p[t.ravel()]; v["n"] = n; v["edge"] = np.repeat(fe, 3); v["uv"] = m.uv[t.ravel()]
    q = np.round(np.concatenate([v["p"] / 1e-5, v["n"] / 1e-3, v["edge"][:, None] * 100, v["uv"][:, None] * 1e4], 1)).astype(np.int64)
    _, ix, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); return v[ix], inv.ravel().astype("u4")


# ---- 2D outlines -----------------------------------------------------------------------------------------------------
def circle(r, n=48, c=(0, 0), ccw=True, ph=0):
    a = np.arange(n) / n * TAU * (1 if ccw else -1) + ph; return np.stack([np.cos(a) * r + c[0], np.sin(a) * r + c[1]], 1)


def rrect(w, h, r=.1, n=5, c=(0, 0)):
    r = min(r, w / 2 - 1e-6, h / 2 - 1e-6); out = []
    for k, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        a = np.linspace(0, np.pi / 2, n) + k * np.pi / 2; out.append(np.stack([np.cos(a) * r + sx * (w / 2 - r) + c[0], np.sin(a) * r + sy * (h / 2 - r) + c[1]], 1))
    return np.concatenate(out)


def capsule2(a, b, ra, rb, n=14):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d); th = np.arctan2(d[1], d[0]); k = np.arccos(np.clip((ra - rb) / L, -1, 1))
    x = np.linspace(k, TAU - k, n * 2) + th; y = np.linspace(-k, k, n * 2) + th
    return np.concatenate([a + ra * np.stack([np.cos(x), np.sin(x)], 1), b + rb * np.stack([np.cos(y), np.sin(y)], 1)])


def offset(c, d):
    a, b = np.roll(c, 1, 0), np.roll(c, -1, 0); u = c - a; v = b - c; u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-12); v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
    nu, nv = np.stack([u[:, 1], -u[:, 0]], 1), np.stack([v[:, 1], -v[:, 0]], 1); m = nu + nv; m /= np.maximum(np.einsum("ij,ij->i", m, m)[:, None] / 2, .45); return c + m * d


def extrude(cs, z0, z1, bev=.02, uv=0.):
    """cs: outer contour CCW, holes CW. Chamfered on both faces."""
    if isinstance(cs, np.ndarray): cs = [cs]
    P, T, E = [], [], []; k = 0; caps = [offset(c, -bev) for c in cs]
    for c, q in zip(cs, caps):
        n = len(c)
        for pl, z in ((q, z0), (c, z0 + bev), (c, z1 - bev), (q, z1)): P.append(np.c_[pl, np.full(n, z)])
        i = np.arange(n); j = (i + 1) % n
        for r in range(3):
            a, b = k + r * n, k + (r + 1) * n; T += [np.c_[a + i, a + j, b + j], np.c_[a + i, b + j, b + i]]; E += [np.full(2 * n, 0. if r == 1 else 1.)]
        k += 4 * n
    tri = manifold3d.triangulate([c.astype(float) for c in caps]); fl = np.concatenate(caps)
    P += [np.c_[fl, np.full(len(fl), z0)], np.c_[fl, np.full(len(fl), z1)]]; tri = np.asarray(tri, int); T += [tri[:, ::-1] + k, tri + k + len(fl)]; E += [np.zeros(2 * len(tri))]
    return Mesh(np.concatenate(P), np.concatenate(T), np.concatenate(E), uv, 30)


def box(w, h, d, bev=.03, r=None):
    return extrude(rrect(w, h, r if r is not None else bev * 1.5, 3), -d / 2, d / 2, bev)


# ---- revolved / swept ---------------------------------------------------------------------------------------------
def lathe(prof, seg=48, bev=.015, closed=False, arc=TAU, uv=0.):
    """prof: [(r, z)...] revolved around z; corners are chamfered and flagged for wear."""
    pr = np.asarray(prof, float); pts, fl = [], []; n = len(pr)
    for i in range(n):
        if (i in (0, n - 1)) and not closed: pts.append(pr[i]); fl.append(0); continue
        a, b, c = pr[i - 1], pr[i], pr[(i + 1) % n]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-9 or lv < 1e-9: pts.append(b); fl.append(0); continue
        ca = np.dot(u, v) / lu / lv
        if ca < -.90: pts.append(b); fl.append(0); continue
        w = min(bev, lu * .4, lv * .4); pts += [b + u / lu * w, b + v / lv * w]; fl += [1, 0]
    pts = np.array(pts); m = len(pts); full = abs(arc - TAU) < 1e-6; s = seg if full else seg + 1; a = np.arange(s) / seg * arc
    P = np.stack([pts[:, 0][:, None] * np.cos(a), pts[:, 0][:, None] * np.sin(a), np.repeat(pts[:, 1][:, None], s, 1)], -1).reshape(-1, 3); T, E = [], []
    for r in range(m if closed else m - 1):
        q = (r + 1) % m; i = np.arange(seg); j = (i + 1) % s if full else i + 1; T += [np.c_[r * s + i, r * s + j, q * s + j], np.c_[r * s + i, q * s + j, q * s + i]]; E += [np.full(2 * seg, float(fl[r]))]
    return Mesh(P, np.concatenate(T), np.concatenate(E), uv, 36)


def cyl(r, z0, z1, seg=32, bev=.02): return lathe([(0, z0), (r, z0), (r, z1), (0, z1)], seg, bev)
def ring(r0, r1, z0, z1, seg=64, bev=.015): return lathe([(r0, z0), (r1, z0), (r1, z1), (r0, z1)], seg, bev, closed=True)


def tube(path, rad, seg=12, caps=True, closed=False):
    path = np.asarray(path, float); n = len(path); rad = np.broadcast_to(rad, (n,)); tg = np.gradient(path, axis=0) if not closed else np.roll(path, -1, 0) - np.roll(path, 1, 0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    N = np.empty_like(path); v = np.cross(tg[0], [0, 0, 1.]); v = v if np.linalg.norm(v) > .1 else np.cross(tg[0], [1., 0, 0]); N[0] = v / np.linalg.norm(v)
    for i in range(1, n): q = N[i - 1] - tg[i] * np.dot(N[i - 1], tg[i]); N[i] = q / np.linalg.norm(q)
    B = np.cross(tg, N); a = np.arange(seg) / seg * TAU; P = path[:, None] + rad[:, None, None] * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None]); P = P.reshape(-1, 3); T = []
    i = np.arange(seg); j = (i + 1) % seg
    for r in range(n if closed else n - 1): q = (r + 1) % n; T += [np.c_[r * seg + i, r * seg + j, q * seg + j], np.c_[r * seg + i, q * seg + j, q * seg + i]]
    if caps and not closed:
        k = len(P); P = np.concatenate([P, path[:1], path[-1:]]); e = (n - 1) * seg; T += [np.c_[np.full(seg, k), j, i], np.c_[np.full(seg, k + 1), e + i, e + j]]
    return Mesh(P, np.concatenate(T), 0, 0, 50)


def spring(r, L, turns, wire, seg=10, per=22): a = np.linspace(0, turns * TAU, int(turns * per)); return tube(np.stack([np.cos(a) * r, np.sin(a) * r, a / a[-1] * L], 1), wire, seg)


def sheet(f, nu, nv, th, rim=.35, uv=None):
    """Thickened parametric surface f(u, v) with a rounded, wear-flagged rim. u, v in [0, 1]."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); S = f(u, v); du = np.gradient(S, axis=0); dv = np.gradient(S, axis=1); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
    th = np.broadcast_to(th, u.shape)[..., None]; A = S + n * th / 2; B = S - n * th / 2; idx = np.arange(nu * nv).reshape(nu, nv); q = lambda I: np.concatenate([np.c_[I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel()], np.c_[I[:-1, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()]])
    ta = q(idx); tb = q(idx)[:, ::-1] + nu * nv; loop = np.concatenate([idx[:, 0], idx[-1, 1:], idx[-2::-1, -1], idx[0, -2:0:-1]]); m = len(loop); k = 2 * nu * nv
    cen = S.reshape(-1, 3)[loop]; nn = n.reshape(-1, 3)[loop]; tl = np.roll(cen, -1, 0) - np.roll(cen, 1, 0); out = np.cross(tl, nn); out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12); R = cen + out * th.reshape(-1, 1)[loop] * rim
    i = np.arange(m); j = (i + 1) % m; a, b, c = loop, loop + nu * nv, k + i
    ts = np.concatenate([np.c_[a[i], c[i], c[j]], np.c_[a[i], c[j], a[j]], np.c_[c[i], b[i], b[j]], np.c_[c[i], b[j], c[j]]])
    return Mesh(np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3), R]), np.concatenate([ta, tb, ts]), np.r_[np.zeros(len(ta) + len(tb)), np.ones(len(ts))], 0, 42)


def gear(teeth, r, th, bore=.12, spokes=5, bev=None, add=None, hub=.28, rim=.80):
    """Straight-cut gear of pitch radius r. Tooth 0 is centred on +x."""
    m = 2 * r / teeth; add = m * .95 if add is None else add; pt = TAU / teeth; out = []
    for i in range(teeth):
        a = i * pt
        for da, rr in ((-.31, r - add * 1.1), (-.245, r - add * .15), (-.13, r + add * .82), (-.09, r + add), (.09, r + add), (.13, r + add * .82), (.245, r - add * .15), (.31, r - add * 1.1)): out.append((rr * np.cos(a + da * pt), rr * np.sin(a + da * pt)))
    cs = [np.array(out)]; cs.append(circle(bore * r, 24, ccw=False))
    if spokes:
        g = .11
        for i in range(spokes):
            a0, a1 = i * TAU / spokes, (i + 1) * TAU / spokes; ro, ri = r * rim - add, r * hub; x = np.linspace(a0 + g * .62, a1 - g * .62, 12); y = np.linspace(a1 - g * 1.5, a0 + g * 1.5, 7); q = np.concatenate([np.stack([np.cos(x) * ro, np.sin(x) * ro], 1), np.stack([np.cos(y) * ri, np.sin(y) * ri], 1)]); cs.append(q[::-1])
    b = th * .08 if bev is None else bev; g = extrude(cs, -th / 2, th / 2, b); return join(g, ring(bore * r, hub * r * .82, -th * .75, th * .75, 32, b)) if bore < hub * .7 else g


def screw(r, h=None):
    h = h or r * .5; s = r * .14; a = circle(r, 24); return join(lathe([(0, 0), (r, 0), (r, h * .8), (r * .8, h), (0, h)], 20, r * .06), box(r * 1.35, s, h * .5, r * .02).tf(T(0, 0, h * .85)))


def ico(sub=3):
    f = (1 + 5 ** .5) / 2; p = np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)], float); p /= np.linalg.norm(p[0])
    t = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(sub):
        e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel(); mid = p[u[:, 0]] + p[u[:, 1]]; mid /= np.linalg.norm(mid, axis=1, keepdims=True); k = len(t); a, b, c = (inv[:k] + len(p), inv[k:2 * k] + len(p), inv[2 * k:] + len(p)); p = np.concatenate([p, mid]); t = np.concatenate([np.c_[t[:, 0], a, c], np.c_[t[:, 1], b, a], np.c_[t[:, 2], c, b], np.c_[a, b, c]])
    return p, t


def ball(r=1, sub=3): p, t = ico(sub); return Mesh(p * r, t, 0, 0, 80)


# ---- noise ------------------------------------------------------------------------------------------------------------
_rng = np.random.default_rng(7); _G = _rng.normal(size=(64, 64, 64, 3)).astype("f4"); _G /= np.linalg.norm(_G, axis=-1, keepdims=True)
import numba as nb


@nb.njit(parallel=True, fastmath=True, cache=True)
def _perlin(G, p, out):
    for i in nb.prange(p.shape[0]):
        x, y, z = p[i, 0], p[i, 1], p[i, 2]; fx, fy, fz = np.floor(x), np.floor(y), np.floor(z); ix, iy, iz = int(fx), int(fy), int(fz); x -= fx; y -= fy; z -= fz; u = x * x * x * (x * (x * 6 - 15) + 10); v = y * y * y * (y * (y * 6 - 15) + 10); w = z * z * z * (z * (z * 6 - 15) + 10); r = 0.
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    g = G[(ix + a) & 63, (iy + b) & 63, (iz + c) & 63]; r += (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w) * (g[0] * (x - a) + g[1] * (y - b) + g[2] * (z - c))
        out[i] = r


def noise(p): p = np.ascontiguousarray(np.asarray(p, float)); s = p.shape[:-1]; o = np.empty(int(np.prod(s))); _perlin(_G, p.reshape(-1, 3), o); return o.reshape(s) * 1.5
def fbm(p, oct=5, gain=.5, lac=2.03, ridge=False):
    r = 0; a = 1.; p = np.asarray(p, float)
    for k in range(oct): n = noise(p + k * 11.7); r = r + a * ((1 - np.abs(n) * 2.2) if ridge else n); a *= gain; p = p * lac
    return r


def rock(sub=5, seed=0, flat=.75, amp=.42, cut=6):
    """Boulder: sphere clipped by random planes, then displaced."""
    p, t = ico(sub); r = np.random.default_rng(seed)
    for _ in range(cut): n = r.normal(size=3); n /= np.linalg.norm(n); d = r.uniform(.55, .9); s = np.maximum(p @ n - d, 0); p = p - s[:, None] * n * .92
    q = p * 1.3 + seed * 3.1; p = p * (1 + amp * fbm(q, 3)[:, None] * .6) + amp * .16 * fbm(q * 4, 4)[:, None] * p; p[:, 1] *= flat; return Mesh(p, t, 0, 0, 60)


def grid_mesh(X, Y, Z, uv=0, e=None):
    nu, nv = X.shape; idx = np.arange(nu * nv).reshape(nu, nv); a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel(); return Mesh(np.stack([X, Y, Z], -1).reshape(-1, 3), np.concatenate([np.c_[a, d, c], np.c_[a, c, b]]), 0, uv, 180)


def bake_grid(X, Y, Z, edge=None, uv=None):
    """Fast path for large regular grids: smooth normals straight from finite differences."""
    P = np.stack([X, Y, Z], -1).astype("f4"); n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-20); nu, nv = X.shape
    v = np.zeros(nu * nv, VTX); v["p"] = P.reshape(-1, 3); v["n"] = n.reshape(-1, 3)
    if edge is not None: v["edge"] = np.asarray(edge, "f4").ravel()
    if uv is not None: v["uv"] = np.asarray(uv, "f4").ravel()
    return v, grid_index(nu, nv)


def grid_index(nu, nv): idx = np.arange(nu * nv, dtype="u4").reshape(nu, nv); a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel(); return np.concatenate([np.stack([a, d, c], 1), np.stack([a, c, b], 1)]).ravel()


# ---- transforms -------------------------------------------------------------------------------------------------------
CYC = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])   # x->y, y->z, z->x
def T(x=0, y=0, z=0): M = np.eye(4); M[0, 3] = x; M[1, 3] = y; M[2, 3] = z; return M
def S(x, y=None, z=None): M = np.eye(4); M[0, 0] = x; M[1, 1] = x if y is None else y; M[2, 2] = x if z is None else z; return M
def Rx(a): c, s = np.cos(a), np.sin(a); M = np.eye(4); M[1, 1] = c; M[1, 2] = -s; M[2, 1] = s; M[2, 2] = c; return M
def Ry(a): c, s = np.cos(a), np.sin(a); M = np.eye(4); M[0, 0] = c; M[0, 2] = s; M[2, 0] = -s; M[2, 2] = c; return M
def Rz(a): c, s = np.cos(a), np.sin(a); M = np.eye(4); M[0, 0] = c; M[0, 1] = -s; M[1, 0] = s; M[1, 1] = c; return M


def look(p, z, up=(0, 1, 0)):
    """Frame at p whose +z axis points along z."""
    z = np.asarray(z, float); z = z / np.linalg.norm(z); x = np.cross(up, z); l = np.linalg.norm(x)
    if l < 1e-6: x = np.cross((1, 0, 0), z); l = np.linalg.norm(x)
    x /= l; M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(z, x); M[:3, 2] = z; M[:3, 3] = p; return M


# ---- geology ---------------------------------------------------------------------------------------------------------
# Rocks carry a signed "relief" number per vertex: > 0 worn, exposed edges; < 0 cracks, bedding planes and hollows. It travels in uv until bake_relief moves it to edge.
def _h1(i, s=0.): x = np.sin(np.asarray(i, float) * 127.1 + s * 311.7 + 1.3) * 43758.5453; return x - np.floor(x)
def _ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def strata(h, seed=0., sharp=.16):
    """Bedding along coordinate h: per-layer protrusion 0..1, and a groove mask along the partings."""
    i = np.floor(h); f = h - i; a, b = _h1(i, seed), _h1(i + 1, seed); return a + (b - a) * _ss(1 - sharp, 1, f), np.exp(-((f - 1 + sharp * .6) / (sharp * .45)) ** 2)


def stone(sub=5, seed=0, kind="frac", flat=.9):
    """A fractured, bedded or river-worn stone: a polytope of cleavage planes with a soft minimum for wear, chips along its edges, cracks and grain."""
    p, t = ico(sub); r = np.random.default_rng(seed); n = {"frac": 13, "slab": 11, "worn": 16, "crag": 12}[kind]; q = r.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True)
    lo, hi = {"frac": (.58, .92), "slab": (.62, .95), "worn": (.74, .98), "crag": (.60, .95)}[kind]; d = r.uniform(lo, hi, n); ax = np.array([r.normal() * .25, 1, r.normal() * .25]); ax /= np.linalg.norm(ax)
    if kind == "slab": q = np.concatenate([q, [ax, -ax]]); d = np.r_[d, r.uniform(.45, .62, 2)]
    c = p @ q.T; ri = np.where(c > .05, d / np.maximum(c, .05), 9.); ri = np.concatenate([ri, np.full((len(p), 1), 1.03)], 1); k = {"frac": 34, "slab": 34, "worn": 9, "crag": 16}[kind]; R = -np.log(np.exp(-k * ri).sum(1)) / k; s2 = np.sort(ri, 1); g = s2[:, 1] - s2[:, 0]; ed = np.exp(-(g / .055) ** 2); o = p * R[:, None] + seed * 3.17
    soft = .45 if kind == "worn" else 1.; m = .055 * soft * fbm(o * 2.1, 3); cav = 0 * R; near = np.exp(-g / .10)
    if kind == "crag": rg = 1 - np.abs(noise(o * 1.7 + 3)) * 2.6; m = m + .24 * fbm(o * 1.35 + 7, 3) - .16 * np.clip(rg, 0, 1) ** 3; cav = cav - np.clip(rg, 0, 1) ** 4 * .9
    if sub <= 2: m = m + .05 * noise(o * 4.4)
    if sub >= 3: chip = np.clip(fbm(o * 3.3 + 5, 3) - .02, 0, 1) * near * .20 * soft; m = m - chip; ed = ed * (1 - np.clip(chip * 9, 0, 1))
    if sub >= 4: m = m + .020 * fbm(o * 8.5, 3) * (1.3 if kind != "worn" else .7); pit = np.clip(noise(o * 6.1 + 2) - .28, 0, 1); m = m - pit * .06; cav -= pit * 1.4
    if kind == "slab":
        pr, gr = strata((p * R[:, None]) @ ax * r.uniform(4.5, 7.) + .55 * fbm(o * 1.3, 2), seed); side = 1 - np.abs(p @ ax) ** 3; m = m - (.10 * (1 - pr) + .035 * gr) * side; cav -= gr * side * .9; ed = np.maximum(ed, (pr > .6) * .25)
    if sub >= 5:
        for f, dp, w in ((1.05, .055, .030), (2.3, .026, .034)): a = np.abs(noise(o * f + 9 + .25 * fbm(o * f * 3, 2)[:, None])); cr = _ss(w, 0, a) * _ss(-.10, .15, noise(o * .8 + 4)); m = m - dp * cr; cav -= cr
        m = m + .006 * fbm(o * 26, 2)
    v = p * (R + m)[:, None]; v[:, 1] *= flat; return Mesh(v, t, 0, np.clip(.85 * ed + cav, -1, 1), 32 if sub <= 2 else (42 if sub == 3 else 60))


def bake_relief(m): v, i = bake(m); v["edge"] = v["uv"]; v["uv"] = 0; return v, i


def closed_grid(P, relief, uv):
    """Rows x ring surface (ring closes on itself): smooth normals by finite differences."""
    a = np.roll(P, -1, 1) - np.roll(P, 1, 1); b = np.gradient(P, axis=0); n = np.cross(b, a); L = np.linalg.norm(n, axis=-1, keepdims=True); n = np.where(L > 1e-12, n / np.maximum(L, 1e-12), [0, 1, 0]); R, C = P.shape[:2]
    v = np.zeros(R * C, VTX); v["p"] = P.reshape(-1, 3); v["n"] = n.reshape(-1, 3); v["edge"] = np.broadcast_to(relief, (R, C)).ravel(); v["uv"] = uv
    i = np.arange(R * C).reshape(R, C); j = np.roll(i, -1, 1); A, B, D, E = i[:-1].ravel(), j[:-1].ravel(), j[1:].ravel(), i[1:].ravel(); return v, np.concatenate([np.stack([A, E, D], 1), np.stack([A, D, B], 1)]).ravel().astype("u4")


def merge(parts):
    vs, is_, k = [], [], 0
    for v, i in parts: vs.append(v); is_.append(i + k); k += len(v)
    return np.concatenate(vs), np.concatenate(is_).astype("u4")


def prism(r, h, seed, lod=1., broken=.5):
    """One cooling column: irregular polygon with worn corners, stacked drums split by cross joints, spalled faces, a tilted and broken head. y runs 0..h."""
    g = np.random.default_rng(seed); K = g.choice([5, 6, 6, 6, 7]); a = (np.arange(K) + g.normal(size=K) * .09) / K * TAU + g.uniform(0, 1); c = np.stack([np.cos(a), np.sin(a)], 1) * r * (1 + g.normal(size=K)[:, None] * .06); fr = np.array([0, .05, .3, .5, .7, .95]); f = np.tile(fr, K); ci = np.repeat(np.arange(K), len(fr)); ring = c[ci] * (1 - f)[:, None] + c[(ci + 1) % K] * f[:, None]; corner = np.isin(f, [0, .05, .95]); ring = np.where((f == 0)[:, None], ring * .972, ring)
    js, y = [], r * g.uniform(.6, 1.6)
    while y < h - r * .5: js.append(y); y += r * g.uniform(.9, 2.9)
    js = np.array(js) if js else np.array([-1.]); dl = r * .035; ys = np.unique(np.concatenate([np.linspace(0, h, max(6, int(h / (r * .42) * lod))), js - dl * 2, js - dl, js, js + dl, js + dl * 2])); ys = ys[(ys >= 0) & (ys <= h)]; seg = np.searchsorted(js, ys); M = len(js) + 1
    sc = 1 + g.normal(size=M) * .022; off = g.normal(size=(M, 2)) * r * .022; jd = np.exp(-(np.abs(ys[:, None] - js[None]).min(1) / (dl * .8)) ** 2); X = ring[None, :, 0] * sc[seg][:, None] + off[seg, 0][:, None]; Z = ring[None, :, 1] * sc[seg][:, None] + off[seg, 1][:, None]; Y = np.repeat(ys[:, None], len(ring), 1)
    nj = np.exp(-np.abs(ys[:, None] - js[None]).min(1) / (r * .16)); q = np.stack([X, Y * .55, Z], -1) / r + g.uniform(0, 90, 3); ch = np.clip(noise(q * 2.4) * 1.3 + .15, 0, 1) * (nj[:, None] * .9 + .18) * np.where(corner, 1, .22)[None]; low = fbm(q * 1.1, 3); m = 1 - .055 * jd[:, None] - .15 * ch + .035 * low; X, Z = X * m, Z * m
    rel = np.where(corner, .55, 0)[None] - 1.0 * jd[:, None] - 1.2 * ch * (~corner) + .3 * ch * corner + .5 * low
    # head: tilt, a slab broken off one side, then a dished cap made of shrinking rings
    tl = g.normal(size=2) * .10; bd = g.normal(size=2); bd /= np.hypot(*bd); bk = g.uniform(.5, 1.5) if g.random() < broken else 0.
    def head(x, z): return h + tl[0] * x + tl[1] * z - bk * np.clip((x * bd[0] + z * bd[1]) - r * .15, 0, r) - .10 * r * np.clip(noise(np.stack([x, 0 * x, z], -1) / r * 1.9 + seed % 97), -.5, 1)
    y0 = max(h - 2.2 * r, 0); tp = head(X, Z); Y = np.where(Y > y0, y0 + (Y - y0) * (tp - y0) / (h - y0), Y); e = np.stack([X[-1], Z[-1]], 1); caps, cr = [], []
    for s_ in (.97, .90, .66, .38, .14, 0.): x, z = e[:, 0] * s_, e[:, 1] * s_; caps.append(np.stack([x, head(x, z) + r * (.030 if s_ < .95 else .012) - .05 * r * (1 - s_), z], 1)); cr.append(np.full(len(e), .7 if s_ > .95 else -.15))
    P = np.concatenate([np.stack([X, Y, Z], -1), np.array(caps)]); return closed_grid(P, np.clip(np.concatenate([rel, np.array(cr)]), -1, 1), g.uniform(.02, .98))
