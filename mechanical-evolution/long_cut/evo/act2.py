"""18-30 s. The stilts fail in the wind, so it becomes a sail. The sail drowns, so it becomes a ray."""
from .direct import *
from .worlds import hB, hC, LAST, Ocean, ocean_grid, ocean_mesh, SEA_D
from .colossus import nested_head
from .mesh import *
from .act1 import HIP, hip, pole, strider, PLATE, V
H = lambda x, z: float(hB(x, z))
DUSKY = dict(zenith=(.12, .17, .28), horizon=(.98, .62, .34), haze=.022, hazeG=.80, ground=(.30, .20, .12), sunSize=.02, horizonPow=3.0, moonR=.13, moonDir=(.5, .30, 1), moonLight=(1, .30, -.1), moonGain=.60)
FR = dict(fogCol=[.95, .66, .40], fogD=.0010, fogAmb=[.55, .40, .30], fogH=22., fogG=.70, fogMax=900., sandCol=[.70, .42, .22], ripple=1., bounces=4, tileA=60., tileB=17.)
GR = dict(exposure=1.0, contrast=1.32, sat=1.22, gain=[1.03, 1.0, .94], lift=[.003, .003, .010], vig=.45)
_oc = Ocean((60., 17.), V=7., amp=.45, seed=4)


def crest(z0):  # nearest dune crest past z0 on the centre line
    z = np.arange(z0, z0 + 75, .25); h = hB(0 * z, z); return float(z[np.argmax(h)])
C1 = crest(20.); C2 = crest(C1 + 20); C3 = crest(C2 + 20); C4 = crest(C3 + 20)


def relics(o, head=False):
    """A graveyard of machines the size of hills: the ones that stopped changing."""
    G = lambda n, x, y, z, r, yaw, lean, sp=0.: o.add(n, T(x, float(hB(x, z)) + y * r, z) @ Ry(yaw) @ Rx(lean) @ Rz(sp) @ S(r, r, r), mat=RUST, ds=r, tint=(.80, .66, .52))
    z = C1 - 13; G("g60", -92, .30, z - 150, 58, .30, -.16, .2); G("g40", -26, .05, z - 235, 62, -.5, .22, .5); G("g60", -190, .1, z - 215, 70, .9, .1)
    for i in range(8): r = 30 * np.sin(np.pi * (i + 1.6) / 10.5); x, zz = -34 + i * 11.5, z - 118 - i * 3; [o.add("crib", T(x, float(hB(x, zz)) + r * .45, zz) @ Ry(1.35) @ Rx(.06 * np.sin(i * 5)) @ S(q * r, r, r * 1.3), mat=RUST, ds=r, tint=(.95, .82, .66)) for q in (-1, 1)]
    p = ride(22.75)
    if head: x, zz = p[0] + 100, p[2] - 62; nested_head(o, T(x, float(hB(x, zz)) + 14, zz) @ Ry(-1.0) @ Rx(.12) @ Rz(.42) @ S(30.), dict(gear=.3, iris=.2, lid=(.98, .9), glow=0., cp=.5, corez=.004, cbrow=.1, face=0., ap=1., flare=2.1, petal=(1.04, .84, .52)))
    G("g60", p[0] + 190, .15, p[2] - 20, 56, -1.2, .2)
    G("g60", 72, .62, C4 + 300, 132, -.10, -.05, .30); G("g40", -95, -.25, C4 + 390, 90, .5, .16)


def bolt(o, a, b, seed, w, I, lv=7, spread=.16):
    """A lightning channel: midpoint-displaced path with forks, as thin emitters."""
    r = np.random.default_rng(seed); P = np.array([a, b], float); d = np.linalg.norm(P[1] - P[0]) * spread
    for _ in range(lv): m = (P[1:] + P[:-1]) / 2 + r.normal(size=(len(P) - 1, 3)) * d * (1, .45, .5); Q = np.empty((len(P) + len(m), 3)); Q[::2], Q[1::2] = P, m; P = Q; d *= .53
    u = P[1:] - P[:-1]; L = np.linalg.norm(u, axis=1); u = u / L[:, None]; s_ = np.cross(u, (0, 0, 1.)); s_ /= np.linalg.norm(s_, axis=1, keepdims=True) + 1e-9; M = np.zeros((len(u), 4, 4)); M[:, 3, 3] = 1; M[:, :3, 0] = s_ * w; M[:, :3, 1] = u * L[:, None] * .62; M[:, :3, 2] = np.cross(s_, u) * w; M[:, :3, 3] = (P[1:] + P[:-1]) / 2; o.many("drop", M, mat=EMIT, tint=I)
    if lv > 5:
        for k in r.choice(np.arange(12, len(P) - 30), 5, replace=False): e = P[k] + (P[-1] - P[k]) * r.uniform(.25, .6) + r.normal(size=3) * (26, 5, 6); bolt(o, P[k], e, seed * 7 + int(k), w * .5, tuple(np.multiply(I, .4)), 5, .18)


