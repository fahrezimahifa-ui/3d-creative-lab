"""Skies. make_sky(mood) -> linear HDR panorama (h,w,3) float32 for Renderer.set_sky, META[mood] -> sun, sunE, fogCol.
Mapping: u=atan2(y,x)/2pi, v=sqrt(elevation/90deg), row 0 = horizon, last row = zenith. GPU: atmosphere tables + layered volumetric cloud raymarch (shaders/sky.slang).
CLI: python city/sky.py view <mood> [--box x0,y0,x1,y1 --az 90 --hor .35 --fov 60 --spp 4 --out f.jpg]    fast look at a window of the panorama
     python city/sky.py bake <mood|all> [--spp 6]                                                                  full 8192x1536 into cache/sky_<mood>.npy (+ _T.npy = cloud transmittance)"""
import os,sys,time,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[] if HERE in sys.path else [HERE]
CACHE=os.path.join(HERE,'..','cache'); F=np.float32
def sv(az,el): a,e=np.radians(az),np.radians(el); return (float(np.cos(a)*np.cos(e)),float(np.sin(a)*np.cos(e)),float(np.sin(e)))
# one cloud layer; field order = struct Lay in sky.slang
LF=('h0','h1','sigma','cover','scale','stretch','vsc','edge','wscale','wamp','windAz','warp','mPW','mGN','mWO','mRD','erode','dscale','wisp','flat','steps','sunMul','ambMul','gndMul','litEl','hazeD','seed','rag','tr','tg','tb','ta')
LD=dict(h0=2200.,h1=2800.,sigma=.02,cover=.5,scale=5200.,stretch=1.,vsc=1.,edge=.25,wscale=60000.,wamp=.35,windAz=.35,warp=900.,mPW=.55,mGN=.1,mWO=.35,mRD=0.,erode=.45,dscale=1100.,wisp=.35,flat=.35,steps=72.,sunMul=1.,ambMul=1.,gndMul=1.,litEl=-5.,hazeD=70000.,seed=0.,rag=.5,tr=1.,tg=1.,tb=1.,ta=1.)
def lay(**k): d=dict(LD); assert set(k)<=set(d),set(k)-set(d); d.update(k); return d
# art gradient: colours at elevations EL for the sun side and for the far side, w=((1+cos)/2)**k
EL=(0,2.5,5,10,16,25,45,90)
MOODS=dict(
 crimson=dict(sun=(125,-1.1),sunE=(1.5,.42,.13),art=.85,phys=9.,atm=dict(mie=2.2,ozone=1.3),k=5.,
  near=((.50,.080,.055),(.85,.125,.065),(1.25,.19,.062),(1.38,.235,.066),(.95,.215,.095),(.50,.16,.115),(.16,.085,.10),(.07,.055,.085)),
  far=((.090,.042,.054),(.115,.052,.066),(.14,.063,.080),(.16,.075,.095),(.15,.075,.095),(.11,.066,.090),(.055,.045,.078),(.040,.036,.066)),
  cloudSun=(.85,1.25,3.9),amb=(.20,.46,.45),side=(.010,.032,.11),sideK=.5,gnd=(.010,.008,.008),gndR=9000.,g=.72,msA=.52,msB=.80,haze=(.30,.08,.065),hazeMix=1.,
  layers=[lay(h0=2300,h1=2650,sigma=.0085,cover=.60,scale=4400,vsc=3.,ta=2.6,edge=.30,wscale=52000,wamp=.44,erode=.95,dscale=900,wisp=.35,warp=520,litEl=-7,seed=1.3,hazeD=170000,tr=.95,tg=.97,tb=1.1),
          lay(h0=4300,h1=4550,sigma=.006,cover=.50,scale=4600,vsc=2.8,ta=2.,edge=.36,wscale=80000,wamp=.38,mPW=.35,mGN=.1,mWO=.55,erode=.85,dscale=1000,litEl=-6,seed=4.1,steps=36,hazeD=130000),
          lay(h0=8200,h1=8700,sigma=.0016,cover=.48,scale=16000,stretch=2.6,vsc=3.,edge=.5,windAz=1.2,wscale=120000,wamp=.40,mPW=.15,mGN=.55,mWO=0,mRD=.30,erode=.65,dscale=4600,wisp=1.,warp=6500,steps=14,seed=7.7,litEl=-3,hazeD=120000,sunMul=.35,tr=1.15,tg=.80,tb=.85)],
  blobs=[(122,9,26,6.5,-.50,0),(100,24,9,5,-.20,0),(75,22,40,14,.16,0),(125,24,22,7,.25,0)]),
 violet=dict(sun=(116,-2.0),sunE=(.75,.24,.20),art=.93,phys=8.,atm=dict(mie=1.8,ozone=1.6),k=4.,
  near=((.15,.060,.092),(.23,.072,.100),(.48,.126,.104),(.42,.110,.106),(.30,.086,.110),(.22,.075,.114),(.13,.066,.115),(.075,.052,.100)),
  far=((.085,.055,.095),(.105,.060,.100),(.125,.066,.105),(.125,.066,.110),(.110,.063,.112),(.085,.058,.11),(.058,.048,.098),(.045,.040,.085)),
  cloudSun=(1.25,1.55,5.6),amb=(.50,.72,.82),side=(.030,.060,.13),sideK=.4,gnd=(.010,.008,.012),gndR=9000.,g=.68,msA=.52,msB=.72,haze=(.15,.062,.095),hazeMix=.8,
  layers=[lay(h0=1900,h1=2450,sigma=.0085,cover=.47,scale=7600,vsc=2.8,ta=1.8,edge=.36,wscale=70000,wamp=.42,erode=.75,dscale=1700,wisp=.45,warp=950,litEl=-6,seed=2.2,hazeD=62000,sunMul=.35),
          lay(h0=4600,h1=5000,sigma=.0070,cover=.64,scale=8800,stretch=1.5,vsc=3.,ta=1.7,sunMul=1.5,edge=.50,wscale=90000,wamp=.35,mPW=.35,mGN=.3,mWO=.2,mRD=.15,erode=.75,dscale=2300,wisp=.6,warp=1400,litEl=-5,seed=5.1,steps=36,hazeD=80000),
          lay(h0=8200,h1=8700,sigma=.0014,cover=.50,scale=19000,stretch=2.4,windAz=1.15,sunMul=.5,vsc=3.,edge=.5,wscale=120000,wamp=.3,mPW=.1,mGN=.55,mWO=0,mRD=.35,erode=.55,dscale=6200,wisp=1.,warp=5200,steps=14,seed=8.7,litEl=-3,hazeD=170000)],
  blobs=[(118,6,30,4.5,-.30,0),(90,15,20,5.5,.34,0),(112,20,12,6,-.30,0),(70,25,25,12,.10,0)]),
 neon=dict(sun=(200,-14),sunE=(0,0,0),art=1.,phys=0.,atm=dict(),k=1.,
  near=((.0085,.0135,.0225),(.0070,.0120,.0200),(.0052,.0096,.0165),(.0038,.0078,.0135),(.0030,.0068,.0118),(.0026,.0060,.0104),(.0022,.0052,.0090),(.0019,.0045,.0080)),
  far=((.0085,.0135,.0225),(.0070,.0120,.0200),(.0052,.0096,.0165),(.0038,.0078,.0135),(.0030,.0068,.0118),(.0026,.0060,.0104),(.0022,.0052,.0090),(.0019,.0045,.0080)),
  cloudSun=(0,0,0),amb=(.30,.32,.34),side=(.0,.0,.0),sideK=.4,gnd=(.0205,.0190,.0215),gndR=9000.,g=.6,msA=.5,msB=.4,haze=(.0085,.0135,.0225),hazeMix=.5,
  layers=[lay(h0=1500,h1=2300,sigma=.0021,cover=.44,scale=7600,vsc=2.8,edge=.95,wscale=52000,wamp=.45,erode=.55,dscale=1800,wisp=.55,warp=1800,seed=3.3,hazeD=50000,steps=56)],
  blobs=[(115,16,22,8,.18,0),(80,20,25,10,-.10,0)]),
 rain=dict(sun=(100,-20),sunE=(0,0,0),art=1.,phys=0.,atm=dict(),k=1.,
  near=((.028,.027,.032),(.024,.025,.030),(.018,.020,.026),(.015,.018,.024),(.012,.0155,.0215),(.011,.0145,.0205),(.010,.0135,.019),(.010,.0135,.019)), far=((.028,.027,.032),(.024,.025,.030),(.018,.020,.026),(.015,.018,.024),(.012,.0155,.0215),(.011,.0145,.0205),(.010,.0135,.019),(.010,.0135,.019)),
  cloudSun=(0,0,0),amb=(.15,.18,.20),side=(0,0,0),sideK=.4,gnd=(.036,.038,.046),gndR=5000.,g=.6,msA=.5,msB=.4,haze=(.028,.027,.032),hazeMix=0.,
  layers=[lay(h0=480,h1=900,sigma=.0060,cover=.44,scale=2700,vsc=4.2,edge=.42,wscale=13000,wamp=.45,mPW=.4,mGN=.3,mWO=.2,mRD=.1,erode=.55,dscale=800,wisp=.7,warp=900,seed=5.7,hazeD=11000,steps=56,rag=1.),
          lay(h0=1000,h1=1500,sigma=.012,cover=1.0,scale=4200,vsc=3.6,edge=.9,wscale=20000,wamp=.5,mPW=.4,mGN=.5,mWO=.1,erode=.45,dscale=1500,warp=1400,seed=9.1,hazeD=11000,steps=28,gndMul=.42)],
  blobs=[]),
 moon=dict(sun=(131,13.5),sunE=(.0105,.0125,.0165),art=1.,phys=0.,atm=dict(),k=1.,moon=1,
  near=((.0098,.0148,.0290),(.0086,.0140,.0280),(.0070,.0122,.0252),(.0054,.0102,.0220),(.0045,.0088,.0195),(.0040,.0080,.0175),(.0032,.0068,.0145),(.0026,.0056,.0120)),
  far=((.0098,.0148,.0290),(.0086,.0140,.0280),(.0070,.0122,.0252),(.0054,.0102,.0220),(.0045,.0088,.0195),(.0040,.0080,.0175),(.0032,.0068,.0145),(.0026,.0056,.0120)),
  cloudSun=(.0165,.0215,.0320),amb=(.30,.30,.32),side=(0,0,0),sideK=.4,gnd=(.0076,.0104,.0180),gndR=14000.,g=.87,msA=.45,msB=.8,haze=(.0095,.0145,.0285),hazeMix=.5,
  layers=[lay(h0=2300,h1=2600,sigma=.0070,cover=.17,scale=4200,stretch=1.5,windAz=.9,vsc=2.8,edge=.62,wscale=42000,wamp=.38,erode=1.05,dscale=950,wisp=.75,warp=800,seed=6.4,hazeD=60000,litEl=24,steps=48)],
  blobs=[(122.5,23.2,8,3.4,.46,0),(138,13,18,4.8,.52,0),(95,20,20,16,-.30,0),(108,26,6,8,-.3,0)]),
 fog=dict(sun=(106,-5.0),sunE=(.10,.085,.12),art=1.,phys=0.,atm=dict(),k=2.5,
  near=((.062,.066,.112),(.20,.112,.150),(.29,.138,.173),(.092,.108,.195),(.074,.099,.182),(.075,.102,.188),(.046,.074,.140),(.030,.051,.104)),
  far=((.055,.068,.115),(.062,.075,.125),(.080,.085,.140),(.075,.090,.152),(.066,.090,.158),(.055,.082,.150),(.038,.061,.120),(.028,.048,.098)),
  cloudSun=(0,0,0),amb=(.36,.41,.46),side=(.008,.020,.030),sideK=.35,gnd=(.005,.006,.008),gndR=9000.,g=.6,msA=.5,msB=.4,haze=(.048,.062,.108),hazeMix=.35,
  layers=[lay(h0=1500,h1=1950,sigma=.0055,cover=.45,scale=6400,stretch=1.5,vsc=2.8,edge=.50,wscale=60000,wamp=.45,mPW=.5,mGN=.2,mWO=.3,ta=1.25,erode=.90,dscale=1000,wisp=.40,warp=900,seed=3.9,hazeD=80000),
          lay(h0=3300,h1=3700,sigma=.0045,cover=.60,scale=9800,stretch=2.2,vsc=3.,edge=.55,wscale=90000,wamp=.45,mPW=.3,mGN=.3,mWO=.3,mRD=.1,ta=1.2,erode=.80,dscale=1700,wisp=.6,warp=1500,seed=8.2,steps=36,hazeD=130000,ambMul=1.9)],
  blobs=[(98,4.6,40,1.9,-.40,-1),(112,16,30,6,.30,0),(72,17,15,9,-.22,0),(126,2.2,16,2.2,.35,0)]),
 sunrise=dict(sun=(118,3.5),sunE=(2.9,1.15,.34),art=.985,phys=3.2,atm=dict(mie=3.,ozone=1.),k=8.,
  near=((.80,.29,.16),(1.05,.38,.18),(1.15,.42,.19),(1.15,.47,.27),(.88,.44,.35),(.62,.42,.42),(.42,.32,.36),(.30,.25,.33)),
  far=((.42,.24,.22),(.48,.27,.25),(.64,.34,.29),(.62,.375,.34),(.50,.385,.41),(.42,.37,.43),(.34,.27,.34),(.26,.22,.31)),
  glow=((1.7,.47,.03,6.0),(2.6,.92,.13,2.)),
  cloudSun=(3.0,2.3,1.7),amb=(.8,.8,.82),side=(.12,.12,.12),sideK=.3,gnd=(.0,.0,.0),gndR=9000.,g=.70,msA=.55,msB=.4,haze=(.8,.30,.19),hazeMix=.9,
  layers=[lay(h0=3600,h1=3760,sigma=.0036,cover=-.02,scale=5200,stretch=2.2,vsc=2.6,edge=.45,wscale=46000,wamp=.40,mPW=.4,mGN=.1,mWO=.2,mRD=.3,erode=.65,dscale=1300,wisp=.9,warp=1600,litEl=3.5,seed=2.9,steps=32,hazeD=80000,sunMul=1.4),
          lay(h0=8000,h1=8400,sigma=.0007,cover=.38,windAz=1.3,sunMul=.55,tg=.92,tb=1.1,scale=17000,stretch=2.2,vsc=3.,edge=.6,wscale=110000,wamp=.42,mPW=.1,mGN=.5,mWO=0,mRD=.4,erode=.7,dscale=5000,wisp=1.,warp=5200,steps=14,seed=6.7,litEl=3.5,hazeD=90000)],
  blobs=[(117,7,6,4,.24,0),(128,20,16,8,.20,0)]),
 blue=dict(sun=(112,-8),sunE=(0,0,0),art=1.,phys=0.,atm=dict(),k=2.2,
  near=((.150,.098,.078),(.122,.098,.095),(.082,.088,.112),(.051,.070,.116),(.036,.057,.110),(.026,.045,.094),(.017,.032,.071),(.012,.024,.057)),
  far=((.055,.062,.088),(.048,.058,.090),(.040,.054,.090),(.031,.047,.084),(.025,.040,.076),(.019,.033,.066),(.014,.026,.054),(.011,.022,.048)),
  cloudSun=(0,0,0),amb=(.34,.38,.42),side=(.012,.012,.012),sideK=.35,gnd=(.012,.009,.009),gndR=9000.,g=.6,msA=.5,msB=.4,haze=(.060,.064,.088),hazeMix=.4,
  layers=[lay(h0=1900,h1=2350,sigma=.0060,cover=.36,scale=6800,stretch=1.6,vsc=2.8,edge=.50,wscale=60000,wamp=.45,mPW=.5,mGN=.2,mWO=.3,ta=1.2,erode=.90,dscale=1050,wisp=.45,warp=950,seed=6.1,hazeD=70000),
          lay(h0=4300,h1=4700,sigma=.0040,cover=.50,scale=9800,stretch=2.4,vsc=3.,edge=.55,wscale=90000,wamp=.45,mPW=.3,mGN=.3,mWO=.3,mRD=.1,ta=1.2,erode=.80,dscale=1700,wisp=.7,warp=1500,seed=9.4,steps=36,hazeD=130000,ambMul=1.8)],
  blobs=[(112,5,30,2.5,-.30,0)]),
 morning=dict(sun=(-36,11.),sunE=(9.3,7.3,5.1),art=1.,phys=0.,atm=dict(),k=2.2,
  near=((1.55,1.12,.76),(1.65,1.22,.86),(1.45,1.15,.90),(1.05,.95,.88),(.76,.77,.84),(.52,.60,.78),(.30,.40,.64),(.20,.30,.54)),
  far=((.66,.56,.53),(.64,.56,.56),(.56,.54,.60),(.42,.48,.61),(.32,.42,.60),(.24,.35,.55),(.16,.26,.46),(.12,.21,.40)),
  cloudSun=(2.0,1.6,1.25),amb=(.8,.8,.82),side=(.10,.10,.10),sideK=.3,gnd=(.02,.02,.02),gndR=9000.,g=.55,msA=.55,msB=.4,haze=(.62,.55,.55),hazeMix=.9,
  layers=[lay(h0=3400,h1=3640,sigma=.0050,cover=.24,scale=4600,stretch=1.7,vsc=2.6,edge=.40,wscale=52000,wamp=.42,mPW=.4,mGN=.1,mWO=.3,mRD=.2,erode=.80,dscale=1000,wisp=.8,warp=1100,litEl=9.,seed=3.4,steps=36,hazeD=80000,sunMul=1.2),
          lay(h0=8000,h1=8400,sigma=.0009,cover=.46,windAz=1.3,sunMul=.7,scale=17000,stretch=2.6,vsc=3.,edge=.6,wscale=110000,wamp=.42,mPW=.1,mGN=.5,mWO=0,mRD=.4,erode=.75,dscale=4600,wisp=1.,warp=6200,steps=14,seed=7.9,litEl=9.,hazeD=110000)],
  blobs=[]))
