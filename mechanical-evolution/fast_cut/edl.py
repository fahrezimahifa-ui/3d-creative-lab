"""The fast cut. One line per shot: name, beats, tape, zoom.
A beat is 26 frames (138.5 bpm). tape: (first film frame, last) or a list of (part of the shot 0..1, film frame) for a speed ramp.
zoom: list of (beat inside the shot, size, centre x, centre y); between points it moves with an ease. 'snap' points move in 9 frames."""
import json, os
import numpy as np
from scipy.interpolate import PchipInterpolator
BEAT, FPS = 26, 60
I = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.json')))
def drift(a, b, x=.5, y=.5): return [(0, a, x, y), (-1, b, x, y)]
def ease(b0, b1, z0, z1, x, y): return [(0, z0, x, y), (b0, z0, x, y), (b1, z1, x, y), (-1, z1, x, y)]
def snap(b, z0, z1, x, y, z2=None): return [(0, z0, x, y), (b, z0 + .02, x, y), (b + .42, z1, x, y), (-1, z2 or z1 + .04, x, y)]
S = [
 # 1  a small thing wakes up, and the world has a hole in it. Nothing is hurried here.
 ("wake", 8, (16, 224), drift(1.0, 1.08, .47, .52)),
 ("steps", 5, (266, 396), drift(1.04, 1.0, .5, .6)),
 ("grip", 5, (446, 576), [(0, 1.0, .56, .6), (.4, 1.0, .56, .6), (2.4, 1.16, .56, .6), (-1, 1.08, .54, .55)]),
 ("stone", 7, (576, 758), [(0, 1.08, .54, .55), (2.5, 1.0, .5, .5), (-1, 1.05, .5, .42)]),
 ("gap", 3, (812, 890), drift(1.0, 1.12, .5, .46)),
 ("throw", 9, (938, 1172), drift(1.0, 1.0)),
 ("world", 4, (1236, 1340), drift(1.0, 1.03, .4, .6)),
 ("edge", 3, (1434, 1512), drift(1.0, 1.05, .5, .5)),
 ("deep", 4, (1576, 1680), drift(1.0, 1.08, .55, .4)),
 ("slip", 3, (1802, 1880), drift(1.0, 1.12, .55, .52)),
 ("dread", 4, (1960, 2064), ease(.9, 2.9, 1.0, 1.24, .47, .62)),
 ("shell one", 3, (2148, 2226), drift(1.0, 1.04, .5, .5)),
 ("shell two", 3, (2226, 2304), drift(1.04, 1.08, .5, .5)),
 ("telescopes", 3, (2446, 2524), drift(1.0, 1.06, .45, .55)),
 ("reach", 5, (2552, 2682), drift(1.08, 1.0, .5, .5)),
 ("don't look down", 3, (2714, 2792), drift(1.0, 1.14, .5, .55)),
 ("across", 4, (2950, 3054), drift(1.0, 1.04, .5, .5)),
 # 2  sand, and the wheel
 ("relief", 4, (3114, 3218), drift(1.0, 1.10, .5, .5)),
 ("sand", 3, (3432, 3510), drift(1.0, 1.04, .5, .6)),
 ("tremor", 2, (3560, 3612), drift(1.05, 1.12, .45, .75)),
 ("what was that", 3, (3654, 3732), drift(1.0, 1.10, .5, .5)),
 ("the wall", 4, (3822, 3926), drift(1.0, 1.08, .5, .8)),
 ("run", 3, (4014, 4092), drift(1.0, 1.18, .48, .62)),
 ("it hits", 2, (4128, 4180), drift(1.0, 1.08, .5, .5)),
 ("down", 4, (4238, 4342), drift(1.0, 1.08, .5, .62)),
 ("buried", 4, (4342, 4446), drift(1.08, 1.22, .53, .6)),
 ("rolling up", 5, (4916, 5046), drift(1.0, 1.08, .52, .5)),
 ("tread", 4, (5134, 5238), drift(1.0, 1.06, .5, .55)),
 ("hub", 3, (5238, 5316), drift(1.06, 1.0, .5, .55)),
 ("on wheels", 4, (5372, 5476), ease(1.4, 3.4, 1.0, 1.14, .5, .42)),
 ("off", 3, (5572, 5650), drift(1.0, 1.0)),
 ("jump", 4, (5738, 5842), drift(1.0, 1.06, .45, .6)),
 ("wonderful", 3, (5848, 5926), drift(1.0, 1.10, .5, .5)),
 ("the sea", 8, (6253, 6461), drift(1.0, 1.04, .7, .4)),
 # 3  so it has to fly
 ("too far", 3, (6524, 6602), drift(1.0, 1.16, .5, .5)),
 ("an idea", 3, (6640, 6718), drift(1.0, 1.08, .52, .5)),
 ("let go", 7, (6868, 7050), drift(1.03, 1.0, .5, .6)),
 ("tyres off", 3, (7102, 7180), drift(1.0, 1.05, .5, .55)),
 ("longer", 4, (7180, 7284), drift(1.05, 1.0, .5, .55)),
 ("wings", 4, (7390, 7494), drift(1.08, 1.0, .5, .6)),
 ("thrust", 5, (7544, 7674), [(0, 1.0, .5, .55), (2.6, 1.09, .5, .55), (4.0, 1.0, .5, .5), (-1, 1.0, .5, .5)]),
 ("gone", 3, (7694, 7772), drift(1.0, 1.0)),
 ("flat out", 3, (7876, 7954), drift(1.0, 1.0)),
 ("through", 3, (7954, 8032), drift(1.0, 1.04, .5, .5)),
 ("land ends", 4, (8090, 8194), drift(1.0, 1.04, .5, .5)),
 ("dive", 3, (8362, 8440), drift(1.0, 1.20, .47, .6)),
 ("in", 3, (8452, 8530), drift(1.0, 1.08, .5, .65)),
 ("under", 3, (8572, 8650), drift(1.08, 1.0, .5, .5)),
 # 4  two wings, one bow
 ("bow", 4, (8782, 8886), drift(1.0, 1.08, .5, .5)),
 ("locks", 3, (8908, 8986), drift(1.08, 1.0, .4, .6)),
 ("light it", 3, (8990, 9068), drift(1.0, 1.08, .5, .5)),
 ("boost", 4, (9110, 9214), drift(1.0, 1.08, .5, .5)),
 ("out", 3, (9234, 9312), drift(1.0, 1.0)),
 ("land", 3, (9386, 9464), drift(1.0, 1.06, .55, .5)),
 # 5  the sea wants it back
 ("water leaves", 4, (9776, 9880), drift(1.0, 1.04, .5, .5)),
 ("where the sea was", 5, (9972, 10102), drift(1.0, 1.12, .5, .33)),
 ("in its eye", 3, (10116, 10194), ease(.5, 2.9, 1.0, 1.20, .50, .52)),
 ("run from it", 3, (10272, 10350), drift(1.0, 1.08, .5, .5)),
 ("shadow", 3, (10360, 10438), drift(1.0, 1.08, .5, .55)),
 ("shield", 3, (10468, 10546), drift(1.0, 1.0)),
 ("the hit", 5, (10556, 10686), [(0, 1.0, .6, .5), (.7, 1.0, .6, .5), (1.5, 1.10, .6, .5), (-1, 1.0, .55, .5)]),
 ("inside the wave", 2, (10708, 10760), drift(1.0, 1.06, .5, .5)),
 # 6  one petal
 ("dark", 4, (10820, 10924), drift(1.0, 1.10, .47, .45)),
 ("one petal", 5, (10980, 11110), [(0, 1.0, .55, .5), (2.4, 1.05, .52, .55), (-1, 1.20, .50, .55)]),
 ("heart", 5, (11134, 11264), drift(1.0, 1.08, .5, .5)),
 ("hull", 4, (11296, 11400), drift(1.0, 1.04, .5, .5)),
 ("legs", 3.5, (11444, 11535), drift(1.0, 1.05, .5, .5)),
 ("flower", 2.5, (11551, 11616), drift(1.0, 1.14, .5, .5)),
 ("the sea opens", 4, (11644, 11748), drift(1.0, 1.04, .55, .5)),
 ("foot", 3, (11762, 11840), drift(1.0, 1.0)),
 # 7  the giant
 ("not this time", 4, (12056, 12160), drift(1.0, 1.10, .5, .55)),
 ("wide open", 4, (12218, 12322), drift(1.0, 1.12, .5, .5)),
 ("thrust again", 3.5, (12338, 12429), drift(1.0, 1.05, .55, .5)),
 ("the sea divides", 4.5, (12437, 12554), drift(1.0, 1.08, .5, .6)),
 ("light", 3, (12624, 12702), drift(1.0, 1.08, .5, .5)),
 ("still in there", 5, (12706, 12836), drift(1.0, 1.0)),
 ("never ending", 6.5, (12870, 13039), drift(1.0, 1.04, .5, .5)),
]
# these shots fade in over the end of the one before (frames): the place or the time changes
MELT = {"world": 24, "sand": 26, "the sea": 26, "water leaves": 24, "one petal": 30, "never ending": 28}
# 'kick' (shot, film frame, strength): the frame jolts and the light jumps for an instant
KICK = [("slip", 1830, .25), ("tremor", 3574, .3), ("it hits", 4130, .4), ("down", 4262, .5), ("jump", 5802, .3), ("thrust", 7636, .65), ("in", 8478, .45), ("out", 9242, .3), ("the hit", 10578, .8), ("foot", 11806, .75), ("thrust again", 12371, .85)]
def build():
    out, n = [], 0
    for nm, beats, tape, zoom in S:
        k = int(round(beats * BEAT)); p = [(0, tape[0]), (1, tape[1])] if np.ndim(tape) == 1 else tape; p = np.array(p, float); c = PchipInterpolator(p[:, 0] * k, p[:, 1]) if len(p) > 2 else (lambda t, p=p, k=k: p[0, 1] + (p[1, 1] - p[0, 1]) * np.asarray(t) / k)
        z = np.array([(b if b >= 0 else beats, *r) for b, *r in zoom], float); z[:, 0] *= BEAT; out.append(dict(name=nm, a=n, n=k, tape=c, zoom=z)); n += k
    return out, n