# ---- 18-20.1: the wind arrives ------------------------------------------------------------------------------------------
def dwalk(t): return T(0, 0, C1 - 13 + (t - 18) * 6.2)
@shot("storm front", 18.0, 20.15, "dunes")
def s10(o, t, T_):
    t = t + 18.0; gust = key(t, (18.7, 0), (19.15, 1, "in")); fall = key(t, (19.45, 0), (20.42, 1, "in")); hz = key(t, (18.0, 1), (18.62, 0, "out")); P = dwalk(min(t, 19.2) + max(t - 19.2, 0) * .3); C = .95; f, sw = gait(dwalk, min(t, 19.2) + max(t - 19.2, 0) * .3, C, .60, (.02, .52, .77, .27), [(-2.2, 5.0), (2.1, 5.0), (-2.4, -4.4), (2.3, -4.4)], 2.4, H); z = P[2, 3]; sh = gust * (.12 * np.sin(t * 31) + .08 * np.sin(t * 47)); gy = float(np.mean([q[1] for q in f]))
    B = T(1.3 * gust + 5.0 * fall + .2 * np.sin(t * 6), gy + 7.0 - 1.4 * gust - 4.2 * fall + .2 * np.sin(t / C * 2 * TAU), z) @ Rz(-.34 * gust - .75 * fall + sh * .5) @ Rx(.08 + .22 * gust); f = [q + V(1.5 * fall * (1 + (i % 2)), (1.6 * np.sin(fall * 2.6 + i) if i in (0, 2) else 0) * fall, 0) for i, q in enumerate(f)]
    one = {p: 1. for p in PLATE}; strider(o, B, f, [1.] * 4, one, t * 1.5, ant=2.0, wig=(.5 * gust + sh, .5 * gust - sh), bend=mix(1.25, .7, gust), lid=(mix(.1, .55, gust), mix(.05, .3, gust)), toes=[mix(.9, .1, s) for s in sw])
    thin = key(t, (19.08, 1), (19.6, .16, "out")); wall = mix(-330, -26, key(t, (18.0, 0), (19.2, 1, "in"))); P_ = [((x, 26 + 5 * np.sin(x), z + wall + 22 * np.cos(x * .03)), r, (.92, .60, .34), .055 * thin, .9) for x, r in ((-150, 82), (-70, 74), (0, 86), (80, 78), (170, 88))] + [((x, y_, z + wall - 30 + 14 * np.cos(x * .05)), r, (.60, .42, .30), .050 * thin, 1.0) for x, y_, r in ((-190, 105, 80), (-95, 120, 84), (5, 128, 90), (110, 112, 84), (215, 118, 90))]
    e = path3(t, [(18.0, (15, gy + 1.8, z + 21)), (19.2, (14, gy + 1.2, z + 17)), (20.15, (13, gy + 1.6, z + 15))]); a = path3(t, [(18, (-1, gy + 8.0, z - 8)), (19.2, (1, gy + 6.2, z - 1)), (20.15, (4, gy + 3.4, z))])
    relics(o)
    for ta, lx, ly, lc in ((18.42, -120, 34, 1.), (18.50, -118, 30, .6), (18.86, -40, 40, 1.3), (18.93, -36, 38, .7)): fl = np.exp(-max(t - ta, 0) / .05) * (t >= ta) * lc; o.light((lx, gy + ly, z + wall + 6), 16, V(.62, .76, 1.) * (240 * fl + 1e-4)); fl > .03 and bolt(o, (lx * .8 - 14, gy + 125, z + wall + 30), (lx * .8 + 12, gy - 2, z + wall + 34), int(ta * 100), .34, (26 * fl, 32 * fl, 44 * fl))
    grit(o, e, t, T_, 5200, (34, 16, 34), (62, -2, 46), .034, 5, gust); grit(o, e, t, T_, 2600, (60, 5, 60), (70, -1, 52), .05, 6, max(gust, .8 * hz))
    return dict(cam=cam(e, a, 52, pt(B, 0, 0, 0), .007, shake=.004 + .016 * gust, t=t, f=5.), sky=sky((-.75, .27, .42), (13, 7.6, 3.6), **dict(DUSKY, zenith=tuple(np.multiply(DUSKY["zenith"], mix(1, .45, gust))))), frame=dict(FR, fogD=mix(.0010, .0088, gust) + .055 * hz ** 1.5, fogAmb=[mix(q, q * .45, gust) for q in FR["fogAmb"]], wind=[62, 0, 46], fogNoise=max(1.5 * gust, 1.2 * hz), fogScale=.042), grade=dict(GR, contrast=mix(GR["contrast"], 1.55, gust), exposure=mix(1.0, .92, gust)), puffs=puffs(P_))


