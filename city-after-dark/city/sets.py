"""Close-up street sets of the original city, placed inside the real plan.
Street frame: +y = driving direction we look along, +x = right hand side, origin on the centre line, z=0 road surface."""
import numpy as np, city as C
from city import kit, imp, GZ
F = np.float32
CYC = 26            # frames per full walk cycle at 24 fps, one baked pose per frame
CHARS = (0, 4, 3, 5, 7, 9)   # 4 instead of 2: the hooded parka looked like a lump from behind

class Street:
    def __init__(s, sc, core, rot, z=GZ + .13): s.s = sc; s.o = C.l2w(np.array(core, float)); s.r = np.radians(C.AX + rot); s.z = z; s.n = 0
    def X(s, x, y, z=0., rot=0., sc=1.):
        x, y, z, rot = np.broadcast_arrays(*[np.atleast_1d(np.asarray(q, float)) for q in (x, y, z, rot)])
        c, n = np.cos(s.r), np.sin(s.r); a = s.r + np.radians(rot); M = np.zeros((len(x), 3, 4), F)
        M[:, 0, 0] = np.cos(a) * sc; M[:, 1, 0] = np.sin(a) * sc; M[:, 0, 1] = -np.sin(a) * sc; M[:, 1, 1] = np.cos(a) * sc; M[:, 2, 2] = sc
        M[:, 0, 3] = s.o[0] + c * x - n * y; M[:, 1, 3] = s.o[1] + n * x + c * y; M[:, 2, 3] = s.z + z; return M
    def world(s, x, y, z): return s.X(x, y, z)[0, :, 3].astype(float)
    def asset(s, name, mod, fn, *a, **k):
        if name in s.s.assets: return True
        m = kit(mod, fn, *a, **k)
        if m is None: print('  set part missing:', mod, fn); return False
        s.s.asset(name, m); return True
    def put(s, name, x, y, z=0., rot=0., **k):
        M = s.X(x, y, z, rot); s.n += 1; k.setdefault('seed', (np.arange(len(M)) * 977 + s.n * 131)); s.s.add_many(name, M, **k)

def walkers(S, L):
    """L rows: (character, x, y, direction +1/-1, phase offset 0..1). The active pose is above ground, the other poses wait far below."""
    L = [(4 if q[0] == 2 else q[0], *q[1:]) for q in L]
    if not L or not all(S.asset(f'pw{c}_{k}', 'people', 'person', c, round(k / CYC, 5), True, .5) for c in {q[0] for q in L} for k in range(CYC)): return
    import mats as MT
    for k, v in MT.REG.items():   # coats and umbrellas take their colour from the person, not from the model
        if k.startswith(('ppl_wool_', 'ppl_nylon_', 'ppl_knit_', 'ppl_denim', 'ppl_cloth_', 'ppl_shirt')): v['flags'] = int(v['flags']) | 16   # folds and rain marks
        if k in ('ppl_sole_white', 'ppl_canvas'): v['col'] = (.17, .165, .155)
        if k.startswith(('ppl_wool_', 'ppl_nylon_')): v['flags'] = int(v['flags']) | 4
        elif k.startswith('ppl_umb_') and 'clear' not in k: v['flags'] = int(v['flags']) | 8
    P = imp('people'); A = np.array([q[1:] for q in L], float); st = np.array([P.stride_length(q[0]) for q in L]); n = len(L)
    names = [f'pw{q[0]}_{k}' for q in L for k in range(CYC)]
    def fn(t):
        t = t - S.s.t0; u = t * 24. / CYC + A[:, 3]; X = np.repeat(S.X(A[:, 0], A[:, 1] + A[:, 2] * u * st, np.where(np.abs(A[:, 0]) > 10.5, .15, .0), np.where(A[:, 2] > 0, 0, 180)), CYC, 0)
        on = np.floor(np.mod(u, 1) * CYC + 1e-4).astype(int) % CYC; X[(np.arange(n * CYC) % CYC) != np.repeat(on, CYC), 2, 3] = -900.; return X
    S.s.add_dyn(names, fn, seeds=np.repeat([q[0] * 31 + i for i, q in enumerate(L)], CYC))

