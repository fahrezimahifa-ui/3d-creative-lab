"""Street-level hero buildings: glass_store (warm hall behind a leaning glass front), arcade (classic stone front with a bulging canopy), shopfront (8 small shops).
Everything is modelled facing -y in local space; the two heroes are turned at the end so that their street side faces +x."""
from mesh import *; import mats as MT
pi=np.pi; A_=np.asarray
_T=(.20,.105,.050)
for n,k in dict(timber=dict(col=_T,rough=.5,vary=.55),timber_d=dict(col=(.085,.045,.024),rough=.45,vary=.5),timber_l=dict(col=(.34,.21,.11),rough=.55,vary=.45),steel=dict(col=(.035,.034,.036),rough=.38,metal=.55,vary=.25),
    brass=dict(col=(.62,.40,.15),rough=.27,metal=1.,vary=.15),brass_d=dict(col=(.26,.155,.065),rough=.36,metal=.9,vary=.35),plaster=dict(col=(.52,.45,.36),rough=.9,vary=.25),cream=dict(col=(.60,.52,.41),rough=.8,vary=.15),white=dict(col=(.66,.64,.60),rough=.45),
    linen=dict(col=(.55,.47,.36),rough=.95,vary=.2),velvet_r=dict(col=(.20,.022,.020),rough=.95,vary=.3),velvet_g=dict(col=(.025,.075,.05),rough=.95,vary=.3),velvet_b=dict(col=(.02,.035,.085),rough=.95,vary=.3),
    skin=dict(col=(.36,.21,.14),rough=.6),hair=dict(col=(.018,.013,.01),rough=.5),cloth_k=dict(col=(.016,.016,.019),rough=.85),cloth_n=dict(col=(.022,.03,.055),rough=.9),cloth_b=dict(col=(.12,.075,.045),rough=.9),cloth_g=dict(col=(.09,.09,.09),rough=.9),cloth_w=dict(col=(.45,.42,.37),rough=.9),cloth_r=dict(col=(.13,.022,.02),rough=.9),
    b_red=dict(col=(.26,.035,.025),rough=.6),b_blue=dict(col=(.03,.06,.14),rough=.6),b_green=dict(col=(.03,.09,.05),rough=.6),b_ochre=dict(col=(.42,.24,.06),rough=.6),b_cream=dict(col=(.55,.48,.37),rough=.7),b_black=dict(col=(.02,.02,.022),rough=.5),
    g_green=dict(col=(.012,.045,.018),rough=.08,f0=.06),g_brown=dict(col=(.05,.018,.005),rough=.08,f0=.06),g_clear=dict(col=(.30,.31,.30),rough=.06,f0=.07),g_dark=dict(col=(.010,.010,.012),rough=.07,f0=.06),
    glazed=dict(col=(.10,.16,.15),rough=.16,f0=.06,vary=.3),leather=dict(col=(.12,.050,.022),rough=.42,vary=.3),leather_k=dict(col=(.014,.013,.013),rough=.35),pink=dict(col=(.52,.17,.19),rough=.8),petal_r=dict(col=(.42,.025,.03),rough=.8),petal_w=dict(col=(.68,.62,.55),rough=.8),petal_y=dict(col=(.62,.36,.05),rough=.8),petal_v=dict(col=(.21,.07,.33),rough=.8),
    choc=dict(col=(.06,.026,.012),rough=.35),icing=dict(col=(.68,.60,.50),rough=.5),rubber=dict(col=(.02,.02,.02),rough=.8),vinyl=dict(col=(.010,.010,.011),rough=.18),zinc=dict(col=(.30,.31,.32),rough=.42,metal=.8,vary=.4),paint_g=dict(col=(.035,.085,.065),rough=.45,vary=.35),paint_b=dict(col=(.03,.06,.10),rough=.45,vary=.35),paint_r=dict(col=(.20,.030,.022),rough=.45,vary=.35),paint_w=dict(col=(.46,.44,.40),rough=.6,vary=.4),paint_k=dict(col=(.03,.03,.032),rough=.4,vary=.3),paint_y=dict(col=(.44,.27,.06),rough=.55,vary=.4),tile_floor=dict(col=(.20,.18,.16),rough=.3,vary=.4),
    aw_r=dict(col=(.22,.025,.020),rough=.9,vary=.3),aw_g=dict(col=(.03,.085,.055),rough=.9,vary=.3),aw_w=dict(col=(.50,.47,.41),rough=.9,vary=.3),aw_b=dict(col=(.03,.05,.10),rough=.9,vary=.3),aw_o=dict(col=(.42,.20,.05),rough=.9,vary=.3),
    canopy=dict(col=(.040,.034,.028),rough=.26,metal=.75,vary=.25),soffit=dict(col=(.075,.058,.040),rough=.30,metal=.55,vary=.2),band=dict(col=(.030,.038,.046),rough=.07,f0=.16),slate=dict(col=(.05,.052,.058),rough=.7,vary=.5)).items(): MT.mat('fr_'+n,**k)
MT.mat('fr_floor',type='stone',col=(.21,.165,.125),rough=.20,p=(1.2,1.2),wet=False); MT.mat('fr_floor_w',col=(.17,.095,.05),rough=.28,vary=.4,wet=False)
MT.mat('fr_leaf',type='leaf',col=(.030,.060,.016),rough=.5); MT.mat('fr_ash',type='stone',col=(.40,.335,.25),rough=.78,p=(1.55,.62)); MT.mat('fr_orn',type='stone',col=(.43,.36,.27),rough=.74,p=(0,0)); MT.mat('fr_rus',type='stone',col=(.31,.255,.19),rough=.82,p=(0,0)); MT.mat('fr_granite',type='stone',col=(.10,.095,.09),rough=.35,p=(2.5,0.9)); MT.mat('fr_tilew',type='stone',col=(.50,.49,.45),rough=.25,p=(.2,.1)); MT.mat('fr_tileg',type='stone',col=(.05,.13,.10),rough=.2,p=(.15,.15)); MT.mat('fr_brick',type='stone',col=(.23,.10,.065),rough=.85,p=(.24,.075))
W1=(1.,.60,.27); W2=(1.,.70,.40); W3=(1.,.50,.19)
def _em(n,e,c=W1,**k): return MT.mat('fr_'+n,type='emit',ecol=c,emit=e,wet=False,**k)
_em('strip',7.); _em('strip_s',4.5); _em('line',11.,(1.,.66,.34)); _em('bar',10.,(1.,.74,.46)); _em('back',.62,(1.,.58,.25)); _em('back2',.26,(1.,.52,.20)); _em('back3',1.3,(1.,.66,.35)); _em('panel',5.,(1.,.70,.42)); _em('panel6',6.,(1.,.66,.36)); _em('cove',6.,(1.,.55,.22)); _em('lantern',4.0,(1.,.58,.25)); _em('bulb',30.,(1.,.62,.30),nee=True); _em('bulb2',22.,(1.,.66,.34)); _em('tube_c',5.,(.80,.95,1.)); _em('noodle',3.2,(1.,.36,.10)); _em('neon_p',7.,(1.1,.12,.50)); _em('neon_c',5.,(.06,.75,1.)); _em('neon_r',7.,(1.2,.10,.05)); _em('fridge',2.2,(.85,.95,1.))
MT.mat('fr_amber',col=(.10,.035,.008),rough=.07,f0=.06,emit=.26,ecol=(1.,.36,.06)); MT.mat('fr_amber2',col=(.10,.05,.01),rough=.07,f0=.06,emit=.40,ecol=(1.,.48,.12)); MT.mat('fr_shade',col=(.5,.42,.3),rough=.9,emit=1.1,ecol=(1.,.62,.30))
for i,e in enumerate((.015,.05,.12,.24)): MT.mat(f'fr_drape{i}',col=(.55,.46,.33),rough=.95,emit=e,ecol=(1.,.60,.28),wet=False)
MT.mat('fr_mesh',col=(.55,.33,.12),rough=.34,metal=.85,vary=.2,emit=.05,ecol=(1.,.5,.18),wet=False)
MT.facade('fr_win',col=(.03,.028,.026),bay=3.,floor=6.,winx=1.,winy=1.,sill=0.,mull=1,lit=6.,span=1,temp=0,recess=0.,mw=.02,wavy=.03,f0=.09,emit=1.5); MT.facade('fr_win0',col=(.03,.028,.026),bay=3.,floor=6.,winx=1.,winy=1.,sill=0.,mull=1,lit=0.,span=1,temp=0,recess=0.,mw=.02,wavy=.03,f0=.10)
MT.facade('fr_side',col=(.36,.32,.26),bay=4.,floor=4.4,winx=.42,winy=.55,sill=.24,mull=2,lit=.3,recess=.25,mw=.05); MT.facade('fr_sideg',col=(.05,.048,.048),rough=.45,bay=3.,floor=5.8,winx=.5,winy=.55,sill=.2,mull=2,lit=.4,recess=.1,temp=1,metal=.4)
for i,(c,e,g) in enumerate([((1.,.80,.55),3.,1),((1.2,.08,.05),5.,0),((.10,.85,1.),4.,0),((1.,.62,.25),5.,0),((1.1,.20,.55),5.,0),((.30,1.,.55),2.2,1),((1.,.92,.8),4.5,0),((1.1,.30,.08),2.6,1)]): MT.mat(f'fr_sign{i}',type='sign',ecol=c,emit=e,p=(i*13+3,g),wet=False)
# ---------------------------------------------------------------- helpers
def scat(m,src,P,rz=0.,s=1.):
    """N copies of src, vectorised. s scalar | (N,) | (N,3)"""
    v,n,uv,t,mi=src.arrays(); P=A_(P,float).reshape(-1,3); N=len(P)
    if N==0 or len(t)==0: return m
    rz=np.broadcast_to(A_(rz,float),(N,)); s=A_(s,float); S=np.broadcast_to(s[:,None] if s.ndim==1 and len(s)==N and not (N==3 and s.shape==(3,)) else s,(N,3)); c,q=np.cos(rz)[:,None],np.sin(rz)[:,None]
    a=v[None].astype(float)*S[:,None]; V=np.stack([a[...,0]*c-a[...,1]*q,a[...,0]*q+a[...,1]*c,a[...,2]],-1)+P[:,None]; b=n[None]/S[:,None]; b=np.stack([b[...,0]*c-b[...,1]*q,b[...,0]*q+b[...,1]*c,b[...,2]],-1); l=np.linalg.norm(b,axis=-1,keepdims=True); b=np.where(l>1e-8,b/np.maximum(l,1e-8),0)
    T=(t[None].astype(np.int64)+(np.arange(N)*len(v))[:,None,None]).reshape(-1,3); mp=np.array([m.mid(x) for x in src.mats],np.int32)
    m.V.append(V.reshape(-1,3).astype(F)); m.N.append(b.reshape(-1,3).astype(F)); m.UV.append(np.tile(uv,(N,1))); m.T.append(T+m.nv); m.M.append(np.tile(mp[mi],N)); m.nv+=N*len(v); return m
_K=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5; _CF=np.array([[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[3,2,1,0]])
def boxes(m,C,S,mat,rz=0.,idx=None):
    C=A_(C,float).reshape(-1,3); N=len(C)
    if N==0: return m
    S=np.broadcast_to(A_(S,float),(N,3)); rz=np.broadcast_to(A_(rz,float),(N,))
    if not isinstance(mat,str):
        for k,nm in enumerate(mat): q=idx==k; boxes(m,C[q],S[q],nm,rz[q])
        return m
    a=_K[None]*S[:,None]; c,q=np.cos(rz)[:,None],np.sin(rz)[:,None]; V=np.stack([a[...,0]*c-a[...,1]*q,a[...,0]*q+a[...,1]*c,a[...,2]],-1)+C[:,None]; f=V[:,_CF]; loc=(a+C[:,None])[:,_CF]
    uv=np.empty((N,6,4,2)); uv[:,:4,:,1]=loc[:,:4,:,2]; uv[:,[0,2],:,0]=loc[:,[0,2],:,0]; uv[:,[1,3],:,0]=loc[:,[1,3],:,1]; uv[:,4:]=loc[:,4:,:,:2]
    b=np.arange(N*6)*4; return m.add(f.reshape(-1,3),np.stack([np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]],1).reshape(-1,3),mat,uv.reshape(-1,2))
def B(m,x0,x1,y0,y1,z0,z1,mat): return boxes(m,[((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)],[(x1-x0,y1-y0,z1-z0)],mat)
def quads(m,Q,mat,uv=None,n=None):
    Q=A_(Q,float).reshape(-1,4,3); b=np.arange(len(Q))*4
    if uv is None: uv=np.stack([Q[...,0]+Q[...,1],Q[...,2]],-1)
    return m.add(Q.reshape(-1,3),np.stack([np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]],1).reshape(-1,3),mat,A_(uv).reshape(-1,2),None if n is None else A_(n).reshape(-1,3))
def wallq(m,R,y,mat):
    """rects (x0,x1,z0,z1) facing -y at depth y"""
    R=A_(R,float).reshape(-1,4); y=np.broadcast_to(A_(y,float),(len(R),)); return quads(m,np.stack([np.c_[R[:,0],y,R[:,2]],np.c_[R[:,1],y,R[:,2]],np.c_[R[:,1],y,R[:,3]],np.c_[R[:,0],y,R[:,3]]],1),mat)
def cblocks(m,C,S,b,mat):
    """blocks standing on a wall, chamfered towards -y. C=(x,yback,z) centre, S=(w,depth,h)"""
    C=A_(C,float).reshape(-1,3); N=len(C); S=np.broadcast_to(A_(S,float),(N,3)); sx=np.array([-1,1,1,-1])*.5; sz=np.array([-1,-1,1,1])*.5
    def ring(i,d): return np.stack([C[:,:1]+sx*(S[:,:1]-2*i),np.repeat((C[:,1]-d)[:,None],4,1),C[:,2:]+sz*(S[:,2:]-2*i)],-1)
    r0,r1,r2=ring(0,S[:,1]*0),ring(0,S[:,1]-b),ring(b,S[:,1]); Q=[r2]
    for lo,hi in((r1,r2),(r0,r1)):
        for i in range(4): j=(i+1)%4; Q.append(np.stack([lo[:,i],lo[:,j],hi[:,j],hi[:,i]],1))
    return quads(m,np.concatenate(Q),mat)
def pnorm(prof,cr=38.):
    """per-segment end normals of a 2d profile (a,b): normal=(db,-da), smoothed below the crease angle"""
    p=A_(prof,float); d=np.diff(p,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); n=np.c_[d[:,1],-d[:,0]]; a=n.copy(); b=n.copy(); k=(n[:-1]*n[1:]).sum(1)>np.cos(np.radians(cr)); s=n[:-1]+n[1:]; s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-9); b[:-1][k]=s[k]; a[1:][k]=s[k]; return a,b
def sweep(m,path,prof,mat,cr=38.,caps=True,smooth=False,closed=False):
    """moulding: profile (out,z) bottom->top along plan polyline running +x (outside is -y), mitred"""
    P=A_(path,float); p=A_(prof,float); n=len(P)
    if closed: P=np.r_[P,P[:1]]
    d=np.diff(P,axis=0); L=np.linalg.norm(d,axis=1); d/=np.maximum(L[:,None],1e-9); o=np.c_[d[:,1],-d[:,0]]; 
    if closed: a=np.r_[o[-1:],o]; b=np.r_[o,o[:1]]
    else: a=np.r_[o[:1],o]; b=np.r_[o,o[-1:]]
    mt=(a+b)/np.maximum(1+(a*b).sum(1),.3)[:,None]; av=a+b; av/=np.maximum(np.linalg.norm(av,axis=1,keepdims=True),1e-9); G=np.concatenate([P[:,None]+mt[:,None]*p[None,:,:1],np.broadcast_to(p[None,:,1:],(len(P),len(p),1))],-1); u=np.r_[0,np.cumsum(L)]+P[0,0]; w=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]+p[0,1]
    na,nb=pnorm(p,cr); I,J=np.meshgrid(np.arange(len(P)-1),np.arange(len(p)-1),indexing='ij'); I=I.ravel();J=J.ravel(); Q=np.stack([G[I,J],G[I+1,J],G[I+1,J+1],G[I,J+1]],1); uv=np.stack([np.c_[u[I],w[J]],np.c_[u[I+1],w[J]],np.c_[u[I+1],w[J+1]],np.c_[u[I],w[J+1]]],1)
    oa=av[I] if smooth else o[I]; ob=av[I+1] if smooth else o[I]; mk=lambda oo,q:np.c_[oo*q[:,:1],q[:,1]]; N=np.stack([mk(oa,na[J]),mk(ob,na[J]),mk(ob,nb[J]),mk(oa,nb[J])],1); N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9); quads(m,Q,mat,uv,N)
    if caps and not closed:
        t=np.array(earclip(p)); 
        if len(t): m.add(G[0],t[:,::-1],mat,p); m.add(G[-1],t,mat,p)
    return m
def arc(m,cx,zc,r,prof,mat,y=0.,a0=pi,a1=0.,n=20,cr=38.):
    """archivolt: profile (radial,out) inner->outer swept along the arc a0->a1 in the wall plane y"""
    p=A_(prof,float); t=np.linspace(a0,a1,n+1); R=np.c_[np.cos(t),np.zeros(n+1),np.sin(t)]; O=np.array([0,-1.,0]); G=np.array([cx,y,zc])+R[:,None]*(r+p[None,:,:1])+O*p[None,:,1:]; na,nb=pnorm(p,cr)
    I,J=[q.ravel() for q in np.meshgrid(np.arange(n),np.arange(len(p)-1),indexing='ij')]; Q=np.stack([G[I,J],G[I+1,J],G[I+1,J+1],G[I,J+1]],1); mk=lambda i,q:-(q[:,:1]*R[i]+q[:,1:]*O); return quads(m,Q,mat,np.stack([Q[...,0],Q[...,2]],-1),np.stack([mk(I,na[J]),mk(I+1,na[J]),mk(I+1,nb[J]),mk(I,nb[J])],1))
def opening(m,x0,x1,z0,z1,cx,w,zb,zs,y,dep,mat,arch=True,n=20,rev=None):
    """wall piece with one opening (arched above zs, or flat head at zs) + reveal"""
    r=w/2; R=[(x0,cx-r,z0,z1),(cx+r,x1,z0,z1)]
    if zb>z0: R.append((cx-r,cx+r,z0,zb))
    if arch: t=np.linspace(pi,0,n+1); a=np.c_[cx+r*np.cos(t),zs+r*np.sin(t)]
    else: a=np.array([[cx-r,zs],[cx+r,zs]])
    wallq(m,R,y,mat); quads(m,np.stack([np.c_[a[:-1,0],np.full(len(a)-1,y),a[:-1,1]],np.c_[a[1:,0],np.full(len(a)-1,y),a[1:,1]],np.c_[a[1:,0],np.full(len(a)-1,y),np.full(len(a)-1,z1)],np.c_[a[:-1,0],np.full(len(a)-1,y),np.full(len(a)-1,z1)]],1),mat)
    o=np.r_[[[cx-r,zb]],a,[[cx+r,zb]],[[cx-r,zb]]]; f=lambda q,yy:np.c_[q[:,0],np.full(len(q),yy),q[:,1]]; quads(m,np.stack([f(o[:-1],y+dep),f(o[1:],y+dep),f(o[1:],y),f(o[:-1],y)],1),rev or mat,np.stack([np.c_[o[:-1,1],np.full(len(o)-1,dep)],np.c_[o[1:,1],np.full(len(o)-1,dep)],np.c_[o[1:,1],np.zeros(len(o)-1)],np.c_[o[:-1,1],np.zeros(len(o)-1)]],1)); return m
def extx(m,poly,x0,x1,mat,cr=40.):
    """extrude polygon (y,z), CCW seen from +x, along x"""
    p=A_(poly,float); q=np.r_[p,p[:1]]; na,nb=pnorm(q,cr); Q=np.stack([np.c_[np.full(len(p),x1),q[:-1]],np.c_[np.full(len(p),x1),q[1:]],np.c_[np.full(len(p),x0),q[1:]],np.c_[np.full(len(p),x0),q[:-1]]],1); Q=Q[:,::-1]; f=lambda a:np.c_[np.zeros(len(a)),a]; N=np.stack([f(na),f(nb),f(nb),f(na)],1)[:,::-1]
    quads(m,Q,mat,None,N); t=np.array(earclip(p)); m.add(np.c_[np.full(len(p),x1),p],t,mat,p); m.add(np.c_[np.full(len(p),x0),p],t[:,::-1],mat,p); return m
def ell(m,sec,mat,k=12):
    """body of stacked ellipses (cx,cy,z,rx,ry) bottom->top"""
    s=A_(sec,float); a=np.arange(k)/k*2*pi; m.grid(np.stack([np.c_[c[0]+c[3]*np.cos(a),c[1]+c[4]*np.sin(a),np.full(k,c[2])] for c in s]),mat,None,True,True); f=np.array([(0,i,i+1) for i in range(1,k-1)]); r=lambda c:np.c_[c[0]+c[3]*np.cos(a),c[1]+c[4]*np.sin(a),np.full(k,c[2])]; m.add(r(s[0]),f[:,::-1],mat); m.add(r(s[-1]),f,mat); return m
