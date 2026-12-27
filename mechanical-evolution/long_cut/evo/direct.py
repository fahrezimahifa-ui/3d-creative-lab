"""Direction helpers: cameras, gaits, pose blending, particles."""
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from .parts import *
from .mesh import noise
from .gpu import PUFF

SHOTS = []
def shot(name, a, b, world):
    def deco(f): SHOTS.append(dict(name=name, a=a, b=b, world=world, fn=f)); return f
    return deco


def V(*a): return np.array(a, float)
def nrm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def lst(v): return [float(x) for x in v]
def n1(t, s=0.): return float(noise(np.array([[t, s * 7.31 + .5, .37]]))[0])
def wob(t, f, s): return V(n1(t * f, s), n1(t * f, s + 1), n1(t * f, s + 2))
def pt(M, *p): return (M @ np.array([*p, 1.]))[:3]


def key(t, *ks):
    """Smooth keyframes: key(t, (t0, v0), (t1, v1, 'lin'|'snap'|'io')...)."""
    if t <= ks[0][0]: return np.asarray(ks[0][1], float) if np.ndim(ks[0][1]) else float(ks[0][1])
    for a, b in zip(ks[:-1], ks[1:]):
        if t < b[0]:
            m = b[2] if len(b) > 2 else "io"; x = (t - a[0]) / (b[0] - a[0]); k = dict(io=ease, lin=lambda x: x, out=lambda x: 1 - (1 - x) ** 3, **{"in": lambda x: x ** 3}, snap=lambda x: snap(x, 0, 1))[m](x); return np.asarray(a[1], float) + (np.asarray(b[1], float) - np.asarray(a[1], float)) * k if np.ndim(a[1]) else float(a[1] + (b[1] - a[1]) * k)
    return np.asarray(ks[-1][1], float) if np.ndim(ks[-1][1]) else float(ks[-1][1])


def _swing(x, z=.60):
    """Answer of a weight on a spring to a sudden order: it goes, passes a little beyond, comes back."""
    if x <= 0: return 0.
    q = (1 - z * z) ** .5; return 1 - np.exp(-z * x) * (np.cos(q * x) + z / q * np.sin(q * x))
def flow(t, *ks, z=.60):
    """Like key(), same poses and the same timing, but nothing brakes at a pose: each move carries its weight into the next one."""
    v = np.asarray(ks[0][1], float) if np.ndim(ks[0][1]) else float(ks[0][1])
    for a, b in zip(ks[:-1], ks[1:]):
        d = b[0] - a[0]; e = min(d, 1.5) * (.6 if len(b) > 2 else 1.); v = v + (np.asarray(b[1], float) - np.asarray(a[1], float)) * _swing((t - (a[0] + (.36 if len(b) > 2 else .5) * d - 1.55 * e / 4.)) * 4. / e, z)
    return v if np.ndim(v) else float(v)
def life(t, s=0., p=.03, r=.02):
    """The small unrest of a living thing: weight wandering from foot to foot, breath, never the same twice."""
    f = lambda a, b, c, k: (np.sin(TAU * a * t + s * 2.1 + k) + .6 * np.sin(TAU * b * t + s * 3.7 + 2 * k) + .35 * np.sin(TAU * c * t + s + 3 * k)) / 1.5
    return T(p * f(.41, .93, 1.7, .3), .6 * p * f(.77, 1.31, 2.3, 1.1), p * f(.37, .81, 1.9, 2.2)) , Rx(r * f(.53, 1.17, 2.6, .7)) @ Ry(r * f(.33, .87, 1.6, 1.9)) @ Rz(r * f(.47, 1.03, 2.1, 2.9))
