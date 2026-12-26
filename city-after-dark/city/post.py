"""Lens and film: glare, veiling, vignette, filmic curve, grade, fine grain. Input linear HDR float32 (H,W,3), output uint8."""
import numpy as np, cv2
def glare(x,strength=.10,star=0.,tint=(1,.97,.95)):
    h,w=x.shape[:2]; c=np.minimum(x,60.); out=np.zeros_like(x); cur=cv2.resize(c,(w//2,h//2),interpolation=cv2.INTER_AREA); W=(.36,.24,.16,.11,.08,.05); ups=[]
    for i,k in enumerate(W):
        cur=cv2.GaussianBlur(cur,(0,0),1.6,borderType=cv2.BORDER_REFLECT); ups.append((k,cur)); cur=cv2.resize(cur,(max(2,cur.shape[1]//2),max(2,cur.shape[0]//2)),interpolation=cv2.INTER_AREA)
    for k,u in ups: out+=k*cv2.resize(u,(w,h),interpolation=cv2.INTER_CUBIC)
    return x*(1-strength)+np.maximum(out,0)*strength*np.array(tint,np.float32)
def filmic(x,toe=.012,white=9.):
    """Hable-style curve with colour held in highlights; per channel mixed with luminance-preserving version"""
    A,B,C_,D,E,F_=.22,.30,.10,.20,.01,.30
    f=lambda v:((v*(A*v+C_*B)+D*E)/(v*(A*v+B)+D*F_))-E/F_
    k=1/f(white); pc=f(x*2.)*k; L=np.maximum(x@np.array([.2126,.7152,.0722],np.float32),1e-6)[...,None]; lp=x/L*(f(L*2.)*k); m=lp.max(-1,keepdims=True); lp=np.where(m>1,lp/np.maximum(m,1e-6)+(1-1/np.maximum(m,1))*.55,lp); return np.clip(.62*pc+.38*lp,0,1)
def grade(x,ev=0.,sat=1.,contrast=1.,lift=(0,0,0),gain=(1,1,1),gamma=1.,gl=.10,vig=.22,white=9.,grain=.006,seed=0,split=None):
    x=np.maximum(x,0).astype(np.float32)*2.**ev; x=glare(x,gl); h,w=x.shape[:2]
    if vig: yy,xx=np.mgrid[0:h,0:w].astype(np.float32); r2=((xx/w-.5)**2*1.0+(yy/h-.5)**2*.7)*2.4; x=x*(1-vig*r2)[...,None]
    x=x*np.array(gain,np.float32); y=filmic(x,white=white); y=np.where(y<=.0031308,12.92*y,1.055*np.power(np.maximum(y,1e-7),1/2.4)-.055)
    if gamma!=1: y=np.power(y,gamma)
    if contrast!=1: y=np.clip(y,0,1); s=y*y*(3-2*y); y=y+(s-y)*(contrast-1)*2
    if sat!=1: l=(y@np.array([.2126,.7152,.0722],np.float32))[...,None]; y=l+(y-l)*sat
    if split is not None: sh,hi=split; l=np.clip(y.mean(-1,keepdims=True),0,1); y=y+(1-l)**2*np.array(sh,np.float32)*.25+l**2*np.array(hi,np.float32)*.25
    y=y+np.array(lift,np.float32)*(1-y)
    rng=np.random.default_rng(seed+991); g=rng.standard_normal((h,w,1),np.float32)
    if grain: g=cv2.GaussianBlur(g,(0,0),.55)[...,None]*1.6; l=np.clip(y.mean(-1,keepdims=True),0,1); y=y+g*grain*(.35+1.2*l*(1-l)*2)
    y=y+(rng.random((h,w,3),np.float32)-.5)/255.   # dither against banding
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
class Film:
    """the finish on the GPU: glare of bright lights only, film curve, grade, sharpening, fine grain. Nothing is computed on the CPU."""
    def __init__(s,gpu,w,h):
        import slangpy as spy; s.spy=spy; s.g,s.w,s.h=gpu,w,h; s.k=gpu.kernel('post','film'); s.kf=gpu.kernel('post','finish'); s.kb=gpu.kernel('post','blr'); s.kd=gpu.kernel('post','down'); s.yb=gpu.empty(w*h,16,'film_y'); s.out=gpu.empty(w*h,4,'film'); A=spy.TextureAddressingMode.clamp_to_edge; s.smp=gpu.dev.create_sampler(address_u=A,address_v=A); s.sz=[(max(2,w>>(q+1)),max(2,h>>(q+1))) for q in range(6)]; T=lambda z:gpu.tex(np.zeros((z[1],z[0],4),np.float16)); s.t0=T(s.sz[0]); s.T=[T(z) for z in s.sz]
    def __call__(s,im4,raw=None,ev=0.,sat=1.,contrast=1.,lift=(0,0,0),gain=(1,1,1),gamma=1.,gl=.045,vig=.14,white=9.,grain=.004,seed=0,split=None,keep=.10,sharp=.5,glT=.7):
        """im4: (h,w,4) float16 linear; raw: GPU buffer of the picture before the denoiser"""
        w,h=s.w,s.h; b=s.g.buf(np.ascontiguousarray(im4).view(np.uint32).reshape(-1,2)); f3=lambda a:s.spy.float3(*[float(v) for v in a]); R=s.spy.uint2(w,h); s.kd.dispatch(thread_count=[w//2,h//2,1],vars=dict(img=b,dst=s.t0,res=R,ev=float(ev),glT=float(glT)))
        for i,z in enumerate(s.sz): s.kb.dispatch(thread_count=[z[0],z[1],1],vars=dict(src=s.t0 if i==0 else s.T[i-1],dst=s.T[i],dres=s.spy.uint2(*z),sg=1.15 if i==0 else 1.35,smp=s.smp))
        sh,hi=split or ((0,0,0),(0,0,0)); sd=int(seed)&0x7fffffff
        s.k.dispatch(thread_count=[w,h,1],vars=dict(img=b,rawi=raw if raw is not None else b,yb=s.yb,smp=s.smp,res=R,ev=float(ev),sat=float(sat),contrast=float(contrast),gamma_=float(gamma),gl=float(gl),vig=float(vig),white=float(white),lift=f3(lift),gain=f3(gain),sh=f3(sh),hi=f3(hi),keep=float(keep if raw is not None else 0),**{f'g{i}':t for i,t in enumerate(s.T)}))
        s.kf.dispatch(thread_count=[w,h,1],vars=dict(yi=s.yb,outp=s.out,res=R,grain=float(grain),sharp=float(sharp),seed=sd)); return s.out.to_numpy().view(np.uint8).reshape(h,w,4)[...,:3].copy()