# ---- 20.15-21.9: legs fold into runners and masts, plates to keel, fans unfurl -------------------------------------------------
def sailer(o, B, fold, fan_, unf, spin, heel=0., wave=None, iris=.8, lid=(.35, .2), run=1., ant=1.6, glow=1., wing=0., tail=0., lamp=0., hoop=1., tailbend=(0, 0), limp=0., skis=None, wig=(0, 0), wsc=1., brow_=.05, feet=None, back=None, folds=None, plates=None, mast=1., deck=None, turn=0., wings=None, grow=None, legwing=None):
    """folds, plates: legs and their plates one at a time (0 bow left, 1 bow right, 2, 3 stern); mast: the closed deck runs up out of the hip; deck: blades ratchet open; fold: stilts -> runners/masts; fan_: deck opens; unf: outer blades swing out; wing: sails lie down into fins; tail: vertebrae telescope out."""
    core(o, B, iris, lid, glow, spin, [0, .05, .05, 0, .05, .05], brow_, which=(3,)); D = B[:3, :3]; fold_ = fold; wing0 = wing
    for i in range(4):
        sx, sz = HIP[i]; h = hip(B, i); fold = fold_ if folds is None else folds[i]; pf = fold if plates is None else plates[i]
        wing = wing0 if legwing is None else legwing[i]
        if i < 2: # bow runners
            fs = pt(B, sx * 3.0, -2.9, 5.2); ff = pt(B, sx * mix(2.1, 1.30, max(wing, 0)), mix(-1.46, -1.10, wing), mix(3.1, 2.1, wing)); f = mix(fs, ff, fold); pl = D @ (V(sx * mix(1.0, 1.4, fold), mix(1.2, .1, fold), .2)); L1, L2 = mix(4.6, mix(1.7, 1.05, wing), fold), mix(6.2, mix(2.6, 1.30, wing), fold)
        else: fs = pt(B, sx * 3.0, -2.9, -4.4); ff = pt(B, sx * mix(1.9, 1.30, wing), mix(-1.46, -1.10, wing), mix(-2.5, -2.3, wing)); f = mix(fs, ff, fold); pl = D @ (V(sx * mix(1.0, 1.4, fold), mix(1.2, .1, fold), -.2)); L1, L2 = mix(4.6, mix(1.6, 1.05, wing), fold), mix(6.2, mix(2.2, 1.30, wing), fold)
        if feet is not None: f = feet[i]
        F, G_, K = leg(o, h, f, pl, L1, L2, r=.105, n=(5, 6), toes=mix(.6, 0, fold), k=1.15)
        p = {1: 1, 0: 5, 3: 2, 2: 4}[i]; A = armour(F, .105); R = look(f + D @ V(0, mix(-.02, .10, wing), -.95 if i < 2 else -1.65), D[:, 2], D[:, 1]) @ T(0, .0, 0) @ Rz(np.pi) @ S(1.25, .58, 1.55); W = (petal_frame(B, p, .10 if p in (2, 4) else .85)); X = mlerp(A, mlerp(R, W, ease(wing)), ease(pf), D[:, 0] * sx * 1.7 + D[:, 1] * .2); plate(o, X, p)
    fold = fold_; wing_, unf_ = wing0, unf
    for s in (-1, 1): # the fans are hinged on the rear hips; the mast angle lays them flat as wings
        wing = wing_ if wings is None else wings[s > 0][0]; unf = unf_ if wings is None else wings[s > 0][1]
        mst = B @ T(s * .50, .45, -1.85 - .50 * s) @ Ry(-.30) @ Rz(-s * .12 - s * limp) @ Rx(-.16); wf = np.eye(4); wf[:3, 0], wf[:3, 1], wf[:3, 2] = (0, 0, -1), (s, 0, 0), (0, -s, 0); up_ = mlerp(mst, B @ T(s * 1.24, .22, -.45) @ wf, ease(wing), D[:, 1] * .8); sf = max(fold, .02) if deck is None else 1.
        wf_ = wave(s) if wave else (lambda f: 0.); fan(o, up_ @ S(sf * mix(.30, 1, mast), sf * mix(.03, 1, mast), sf * mix(.30, 1, mast)), 9, mix(.02, mix(1.75, 1.95, wing), fan_), 6.4 * wsc, unf, deck=deck, turn=turn * s, side=1, start=(mix(-.95, -.70, wing) * fan_ if back is None else back), wave=lambda f: wf_(f) * mix(1, -s, ease(wing)), curl=.0)
        o.add("coxa", up_ @ S(1.1)); hb = pt(up_, 0, 0, 0); [(o.add("prod", look(a_, hb - a_, D[:, 1]) @ S(.055, .055, np.linalg.norm(hb - a_))), o.add("pend", T(*a_) @ S(.07))) for a_ in (pt(B, s * .56, .34, -.52), pt(B, s * .52, -.18, -.66))]      # the hub stands clear of the shell on two stays
        if mast < 1 or deck is not None: q0, q1 = pt(up_, -.10, .15, -.16), pt(up_, -.10, .35 + 2.6 * mast, -.12); bone(o, q0, q1, D[:, 0], .062, 4, .34)      # the ram that lifts the deck
    if tail > 0: spine(o, B @ T(0, 0, -1.34), 13, .46 * tail, 1.35, .30, bend=lambda f: (tailbend[0] * (.3 + f), tailbend[1] * np.cos(f * 4.2)), hoops=hoop, spikes=.0 + .5 * tail, **({} if grow is None else dict(grow=grow)))
    return antennae(o, B, L=ant, up=.55, bend=(.3, .3), wig=wig, lamp=lamp, r=.034)


TB = (3.4, C1 + 2.6)
# One clock for three shots, in seconds from touchdown: it lands and digs in; four legs fold, one after another; the decks run up and
# ratchet open blade by blade; the outer blades swing over; the wind finds them.
FOLD = {0: .42, 3: .82, 1: 1.22, 2: 1.62}; ORDER = (0, 3, 1, 2)
UP = (2.22, 3.10); DECK = (2.98, 4.55); FLIP = (4.42, 5.60); FILL = 5.50
def pose(u):
    x, z = TB; land = key(u, (0, 0), (.24, 1, "in")); drag = 2.0 * (1 - np.exp(-u * 2.6)) + .32 * u + 7.2 * max(u - FILL, 0) ** 2; z2 = z + drag; g = H(x, z2); roll = key(u, (0, -.70), (.30, .16, "out"), (.55, -.06), (.8, .0)); gust = .035 * np.sin(u * 5.1) + .02 * np.sin(u * 8.3)
    jolt = sum(.05 * np.exp(-max(u - a - d, 0) * 10) * np.sin((u - a - d) * 36) * (u > a + d) * (1 if i in (0, 2) else -1) for i, a in FOLD.items() for d in (.42, .78)); down = sum(key(u, (a, 0), (a + .45, .25)) for a in FOLD.values()); fl = key(u, (FILL, 0), (FILL + .3, 1))
    list_ = sum((.09 if i in (0, 2) else -.09) * key(u, (a, 0), (a + .4, 1), (a + 1.0, 0)) for i, a in FOLD.items()); pit = sum((.05 if i < 2 else -.05) * key(u, (a, 0), (a + .4, 1), (a + 1.0, 0)) for i, a in FOLD.items())
    y = mix(mix(4.0, 2.35, land), 1.62, down); return T(x, g + y + .22 * np.exp(-max(u - .24, 0) * 6) * np.sin((u - .24) * 24) * (u > .24), z2) @ Rz(roll + jolt + list_ + gust * (1 - fl) * .8 + .16 * fl * np.exp(-max(u - FILL, 0) * 2.5) * np.sin((u - FILL) * 9)) @ Rx(mix(.35, .02, land) + pit - .13 * fl), drag
