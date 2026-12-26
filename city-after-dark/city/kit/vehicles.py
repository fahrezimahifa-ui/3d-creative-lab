"""Vehicles. Bodies are implicit surfaces (C2 smooth unions of lofted panels) that a feature aligned box grid is projected onto; normals are the analytic gradient, so highlights flow.
Panel gaps, windows, lamps, grilles and wheel arches are exact cuts into that surface (never textures). Car faces +y, origin on the ground at the centre, right side = +x.
Film use: body = sedan(wheels=False); wheel mesh = wheel(R) spinning about x, hub positions from hubs('sedan')."""
from mesh import *; import mats as MT
from functools import lru_cache
from scipy.interpolate import CubicSpline
# ---------------------------------------------------------------- materials
MT.mat('car_paint',type='paint',col=(1,1,1),rough=.06,f0=.05)
MT.mat('car_glass',type='glass',col=(.42,.46,.47),f0=.055,vary=.004,p=(1,)); MT.mat('car_glass_dark',type='glass',col=(.16,.18,.19),f0=.06,vary=.004,p=(1,)); MT.mat('car_glass_ws',type='glass',col=(.80,.85,.84),f0=.05,vary=.004,p=(1,))
MT.mat('car_lens',type='glass',col=(.93,.95,.96),f0=.05); MT.mat('car_lens_red',type='glass',col=(.80,.045,.03),f0=.06); MT.mat('car_lens_amber',type='glass',col=(.95,.42,.05),f0=.05)
MT.mat('car_rubber',col=(.016,.016,.017),rough=.78); MT.mat('car_seal',col=(.012,.012,.013),rough=.45); MT.mat('car_gap',col=(.004,.004,.004),rough=.9,wet=False); MT.mat('car_trim',col=(.022,.022,.024),rough=.55); MT.mat('car_gloss',col=(.008,.008,.009),rough=.09); MT.mat('car_under',col=(.012,.012,.012),rough=.9,wet=False)
MT.mat('car_chrome',col=(.62,.63,.65),rough=.10,metal=1.); MT.mat('car_satin',col=(.30,.31,.33),rough=.30,metal=1.); MT.mat('car_rim',col=(.40,.41,.43),rough=.24,metal=.95,vary=.1); MT.mat('car_rim_dark',col=(.045,.046,.05),rough=.26,metal=.7); MT.mat('car_disc',col=(.42,.40,.38),rough=.34,metal=.9); MT.mat('car_caliper',col=(.16,.16,.17),rough=.5,metal=.5)
MT.mat('car_inner',col=(.035,.034,.036),rough=.8,wet=False); MT.mat('car_seat',col=(.045,.040,.038),rough=.65,wet=False); MT.mat('car_seat_light',col=(.16,.13,.10),rough=.6,wet=False); MT.mat('car_plate',col=(.66,.66,.62),rough=.42); MT.mat('car_plate_y',col=(.62,.44,.07),rough=.42)
MT.mat('car_skin',col=(.36,.21,.145),rough=.55,wet=False); MT.mat('car_hair',col=(.014,.011,.010),rough=.6,wet=False); MT.mat('car_cloth',col=(.05,.055,.07),rough=.9,wet=False); MT.mat('car_cloth2',col=(.17,.15,.13),rough=.9,wet=False); MT.mat('car_cloth3',col=(.16,.045,.04),rough=.9,wet=False); MT.mat('car_cape',col=(.035,.06,.085),rough=.28); MT.mat('car_cape_y',col=(.50,.30,.035),rough=.30)
MT.mat('car_tailbg',col=(.10,.006,.005),rough=.22,metal=.5,wet=False); MT.mat('car_headbg',col=(.25,.26,.28),rough=.18,metal=.9,wet=False); MT.mat('car_reflector',col=(.35,.012,.01),rough=.12)
E=lambda n,c,e,**k: MT.mat(n,type='emit',ecol=c,emit=e,wet=False,**k)
E('car_tail',(1.,.030,.018),16.,nee=True); E('car_tail_dim',(1.,.028,.016),2.6,nee=True); E('car_brake',(1.,.040,.022),46.,nee=True); MT.mat('car_tail_off',col=(.22,.012,.01),rough=.2,wet=False)
E('car_head',(1.,.90,.76),160.,nee=True,p=(3,.05)); E('car_drl',(.92,.96,1.05),20.,nee=True,p=(3,.35)); MT.mat('car_head_off',col=(.55,.56,.58),rough=.05,metal=.6,wet=False)
E('car_ind',(1.,.36,.03),26.); MT.mat('car_ind_off',col=(.45,.20,.03),rough=.2,wet=False)
E('car_dash',(.35,.62,1.),.55); E('car_dash_w',(1.,.75,.45),.45); E('car_taxi_w',(1.,.80,.46),5.); E('car_taxi_g',(.10,1.,.42),7.); E('car_plate_l',(1.,.88,.70),5.); E('car_marker',(1.,.42,.06),9.); E('car_buslight',(1.,.90,.74),5.5); E('car_busled',(1.,.48,.10),4.)
MT.mat('car_buspole',col=(.70,.42,.05),rough=.3); MT.mat('car_busint',col=(.40,.40,.38),rough=.6,wet=False); MT.mat('car_busfloor',col=(.10,.105,.12),rough=.6,wet=False); MT.mat('car_busseat',col=(.035,.07,.16),rough=.7,wet=False); MT.mat('car_box',col=(.52,.53,.53),rough=.45,vary=.35); MT.mat('car_lodglass',col=(.010,.011,.013),rough=.05,f0=.06)
TINTS=[(.008,.008,.009),(.006,.007,.012),(.045,.047,.052),(.085,.088,.095),(.70,.70,.68),(.62,.63,.64),(.34,.35,.37),(.24,.25,.27),(.012,.022,.060),(.080,.006,.008)]
# ---------------------------------------------------------------- maths
def smax(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*h*k/6
def smin(a,b,k): return -smax(-a,-b,k)
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*t*(t*(t*6-15)+10)
def spl(*p):
    p=np.array(sorted(p),float); c=CubicSpline(p[:,0],p[:,1],bc_type='natural'); a,b=p[0,0],p[-1,0]; ca,cb=c(a),c(b); da,db=c(a,1),c(b,1)
    return lambda x: c(np.clip(x,a,b))+np.minimum(x-a,0)*da+np.maximum(x-b,0)*db
def rpoly(pts,r=.02,k=4):
    P=np.array(pts,float); n=len(P); r=np.broadcast_to(r,(n,)); o=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u=a-b; w=c-b; lu,lw=np.linalg.norm(u),np.linalg.norm(w); q=min(r[i],lu*.48,lw*.48)
        if q<1e-4: o.append(b); continue
        A=b+u/lu*q; C=b+w/lw*q
        for t in np.linspace(0,1,k+1): o.append((1-t)**2*A+2*t*(1-t)*b+t*t*C)
    return np.array(o)
def sdpoly(P,u,v):
    """signed distance to polygon, negative inside"""
    d=np.full(u.shape,1e9); s=np.ones(u.shape); n=len(P)
    for i in range(n):
        a=P[i]; b=P[i-1]; ex,ey=b-a; wx,wy=u-a[0],v-a[1]; t=np.clip((wx*ex+wy*ey)/max(ex*ex+ey*ey,1e-12),0,1); bx,by=wx-ex*t,wy-ey*t; d=np.minimum(d,bx*bx+by*by)
        c1=v>=a[1]; c2=v<b[1]; c3=ex*wy>ey*wx; f=(c1&c2&c3)|(~c1&~c2&~c3); s=np.where(f,-s,s)
    return s*np.sqrt(d)
def P2(pts,r=.02,k=4):
    Q=rpoly(pts,r,k); lo,hi=Q.min(0),Q.max(0)
    def d(u,v):
        u,v=np.broadcast_arrays(u,v); b=np.maximum(np.maximum(lo[0]-u,u-hi[0]),np.maximum(lo[1]-v,v-hi[1])); o=np.maximum(b,.0)+.0; k=b<.12
        if k.any(): o=o.copy(); o[k]=sdpoly(Q,u[k],v[k])
        return o
    return d
# ---------------------------------------------------------------- cut-able surface
class Shell:
    def __init__(s,f): s.f=f; s.v=np.zeros((0,3)); s.t=np.zeros((0,3),int); s.r=np.zeros(0,int); s.N=None
    def grad(s,p,f=None,e=8e-4):
        f=f or s.f; g=np.empty_like(p)
        for k in range(3): d=np.zeros(3); d[k]=e; g[:,k]=(f(p+d)-f(p-d))/(2*e)
        return g
    def proj(s,p,n=2,f=None,cap=.08):
        f=f or s.f; p=p.copy()
        for _ in range(n):
            g=s.grad(p,f); d=f(p)/np.maximum((g*g).sum(1),.05); st=g*d[:,None]; l=np.linalg.norm(st,axis=1); p-=st*np.minimum(1,cap/np.maximum(l,1e-9))[:,None]
        return p
    def normals(s,p): g=s.grad(p); return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
    def add(s,v,t): s.t=np.r_[s.t,t+len(s.v)]; s.v=np.r_[s.v,v]; s.r=np.r_[s.r,np.zeros(len(t),int)]
    def weld(s,tol=1e-5):
        q=np.round(s.v/tol).astype(np.int64); _,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); s.v=s.v[i]; s.t=inv.ravel()[s.t]; s.clean()
    def clean(s):
        a=s.v[s.t]; ar=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); k=(ar>1e-9)&(s.t[:,0]!=s.t[:,1])&(s.t[:,1]!=s.t[:,2])&(s.t[:,0]!=s.t[:,2]); s.t=s.t[k]; s.r=s.r[k]
    def cen(s): return s.v[s.t].mean(1)
    def refine(s,d,width,h,n=1):
        """split edges longer than h where |d|<width (conforming)"""
        for _ in range(n):
            q=np.abs(d(s.v)); e=np.sort(np.r_[s.t[:,[0,1]],s.t[:,[1,2]],s.t[:,[2,0]]],1); key=e[:,0]*len(s.v)+e[:,1]; u,ix,inv=np.unique(key,return_index=True,return_inverse=True); E_=e[ix]; L=np.linalg.norm(s.v[E_[:,0]]-s.v[E_[:,1]],axis=1); mk=(np.minimum(q[E_[:,0]],q[E_[:,1]])<np.maximum(width,L*.75))&(L>h)
            if not mk.any(): return
            nw=np.full(len(u),-1); nw[mk]=len(s.v)+np.arange(mk.sum()); s.v=np.r_[s.v,s.proj(s.v[E_[mk]].mean(1),1)]; m=nw[inv.reshape(3,-1).T]; T=s.t; c=(m[:,0]>=0)*1+(m[:,1]>=0)*2+(m[:,2]>=0)*4; ot=[T[c==0]]; orr=[s.r[c==0]]
            for code in range(1,8):
                k=c==code
                if not k.any(): continue
                t=T[k]; mm=m[k]; r=s.r[k]; rot={1:0,2:1,4:2,3:0,6:1,5:2,7:0}[code]; t=np.roll(t,-rot,1); mm=np.roll(mm,-rot,1); a,b,g=t.T; p,q_,w=mm.T
                if code in(1,2,4): L_=[(a,p,g),(p,b,g)]
                elif code==7: L_=[(a,p,w),(p,b,q_),(w,q_,g),(p,q_,w)]
                else: L_=[(p,b,q_),(a,p,q_),(a,q_,g)]
                for x in L_: ot.append(np.stack(x,1)); orr.append(r)
            s.t=np.concatenate(ot); s.r=np.concatenate(orr)
    def cut(s,d,mask=None):
        """insert the curve d(p)=0 as mesh edges"""
        T=s.t; mk_=None
        if mask is None: dv=d(s.v)
        else:
            mk_=mask(s.cen())
            if not mk_.any(): return s
            u_=np.unique(T[mk_]); dv=np.ones(len(s.v)); dv[u_]=d(s.v[u_])
        dv=np.where(np.abs(dv)<1.5e-4,0,dv); sg=dv>0; c=sg[T].sum(1); mix=(c==1)|(c==2)
        if mask is not None: mix&=mk_
        z=dv[T]; mix&=(z.max(1)>0)&(z.min(1)<0)
        if not mix.any(): return s
        t=T[mix]; r=s.r[mix]; g=sg[t]; one=np.where(g.sum(1)==1,g.argmax(1),(~g).argmax(1)); idx=(one[:,None]+np.arange(3))%3; t=np.take_along_axis(t,idx,1); a,b,cc=t.T
        e=np.r_[np.c_[a,b],np.c_[a,cc]]; es=np.sort(e,1); key=es[:,0]*len(s.v)+es[:,1]; u,ix,inv=np.unique(key,return_index=True,return_inverse=True); E_=es[ix]; A,B=s.v[E_[:,0]],s.v[E_[:,1]]; da,db=dv[E_[:,0]],dv[E_[:,1]]; lo=np.zeros(len(E_)); hi=np.ones(len(E_)); fa,fb=da.copy(),db.copy()
        x=np.clip(fa/np.where(fa-fb==0,1,fa-fb),0,1)
        for _ in range(4):
            fx=d(A+(B-A)*x[:,None]); same=(fx>0)==(fa>0); lo=np.where(same,x,lo); fa=np.where(same,fx,fa); hi=np.where(same,hi,x); fb=np.where(same,fb,fx); x=np.where(np.abs(fa-fb)>1e-12,lo+(hi-lo)*fa/np.where(fa-fb==0,1,fa-fb),x)
        n0=len(s.v); s.v=np.r_[s.v,s.proj(A+(B-A)*x[:,None],1)]; m=len(a); p=n0+inv.ravel()[:m]; q=n0+inv.ravel()[m:]
        s.t=np.r_[T[~mix],np.c_[a,p,q],np.c_[p,b,cc],np.c_[p,cc,q]]; s.r=np.r_[s.r[~mix],r,r,r]; s.clean(); return s
    def mark(s,d,code,only=None):
        """triangles with d(centroid)<0 get region code; only = list of codes that may be overwritten"""
        c=s.cen(); k=d(c)<0
        if only is not None: k&=np.isin(s.r,only)
        s.r[k]=code; return s
    def region(s,d,code,h=.02,only=None,width=.02,mask=None):
        s.refine(d,width,h,2); s.cut(d,mask); return s.mark(d,code,only)
    def gap(s,d,w=.0026,code=1,h=.042,mask=None,only=None):
        s.refine(d,.004,h,1); s.cut(lambda p:d(p)-w,mask); s.cut(lambda p:d(p)+w,mask); q=(lambda p:np.where(mask(p),np.abs(d(p))-w,1.)) if mask else (lambda p:np.abs(d(p))-w); return s.mark(q,code,only)
    def drop(s,k): s.t=s.t[~k]; s.r=s.r[~k]
    def sub(s,codes):
        if s.N is None or len(s.N)!=len(s.v): s.N=s.normals(s.v)
        t=s.t[np.isin(s.r,codes)]; u,inv=np.unique(t,return_inverse=True); return s.v[u],inv.reshape(-1,3),s.N[u]
    def snap(s,codes):
        o=Shell(s.f); k=np.isin(s.r,codes); u,inv=np.unique(s.t[k],return_inverse=True); o.v=s.v[u]; o.t=inv.reshape(-1,3); o.r=np.zeros(len(o.t),int); return o
    def emit(s,M,codes,mat,off=0.,skirt=None,uvs=1.,dirv=None,noface=False,edge=None):
        """write region to Mesh M, pushed in by off metres, skirt = material of the wall that joins it to the surface"""
        codes=[codes] if isinstance(codes,int) else codes; v,t,n=s.sub(codes)
        if not len(t): return
        w=v-(n if dirv is None else -np.asarray(dirv))*off;
        if not noface:
            nn=n
            c=np.cross(w[t[:,1]]-w[t[:,0]],w[t[:,2]]-w[t[:,0]]); fl=(c*n[t].sum(1)).sum(1)<0; tt=np.where(fl[:,None],t[:,::-1],t); uv=np.where(np.abs(n[:,:1])>.6,v[:,1:],np.c_[v[:,0],v[:,2]+v[:,1]*.4])*uvs; M.add(w,tt,mat,uv,nn)
        if skirt:
            e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; es=np.sort(e,1); k=es[:,0]*len(v)+es[:,1]; u,ix,cn=np.unique(k,return_index=True,return_counts=True); b=e[ix[cn==1]]; b=b[~((np.abs(v[b[:,0],0])<1e-4)&(np.abs(v[b[:,1],0])<1e-4))]
            if len(b): m=len(b); q=np.arange(m)*4; M.add(np.stack([v[b[:,0]],v[b[:,1]],w[b[:,1]],w[b[:,0]]],1).reshape(-1,3),np.r_[np.c_[q,q+1,q+2],np.c_[q,q+2,q+3]],skirt)
    def ray(s,o,d,L=3.):
        """first surface point from o along d (from outside)"""
        o=np.atleast_2d(np.asarray(o,float)); d=np.asarray(d,float); T=np.linspace(0,L,400); out=[]
        for q in o:
            f=s.f(q+T[:,None]*d); k=np.argmax(f<0); a,b=T[max(k-1,0)],T[k]
            for _ in range(18): m=(a+b)/2; (a,b)=(a,m) if s.f((q+m*d)[None])[0]<0 else (m,b)
            out.append(q+b*d)
        return np.array(out)
