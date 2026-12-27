"""Water in the air. One fleck is a torn rag of water: a hundred and more fine droplets and threads, not one egg.
flecks(...) takes the arguments of flight.flecks; name 'drop' becomes spray, anything else is passed on. GROW: rag radius per old drop size."""
import numpy as np
from . import flight as FL
from .mesh import VTX, TAU
from .parts import FOAM
KINDS = 6


def rag(seed, n=260):
    r = np.random.default_rng(seed); c = r.normal(size=(n, 3)) * [.34, .34, .62]
    for _ in range(5): k = r.integers(0, n, n); near = r.random(n) < .55; c[near] = c[k[near]] + r.normal(size=(near.sum(), 3)) * [.10, .10, .16]      # droplets come in strings and knots
    s = .006 + .030 * r.random(n) ** 3.6; ln = r.uniform(1.2, 5.5, n) * np.where(r.random(n) < .25, 2.2, 1); d = r.normal(size=(n, 3)) * .28 + [0, 0, 1]; d /= np.linalg.norm(d, axis=1, keepdims=True); x = np.cross(d, r.normal(size=(n, 3))); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x)
    a = np.arange(5) / 5 * TAU; ring = np.stack([np.cos(a), np.sin(a), 0 * a], 1); u = np.concatenate([ring, [[0, 0, 1.]], [[0, 0, -1.]]]); t = np.array([(i, (i + 1) % 5, 5) for i in range(5)] + [((i + 1) % 5, i, 6) for i in range(5)])
    P = c[:, None] + (u[None, :, :1] * x[:, None] + u[None, :, 1:2] * y[:, None]) * s[:, None, None] + u[None, :, 2:] * d[:, None] * (s * ln)[:, None, None]; Nn = u[None, :, :1] * x[:, None] + u[None, :, 1:2] * y[:, None] + u[None, :, 2:] * d[:, None]
    v = np.zeros(n * 7, VTX); v["p"] = P.reshape(-1, 3); v["n"] = Nn.reshape(-1, 3); i = (t[None] + 7 * np.arange(n)[:, None, None]).reshape(-1).astype("u4"); return v, i


def build(world): return {f"rag{k}": (rag(40 + k), FOAM) for k in range(KINDS)}


class _Split:
    """Catches what flight.flecks would draw and deals it out over the rags."""
    def __init__(s, o, grow, mat, keep, cap): s.o, s.g, s.mat, s.keep, s.cap = o, grow, mat, keep, cap
    def many(s, name, M, mat=None, tint=(1, 1, 1), ds=1., seeds=None):
        n = len(M); i = np.arange(n); on = (i * .61803) % 1 < s.keep; M = M.copy(); l = np.linalg.norm(M[:, :3, :3], axis=1); w = l[:, 0]; g = np.minimum(s.g * w, s.cap) / np.maximum(w, 1e-9); st = np.minimum(l[:, 2] / np.maximum(w, 1e-9), 2.6) / np.maximum(l[:, 2] / np.maximum(w, 1e-9), 1e-9); M[:, :3, :3] *= g[:, None, None]; M[:, :3, 2] *= st[:, None]
        for k in range(KINDS): q = on & (i % KINDS == k); s.o.many(f"rag{k}", M[q], mat=s.mat or FOAM, tint=tint)


def flecks(o, name, b, a, p, v, g, size, life, r, mat=None, tint=(1, 1, 1), drag=0., stretch=0., grow=7., keep=.5, cap=4.):
    if name != "drop": return FL.flecks(o, name, b, a, p, v, g, size, life, r, mat=mat, tint=tint, drag=drag, stretch=stretch)
    FL.flecks(_Split(o, grow, None, keep, cap), name, b, a, p, v, g, size, life, r, mat=mat, tint=tint, drag=drag, stretch=stretch or .01)
