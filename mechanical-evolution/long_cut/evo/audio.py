"""Original score and foley, synthesised from nothing and placed on the film's own event times.

One idea runs through it: the creature owns a four note call. We first hear it as a tiny chirp, then a music box, then strings,
then brass and a voice sixteen times larger, and at the end the music box again."""
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR = 48000; DUR = 60.0; N = int(SR * DUR); TAU = 2 * np.pi
rng = np.random.default_rng(2026)
n_ = lambda s: max(int(s * SR), 1)
tt = lambda s: np.arange(n_(s)) / SR
hz = lambda m: 440. * 2 ** ((m - 69) / 12)
NOTE = {k: v for v, k in enumerate("C . D . E F . G . A . B".split()) if k != "."}
def P(s): return NOTE[s[0]] + (1 if "#" in s else -1 if "b" in s else 0) + 12 * (int(s[-1]) + 1)     # "Bb3" -> midi


# ---- plumbing ---------------------------------------------------------------------------------------------------------------------------
class Bus:
    def __init__(s): s.x = np.zeros((2, N + SR * 8))
    def add(s, t, y, g=1., pan=0.):
        """pan -1..1, constant power; y mono or stereo"""
        i = int(round(t * SR)); y = np.atleast_2d(y); j = 0
        if i < 0: j = -i; i = 0
        k = min(y.shape[1] - j, s.x.shape[1] - i)
        if k <= 0: return
        if len(y) == 1: a = (pan + 1) * np.pi / 4; s.x[0, i:i + k] += y[0, j:j + k] * g * np.cos(a) * 1.414; s.x[1, i:i + k] += y[0, j:j + k] * g * np.sin(a) * 1.414
        else: s.x[:, i:i + k] += y[:, j:j + k] * g


def filt(x, kind, f, order=2): return sosfilt(butter(order, np.clip(np.asarray(f, float) / (SR / 2), 1e-4, .98), kind, output="sos"), x)
lp = lambda x, f, o=2: filt(x, "low", f, o); hp = lambda x, f, o=2: filt(x, "high", f, o); bp = lambda x, a, b, o=2: filt(x, "band", (a, b), o)
def curve(t, *k):
    """smooth automation through (time, value) points"""
    k = np.asarray(k, float); i = np.clip(np.searchsorted(k[:, 0], t, "right") - 1, 0, len(k) - 2); u = np.clip((t - k[i, 0]) / (k[i + 1, 0] - k[i, 0]), 0, 1); u = u * u * (3 - 2 * u); return k[i, 1] + (k[i + 1, 1] - k[i, 1]) * u
def adsr(d, a, r, hold=1.): t = tt(d); return np.clip(t / a, 0, 1) ** 1.5 * np.clip((d - t) / r, 0, 1) ** 1.4 * hold
def noise(d, colour=0.):
    m = n_(d); X = np.fft.rfft(rng.normal(size=m)); f = np.fft.rfftfreq(m, 1 / SR); f[0] = f[1] if m > 2 else 1; X *= (f / 1000) ** (-colour) * (f > 18); y = np.fft.irfft(X, m); return y / (y.std() + 1e-9) * .25
def sweepband(x, fc, q=2.):
    """state variable band-pass with a moving centre"""
    return _svf(x, np.broadcast_to(np.asarray(fc, float), x.shape).copy(), 1. / q)
import numba
@numba.njit(cache=True)
def _svf(x, fc, r):
    y = np.empty_like(x); a = b = 0.
    for i in range(len(x)):
        g = np.tan(np.pi * min(fc[i], 21000.) / 48000.); h = 1 / (1 + r * g + g * g); v1 = h * (a + g * (x[i] - b)); v2 = b + g * v1; a = 2 * v1 - a; b = 2 * v2 - b; y[i] = v1 * r
    return y


# ---- instruments --------------------------------------------------------------------------------------------------------------------------
def modal(f, amps, decs, d, strike=.0006, det=0.):
    t = tt(d); y = np.zeros_like(t)
    for a, b, c in zip(f, amps, decs):
        if b < 16000 if False else a < 19000: y += b * np.sin(TAU * a * t + rng.random() * det) * np.exp(-t / c)
    return y * np.clip(t / strike, 0, 1)
def box(m, d=2.6, g=1.):      # music box comb: a slightly inharmonic tine and the click of its pin
    f = hz(m); y = modal([f, f * 2.003, f * 3.99, f * 6.27, f * 9.1], [1, .28, .22, .12, .05], [d * .42, d * .22, d * .13, .10, .05], d); k = noise(.012, 0) * np.exp(-tt(.012) / .002); y[:len(k)] += hp(k, 3000) * .5; return y * .3 * g
def harp(m, d=2.2): f = hz(m); t = tt(d); y = sum(np.sin(TAU * f * k * (1 + 2e-4 * k * k) * t) * np.exp(-t * (1.6 + .9 * k)) / k ** 1.3 * abs(np.sin(k * .55)) for k in range(1, 14)); return y * .3 * np.clip(t / .002, 0, 1)
_wt = {}
def ensemble(m, d, bright=1., a=.35, r=.6, voices=6, vib=.004, kind="saw", swell=None):
    """Bowed / blown section: several players, each a band-limited wavetable with its own drift. Stereo."""
    f = hz(m); key = (kind, round(bright, 2), int(m))
    if key not in _wt:
        K = int(min(17000 / f, 160)); k = np.arange(1, K + 1); fr = k * f; am = 1. / k * np.exp(-fr / (2600 * bright))
        if kind == "choir": am = am * sum(g * np.exp(-((fr - c) / w) ** 2) for c, w, g in ((620, 170, 1.), (1080, 190, .55), (2650, 330, .20), (3400, 500, .10))) * 4 + .05 * am
        if kind == "brass": am = 1. / k ** .55 * np.exp(-fr / (900 * bright))
        if kind == "string": am = am * (1 + .8 * np.exp(-((fr - 480) / 170) ** 2) + .7 * np.exp(-((fr - 1500) / 600) ** 2))
        ph = np.random.default_rng(1).random(K) * TAU if kind != "brass" else np.zeros(K); x = np.arange(4096) / 4096 * TAU; w = (am[:, None] * np.sin(k[:, None] * x + ph[:, None])).sum(0); _wt[key] = np.append(w / np.abs(w).max(), 0); _wt[key][-1] = _wt[key][0]
    w = _wt[key]; t = tt(d); L = np.zeros((2, len(t)))
    for v in range(voices):
        dt = (v - (voices - 1) / 2) / max(voices, 1) * .011 + rng.normal() * .0012; vf = 4.6 + rng.random() * 1.2; ph = np.cumsum(f * (1 + dt + vib * np.sin(TAU * vf * t + rng.random() * 6) * np.clip(t / .6, 0, 1))) / SR + rng.random(); y = np.interp((ph % 1) * 4096, np.arange(4097), w); q = (v / max(voices - 1, 1) * 2 - 1) * .8; an = (q + 1) * np.pi / 4; dl = int(rng.random() * .018 * SR); y = np.pad(y, (dl, 0))[:len(t)]; L += np.stack([np.cos(an) * y, np.sin(an) * y])
    e = adsr(d, a, r) if swell is None else swell(t / d) * adsr(d, .01, r); L *= e / np.sqrt(voices) * .32
    if kind == "string": L = L + hp(noise(d) * .016, 2500)[None] * e
    return L