def decimate(S,tol=.0007,maxl=.13,cosn=.975,ltol=.0006,passes=26,seed=0):
    """half edge collapses that keep every region border: error is measured against the analytic normals, so shading stays exact"""
    rng=np.random.default_rng(seed); V=S.v; N=S.normals(V); T=S.t; Rg=S.r; nv=len(V); tabu=np.zeros(0,np.int64)
    for ps in range(passes):
        m=len(T); e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; tr=np.tile(np.arange(m),3); es=np.sort(e,1); key=es[:,0]*nv+es[:,1]; o=np.argsort(key,kind='stable'); ks=key[o]; st=np.r_[True,ks[1:]!=ks[:-1]]; ix=np.nonzero(st)[0]; cnt=np.diff(np.r_[ix,len(ks)]); uk=ks[ix]; A,B=uk//nv,uk%nv; r0=Rg[tr[o[ix]]]; r1=Rg[tr[o[np.minimum(ix+1,len(o)-1)]]]; fe=(cnt!=2)|(r0!=r1)
        fc=np.bincount(np.r_[A[fe],B[fe]],minlength=nv); a=np.r_[A,B]; b=np.r_[B,A]; f2=np.r_[fe,fe]
        # other feature neighbour
        fa,fb=np.r_[A[fe],B[fe]],np.r_[B[fe],A[fe]]; sm=np.zeros(nv,np.int64); np.add.at(sm,fa,fb)
        d=V[b]-V[a]; L=np.linalg.norm(d,axis=1); ok=(np.abs((N[a]*d).sum(1))<tol)&(np.abs((N[b]*d).sum(1))<tol*1.5)&(L<maxl)&((N[a]*N[b]).sum(1)>cosn); free=fc[a]==0; on=(fc[a]==2)&f2
        c=np.clip(sm[a]-b,0,nv-1); w=V[c]-V[b]; lw=np.maximum(np.linalg.norm(w,axis=1),1e-9); dv=np.linalg.norm(np.cross(V[a]-V[b],w),axis=1)/lw; ok&=free|(on&(dv<ltol)&(lw<maxl*1.2)&(((V[a]-V[b])*(V[c]-V[a])).sum(1)>0))
        hk=a*nv+b; ok&=~np.isin(hk,tabu); a,b,L=a[ok],b[ok],L[ok]
        if not len(a): break
        o=np.lexsort((L*(.7+.6*rng.random(len(L))),a)); a,b=a[o],b[o]; k=np.r_[True,a[1:]!=a[:-1]]; a,b=a[k],b[k]
        pr=np.full(nv,2.); pr[a]=rng.random(len(a)); mn=np.full(nv,2.); np.minimum.at(mn,A,pr[B]); np.minimum.at(mn,B,pr[A]); sel=pr[a]<mn[a]; a,b=a[sel],b[sel]; to=np.arange(nv); to[a]=b
        T2=to[T]; ch=(T2!=T).any(1); alive=(T2[:,0]!=T2[:,1])&(T2[:,1]!=T2[:,2])&(T2[:,0]!=T2[:,2]); q=ch&alive; P=V[T2[q]]; cr=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(cr,axis=1); P0=V[T[q]]; cr0=np.cross(P0[:,1]-P0[:,0],P0[:,2]-P0[:,0]); nn=N[T2[q]].sum(1); sg=np.sign((cr0*nn).sum(1)); el=np.max([((P[:,1]-P[:,0])**2).sum(1),((P[:,2]-P[:,1])**2).sum(1),((P[:,0]-P[:,2])**2).sum(1)],0)
        bad=((cr*nn).sum(1)*sg<.80*ar*np.linalg.norm(nn,axis=1))|(ar<.06*el)
        bt=T[q][bad].ravel(); isb=np.zeros(nv,bool); isb[bt]=True; rej=isb[a]; tabu=np.r_[tabu,a[rej]*nv+b[rej]]; to[a[rej]]=a[rej]; T2=to[T]; alive=(T2[:,0]!=T2[:,1])&(T2[:,1]!=T2[:,2])&(T2[:,0]!=T2[:,2]); n0=len(T); T=T2[alive]; Rg=Rg[alive]
        if ps>8 and n0-len(T)<n0*.004: break
    u,inv=np.unique(T,return_inverse=True); S.v=V[u]; S.N=N[u]; S.t=inv.reshape(-1,3); S.r=Rg; return S
def qgrid(H,W,flip=False):
    i=np.arange(H*W).reshape(H,W); a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); return np.r_[np.c_[a,b,c],np.c_[a,c,d]]
def halfbox(sh,xs,ys,zc,pos,faces='STFRB'):
    """faces of a half box (x>=0): xs 0..1, ys 0..1 (rear to front), zc 0..1. pos(a,b,c)->P"""
    def put(A,B,C): p=pos(A.ravel(),B.ravel(),C.ravel()); sh.add(p,qgrid(*A.shape))
    if 'S' in faces: B,C=np.meshgrid(ys,zc); put(np.ones_like(B),B,C)
    if 'T' in faces: A,B=np.meshgrid(xs,ys); put(A,B,np.ones_like(A))
    if 'B' in faces: A,B=np.meshgrid(xs,ys); put(A,B,np.zeros_like(A))
    if 'F' in faces: A,C=np.meshgrid(xs,zc); put(A,np.ones_like(A),C)
    if 'R' in faces: A,C=np.meshgrid(xs,zc); put(A,np.zeros_like(A),C)
# ---------------------------------------------------------------- small parts
def rev(M,prof,mat,k=48,smooth=True,x0=0.,closed=False,mod=None):
    """revolve (r,x) profile about the x axis"""
    p=np.asarray(prof,float); a=np.arange(k)/k*2*np.pi; R=p[:,0][:,None]*np.ones(k)
    if mod is not None: R=R+mod
    G=np.stack([np.full_like(R,0)+p[:,1][:,None]+x0,R*np.cos(a),R*np.sin(a)],-1); return M.grid(G,mat,None,smooth,True)
def blob(M,c,size,mat,e=(.5,.5),n=(8,14),rot=(0,0,0),taper=None):
    """superellipsoid, e small = boxy"""
    s=np.array(size)/2; v=np.linspace(-np.pi/2,np.pi/2,n[0]+1); u=np.arange(n[1])/n[1]*2*np.pi; pw=lambda x,q:np.sign(x)*np.abs(x)**q; V,U=np.meshgrid(v,u,indexing='ij'); x=pw(np.cos(V),e[0])*pw(np.cos(U),e[1]); y=pw(np.cos(V),e[0])*pw(np.sin(U),e[1]); z=pw(np.sin(V),e[0]); P=np.stack([x,y,z],-1)
    if taper is not None: P[...,:2]*=(1+taper*P[...,2:3])
    X=xform(c,rot[2],1.,rot[0],rot[1]); P=(P*s)@X[:3,:3].T+X[:3,3]; return M.grid(P,mat,None,True,True)
def wheel(radius=.34,width=.225,style=0,rim='car_rim'):
    """road wheel spinning about x, outer face +x (turn by pi about z for the left side)"""
    M=Mesh(); R=radius; w=width/2; rr=R*(.735 if style!=3 else .60); k=54; g=.006
    P=[(rr-.012,-w*.86),(rr+.01,-w*.93),(R*.90,-w*1.04),(R-.022,-w*.98),(R-.008,-w*.88),(R-.001,-w*.74),(R,-w*.46),(R-g,-w*.44),(R-g,-w*.36),(R,-w*.34),(R,-w*.06),(R-g,-w*.04),(R-g,w*.04),(R,w*.06),(R,w*.34),(R-g,w*.36),(R-g,w*.44),(R,w*.46),(R-.001,w*.74),(R-.008,w*.88),(R-.022,w*.98),(R*.93,w*1.035),(R*.90,w*1.05),(R*.87,w*1.045),(rr+.022,w*.97),(rr+.012,w*.955),(rr+.008,w*.90),(rr-.012,w*.86)]
    md=np.zeros((len(P),k)); gr=(np.arange(k)%3==0)
    for i in (3,4,5,18,19,20): md[i,gr]=-.0065
    rev(M,P,'car_rubber',k,mod=md)
    if style==3: # heavy steel wheel (bus, truck)
        rev(M,[(rr,w*.86),(rr-.004,w*.93),(rr-.022,w*.92),(rr-.03,w*.5),(rr-.05,-.01),(rr*.62,.02),(rr*.52,.055),(rr*.40,.06)],rim,40); rev(M,[(rr*.42,.055),(rr*.40,.115),(rr*.33,.13),(.001,.132)],'car_trim',24); rev(M,[(rr-.012,-w*.8),(rr-.012,w*.88)],'car_trim',40)
        for i in range(10):
            a=i/10*2*np.pi; q=rr*.55; M.merge(_nut(.016,.03),xform((.05,q*np.cos(a),q*np.sin(a)))); b=a+np.pi/10; q=rr*.76; blob(M,(.012,q*np.cos(b),q*np.sin(b)),(.012,.05,.05),'car_gap',(1,1),(4,8))
        return M
    rev(M,[(rr-.014,-w*.86),(rr-.018,-w*.5),(rr-.024,w*.55),(rr-.016,w*.72),(rr-.012,w*.87),(rr+.010,w*.925),(rr+.012,w*.955),(rr+.004,w*.965),(rr-.012,w*.94),(rr-.018,w*.86),(rr-.02,w*.80)],rim,48)
    ns,tw={0:(5,1),1:(7,0),2:(6,1)}[style]; r0=.052; r1=rr-.012; xs=np.linspace(0,1,7); rad=r0+(r1-r0)*xs; dep=w*(.60+.30*xs**1.6-.10*np.sin(xs*np.pi)); hw=.018-.006*xs+.012*np.exp(-xs*6)+.008*sst(.75,1,xs)
    if not tw: hw=hw*1.5
    for i in range(ns):
        for sd in ((-1,1) if tw else (0,)):
            a=i/ns*2*np.pi; sp=sd*(.012+.036*xs**1.2); cs=np.array([(-1,-.030),(-1,-.006),(-.62,0),(.62,0),(1,-.006),(1,-.030)]); G=np.zeros((7,6,3))
            for j,(cx,dx) in enumerate(cs): G[:,j]=np.c_[dep+dx,rad,sp+cx*hw]
            c,s=np.cos(a),np.sin(a); Q=G.copy(); Q[...,1]=G[...,1]*c-G[...,2]*s; Q[...,2]=G[...,1]*s+G[...,2]*c; M.grid(Q,rim,None,False,True,flip=True)
    rev(M,[(.066,w*.35),(.064,w*.62),(.056,w*.67),(.034,w*.69),(.032,w*.73),(.022,w*.75),(.001,w*.755)],rim,28)
    for i in range(5): a=(i+.5)/5*2*np.pi; blob(M,(w*.665,.045*np.cos(a),.045*np.sin(a)),(.012,.014,.014),'car_gap',(1,1),(4,6))
    dr=rr*.80; rev(M,[(dr,-.03),(dr,-.008),(dr-.004,-.006),(.085,-.006),(.075,.02),(.03,.022)],'car_disc',40); rev(M,[(rr-.02,-w*.7),(.05,-w*.72)],'car_under',24); return M
def _nut(r,h): m=Mesh(); rev(m,[(r,0),(r,h*.7),(r*.7,h),(.001,h)],'car_chrome',6,False); return m
def _torus(M,c,R,r,mat,rx=0.,k=28,j=8):
    a=np.arange(k)/k*2*np.pi; b=np.arange(j)/j*2*np.pi; A,B=np.meshgrid(a,b,indexing='ij'); P=np.stack([(R+r*np.cos(B))*np.cos(A),r*np.sin(B),(R+r*np.cos(B))*np.sin(A)],-1); X=xform(c,0,1,rx); return M.grid(P@X[:3,:3].T+X[:3,3],mat,None,True,True,True)
def person(M,x,y,z,seed=0,belt=True,hands=False,scale=1.):
    """seated figure, hip point at z, facing +y"""
    r=np.random.default_rng(seed); cl=['car_cloth','car_cloth2','car_cloth3','car_cloth'][r.integers(4)]; q=scale; m=Mesh(); ln=-.18+.1*r.random(); tw=(r.random()-.5)*.5
    blob(m,(0,-.05,.28),(.40,.24,.56),cl,(.75,.8),(8,12),(ln,0,0),.16); blob(m,(0,-.10,.53),(.44,.20,.18),cl,(.8,.8),(6,12)); m.tube([(0,-.10,.55),(0,-.09,.70)],.055,'car_skin',8); blob(m,(0,-.07,.76),(.155,.19,.235),'car_skin',(.95,.95),(8,12),(0,0,tw)); blob(m,(0,-.095,.79),(.18,.20,.22),'car_hair',(.95,.95),(8,12),(.25,0,tw))
    for sx in(-1,1):
        blob(m,(sx*.10,.20,.03),(.16,.50,.16),'car_cloth',(.8,.8),(6,8))
        p=[(sx*.215,-.10,.50),(sx*.25,.03,.27),(sx*.17,.30,.33 if hands else .14)]; m.tube(p,[.052,.045,.036],cl,8); blob(m,(sx*.16,.34,.35 if hands else .14),(.07,.09,.07),'car_skin',(1,1),(5,8))
    M.merge(m,xform((x,y,z),0,q))
def seat(M,x,y,z,mat='car_seat',w=.50,rec=-.32):
    blob(M,(x,y,z),(w,.52,.17),mat,(.45,.45),(8,16),(.10,0,0)); c,s=np.cos(rec),np.sin(rec); up=np.array([0,s,c]); b=np.array([x,y-.24,z+.02]); blob(M,b+up*.30,(w*.96,.15,.66),mat,(.45,.55),(8,16),(-rec,0,0),-.08)
    for q in(-1,1): blob(M,b+up*.26+np.array([q*w*.43,.05,0]),(.09,.16,.50),mat,(.6,.6),(6,8),(-rec,0,0)); M.tube([b+up*.60+(q*.06,0,0),b+up*.74+(q*.06,0,0)],.006,'car_satin',5)
    blob(M,b+up*.755+np.array([0,.005,0]),(.27,.11,.19),mat,(.5,.6),(6,12),(-rec,0,0))