SHOTS, TOTAL = build(); BY = {s["name"]: s for s in SHOTS}
def at(name, film):
    """second in the cut at which this film frame is on screen"""
    s = BY[name]; t = np.linspace(0, s["n"], 2000); return (s["a"] + np.interp(film, s["tape"](t), t)) / FPS
def zoom(s, t):
    z = s["zoom"]; i = int(np.clip(np.searchsorted(z[:, 0], t, "right") - 1, 0, len(z) - 2)); u = np.clip((t - z[i, 0]) / (z[i + 1, 0] - z[i, 0]), 0, 1)
    if len(z) > 2: u = u * u * (3 - 2 * u)
    q = z[i, 1:] + (z[i + 1, 1:] - z[i, 1:]) * u; return q
if __name__ == "__main__":
    own = lambda f: [q for q in I['shots'] if q[1] <= f < q[1] + q[2]][0]
    for i, s in enumerate(SHOTS):
        lo, hi = s["tape"](0), s["tape"](s["n"]); x = MELT.get(SHOTS[(i + 1) % len(SHOTS)]["name"], 0); hi += x * (hi - lo) / s["n"]; assert own(lo + 1e-6) == own(hi - 1e-3), ("leaves its shot", s["name"], lo, hi); assert .995 <= (hi - lo) / (s["n"] + x)  < 1.0001, s["name"]
    for nm, f, _ in KICK: assert BY[nm]["tape"](0) < f < BY[nm]["tape"](BY[nm]["n"]), nm
    print(TOTAL, TOTAL / FPS, "s,", len(SHOTS), "shots")
    for s in SHOTS: r = np.diff(s["tape"](np.arange(s["n"] + 1))); print(f"{s['a']/60:6.2f} {s['n']/60:5.2f}s  speed {r.min():.2f}-{r.max():.2f}  {s['name']}", "  <-- SLOW" * int(r.min() < .97))