META={k:dict(sun=sv(*m['sun']),sunE=tuple(m['sunE']),fogCol=(0.,0.,0.)) for k,m in MOODS.items()}
_mp=os.path.join(CACHE,'sky_meta.json')
def _load_meta():
    if os.path.exists(_mp):
        try:
            for k,v in json.load(open(_mp)).items():
                if k in META: META[k]['fogCol']=tuple(v['fogCol'])
        except Exception: pass
_load_meta()
_S={}
def _wait(d): d.wait()
def _tex3(g,a):
    import slangpy as spy
    U=spy.TextureUsage; n=a.shape[0]; t=g.dev.create_texture(type=spy.TextureType.texture_3d,format=spy.Format.rgba16_float,width=n,height=n,depth=n,usage=U.shader_resource|U.copy_destination); t.copy_from_numpy(np.ascontiguousarray(a.astype(np.float16))); return t
def _eq(a):
    """equalise each channel to a uniform distribution, so that coverage means covered fraction"""
    o=np.empty_like(a)
    for c in range(a.shape[-1]):
        x=a[...,c].ravel(); q=np.quantile(x[::7],np.linspace(0,1,513)); q=np.maximum.accumulate(q+np.arange(513)*1e-9); o[...,c]=np.interp(x,q,np.linspace(0,1,513)).reshape(a.shape[:-1])
    return o
