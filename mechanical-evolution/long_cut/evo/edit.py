"""The long cut. One line per shot: name, seconds on screen, and the shot's own clock as (screen second, story second) points.
A bare number of story seconds means the shot plays at an even pace from its start."""
from .direct import SHOTS
import numpy as np
from scipy.interpolate import PchipInterpolator
CUT = [("wake", 3.8, 3.0), ("first steps", 2.9, 2.2), ("the stone", 6.5, [(0, 100.), (1.45, 101.2), (4.3, 103.2), (6.5, 104.75)]), ("the gap", 1.8), ("the throw", 5.3, [(0, 104.9), (.95, 105.62), (1.3, 105.92), (5.3, 109.85)]), ("the world", 2.3), ("run", 2.7, 2.5), ("how deep", 2.8, 2.4), ("too wide", 3.3, [(0, 9.25), (1.75, 10.75), (3.3, 12.25)]),
    ("dread", 3.5), ("unlock", 5.0), ("telescopes", 2.4), ("reach", 2.42), ("don't look down", 2.4, 2.0), ("over", 1.9, 1.4), ("cross", 1.9, 1.55), ("relief", 3.2, 3.0), ("onward", 2.6),
    ("out on the sand", 2.4), ("tremor", 1.15, .80), ("what was that", 2.7), ("the wall", 2.6, 2.3), ("run for it", 2.7, 2.65), ("it hits", 1.5, 1.45), ("into the dune", 4.4, 4.1), ("distress", 5.6), ("rolling up", 4.4, 3.75), ("the wheel", 4.5, 4.1), ("on wheels", 3.55, [(0, 7.45), (.5, 8.15), (1.2, 8.9), (3.55, 11.4)]), ("setting off", 2.45), ("the golden flower", 2.75, 2.38), ("wheels are wonderful", 2.1, 2.0), ("the last dune", 2.8, 2.7), ("how far", 5.4), ("too far", 2.6), ("an idea on the wind", 2.6), ("the wheels let go", 4.7, 4.55), ("the arms reach out", 4.3), ("wings", 3.3, 3.4), ("thrust", 2.7, 2.6), ("gone", 2.25), ("flat out", 2.4), ("through the wheel", 1.8), ("where the land ends", 2.4), ("a long way down", 2.4), ("let go", 1.55), ("in", 1.72),
    ("under", 2.2), ("two wings, one bow", 3.5), ("it holds", 1.7), ("light it", 1.3), ("boost", 2.6), ("out", 1.8), ("land", 3.9),
    # F: the wave
    ("shake it off", 3.0), ("the water leaves", 2.9, 2.56), ("where the sea was", 3.1), ("in its eye", 1.5), ("run from it", 2.6), ("the shadow", 1.45), ("the shield", 1.8), ("the hit", 2.5, [(0, 16.35), (.95, 17.30), (1.5, 17.97), (2.5, 19.25)]), ("inside the wave", 1.15, 1.15),
    # G: the rebuild
    ("the dark", 3.2), ("one petal", 2.6), ("the heart", 2.6), ("the boat, the wheels", 2.3), ("long legs, wings", 2.3), ("the flower opens", 1.2), ("the sea opens", 2.2), ("the foot", 1.6),
    # H: the giant
    ("it stands", 2.9), ("not this time", 2.4), ("wide open", 2.8), ("thrust again", 1.7), ("the sea divides", 3.1), ("light on its face", 1.4), ("still in there", 2.7), ("evolution, never ending", 3.0)]


def build(fps=60):
    by = {q["name"]: q for q in SHOTS}; out = []; n = 0
    for name, sec, *w in CUT:
        q = by[name]; k = round(sec * fps); w = w[0] if w else q["b"] - q["a"]; p = np.array([(0, q["a"]), (sec, q["a"] + w)] if np.ndim(w) == 0 else w, float)
        c = PchipInterpolator(p[:, 0], p[:, 1], extrapolate=True); out.append(dict(name=name, a=n / fps, b=(n + k) / fps, world=q["world"], fn=q["fn"], clock=c, src=q["a"])); n += k
    return out, n / fps
FILM, LENGTH = [], 0.