def crowd(L, lanes, y0, y1, gap, rng, block=()):
    """fills pavement lanes with more walkers: lanes = (x, direction), one direction per lane, so nobody walks through anybody. block = (x, y, radius) of fixed things"""
    out = [(4 if q[0] == 2 else q[0], *q[1:]) for q in L]; P = imp('people'); sp = {c: P.stride_length(c) * 24. / CYC for c in CHARS}
    for x, d in lanes:
        y = y0 + rng.uniform(0, gap)
        while y < y1:
            near = {q[0] for q in out if abs(q[2] - y) < 5}; c = int(rng.choice([k for k in CHARS if k not in near] or CHARS)); xx = x + rng.uniform(-.16, .16); ok = all(np.hypot(xx - bx, y + d * sp[c] * t - by) > r for bx, by, r in block for t in (0, 1.75, 3.5, 5.2, 7.))
            for q in out:
                if not ok: break
                r = [np.hypot(xx - q[1], (y + d * sp[c] * t) - (q[2] + q[3] * sp[q[0]] * t)) for t in np.linspace(0, 7, 15)]; ok = min(r) > .85
            if ok: out.append((c, xx, y, d, float(rng.random())))
            y += (1.5 + rng.exponential(gap)) if rng.random() > .3 else 1.25   # some walk in pairs and small groups
    return out

def away(L, a, b, dur, r):
    """nobody walks closer than r metres in front of the lens. a, b: camera (x, y) at the start and end of the shot"""
    P = imp('people'); out = []; T = np.linspace(0, dur, 25); a, b = np.array(a, float), np.array(b, float); K = a + (b - a) * (T / dur)[:, None]
    for q in L:
        y = q[2] + q[3] * P.stride_length(q[0]) * 24. / CYC * (T + q[4] * CYC / 24.); d = np.hypot(q[1] - K[:, 0], y - K[:, 1])
        if not ((d < r) & (y > K[:, 1] - 1.5)).any(): out.append(q)
    print('walkers', len(L), 'kept', len(out), flush=True); return out

def roof_work(sc, x, y, z, a):
    """two warm work lamps and a soft share of evening sky for the roof in the foreground"""
    from mesh import Mesh, xform
    m = Mesh()
    for px, py in ((-9., 3.), (8., -4.)): m.box((px, py, 1.6), (.10, .10, 3.2), 'metal_dark'); m.box((px, py - .3, 3.2), (.34, .5, .12), 'lamp_warm'); m.light((px, py - .4, 3.05), (1, .60, .30), 95, .16, rng=26)
    m.light((0, 0, 17.), (.50, .62, 1.), 520, 4., rng=44); m.light((0, -14, 15.), (.80, .52, .72), 240, 4., rng=40)
    sc.asset('roofwork', m); sc.add('roofwork', xform((x, y, z), np.radians(a)))

def queue(L, lanes, y0, y1, rng, gap=15.):
    """traffic that continues down the street: lanes = (x, speed)"""
    out = list(L); K = ('sedan', 'suv', 'taxi', 'hatch', 'van', 'sedan', 'suv', 'bus')
    for x, v in lanes:
        y = max([y0] + [q[2] + 13 for q in L if abs(q[1] - x) < 1.]) + rng.uniform(0, 8)
        while y < y1: k = K[int(rng.integers(len(K)))]; out.append((k, x, y, v, int(rng.integers(10)))); y += gap * rng.uniform(.62, 1.7) + (6 if k == 'bus' else 0)
    return out