def horns(m, d, a=.12, r=.5, power=1.):     # brass whose brightness follows its loudness
    soft = ensemble(m, d, .7, a, r, 5, .002, "brass"); hard = ensemble(m, d, 2.4 * power, a * 1.4, r * .8, 5, .002, "brass"); t = tt(d); k = np.clip(t / (a * 3), 0, 1) * np.clip((d - t) / r, 0, 1); return np.tanh((soft + hard * k * .8 * power) * 1.5) * .7
def drum(f=62, d=1.6, hard=1., tone=1.):
    t = tt(d); p = TAU * np.cumsum(f * (1 + 1.1 * np.exp(-t / .022) + .12 * np.exp(-t / .16))) / SR; y = np.sin(p) * np.exp(-t / (.30 * d)) * tone; y += .35 * np.sin(p * 1.593) * np.exp(-t / .12) + .2 * np.sin(p * 2.14) * np.exp(-t / .07); k = noise(d, .3) * np.exp(-t / .014) * 1.6 * hard + lp(noise(d, .5), 900) * np.exp(-t / .06) * .7; return np.tanh((y + k) * 1.25) * .75
def boom(d=4., f=34., drive=1.6): t = tt(d); p = TAU * np.cumsum(f * (1 + 1.6 * np.exp(-t / .045) + .25 * np.exp(-t / .5))) / SR; y = np.sin(p) * np.exp(-t / (d * .15)); return np.tanh(y * drive + .5 * lp(noise(d, .8), 240) * np.exp(-t / (d * .12))) * np.clip(t / .003, 0, 1)
def metal(size, d=None, hard=1., dull=0., seed=None):
    """A struck piece of machinery. size 1 is a pinhead, 1000 is a bridge girder: pitch falls and ring lengthens with scale."""
    q = np.random.default_rng(seed) if seed is not None else rng; f0 = 5200. / size ** .52; d = d or .05 * size ** .55 + .06; r = np.array([1, 1.47, 2.09, 2.56, 3.42, 4.53, 5.87, 7.6, 9.4]) * (1 + q.normal(size=9) * .05); a = q.uniform(.35, 1., 9) * np.exp(-np.arange(9) * (.16 + dull * .5)); y = modal(f0 * r, a, d * .36 / (1 + np.arange(9) * .45), d, .0004); c = noise(min(.03 + .004 * size ** .5, d), .2 * dull); c = c * np.exp(-np.arange(len(c)) / SR / (.0025 * size ** .32)); y[:len(c)] += c * 2.2 * hard; return np.tanh(y * .55) * .8
def ratchet(d, r0, r1, size=4., jit=.04, env=None):
    """gear teeth: a train of tiny impacts whose rate glides from r0 to r1 per second"""
    y = np.zeros(n_(d) + SR); t = 0.; K = [metal(size * s, seed=50 + i) for i, s in enumerate((.8, 1., 1.25, .9))]; j = 0
    while t < d:
        u = t / d; g = .75 + .25 * rng.random(); g *= env(u) if env else min(1, u * 12) * min(1, (1 - u) * 8); k = K[j % 4]; i = n_(t); y[i:i + len(k)] += k[:len(y) - i] * g; t += (1 / max(r0 + (r1 - r0) * u, 1)) * (1 + rng.normal() * jit); j += 1
    return y
def servo(d, f0, f1, g=1., rough=.25): t = tt(d); u = t / d; f = f0 + (f1 - f0) * (u * u * (3 - 2 * u)); p = TAU * np.cumsum(f) / SR; y = np.sin(p) + .5 * np.sin(2 * p + 1) + .32 * np.sin(3.01 * p) + rough * np.sin(p * 7.02) + .2 * sweepband(noise(d), f * 5, 5) * 4; return y * np.sin(np.pi * np.clip(u, 0, 1)) ** .6 * .18 * g
def slide(d, f0, f1, q=3.): t = tt(d); u = t / d; return sweepband(noise(d, .1), f0 * (f1 / f0) ** u, q) * np.sin(np.pi * u) ** .7 * 2.2
def crunch(d=.12, f=2600., grains=22): y = np.zeros(n_(d) + 600); [y.__setitem__(slice(i, i + 400), y[i:i + 400] + bp(noise(400 / SR), f * s * .6, f * s * 1.5)[:400] * np.exp(-np.arange(400) / 70) * rng.random()) for i, s in zip((rng.random(grains) ** 1.8 * d * SR).astype(int), rng.uniform(.6, 1.7, grains))]; return y * 1.6
CALL = [0, 7, 5, 2]       # D A G E : root, fifth, fourth, second - open, unresolved
def voice(base, d, notes=CALL, breath=.2, form=1., gl=.12, vib=.012):
    """The animal itself. A gliding reed through moving formants, usable from insect to leviathan."""
    t = tt(d); k = len(notes); st = np.interp(t, np.concatenate([[i * d / k + (gl * d / k if i else 0), (i + 1) * d / k - gl * d / k] for i in range(k)]), np.repeat(notes, 2)); f = base * 2 ** (st / 12) * (1 + vib * np.sin(TAU * 5.5 / form ** .25 * t)); p = np.cumsum(f) / SR; y = sum(np.sin(TAU * p * h) / h ** .9 for h in range(1, 13)) ; y = np.tanh(y * .7) + noise(d, .2) * breath * 3; o = .5 + .5 * np.sin(np.pi * t / d) ; return (sweepband(y, base * (2.5 + 2.5 * o), 4) * 2.2 + sweepband(y, base * (6 + 3 * o), 5) * 1.1 + y * .12) * adsr(d, min(.08 * d, .3), .3 * d) * .5
def ir(d, bright, seed, pre=.0):
    q = np.random.default_rng(seed); t = tt(d); X = q.normal(size=(2, len(t))); lo = lp(X, 900) * np.exp(-t * 6.9 / d) * 1.7; mi = bp(X, 900, 4200) * np.exp(-t * 6.9 / (d * .72)); hi = hp(X, 4200) * np.exp(-t * 6.9 / (d * .34)) * bright; y = (lo + mi + hi) * np.clip(t / .012, 0, 1); y /= np.sqrt((y ** 2).sum(1, keepdims=True)); return np.pad(y, ((0, 0), (n_(pre), 0)))
def shelf(x, f, db): return x + (10 ** (db / 20) - 1) * lp(x, f, 1)     # low shelf
def rev(x, h): return np.stack([fftconvolve(x[c], h[c])[:x.shape[1]] for c in (0, 1)])


# ---- the film -----------------------------------------------------------------------------------------------------------------------------
def pins(C, D, offs, a, b): return sorted((k - o) * C for o in offs for k in range(-2, 80) if a <= (k - o) * C < b)

