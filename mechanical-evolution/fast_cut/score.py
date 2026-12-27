"""Music and sound of the fast cut, all synthesised with the film's own instruments and locked to the edit: 138.5 bpm, D minor.
The call D A G E is the creature: a music box when it is small, horns when it is large."""
import sys, os, wave, importlib.util, numpy as np
import edl
import instruments as A
SR = A.SR; LEN = edl.TOTAL / 60; A.N = int(SR * (LEN + 1)); B = edl.BEAT / 60
P, tt, lp, hp, bp, noise, drum, boom, metal, servo, slide, ratchet, box, harp, ens, horns, curve = (getattr(A, k) for k in "P tt lp hp bp noise drum boom metal servo slide ratchet box harp ensemble horns curve".split())
at = edl.at; b0 = lambda n: edl.BY[n]['a'] / edl.BEAT; st = lambda n: edl.BY[n]['a'] / 60; ln = lambda n: edl.BY[n]['n'] / 60; T = lambda b: b * B
M, C, D, F, W, L = (A.Bus() for _ in range(6))      # strings brass choir | box harp | drums | hits | air water fire | low end
rng = np.random.default_rng(7)
_c = {}
def cache(k, f):
    if k not in _c: _c[k] = f()
    return _c[k]
# ---- players
def stac(b, n, g, br=1.3): M.add(T(b), cache(('s', n, br), lambda: ens(P(n), .17, br, .006, .11, 4, kind='string')), g, 0)
def chord(b, ns, beats, g, kind='string', br=1., a=.05, r=.25): [M.add(T(b), ens(P(n), beats * B + r * .6, br, a, r, kind=kind), g) for n in ns.split()]
def horn(b, n, beats, g, pw=1.2): M.add(T(b), horns(P(n), beats * B + .12, .05, .2, pw), g); M.add(T(b), horns(P(n) - 12, beats * B + .12, .05, .2, .9), g * .6)
def bx(b, n, g, d=2.4): C.add(T(b), box(P(n), d), g, .12)
def hp_(b, n, g): C.add(T(b), cache(('h', n), lambda: harp(P(n), 1.1)), g, .5 * np.sin(b * 2.1))
def ost(b, beats, pat, g0, g1, step=.5, f=stac, **k):
    n = int(round(beats / step)); [f(b + i * step, pat[i % len(pat)], (g0 + (g1 - g0) * i / max(n - 1, 1)) * (1.2 if i % int(1 / step) == 0 else .85), **k) for i in range(n)]
kick = lambda b, g=.7: D.add(T(b), cache('k', lambda: drum(50, 1., 1.1)), g)
def tom(b, f, g): D.add(T(b), cache(('t', f), lambda: drum(f, .7, .9)), g, .4 * np.sin(f))
def snare(b, g): D.add(T(b), cache('sn', lambda: np.tanh(drum(150, .4, 1.2)[:int(.4 * SR)] * .5 + (hp(noise(.4), 900) * np.exp(-tt(.4) / .075)) * 2.4)), g, .06)
def hat(b, g): D.add(T(b), cache('hh', lambda: hp(noise(.07), 7000) * np.exp(-tt(.07) / .014) * 1.6), g, .25)
def big(t, g=1., f=34.): L.add(t, cache(('bo', f), lambda: boom(3.4, f)), g); D.add(t, cache('bd', lambda: drum(42, 2.2, 1.3)), g * .8)
def crash(t, g=.3, d=1.8): W.add(t, np.stack([hp(noise(d, .15), 2500) * np.exp(-tt(d) / (d * .22)) for _ in (0, 1)]), g)
def groove(b, beats, g=1., half=False, hats=True):
    for i in range(int(beats * 4)):
        x = b + i / 4; q = i % 16
        if half: q in (0, 6, 10) and kick(x, .8 * g); q == 8 and snare(x, .42 * g); q in (3, 7, 11, 13, 14, 15) and tom(x, (92, 80, 70)[i % 3], .22 * g)
        else: q in (0, 3, 6, 8, 11) and kick(x, .62 * g); q in (4, 12) and snare(x, .32 * g); q % 2 and tom(x, 96 if q % 4 == 1 else 84, .13 * g)
        if hats and i % 2 == 0: hat(x, .22 * g * (1 if i % 4 else .6))
def riser(a, b, g, lo=200, hi=6000):
    d = b - a; t = tt(d); u = t / d; W.add(a, np.stack([A.sweepband(noise(d, .1), lo * (hi / lo) ** (u ** 1.3), 1.6) * u ** 2.2 for _ in (0, 1)]), g)
def whoosh(t, g=.3, d=.34, lo=350, hi=3200, pan=0.): W.add(t - d * .62, A.sweepband(noise(d, .1), np.where(tt(d) < d * .62, lo * (hi / lo) ** (tt(d) / (d * .62)), hi * (lo / hi) ** ((tt(d) - d * .62) / d)), 1.5) * np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** 1.6 * 2.2, g, pan)
def bed(a, d, f0, f1, col, g, fi=.08, fo=.12, mod=0.):
    t = tt(d); y = np.stack([bp(noise(d, col), f0, f1) for _ in (0, 1)]); e = np.clip(t / fi, 0, 1) * np.clip((d - t) / fo, 0, 1); e = e * (1 + mod * np.sin(2 * np.pi * 11 * t) * np.sin(2 * np.pi * 1.7 * t)); W.add(a, y * e, g)
def jet(a, d, g, fi=.05): t = tt(d); bed(a, d, 60, 900, .55, g * 1.5, fi, .15, .35); bed(a, d, 900, 5200, .1, g * .45, fi, .1, .2)
def clk(t, s, g, pan=0.): F.add(t, metal(s, hard=1.1), g, pan)
def run_of(t, d, n, s0, s1, g): [F.add(t + d * (i / max(n - 1, 1)), metal(s0 + (s1 - s0) * i / max(n - 1, 1), seed=i), g, .6 * (-1) ** i) for i in range(n)]
def shot(nm): return st(nm), ln(nm)

