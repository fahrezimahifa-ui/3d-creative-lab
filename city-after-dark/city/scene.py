"""Scene assembly: assets (meshes) -> GPU buffers, instances, light grid, glow volume, camera, sampling loop."""
import numpy as np, slangpy as spy, time, os
from gpu import Gpu,Accel,BU
import mats as MT
from mesh import Mesh
F=np.float32
IDT=np.dtype([('mesh','<u4'),('seed','<u4'),('flags','<u4'),('lit','<f4'),('tint','<f4',3),('e','<f4')]); LDT=np.dtype([('p','<f4',3),('r','<f4'),('c','<f4',3),('rng','<f4'),('d','<f4',3),('co','<f4')]); ADT=np.dtype([('n','<u4'),('uv','<f4',2)])
def octpack(n):
    z=np.abs(n).sum(1)<1e-6; m=n/np.maximum(np.abs(n).sum(1,keepdims=True),1e-9); s=np.where(m[:,:2]>=0,1.,-1.); xy=np.where(m[:,2:]>=0,m[:,:2],(1-np.abs(m[:,1::-1]))*s); q=np.clip(np.round((xy*.5+.5)*65535),0,65534).astype(np.uint32); r=q[:,0]|(q[:,1]<<16); r[z]=0xffffffff; return r