def _weather(n=1024):
    fy=np.fft.fftfreq(n)[:,None]*n; fx=np.fft.rfftfreq(n)[None]*n; r=np.hypot(fx,fy); rng=np.random.default_rng(77); out=[]
    def f(p,lo): 
        s=rng.standard_normal(r.shape)+1j*rng.standard_normal(r.shape); a=np.where(r>0,1/np.maximum(r,1)**p,0)*np.clip(r/lo,0,1)**2*np.exp(-(r/38)**2); x=np.fft.irfft2(s*a,(n,n)); return x/x.std()
    a=f(1.9,3); b=f(1.6,4); c=f(2.0,4); gy,gx=np.gradient(c); k=1/np.std(gx); w=np.stack([a,b],-1); w=_eq(w); return np.concatenate([w,np.stack([gy*k,-gx*k],-1)],-1).astype(F)
def _init():
    if _S: return _S
    import slangpy as spy; from gpu import Gpu
    g=Gpu(); os.makedirs(CACHE,exist_ok=True); fp=os.path.join(CACHE,'sky_noise.npz'); src=open(os.path.join(HERE,'shaders','sky.slang')).read().split('// ---- atmosphere')[0]
    import hashlib; hk=hashlib.md5(src.encode()).hexdigest(); z=None
    if os.path.exists(fp):
        z=np.load(fp); z=z if str(z['k'])==hk else None
    if z is None:
        k=g.kernel('sky','noise3'); vs=[]
        for kind,n in((0,128),(1,96)):
            b=g.empty(n**3,16)
            for q in range(0,n,8): k.dispatch(thread_count=[n,n,8],vars=dict(nout=b,nres=n,nkind=kind,noff=spy.uint3(0,0,q))); g.dev.wait()
            vs.append(_eq(b.to_numpy().view(F).reshape(n,n,n,4)))
        np.savez(fp,k=hk,a=vs[0].astype(np.float16),b=vs[1].astype(np.float16)); z=dict(a=vs[0],b=vs[1])
    A=spy.TextureAddressingMode; _S.update(g=g,spy=spy,base=_tex3(g,z['a']),det=_tex3(g,z['b']),wea=g.tex(_weather()),sW=g.dev.create_sampler(address_u=A.wrap,address_v=A.wrap,address_w=A.wrap),sC=g.dev.create_sampler(address_u=A.clamp_to_edge,address_v=A.clamp_to_edge,address_w=A.clamp_to_edge),kt=g.kernel('sky','ltrans'),ka=g.kernel('sky','latmo'),kc=g.kernel('sky','clouds'))
    return _S