def ball(m,c,r,mat,k=10,h=6): r=np.broadcast_to(A_(r,float),(3,)); t=np.linspace(-pi/2+.12,pi/2-.12,h); return ell(m,[(c[0],c[1],c[2]+r[2]*np.sin(q),r[0]*np.cos(q),r[1]*np.cos(q)) for q in t],mat,k)
def ring(m,c,r,t,mat,k=16,j=6,ax='y',a0=0.,a1=2*pi):
    a=np.linspace(a0,a1,k+1); co,s=np.cos(a)*r,np.sin(a)*r; z=np.zeros_like(a); p={'y':np.c_[co,z,s],'z':np.c_[co,s,z],'x':np.c_[z,co,s]}[ax]+A_(c); return m.tube(p,t,mat,j,caps=False)
def turned(f):
    """local (facing -y) -> street side +x"""
    o=Mesh(); o.merge(f,xform(rz=pi/2)); return o
# ---------------------------------------------------------------- props
def cloth(m,sec,mat,k=20,folds=7,amp=.0,ph=0.):
    """garment: ellipse stack (z,rx,ry,cy) bottom->top, folds die out upwards"""
    a=np.arange(k)/k*2*pi; n=len(sec); G=[]
    for i,(z,rx,ry,cy) in enumerate(sec): f=1+amp*max(0,1-i/(n*.55))*np.cos(a*folds+ph+.3*i); G.append(np.c_[rx*np.cos(a)*f,cy+ry*np.sin(a)*f,np.full(k,z)])
    m.grid(np.stack(G),mat,None,True,True); t=np.array([(0,i,i+1) for i in range(1,k-1)]); m.add(G[0],t[:,::-1],mat); return m.add(G[-1],t,mat)
def figure(seed=0,pose='stand',man=False,g=None):
    """person (or shop mannequin) 1.75 m, faces -y"""
    r=np.random.default_rng(seed); m=Mesh(); top,leg=[(g or 'fr_cloth_k'),'fr_white'] if man else [f'fr_cloth_{"kknbgwr"[r.integers(7)]}',f'fr_cloth_{"kkng"[r.integers(4)]}']; sk,hr=('fr_white','fr_white') if man else ('fr_skin','fr_hair'); st=.16 if pose=='walk' else .04; sh='fr_leather_k' if not man else 'fr_brass_d'; ph=r.random()*6
    for s in(-1,1):
        fy=-s*st; ell(m,[(s*.085,fy-.045,.0,.040,.115),(s*.085,fy-.045,.035,.042,.115),(s*.085,fy-.02,.075,.036,.070),(s*.085,fy+.01,.11,.034,.042)],sh,10); m.tube([(s*.085,fy+.01,.08),(s*.088,fy*.85+.012,.28),(s*.09,fy*.55-.005,.50),(s*.092,fy*.25,.72),(s*.085,0,.92)],[.036,.052,.055,.074,.090],leg,10)
    c=r.random(); W=.128 if man else .15
    if man and c<.65: cloth(m,[(.40+.22*r.random(),.25,.22,.0),(.70,.215,.18,0),(.86,.178,.14,0),(1.03,W,.098,0),(1.10,W-.004,.095,0),(1.24,.160,.115,-.01),(1.33,.168,.108,0),(1.40,.150,.085,.005),(1.445,.075,.06,.01),(1.47,.052,.05,.01)],top,28,8,.07,ph)
    elif man or c<.6: cloth(m,[(.50,.215,.165,.0),(.70,.200,.150,0),(.90,.182,.135,0),(1.04,W+.012,.112,0),(1.12,W+.014,.114,0),(1.26,.178,.125,-.005),(1.35,.186,.112,0),(1.415,.162,.088,.008),(1.455,.085,.07,.012),(1.50,.068,.066,.014)],top,24,5,.035,ph)
    else: cloth(m,[(.80,.170,.125,0),(.95,.166,.120,0),(1.06,.155,.112,0),(1.25,.176,.122,-.005),(1.35,.184,.110,0),(1.415,.160,.086,.008),(1.455,.085,.068,.012),(1.485,.062,.06,.014)],top,20,5,.02,ph)
    if c<.6: ell(m,[(0,0,1.06,W+.018,.117),(0,0,1.10,W+.018,.117)],sh,20)
    b=r.random()
    for s in(-1,1):
        q=-s*st*.8; e=(s*.262,.05+q*.4,1.135)
        if b<.25: h=(s*.17,-.23,1.10)
        elif man and s>0 and b<.7: e=(s*.33,.05,1.16); h=(s*.185,-.03,1.02)
        else: h=(s*.255,-.03+q,.88)
        m.tube([(s*.135,.005,1.385),(s*.185,.005,1.372),(s*.222,.010,1.29),e,tuple((A_(e)+A_(h))/2),h],[.040,.054,.052,.044,.039,.031],top,10); ball(m,A_(h)-[0,.01,.035],(.024,.034,.050),sk,8,5)
    m.tube([(0,.012,1.42),(0,.0,1.50),(0,-.012,1.56)],[.052,.046,.046],sk,10); ell(m,[(0,-.035,1.530,.030,.034),(0,-.030,1.560,.050,.062),(0,-.018,1.610,.066,.082),(0,-.010,1.665,.073,.092),(0,-.004,1.715,.067,.086),(0,.0,1.750,.042,.056),(0,.002,1.762,.012,.016)],sk,14)
    if not man:
        ell(m,[(0,.035,1.560,.050,.050),(0,.024,1.610,.076,.080),(0,.014,1.665,.083,.092),(0,.008,1.720,.077,.092),(0,.006,1.765,.050,.062),(0,.006,1.780,.012,.014)],hr,14)
        if r.random()<.4: ell(m,[(0,.055,1.36,.06,.03),(0,.055,1.48,.080,.045),(0,.045,1.62,.078,.06)],hr,10)
        if r.random()<.5: m.merge(bag(r),xform((.29,-.02,.60),pi/2,1.1))
    return m
def bottle(k,mat,cap='fr_gold',lod=False):
    P=[[(.001,0),(.038,.0),(.040,.02),(.040,.19),(.030,.225),(.014,.255),(.014,.31),(.001,.31)],[(.001,0),(.052,0),(.054,.03),(.050,.12),(.020,.165),(.017,.22),(.001,.22)],[(.001,0),(.030,0),(.032,.02),(.034,.24),(.020,.28),(.013,.31),(.013,.36),(.001,.36)],[(.001,0),(.030,0),(.055,.05),(.058,.09),(.035,.14),(.018,.16),(.018,.20),(.001,.20)]][k%4]
    if lod: m=Mesh(); m.lathe([P[1],P[3],P[4],P[5]],mat,6); z=P[-1][1]; r=P[-2][0]; return m.lathe([(r*1.25,z-.035),(.004,z+.012)],cap,5)
    m=Mesh(); m.lathe(P,mat,8); z=P[-1][1]; r=P[-2][0]; m.lathe([(r*1.25,z-.035),(r*1.25,z+.012),(.001,z+.014)],cap,8); return m
MT.mat('fr_gold',col=(.60,.40,.15),rough=.3,metal=1.)
_BM=['fr_g_green','fr_g_brown','fr_g_clear','fr_amber','fr_amber2','fr_g_dark','fr_glazed']; _BK=['fr_b_red','fr_b_blue','fr_b_green','fr_b_ochre','fr_b_cream','fr_b_black','fr_leather','fr_cloth_g']
def bottles(m,P,r,p=None,lod=False):
    P=A_(P,float).reshape(-1,3); a=r.choice(len(_BM),len(P),p=p); b=r.integers(0,4,len(P)); s=.85+.4*r.random(len(P))
    for i in range(len(_BM)):
        for j in range(4):
            q=(a==i)&(b==j)
            if q.any(): scat(m,bottle(j,_BM[i],'fr_gold' if (i+j)%2 else 'fr_b_black',lod),P[q],0.,np.repeat(s[q][:,None],3,1))
def books(m,x0,x1,y,z,r,hmax=.30,rz=0.):
    x=x0; C=[];S=[]
    while x<x1-.03:
        w=.018+.035*r.random(); h=hmax*(.65+.33*r.random()); C.append((x+w/2,y+.02*r.random(),z+h/2)); S.append((w*.94,.17,h)); x+=w
        if r.random()<.06: x+=.10*r.random()
    C=A_(C);S=A_(S)
    if len(C): boxes(m,C,S,_BK,0.,r.integers(0,len(_BK),len(C)))
def shelfwall(m,x0,x1,y,z0,z1,r,uw=2.,n=9,back='fr_back',kind=(.55,.3,.15),frame='fr_brass_d',board='fr_timber',depth=.42,lod=True):
    """wall of shelving facing -y, back plane at y. backlit niches, bottles / books / boxes and ceramics"""
    k=max(1,int(round((x1-x0)/uw))); xs=np.linspace(x0,x1,k+1); zs=np.linspace(z0+.45,z1-.1,n+1); d=depth; B(m,x0,x1,y-d-.06,y,z0,z0+.42,'fr_timber_d'); boxes(m,[(x,y-d/2,(z0+z1)/2) for x in xs],(.055,d+.04,z1-z0),frame); boxes(m,[((x0+x1)/2,y-d/2,z) for z in zs],(x1-x0,d,.032),board); boxes(m,[((x0+x1)/2,y-d-.006,z-.01) for z in zs],(x1-x0,.014,.05),frame); boxes(m,[((x0+x1)/2,y-.05,z-.028) for z in zs[1:]],(x1-x0,.05,.012),'fr_strip_s')
    BP=[]
    for i in range(k):
        for j in range(n):
            a,b=xs[i]+.05,xs[i+1]-.05; zz=zs[j]+.017; h=zs[j+1]-zs[j]-.06; u=r.random(); bk=back if r.random()<.75 else ('fr_timber_d' if r.random()<.5 else 'fr_back2'); wallq(m,[(a-.03,b+.03,zz,zz+h+.03)],y-.012,bk)
            if u<kind[0]:
                nx=int((b-a)/(.10+.05*r.random())); xx=np.linspace(a+.06,b-.06,nx); keep=r.random(nx)<.9; BP+= [(x,y-d*.62+.05*(r.random()-.5),zz) for x in xx[keep]]
                if r.random()<.6: BP+=[(x+.05,y-d*.30,zz) for x in xx[:-1]]
            elif u<kind[0]+kind[1]: books(m,a+.02,b-.4*r.random(),y-d*.55,zz,r,min(h*.95,.34))
            else:
                x=a+.05
                while x<b-.3:
                    w=.16+.24*r.random(); hh=min(h*.92,.10+.28*r.random()); c=r.integers(0,3)
                    if c<2: boxes(m,[(x+w/2,y-d*.55,zz+hh/2)],(w,.24,hh),_BK[r.integers(len(_BK))])
                    else: scat(m,vase(r.integers(4)),[(x+w/2,y-d*.5,zz)],0.,hh/.4)
                    x+=w+.03+.12*r.random()
    p=np.array([.20,.12,.14,.22,.14,.12,.06]); bottles(m,BP,r,p/p.sum(),lod)
def vase(k):
    m=Mesh(); P=[[(.001,0),(.07,0),(.14,.10),(.15,.18),(.09,.30),(.05,.34),(.07,.40),(.055,.40),(.001,.36)],[(.001,0),(.06,0),(.10,.2),(.12,.38),(.105,.40),(.001,.37)],[(.001,0),(.09,0),(.16,.07),(.17,.14),(.155,.15),(.001,.06)],[(.001,0),(.05,0),(.055,.03),(.02,.06),(.02,.14),(.12,.20),(.16,.28),(.15,.285),(.001,.2)]][k%4]; return m.lathe(P,('fr_glazed','fr_white','fr_brass_d','fr_brass')[k%4],14)
def pendant(L,k=0,nee=True):
    """hanging brass lamp, origin at the rim, cord length L"""
    m=Mesh(); b='fr_bulb' if nee else 'fr_bulb2'
    if k==0: m.lathe([(.235,.0),(.24,.01),(.21,.09),(.13,.17),(.05,.205),(.03,.25),(.03,.32),(.001,.33)],'fr_brass',20); m.lathe([(.225,.005),(.20,.085),(.12,.16),(.04,.195)][::-1],'fr_brass',20)
    elif k==1: m.lathe([(.10,0),(.105,.01),(.10,.34),(.05,.40),(.02,.46),(.001,.47)],'fr_brass',14); m.lathe([(.095,0),(.09,.33)][::-1],'fr_brass',14)
    else: m.lathe([(.001,-.02),(.17,.03),(.22,.16),(.17,.29),(.04,.34),(.001,.345)],'fr_shade',18); m.lathe([(.06,.33),(.03,.40),(.001,.41)],'fr_brass',12)
    if k<2: ball(m,(0,0,.075),.048,b,8,5)
    m.box((0,0,.3+(L-.3)/2),(.012,.012,L-.3),'fr_steel'); m.lathe([(.06,L-.03),(.06,L),(.001,L)],'fr_brass',10); return m
def table(w,d,r,kind=0,h=.86):
    """display table dressed with goods"""
    m=Mesh(); B(m,-w/2,w/2,-d/2,d/2,h-.05,h,'fr_timber_l' if kind!=2 else 'fr_white'); B(m,-w/2+.05,w/2-.05,-d/2+.05,d/2-.05,h-.13,h-.05,'fr_brass_d')
    for sx in(-1,1):
        for sy in(-1,1): m.box((sx*(w/2-.08),sy*(d/2-.08),(h-.1)/2),(.045,.045,h-.1),'fr_brass_d')
    B(m,-w/2+.08,w/2-.08,-d/2+.08,d/2-.08,.20,.235,'fr_timber'); x=-w/2+.15; P=[]
    for q in np.arange(-w/2+.3,w/2-.2,.42): hh=.12+.2*r.random(); m.box((q,.05*(r.random()-.5),.235+hh/2),(.34,.4,hh),_BK[r.integers(8)],.1*(r.random()-.5))
    while x<w/2-.2:
        for y in(-d/4,d/4):
            c=r.integers(0,6); X=x+.08
            if c==0:
                z=h
                for _ in range(r.integers(2,6)): t=.025+.02*r.random(); m.box((X,y,z+t/2),(.24,.18,t),_BK[r.integers(8)],.5*(r.random()-.5)); z+=t+.001
                if r.random()<.5: scat(m,vase(3),[(X,y,z)],0.,.4)
            elif c==1: P+=[(X+a*.1,y+b*.1,h) for a in(-1,0,1) for b in(-1,0,1)]
            elif c==2: hh=.15+.2*r.random(); m.box((X,y,h+hh/2),(.2,.2,hh),_BK[r.integers(8)],.3*r.random()); m.box((X,y,h+hh+.03),(.14,.14,.06),'fr_brass')
            elif c==3: scat(m,vase(r.integers(4)),[(X,y,h)],0.,.8+.5*r.random())
            elif c==4: m.lathe([(.001,0),(.11,0),(.11,.02),(.012,.03),(.012,.14),(.15,.15),(.15,.165),(.001,.165)],'fr_brass',14,(X,y,h)); [ball(m,(X+.08*np.cos(a),y+.08*np.sin(a),h+.20),.036,_BK[r.integers(5)],7,4) for a in np.arange(5)*1.25]
            else: P+=[(X+a*.09,y,h) for a in(-1,0,1)]
        x+=.44
    bottles(m,P,r); return m
def plant(seed,h=2.2,n=260):
    r=np.random.default_rng(seed); m=Mesh(); m.lathe([(.001,0),(.22,0),(.30,.42),(.32,.46),(.27,.46),(.26,.40),(.001,.40)],'fr_brass_d',18); m.lathe([(.26,.41),(.001,.42)],'soil',12); C=[]
    for i in range(5): a=r.random()*2*pi; e=np.array([np.cos(a)*.35*r.random(),np.sin(a)*.35*r.random(),h*(.75+.25*r.random())]); p=np.linspace(0,1,6)[:,None]; path=np.array([0,0,.4])*(1-p)+e*p+np.c_[.05*np.sin(p*5+i),.05*np.cos(p*4+i),p*0]; m.tube(path,np.linspace(.018,.006,6),'fr_timber_d',5); C.append(path[2:])
    C=np.concatenate(C); c=C[r.integers(0,len(C),n)]+r.normal(0,.16,(n,3)); a=r.random(n)*2*pi; el=r.normal(-.2,.5,n); d=np.c_[np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)]; s=np.cross(d,[0,0,1.]); s/=np.linalg.norm(s,axis=1,keepdims=True); L=(.10+.10*r.random(n))[:,None]; w=L*.32; quads(m,np.stack([c,c+d*L*.5+s*w,c+d*L-[0,0,.03],c+d*L*.5-s*w],1),'fr_leaf',np.stack([np.c_[a,el]]*4,1)); return m
def rail(m,path,z,h=1.08,sp=1.3,glass=True):
    """mezzanine railing: brass posts, top rail, glass infill. path (x,y) polyline"""
    P=A_(path,float)
    for a,b in zip(P[:-1],P[1:]):
        L=np.linalg.norm(b-a); n=max(1,int(round(L/sp))); t=np.linspace(0,1,n+1)[:,None]; q=a+(b-a)*t; rz=np.arctan2(*(b-a)[::-1]); boxes(m,np.c_[q,np.full(n+1,z+h/2)],(.02,.05,h),'fr_brass',rz); m.tube([(*a,z+h),(*b,z+h)],.026,'fr_brass',8); boxes(m,[(*(a+b)/2,z+.10)],(L,.015,.03),'fr_brass',rz)
        if glass: d=(b-a)/L*.03; Q=[[(*(q[i]+d),z+.12),(*(q[i+1]-d),z+.12),(*(q[i+1]-d),z+h-.06),(*(q[i]+d),z+h-.06)] for i in range(n)]; quads(m,Q,'glass')
    return m
def slats(m,x0,x1,y0,y1,z,sp=.24,ev=9,r=None,h=.15):
    """slatted timber ceiling, slats run front to back, light strips in some gaps"""
    x=np.arange(x0+sp/2,x1,sp); boxes(m,np.c_[x,np.full(len(x),(y0+y1)/2),np.full(len(x),z-h/2)],(.055,y1-y0,h),'fr_timber'); wallz(m,x0,x1,y0,y1,z+.002,'black',True); g=x[::ev]+sp/2; boxes(m,np.c_[g,np.full(len(g),(y0+y1)/2),np.full(len(g),z-.05)],(.07,y1-y0-.4,.03),'fr_strip'); return m
def wallz(m,x0,x1,y0,y1,z,mat,down=False): q=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; return quads(m,[q[::-1] if down else q],mat,[[(p[0],p[1]) for p in (q[::-1] if down else q)]])
def drape(m,x0,x1,y,z0,z1,mat,amp=.10,per=.34,seed=0,flip=False,rows=5):
    n=int((x1-x0)/per*8)+2; x=np.linspace(x0,x1,n); ph=np.interp(x,np.linspace(x0,x1,max(3,int((x1-x0)/.8))),np.random.default_rng(seed).normal(0,.9,max(3,int((x1-x0)/.8)))); z=np.linspace(z0,z1,rows); G=np.stack([np.c_[x,y+amp*(.55+.45*(1-k/(rows-1)))*np.sin(x/per*2*pi+ph+.15*k)+.35*amp*np.sin(x*1.7+k*.3),np.full(n,q)] for k,q in enumerate(z)]); return m.grid(G,mat,None)
# ---------------------------------------------------------------- (A) glass store
def gallery(m,x0,x1,y,z0,z1,r):
    """timber wall with large framed pictures under picture lights, some shelving between"""
    x=x0; i=0
    while x<x1-2:
        w=min(x1-x,(4.4,2.6)[i%2]+r.random())
        if i%2: shelfwall(m,x,x+w,y,z0,z1,r,w/2,7,'fr_back',(.3,.3,.4))
        else:
            boxes(m,[(q,y-.05,(z0+z1)/2) for q in np.arange(x+.1,x+w,.17)],(.09,.09,z1-z0),'fr_timber'); W,H=w*.72,2.1+.7*r.random(); c=x+w/2; zc=z0+2.45; B(m,c-W/2-.06,c+W/2+.06,y-.24,y-.1,zc-H/2-.06,zc+H/2+.06,'fr_brass'); wallq(m,[(c-W/2,c+W/2,zc-H/2,zc+H/2)],y-.245,'fr_b_cream'); n=14; bx=r.normal(0,W*.2,n); bz=r.normal(0,H*.17,n); bw=(.1+.5*r.random(n))*W*.4; bh=(.1+.5*r.random(n))*H*.4; X0=np.clip(c+bx-bw/2,c-W/2,c+W/2); X1=np.clip(c+bx+bw/2,c-W/2,c+W/2); Z0=np.clip(zc+bz-bh/2,zc-H/2,zc+H/2); Z1=np.clip(zc+bz+bh/2,zc-H/2,zc+H/2); boxes(m,np.c_[(X0+X1)/2,np.full(n,y-.247)-np.arange(n)*.001,(Z0+Z1)/2],np.c_[X1-X0,np.full(n,.004)+.002*np.arange(n),Z1-Z0],['fr_velvet_r','fr_b_blue','fr_b_ochre','fr_cloth_k','fr_white','fr_glazed'],0.,r.integers(0,6,n)); B(m,c-W*.3,c+W*.3,y-.62,y-.54,zc+H/2+.30,zc+H/2+.35,'fr_strip'); m.tube([(c,y-.58,zc+H/2+.35),(c,y-.1,zc+H/2+.45)],.012,'fr_brass',5)
        x+=w; i+=1