class Scene:
    def __init__(s): s.assets={}; s.order=[]; s.blk=[]; s.ni=0; s.dyn=[]; s.extra=[]; s.boats=np.zeros((0,8),F); s.tex={}
    def asset(s,name,mesh,glow=None):
        """register a Mesh. Glass triangles are split off so shadow rays pass through them."""
        v,n,uv,t,m=mesh.arrays(); types=np.array([MT.REG[x]['type'] for x in mesh.mats]); g=types[m]==MT.T['glass'] if len(m) else np.zeros(0,bool)
        s.assets[name]=dict(v=v,n=n,uv=uv,t=t,m=m,mats=mesh.mats,glass=g,lights=mesh.lights,idx=len(s.order)); s.order.append(name)
        if glow is None:
            a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)*.5; c=np.zeros(3)
            for i,x in enumerate(mesh.mats):
                r=MT.REG[x]; A=a[m==i].sum()
                if r['type'] in (1,11): c+=A*r['p'][2]*r['p'][3]*r['p'][6]*.30*r['p'][13]*np.array((1,.72,.45))
                elif r['type'] in (4,): c+=A*r['emit']*.35*np.array((.6,.35,.9))
                elif r['type'] in (5,9) and not r['flags']&1: c+=A*r['emit']*r['ecol']*(.25 if r['type']==5 else 1)
            for L in mesh.lights: c+=np.asarray(L['c'])*2.2
            glow=c
        s.assets[name]['glow']=np.asarray(glow,float); s.assets[name]['h']=float(v[:,2].max()) if len(v) else 0.
        return name
    def add(s,name,xf,seed=0,tint=(1,1,1),lit=1.,e=1.,flags=0):
        return s.add_many(name,np.asarray(xf,F)[None,:3,:4],seed,tint,lit,e,flags)
    def add_many(s,names,X,seed=0,tint=(1,1,1),lit=1.,e=1.,flags=0):
        """names: one name or a list of n names; X (n,3,4); other arguments scalar or per instance. Returns index of the first."""
        X=np.asarray(X,F)[:,:3,:4]; n=len(X); k=s.ni
        if n==0: return k
        ix=np.full(n,s.assets[names]['idx'],np.int32) if isinstance(names,str) else np.array([s.assets[q]['idx'] for q in names],np.int32); r=np.zeros(n,IDT); r['mesh']=ix; r['seed']=seed; r['tint']=tint; r['lit']=lit; r['e']=e; r['flags']=flags; s.blk.append((X,r)); s.ni+=n; return k
    def add_dyn(s,names,fn,seeds=None,tints=None,lit=1.,e=1.,flags=0):
        """moving group: fn(t)-> (N,3,4) transforms for the N names"""
        n=len(names); k=s.add_many(list(names),np.repeat(np.eye(4)[None],n,0),0 if seeds is None else np.array(seeds,np.int64)&0x7fffffff,(1,1,1) if tints is None else np.array(tints),lit,e,flags); s.dyn.append((k,n,fn))
    def build(s,gpu,t=0.,glow_res=(128,128,24),verbose=True):
        s.g=gpu; t0=time.time(); V=[];A=[];T=[];M=[];ML=[];nv=nt=0; s.part={}; names=[]; ids={}
        s.X=np.concatenate([b[0] for b in s.blk]).copy(); I_=np.concatenate([b[1] for b in s.blk]); s.ai=I_['mesh'].astype(np.int64); s.nm=s.ai; used={s.order[q] for q in np.unique(s.ai)}
        for nme in s.order:
            if nme not in used: continue
            a=s.assets[nme]; mp=np.array([ids.setdefault(x,len(ids)) for x in a['mats']],np.uint32) if a['mats'] else np.zeros(0,np.uint32); parts=[]
            at=np.zeros(len(a['v']),ADT); at['n']=octpack(a['n'].astype(F)); at['uv']=a['uv']; V.append(a['v'].astype(F)); A.append(at)
            for gl in (False,True):
                k=a['glass']==gl
                if k.any(): tt=a['t'][k]; T.append(tt); M.append(mp[a['m'][k]]); ML.append((nv,len(a['v']),nt,len(tt))); parts.append((len(ML)-1,2 if gl else 1)); nt+=len(tt)
            nv+=len(a['v']); s.part[nme]=parts
        V=np.concatenate(V);A=np.concatenate(A);T=np.concatenate(T);M=np.concatenate(M); s.accel=Accel(gpu,V,T,ML)
        s.attrs=gpu.buf(A,'attrs'); s.tmat=gpu.buf(M.astype(np.uint32),'tmat'); s.moff=gpu.buf(np.array([(m[0],m[2]) for m in ML],np.uint32),'moff'); s.matnames=list(ids); s.mats=gpu.buf(MT.table(s.matnames),'mats')
        # expand instances to parts (glass panes are separate instances)
        P=np.full((len(s.order),2),-1,np.int64); Kk=np.ones((len(s.order),2),np.uint32)
        for n in used:
            for q,(p,k) in enumerate(s.part[n]): P[s.assets[n]['idx'],q]=p; Kk[s.assets[n]['idx'],q]=k
        a=P[s.ai]; s0=np.nonzero(a[:,0]>=0)[0]; s1=np.nonzero(a[:,1]>=0)[0]; s.src=np.r_[s0,s1]; s.mi=np.r_[a[s0,0],a[s1,1]].astype(np.uint32); s.mk=np.r_[Kk[s.ai[s0],0],Kk[s.ai[s1],1]].astype(np.uint32); r=I_[s.src].copy(); r['mesh']=s.mi; s.ibuf=gpu.buf(r,'insts'); s.lit=I_['lit'].astype(float)
        # lights: static part once
        s.isdyn=np.zeros(s.ni,bool)
        for k,n,f in s.dyn: s.isdyn[k:k+n]=True
        s.la={s.assets[n]['idx']:np.array([np.r_[L['p'],L['r'],L['c'],L['rng'],L['d'],-2 if L['cone'] is None else np.cos(np.radians(L['cone']))] for L in s.assets[n]['lights']],F).reshape(-1,12) for n in used}
        s.e=I_['e'].astype(F); s.lstat=s._lights(np.nonzero(~s.isdyn)[0]); s._glow(glow_res); s.set_time(t)
        for a in s.assets.values(): a['v']=a['n']=a['uv']=a['t']=a['m']=a['glass']=None   # now on the graphics side, free the copies
        if verbose: print(f'scene: {len(ML)} meshes, {len(T)/1e6:.2f}M tris, {s.ni} instances, {len(s.lstat)} static lights, {len(ids)} materials, {time.time()-t0:.1f}s',flush=True)
        return s
    def _lights(s,ix):
        out=[s_ for s_ in s.extra] if len(ix) and not s.isdyn[ix[0]] else []; nm=s.nm[ix]
        for n in np.unique(nm):
            la=s.la[int(n)]
            if not len(la): continue
            k=ix[nm==n]; X=s.X[k]; R=X[:,:,:3]; p=np.einsum('nij,lj->nli',R,la[:,:3])+X[:,None,:,3]; d=np.einsum('nij,lj->nli',R,la[:,8:11]); d/=np.maximum(np.linalg.norm(d,axis=2,keepdims=True),1e-9); q=np.broadcast_to(la,(len(k),)+la.shape).copy(); q[:,:,:3]=p; q[:,:,8:11]=d; q[:,:,4:7]*=s.e[k][:,None,None]; out.append(q.reshape(-1,12))
        return np.concatenate(out).astype(F) if out else np.zeros((0,12),F)
    def _glow(s,res):
        P=s.X[~s.isdyn][:,:,3]; GG=np.array([s.assets[n]['glow'] for n in s.order]); HH=np.array([s.assets[n]['h'] for n in s.order]); ia=s.ai[~s.isdyn]; G=GG[ia]*(s.e*s.lit)[~s.isdyn][:,None]; H=HH[ia]*s.X[~s.isdyn][:,2,2]
        if len(P)==0: P=np.zeros((1,3));G=np.zeros((1,3));H=np.ones(1)
        s.gmin=np.array([-4200.,-3200.]); s.gext=8400.; s.gz=900.; nx,ny,nz=res; vol=np.zeros((nz,ny,nx,3)); ix=((P[:,0]-s.gmin[0])/s.gext*nx).astype(int); iy=((P[:,1]-s.gmin[1])/s.gext*ny).astype(int); ok=(ix>=0)&(iy>=0)&(ix<nx)&(iy<ny)
        ze=(np.arange(nz)/nz)**2*s.gz; ze1=((np.arange(nz)+1)/nz)**2*s.gz; cell=(s.gext/nx)*(s.gext/ny)
        for k in range(nz):
            fr=np.clip(np.minimum(H,ze1[k])-ze[k],0,None)/np.maximum(H,1.); base=(np.exp(-ze[k]/45.)-np.exp(-ze1[k]/45.))*.55; w=(fr*.45+base)/((ze1[k]-ze[k])*cell); np.add.at(vol[k],(iy[ok],ix[ok]),G[ok]*w[ok][:,None])
        from scipy.ndimage import gaussian_filter
        a=gaussian_filter(vol,(1.0,1.6,1.6,0)); b=gaussian_filter(vol,(2.5,5,5,0)); vol=(a*.55+b*.45)*60.
        U=spy.TextureUsage; s.gtex=s.g.dev.create_texture(type=spy.TextureType.texture_3d,format=spy.Format.rgba32_float,width=nx,height=ny,depth=nz,usage=U.shader_resource|U.copy_destination); s.gtex.copy_from_numpy(np.concatenate([vol,np.ones(vol.shape[:3]+(1,))],-1).astype(F))
    def set_time(s,t,lights=True):
        for k,n,f in s.dyn: s.X[k:k+n]=f(t)
        s.tlas=s.accel.build_tlas(s.X[s.src],s.mi,s.mk)
        if lights or not hasattr(s,'lbuf'):
            d=np.nonzero(s.isdyn)[0]; Ld=s._lights(d) if len(d) else np.zeros((0,12),F)
            if not hasattr(s,'gst'): s.lgc=32.; s.lg=(np.array([-1500.,-2200.]),150,162); s.gst=s._cells(s.lstat,0)
            nc=s.lg[1]*s.lg[2]; Ls=s.lstat if len(s.lstat) else np.array([[0,0,-99,.1,0,0,0,.01,0,0,1,-2]],F)
            if not hasattr(s,'lsf'): c1,i1=s.gst; o=np.argsort(c1,kind='stable'); s.lgs=s.g.buf(np.r_[0,np.cumsum(np.bincount(c1,minlength=nc))].astype(np.uint32)); s.lgi=s.g.buf(np.r_[i1[o],0].astype(np.uint32)); s.lsf=np.ascontiguousarray(Ls,F)
            c2,i2=s._cells(Ld,len(Ls)); o=np.argsort(c2,kind='stable'); s.lgs2=s.g.buf(np.r_[0,np.cumsum(np.bincount(c2,minlength=nc))].astype(np.uint32)); s.lgi2=s.g.buf(np.r_[i2[o],0].astype(np.uint32)); L=np.concatenate([s.lsf,Ld.astype(F)]); s.nl=len(L); s.lbuf=s.g.buf(L.view(LDT).ravel())
    def _cells(s,L,base):
        lo,W,Hh=s.lg; c=s.lgc
        if not len(L): return np.zeros(0,np.int64),np.zeros(0,np.int64)
        R=np.minimum(L[:,7],160.); a=np.floor((L[:,:2]-R[:,None]-lo)/c).astype(int); b=np.floor((L[:,:2]+R[:,None]-lo)/c).astype(int); a=np.clip(a,0,[W,Hh]); b=np.clip(b,-1,[W-1,Hh-1]); cx=np.maximum(b[:,0]-a[:,0]+1,0); cy=np.maximum(b[:,1]-a[:,1]+1,0); n=cx*cy; id_=np.repeat(np.arange(len(L)),n); st=np.repeat(np.cumsum(n)-n,n); k=np.arange(n.sum())-st; ccx=np.maximum(cx[id_],1); gx=a[id_,0]+k%ccx; gy=a[id_,1]+k//ccx; cc=np.c_[lo[0]+(gx+.5)*c,lo[1]+(gy+.5)*c]; dd=np.maximum(np.abs(cc-L[id_,:2])-c/2,0); keep=(dd**2).sum(1)<R[id_]**2; return (gx+gy*W)[keep],id_[keep]+base