# ---------------------------------------------------------------- car bodies
BODY,GAP,DLO,GLS,WS,RG,FRIT,TAIL,TLED,TCEL,TIND,HEAD,HDRL,GRL,INT,TRIM,CLAD,STRP,ARCH,REC,RACC,GLSD=range(22)
def _sedan():
    p=dict(L=4.88,W=.915,zb=.185,R=.338,yf=1.56,yr=-1.33,tx=.785,tw=.225)
    p['top']=spl((-2.55,1.035),(-2.36,1.062),(-2.05,1.048),(-1.6,1.03),(-1,.995),(0,.965),(.95,.955),(1.5,.915),(2.,.835),(2.3,.755),(2.5,.66)); p['sh']=spl((-2.4,.99),(-1,.955),(0,.93),(1.2,.91),(2.4,.76))
    p['cab']=dict(z0=.95,wb=spl((-1.9,.715),(-1.2,.775),(-.2,.80),(.6,.785),(1.1,.75)),tum=.40,roof=spl((-1.3,1.345),(-.9,1.405),(-.4,1.447),(0,1.455),(.4,1.437),(.8,1.37)),ws=(1.03,.945,1.52,.20,.17),rg=(-1.76,1.03,2.05,.20,.13),ku=(.022,.09))
    p['dlo']=[(.64,.975),(.13,1.338),(-.30,1.352),(-.70,1.328),(-1.17,1.10),(-1.20,1.012)]; p['glass']=[[(.605,.99),(.12,1.322),(-.045,1.328),(-.045,.995)],[(-.135,.998),(-.135,1.332),(-.32,1.332),(-.69,1.308),(-.93,1.185),(-.93,1.022)],[(-.955,1.024),(-.955,1.172),(-1.145,1.082),(-1.172,1.034)]]
    p['doors']=[[(1.02,.29),(1.03,.78),(.93,.945),(.70,.985),(.145,1.383),(-.09,1.392),(-.075,.29)],[(-.08,.29),(-.095,1.392),(-.31,1.390),(-.73,1.362),(-1.245,1.115),(-1.262,.99),(-1.20,.80)]+[(-1.33+.445*np.cos(a),.34+.445*np.sin(a)) for a in np.radians([68,50,34,18,4])]+[(-.87,.29)]]
    p['handles']=[(.07,.845),(-1.02,.868)]; p['fas']=dict(front=spl((.1,.16),(.2,.06),(.30,.012),(.44,0),(.56,.018),(.68,.06),(.80,.15)),rear=spl((.1,.24),(.2,.12),(.30,.02),(.42,0),(.58,.012),(.66,.055),(.80,.075),(.95,.045),(1.05,.03)),pf=.36,pr=.17,kf=.26,kr=.17)
    p['head']=[(.50,.612),(.53,.668),(.80,.722),(1.10,.772),(1.22,.768),(1.13,.700),(.92,.628),(.70,.602)]; p['tail']=[(.395,.812),(.42,.905),(.70,.930),(.95,.945),(1.22,.945),(1.235,.915),(1.02,.850),(.92,.795),(.66,.785)]
    p['hood']=[(-1,.99),(0,1.06),(.48,1.005),(.715,.90),(.735,1.4),(.70,1.95),(.60,2.24),(.30,2.375),(0,2.40),(-1,2.4)]; p['deck']=dict(x=.70,z=.655,y=-1.80); p['grille']=[(-1,.585),(.44,.585),(.47,.600),(.485,.655),(-1,.655)]; p['intake']=[(-1,.255),(.50,.255),(.56,.29),(.50,.43),(-1,.43)]; p['slot']=[(.70,.30),(.80,.31),(.80,.49),(.755,.49)]; p['plate_r']=(.735,); p['seats']=(.10,.36,-.78); p['eye']=.62; return p
def _hatch():
    p=dict(L=4.12,W=.885,zb=.18,R=.318,yf=1.28,yr=-1.27,tx=.765,tw=.205)
    p['top']=spl((-2.2,1.0),(-1.9,1.0),(-1.2,.995),(0,.975),(.85,.965),(1.35,.925),(1.75,.845),(1.95,.77),(2.15,.66)); p['sh']=spl((-2.1,1.0),(-1,.97),(0,.94),(1.0,.92),(2.1,.76))
    p['cab']=dict(z0=.95,wb=spl((-2.0,.69),(-1.4,.75),(-.3,.775),(.5,.76),(1.0,.72)),tum=.34,roof=spl((-2.1,1.36),(-1.6,1.43),(-1,1.475),(-.3,1.492),(.2,1.475),(.7,1.39)),ws=(.98,.955,1.36,.18,.17),rg=(-1.93,1.0,.62,.10,.13),ku=(.022,.05))
    p['dlo']=[(.62,.985),(.16,1.372),(-.30,1.388),(-.95,1.362),(-1.50,1.20),(-1.47,1.075),(-1.20,1.022)]; p['glass']=[[(.585,1.0),(.15,1.355),(-.12,1.363),(-.12,1.003)],[(-.205,1.005),(-.205,1.366),(-.32,1.368),(-.94,1.342),(-1.03,1.318),(-1.03,1.03)],[(-1.055,1.035),(-1.055,1.308),(-1.475,1.185),(-1.45,1.09),(-1.21,1.04)]]
    p['doors']=[[(.90,.28),(.91,.80),(.82,.955),(.68,.995),(.175,1.415),(-.165,1.427),(-.15,.28)],[(-.155,.28),(-.17,1.427),(-.31,1.426),(-1.0,1.395),(-1.10,1.35),(-1.13,1.02),(-1.12,.80)]+[(-1.27+.425*np.cos(a),.32+.425*np.sin(a)) for a in np.radians([66,50,34,18,4])]+[(-.83,.28)]]
    p['handles']=[(-.02,.858),(-.98,.885)]; p['fas']=dict(front=spl((.1,.15),(.2,.05),(.30,.01),(.44,0),(.56,.02),(.68,.07),(.82,.17)),rear=spl((.1,.22),(.2,.10),(.30,.015),(.42,0),(.58,.015),(.68,.06),(.85,.085),(1.0,.12),(1.1,.16)),pf=.34,pr=.20,kf=.26,kr=.22)
    p['head']=[(.44,.625),(.47,.70),(.72,.765),(.98,.80),(1.06,.785),(.99,.70),(.82,.635),(.62,.612)]; p['tail']=[(.47,.80),(.52,.885),(.76,.935),(.92,1.02),(1.05,1.03),(1.06,.93),(.98,.84),(.86,.785),(.62,.775)]
    p['hood']=[(-1,1.0),(0,1.04),(.46,.985),(.68,.88),(.70,1.2),(.66,1.65),(.56,1.86),(.28,1.975),(0,1.995),(-1,1.995)]; p['deck']=dict(x=.655,z=.60,y=-1.75,hatch=True); p['grille']=[(-1,.60),(.39,.60),(.42,.615),(.43,.655),(-1,.655)]; p['intake']=[(-1,.25),(.50,.25),(.57,.30),(.47,.46),(-1,.46)]; p['slot']=[(.68,.30),(.77,.31),(.77,.46),(.735,.46)]; p['plate_r']=(.72,); p['seats']=(.10,.37,-.72); p['eye']=.63; return p
def _suv():
    p=dict(L=4.74,W=.945,zb=.235,R=.372,yf=1.47,yr=-1.35,tx=.805,tw=.245)
    p['top']=spl((-2.5,1.12),(-2.2,1.12),(-1.2,1.11),(0,1.09),(1.0,1.085),(1.5,1.055),(2.,.985),(2.25,.91),(2.45,.79)); p['sh']=spl((-2.4,1.11),(-1,1.085),(0,1.055),(1.1,1.035),(2.35,.89))
    p['cab']=dict(z0=1.08,wb=spl((-2.3,.76),(-1.6,.81),(-.3,.835),(.6,.82),(1.1,.78)),tum=.33,roof=spl((-2.4,1.60),(-1.9,1.655),(-1.2,1.69),(-.4,1.70),(.2,1.68),(.8,1.59)),ws=(1.10,1.07,1.34,.18,.18),rg=(-2.24,1.12,.72,.10,.12),ku=(.022,.05))
    p['dlo']=[(.70,1.105),(.20,1.565),(-.30,1.585),(-1.15,1.568),(-1.86,1.51),(-1.95,1.40),(-1.78,1.17),(-1.40,1.132)]; p['glass']=[[(.665,1.12),(.19,1.548),(-.09,1.560),(-.09,1.124)],[(-.18,1.126),(-.18,1.562),(-.32,1.565),(-1.08,1.550),(-1.08,1.144)],[(-1.17,1.146),(-1.17,1.548),(-1.85,1.492),(-1.93,1.395),(-1.77,1.188),(-1.40,1.150)]]
    p['doors']=[[(.98,.40),(1.0,.92),(.90,1.075),(.76,1.115),(.215,1.612),(-.135,1.625),(-.12,.40)],[(-.125,.40),(-.14,1.625),(-.31,1.626),(-1.125,1.608),(-1.15,1.13),(-1.16,.95)]+[(-1.35+.50*np.cos(a),.375+.50*np.sin(a)) for a in np.radians([62,48,34,20,6])]+[(-.85,.40)]]
    p['handles']=[(.03,.955),(-1.0,.982)]; p['fas']=dict(front=spl((.1,.20),(.24,.07),(.36,.012),(.50,0),(.66,.012),(.82,.05),(.95,.13)),rear=spl((.1,.25),(.24,.11),(.36,.015),(.50,0),(.66,.015),(.76,.055),(.95,.075),(1.1,.10),(1.2,.13)),pf=.32,pr=.17,kf=.25,kr=.18)
    p['head']=[(.47,.775),(.49,.84),(.78,.885),(1.05,.925),(1.12,.905),(1.06,.835),(.86,.785),(.66,.765)]; p['tail']=[(-1,.945),(.45,.945),(.62,.93),(.90,.90),(1.10,.93),(1.20,.99),(1.19,1.015),(.92,1.015),(.60,1.0),(-1,1.0)]
    p['hood']=[(-1,1.10),(0,1.14),(.50,1.085),(.74,.98),(.765,1.4),(.73,1.92),(.62,2.14),(.30,2.255),(0,2.275),(-1,2.275)]; p['deck']=dict(x=.71,z=.70,y=-2.0,hatch=True); p['grille']=[(-1,.60),(.42,.60),(.50,.64),(.455,.835),(.43,.85),(-1,.85)]; p['intake']=[(-1,.32),(.52,.32),(.58,.36),(.52,.50),(-1,.50)]; p['slot']=[(.72,.42),(.82,.43),(.82,.62),(.78,.62)]; p['plate_r']=(.85,); p['seats']=(.10,.50,-.80); p['eye']=.66; p['clad']=True; return p
def _van():
    p=dict(L=5.15,W=.965,zb=.20,R=.338,yf=1.66,yr=-1.42,tx=.83,tw=.215)
    p['top']=spl((-2.7,1.12),(-1.2,1.12),(0,1.12),(1.4,1.13),(1.8,1.09),(2.2,.98),(2.42,.88),(2.65,.74)); p['sh']=spl((-2.6,1.12),(0,1.10),(1.5,1.08),(2.5,.88))
    p['cab']=dict(z0=1.10,wb=spl((-2.6,.885),(-1.9,.91),(-.3,.915),(.9,.895),(1.7,.82)),tum=.15,roof=spl((-2.6,1.90),(-1.9,1.945),(-1,1.965),(0,1.965),(.6,1.93),(1.2,1.80)),ws=(1.86,1.07,1.10,.22,.20),rg=(-2.50,1.1,.10,.02,.08),ku=(.022,.03))
    p['dlo']=[(1.36,1.13),(1.02,1.51),(.66,1.72),(.24,1.735),(.24,1.13)]; p['glass']=[[(1.31,1.147),(1.0,1.495),(.65,1.703),(.257,1.717),(.257,1.147)]]
    p['doors']=[[(1.24,.30),(1.42,.62),(1.47,.98),(1.44,1.13),(1.08,1.545),(.69,1.775),(.19,1.79),(.19,.30)],[(.18,.30),(.18,1.80),(-.96,1.815),(-.97,.62),(-1.0,.40),(-.98,.30)]]
    p['handles']=[(.34,1.0),(.05,1.0)]; p['fas']=dict(front=spl((.1,.18),(.2,.06),(.32,.01),(.46,0),(.62,.02),(.78,.07),(.95,.17)),rear=spl((.1,.20),(.2,.07),(.32,.01),(.46,0),(.58,.012),(.66,.05),(.95,.05),(1.2,.05)),pf=.30,pr=.06,kf=.28,kr=.12)
    p['head']=[(.56,.72),(.56,.80),(.76,.87),(1.04,.985),(1.13,.975),(1.06,.84),(.94,.745),(.74,.705)]; p['tail']=[(.80,.82),(.80,1.30),(.86,1.32),(1.03,1.32),(1.04,1.28),(.98,.95),(.96,.80)]
    p['hood']=[(-1,1.70),(0,1.86),(.50,1.76),(.74,1.62),(.79,1.8),(.73,2.10),(.60,2.28),(.30,2.39),(0,2.41),(-1,2.41)]; p['deck']=dict(x=.0,z=.60,y=-2.3,van=True); p['grille']=[(-1,.63),(.44,.63),(.47,.65),(.48,.75),(-1,.75)]; p['intake']=[(-1,.27),(.54,.27),(.60,.31),(.54,.47),(-1,.47)]; p['slot']=[(.74,.34),(.83,.35),(.83,.48),(.79,.48)]; p['plate_r']=(.88,); p['seats']=(.72,.55,None); p['eye']=.68; return p
def field(p):
    """returns (fb,fc,f): lower body, cabin, smooth union. All use |x|"""
    L,W0,zb,R=p['L'],p['W'],p['zb'],p['R']; top,sh=p['top'],p['sh']; fa=p['fas']; Ra=R+.042; c=p['cab']; ym=(p['yf']+p['yr'])/2; hb=(p['yf']-p['yr'])/2
    vp=spl((-.1,-.075),(0,-.050),(.12,-.030),(.33,-.012),(.58,0),(.80,-.004),(1.0,-.026),(1.3,-.085))
    def Wd(y,z):
        s1=np.clip((y-.5)/(L/2-.5),0,1.2); s2=np.clip((-y-.6)/(L/2-.6),0,1.2); zs=sh(y); w=W0-.055*s1**2.2-.045*s2**2.2+vp((z-zb)/(zs-zb))
        u=z-(zs-.095+.012*np.sin(y*.9)); q=np.sqrt(u*u+.005**2)-.005; w=w+.013*np.exp(-q/.055)*(1-.75*sst(.55,1,np.abs(y)/(L/2)))
        m=1-sst(hb-.62,hb-.30,np.abs(y-ym)); zl=.43*(zb/.185)**.6+.045*(-(y-ym)/hb); u=z-zl; w=w-.020*np.exp(-(u/np.where(u>0,.10,.05))**2)*m
        for ya in(p['yf'],p['yr']): r=np.hypot(y-ya,z-R); w=w+.019*(1-sst(Ra,Ra+.10,r))*sst(.15,.45,z)
        return w
    def fb(P):
        x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; w=Wd(y,z); q=np.minimum(x/W0,1.3)
        a=x-w; hd=sst(p['yf']-.75,p['yf']-.45,y); t=z-(top(y)-.040*q**2.4+hd*.010*(1-sst(.42,.50,x+.10*(y-1.6)))-hd*.008*np.exp(-(x/.16)**2)); fr=y-(L/2-fa['pf']*q**2.9-fa['front'](z)); rr=-y-(L/2-fa['pr']*q**3.2-fa['rear'](z))
        g=smax(smax(a,fr,fa['kf']),rr,fa['kr']); k=.075-.04*sst(L/2-.35,L/2-.1,-y); g=smax(g,t,k); return smax(g,zb-z+.03*sst(L/2-.7,L/2,np.abs(y)),.03)
    y0,z0,kx,bow,_=c['ws']; y1,z1,kr,_,br=c['rg']; nw,nr=np.hypot(1,kx),np.hypot(1,kr)
    def fc(P):
        x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; h=z-c['z0']; a=(x-(c['wb'](y)-h*c['tum']-.10*h*h))/np.hypot(1,c['tum']); t=z-(c['roof'](y)-.05*(x/.62)**2.2); w=(y-(y0-(z-z0)*kx-.10*(z-z0)**2-bow*(x/.72)**2.2))/nw; r=(-y+(y1+(z-z1)*kr+.18*(z-z1)**2+br*(x/.72)**2.4))/nr
        g=smax(a,t,.10); return np.maximum(smax(smax(g,w,.055),r,.085),c['z0']-.17-z)
    ku0,ku1=c['ku']
    def f(P): k=ku0+(ku1-ku0)*sst(-.9,-1.7,P[:,1]) if ku1!=ku0 else ku0; k=ku0+(ku1-ku0)*sst(.9,1.7,-P[:,1]); return smin(fb(P),fc(P),k)
    return fb,fc,f