def revolving(R=1.45,H=2.75):
    m=Mesh(); m.lathe([(R+.10,H),(R+.10,H+.42),(.001,H+.42)],'fr_brass_d',36); m.lathe([(R+.02,.0),(R+.02,.10),(R-.05,.10)],'fr_brass_d',36); m.cap(ngon(36,R+.10),H,'fr_brass_d',True); m.lathe([(R*.62,H-.012),(R*.70,H-.012)][::-1],'fr_strip',36)
    for s in(0,pi):
        a=np.linspace(-.85,.85,13)+s; G=np.stack([np.c_[R*np.cos(a),R*np.sin(a),np.full(13,z)] for z in(.1,H)]); m.grid(G,'glass',np.stack([np.c_[a*R,np.full(13,z)] for z in(.1,H)]).reshape(-1,2))
        for q in(a[0],a[-1]): m.box((R*np.cos(q),R*np.sin(q),H/2),(.09,.09,H),'fr_brass',q)
    m.lathe([(.05,.0),(.05,H)],'fr_brass',10)
    for k in range(4):
        q=k*pi/2+.35; c,s=np.cos(q),np.sin(q); e=R-.06; m.quad((c*.06,s*.06,.12),(c*e,s*e,.12),(c*e,s*e,H-.06),(c*.06,s*.06,H-.06),'glass'); m.box((c*e/2,s*e/2,.07),(e,.045,.12),'fr_brass',q); m.box((c*e/2,s*e/2,H-.05),(e,.045,.09),'fr_brass',q); m.box((c*e,s*e,H/2),(.04,.045,H-.1),'fr_brass',q); m.tube([(c*e*.25-s*.07,s*e*.25+c*.07,1.05),(c*e*.8-s*.07,s*e*.8+c*.07,1.05)],.018,'fr_brass',6)
    return m
def stair(L,H,W,n):
    """straight flight rising along +x from (0,0,0); treads, stringers, glass balustrade, light under each tread"""
    m=Mesh(); g=L/n; r=H/n; i=np.arange(n); boxes(m,np.c_[(i+.5)*g,np.zeros(n),(i+1)*r-.03],(g+.03,W,.06),'fr_timber_l'); boxes(m,np.c_[(i+1)*g-.02,np.zeros(n),(i+.5)*r],(.02,W-.1,r),'fr_timber_d'); boxes(m,np.c_[(i)*g+.012,np.zeros(n),(i+1)*r-.075],(.02,W-.3,.018),'fr_strip_s')
    for s in(-1,1):
        y=s*(W/2+.03); q=[(0,y),(L,y)]; o=.42; P=[(-.1,-.0),(.25,0),(L,H-.32),(L,H+.02),(L-.15,H+.02),(-.1,.18)]; m.merge(_ext(P,.05,'fr_brass_d'),xform((0,y-.025,0))); k=8; t=np.linspace(0,1,k+1); pt=np.c_[t*L,np.full(k+1,y),t*H]; m.tube(pt[[0,-1]]+[0,0,1.12],.028,'fr_brass',8); boxes(m,pt+[0,0,.55],(.045,.02,1.12),'fr_brass'); quads(m,np.stack([pt[:-1]+[.04,0,.14],pt[1:]+[-.04,0,.14],pt[1:]+[-.04,0,1.04],pt[:-1]+[.04,0,1.04]],1),'glass')
    return m
def _ext(P,d,mat):
    """polygon (x,z) extruded along +y by d"""
    m=Mesh(); P=A_(P,float); Q=np.c_[P[:,0],P[:,1]]; t=Mesh(); t.prism(Q,0,d,mat,mat,bottom=True); X=np.eye(4); X[:3,:3]=np.array([[1,0,0],[0,0,-1],[0,1,0]]); X[:3,3]=(0,d,0); return m.merge(t,X)
def column(h,r=.32):
    m=Mesh(); m.lathe([(r+.12,0),(r+.12,.06),(r+.03,.10),(r+.03,.14)],'fr_brass_d',28); m.lathe([(r,.14),(r,h-.35)],'fr_timber',28); m.lathe([(r+.02,h-.35),(r+.05,h-.30),(r+.05,h),(.001,h)],'fr_brass_d',28); return m
def sofa(seed=0):
    m=Mesh(); k=['fr_velvet_g','fr_leather','fr_velvet_b'][seed%3]; m.box((0,0,.27),(1.9,.85,.28),k); m.box((0,.34,.58),(1.9,.20,.42),k); m.box((-.88,-.02,.46),(.16,.85,.34),k); m.box((.88,-.02,.46),(.16,.85,.34),k); m.box((-.35,-.06,.46),(.62,.6,.12),k); m.box((.35,-.06,.46),(.62,.6,.12),k); m.box((-.4,.15,.62),(.42,.14,.38),'fr_b_ochre',.2); m.box((0,0,.06),(1.7,.6,.12),'black'); return m
def glass_store(length=64):
    r=np.random.default_rng(3); H=26.; hx=length/2; lean=1.3; S=lambda z:-lean*z/H; m=Mesh(); xs0=-hx+.6; xs1=hx-.6; xc=hx-18.; D=15.; z1,z2,z3=6.1,11.8,17.4; y1,y2=6.,4.2; ent=-.16*length; 
    # ---- shell
    B(m,-hx,hx,D,22,0,H-1.,'fr_sideg'); wallz(m,-hx,hx,-lean,22,H-.6,'roof')
    for s in(-1,1):
        a,b=sorted((s*hx,s*(hx-.55))); P=[(.05,0),(22,0),(22,H),(S(H)-.35,H),(-.35,.0)]; t=Mesh(); extx(t,P,a,b,'fr_steel'); m.merge(t); q=[(s*(hx+.012),.9,0),(s*(hx+.012),22,0),(s*(hx+.012),22,H-1.4),(s*(hx+.012),.9,H-1.4)]; q=q if s>0 else q[::-1]; quads(m,[q],'fr_sideg',[[(c_[1],c_[2]) for c_ in q]]); B(m,*sorted((s*(hx-.56),s*(hx-.60))),.3,D,.1,H-1,'fr_timber'); 
        for z in np.arange(1.9,H-1,1.9): B(m,*sorted((s*(hx-.60),s*(hx-.62))),.3,D,z,z+.04,'fr_brass_d')
    wallz(m,xs0,xs1,.0,D,.15,'fr_floor'); wallq(m,[(xs0,xs1,.15,H-1)],D-.02,'fr_timber_d'); B(m,-hx,hx,-.12,.30,0,.16,'fr_granite')
    # floors
    for z,y,x1 in((z1,y1,xc),(z2,y2,xc),(z3,.55,xs1)):
        B(m,xs0,x1,y,D,z-.40,z,'fr_floor_w'); boxes(m,[((xs0+x1)/2,y-.02,z-.20)],(x1-xs0,.05,.46),'fr_brass_d'); boxes(m,[((xs0+x1)/2,y-.05,z-.45)],(x1-xs0,.05,.035),'fr_line' if z<z3 else 'fr_strip')
        slats(m,xs0,x1,y+.15,D-.4,z-.42,.24,8 if z>z1 else 7)
        for q in np.arange(xs0+3,x1-1,6.): boxes(m,[(q,(y+D)/2,z-.60)],(.16,D-y,.34),'fr_steel')
    B(m,xc-.06,xc+.10,y2,D,.15,z3,'fr_timber'); boxes(m,[(xc+.02,y2-.03,z3/2)],(.24,.08,z3),'fr_brass')
    # columns
    c=column(z1-.5); cx=np.arange(xs0+4.4,xc-1,7.4); scat(m,c,[(x,y,.15) for x in cx for y in(y1+.8,12.)]); scat(m,column(z2-z1-.5,.26),[(x,y1+.8,z1) for x in cx]); scat(m,column(z3-z2-.5,.24),[(x,y2+.9,z2) for x in cx])
    # ---- ground hall
    shelfwall(m,xs0+.2,xc-.3,D-.1,.15,z1-.9,r,2.0,10,'fr_back',(.72,.12,.16)); shelfwall(m,xs0+.2,xc-.3,D-.1,z1,z2-.8,r,2.2,8,'fr_back',(.30,.45,.25)); gallery(m,xs0+.2,xc-.3,D-.1,z2,z3-.8,r)
    sx0,sx1=2.0,xc-1.6
    X=[x for x in np.arange(xs0+2.0,xc-1.2,3.4) if abs(x-ent)>2.9]
    for i,x in enumerate(X):
        w=2.2+.5*r.random(); m.merge(table(w,.95,r,i%3),xform((x,1.85+.3*r.random(),.15),.06*(r.random()-.5)))
        for dx in(-.55,.55): scat(m,pendant(13.3+.0*i,0 if i%4 else 1),[(x+dx,1.9,z3-.45-13.3)],0.,1.)
    for i,x in enumerate(np.arange(xs0+3.6,xc-1.5,4.3)):
        if not(sx0-1<x<sx1+1): m.merge(table(2.6,1.1,r,(i+1)%3),xform((x,5.0,.15)))
        m.merge(table(2.4,1.1,r,i%3),xform((x+.6,8.4,.15)))
    for i,x in enumerate(np.arange(xs0+3.2,xc-2,5.6)):  # free standing gondolas, two sided
        g=Mesh(); shelfwall(g,-1.8,1.8,0,0,2.0,r,1.8,4,'fr_back2',(.7,.15,.15),depth=.34); shelfwall_b=Mesh(); shelfwall_b.merge(g,xform((0,0,0),pi)); m.merge(g,xform((x,10.7,.15))); 
    m.merge(stair(sx1-sx0,z1-.15,1.9,32),xform((sx0,3.9,.15))); B(m,sx1-.02,sx1+1.5,2.9,y1,z1-.16,z1,'fr_floor_w'); B(m,sx1-.02,sx1+1.5,2.9,y1,z1-.22,z1-.16,'fr_brass_d'); m.box((sx1+1.3,3.1,z1/2),(.14,.14,z1),'fr_steel')
    rail(m,[(sx1+.0,2.92),(sx1+1.48,2.92),(sx1+1.48,y1)],z1); rail(m,[(xs0,y1-.02),(sx1-.1,y1-.02)],z1); rail(m,[(xs0,y2-.02),(xc,y2-.02)],z2)
    # tall pendants in the void, different heights
    for i,x in enumerate(np.arange(xs0+2.6,xc-1,2.7)): L=2.0+4.8*abs(np.sin(i*1.9+.4))+r.random(); scat(m,pendant(L,2),[(x,3.05+.5*(i%2),z3-.45-L)],0.,1. if i%3 else 1.35)
    for i,x in enumerate(np.arange(xs0+2.,xc-1,2.8)): scat(m,pendant(1.5,0),[(x,7.6,z1-.45-1.5-.25)]); scat(m,pendant(1.7,1),[(x+1.,8.2,z2-.45-1.9)]); scat(m,pendant(1.6,2),[(x+.5,6.6,z3-.45-1.8)])
    # mezzanines
    for i,x in enumerate(np.arange(xs0+3,xc-2,4.6)):
        m.merge(table(2.2,.9,r,i%3),xform((x,8.2,z1))); m.merge(sofa(i),xform((x+2.2,9.2,z1),pi if i%2 else .0)); m.merge(table(2.0,.9,r,(i+1)%3),xform((x+.8,6.4,z2)))
    for i,(x,y,z) in enumerate([(xs0+1.1,1.,.15),(xc-1.,1.2,.15),(ent-2.6,1.5,.15),(ent+2.6,1.5,.15),(xs0+9,7.1,z1),(xc-3,7.1,z1),(-12,5.2,z2),(4,5.2,z2),(-22,5.4,z2)]): m.merge(plant(i,2.0+.8*r.random()),xform((x,y,z)))
    # people
    P=[]
    for i in range(20): P.append((r.uniform(xs0+1,xc-1),r.choice([3.,6.8,9.6,2.9,12.3])+.4*r.random(),.15))
    for i in range(10): P.append((r.uniform(xs0+1,sx1),y1+.35+.2*r.random()+(1.2 if i%3==0 else 0),z1))
    for i in range(6): P.append((r.uniform(xs0+1,xc-1),y2+.4+.2*r.random(),z2))
    P+= [(sx0+(sx1-sx0)*q,3.7+.4*r.random(),.15+(z1-.15)*q) for q in(.27,.62)]
    for i,p in enumerate(P): m.merge(figure(100+i,'walk' if i%3==0 else 'stand'),xform(p,r.uniform(-.7,.7) if i>=20 and i<36 else r.random()*6.3,.96+.08*r.random()))
    # ---- drape hall at the end: tall bronze mesh curtain, plinths with mannequins
    for a,b,k in((xc+.4,xc+6.6,0),(xc+6.6,xc+12.2,1),(xc+12.2,xs1-.1,2)): drape(m,a,b,5.2+.5*(k%2),.5,z3-.5,'fr_mesh',.17,.62,k,rows=7)
    B(m,xc+.3,xs1,4.6,6.4,.15,.5,'fr_granite'); boxes(m,[((xc+xs1)/2,4.72,.53)],(xs1-xc-.6,.09,.05),'fr_line'); boxes(m,[((xc+xs1)/2,4.9,z3-.62)],(xs1-xc-.6,.14,.05),'fr_line'); slats(m,xc+.2,xs1,.8,5.0,z3-.42,.24,6)
    for i,x in enumerate(np.arange(xc+2.0,xs1-1,2.35)):
        h=.35+.3*(i%3); B(m,x-.55,x+.55,1.5,2.6,.15,.15+h,'fr_white' if i%2 else 'fr_granite'); m.merge(figure(300+i,'walk' if i%2 else 'stand',True,['fr_velvet_r','fr_b_cream','fr_cloth_k','fr_velvet_g','fr_b_ochre'][i%5]),xform((x,2.05,.15+h),.5*(r.random()-.5),1.06)); boxes(m,[(x,2.05,.15+h+.004)],(.9,.9,.008),'fr_brass')
        if i%2==0: ring(m,(x,2.9,2.6),1.15,.025,'fr_brass',40,6); ring(m,(x,2.93,2.6),1.05,.018,'fr_strip',40,5)
    for i,x in enumerate(np.arange(xc+1.6,xs1-.5,1.55)): L=3+8.5*r.random(); scat(m,pendant(L,1),[(x,3.0+.9*(i%2),z3-.45-L)],0.,1.2)
    # ---- top floor: lit drapes behind the glass
    x=xs0
    while x<xs1-.2:
        w=min(xs1-x,(2 if r.random()<.6 else 4)*1.93); k=r.choice([0,1,2,3],p=[.22,.30,.30,.18]); drape(m,x+.05,x+w-.05,1.25+.1*r.random(),z3+.05,H-1.3,f'fr_drape{k}',.13,.44,int(x*7)&255,rows=4)
        if k>0: B(m,x+.1,x+w-.1,.72,.90,z3+.02,z3+.05,'fr_strip'); 
        if k>1: B(m,x+.1,x+w-.1,.62,.82,H-1.36,H-1.31,'fr_strip')
        x+=w
    B(m,xs0,xs1,.7,1.6,H-1.3,H-1.05,'fr_steel'); wallz(m,xs0,xs1,-1.2,D,H-1.02,'black',True)
    # ---- glass skin (sheared afterwards)
    g=Mesh(); n=int(round((xs1-xs0)/1.95)); X=np.linspace(xs0,xs1,n+1); lv=[.45,3.15,6.1,8.95,11.8,14.6,17.4,21.4,H-.75]; ie=[i for i in range(n) if abs((X[i]+X[i+1])/2-ent)<2.0]; e0,e1=X[ie[0]],X[ie[-1]+1]
    i,j=[q.ravel() for q in np.meshgrid(np.arange(n),np.arange(len(lv)-1),indexing='ij')]; k=~(np.isin(i,ie)&(j==0)); i,j=i[k],j[k]; Lz=np.array(lv); x0,x1,za,zb=X[i]+.012,X[i+1]-.012,Lz[j]+.012,Lz[j+1]-.012; t=r.normal(0,.0035,(len(i),2)); w=(x1-x0)/2; h=(zb-za)/2
    quads(g,np.stack([np.c_[x0,-t[:,0]*w-t[:,1]*h,za],np.c_[x1,t[:,0]*w-t[:,1]*h,za],np.c_[x1,t[:,0]*w+t[:,1]*h,zb],np.c_[x0,-t[:,0]*w+t[:,1]*h,zb]],1),'glass_wet')
    big=np.arange(n+1)%2==0; Hh=H-.75
    for q,(b,off) in enumerate(zip(X,big)):
        z0=3.15 if e0+.1<b<e1-.1 else .16; 
        if off: B(g,b-.055,b+.055,.03,.27,z0,Hh,'fr_steel'); B(g,b-.03,b+.03,-.20,.03,z0,Hh,'fr_steel'); 
        else: B(g,b-.03,b+.03,.02,.16,z0,Hh,'fr_steel'); B(g,b-.018,b+.018,-.05,.02,z0,Hh,'fr_steel')
    for j,z in enumerate(lv):
        t=.10 if j in(2,4,6) else .055; 
        for a,b in ([(xs0,e0),(e1,xs1)] if j==0 else [(xs0,xs1)]): B(g,a,b,.02,.18,z-t/2,z+t/2,'fr_steel'); B(g,a,b,-.07 if t>.09 else -.035,.02,z-t/2.4,z+t/2.4,'fr_steel')
    sp=[(b,.10,z) for b in X[1::2] for z in lv[2:-1]]; boxes(g,sp,(.20,.10,.05),'metal'); boxes(g,sp,(.05,.10,.20),'metal')
    B(g,xs0,e0,-.03,.12,.16,.44,'fr_granite'); B(g,e1,xs1,-.03,.12,.16,.44,'fr_granite'); vx=np.arange(xs0+.2,xs1-.2,.075); vx=vx[(vx<e0-.05)|(vx>e1+.05)]; boxes(g,np.c_[vx,np.full(len(vx),-.04),np.full(len(vx),.31)],(.03,.03,.13),'fr_brass_d')
    # crown fascia
    B(g,-hx,hx,-.40,.5,H-.75,H-.42,'fr_steel'); B(g,-hx,hx,-.52,.5,H-.42,H+.10,'fr_steel'); B(g,-hx+.5,hx-.5,-.33,-.27,H-.80,H-.75,'fr_line'); boxes(g,np.c_[np.arange(-hx+1,hx,2),np.full(len(np.arange(-hx+1,hx,2)),-.53),np.full(len(np.arange(-hx+1,hx,2)),H-.16)],(.04,.04,.52),'fr_brass_d')
    sh=np.eye(4); sh[1,2]=-lean/H; m.merge(g,sh)
    # ---- entrance: revolving door, side doors, blade canopy
    m.merge(revolving(),xform((ent,.35,.16))); y=.02
    B(m,e0,e1,-.35,.55,2.93,3.15,'fr_brass_d')
    for a,b in((e0+.05,ent-1.6),(ent+1.6,e1-.05)):
        if b-a>.25: B(m,a,a+.06,y-.04,y+.06,.16,2.95,'fr_brass'); B(m,b-.06,b,y-.04,y+.06,.16,2.95,'fr_brass'); B(m,a,b,y-.04,y+.06,.16,.34,'fr_brass'); wallq(m,[(a+.06,b-.06,.34,2.93)],y,'glass')
    ca,cb=ent-8.2,ent+6.2; zc=4.55; P=[(.1,zc),(.1,zc+.34),(-2.75,zc+.20),(-2.85,zc+.16),(-2.85,zc+.06),(-2.7,zc)]; extx(m,P,ca,cb,'fr_steel'); q=np.arange(ca+.15,cb-.1,.16); boxes(m,np.c_[q,np.full(len(q),-1.32),np.full(len(q),zc-.035)],(.045,2.5,.07),'fr_timber'); B(m,ca+.05,cb-.05,-2.82,-2.77,zc-.02,zc+.02,'fr_line'); B(m,ca,cb,-2.90,-2.84,zc+.03,zc+.20,'fr_brass_d')
    for q in np.linspace(ca+1,cb-1,5): m.tube([(q,-2.4,zc+.25),(q,S(9.)+.1,8.9)],.022,'fr_steel',6); m.tube([(q,-1.2,zc+.28),(q,S(9.)+.1,8.9)],.016,'fr_steel',6)
    for i,q in enumerate(np.linspace(ca+1.2,cb-1.2,9)): m.lathe([(.07,zc-.085),(.075,zc-.06),(.001,zc-.06)],'fr_brass',12,(q,-1.6,0)); m.cap(ngon(10,.05),zc-.07,'fr_bulb',True) if False else m.lathe([(.001,zc-.088),(.05,zc-.08)][::-1],'fr_bulb',10,(q,-1.6,0))
    for q in(ca+1.4,ent,cb-1.4): m.light((q,-1.6,zc-.2),W2,85,.08,cone=72,rng=16)
    B(m,ent-1.9,ent+1.9,-2.2,-.13,0,.018,'fr_rubber')
    # vertical banner fins on the facade
    for x in(e0-7.75,): B(m,x-.05,x+.05,S(9)-1.15,S(9)-.25,6.4,12.4,'fr_steel'); [quads(m,[[(x+s*.056,S(9)-(1.10 if s>0 else .30),z),(x+s*.056,S(9)-(.30 if s>0 else 1.10),z),(x+s*.056,S(9)-(.30 if s>0 else 1.10),z+.72),(x+s*.056,S(9)-(1.10 if s>0 else .30),z+.72)]],'fr_sign0',[[(k,0),(k+1,0),(k+1,1),(k,1)]]) for s in(-1,1) for k,z in enumerate(np.arange(6.6,12.,.82))]
    # ---- roof
    B(m,-hx+3,hx-3,3,20,H-.6,H-.45,'roof'); [B(m,x0,x0+w,y0,y0+d,H-.5,H+h,mt) for x0,w,y0,d,h,mt in((-hx*.69,9,9,7,2.8,'fr_sideg'),(2,6,11,6,2.2,'concrete_dark'),(hx*.5,5,8,4,1.6,"metal"))]
    for x in np.arange(-10,0,2.6): m.box((x,12,H+.4),(2.1,3.2,1.5),'fr_zinc'); m.lathe([(.7,H+1.15),(.7,H+1.4),(.55,H+1.4),(.5,H+1.2),(.001,H+1.2)],'metal_dark',18,(x,12,0))
    for x in np.arange(-hx+6,hx-4.5,6.): m.quad((x,3.5,H-.3),(x+3.6,3.5,H-.3),(x+3.6,6.5,H+.1),(x,6.5,H+.1),'fr_back3'); m.box((x+1.8,5,H-.42),(3.8,3.2,.2),'fr_steel')
    m.tube([(-hx+.4,-.9,H+1.),(hx-.4,-.9,H+1.)],.022,'metal',6); boxes(m,[(x,-.9,H+.5) for x in np.arange(-hx+.4,hx,2.1)],(.03,.03,1.),'metal')
    # ---- lights
    for x in np.linspace(xs0+2.5,xc-2.0,7): m.light((x,2.0,2.95),W1,30,.10,rng=13)
    for x in np.linspace(xs0+3,xc-2.5,6): m.light((x,9.2,z1-.75),W2,95,.12,cone=80,rng=13); m.light((x,9.6,z2-.75),W1,75,.12,cone=80,rng=13)
    for x in np.linspace(xs0+4,xc-4,4): m.light((x,8.5,z3-.8),W1,70,.12,cone=80,rng=13); m.light((x,3.1,z3-1.2),W2,140,.2,cone=70,rng=22)
    for x in np.linspace(xc+2.5,xs1-2.5,3): m.light((x,3.9,.9),W1,190,.12,d=(0,.16,1),cone=42,rng=20); m.light((x,3.2,z3-1.),W1,260,.2,d=(0,.05,-1),cone=50,rng=22)
    for x in(xs0+6,ent+11.5,xc+8.5): m.light((x,S(5)-.35,5.7),W1,80,.1,d=(0,-.75,-1),cone=52,rng=16)
    return turned(m)