def _pack_art(near,far,w,h):
    from scipy.interpolate import PchipInterpolator as P
    x=np.sqrt(np.array(EL)/90.); v=(np.arange(h)+.5)/h; f=lambda c:np.exp(P(x,np.log(np.maximum(np.array(c),1e-5)))(v)); return f(near),f(far)
def atmosphere(m,w=1024,h=384):
    """smooth sky table (h,w,3): physical single scattering blended with the art gradient"""
    S=_init(); g,spy=S['g'],S['spy']; sun=np.array(sv(*m['sun'])); at=dict(mie=1.,mieTint=(1,1,1),mieG=.76,ozone=1.,rayl=1.); at.update(m['atm']); f3=lambda a:spy.float3(*[float(q) for q in a])
    A=lambda w,h:dict(sun=f3(sun),mie=float(at['mie']),mieTint=f3(at['mieTint']),mieG=float(at['mieG']),ozone=float(at['ozone']),rayl=float(at['rayl']),w=w,h=h)
    b=g.empty(128*512,16); S['kt'].dispatch(thread_count=[128,512,1],vars=dict(A=A(128,512),tout=b)); g.dev.wait(); tr=b.to_numpy().view(F).reshape(512,128,4); tt=g.tex(tr); m['_trans']=tt
    ph=np.zeros((h,w,3),F)
    if m['phys']>0: b=g.empty(w*h,16); S['ka'].dispatch(thread_count=[w,h,1],vars=dict(A=A(w,h),tout=b,trans=tt,smpC=S['sC'],smpW=S['sW'])); g.dev.wait(); ph=b.to_numpy().view(F).reshape(h,w,4)[...,:3]*m['phys']
    n,f=_pack_art(m['near'],m['far'],w,h); az=(np.arange(w)+.5)/w*2*np.pi; ww=((1+np.cos(az-np.radians(m['sun'][0])))/2)**m['k']; a=n[:,None]*ww[None,:,None]+f[:,None]*(1-ww[None,:,None])
    x=a*m['art']+ph*(1-m['art']) if m['phys']>0 else a
    if 'glow' in m or m.get('moon'):
        e=((np.arange(h)+.5)/h)**2*np.pi/2; d=np.stack([np.cos(az)[None]*np.cos(e)[:,None],np.sin(az)[None]*np.cos(e)[:,None],np.repeat(np.sin(e)[:,None],w,1)],-1); an=np.degrees(np.arccos(np.clip(d@sun,-1,1)))
        for r,gg,bb,s in m.get('glow',()): x=x+np.array([r,gg,bb])*np.exp(-an/s)[...,None]
        if m.get('moon'): x=x+np.array([.0045,.0085,.0170])*(np.exp(-an/9.)*.9+np.exp(-an/2.6)*1.5+np.exp(-an/.9)*4.)[...,None]
    return x.astype(F),ph
