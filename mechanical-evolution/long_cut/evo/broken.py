"""After the first great wave: the sea stacks round the giant are broken off to stumps. The far ones stand, for scale.
In a shot: out["hide"] = broken.HIDE (hides the whole ones; the new mesh is static in flyland and must be hidden everywhere else: see AFTER)."""
import numpy as np
from . import shore as SH, worlds
from .worlds import P3, noise
from .parts import BASALT
GONE = ((-88., 2745., 21.), (-66., 2722., 7.), (-122., 2716., 12.), (-260., 2800., 34.)); HIDE = ("w_stacks",)
def build(world):
    if world != "flyland": return {}
    v, i = SH.dress()["stacks"]; v = v.copy(); x, z = v["p"][:, 0].astype(float), v["p"][:, 2].astype(float)
    for cx, cz, r in GONE:
        k = np.hypot(x - cx, z - cz) < r * 1.35 + 1.5; c = np.floor(P3(x[k] / 2.2, z[k] / 2.2, 0 * x[k]))      # every column snapped at its own height
        top = SH.SEA + 1.2 + 4.2 * np.clip(.5 + 1.3 * noise(c * .37 + 3.3), 0, 1) * np.clip(1.25 - np.hypot(x[k] - cx, z[k] - cz) / (r * 1.2), .15, 1); v["p"][k, 1] = np.minimum(v["p"][k, 1], top)
    return dict(stumps=((v, i), BASALT))
def add(o): o.add("stumps", np.eye(4))      # call in every shot after the first wave, together with hide=HIDE