# ---------------------------------------------------------------- (B) arcade
def _scroll_h(U,V):
    """relief height of a running acanthus scroll, tile 2 x 1, 0..1"""
    H=np.zeros_like(U)
    for c,s in((.5,1),(1.5,-1),(2.5,1),(-.5,-1)):
        x=U-c; y=(V-.5)*s; q=np.hypot(x,y); th=np.arctan2(y,x)/(2*pi); p=.155; t=q/p-th; d=np.abs(t-np.round(t))*p; w=.030+.028*np.clip(q/.42,0,1); a=np.sqrt(np.clip(1-(d/w)**2,0,1))*(q<.43)*(q>.10); lob=np.clip(np.cos(th*2*pi*9+q*16),0,1)*np.clip(1-np.abs(q-.36)/.085,0,1)*(np.abs(y)<.46)*.75
        ro=np.clip(1-q/.115,0,1)**.5*(.55+.45*np.abs(np.cos(th*2*pi*3)))*(q<.115); H=np.maximum(H,np.maximum(np.maximum(a,lob),ro))
    w=.5+.36*np.cos(U*pi); d=np.abs(V-w); H=np.maximum(H,.8*np.sqrt(np.clip(1-(d/.036)**2,0,1))); 
    for c in(0.,1.,2.):
        for s in(1,-1): x=(U-c); y=(V-(.5+.33*s)); e=(x/.13)**2+(y/.10)**2; H=np.maximum(H,.75*np.sqrt(np.clip(1-e,0,1))*(.6+.4*np.abs(np.cos(x*42))))
    return H
def relief_tile(w,h,amp,nx=56,ny=28,fn=_scroll_h,mat='fr_orn'):
    """displaced strip, origin lower left at the wall plane, facing -y"""
    u=np.linspace(0,2,nx+1); v=np.linspace(0,1,ny+1); U,V=np.meshgrid(u,v); H=fn(U,V)*np.clip(np.minimum(V,1-V)/.03,0,1); X=U*w/2; Z=V*h; Y=-H*amp; gx=np.gradient(Y,axis=1)/np.gradient(X,axis=1); gz=np.gradient(Y,axis=0)/np.gradient(Z,axis=0); N=np.stack([gx,-np.ones_like(gx),gz],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); m=Mesh(); i=np.arange(X.size).reshape(X.shape); a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); return m.add(np.stack([X,Y,Z],-1).reshape(-1,3),np.r_[np.c_[a,b,c],np.c_[a,c,d]],mat,np.stack([X,Z],-1).reshape(-1,2),N.reshape(-1,3))
def worm_tile(w,h,amp,seed=0,nx=62,ny=26):
    """vermiculated (worm-carved) block face with a plain margin"""
    from scipy.ndimage import gaussian_filter as gf
    q=gf(np.random.default_rng(seed).normal(size=(ny+1,nx+1)),1.9); q/=q.std(); u=np.linspace(0,1,nx+1); v=np.linspace(0,1,ny+1); U,V=np.meshgrid(u,v); ch=np.clip(np.abs(((q*1.25)%1)-.5)/.30,0,1); e=np.minimum(np.minimum(U,1-U)*w,np.minimum(V,1-V)*h); k=e<.045; H=np.where(k,1.,.10+.90*np.clip((ch-.35)/.35,0,1)); H=np.where(e<1e-6,0.,H); X=U*w; Z=V*h; Y=-H*amp; gx=np.gradient(Y,axis=1)*nx/w; gz=np.gradient(Y,axis=0)*ny/h; N=np.stack([gx,-np.ones_like(gx),gz],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); m=Mesh(); i=np.arange(X.size).reshape(X.shape); a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); return m.add(np.stack([X,Y,Z],-1).reshape(-1,3),np.r_[np.c_[a,b,c],np.c_[a,c,d]],'fr_rus',np.stack([X,Z],-1).reshape(-1,2),N.reshape(-1,3))
def leafpatch(w,h,curl,mat='fr_orn',n=6):
    """one acanthus leaf rising from the origin, curling towards -y at the tip"""
    m=Mesh(); u=np.linspace(-1,1,7); G=[]
    for t in np.linspace(0,1,n+1): W=w/2*(np.sin(pi*min(1,t*.62+.30))**.8)*(1+.10*np.cos(t*20)); z=h*(np.sin(t*pi*.62)/np.sin(pi*.5)); y=-curl*t**2.6-.02; G.append(np.c_[u*W,y+.25*W*np.abs(u)-.012*(np.abs(u)<.1),np.full(7,z)-.10*h*np.abs(u)*t])
    G=np.stack(G); m.grid(G,mat); return m.grid(G+[0,.012,-.004],mat,flip=True)
def capital(w,h,d,mat='fr_orn',rnd=False):
    """leafy capital, width w at the shaft, height h; origin = centre of the bottom edge at the wall plane (front -y at -d)"""
    m=Mesh(); a=h*.13; W=w*1.36; 
    if rnd: m.lathe([(w/2,0),(w/2*1.02,h*.4),(w/2*1.18,h*.75),(w/2*1.34,h-a)],mat,24,(0,-d+w/2-.0,0))
    else: m.loft([np.c_[A_(q),np.full(4,z)] for q,z in [(np.array([[-k*w/2,-d*k2],[k*w/2,-d*k2],[k*w/2,.02],[-k*w/2,.02]]),z) for k,k2,z in((1,1,0),(1.02,1.05,h*.4),(1.15,1.35,h*.75),(1.28,1.7,h-a))]],mat)
    f=-d-(0 if rnd else .02)
    for row,(n,hh,cu,ww) in enumerate(((3,h*.42,.10,.40),(4,h*.66,.13,.38))):
        for i in range(n): x=(i-(n-1)/2)*w*(1.0/n)*1.02; m.merge(leafpatch(w*ww,hh,cu*w/.8),xform((x,f+(.5*abs(x)**2/w if rnd else 0)-.01*(1-row),0)))
    for s in(-1,1): 
        m.merge(leafpatch(w*.3,h*.5,.12*w),xform((s*w/2,-d*.4,0),s*pi/2)); c=(s*w*.56,f-.13*w,h*.76)
        for k,(R,T) in enumerate(((.135*w,.034*w),(.075*w,.030*w))): ring(m,c,R,T,mat,16,6)
        ball(m,c,.035*w,mat,8,5); m.tube([(s*w*.12,f-.02,h*.45),(s*w*.30,f-.05*w,h*.72),(s*w*.50,f-.10*w,h*.885)],[.022*w,.035*w,.036*w],mat,6)
    ball(m,(0,f-.10*w,h*.90),(.11*w,.06*w,.10*w),mat,10,6); B(m,-W/2,W/2,-d-.19*w,.02,h-a,h-a*.45,mat); B(m,-W/2-.03*w,W/2+.03*w,-d-.23*w,.02,h-a*.45,h,mat); return m
def baluster(h=.86,mat='fr_orn'):
    m=Mesh(); k=h/.86; m.box((0,0,.04*k),(.17,.17,.08*k),mat); m.box((0,0,.83*k),(.17,.17,.06*k),mat); p=A_([(.055,.08),(.075,.11),(.045,.15),(.05,.18),(.095,.30),(.088,.38),(.045,.55),(.038,.66),(.062,.69),(.062,.72),(.05,.74),(.06,.80)]); p[:,1]*=k; return m.lathe(p,mat,10)
def urn(h=1.3,mat='fr_orn'): m=Mesh(); return m.lathe(A_([(.001,0),(.24,0),(.24,.08),(.12,.13),(.08,.20),(.12,.24),(.30,.42),(.36,.60),(.35,.72),(.26,.78),(.25,.82),(.34,.86),(.34,.90),(.18,.96),(.10,1.06),(.12,1.12),(.07,1.22),(.001,1.30)])*[1,h/1.3],mat,20)
def bracket(w,d,h,mat='fr_orn',lite=False):
    """scrolled console: top at z=0, hangs down h, projects d towards -y"""
    m=Mesh(); t=np.linspace(0,1,15); y=-d*(.5+.5*np.cos(t*pi*.98))*(1-.10*np.sin(t*2*pi))-.03; z=-h*(.10+.90*t)-.10*h*np.sin(t*2*pi); P=np.r_[[[.0,-h],[0,0],[-d,0]],np.c_[y,z]][::1]; extx(m,P,-w/2,w/2,mat,60)
    if lite: return m.merge(leafpatch(w*.72,h*.72,d*.16,mat),xform((0,-d*.52,-h*.98),0,1,-.42))
    for s in(-1,1): ring(m,(s*w/2,-d*.80,-h*.21),.30*min(d,h)*.55,.022*(d/.4),mat,14,5,'x'); ring(m,(s*w/2,-d*.22-.02,-h*.80),.30*min(d,h)*.42,.018*(d/.4),mat,12,5,'x')
    m.merge(leafpatch(w*.72,h*.72,d*.16,mat),xform((0,-d*.52,-h*.98),0,1,-.42)); return m
def keystone(h,wt,wb,d,mat='fr_orn'):
    m=Mesh(); P=lambda y,k:[(-(wb/2)*k,y,0),((wb/2)*k,y,0),((wt/2)*k,y,h),(-(wt/2)*k,y,h)]; a,b,c=P(.05,1),P(-d+.04,1),P(-d,.86); b[2]=(wt/2,-d*1.25,h); b[3]=(-wt/2,-d*1.25,h); c[2]=(wt/2*.86,-d*1.25-.04,h*.97); c[3]=(-wt/2*.86,-d*1.25-.04,h*.97); Q=[c]
    for lo,hi in((b,c),(a,b)): Q+=[[lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]] for i in range(4)]
    quads(m,Q,mat); m.merge(leafpatch(wb*.9,h*.62,.10,mat),xform((0,-d-.02,.05),0,1,.0)); [ring(m,(s*wt*.30,-d*1.25-.03,h*.84),.085*wt/.6,.03,mat,14,5) for s in(-1,1)]; ball(m,(0,-d*1.2-.04,h*.80),(.12*wt/.6,.07,.13),mat,10,6); return m
def swag(w,drop,mat='fr_orn',seed=0):
    """garland of leaves and fruit between two knots"""
    r=np.random.default_rng(seed); m=Mesh(); t=np.linspace(-1,1,15); c=np.c_[t*w/2,-.07-.03*(1-t**2),-drop*(1-t**2)]; m.tube(c,.035+.05*(1-t**2),mat,7); q=r.uniform(-.95,.95,34); k=1-q**2; a=r.random(34)*2*pi; b=Mesh(); ball(b,(0,0,0),1.,mat,7,4); scat(m,b,np.c_[q*w/2,-.09-.05*k+np.minimum(0,.05*np.cos(a)),-drop*k+(.03+.055*k)*np.sin(a)],0.,.028+.032*k*r.random(34))
    for s in(-1,1): ring(m,(s*w/2,-.07,.02),.065,.022,mat,12,5); m.tube([(s*w/2,-.06,0),(s*(w/2+.04),-.07,-.22),(s*(w/2+.01),-.06,-.45),(s*(w/2+.05),-.05,-.62)],[.03,.045,.04,.012],mat,6)
    return m
def cartouche(w,h,mat='fr_orn'):
    m=Mesh(); ball(m,(0,0,0),(w*.33,.10,h*.36),mat,18,9); t=np.linspace(0,2*pi,41); m.tube(np.c_[np.cos(t)*w*.37*(1+.05*np.cos(t*8)),np.full(41,-.05),np.sin(t)*h*.41*(1+.05*np.cos(t*8))],.045*w,mat,7,caps=False)
    for sx in(-1,1):
        for sz in(-1,1): ring(m,(sx*w*.40,-.06,sz*h*.33),.09*w,.035*w,mat,14,5)
        m.merge(leafpatch(w*.3,h*.5,.10,mat),xform((sx*w*.44,-.02,-h*.25),sx*.4))
    m.merge(leafpatch(w*.45,h*.34,.14,mat),xform((0,-.03,h*.36))); return m
def window_fill(m,cx,zb,w,zs,y,arch,r,lit,cols=2,rows=4,mat='fr_brass_d',ci=[0]):
    """bronze frame, muntins, glass with a lit room behind (y = glass plane)"""
    top=zs+w/2 if arch else zs; i=ci[0]=ci[0]+1; q=[(cx-w/2,y,zb),(cx+w/2,y,zb),(cx+w/2,y,top),(cx-w/2,y,top)]; u0=i*3; v0=(i%5)*6; e=.02; m.quad(*q,'fr_win' if lit else 'fr_win0',((u0+e,v0+e),(u0+3-e,v0+e),(u0+3-e,v0+6-e),(u0+e,v0+6-e))); f=y-.05
    boxes(m,[(cx-w/2+.05,f,(zb+zs)/2),(cx+w/2-.05,f,(zb+zs)/2)],(.10,.10,zs-zb),mat); boxes(m,[(cx,f,zb+.06),(cx,f-.02,zs)],[(w,.10,.12),(w,.15,.13)],mat); X=cx-w/2+np.arange(1,cols)*w/cols; boxes(m,[(x,f,(zb+zs)/2) for x in X],(.07 if cols==2 else .045,.10,zs-zb),mat); Z=zb+np.arange(1,rows)*(zs-zb)/rows; boxes(m,[(cx,f+.02,z) for z in Z],(w,.05,.04),mat); boxes(m,[(x+w/cols/2,f+.02,(zb+zs)/2) for x in np.r_[cx-w/2,X]],(.03,.05,zs-zb),mat)
    if arch:
        arc(m,cx,zs,w/2-.09,[(0,-.05),(0,.05),(.09,.05)],mat,f,n=24)
        for a in(pi/4,pi/2,3*pi/4): m.tube([(cx+np.cos(a)*w*.16,f,zs+np.sin(a)*w*.16),(cx+np.cos(a)*(w/2-.06),f,zs+np.sin(a)*(w/2-.06))],.026,mat,5)
        ring(m,(cx,f,zs),w*.16,.03,mat,16,5,'y',0,pi); ring(m,(cx,f,zs),w*.33,.018,mat,20,5,'y',0,pi)
    else: B(m,cx-w/2,cx+w/2,f-.03,f+.05,zs-.10,zs,mat)
# ---- window displays (opening w, floor z=0, back wall y=d)
def bag(r):
    m=Mesh(); w,h,d=.24+.16*r.random(),.18+.12*r.random(),.10+.05*r.random(); c=['fr_leather','fr_leather_k','fr_velvet_r','fr_b_cream','fr_velvet_g','fr_b_ochre'][r.integers(6)]; m.loft([np.c_[rrect(w*k,d*q,.03,3),np.full(16,z)] for k,q,z in((1,1,0),(1.03,1.05,h*.3),(.97,.9,h*.85),(.9,.55,h))],c,smooth=True,capmat=c); t=np.linspace(0,pi,11); m.tube(np.c_[np.cos(t)*w*.27,np.zeros(11),h-.01+np.sin(t)*.13],.009,c,5); m.box((0,-d*.47,h*.70),(.05,.012,.035),'fr_brass'); return m
def flowers(r,h=.5,n=26,mat=None):
    m=Mesh(); m.merge(vase(r.integers(4)),xform((0,0,0),0,.8)); c=mat or ['fr_petal_r','fr_petal_w','fr_petal_y','fr_petal_v','fr_pink'][r.integers(5)]; a=r.random(n)*2*pi; q=np.sqrt(r.random(n)); P=np.c_[np.cos(a)*q*.24,np.sin(a)*q*.24,.32+h*(.45+.45*(1-q**2))+.06*r.normal(size=n)]; f=Mesh()
    for k in range(6): b=k*pi/3; f.quad((0,0,0),(np.cos(b-.42)*.7,np.sin(b-.42)*.7,.35),(np.cos(b)*1.05,np.sin(b)*1.05,.55),(np.cos(b+.42)*.7,np.sin(b+.42)*.7,.35),c)
    ball(f,(0,0,.22),.28,'fr_petal_y' if c!='fr_petal_y' else 'fr_choc',6,4); scat(m,f,P,r.random(n)*6,.055+.03*r.random(n)); 
    for p in P[::2]: m.tube([(0,0,.28),(p[0]*.6,p[1]*.6,(p[2]+.28)/2),p],.005,'fr_b_green',4,caps=False)
    k=60; b=r.random(k)*6.3; e=.05+.24*r.random(k); c0=np.c_[np.cos(b)*e,np.sin(b)*e,.30+h*.7*r.random(k)*(1-e)]; d=np.c_[np.cos(b),np.sin(b),r.normal(.2,.5,k)]*.11; s=np.c_[-np.sin(b),np.cos(b),b*0]*.03; quads(m,np.stack([c0,c0+d*.5+s,c0+d,c0+d*.5-s],1),'fr_leaf',np.stack([np.c_[b,e]]*4,1)); return m
def cake(r,k=0):
    m=Mesh(); z=.0; m.lathe([(.001,0),(.10,0),(.10,.015),(.015,.03),(.015,.15),(.17,.165),(.17,.18),(.001,.18)],'fr_brass',18); z=.18; R=.14; c=['fr_icing','fr_choc','fr_pink','fr_b_cream'][r.integers(4)]
    for t in range(1+k%3): h=.09+.03*r.random(); m.lathe([(R,z),(R+.004,z+.01),(R,z+h-.01),(R-.01,z+h),(.001,z+h)],c,20); a=np.arange(14)*2*pi/14; b=Mesh(); ball(b,(0,0,0),.016,['fr_petal_r','fr_icing','fr_choc'][r.integers(3)],6,4); scat(m,b,np.c_[np.cos(a)*(R-.015),np.sin(a)*(R-.015),np.full(14,z+h+.008)]); z+=h; R*=.70
    return m