def music():
    b = b0; W_ = lambda s: s.split()
    # 1. small: a music box alone, then a clock, then a harp that learns to walk. Room between the notes.
    for i, n in enumerate(W_("D6 A6 G6 E6")): bx(3 + i * 1.5, n, .30, 3.2)
    t = b("steps"); chord(t, "D3 A3", 5, .07, br=.6, a=.8, r=.6); ost(t, 5, W_("D4 A4 G4 E4 D5 A4 G4 E4"), .16, .22, 1., hp_); [hat(t + i, .08) for i in range(5)]
    t = b("grip"); chord(t, "Bb2 F3 D4", 6, .08, br=.6, a=.7, r=.5); chord(t + 6, "C3 G3 E4", 6, .09, br=.7, a=.6, r=.5); ost(t, 12, W_("Bb3 F4 D4 A4 C4 G4 E4 A4"), .20, .27, 1., hp_); ost(t + 6, 6, W_("D5 G4 E5 G4"), .10, .16, .5, hp_); [bx(t + 7 + i * 1.25, n, .20, 2.6) for i, n in enumerate(W_("D6 A6 G6 E6"))]
    t = b("gap"); chord(t, "G2 D3 Bb3", 3, .11, br=.7, a=.3, r=.3); bx(t + .5, "D6", .16); bx(t + 1.5, "Bb5", .16)
    t = b("throw"); chord(t, "D3 A3 D4", 1.8, .10, a=.4, r=.1); [hp_(t + 2. + i * .32, n, .22 - .005 * i) for i, n in enumerate(W_("D6 C6 A5 G5 F5 E5 D5 C5 A4 G4 F4 E4 D4 C4 A3 G3"))]; M.add(T(t + 5), ens(P("D2"), 4 * B, .6, 1., .6, kind='string'), .14)
    t = b("world"); chord(t, "F2 C3 A3 E4", 4, .12, br=.8, a=.35, r=.6); ost(t, 4, W_("A4 E5 C5 E5"), .16, .20, .5, hp_); bx(t + 1, "A6", .15); bx(t + 2.5, "G6", .15)
    t = b("edge"); chord(t, "D2 A2", 7, .12, br=.6, a=.3, r=.1); chord(t + 3, "Eb3 A3", 4, .07, br=.6, a=1., r=.1); [L.add(T(t + i), drum(46, .9, .4), .22 + .02 * i) for i in range(7)]; ost(t, 3, W_("D4 A4 G4 E4"), .20, .16, .5, hp_); bx(t + 4.5, "E6", .16)
    t = b("slip"); chord(t, "D3 Eb3 A3", 1.1, .12, br=1.1, a=.04, r=.05); [stac(t + 1.25 + i / 2.5, n, .27, 1.3) for i, n in enumerate(W_("A4 F4 D4 A3"))]
    t = b("dread"); [L.add(T(t + x + y), drum(44, .8, .2), g) for y in (0, 1, 2, 3) for x, g in ((0., .55), (.3, .38))]; M.add(T(t), ens(P("A5"), 4 * B, .7, 1., .05, kind='string'), .06); chord(t + 2, "D2 Eb3", 2, .10, a=.7, r=.05)
    # it becomes a machine: the pulse starts
    t = b("shell one"); n_ = b("relief") - t; big(T(t), .45); ost(t, n_, W_("D3 A3 G3 E3 D3 A3 F3 A3"), .22, .34, .5); ost(t + 9, n_ - 9, W_("D4 A3 G3 A3"), .10, .20, .25); groove(t, 3, .45); groove(t + 3, n_ - 3, .75); chord(t, "D2 D3", 5, .14, br=.8, a=.05); chord(t + 5, "Bb1 F2 D3", 4, .13, a=.1)
    t = b("reach"); chord(t, "Bb1 Bb2 F3 D4", 5, .16, a=.08); [horn(t + x, n, d, .30) for x, n, d in ((0, "D3", 1.25), (1.25, "A3", 1.25), (2.5, "G3", 1.25), (3.75, "E3", 1.25))]; chord(t + 5, "G2 D3 Bb3", 3, .14); chord(t + 8, "C2 G2 E3 C4 G4", 2, .16, br=1.1); chord(t + 10, "A2 E3 C#4 A4", 2, .15, br=1.2)
    # 2. breath, then the storm
    t = b("relief"); chord(t, "F2 C3 A3 E4", 4, .12, br=.7, a=.15, r=.6); [bx(t + x, n, .2, 2.4) for x, n in ((.5, "A5"), (1.5, "G5"), (2.5, "E5"))]
    t = b("sand"); chord(t, "D2 A2 D3", 3, .09, br=.7, a=.3); ost(t, 3, W_("D3 A3 D3 G3"), .15, .17); [kick(t + i, .32) for i in range(3)]; big(at("tremor", 3574), .7)
    t = b("what was that"); chord(t, "D2 Eb2 A2", 3, .17, br=1., a=.8, r=.03); M.add(T(t), ens(P("Eb5"), 3 * B, 1.1, 1., .03, kind='string'), .08)
    t = b("the wall"); big(T(t), .85, 30.); chord(t, "D1 D2 A2 Eb3", 4, .18, br=1.1, a=.06); horn(t, "D2", 2, .46); horn(t + 2, "Eb2", 2, .48); groove(t, 4, .6, half=True, hats=False); ost(t, 4, W_("D3 Eb3 D3 A2"), .20, .32, .5)
    t = b("run"); groove(t, 5, .85); ost(t, 5, W_("D3 Eb3 D3 A2"), .24, .40, .25); horn(t, "D3", 1.5, .42); horn(t + 1.5, "Ab2", 1.5, .45); big(at("it hits", 4130), .9); chord(b("it hits"), "D1 D2 Ab2", 2, .20, br=1.3, a=.03, r=.1); big(at("down", 4262), 1., 30.)
    t = b("down"); M.add(T(t), ens(P("D3"), 4 * B, .8, .05, 1., kind='string'), .10); chord(t + 1, "D2 A2", 3, .09, br=.6, a=.05, r=.8)
    t = b("buried"); chord(t, "D3 A3 D4", 4, .06, br=.5, a=.5, r=.5); [bx(t + .75 + i, n, .24, 2.6) for i, n in enumerate(W_("D5 A5 G5"))]
    t = b("rolling up"); N_ = b("off") - t; ost(t, N_, W_("D3 A3 G3 E3 F3 A3 G3 E3"), .14, .34, .5); ost(t + 5, N_ - 5, W_("D4 A4 G4 E4"), .08, .18, .25); ost(t, N_, W_("D4 A4 G4 E4"), .12, .2, 1., hp_); [kick(t + i, .28 + .025 * i) for i in range(int(N_))]; [tom(t + 5 + i / 2, 84, .11 + .009 * i) for i in range(int((N_ - 5) * 2))]
    for a_, c, d in ((0, "D2 A2", 5), (5, "Bb1 F2 D3", 4), (9, "G1 D2 Bb2 G3", 3), (12, "C2 G2 E3 C4", 4)): chord(t + a_, c, d, .10 + .005 * a_, a=.25)
    [snare(t + N_ - 1 + i / 4, .10 + .05 * i) for i in range(4)]
    # driving
    t = b("off"); N_ = b("the sea") - t; big(T(t), .65); groove(t, N_, .95); [chord(t + a_, c, d, .16, br=1.1, a=.04) for a_, c, d in ((0, "D2 A2 F3 D4", 3), (3, "Bb1 F2 D3 Bb3 D4", 4), (7, "F2 C3 A3 C4 F4", 3))]; ost(t, N_, W_("D4 A3 G3 E3 F3 A3 G3 A3"), .26, .32, .25); [horn(t + x, n, d, .34) for x, n, d in ((3, "D3", 1), (4, "A3", 1), (5, "G3", 1), (6, "E3", 1), (7, "F3", 1.5), (8.5, "G3", 1.5))]
    t = b("the sea"); chord(t, "C2 G2 E3 C4 G4", 3, .15, br=1.1, a=.1, r=.4); chord(t + 3, "Bb1 F2 D3 A3 D4", 2, .15, a=.2, r=.4); chord(t + 5, "G1 D2 B2 G3 D4 A4", 3, .17, br=1.2, a=.4, r=1.); chord(t + 3, "D4 A4 B4", 5, .13, kind='choir', a=1.3, r=1.); ost(t, 5, W_("D4 A3 G3 A3"), .28, .14, .25); groove(t, 4, .8)
    # 3. an idea, then flight
    t = b("too far"); M.add(T(t), ens(P("D3"), 6 * B, .5, .4, .5, kind='string'), .10); M.add(T(t), ens(P("A2"), 6 * B, .5, .4, .5, kind='string'), .09); [bx(t + 2.5 + i * .85, n, .28, 2.4) for i, n in enumerate(W_("D6 A6 G6 E6"))]
    t = b("let go"); N_ = b("thrust") - t; ost(t, N_, W_("D3 A3 G3 E3 D3 B3 A3 G3"), .16, .36, .5); ost(t + 7, N_ - 7, W_("D3 A3 G3 E3 D3 B3 A3 G3"), .10, .30, .25); ost(t, N_, W_("D4 A4 G4 E4 D5 B4 A4 G4"), .16, .26, .5, hp_); [kick(t + i, .30 + .02 * i) for i in range(int(N_))]; [tom(t + 7 + i / 2, (84, 96)[i % 2], .12 + .008 * i) for i in range(int((N_ - 7) * 2))]
    for i, (a_, c, d) in enumerate(((0, "D2 A2 D3", 4), (4, "G2 D3 B3", 3), (7, "Bb1 F2 D3 F3", 3), (10, "F2 C3 A3", 4), (14, "C2 G2 E3 G3", 4))): chord(t + a_, c, d, .12 + .012 * i, a=.35, br=.85 + .07 * i)
    chord(t + 14, "C4 E4 G4 D5", 4, .13, kind='choir', a=1.2, r=.1); [horn(t + 10 + i * 2, n, 2, .27 + .03 * i) for i, n in enumerate(W_("D3 A3 G3 E3"))]
    t = b("thrust"); up = at("thrust", 7636) / B; chord(t, "A1 A2 E3", up - t - .15, .19, br=1.2, a=.08, r=.03); M.add(T(t), ens(P("A4"), (up - t - .15) * B, 1.2, 1., .03, kind='string'), .11); [snare(up - .25 - i / 4, .30 - .022 * i) for i in range(int((up - t) * 4) - 1) if i < 12]
    big(T(up), 1.2); crash(T(up), .33, 2.6); e = b("gone") - up; chord(up, "D1 D2 A2 D3 F#3 A3 D4", e, .17, br=1.3, a=.03); chord(up, "D4 F#4 A4", e, .12, kind='choir', a=.12)
    t = b("gone"); N_ = b("dive") - t; prog = ((0, "Bb1 F2 D3 Bb3 F4", 3), (3, "C2 G2 E3 C4 G4", 3), (6, "D2 A2 F#3 D4 A4", 3), (9, "G1 D2 B2 G3 B4", 2), (11, "C2 G2 E3 G4 C5", N_ - 11))
    for a_, c, d in prog: chord(t + a_, c, d, .155, br=1.2, a=.04); chord(t + a_, " ".join(c.split()[-2:]), d, .10, kind='choir', a=.1); crash(T(t + a_), .13)
    groove(t, N_, 1.); ost(t, N_, W_("D4 A3 G3 A3 D4 B3 A3 G3"), .28, .32, .25); [horn(t + x, n, d, .40) for x, n, d in ((0, "D3", 1.5), (1.5, "A3", 1.5), (3, "G3", 1.5), (4.5, "E3", 1.5), (6, "D3", 1), (7, "A3", 2), (9, "B3", 2), (11, "C4", N_ - 11))]
    t = b("dive"); up = at("in", 8478) / B; chord(t, "E3 G3 B3 D4", up - t, .10, kind='choir', a=.2, r=.1); [stac(t + i / 3, n, .28, 1.4) for i, n in enumerate(W_("D5 C5 A4 G4 E4 D4 C4 A3 G3 E3 D3"))]; [tom(t + i / 3, 110 - 5 * i, .14 + .028 * i) for i in range(11)]; big(T(up), 1., 30.)
    # 4. under water the band plays on behind glass; it comes out with the boat
    t = b("under"); N_ = b("out") - t; k = b("boost") - t; ost(t, N_, W_("D3 A3 G3 E3 F3 A3 G3 E3"), .22, .40, .5); ost(t + k - 3, N_ - k + 3, W_("D4 A3 G3 E3"), .14, .30, .25); [kick(t + i, .45) for i in range(int(k))]; groove(b("boost"), 4, 1.); [chord(t + i, c, d, .14, a=.35) for i, c, d in ((0, "D2 A2 F3 C4", 3), (3, "Bb1 F2 D3 A3", 4), (7, "G1 D2 Bb2 G3", 3), (10, "C2 G2 E3 C4", 3), (k, "A1 E2 C#3 A3 E4", 4))]; chord(t, "A4 D5", 10, .08, kind='choir', a=1.); [horn(b("boost") + i, n, 1, .34) for i, n in enumerate(W_("D3 A3 G3 E3"))]
    t = b("out"); up = at("out", 9242) / B; big(T(up), .9); chord(up, "D2 A2 F#3 D4 A4", 3.2, .18, br=1.3, a=.04, r=.5); chord(up, "F#4 A4 D5", 3.2, .13, kind='choir', a=.08, r=.5); groove(t, 3, .9); ost(t, 4, W_("D4 A3 F#3 A3"), .30, .18, .25); horn(t, "A3", 1.5, .36); horn(t + 1.5, "D4", 2, .36); chord(t + 3.4, "G2 D3 B3 E4", 5.5, .11, a=.4, r=1.); [bx(t + 4 + i, n, .2, 2.8) for i, n in enumerate(W_("D6 A6 G6 E6"))]
    # 5. the sea steps back
    t = b("water leaves"); e = b("the hit"); s_ = b("where the sea was"); M.add(T(t + 1), ens(P("E5"), 8 * B, .6, 1.8, .3, kind='string'), .05); M.add(T(t + 2), ens(P("F5"), 7 * B, .6, 2., .3, kind='string'), .04)
    dr = lambda n, a_, z_, g: M.add(T(a_), ens(P(n), (z_ - a_) * B, 1.2, r=.03, kind='string', swell=lambda u: u ** 1.6), g); [dr(n, s_, e, g) for n, g in (("D2", .26), ("Eb2", .16), ("A2", .18), ("D3", .12), ("Ab3", .11))]; [hat(s_ + i / 2, .07 + .01 * i) for i in range(16)]; [L.add(T(s_ + i), drum(44, .9, .25), .32 + .05 * i) for i in range(8)]
    t = b("run from it"); N_ = e - t; ost(t, N_, W_("D3 Eb3 D3 A2 D3 F3 Eb3 D3"), .22, .46, .25); groove(t, N_ - 1, .9); [horn(t + x, n, d, .42 + .02 * x) for x, n, d in ((0, "D2", 2), (2, "Eb2", 2), (4, "F2", 1.5), (5.5, "Ab2", 1.5), (7, "A2", N_ - 7))]; [snare(e - 1 + i / 6, .14 + .05 * i) for i in range(6)]; riser(T(t), T(e), .75, 150, 5000)
    h = at("the hit", 10578); big(h, 1.5, 28.); crash(h, .38, 3.2); chord(h / B, "D1 D2 Eb2 A2", 3.6, .20, br=1.1, a=.01, r=1.4); [L.add(h + x, boom(2.4, 30), g) for x, g in ((.65, .4), (1.25, .35))]
    # 6. nothing. then one petal
    t = b("dark"); L.add(T(t), lp(ens(P("D2"), 8.5 * B, .4, 1.2, .8, kind='choir')[0], 300), .5); [bx(t + x, n, .22, 3.4) for x, n in ((1.2, "D5"), (3., "A5"), (5.2, "G5"))]
    lit = at("one petal", 11088); [bx(lit / B + i * .14, n, .20 - .02 * i, 2.6) for i, n in enumerate(W_("E5 A5 D6"))]; big(lit, .65, 40.); chord(lit / B, "D2 A2 D3 F3", 2, .13, a=.08, r=.6); chord(lit / B, "D4 A4", 2, .08, kind='choir', a=.4, r=.6)
    t = b("heart"); N_ = b("the sea opens") - t; ost(t, N_, W_("D3 A3 G3 E3 F3 A3 G3 E3"), .18, .42, .5); ost(t + 5, N_ - 5, W_("D3 A3 G3 E3"), .12, .36, .25); [kick(t + i, .50 + .02 * i) for i in range(int(N_))]; [kick(t + i + .35, .28) for i in range(5)]; groove(t + 5, N_ - 5, .8); [chord(t + a_, c, d, .13 + .009 * a_, a=.15, br=1 + .025 * a_) for a_, c, d in ((0, "D2 A2 F3", 5), (5, "Bb1 F2 D3 F3", 4), (9, "C2 G2 E3 G3 C4", 3.5), (12.5, "A1 E2 A2 C#4 E4 A4", 2.5))]; [horn(t + a_, n, d, .22 + .015 * a_) for a_, n, d in ((5, "D3", 2), (7, "A3", 2), (9, "G3", 2), (11, "E3", 1.5), (12.5, "A3", 2.5))]; chord(t + 12.5, "E4 A4 C#5", 2.5, .14, kind='choir', a=.6, r=.1); [snare(t + N_ - 1.5 + i / 4, .1 + .045 * i) for i in range(6)]
    t = b("the sea opens"); up = at("the sea opens", 11690) / B; chord(t, "D1 D2 A2", up - t, .17, br=.8, a=.4, r=.05); riser(T(t), T(up), .8, 120, 3000); [tom(t + (up - t) * (1 - (1 - i / 7) ** 1.4), 60, .2 + .07 * i) for i in range(8)]
    big(T(up), 1.2, 30.); crash(T(up), .3, 3.); e = b("not this time"); chord(up, "D1 D2 A2 D3 F3 A3 D4", e - up, .17, br=1.3, a=.05); chord(up, "D4 F4 A4 D5", e - up, .13, kind='choir', a=.15); horn(up, "D3", (e - up) * .4, .50, 1.4); horn(up + (e - up) * .4, "A3", (e - up) * .6, .50, 1.4); big(at("foot", 11806), 1.4, 27.)
    # 7. the call, sixteen times larger
    t = b("not this time"); groove(t, 8, 1.15, half=True, hats=False); ost(t, 8, W_("D3 A3 G3 E3"), .32, .44, .5)
    for a_, c in ((0, "D1 D2 A2 F3 D4"), (2, "Bb0 Bb1 F2 D3 Bb3"), (4, "G1 G2 D3 Bb3 G4"), (6, "A1 A2 E3 C#4 A4")): chord(t + a_, c, 2, .175, br=1.25, a=.05); chord(t + a_, " ".join(c.split()[-2:]), 2, .13, kind='choir', a=.12); big(T(t + a_), .55, 32.)
    [horn(t + x, n, d, .52, 1.4) for x, n, d in ((0, "D3", 1), (1, "A3", 1), (2, "G3", 1), (3, "E3", 1), (4, "D3", 1), (5, "A3", 1), (6, "C#4", 2))]
    t = b("thrust again"); sl = at("thrust again", 12371) / B; chord(t, "A1 A2 E3 A3", sl - t - .2, .20, br=1.3, a=.03, r=.02); riser(T(t), T(sl) - .04, 1., 200, 8000); [snare(t + i / 6, .12 + .05 * i) for i in range(int((sl - t - .3) * 6))]
    e = b("light"); big(T(sl), 1.6, 28.); crash(T(sl), .5, 3.2); Q = (e - sl) / 4
    for i, c in enumerate(("D1 D2 A2 F#3 D4 A4", "G1 G2 D3 B3 G4", "Bb1 Bb2 F3 D4 Bb4", "C2 C3 G3 E4 C5")): chord(sl + i * Q, c, Q, .185, br=1.35, a=.03); chord(sl + i * Q, " ".join(c.split()[-3:]), Q, .15, kind='choir', a=.08); horn(sl + i * Q, "D3 A3 D4 E4".split()[i], Q, .58, 1.5); i and big(T(sl + i * Q), .7, 34.); crash(T(sl + i * Q), .18)
    groove(sl, e - sl - .25, 1.1, half=True); ost(sl, e - sl - .25, W_("D4 A3 F#3 A3 D4 B3 A3 G3"), .34, .40, .25)
    chord(e, "D1 D2 A2 D3 F#3 A3 D4", 3, .16, br=1.1, a=.04, r=1.6); chord(e, "D4 F#4 A4", 3, .13, kind='choir', a=.12, r=1.6); big(T(e), .95, 32.)
    t = b("still in there"); M.add(T(t + .5), lp(ens(P("D3"), 10.5 * B, .5, 1.5, 2., kind='string'), 1200), .13); M.add(T(t + .5), lp(ens(P("A3"), 10.5 * B, .5, 1.8, 2., kind='string'), 1200), .10); [bx(t + 1.2 + i * 1.05, n, .34, 3.) for i, n in enumerate(W_("D6 A6 G6 E6"))]
    t = b("never ending"); chord(t, "G2 D3 B3 F#4", 2.5, .09, br=.7, a=.6, r=.8); chord(t + 2.5, "D2 A2 F#3 E4 A4", 3.6, .10, br=.7, a=.5, r=1.6); [bx(t + x, n, .32, 3.2) for x, n in ((.5, "D5"), (1.4, "A5"), (2.3, "G5"), (3.2, "E5"), (4.3, "D6"))]