class View:
    """camera + environment for one shot; all fields are plain numbers so a shot is reproducible from code"""
    def __init__(s,pos,look,fov=45.,roll=0.,**k):
        s.pos=np.array(pos,float); s.look=np.array(look,float); s.fov=fov; s.roll=roll; s.aperture=0.; s.focus=100.; s.time=0.; s.sun=(0,-.5,.2); s.sunE=(0,0,0); s.sunR=.27; s.wet=0.; s.skyRot=0.; s.skyScale=1.; s.fog=0.; s.fogH=120.; s.fogCol=(.0,.0,.0); s.glow=1.; s.bank=0.; s.bankP=(120.,60.,.0045,.46); s.wind=(3.,1.); s.rain=0.; s.lit=1.; s.maxB=5; s.clamp=6.; s.wave=1.; s.fogSun=1.; s.skyFog=1.; s.moon=0.; s.ambK=0.; s.adapt=0.; s.expo=1.; s.minS=12; s.volL=3.; s.dpos=(0,0,0); s.dlook=(0,0,0); s.shut=0.; s.__dict__.update(k)
class Renderer:
    def __init__(s,gpu,w,h):
        s.g=gpu; s.w,s.h=w,h; n=w*h; s.acc=gpu.empty(n,16,'acc'); s.aa=gpu.empty(n,16,'accA'); s.an=gpu.empty(n,16,'accN'); s.k=gpu.kernel('pt','main'); s.kc=gpu.kernel('pt','clear'); A=spy.TextureAddressingMode; s.smp=gpu.dev.create_sampler(address_u=A.wrap,address_v=A.wrap); s.smpC=gpu.dev.create_sampler(address_u=A.clamp_to_edge,address_v=A.clamp_to_edge,address_w=A.clamp_to_edge)
        z=np.zeros((64,64,4),F); z[...,3]=1; s.flat=gpu.tex(z); s.skyt=s.flat; s.w0=s.w1=s.flat; s.dn=None; s.frame=0
    def set_sky(s,img): im=np.ones(img.shape[:2]+(4,),F); im[...,:3]=img[...,:3]; s.skyt=s.g.tex(im,mips=True)
    def frame_vars(s,sc,v,fr,spp):
        z=v.look-v.pos; z=z/np.linalg.norm(z); x=np.cross(z,(0,0,1.)); x/=np.linalg.norm(x); y=np.cross(x,z); c,sn=np.cos(np.radians(v.roll)),np.sin(np.radians(v.roll)); X=x*c+y*sn; Y=np.cross(X,z); z2=np.asarray(v.look)+np.asarray(v.dlook)-v.pos-np.asarray(v.dpos); z2/=np.linalg.norm(z2); f3=lambda a:spy.float3(*[float(q) for q in a]); sd=np.array(v.sun,float); sd/=np.linalg.norm(sd); lo,W,H=sc.lg
        return dict(res=spy.uint2(s.w,s.h),frame=fr,spp=spp,camP=f3(v.pos),fov=float(np.tan(np.radians(v.fov/2))),camX=f3(X),aperture=float(v.aperture),camY=f3(Y),focus=float(v.focus),camZ=f3(z),time=float(v.time),sunDir=f3(sd),sunCos=float(np.cos(np.radians(v.sunR))),sunE=f3(v.sunE),wet=float(v.wet),skyRot=float(v.skyRot),skyScale=float(v.skyScale),fogSigma=float(v.fog),fogH=float(v.fogH),fogCol=f3(v.fogCol),glowScale=float(v.glow),glowMin=f3((*sc.gmin,0)),glowInvXY=1/sc.gext,glowDim=f3((1,1,sc.gz)),bank=float(v.bank),bankP=spy.float4(*[float(q) for q in v.bankP]),bankWind=spy.float2(*[float(q) for q in v.wind]),rain=float(v.rain),litMul=float(v.lit),lgMin=spy.float2(float(lo[0]),float(lo[1])),lgCell=float(sc.lgc),lgW=W,lgH=H,nBoats=len(sc.boats),maxB=int(v.maxB),clampI=float(v.clamp),dCamP=f3(v.dpos),shut=float(v.shut),dCamZ=f3(z2-z),waveAmp=float(v.wave),fogSun=float(v.fogSun),skyFog=float(v.skyFog),rippleR=0.,moon=float(v.moon),ambK=float(v.ambK),adapt=float(v.adapt),expo=float(v.expo),minS=int(v.minS),volL=float(v.volL))
    def render(s,sc,v,spp=32,slices=1,shutter=0.,denoise=True,seed=None,water=None):
        """slices>1: rebuild moving objects at several times inside the shutter (motion blur)"""
        d=s.g.dev; fr=s.frame if seed is None else seed; s.frame=fr+1; b=s.g.buf(np.r_[sc.boats.reshape(-1,4),np.zeros((1,4))].astype(F)); t0=v.time
        fv=s.frame_vars(sc,v,fr,0); s.kc.dispatch(thread_count=[s.w*s.h,1,1],vars=dict(F=fv,acc=s.acc,accA=s.aa,accN=s.an)); per=max(1,spp//slices); i=0
        for sl in range(slices):
            if slices>1: v.time=t0+((sl+.5)/slices-.5)*shutter; sc.set_time(v.time,lights=sl==0)
            base=dict(tlas=sc.tlas,verts=sc.accel.vb,tris=sc.accel.ib,attrs=sc.attrs,triMat=sc.tmat,meshOff=sc.moff,insts=sc.ibuf,mats=sc.mats,lights=sc.lbuf,lgStart=sc.lgs,lgIdx=sc.lgi,lgStart2=sc.lgs2,lgIdx2=sc.lgi2,boats=b,sky=s.skyt,wave0=s.w0,wave1=s.w1,glow=sc.gtex,smp=s.smp,smpC=s.smpC,acc=s.acc,accA=s.aa,accN=s.an)
            fv=s.frame_vars(sc,v,fr,0); fv['shut']=float(v.shut if slices<=1 else v.shut)
            for _ in range(per): fv['spp']=i; s.k.dispatch(thread_count=[s.w,s.h,1],vars=dict(base,F=fv)); i+=1; (i%4==0) and d.wait()
        v.time=t0
        if denoise=='half':
            n=s.w*s.h
            if not hasattr(s,'kr'): s.kr=s.g.kernel('post','resolve'); s.hb=[s.g.empty(n,8,'half%d'%q) for q in range(3)]; from oidn import OidnClean; s.dh=OidnClean(s.w,s.h)
            s.kr.dispatch(thread_count=[n,1,1],vars=dict(acc=s.acc,accA=s.aa,accN=s.an,oC=s.hb[0],oA=s.hb[1],oN=s.hb[2],npx=n,inv=1./i)); d.wait(); s.ttr=time.time(); H=[b.to_numpy() for b in s.hb]; s.trb=time.time(); s.mspp=float(H[1].view(np.float16).reshape(-1,4)[::97,3].astype(F).mean()); o=s.dh(*H); s.tdn=time.time(); return o
        d.wait(); g=lambda b:b.to_numpy().view(F).reshape(s.h,s.w,4)
        A=g(s.acc); c=A[...,:3]/np.maximum(A[...,3:],1); al=g(s.aa)[...,:3]/i; nr=g(s.an)[...,:3]/i; s.raw=c; s.alb=al; s.z=g(s.aa)[...,3]/i
        if denoise:
            if s.dn is None:
                from oidn import Oidn; s.dn=Oidn(s.w,s.h)
            c=s.dn(c,al,nr)
        return c
def simple_sky(top=(.01,.015,.04),mid=(.05,.05,.10),hor=(.35,.16,.10),w=512,h=128):
    v=((np.arange(h)+.5)/h)[:,None]**2; a=np.array(top)*np.clip(v*3,0,1)**.5+np.array(mid)*np.clip(1-v*3,0,1)**1.5+np.array(hor)*np.exp(-v*14); return np.broadcast_to(a[:,None,:],(h,w,3)).astype(F).copy()