def _render(mood,w=8192,h=1536,seed=0,t=0.,spp=5,win=None,alpha=False,verbose=False,over=None,raw=False):
    """win=(x0,y0,x1,y1) pixels renders only that part (others stay smooth sky). alpha=True adds a 4th channel: cloud transmittance (1 = clear), useful to dim the sun or moon disc behind clouds."""
    S=_init(); g,spy=S['g'],S['spy']; m=dict(MOODS[mood]); m.update(over or {}); t0=time.time(); f3=lambda a:spy.float3(*[float(q) for q in a]); sun=np.array(sv(*m['sun']))
    lut,_=atmosphere(m); H,W=lut.shape[:2]; im=np.ones((H,W,4),F); im[...,:3]=lut; lt=g.tex(im,mips=True)
    el=((np.arange(H)+.5)/H)**2*90; az=(np.arange(W)+.5)/W*360; da=(az-m['sun'][0]+180)%360-180; cw=np.cos(np.radians(el))*((np.arange(H)+.5)/H)
    top=(lut[el>25].mean(1)*cw[el>25][:,None]).sum(0)/cw[el>25].sum(); sd=lut[(el>1)&(el<14)][:,np.abs(da)<45].mean((0,1))
    L=np.array([[l[k] for k in LF] for l in m['layers']],F); L[:,LF.index('seed')]+=seed*3.17; L[:,LF.index('tr')]*=1.
    a=np.array([(*b[:5],b[5],0,0) for b in m['blobs']] or [(0,0,1,1,0,-1,0,0)],F); lb=g.buf(L); ab=g.buf(a)
    x0,y0,x1,y1=win or (0,0,w,h); ww,hh=x1-x0,y1-y0; acc=g.empty(ww*hh,16); tw,th=512,192
    base=dict(lays=lb,arts=ab,base=S['base'],detail=S['det'],wea=S['wea'],skyL=lt,trans=m['_trans'],smpW=S['sW'],smpC=S['sC'],acc=acc)
    C=dict(res=spy.uint2(w,h),win=spy.uint2(ww,hh),nLay=len(L),sun=f3(sun),nArt=len(m['blobs']),sunE=f3(m['cloudSun']),time=float(t),ambT=f3(top*np.array(m['amb'])*1.),g=float(m['g']),ambS=f3(sd*np.array(m['side'])),sideK=float(m['sideK']),gnd=f3(m['gnd']),gndR=float(m['gndR']),wind=spy.float2(9.,2.),msA=float(m['msA']),msB=float(m['msB']),haze=f3(m['haze']),hazeMix=float(m['hazeMix']),x0=int(x0),y0=int(y0))
    e=g.dev.create_command_encoder(); e.clear_buffer(acc); g.dev.submit_command_buffer(e.finish())
    tl=[]
    for f in range(spp):
        for y in range(0,hh,th):
            for x in range(0,ww,tw):
                q0=time.time(); S['kc'].dispatch(thread_count=[tw,th,1],vars=dict(base,C=dict(C,frame=f+seed*64,off=spy.uint2(x,y)))); g.dev.wait(); tl.append(time.time()-q0)
    r=acc.to_numpy().view(F).reshape(hh,ww,4)/spp
    if win:
        import cv2; full=np.ones((h,w,4),F); full[...,:3]=cv2.resize(lut,(w,h),interpolation=cv2.INTER_LINEAR); full[y0:y1,x0:x1]=r; r=full
    if verbose: print(f'{mood}: {time.time()-t0:.1f}s dispatch median {np.median(tl)*1000:.0f} max {np.max(tl)*1000:.0f} ms n={len(tl)} ambT {top.round(4)} side {sd.round(4)}',flush=True)
    return r if alpha else r[...,:3]