def sound():
    # wind of the place, all the way, where the place is
    a = 0; bed(0, st("relief") + ln("relief"), 180, 1400, .5, .045, .5, .3, .4)
    F.add(at("wake", 84), slide(.22, 900, 2600, 3), .35); clk(at("wake", 134), 1.6, .35); clk(at("wake", 160), 1.4, .3); F.add(at("wake", 164), servo(.3, 700, 1500), .3)
    [clk(at("steps", 272 + 14 * i), 2.2 + .4 * (i % 2), .30, .3 * (-1) ** i) for i in range(9)]; [F.add(at("steps", 272 + 14 * i) + .02, A.crunch(.09, 2400, 14), .18) for i in range(9)]; whoosh(st("world"), .22, .5)
    F.add(at("grip", 434), servo(.35, 500, 900), .3); [clk(at("grip", 452 + 4 * i), 1.8 - .2 * i, .4, .2) for i in range(4)]; F.add(at("grip", 454), A.crunch(.16, 1500, 30), .5); F.add(at("stone", 690), servo(.45, 350, 900), .28); F.add(at("grip", 505), servo(.5, 300, 600), .2); whoosh(st("gap") + .1, .22, .5)
    F.add(at("throw", 950), servo(.3, 300, 1400), .35); whoosh(at("throw", 982), .55, .4, 500, 5000); [(F.add(at("throw", f), A.crunch(.12, 1100, 26), .55 * g), F.add(at("throw", f), metal(5, dull=1.), .35 * g)) for f, g in ((1108, 1.), (1142, .8), (1168, .6))]
    F.add(st("edge"), A.crunch(.2, 2200, 30), .35); F.add(at("deep", 1640), A.crunch(.4, 2600, 40), .25); t = at("slip", 1822); F.add(t, A.crunch(.5, 1000, 90), .9); whoosh(t + .15, .5, .5, 1800, 300); F.add(t + .2, metal(12, hard=1.3), .5); L.add(t, boom(1.2, 48), .5)
    for t in (at("shell one", 2154), at("shell two", 2270)): F.add(t, metal(9, hard=1.4), .6); F.add(t + .05, servo(.32, 400, 1300), .36); whoosh(t + .18, .25, .36)
    F.add(at("shell one", 2190), servo(.6, 260, 520), .2)
    F.add(st("telescopes"), slide(.45, 500, 2600, 3), .5); F.add(st("telescopes"), ratchet(.5, 40, 90, 3), .35); [clk(st("telescopes") + x, s, .55, p) for x, s, p in ((.16, 5, -.3), (.34, 7, .3), (.52, 12, 0))]
    F.add(st("reach"), servo(.8, 200, 620), .45); [clk(st("reach") + x, s, .5, p) for x, s, p in ((.5, 9, -.5), (.86, 14, .5))]; [(clk(st(n) + x, 11, .4, p)) for n, x, p in (("across", .08, .5), ("across", .62, -.5), ("across", 1.2, .4))]; F.add(st("relief") + .2, slide(.45, 2600, 700, 1.4), .4)
    # storm
    [clk(st("sand") + .1 + .24 * i, 10, .22, .4 * (-1) ** i) for i in range(3)]; F.add(at("tremor", 3574), A.crunch(.25, 900, 50), .7); whoosh(st("what was that") + .1, .4, .3); a = st("what was that"); z = st("rolling up")
    t = tt(z - a); e = curve(t, (0, .10), (.7, .35), (1.9, .7), (at("it hits", 4130) - a, 1.5), (st("down") - a + .6, 1.2), (st("buried") - a, .35), (z - a, .12)); W.add(a, np.stack([bp(noise(z - a, .6), 60, 1900) + .35 * bp(noise(z - a, .1), 2000, 7000) for _ in (0, 1)]) * e, .85); [clk(st("run") + .05 + .17 * i, 9, .3, .5 * (-1) ** i) for i in range(9)]; t = at("down", 4262); F.add(t, metal(40, hard=1.4), .6); F.add(t, A.crunch(.5, 700, 120), .9); F.add(st("buried") + .35, servo(.25, 900, 500), .25)
    # wheels
    a, d = shot("rolling up"); F.add(a, lp(ratchet(d - .1, 16, 70, 5), 6000), .20); F.add(a, servo(d, 140, 460), .4); a, d = shot("tread"); run_of(a + .08, d - .2, 9, 14, 7, .45); F.add(a + d - .06, metal(30, hard=1.5), .7); whoosh(st("hub") + .1, .4, .4); a, d = shot("on wheels"); F.add(a, servo(d * .8, 110, 330), .5); [clk(a + x, s, .55, p) for x, s, p in ((.36, 24, -.4), (.62, 14, .5), (.70, 14, -.5))]
    a = st("off"); z = at("jump", 5742); land = at("jump", 5802); mot = lambda s, d, f0, f1, g: F.add(s, servo(d, f0, f1, 1., .5), g); mot(a, z - a + .1, 90, 260, .75); mot(z, land - z, 250, 330, .5); mot(land, st("the sea") + .8 - land, 170, 300, .7); bed(a, z - a, 150, 1800, .5, .30); bed(land, st("the sea") + .5 - land, 150, 1800, .5, .28); whoosh((z + land) / 2, .4, .7, 300, 2000); F.add(land, A.crunch(.3, 900, 60), .9); F.add(land, metal(34, dull=.4), .5); L.add(land, boom(1.4, 44), .7)
    a, d = shot("the sea"); [whoosh(at("the sea", f), .5, .3, 300, 2600, p) for f, p in ((6300, -.7), (6345, .7), (6405, .8))]; W.add(a + .3, np.stack([bp(noise(d - .1, .4), 200, 3500) for _ in (0, 1)]) * np.linspace(0, 1, A.n_(d - .1)) ** 2, .45); F.add(st("too far") + .15, servo(.35, 900, 600), .25)
    # wings
    a, d = shot("let go"); F.add(a, ratchet(.6, 60, 18, 6), .45); F.add(a + .4, servo(1.9, 160, 420), .4); [clk(a + x, s, .5) for x, s in ((.15, 12), (1.0, 26), (2.0, 20))]; a, d = shot("tyres off"); run_of(at('tyres off', 7114), .7, 8, 9, 16, .42); a, d = shot("longer"); F.add(a, slide(d, 380, 2400, 3), .5); run_of(a + .1, d - .15, 9, 7, 3, .32); a, d = shot("wings")
    for f, g in ((7398, .6), (7440, .8), (7478, .7)): whoosh(at("wings", f), g, .55, 120, 900); run_of(at("wings", f) - .1, .2, 6, 3, 5, .12)
    a = st("thrust"); up = at("thrust", 7636); W.add(a, np.stack([bp(noise(up - a, .5), 60, 1600)] * 2) * np.linspace(.25, 1, A.n_(up - a)) ** 1.5, .7); L.add(up - .02, boom(3., 30, 2.2), .8); jet(up, st("gone") - up, .8, .01); F.add(up, A.crunch(.6, 800, 120), .7); whoosh(st("gone") + .1, .7, .4, 300, 4000, .3)
    a = st("gone"); z = at("in", 8476); jet(a, .7, .45); jet(st("flat out"), st("dive") - st("flat out"), .5); [whoosh(t, g, .4, 250, 3600, p) for t, g, p in ((at("flat out", 7890), .5, -.6), (at("through", 7996), .9, 0), (at("through", 8016), .5, .6), (at("land ends", 8110), .5, -.4), (at("land ends", 8150), .6, .5))]; bed(at("land ends", 8112), .7, 400, 6000, .1, .35, .05, .3); jet(st("dive"), z - st("dive"), .32); riser(st("dive"), z, .8, 300, 4500)
    sp = at("in", 8478); F.add(sp, A.crunch(.2, 500, 60), .6); W.add(sp, np.stack([bp(noise(1.6, .25), 150, 7000) * np.exp(-tt(1.6) / .35) for _ in (0, 1)]), 1.1)
    a = st("under"); z = st("out"); bed(a, z - a, 50, 420, .6, .55, .02, .05, .3); [F.add(a + rng.random() ** 1.5 * 1.6, slide(.06 + .05 * rng.random(), 300 + 500 * rng.random(), 900 + 900 * rng.random(), 8), .22, rng.uniform(-.7, .7)) for _ in range(34)]
    a, d = shot("bow"); F.add(a, servo(d, 150, 420), .5); run_of(a + .35, .6, 10, 5, 9, .3); a = st("locks"); [F.add(a + x, metal(s, hard=1.5), .7) for x, s in ((.08, 22), (.40, 34))]; jet(st("light it") + .15, z - st("light it") - .15, .7, .3)
    o = at("out", 9242); W.add(o, np.stack([bp(noise(1.4, .2), 200, 8000) * np.exp(-tt(1.4) / .3) for _ in (0, 1)]), 1.); jet(o, 1.3, .5); whoosh(at("land", 9400), .5, .6, 120, 900); [clk(at("land", f), 18, .35) for f in (9412, 9420)]
    # the wave
    a = st("land"); z = st("the hit"); bed(a, at("water leaves", 9860) - a, 200, 4000, .35, .16, .3, 1.); W.add(st("water leaves"), np.stack([A.sweepband(noise(1.3, .2), np.linspace(2600, 300, A.n_(1.3)), 1.) * np.sin(np.pi * np.linspace(0, 1, A.n_(1.3))) for _ in (0, 1)]), .55); whoosh(at("where the sea was", 9990), .35, .8, 200, 1500)
    a = st("in its eye"); whoosh(a + 1.7 * B, .25, .9, 250, 1500); F.add(a + .1, servo(.3, 1300, 900), .22); w0 = st("where the sea was") + .5; t = tt(st("dark") - w0); h = at("the hit", 10578)
    e = curve(t, (0, 0), (a - w0, .12), (st("run from it") - w0, .3), (st("shadow") - w0, .5), (z - w0, 1.), (h - w0, 1.6), (h - w0 + .5, 1.5), (st("inside the wave") - w0, 1.1), (st("dark") - w0, 0.)); W.add(w0, np.stack([bp(noise(len(t) / SR, .7), 35, 1100)[:len(t)] + .3 * bp(noise(len(t) / SR, .1), 1200, 6500)[:len(t)] for _ in (0, 1)]) * e, 1.); [clk(st("run from it") + .06 + .2 * i, 14, .3, .4 * (-1) ** i) for i in range(6)]; jet(st("shadow"), ln("shadow"), .55); whoosh(st("shield") + .12, .6, .5, 150, 1500); run_of(st("shield") + .5, .55, 11, 5, 10, .32)
    F.add(h, metal(200, hard=1.5), .8); [F.add(h + .6 + .9 * rng.random(), metal(rng.uniform(8, 40), hard=1.6), .4, rng.uniform(-.8, .8)) for _ in range(12)]; [F.add(h + .5 + 1. * rng.random(), A.crunch(.1, 1100, 16), .5, rng.uniform(-.8, .8)) for _ in range(10)]
    # the deep
    a = st("dark"); z = st("the sea opens"); bed(a, z - a, 40, 260, .7, .30, .6, .1); [F.add(a + 3.2 * rng.random(), lp(metal(rng.uniform(10, 60), dull=.8), 900), .16, rng.uniform(-.9, .9)) for _ in range(5)]; F.add(at("one petal", 11056), lp(metal(3), 2500), .4); l = at("one petal", 11088); F.add(l - .12, servo(.45, 90, 380), .7)
    a, d = shot("heart"); [(F.add(at("heart", f), metal(s, hard=1.4), .75, p), F.add(at("heart", f) - .14, slide(.14, 500, 1900, 3), .35, p)) for f, s, p in ((11150, 14, -.2), (11184, 24, .2), (11214, 40, -.2), (11244, 60, .1))]; a, d = shot("hull"); run_of(a + .1, .6, 14, 16, 8, .42); F.add(a + .78, metal(70, hard=1.4), .7); F.add(a, servo(d, 90, 240), .5); a, d = shot("legs"); [F.add(a + x, metal(s, hard=1.4), .6, p) for x, s, p in ((.05, 50, -.4), (.24, 60, .4), (.5, 36, 0), (.95, 90, 0))]; run_of(a + .3, .6, 12, 6, 12, .28)
    a, d = shot("flower"); run_of(a + .05, .8, 16, 4, 9, .34); F.add(a, servo(.9, 180, 700), .4); a = st("the sea opens"); br = at("the sea opens", 11690); bed(a, br - a, 40, 500, .7, .8, .2, .05, .2); W.add(br - .05, np.stack([bp(noise(3.6, .3), 120, 7000) * np.exp(-tt(3.6) / 1.4) * np.clip(tt(3.6) / .2, 0, 1) for _ in (0, 1)]), .95)
    f = at("foot", 11806); F.add(st("foot"), servo(f - st("foot"), 220, 60), .7); F.add(f, metal(500, hard=1.2, dull=.5), .7); W.add(f, np.stack([bp(noise(1.8, .35), 80, 5000) * np.exp(-tt(1.8) / .4) for _ in (0, 1)]), 1.1)
    a = st("not this time"); z = st("light"); sl = at("thrust again", 12371); t = tt(z + .6 - a); e = curve(t, (0, .25), (sl - a - .2, .6), (sl - a - .02, .1), (sl - a + .03, 1.7), (sl - a + .8, 1.1), (z - a, .5), (z - a + .6, 0)); W.add(a, np.stack([bp(noise(len(t) / SR, .6), 45, 2600)[:len(t)] for _ in (0, 1)]) * e, .9); M.add(a + .25, A.voice(55., 1.5, breath=.25, form=6.), .30); F.add(a + .2, servo(1.3, 60, 120), .5)
    a = st("wide open"); run_of(a + .1, 1.1, 14, 20, 60, .30); whoosh(a + .7, .6, 1.2, 80, 700); jet(sl, z - sl, 1.1, .01); L.add(sl, boom(4., 26, 2.4), .9)
    a = st("light"); bed(a, LEN - a, 200, 2600, .45, .10, .5, 1., .3); whoosh(a + .2, .3, .9, 80, 600); a = st("still in there"); whoosh(at("still in there", 12752), .4, .8, 150, 1600); clk(at("still in there", 12814), 1.6, .3); clk(at("still in there", 12832), 1.4, .28); [clk(a + .75 + .366 * i, 1.2, .10, .2) for i in range(4)]