def display(kind,w,h,d,seed):
    """dressed shop window facing -y: opening x -w/2..w/2, floor 0, back wall at y=d"""
    r=np.random.default_rng(seed); m=Mesh(); x=w/2; bk=['fr_velvet_r','fr_back2','fr_velvet_g','fr_back','fr_timber','fr_velvet_b','fr_cream'][(kind*2+seed)%7] if kind not in(4,5) else 'fr_timber_l'; wallz(m,-x,x,0,d,0,'fr_timber_l'); sw=['fr_timber_l','fr_plaster','fr_cream','fr_timber'][(seed+kind)%4]; wallz(m,-x,x,0,d,h,'black',True); quads(m,[[(-x,0,0),(-x,d,0),(-x,d,h),(-x,0,h)],[(x,d,0),(x,0,0),(x,0,h),(x,d,h)]],sw)
    if bk.startswith('fr_velvet'): drape(m,-x,x,d-.12,.0,h,bk,.055,.21,seed,rows=3)
    elif bk.startswith('fr_back'): wallq(m,[(-x,x,0,h)],d,bk); boxes(m,[(q,d-.03,h/2) for q in np.linspace(-x,x,6)],(.05,.05,h),'fr_brass_d'); boxes(m,[(0,d-.03,z) for z in(.9,h*.62)],(w,.05,.05),'fr_brass_d')
    else: wallq(m,[(-x,x,0,h)],d,bk); boxes(m,[(q,d-.02,h/2) for q in np.linspace(-x,x,9)],(.03,.04,h),'fr_brass_d')
    B(m,-x+.1,x-.1,.14,.95,h-.05,h-.02,'fr_panel6'); B(m,-x+.1,x-.1,.05,.09,h-.45,h,'fr_brass_d'); boxes(m,[(0,d-.22,.02)],(w-.3,.10,.03),'fr_strip')
    if kind==0:
        for i,q in enumerate((-w*.30,.02,w*.31)): b=.12+.22*(i%2); B(m,q-.38,q+.38,.55+.3*(i%2),1.3+.3*(i%2),0,b,'fr_white' if seed%2 else 'fr_granite'); m.merge(figure(seed*7+i,'walk' if (i+seed)%2 else 'stand',True,['fr_velvet_r','fr_cloth_k','fr_b_cream','fr_velvet_g','fr_b_ochre','fr_velvet_b'][(seed+i*2)%6]),xform((q,.92+.3*(i%2),b),.5*(r.random()-.5),1.08))
        for i in range(5): z=h-.5-.9*r.random(); q=(i-2)*w*.19; ring(m,(q,d-.45,z),.22+.12*r.random(),.012,'fr_brass',26,5); B(m,q-.004,q+.004,d-.454,d-.446,z+.25,h,'fr_brass_d')
    elif kind==1:
        for i,(q,b) in enumerate(zip(np.linspace(-x+.42,x-.42,5),(.35,.85,1.25,.75,.30))): B(m,q-.26,q+.26,.55,1.05,0,b,'fr_brass_d' if i%2 else 'fr_white'); m.merge(bag(r),xform((q,.8,b),.5*(r.random()-.5),1.25)); m.merge(bag(r),xform((q,.30,.0),.8*(r.random()-.5),1.1)); L=.7+1.1*r.random(); ball(m,(q+.1,1.35,h-L),.15,'fr_shade',14,9); B(m,q+.096,q+.104,1.346,1.354,h-L+.1,h,'fr_brass_d')
        books(m,-x+.1,x-.1,d-.3,1.9,r,.3); B(m,-x,x,d-.42,d-.1,1.86,1.9,'fr_timber')
    elif kind==2:
        for j,(y,b) in enumerate(((.35,.0),(.80,.45),(1.25,.95),(1.6,1.5))): 
            if b>0: B(m,-x+.1,x-.1,y-.24,y+.24,b-.05,b,'fr_timber'); boxes(m,[(-x+.15,y,b/2),(x-.15,y,b/2)],(.05,.4,b),'fr_brass_d')
            for q in np.arange(-x+.3,x-.2,.44): m.merge(flowers(r,.38+.12*r.random(),20),xform((q+.08*r.random(),y,b),r.random()*6,.85+.25*r.random()))
        for i in range(4): q=(i-1.5)*w*.24; m.merge(flowers(r,.3,18),xform((q,.9,h-1.1-.5*r.random()),0,.8))
    elif kind==3:
        for j,(y,b) in enumerate(((.35,.42),(.78,.85),(1.2,1.30))): B(m,-x+.12,x-.12,y-.2,y+.2,b-.035,b,'fr_white'); boxes(m,[(s*(x-.2),y,b/2) for s in(-1,0,1)],(.04,.04,b),'fr_brass'); [m.merge(cake(r,r.integers(3)),xform((q,y,b),0,.95+.35*r.random())) for q in np.arange(-x+.34,x-.2,.42)]
        for q in(-w*.32,0,w*.32): n=60; t=np.arange(n); k=t/n; b=Mesh(); ball(b,(0,0,0),(.045,.045,.028),['fr_pink','fr_petal_y','fr_b_green'][int(q>0)+int(q>=0)],8,4); scat(m,b,np.c_[q+np.cos(t*.9)*.17*(1-k),1.62+np.sin(t*.9)*.17*(1-k),1.35+k*.75]); B(m,q-.25,q+.25,1.4,1.85,0,1.34,'fr_brass_d')
        for i in range(4): L=.8+.2*(i%2); scat(m,pendant(L,0,False),[((i-1.5)*w*.24,.8,h-L)],0.,.9)
    elif kind==4:
        shelfwall(m,-x+.05,x-.05,d-.02,0,h-.5,r,.9,7,'fr_back',(.15,.65,.2),lod=False); m.merge(table(1.5,.7,r,0,.6),xform((-.5,.75,0))); m.merge(sofa(seed),xform((1.05,.95,0),.5,.55)); scat(m,pendant(1.6,2),[(-.4,.75,h-1.6)])
    elif kind==5:
        shelfwall(m,-x+.05,x-.05,d-.02,.6,h-.6,r,.9,6,'fr_back3',(1.,.0,.0),lod=False)
        for i,q in enumerate(np.linspace(-x+.5,x-.5,4)): b=.4+.35*(i%2); B(m,q-.22,q+.22,.5,.94,0,b,'fr_granite'); scat(m,bottle(i,['fr_amber2','fr_g_clear','fr_amber','fr_g_green'][i],'fr_brass'),[(q,.72,b)],0.,2.6+.6*r.random())
    return m
def rail_iron(m,path,z,h,sp=.135,mat='canopy',ornsp=1.2):
    """ornamental cast iron railing along a plan polyline"""
    P=A_(path,float); d=np.linalg.norm(np.diff(P,axis=0),axis=1); L=np.r_[0,np.cumsum(d)]; at=lambda s:np.c_[np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])]; ang=lambda s:np.arctan2(*(at(s+.03)-at(s-.03)).T[::-1]); mt='fr_'+mat; c=np.c_[P,np.full(len(P),0.)]
    m.tube(c+[0,0,z+h],.042,mt,8); [m.tube(c+[0,0,z+q],.020,mt,6) for q in(.08,h*.30,h-.16)]; s=np.arange(sp/2,L[-1],sp); boxes(m,np.c_[at(s),np.full(len(s),z+h*.5)],(.020,.020,h-.08),mt,ang(s)); b=Mesh(); ball(b,(0,0,0),(.032,.032,.045),mt,6,4); scat(m,b,np.c_[at(s),np.full(len(s),z+h*.62)]); k=Mesh(); ring(k,(0,0,h-.10),.045,.010,mt,8,4); ring(k,(0,0,.185),.055,.010,mt,8,4); scat(m,k,np.c_[at(s+sp/2),np.full(len(s),z)],ang(s))
    s=np.arange(0,L[-1]+.01,L[-1]/max(1,round(L[-1]/ornsp))); boxes(m,np.c_[at(s),np.full(len(s),z+h*.52)],(.075,.075,h*1.04),mt,ang(np.clip(s,.05,L[-1]-.05))); f=Mesh(); ball(f,(0,0,h+.13),.075,mt,10,6); f.box((0,0,h+.045),(.11,.11,.05),mt); scat(m,f,np.c_[at(s),np.full(len(s),z)]); s=(s[1:]+s[:-1])/2; o=Mesh(); ring(o,(0,-.02,h*.55),.19*h,.016,mt,20,5); ring(o,(0,-.02,h*.55),.10*h,.014,mt,14,5); [ring(o,(.19*h*np.cos(a),-.02,h*.55+.19*h*np.sin(a)),.05*h,.012,mt,8,4) for a in np.arange(4)*pi/2+pi/4]; ball(o,(0,-.02,h*.55),.045*h,'fr_brass',8,5); scat(m,o,np.c_[at(s),np.full(len(s),z)],ang(s))
def _path(segs,base=0.):
    """plan polyline from (x0,x1,projection) intervals, street towards -y"""
    P=[]
    for a,b,o in segs:
        for q in((a,base-o),(b,base-o)):
            if not P or np.hypot(P[-1][0]-q[0],P[-1][1]-q[1])>1e-4: P.append(q)
    out=[P[0]]
    for i in range(1,len(P)-1):
        a,b,c=out[-1],P[i],P[i+1]
        if abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))>1e-6: out.append(b)
    return A_(out+[P[-1]])
def pilaster(w,h,d,ch,flutes=5,mat='fr_ash'):
    """fluted pilaster with base and leafy capital, origin bottom centre on the wall"""
    m=Mesh(); p=[(-w*.60,0),(w*.60,0)]; pa=lambda k,q:A_([(-w/2-k,.02),(-w/2-k,-q),(w/2+k,-q),(w/2+k,.02)]); B(m,-w/2-.10,w/2+.10,-d-.10,.02,0,.20,'fr_orn'); sweep(m,pa(0,d),[(0,.20),(.09,.20),(.105,.25),(.09,.31),(.05,.33),(.045,.38),(.06,.40),(.065,.44),(.05,.48),(.01,.50),(0,.52)],'fr_orn',60)
    z0,z1=.5,h-ch; f=flutes; X=[(-w/2,-d)]; e=w*.09; q=(w-2*e)/f
    for i in range(f):
        c=-w/2+e+q*(i+.5); a=np.linspace(pi,0,7); X+= [(c+q*.40*np.cos(t),-d+q*.36*np.sin(t)) for t in a]
    X+= [(w/2,-d)]; X=A_(X); m.loft([np.c_[X,np.full(len(X),z)] for z in(z0+.22,z1-.20)],mat,closed=False); B(m,-w/2,w/2,-d,.02,z0-.02,z0+.22,mat); B(m,-w/2,w/2,-d,.02,z1-.20,z1,mat); wallsides=[[(-w/2,.02,z0),(-w/2,-d,z0),(-w/2,-d,z1),(-w/2,.02,z1)],[(w/2,-d,z0),(w/2,.02,z0),(w/2,.02,z1),(w/2,-d,z1)]]; quads(m,wallsides,mat); B(m,-w/2-.03,w/2+.03,-d-.03,.02,z1-.16,z1-.10,'fr_orn'); m.merge(capital(w,ch,d),xform((0,0,z1))); return m
def halfcolumn(r,h,ch,mat='fr_ash'):
    """engaged fluted column standing free by 3/4"""
    m=Mesh(); c=(0,-r*.55); B(m,-r*1.35,r*1.35,c[1]-r*1.35,.02,0,.24,'fr_orn'); m.lathe([(r*1.28,.24),(r*1.33,.31),(r*1.28,.38),(r*1.12,.41),(r*1.10,.47),(r*1.19,.52),(r*1.17,.58),(r*1.04,.61),(r,.66)],'fr_orn',36,(*c,0)); n=20; a=np.arange(n*6)/(n*6)*2*pi; fl=np.clip(np.abs(((a*n/(2*pi))%1)-.5)/.40,0,1); k=1-.060*np.sqrt(1-fl**2); z0,z1=.64,h-ch; Z=np.linspace(z0,z1,6)
    R=[np.c_[c[0]+r*(1-.13*((z-z0)/(z1-z0))**1.6)*(k if 0<i<5 else 1)*np.cos(a),c[1]+r*(1-.13*((z-z0)/(z1-z0))**1.6)*(k if 0<i<5 else 1)*np.sin(a),np.full(len(a),z)] for i,z in enumerate([z0,z0+.12,Z[2],Z[3],z1-.12,z1])]; m.loft(R,mat,True,True); m.lathe([(r*.92,z1-.07),(r*.95,z1-.04),(r*.92,z1)],'fr_orn',30,(*c,0)); m.merge(capital(2*r*.88,ch,r*1.55,rnd=True),xform((0,0,z1))); return m
def pediment(w,h,d,seg,mat='fr_orn'):
    """window hood on two brackets, triangular or segmental; z=0 is the underside of the cornice"""
    m=Mesh(); pr=[(0,0),(d*.35,.0),(d*.42,.07),(d*.75,.10),(d*.95,.12),(d,.19),(d,.24),(0,.26)]; x=w/2; sweep(m,_path([(-x,x,0.)]),pr,mat); B(m,-x,x,-d,.01,.10,.24,mat); n=16 if seg else 2; t=np.linspace(-1,1,n+1); z=.26+h*((1-t**2) if seg else (1-np.abs(t))); y=[(0,0),(-d*.62,0),(-d*.70,.05),(-d*.95,.08),(-d,.14),(-d,.18),(0,.20)]
    for i in range(n):
        a,b=np.array([t[i]*(x+.02),z[i]]),np.array([t[i+1]*(x+.02),z[i+1]]); P=A_(y); Q=np.stack([np.stack([np.full(len(P)-1,a[0]),P[:-1,0],a[1]+P[:-1,1]],1),np.stack([np.full(len(P)-1,b[0]),P[:-1,0],b[1]+P[:-1,1]],1),np.stack([np.full(len(P)-1,b[0]),P[1:,0],b[1]+P[1:,1]],1),np.stack([np.full(len(P)-1,a[0]),P[1:,0],a[1]+P[1:,1]],1)],1); quads(m,Q,mat); m.quad((a[0],-.06,.2),(b[0],-.06,.2),(b[0],-.06,b[1]+.02),(a[0],-.06,a[1]+.02),mat)
        k=max(1,int(np.hypot(*(b-a))/.16)); s=(np.arange(k)+.5)/k; boxes(m,np.c_[a[0]+(b[0]-a[0])*s,np.full(k,-d*.50),a[1]+(b[1]-a[1])*s-.045],(.075,d*.30,.09),mat)
    ball(m,(0,-.10,.26+h*.42),(.20,.09,.24),mat,14,7); [m.merge(leafpatch(.26,.55*h+.25,.10),xform((s*.36,-.06,.28),0,1,0,s*.9)) for s in(-1,1)]
    for s in(-1,1): m.merge(bracket(.20,d*.72,.62),xform((s*(x-.20),0,0)))
    return m
def lantern():
    """bracket lantern on a pier, origin on the wall"""
    m=Mesh(); k='fr_canopy'; c=(0,-.42); m.lathe([(.001,-.30),(.05,-.27),(.09,-.22),(.10,-.18)],k,8,(*c,0)); m.lathe([(.10,-.18),(.155,.24)],'fr_lantern',6,(*c,0),False); m.lathe([(.18,.24),(.19,.27),(.10,.38),(.05,.42),(.05,.47),(.015,.56),(.001,.62)],k,12,(*c,0)); [m.tube([(c[0]+.10*np.cos(a),c[1]+.10*np.sin(a),-.18),(c[0]+.158*np.cos(a),c[1]+.158*np.sin(a),.24)],.011,k,5) for a in np.arange(6)*pi/3]; m.tube([(0,0,-.30),(0,-.18,-.42),(0,-.36,-.38),(0,-.42,-.28)],.022,k,6); m.tube([(0,0,-.05),(0,-.10,-.14),(0,-.14,-.30)],.014,k,5); m.box((0,-.02,-.2),(.14,.05,.5),k); return m
