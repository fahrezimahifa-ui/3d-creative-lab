"""MECHANICAL EVOLUTION - the film. Maps absolute time to a renderable scene description."""
import os, sys, time, numpy as np
from evo.gpu import *; from evo.parts import *; from evo.colossus import build_colossus_parts; from evo import worlds, mesh
from evo.direct import SHOTS
from evo import edit
from evo import act1
try: from evo import act2, storm, rover, drive, wings, flight, hull
except ImportError: pass
try: from evo import act3
except ImportError: pass
import importlib
PARTS_ = [importlib.import_module("evo." + m) for m in ("plan", "surge", "spray", "broken", "titan", "wave", "rebuild", "giant") if os.path.exists(f"evo/{m}.py")]
edit.FILM, edit.LENGTH = edit.build(); CUTS, DUR = edit.FILM, edit.LENGTH; FPS = 60
STEP, SHUTTER = int(os.environ.get("EVO_STEP", 1)), float(os.environ.get("EVO_SHUTTER", .5))


def bank(world):
    """A world, and what the last three parts add to it: build(world) -> {name: (mesh or baked, material)}; moving(world) -> {key: (hidden vertices, indices, material)}."""
    lib, ms, static, dyn = bank1(world)
    for p in PARTS_:
        if hasattr(p, "build"):
            for k, (m, mat) in (p.build(world) or {}).items(): lib = dict(lib) if k not in lib else lib; lib[k] = (len(ms), mat); ms = list(ms); ms.append(m if isinstance(m, tuple) else bake(m))
        if hasattr(p, "moving"):
            for k, (v, i, mat) in (p.moving(world) or {}).items(): lib = dict(lib); ms = list(ms); lib["w_" + k] = (len(ms), mat); static = list(static) + ["w_" + k]; dyn = dict(dyn, **{k: len(ms)}); ms.append((v, i)); IDLE[k] = v
    return lib, ms, static, dyn