def alive(B, t, s=0., p=.03, r=.02): a, b = life(t, s, p, r); return a @ B @ b
def whip(Bf, t, k=1., t0=-1e9):
    """What the body's own movement does to the feelers: they lag, then swing past. Bf: the body as a function of time."""
    h = .045; F = [Bf(max(t - i * h, t0)) for i in range(17)]; w = np.zeros(2)
    for i in range(16):
        R = F[i + 1][:3, :3].T @ F[i][:3, :3]; rv = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) * .5; dv = F[i][:3, :3].T @ (F[i][:3, 3] - F[i + 1][:3, 3]); s_ = i * h; g = np.exp(-4.2 * s_) * np.sin(13. * s_ + .35)
        w -= g * (1.0 * rv[0] + .22 * dv[2] - .16 * dv[1] + np.array([.8, -.8]) * rv[1] + np.array([.4, -.4]) * rv[2])
    return np.clip(w * 2.6 * k, -.7, .7)


def path3(t, ks):
    """Catmull-Rom through timed points. The ends keep their speed, so a move is already under way at the cut and still under way at the next."""
    ts = np.array([k[0] for k in ks], float); ps = np.array([k[1] for k in ks], float)
    if t <= ts[0]: return ps[0]
    if t >= ts[-1]: return ps[-1]
    i = np.searchsorted(ts, t) - 1; h = ts[i + 1] - ts[i]; x = (t - ts[i]) / h; g = lambda j: (ps[min(j + 1, len(ps) - 1)] - ps[max(j - 1, 0)]) / max(ts[min(j + 1, len(ts) - 1)] - ts[max(j - 1, 0)], 1e-6); a, b = ps[i], ps[i + 1]; return (2 * x ** 3 - 3 * x ** 2 + 1) * a + (x ** 3 - 2 * x ** 2 + x) * h * g(i) + (-2 * x ** 3 + 3 * x ** 2) * b + (x ** 3 - x ** 2) * h * g(i + 1)


def cam(eye, at, fov=35, focus=None, ap=0., roll=0., shake=0., t=0., f=1.3, seed=3.):
    eye, at = np.asarray(eye, float), np.asarray(at, float); d = np.linalg.norm(at - eye)
    if shake: eye = eye + wob(t, f, seed) * shake * d; at = at + wob(t, f, seed + 5) * shake * d * 1.4; roll += n1(t * f, seed + 9) * shake
    return dict(eye=eye, at=at, fov=float(fov), focus=float(np.linalg.norm(np.asarray(focus) - eye) if np.ndim(focus) else (focus or d)), aperture=float(ap), roll=float(roll))


def mlerp(A, B, k, arc=(0, 0, 0)):
    if k <= 0: return A
    if k >= 1: return B
    sa, sb = np.linalg.norm(A[:3, 0]), np.linalg.norm(B[:3, 0]); Ra, Rb = Rot.from_matrix(A[:3, :3] / sa), Rot.from_matrix(B[:3, :3] / sb); M = np.eye(4); M[:3, :3] = (Ra * Rot.from_rotvec((Ra.inv() * Rb).as_rotvec() * k)).as_matrix() * mix(sa, sb, k); M[:3, 3] = mix(A[:3, 3], B[:3, 3], k) + np.asarray(arc) * np.sin(np.pi * k); return M


def aim(p, d, up=(0, 1, 0)): return look(p, d, up)


def gait(path, t, C, D, offs, homes, lift, ground, sharp=1., hold=None):
    """Foot positions from a body path. Feet are pinned while in stance; swing arcs between pins."""
    out, sw = [], []
    for o_, h in zip(offs, homes):
        ph = t / C + o_; k = np.floor(ph); f = ph - k
        def pin(k): tm = (k - o_ + D * .5) * C; M = path(tm); q = pt(M, h[0], 0, h[1]); q[2] = q[2] if hold is None else hold(q[0], q[2]); q[1] = ground(q[0], q[2]); return q
        if f < D: out.append(pin(k)); sw.append(0.)
        else: x = (f - D) / (1 - D); e = ease(x) ** sharp; q0, q1 = pin(k), pin(k + 1); q = mix(q0, q1, e); q[1] += lift * (1. if hold is None else min(np.linalg.norm(q1 - q0) / 2, 1)) * np.sin(np.pi * x) ** .8; out.append(q); sw.append(np.sin(np.pi * x))
    return out, sw