def arcade(length=80):
    r=np.random.default_rng(11); m=Mesh(); n=int(round(length/5.)); W=length/n; hx=length/2; X=-hx+W*(np.arange(n)+.5); mid=n//2; pav=np.array([i in(0,1,n-2,n-1,mid-1,mid) for i in range(n)]); off=np.where(pav,.55,0.); ox=lambda x:off[int(np.clip((x+hx)//W,0,n-1))]; piers=-hx+W*np.arange(n+1); po=np.array([max(off[max(0,i-1)],off[min(n-1,i)]) for i in range(n+1)]); col=np.array([i in(0,1,2,n-2,n-1,n,mid-1,mid,mid+1) for i in range(n+1)]); entr=(mid-1,mid); D=22.
    pie=np.clip(piers,-hx+.75,hx-.75); segs=[(-hx+W*i,-hx+W*(i+1),off[i]) for i in range(n)]
    def ress(w,d):   # wall line with breaks forward at the piers
        S=[]; x=-hx
        for i,p in enumerate(pie):
            a,b=(-hx if i==0 else p-w/2),(hx if i==n else p+w/2)
            if a>x+1e-6: S.append((x,a,ox((x+a)/2)))
            S.append((a,b,po[i]+d)); x=b
        return _path(S)
    plain=_path(segs)
    # ---- body
    B(m,-hx,hx,1.2,D,8.3,31.6,'fr_side'); B(m,-hx,hx,5.2,D,0,8.3,'fr_side'); [B(m,*sorted((q*hx,q*(hx-.4))),.6,5.3,0,8.3,'fr_ash') for q in(-1,1)]; wallz(m,-hx,hx,0,D,31.62,'roof'); 
    for i in range(1,n):  # returns of the pavilions
        a,b=off[i-1],off[i]; x=-hx+W*i
        if a!=b: q=[(x,-max(a,b),0),(x,0,0),(x,0,31.5),(x,-max(a,b),31.5)]; quads(m,[q if a>b else q[::-1]],'fr_ash',[[(p[1],p[2]) for p in (q if a>b else q[::-1])]])
    for s in(-1,1): q=[(s*hx,-.55,0),(s*hx,1.3,0),(s*hx,1.3,31.5),(s*hx,-.55,31.5)]; q=q if s>0 else q[::-1]; quads(m,[q],'fr_ash',[[(p[1],p[2]) for p in q]])
    # ================= ground order (0..9)
    zt=6.0; ow=3.45; dep=.62
    for i,x in enumerate(X):
        y=-off[i]; opening(m,x-W/2,x+W/2,0,8.3,x,ow,.0 if i in entr else .62,zt,y,dep,'fr_rus',False)
        # flat arch: splayed voussoirs + keystone
        k=9; a=np.linspace(-1,1,k+1); lo,hi=zt+.02,zt+1.02
        for j in range(k):
            if j==k//2: continue
            f=lambda t,z:(x+t*(ow/2+.02)+t*(z-lo)*.42); g=.022; P=lambda yy,e:[(f(a[j],lo)+g+e,yy,lo+e),(f(a[j+1],lo)-g-e,yy,lo+e),(f(a[j+1],hi)-g-e,yy,hi-e),(f(a[j],hi)+g+e,yy,hi-e)]; q0,q1,q2=P(y,0),P(y-.09,0),P(y-.13,.04); quads(m,[q2]+[[u[t],u[(t+1)%4],v[(t+1)%4],v[t]] for u,v in((q1,q2),(q0,q1)) for t in range(4)],'fr_rus')
        m.merge(keystone(1.25,.74,.50,.26),xform((x,y,zt-.10)))
        # granite plinth
        if i not in entr: B(m,x-W/2,x+W/2,y-.16,y+.3,0,.50,'fr_granite'); B(m,x-W/2,x+W/2,y-.13,y+.3,.50,.62,'fr_granite')
        else:
            for s in(-1,1): B(m,*sorted((x+s*ow/2,x+s*W/2)),y-.16,y+.3,0,.62,'fr_granite')
        # bronze shop front
        gy=y+.34; k='fr_brass_d'; z0=.62; zh=4.75
        if i not in entr:
            t=display([0,2,1,3,5,0,4,0,0,3,1,0,2,4,5,1][i%16],ow-.14,zt-z0-.12,1.75,i*5+3); m.merge(t,xform((x,gy+.06,z0+.10))); shelfwall(m,x-ow/2+.25,x+ow/2-.25,gy+1.80,z0+.55,zt-1.3,r,.95,6,'fr_back3'); B(m,x-ow/2,x+ow/2,gy+1.90,gy+2.0,0,zt,'black')
            for q in(-ow/2+.05,ow/2-.05): B(m,x+q-.05,x+q+.05,gy-.09,gy+.08,z0,zt,k)
            for q in(-ow/6,ow/6): B(m,x+q-.028,x+q+.028,gy-.06,gy+.05,z0,zt,k)
            B(m,x-ow/2,x+ow/2,gy-.12,gy+.1,z0,z0+.14,k); wallq(m,[(x-ow/2+.1,x+ow/2-.1,z0+.14,zt-.1)],gy,'glass')
        else:   # main doors, glazed vestibule behind
            z0=0; wallz(m,x-ow/2,x+ow/2,y,gy+4.4,.03,'fr_floor'); wallz(m,x-ow/2-1,x+ow/2+1,gy,gy+4.4,zt-.1,'fr_cream',True); wallq(m,[(x-ow/2-1,x+ow/2+1,0,zt)],gy+4.2,'fr_timber'); quads(m,[[(x-ow/2-.1,gy,0),(x-ow/2-.1,gy+4.2,0),(x-ow/2-.1,gy+4.2,zt),(x-ow/2-.1,gy,zt)],[(x+ow/2+.1,gy+4.2,0),(x+ow/2+.1,gy,0),(x+ow/2+.1,gy,zt),(x+ow/2+.1,gy+4.2,zt)]],'fr_ash'); shelfwall(m,x-1.4,x+1.4,gy+4.18,.03,3.4,r,.95,6,'fr_back3',(.8,.05,.15)); m.merge(chandelier(),xform((x,gy+2.1,3.4))); B(m,x-1.2,x+1.2,gy+.9,gy+1.2,zt-.16,zt-.12,'fr_panel')
            for s in(-1,1):
                a=x+s*.70; 
                for e in(-1,1): B(m,a+e*.62-.05,a+e*.62+.05,gy-.05,gy+.05,.03,2.9,'fr_brass')
                for z,h in((.03,.32),(1.0,.08),(2.78,.12)): B(m,a-.62,a+.62,gy-.045,gy+.045,z,z+h,'fr_brass')
                wallq(m,[(a-.6,a+.6,.35,2.8)],gy,'glass'); m.tube([(a-s*.45,gy-.05,1.1),(a-s*.45,gy-.13,1.15),(a-s*.45,gy-.13,1.75),(a-s*.45,gy-.05,1.8)],.018,'fr_gold',6)
            B(m,x-ow/2,x+ow/2,gy-.10,gy+.1,2.9,3.12,k); wallq(m,[(x-ow/2,x+ow/2,3.12,zh)],gy,'glass'); [B(m,x+q-.04,x+q+.04,gy-.06,gy+.05,.03,zh,k) for q in(-ow/2+.04,ow/2-.04,-1.36,1.36)]
        # transom with metalwork
        B(m,x-ow/2,x+ow/2,gy-.13,gy+.08,zh-.06,zh+.10,k); B(m,x-ow/2,x+ow/2,gy-.10,gy+.08,zt-.12,zt,k); zz=(zh+zt)/2
        for j,q in enumerate(np.linspace(-ow/2+.62,ow/2-.62,3)): R=.50; [ring(m,(x+q+a_,gy-.05,zz+b_),.115,.014,'fr_brass',12,5) for a_ in(-.55,.55) for b_ in(-.40,.40)]; ring(m,(x+q,gy-.05,zz),R*.92,.020,'fr_brass',22,5); ring(m,(x+q,gy-.05,zz),R*.42,.016,'fr_brass',14,5); [m.tube([(x+q+R*.42*np.cos(a),gy-.05,zz+R*.42*np.sin(a)),(x+q+R*.92*np.cos(a),gy-.05,zz+R*.92*np.sin(a))],.012,'fr_brass',4,caps=False) for a in np.arange(8)*pi/4+pi/8]
    cz=np.arange(.64,8.0,.67); pw=W-ow-.06
    WT=[worm_tile(pw-.12,.525,.028,q) for q in range(3)]
    for i in range(n+1):
        for sd in(-1,1):   # each half pier follows its own bay plane
            j=i-1 if sd<0 else i
            if j<0 or j>=n: continue
            y=-off[j]; x=-hx+W*i; same=0<i<n and off[i-1]==off[i]; h=np.arange(len(cz)); two=(h%2==1)|(not same); zc_=cz+.335; q=zc_<8.2
            if same and sd>0:
                k=q&(h%2==0); cblocks(m,np.c_[np.full(k.sum(),x),np.full(k.sum(),y),zc_[k]],(pw,.13,.645),.055,'fr_rus')
                for g in np.nonzero(k&(zc_<5.6))[0]: scat(m,WT[(i*3+g)%3],[(x-pw/2+.06,y-.127,zc_[g]-.2625)],0.,[1.,1.,1.])
            k=q&two; wd=pw/2-.015; cblocks(m,np.c_[np.full(k.sum(),x+sd*(wd/2+.015)),np.full(k.sum(),y),zc_[k]],(wd,.13,.645),.055,'fr_rus')
    scat(m,lantern(),[(p,-po[i]-.125,3.35) for i,p in enumerate(pie)]); 
    # pier faces between windows get plain bossage above the plinth, then the entablature
    ga=[(0,8.3),(.10,8.3),(.10,8.44),(.14,8.46),(.14,8.60),(.17,8.62),(.17,8.74),(.24,8.80),(.30,8.86),(.34,8.96),(.34,9.0),(.52,9.02),(.55,9.08),(.55,9.18),(.60,9.20),(.62,9.26),(.05,9.34),(0,9.34)]; sweep(m,plain,ga,'fr_orn')
    # ================= canopy
    L=min(33.,hx-5); e=5.55; t=np.linspace(pi,0,161); cp=np.c_[L*np.sign(np.cos(t))*np.abs(np.cos(t))**(2/5.),-.0-e*np.abs(np.sin(t))**(2/2.6)]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cp,axis=0),axis=1))]; q=np.linspace(0,s[-1],150); cp=np.c_[np.interp(q,s,cp[:,0]),np.interp(q,s,cp[:,1])]; pj=lambda x:e*(1-(np.minimum(np.abs(x)/L,1))**5)**(1/2.6)
    zc=6.5; body=[(-.55,zc),(-.50,zc-.10),(-.12,zc-.10),(-.10,zc-.04),(.0,zc-.04),(.05,zc-.07),(.10,zc-.02),(.16,zc+.08),(.17,zc+.18),(.10,zc+.24),(.10,zc+.30)]; sweep(m,cp,body,'fr_canopy',45,False,True); sweep(m,cp,[(-.33,zc-.10),(-.33,zc-.12),(-.225,zc-.12),(-.225,zc-.10)],'fr_line',1,False,True)
    th=np.linspace(0,1,9); sweep(m,cp,np.c_[.10+.20*np.sin(th*pi*.62),zc+.30+.95*th],'fr_band',60,False,True); o=.10+.20*np.sin(pi*.62); zk=zc+1.25; sweep(m,cp,[(o,zk),(o+.05,zk),(o+.06,zk+.05),(o+.13,zk+.07),(o+.20,zk+.14),(o+.21,zk+.22),(o+.21,zk+.34),(o+.13,zk+.36),(o+.12,zk+.42),(-.10,zk+.42)],'fr_canopy',50,False,True); zd=zk+.40
    d=np.gradient(cp,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); nn=np.c_[d[:,1],-d[:,0]]; f=lambda s0:(np.c_[np.interp(s0,q,cp[:,0]),np.interp(s0,q,cp[:,1])],np.c_[np.interp(s0,q,nn[:,0]),np.interp(s0,q,nn[:,1])]); sr=np.arange(.6,q[-1],1.18); a,b=f(sr); az=np.arctan2(b[:,1],b[:,0])+pi/2
    rb=Mesh(); G=[(.105+.20*np.sin(k*pi*.62)+.035,zc+.28+.98*k) for k in np.linspace(0,1,7)]; [rb.quad((-.03,-u[0],u[1]),(.03,-u[0],u[1]),(.03,-v[0],v[1]),(-.03,-v[0],v[1]),'fr_brass_d') for u,v in zip(G[:-1],G[1:])]; [rb.quad((sx*.03,-(u[0]-.05*(sx<0)*1.),u[1]),(sx*.03,-(u[0]-.05*(sx>0)),u[1]),(sx*.03,-(v[0]-.05*(sx>0)),v[1]),(sx*.03,-(v[0]-.05*(sx<0)),v[1]),'fr_brass_d') for sx in(-1,1) for u,v in zip(G[:-1],G[1:])]; scat(m,rb,np.c_[a,a[:,0]*0],az)
    sweep(m,cp,[(.265,zc+.72),(.305,zc+.735),(.305,zc+.765),(.27,zc+.78)],'fr_brass_d',10,False,True); st=Mesh(); ball(st,(0,-.40,zk+.24),(.05,.04,.05),'fr_brass',8,5); sr2=np.arange(.3,q[-1],.42); a2,b2=f(sr2); scat(m,st,np.c_[a2+b2*.05,a2[:,0]*0],np.arctan2(b2[:,1],b2[:,0])+pi/2)
    inn=cp+nn*-.5; inn[:,1]=np.minimum(inn[:,1],.0); cl=np.r_[inn,[[inn[-1,0],.02],[inn[0,0],.02]]]; k=np.arange(len(inn)-1); quads(m,np.stack([np.c_[inn[k+1],np.full(len(k),zc)],np.c_[inn[k],np.full(len(k),zc)],np.c_[inn[k,0],np.zeros(len(k)),np.full(len(k),zc)],np.c_[inn[k+1,0],np.zeros(len(k)),np.full(len(k),zc)]],1),'fr_soffit'); quads(m,np.stack([np.c_[cp[k],np.full(len(k),zd)],np.c_[cp[k+1],np.full(len(k),zd)],np.c_[cp[k+1,0],np.zeros(len(k)),np.full(len(k),zd)],np.c_[cp[k,0],np.zeros(len(k)),np.full(len(k),zd)]],1),'fr_slate')
    for j,x in enumerate(np.arange(-L+1.3,L-1,1.45)):
        g=pj(x)-.75; o=ox(x)
        if g-o<.8: continue
        l=(g-o)*(.50+.20*(j%3)/2); yc=-(o+.35+(g-o-.35)*(.62 if j%2 else .52)); l=min(l,2*(g+yc),2*(-yc-o-.2)); B(m,x-.028,x+.028,yc-l/2,yc+l/2,zc-.024,zc-.004,'fr_bar'); B(m,x-.075,x+.075,yc-l/2-.03,yc+l/2+.03,zc-.012,zc-.002,'fr_canopy')
        B(m,x+.725-.012,x+.725+.012,-g,-o,zc-.016,zc-.001,'black'); m.lathe([(.075,zc-.03),(.08,zc-.005)],'fr_brass',12,(x+.725,-(o+.9),0),False); m.lathe([(.001,zc-.02),(.07,zc-.018)][::-1],'fr_bulb2',10,(x+.725,-(o+.9),0))
    for y in(-1.9,-3.4): xx=L*(1-(min(1,(-y+.5)/e))**2.6)**.2; B(m,-xx,xx,y-.012,y+.012,zc-.015,zc-.001,'black')
    rail_iron(m,cp[2:-2]-nn[2:-2]*.02,zd+.02,1.02)
    for p in pie:   # tie rods from canopy to wall
        if pj(p)>2: m.tube([(p-.0,-pj(p)+.55,zd+.1),(p,-ox(p)-.45,12.6)],.022,'fr_canopy',6); ball(m,(p,-ox(p)-.42,12.6),.09,'fr_canopy',10,6)
    # ================= piano nobile (9.34..17.2)
    z0=9.34; zb,ws,wsp=10.45,2.75,14.75; ph=17.2-z0
    for i,x in enumerate(X):
        y=-off[i]; opening(m,x-W/2,x+W/2,z0,17.2,x,ws,zb,wsp,y,.55,'fr_ash'); arc(m,x,wsp,ws/2,[(-.02,-.02),(-.02,.07),(.03,.10),(.08,.10),(.10,.06),(.20,.06),(.22,.10),(.26,.14),(.33,.15),(.36,.12),(.37,0)],'fr_orn',y,n=28)
        for s in(-1,1):
            a=x+s*(ws/2+.17); B(m,a-.17,a+.17,y-.07,y+.05,zb,wsp-.28,'fr_ash'); B(m,a-.10,a+.10,y-.10,y,zb+.4,wsp-.7,'fr_orn'); sweep(m,_path([(a-.20,a+.20,-y)]),[(0,wsp-.28),(.08,wsp-.28),(.10,wsp-.22),(.08,wsp-.18),(.12,wsp-.14),(.17,wsp-.06),(.17,wsp),(0,wsp)],'fr_orn')
            m.merge(leafpatch(.62,.95,.14),xform((x+s*(ws/2+.42),y-.02,wsp+.98),0,.9,0,s*.6)); ring(m,(x+s*1.50,y-.04,wsp+1.38),.24,.045,'fr_orn',16,6); ball(m,(x+s*1.50,y-.05,wsp+1.38),(.13,.08,.13),'fr_orn',10,6)
        m.merge(keystone(1.05,.66,.44,.24),xform((x,y,wsp+ws/2-.10))); window_fill(m,x,zb,ws,wsp,y+.42,True,r,r.random()<.62,2,4)
        # window balustrade and sill
        B(m,x-ws/2-.42,x+ws/2+.42,y-.46,y+.1,zb-.20,zb-.06,'fr_orn'); B(m,x-ws/2-.36,x+ws/2+.36,y-.40,y,zb+.78,zb+.90,'fr_orn'); q=np.arange(x-ws/2+.02,x+ws/2,.235); scat(m,baluster(.84),np.c_[q,np.full(len(q),y-.25),np.full(len(q),zb-.06)]); [B(m,x+s*(ws/2+.22)-.14,x+s*(ws/2+.22)+.14,y-.40,y,zb-.06,zb+.78,'fr_orn') for s in(-1,1)]; scat(m,bracket(.24,.40,.55),[(x+s*(ws/2+.16),y,zb-.20) for s in(-1,1)])
    pil=pilaster(.86,ph,.20,1.02); hc=halfcolumn(.44,ph-.0,1.05); P=[(p,-po[i],z0) for i,p in enumerate(pie)]; ped=.0
    scat(m,pil,[p for i,p in enumerate(P) if not col[i]]); scat(m,hc,[p for i,p in enumerate(P) if col[i]])
    # entablature with carved frieze
    z=17.2; E=[(0,z),(.06,z),(.06,z+.16),(.09,z+.17),(.09,z+.34),(.13,z+.38),(.15,z+.44),(.15,z+.46),(.04,z+.48),(.04,z+1.16),(.09,z+1.18),(.12,z+1.24),(.12,z+1.28),(.16,z+1.30),(.16,z+1.46),(.20,z+1.48),(.26,z+1.55),(.30,z+1.58),(.66,z+1.60),(.68,z+1.64),(.68,z+1.76),(.74,z+1.80),(.80,z+1.88),(.80,z+1.92),(.1,z+2.0),(0,z+2.0)]; pe=ress(1.12,.16); sweep(m,pe,E,'fr_orn')
    tl=relief_tile(1.24,.62,.085,44,21); 
    def band(path,z,tile,tw,o):
        for a,b in zip(path[:-1],path[1:]):
            if abs(a[1]-b[1])<1e-6 and b[0]-a[0]>.5: k=max(1,int(round((b[0]-a[0])/tw))); s=(b[0]-a[0])/k; scat(m,tile,[(a[0]+s*j,a[1]-o,z) for j in range(k)],0.,np.tile([s/tw,1,1],(k,1)))
    band(pe,z+.51,tl,1.24,.035)
    def along(path,proto,z,o,sp):
        for a,b in zip(path[:-1],path[1:]):
            if abs(a[1]-b[1])<1e-6 and b[0]-a[0]>sp*.8: k=max(1,int((b[0]-a[0])/sp)); xx=a[0]+(np.arange(k)+.5)*(b[0]-a[0])/k; scat(m,proto,np.c_[xx,np.full(k,a[1]-o),np.full(k,z)])
    dn=Mesh(); boxes(dn,[(0,-.05,.08)],(.10,.11,.16),'fr_orn'); along(pe,dn,z+1.30,.15,.19); eg=Mesh(); ball(eg,(0,0,0),(.062,.05,.075),'fr_orn',6,4); along(pe,eg,z+1.53,.22,.17); bd=Mesh(); ball(bd,(0,0,0),.026,'fr_orn',6,4); along(pe,bd,z+.41,.15,.10)
    B(m,-hx,hx,-.02,.2,19.2,19.3,'fr_orn')
    # ================= upper floor (19.2..26.2)
    z0=19.2; zb,ws,zh=20.25,2.25,24.15
    for i,x in enumerate(X):
        y=-off[i]; opening(m,x-W/2,x+W/2,z0,26.2,x,ws,zb,zh,y,.5,'fr_ash',False); window_fill(m,x,zb,ws,zh,y+.38,False,r,r.random()<.5,2,4)
        for s in(-1,1): a=x+s*(ws/2+.13); B(m,a-.13,a+.13,y-.09,y,zb-.05,zh+.02,'fr_orn'); B(m,a-.055,a+.055,y-.12,y,zb+.1,zh-.15,'fr_orn')
        B(m,x-ws/2-.26,x+ws/2+.26,y-.09,y,zh,zh+.30,'fr_orn'); m.merge(relief_tile(ws,.24,.05,44,12),xform((x-ws/2,y-.09,zh+.03))); m.merge(pediment(ws+1.10,.62 if i%2 else .50,.44,i%2==0),xform((x,y,zh+.42))); B(m,x-ws/2-.4,x+ws/2+.4,y-.30,y+.1,zb-.18,zb-.03,'fr_orn'); scat(m,bracket(.2,.26,.5),[(x+s*(ws/2+.13),y,zb-.18) for s in(-1,1)])
        if pav[i]: B(m,x-ws/2-.4,x+ws/2+.4,y-.72,y,zb-.18,zb-.03,'fr_orn'); xs=np.linspace(x-ws/2-.36,x+ws/2+.36,13); [m.tube([(q,y-.66,zb),(q,y-.80,zb+.25),(q,y-.78,zb+.55),(q,y-.66,zb+.9)],.014,'fr_canopy',5) for q in xs]; m.tube([(xs[0],y,zb+.9),(xs[0],y-.66,zb+.9),(xs[-1],y-.66,zb+.9),(xs[-1],y,zb+.9)],.028,'fr_canopy',6); scat(m,bracket(.24,.62,.7),[(x+s*(ws/2+.13),y,zb-.18) for s in(-1,1)])
        m.merge(swag(1.5,.26,seed=i),xform((x,y-.02,25.86),0,.9)) if i%2 else m.merge(relief_tile(1.9,.34,.06,44,16),xform((x-.95,y-.01,25.72)))
    up=pilaster(.72,26.2-z0,.14,.80,3); scat(m,up,[(p,-po[i],z0) for i,p in enumerate(pie)])
    # ================= attic (26.2..29.4)
    z=26.2; pa=ress(.98,.10); sweep(m,pa,[(0,z),(.05,z),(.05,z+.18),(.09,z+.20),(.09,z+.34),(.16,z+.40),(.30,z+.44),(.32,z+.52),(.32,z+.58),(.02,z+.64),(0,z+.64)],'fr_orn'); along(pa,eg,z+.39,.13,.17); sweep(m,_path([(-hx,hx,.0)]),[(0,z+.64),(.02,z+.64),(.02,z+.66),(0,z+.66)],'fr_orn')
    for i,x in enumerate(X):
        y=-off[i]; wallq(m,[(x-W/2,x+W/2,26.8,29.4)],y,'fr_ash')
        for s in(-1,1):
            c=x+s*.98; zz=27.15; B(m,c-.62,c+.62,y-.08,y,zz-.12,zz+1.86,'fr_orn'); u=Mesh(); window_fill(u,0,0,.92,1.62,0,False,r,r.random()<.4,2,2); m.merge(u,xform((c,y-.085,zz))); B(m,c-.70,c+.70,y-.22,y,zz-.24,zz-.12,'fr_orn'); B(m,c-.66,c+.66,y-.18,y,zz+1.80,zz+1.92,'fr_orn')
        if pav[i]: m.merge(cartouche(.62,1.5),xform((x,y-.02,28.05)))
        else: cblocks(m,[(x,y,28.0)],(.42,.07,1.6),.03,'fr_orn')
    for i,p in enumerate(pie): cblocks(m,[(p,-po[i]+.0,28.05)],(.90,.12,2.5),.05,'fr_ash'); m.merge(cartouche(.60,1.35),xform((p,-po[i]-.11,28.05)))
    # ================= main cornice (29.4..31.5)
    z=29.4; pc=ress(1.02,.12); C=[(0,z),(.06,z),(.06,z+.12),(.10,z+.16),(.12,z+.20),(.04,z+.22),(.04,z+.84),(.10,z+.86),(.15,z+.94),(.15,z+.98),(.20,z+1.0),(.20,z+1.18),(.25,z+1.20),(.32,z+1.30),(.36,z+1.33),(1.24,z+1.36),(1.26,z+1.40),(1.26,z+1.58),(1.32,z+1.62),(1.40,z+1.76),(1.44,z+1.86),(1.44,z+1.92),(.2,z+2.08),(0,z+2.08)]; sweep(m,pc,C,'fr_orn'); band(pc,z+.24,relief_tile(1.16,.58,.075,36,17),1.16,.035); along(pc,dn,z+1.01,.19,.20); mo=bracket(.20,.78,.24,lite=True); along(pc,mo,z+1.355,.34,.62); ro=Mesh(); ring(ro,(0,0,0),.10,.022,'fr_orn',12,5,'z'); ball(ro,(0,0,0),(.05,.05,.03),'fr_orn',8,4); along(pc,eg,z+1.27,.28,.17); lh=Mesh(); ball(lh,(0,0,0),(.09,.08,.10),'fr_orn',8,6); along(pc,lh,z+1.77,1.42,1.24)
    # ================= balustrade, urns, roof
    z=31.46; bp=ress(1.1,.02); sweep(m,bp,[(.0,z),(.12,z),(.12,z+.30),(.04,z+.36),(-.36,z+.36)],'fr_orn'); sweep(m,bp,[(.02,z+1.22),(.08,z+1.25),(.10,z+1.34),(.10,z+1.40),(.04,z+1.44),(-.36,z+1.44)],'fr_orn'); wallq(m,[(-hx,hx,z+1.22,z+1.23)],.0,'fr_orn'); wallz(m,-hx,hx,.0,.36,z+1.22,'fr_orn',True); along(bp,baluster(.86),z+.36,-.17,.26)
    for i,p in enumerate(pie): B(m,p-.42,p+.42,-po[i]-.10,-po[i]+.62,z,z+1.40,'fr_ash'); cblocks(m,[(p,-po[i]-.10,z+.80)],(.62,.05,.70),.03,'fr_orn'); B(m,p-.50,p+.50,-po[i]-.18,-po[i]+.70,z+1.40,z+1.56,'fr_orn'); m.merge(urn(1.15) if i%2 else urn(.9),xform((p,-po[i]+.26,z+1.56)))
    B(m,-hx,hx,.2,.42,31.4,z+.4,'fr_orn'); M=[(-hx+1,3.2),(hx-1,3.2),(hx-1,D-1),(-hx+1,D-1)]; K=[(-hx+4,6.2),(hx-4,6.2),(hx-4,D-4),(-hx+4,D-4)]; m.loft([np.c_[A_(M),np.full(4,31.5)],np.c_[A_(K),np.full(4,34.)]],'fr_slate',capmat='roof')
    for x in np.arange(-hx+7,hx-6,8.3): b=Mesh(); B(b,-.75,.75,-.8,1.4,0,1.75,'fr_orn'); window_fill(b,0,.25,1.0,1.3,-.82,False,r,r.random()<.5,2,2); b.merge(pediment(1.9,.35,.25,True),xform((0,-.8,1.72))); m.merge(b,xform((x,4.6,31.55)))
    for x,w,h in((-28,2.6,2.6),(-9,3.2,3.4),(12,2.4,2.8),(27,3.,3.1)): B(m,x-w/2,x+w/2,9,10.4,33.6,33.8+h,'fr_brick'); B(m,x-w/2-.15,x+w/2+.15,8.85,10.55,33.8+h,34.+h,'fr_orn'); [m.lathe([(.16,34.+h),(.13,34.6+h),(.17,34.65+h)],'rust',10,(x+q,9.7,0)) for q in np.linspace(-w*.35,w*.35,4)]
    # ================= light: hidden coves, washers, canopy
    for a,b,o in segs: B(m,a+.8,b-.8,-o-.34,-o-.22,9.36,9.40,'fr_cove'); B(m,a+.8,b-.8,-o-.40,-o-.24,19.22,19.27,'fr_cove'); B(m,a+.8,b-.8,-o-.24,-o-.14,26.86,26.90,'fr_cove')
    for a,b,o in segs: B(m,a+.7,b-.7,-o-.39,-o-.36,9.34,9.45,'fr_orn'); B(m,a+.7,b-.7,-o-.46,-o-.42,19.18,19.33,'fr_orn'); B(m,a+.7,b-.7,-o-.28,-o-.25,26.84,26.95,'fr_orn')
    fx=Mesh(); fx.lathe([(.09,0),(.11,.02),(.11,.22),(.001,.22)],'fr_canopy',12); fx.lathe([(.09,.225),(.001,.226)],'fr_bulb',12)
    for i,p in enumerate(pie):
        o=po[i]+1.05; zf=9.42; scat(m,fx,[(p,-o-.0,zf-.35 if pj(p)<1.5 else zf-.9)]); m.light((p,-o-.02,zf+.05),W3,330,.09,d=(0,.17,1),cone=30,rng=16)
        if i%2==0: scat(m,fx,[(p,-po[i]-.80,19.15)]); m.light((p,-po[i]-.82,19.45),W3,210,.09,d=(0,.10,1),cone=30,rng=15)
    for x in np.linspace(-L+4,L-4,11): m.light((x,-3.1,zc-.25),W1,42,.12,cone=76,rng=15)
    for x in(X[mid-1],X[mid]): m.light((x,1.9,3.0),W2,38,.2,rng=11)
    return turned(m)