def _shell(p,res=.05,fine=True):
    fb,fc,f=field(p); L=p['L']; c=p['cab']; ny=int(L/res); nz=int(.75/res*1.15); nx=int(.9/res); u=np.linspace(0,1,ny+1); u=u-.035*np.sin(2*np.pi*u)*.9; top=p['top']; zb=p['zb']
    B=Shell(f); halfbox(B,np.linspace(0,1,nx+1)**.9,u,np.linspace(0,1,nz+1),lambda a,b,q:np.c_[a*p['W'],(b-.5)*L,zb+q*(top((b-.5)*L)-.03*a-zb)]); B.v=B.proj(B.v,7,fb); k=(fc(B.v)<-.12)[B.t].all(1); B.drop(k); B.v=B.proj(B.v,3); B.weld(); fine and B.refine(lambda q:fb(q)-fc(q),.03,.03,1); B.cut(lambda q:fb(q)-fc(q)); B.drop((fb(B.cen())-fc(B.cen()))>0)
    C=Shell(f); y0,z0,kx,*_=c['ws']; y1,z1,kr,*_=c['rg']; rf=c['roof']; zt=float(rf(np.array(-.3))); ztop=lambda b:zt-.02; zl=c['z0']-.10
    def pos(a,b,q): z=zl+q*(zt-zl); yf=y0-(z-z0)*kx; yr=y1+(z-z1)*kr; y=yr+(yf-yr)*b; z=np.where(q>.999,rf(y)-.02*a,z); return np.c_[a*(.80-.18*q),y,z]
    hz=zt-zl; n1=int((y0-y1)/res); halfbox(C,np.linspace(0,1,int(.75/res)+1),np.linspace(0,1,n1+1),np.linspace(0,1,int(hz/res*1.2)+1),pos,'STFR'); C.v=C.proj(C.v,7,fc); C.drop((fb(C.v)<-.10)[C.t].all(1)); C.v=C.proj(C.v,3); C.weld(); fine and C.refine(lambda q:fb(q)-fc(q),.03,.03,1); C.cut(lambda q:fb(q)-fc(q)); C.drop((fb(C.cen())-fc(C.cen()))<0)
    B.add(C.v,C.t); B.clean(); return B,fb,fc,f
sd_=lambda fn,xm=.35: (lambda q: np.maximum(fn(q[:,1],q[:,2]),xm-np.abs(q[:,0])))
def _s(q,L,front): # unrolled coordinate round the corner
    return np.abs(q[:,0])+np.maximum(0,(L/2-.22)-(q[:,1] if front else -q[:,1]))