def cars(S, L):
    """L rows: (kind, lane x, y at t0, speed m/s, tint index). x>0 drives away from the camera, x<0 comes towards it."""
    V = imp('vehicles')
    if V is None: return
    TI = V.TINTS; names = []; em = []; X0 = []; own = []; W = []; seeds = []; tints = []
    for i, (k, x, y, v, ti) in enumerate(L):
        big = k in ('bus', 'truck', 'scooter'); ok = S.asset('hc_' + k, 'vehicles', k, 1, 1 if x > 0 and v < 5 else 0, *(() if big else (False,)))
        if not ok: continue
        names.append('hc_' + k); em.append(1. if x > 0 else .24); own.append(i); W.append((0, 0, 0, 0, 0)); seeds.append(i * 71 + 5); tints.append(TI[ti % len(TI)])
        if not big:
            st = {'sedan': 0, 'taxi': 1, 'suv': 2}.get(k, 1)
            for hx, hy, hz, r, fl in V.hubs(k):
                nm = f'hwd_{st}_{round(r * 1000)}'
                if S.asset(nm, 'vehicles', 'wheel', r, .225, st, 'car_rim_dark'): names.append(nm); em.append(1.); own.append(i); W.append((hx, hy, hz, r, 2 if fl else 1)); seeds.append(i); tints.append((1, 1, 1))
    if not names: return
    own = np.array(own); W = np.array(W, float); Q = np.array([(q[1], q[2], q[3]) for q in L], float)[own]
    def fn(t):
        t = t - S.s.t0; d = np.where(Q[:, 0] > 0, 1., -1.); y = Q[:, 1] + d * Q[:, 2] * t; X = S.X(Q[:, 0] + d * W[:, 0], y + d * W[:, 1], W[:, 2], np.where(d > 0, 0, 180)).astype(float)
        w = W[:, 4] > 0; a = -(Q[:, 2] * t) / np.maximum(W[:, 3], .1); ca, sa = np.cos(a), np.sin(a); R = X[:, :, :3].copy()
        Y = R[:, :, 1] * ca[:, None] + R[:, :, 2] * sa[:, None]; Z = -R[:, :, 1] * sa[:, None] + R[:, :, 2] * ca[:, None]; X[w, :, 1] = Y[w]; X[w, :, 2] = Z[w]
        f = W[:, 4] == 2; X[f, :, 0] *= -1; X[f, :, 1] *= -1; return X.astype(F)
    S.s.add_dyn(names, fn, seeds=seeds, tints=tints, e=np.array(em))   # oncoming headlights are dipped

def base(S, y0, y1, left, right, zebra=(), seed=0):
    """road tiles, wide pavements up to the fronts, lamps, trees"""
    from mesh import Mesh
    g = Mesh()
    for a, b in ((left, -16.5), (16.5, right)): g.quad((a, y0, .15), (b, y0, .15), (b, y1, .15), (a, y1, .15), 'paver')
    nm = f'walk{seed}'; S.s.asset(nm, g); S.put(nm, 0, 0)
    for i, y in enumerate(np.arange(y0 + 30, y1, 60)):
        z = [q - y for q in zebra if abs(q - y) < 30]; n = f'rd{seed}_{i % 3}' + (f'z{z[0]:.0f}' if z else '')
        if S.asset(n, 'street', 'road_segment', 60., 6, z[0] if z else None, True, False, i % 3): S.put(n, 0, y)

def common(S, y0, y1, trees, lamps, zebra, rng, banner='teal', skipl=(), clear=None, bench=-14.6, near=False):
    for sd, x in ((90, -12.3), (-90, 12.3)):
        y = np.array([q for q in np.arange(y0 + 9 + (12 if sd < 0 else 0), y1, 24.) if min([abs(q - z) for z in zebra] + [99]) > 5])
        if clear and sd == 90: y = y[(y < -16) | (y > 20)]   # no mast and no mast shadow right in front of the lens
        if S.asset('lampH', 'street', 'lamp_modern'): S.put('lampH', x, y, .15, sd, e=1.)
        if banner and S.asset('ban' + banner, 'street', 'banner', banner): S.put('ban' + banner, x, y, .15, sd)
    for x in trees:
        y = np.array([q for q in np.arange(y0 + 3, y1, 11.) if min([abs(q - z) for z in zebra] + [99]) > 7]) + rng.uniform(-.6, .6)
        if clear and x == clear[0]: y = y[(y < clear[1]) | (y > clear[2])]
        k = rng.integers(0, 4, len(y))
        for j, (fn, sd) in enumerate((('plane_tree', 0), ('plane_tree', 1), ('autumn_tree', 0), ('plane_tree', 2))):
            tn = f'sn{j}' if near else f'st{j}'
            if (k == j).any() and S.asset(tn, 'flora', fn, sd, *([True] if near else [])): S.put(tn, x, y[k == j], .15, rng.uniform(0, 360, (k == j).sum()))
        if S.asset('grate', 'street', 'tree_grate'): S.put('grate', x, y, .15)
    for z in zebra:
        for x, r, st in ((12.0, 0, 2), (-12.0, 180, 2)):
            if S.asset(f'sig{st}', 'street', 'signal', st): S.put(f'sig{st}', x, z - (5 if r == 0 else -5), .15, r)
    for i, (fn, x, y, r) in enumerate((('bench', bench, y0 + 40, 90), ('bin', -14.2, y0 + (70 if clear else 44), 90), ('bench', bench, y0 + 73, 90), ('bike_rack', 14.8, y0 + 66, -90), ('cabinet', 15.2, y0 + 78, -90), ('valve_box', -14.6, y0 + 25, 90))):
        if S.asset('fu_' + fn, 'street', fn): S.put('fu_' + fn, x, y, .15, r)