IDLE = {}; IDLE_ = set()
def bank1(world):
    if world == "flyland":      # what the flight sees: its own country, none of the old desert
        from evo import shore, wings, rover, flight; from evo.mech import extra_parts
        lib, ms, _, _ = bank0("dunes"); keep = [k for k in lib if not k.startswith("w_")]; old = lib; lib = {k: (n, old[k][1]) for n, k in enumerate(keep)}; ms = [ms[old[k][0]] for k in keep]
        for g in (extra_parts, wings.build, rover.build):
            for k, (m, mat) in g().items(): lib[k] = (len(ms), mat); ms.append(bake(m))
        lib, ms, static, dyn = shore.bank(lib, ms, [], {}); lib["w_swell"] = (len(ms), OCEAN); dyn = dict(swell=len(ms)); ms.append((flight.HID, flight.GI)); return lib, ms, static + ["w_swell"], dyn
    if world == "reef":      # what is under the surface: the old sea bed, with a forest and wreckage in it
        from evo import wings, rover, hull; from evo.mech import extra_parts
        lib, ms, static, dyn = bank0("sea"); lib, ms, static = dict(lib), list(ms), list(static)
        for g in (extra_parts, wings.build, rover.build, hull.build):
            for k, (m, mat) in g().items(): lib[k] = (len(ms), mat); ms.append(m if isinstance(m, tuple) else bake(m))
        j = lib['w_ribs'][0]; ms[j] = hull.clear_lane(*ms[j]); from evo import reef; reef.HOST.update({k: ms[lib[k][0]] for k, _, _ in reef.HOST_}); return lib, ms, static, dyn
    far = world == "coast"; world = "dunes" if far else world; lib, ms, static, dyn = bank0(world); from evo.mech import extra_parts      # limbs are added after the cache, so changing them does not rebuild a world
    for k, (m, mat) in extra_parts().items(): lib[k] = (len(ms), mat); ms.append(bake(m))
    from evo import rover, wings
    for k, (m, mat) in wings.build().items(): lib[k] = (len(ms), mat); ms.append(bake(m))
    for k, (m, mat) in rover.build().items(): lib[k] = (len(ms), mat); ms.append(bake(m))
    if world == "dunes":      # the ground it lies on is taken out of the baked desert and put back as a surface that can move
        P = rover.PATCH; j = lib["w_dune"][0]; v, i = ms[j]; keep = np.ones(i.size // 3, bool); keep[P["cut"]] = False; ms[j] = (v, i.reshape(-1, 3)[keep].ravel()); lib["w_patch"] = (len(ms), DUNE); static = static + ["w_patch"]; dyn = dict(dyn, patch=len(ms)); ms.append((P["v"].ravel(), P["i"].ravel()))
        from evo import drive; lib["w_track"] = (len(ms), DUNE); static = static + ["w_track"]; dyn = dict(dyn, track=len(ms)); ms.append((drive.HID, drive.TRK[1]))
    if far: lib["w_blast"] = (len(ms), DUNE); static = static + ["w_blast"]; dyn = dict(dyn, blast=len(ms)); ms.append((wings.HID, wings.BI))
    if far: from evo import flight; lib["w_swell"] = (len(ms), OCEAN); static = static + ["w_swell"]; dyn = dict(dyn, swell=len(ms)); ms.append((flight.HID, flight.GI))
    if far: lib, ms, static, dyn = drive.coast_bank(lib, ms, static, dyn)      # the same desert, and past its last crest the long way to the water
    return lib, ms, static, dyn
def bank0(world):
    """Baked geometry is cached under work/cache, keyed by the modelling sources, so iteration starts fast."""
    import hashlib, os, pickle
    src = b"".join(open(os.path.join("evo", n), "rb").read() for n in ("mesh.py", "parts.py", "colossus.py", "worlds.py")) + bank_.__code__.co_code; p = os.path.join("work", "cache", f"{world}-{hashlib.md5(src).hexdigest()[:10]}.pkl")
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    r = bank_(world); os.makedirs(os.path.dirname(p), exist_ok=True)
    for q in os.listdir(os.path.dirname(p)):
        if q.startswith(world + "-"): os.remove(os.path.join(os.path.dirname(p), q))
    pickle.dump(r, open(p + ".tmp" + str(os.getpid()), "wb"), protocol=5); os.replace(p + ".tmp" + str(os.getpid()), p); return r


def bank_(world):
    """Creature library + one world, baked to GPU arrays."""
    P = {**build_parts(), **build_colossus_parts()}; lib, ms, static, dyn = {}, [], [], {}
    P["peb"] = (rock(2, 5, .9, .5, 8), GRAIN); P["chunk"] = (rock(3, 9, .8, .5, 8), BASALT); P["drop"] = (mesh.ball(1, 2), FOAM); P["bub"] = (mesh.ball(1, 2), BUBBLE); p, t = mesh.ico(4); p = p.copy(); p[:, 1] = np.where(p[:, 1] < -.6, -.6 + (p[:, 1] + .6) * .1, p[:, 1]); P["dewA"] = (Mesh(p * [.72, .66, .72] + [0, .52, 0], t, 0, 0, 80), DROP); P["bird"] = (Mesh([(0, 0, .5), (0, 0, -.4), (-1.6, .35, -.2), (1.6, .35, -.2), (0, .08, 0)], [(0, 4, 2), (4, 1, 2), (0, 3, 4), (4, 3, 1), (0, 2, 1), (0, 1, 3)]), RUBBER)
    for k, (m, mat) in P.items(): lib[k] = (len(ms), mat); ms.append(bake(m))
    for k, (v, i, mat) in getattr(worlds, world)().items():
        lib["w_" + k] = (len(ms), mat); static.append("w_" + k); ms.append((v, i))
        if k in ("wave", "ocean"): dyn[k] = len(ms) - 1
    return lib, ms, static, dyn


class Film:
    def __init__(s, w, h): s.e = Engine(w, h); s.world = None; s.last = None
    def shot_at(s, T_): return next((q for q in CUTS if q["a"] <= T_ + 1e-6 < q["b"]), CUTS[-1])
    def ready(s, w):
        if s.world != w: s.lib, ms, s.static, s.dyn = bank(w); s.e.load(ms, set(s.dyn.values())); s.world = w
    def scene(s, T_):
        q = s.shot_at(T_); s.ready(q["world"]); t1 = float(q["clock"](T_ - q["a"] + SHUTTER / FPS)) - q["src"]; T_ = float(q["clock"](T_ - q["a"])); t = T_ - q["src"]; o0, o1 = Out(s.lib), Out(s.lib); o0.dynids = o1.dynids = s.dyn; o0.hide = o1.hide = (); r0 = q["fn"](o0, t, T_); worlds.LITE[0] = True; r1 = q["fn"](o1, t1, T_); worlds.LITE[0] = False
        if "patch" in s.dyn and "patch" not in r0.get("dyn", {}): from evo import rover; r0["dyn"] = dict(r0.get("dyn", {}), patch=rover.PATCH["v"].ravel())
        if "track" in s.dyn and "track" not in r0.get("dyn", {}): from evo import drive; r0["dyn"] = dict(r0.get("dyn", {}), track=drive.HID)
        if q["world"] not in IDLE_:      # helper processes never load a world: they ask the parts themselves which meshes move
            IDLE_.add(q["world"]); [IDLE.update({k_: m_[0] for k_, m_ in (p.moving(q["world"]) or {}).items()}) for p in PARTS_ if hasattr(p, "moving")]
        for k_, v_ in IDLE.items():
            if k_ in s.dyn and k_ not in r0.get("dyn", {}): r0["dyn"] = dict(r0.get("dyn", {}), **{k_: v_})
        if "blast" in s.dyn and "blast" not in r0.get("dyn", {}): from evo import wings; r0["dyn"] = dict(r0.get("dyn", {}), blast=wings.HID)
        if "swell" in s.dyn and "swell" not in r0.get("dyn", {}): from evo import flight; r0["dyn"] = dict(r0.get("dyn", {}), swell=flight.HID)
        if o0.m != o1.m or [len(x[1]) for x in o0.arr] != [len(x[1]) for x in o1.arr]: o1 = o0; r1 = r0     # a part appears during this exposure: one frame without motion blur
        for o in ((o0,) if o1 is o0 else (o0, o1)): [o.add(k, np.eye(4)) for k in s.static if k not in r0.get("hide", ())]
        sk = dict(SKY0, **r0["sky"], time=T_); fr = dict(FR0, **r0["frame"], time=T_, shutter=SHUTTER / STEP); l = o0.lights[:60]
        return dict(cam=(r0["cam"], r1["cam"]), inst=pack(o0, o1), sky=sk, frame=fr, grade=r0.get("grade", {}), lights=np.array(l, LIGHT) if l else None, puffs=r0.get("puffs"), dyn={s.dyn[k]: v for k, v in r0.get("dyn", {}).items()}, water=r0.get("water"), cut=s.last is None or q["name"] != s.last), q
    def frame(s, n, spp=24, sub=24, hist=.5):
        sc, q = s.scene(n / FPS); im = s.e.render(sc, n, spp, sub, hist); s.last = q["name"]; return im
    def still(s, T_, spp=32, sub=32): s.last = None; return s.frame(int(round(T_ * FPS)), spp, sub)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[2].split(",")]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 960; f = Film(W, W * 9 // 16); ims = []
    for t in ts: a = time.time(); ims.append(Image.fromarray(f.still(t)[..., :3])); print(t, f.shot_at(t)["name"], round(time.time() - a, 2), flush=True)
    c = int(sys.argv[4]) if len(sys.argv) > 4 else min(3, len(ims)); r = -(-len(ims) // c); S = Image.new("RGB", (c * W, r * (W * 9 // 16))); [S.paste(i, (k % c * W, k // c * (W * 9 // 16))) for k, i in enumerate(ims)]; S.save(sys.argv[1])