def project(pano,az=90.,hor=.35,fov=60.,W=998,Hh=560):
    """pinhole view with a level camera, the horizon at height fraction hor from the bottom (lens shift)"""
    import cv2
    h,w=pano.shape[:2]; f=W/2/np.tan(np.radians(fov/2)); xx,yy=np.meshgrid((np.arange(W)+.5-W/2)/f,(Hh*(1-hor)-np.arange(Hh)-.5)/f); a=np.radians(az)-np.arctan(xx); e=np.arctan2(yy,np.hypot(1,xx)); v=np.sqrt(np.maximum(e,0)/(np.pi/2))*h-.5; u=(a/(2*np.pi)%1)*w-.5
    p=np.concatenate([pano[:,-2:],pano,pano[:,:2]],1); o=np.stack([cv2.remap(p[...,c].astype(F),(u+2).astype(F),np.clip(v,0,h-1).astype(F),cv2.INTER_LINEAR) for c in range(3)],-1); o[e<0]*=.25*np.exp(e[e<0]*3)[:,None]; return o
def disc(lin,k,az,hor,fov):
    """stand-in for the renderer's sun or moon disc, only for judging"""
    Hh,W=lin.shape[:2]; f=W/2/np.tan(np.radians(fov/2)); xx,yy=np.meshgrid((np.arange(W)+.5-W/2)/f,(Hh*(1-hor)-np.arange(Hh)-.5)/f); a=np.radians(az); d=np.stack([np.cos(a)+xx*np.sin(a),np.sin(a)-xx*np.cos(a),yy],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); an=np.degrees(np.arccos(np.clip(d@np.array(META[k]['sun']),-1,1))); r=.75 if k=='moon' else .45
    return lin+np.clip((r-an)/.04,0,1)[...,None]*np.array((.55,.6,.7) if k=='moon' else (30,16,5.),F)