def shops(S, x, ys, rot, rng, order=None):
    for i, y in enumerate(ys):
        k = int(rng.integers(8)); k = order[i % len(order)] if order else k   # order: no two equal shops side by side
        if S.asset(f'shop{k}', 'frontage', 'shopfront', k): S.put(f'shop{k}', x, y, .15, rot, e=.38)

NEON = dict(red=(1.2, .07, .05), magenta=(1.1, .08, .58), cyan=(.06, .72, 1.1), amber=(1, .44, .10), violet=(.55, .16, 1.2), white=(1, .90, .76), blue=(.10, .26, 1.2))

def houses(S, name, x0, side, y0, y1, seed, lot=9.4, depth=9.5, base=4.66, screens=()):
    """town houses above the shops: masonry and glass fronts, projecting signs in invented letters, air conditioners, stairs, roofs. side +1 = right of the road. screens: y positions of picture walls"""
    import blocks as BL; from mesh import Mesh
    r = np.random.default_rng(seed); m = Mesh(); n = np.array([-side, 0.]); e = np.array([0., side * 1.]); y = y0; col = list(NEON); last = ''; X0 = x0 + side * .12
    while y < y1 - 1:
        k = 1 if r.random() < .55 else 2; w = lot * k; mt = str(r.choice([q for q in ('st_brick', 'st_umber', 'lo_slate', 'st_sand', 'of_gridd', 'lo_brick', 're_dark', 'lo_plaster', 'st_grey') if q != last])); last = mt; nf = int(r.integers(3, 7)); a, b = sorted((X0, X0 + side * depth)); P = np.array([[a, y + .02], [b, y + .02], [b, y + w - .02], [a, y + w - .02]])
        z = BL.masonry(m, P, base, nf, mt, pil=0) if mt[:2] in ('st', 'lo') else BL.walls(m, P, base, nf, mt); fh = BL.fp(mt)[1]; BL.ring(m, P, -.1, .22, base - .05, .34, mt + '_w')
        if mt[:2] == 'st': BL.cornice(m, P, z - .3, .8, mt + '_w')
        BL.roof(m, P, z + (.4 if mt[:2] == 'st' else 0), r, mt + '_w', 'old', .9, 1.3, cap=14)
        for f in range(nf):   # air conditioners under some windows
            q = [y + t for t in np.arange(1.2, w - 1, 2.9) if r.random() < .30]
            if q: BL.acs(m, np.c_[np.full(len(q), X0 - side * .30), q, np.full(len(q), base + f * fh + .42)], np.repeat(e[None], len(q), 0), np.repeat(n[None], len(q), 0))
        if k == 2 and r.random() < .5: BL.fire_stair(m, [X0, y + w * .5], e, n, base + fh, nf - 1, fh)
        for yy in ([y + r.uniform(.6, 1.6)] + ([y + w - r.uniform(.6, 1.6)] if k == 2 or r.random() < .4 else [])):   # tall signs standing out from the wall
            c = col[int(r.choice(len(col), p=(.24, .20, .16, .14, .08, .12, .06)))]; h = r.uniform(3.2, min(8.5, nf * fh * .8)); w_ = r.uniform(.75, 1.25); zc = base + .7 + h / 2 + r.uniform(0, 1.2)
            BL.blade(m, [X0, yy, zc], n, e, w_, h, ('bk_sbox_' if r.random() < .35 else 'bk_sign_') + c); m.light((X0 - side * (w_ + .9), yy, zc - h * .3), NEON[c], 26 + 8 * h, .5, rng=26)
        if r.random() < .55: c = col[int(r.integers(len(col)))]; BL.sign(m, [X0 - side * .22, y + w * r.uniform(.4, .6), base + fh * nf - .2 - r.uniform(.6, 1.4)], n, min(w * .7, r.uniform(4, 9)), r.uniform(.9, 1.5), 'bk_sign_' + c)
        y += w
    for i, yy in enumerate(screens):
        k = (2, 3, 4)[i % 3]; w = (8.5, 6.5, 8.)[i % 3]; BL.screen(m, [X0 - side * .6, yy, base + 2.2 + w * BL.SCR[k] / 2], n, w, k); m.light((X0 - side * 3.2, yy, base + 5.), (.55, .45, 1.1), 210, 1.6, d=(-side, 0, -.25), cone=80, rng=42)
    S.s.asset(name, m); S.put(name, 0, 0, .15)

