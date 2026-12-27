"""The reef under segment E: towers and ledges of old rock, grown over from foot to crown, along the whole way to the light."""
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from . import worlds
from .mesh import Mesh, ico, fbm, noise, bake, sheet, tube, join, TAU
from .parts import SEABED, PORC
P3 = lambda *a: np.stack(np.broadcast_arrays(*a), -1)
NR = 5; FORMS = 13


def tower(seed, sub=6):
    """Old reef rock: ledges, overhangs, chimneys, holes. Unit sized; y up; edge < 0 in the hollows."""
    p, t = ico(sub); o = seed * 7.3; a = np.arctan2(p[:, 2], p[:, 0]); y = p[:, 1]
    big = fbm(p * 1.15 + o, 3); led = np.sin(y * 10 + 3.2 * noise(p * 1.4 + o) + seed); led = np.sign(led) * np.abs(led) ** .55; rid = fbm(p * 3.1 + o, 4, ridge=True); fine = fbm(p * 9 + o, 4)
    r = 1 + .46 * big + .085 * led * (1 - y ** 4) + .10 * (rid - .6) + .050 * fine; q = p * r[:, None]
    q[:, 1] = np.where(q[:, 1] > 0, q[:, 1] * (1.05 + .35 * noise(p * [1.7, 0, 1.7] + o)), q[:, 1] * .6)
    v, i = bake(Mesh(q, t, 0, 0, 180)); 
    if len(v) == len(p): v["edge"] = np.clip(1.1 * led * .35 + 1.0 * (rid - .7) + .9 * fine, -1, 1)
    v["uv"] = .13 + .17 * seed; return v, i


def _sheetform(f, nu, nv, th, code, tf): return worlds._tagged(sheet(f, nu, nv, th), code, tf)
def forms():
    """The eight old growth forms and five new ones: table, cabbage, anemone, soft tree, seagrass."""
    g = np.random.default_rng(23); out = list(worlds.corals())
    def table(u, v): a = u * TAU * .999; w = 1 + .13 * np.sin(3 * a + 1) * v + .07 * np.sin(8 * a) * v + .035 * np.sin(31 * a) * v ** 4; r = .06 + .95 * v * w; return P3(r * np.cos(a), .52 * (1 - np.exp(-v * 5)) + .07 * v * np.sin(3 * a + 2) + .025 * np.sin(v * 30 + 3 * np.sin(4 * a)) * v, r * np.sin(a))
    m = join(sheet(table, 200, 26, .045), tube(np.array([[0, -.1, 0], [.02, .15, 0], [0, .34, .02], [0, .5, 0]]), [.24, .15, .13, .22], 12)); m.ang = 60; out.append(worlds._tagged(m, 2, lambda p: np.hypot(p[:, 0], p[:, 2]) / 1.15))
    ms = []
    for k in range(6):
        A, s, tl = k * 2.4, .55 + .09 * k, .25 + .13 * k
        def leaf(u, v, A=A, s=s, tl=tl): a = A + (u - .5) * 3.4; r = .05 + s * v * (.5 + .5 * tl) + .05 * np.sin(u * 34 + k) * v ** 2; return P3(r * np.cos(a), .95 * v * (1.15 - tl) + .05 * np.sin(u * 27) * v ** 2 + .015 * np.sin(u * 90) * v, r * np.sin(a))
        ms.append(sheet(leaf, 90, 16, .028))
    m = join(*ms); m.ang = 70; out.append(worlds._tagged(m, 2, lambda p: np.hypot(np.hypot(p[:, 0], p[:, 2]), p[:, 1]) / 1.05))
    ms = []
    for k in range(120): a = k * 2.39996; q = np.sqrt(k / 120) * .42; s = np.linspace(0, 1, 8)[:, None]; d = np.array([np.cos(a) * (.25 + 1.5 * q), 1, np.sin(a) * (.25 + 1.5 * q)]); L = g.uniform(.42, .7); ms.append(tube(np.array([np.cos(a) * q, 0, np.sin(a) * q]) + d * s * L * .75 + np.array([g.normal(), .0, g.normal()]) * .13 * s ** 2, np.linspace(.034, .026, 8) * (1 + .5 * (np.linspace(0, 1, 8) > .9)), 6))
    m = join(*ms); m.ang = 80; out.append(worlds._tagged(m, 3, lambda p: p[:, 1] / .62))
    ms = [tube(np.array([[0, -.05, 0], [.02, .3, .01], [.0, .62, .03], [.04, .95, 0]]), [.12, .10, .08, .05], 9)]
    for k in range(26):
        h = .28 + .68 * k / 26; a = k * 2.4; l = .46 * (1.25 - h * .7); d = np.array([np.cos(a), .45, np.sin(a)]); b = np.array([0, h, 0]); ms.append(tube(b + d * np.linspace(0, l, 4)[:, None], [.035, .03, .026, .02], 6))
        for j in range(7): e = b + d * l * (.45 + .09 * j) + g.normal(size=3) * .05; pp, tt = ico(1); ms.append(Mesh(pp * g.uniform(.035, .062) + e, tt, 0, 0, 180))
    m = join(*ms); m.ang = 80; out.append(worlds._tagged(m, 5, lambda p: np.hypot(np.hypot(p[:, 0], p[:, 2]) * 1.6, p[:, 1] * .4)))
    ms = []
    for k in range(34):
        a, q, L, c = g.uniform(0, TAU), g.uniform(0, .55), g.uniform(.55, 1.15), g.normal(size=2) * .30; b = g.uniform(0, TAU)
        def bl(u, v, q=q, a=a, L=L, c=c, b=b): w = .030 * (1 - .75 * v ** 3) * (u - .5) * 2; return P3(np.cos(a) * q + c[0] * v ** 2 + w * np.cos(b), L * v, np.sin(a) * q + c[1] * v ** 2 + w * np.sin(b))
        ms.append(sheet(bl, 3, 8, .006))
    m = join(*ms); m.ang = 80; out.append(worlds._tagged(m, 7, lambda p: p[:, 1] / 1.1)); assert len(out) == FORMS, len(out); return out


