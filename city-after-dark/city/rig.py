"""Turns a Shot into pictures: skies, water, scene cache, exposure."""
import numpy as np, os, time, importlib, sys, city, film; from scene import *; from post import grade,Film; from water import Waves; from PIL import Image
class Rig:
    def __init__(s,gpu): s.g=gpu; s.R={}; s.sc=None; s.key=None; s.wv=Waves(); s.sky=None; s.wt=None
    def scene(s,name,force=False,**over):
        sh=film.S[name]; k=(getattr(sh,'skey',name),repr(sorted(over.items())))   # shots with the same skey share one finished city
        if s.key==k and not force: s.sc.t0=sh.t0
        if s.key!=k or force:
            s.sc=None; s.key=None; t=time.time(); s.sc=city.build(**{**sh.build,**over},verbose=True); 
            s.sc.t0=sh.t0
            for f in sh.sets: f(s.sc)
            s.sc.build(s.g,sh.t0); s.key=k; print(f'[{name}] scene {time.time()-t:.1f}s',flush=True)
        return s.sc
    def rend(s,w,h):
        if (w,h) not in s.R: s.R[(w,h)]=Renderer(s.g,w,h); s.sky=None; s.wt=None
        return s.R[(w,h)]
    def view(s,name,u,h=1080,w=1920,**env):
        import sky as SK; sh=film.S[name]; m=SK.META[sh.sky]; p,l,f=sh.pose(u); dt=1/film.FPS; p2,l2,_=sh.pose(u+dt); vf=2*np.degrees(np.arctan(np.tan(np.radians(f/2))*1.0)); e=dict(sh.env); e.update(env); sunE=np.array(m['sunE'],float)*e.pop('sunMul',1.); e.setdefault('sun',m['sun']); e.setdefault('sunE',tuple(sunE)); return View(p,l,vf,time=sh.t0+u,dpos=p2-p,dlook=l2-l,**e)
    def still(s,name,u=0.,w=1280,h=720,spp=24,out=None,dn=True,slices=1,env={},gr={},seed=None,build={},turn=None):
        sh=film.S[name]; sc=s.scene(name,**build); r=s.rend(w,h); v=s.view(name,u,h,w,**env)
        if s.sky!=(sh.sky,w,h): r.set_sky(np.load(f'cache/sky_{sh.sky}.npy').astype(np.float32)); s.sky=(sh.sky,w,h)
        if s.wt!=(v.time,w,h): a=s.wv(v.time); r.w0=s.g.tex(a[0]); r.w1=s.g.tex(a[1]); s.wt=(v.time,w,h)
        t=time.time(); sh_=.5/film.FPS; v.shut=.34; v.expo=2.**dict(sh.gr,**gr).get('ev',0.)*2 
        if not np.isclose(getattr(sc,'tnow',-1),v.time) or slices>1: sc.set_time(v.time); sc.tnow=v.time
        tp=time.time()-t; turn and turn.__enter__(); tw=time.time(); im=r.render(sc,v,spp,slices=slices,shutter=sh_,denoise='half' if dn else False,seed=seed); g=dict(sh.gr); g.update(gr); tr=time.time()-tw
        if dn:
            if not hasattr(r,'film'): r.film=Film(s.g,w,h)
            px=r.film(im,raw=r.hb[0],seed=int(u*film.FPS),**g)
        else: px=grade(im,seed=int(u*film.FPS),**g)
        tf=time.time()-tw-tr; turn and turn.__exit__(); s.tt='prep %.1f wait %.1f trace %.1f film %.1f spp %.1f'%(tp,tw-t-tp,tr,tf,getattr(r,'mspp',0))
        if out: os.makedirs(os.path.dirname(out),exist_ok=True); Image.fromarray(px).save(out,quality=94); print(f'{out} {time.time()-t:.1f}s',flush=True)
        s.last=im; return px