def poster(S, x, y, z, w=1.15):
    """lit advert case on a wall that faces the camera (-y): steel frame, glowing abstract picture, soft light on the pavement"""
    import blocks as BL; from mesh import Mesh
    m = Mesh(); h = w * BL.SCR[2]; b = -.075
    m.box((0, -.03, 0), (w + .14, .07, h + .14), 'metal_dark'); BL.quads(m, [[(-w / 2, b, -h / 2), (w / 2, b, -h / 2), (w / 2, b, h / 2), (-w / 2, b, h / 2)]], 'bk_screen2', [[[0, 0], [1, 0], [1, 1], [0, 1]]])
    m.light((0, -.5, -.1), (.62, .60, 1.), 16, .4, d=(0, -1, -.35), cone=80, rng=12); S.s.asset('poster', m); S.put('poster', x, y, .15 + z)

def rail_street(sc):
    """S05: glass hall on the left, elevated railway with a passing train on the right, wet road between."""
    rng = np.random.default_rng(5); S = Street(sc, (C.AVX, -400), 0); y0, y1 = -40, 380; z = (62.,)
    base(S, y0, y1, -46, 46, z, 1); common(S, y0, y1, (-14.4, ), 0, z, rng, 'teal', near=True)
    if S.asset('glass_store', 'frontage', 'glass_store'): S.put('glass_store', -20., 26., .15); S.put('glass_store', -20., 116., .15)
    shops(S, 34., np.arange(y0 + 6, 120, 9.4), -90, rng, (2, 0, 7, 3, 6, 5, 4, 1)); shops(S, -24., np.arange(154, 230, 9.4), 90, rng)
    houses(S, 'houA', 34., 1, y0 + 1.3, 160, 41, screens=(47., 92.)); houses(S, 'houB', -24., -1, 149.3, 262, 42, screens=(176.,))
    if S.asset('viad', 'street', 'viaduct'): S.put('viad', 22.5, np.arange(y0 + 20, y1, 40.), 0.)
    if S.asset('trainA', 'street', 'train', 4):
        def tr(t): return S.X(np.array([24.6]), np.array([-12 + 14. * (t - sc.t0)]), 11.60, 180.)
        sc.add_dyn(['trainA'], tr)
    if S.asset('kiosk1', 'street', 'kiosk', 1): S.put('kiosk1', 14.9, 34., .15, -90); poster(S, 14.9, 34. - 1.67, 1.42)
    if S.asset('shelter', 'street', 'bus_shelter'): S.put('shelter', 14.6, 12., .15, -90)
    if S.asset('foot', 'street', 'footbridge'): S.put('foot', 0., 150., 0.)
    lanes = ((1.65, 5.2), (4.95, 4.8), (8.25, 4.4), (-1.65, 6.4), (-4.95, 6.), (-8.25, 5.))
    cars(S, queue([('sedan', 1.65, 13, 5.5, 0),('taxi', 4.95, 24, 4.6, 7), ('suv', 1.65, 34, 5.2, 4), ('hatch', 8.25, 40, 4.2, 9), ('van', 4.95, 52, 4.8, 5), ('sedan', 1.65, 74, 5.6, 8), ('bus', 8.25, 88, 4.4, 5), ('sedan', 4.95, 96, 5., 3), ('suv', 1.65, 112, 5., 0),
             ('sedan', -1.65, 62, 6.5, 9), ('suv', -4.95, 78, 6., 1), ('taxi', -1.65, 100, 6.8, 5), ('hatch', -4.95, 118, 6., 6), ('sedan', -8.25, 92, 5., 2), ('van', -1.65, 140, 6.4, 7), ('sedan', -4.95, 160, 6., 0), ('truck', -8.25, 176, 5., 5)], lanes, 110, 372, rng))
    fix = [(-14.4, q, .75) for q in np.arange(y0 + 3, y1, 11.)] + [(-14.6, 0, 1.5), (-14.2, 4, .8), (-14.6, 33, 1.5), (14.8, 26, 1.6), (15.2, 38, 1.), (14.9, 34, 2.2), (14.6, 12, 2.6)]
    walkers(S, away(crowd([(3, -13.2, 9, 1, .1), (2, -14.9, 14, 1, .55), (3, -12.9, 26, -1, .3), (7, -15.6, 31, -1, .8), (7, -14.1, 40, 1, .2), (9, -16.4, 47, -1, .65), (0, -13.4, 55, -1, .4), (3, 13.4, 9, 1, .7), (5, 14.0, 44, -1, .15), (2, 13.6, 58, -1, .9), (7, -17.5, 22, -1, .5), (9, -12.8, 70, 1, .35), (3, -12.7, 3.5, 1, .45), (9, -15.3, 6, 1, .75), (2, -14.4, 25, -1, .6), (0, -15.9, 38, 1, .25), (2, 13.1, 29, 1, .4), (9, 16.4, 36, -1, .05), (7, 13.7, 66, -1, .8), (0, 13.2, 80, 1, .5)], ((-13.1, 1), (-15.7, -1), (-16.6, 1), (-17.6, -1), (-18.5, 1), (13.2, -1), (15.7, 1), (16.4, -1)), 4, 118, 6.5, rng, fix), (-11.2, -8.), (-11.0, 1.5), 7., 15.))
    sc.st = S