def view_window(w,h,az,fov,hor,Hh=560,W=998,pad=1.5):
    f=W/2/np.tan(np.radians(fov/2)); top=np.degrees(np.arctan(Hh*(1-hor)/f))+1; x0=int(max(0,(az-fov/2-pad)/360*w)); x1=int(min(w,(az+fov/2+pad)/360*w)); return (x0,0,x1,min(h,int(np.sqrt(top/90)*h)+2))
def denoise(x,pad=32):
    """OIDN on (h,w,4): colour only, wraps around in u; returns the input when the denoiser is not available"""
    try:
        from oidn import Oidn
        c=np.concatenate([x[:,-pad:,:3],x[...,:3],x[:,:pad,:3]],1); c=np.concatenate([c[pad-1::-1],c,c[:-pad-1:-1]],0); k=.25/max(float(np.median(c)),1e-6); h,w=c.shape[:2]
        if (h,w) not in _S: _S[(h,w)]=Oidn(w,h)
        z=np.zeros_like(c); o=_S[(h,w)](np.ascontiguousarray(c*k),z+.5,z)/k; o=np.maximum(o[pad:-pad,pad:-pad],0); y=x.copy(); y[...,:3]=o; return y
    except Exception as e: print('denoise skipped:',e); return x
FOCUS=(15.,170.,34.)   # azimuth range and top elevation that the film looks at: full resolution there, half resolution elsewhere
def make_sky(mood,w=8192,h=1536,seed=0,t=0.,spp=4,alpha=False,verbose=False,over=None,focus=FOCUS):
    """linear HDR panorama (h,w,3). alpha=True adds a 4th channel: cloud transmittance (1 = clear), to dim the sun or moon disc behind clouds."""
    import cv2
    t0=time.time(); lo=denoise(_render(mood,w//2,h//2,seed,t,max(2,spp-1),over=over,alpha=True,raw=True,verbose=verbose)); r=np.concatenate([lo[:,-4:],lo,lo[:,:4]],1); r=np.maximum(cv2.resize(r,(w+16,h),interpolation=cv2.INTER_CUBIC)[:,8:-8],0); t1=time.time()
    x0,x1,y1=int(focus[0]/360*w),int(focus[1]/360*w),int(np.sqrt(focus[2]/90)*h); f=_render(mood,w,h,seed,t,spp,win=(x0,0,x1,y1),over=over,alpha=True,raw=True,verbose=verbose)[:y1,x0:x1]; f=denoise(f); m=max(8,w//100)
    X=np.arange(x1-x0); Y=np.arange(y1); k=np.clip(np.minimum(X,x1-x0-1-X)/m,0,1)[None]*np.clip((y1-1-Y)/m,0,1)[:,None]; k=(k*k*(3-2*k))[...,None].astype(F); r[:y1,x0:x1]=r[:y1,x0:x1]*(1-k)+f*k; r[...,3]=np.clip(r[...,3],0,1)
    b=int(h*np.sqrt(5/90.)); fz=r[:b,int(w*.12):int(w*.38),:3].mean((0,1)); META[mood]=dict(sun=tuple(float(q) for q in sv(*MOODS[mood]['sun'])),sunE=tuple(MOODS[mood]['sunE']),fogCol=tuple(round(float(q),5) for q in fz))
    if verbose: print(f"{mood}: full {time.time()-t0:.1f}s (low-res pass {t1-t0:.1f}s) fogCol {META[mood]['fogCol']}",flush=True)
    r=r.astype(F); return r if alpha else r[...,:3]
def bake(mood,spp=4):
    r=make_sky(mood,spp=spp,alpha=True,verbose=True); assert np.isfinite(r).all(); np.save(os.path.join(CACHE,f'sky_{mood}.npy'),r[...,:3].astype(np.float16)); np.save(os.path.join(CACHE,f'sky_{mood}_T.npy'),(r[::2,::2,3]*255+.5).astype(np.uint8))
    d={}
    if os.path.exists(_mp):
        try: d=json.load(open(_mp))
        except Exception: d={}
    d[mood]=META[mood]; json.dump(d,open(_mp,'w'),indent=1); return r
def load(mood): return np.load(os.path.join(CACHE,f'sky_{mood}.npy')).astype(F)
VIEW=dict(crimson=('R01',90,.285),violet=('R05',90,.41),neon=('R02',90,.33),rain=('R07',90,.28),moon=('R06',112,.20),fog=('R08',90,.41),sunrise=('R04',101,.49))   # azimuth, horizon height of the test views
if __name__=='__main__':
    import argparse; from post import grade; from PIL import Image
    p=argparse.ArgumentParser(); p.add_argument('cmd'); p.add_argument('mood'); p.add_argument('--az',type=float); p.add_argument('--hor',type=float); p.add_argument('--fov',type=float,default=60); p.add_argument('--spp',type=int,default=3); p.add_argument('--ev',type=float,default=0); p.add_argument('--seed',type=int,default=0); p.add_argument('--out',default='v'); p.add_argument('--res',type=int,default=998); p.add_argument('--pw',type=int,default=4096); p.add_argument('--cached',type=int,default=0); p.add_argument('--ref',type=int,default=1); p.add_argument('--zoom'); o=p.parse_args(); ks=list(MOODS) if o.mood=='all' else o.mood.split(',')
    if o.cmd=='bake':
        for k in ks: bake(k,o.spp)
    else:
        D=os.path.join(HERE,'..','out','stills','sky'); os.makedirs(D,exist_ok=True)
        for k in ks:
            rf,az,hor=VIEW[k]; az=o.az if o.az is not None else az; hor=o.hor if o.hor is not None else hor; W=o.res; Hh=round(W*.5611); pan=load(k) if o.cached else _render(k,w=o.pw,h=o.pw*3//16,spp=o.spp,seed=o.seed,win=view_window(o.pw,o.pw*3//16,az,o.fov,hor,Hh,W),verbose=True); lin=project(pan,az,hor,o.fov,W,Hh); lin=disc(lin,k,az,hor,o.fov) if k in('moon','sunrise') else lin; im=grade(lin,ev=o.ev+(-1 if k=='sunrise' else 0),gl=.06,vig=.15)
            c=int(Hh*(1-hor)); outs=[im[:c]] if not o.zoom else [im[:c][int(o.zoom.split(',')[1]):,int(o.zoom.split(',')[0]):][:560,:998]]; f=lambda y,x:tuple(float(q) for q in lin[int(c*y)-4:int(c*y)+4,int(W*x)-4:int(W*x)+4].mean((0,1)).round(4)); print(k,'lin',[f(y,x) for y,x in((.1,.1),(.1,.8),(.4,.2),(.4,.7),(.75,.1),(.75,.6),(.95,.3))])
            fn=os.path.join(D,f'{o.out}_{k}.jpg'); Image.fromarray(np.concatenate(outs,0)).save(fn,quality=93); print(fn,flush=True)