def machine(o, u):
    B, drag = pose(u); x, z = TB; g = H(x, z + drag); folds = {i: clicks(u, a, a + .62, 3, .28) for i, a in FOLD.items()}; plates = {i: key(u, (a + .42, 0), (a + .80, 1)) for i, a in FOLD.items()}; feet = []
    for i in range(4):
        sx, sz = HIP[i]; k = folds[i]; P0 = V(x + sx * 3.4, 0, z + 2.2 * key(u, (0, 0), (1.0, 1, "out")) + (5.4 if i < 2 else -4.6) + .8 * sx * sz); P0[1] = H(P0[0], P0[2]); lift = key(u, (0, 1.8), (.20 + .05 * i, 0)); P1 = pt(B, sx * 2.1, 0, 3.1 if i < 2 else -2.5); P1[1] = H(P1[0], P1[2]) + .24; feet.append(mix(P0, P1, k) + V(0, lift + .8 * np.sin(np.pi * k), 0))
    mast = clicks(u, *UP, 4, .3); deck = clicks(u, *DECK, 8, .42); unf = lambda f: key(u, (FLIP[0] + .85 * f, 0), (FLIP[0] + .85 * f + .30, 1.03), (FLIP[0] + .85 * f + .38, 1)); fill = key(u, (FILL, 0), (FILL + .35, 1.2, "out"), (FILL + .7, 1)); flut = .02 + .05 * key(u, (DECK[0], 0), (FLIP[1], 1))
    spin = 1.6 * sum(clicks(u, a, a + .8, 3) for a in FOLD.values()) + 7 * mast + 9 * deck + 5 * max(u - FLIP[0], 0); f0 = float(min(folds.values()))
    with stagewise(): sailer(o, B, 1., 1., unf, spin, wave=lambda s: (lambda f: flut * np.sin(u * 26 + f * 5 + s) * (1 - .4 * fill) + .32 * fill), iris=key(u, (.05, .35), (.8, .5), (2.4, .6), (5.3, .7), (5.6, 1.)), lid=(key(u, (0, .9), (.4, .5), (5.3, .40), (5.6, .1)), key(u, (0, .9), (.4, .35), (5.6, .1))), feet=feet, folds=folds, plates=plates, mast=mast, deck=deck, turn=8.5 * deck, wig=(.3 + .1 * np.sin(u * 31), .3 + .1 * np.sin(u * 28)))
    return B, drag, g, deck, fill
def desert(o, u, T_, e, B, drag, g, c, fov, focus, ap, storm, shake=.008, exposure=1.15, ps=(), fog=1.):
    x, z = TB; z2 = z + drag
    for n_, dx, dz, r_, yw, ln_, up_ in (("g60", 62, -64, 40, -.75, .22, .12), ("g40", 112, -58, 46, .3, -.3, -.1)): o.add(n_, T(x + dx, float(hB(x + dx, z + dz)) + up_ * r_, z + dz) @ Ry(yw) @ Rx(ln_) @ S(r_, r_, r_), mat=RUST, ds=r_)
    for i in range(6): r_ = 17 + 5 * np.sin(i * .7); qx, qz = x + 18 + i * 9, z - 58 + i * 2; [o.add("crib", T(qx, float(hB(qx, qz)) + r_ * .4, qz) @ Ry(1.1) @ S(q * r_, r_, r_ * 1.3), mat=RUST, ds=r_) for q in (-1, 1)]
    grit(o, (x - 5, g + 2, z + 6), u, T_, 2600, (24, 9, 24), (46, -1, 34), .022, 5, storm)
    return dict(cam=cam(e, c, fov, focus, ap, shake=shake, t=u, f=5.), sky=sky((-.75, .30, .36), (13, 7.6, 3.6), **dict(DUSKY, zenith=tuple(np.multiply(DUSKY['zenith'], mix(1, .45, storm))))), frame=dict(FR, fogD=mix(.0062, .0125, storm) * fog, fogAmb=[q * mix(.8, .55, storm) for q in FR['fogAmb']], wind=[34, 0, 26], fogNoise=.9, fogScale=.030, fogMax=mix(300., 900., storm)), grade=dict(GR, exposure=exposure, contrast=1.5), puffs=puffs([*ps, ((x + 2, g + 2, z2 - 5), 7, (.95, .64, .36), .08)]))
def kick(o, u, B):
    """Sand thrown by every strut that hits the ground."""
    x, z = TB; debris(o, "peb", u, .20, 240, (x, H(x, z + 1) + .2, z + 1), (2, 4, 3), (3, 2, 3, .1), 22, .045, 21, life=1.6, tint=(1.0, .8, .6))
    for i, a in FOLD.items(): sx, sz = HIP[i]; q = pt(pose(a + .6)[0], sx * 2.1, 0, 3.1 if i < 2 else -2.5); q[1] = H(q[0], q[2]) + .1; debris(o, "peb", u, a + .58, 70, q, (sx * .8, 1.8, .4), (.9, .8, .9, .10), 18, .035, 60 + i, life=1.4, tint=(1.0, .8, .6))


