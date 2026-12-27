"""The rest of the film, three parts that are built side by side. A part that is not here yet is a blank of the right length."""
from .direct import *
F_, G_, H_ = 20., 18., 20.      # seconds on screen, fixed: 1200, 1080, 1200 frames, starting at 9566, 10766, 11846
def blank(name, sec):
    @shot(name, 0., sec, "void")
    def f(o, t, T_): raise RuntimeError(name + " is built elsewhere")
for n_, s_ in (("part F", F_), ("part G", G_), ("part H", H_)): blank(n_, s_)