def arcade_street(sc):
    """S06: a long stone arcade with a glowing curved canopy, tree rows, traffic in the rain, the towers lost in cloud."""
    rng = np.random.default_rng(6); S = Street(sc, (200, C.AVY), 90); y0, y1 = -40, 560; z = (86.,)
    base(S, y0, y1, -46, 40, z, 2); common(S, y0, y1, (-10.9, 14.2), 0, z, rng, 'ochre', clear=(-10.9, -16, 25), bench=-18.75)
    if S.asset('arcade', 'frontage', 'arcade'): S.put('arcade', -19.5, np.array([28., 134.]), .15)
    shops(S, 24., np.arange(y0 + 6, 260, 9.4), -90, rng); shops(S, -22., np.arange(184, 300, 9.4), 90, rng)
    houses(S, 'houC', 24., 1, y0 + 1.3, 300, 51, screens=(62., 118., 190.)); houses(S, 'houD', -22., -1, 188.7, 330, 52, screens=(214.,))
    if S.asset('gantry', 'street', 'gantry', 22.): S.put('gantry', 0., 128., 0.)
    if S.asset('kiosk0', 'street', 'kiosk', 0): S.put('kiosk0', 15.2, 47., .15, -90)
    lanes = ((1.65, 4.9), (4.95, 4.6), (8.25, 4.1), (-1.65, 6.3), (-4.95, 6.), (-8.25, 5.))
    cars(S, queue([('sedan', 1.65, 17, 5., 0),('suv', 4.95, 27, 4.6, 5), ('taxi', 1.65, 36, 4.8, 7), ('hatch', 8.25, 32, 4., 3), ('bus', 8.25, 58, 4.2, 2), ('sedan', 4.95, 50, 4.8, 9), ('sedan', 1.65, 64, 5., 6), ('van', 4.95, 82, 4.6, 4),
             ('sedan', -1.65, 56, 6.4, 8), ('taxi', -4.95, 70, 6., 7), ('suv', -1.65, 88, 6.4, 0), ('sedan', -4.95, 104, 6., 4), ('hatch', -1.65, 122, 6.2, 9), ('van', -4.95, 140, 6., 5), ('sedan', -8.25, 96, 5., 1)], lanes, 95, 548, rng, 17.))
    fix = [(q, w, .75) for q in (-10.9, 14.2) for w in np.arange(y0 + 3, y1, 11.)] + [(-18.75, 0, 1.5), (-14.2, 30, .8), (-18.75, 33, 1.5), (14.8, 26, 1.6), (15.2, 38, 1.), (15.2, 47, 2.2)]
    walkers(S, away(crowd([(2, -13.4, 8, 1, .2), (0, -14.8, 12, 1, .6), (5, -12.9, 21, -1, .35), (9, -15.8, 27, -1, .85), (3, -14.0, 34, 1, .1), (7, -13.2, 43, -1, .5), (2, -16.2, 50, 1, .75), (0, 13.0, 24, -1, .3), (3, 13.8, 38, 1, .55), (5, -14.6, 60, -1, .05), (9, -13.5, 72, 1, .45)], ((-13.0, -1), (-14.1, 1), (-15.3, -1), (-16.4, 1), (-17.4, -1), (13.0, 1), (15.9, -1)), 4, 130, 6.5, rng, fix), (-12.6, -9.), (-12.2, .5), 6.5, 16.))
    sc.st = S