def chandelier():
    m=Mesh(); b=Mesh(); ball(b,(0,0,0),.05,'fr_bulb2',8,5); m.tube([(0,0,0),(0,0,2.5)],.015,'fr_brass',6); m.lathe([(.001,-.15),(.07,-.08),(.10,.02),(.04,.12),(.03,.5)],'fr_brass',14)
    for R,z,n in((.62,.0,10),(.38,.32,7)):
        ring(m,(0,0,z),R,.018,'fr_brass',30,6,'z'); a=np.arange(n)*2*pi/n; scat(m,b,np.c_[np.cos(a)*R,np.sin(a)*R,np.full(n,z+.09)]); [m.tube([(0,0,z+.02),(np.cos(q)*R*.5,np.sin(q)*R*.5,z-.08),(np.cos(q)*R,np.sin(q)*R,z)],.011,'fr_brass',5) for q in a]
    return m
# ---------------------------------------------------------------- shops
def glyphs(m,x0,z0,s,n,y,mat,step=None,k0=0):
    """row of n sign cells of size s facing -y"""
    p=step or s; q=x0+np.arange(n)*p; k=np.arange(n)+k0; quads(m,np.stack([np.c_[q,np.full(n,y),np.full(n,z0)],np.c_[q+s,np.full(n,y),np.full(n,z0)],np.c_[q+s,np.full(n,y),np.full(n,z0+s)],np.c_[q,np.full(n,y),np.full(n,z0+s)]],1),mat,np.stack([np.c_[k,k*0],np.c_[k+1,k*0],np.c_[k+1,k*0+1],np.c_[k,k*0+1]],1))
def vsign(x,z,n,mat,s=.52,body='fr_paint_k',tube_=None):
    """vertical sign box standing out from the wall, both faces written"""
    m=Mesh(); h=n*s*1.06+.16; B(m,x-.09,x+.09,-.22-s-.16,-.22,z,z+h,body)
    for a in(z+.25,z+h-.25): B(m,x-.03,x+.03,-.24,.02,a-.03,a+.03,'fr_zinc')
    for sd in(-1,1):
        for k in range(n):
            y0,y1=-.30-s,-.30; a,b=(y0,y1) if sd>0 else (y1,y0); zz=z+h-.08-(k+1)*s*1.06; X=x+sd*.093; quads(m,[[(X,a,zz),(X,b,zz),(X,b,zz+s),(X,a,zz+s)]],mat,[[(k,0),(k+1,0),(k+1,1),(k,1)]])
    if tube_: [m.tube([(x+sd*.10,-.24,z+.05),(x+sd*.10,-.34-s,z+.05),(x+sd*.10,-.34-s,z+h-.05),(x+sd*.10,-.24,z+h-.05)],.012,tube_,5) for sd in(-1,1)]
    return m
def awning(w,d,z,drop,mats,k=0):
    """folding awning: striped cloth with a scalloped valance on arms"""
    m=Mesh(); n=max(4,int(w/.42)); x=np.linspace(-w/2,w/2,n*4+1); xx=x; sag=.03*np.abs(np.sin((x+w/2)/(w/n)*pi)); T=np.linspace(0,1,5); 
    for i in range(n):
        q=x[i*4:i*4+5]; G=np.stack([np.c_[q,np.full(5,-.05-d*t),z-drop*t-.05*np.sin(t*pi)-.012*np.sin(np.linspace(0,pi,5))*t] for t in T]); mt=mats[i%len(mats)]; m.grid(G[::-1],mt); m.grid(G[::-1]-[0,0,.006],mt,flip=True); u=np.linspace(0,pi,5); V=np.stack([np.c_[q,np.full(5,-.05-d),z-drop-.20-.07*np.sin(u)],np.c_[q,np.full(5,-.05-d-.01),z-drop-.012*np.sin(u)]]); m.grid(V,mt); m.grid(V+[0,.005,0],mt,flip=True)
    m.tube([(-w/2,-.05-d,z-drop),(w/2,-.05-d,z-drop)],.022,'fr_zinc',6); m.tube([(-w/2,-.05,z+.02),(w/2,-.05,z+.02)],.055,'fr_zinc',8); [m.tube([(s*(w/2-.2),0,z-.55),(s*(w/2-.2),-.05-d,z-drop-.02)],.016,'fr_zinc',6) for s in(-1,1)]; return m
def acunit(): 
    m=Mesh(); m.box((0,-.02,.32),(.86,.34,.62),'fr_paint_w'); m.lathe([(.001,0),(.235,0),(.255,.012),(.255,.03)],'fr_paint_k',20) if False else None; ring(m,(-.14,-.195,.32),.235,.014,'fr_paint_k',22,5); [ring(m,(-.14,-.195,.32),q,.005,'fr_paint_k',18,4) for q in(.06,.11,.16,.20)]; m.quad((-.36,-.192,.09),(.09,-.192,.09),(.09,-.192,.55),(-.36,-.192,.55),'black'); boxes(m,[(.28,-.195,z) for z in np.arange(.1,.56,.05)],(.2,.012,.012),'fr_paint_k'); boxes(m,[(s*.3,.05,-.03) for s in(-1,1)],(.05,.5,.05),'rust'); m.tube([(.40,.1,.2),(.50,.1,.15),(.52,.16,-.6),(.52,.17,-1.4)],.022,'fr_paint_w',6); return m