def sky(sun, col=(9, 7, 5), **k): s = dict(sunDir=lst(nrm(sun)), sunCol=lst(col)); s.update({a: (lst(b) if np.ndim(b) else float(b)) for a, b in k.items()}); s["moonDir"] = lst(nrm(k["moonDir"])) if "moonDir" in k else [0, .3, 1]; return s
def grit(o, c, t, T0, n, box, vel, size, seed, amount=1., tint=(1, .8, .55), mat=None):
    """Wind-borne grains filling a box around c. Wrapping is decided once per frame so the shutter turns each one into a clean streak."""
    r = np.random.default_rng(seed); b = np.asarray(box, float); p0 = r.random((n, 3)) * b; v = np.asarray(vel, float) * r.uniform(.6, 1.3, (n, 1)); k = np.floor((p0 + v * T0 - np.asarray(c)) / b); p = p0 + v * t - k * b - b / 2; p[:, 1] += np.sin(t * 9 + r.random(n) * 6) * .15; near = np.clip((np.linalg.norm(p - np.asarray(c), axis=1) - 4) / 5, 0, 1); s = size * (r.random(n) ** 3 * 1.6 + .25) * (r.random(n) < amount) * near + 1e-5; w = v / np.linalg.norm(v, axis=1, keepdims=True); u = np.cross(w, [0, 1., 0]); u /= np.linalg.norm(u, axis=1, keepdims=True); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1
    M[:, :3, 0] = u * s[:, None]; M[:, :3, 1] = np.cross(u, w) * s[:, None]; M[:, :3, 2] = w * (s + np.linalg.norm(v, axis=1) / 120 / 10 * (s > 2e-5))[:, None]; M[:, :3, 3] = p; o.many("peb", M, mat=mat, tint=tint)
def puffs(L):
    a = np.zeros(len(L), PUFF)
    for i, q in enumerate(L): a[i] = (tuple(q[0]), q[1], tuple(q[2]), q[3], (0, 0, 0), q[4] if len(q) > 4 else 1.)
    return a


def debris(o, name, t, t0, n, origin, vel, spread, g, size, seed, life=3., mat=None, drag=0., tint=(1, 1, 1), ds=1., floor=None):
    """Ballistic fragments with spin, vectorised. Always emits n instances (scaled to nothing outside their life)."""
    r = np.random.default_rng(seed); d = r.normal(size=(n, 3)); a = t - t0 - r.random(n) * spread[3] if len(spread) > 3 else np.full(n, t - t0); v = np.asarray(vel) + d * np.asarray(spread[:3]); k = np.maximum(a, 0)[:, None]; kk = (1 - np.exp(-drag * k)) / drag if drag > 0 else k; org = np.broadcast_to(np.asarray(origin, float), (n, 3)); p = org + v * kk + r.normal(size=(n, 3)) * size * 2; p[:, 1] -= .5 * g * k[:, 0] ** 2
    if floor is not None: p[:, 1] = np.maximum(p[:, 1], floor)
    s = size * (r.random(n) ** 2.5 * 1.5 + .25) * ((a > 0) & (a < life)); w = r.normal(size=(n, 3)); w /= np.linalg.norm(w, axis=1, keepdims=True); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, :3, :3] = Rot.from_rotvec(w * (np.maximum(a, 0) * r.uniform(2, 12, n) + r.random(n) * 6)[:, None]).as_matrix() * np.maximum(s, 1e-5)[:, None, None]; M[:, :3, 3] = p; M[a <= 0, 1, 3] = -1e4; o.many(name, M, mat=mat, tint=tint, ds=ds)


from .mech import *