def foley(F, W, A):
    """F close and dry, W large and wet, A ambience"""
    def amb(a, b, y, g, fi=.25, fo=.25): d = b - a; t = tt(d); e = np.clip(t / max(fi, 1e-3), 0, 1) * np.clip((d - t) / max(fo, 1e-3), 0, 1); y = np.atleast_2d(y)[:, :len(t)]; A.add(a, y * e[:y.shape[1]], g)
    st = lambda d, c: np.stack([noise(d, c), noise(d, c)])
    # 0-18 the grain plain: a breath of air, enormous quiet
    air = st(18.6, .5); amb(0, 18.3, bp(air, 250, 2600), .045, 1.2, .4); T = np.arange(n_(18)) / SR; amb(6., 18.2, sweepband(noise(12.2, .4), 500 + 260 * np.sin(T[:n_(12.2)] * 1.3) + 200 * np.sin(T[:n_(12.2)] * .47), 6), .30, 2.5, .3)
    for a, g in ((.35, .5), (.62, .55), (.86, .6), (1.05, .8), (1.2, .9)): F.add(a, metal(1.3, seed=int(a * 100)), g * .5, -.1); F.add(a + .055, metal(.8), g * .22, .15)
    F.add(1.3, ratchet(1.7, 8, 26, 1.1), .13, .1); F.add(1.45, servo(.35, 900, 1500), .12); F.add(1.75, metal(1.6), .2); F.add(2.10, servo(.24, 700, 2300), .32); F.add(2.25, slide(.24, 2400, 8200, 3), .28); F.add(2.47, metal(2.2, hard=.6), .42); F.add(2.52, voice(1320, .34, [0, 7], .1), .16)
    for a in (3.45, 4.55): F.add(a, metal(1.5, hard=.5), .22); F.add(a + .11, metal(1.2, hard=.5), .18)
    F.add(3.0, ratchet(.55, 40, 16, 1.4), .22)
    for i in range(4): F.add(3.05 + .05 * i, servo(.36, 500 + 90 * i, 1250 + 160 * i), .16, (-.4, .4, -.25, .25)[i]); F.add(3.40 + .05 * i, metal(2.4, seed=i), .34, (-.4, .4, -.25, .25)[i]); F.add(4.32 + .16 * ((i * 3) % 4), metal(2.), .20, (-.4, .4, -.25, .25)[i]); F.add(4.32 + .16 * ((i * 3) % 4), crunch(.06, 4200, 10), .22)
    F.add(3.62, voice(1480, .5, [0, 5, 2], .12), .15); F.add(5.14, box(98, 1.4), .32); F.add(5.14, slide(.16, 6000, 1400, 5), .12); F.add(5.22, voice(1760, .26, [0, -5], .1), .16); F.add(5.95, servo(.4, 600, 900), .08); F.add(6.02, voice(1175, .55, CALL, .1), .15)
    for i, p in enumerate(pins(.30, .42, (0, .5, .5, 0), 6.45, 9.02)): F.add(p, crunch(.05, 3600, 9), .34 * (1 if p > 8 else .6), .3 * (-1) ** i); F.add(p, metal(1.8), .15 * (1 if p > 8 else .6), .3 * (-1) ** i)
    F.add(6.4, ratchet(2.55, 30, 46, 1.2), .10); F.add(8.96, crunch(.42, 2600, 90), .85); F.add(8.96, servo(.35, 1700, 500), .30); F.add(9.05, metal(3.), .3)
    F.add(9.45, servo(.26, 600, 900), .14); F.add(9.72, metal(2.), .22); F.add(9.85, crunch(.10, 3000, 16), .4); F.add(10.05, crunch(.36, 1900, 80), 1.0); F.add(10.06, voice(1900, .34, [7, -3], .25), .20); F.add(10.42, metal(5.), .55); F.add(10.6, metal(3.5), .35); F.add(10.8, metal(3.), .28); [F.add(10.5 + .13 * i ** 1.25, metal(1.5 + rng.random() * 2, hard=1.5, dull=1), .20 / (1 + i * .4), rng.uniform(-.6, .6)) for i in range(9)]
    # 10.85 first rebuild: every sound is a part taking a seat
    F.add(10.88, ratchet(1.5, 14, 60, 2.6), .30); F.add(12.3, ratchet(2., 60, 18, 2.6), .22)
    for i in range(6): a = 11.05 + .11 * i; F.add(a, servo(.26, 420 + 60 * i, 1050 + 90 * i), .20, .6 - .24 * i); F.add(a + .25, metal(4.5, seed=20 + i), .40, .6 - .24 * i)
    for i in range(4): a = 12.0 + .13 * i; F.add(a, slide(.5, 500, 3400, 4), .45, (-.5, .5)[i % 2]); F.add(a + .02, servo(.46, 260, 900), .24); F.add(a + .16, metal(6), .30); F.add(a + .33, metal(5), .30); F.add(a + .50, metal(9), .5, (-.5, .5)[i % 2])
    for a in (12.72, 12.90): F.add(a, crunch(.14, 1600, 34), .7); F.add(a, metal(14, dull=.5), .5); W.add(a, drum(95, .5), .18)
    F.add(13.3, servo(1.0, 210, 520), .22); F.add(13.35, slide(.9, 700, 1700, 4), .16); F.add(13.0, voice(880, .7, [0, 7, 12], .1), .12)
    for i, p in enumerate(pins(1.05, .60, (.02, .52, .77, .27), 13.6, 18.0)): F.add(p, crunch(.12, 1700, 30), .48, .4 * (-1) ** i); F.add(p, metal(13, dull=.4), .34, .4 * (-1) ** i); F.add(p - .30, servo(.30, 330, 620), .10, .4 * (-1) ** i); F.add(p - .02, slide(.1, 2500, 900), .12)
    F.add(16.95, voice(740, .6, [0, 7, 5], .12), .13)
    # 18-24.7 wind
    t = tt(6.9); s = curve(t + 18, (18, .10), (18.7, .22), (19.2, .9), (20.3, 1.), (21.2, .85), (23.2, .8), (23.45, .32), (24.6, .25), (24.9, 0.)); w = st(6.9, .55); wl = bp(w, 90, 900) * 1.5 + hp(w, 2400) * .5; A.add(18, wl * s, .62); [A.add(18, sweepband(noise(6.9, .2), 420 * m + 320 * m * s * (.7 + .3 * np.sin(t * r)), 14) * s ** 1.5, .7, p) for m, r, p in ((1, 2.3, -.5), (1.6, 3.1, .6), (2.4, 1.7, .1))]
    W.add(19.0, lp(noise(1.6, .9), 300) * adsr(1.6, .5, .8), 1.2); F.add(18.9, hp(noise(5., .1), 5200) * adsr(5., 1., 1.) * (.6 + .4 * np.sin(tt(5.) * 17)), .12)
    for p in pins(.95, .60, (.02, .52, .77, .27), 18.05, 19.2): F.add(p, crunch(.13, 1500, 30), .4); F.add(p, metal(13, dull=.5), .26)
    F.add(19.2, voice(660, .5, [5, 0], .3), .12); [F.add(19.35 + .13 * i, metal(8 + 3 * i), .22, rng.uniform(-.5, .5)) for i in range(6)]
    F.add(20.36, crunch(.7, 1100, 160), 1.3); W.add(20.38, drum(52, 1.2), .55); F.add(20.38, metal(24, dull=.7), .6); F.add(20.42, ratchet(.58, 26, 70, 5), .42)
    for i in range(4): F.add(20.46 + .12 * i, slide(.24, 2600, 500, 3), .40, (-.5, .5)[i % 2]); F.add(20.60 + .12 * i, metal(12, seed=70 + i), .55, (-.5, .5)[i % 2])
    for i in range(9): F.add(21.18 + .03 * i, slide(.09, 900, 5200, 2), .42, -.8 + .2 * i); F.add(21.21 + .036 * i, metal(9 + i, seed=90 + i), .42, -.8 + .2 * i)
    W.add(21.55, lp(noise(.5, .5), 700) * np.exp(-tt(.5) / .10), 1.5); W.add(21.56, drum(70, .8), .5)
    [F.add(21.6, (hp(noise(1.7, .2), 800) * (np.sin(TAU * (17 + 3 * k) * tt(1.7)) > .1) * adsr(1.7, .2, .3)), .10, k - .5) for k in (0, 1)]
    F.add(21.95, slide(1.4, 700, 1700, 2) * 1, .5); F.add(23.25, slide(.5, 2600, 300, 2), .7); F.add(23.7, servo(1.0, 90, 60), .20)
    F.add(23.72, voice(587, .95, CALL, .2), .13)
    # 24.8 water
    W.add(24.80, lp(noise(2.0, .5), 5200) * np.exp(-tt(2.) / .42), 1.7); W.add(24.82, boom(1.8, 46), .75); t = tt(5.3); u = st(5.3, 1.1); A.add(24.78, lp(u, 420) * adsr(5.3, .25, .12), .95); A.add(24.85, lp(u[::-1], 1400) * adsr(5.3, 1.8, .15), .16)
    def bubble(a, f, g, pan, d=.09): q = tt(d); F.add(a, np.sin(TAU * np.cumsum(f * (1 + 1.4 * q / d)) / SR) * np.exp(-q / (d * .3)) * np.clip(q / .003, 0, 1), g, pan)
    for i in range(110): a = 24.85 + rng.random() ** 1.7 * 2.6; bubble(a, rng.uniform(260, 1500), .16 * rng.random() ** 2 * (1.4 - (a - 24.85) / 2.6), rng.uniform(-.8, .8), rng.uniform(.04, .13))
    wet = lambda y, f=1500: lp(y, f)
    F.add(25.0, wet(voice(520, .9, [5, 2, -5, -12], .3)), .22); [F.add(25.1 + .23 * i, wet(metal(20 + 8 * i)), .26, rng.uniform(-.4, .4)) for i in range(5)]; F.add(26.35, wet(ratchet(.75, 14, 50, 9)), .5)
    for i in range(7): F.add(26.45 + .085 * i, wet(servo(.3, 180 + 25 * i, 420 + 30 * i)), .30, -.6 + .2 * i); F.add(26.62 + .085 * i, wet(metal(26, seed=i), 2200), .5, -.6 + .2 * i)
    for a in (27.02, 27.14): W.add(a, wet(metal(60), 2600), .5); F.add(a, box(86 if a < 27.1 else 93, 1.8), .18, (-.5, .5)[a > 27.1])
    for a in (27.25, 28.05, 28.85, 29.55): q = tt(.8); W.add(a - .2, lp(noise(.8, .8), 520) * np.sin(np.pi * q / .8) ** 2, .9)
    F.add(29.45, lp(noise(.7, .6), 1100) * np.sin(np.pi * tt(.7) / .7) ** 3, 2.0)
    # 30-35 the sea leaves, then returns
    t = tt(5.25); w = st(5.25, .45); k = curve(t + 30, (30, .5), (30.5, .28), (31.9, .05), (32.4, .06), (32.9, .16), (33.5, .42), (34.6, .85), (35.2, 1.25), (35.25, 1.3)); A.add(30, (bp(w, 60, 520) * 1.7 * k ** 1.15 + bp(w, 520, 3800) * .75 * k ** 1.5 + hp(w, 3800) * .5 * k ** 2.2), 1.45); A.add(30, np.stack([lp(noise(5.25, 1.2), 70)] * 2) * k, 1.7)
    A.add(30, hp(noise(2.2, 0), 3000) * np.exp(-tt(2.2) / .8) * np.clip(tt(2.2) / .05, 0, 1), .16); [F.add(30.3 + .21 * i, metal(3, hard=2, dull=1), .05, rng.uniform(-.8, .8)) for i in range(7)]; [bubble(30.1 + 1.7 * rng.random(), rng.uniform(900, 2600), .05, rng.uniform(-.8, .8), .04) for _ in range(30)]
    for p in pins(.62, .62, (0, .5, .55, .05), 30.02, 32.0): F.add(p, crunch(.16, 900, 26), .34, rng.uniform(-.3, .3)); F.add(p, metal(22, dull=.6), .25)
    F.add(32.12, metal(9), .25); F.add(32.18, voice(620, .42, [0, -2], .15), .15); F.add(32.27, servo(.5, 150, 290), .30); F.add(32.74, metal(26, dull=.4), .4)
    F.add(33.48, ratchet(.5, 60, 22, 12), .5); [F.add(33.55 + .055 * i, metal(24 + 3 * i, seed=i), .5, -.6 + .2 * i) for i in range(7)]; W.add(33.98, drum(60, .8), .5); [F.add(34.3 + .21 * i, metal(40, dull=.2), .24, rng.uniform(-.5, .5)) for i in range(4)]; F.add(34.45, voice(440, .75, [7, 0], .35), .20)
    # 35.25 everything stops
    W.add(35.25, lp(boom(1.6, 40), 200), .8)
    for a in (35.95, 36.65): [W.add(a + b, lp(drum(48, .5, .05), 260), g) for b, g in ((-.02, .95), (.18, .62))]; F.add(a, wet(metal(1.4), 2500), .12)
    A.add(35.5, lp(st(2.2, 1.3), 160) * adsr(2.2, 1., .5), .32); F.add(36.95, metal(1.3), .34); F.add(37.08, metal(1.3), .42); F.add(37.18, wet(voice(1320, .4, [0, 7], .1), 5000), .17)
    # 37.2-40.9 reconstruction: the same clicks, each ring ten times heavier than the last
    F.add(37.30, ratchet(3.55, 9, 34, 6, env=lambda u: .4 + .6 * u), .42); F.add(37.5, ratchet(3.3, 6, 17, 60, env=lambda u: u), .55)
    for i in range(6): F.add(37.36 + .06 * i, metal(3 + i), .4, .5 - .2 * i)
    for (a0, a1, n, sz, g) in ((37.75, 38.36, 9, 14, .44), (38.55, 39.20, 12, 55, .50), (39.38, 40.02, 12, 240, .55)):
        for j in range(n): a = a0 + (a1 - a0) * (j + 1) / n; F.add(a - .10, slide(.12, 700 / sz ** .2, 3200 / sz ** .2, 3), g * .7, .8 * np.sin(j * 1.9)); F.add(a, metal(sz, seed=j), g, .8 * np.sin(j * 1.9)); W.add(a, metal(sz * 1.6, dull=.3), g * .32)
        W.add(a1, metal(sz * 6, 2.2), .8); W.add(a1, drum(80 / sz ** .11, 1.2), .55); F.add(a0 - .15, servo(a1 - a0 + .3, 300 / sz ** .32, 700 / sz ** .32), .5)
    W.add(39.35, slide(.7, 160, 900, 2), .8); [W.add(40.46 + .055 * i, metal(420, 1.6, seed=i), .42 if i else .6, .8 * np.sin(i * 2.4)) for i in range(5)]; W.add(40.75, slide(.7, 120, 520, 1.5), 1.)
    for ta, g_ in ((18.47, .55), (18.91, .8)): W.add(ta, lp(noise(1.5, .5), 1900) * np.exp(-tt(1.5) / .32) * (.6 + .4 * np.sin(tt(1.5) * 47)), g_); W.add(ta + .02, boom(1.8, 33), .5 * g_)     # lightning in the wall
    # 40.9 limbs, storm
    W.add(40.86, lp(noise(1.6, .4), 5200) * np.exp(-tt(1.6) / .34) * np.clip(tt(1.6) / .05, 0, 1), 1.1); W.add(40.90, boom(2.2, 36), .7)
    t = tt(1.45); A.add(40.88, bp(st(1.45, .6), 60, 1800) * adsr(1.45, .05, .06), 1.0)
    for a, g in ((41.02, .7), (41.12, .5), (41.78, .9), (41.9, .7)): q = tt(2.); y = hp(noise(2., .2), 900) * np.exp(-q / .05) * 1.3 + lp(noise(2., .9), 420) * np.exp(-q / .42) * 1.5; W.add(a, y, g * .8, rng.uniform(-.5, .5))
    for i, a in enumerate((41.45, 41.61, 41.77, 41.93)): W.add(a, boom(2., 38 - 2 * i), .75 + .07 * i, (-.3, .3)[i % 2]); W.add(a, metal(700, 2.2, dull=.3), .45); F.add(a, lp(noise(.9, .4), 3400) * np.exp(-tt(.9) / .20), .8, (-.4, .4)[i % 2]); F.add(a - .3, servo(.3, 60, 130), .8)
    # 42.95 apex: open sea, the machine sheds water
    t = tt(13.9); k = curve(t + 42.8, (42.8, 0), (44, .30), (46.6, .32), (46.8, .8), (47.6, .45), (49.1, .30), (50.7, .9), (51.42, 1.35), (51.47, .5), (52.4, .30), (54.2, .16), (55., .07), (56.7, .05)); w = st(13.9, .6); A.add(42.8, bp(w, 50, 1500) * k, .85); A.add(42.8, hp(w, 3000) * k ** 1.3, .16); A.add(42.9, hp(noise(3.6, .1), 2600) * adsr(3.6, .5, 1.) * (.7 + .3 * lp(noise(3.6), 9) * 30).clip(0, 2), .10)
    for i in range(12): a = 43.42 + .7 * i / 11; W.add(a, metal(260 + 20 * i, 1.6, seed=i), .30, -.8 + .145 * i); W.add(a + .75, metal(170, 1.2, seed=i + 40), .24, .8 - .145 * i)
    W.add(43.4, slide(1.9, 90, 420, 1.6), 1.0); W.add(43.1, servo(2.4, 32, 58, rough=.5), .8)
    W.add(45.75, servo(1.0, 44, 78, rough=.6), 1.0); W.add(46.2, slide(.55, 700, 110, 1.4), .9); H = 46.75; W.add(H, boom(4.2, 29, 2.4), 1.35); W.add(H, metal(1500, 3.4, dull=.4), .7); W.add(H, lp(noise(2.6, .35), 6000) * np.exp(-tt(2.6) / .5), 1.25); F.add(H + .5, hp(noise(1.5, .1), 2200) * adsr(1.5, .3, .9), .26)
    F.add(47.65, ratchet(1.5, 9, 12, 160, .01), .85); F.add(47.65, ratchet(1.5, 27, 36, 20, .01), .30); W.add(47.65, servo(1.5, 70, 92, rough=.6), .8); [W.add(a, metal(500, 1.4, dull=.3), .55, p) for a, p in ((47.7, -.5), (48.06, .4), (48.42, -.3), (48.78, .5))]
    W.add(49.8, servo(1.5, 38, 82, rough=.5), .8); W.add(51.0, slide(.46, 900, 90, 1.3), 1.2); S = 51.45; W.add(S, boom(4.5, 27, 2.8), 1.5); W.add(S, metal(2400, 4., dull=.2), .9); W.add(S + .02, lp(noise(3., .3), 7000) * np.exp(-tt(3.) / .55), 1.3); W.add(S + .1, slide(1.6, 130, 2400, 1.2), .55)
    # 54.3 intimacy again: exactly the sounds of the first five seconds
    F.add(54.45, metal(4), .3); F.add(54.72, metal(3), .25); F.add(54.95, servo(.4, 700, 1500), .15); F.add(55.0, slide(.24, 2400, 8200, 3), .13); F.add(55.34, metal(2.2, hard=.6), .30); F.add(55.4, voice(1320, .34, [0, 7], .1), .15); F.add(56.17, metal(1.5, hard=.5), .24); F.add(56.31, metal(1.2, hard=.5), .20); [F.add(a, metal(1.3, seed=int(a * 10)), .16) for a in (55.75, 55.98, 56.45, 56.62)]
    # the eye: two failed sparks, then it catches; a breath too low to be a voice; the roost leaves its shoulders
    for a_, g_ in ((43.5, .30), (43.66, .55)): W.add(a_, lp(noise(.09, .1), 5200) * np.exp(-tt(.09) / .02), g_)
    W.add(43.68, boom(1.6, 41, 2.), .42); W.add(43.74, lp(servo(1.3, 62, 38, rough=.85), 420), .60); W.add(43.95, lp(voice(98, 1.5, [0, -2, -7], .5), 700), .34)
    r_ = np.random.default_rng(5)
    for a0, n_f in ((43.95, 34), (51.4, 22)):
        for k in range(n_f): d_ = r_.uniform(.10, .2); F.add(a0 + r_.random() ** 1.5 * 1.1, bp(noise(d_, .2), 500, 2600) * np.abs(np.sin(TAU * 13 * tt(d_))) * np.sin(np.pi * tt(d_) / d_), .10, r_.uniform(-.8, .8))
    # what lives in these worlds: clockwork seeds, an elder settling far away, a brass shoal, seawater coming off a giant
    q_ = np.random.default_rng(91)
    for a_ in list(q_.uniform(5.9, 7.9, 9)) + list(q_.uniform(16.4, 17.8, 6)): W.add(a_, box(int(q_.choice([98, 101, 105, 108])), .9), .045, q_.uniform(-.8, .8))
    W.add(6.55, lp(metal(1300, 3., dull=.7, seed=9), 520), .16, .1); W.add(6.7, lp(servo(1.5, 40, 33, rough=.7), 300), .22, .1)
    for a_ in np.sort(q_.uniform(27.7, 29.55, 26)): d_ = q_.uniform(.10, .2); F.add(a_, bp(noise(d_, .2), 700, 3000) * (.5 + .5 * np.sin(TAU * 34 * tt(d_))) * np.sin(np.pi * tt(d_) / d_) ** 2, .10, q_.uniform(-.9, .9))
    t_ = tt(3.2); A.add(42.7, (bp(st(3.2, .45), 260, 3800) + lp(st(3.2, .9), 240) * .6) * curve(t_ + 42.7, (42.7, 0), (43.1, 1.), (44.4, .7), (45.9, 0)), .34)
    # joins between worlds: the sandstorm reaches the pebbles first; the sea drops it on the shore
    t_ = tt(1.7); k_ = curve(t_ + 17.2, (17.2, 0), (17.6, .22), (18.0, 1.), (18.25, .7), (18.9, 0)); w_ = st(1.7, .5); A.add(17.2, (bp(w_, 110, 1100) * 1.4 + hp(w_, 2600) * .55) * k_, .60); F.add(17.35, hp(noise(1.3, .1), 5000) * np.sin(np.pi * tt(1.3) / 1.3) ** 2 * (.6 + .4 * np.sin(tt(1.3) * 19)), .16)
    t_ = tt(1.6); W.add(29.98, (lp(noise(1.6, .4), 4200) * np.exp(-t_ / .30) + .35 * hp(noise(1.6, .1), 2500) * np.exp(-t_ / .55)) * np.clip(t_ / .012, 0, 1), 1.15); W.add(29.99, boom(1.1, 52), .42); [F.add(30.25 + .11 * i + .05 * q_.random(), crunch(.05, 3400, 5), .16 * np.exp(-i / 7), q_.uniform(-.6, .6)) for i in range(12)]
    # 56.75 the moon
    t = tt(2.95); k = curve(t, (0, .25), (1.5, .55), (2.9, 1.5), (2.95, 1.5)); A.add(56.75, lp(st(2.95, 1.2), 150) * k, 2.2); A.add(56.75, bp(st(2.95, .5), 90, 900) * k ** 1.6, .7); [W.add(a, hp(noise(1.6, .5), 200) * np.exp(-tt(1.6) / .10) + lp(noise(1.6, 1.), 160) * np.exp(-tt(1.6) / .4) * 1.4, g, p) for a, g, p in ((57.15, .35, .6), (57.95, .4, -.6), (58.75, .5, .4), (59.25, .55, -.2))]
    W.add(56.9, servo(1.4, 30, 52, rough=.6), 1.); W.add(58.2, ratchet(1.5, 8, 44, 130, env=lambda u: .25 + .75 * u), .62); F.add(58.3, ratchet(1.4, 20, 110, 14, env=lambda u: u ** 1.5), .42)
    for i in range(24): a = 58.65 + 1.05 * i / 24; W.add(a, metal(190 + 14 * i, 1.1, seed=i), .22 + .012 * i, .8 * np.sin(i * 2.4))