def corner_view(sc, pos, az, z=None):
    """S02: the lit corner house in the near foreground"""
    m = kit('terrace', 'corner_house')
    if m is None: return
    sc.asset('corner_house', m); a = np.radians(az); X = np.eye(4); X[:2, :2] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]; X[:3, 3] = pos; sc.add('corner_house', X)

def roofs(sc, L):
    """old block tops as near foreground: rows (design, x, y, angle, height)"""
    for k, x, y, a, h in L:
        m = kit('terrace_roof', 'roof_old', k, float(h))
        if m is None: continue
        n = f'oldroof{k}_{h:.0f}'
        if n not in sc.assets: sc.asset(n, m)
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); X = np.eye(4); X[:2, :2] = [[c, -s], [s, c]]; X[:3, 3] = (x, y, GZ); sc.add(n, X, seed=k * 17 + int(x) % 97)

def hills(sc, c=(330., -1230.)):
    """low wooded hills behind the city, so that the river and the plain end at real land"""
    from mesh import Mesh
    import mats as MT, layout as LY
    m = Mesh(); r = np.random.default_rng(12)
    for n, q in dict(fld_a=(.085, .105, .040), fld_b=(.17, .135, .070), fld_c=(.055, .080, .030), fld_d=(.13, .125, .060), fld_wood=(.026, .042, .016), fld_house=(.34, .30, .26), fld_block=(.30, .30, .31)).items(): MT.mat(n, col=q, rough=.95, vary=.4)
    gx, gy = np.meshgrid(np.arange(-8200., 7600., 250.), np.arange(3600., 14600., 190.)); P = np.c_[gx.ravel(), gy.ravel()] + r.uniform(-20, 20, (gx.size, 2)); P = P[(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) > 6000) & (LY.river(P)[0] > LY.HW + 190)]
    for x, y in P:   # fields, tree belts and small settlements on the plain
        k = r.random(); m.quad((x - 122, y - 92, GZ + .03), (x + 122, y - 92, GZ + .03), (x + 122, y + 92, GZ + .03), (x - 122, y + 92, GZ + .03), 'fld_' + 'abcd'[int(r.integers(4))])
        if k < .42: h = r.uniform(10, 17); m.box((x + r.uniform(-40, 40), y + r.uniform(-60, 60), GZ + h / 2), (r.uniform(90, 230), r.uniform(18, 70), h), 'fld_wood')
        elif k < .74:
            for _ in range(int(r.integers(4, 11))): h = r.uniform(7, 13) if r.random() < .8 else r.uniform(24, 58); m.box((x + r.uniform(-105, 105), y + r.uniform(-78, 78), GZ + h / 2), (r.uniform(12, 30), r.uniform(10, 18), h), 'fld_house' if h < 20 else 'fld_block')
    for R, H in ((13200., 150.), (15600., 290.), (18200., 430.)):
        a = np.radians(np.linspace(20, 165, 900)); h = np.zeros(900); x = np.linspace(0, 1, 900)
        for f in (3, 5, 9, 16, 29, 53, 97, 170): h += np.sin(2 * np.pi * (f * x * r.uniform(.85, 1.15) + r.random())) / f ** .82
        h = H * (.42 + .58 * (h - h.min()) / np.ptp(h)); t = np.linspace(0, 1, 7); rad = R + np.outer(t - 1, np.full(900, 1500.)) + r.normal(0, 26, (7, 900)); z = np.outer(t ** .8, h) + r.normal(0, 3.2, (7, 900)) * t[:, None]
        v = np.stack([c[0] + rad * np.cos(a), c[1] + rad * np.sin(a), z], -1).reshape(-1, 3); i = (np.arange(6)[:, None] * 900 + np.arange(899)).ravel(); m.add(v, np.concatenate([np.c_[i, i + 900, i + 901], np.c_[i, i + 901, i + 1]]), 'grass')
    sc.asset('hills', m); sc.add('hills', np.eye(4))