@shot("brace", 0., 2.45, "dunes")
def s11a(o, t, T_):
    """It lands on its stilts, digs in, and takes them apart leg by leg."""
    u = t; B, drag, g, *_ = machine(o, u); kick(o, u, B); x, z = TB; e = path3(u, [(0, (x - 8.6, g + 1.7, z + 7.6)), (1.1, (x - 7.6, g + 1.5, z + 8.8)), (2.45, (x - 5.7, g + 1.5, z + 8.4))]); a = (x + 0., g + key(u, (0, 3.0), (.5, 2.0, "out"), (2.45, 1.7)), z + drag + .5)
    land = key(u, (0, 0), (.24, 1)); return desert(o, u, T_, e, B, drag, g, a, key(u, (0, 46), (2.45, 38, 'lin')), pt(B, 0, 0, .3), .03, key(u, (0, 1), (2.45, .7)), .010, ps=[((x + 1, g + .3, z + drag - .5), 2.5 + 3.5 * land, (.95, .64, .36), .5 * key(u, (.15, 0), (.3, 1), (1.6, .10)), 1.4)])


@shot("blades", 2.45, 4.62, "dunes")
def s11b(o, t, T_):
    """At the hinge: the ram lifts the closed deck, then the hub turns one tooth at a time and leaves a blade behind on each."""
    u = t + 2.45; B, drag, g, deck, _ = machine(o, u); c = B[:3, 3]; e = c + path3(u, [(2.45, (-3.1, 1.6, 2.5)), (3.2, (-3.9, 2.0, 3.1)), (4.62, (-5.4, 2.6, 4.7))]); a = c + path3(u, [(2.45, (-.35, .7, -.3)), (3.2, (-.5, 1.5, -.5)), (4.62, (-.6, 2.2, -.6))]); return desert(o, u, T_, e, B, drag, g, a, key(u, (2.45, 40), (4.62, 49, 'lin')), pt(B, -.7, 1.3, -.4), .022, .62, .005, 1.2, fog=.7)


@shot("set sail", 4.62, 7.02, "dunes")
def s11c(o, t, T_):
    """The outer blades swing over and lock, the wind fills them, and it goes."""
    u = t + 4.62; B, drag, g, _, fill = machine(o, u); x, z = TB; z2 = z + drag; e = path3(u, [(4.62, (x - 9.0, H(x - 9.0, z + 12) + 1.9, z + 11.8)), (5.75, (x - 9.4, H(x - 9.4, z + 14.4) + 1.8, z + 14.4)), (7.02, (x - 10.0, H(x - 10.0, z + 21) + 2.1, z + 21.))]); a = (x - .2, g + 3.7, z2 + .3); go = key(u, (FILL, 0), (6.7, 1))
    for s in (-1, 1): debris(o, "peb", u, FILL + .15, 160, pt(B, s * 2.1, -1.5, -2.6), (s * 1.5, 3.2, -7), (1.2, 1.2, 2.0, .9), 20, .045, 70 + s, life=1.2, tint=(1, .8, .6))
    return desert(o, u, T_, e, B, drag, g, a, 52, pt(B, 0, 0, 0), .02, key(u, (4.62, .6), (7.02, .38)), .008 + .008 * go, ps=[((x + s * 2, g + .4, z2 - 3 - 2 * go), 1.6 + 2.5 * go, (.97, .66, .38), .45 * go, 1.1) for s in (-1, 1)])


# ---- 21.95-24.7: riding the storm ---------------------------------------------------------------------------------------------
def ride(t): # position along the run; leaves the last crest at tj
    z = C2 - 40 + (t - 21.95) * 52; return V(6 * np.sin(z * .035), 0, z)
def smooth_h(x, z): return float(np.mean([hB(x, z + d) for d in (-2.6, -1.3, 0, 1.3, 2.6)]))
@shot("ride", 21.95, 23.3, "dunes")
def s12(o, t, T_):
    t = t + 21.95; p, q = ride(t), ride(t + .04); y = lambda p: smooth_h(p[0], p[2]); d = q - p; d[1] = y(q) - y(p); tl = np.arctan2(d[0], d[2]); heel = -.28 * np.cos(p[2] * .035) - .1; hop = max(0, np.sin(t * 9)) * .15; B = T(p[0], y(p) + 1.68 + hop, p[2]) @ Ry(tl) @ Rx(-np.arctan2(d[1], np.hypot(d[0], d[2])) * .9) @ Rz(heel + .03 * np.sin(t * 23)); sailer(o, B, 1, 1, 1, t * 9, wave=lambda s: (lambda f: .34 + .05 * np.sin(t * 34 + f * 6 + s)), iris=.9, lid=(.30, .2), wig=(.75, .7)); g = y(p)
    relics(o, True)
    S_ = [((p[0] + s * 2.1, g + .5 + k * .35, p[2] - 1.5 - k * 3.4), 1.1 + k * .75, (.97, .66, .38), .55 / (1 + k * .7), 1.1) for k in range(5) for s in (-1, 1)]
    for s in (-1, 1): debris_trail(o, t, lambda a: (lambda r: V(r[0] + s * 2.1, y(r) + .15, r[2] + 2.5))(ride(a)), 260, 31 + s, V(s * 5, 6.5, 30), 26, .05)
    e = p + V(-9.5, 0, key(t, (21.95, 9.5), (23.3, 5.5))); e[1] = max(smooth_h(e[0], e[2]), smooth_h(e[0] + 2, e[2])) + 1.7; a = p + V(.2, g + 2.9, key(t, (21.95, 0), (23.3, 2.0))); return dict(cam=cam(e, a, 52, pt(B, 0, 0, 0), .02, shake=.008, t=t, f=6., roll=.05), sky=sky((.55, .26, .66), (14, 8, 3.8), **dict(DUSKY, zenith=tuple(np.multiply(DUSKY['zenith'], mix(.72, 1, key(t, (21.95, 0), (23.3, 1))))))), frame=dict(FR, fogD=key(t, (21.95, .0088), (23.0, .0042)), wind=[20, 0, 40], fogNoise=.8, fogScale=.025), grade=dict(GR, exposure=1.05), puffs=puffs(S_))