def build(): return {**{f"tower{k}": (T_[k], SEABED) for k in range(NR)}, **{f"reef{k}": (c, SEABED) for k, c in enumerate(forms())}}
T_ = [tower(k) for k in range(NR)]


def frames(n, twist, s):
    """Grown along n."""
    x = np.cross(n, [0, 0, 1.]); x += 1e-6; x /= np.linalg.norm(x, axis=1, keepdims=True); z = np.cross(x, n); c, s_ = np.cos(twist)[:, None], np.sin(twist)[:, None]; M = np.zeros((len(n), 4, 4)); M[:, 3, 3] = 1; M[:, :3, 0] = (x * c + z * s_) * s[:, None]; M[:, :3, 1] = n * s[:, None]; M[:, :3, 2] = (z * c - x * s_) * s[:, None]; return M


def colour(g, f, base):
    """A patch is mostly one family; plates stay earthy; one in eight is something else entirely."""
    h = base + g.normal(size=len(f)) * .045; h = np.where(np.isin(f, (8, 9)), .25 + .13 * g.random(len(f)), h); return np.where(g.random(len(f)) < .13, g.choice([.64, .78, .90, .08], len(f)), h) % 1


HOST = {}; HOST_ = (('w_ribs', .55, .95), ('w_cols', .22, 1.5), ('w_talus', .25, 1.1))
class Reef:
    """Where everything stands. way: points that must stay free (the machine and the lens)."""
    def __init__(s, way, hC):
        g = np.random.default_rng(77); C, R, H, K, Y = [], [], [], [], []; tries = 0
        while len(C) < 150 and tries < 9000:
            tries += 1; z = g.uniform(-125, 250); sd = g.choice([-1, 1]); x = sd * abs(g.normal() * 24 + 6); r = g.uniform(2.4, 5.) if g.random() < .55 else g.uniform(5, 10.5); h = r * g.uniform(.75, 1.7); y = float(hC(x, z)); c = np.array([x, y + .12 * h, z])
            if C and (np.hypot(*(np.array(C)[:, [0, 2]] - c[[0, 2]]).T) < .72 * (np.array(R) + r)).any(): continue
            if (np.linalg.norm((way - c) / [r * 1.45 + 5., h * 1.5 + 5., r * 1.45 + 5.], axis=1) < 1).any(): continue
            C.append(c); R.append(r); H.append(h); K.append(g.integers(NR)); Y.append(g.uniform(0, TAU))
        s.C, s.R, s.H, s.K = np.array(C), np.array(R), np.array(H), np.array(K); s.TM = np.zeros((len(C), 4, 4)); s.TM[:, 3, 3] = 1; s.TM[:, :3, :3] = Rot.from_rotvec(np.outer(Y, [0, 1., 0])).as_matrix() * np.stack([s.R, s.H, s.R], 1)[:, None, :]; s.TM[:, :3, 3] = s.C
        P, N_, S_, F, U = [], [], [], [], []
        for M, r, h, k in zip(s.TM, s.R, s.H, s.K):      # grown over: more on the crown and the ledges, some hanging from the sides
            v = T_[k][0]; q = v["p"].astype(float) @ M[:3, :3].T + M[:3, 3]; n = v["n"].astype(float) @ np.linalg.inv(M[:3, :3]); n /= np.linalg.norm(n, axis=1, keepdims=True); w = np.clip(n[:, 1] + .45, 0, 1.2) * (.25 + np.clip(v["edge"] + .5, 0, 1)) * (q[:, 1] > hC(q[:, 0], q[:, 2])) + 1e-9
            m = int(26 + 5.2 * r * h); j = g.choice(len(q), m, p=w / w.sum()); nn = n[j]; fav = g.choice(FORMS - 1, 4); f = np.where(g.random(m) < .55, fav[g.integers(0, 4, m)], g.integers(0, FORMS - 1, m)); f = np.where((nn[:, 1] < .35) & np.isin(f, (8, 5)), 6, f); sz = (.42 + 1.5 * g.random(m) ** 2.6) * np.where(f == 8, 1.15, np.where(f == 9, .85, 1.)) * (.7 + .05 * r)
            up = nn * .75 + [0, .65, 0]; up /= np.linalg.norm(up, axis=1, keepdims=True); hue = colour(g, f, g.choice([.03, .14, .22, .30, .40, .92, .80])); P.append(q[j] - up * .05); N_.append(up); S_.append(sz); F.append(f); U.append(hue)
        if not HOST: import film; film.bank('reef')      # a helper process has not loaded the world itself
        for name, dens, size in HOST_:      # and on whatever else stands down here
            v, i = HOST[name]; q = v["p"].astype(float)[i.reshape(-1, 3)]; cr = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ar = np.linalg.norm(cr, axis=1) / 2; ce = q.mean(1); n = v["n"].astype(float)[i.reshape(-1, 3)].mean(1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
            pat = np.clip(noise(ce / 7.) * 1.6 + .35, .02, 1); w = ar * pat * np.clip(n[:, 1] + .75, .12, 1.3) * (ce[:, 1] > hC(ce[:, 0], ce[:, 2])) * (ce[:, 1] < -3) * (np.abs(ce[:, 0]) < 75) * (ce[:, 2] > -125) * (ce[:, 2] < 260); m = int(min((w * dens).sum(), 9000)); j = g.choice(len(w), m, p=w / w.sum()); b = g.dirichlet((1, 1, 1), m); pp = (q[j] * b[..., None]).sum(1)
            f = g.choice([0, 1, 3, 4, 6, 6, 7, 9, 10, 11, 11, 8], m); up = n[j] + [0, .45, 0]; up /= np.linalg.norm(up, axis=1, keepdims=True); P.append(pp - up * .05); N_.append(up); S_.append(size * (.5 + 1.5 * g.random(m) ** 2.4)); F.append(f); U.append(colour(g, f, .10 + .9 * noise(ce[j] / 16. + 3) % 1 * .45))
        m = 5200; x, z = g.normal(size=m) * 30, g.uniform(-125, 250, m); c = noise(P3(x / 11, z / 11, 5.)); k = c > .10; x, z, c = x[k], z[k], c[k]; m = len(x); P.append(P3(x, hC(x, z) - .04, z)); N_.append(np.tile([0, 1., 0], (m, 1)) + g.normal(size=(m, 3)) * .1); S_.append(.5 + 1.5 * g.random(m) ** 2); F.append(g.integers(0, FORMS - 1, m)); U.append(colour(g, F[-1], .16 + .30 * noise(P3(x / 19, z / 19, 9.))))
        m = 15000; x, z = g.normal(size=m) * 34, g.uniform(-125, 250, m); c = noise(P3(x / 17, z / 17, 21.)); k = c > .12; x, z = x[k], z[k]; m = len(x); P.append(P3(x, hC(x, z) - .03, z)); N_.append(np.tile([0, 1., 0], (m, 1))); S_.append(g.uniform(.8, 1.9, m)); F.append(np.full(m, FORMS - 1)); U.append(g.random(m))
        s.P, n, s.S, s.F, s.U = np.concatenate(P), np.concatenate(N_), np.concatenate(S_), np.concatenate(F), np.concatenate(U); n = n / np.linalg.norm(n, axis=1, keepdims=True); s.M = frames(n, g.uniform(0, TAU, len(n)), s.S); s.M[:, :3, 3] = s.P; s.soft = np.isin(s.F, (6, 7, 10, 11, 12)) * np.where(s.F == 12, .22, .10)
        s.hub = s.C[(s.R > 4.5)] + np.array([0, 1., 0]) * s.H[s.R > 4.5, None] * 1.35

    def draw(s, o, e, z0, z1):
        """Only what can be seen from here. The soft ones sway."""
        k = (s.C[:, 2] > z0) & (s.C[:, 2] < z1)
        for j in range(NR):
            q = k & (s.K == j)
            if q.any(): o.many(f"tower{j}", s.TM[q], mat=SEABED)
        w = (s.P[:, 2] > z0) & (s.P[:, 2] < z1); M = s.M.copy(); ph = e * 1.1 + s.P[:, 0] * .13 + s.P[:, 2] * .09; b = s.soft * s.S; M[:, 0, 1] += b * np.sin(ph); M[:, 2, 1] += b * np.sin(ph * .8 + 1)
        for j in range(FORMS):
            q = w & (s.F == j)
            if q.any(): o.many(f"reef{j}", M[q], mat=SEABED, seeds=s.U[q].astype("f4"))