def boulevards(sc, A=((-640, 900),), B=((-760, 760),)):
    """both grand boulevards for every view from above: road, pavements, lamps, trees, flowing traffic"""
    from mesh import Mesh
    import layout as LY
    rng = np.random.default_rng(77); names = [n for n in sc.assets if n.startswith('carlod')]
    for tag, core, rot, R in (('A', (C.AVX, 0), 0, A), ('B', (0, C.AVY), 90, B)):
        S = Street(sc, core, rot, GZ + (.13 if tag == 'A' else .145))
        for i, (y0, y1) in enumerate(R):
            y0, y1 = (y0, y1) if tag == 'A' else (-y1, -y0)
            g = Mesh(); [g.quad((a, y0, .15), (b, y0, .15), (b, y1, .15), (a, y1, .15), 'paver') for a, b in ((-29, -16.5), (16.5, 29))]; n = f'bvw{tag}{i}'; sc.asset(n, g); S.put(n, 0, 0)
            for k in range(3):
                if S.asset(f'rd9_{k}', 'street', 'road_segment', 60., 6, None, True, False, k): y = np.arange(y0 + 30 + 60 * k, y1, 180.); len(y) and S.put(f'rd9_{k}', 0, y)
            for sd, x in ((90, -12.3), (-90, 12.3)):
                if S.asset('lampH', 'street', 'lamp_modern'): S.put('lampH', x, np.arange(y0 + 9 + (12 if sd < 0 else 0), y1, 24.), .15, sd)
            for x in (-14.4, 14.4, -22.5, 22.5):
                y = np.arange(y0 + 4, y1, 11.); k = rng.integers(0, 3, len(y))
                for j in range(3):
                    if (k == j).any() and S.asset(f'st{j}', 'flora', 'plane_tree', j): S.put(f'st{j}', x + rng.uniform(-.5, .5, (k == j).sum()), y[k == j], .15, rng.uniform(0, 360, (k == j).sum()))
            for x in (-37., 37., -52., 52.):   # lamps and paths through the park strips
                y = np.arange(y0 + 8 + (14 if abs(x) > 45 else 0), y1, 28.)
                if S.asset('lampP', 'street', 'lamp_classic'): S.put('lampP', x, y, .1, 90 if x < 0 else -90)
            y = np.arange(y0, y1, 10.); poly = S.X(np.zeros(len(y)), y)[:, :2, 3].astype(float)
            if names: C.flow(sc, poly, names, rng, (-8.25, -4.95, -1.65, 1.65, 4.95, 8.25), 24., z=S.z)

def dim(sc, words, k):
    """turn down the light of instances whose asset name contains one of the words"""
    ids = {q['idx'] for n, q in sc.assets.items() if any(w in n for w in words)}; c = 0
    for X, r in sc.blk:
        m = np.isin(r['mesh'], list(ids)); r['e'][m] *= k; c += int(m.sum())
    print('dimmed', c, words, flush=True)