def debris_trail(o, t, src, n, seed, vel, g, size, life=.55, name="peb", tint=(1, .8, .6), mat=None):
    r = np.random.default_rng(seed); a = r.random(n) * life; a = (a + t) % life; b = t - a; d = r.normal(size=(n, 3)) * .30 + 1; P = np.array([src(x) for x in b]); v = vel * d * r.uniform(.3, 1.1, n)[:, None]; p = P + v * a[:, None]; p[:, 1] -= .5 * g * a * a; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; s = size * (r.random(n) ** 2 * 1.8 + .3)
    for i in range(3): M[:, i, i] = s
    M[:, :3, 3] = p; o.many(name, M, tint=tint, mat=mat)


TJ = 23.62
def leap(t):
    s = key(t, (23.3, 23.3), (23.7, 23.68, "lin"), (24.7, 24.20, "lin")); z = C4 - 15 + (s - 23.3) * 46; zj = C4 - 1.; tz = max(z - zj, 0) / 46; x = 0.; y = (smooth_h(x, z) if z < zj else smooth_h(x, zj) + 17 * tz - 17 * tz * tz) + 1.68; return V(x, y, z), tz, s
@shot("leap", 23.3, 24.7, "dunes")
def s13(o, t, T_):
    t = t + 23.3; p, tz, s = leap(t); q, _, _ = leap(t + .03); d = q - p; B = T(*p) @ Rx(-np.arctan2(d[1], d[2]) * .8) @ Rz(.10 * np.sin(s * 5)); sailer(o, B, 1, 1, 1, s * 9, wave=lambda sd: (lambda f: mix(.32, -.12, key(t, (23.7, 0), (24.4, 1))) + .06 * np.sin(s * 30 + f * 6 + sd)), iris=1., lid=(.05, .05), wig=(.4, .4), wing=.0); zj = C4 - 1; g = H(0, zj); debris(o, "peb", s, 23.60, 500, (0, g + .3, zj), (0, 6, 34), (3.5, 3, 7, .08), 14, .05, 41, tint=(1, .8, .6))
    relics(o)
    e = path3(t, [(23.3, (-7.5, H(-7.5, zj - 9) + 1.6, zj - 9)), (24.7, (-8.5, H(-8.5, zj - 6) + 2.2, zj - 6))]); a = p + V(-.4, mix(1.5, .4, key(t, (23.4, 0), (24.2, 1))), 0); return dict(cam=cam(e, a, 56, p, .02, shake=.004, t=t), sky=sky((.34, .20, .85), (15, 8, 3.6), **DUSKY), frame=dict(FR, fogD=.0030, wind=[10, 0, 40], fogNoise=.7, fogScale=.025), grade=dict(GR, exposure=1.1), puffs=puffs([((0, g + .6 + 1.5 * tz, zj + 1 + 8 * tz), 2.5 + 7 * tz, (.97, .66, .38), .5 / (1 + 5 * tz)), ((0, g + .2, zj - 3), 3, (.97, .66, .38), .3)]))


# ---- 24.7-30: the sea --------------------------------------------------------------------------------------------------------------
DEEP = dict(zenith=(.25, .42, .55), horizon=(.55, .62, .62), haze=.01, ground=(.02, .05, .06), sunSize=.02)
UW = dict(fogCol=[.50, .86, .90], fogD=.0085, fogAmb=[.008, .038, .056], fogH=1e6, fogG=.62, fogMax=260., underwater=1., waterY=0., waterAbs=[.030, .0095, .0062], caustic=1., deep=[.01, .06, .07], bounces=4, tileA=60., tileB=17.)
GU = dict(exposure=1.7, contrast=1.30, sat=1.12, gain=[1.0, 1.0, 1.0], lift=[.0, .003, .007], vig=.5)
_G = ocean_grid(700., 2.4)
def surface(t, x, z, extra=None): f = _oc.fields(t); return dict(water=f, dyn=dict(ocean=ocean_mesh(_oc, f, _G[0] + x, _G[1] + z, 0., extra)))


def bubbles(o, t, src, n, seed, rise=5., size=.10, life=2.2, spread=1.2, tail=V(0, 0, 0)):
    r = np.random.default_rng(seed); a = (r.random(n) * life + t) % life; b = t - a; P = np.array([src(x) for x in b]); d = r.normal(size=(n, 3)) * spread; s = size * (r.random(n) ** 3 * 2.4 + .25) * np.clip(a * 6, 0, 1); wv = np.stack([np.sin(a * 9 + r.random(n) * 6), 0 * a, np.cos(a * 8 + r.random(n) * 6)], 1) * .15; p = P + d * (.4 + .8 * a[:, None]) + wv + tail * a[:, None]; p[:, 1] += rise * a; s = np.where(p[:, 1] > -.6, 1e-4, s); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, 0, 0] = s * 1.15; M[:, 1, 1] = s * .85; M[:, 2, 2] = s; M[:, :3, 3] = p; o.many("bub", M)