def render(path):
    music(); sound(); n = int(round(LEN * SR)); X = {k: b.x[:, :n + SR] for k, b in zip("MCDFWL", (M, C, D, F, W, L))}; t = np.arange(n + SR) / SR
    small, hall = A.ir(.9, .8, 1), A.ir(2.8, .4, 2, .02)
    X['W'] = hp(X['W'], 85); X['M'] = X['M'] + .5 * hp(X['M'], 1500, 1)
    mu = X['M'] * 1.75 + A.rev(X['M'] * .42, hall) + X['C'] * 1.35 + A.rev(X['C'] * .5, hall) + A.shelf(X['D'], 75, -7) * .80 + A.rev(hp(X['D'], 120) * .16, hall); fx = X['F'] * .85 + A.rev(X['F'] * .22, small) + A.rev(X['F'] * .16, hall) + X['W'] * .62 + A.shelf(X['L'], 60, -4) * .62
    duck = lp(np.maximum(np.abs(X['L'] + X['D']).max(0) - .35, 0), 9, 1); m = mu / (1 + .35 * np.maximum(duck, 0)) + fx; m = A.shelf(m, 95, -5); m = m + .55 * hp(m, 1800, 1)
    # behind glass: under water the highs are gone, and they come back as it breaks through
    def glass(m, a, z, f, fi=.02, fo=.06): u = np.clip((t - a) / fi, 0, 1) * np.clip((z + fo - t) / fo, 0, 1); return m * (1 - u) + np.stack([lp(c, f, 2) for c in m]) * u * 1.12
    m = glass(m, at("in", 8482), st("boost") + .2, 850, .03, 1.2); m = glass(m, st("inside the wave") - .02, st("dark") + .1, 520, .03, .5); m = glass(m, st("dark"), st("flower"), 4200, .3, 1.)
    hush = np.ones_like(t)      # the held breaths before the blows
    for a, z, lo, fall, rise in ((st("dread") - .02, st("dread") + .12, .25, .04, .1), (at("thrust", 7636) - .16, at("thrust", 7636) - .004, .04, .03, .004), (at("the hit", 10578) - .10, at("the hit", 10578) - .004, .10, .03, .004), (st("dark") - .25, st("dark") + .35, .02, .25, .5), (at("thrust again", 12371) - .20, at("thrust again", 12371) - .004, .02, .03, .004), (at("foot", 11806) - .09, at("foot", 11806) - .004, .2, .03, .004)): hush *= 1 - (1 - lo) * np.clip((t - a) / fall, 0, 1) * np.clip((z + rise - t) / rise, 0, 1)
    m = hp(m * hush, 26)[:, :n]; mid, side = m.sum(0) / 2, hp((m[0] - m[1]) / 2, 120); m = np.stack([mid + side, mid - side]); e = np.sqrt(lp((m ** 2).mean(0), 6, 1).clip(1e-9)); m = m * (np.maximum(e, .16) / .16) ** -.34; m *= 10 ** (float(os.environ.get('GAIN', 0)) / 20); m = np.tanh(m * .9) / .9
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = np.minimum(1, .84 / np.maximum(np.abs(m).max(0), 1e-6)); m = m * uniform_filter1d(minimum_filter1d(g, 481), 241); m[:, :96] *= np.linspace(0, 1, 96); k = int(.5 * SR); m[:, -k:] *= np.linspace(1, 0, k) ** 1.5
    d = (np.clip(m, -1, 1) * 8388607).astype('<i4').T.reshape(-1).view('u1').reshape(-1, 4)[:, :3].tobytes()
    with wave.open(path, 'wb') as f: f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR); f.writeframes(d)
    return m
if __name__ == '__main__':
    m = render('work/score.wav'); q = int(SR * B * 2); r = [20 * np.log10(np.sqrt((m[:, i:i + q] ** 2).mean()) + 1e-6) for i in range(0, m.shape[1] - q, q)]
    print('peak', np.abs(m).max().round(3), 'nan', np.isnan(m).any()); [print(f"{i * 2 * B:5.1f}s {next(s['name'] for s in reversed(edl.SHOTS) if s['a'] <= i * 2 * edl.BEAT + 1):20s} " + ' '.join(f'{x:4.0f}' for x in r[i:i + 8])) for i in range(0, len(r), 8)]