def score(M, C, D):
    """M strings, choir and brass; C small bright things; D drums"""
    H = lambda t, ns, d, g, **k: [M.add(t, ensemble(P(n), d, **k), g) for n in ns.split()]
    # birth: one held harmonic and a music box still finding its notes
    H(.6, "D5 A5", 5.4, .10, bright=.5, a=2.2, r=1.6, kind="string"); H(2.45, "D3 A3 F4", 4.0, .085, bright=.55, a=1.4, r=1.6, kind="string")
    for a, n, g in ((2.50, "D6", .6), (3.55, "A5", .45), (3.75, "G5", .4), (4.02, "E5", .5), (5.14, "A6", .5), (5.36, "D6", .35)): C.add(a, box(P(n), 2.8), g * .62, rng.uniform(-.3, .3))
    H(5.7, "Bb2 F3 D4 A4", 2.6, .125, bright=.75, a=.7, r=.8, kind="string"); [C.add(a, harp(P(n)), .36, p) for a, n, p in ((5.72, "Bb3", -.3), (5.86, "F4", -.1), (6.0, "A4", .1), (6.14, "D5", .3), (6.6, "E5", .2))]
    for i, n in enumerate("D5 A5 G5 E5 F5 A5 G5 E5 D5 A5 G5 E5 D5 A5 G5 A5 D6".split()): C.add(6.45 + .15 * i, box(P(n), 1.1), .22 + .008 * i, .4 * np.sin(i)); i % 2 or C.add(6.45 + .15 * i, harp(P(n) - 24, .8), .26)
    H(8.0, "C3 G3 E4", 1.1, .12, bright=.9, a=.2, r=.15, kind="string"); H(9.4, "C#5 D5", 1.1, .06, bright=.6, a=.5, r=.3, kind="string"); H(10.05, "D2", 1.4, .22, bright=.4, a=.05, r=.9, kind="string")
    # first adaptation: plucked ostinato gathers, strings lift with the body
    for i in range(30): a = 11.05 + .15 * i; n = "D3 A3 D4 E4 F4 E4 D4 A3".split()[i % 8] if a < 13.3 else "Bb2 F3 Bb3 D4 F4 D4 Bb3 F3".split()[i % 8]; C.add(a, harp(P(n), .9), .20 + .007 * i, .5 * np.sin(i * 1.3))
    H(11.0, "D3 A3", 2.4, .10, bright=.6, a=1.4, r=.5, kind="string"); H(12.75, "D4 F4 A4", 1.4, .10, bright=.8, a=.8, r=.6, kind="string"); H(13.3, "Bb2 F3 D4 F4", 1.8, .15, bright=.95, a=.5, r=.6, kind="string"); D.add(13.3, drum(70, 1.), .30)
    H(14.5, "C3 G3 E4 G4", 1.6, .16, bright=1., a=.35, r=.5, kind="string"); H(15.6, "D3 A3 F4 A4", 2.8, .16, bright=1., a=.5, r=1.2, kind="string"); [M.add(a, ensemble(P(n), d, 1.1, .12, .35, kind="string"), .15) for a, n, d in ((14.5, "D5", .75), (15.05, "A5", 1.1), (15.85, "G5", .65), (16.3, "E5", 1.8))]; [C.add(a, box(P(n), 2.), .20, .2) for a, n in ((16.3, "E6"), (16.95, "D6"), (17.25, "A5"))]
    # 18 storm, then the wind becomes an engine
    H(17.8, "D2 A2 D3", 2.7, .20, bright=.7, a=1.8, r=.15, kind="string"); H(18.7, "Eb4 A4", 1.65, .10, bright=1.1, a=1.4, r=.06, kind="string"); [D.add(a, drum(58, .8), g) for a, g in ((18.7, .22), (19.15, .30), (19.45, .34), (19.72, .40), (19.95, .5), (20.12, .6))]
    H(20.4, "D2 D3", 1.25, .16, bright=.6, a=.3, r=.1, kind="string"); b = .1917
    for i in range(12): a = 21.0 + i * b / 2 * 1.0 if False else 21.57 + i * b * .75; D.add(a, drum((56, 92, 92, 74)[i % 4], .6), (.62, .22, .30, .40)[i % 4] * (1 + i * .02), (-.3, .3, .1, -.1)[i % 4])
    for i in range(24): a = 21.57 + i * b * .375; n = "D3 A3 D4 A3 F4 A3 E4 A3".split()[i % 8] if a < 22.5 else "Bb2 F3 Bb3 F3 D4 F3 F4 F3".split()[i % 8]; M.add(a, ensemble(P(n), .13, 1.5, .008, .09, 3, kind="string"), .30)
    M.add(21.57, horns(P("D3"), .95), .20); M.add(22.45, horns(P("Bb2"), .95), .22); [M.add(a, ensemble(P(n), d, 1.2, .06, .15, kind="string"), .20) for a, n, d in ((21.57, "D5", .5), (22.0, "A5", .55), (22.45, "G5", .45), (22.85, "Bb5", .55))]
    D.add(23.3, drum(48, 2.2), .6); H(23.32, "G3 D4 A4 B4", 1.55, .15, bright=.8, a=.12, r=.10, kind="choir"); H(23.32, "G2 D3", 1.5, .13, bright=.6, a=.1, r=.10, kind="string")
    # under water: the same harmony with its top taken off, then light
    [M.add(24.95, lp(ensemble(P(n), 2.4, .7, .8, .5, kind="choir"), 700), .22) for n in "G2 D3 Bb3".split()]; H(26.4, "Eb3 Bb3 G4", 1.4, .10, bright=.5, a=.6, r=.4, kind="choir"); D.add(26.98, drum(50, 1.8, .2), .5)
    H(27.05, "Bb2 F3 D4 F4 A4", 1.7, .13, bright=1., a=.25, r=.4, kind="choir"); H(27.05, "Bb1 Bb2 F3", 1.7, .16, bright=.8, a=.2, r=.4, kind="string"); H(28.4, "F2 C4 A4 C5", .95, .14, bright=1., a=.2, r=.25, kind="choir"); H(28.4, "F2 F3 C4", .95, .15, bright=.8, a=.12, r=.25, kind="string"); H(29.15, "C3 G4 C5 E5", .95, .155, bright=1.1, a=.15, r=.10, kind="choir"); H(29.15, "C2 C3 G3", .95, .17, bright=.9, a=.1, r=.10, kind="string"); [M.add(a, ensemble(P(n), d, 1.1, .1, .25, kind="string"), .17) for a, n, d in ((27.1, "D5", .7), (27.75, "A5", .7), (28.4, "G5", .8), (29.15, "E5", .9))]
    for i in range(20): C.add(27.05 + .145 * i, harp(P(("Bb3 D4 F4 A4 D5 F5 D5 A4".split() if i < 9 else "F3 C4 F4 A4 C5 F5 C5 A4".split() if i < 14 else "C4 E4 G4 C5 E5 G5 C6 E6".split())[i % 8])), .30, .6 * np.sin(i * .9))
    # 30 withdrawal and wave: no tune, only pressure
    H(31.0, "D6", 2.0, .035, bright=.6, a=1.4, r=.4, kind="string"); sw = lambda p: (lambda u: u ** p)
    for n, g in (("D2", .30), ("Eb2", .20), ("A2", .20), ("D3", .16), ("Ab3", .13)): M.add(32.3, ensemble(P(n), 2.95, 1.2, r=.03, kind="string", swell=sw(1.7)), g)
    for n in ("D1", "D2", "Eb2"): M.add(33.5, np.pad(horns(P(n), 1.75, 1.3, .03, 1.2), ((0, 0), (0, 0))), .34)
    [D.add(a, drum(46, 1.), g) for a, g in ((33.0, .35), (33.5, .45), (33.98, .55), (34.35, .55), (34.65, .6), (34.88, .65), (35.05, .7), (35.16, .75))]
    # 37.2 rebuild: the first ostinato again, falling an octave with each ring while it speeds up
    a = 37.35; i = 0
    while a < 40.86:
        u = (a - 37.35) / 3.5; n = "D4 A4 D5 E5 F5 E5 D5 A4".split()[i % 8]; C.add(a, harp(P(n), .7), .30 - .1 * u, .5 * np.sin(i)); u > .25 and M.add(a, ensemble(P(n) - 12, .14, 1.4, .008, .1, 3, kind="string"), .10 + .22 * u); u > .5 and M.add(a, ensemble(P(n) - 24, .15, 1.6, .008, .1, 3, kind="string"), .12 + .25 * u); i % 4 == 0 and D.add(a, drum(54, 1.), .22 + .5 * u); i % 4 == 2 and u > .45 and D.add(a, drum(88, .6), .15 + .3 * u); a += .165 - .055 * u; i += 1
    H(37.6, "D3 A3", 1.7, .10, bright=.6, a=.8, r=.4, kind="string"); H(38.9, "Bb2 F3 D4", 1.3, .15, bright=.9, a=.4, r=.3, kind="string"); H(39.95, "C3 G3 E4 G4", 1.0, .17, bright=1.1, a=.3, r=.12, kind="string"); H(39.4, "D4 A4", 1.5, .10, bright=1., a=1., r=.12, kind="choir")
    H(40.9, "D2 A2 D3 A3", 1.43, .22, bright=1.2, a=.05, r=.03, kind="string"); M.add(40.9, horns(P("D2"), 1.43, .05, .03), .4); M.add(41.45, horns(P("Eb2"), .88, .05, .03), .36); [D.add(a, drum(50, 1.4), .8) for a in (40.9, 41.45, 41.61, 41.77, 41.93)]; [D.add(a, drum(80, .4), g) for a, g in ((42.05, .5), (42.11, .55), (42.17, .6), (42.23, .7), (42.29, .85))]
    # 42.33 - 42.9 nothing at all. Then it stands up.
    H(42.95, "D1 D2 A2", 2.0, .26, bright=.6, a=.9, r=.8, kind="string")
    for t, ns, d in ((43.5, "D2 A2 D3 A3 F4", 1.25), (44.5, "Bb1 F2 Bb2 F3 D4", 1.15), (45.45, "G1 D2 G2 D3 Bb3", 1.35), (46.75, "D1 D2 A2 D3 A3 E4", 1.05), (47.65, "Bb1 Bb2 F3 D4", .8), (48.35, "C2 C3 G3 E4", .85)): H(t, ns, d, .18, bright=1.1, a=.12, r=.3, kind="string"); H(t, " ".join(ns.split()[-2:]), d, .11, bright=1.1, a=.2, r=.35, kind="choir"); D.add(t, drum(44, 2.), .62)
    for t, n, d in ((43.5, "D3", 1.05), (44.5, "A3", 1.0), (45.45, "G3", .80), (46.2, "E3", .5), (46.75, "D3", .9), (47.65, "F3", .7), (48.35, "G3", .8)): M.add(t, horns(P(n), d + .15, .07, .25, 1.3), .52); M.add(t, horns(P(n) - 12, d + .15, .07, .25), .34)
    M.add(44.75, lp(voice(73.4, 1.7, CALL, .25, 16), 1500), .75)                                   # the same call the mote made, sixteen times larger
    for i in range(9): D.add(47.65 + .18 * i, drum((50, 84, 84, 64)[i % 4], .7), (.6, .25, .3, .42)[i % 4])
    for n, g in (("A1", .3), ("E2", .2), ("Bb2", .16), ("E3", .15), ("Bb3", .12), ("C#4", .11)): M.add(49.1, ensemble(P(n), 2.33, 1.3, r=.03, kind="string", swell=sw(1.1)), g)
    for i in range(13): a = 49.15 + 2.2 * (1 - (1 - i / 13) ** 1.35); D.add(a, drum(52 if i % 2 == 0 else 78, .7), .25 + .035 * i)
    M.add(50.3, horns(P("A1"), 1.12, .7, .03, 1.4), .42)
    H(51.45, "D1 D2", 2.6, .22, bright=.8, a=.02, r=1.2, kind="string"); H(51.75, "D3 A3 D4 F#4 A4", 2.9, .125, bright=1.15, a=.8, r=1.0, kind="choir"); H(52.45, "G2 D3 B3 D4 G4 B4", 2.1, .115, bright=1.1, a=.5, r=1.0, kind="string"); H(52.45, "B4 D5 F#5", 2.0, .09, bright=1.2, a=.6, r=.9, kind="choir"); [M.add(a, horns(P(n), d, .15, .4, .8), .24) for a, n, d in ((52.45, "D3", .6), (52.95, "A3", .6), (53.45, "G3", .6), (53.95, "E3", .9))]
    # 54.3 the smallest sound in the film, inside the largest thing in it
    H(54.3, "D4 A4", 2.5, .05, bright=.4, a=.5, r=.8, kind="string"); [C.add(a, box(P(n), 3.), g, 0.) for a, n, g in ((54.62, "D6", .36), (55.05, "A5", .36), (55.42, "G5", .34), (55.86, "E5", .40), (56.3, "D6", .26))]
    # 56.75 and it does not end
    for n, g in (("D1", .34), ("A1", .22), ("D2", .22), ("Eb2", .14), ("A2", .15), ("D3", .13), ("Ab3", .10), ("D4", .10)): M.add(56.75, ensemble(P(n), 2.95, 1.4, r=.012, kind="string", swell=lambda u: .28 + .72 * u ** 2.2), g)
    H(58.2, "D4 A4 D5 E5", 1.5, .13, bright=1.3, r=.012, kind="choir", swell=sw(1.6)); D.add(56.75, drum(40, 2.5), .8); [M.add(a, horns(P(n), d, .06, .02 if a > 59 else .2, 1.4), .44) for a, n, d in ((57.4, "D3", .6), (57.95, "A3", .6), (58.5, "G3", .55), (59.02, "E3", .68))]
    a = 58.0; g = .25
    while a < 59.66: D.add(a, drum(50, .8), g); a += .30 - .22 * (a - 58) / 1.7; g += .045


