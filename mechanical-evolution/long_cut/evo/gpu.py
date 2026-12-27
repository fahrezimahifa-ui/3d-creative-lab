"""Hardware ray traced renderer: scene upload, acceleration structures, sampling loop, denoise, film response."""
import os, time, gc
import numpy as np
import slangpy as spy
from .oidn import Denoiser

HERE = os.path.dirname(os.path.abspath(__file__))
U = spy.BufferUsage
VTX = np.dtype([("p", "3f4"), ("edge", "f4"), ("n", "3f4"), ("uv", "f4")])
INST = np.dtype([("a", "12f4"), ("b", "12f4"), ("mesh", "u4"), ("mat", "u4"), ("seed", "f4"), ("mask", "u4"), ("tint", "4f4")])
LIGHT = np.dtype([("p", "3f4"), ("r", "f4"), ("c", "3f4"), ("pad", "f4")])
PUFF = np.dtype([("p", "3f4"), ("r", "f4"), ("c", "3f4"), ("d", "f4"), ("vel", "3f4"), ("flat", "f4")])
MAXI = 160000


class Engine:
    def __init__(self, w, h):
        self.w, self.h = w, h
        so = spy.SlangCompilerOptions({"include_paths": [os.path.join(HERE, "shaders")]})
        self.d = d = spy.Device(type=spy.DeviceType.vulkan, compiler_options=so)
        k = lambda f, e: d.create_compute_kernel(d.load_program(f, [e]))
        self.k_noise, self.k_sky, self.k_inst = (k("pre.slang", e) for e in ("bakeNoise", "bakeSky", "buildInst"))
        self.k_pt = k("pt.slang", "main")
        self.k_res, self.k_taa, self.k_down, self.k_up, self.k_film = (k("post.slang", e) for e in ("resolve", "taa", "down", "up", "film"))
        TU = spy.TextureUsage; rw = TU.shader_resource | TU.unordered_access | TU.copy_destination | TU.copy_source
        F16 = spy.Format.rgba16_float
        tex = lambda a, b, f=F16: d.create_texture(type=spy.TextureType.texture_2d, format=f, width=a, height=b, usage=rw)
        self.noise = d.create_texture(type=spy.TextureType.texture_3d, format=F16, width=128, height=128, depth=128, usage=rw)
        A = spy.TextureAddressingMode
        self.wrap = d.create_sampler(address_u=A.wrap, address_v=A.wrap, address_w=A.wrap)
        self.clamp = d.create_sampler(address_u=A.clamp_to_edge, address_v=A.clamp_to_edge, address_w=A.clamp_to_edge)
        self.k_noise.dispatch([128, 128, 128], vars={"noiseOut": self.noise})
        self.env = tex(1536, 768); self.venv = tex(max(480, w // 2), max(270, h // 2))
        self.water = [tex(512, 512, spy.Format.rgba32_float) for _ in range(2)]
        for t in self.water: t.copy_from_numpy(np.zeros((512, 512, 4), "f4"))
        n = w * h
        rwb = U.shader_resource | U.unordered_access
        self.acc = [d.create_buffer(size=n * 16, struct_size=16, usage=rwb) for _ in range(4)]
        self.sh = [d.create_buffer(size=n * 16, struct_size=16, usage=rwb | U.shared) for _ in range(4)]
        self.out = d.create_buffer(size=n * 4, struct_size=4, usage=rwb | U.copy_source)
        self.hist = [tex(w, h) for _ in range(2)]
        self.bl = []
        a, b = w // 2, h // 2
        for _ in range(7): self.bl.append(tex(max(a, 2), max(b, 2))); a //= 2; b //= 2
        d.wait()
        self.oidn = Denoiser(d.info.adapter_name)
        s = [self.oidn.share(int(b.shared_handle.value), n * 16) for b in self.sh]
        self.filt = self.oidn.filter(w, h, s[0], s[1], s[2], s[3], quality=6)
        self.inst = d.create_buffer(size=MAXI * INST.itemsize, struct_size=INST.itemsize, usage=U.shader_resource | U.copy_destination)
        self.tinst = d.create_buffer(size=MAXI * 64, usage=rwb | U.acceleration_structure_build_input)
        self.lights = d.create_buffer(size=64 * LIGHT.itemsize, struct_size=LIGHT.itemsize, usage=U.shader_resource | U.copy_destination)
        self.puffs = d.create_buffer(size=64 * PUFF.itemsize, struct_size=PUFF.itemsize, usage=U.shader_resource | U.copy_destination)
        self._tlas(MAXI)
        self.have_hist = False; self.prevcam = None; self.hi = 0

    # ---- geometry -------------------------------------------------------------------------------------------------
    def _tlas(self, n):
        d = self.d; bd = self._tdesc(n); sz = d.get_acceleration_structure_sizes(bd)
        self.tl = d.create_acceleration_structure(kind=spy.AccelerationStructureKind.top_level, size=sz.acceleration_structure_size)
        self.tscr = d.create_buffer(size=sz.scratch_size, usage=U.unordered_access)

    def _tdesc(self, n):
        i = spy.AccelerationStructureBuildInputInstances({"instance_buffer": {"buffer": self.tinst, "offset": 0}, "instance_stride": 64, "instance_count": n})
        return spy.AccelerationStructureBuildDesc({"inputs": [i], "flags": spy.AccelerationStructureBuildFlags.prefer_fast_trace})

    def load(self, meshes, dynamic=()):
        """Upload a world. Video memory is shared with whatever else is running, so a failed allocation waits and tries again."""
        for k in range(40):
            try: return self._load(meshes, dynamic)
            except RuntimeError as e:
                self.vb = self.ib = self.info = None; self.blas = []; self.scr = {}; gc.collect()
                if "FAIL" not in str(e) and "memory" not in str(e).lower() or k == 39: raise
                print(f"video memory is full, waiting ({k + 1})", flush=True); time.sleep(15)

    def _load(self, meshes, dynamic=()):
        """meshes: list of (vertex array VTX, index array u4). `dynamic` ids keep their topology and accept new vertices every frame."""
        d = self.d; d.wait(); self.vb = self.ib = self.info = None; self.blas = []; self.scr = {}; gc.collect()
        for _ in range(4): d.submit_command_buffer(d.create_command_encoder().finish()); d.wait()     # let the driver retire the previous world
        voff = np.cumsum([0] + [len(v) for v, _ in meshes]); ioff = np.cumsum([0] + [i.size for _, i in meshes])
        V = np.empty(voff[-1], VTX); I = np.empty(ioff[-1], "u4")
        for k, (v, i) in enumerate(meshes): V[voff[k]:voff[k + 1]] = v; I[ioff[k]:ioff[k + 1]] = i.ravel()
        bu = U.shader_resource | U.acceleration_structure_build_input | U.copy_destination
        self.vb = d.create_buffer(size=V.nbytes, struct_size=32, usage=bu, data=V.view("u1").reshape(-1))
        self.ib = d.create_buffer(size=I.nbytes, struct_size=4, usage=bu, data=I.view("u1"))
        self.voff, self.ioff, self.cnt = voff, ioff, [(len(v), i.size) for v, i in meshes]
        self.blas = [None] * len(meshes); self.scr = {}
        info = np.zeros((len(meshes), 4), "u4")
        order = list(range(len(meshes)))
        small = [k for k in order if self.cnt[k][1] < 600000]
        for grp in [[k] for k in order if self.cnt[k][1] >= 600000] + [small[s:s + 24] for s in range(0, len(small), 24)]:     # heavy meshes one at a time keeps scratch memory low
            enc = d.create_command_encoder(); keep = [self._build(enc, k, k in dynamic) for k in grp]
            d.submit_command_buffer(enc.finish()); d.wait(); keep = None
        il = d.create_acceleration_structure_instance_list(len(meshes))     # the driver's own encoder is the portable way to learn BLAS addresses
        for k in order: il.write(k, spy.AccelerationStructureInstanceDesc({"acceleration_structure": self.blas[k].handle}))
        raw = np.asarray(il.buffer().to_numpy()).view("u4").reshape(-1, 16)[:len(meshes)]
        info[:, 0], info[:, 1], info[:, 2:] = voff[:-1], ioff[:-1], raw[:, 14:16]
        self.info = d.create_buffer(size=info.nbytes, struct_size=16, usage=U.shader_resource, data=info)

    def _build(self, enc, k, dyn=False):
        d = self.d; nv, ni = self.cnt[k]
        i = spy.AccelerationStructureBuildInputTriangles({"vertex_buffers": [{"buffer": self.vb, "offset": int(self.voff[k]) * 32}], "vertex_format": spy.Format.rgb32_float,
            "vertex_count": nv, "vertex_stride": 32, "index_buffer": {"buffer": self.ib, "offset": int(self.ioff[k]) * 4}, "index_format": spy.IndexFormat.uint32, "index_count": ni,
            "flags": spy.AccelerationStructureGeometryFlags.opaque})
        fl = spy.AccelerationStructureBuildFlags.prefer_fast_build if dyn else spy.AccelerationStructureBuildFlags.prefer_fast_trace
        bd = spy.AccelerationStructureBuildDesc({"inputs": [i], "flags": fl})
        if self.blas[k] is None:
            sz = d.get_acceleration_structure_sizes(bd)
            self.blas[k] = d.create_acceleration_structure(kind=spy.AccelerationStructureKind.bottom_level, size=sz.acceleration_structure_size)
            scr = d.create_buffer(size=sz.scratch_size, usage=U.unordered_access)
            if dyn: self.scr[k] = scr
        else: scr = self.scr[k]
        enc.build_acceleration_structure(bd, self.blas[k], None, {"buffer": scr, "offset": 0})
        return scr

    def update_mesh(self, enc, k, v):
        enc.upload_buffer_data(self.vb, int(self.voff[k]) * 32, v.view("u1").reshape(-1)); self._build(enc, k, True)

    # ---- frame ----------------------------------------------------------------------------------------------------
    @staticmethod
    def cam(c, asp):
        p, t = np.asarray(c["eye"], float), np.asarray(c["at"], float); z = t - p; z /= np.linalg.norm(z)
        up = np.asarray(c.get("up", (0, 1, 0)), float); x = np.cross(z, up) ; x /= np.linalg.norm(x); y = np.cross(x, z)
        r = c.get("roll", 0.0)
        if r: x, y = x * np.cos(r) + y * np.sin(r), y * np.cos(r) - x * np.sin(r)
        ty = np.tan(np.radians(c["fov"]) / 2)
        f = lambda v: [float(q) for q in v]
        return {"p": f(p), "focus": float(c.get("focus", np.linalg.norm(t - p))), "x": f(x), "aperture": float(c.get("aperture", 0)), "y": f(y), "tanX": float(ty * asp), "z": f(z), "tanY": float(ty)}

    def render(self, sc, frame, spp=8, sub=4, hist=0.5, readback=True):
        """sc: dict from the film description (cameras, instances at shutter open/close, sky, media, grade)."""
        d = self.d; w, h = self.w, self.h; asp = w / h
        c0, c1 = self.cam(sc["cam"][0], asp), self.cam(sc["cam"][1], asp)
        cut = sc.get("cut", False) or self.prevcam is None
        pc = c0 if cut else self.prevcam
        inst = sc["inst"]; n = len(inst); assert n < MAXI, n
        enc = d.create_command_encoder()
        enc.upload_buffer_data(self.inst, 0, inst.view("u1").reshape(-1))
        lt = sc.get("lights"); nl = 0 if lt is None else len(lt)
        if nl: enc.upload_buffer_data(self.lights, 0, lt.view("u1").reshape(-1))
        pf = sc.get("puffs"); npf = 0 if pf is None else len(pf)
        if npf: enc.upload_buffer_data(self.puffs, 0, pf.view("u1").reshape(-1))
        for k, v in (sc.get("dyn") or {}).items(): self.update_mesh(enc, k, v)
        d.submit_command_buffer(enc.finish())
        for t, a in zip(self.water, sc.get("water") or ()): t.copy_from_numpy(a)
        sky = sc["sky"]; V = {"sky": sky, "noiseTex": self.noise, "wrapS": self.wrap, "clampS": self.clamp}
        cv = {"camX": c0["x"], "camY": c0["y"], "camZ": c0["z"], "tanHalf": [c0["tanX"], c0["tanY"]], "frameIdx": frame}
        enc = d.create_command_encoder()
        self.k_sky.dispatch([self.env.width, self.env.height, 1], vars={**V, **cv, "viewMode": 0, "envOut": self.env}, command_encoder=enc)
        self.k_sky.dispatch([self.venv.width, self.venv.height, 1], vars={**V, **cv, "viewMode": 1, "envOut": self.venv}, command_encoder=enc)
        d.submit_command_buffer(enc.finish())
        P = dict(sc["frame"]); P.update(c0=c0, c1=c1, prev=pc, res=[w, h], frame=frame, nLights=nl, nPuffs=npf)
        per = max(1, spp // sub); td = self._tdesc(n)
        for s in range(sub):
            enc = d.create_command_encoder(); u = (s + .5) / sub
            self.k_inst.dispatch([n, 1, 1], vars={"insts": self.inst, "meshes": self.info, "tlasInst": self.tinst, "subTime": u, "instCount": n}, command_encoder=enc)
            enc.build_acceleration_structure(td, self.tl, None, {"buffer": self.tscr, "offset": 0})
            P.update(spp=per, sampleBase=s * per, subTime=u)
            self.k_pt.dispatch([w, h, 1], vars={**V, "F": P, "tlas": self.tl, "verts": self.vb, "indices": self.ib, "insts": self.inst, "meshes": self.info, "lights": self.lights, "puffs": self.puffs,
                "env": self.env, "viewEnv": self.venv, "waterA": self.water[0], "waterB": self.water[1], "accC": self.acc[0], "accA": self.acc[1], "accN": self.acc[2], "accM": self.acc[3]}, command_encoder=enc)
            d.submit_command_buffer(enc.finish())
        enc = d.create_command_encoder()
        self.k_res.dispatch([w, h, 1], vars={"accC": self.acc[0], "accA": self.acc[1], "accN": self.acc[2], "shC": self.sh[0], "shA": self.sh[1], "shN": self.sh[2], "res": [w, h], "invSpp": 1 / (per * sub)}, command_encoder=enc)
        d.submit_command_buffer(enc.finish()); d.wait()
        self.oidn.run(self.filt)
        enc = d.create_command_encoder(); a, b = self.hist[self.hi], self.hist[1 - self.hi]; self.hi = 1 - self.hi
        self.k_taa.dispatch([w, h, 1], vars={"shO": self.sh[3], "accM": self.acc[3], "histIn": a, "histOut": b, "clampS": self.clamp, "res": [w, h], "histW": 0.0 if cut else hist}, command_encoder=enc)
        src = b
        for i, t in enumerate(self.bl):
            self.k_down.dispatch([t.width, t.height, 1], vars={"src": src, "dst": t, "clampS": self.clamp, "srcTexel": [1 / src.width, 1 / src.height], "add": 1.0 if i == 0 else 0.0}, command_encoder=enc); src = t
        for i in range(len(self.bl) - 2, -1, -1):
            s, t = self.bl[i + 1], self.bl[i]
            self.k_up.dispatch([t.width, t.height, 1], vars={"src": s, "dst": t, "clampS": self.clamp, "srcTexel": [1 / s.width, 1 / s.height], "add": .62}, command_encoder=enc)
        g = dict(exposure=1., contrast=1.12, sat=1.18, bloom=.05, lift=[0, 0, 0], vig=.35, gain=[1, 1, 1], grain=.018, fade=1., frame=float(frame), warp=0., sharpen=.35); g.update(sc.get("grade", {}))
        self.k_film.dispatch([w, h, 1], vars={"G": g, "hdr": b, "bloomT": self.bl[0], "clampS": self.clamp, "outB": self.out, "res": [w, h]}, command_encoder=enc)
        d.submit_command_buffer(enc.finish())
        self.prevcam = c0
        if readback: return self.out.to_numpy().view("u1").reshape(h, w, 4)
        d.wait()


SKY0 = dict(sunDir=[0, 1, 0], sunSize=.0087, sunCol=[10, 9, 8], haze=.02, zenith=[.12, .22, .42], hazeG=.86, horizon=[.6, .6, .6], cloudCover=0., ground=[.1, .09, .08], cloudDens=6., cloudTint=[1, 1, 1], cloudScale=.35,
    cloudWind=[0, 0, 0], cloudAlt=2., cloudDark=[.1, .11, .13], cloudThick=1.6, moonDir=[0, .3, 1], moonR=0., moonLight=[1, .3, -.4], moonGain=1., moonGlow=[1, .3, .1], moonCrack=0., holeC=[0, 0], holeR=0., swirl=0., flashP=[0, 3, 0], flash=0.,
    horizonPow=4., stars=0., time=0., moonFall=0.)
FR0 = dict(storm0=[0, 1, 0, 0], storm1=[0, 0, 0, 0], puffShade=0., marchN=0., spare=[0, 0], fogCol=[.9, .9, .9], fogD=0., fogAmb=[.3, .3, .3], fogH=10., wind=[0, 0, 0], fogY=0., fogNoise=0., fogScale=.02, fogG=.6, fogMax=1000., underwater=0., waterY=-1e5, shutter=.5, clampI=8., waterAbs=[0, 0, 0], caustic=0., deep=[.01, .04, .05],
    wetY=0., sandCol=[.72, .50, .31], ripple=1., time=0., bounces=4, tileA=173., foamAmt=0., tileB=29., wake=[0, 1e6, 0])