def snowfield(o, c, t, n=900, R=26, seed=5, size=.018):
    r = np.random.default_rng(seed); p = r.random((n, 3)) * 2 * R + [.3 * t, -.4 * t, .2 * t]; p = (p - c + R) % (2 * R) - R + c; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; s = size * r.uniform(.5, 2, n)
    for i in range(3): M[:, i, i] = s
    M[:, :3, 3] = p; o.many("drop", M, tint=(.8, .9, .9))


def sink(t): return V(0, key(t, (24.7, 4.0), (24.82, 1.0, "lin"), (25.25, -9.0, "out"), (26.35, -16.0, "lin")), -8 + key(t, (24.7, 0), (26.35, 7, "out")))
@shot("drown", 24.7, 26.35, "sea")
def s14(o, t, T_):
    t = t + 24.7; p = sink(t); k = key(t, (24.8, 0), (25.4, 1)); st = key(t, (25.75, 0), (26.35, 1)); B = T(*p) @ Rx(.55 - .3 * k + .1 * np.sin(t * 3)) @ Rz(.55 * k + .12 * np.sin(t * 2.3)) @ Ry(.4 * k); flick = 1. if t < 25.2 else mix(1, .18, key(t, (25.2, 0), (25.7, 1))) * (.75 + .25 * np.sign(np.sin(t * 43)))
    sailer(o, B, 1, mix(1, .55, k), mix(1, .75, k), t, wave=lambda s: (lambda f: -.55 * k * s * 0 - .5 * k + .14 * np.sin(t * 3 + f * 5 + s)), limp=.35 * k, iris=mix(1., .35, k), lid=(mix(0, .5, k), mix(0, .4, k)), glow=flick, wig=(-.4 * k + .2 * np.sin(t * 3), -.3 * k), ant=1.6)
    bubbles(o, t, lambda a: sink(max(a, 24.82)) + V(0, .4, 0), 700, 51, 5.5, .13, 1.5, 1.4); 
    def ex(X, Z): r = np.hypot(X - 0, Z + 7.6); a = max(t - 24.82, 0); return (2.2 * np.exp(-((r - a * 9) / 1.6) ** 2) * np.exp(-a * 1.4) - 2.5 * np.exp(-(r / 2.4) ** 2) * np.exp(-a * 3) * (a > 0), np.zeros_like(X), np.zeros_like(X), 1.)
    e = path3(t, [(24.7, (4.5, -8.5, 5.5)), (25.3, (5.5, -11.5, 4.5)), (26.35, (5.2, -17.2, 6.4))]); a = path3(t, [(24.7, (0, 0.5, -8)), (25.3, (0, -7.5, -5)), (26.35, (0, -15.6, -1.2))]); return dict(**surface(t, 0, 0, ex), cam=cam(e, a, 58, p, .02, shake=.008, t=t, f=1.6), sky=sky((.25, .86, -.35), (16, 14, 11), **DEEP), frame=UW, grade=dict(GU, exposure=key(t, (24.7, 1.5), (26.35, 1.25))), puffs=puffs([((0, -2 - 3 * k, -7), 5, (.8, .95, 1.), .10 * (1 - k * .8))]))


def swim(t): u = max(t - 27.25, 0); z = key(t, (26.35, -1.0), (27.25, 3.0, "lin")) if t < 27.25 else 3. + u * 5 + 20 * u * u - 2.6 * u ** 3; y = key(t, (26.35, -16), (27.2, -17.5), (28.4, -43), (29.3, -46), (30.0, -43)); return V(3.0 * np.sin((z - 3) * .04), y, z)
def ray_pose(t):
    p, q = swim(t), swim(t + .05); d = q - p; act = key(t, (27.0, 0), (27.6, 1)); return T(*p) @ Ry(np.arctan2(d[0], d[2]) * act) @ Rx(mix(.25, -np.arctan2(d[1], np.hypot(d[0], d[2])), act)) @ Rz(mix(.55, 0, key(t, (26.4, 0), (27.1, 1))) + act * .22 * np.sin((p[2] - 3) * .04 + 1.8))
def ray(o, t, B, u=9.):
    """u: seconds on screen since the change began. One mast lies down and opens, then the other, then the tail runs out bone by bone."""
    W = [(clicks(u, a, a + .95, 3, .22), key(u, (a + .55, 0), (a + 1.25, 1))) for a in (.50, .0)]; w = .5 * (W[0][0] + W[1][0]); op = .5 * (W[0][1] + W[1][1]); gr = key(u, (1.45, 0), (2.55, 1, "lin")); fl = key(u, (1.9, 0), (2.7, 1)); lamp = key(u, (1.7, 0), (1.8, 1.3), (1.87, .2), (2.0, 1)); ph = t * 5.2 + .8 * max(t - 27.25, 0); lg = {i: key(u, (-.05 + .28 * k, 0), (.50 + .28 * k, 1)) for k, i in enumerate((1, 3, 0, 2))}
    un = [(a, (lambda f, q=b: float(np.clip(mix(.75, 1, ease(np.clip(q * 1.8 - .8 * f, 0, 1))), 0, 1)))) for a, b in W]
    with stagewise(): return sailer(o, B, 1, mix(.55, 1, op), 1., 2.5 * clicks(u, 0, 2.5, 7) + 20 * key(u, (2.0, 0), (3.1, 1)) * .4 + max(t - 27.3, 0) * 8, wave=lambda s: (lambda f: s * 0 + fl * (.42 * np.sin(ph - f * 2.4) + .06) - .5 * (1 - W[s > 0][1])), limp=.35 * (1 - w), wing=w, wings=un, legwing=lg, tail=1., grow=gr, hoop=1, tailbend=(.045 * np.sin(ph - 2.) * fl, .05 * np.sin(t * 2.4)), iris=mix(.35, 1, key(u, (.1, 0), (2.2, 1))), lid=(mix(.5, .18, w), mix(.4, .12, w)), glow=mix(.2, 1.25, lamp), lamp=lamp, ant=mix(1.6, 3.0, gr), wig=(.1 * np.sin(t * 3), .1 * np.sin(t * 3 + 1)))