def render(path="work/score.wav", stems=False):
    F, W, A, M, C, D = (Bus() for _ in range(6)); foley(F, W, A); score(M, C, D)
    small, large, wash = ir(.9, .8, 1), ir(3.6, .35, 2, .025), ir(5.2, .30, 3, .035); t = np.arange(F.x.shape[1]) / SR
    size = curve(t, (0, .25), (12, .35), (20, .5), (24.8, 1.), (30, .5), (35.25, .25), (37.3, .4), (41, .8), (54.2, .9), (54.5, .22), (56.7, .22), (56.8, 1.), (60, 1.))     # rooms grow with the animal
    W.x = shelf(W.x, 85, -6); A.x = shelf(A.x, 150, -11); M.x = shelf(M.x, 70, -3); D.x = shelf(D.x, 60, -3); air_ = curve(t, (0, .1), (20, .3), (27, .9), (68, .9)); M.x = M.x + hp(M.x, 1500, 1) * air_
    fx = F.x * curve(t, (0, 1.35), (2, 1.5), (4, 2.0), (9, 1.9), (18, 1.5), (20, 1.), (54.2, 1.), (54.4, 2.0), (56.6, 2.0), (56.8, 1.), (68, 1.)) + rev(F.x * .22, small) + rev(F.x * .22 * size, large) + W.x * .85 + rev(W.x * .42, large) + A.x; mu = M.x * .9 + rev(M.x * .42, wash) + C.x + rev(C.x * .50, large) + D.x * .95 + rev(D.x * .32, large)
    mu = mu * curve(t, (0, .62), (5.6, .62), (6.2, .78), (10.8, .66), (13.2, .95), (17, .95), (20, 1.15), (42, 1.15), (43.5, 1.45), (54, 1.5), (54.6, .95), (56.6, .95), (56.8, 1.2), (68, 1.2)); duck = lp(np.maximum(np.abs(fx).max(0) - .5, 0), 5, 1); mu = mu / (1 + .5 * np.maximum(duck, 0)); mix = fx * .92 + mu * 1.05
    # cuts to silence are part of the score: tails are choked where the picture asks for nothing
    hush = np.ones_like(t)
    for a, b, lo, fall, rise in ((35.27, 35.80, .10, .10, .6), (42.33, 42.88, .015, .035, .15), (46.58, 46.74, .30, .10, .006), (51.17, 51.44, .09, .13, .006), (59.70, 59.86, 0., .012, .002)): hush *= 1 - (1 - lo) * np.clip((t - a) / fall, 0, 1) * np.clip((b + rise - t) / rise, 0, 1)
    mix *= hush; mix[:, int(59.80 * SR):] = 0; q = metal(1.3, seed=35) * .30; i = int(59.86 * SR); mix[:, i:i + len(q)] += q * np.clip((60 * SR - 100 - np.arange(i, i + len(q))) / 2400, 0, 1)     # in the dark, the first sound of the film
    mix = hp(mix[:, :N], 24); mid, side = mix.sum(0) / 2, (mix[0] - mix[1]) / 2; side = hp(side, 110); mix = np.stack([mid + side, mid - side])
    mix *= .60
    # glue, then a look-ahead limiter
    e = np.sqrt(lp(np.maximum((mix ** 2).mean(0), 0), 7, 1).clip(1e-9)); mix = mix * (np.maximum(e, .17) / .17) ** -.28; mix *= 10 ** (float(os.environ.get("GAIN", 0)) / 20); mix = np.tanh(mix * .92) / .92
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    pk = np.abs(mix).max(0); g = np.minimum(1, .84 / np.maximum(pk, 1e-6)); g = uniform_filter1d(minimum_filter1d(g, 481), 241); mix = mix * g; mix[:, :240] *= np.linspace(0, 1, 240); d16 = (np.clip(mix + (rng.random(mix.shape) - rng.random(mix.shape)) / 8388608, -1, 1) * 8388607).astype("<i4"); b = d16.T.reshape(-1).view("u1").reshape(-1, 4)[:, :3].tobytes(); os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with wave.open(path, "wb") as f: f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR); f.writeframes(b)
    if stems: return mix, fx[:, :N], mu[:, :N]
    return mix


if __name__ == "__main__":
    import time; a = time.time(); mix, fx, mu = render(sys.argv[1] if len(sys.argv) > 1 else "work/score.wav", True); print("rendered in", round(time.time() - a, 1), "s, peak", round(float(np.abs(mix).max()), 3)); r = lambda x, i: 20 * np.log10(np.sqrt((x[:, i * SR // 2:(i + 1) * SR // 2] ** 2).mean()) + 1e-6)
    print("half-second levels, dB:  mix | foley | music"); [print(f"{i / 2:5.1f}  " + "   ".join(f"{r(mix, i + j):4.0f}|{r(fx, i + j):4.0f}|{r(mu, i + j):4.0f}" for j in range(8))) for i in range(0, 120, 8)]