def build(p,kind,lights=1,brake=0,wheels=True,indicator=0,plate='car_plate',glassr='car_glass_dark',rim=0,trim='car_gloss'):
    L,R,zb=p['L'],p['R'],p['zb']; S,fb,fc,f=_shell(p); H=Mesh(); M=Mesh(); Ra=R+.042; ya=(p['yf'],p['yr']); c=p['cab']; side=lambda q:np.abs(q[:,0])>.42; zt=float(c['roof'](np.array(-.3)))
    # wheel arches
    for y in ya:
        d=lambda q,y=y:np.maximum(np.hypot(q[:,1]-y,q[:,2]-R)-Ra,.52-np.abs(q[:,0]))
        if p.get('clad'): e=lambda q,y=y:np.maximum(np.hypot(q[:,1]-y,q[:,2]-R)-Ra-.052,.55-np.abs(q[:,0])); S.region(e,CLAD,.03)
        S.region(d,ARCH,.022)
    # character line as a mesh edge
    sh=p['sh']; cr=lambda q:np.where(np.abs(q[:,0])>.6,q[:,2]-(sh(q[:,1])-.095+.012*np.sin(q[:,1]*.9)),1.); S.refine(cr,.02,.03,1); S.cut(cr,lambda q:np.abs(q[:,0])>.6)
    # lower black sill, bumper skirts
    sill=lambda q:q[:,2]-(zb+.045+(.10 if p.get('clad') else 0)+.05*sst(L/2-.55,L/2-.1,-q[:,1])+.085*sst(L/2-.40,L/2-.2,-q[:,1])*(1-sst(.56,.72,np.abs(q[:,0])))*(kind!='van')+.035*sst(L/2-.6,L/2-.15,q[:,1])); S.region(sill,CLAD if p.get('clad') else TRIM,.05,[BODY])
    # glasshouse
    d=sd_(P2(p['dlo'],.03)); S.region(lambda q:d(q)-.011,STRP,.022,[BODY]); S.region(d,DLO,.022,[STRP])
    for i,g in enumerate(p['glass']): dg=sd_(P2(g,.018)); S.region(dg,GLS if i==0 else GLSD,.022,[DLO])
    y0,z0,kx,bow,_=c['ws']; y1,z1,kr,_,br=c['rg']; zu=float(c['roof'](np.array(y0-(zt-z0)*kx)))
    wsw=lambda z:np.interp(z,[z0,zt],[p['wsx'][0],p['wsx'][1]] if 'wsx' in p else [c['wb'](np.array(y0-.3))-.085,c['wb'](np.array(.2))-(zt-c['z0'])*c['tum']-.075]); zb1=z0+.035; zt1=zt-.085
    ff=lambda q:np.where(q[:,1]>(y0+y1)/2,1,-1)
    dw=lambda q:np.where(ff(q)>0,smax(smax(np.abs(q[:,0])-wsw(q[:,2]),q[:,2]-(zt1-.03*(np.abs(q[:,0])/.6)**2),.05),(zb1-.012*(np.abs(q[:,0])/.6)**2)-q[:,2],.03),1.); cb=lambda q:fc(q)-fb(q)
    dws=lambda q:np.maximum(dw(q),cb(q)-.0); S.region(dws,FRIT,.03,[BODY,DLO,STRP]); S.region(lambda q:dws(q)+.022,WS,.03,[FRIT])
    # cowl
    cw=lambda q:np.where((q[:,1]>y0-.55)&(np.abs(q[:,0])<.80),np.maximum(dwh(q),-1),1.)
    hoodP=P2(p['hood'],.05); hd=lambda q:np.where(q[:,1]>y0-.35,hoodP(np.abs(q[:,0]),q[:,1]),1.); up=lambda q:(q[:,2]>top(q[:,1])-.17)&(q[:,1]>y0-.3); top=p['top']
    if not (p['deck'].get('van')):
        zr0=z1+(.045 if not p['deck'].get('hatch') else .05); zr1=zt-(.075 if not p['deck'].get('hatch') else .10); rw=lambda z:np.interp(z,[z1,zt],[float(c['wb'](np.array(y1+.2)))-.075,float(c['wb'](np.array(y1+.6)))-(zt-c['z0'])*c['tum']-.055])
        dr=lambda q:np.where(ff(q)<0,smax(smax(np.abs(q[:,0])-rw(q[:,2]),q[:,2]-(zr1-.02*(np.abs(q[:,0])/.6)**2),.06),zr0-q[:,2],.05),1.); drs=lambda q:np.maximum(dr(q),cb(q)); S.region(drs,FRIT,.03,[BODY]); S.region(lambda q:drs(q)+.02,RG,.03,[FRIT])
    # lamps
    tl=P2(p['tail'],.02); tail=lambda q:np.where(q[:,1]<-L/2+.75,tl(_s(q,L,0),q[:,2]),1.); S.region(tail,TAIL,.022,[BODY]); TL=S.snap([TAIL])
    for lv in(.0115,.0215): S.cut(lambda q:tail(q)+lv,lambda q:tail(q)<0)
    S.mark(lambda q:np.abs(tail(q)+.0165)-.005,TLED,[TAIL]); bar=p['tail'][0][0]<0
    s0,s1=(.50 if not bar else .62),1.02
    if kind!='van':
        for lv in np.arange(s0,s1,.024): S.cut(lambda q:_s(q,L,0)-lv,lambda q:tail(q)<-.0); S.cut(lambda q:_s(q,L,0)-lv-.017,lambda q:tail(q)<-.0)
        S.cut(lambda q:tail(q)+.030); S.mark(lambda q:np.where((tail(q)<-.030)&(_s(q,L,0)>s0)&(_s(q,L,0)<s1),((_s(q,L,0)-s0)%.024)-.017,1.),TCEL,[TAIL])
    else:
        for lv in np.arange(.86,1.30,.03): S.cut(lambda q:q[:,2]-lv,lambda q:tail(q)<0); S.cut(lambda q:q[:,2]-lv-.022,lambda q:tail(q)<0)
        S.cut(lambda q:tail(q)+.030); S.mark(lambda q:np.where((tail(q)<-.030)&(q[:,2]>.86),((q[:,2]-.86)%.03)-.022,1.),TCEL,[TAIL])
    hl=P2(p['head'],.018); head=lambda q:np.where(q[:,1]>L/2-.80,hl(_s(q,L,1),q[:,2]),1.); S.region(head,HEAD,.022,[BODY]); HL=S.snap([HEAD]); zc=lambda q:np.interp(_s(q,L,1),[a[0] for a in p['head'][1:5]],[a[1] for a in p['head'][1:5]])
    for lv in(.012,.022): S.cut(lambda q:head(q)+lv,lambda q:head(q)<0)
    S.mark(lambda q:np.where(q[:,2]>zc(q)-.030,np.abs(head(q)+.017)-.005,1.),HDRL,[HEAD])
    # front openings
    fr=lambda fn:(lambda q:np.where(q[:,1]>L/2-.75,fn(np.abs(q[:,0]),q[:,2]),1.))
    S.region(fr(P2(p['grille'],.015)),GRL,.02,[BODY]); S.region(fr(P2(p['intake'],.03)),INT,.025,[BODY,TRIM,CLAD]); S.region(fr(P2(p['slot'],.02)),INT,.02,[BODY,TRIM,CLAD])
    # gaps
    for g in p['doors']: S.gap(sd_(P2(g,.035,5),.42),only=[BODY,CLAD,TRIM],mask=side)
    S.gap(hd,mask=up,only=[BODY]); dk=p['deck']
    if dk.get('van'): S.gap(lambda q:np.where(q[:,1]<-L/2+.4,np.maximum(np.abs(q[:,0])-.80,np.maximum(dk['z']-q[:,2],q[:,2]-1.80)),1.),only=[BODY]); S.gap(lambda q:np.abs(q[:,0])-.0045,mask=lambda q:(q[:,1]<-L/2+.4)&(q[:,2]>dk['z'])&(q[:,2]<1.8),only=[BODY],w=.004)
    else:
        lid=lambda q:smax(smax(np.abs(q[:,0])-dk['x']-(.0 if not dk.get('hatch') else -.10*np.maximum(q[:,2]-1.1,0)),dk['z']-q[:,2],.06),q[:,1]-dk['y'],.05); S.gap(lid,mask=lambda q:q[:,1]<dk['y']+.05,only=[BODY])
    bf=lambda q:q[:,2]-(R+Ra*.62+.55*(q[:,1]-(p['yf']+Ra*.78))) ; S.gap(bf,mask=lambda q:(np.abs(q[:,0])>.5)&(q[:,1]>p['yf']+Ra*.7)&(_s(q,L,1)>p['head'][4][0]-.02)&(q[:,2]<p['head'][4][1]+.005),only=[BODY])
    zq=p['tail'][-1][1] if not bar else .90; br_=lambda q:q[:,2]-(zq-.10+.0*q[:,1]) if kind!='van' else q[:,2]-.60; S.gap(br_,mask=lambda q:(q[:,1]<p['yr']-Ra*.7)&(np.abs(q[:,0])>dk['x']-.01 if kind!='van' else True),only=[BODY])
    if not dk.get('van'): xr=lambda y:c['wb'](y)-(zt-c['z0'])*c['tum']-.085; S.gap(lambda q:np.abs(q[:,0])-xr(q[:,1]),mask=lambda q:(q[:,2]>zt-.125)&(np.abs(q[:,0])>.3)&(cb(q)<0),only=[BODY],w=.0055)
    pz=p['plate_r'][0]; rec=lambda q:np.where(q[:,1]<-L/2+.4,P2([(-1,pz-.075),(.285,pz-.075),(.30,pz+.065),(-1,pz+.065)],.02)(np.abs(q[:,0]),q[:,2]),1.); S.region(rec,REC,.03,[BODY,GAP])
    ra=lambda q:np.where(q[:,1]<-L/2+.55,P2([(.50,zb+.135),(.50,zb+.16),(.78,zb+.165),(.80,zb+.15),(.78,zb+.135)],.008)(_s(q,L,0),q[:,2]),1.); S.region(ra,RACC,.02,[BODY,TRIM,CLAD])
    # handle cups
    for y,z in p['handles']: S.region(sd_(lambda a,b:np.hypot((a-y)/.055,(b-z)/.022)*.03-.03),REC,.012,[BODY])
    # ---- write
    decimate(S); decimate(TL); decimate(HL)
    S.emit(H,BODY,'car_paint'); S.emit(H,GAP,'car_gap',.018,'car_gap',noface=True); S.emit(H,TRIM,'car_trim'); S.emit(H,CLAD,'car_trim',-.004,'car_trim'); S.emit(H,STRP,'car_satin' if trim=='car_satin' else 'car_gloss',-.002,'car_gloss'); S.emit(H,DLO,'car_gloss',.002)
    S.emit(H,GLS,'car_glass',.007,'car_seal',3.); S.emit(H,GLSD,glassr,.007,'car_seal',3.); S.emit(H,FRIT,'car_gloss',.002,'car_seal'); S.emit(H,WS,'car_glass_ws',.002,None,3.); S.emit(H,RG,glassr,.002,None,3.)
    on=bool(lights); TL.emit(H,0,'car_lens_red',.0015,'car_gap'); TL.emit(H,0,'car_tailbg',.040,'car_gloss'); S.emit(H,TLED,'car_brake' if brake else 'car_tail' if on else 'car_tail_off',.018); S.emit(H,TCEL,'car_brake' if brake else 'car_tail_dim' if on else 'car_tail_off',.026,'car_tailbg')
    HL.emit(H,0,'car_lens',.001,'car_gap'); HL.emit(H,0,'car_gloss',.085,'car_gloss'); S.emit(H,HDRL,'car_ind' if indicator else 'car_drl' if on else 'car_head_off',.014)
    S.emit(H,GRL,'car_gap',.05,'car_gloss'); S.emit(H,INT,'car_gap',.07,'car_trim'); S.emit(H,REC,'car_paint',.016,'car_paint'); S.emit(H,RACC,'car_reflector',.003,'car_gap')
    S.emit(H,ARCH,'car_paint',.022,'car_paint' if not p.get('clad') else 'car_trim',dirv=(-1,0,0),noface=True);
    pass
    for y in ya: # wheel house liner
        a=np.linspace(-.25,np.pi+.25,28); G=np.stack([np.c_[np.full(28,x),y+(Ra+.004)*np.cos(a),R+(Ra+.004)*np.sin(a)] for x in(p['W']-.035,.70,.50)]); H.grid(G,'car_under'); G[...,0]=.50; G[1:,:,1:]=[y,R]; H.grid(G[:2],'car_under')
        # brake caliper sits still
        s=-1 if y>0 else 1; H.box((p['tx']+.012,y+s*R*.50,R+.02),(.07,.055,.13),'car_caliper'); H.box((p['tx']-.10,y,R),(.10,.09,.09),'car_under')
    # inner skin so the paint is not seen from inside
    I=_shell(p,.11)[0]; I.drop(I.cen()[:,2]<c['z0']-.03)
    for g_ in [lambda q:d(q)-.004,lambda q:dw(q)] + ([] if p['deck'].get('van') else [lambda q:dr(q)]): I.cut(g_); I.mark(g_,99)
    I.emit(H,BODY,'car_inner',.028)
    # grille slats
    def slats(poly,zs,xm,dep,mat,h=.007,n=14):
        for z in zs:
            xe=xm(z) if callable(xm) else xm; xx=np.linspace(0,xe,n); pt=S.ray(np.c_[xx,np.full(n,L/2+.3),np.full(n,z)],(0,-1,0),1.2); pt[:,1]-=dep; w=np.array([[0,h/2],[-.012,h/2],[-.012,-h/2],[0,-h/2]]); G=np.stack([np.c_[pt[:,0],pt[:,1]+a,pt[:,2]+b] for a,b in w],1); H.grid(G,mat,None,False,True)
    gz=[a[1] for a in p['grille']]; lo,hi=min(gz),max(gz); nb=3 if hi-lo<.15 else 6; slats(0,np.linspace(lo,hi,nb+2)[1:-1],p['grille'][1][0],.018,trim if trim!='car_gloss' else 'car_satin'); gz=[a[1] for a in p['intake']]; lo,hi=min(gz),max(gz); slats(0,np.linspace(lo,hi,6)[1:-1],p['intake'][1][0]-.03,.03,'car_trim',.010)
    # projector lamps
    hs=p['head']; sL=(hs[0][0]+.13); lampy=[]
    for i in range(2):
        x=sL+i*.115-.03*i; z=np.interp(x,[a[0] for a in hs[1:4]],[a[1] for a in hs[1:4]])-.052-.004*i; q=S.ray((x,L/2+.3,z),(0,-1,0),1.6)[0]; q[1]-=.030+.028*i; m=Mesh(); r=.026
        rev(m,[(r*1.42,-.045),(r*1.38,-.004),(r*1.22,0),(r*1.10,-.010),(r*1.04,-.03)],'car_chrome',24); rev(m,[(r*1.04,-.012),(r*.96,-.003),(r*.72,.007),(r*.4,.012),(.0005,.014)],'car_head' if on and i==0 or on and lights>1 else 'car_head' if on else 'car_head_off',20); H.merge(m,xform(q,np.pi/2)); lampy.append(q)
    q=lampy[0]; yl=S.ray((q[0],L/2+.3,q[2]),(0,-1,0),1.6)[0][1]
    if on: H.light((q[0],yl+.05,q[2]),(1.,.90,.76),220,.045,(-.02,1,-.075),26,75.)
    ts=[(a,b) for a,b in p['tail']]; tz=np.mean([b for a,b in ts[-3:]])+.06 if kind!='van' else 1.05; xq=.66 if kind!='van' else .86; q=S.ray((xq,-L/2-.3,tz),(0,1,0),1.6)[0]
    if on or brake: H.light((q[0],q[1]-.07,q[2]),(1.,.035,.02),9. if brake else 3.2,.07,(.12,-1,-.12),78,22.)
    # mirrors
    my=p['dlo'][0][0]-.04; mz=p['dlo'][0][1]; sx=S.ray((1.3,my,mz-.01),(-1,0,0),1.2)[0][0]
    sx-=.035; blob(H,(sx+.155,my+.045,mz+.055),(.225,.12,.140),'car_paint',(.62,.72),(12,20),(0,0,-.16),.05); blob(H,(sx+.155,my+.012,mz+.052),(.222,.11,.130),'car_gloss',(.5,.6),(8,16),(0,0,-.10),.05); H.quad((sx+.06,my-.047,mz+.0),(sx+.255,my-.036,mz+.0),(sx+.255,my-.036,mz+.105),(sx+.06,my-.047,mz+.105),'car_chrome'); H.tube([(sx+.01,my+.05,mz-.015),(sx+.06,my+.05,mz-.005),(sx+.11,my+.05,mz+.012)],[.020,.017,.015],'car_gloss',8)
    H.tube([(sx+.10,my+.115,mz+.045),(sx+.18,my+.107,mz+.048),(sx+.255,my+.07,mz+.052)],.0045,'car_ind' if indicator else 'car_ind_off',5)
    # door handles
    for y,z in p['handles']: a=S.ray(np.c_[np.full(5,1.3),y+np.linspace(-.105,.105,5),np.full(5,z)],(-1,0,0),1.3); a[1:4,0]+=.022; a[[0,-1],0]+=.004; H.tube(np.c_[a[:,0],a[:,1],a[:,2]],[.009,.0125,.013,.0125,.009],'car_paint',8);
    M.merge(H); M.merge(H,np.diag([-1.,1,1,1]))
    # ---- unsymmetric parts and interior
    yb=S.ray((0,-L/2-.3,pz),(0,1,0),1.)[0][1]+.016; M.box((0,yb-.010,pz-.005),(.50,.006,.105),'car_trim'); M.box((0,yb-.0135,pz-.005),(.48,.004,.092),plate); yfp=S.ray((0,L/2+.3,.36+(zb-.185)*2),(0,-1,0),1.)[0][1]; M.box((0,yfp+.012,p['intake'][3][1]+.02),(.48,.006,.10),plate); M.box((0,yfp+.006,p['intake'][3][1]+.02),(.50,.008,.115),'car_trim')
    if on:
        for x in(-.15,.15): M.box((x,yb-.012,pz+.060),(.05,.018,.008),'car_plate_l')
    if kind in('sedan','taxi'):
        xx=np.linspace(-.37,.37,17); zg=p['tail'][0][1]+.030; g=S.ray(np.c_[xx,np.full(17,-L/2-.3),np.full(17,zg)],(0,1,0),1.); G=np.stack([g+np.array([0,a,b]) for a,b in((.004,.013),(-.007,.009),(-.009,0),(-.007,-.009),(.004,-.013))]); M.grid(G,'car_chrome')
    if not dk.get('van'):
        yq_=p['yr']-.02; zq_=p['handles'][1][1]-.03; Q=rrect(.17,.155,.03,3)+np.array([yq_-.30 if kind!='hatch' else yq_-.18,zq_]); g=S.ray(np.c_[np.full(len(Q),1.4),Q],(-1,0,0),1.2); g=np.r_[g,g[:1]]; M.tube(g,.0021,'car_gap',4,False)
    # third brake light
    zq=zr1-.012 if not dk.get('van') else 1.84; q=S.ray((0,-L/2-.6,zq),(0,1,0),3.)[0];
    if dk.get('hatch') or dk.get('van'): # spoiler with light
        if dk.get('hatch'):
            xx=np.linspace(-.56,.56,17); rf=c['roof']; e=[]
            for x in xx: g=S.ray((x,-L/2-.6,zt-.075-.03*(x/.6)**2),(0,1,0),3.)[0]; e.append(g)
            e=np.array(e); u=np.abs(xx/.56)**4; G=np.stack([np.c_[e[:,0],e[:,1]+.10,e[:,2]+.050],np.c_[e[:,0],e[:,1]-.02,e[:,2]+.032],np.c_[e[:,0],e[:,1]-.105*(1-.4*u),e[:,2]+.012],np.c_[e[:,0],e[:,1]-.108*(1-.4*u),e[:,2]+.004],np.c_[e[:,0],e[:,1]-.095*(1-.4*u),e[:,2]-.004],np.c_[e[:,0],e[:,1]+.02,e[:,2]-.008]]); M.grid(G,'car_paint',flip=True); m=8; M.box((0,e[8,1]-.106,e[8,2]+.004),(.34,.01,.009),'car_brake' if brake else 'car_tail_off')
        else: M.box((0,q[1]-.004,q[2]),(.36,.012,.022),'car_brake' if brake else 'car_tail_off')
    else: g=S.ray((0,-L/2-.6,z1+.06),(0,1,0),3.)[0]; M.box((0,g[1]+.05,g[2]+.012),(.32,.03,.016),'car_brake' if brake else 'car_tail_off')
    # wipers, washer jets, antenna fin
    for x0,x1 in((-.52,.02),(.10,.60)):
        n=9; xx=np.linspace(x0,x1,n); b=S.ray(np.c_[xx,np.full(n,y0+.5),np.full(n,zb1+.030)+np.linspace(0,.012,n)],(0,-1,0),1.5); b[:,1]+=.012; b[:,2]+=.004; M.tube(b,.0055,'car_seal',5); g=b[n//2]; M.tube([(x0-.08,b[0,1]+.03,b[0,2]-.03),(x0+.06,b[1,1]+.022,b[1,2]+.0),g+np.array([0,.010,.008])],[.012,.008,.006],'car_trim',6)
    yfin=-.95 if not dk.get('hatch') else -1.45
    if kind!='van': q=S.ray((0,yfin,2.4),(0,0,-1),2.)[0]; blob(M,(0,yfin,q[2]+.018),(.032,.19,.075),'car_paint',(.9,.9),(8,14),(-.12,0,0),-.35)
    # exhaust / rear valance
    ye=-L/2+.05
    for x in((-.52,.52) if kind in('sedan','taxi','suv') else (.5,)):
        m=Mesh(); rev(m,[(.034,-.12),(.037,0),(.034,.002),(.030,-.004),(.029,-.10),(.001,-.10)],'car_chrome',20); m2=Mesh(); m2.merge(m,np.diag([1,1.45,.85,1.])); M.merge(m2,xform((x,ye+.045,zb+.085),-np.pi/2));
    # floor, tub, dash
    W=p['W']; yd=y0-.12; M.box((0,0,zb+.02),(1.0,L-.9,.03),'car_under',bottom=True); yb0=p['yr']+.02 if not p['deck'].get('van') else .0; seatz=p['seats'][1]+.0
    for sx in(-1,1): M.box((sx*(float(c['wb'](np.array(0.)))-.035),(yd+yb0)/2,(zb+c['z0'])/2+.02),(.05,yd-yb0,c['z0']-zb-.02),'car_inner')
    M.box((0,(yd+yb0)/2,zb+.06),(1.5,yd-yb0,.04),'car_inner'); M.box((0,yb0-.03,(zb+c['z0'])/2),(1.5,.06,c['z0']-zb),'car_inner')
    if not dk.get('van'): M.box((0,(yb0+y1)/2+.05,c['z0']+.012),(1.46,abs(yb0-y1)-.0,.025),'car_inner')
    zd=c['z0']+.0; yq=yd-.02; prof=np.array([(yq+.05,zd-.02),(yq-.22,zd+.012),(yq-.38,zd-.005),(yq-.43,zd-.05),(yq-.42,zd-.16),(yq-.34,zd-.26),(yq-.30,zd-.40)]); w=float(c['wb'](np.array(.7)))-.05; xx=np.linspace(-w,w,9); G=np.stack([np.c_[xx,np.full(9,a)-.0,np.full(9,b)+.012*np.exp(-((xx+.36)/.18)**2)] for a,b in prof]); M.grid(G,'car_inner',flip=True)
    M.box((0,yq-.36,zd-.30),(.24,.5,.35),'car_inner'); M.quad((-.09,yq-.432,zd-.10),(.13,yq-.432,zd-.10),(.13,yq-.418,zd+.03),(-.09,yq-.418,zd+.03),'car_dash' if on else 'car_gloss'); M.quad((-.50,yq-.425,zd-.055),(-.24,yq-.425,zd-.055),(-.24,yq-.40,zd+.012),(-.50,yq-.40,zd+.012),'car_dash_w' if on else 'car_gloss')
    ys,zs,yr=p['seats']; _torus(M,(-.37,ys+.50,zs+.42),.178,.015,'car_seat',-.42); M.box((-.37,ys+.53,zs+.415),(.12,.05,.09),'car_seat'); M.tube([(-.37,ys+.52,zs+.41),(-.37,ys+.80,zs+.30)],.03,'car_seat',8); M.tube([(-.53,ys+.505,zs+.42),(-.21,ys+.505,zs+.42)],.014,'car_seat',6)
    seat(M,-.37,ys,zs); seat(M,.37,ys,zs); person(M,-.37,ys-.08,zs+.06,7,hands=True);
    if kind in('sedan','suv'): person(M,.37,ys-.10,zs+.06,12)
    if yr is not None:
        blob(M,(0,yr,zs+.01),(1.30,.52,.18),'car_seat',(.35,.35),(8,24),(.10,0,0)); blob(M,(0,yr-.33,zs+.31),(1.28,.16,.66),'car_seat',(.35,.35),(8,24),(.36,0,0))
        for x in(-.38,.38): blob(M,(x,yr-.45,zs+.685),(.26,.10,.16),'car_seat',(.5,.6),(6,12),(.3,0,0))
        if kind=='taxi': person(M,.36,yr-.06,zs+.07,3)
    q=S.ray((0,y0+.4,zt-.13),(0,-1,0),2.)[0]; blob(M,(0,q[1]-.05,q[2]-.02),(.23,.035,.065),'car_gloss',(.5,.5),(6,14)) # inner mirror
    if kind=='suv': # roof rails
        for sx in(-1,1):
            yy=np.linspace(.12,-1.62,14); pt=S.ray(np.c_[np.full(14,.585),yy,np.full(14,2.2)],(0,0,-1),1.5); h=.045*np.minimum(1,np.minimum(np.arange(14),13-np.arange(14))/1.2); M.tube(np.c_[pt[:,0]*sx,pt[:,1],pt[:,2]+h+.004],.0135,'car_satin',8)
    if kind=='van':
        M.box((0,.02,1.2),(1.74,.03,1.45),'car_inner')
        q=S.ray((1.4,-.3,1.02),(-1,0,0),1.2)[0]
        for sx in(-1,1): M.box((sx*(q[0]-.001),-1.40,1.02),(.012,.88,.022),'car_trim')
    if kind=='taxi': _taxisign(M,S.ray((0,-.02,2.4),(0,0,-1),2.)[0][2])
    if wheels:
        w=wheel(R,p['tw'],rim)
        for x,y,z,r,fl in hubs(kind): M.merge(w,xform((x,y,z),np.pi if fl else 0,1.,.37*y))
    return M
def _taxisign(M,z):
    Q=rrect(.62,.15,.05,4); M.prism(rrect(.56,.10,.04,4),z-.01,z+.025,'car_gloss','car_gloss'); s=Mesh(); R=[np.c_[Q*k,np.full(len(Q),h)] for k,h in((1.,.0),(1.02,.03),(.97,.105),(.90,.135))]; s.loft(R,'car_taxi_w',smooth=True,capmat='car_taxi_w'); M.merge(s,xform((0,-.02,z+.025)))
    for sx in(-1,1): M.box((sx*.18,-.02,z+.085),(.014,.156,.115),'car_gloss')
    M.box((0,-.02,z+.02),(.64,.165,.012),'car_trim'); M.quad((-.045,-.098,z+.05),(.045,-.098,z+.05),(.045,-.096,z+.12),(-.045,-.096,z+.12),'car_taxi_g'); M.light((0,-.02,z+.22),(1,.78,.42),2.2,.10,(0,0,1),None,8.)
SPEC=dict(sedan=_sedan,taxi=_sedan,hatch=_hatch,suv=_suv,van=_van)
def hubs(kind):
    """wheel hub positions: list of (x,y,z,radius,flip). flip True = turn the wheel by pi about z (left side)"""
    if kind=='bus': return [(s*1.08,y,.485,.485,s<0) for y in(3.35,-2.95) for s in(1,-1)]
    if kind=='truck': return [(s*.86,1.95,.40,.40,s<0) for s in(1,-1)]+[(s*.83,-1.75,.40,.40,s<0) for s in(1,-1)]
    if kind=='scooter': return [(0,.62,.235,.235,False),(0,-.62,.235,.235,False)]
    p=SPEC[kind](); return [(s*p['tx'],y,p['R'],p['R'],s<0) for y in(p['yf'],p['yr']) for s in(1,-1)]
def sedan(lights=1,brake=0,wheels=True,indicator=0): return build(_sedan(),'sedan',lights,brake,wheels,indicator)
def hatch(lights=1,brake=0,wheels=True,indicator=0): return build(_hatch(),'hatch',lights,brake,wheels,indicator,rim=1)
def suv(lights=1,brake=0,wheels=True,indicator=0): return build(_suv(),'suv',lights,brake,wheels,indicator,rim=2,trim='car_satin')
def taxi(lights=1,brake=0,wheels=True,indicator=0): return build(_sedan(),'taxi',lights,brake,wheels,indicator,plate='car_plate_y',rim=1)
def van(lights=1,brake=0,wheels=True,indicator=0): return build(_van(),'van',lights,brake,wheels,indicator,rim=1)
# ---------------------------------------------------------------- box shaped vehicles
MT.mat('car_dest',type='sign',ecol=(1.,.46,.08),emit=9.,p=(41,0),wet=False); MT.mat('car_buslamp',type='emit',ecol=(1.,.92,.78),emit=14.,nee=True,wet=False); MT.mat('car_tarp',col=(.055,.07,.085),rough=.5,vary=.4)
def boxshell(W,y0,y1,z0,z1,kside=.10,ktop=.18,kend=.22,bow=.10,rake=.0,rrake=0.,tum=.02,res=.16,zr=None):
    """rounded coach body: W half width, y0..y1, z0..z1, bow = plan curvature of the front, rake = front lean"""
    def f(P):
        x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; a=x-(W-tum*np.maximum(z-1.1,0)-.03*np.maximum(.7-z,0)); t=z-(z1-.035*(x/W)**2); zf=np.maximum(z-(zr or 1.0),0); fr=y-(y1-bow*(x/W)**2.6-rake*zf-.10*zf**2*(rake>0)-.05*np.maximum(.55-z,0)); rr=-y-(-y0-.04*(x/W)**3-rrake*zf)
        g=smax(smax(a,fr,kend),rr,.16); return smax(smax(g,t,ktop),z0-z,.05)
    L=y1-y0; S=Shell(f); halfbox(S,np.linspace(0,1,int(W/res)+1),np.linspace(0,1,int(L/res)+1),np.linspace(0,1,int((z1-z0)/res)+1),lambda a,b,c:np.c_[a*W,y0+b*L,z0+c*(z1-z0)]); S.v=S.proj(S.v,8); S.weld(); return S
def _rail(M,x0,x1,y0,y1,z,mat,h=.03,d=.012): M.box(((x0+x1)/2,(y0+y1)/2,z),(abs(x1-x0)+d,abs(y1-y0)+d,h),mat)
def bus(lights=1,brake=0,wheels=True,indicator=0,seed=3,passengers=17):
    """12 m low floor city bus, lit saloon, doors on the right (+x)"""
    M=Mesh(); W=1.27; on=bool(lights); r=np.random.default_rng(seed); R=.485; Ra=.56
    for sx in(1,-1):
        S=boxshell(W,-6.,6.,.30,3.02,bow=.16,rake=.02,tum=.012,res=.20,ktop=.26,kend=.34); H=Mesh(); sq=lambda fn:(lambda q:np.maximum(fn(q[:,1],q[:,2]),.9-np.abs(q[:,0])))
        for y in(3.35,-2.95): S.region(lambda q:np.maximum(np.hypot(q[:,1]-y,q[:,2]-R)-Ra,.6-np.abs(q[:,0])),ARCH,.05)
        S.region(lambda q:np.where(q[:,2]<1.,q[:,2]-.46,1.),TRIM,.12,[BODY])
        band=P2([(5.30,1.02),(5.30,2.50),(-5.55,2.50),(-5.62,2.42),(-5.62,1.38),(-5.40,1.22),(-4.3,1.02)],.08); S.region(sq(band),DLO,.08,[BODY])
        dr=[(4.02,5.18),(-.62,.62)] if sx>0 else []
        for a,b in dr:
            S.region(sq(P2([(a,.36),(b,.36),(b,2.56),(a,2.56)],.05)),DLO,.06,[BODY,TRIM,DLO]); m=(a+b)/2
            for u,v in((a+.045,m-.022),(m+.022,b-.045)): S.region(sq(P2([(u,.47),(v,.47),(v,2.46),(u,2.46)],.05)),GLSD,.05,[DLO])
            S.gap(lambda q:q[:,1]-m,mask=lambda q:(q[:,2]>.36)&(q[:,2]<2.56)&(np.abs(q[:,1]-m)<.1)&(np.abs(q[:,0])>.9),w=.006,only=[DLO])
        ed=[5.24,3.98,2.55,1.12,-.30,-1.72,-3.14,-4.36,-5.50]
        for a,b in zip(ed[:-1],ed[1:]):
            if any(min(a,q[1])-max(b,q[0])>.05 for q in dr):
                if any(b<q[0]-.25<a for q in dr): a=[q[0] for q in dr if b<q[0]-.25<a][0]-.05
                elif any(b<q[1]+.25<a for q in dr): b=[q[1] for q in dr if b<q[1]+.25<a][0]+.05
                else: continue
                if any(min(a,q[1])-max(b,q[0])>.05 for q in dr): continue
            lo=1.08 if a>-4.2 else 1.42; S.region(sq(P2([(a-.035,lo),(b+.035,lo),(b+.035,2.44),(a-.035,2.44)],.06)),GLSD,.06,[DLO])
            if a-b>1.1: S.gap(lambda q:q[:,2]-2.12,mask=lambda q:(q[:,1]<a-.035)&(q[:,1]>b+.035)&(np.abs(q[:,0])>.9),w=.012,only=[GLSD],code=STRP)
        fr=lambda fn,y=4.9:(lambda q:np.where(q[:,1]>y,fn(np.abs(q[:,0]),q[:,2]),1.)); S.region(fr(P2([(-1,.98),(1.19,1.10),(1.19,2.48),(-1,2.90)],.10),5.45),FRIT,.08,[BODY,DLO]); S.region(fr(P2([(-1,1.04),(1.12,1.15),(1.12,2.40),(-1,2.44)],.09),5.45),WS,.07,[FRIT]); S.region(fr(P2([(-1,2.52),(.80,2.52),(.76,2.78),(-1,2.78)],.03),5.3),REC,.06,[FRIT,BODY])
        hl=P2([(.62,.62),(.64,.78),(1.0,.84),(1.24,.86),(1.24,.70),(1.0,.62)],.05); hd=lambda q:np.where(q[:,1]>5.3,hl(np.abs(q[:,0])+np.maximum(0,5.72-q[:,1])*.6,q[:,2]),1.); S.region(hd,HEAD,.04,[BODY]); HL=S.snap([HEAD]); S.cut(lambda q:hd(q)+.014); S.cut(lambda q:hd(q)+.026); S.mark(lambda q:np.abs(hd(q)+.02)-.006,HDRL,[HEAD])
        rr=lambda fn:(lambda q:np.where(q[:,1]<-5.6,fn(np.abs(q[:,0]),q[:,2]),1.)); S.region(rr(P2([(-1,1.55),(1.02,1.55),(1.02,2.42),(-1,2.42)],.08)),FRIT,.08,[BODY,DLO]); S.region(rr(P2([(-1,.62),(.80,.62),(.80,1.38),(-1,1.38)],.03)),INT,.08,[BODY]); tl=rr(P2([(1.0,.80),(1.0,1.42),(1.16,1.42),(1.16,.80)],.03)); S.region(tl,TAIL,.03,[BODY]); TL=S.snap([TAIL])
        for z in np.arange(.82,1.42,.10): S.cut(lambda q:q[:,2]-z-.012,lambda q:tl(q)<0); S.cut(lambda q:q[:,2]-z-.088,lambda q:tl(q)<0)
        S.cut(lambda q:tl(q)+.018); S.mark(lambda q:np.where(tl(q)<-.018,np.abs((q[:,2]-.82)%.10-.05)-.038,1.),TCEL,[TAIL])
        for y in(2.45,1.05,-.98,-1.9,-4.1,-5.0): S.gap(lambda q:q[:,1]-y,mask=lambda q:(np.abs(q[:,0])>1.)&(q[:,2]<1.02)&(np.abs(q[:,1]-y)<.3),w=.004,only=[BODY,TRIM])
        S.gap(lambda q:q[:,2]-.93,mask=lambda q:(np.abs(q[:,0])>1.)&(q[:,1]<5.2)&(q[:,1]>-5.8),w=.004,only=[BODY]); S.gap(lambda q:q[:,2]-2.62,mask=lambda q:(np.abs(q[:,0])>1.),w=.005,only=[BODY])
        decimate(S); decimate(TL); decimate(HL); S.emit(H,BODY,'car_paint'); S.emit(H,TRIM,'car_trim'); S.emit(H,GAP,'car_gap',.02,'car_gap',noface=True); S.emit(H,DLO,'car_gloss'); S.emit(H,GLSD,'car_glass',.004,'car_seal',3.); S.emit(H,STRP,'car_gloss',.0); S.emit(H,FRIT,'car_gloss',.002); S.emit(H,WS,'car_glass_ws',.003,'car_seal',3.); S.emit(H,REC,'car_glass_ws',.002,'car_seal'); S.emit(H,INT,'car_trim',.03,'car_gap'); S.emit(H,ARCH,'car_trim',.06,'car_trim',dirv=(-1,0,0),noface=True)
        HL.emit(H,0,'car_lens',.001,'car_gap'); HL.emit(H,0,'car_gloss',.10,'car_gloss'); S.emit(H,HDRL,'car_drl' if on else 'car_head_off',.02); TL.emit(H,0,'car_lens_red',.001,'car_gap'); TL.emit(H,0,'car_tailbg',.05,'car_gloss'); S.emit(H,TCEL,'car_brake' if brake else 'car_tail' if on else 'car_tail_off',.025)
        I=boxshell(W-.05,-5.93,5.90,.32,2.62,res=.6,bow=.16); I.drop(I.cen()[:,1]>4.6); ic=I.cen(); I.drop((np.abs(ic[:,0])>1.)&(ic[:,2]>.95)); I.emit(H,0,'car_busint')
        for i in range(2):
            x=.80+.20*i; q=S.ray((x,6.6,.735),(0,-1,0),1.6)[0]; m=Mesh(); a=.055; rev(m,[(a*1.4,-.05),(a*1.3,0),(a*1.1,-.01),(a*1.04,-.03)],'car_chrome',20); rev(m,[(a*1.04,-.012),(a*.7,.008),(.0005,.016)],'car_head' if on else 'car_head_off',18); H.merge(m,xform(q-np.array([0,.05,0]),np.pi/2))
        if on: H.light((.88,q[1]+.12,.735),(1.,.90,.76),220,.06,(-.02,1,-.07),26,75.); H.light((1.08,-6.14,1.1),(1.,.035,.02),9. if brake else 3.2,.08,(0,-1,-.1),78,22.)
        for z in(2.72,): # marker lamps
            for y in(-5.2,-2.4,.2,2.8): q=S.ray((1.6,y,z),(-1,0,0),1.)[0]; H.box((q[0]+.002,y,z),(.014,.09,.022),'car_marker')
            for x in(.55,.95): q=S.ray((x,-6.6,2.78),(0,1,0),1.5)[0]; H.box((x,q[1]-.002,2.78),(.09,.016,.022),'car_tail' if on else 'car_tail_off')
        # mirror arms
        q=S.ray((1.10,6.5,2.45),(0,-1,0),1.6)[0]; H.tube([q+(0,-.03,0),q+(.10,.24,.05),q+(.24,.34,-.02),q+(.26,.32,-.12)],.018,'car_gloss',8); blob(H,q+(.26,.31,-.33),(.17,.11,.40),'car_gloss',(.5,.6),(10,16))
        for y in(3.35,-2.95):
            a=np.linspace(-.2,np.pi+.2,24); G=np.stack([np.c_[np.full(24,x),y+(Ra+.004)*np.cos(a),R+(Ra+.004)*np.sin(a)] for x in(1.22,.62)]); H.grid(G,'car_under'); G=G.copy(); G[...,0]=.62; G[1,:,1:]=[y,R]; H.grid(G,'car_under')
        M.merge(H,np.diag([sx,1.,1,1]))
    # roof plant
    blob(M,(0,1.6,3.09),(1.75,2.9,.34),'car_paint',(.28,.28),(8,28)); 
    for i in range(3): M.lathe([(.27,3.255),(.27,3.275),(.24,3.278),(.02,3.27)],'car_trim',20,(0,.75+i*.85,0))
    blob(M,(0,-3.6,3.06),(1.5,2.2,.26),'car_trim',(.25,.25),(6,24)); [M.box((0,y,3.03),(.75,.75,.06),'car_trim') for y in(-1.35,4.1)]
    # destination displays
    def dest(x0,x1,y,z0,z1,n,back=False):
        a,b=((x0,y,z0),(x1,y,z0)) if not back else ((x1,y,z0),(x0,y,z0)); up=np.array([0,0,z1-z0]); a,b=np.array(a,float),np.array(b,float); a,b=b,a; M.quad(a,b,b+up,a+up,'car_dest',((0,0),(n,0),(n,1),(0,1)))
    M.box((0,5.70,2.65),(1.62,.03,.30),'car_gloss'); dest(-.70,.45,5.72,2.56,2.74,7); dest(.52,.74,5.72,2.56,2.74,1); M.box((1.215,2.0,2.29),(.02,1.0,.22),'car_gloss'); M.quad((1.228,1.60,2.21),(1.228,2.42,2.21),(1.228,2.42,2.37),(1.228,1.60,2.37),'car_dest',((0,0),(5,0),(5,1),(0,1)))
    # rear louvres, plate, bumper
    for i in range(9): M.box((0,-6.0,.70+i*.072),(1.52,.02,.022),'car_trim')
    M.box((0,-6.02,.50),(.50,.01,.12),'car_plate'); M.box((0,6.03,.50),(.50,.01,.12),'car_plate')
    for x0,s in((-.95,1),(.10,1)): M.tube([(x0+.45*0,5.93,.98),(x0+.42,5.965,1.16),(x0+.78,5.955,1.62)],[.012,.009,.007],'car_trim',6); M.tube([(x0+.78-.35,5.965,1.44),(x0+.78,5.96,1.64),(x0+.88,5.955,1.98)],.007,'car_seal',5)
    # saloon
    M.box((0,0,.34),(2.36,11.4,.05),'car_busfloor'); M.box((0,-4.3,.60),(2.36,3.2,.5),'car_busfloor'); M.box((0,-.2,2.60),(2.3,10.9,.03),'car_busint',bottom=True)
    for sx in(-1,1):
        M.box((sx*.62,-.2,2.565),(.16,10.2,.02),'car_buslamp' if on else 'car_busint',bottom=True); M.tube([(sx*.55,-5.,2.30),(sx*.55,4.,2.30)],.016,'car_buspole',6); M.box((sx*1.08,-.2,2.50),(.22,10.4,.16),'car_busint')
        for y in np.arange(-3.6,3.2,.34): M.box((sx*.55,y,2.20),(.02,.09,.15),'car_seat')
    if on:
        for y in(-3.9,-.6,2.7): M.light((0,y,2.42),(1.,.90,.74),7.,.12,(0,0,-1),None,11.)
    people=[]
    for i,y in enumerate(np.arange(-5.0,2.9,.80)):
        fl=.88 if y<-2.7 else .40
        for sx in(-1,1):
            if sx>0 and -1.1<y<1.1: continue
            for dx in(.62,1.0):
                x=sx*dx; blob(M,(x,y,fl+.42),(.38,.42,.08),'car_busseat',(.5,.5),(4,10)); blob(M,(x,y-.22,fl+.76),(.38,.06,.64),'car_busseat',(.5,.5),(6,10),(.12,0,0)); people.append((x,y-.04,fl+.45))
            M.tube([(sx*.42,y-.24,fl+.0),(sx*.42,y-.24,2.30)],.015,'car_buspole',6) if i%2==0 else M.box((sx*.8,y-.20,fl+.2),(.5,.05,.4),'car_busint')
    for i in r.permutation(len(people))[:passengers]: x,y,z=people[i]; person(M,x,y,z,int(r.integers(99)),scale=.95)
    for i in range(4): # standing
        x,y=r.uniform(-.25,.35),r.uniform(-1.4,1.8); m=Mesh(); person(m,0,0,0,int(r.integers(99))); s=Mesh(); cl='car_cloth' if i%2 else 'car_cloth2'; blob(s,(0,0,1.18),(.42,.26,.62),cl,(.7,.8),(8,12)); blob(s,(0,.01,1.62),(.16,.20,.24),'car_skin',(1,1),(7,10)); blob(s,(0,-.02,1.65),(.185,.20,.22),'car_hair',(1,1),(7,10)); [s.tube([(q*.10,0,.05),(q*.10,0,.92)],.07,'car_cloth',7) for q in(-1,1)]; s.tube([(.20,0,1.40),(.27,.10,1.62),(.25,.12,1.92)],[.05,.04,.035],cl,6); M.merge(s,xform((x,y,.37),r.uniform(0,6)))
    M.box((-.62,4.55,.75),(1.1,.05,.8),'car_busint'); M.box((-.10,5.0,.9),(.05,.9,1.1),'car_busint'); seat(M,-.62,4.95,.80); person(M,-.62,4.90,.86,7,hands=True); _torus(M,(-.62,5.42,1.24),.22,.016,'car_seat',-.95); blob(M,(-.3,5.72,1.02),(1.7,.42,.30),'car_inner',(.4,.4),(6,16)); M.box((-.62,5.55,1.17),(.36,.03,.12),'car_dash_w' if on else 'car_gloss',bottom=True)
    M.box((0,0,.31),(1.1,11.,.06),'car_under',bottom=True)
    if wheels:
        w=wheel(.485,.29,3,'car_satin')
        for x,y,z,R_,fl in hubs('bus'): M.merge(w,xform((x,y,z),np.pi if fl else 0,1.,.3*y))
    return M
def _ledpanel(M,x,y,z,w,h,mat,nx,nz,lens='car_lens_red'):
    """rear lamp unit facing -y: dark bucket, grid of small LEDs, coloured lens in front"""
    M.box((x,y+.014,z),(w+.014,.020,h+.014),'car_gloss',bottom=True); dx,dz=w/nx,h/nz
    for i in range(nx):
        for j in range(nz): cx,cz=x-w/2+(i+.5)*dx,z-h/2+(j+.5)*dz; a=np.arange(8)/8*2*np.pi; r=min(dx,dz)*.36; M.add(np.c_[cx+r*np.cos(a),np.full(8,y+.001),cz+r*np.sin(a)],[(0,k,k+1) for k in range(1,7)],mat)
    M.quad((x-w/2,y-.010,z-h/2),(x+w/2,y-.010,z-h/2),(x+w/2,y-.010,z+h/2),(x-w/2,y-.010,z+h/2),lens); M.box((x,y-.004,z+h/2+.004),(w+.014,.018,.008),'car_gloss',bottom=True); M.box((x,y-.004,z-h/2-.004),(w+.014,.018,.008),'car_gloss',bottom=True)
def truck(lights=1,brake=0,wheels=True,indicator=0):
    """6.2 m cab-over box truck"""
    M=Mesh(); on=bool(lights); W=.985; R=.40; Ra=.46; H=Mesh(); S=boxshell(W,1.05,3.05,.42,2.28,bow=.15,rake=.16,tum=.07,res=.10,zr=1.22,ktop=.20,kend=.26,rrake=.0); sd=lambda fn:(lambda q:np.maximum(fn(q[:,1],q[:,2]),.7-np.abs(q[:,0]))); fr=lambda fn,y=2.45:(lambda q:np.where(q[:,1]>y,fn(np.abs(q[:,0]),q[:,2]),1.))
    S.region(lambda q:np.maximum(np.hypot(q[:,1]-1.95,q[:,2]-R)-Ra-.05,.6-np.abs(q[:,0])),CLAD,.04); S.region(lambda q:np.maximum(np.hypot(q[:,1]-1.95,q[:,2]-R)-Ra,.6-np.abs(q[:,0])),ARCH,.04); S.region(lambda q:np.where(q[:,1]>2.4,q[:,2]-.72,1.),TRIM,.06,[BODY])
    S.region(sd(P2([(1.45,1.33),(1.45,2.02),(2.36,2.02),(2.62,1.40),(2.60,1.27)],.05)),DLO,.04,[BODY]); S.region(sd(P2([(1.48,1.36),(1.48,1.99),(2.34,1.99),(2.585,1.40),(2.57,1.30)],.04)),GLS,.04,[DLO]); S.region(fr(P2([(-1,1.30),(.86,1.32),(.78,2.05),(-1,2.09)],.07),2.3),FRIT,.05,[BODY]); S.region(fr(P2([(-1,1.34),(.825,1.355),(.745,2.01),(-1,2.045)],.06),2.3),WS,.05,[FRIT])
    S.gap(sd(P2([(1.33,.95),(1.33,2.10),(2.40,2.10),(2.74,1.40),(2.72,.96),(2.48,.90),(2.40,.60),(1.6,.60)],.06)),only=[BODY],mask=lambda q:np.abs(q[:,0])>.7)
    S.region(fr(P2([(-1,.80),(.50,.80),(.56,1.02),(-1,1.02)],.03)),GRL,.04,[BODY]); hl=P2([(.60,.78),(.62,.98),(.90,1.02),(1.12,1.04),(1.12,.86),(.98,.78)],.04); hd=lambda q:np.where(q[:,1]>2.4,hl(np.abs(q[:,0])+np.maximum(0,2.78-q[:,1])*.7,q[:,2]),1.); S.region(hd,HEAD,.03,[BODY]); HL=S.snap([HEAD]); S.region(fr(P2([(-1,.50),(.55,.50),(.55,.64),(-1,.64)],.02)),INT,.05,[TRIM])
    for lv in(.012,.022): S.cut(lambda q:hd(q)+lv)
    S.mark(lambda q:np.abs(hd(q)+.017)-.005,HDRL,[HEAD])
    decimate(S); decimate(HL); S.emit(H,BODY,'car_paint'); S.emit(H,TRIM,'car_trim',-.01,'car_trim'); S.emit(H,CLAD,'car_trim',-.012,'car_trim'); S.emit(H,GAP,'car_gap',.018,'car_gap',noface=True); S.emit(H,DLO,'car_gloss',.002); S.emit(H,GLS,'car_glass',.006,'car_seal',3.); S.emit(H,FRIT,'car_gloss',.002); S.emit(H,WS,'car_glass_ws',.003,None,3.); S.emit(H,GRL,'car_gap',.05,'car_trim'); S.emit(H,INT,'car_gap',.05,'car_trim'); S.emit(H,ARCH,'car_trim',.05,'car_trim',dirv=(-1,0,0),noface=True)
    HL.emit(H,0,'car_lens',.001,'car_gap'); HL.emit(H,0,'car_headbg',.09,'car_gloss'); S.emit(H,HDRL,'car_ind' if indicator else 'car_drl' if on else 'car_head_off',.015)
    I=boxshell(W-.04,1.09,3.0,.5,2.24,bow=.15,rake=.16,tum=.07,res=.3,zr=1.22); I.drop((I.cen()[:,2]>1.25)&((I.cen()[:,1]>2.3)|((np.abs(I.cen()[:,0])>.7)&(I.cen()[:,2]<2.05)))); I.emit(H,0,'car_inner')
    q=S.ray((.76,3.6,.90),(0,-1,0),1.6)[0]; m=Mesh(); a=.062; rev(m,[(a*1.35,-.05),(a*1.25,0),(a*1.1,-.012),(a*1.04,-.03)],'car_chrome',22); rev(m,[(a*1.04,-.012),(a*.7,.008),(.0005,.016)],'car_head' if on else 'car_head_off',18); H.merge(m,xform(q-np.array([0,.045,0]),np.pi/2))
    if on: H.light((q[0],q[1]+.08,q[2]),(1.,.90,.76),220,.055,(-.02,1,-.08),26,75.); H.light((.86,-3.30,.80),(1.,.035,.02),9. if brake else 3.2,.07,(0,-1,-.1),78,22.)
    for z in np.linspace(.84,.98,4): n=8; xx=np.linspace(0,.50,n); p=S.ray(np.c_[xx,np.full(n,3.6),np.full(n,z)],(0,-1,0),1.6); G=np.stack([np.c_[p[:,0],p[:,1]+u,p[:,2]+w] for u,w in((-.01,.01),(-.05,.012),(-.05,-.012),(-.01,-.01))],1); H.grid(G,'car_paint',None,False,True)
    p=S.ray((1.5,2.60,1.62),(-1,0,0),1.4)[0]; H.tube([p+(-.02,.02,.30),p+(.14,.06,.32),p+(.22,.06,.20),p+(.22,.06,-.18),p+(.10,.04,-.28),p+(0,.03,-.27)],.012,'car_trim',7); blob(H,p+(.23,.04,.02),(.19,.09,.36),'car_gloss',(.45,.5),(10,16)); H.quad(p+(.15,-.012,-.13),p+(.31,-.012,-.13),p+(.31,-.012,.17),p+(.15,-.012,.17),'car_chrome'); a=S.ray(np.c_[np.full(4,1.3),np.linspace(1.42,1.60,4),np.full(4,1.18)],(-1,0,0),1.)+(.018,0,0); H.tube(a,.013,'car_trim',7); H.box((.93,1.55,.52),(.12,.42,.04),'car_trim')
    a=np.linspace(-.2,np.pi+.2,22); G=np.stack([np.c_[np.full(22,x),1.95+(Ra+.003)*np.cos(a),R+(Ra+.003)*np.sin(a)] for x in(.95,.5)]); H.grid(G,'car_under')
    # cargo box
    y0,y1,z0,z1=-3.22,.92,.98,3.10; bw=1.09; yc=(y0+y1)/2; H.box((bw/2,yc,(z0+z1)/2),(bw-.02,y1-y0-.02,z1-z0-.02),'car_box',0.,'car_box',)
    for y in(y0+.03,y1-.03): H.box((bw-.02,y,(z0+z1)/2),(.075,.075,z1-z0+.02),'car_satin',0.,'car_satin')
    for z in(z0+.03,z1-.02): H.box((bw-.02,yc,z),(.075,y1-y0+.02,.085),'car_satin',0.,'car_satin',bottom=True); H.box((bw/2,y0+.02,z),(bw,.075,.085),'car_satin',0.,'car_satin',bottom=True); H.box((bw/2,y1-.02,z),(bw,.075,.085),'car_satin',0.,'car_satin',bottom=True)
    for y in np.arange(y0+.34,y1-.1,.305): H.box((bw-.008,y,(z0+z1)/2),(.016,.05,z1-z0-.12),'car_box',0.,'car_box')
    for z in np.arange(z0+.14,z1-.1,.24): H.box((bw/2,y0-.001,z),(bw-.10,.03,.225),'car_box',0.,'car_box',bottom=True)
    for x in(.35,): H.box((x,y0-.03,(z0+z1)/2),(.028,.03,z1-z0-.2),'car_satin',0.,'car_satin'); H.box((x+.05,y0-.045,1.55),(.16,.03,.04),'car_satin',0.,'car_satin')
    for y in(y0+.25,-1.5,y1-.25): H.box((bw+.022,y,z0+.03),(.012,.10,.03),'car_marker'); 
    H.box((bw-.16,y0-.025,z1-.02),(.10,.014,.03),'car_tail' if on else 'car_tail_off'); H.box((bw-.16,y1+.025,z1-.02),(.10,.014,.03),'car_marker')
    for i,y in enumerate(np.arange(y0+.2,y1-.1,.40)): H.box((bw+.0195,y,z0+.03),(.004,.18,.045),'car_reflector' if i%2 else 'car_plate')
    # chassis
    H.box((.40,-1.0,.84),(.08,4.3,.18),'car_under',0.,'car_under',bottom=True); H.box((bw/2,y0+.12,.62),(bw-.1,.10,.11),'car_trim',0.,'car_trim',bottom=True); H.box((.42,y0+.12,.75),(.08,.08,.3),'car_trim')
    H.box((.84,y0-.0,.80),(.34,.07,.13),'car_gloss',0.,'car_gloss',bottom=True); _ledpanel(H,.93,y0-.040,.80,.13,.10,'car_brake' if brake or on else 'car_tail_off',5,4); _ledpanel(H,.80,y0-.040,.80,.10,.10,'car_ind' if indicator else 'car_ind_off',3,3,'car_lens_amber'); _ledpanel(H,.715,y0-.040,.80,.05,.10,'car_head_off',1,2,'car_lens')
    for z in(.55,.75): H.box((1.0,-.35,z),(.03,1.7,.08),'car_satin',0.,'car_satin',bottom=True)
    for y in(-1.1,.4): H.box((.97,y,.72),(.04,.05,.45),'car_trim')
    a=np.linspace(.25,np.pi-.25,16); G=np.stack([np.c_[np.full(16,x),-1.75+.47*np.cos(a),R+.47*np.sin(a)] for x in(1.03,.60)]); H.grid(G,'car_trim'); H.box((.80,-2.30,.42),(.40,.012,.42),'car_rubber'); H.box((.35,-1.75,R),(.7,.14,.14),'car_under')
    M.merge(H); M.merge(H,np.diag([-1.,1,1,1])); M.box((0,y0-.03,.80),(.42,.012,.12),'car_plate'); M.box((0,3.10,.57),(.42,.012,.10),'car_plate'); blob(M,(0,1.62,2.42),(1.55,1.05,.55),'car_paint',(.45,.5),(12,24),(-.18,0,0)); M.box((0,2.0,.62),(1.0,2.1,.1),'car_under',bottom=True)
    M.tube([(-.72,-.55,.62),(-.72,.55,.62)],.25,'car_satin',20); blob(M,(-.72,.35,.62),(.56,.05,.56),'car_trim',(.9,.9),(6,14))
    ys,zs=1.72,1.12; seat(M,-.45,ys,zs,rec=-.20); seat(M,.45,ys,zs,rec=-.20); person(M,-.45,ys-.06,zs+.06,7,hands=True); blob(M,(0,2.60,1.22),(1.7,.50,.30),'car_inner',(.4,.4),(6,18)); _torus(M,(-.45,2.24,1.46),.20,.015,'car_seat',-.85); M.box((-.45,2.40,1.36),(.30,.04,.09),'car_dash_w' if on else 'car_gloss')
    for x0,x1 in((-.68,-.08),(.04,.64)): n=7; xx=np.linspace(x0,x1,n); b=S.ray(np.c_[xx,np.full(n,3.7),np.full(n,1.385)],(0,-1,0),1.6)+(0,.012,.004); M.tube(b,.007,'car_seal',5); M.tube([(x0-.04,b[0,1]+.02,1.30),b[n//2]+(0,.012,.006)],.009,'car_trim',5)
    if wheels:
        w=wheel(.40,.225,3,'car_satin')
        for x,y,z,R_,fl in hubs('truck'):
            M.merge(w,xform((x,y,z),np.pi if fl else 0,1.,.4*y))
            if y<0: M.merge(w,xform((x*.70,y,z),0 if fl else np.pi))
    return M
def _hoop(M,ps,r,mat,k=8): M.tube(np.array(ps,float),r,mat,k)
def scooter(lights=1,brake=0,wheels=True,indicator=0,cape='car_cape',seed=4):
    """step-through scooter, rider in a rain cape and helmet, top box"""
    M=Mesh(); on=bool(lights); r=np.random.default_rng(seed); cs=lambda *p:CubicSpline(np.linspace(0,1,len(p)),np.array(p,float))(np.linspace(0,1,14))
    # front: fork, fender, leg shield, headset
    for s in(-1,1): M.tube([(s*.075,.62,.235),(s*.075,.54,.52),(s*.04,.50,.66)],.017,'car_satin',8)
    a=np.linspace(.35,2.6,12); G=np.stack([np.c_[np.full(12,x),.62+(.275-abs(x)*.25)*np.cos(a),.235+(.275-abs(x)*.25)*np.sin(a)] for x in(-.075,-.055,0,.055,.075)]); M.grid(G,'car_paint')
    zz=np.linspace(.30,.98,10); xx=np.linspace(-1,1,13); G=np.stack([np.c_[xx*(.20+.09*np.sin((z-.3)/.68*np.pi*.8)),.46-(z-.3)*.12-.10*np.abs(xx)**2.2+.03,np.full(13,z)] for z in zz]); M.grid(G,'car_paint',flip=True); G2=G.copy(); G2[...,1]-=.035; M.grid(G2,'car_trim')
    blob(M,(0,.425,1.03),(.30,.20,.20),'car_paint',(.7,.7),(10,18),(.25,0,0)); M.tube(cs((-.34,.30,1.09),(-.20,.36,1.08),(0,.40,1.07),(.20,.36,1.08),(.34,.30,1.09)),.013,'car_trim',8)
    for s in(-1,1):
        M.tube([(s*.25,.335,1.085),(s*.36,.29,1.092)],.019,'car_rubber',8); M.tube([(s*.22,.36,1.08),(s*.27,.33,1.22),(s*.30,.33,1.28)],.006,'car_trim',6); blob(M,(s*.31,.335,1.33),(.13,.035,.085),'car_gloss',(.7,.7),(8,12)); M.box((s*.31,.316,1.33),(.10,.004,.06),'car_chrome'); M.tube([(s*.22,.38,1.075),(s*.35,.36,1.08)],.006,'car_satin',5); blob(M,(s*.21,.47,.80),(.05,.05,.09),'car_ind' if indicator else 'car_lens_amber',(1,1),(6,8))
    m=Mesh(); rev(m,[(.070,-.03),(.074,.0),(.068,.004),(.062,-.01)],'car_chrome',22); rev(m,[(.062,-.006),(.04,.010),(.0005,.018)],'car_head' if on else 'car_head_off',20); M.merge(m,xform((0,.530,1.02),np.pi/2)); 
    if on: M.light((0,.62,1.02),(1.,.90,.76),150,.05,(0,1,-.10),26,60.)
    # floor board, body, seat
    M.box((0,.18,.30),(.34,.46,.055),'car_trim',0.,'car_rubber',bottom=True); [M.box((x,.18,.331),(.018,.42,.006),'car_trim') for x in(-.12,-.06,0,.06,.12)]
    yy=np.linspace(-.02,-.93,14); hw=np.interp(yy,[-.93,-.75,-.45,-.15,-.02],[.055,.13,.175,.165,.13]); zt=np.interp(yy,[-.93,-.6,-.3,-.02],[.80,.76,.71,.66]); zb=np.interp(yy,[-.93,-.62,-.35,-.02],[.70,.52,.33,.30]); th=np.linspace(0,2*np.pi,20,endpoint=False); pw=lambda q,e:np.sign(q)*np.abs(q)**e
    G=np.stack([np.c_[h*pw(np.cos(th),.7),np.full(20,y),(a_+b)/2+(a_-b)/2*pw(np.sin(th),.75)] for y,h,a_,b in zip(yy,hw,zt,zb)]); M.grid(G,'car_paint',None,True,True); M.add(G[0],[(0,i,i+1) for i in range(1,19)],'car_paint'); M.add(G[-1],[(0,i,i+1) for i in range(1,19)],'car_paint')
    blob(M,(0,-.38,.775),(.30,.74,.115),'car_seat',(.5,.6),(10,22),(.05,0,0)); M.tube([(-.13,-.72,.80),(-.15,-.90,.86),(0,-.95,.87),(.15,-.90,.86),(.13,-.72,.80)],.012,'car_satin',8)
    blob(M,(0,-.96,1.05),(.40,.36,.34),'car_paint',(.45,.45),(12,20)); M.box((0,-.96,1.045),(.404,.362,.014),'car_gap')
    # rear lamp, plate, engine, exhaust, stand
    blob(M,(0,-.945,.755),(.18,.06,.07),'car_lens_red',(.6,.6),(8,14)); M.box((0,-.955,.755),(.12,.012,.03),'car_brake' if brake else 'car_tail' if on else 'car_tail_off'); M.box((0,-.97,.58),(.19,.006,.12),'car_plate'); M.box((0,-.955,.60),(.04,.03,.18),'car_trim')
    if on: M.light((0,-1.05,.755),(1.,.035,.02),9. if brake else 2.6,.05,(0,-1,-.1),78,18.)
    for s in(-1,1): blob(M,(s*.16,-.88,.70),(.05,.05,.05),'car_ind' if indicator else 'car_lens_amber',(1,1),(6,8))
    blob(M,(-.13,-.52,.27),(.13,.40,.20),'car_satin',(.6,.6),(8,14)); M.tube([(.13,-.30,.22),(.15,-.52,.23),(.155,-.88,.30)],[.02,.048,.045],'car_trim',12); M.box((.175,-.62,.27),(.02,.30,.06),'car_satin'); a=np.linspace(.5,2.5,10); G=np.stack([np.c_[np.full(10,x),-.62+.275*np.cos(a),.235+.275*np.sin(a)] for x in(-.07,.07)]); M.grid(G,'car_trim'); M.tube([(.12,-.62,.24),(.14,-.72,.58)],.022,'car_satin',8)
    # rider
    for s in(-1,1): M.tube(cs((s*.10,-.30,.86),(s*.16,.02,.84),(s*.165,.16,.62),(s*.13,.14,.38)),np.linspace(.085,.055,14),'car_cloth',9); blob(M,(s*.13,.20,.375),(.10,.27,.11),'car_rubber',(.7,.7),(7,12))
    hz=1.55; blob(M,(0,-.14,hz),(.255,.30,.27),'car_gloss',(.95,.95),(14,20),(-.12,0,0)); blob(M,(0,-.06,hz-.015),(.235,.22,.15),'car_glass_dark',(.8,.9),(8,16)); blob(M,(0,-.09,hz-.03),(.18,.20,.19),'car_skin',(1,1),(8,12))
    # cape: rings from the neck to the hem, reaching over the handlebar and the seat
    k=72; T=np.linspace(0,2*np.pi,k,endpoint=False); n=22; G=np.zeros((n,k,3)); ph=r.uniform(0,6,4)
    for i in range(n):
        u=i/(n-1); sh=np.sqrt(np.clip(1-(1-min(u/.24,1))**2,0,1)); c_,s_=np.cos(T),np.sin(T); fr_=np.maximum(s_,0); bk=np.maximum(-s_,0); rx=.085+.165*sh+.12*u**1.2; ry=.085+.07*sh+.23*u*bk+.42*np.clip(u*1.35,0,1)**1.15*fr_; z=1.46-.10*(u/.24)**2*(u<.24)-(u>=.24)*(.10+(u-.24)*.86); z=z+fr_**1.5*np.clip(u-.12,0,1)*(.44-.22*np.abs(c_)); drop=.05*np.sin(3*T+ph[0])*u
        fold=(.020*np.sin(9*T+ph[1]+1.5*u)+.013*np.sin(16*T+ph[2]-2*u)+.010*np.sin(5*T+ph[3]))*np.clip(u-.2,0,1)*1.9; G[i]=np.c_[c_*(rx+fold),s_*(ry+fold)-.13,z-drop]
    M.grid(G,cape,None,True,True,flip=True); M.tube([(.09*np.cos(t),-.13+.09*np.sin(t),1.455) for t in np.linspace(0,2*np.pi,16)],.022,cape,7)
    for s in(-1,1): M.tube([(s*.22,.05,1.12),(s*.27,.20,1.10),(s*.31,.31,1.10)],[.05,.045,.04],cape,8); blob(M,(s*.31,.315,1.095),(.085,.09,.075),'car_rubber',(.9,.9),(6,10))
    if wheels:
        for x,y,z,R_,fl in hubs('scooter'): M.merge(scooter_wheel(),xform((x,y,z)))
    return M
def scooter_wheel(radius=.235):
    m=Mesh(); R=radius; rev(m,[(R*.66,-.042),(R*.82,-.052),(R*.95,-.040),(R,-.012),(R,.012),(R*.95,.040),(R*.82,.052),(R*.66,.042)],'car_rubber',40); rev(m,[(R*.66,-.042),(R*.60,-.03),(R*.58,0),(R*.60,.03),(R*.66,.042)],'car_rim',32)
    for i in range(5): a=i/5*2*np.pi; m.tube([(0,.03*np.cos(a),.03*np.sin(a)),(0,R*.62*np.cos(a+.25),R*.62*np.sin(a+.25))],[.018,.013],'car_rim',6)
    m.tube([(-.055,0,0),(.055,0,0)],.032,'car_satin',14); rev(m,[(.085,.045),(.085,.049),(.05,.049),(.05,.045)],'car_disc',24); return m
# ---------------------------------------------------------------- cheap versions
def _disc(M,x,y,z,r,mat,k=12): a=np.arange(k)/k*2*np.pi; M.add(np.c_[np.full(k,x),y+r*np.cos(a),z+r*np.sin(a)],[(0,i,i+1) for i in range(1,k-1)],mat)
def lod(name='sedan',lights=1,brake=0):
    """under 1500 triangles, same size, same lamp positions"""
    M=Mesh(); H=Mesh(); on=bool(lights); tl='car_brake' if brake else 'car_tail' if on else 'car_tail_off'; hdm='car_drl' if on else 'car_head_off'
    if name=='scooter':
        for y in(.62,-.62): M.tube([(-.04,y,.235),(.04,y,.235)],.235,'car_rubber',12)
        blob(M,(0,-.45,.55),(.32,.95,.5),'car_paint',(.7,.7),(6,10)); blob(M,(0,.45,.65),(.42,.16,.75),'car_paint',(.7,.7),(6,8)); blob(M,(0,-.95,1.05),(.40,.34,.34),'car_paint',(.4,.4),(4,8)); blob(M,(0,-.10,1.05),(.62,.80,.80),'car_cape',(1,1),(8,12),(0,0,0),-.35); blob(M,(0,-.14,1.55),(.25,.30,.27),'car_gloss',(1,1),(6,10)); blob(M,(0,.53,1.02),(.13,.04,.13),hdm,(1,1),(4,8)); M.box((0,-.965,.755),(.14,.02,.05),tl)
        if on: M.light((0,.62,1.02),(1.,.90,.76),150,.05,(0,1,-.10),26,60.); M.light((0,-1.05,.755),(1.,.035,.02),9. if brake else 2.6,.05,(0,-1,-.1),78,18.)
        return M
    if name in('bus','truck'):
        if name=='bus':
            S=boxshell(1.27,-6.,6.,.30,3.02,bow=.16,rake=.02,tum=.012,res=1.0,ktop=.26,kend=.34); S.cut(lambda q:np.where(np.abs(q[:,0])>.9,np.maximum(np.abs(q[:,2]-1.75)-.70,np.abs(q[:,1]+.1)-5.4),1.)); S.mark(lambda q:np.where(np.abs(q[:,0])>1.,np.maximum(np.abs(q[:,2]-1.75)-.70,np.abs(q[:,1]+.1)-5.4),1.),GLSD); S.cut(lambda q:np.where(q[:,1]>5.4,np.abs(q[:,2]-1.75)-.70,1.)); S.mark(lambda q:np.where(q[:,1]>5.5,np.abs(q[:,2]-1.75)-.70,1.),GLSD); S.emit(H,BODY,'car_paint'); S.emit(H,GLSD,'car_glass'); W,yh,yt,zh,zt_,xh,xt=1.27,5.9,-6.03,.735,1.1,.9,1.08
            H.box((.6,0,.45),(1.2,11.6,.1),'car_busfloor'); H.box((.62,-.2,2.56),(.18,10.2,.03),'car_buslamp',bottom=True); H.box((1.15,-.5,.75),(.1,10.,.6),'car_busint'); [H.box((.8,y,1.2),(.75,.12,1.0),'car_busseat') for y in np.arange(-5.,3.2,1.2)]; H.box((.4,1.6,3.09),(.8,2.9,.3),'car_paint'); [H.box((1.262,y,1.75),(.02,.07,1.4),'car_gloss') for y in(4.,2.55,1.1,-.3,-1.7,-3.1,-4.4)]
            if on: [M.light((0,y,2.42),(1.,.90,.74),7.,.12,(0,0,-1),None,11.) for y in(-3.9,-.6,2.7)]
        else:
            S=boxshell(.985,1.05,3.05,.42,2.28,bow=.15,rake=.16,tum=.07,res=.45,zr=1.22,ktop=.20,kend=.26); w=lambda q:np.where(q[:,1]>2.72,np.abs(q[:,2]-1.7)-.36,np.where(np.abs(q[:,0])>.75,np.maximum(np.abs(q[:,2]-1.7)-.33,np.abs(q[:,1]-2.0)-.52),1.)); S.cut(w); S.mark(w,GLSD); S.emit(H,BODY,'car_paint'); S.emit(H,GLSD,'car_lodglass'); H.box((.54,-1.15,2.04),(1.08,4.14,2.12),'car_box',0.,'car_box'); H.box((1.075,-1.15,1.02),(.05,4.16,.08),'car_satin'); H.box((1.075,-1.15,3.08),(.05,4.16,.08),'car_satin',0.,'car_satin'); H.box((.4,-1.,.84),(.1,4.3,.18),'car_under'); H.box((.4,1.62,2.42),(.75,1.,.45),'car_paint',0.,'car_paint'); W,yh,yt,zh,zt_,xh,xt=1.03,3.0,-3.26,.90,.80,.76,.93
        hb={h[1]:h for h in hubs(name) if h[0]>0}
        for y,h in hb.items(): _disc(H,W+.004,y,h[2],h[3]*1.14,'car_under'); _disc(H,W+.008,y,h[2],h[3],'car_rubber'); _disc(H,W+.012,y,h[2],h[3]*.6,'car_satin',8); H.box((W-.15,y,h[2]*.9),(.28,h[3]*1.6,h[2]*1.75),'car_rubber')
        H.box((xh,yh,zh),(.26,.10,.10),hdm); H.box((xt,yt,zt_),(.12,.05,.5 if name=='bus' else .1),tl)
        if on: H.light((xh,yh+.13,zh),(1.,.90,.76),220,.06,(-.02,1,-.07),26,75.); H.light((xt,yt-.11,zt_),(1.,.035,.02),9. if brake else 3.2,.08,(0,-1,-.1),78,22.)
        M.merge(H); M.merge(H,np.diag([-1.,1,1,1])); return M
    p=SPEC[name](); fb,fc,f=field(p); L=p['L']; c=p['cab']; S,_,_,_=_shell(p,.30,False); d=sd_(P2(p['dlo'],0)); S.cut(d); S.mark(d,GLSD); y0,z0,kx,*_=c['ws']; y1,z1,kr,*_=c['rg']; zt=float(c['roof'](np.array(-.3))); ym=(y0+y1)/2; cb=lambda q:fc(q)-fb(q)
    ws=lambda q:np.where((q[:,1]>ym)|(not p['deck'].get('van')),np.maximum(np.maximum(np.abs(q[:,0])-(c['wb'](q[:,1])-(q[:,2]-c['z0'])*c['tum']-.075),np.maximum(q[:,2]-zt+.085,z0+.03-q[:,2])),cb(q)),1.); S.cut(ws); S.mark(ws,GLSD,[BODY]); S.emit(H,BODY,'car_paint'); S.emit(H,GLSD,'car_lodglass')
    for y in(p['yf'],p['yr']): R=p['R']; W=p['W']; _disc(H,W+.004,y,R,R*1.12,'car_under',14); _disc(H,W+.008,y,R,R,'car_rubber',14); _disc(H,W+.012,y,R,R*.70,'car_rim',10); H.box((W-.12,y,R*.5),(.2,R*1.5,R),'car_rubber')
    def patch(pts,front,mat,n=5):
        P=np.array(pts); s0,s1=max(P[:,0].min(),.02),P[:,0].max(); u=np.linspace(s0,s1,n); zm=np.array([np.interp(q,P[:,0][np.argsort(P[:,0])],P[:,1][np.argsort(P[:,0])]) for q in u]); zc=(P[:,1].min()+P[:,1].max())/2; zm=.5*zm+.5*zc; sg=1 if front else -1; o=[]
        for q,z in zip(u,zm):
            x=min(q,p['W']-.045); g=S.ray((x,sg*(L/2+.3),z),(0,-sg,0),1.7)[0]; o.append(g+np.array([0,sg*.012,0]))
        o=np.array(o); h=(P[:,1].max()-P[:,1].min())*.30; H.grid(np.stack([o-(0,0,h),o+(0,0,h)]),mat); return o
    a=patch(p['head'],True,hdm); b=patch([q for q in p['tail']],False,tl); H.box((.36,-L/2+.02,.40),(.5,.04,.1),'car_trim')
    if on: q=a[1]; H.light((q[0],q[1]+.07,q[2]),(1.,.90,.76),220,.05,(-.02,1,-.075),26,75.); q=b[len(b)//2]; H.light((q[0],q[1]-.09,q[2]),(1.,.035,.02),9. if brake else 3.2,.07,(.12,-1,-.12),78,22.)
    M.merge(H); M.merge(H,np.diag([-1.,1,1,1]))
    if name=='taxi': z=float(c['roof'](np.array(-.02))); M.box((0,-.02,z+.08),(.60,.15,.12),'car_taxi_w',0.,'car_taxi_w'); M.light((0,-.02,z+.22),(1,.78,.42),2.2,.10,(0,0,1),None,8.)
    return M
# ---------------------------------------------------------------- disk cache (bodies take seconds to build)
import hashlib,os
_CD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'_vehicles_cache'); _SRC=hashlib.md5(open(os.path.abspath(__file__),'rb').read()).hexdigest()[:10]
def _cached(fn):
    def g(*a,**k):
        path=os.path.join(_CD,f'{fn.__name__}_{hashlib.md5(repr((a,sorted(k.items()))).encode()).hexdigest()[:8]}_{_SRC}.npz')
        if os.path.exists(path):
            try: return Mesh.load(path)
            except Exception: pass
        m=fn(*a,**k); os.makedirs(_CD,exist_ok=True); tmp=path[:-4]+f'_{os.getpid()}.tmp.npz'; m.save(tmp)
        try: os.replace(tmp,path)
        except OSError: pass
        return m
    g.__name__=fn.__name__; g.__doc__=fn.__doc__; return g
for _n in ('sedan','hatch','suv','taxi','van','bus','truck','scooter','lod'): globals()[_n]=_cached(globals()[_n])
def wheel_for(kind):
    """the wheel that belongs to a vehicle: spins about x, outer face +x. Place at every hubs(kind) entry, turned by pi about z where flip is True"""
    if kind in('bus','truck'): return wheel(hubs(kind)[0][3],.29 if kind=='bus' else .225,3,'car_satin')
    if kind=='scooter': return scooter_wheel()
    p=SPEC[kind](); return wheel(p['R'],p['tw'],dict(sedan=0,suv=2).get(kind,1))
def show(name='sedan',tint=2,*a,**k):
    """preview helper: vehicle with a fixed paint colour (the film uses instance tint instead)"""
    m=globals()[name](*a,**k); n=f'car_show{tint}'; MT.mat(n,type='paint',col=TINTS[tint],rough=.06,f0=.05); m.mats=[n if x=='car_paint' else x for x in m.mats]; return m
def street():
    """preview helper: a few vehicles as they stand in traffic, driving away from the camera"""
    M=Mesh()
    for n,t,x,y,rz in (('sedan',0,0,0,0),('suv',9,3.4,5.5,0),('taxi',4,-3.6,4.5,0),('hatch',8,0.2,9.5,0),('van',5,3.5,15.,0),('bus',6,-3.7,17.,0),('truck',4,.2,19.,0),('scooter',9,1.9,3.2,0),('sedan',3,-7.4,8.,np.pi),('suv',1,-7.6,17.,np.pi)): M.merge(show(n,t),xform((x,y,0),rz))
    return M
def lineup(): return [f() for f in (sedan,hatch,suv,taxi,van)]
def lods(): return [lod(n) for n in ('sedan','hatch','suv','taxi','van','truck','bus','scooter')]