CUR = 3.1      # seconds on screen
@shot("become the current", 0., CUR, "sea")
def s15(o, u, T_):
    t = 26.35 + key(u, (0, 0), (CUR, 1.25, "lin")); B = ray_pose(t); p = B[:3, 3]; ray(o, t, B, u); snowfield(o, p, t); bubbles(o, t, lambda a: ray_pose(max(a, 26.35))[:3, 3] + V(0, 0, -2), 200, 52, 5, .07, 1.2, 1.6); e = p + path3(u, [(0, (4.7, 2.5, 7.0)), (.45, (5.2, 3.1, 8.0)), (1.4, (5.2, 3.9, 8.9)), (CUR, (3.4, 5.7, 12.2))]); a = p + V(0, key(u, (0, .2), (1.4, .6), (CUR, 0)), key(u, (0, .2), (CUR, -1.8))); return dict(**surface(t, 0, 0), cam=cam(e, a, key(u, (0, 36), (CUR, 55, 'lin')), pt(B, .3, 0, 0), .03, shake=.005, t=t), sky=sky((.30, .84, .30), (16, 14, 11), **DEEP), frame=UW, grade=dict(GU, exposure=1.75))


def shoal(o, p, t, eye, n=340, seed=77):
    """A school of brass minnows that opens around whatever swims through it."""
    r = np.random.default_rng(seed); q = r.normal(size=(n, 3)) * [15, 5.5, 13]; ph = r.random(n) * TAU; a = .42 * t + q[:, 1] * .05; c, s = np.cos(a), np.sin(a); x = q[:, 0] * c - q[:, 2] * s; z = q[:, 0] * s + q[:, 2] * c
    P = np.stack([x, q[:, 1] + 1.4 * np.sin(t * 1.3 + x * .16), z], 1) + np.asarray(p) + [0, 4.5, 6]; d = P - np.asarray(p); l = np.linalg.norm(d, axis=1, keepdims=True); P = P + d / l * 9 * np.exp(-(l / 8) ** 2)
    f = np.stack([-s * q[:, 0] - c * q[:, 2], .25 * np.cos(t * 1.3 + x * .16) * 8, c * q[:, 0] - s * q[:, 2]], 1); f /= np.linalg.norm(f, axis=1, keepdims=True); u = np.cross(f, (0, 1., 0)); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.sin(t * 17 + ph)[:, None] * .22; f = f + u * w; f /= np.linalg.norm(f, axis=1, keepdims=True); u = np.cross(f, (0, 1., 0)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(u, f)
    z_ = ((.17 + .17 * r.random(n)) * np.clip((np.linalg.norm(P - eye, axis=1) - 9) / 14, .001, 1))[:, None]; M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, :3, 0] = u * z_ * .22; M[:, :3, 1] = v * z_ * .55; M[:, :3, 2] = f * z_ * 1.5; M[:, :3, 3] = P; o.many("atip", M, mat=PORC, tint=(1.1, .88, .55))


@shot("cathedral", 27.6, 30.0, "sea")
def s16(o, t, T_):
    t = t + 27.6; B = ray_pose(t); p = B[:3, 3]; ray(o, t, B); snowfield(o, p, t, 1400, 34); o.add('g60', T(-8, -50, 215) @ Ry(.2) @ Rx(-.14) @ S(46), mat=BASALT, ds=46.); o.add('g40', T(44, -58, 150) @ Ry(-.7) @ Rx(.3) @ S(24), mat=BASALT, ds=24.); bubbles(o, t, lambda a: ray_pose(a)[:3, 3] + V(0, 0, -4), 160, 53, 4, .06, 1.6, 2.4); e = path3(t, [(27.6, V(6, -51, 64)), (28.8, V(4, -53, 88)), (30.0, V(2.0, -53, 104))]); shoal(o, p, t, np.asarray(e)); a = p + V(0, mix(3, 1.0, key(t, (27.6, 0), (29.4, 1))), 0); a = mix(V(0, -33, 30), a, key(t, (27.6, .3), (29.0, 1)))
    return dict(**surface(t, 0, 60), cam=cam(e, a, key(t, (27.6, 33), (28.9, 52), (30, 62)), p, .01, shake=.004, t=t), sky=sky((.10, .80, -.42), (22, 19, 15), **DEEP), frame=dict(UW, fogD=key(t, (29.60, .0030), (30.0, .075, 'in')), fogAmb=[mix(p_, q_, key(t, (29.60, 0), (30.0, 1, 'in'))) for p_, q_ in zip((.0016, .009, .022), (.16, .20, .21))], waterAbs=[.026, .0105, .0052], wake=[float(v) for v in p]), grade=dict(GU, exposure=key(t, (29.62, 1.5), (30.0, 5.2, "in")), contrast=key(t, (29.62, 1.5), (30.0, 1.15))))
