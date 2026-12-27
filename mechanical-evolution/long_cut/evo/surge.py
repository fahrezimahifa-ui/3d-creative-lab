"""The great wave. A swept profile (long back, crest, throwing lip, hollow face, boiling foot) that travels toward the land (-z) over the flyland sea.
surge(u, front_z, height, curl, split) -> {"surge": vertices} for a shot's dyn; crest(), foot() say where it is; spindrift(), boil() throw water; mist() returns puffs.
Material SURGE (29 in pt.slang): edge = how thin the water is (light comes through), uv = foam."""
import numpy as np
from .direct import *
from . import worlds
from .mesh import *
from .parts import *
from .worlds import P3, noise, fbm
SURGE = 29
SEA_ = -75.; XC = -128.                                   # sea level; the mesh is finest around this x
NX, NS = 1000, 250
_q = np.linspace(-1, 1, NX); _s = np.linspace(0, 1, NS)
_ss = np.where(_s < .20, _s / .20 * .30, .30 + (_s - .20) / .80 * .70)
FINE = None      # set to .07 or so by a shot that stands right in front of it: metres per column in the middle shrink with it
def _xs(xc): c = FINE or .30; return xc + (c * _q + (1 - c) * np.sign(_q) * np.abs(_q) ** (3.2 if FINE else 2.6)) * 1500.
# (forward, up) in wave heights: standing up / thrown over
K0 = np.array([(-16., -.02), (-9., .10), (-5., .30), (-2.7, .56), (-1.35, .80), (-.62, .94), (-.26, 1.0), (-.10, .985), (-.02, .90), (.02, .74), (.05, .56), (.10, .37), (.19, .19), (.36, .05), (.62, -.10), (.85, -.40)])
K1 = np.array([(-16., -.02), (-9., .10), (-5., .30), (-2.6, .58), (-1.25, .83), (-.50, .97), (-.08, 1.03), (.20, 1.0), (.37, .88), (.33, .76), (.14, .64), (.0, .48), (.0, .30), (.14, .12), (.50, -.06), (.85, -.40)])
from scipy.interpolate import CubicSpline
_u = np.linspace(0, 1, len(K0)); _A, _B = CubicSpline(_u, K0)(_ss), CubicSpline(_u, K1)(_ss)
def _sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def _shape(X, u, z0, H, curl, split, xc):
    n1, n2, n3 = (noise(P3(X / l, 0 * X, c + u * r)) for l, c, r in ((310., 0., .10), (74., 3., .22), (170., 7., .10)))
    Hx = H * (1 + .16 * n1 + .09 * n2 + .035 * noise(P3(X / 23., 0 * X, 5. + u * .5))) * (1 - .25 * _sm(500, 1500, np.abs(X - xc)) * _sm(9000, 3000, np.abs(X - xc))); c = np.clip(curl * (1 + .55 * n3) - .12 * _sm(150, 600, np.abs(X - xc)), 0, 1.15); Z = z0 + 20 * noise(P3(X / 280, 0 * X, 11.)) + .10 * H * n2 + 170 * np.minimum((np.abs(X - xc) / 1100) ** 2, 4.); gap = 0 * X
    if split is not None:      # it opens: nothing in the middle, the water that was there stands up on both sides
        a = np.abs(X - split[0]); w = max(split[1], 1e-3); gap = 1 - _sm(.72 * w, 1.0 * w + 6, a); lip = np.exp(-((a - 1.12 * w) / (.16 * w + 7)) ** 2) * min(w / 25., 1.); Hx = Hx * (1 - gap) * (1 + .30 * lip) + 1e-2; Z = Z + 30 * gap
    return Hx, c, Z, gap


def surge(u, front_z, height, curl=.5, split=None, xc=XC, sea=SEA_, wide=1.):
    """u: a clock in seconds. front_z: where the foot of the crest is; the wave stands on its +z side and moves to -z. height in metres over the sea. wide: stretches it sideways, for when it is far off."""
    X = xc + (_xs(xc) - xc) * wide; Hx, c, Zf, gap = _shape(X, u, front_z, height, curl, split, xc); c = c[:, None, None]; pr = _A[None] * (1 - c) + _B[None] * c; F_, U_ = pr[..., 0] * Hx[:, None], pr[..., 1] * Hx[:, None]; XX = np.repeat(X[:, None], NS, 1); H = height
    arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(_A, axis=0).T))]) * H; arc = np.broadcast_to(arc - arc[-1], XX.shape); near = (_sm(.22, .52, _ss) * _sm(1., .97, _ss))[None]; foot = _sm(.80, .92, _ss)[None]; lip = np.exp(-((_ss - .50) / .055) ** 2)[None]
    k = np.arange(NS) >= 30; st, ch_, lu = np.zeros_like(XX), np.zeros_like(XX), np.zeros_like(XX); Xk, Ak = XX[:, k], arc[:, k] + u * 13.
    st[:, k] = fbm(P3(Xk / (H * .10), Ak / (H * .62), u * .12), 4); ch_[:, k] = fbm(P3(Xk / (H * .34), Ak / (H * .42), 5. + u * .15), 3); m = _ss >= .74; L = H * .15; lu[:, m] = sum(a_ * np.abs(noise(P3(XX[:, m] / (L * l_) + 3 * l_, arc[:, m] / (L * l_) + u * v_, 9. + u * v_ * .8))) for a_, l_, v_ in ((1., 1.5, .5), (.50, .66, .9), (.24, .34, 1.4)))
    d = near * H * (.017 * st + .030 * ch_) * (1 - .4 * lip) + foot * H * .13 * (lu - .22) + lip * H * .022 * st; g = np.gradient(pr, axis=1); nl = np.hypot(g[..., 0], g[..., 1]) + 1e-9; F_ = F_ - g[..., 1] / nl * d; U_ = U_ + g[..., 0] / nl * d
    tear = lip * np.clip(c[..., 0], 0, 1) * H * .055 * st; F_ = F_ + tear; U_ = U_ - .5 * np.abs(tear)
    fo = np.clip(.95 * lip * (.45 + 1.1 * st + .5 * c[..., 0]) + 1.05 * _sm(.76, .90, _ss)[None] * (.56 + .75 * lu) + near * np.clip(.10 + .55 * (st - .10), 0, .5) + .18 * _sm(.25, .47, _ss)[None] * _sm(.56, .5, _ss)[None], 0, 1) * (1 - .6 * gap[:, None]); th = np.clip((.10 + .95 * np.exp(-((_ss - .545) / .075) ** 2))[None] * near * (1 + .5 * ch_), 0, 1)
    Y = np.maximum(sea + U_, sea - 40.) - 45 * gap[:, None]; return dict(surge=bake_grid(XX, Y, Zf[:, None] - F_, th, fo)[0])