def stool(h=.62,c='fr_velvet_r'): m=Mesh(); m.lathe([(.17,0),(.17,.02),(.03,.04),(.025,h-.08),(.15,h-.06),(.165,h-.03),(.16,h),(.001,h+.01)],'fr_zinc',14); m.lathe([(.168,h-.035),(.172,h),(.15,h+.03),(.001,h+.035)],c,14); return m
def shopfront(seed=0,w=9.):
    """8 small shops, 4.5 m high, street side -y (plane y=0), 6 m deep. seed%8: 0 tea, 1 repair, 2 noodle bar, 3 flowers, 4 barber, 5 convenience, 6 tailor, 7 records"""
    kd=seed%8; r=np.random.default_rng(seed*17+5); m=Mesh(); x=w/2; D=6.; ix=x-.42; zc=3.3
    pal=[('fr_brick','fr_timber_d','fr_timber','fr_plaster',0,'fr_floor_w'),('fr_tilew','fr_paint_b','fr_paint_b','fr_paint_w',2,'concrete'),('fr_tileg','fr_paint_r','fr_timber','fr_tilew',1,'fr_tile_floor'),('fr_brick','fr_paint_g','fr_paint_g','fr_paint_w',5,'fr_tile_floor'),('stone_dark','fr_paint_k','fr_brass_d','fr_tileg',6,'fr_tile_floor'),('fr_tilew','fr_paint_w','fr_zinc','fr_paint_w',2,'fr_tile_floor'),('stone_plain','fr_velvet_b','fr_brass_d','fr_timber',3,'fr_floor_w'),('fr_brick','fr_paint_k','fr_paint_y','fr_paint_k',4,'concrete_dark')][kd]; wm,fm,tr,iw,sg,fl=pal; sm=f'fr_sign{sg}'
    # shell
    for s in(-1,1): B(m,*sorted((s*x,s*(x-.40))),-.04,D,0,4.5,wm); B(m,*sorted((s*x,s*(x-.46))),-.10,.05,0,.32,'fr_granite'); quads(m,[[(-ix,.1,0),(-ix,D,0),(-ix,D,zc),(-ix,.1,zc)] if s<0 else [(ix,D,0),(ix,.1,0),(ix,.1,zc),(ix,D,zc)]],iw)
    wallz(m,-x,x,.0,D,.10,fl); B(m,-ix,ix,-.10,.05,0,.10,'fr_granite'); wallq(m,[(-ix,ix,0,zc)],D-.05,iw); wallz(m,-ix,ix,.1,D,zc,'fr_paint_w' if kd in(1,3,5) else 'fr_timber_d',True); B(m,-x,x,.1,D,zc+.05,4.45,'fr_paint_k'); B(m,-x,x,-.08,D,4.38,4.5,'fr_zinc'); B(m,-x,x,-.02,.12,2.95,4.38,wm); B(m,-x+.02,x-.02,-.13,.0,4.24,4.38,tr)
    # fascia with sign, roller box
    B(m,-ix+.02,ix-.02,-.14,.02,3.28,4.14,fm); [B(m,-ix,ix,-.17,.0,z,z+.05,tr) for z in(3.25,4.12)]; B(m,-ix,ix,-.20,.06,2.96,3.24,'fr_zinc'); boxes(m,[(0,-.205,z) for z in(3.03,3.10,3.17)],(ix*2,.01,.012),'fr_paint_k')
    n=[4,6,5,5,4,7,5,4][kd]; gs=.56; gl=n*gs*1.12; gx=[-gl/2,-ix+.3,-gl/2,-ix+.4,ix-.4-gl,-gl/2,-gl/2,-ix+.35][kd]; glyphs(m,gx,3.44,gs,n,-.155,sm,gs*1.12,seed*3)
    if kd in(0,4,6):
        for q in np.linspace(-ix+.8,ix-.8,5): m.tube([(q,-.1,4.18),(q,-.35,4.36),(q,-.58,4.30),(q,-.60,4.20)],.012,'fr_brass_d',5); m.lathe([(.09,4.10),(.06,4.17),(.02,4.21)],'fr_brass_d',12,(q,-.60,0)); m.lathe([(.001,4.115),(.075,4.112)][::-1],'fr_bulb2',10,(q,-.60,0))
    if kd==5: B(m,-ix,ix,-.165,-.14,3.34,3.40,'fr_neon_c'); B(m,-ix,ix,-.165,-.14,4.02,4.08,'fr_neon_r')
    if kd==7: ring(m,(1.6,-.17,3.72),.33,.018,'fr_neon_p',30,6); ring(m,(1.6,-.17,3.72),.12,.014,'fr_neon_c',18,5); [m.tube([(2.15+.19*i,-.17,3.72-hh),(2.15+.19*i,-.17,3.72+hh)],.014,'fr_neon_p',6) for i,hh in enumerate((.07,.16,.27,.20,.10,.05))]
    m.merge(vsign((-x+.55) if kd%2 else (x-.55),4.05 if kd!=2 else 3.9,[4,3,4,3,3,4,3,4][kd],sm if kd not in(4,6) else 'fr_sign3',.55,fm if kd!=6 else 'fr_paint_k','fr_neon_r' if kd==2 else ('fr_neon_p' if kd==7 else None)))
    # clutter on the wall
    a=acunit(); m.merge(a,xform((ix-1.1 if kd%2 else -ix+1.0,-.36,4.55))); m.tube([(-x+.12,-.09,0),(-x+.12,-.09,4.4)],.045,'fr_zinc',8); [B(m,-x+.05,-x+.19,-.12,-.02,z,z+.04,'fr_zinc') for z in(1.,2.6,3.9)]; m.tube([(-x+.2,-.17,4.21),(-x/3,-.18,4.19),(x/3,-.18,4.20),(x-.1,-.17,4.22)],.012,'fr_rubber',5); m.tube([(x-.14,-.06,1.7),(x-.14,-.06,4.2)],.014,'fr_zinc',5); B(m,x-.32,x-.08,-.14,-.02,1.25,1.68,'fr_paint_w')
    # glazed front (all but the open ones)
    ds=-1 if kd%2 else 1; dw=1.05; dc=ds*(ix-.75); y=.06; openf=kd in(2,3)
    def door(c,gm='glass'):
        for e in(-1,1): B(m,c+e*dw/2-.045,c+e*dw/2+.045,y-.05,y+.06,.1,2.95,tr); B(m,c+e*(dw/2-.09)-.045,c+e*(dw/2-.09)+.045,y-.02,y+.03,.12,2.2,tr)
        for z,h in((.12,.26),(2.12,.09),(2.26,.07),(1.0,.06)): B(m,c-dw/2+.04,c+dw/2-.04,y-.02,y+.035,z,z+h,tr)
        wallq(m,[(c-dw/2+.13,c+dw/2-.13,.38,2.12),(c-dw/2+.04,c+dw/2-.04,2.33,2.93)],y,gm); m.tube([(c-ds*.34,y-.02,.95),(c-ds*.34,y-.08,.98),(c-ds*.34,y-.08,1.35),(c-ds*.34,y-.02,1.38)],.012,'fr_brass',6); quads(m,[[(c+.05,y-.012,1.5),(c+.32,y-.012,1.5),(c+.32,y-.012,1.68),(c+.05,y-.012,1.68)]],'fr_b_cream')
    if not openf:
        a,b=(dc+dw/2,ix) if ds<0 else (-ix,dc-dw/2); sill=.10 if kd==5 else .55; door(dc)
        if sill>.2: B(m,a,b,y-.06,y+.12,.1,sill,fm); cblocks(m,[(q,y-.06,.32) for q in np.linspace(a+.6,b-.6,5)],((b-a)/5-.12,.025,.30),.02,fm)
        B(m,a,b,y-.09,y+.14,sill,sill+.06,tr); k=[5,4,0,0,3,3,3,4][kd]; [B(m,q-.03,q+.03,y-.05,y+.06,sill,2.95,tr) for q in np.linspace(a+.03,b-.03,k+1)]; zt=2.35 if kd in(0,4,6) else 2.94; B(m,a,b,y-.045,y+.05,zt-.03,zt+.03,tr); wallq(m,[(a,b,sill+.06,zt-.03)]+([(a,b,zt+.03,2.95)] if zt<2.9 else []),y,'glass')
        o=ds*(ix-.12); B(m,min(dc+ds*dw/2,ds*ix),max(dc+ds*dw/2,ds*ix),y-.05,y+.06,.1,2.95,fm)
    L=[]  # lamps (pos, colour, power)
    cb=ds*-1.
    if kd==0:
        shelfwall(m,-ix+.1,ix-.1,D-.08,.1,3.05,r,.85,8,'fr_back2',(.1,.1,.8),lod=False); m.box((-.6,3.9,.6),(4.6,.6,.95),'fr_timber'); m.box((-.6,3.9,1.09),(4.8,.75,.05),'fr_timber_l'); boxes(m,np.c_[np.linspace(-2.8,1.6,30),np.full(30,3.59),np.full(30,.6)],(.03,.03,.9),'fr_timber_d')
        for i in range(7): scat(m,teapot(['fr_glazed','fr_b_black','fr_white','fr_b_ochre'][i%4]),[(-2.5+i*.62,3.8,1.115)],r.random()*6,1.+.3*r.random()); scat(m,teapot(['fr_glazed','fr_white','fr_brass'][i%3]),[(-ix+.5+i*.85,.62+.2*(i%2),.98)],r.random()*6,1.25)
        B(m,-ix+.05,dc-dw/2-.1,.25,1.05,.55,.97,'fr_timber'); scat(m,pendant(.9,2),[(q,yy,zc-.9) for q in(-2.6,-.4,1.8) for yy in(1.2,3.4)],0.,1.25); [m.merge(plant(9,1.,120),xform((q,.65,.97),0,.45)) for q in(-1.2,)]; scat(m,stool(.5,'fr_velvet_g'),[(-2,3.0,.1),(-.9,3.05,.1),(.3,2.95,.1)])
        for i in range(4): G=np.stack([np.c_[np.linspace(dc-.5+i*.25,dc-.27+i*.25,5),-.02+.02*np.sin(np.arange(5)*1.5+i),np.full(5,z)] for z in(2.15,2.5,2.85)]); m.grid(G,'fr_aw_g'); m.grid(G+[0,.004,0],'fr_aw_g',flip=True)
        m.merge(figure(seed+1),xform((.6,4.5,.1),.2)); L=[((-1.8,2.3,2.6),W1,26),((1.4,3.,2.6),W1,20)]; m.merge(awning(w-1.2,1.25,2.98,.42,['fr_aw_g','fr_aw_w']),xform((0,-.12,0)))
    elif kd==1:
        B(m,-ix,ix,D-.14,D-.08,.1,2.9,'fr_timber_l'); n=90; boxes(m,np.c_[r.uniform(-ix+.2,ix-.2,n),np.full(n,D-.18),r.uniform(1.35,2.8,n)],np.c_[.03+.05*r.random(n),np.full(n,.04),.15+.28*r.random(n)],['fr_zinc','fr_b_red','fr_paint_k','fr_paint_y','fr_paint_b'],0.,r.integers(0,5,n)); B(m,-ix+.1,ix-.1,D-.95,D-.2,.9,.97,'fr_timber'); boxes(m,[(q,D-.55,.5) for q in np.linspace(-ix+.3,ix-.3,5)],(.08,.6,.8),'fr_zinc'); B(m,-1.6,1.6,1.9,2.8,.85,.93,'fr_timber'); boxes(m,[(sx*1.45,yy,.48) for sx in(-1,1) for yy in(2.,2.7)],(.08,.08,.75),'fr_zinc'); C=[];S=[]
        for q in np.arange(-ix+.3,ix-.3,.36): h=.12+.35*r.random(); C.append((q,D-.6,.97+h/2)); S.append((.28,.3,h)); C.append((np.clip(q*.4,-1.4,1.4),2.3+.2*r.random(),.93+h*.3)); S.append((.2,.22,h*.6)); C.append((q,.55+.3*r.random(),.62+h/2)); S.append((.26,.3,h))
        boxes(m,C,S,['fr_zinc','fr_paint_w','fr_b_red','fr_paint_k','fr_paint_b','fr_paint_y'],.2*r.normal(size=len(C)),r.integers(0,6,len(C))); ty=Mesh(); ring(ty,(0,0,0),.27,.085,'fr_rubber',26,8,'z'); ring(ty,(0,0,0),.16,.03,'fr_zinc',18,6,'z'); scat(m,ty,[(ix-.6,3.4,.2+.18*i) for i in range(6)]); wh=Mesh(); ring(wh,(0,0,0),.33,.02,'fr_rubber',28,6); ring(wh,(0,0,0),.30,.010,'fr_zinc',24,5); [wh.tube([(0,0,0),(.3*np.cos(a),0,.3*np.sin(a))],.003,'fr_zinc',3) for a in np.arange(12)*pi/6]; scat(m,wh,[(q,.9,2.45) for q in(-1.2,-.4,1.1,2.0)]); 
        for q in(-2.4,0,2.4): B(m,q-.6,q+.6,2.26,2.34,zc-.14,zc-.08,'fr_tube_c'); B(m,q-.65,q+.65,2.2,2.4,zc-.08,zc-.02,'fr_paint_w')
        scat(m,pendant(1.6,0),[(.3,2.35,zc-1.6)]); m.merge(figure(seed+4),xform((.5,3.2,.1),.1)); L=[((-2.2,2.3,3.),(.85,.95,1.),24),((2.2,2.3,3.),(.85,.95,1.),24),((.3,2.35,1.75),W1,10)]; [B(m,ix-.9+.02*i,ix-.35+.02*i,-.62+.03*i,-.18,.0+.26*i,.24+.26*i,['fr_paint_b','fr_paint_y','fr_paint_w'][i]) for i in range(3)]; scat(m,ty,[(ix-1.4,-.45,.09),(ix-1.38,-.47,.27)])
    elif kd==2:
        B(m,-ix,ix-1.3,-.02,.55,.1,1.02,'fr_tileg'); B(m,-ix-.0,ix-1.25,-.28,.60,1.02,1.08,'fr_timber_l'); scat(m,stool(.66,'fr_velvet_r'),[(q,-.62,0) for q in np.arange(-ix+.45,ix-1.5,.78)]); B(m,-ix+.2,ix-1.6,2.0,2.8,.1,.92,'fr_zinc'); pot=Mesh(); pot.lathe([(.24,0),(.25,.34),(.27,.35),(.25,.36),(.24,.34),(.001,.30)],'metal',20); scat(m,pot,[(q,2.4,.92) for q in(-3.,-2.2,-1.2,-.2,.9)],0.,[1.,1.25,.9,1.15,1.]); G=[np.c_[A_([a_,b_,c_,d_])] for a_,b_,c_,d_ in(((-ix+.1,1.75),(ix-1.5,1.75),(ix-1.5,3.0),(-ix+.1,3.0)),((-2.6,2.15),(1.2,2.15),(1.2,2.7),(-2.6,2.7)))]; m.loft([np.c_[G[0],np.full(4,1.98)],np.c_[G[0],np.full(4,2.16)],np.c_[G[1],np.full(4,2.75)],np.c_[G[1],np.full(4,zc)]],'metal'); wallz(m,-ix+.15,ix-1.55,1.8,2.95,2.0,'black',True); B(m,-ix+.4,ix-1.8,1.95,2.05,1.99,2.02,'fr_strip'); m.tube([(-.6,2.4,zc),(-.6,2.4,4.5),(-.6,2.4,6.2)],.26,'metal',16); m.lathe([(.36,6.2),(.36,6.35),(.05,6.6)],'metal',16,(-.6,2.4,0))
        wallz(m,-ix+.4,ix-1.8,2.1,2.7,.93,'fr_noodle'); shelfwall(m,-ix+.1,ix-1.6,D-.1,.1,3.,r,.9,7,'fr_back',(.45,.0,.55),lod=False); bw=Mesh(); bw.lathe([(.05,0),(.055,.02),(.12,.09),(.125,.095),(.11,.085),(.001,.06)],'fr_white',14); q=np.arange(-ix+.4,ix-1.4,.39); scat(m,bw,np.c_[q,np.full(len(q),.05)+.12*r.random(len(q)),np.full(len(q),1.08)]); 
        for i,q in enumerate(np.linspace(-ix+.5,ix-1.6,6)): glyphs(m,q,2.30,.30,1,1.70,'fr_sign7',k0=i*5); 
        ln=Mesh(); ln.lathe([(.05,-.26),(.13,-.24),(.20,-.12),(.215,0),(.20,.12),(.13,.24),(.05,.26)],'fr_noodle',18); [ring(ln,(0,0,z),np.interp(abs(z),[0,.12,.24],[.217,.203,.135]),.006,'fr_velvet_r',18,4,'z') for z in np.linspace(-.22,.22,8)]; ln.lathe([(.07,.25),(.07,.30),(.001,.30)],'fr_paint_k',10); ln.lathe([(.07,-.30),(.07,-.25)],'fr_paint_k',10); scat(m,ln,[(q,-.95,2.42) for q in np.arange(-ix+.5,ix,1.18)]); m.tube([(-ix,-.95,2.76),(ix,-.95,2.76)],.010,'fr_rubber',4); [m.tube([(s*ix,-.95,2.76),(s*ix,-.02,3.0)],.012,'fr_zinc',4) for s in(-1,1)]
        for i in range(9): c=-ix+.45+i*.72; G=np.stack([np.c_[np.linspace(c-.33,c+.33,9),-.02+.025*np.sin(np.linspace(0,9,9)+i),np.full(9,z)] for z in(2.42,2.7,2.95)]); 
        [m.merge(figure(seed*5+i),xform((q,yy,.1),a,1.)) for i,(q,yy,a) in enumerate(((-1.4,1.35,.1),(1.6,1.3,-.3),(-2.6,3.6,2.)))]; [m.merge(sitting(seed+i),xform((-ix+.45+.78*k,-.62,0),pi)) for i,k in enumerate((1,2,5))]; L=[((-2.2,1.2,2.55),W3,24),((1.0,1.2,2.55),W1,24),((0,-.95,2.05),(1.,.38,.12),9)]
    elif kd==3:
        for j,(yy,b) in enumerate(((-1.05,.0),(-.62,.36),(-.2,.72),(.5,1.05))):
            B(m,-ix+.1,ix-1.6,yy-.22,yy+.22,max(b-.04,0),b+.005,'fr_timber'); 
            if b>0: boxes(m,[(q,yy,b/2) for q in(-ix+.2,-1.,ix-1.7)],(.05,.4,b),'fr_timber_d')
            for q in np.arange(-ix+.35,ix-1.7,.50): bk=Mesh(); bk.lathe([(.001,0),(.13,0),(.17,.30),(.16,.30),(.001,.24)],['fr_zinc','fr_paint_w','fr_b_green'][r.integers(3)],12); f=flowers(r,.42+.25*r.random(),16); m.merge(bk,xform((q,yy,b))); m.merge(f,xform((q,yy,b-.05),r.random()*6,.95))
        [m.merge(plant(20+i,1.7,220),xform((q,yy,.1 if yy>0 else 0))) for i,(q,yy) in enumerate(((ix-.7,1.6),(-ix+.5,2.4),(ix-.4,-.6)))]; shelfwall(m,-ix+.1,ix-.1,D-.1,.1,3.,r,1.1,5,'fr_back2',(.1,.0,.9),lod=False); m.box((.6,3.4,.6),(2.6,.7,1.),'fr_paint_g'); m.box((.6,3.4,1.12),(2.8,.8,.05),'fr_timber_l'); [m.merge(flowers(r,.4,18),xform((-.4+i*.7,3.4,1.14))) for i in range(4)]
        for q in np.arange(-ix+.5,ix-.2,.85): m.merge(flowers(r,.3,14),xform((q,.35+.5*r.random(),2.25+.2*r.random()),0,.7)); m.tube([(q,.5,2.5),(q,.5,zc)],.006,'fr_rubber',3)
        scat(m,pendant(.8,0),[(q,1.6,zc-.8) for q in(-2.6,-.6,1.4)]); m.merge(figure(seed+2),xform((.9,4.1,.1),.2)); m.merge(awning(w-.9,1.5,2.98,.45,['fr_aw_g']),xform((0,-.12,0))); L=[((-2.4,1.3,2.55),W2,34),((1.4,1.3,2.55),W2,34),((-.5,-.8,2.35),W2,14)]
    elif kd==4:
        for i,q in enumerate(np.arange(-ix+.9,ix-1.3,1.75)):
            wallq(m,[(q-.52,q+.52,1.0,2.35)],D-.12,'fr_mirror'); [B(m,q+s*.60-.04,q+s*.60+.04,D-.16,D-.1,1.0,2.35,'fr_strip') for s in(-1,1)]; B(m,q-.75,q+.75,D-.55,D-.1,.85,.92,'fr_granite'); bottles(m,[(q-.5+.12*k,D-.3,.92) for k in range(9)],r); m.merge(barberchair(),xform((q,D-1.65,.1),.15*(r.random()-.5)))
        m.merge(figure(seed+3),xform((-ix+1.7,D-1.05,.1),2.6)); m.merge(sofa(1),xform((-1.6,1.15,.1),pi)); t=np.arange(-ix+.2,ix,.4); u=np.arange(.3,D-.2,.4); X_,Y_=np.meshgrid(t,u); k=((np.arange(len(t))[None]+np.arange(len(u))[:,None])%2==0); boxes(m,np.c_[X_[k],Y_[k],np.full(k.sum(),.102)],(.4,.4,.006),'fr_g_dark'); scat(m,pendant(1.,2),[(q,2.6,zc-1.0) for q in(-2.4,0,2.2)],0.,1.1); m.merge(barberpole(),xform((dc-ds*.78,-.25,1.75))); L=[((-2.2,3.0,2.8),W2,30),((1.6,3.,2.8),W2,30)]; m.merge(plant(31,1.3,130),xform((-ix+.4,.6,.1)))
    elif kd==5:
        fr=np.linspace(-ix+.1,ix-.1,9); wallq(m,[(a+.05,b-.05,.35,2.35) for a,b in zip(fr[:-1],fr[1:])],D-.2,'fr_fridge'); boxes(m,[(q,D-.3,1.3) for q in fr],(.09,.3,2.5),'fr_paint_w'); B(m,-ix,ix,D-.75,D-.1,2.4,2.95,'fr_paint_w'); B(m,-ix,ix,D-.7,D-.1,.1,.35,'fr_paint_k')
        for z in np.linspace(.38,2.0,5): B(m,-ix+.1,ix-.1,D-.6,D-.22,z-.02,z,'metal'); q=np.arange(-ix+.2,ix-.2,.105); q=q[r.random(len(q))<.92]; c=np.repeat(r.integers(0,6,len(q)//5+1),5)[:len(q)]; boxes(m,np.c_[q,np.full(len(q),D-.45),np.full(len(q),z+.13)],(.075,.09,.25),['fr_b_red','fr_g_green','fr_paint_w','fr_b_blue','fr_paint_y','fr_amber2'],0.,c)
        for yy in(1.5,2.9):
            B(m,-ix+1.2,ix-1.9,yy-.04,yy+.04,.1,1.6,'fr_paint_w')
            for z in(.2,.58,.96,1.34):
                for s in(-1,1): B(m,-ix+1.2,ix-1.9,*sorted((yy+s*.04,yy+s*.36)),z-.025,z,'fr_paint_w'); q=np.arange(-ix+1.3,ix-2.,.19); q=q[r.random(len(q))<.93]; c=np.repeat(r.integers(0,8,len(q)//3+1),3)[:len(q)]; hh=np.repeat(.14+.15*r.random(len(q)//3+1),3)[:len(q)]; boxes(m,np.c_[q,np.full(len(q),yy+s*.20),z+hh/2],np.c_[np.full(len(q),.15),np.full(len(q),.2),hh],['fr_b_red','fr_paint_y','fr_b_green','fr_white','fr_b_blue','fr_pink','fr_b_cream','fr_aw_o'],0.,c)
        B(m,ix-1.6,ix-.5,2.2,4.2,.1,1.0,'fr_paint_w'); B(m,ix-1.65,ix-.45,2.15,4.25,1.0,1.05,'fr_zinc'); m.box((ix-1.1,3.2,1.2),(.4,.35,.3),'fr_paint_k'); m.merge(figure(seed+2),xform((ix-.75,3.0,.1),-1.3)); m.merge(figure(seed+7),xform((-1.6,2.2,.1),1.2)); [B(m,q-.6,q+.6,yy-.15,yy+.15,zc-.05,zc-.02,'fr_panel5') for q in(-2.8,-.9,1.0,2.9) for yy in(1.0,2.3,3.8)]; [B(m,q,q+.55,.10,.12,1.9,2.7,['fr_b_red','fr_paint_y','fr_b_blue'][i%3]) for i,q in enumerate((-1.9,-1.2,2.4))]; [glyphs(m,-3.1+i*.62,2.5,.36,1,.10,'fr_sign2',k0=i*3+1) for i in range(3)]; L=[((-2.,2.2,3.),(1.,.95,.86),42),((2.,2.2,3.),(1.,.95,.86),42)]; B(m,ix-1.2,ix-.55,-.55,-.15,0,.95,'fr_paint_g'); B(m,ix-1.95,ix-1.3,-.55,-.15,0,.95,'fr_paint_y'); [B(m,ix-1.1-.75*i,ix-.65-.75*i,-.56,-.5,.68,.82,'black') for i in(0,1)]
    elif kd==6:
        for i,q in enumerate((-ix+.8,-ix+2.1,-ix+3.4,-ix+4.7)): B(m,q-.42,q+.42,.35,1.15,.1,.62,'fr_timber'); m.merge(figure(seed*3+i,'walk' if i%2 else 'stand',True,['fr_cloth_n','fr_cloth_b','fr_cloth_k','fr_velvet_g'][i]),xform((q,.75,.62),.35*(r.random()-.5),1.0))
        ro=Mesh(); ro.merge(_roll(),None); kz=np.arange(.35,2.9,.21); q=np.arange(-ix+.35,ix-.3,.80); cm=['fr_velvet_r','fr_velvet_b','fr_velvet_g','fr_cloth_b','fr_cloth_g','fr_b_ochre','fr_cloth_w','fr_cloth_n']
        for z in kz:
            for a in q: m.merge(_roll(cm[r.integers(8)]),xform((a,D-.30,z)))
        boxes(m,[(0,D-.28,z-.09) for z in kz],(ix*2-.1,.42,.018),'fr_timber'); boxes(m,[(a-.40,D-.28,1.55) for a in q],(.04,.42,2.9),'fr_timber'); m.box((-.4,3.4,.55),(3.4,1.0,.9),'fr_timber'); m.box((-.4,3.4,1.02),(3.6,1.15,.05),'fr_timber_l'); m.merge(sewing(),xform((.6,3.3,1.045))); [m.merge(_roll(cm[i]),xform((-1.4+.1*i,3.2+.2*i,1.13),.2*i)) for i in range(3)]; m.tube([(ix-.6,1.4,1.75),(ix-.6,3.6,1.75)],.016,'fr_brass',6); [cloth(m,[(.85,.05,.22,yy),(1.2,.05,.21,yy),(1.55,.055,.22,yy),(1.68,.03,.07,yy)],cm[i%8],12) if False else B(m,ix-.85,ix-.38,yy-.03,yy+.03,.75,1.68,cm[(i*3)%8]) for i,yy in enumerate(np.arange(1.5,3.6,.13))]
        scat(m,pendant(1.2,0),[(-1.4,3.4,zc-1.2),(.4,3.4,zc-1.2)]); m.merge(figure(seed+6),xform((-.6,4.4,.1),.1)); [B(m,q-.02,q+.02,.3,.5,2.86,2.92,'fr_brass') for q in(-2.6,0.)]; L=[((-2.,1.6,2.8),W2,30),((-.5,3.4,2.0),W1,16),((1.8,2.4,2.8),W1,16)]; m.merge(awning(w-1.2,1.1,2.98,.40,['fr_aw_b']),xform((0,-.12,0)))
    else:
        for j,yy in enumerate((1.5,3.1)):
            for q in np.arange(-ix+1.5,ix-.6,1.25):
                B(m,q-.56,q+.56,yy-.42,yy+.42,.1,.78,'fr_timber'); n=26; t=np.linspace(-.36,.36,n)
                for s in(-1,1): boxes(m,np.c_[np.full(n,q+s*.27),yy+t,.93+.03*r.random(n)],(.31,.008,.31),_BK,0.,r.integers(0,8,n))
        n=11; k=5; C=[(-ix+.35+i*.66,D-.09,.85+j*.46) for i in range(n+1) for j in range(k)]; boxes(m,C,(.40,.02,.40),_BK+['fr_pink','fr_white','fr_petal_v'],0.,r.integers(0,11,len(C))); vd=Mesh(); vd.lathe([(.15,0),(.15,.004),(.05,.005)],'fr_vinyl',24); vd.lathe([(.05,.006),(.001,.006)],'fr_b_ochre',14); v2=Mesh(); v2.merge(vd,xform(rx=pi/2)); scat(m,v2,[(q,.75+.2*(i%2),2.55-.35*(i%3)) for i,q in enumerate(np.arange(-ix+1.6,ix-.3,.52))],0.,1.15); [B(m,s*(ix-.32)-.26,s*(ix-.32)+.26,D-.75,D-.2,.1,1.5,'fr_paint_k') for s in(-1,1)]; [ring(m,(s*(ix-.32),D-.76,z),R,.02,'fr_zinc',20,5) for s in(-1,1) for z,R in((.55,.19),(1.05,.13))]; ring(m,(0,D-.14,2.72),.45,.02,'fr_neon_p',36,6) ; m.tube([(-2.2,D-.14,2.6),(-1.6,D-.14,2.95),(-1.0,D-.14,2.6)],.016,'fr_neon_c',6)
        m.box((ix-1.2,2.4,.6),(1.4,.7,1.),'fr_paint_k'); B(m,ix-1.6,ix-.9,2.25,2.6,1.1,1.2,'fr_timber'); scat(m,vd,[(ix-1.25,2.42,1.205)]); m.merge(figure(seed+1),xform((ix-1.3,3.2,.1),.3)); m.merge(figure(seed+9),xform((-.8,2.3,.1),.0)); scat(m,pendant(1.1,1),[(q,2.3,zc-1.1) for q in np.linspace(-2.6,2.6,5)]); [quads(m,[[(-ix+.0+q,.045,1.0+.7*k),(-ix+.42+q,.045,1.0+.7*k),(-ix+.42+q,.045,1.6+.7*k),(-ix+q,.045,1.6+.7*k)]],_BK[(k*3+int(q*4))%8]) for q in() for k in(0,1)]; L=[((-2.,2.3,2.6),W1,22),((1.6,2.3,2.6),W1,22),((0,D-.8,2.6),(1.,.15,.5),12)]
    for p,c,pw in L: m.light(p,c,pw,.10,rng=13)
    if openf: B(m,-ix,ix,-.03,.08,2.9,2.98,tr); [B(m,s*ix-.05,s*ix+.05,-.03,.08,.1,2.95,tr) for s in(-1,1)]
    return m
MT.mat('fr_mirror',col=(.80,.82,.82),rough=.03,metal=1.,wet=False); _em('panel5',7.,(1.,.95,.86))
def teapot(c):
    m=Mesh(); m.lathe([(.045,0),(.085,.02),(.10,.065),(.085,.11),(.04,.13),(.045,.135),(.02,.15),(.022,.165),(.001,.17)],c,14); m.tube([(.085,0,.05),(.125,0,.075),(.15,0,.125)],[.018,.012,.009],c,7); m.tube([(-.085,0,.10),(-.13,0,.105),(-.135,0,.06),(-.09,0,.035)],.009,c,6); return m
def _roll(c='fr_velvet_r'): m=Mesh(); m.tube([(-.36,0,0),(.36,0,0)],.072,c,12); m.tube([(-.39,0,0),(.39,0,0)],.02,'fr_b_cream',8); return m
def sewing():
    m=Mesh(); k='fr_g_dark'; B(m,-.22,.22,-.09,.09,0,.05,k); B(m,.10,.19,-.05,.05,.05,.28,k); m.tube([(.15,0,.27),(0,0,.29),(-.16,0,.25)],[.05,.045,.05],k,10); B(m,-.19,-.13,-.03,.03,.10,.25,k); m.lathe([(.001,0),(.07,0),(.07,.02),(.001,.02)],'fr_zinc',16) if False else ring(m,(.21,0,.24),.065,.012,'fr_zinc',16,5,'x'); return m
def barberchair():
    m=Mesh(); m.lathe([(.27,0),(.27,.03),(.06,.06),(.055,.42),(.001,.42)],'metal',20); c='fr_velvet_r'; B(m,-.27,.27,-.26,.26,.42,.56,c); o=Mesh(); B(o,-.26,.26,-.05,.06,0,.66,c); m.merge(o,xform((0,.26,.52),0,1,-.16)); m.box((0,.42,1.27),(.28,.09,.17),c); [B(m,*sorted((s*.29,s*.36)),-.24,.24,.72,.77,'fr_leather_k') for s in(-1,1)]; [B(m,*sorted((s*.30,s*.35)),-.02,.03,.45,.72,'metal') for s in(-1,1)]; B(m,-.2,.2,-.62,-.42,.16,.19,'metal'); m.tube([(0,-.2,.42),(0,-.5,.2)],.025,'metal',6); return m
def barberpole():
    m=Mesh(); R=.085; H=.9; n=18; z=np.linspace(0,H,28); a=np.arange(n+1)/n*2*pi
    for q in range(6):
        c=['fr_pole_w','fr_pole_r','fr_pole_w','fr_pole_b','fr_pole_w','fr_pole_r'][q]; t=np.linspace(q/6,(q+1)/6,4)*2*pi; G=np.stack([np.c_[R*np.cos(t+zz*6.5),R*np.sin(t+zz*6.5),np.full(4,zz)] for zz in z]); m.grid(G,c)
    for s,zz in((1,H),(-1,0)): ball(m,(0,0,zz+s*.05),(.10,.10,.08),'metal',14,7); m.lathe([(.105,zz-.03),(.11,zz),(.105,zz+.03)],'metal',18)
    m.tube([(0,0,H/2+.52),(0,.12,H/2+.56),(0,.25,H/2+.50)],.02,'metal',6); m.tube([(0,0,-.08),(0,.12,-.10),(0,.25,-.06)],.02,'metal',6); return m
for n,c in dict(pole_w=(1.,.95,.85),pole_r=(1.,.05,.04),pole_b=(.05,.12,.7)).items(): MT.mat('fr_'+n,col=A_(c)*.5,rough=.2,emit=1.3,ecol=c)
def sitting(seed=0):
    """guest on a bar stool, faces -y"""
    r=np.random.default_rng(seed); m=Mesh(); c=f'fr_cloth_{"kknbg"[r.integers(5)]}'; l='fr_cloth_k'; h=.70
    for s in(-1,1): m.tube([(s*.08,.02,h+.06),(s*.11,-.22,h+.08),(s*.12,-.40,h+.02),(s*.12,-.38,h-.22),(s*.11,-.33,h-.46)],[.085,.080,.062,.05,.04],l,8); ell(m,[(s*.11,-.38,h-.54,.042,.11),(s*.11,-.36,h-.48,.04,.07)],'fr_leather_k',8); m.tube([(s*.14,0,h+.56),(s*.23,-.02,h+.46),(s*.26,-.10,h+.24),(s*.14,-.34,h+.36)],[.045,.055,.048,.034],c,8)
    cloth(m,[(h-.02,.19,.15,.02),(h+.12,.18,.14,.02),(h+.28,.165,.12,.02),(h+.45,.185,.12,-.01),(h+.55,.18,.10,-.02),(h+.62,.10,.075,-.03),(h+.66,.06,.06,-.04)],c,16); o=figure(seed+50); hd=Mesh(); ell(hd,[(0,-.05,h+.66,.05,.05),(0,-.07,h+.74,.055,.07),(0,-.06,h+.83,.074,.092),(0,-.05,h+.92,.05,.065),(0,-.05,h+.95,.01,.01)],'fr_skin',12); ell(hd,[(0,-.02,h+.70,.05,.045),(0,-.03,h+.80,.082,.092),(0,-.035,h+.90,.072,.088),(0,-.04,h+.965,.012,.015)],'fr_hair',12); return m.merge(hd)
def shops(w=9.): return [shopfront(i,w) for i in range(8)]