HID = surge(0., 0., 50.)["surge"].copy(); HID["p"][:, 1] = -900.; IDX = np.asarray(grid_index(NX, NS)).ravel().astype("u4")
# forward is -z, so the winding is mirrored; shading flips normals to the viewer, shadows do not care
def moving(world): return {"surge": (HID, IDX, SURGE)} if world == "flyland" else {}


def crest(x, u, front_z, height, curl=.5, split=None, xc=XC, sea=SEA_):
    """World points on the lip above x."""
    x = np.atleast_1d(np.asarray(x, float)); Hx, c, Z, _ = _shape(x, u, front_z, height, curl, split, xc); return np.stack([x, sea + Hx * (1 + .02 * c), Z - Hx * mix(-.14, .30, c)], 1)
def foot(x, u, front_z, height, curl=.5, split=None, xc=XC, sea=SEA_):
    x = np.atleast_1d(np.asarray(x, float)); Hx, c, Z, _ = _shape(x, u, front_z, height, curl, split, xc); return np.stack([x, 0 * x + sea, Z - Hx * .36], 1)
def _flecks(o, b, a, p, v, g, size, life, r, tint, drag, stretch):
    from . import spray as SY; SY.flecks(o, "drop", b, a, p, v, g, size, life, r, mat=FOAM, tint=tuple(1.5 * q for q in tint), drag=drag, stretch=stretch)
def spindrift(o, u, front, height, curl=.5, n=9000, x0=XC, span=260., speed=0., size=.10, split=None, seed=66, sea=SEA_, life=1.7):
    """Torn from the crest and blown back over it. front: number, or a function of the clock; speed (m/s, toward the land) is used when it is a number."""
    r = np.random.default_rng(seed); ph = r.random(n) * life; b = np.floor((u - ph) / life) * life + ph; a = u - b; x = x0 + r.normal(size=n) * span * .5; f = np.array([front(q) for q in np.linspace(u - life, u, 9)]) if callable(front) else front + speed * np.linspace(life, 0, 9); zf = np.interp(b, np.linspace(u - life, u, 9), f); C = crest(x, u, 0., height, curl, split, XC, sea); C[:, 2] += zf; gust = np.clip(.4 + 1.6 * noise(P3(x / 40., b * .6, 4.)), .05, 1.6)
    p = C + r.normal(size=(n, 3)) * height * .012; v = np.stack([r.normal(size=n) * 3., (3 + 12 * r.random(n)) * gust, r.uniform(2, 20, n) * gust - .5 * speed], 1); _flecks(o, b, np.where(gust > .12, a, -1.), p, v, 9., size, life, r, (.97, .98, 1.), .6, .05)
def boil(o, u, front, height, curl=.5, n=12000, x0=XC, span=200., speed=0., size=.13, split=None, seed=67, sea=SEA_, ground=None, life=1.3):
    """White water leaping at the foot."""
    r = np.random.default_rng(seed); ph = r.random(n) * life; b = np.floor((u - ph) / life) * life + ph; a = u - b; x = x0 + r.normal(size=n) * span * .5; ts = np.linspace(u - life, u, 9); f = np.array([front(q) for q in ts]) if callable(front) else front + speed * np.linspace(life, 0, 9); C = foot(x, u, 0., height, curl, split, XC, sea); C[:, 2] += np.interp(b, ts, f) + r.uniform(-.10, .22, n) * height
    if ground is not None: C[:, 1] = ground(C[:, 0], C[:, 2])
    k = height / 50.; an = r.random(n); _flecks(o, b, a, C, np.stack([r.normal(size=n) * 5 * k, (4 + 17 * an ** 2) * k ** .5, -speed * r.uniform(.7, 1.25, n) - r.uniform(0, 9, n) * k], 1), 9.8, size, life, r, (.96, .98, 1.), .25, .045)
def mist(u, front_z, height, curl=.5, x0=XC, span=420., n=22, dens=1., split=None, sea=SEA_, col=(.93, .95, .96)):
    """Puffs: smoke along the crest, a rolling bank at the foot. At most 64 puffs fit into a shot."""
    L = []; m = n // 2; xs = x0 + np.linspace(-.5, .5, m) * span
    for q, (x, C, D_) in enumerate(zip(xs, crest(xs, u, front_z, height, curl, split, XC, sea), foot(xs, u, front_z, height, curl, split, XC, sea))):
        s = span / m; w = np.sin(u * 1.3 + q * 2.1); L.append((V(x + 3 * w, C[1] + height * .05, C[2] + height * .10), s * (.62 + .12 * w), col, .030 * dens, .55)); L.append((V(x + s * .4, D_[1] + height * (.07 + .02 * w), D_[2] - height * .02), s * (.70 + .10 * w), col, .050 * dens, .60))
    return L
