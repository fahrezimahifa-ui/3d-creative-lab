"""Four landmark towers: loom (560 m twin slab), fold (385 m folded slab), halo (300/268 m pair with ring skydeck), mast (455 m).
Every function takes lod=0 (full) or lod=1 (same silhouette and materials, for distance and reflections)."""
from mesh import *; import mats as MT
# ---- materials ---------------------------------------------------------------
_M,_F=MT.mat,MT.facade
_M('ta_fin',col=(.075,.076,.082),rough=.34,metal=.75,vary=.25); _M('ta_nose',col=(.34,.335,.32),rough=.26,metal=.95,vary=.15); _M('ta_steel',col=(.27,.265,.26),rough=.42,metal=.55,vary=.3); _M('ta_steel_dk',col=(.055,.056,.06),rough=.5,metal=.4,vary=.3)
_M('ta_louvre',col=(.085,.087,.092),rough=.5,metal=.4,vary=.35); _M('ta_lining',col=(.23,.235,.25),rough=.38,metal=.5,vary=.25); _M('ta_brz',col=(.40,.235,.11),rough=.36,metal=.85,vary=.25); _M('ta_brz_dk',col=(.14,.085,.045),rough=.42,metal=.75,vary=.3)
_M('ta_band',col=(.43,.42,.395),rough=.55,vary=.4); _M('ta_panel',col=(.045,.047,.052),rough=.32,metal=.5,vary=.3); _M('ta_conc',col=(.36,.35,.335),rough=.82,vary=.65); _M('ta_white',col=(.60,.60,.58),rough=.45,vary=.3); _M('ta_wood',col=(.24,.13,.065),rough=.5,vary=.5); _M('ta_deck',col=(.16,.12,.085),rough=.7,vary=.5)
_M('ta_leaf',type='leaf',col=(.045,.085,.022)); _M('ta_leaf2',type='leaf',col=(.075,.095,.025)); _M('ta_bark',col=(.07,.05,.035),rough=.9,vary=.5); _M('ta_cloth',col=(.03,.032,.04),rough=.9); _M('ta_cloth2',col=(.20,.15,.12),rough=.9); _M('ta_skin',col=(.36,.22,.15),rough=.7)
_M('ta_drum',col=(.55,.56,.57),rough=.5,vary=.3); _M('ta_red',col=(.42,.045,.03),rough=.55,vary=.35); _M('ta_cable',col=(.02,.02,.022),rough=.6)
_M('ta_seam',type='emit',ecol=(.88,.95,1.06),emit=3.8,wet=False); _M('ta_seam_soft',type='emit',ecol=(.74,.88,1.12),emit=.55,wet=False); _M('ta_edge',type='emit',ecol=(1.,.88,.70),emit=4.2,wet=False); _M('ta_cyan',type='emit',ecol=(.10,.74,1.02),emit=3.4,wet=False)
_M('ta_glow',type='emit',ecol=(1.,.56,.22),emit=1.15,wet=False); _M('ta_glow_lo',type='emit',ecol=(1.,.52,.19),emit=.42,wet=False); _M('ta_soffit',type='emit',ecol=(1.,.62,.30),emit=1.6,wet=False); _M('ta_crown',type='emit',ecol=(.86,.93,1.05),emit=1.5,wet=False)
_M('ta_glass',type='glass',col=(.86,.92,.93),f0=.06,vary=.01)
NU=20
for i in range(NU): _M(f'ta_up{i}',type='emit',ecol=(1.,.44,.125),emit=.035*1.245**i,wet=False)
for i,e in enumerate((.15,.08,.036,.016)): _M(f'ta_lvu{i}',col=(.085,.087,.092),rough=.5,metal=.4,vary=.35,ecol=(1.,.74,.46),emit=e)
NL=9   # lantern panels, baked uplight on concrete / lattice (pbr with a little emission: noise free, no fog glow)
for i in range(NL): _M(f'ta_lan{i}',type='emit',ecol=(1.,.46,.135),emit=.062*1.33**i,wet=False)
for i in range(12): _M(f'ta_cu{i}',col=(.36,.35,.335),rough=.82,vary=.65,ecol=(.84,.93,1.06),emit=.009*1.36**i)
for i in range(6): _M(f'ta_ru{i}',col=(.42,.045,.03),rough=.55,vary=.35,ecol=(1.,.13,.09),emit=.008*1.6**i); _M(f'ta_wu{i}',col=(.55,.56,.57),rough=.5,vary=.3,ecol=(.88,.94,1.04),emit=.013*1.6**i); _M(f'ta_bu{i}',col=(.43,.42,.395),rough=.55,vary=.4,ecol=(.95,.95,.98),emit=.014*1.75**i)
for i in range(3): _M(f'ta_thread{i}',type='emit',ecol=(1.,.80,.56),emit=(.7,1.3,2.2)[i],wet=False)
# several tenancies per tower: stacks of floors use different lighting habits so the windows cluster like in a real building
_ten=((.05,4,.10,0),(.13,7,.35,1),(.30,12,.80,1),(.17,2,.0,0),(.09,5,.25,3),(.02,4,.0,1))   # lit, span, corr, temp
for i,(l,sp,co,te) in enumerate(_ten):
    _F(f'ta_loom{i}',col=(.028,.030,.034),rough=.3,bay=1.5,floor=4.,winx=.965,winy=.83,sill=.11,mull=1,lit=l,span=sp,corr=co,temp=te,recess=0.,mw=.035,wavy=.014,strength=.85 if te else .82,f0=.13,frame=(.05,.05,.055),metal=.3)
    _F(f'ta_fdk{i}',col=(.022,.024,.030),rough=.28,bay=1.55,floor=4.,winx=.97,winy=.86,sill=.09,mull=1,lit=l,span=sp,corr=co,temp=te,recess=0.,mw=.03,wavy=.010,strength=.8 if te else .8,f0=.13,frame=(.04,.04,.045),metal=.4)
for i,(l,sp,te) in enumerate(((.24,2,0),(.36,2,3),(.14,2,0),(.30,1,0))): _F(f'ta_halo{i}',col=(.13,.125,.12),rough=.5,bay=3.,floor=3.6,winx=.94,winy=.76,sill=.10,mull=2,lit=l,span=sp,corr=.06,temp=te,recess=0.,mw=.04,wavy=.02,strength=.95,f0=.09,frame=(.07,.07,.07))
_F('ta_lobby',col=(.05,.045,.04),rough=.4,bay=3.,floor=8.,winx=.96,winy=.95,sill=.02,mull=2,lit=1.,span=9,corr=0.,temp=1,recess=0.,mw=.04,wavy=.006,strength=.42,transom=.42,f0=.06)
_F('ta_fold_gold',col=(.20,.12,.055),rough=.38,bay=1.0333,floor=4.,winx=.92,winy=.34,sill=.60,mull=1,lit=.40,span=6,corr=.25,temp=1,recess=.0,mw=.03,wavy=.02,strength=.42,f0=.10,frame=(.16,.10,.05),metal=.6)
# ---- vectorised helpers ------------------------------------------------------
_S=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],float)
_FC={'-z':(0,3,2,1),'+z':(4,5,6,7),'-y':(0,1,5,4),'+x':(1,2,6,5),'+y':(2,3,7,6),'-x':(3,0,4,7)}
def _b(a,n): return np.broadcast_to(np.asarray(a,float),(n,3))
def obb(m,C,X,Y,Z,mat,skip=()):
    """many oriented boxes: centres C (N,3), half axis vectors X,Y,Z (N,3) or (3,)"""
    C=np.asarray(C,float).reshape(-1,3); n=len(C)
    if n==0: return m
    X,Y,Z=_b(X,n),_b(Y,n),_b(Z,n); v=C[:,None]+_S[None,:,:1]*X[:,None]+_S[None,:,1:2]*Y[:,None]+_S[None,:,2:]*Z[:,None]
    f=np.array([t for k,q in _FC.items() if k not in skip for t in ((q[0],q[1],q[2]),(q[0],q[2],q[3]))]); t=(f[None]+np.arange(n)[:,None,None]*8).reshape(-1,3)
    L=np.linalg.norm(X,axis=1)[:,None]*_S[None,:,0]; H=np.linalg.norm(Z,axis=1)[:,None]*_S[None,:,2]+np.linalg.norm(Y,axis=1)[:,None]*_S[None,:,1]; return m.add(v.reshape(-1,3),t,mat,np.stack([L,H],-1).reshape(-1,2))
def bars(m,A,B,w,h,mat,up=(0,0,1),skip=()):
    """rectangular members from A to B, w across, h along 'up'"""
    A=np.asarray(A,float).reshape(-1,3); B=np.asarray(B,float).reshape(-1,3); d=B-A; L=np.linalg.norm(d,axis=1,keepdims=True); k=L[:,0]>1e-4; A,B,d,L=A[k],B[k],d[k],L[k]
    if len(A)==0: return m
    d=d/L; u=_b(up,len(k))[k] if np.ndim(up)>1 else _b(up,len(A)); u=np.where(np.abs((d*u).sum(1,keepdims=True))>.97,np.array([[1.,0,0]]),u); y=np.cross(u,d); y/=np.linalg.norm(y,axis=1,keepdims=True); z=np.cross(d,y); return obb(m,(A+B)/2,d*L/2,y*w/2,z*h/2,mat,skip)
def rods(m,A,B,r,mat,k=6,r1=None):
    """round members, smooth, open ended"""
    A=np.asarray(A,float).reshape(-1,3); B=np.asarray(B,float).reshape(-1,3); d=B-A; L=np.linalg.norm(d,axis=1,keepdims=True); q=L[:,0]>1e-4; A,B,d,L=A[q],B[q],d[q],L[q]; n=len(A)
    if n==0: return m
    d=d/L; u=np.where(np.abs(d[:,2:])>.9,np.array([[1.,0,0]]),np.array([[0,0,1.]])); x=np.cross(u,d); x/=np.linalg.norm(x,axis=1,keepdims=True); y=np.cross(d,x); a=np.arange(k)/k*2*np.pi
    N=np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]; r=np.broadcast_to(np.asarray(r,float),(n,))[:,None,None]; r1=r if r1 is None else np.broadcast_to(np.asarray(r1,float),(n,))[:,None,None]
    v=np.concatenate([A[:,None]+N*r,B[:,None]+N*r1],1); i=np.arange(k); j=(i+1)%k; f=np.r_[np.c_[i,j,j+k],np.c_[i,j+k,i+k]]; t=(f[None]+np.arange(n)[:,None,None]*2*k).reshape(-1,3); return m.add(v.reshape(-1,3),t,mat,None,np.concatenate([N,N],1).reshape(-1,3))
def wall(m,a,b,z0,z1,mat,n,bay,u0=0.,dv=0.):
    """facade quad a->b (outside on the right hand), exactly n bays wide"""
    u1=u0+n*bay; return m.add([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],[(0,1,2),(0,2,3)],mat,[(u0,z0+dv),(u1,z0+dv),(u1,z1+dv),(u0,z1+dv)])
def nrm(a,b): d=np.asarray(b,float)-np.asarray(a,float); L=np.linalg.norm(d); d/=L; return d,np.array([d[1],-d[0]]),L
def v3(p,z): p=np.asarray(p,float).reshape(-1,2); return np.c_[p,np.broadcast_to(np.asarray(z,float),(len(p),))]
def ledges(m,a,b,zs,dep,h,mat,skip=('+y',),off=0.):
    """horizontal strips on wall a->b at heights zs"""
    d,n,L=nrm(a,b); c=(np.asarray(a)+np.asarray(b))/2+n*(dep/2+off); zs=np.atleast_1d(np.asarray(zs,float)); return obb(m,np.c_[np.tile(c,(len(zs),1)),zs],(*(d*L/2),0),(*(-n*dep/2),0),(0,0,h/2),mat,skip)
def vfins(m,P,n,z0,z1,w,dep,mat,off=0.,skip=('+y','-z','+z')):
    """vertical blades at plan points P (K,2), outward normal n ((2,) or (K,2)), z0/z1 scalars or (K,)"""
    P=np.asarray(P,float).reshape(-1,2); K=len(P); n=np.broadcast_to(np.asarray(n,float),(K,2)); z0=np.broadcast_to(np.asarray(z0,float),(K,)); z1=np.broadcast_to(np.asarray(z1,float),(K,)); t=np.c_[-n[:,1],n[:,0]]; c=P+n*(off+dep/2); o=np.zeros(K)
    return obb(m,np.c_[c,(z0+z1)/2],np.c_[t*w/2,o],np.c_[-n*dep/2,o],np.c_[o,o,(z1-z0)/2],mat,skip)
def notch(x0,x1,y0,y1,c): return np.array([(x0+c,y0),(x1-c,y0),(x1-c,y0+c),(x1,y0+c),(x1,y1-c),(x1-c,y1-c),(x1-c,y1),(x0+c,y1),(x0+c,y1-c),(x0,y1-c),(x0,y0+c),(x0+c,y0+c)],float)
def ringbeam(m,poly,z0,z1,out,mat,inn=0.):
    """slab edge band around closed CCW polygon with vertex normals, sticks out 'out' (scalar or per vertex)"""
    P=np.asarray(poly,float); e=np.roll(P,-1,0)-P; e/=np.linalg.norm(e,axis=1,keepdims=True); nn=np.c_[e[:,1],-e[:,0]]; vn=nn+np.roll(nn,1,0); vn/=np.maximum((vn*nn).sum(1,keepdims=True),.3); o=np.broadcast_to(np.asarray(out,float),(len(P),))[:,None]; O=P+vn*o; I=P-vn*inn; K=len(P); i=np.arange(K); j=(i+1)%K
    z0=np.atleast_1d(np.asarray(z0,float)); z1=np.atleast_1d(np.asarray(z1,float)); vs=[];ts=[]
    for q,(a,b) in enumerate(zip(z0,z1)): vs+=[v3(I,a),v3(O,a),v3(O,b),v3(I,b)]
    base=np.concatenate([np.r_[np.c_[i,i+K,j+K],np.c_[i,j+K,j]][:,::-1],np.r_[np.c_[i+K,j+K,j+2*K],np.c_[i+K,j+2*K,i+2*K]],np.r_[np.c_[i+2*K,j+2*K,j+3*K],np.c_[i+2*K,j+3*K,i+3*K]]]); base[:2*K]=base[:2*K][:,::-1][:,[0,2,1]]
    t=(base[None]+np.arange(len(z0))[:,None,None]*4*K).reshape(-1,3); return m.add(np.concatenate(vs),t,mat)
def off_poly(P,o):
    P=np.asarray(P,float); e=np.roll(P,-1,0)-P; e/=np.linalg.norm(e,axis=1,keepdims=True); nn=np.c_[e[:,1],-e[:,0]]; vn=nn+np.roll(nn,1,0); vn/=np.maximum((vn*nn).sum(1,keepdims=True),.3); return P+vn*np.broadcast_to(np.asarray(o,float),(len(P),))[:,None]
def plant(m,x0,x1,y0,y1,z,rng,n=9):
    """rooftop clutter: chillers with fan cowls, ducts, tanks, hatches"""
    for i in range(n):
        sx,sy,sz=rng.uniform(2,5.5),rng.uniform(1.8,4),rng.uniform(1.2,3.4)
        if x1-x0<sx+.4 or y1-y0<sy+.4: continue
        cx,cy=rng.uniform(x0+sx/2,x1-sx/2),rng.uniform(y0+sy/2,y1-sy/2); mt=('ta_louvre','metal','concrete_dark','metal_dark')[rng.integers(4)]; m.box((cx,cy,z+.35+sz/2),(sx,sy,sz),mt); m.box((cx,cy,z+.18),(sx*.8,sy*.8,.36),'ta_steel_dk')
        for q in range(int(sx//1.7)): m.lathe([(.62,0),(.62,.35),(.5,.38),(.45,.2)],'metal_dark',10,(cx-sx/2+.95+q*1.7,cy,z+.35+sz))
    for i in range(n//3): 
        y=rng.uniform(y0+1,y1-1); bars(m,[(x0+1,y,z+.8)],[(x1-1,y,z+.8)],.7,.5,'metal'); 
    for i in range(n//3): p=(rng.uniform(x0+1,x1-1),rng.uniform(y0+1,y1-1)); rods(m,[(*p,z)],[(*p,z+rng.uniform(3,8))],.05,'metal',5)
def crane(m,p,z,rz,reach=13.):
    """facade maintenance unit: track base, turret, jib, hung cradle"""
    c=Mesh(); c.box((0,0,.6),(3.2,2.2,1.),'ta_white'); c.box((0,0,2.),(1.7,1.7,1.9),'ta_white'); c.box((-2.2,0,2.6),(2.4,1.5,1.3),'ta_steel_dk'); T=np.array([(0,0,3.),(reach*.55,0,5.2),(reach,0,5.5)]); bars(c,T[:-1],T[1:],.55,.75,'ta_white'); c.box((reach,0,5.),(.7,2.6,.5),'ta_steel_dk'); rods(c,[(reach,-1.1,5),(reach,1.1,5)],[(reach,-1.1,-6),(reach,1.1,-6)],.02,'ta_cable',4); c.box((reach,0,-6.4),(.8,2.8,1.1),'ta_steel'); return m.merge(c,xform((*p,z),rz))
def beacon(m,p,s=1.):
    m.lathe([(.12*s,-.5*s),(.12*s,0),(.34*s,.02*s),(.36*s,.1*s)],'ta_steel_dk',8,p); m.lathe([(.30*s,.1*s),(.30*s,.72*s),(.18*s,.86*s),(.01,.88*s)],'beacon_red',10,p); return m
def person(m,p,rz,rng):
    h=rng.uniform(.92,1.06); c=Mesh(); a='ta_cloth' if rng.random()<.7 else 'ta_cloth2'
    c.lathe([(.10,0),(.12,.45),(.17,.85),(.17,1.0),(.21,1.35),(.18,1.46),(.06,1.52)],a,8); c.lathe([(.06,1.5),(.10,1.58),(.105,1.68),(.07,1.78),(.01,1.80)],'ta_skin',8); rods(c,[(-.24,0,1.4),(.24,0,1.4)],[(-.27,.08,.85),(.27,.1,.85)],.05,a,5); return m.merge(c,xform(p,rz,h))
def tree(m,p,h,rng,n=520,cr=None,sz=1.):
    """small terrace tree: trunk, limbs, leaf cards"""
    cr=cr or h*.33; p=np.asarray(p,float); q=p+(rng.uniform(-.2,.2),rng.uniform(-.2,.2),h*.45); rods(m,[p],[q],.09*h/5,'ta_bark',6,.06*h/5); th=rng.uniform(0,6.28,6); e=q+np.c_[np.cos(th)*cr*.7,np.sin(th)*cr*.7,rng.uniform(.15,.42,6)*h]; rods(m,np.tile(q,(6,1)),e,.045*h/5,'ta_bark',4,.012)
    K=7; cc=np.r_[e,[q+(0,0,h*.42)]]; w=rng.integers(0,K,n); d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); c=cc[w]+d*(rng.random((n,1))**.45)*cr*.62*(1,1,.75); a=rng.normal(size=(n,3)); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(a,rng.normal(size=(n,3))); b/=np.linalg.norm(b,axis=1,keepdims=True); s=rng.uniform(.10,.2,(n,1))*h/5*sz
    v=np.stack([c-a*s,c-b*s*.55,c+a*s,c+b*s*.55],1).reshape(-1,3); k=np.arange(n)*4; t=np.r_[np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]]; uv=np.repeat(rng.random((n,2)),4,0); return m.add(v,t,'ta_leaf' if rng.random()<.6 else 'ta_leaf2',uv)
def split(z0,z1,fh,rng,lo=2,hi=9):
    out=[]; z=z0
    while z<z1-.01: q=min(z1,z+fh*int(rng.integers(lo,hi))); q=z1 if z1-q<fh*1.5 else q; out.append((z,q,int(rng.choice(6,p=(.24,.24,.09,.16,.17,.10))))); z=q
    return out
def faces_of(P):
    P=np.asarray(P,float); return [(P[i],P[(i+1)%len(P)]) for i in range(len(P))]
def lobby(m,P,z1,rng,core=5.5,mez=(),wallmat='ta_wood',lod=0,npl=4,seg=3.):
    """real glazed hall: glass skin, mullions, core wall, galleries with luminous ceilings, desk and a few people"""
    P=np.asarray(P,float); C=off_poly(P,-core); m.prism(C,0,z1,wallmat); m.cap(P,.06,'stone_dark'); lv=[*mez,z1]
    for a,b in faces_of(P):
        d,n,L=nrm(a,b); m.add([(*a,0),(*b,0),(*b,z1-.3),(*a,z1-.3)],[(0,1,2),(0,2,3)],'ta_glass',[(0,0),(L,0),(L,z1),(0,z1)]); N=max(1,round(L/seg)); Q=a+(b-a)*np.linspace(0,1,N+1)[:,None]
        bars(m,v3(Q-n*.1,0),v3(Q-n*.1,z1-.3),.07,.24,'ta_steel_dk',(*n,0)); ledges(m,a,b,[.15,3.1]+[z-.35 for z in mez],.12,.12,'ta_steel_dk',skip=(),off=-.14)
        ca=C[[np.argmin(((C-a)**2).sum(1)),np.argmin(((C-b)**2).sum(1))]]; 
        if L>12 and lod==0:   # battens and dark portals on the core wall
            k=int(np.linalg.norm(ca[1]-ca[0])/1.2); q=ca[0]+(ca[1]-ca[0])*np.linspace(.02,.98,max(k,2))[:,None]; bars(m,v3(q+n*.05,.1),v3(q+n*.05,z1-.6),.08,.12,'ta_brz_dk',(*n,0))
            for t in (.3,.7): c=ca[0]+(ca[1]-ca[0])*t+n*.12; obb(m,[(*c,1.5)],(*(d*1.6),0),(*(n*.08),0),(0,0,1.5),'black')
    for z in lv:
        ringbeam(m,off_poly(P,-.5 if z==z1 else -1.6),[z-.55],[z-.15],0.,'ta_white',core-.5 if z==z1 else core-1.6); ringbeam(m,off_poly(P,-core*.55),[z-.60],[z-.56],.32,'ta_soffit',.32); ringbeam(m,off_poly(C,.42),[z-.60],[z-.56],.22,'ta_soffit',.22)
        if z!=z1:
            G=off_poly(P,-1.65); j=(np.arange(len(G))+1)%len(G); bars(m,v3(G,z+.9),v3(G[j],z+.9),.06,.06,'ta_steel'); bars(m,v3(G,z+.45),v3(G[j],z+.45),.03,.03,'ta_steel')
    if lod==0:
        F_=faces_of(off_poly(P,-core*.5))
        for a,b in F_:
            d,n,L=nrm(a,b)
            if L<9: continue
            c=(a+b)/2; obb(m,[(*(c-n*.6),.6)],(*(d*2.2),0),(*(n*.4),0),(0,0,.55),'stone_dark')
            for q in range(int(npl)): t=rng.uniform(.05,.95); person(m,(*(a+(b-a)*t+n*rng.uniform(-1.2,1.4)),.06),rng.uniform(0,6.28),rng)
    for a,b in faces_of(off_poly(P,-core*.55)):
        d,n,L=nrm(a,b)
        if L>9: m.light((*((a+b)/2),lv[0]-1.1),(1.,.66,.36),34,.35,rng=20)
# ==== 1. LOOM =================================================================
def _slab(m,side,k,z0,z1,lod,rng,fh=4.):
    """one storey stack of one slab between two belts"""
    x0,x1,y0,y1=_plan(side,k); c=.95; P=notch(x0,x1,y0,y1,c); ten=split(z0,z1,fh,np.random.default_rng((71,side+1,k)))
    for q,(a,b) in enumerate(faces_of(P)):
        d,n,L=nrm(a,b); 
        if L<1.2: m.add([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],[(0,1,2),(0,2,3)],'ta_panel',[(0,z0),(L,z0),(L,z1),(0,z1)]); continue
        nb=2*max(1,round(L/3.)); long_=L>30; [wall(m,a,b,za,zb,f'ta_loom{t}',nb,1.5,1.5*(37*q+200*k+(900 if side>0 else 0))) for za,zb,t in ten]
        joint=(n[0]*side<-.5)   # face looking into the joint
        s=np.linspace(0,1,nb//2+1)[:,None]; F_=a+(b-a)*s; S_=a+(b-a)*(s[:-1]+.5/(nb//2));
        r2=np.random.default_rng((72,side+1,k,q)); e12=np.arange(z0,z1-.1,12.); nose={}
        if not joint:   # loom threads: a few fins carry a slim light line over part of their height
            for f in range(len(F_)):
                if r2.random()<(.17 if not long_ else .10)*(.45+.22*k): i0=int(r2.integers(0,len(e12))); nose[f]=(i0,min(len(e12),i0+int(r2.integers(1,5))),1+int(r2.integers(0,3)))
        seg=[]   # fin index, z0, z1, nose level
        for f in range(len(F_)):
            if lod==0: i0,i1,lv=nose.get(f,(0,0,0)); seg+=[(f,t,min(t+12.,z1),lv if i0<=c_<i1 else 0) for c_,t in enumerate(e12)]
            elif f in nose: i0,i1,lv=nose[f]; seg+=[(f,x,y,l_) for x,y,l_ in ((z0,e12[i0],0),(e12[i0],min(e12[i1-1]+12.,z1),lv),(min(e12[i1-1]+12.,z1),z1,0)) if y-x>.5]
            else: seg.append((f,z0,z1,0))
        dep=.5 if not joint else .16; seg=np.array(seg,float); FF=F_[seg[:,0].astype(int)]; za=seg[:,1]; zb=seg[:,2]-(.05 if lod==0 else 0); nv=seg[:,3].astype(int)
        vfins(m,FF,n,za,zb,.09,dep-.07,'ta_fin',skip=('+y','-y') if lod==0 else ('+y','-y','-z','+z'))
        for lv in range(4):
            g=nv==lv
            if g.any(): vfins(m,FF[g],n,za[g],zb[g],.17,.07,'ta_nose' if lv==0 else f'ta_thread{lv-1}',off=dep-.07,skip=() if lod==0 else ('+y','-z','+z'))
        if lod==0:
            vfins(m,S_,n,z0,z1,.07,.13,'ta_fin'); ledges(m,a,b,np.arange(z0,z1-.1,fh)+.02,.10,.16,'ta_fin'); 
def _plan(side,k):
    W=21.-.6*k; L=48.-1.05*k; yc=-4.5*side; return (1.5,1.5+W,yc-L/2,yc+L/2) if side>0 else (-1.5-W,-1.5,yc-L/2,yc+L/2)
def _belt(m,side,k,z0,z1,lod):
    """mechanical floors: louvred plant wall set back behind a steel lattice, bright slab edges, faint service light"""
    P=notch(*_plan(side,k),.95); I=off_poly(P,-1.5); K=off_poly(notch(*_plan(side,min(k+1,5)),.95),0)
    m.prism(I,z0,z1,'ta_louvre'); m.prism(off_poly(P,.32),z0-.35,z0+.35,'ta_fin','ta_steel_dk',bottom=True); m.prism(off_poly(P,.32),z1-.35,z1+.30,'ta_fin','ta_steel_dk',bottom=True)
    for (a,b),(ia,ib) in zip(faces_of(P),faces_of(I)):
        d,n,L=nrm(a,b)
        if L<1.2: continue
        N=max(2,round(L/4.)); s=np.linspace(0,1,N+1)[:,None]; Q=a+(b-a)*s-n*.25; zm=(z0+z1)/2; w=.30 if lod==0 else .42
        bars(m,v3(Q,z0+.35),v3(Q,z1-.35),.34,.34,'ta_steel',(*n,0)); bars(m,v3(Q[:-1],zm),v3(Q[1:],zm),.26,.26,'ta_steel')
        up=(*n,0); bars(m,np.r_[v3(Q[:-1],z0+.3),v3(Q[1:],z0+.3)],np.r_[v3(Q[1:],z1-.3),v3(Q[:-1],z1-.3)],.18,w,'ta_steel',up)
        if lod==0:
            ledges(m,ia,ib,np.arange(z0+.7,z1-.4,.42),.24,.05,'ta_louvre'); C=(Q[:-1]+Q[1:])/2; obb(m,v3(C+n*.12,zm),(*(d*.45),0),(*(n*.05),0),(0,0,.45),'ta_steel')
        for i,(h0,h1) in enumerate(((.35,1.3),(1.3,2.6),(2.6,4.2),(4.2,6.2))): A_=v3(ia+n*.03,0)[0]; B_=v3(ib+n*.03,0)[0]; m.add([A_+(0,0,z0+h0),B_+(0,0,z0+h0),B_+(0,0,z0+h1),A_+(0,0,z0+h1)],[(0,1,2),(0,2,3)],f'ta_lvu{i}')
def loom(lod=0,seed=7):
    """560 m twin slab tower, long axis along y, joint with light seam faces -y and +y"""
    m=Mesh(); rng=np.random.default_rng(seed); Z=[24,92,188,284,380,476,520]; bh=8.; TB=452.
    for side in (-1,1):
        zt=520. if side<0 else TB
        for k in range(6):
            a=Z[k]+(bh if k else 0); b=min(Z[k+1],zt)
            if a>=zt: break
            _slab(m,side,k,a,b,lod,rng)
            if k<5 and Z[k+1]<zt: _belt(m,side,k,Z[k+1],Z[k+1]+bh,lod)
        # base: tall lobby set back behind columns
        P=notch(*_plan(side,0),.95); I=off_poly(P,-2.6)
        a0,a1,b0,b1=_plan(side,0); lobby(m,np.array([(a0+2.6,b0+2.6),(a1-2.6,b0+2.6),(a1-2.6,b1-2.6),(a0+2.6,b1-2.6)]),23.6,rng,4.2,(8.,16.),lod=lod)
        for a,b in faces_of(P):
            d,n,L=nrm(a,b)
            if L<1.2: continue
            N=max(2,round(L/6)); Q=a+(b-a)*np.linspace(0,1,N+1)[:,None]; bars(m,v3(Q-n*.4,0),v3(Q-n*.4,23.7),.7,.9,'ta_fin',(*n,0)); bars(m,v3(Q+n*.1,0),v3(Q+n*.1,23.7),.2,.12,'ta_nose',(*n,0))
        m.prism(off_poly(P,.4),23.6,24.2,'ta_nose','ta_steel_dk'); m.cap(off_poly(P,.4),23.6,'ta_wood',True); m.cap(off_poly(P,-1.),23.55,'ta_glow_lo',True)
        xm=(P[:,0].min()+P[:,0].max())/2
        for sg in (-1,1):
            ye=P[:,1].min() if sg<0 else P[:,1].max(); m.box((xm,ye+sg*2.2,6.9),(15.,6.4,.32),'ta_fin'); m.box((xm,ye+sg*2.2,6.71),(13.6,5.2,.05),'ta_soffit',bottom=True); m.box((xm,ye+sg*5.42,6.9),(15.2,.10,.42),'ta_nose'); rods(m,[(xm+e,ye-sg*.2,12.) for e in (-6,0,6)],[(xm+e,ye+sg*4.8,7.1) for e in (-6,0,6)],.05,'ta_steel',6); m.light((xm,ye+sg*2.4,6.5),(1.,.62,.30),40,.3,rng=16)
        xe=P[:,0].max() if side>0 else P[:,0].min(); m.box((xe+side*1.5,(P[:,1].min()+P[:,1].max())/2,6.9),(4.2,30,.28),'ta_fin'); m.box((xe+side*1.5,(P[:,1].min()+P[:,1].max())/2,6.73),(.25,28,.05),'ta_soffit',bottom=True)
    # joint: lining, seam, cross ties ------------------------------------------------
    for sg in (-1,1):
        fr=[(24 if k==0 else Z[k]+bh,Z[k+1],k) for k in range(5)]
        for (a,b,k) in fr:
            xa=_plan(-1 if sg<0 else 1,k); face=(xa[2] if sg<0 else xa[3]); yb=face-sg*3.2; ys=face-sg*.45; top=min(b,TB+16.)
            if a>=top: continue
            sx=(-.62,.42,-.30,.62,-.42)[k]*(1 if sg<0 else -1); n=(0,sg)
            p,q=((-1.5,yb),(1.5,yb)) if sg<0 else ((1.5,yb),(-1.5,yb)); m.add([(*p,a),(*q,a),(*q,top),(*p,top)],[(0,1,2),(0,2,3)],'ta_lining',[(0,a),(3,a),(3,top),(0,top)])
            obb(m,[(sx,(yb+ys)/2,(a+top)/2)],(.11,0,0),(0,abs(yb-ys)/2,0),(0,0,(top-a)/2),'ta_fin'); obb(m,[(sx,ys+sg*.05,(a+top)/2)],(.15,0,0),(0,.05,0),(0,0,(top-a)/2-.6),'ta_seam')
            obb(m,[(sx-.42,yb+sg*.06,(a+top)/2),(sx+.42,yb+sg*.06,(a+top)/2)],(.05,0,0),(0,.03,0),(0,0,(top-a)/2-.6),'ta_seam_soft')
            if lod==0: zz=np.arange(a+4,top-1,4.); obb(m,np.c_[np.zeros(len(zz)),np.full(len(zz),yb+sg*.25),zz],(1.5,0,0),(0,.25,0),(0,0,.12),'ta_fin'); zz=np.arange(a+12,top-3,24.); bars(m,np.c_[np.full(len(zz),-1.5),np.full(len(zz),ys-sg*.5),zz],np.c_[np.full(len(zz),1.5),np.full(len(zz),ys-sg*.5),zz],.3,.4,'ta_steel')
            if k<4 or b<TB:   # belt link: the lattice is woven across the joint
                z0,z1=b,b+bh; y=face-sg*.6
                if z1<TB: m.add([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],[(0,1,2),(0,2,3)],'ta_louvre'); A=[(-1.5,y,z0),(1.5,y,z0),(-1.5,y,z0+4),(1.5,y,z0+4),(-1.5,y,z0+4)]; B=[(1.5,y,z0+4),(-1.5,y,z0+4),(1.5,y,z1),(-1.5,y,z1),(1.5,y,z0+4)]; bars(m,A,B,.22,.3,'ta_steel',(0,1,0))
        m.box((0,sg*8,12),(3,.6,24),'ta_lining')
    # above slab B the seam carries on as a slim blade on the free edge of slab A
    for sg in (-1,1):
        for a,b,k in ((TB+16.,476,4),(484,519.6,5)):
            y=(_plan(-1,k)[2] if sg<0 else _plan(-1,k)[3])-sg*.9; obb(m,[(-1.5+.35,y,(a+b)/2)],(.35,0,0),(0,.12,0),(0,0,(b-a)/2),'ta_fin'); obb(m,[(-1.5+.72,y,(a+b)/2)],(.05,0,0),(0,.13,0),(0,0,(b-a)/2-.6),'ta_seam')
    # slab B top: parapet screen, plant, cradle crane --------------------------------
    pb=_plan(1,4); P=notch(*pb,.95); m.cap(P,TB,'roof'); 
    for a,b in faces_of(P):
        d,n,L=nrm(a,b)
        if L<1.2: continue
        N=round(L/1.5); Q=a+(b-a)*np.linspace(0,1,N+1)[:,None]; vfins(m,Q[::2],n,TB,TB+16,.11,.5,'ta_fin',skip=()); vfins(m,Q[::2],n,TB,TB+16.2,.17,.07,'ta_nose',off=.5,skip=()); 
        if lod==0: vfins(m,Q[1::2],n,TB,TB+14.5,.09,.25,'ta_fin',skip=())
        ledges(m,a,b,[TB+.4,TB+5,TB+9.8,TB+14.6],.22,.26,'ta_steel',skip=(),off=-.25); ledges(m,a,b,[TB+.65],.12,.10,'ta_crown',skip=(),off=-.5)
        if lod==0: R=Q[::4]; bars(m,v3(R-n*.2,TB+14),v3(R-n*4.5,TB),.18,.25,'ta_steel_dk')
    x0,x1,y0,y1=pb; m.box(((x0+x1)/2,(y0+y1)/2,TB+4.5),(9,20,9),'ta_louvre',top='roof'); plant(m,x0+2,x1-2,y0+2.5,y0+11,TB,rng,7); plant(m,x0+2,x1-2,y1-11,y1-2.5,TB,rng,6)
    for y in (y0+7,y1-7): m.light(((x0+x1)/2,y,TB+4.),(.86,.93,1.05),130,.25,rng=30)
    m.box(((x0+x1)/2,(y0+y1)/2,TB+9.4),(6,12,.9),'ta_steel_dk'); m.box((x1-8,y0+15,TB+11),(3.6,3.2,4.),'ta_steel_dk'); crane(m,(x1-8,y0+15),TB+13,-.9,17.)
    # slab A roof and lantern -------------------------------------------------------
    x0,x1,y0,y1=_plan(-1,5); z0,z1=522.,560.; P=np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]); m.prism(off_poly(notch(x0,x1,y0,y1,.95),.32),519.7,522,'ta_fin','roof',bottom=True); lv=np.linspace(z0,z1,9)
    for a,b in faces_of(P):
        d,n,L=nrm(a,b); N=round(L/3.); Q=a+(b-a)*np.linspace(0,1,N+1)[:,None]; big=np.arange(N+1)%3==0; big[-1]=True
        bars(m,v3(Q[big],z0),v3(Q[big],z1),.42,.42,'ta_steel',(*n,0)); bars(m,v3(Q[~big],z0),v3(Q[~big],z1),.18,.30,'ta_steel',(*n,0)); ledges(m,a,b,lv,.34,.34,'ta_steel',skip=(),off=-.17); ledges(m,a,b,[z1+.1],.7,.55,'ta_nose',skip=(),off=-.35)
        G=np.nonzero(big)[0]; pa,pb_=Q[G[:-1]],Q[G[1:]]
        for i in range(0,8,4): bars(m,np.r_[v3(pa,lv[i]),v3(pb_,lv[i])],np.r_[v3(pb_,lv[i+4]),v3(pa,lv[i+4])],.16,.24,'ta_steel',(*n,0))
        if lod==0:
            zs=np.concatenate([np.linspace(lv[i],lv[i+1],5)[1:-1] for i in range(8)]); ledges(m,a,b,zs,.05,.09,'ta_steel_dk',skip=('+y',),off=-.02)
    cx,cy=(x0+x1)/2,(y0+y1)/2; W,L=x1-x0,y1-y0
    for y,w,h in ((cy-11,6,34),(cy+9,7,26)):   # luminous stair cores behind steel ribs
        ns=int(h/2.375); hs=np.linspace(z0,z0+h,ns+1); cnr=[(cx-3,y-w/2),(cx+3,y-w/2),(cx+3,y+w/2),(cx-3,y+w/2)]
        for a,b in faces_of(cnr):
            a,b=np.array(a),np.array(b); nb=4
            for c_ in range(nb):
                p,q=a+(b-a)*c_/nb,a+(b-a)*(c_+1)/nb
                for i in range(ns): lv_=int(np.clip(round(7.6-5.*(i/ns)**.8+rng.uniform(-.9,.9)-(1.3 if i%2 else 0)),0,NL-1)); m.add([(*p,hs[i]),(*q,hs[i]),(*q,hs[i+1]),(*p,hs[i+1])],[(0,1,2),(0,2,3)],f'ta_lan{lv_}')
        m.box((cx,y,z0+h+.1),(6.6,w+.6,.3),'ta_steel_dk')
        for sx in (-1,1):   # stair flights read as silhouettes on the luminous skin
            g=np.arange(0,int(h//4.75)); a=np.where(g%2==0,-1,1)*(w/2-.4); bars(m,np.c_[np.full(len(g),cx+sx*3.1),y+a,z0+.5+g*4.75],np.c_[np.full(len(g),cx+sx*3.1),y-a,z0+.5+(g+1)*4.75],.10,.55,'ta_steel_dk')
        for i in range(int(h//4.75)+1): m.box((cx,y,z0+.3+i*4.75),(6.6,w+.6,.4),'ta_steel_dk')
        C=[(cx+sx*3.05,y+t) for sx in(-1,1) for t in np.linspace(-w/2,w/2,5)]+[(cx+t,y+sy*(w/2+.05)) for sy in(-1,1) for t in np.linspace(-3,3,5)]; bars(m,v3(C,z0),v3(C,z0+h),.16,.16,'ta_steel_dk')
    m.box((cx,cy-1,z0+17.5),(7,6.5,7),'ta_brz_dk'); rods(m,[(cx+a*3,cy-1+b*2.8,z0+21) for a in(-1,1) for b in(-1,1)],[(cx+a*3,cy-1+b*2.8,z1) for a in(-1,1) for b in(-1,1)],.09,'ta_cable',5)   # tuned mass damper block
    for z in (lv[2],lv[5]):
        A=[(x0,y,z) for y in np.linspace(y0+3,y1-3,9)]; B=[(x1,y,z) for y in np.linspace(y0+3,y1-3,9)]; bars(m,A,B,.22,.4,'ta_steel')
    A=[(x0,y,z1) for y in np.linspace(y0,y1,8)]; B=[(x1,y,z1) for y in np.linspace(y0,y1,8)]; bars(m,A,B,.25,.5,'ta_steel')
    for y in (cy-17.5,cy-4.5,cy+3.,cy+17):
        for z in (z0+5,z0+20): m.light((cx+(3.9 if z<z0+9 else -3.9),y,z),(1.,.50,.18),170,.35,rng=36)
    beacon(m,(x0+.6,y0+.6,z1+.9),1.5); beacon(m,(x1-.6,y1-.6,z1+.9),1.5); rods(m,[(cx-4,cy-16,z1),(cx+4,cy+15,z1)],[(cx-4,cy-16,z1+7),(cx+4,cy+15,z1+5)],.09,'metal',6,.03)
    return m
# ==== 2. FOLD =================================================================
FW,FT=31.,np.tan(np.radians(7.)); FY0,FYB=-17.,13.; FTOP0,FTOP1=352.,384.
def _bez(P,n=400): t=np.linspace(0,1,n)[:,None]; P=np.asarray(P,float); return (1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]
_FC_=_bez([(-31,0),(-31,165),(13,168),(31,384)])
def xc(z): return np.interp(z,_FC_[:,1],_FC_[:,0])
def zc(x): return np.interp(x,_FC_[:,0],_FC_[:,1])
def yf(x,z): return FY0+FT*np.abs(x-xc(z))
def ftop(x): return FTOP0+(FTOP1-FTOP0)*(np.asarray(x,float)+FW)/(2*FW)
def xtop(z): return np.clip(-FW+2*FW*(np.asarray(z,float)-FTOP0)/(FTOP1-FTOP0),-FW,FW)
def _strip(m,xa,xb,z,mat,yfun=yf,u0=0.,out=0.,uv='xz'):
    """ruled strip on the river face between xa(z) and xb(z)"""
    z=np.asarray(z,float); xa=np.broadcast_to(np.asarray(xa,float),z.shape); xb=np.broadcast_to(np.asarray(xb,float),z.shape); A=np.c_[xa,yfun(xa,z)-out,z]; B=np.c_[xb,yfun(xb,z)-out,z]; n=len(z); v=np.r_[A,B]; i=np.arange(n-1); t=np.r_[np.c_[i,i+n,i+n+1],np.c_[i,i+n+1,i+1]]; return m.add(v,t,mat,np.c_[np.r_[xa,xb]+FW+u0,np.r_[z,z]])
def fold(lod=0,seed=3):
    """385 m folded slab: bronze lit fins above/left of the crease, dark glass right of it, front (river) = -y"""
    m=Mesh(); rng=np.random.default_rng(seed); zb=20.; rows=np.arange(zb,FTOP1+.1,4.); rr=np.sort(np.r_[rows]); L_=xtop(rr); C_=xc(rr)
    _strip(m,L_,C_,rr,'ta_fold_gold')
    for a,b,t in split(zb,384.,4.,np.random.default_rng(73)): q=np.arange(a,b+.1,4.); _strip(m,xc(q),FW,q,f'ta_fdk{t}',u0=310.)
    # --- bronze side: light shelves with uplight, and deep fins
    sp=62/60 if lod==0 else 62/20; xs=np.arange(-FW,FW+.01,sp); zz=np.arange(zb,FTOP1,4.); jit=rng.uniform(-.55,.45,len(zz)); dead=rng.random(len(zz))<.05
    for i,z in enumerate(zz):
        xl,xr=float(xtop(z+2.)),float(min(xc(z),xc(z+2.))) 
        if xr-xl<.8: continue
        N=max(1,int(np.ceil((xr-xl)/(3.1 if lod==0 else 10.)))); e=xr-(xr-xl)*np.linspace(1,0,N+1); hb=np.array((.16,.32,.52,.76,1.04,1.36,1.7,2.05,2.4) if lod==0 else (.16,.8,2.36)); wob=0.
        for a,b in zip(e[:-1],e[1:]):
            dist=xr-(a+b)/2; wob=.7*wob+rng.uniform(-.5,.5); lv=3.4+12.6*np.exp(-dist/25.)+2.2*jit[i]+wob+2.0*np.sin((z-60)/330*np.pi)-(3. if dead[i] else 0)
            for h0,h1 in zip(hb[:-1],hb[1:]):
                q=int(np.clip(round(lv+3.6-5.6*((h0+h1)/2)**.75),0,NU-1)); h0+=z;h1+=z; m.add([(a,yf(a,h0)-.04,h0),(b,yf(b,h0)-.04,h0),(b,yf(b,h1)-.04,h1),(a,yf(a,h1)-.04,h1)],[(0,1,2),(0,2,3)],f'ta_up{q}')
        bars(m,[(xl,yf(xl,z)-.18,z+.06)],[(xr,yf(xr,z)-.18,z+.06)],.36,.12,'ta_brz')
    step=4. if lod==0 else 16.; A=[];B=[]
    for x in xs:
        z0=max(zb,float(zc(x))+.3); z1=float(ftop(x))+2.2+(1.5 if int(round((x+FW)/sp))%6==0 else 0)
        if z1-z0<1: continue
        e=np.r_[z0,np.arange(np.ceil((z0+.01)/step)*step,z1-.3,step),z1]; A.append(np.c_[np.full(len(e)-1,x),yf(x,np.minimum(e[:-1],384)),e[:-1]]); B.append(np.c_[np.full(len(e)-1,x),yf(x,np.minimum(e[1:],384)),e[1:]-(.04 if lod==0 else 0)])
    A,B=np.concatenate(A),np.concatenate(B); nl=np.array([-np.sin(np.radians(7)),-np.cos(np.radians(7)),0]); D=.72
    bars(m,A+nl*(D/2),B+nl*(D/2),.075,D-.06,'ta_brz',tuple(nl)); bars(m,A+nl*(D+.0),B+nl*(D+.0),.17 if lod==0 else .30,.07,'ta_brz',tuple(nl))
    # --- crease blade and the partial bright line
    zq=np.arange(zb,384.1,2. if lod==0 else 6.); X=np.c_[xc(zq),np.full(len(zq),FY0),zq]; bars(m,X[:-1]+(0,-.28,0),X[1:]+(0,-.28,0),.22,1.1,'ta_brz_dk',(0,1,0)); f=zq[:-1]/384; g=(f>.30)&(f<.80); bars(m,X[:-1][g]+(0,-.88,0),X[1:][g]+(0,-.88,0),.17,.10,'ta_edge',(0,1,0))
    for lo,hi,mt in ((.24,.30,'ta_seam_soft'),(.80,.85,'ta_seam_soft')): g=(f>=lo)&(f<=hi); bars(m,X[:-1][g]+(0,-.88,0),X[1:][g]+(0,-.88,0),.2,.08,'ta_thread1',(0,1,0))
    # --- dark glass side: slim caps and floor lines, louvred refuge floors
    if lod==0:
        A=[];B=[]; nr=np.array([np.sin(np.radians(7)),-np.cos(np.radians(7)),0])
        for k,x in enumerate(np.arange(-FW+1.55,FW+.01,1.55)):
            z1=float(zc(x))-.4; 
            if z1<zb+1: continue
            e=np.r_[np.arange(zb,z1-.5,16.),z1]; A.append(np.c_[np.full(len(e)-1,x),yf(x,e[:-1]),e[:-1]]); B.append(np.c_[np.full(len(e)-1,x),yf(x,e[1:]),e[1:]])
        A,B=np.concatenate(A),np.concatenate(B); bars(m,A+nr*.07,B+nr*.07,.06,.16,'ta_fin',tuple(nr)); g=(np.round((A[:,0]+FW)/1.55).astype(int)%4)==0; bars(m,A[g]+nr*.22,B[g]+nr*.22,.09,.44,'ta_fin',tuple(nr)); bars(m,A[g]+nr*.46,B[g]+nr*.46,.15,.06,'ta_nose',tuple(nr))
        z=zz[zz>zb]; a=np.c_[xc(z)+.25,yf(xc(z)+.25,z)-.05,z]; b=np.c_[np.full(len(z),FW),yf(FW,z)-.05,z]; bars(m,a,b,.12,.14,'ta_fin'); bars(m,a+(0,-.16,3.62),b+(0,-.16,3.62),.34,.05,'ta_fin')
    for z0 in (128.,256.):
        r=np.array([z0,z0+4]); _strip(m,xc(r)+.3,FW,r,'ta_louvre',out=.10); 
        if lod==0: z=np.arange(z0+.3,z0+4,.4); bars(m,np.c_[xc(z)+.4,yf(xc(z)+.4,z)-.2,z],np.c_[np.full(len(z),FW),yf(FW,z)-.2,z],.22,.06,'ta_louvre')
    # --- ends and back
    def side(x,zt,sg):
      for a_,b_,t_ in split(zb,zt,4.,np.random.default_rng(75+sg)):
        mat=f'ta_fdk{t_}'; r=np.arange(a_,b_+.1,4.); F_=np.c_[np.full(len(r),x),yf(x,r),r]; K_=np.c_[np.full(len(r),x),np.full(len(r),FYB),r]; P,Q=(F_,K_) if sg>0 else (K_,F_); n=len(r); i=np.arange(n-1); m.add(np.r_[P,Q],np.r_[np.c_[i,i+n,i+n+1],np.c_[i,i+n+1,i+1]],mat,np.r_[np.c_[P[:,1]*sg+500,r],np.c_[Q[:,1]*sg+500,r]])
      if True:
        ys=np.arange(FYB,-18,-3.1 if lod==0 else -6.2); A=[];B=[]
        for y in ys:
            t=np.arange(zb,zt+.1,16. if zt>353 else 8.); t[-1]=zt; ok=yf(x,t)<y-.1; q=ok[:-1]&ok[1:]; A.append(np.c_[np.full(q.sum(),x+sg*.2),np.full(q.sum(),y),t[:-1][q]]); B.append(np.c_[np.full(q.sum(),x+sg*.2),np.full(q.sum(),y),t[1:][q]])
        bars(m,np.concatenate(A),np.concatenate(B),.10,.42,'ta_brz_dk' if sg<0 else 'ta_fin',(1,0,0)); z=np.arange(zb,zt,4.)
        if lod==0: bars(m,np.c_[np.full(len(z),x+sg*.1),yf(x,z),z],np.c_[np.full(len(z),x+sg*.1),np.full(len(z),FYB),z],.2,.16,'ta_fin')
        for z0 in (128.,256.): h=yf(x,z0); m.box((x,(h+FYB)/2,z0+2),(.5,FYB-h-.4,3.8),'ta_louvre')
        e=np.arange(zb,zt+.1,8.); e[-1]=zt; Y=yf(x,e); bars(m,np.c_[np.full(len(e)-1,x),Y[:-1],e[:-1]],np.c_[np.full(len(e)-1,x),Y[1:],e[1:]],.5,.5,'ta_brz_dk' if sg<0 else 'ta_fin',(0,1,0))
    side(-FW,FTOP0,-1); side(FW,FTOP1,1)
    a,b=(FW,FYB),(-FW,FYB); [wall(m,a,b,z0,z1,f'ta_fdk{t}',40,1.55,806.) for z0,z1,t in split(zb,FTOP0,4.,np.random.default_rng(77))]; m.add([(*a,FTOP0),(*b,FTOP0),(*a,FTOP1)],[(0,1,2)],'ta_fdk1',[(806,FTOP0),(868,FTOP0),(806,FTOP1)])
    for x in np.arange(-FW,FW+.1,3.1 if lod==0 else 6.2): vfins(m,[(x,FYB)],(0,1),zb,ftop(x)+1.5,.10,.42,'ta_fin')
    if lod==0: z=np.arange(zb,FTOP0,4.); ledges(m,a,b,z,.14,.16,'ta_fin')
    for x,w,h in ((-9,11,330),(12,8,356)):   # lift cores on the back
        m.box((x,FYB+1.2,h/2),(w,2.4,h),'ta_panel',top='roof'); z=np.arange(8,h,8.); obb(m,np.c_[np.full(len(z),x),np.full(len(z),FYB+2.45),z],(w/2,0,0),(0,.06,0),(0,0,.12),'ta_fin'); m.box((x,FYB+2.46,h/2),(.35,.12,h-30),'ta_seam_soft')
    # --- sloped roof: ribs, skylights, gutter, parapet
    xs2=np.linspace(-FW,FW,25); zt=ftop(xs2); yfr=yf(xs2,np.minimum(zt,384)); A=np.c_[xs2,yfr,zt]; B=np.c_[xs2,np.full(25,FYB),zt]; i=np.arange(24); m.add(np.r_[A,B],np.r_[np.c_[i,i+1,i+26],np.c_[i,i+26,i+25]],'ta_panel',np.r_[A[:,:2],B[:,:2]]); bars(m,A+(0,.3,.25),B+(0,-.2,.25),.22,.5,'ta_steel_dk')
    bars(m,A[:-1]+(0,0,.5),A[1:]+(0,0,.5),.7,1.3,'ta_brz'); bars(m,B[:-1]+(0,0,.5),B[1:]+(0,0,.5),.6,1.3,'ta_fin'); bars(m,[A[0]+(0,0,.5),A[-1]+(0,0,.5)],[B[0]+(0,0,.5),B[-1]+(0,0,.5)],.6,1.3,'ta_fin')
    for j in range(2,22,3):
        a=(A[j]+B[j])/2; b=(A[j+1]+B[j+1])/2; bars(m,[a+(.4,0,.2)],[b+(-.4,0,.2)],7.,.24,'ta_glow_lo' if j%2 else 'ta_louvre')
    for x,y in ((-24,10),(-19.5,10.2),(-13,-8.5),(-9,10),(-2,10.4),(2.4,10),(7,-7.5),(13,10.2),(17,10),(21,-6),(25.5,2)):   # level plant units and cowls on kerbs
        h=rng.uniform(1.1,2.1); w,d=rng.uniform(1.6,3.),rng.uniform(1.4,2.4); z=float(ftop(x)); m.box((x,y,z+h/2),(w,d,h+1.4),('ta_louvre','metal_dark','ta_steel')[int(rng.integers(3))]); m.lathe([(.5,0),(.5,.35),(.42,.38),(.36,.2)],'metal_dark',12,(x,y,z+h+.7)); rods(m,[(x+w/2+.4,y,z)],[(x+w/2+.4,y,z+rng.uniform(1.8,3.2))],.09,'metal',6)
    for y in (-3,7): bars(m,[(-FW+2,y,FTOP0+2.3)],[(FW-2,y,FTOP1+.4)],.35,.35,'ta_steel')
    beacon(m,(FW-.4,FYB-.5,FTOP1+1.3),1.3); beacon(m,(FW-.4,float(yf(FW,384))+.6,FTOP1+1.3),1.3); rods(m,[(FW-3,FYB-3,FTOP1-2)],[(FW-3,FYB-3,FTOP1+9)],.11,'metal',6,.04)
    # --- base: lobby behind bronze columns, canopy
    P=np.array([(-FW,FY0),(FW,FY0+FT*62),(FW,FYB),(-FW,FYB)]); I=off_poly(P,-3.); 
    lobby(m,I,zb-1.1,rng,6.,(9.,),lod=lod,npl=7)
    m.prism(off_poly(P,.35),zb-1.1,zb+.1,'ta_brz','ta_steel_dk'); m.cap(off_poly(P,.35),zb-1.1,'ta_wood',True); m.cap(off_poly(P,-1.4),zb-1.14,'ta_glow_lo',True)
    for a,b in faces_of(P):
        d,n,L=nrm(a,b); N=round(L/6.2); Q=a+(b-a)*np.linspace(0,1,N+1)[:,None]-n*.6; bars(m,v3(Q,0),v3(Q,zb-1),.5,1.1,'ta_brz',(*n,0))
    c=(P[0]+P[1])/2; r=np.arctan2(*(P[1]-P[0])[::-1]); m.box((c[0],c[1]-3.2,5.4),(26,7.5,.45),'ta_brz_dk',rot=r); m.box((c[0],c[1]-3.2,5.14),(24.5,6.2,.06),'ta_soffit',rot=r,bottom=True)
    return m
# ==== 3. HALO =================================================================
HA,HB,HI,HJ=48.,29.,36.5,17.5; HX=37.
def _rt(m,cx,nfl,top,lod,rng,gardens,sgn):
    """one rounded tower: glass drum, projecting slab bands that swell to balconies at the corners, sky gardens, crown"""
    kk=6 if lod==0 else 3; W,D,R=30.4,26.4,8.; P=rrect(W,D,R,kk)+(cx,0); n=len(P); fh=3.6; per=np.linalg.norm(np.roll(P,-1,0)-P,axis=1); u=np.r_[0,np.cumsum(per)]; su=round(u[-1]/3)*3/u[-1]; u=u*su
    cor=np.zeros(n); q=np.arange(n)%(kk+1); cor=np.sin(np.pi*q/kk)**.7
    def drum(Q,z0,z1,mat,sc=1.):
        j=(np.arange(n)+1)%n; i=np.arange(n); v=np.stack([v3(Q[i],z0),v3(Q[j],z0),v3(Q[j],z1),v3(Q[i],z1)],1).reshape(-1,3); uv=np.stack([np.c_[u[:-1],np.full(n,z0)],np.c_[u[1:],np.full(n,z0)],np.c_[u[1:],np.full(n,z1)],np.c_[u[:-1],np.full(n,z1)]],1).reshape(-1,2)*(sc,1); uv[:,0]+=sgn*300+600
        e=np.roll(Q,-1,0)-Q; e/=np.linalg.norm(e,axis=1,keepdims=True); f=np.c_[e[:,1],-e[:,0]]; vn=f+np.roll(f,1,0); vn/=np.linalg.norm(vn,axis=1,keepdims=True); flat=per>4; na=np.where(flat[:,None],f,vn); nb=np.where(flat[:,None],f,vn[j]); N=np.stack([na,nb,nb,na],1).reshape(-1,2); k=i*4; m.add(v,np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1).reshape(-1,3),mat,uv,np.c_[N,np.zeros(len(N))])
    zt=nfl*fh; g0=[(g*fh,(g+2)*fh) for g in gardens]; dock=(183.6,198.); cuts=sorted(g0+[dock]); z=3*fh
    for a,b in cuts+[(zt,zt)]:
        [drum(P,q0,q1,f'ta_halo{t%4}') for q0,q1,t in split(z,a,fh,np.random.default_rng((78,sgn+1,int(z))),4,14)]; fl=np.arange(round(z/fh),round(a/fh)+1)*fh; zone=(fl//(fh*9)).astype(int)
        o=.38+1.05*cor; ringbeam(m,P,fl-.21,fl+.21,o,'ta_band',.1)
        if lod==0:
            O=off_poly(P,o-.10); g=(q<kk); ii=np.nonzero(g)[0]; jj=(ii+1)%n; f2=fl[:-1]; 
            v=np.stack([np.concatenate([v3(O[ii],t+.2) for t in f2]),np.concatenate([v3(O[jj],t+.2) for t in f2]),np.concatenate([v3(O[jj],t+1.2) for t in f2]),np.concatenate([v3(O[ii],t+1.2) for t in f2])],1); k=np.arange(len(v))*4; m.add(v.reshape(-1,3),np.r_[np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],'ta_glass'); bars(m,v[:,3],v[:,2],.06,.05,'ta_steel',skip=('-x','+x','-z'))
        z=b
    ed=[(P[i],P[(i+1)%n]) for i in range(n) if per[i]>4]
    for a,b in ed:   # piers on the flat faces
        d,nn,L=nrm(a,b); Q=a+(b-a)*np.linspace(0,1,4)[:,None]; z=3*fh
        for c0,c1 in cuts+[(zt,zt)]: vfins(m,Q,nn,z,c0,.42,.62,'ta_band'); vfins(m,Q,nn,z,c0,.12,.05,'ta_steel_dk',off=.62); z=c1
    for a,b in g0:   # planted double height terraces
        I=off_poly(P,-4.2); drum(I,a,b,'ta_lobby'); m.cap(off_poly(P,.3),a+.1,'ta_deck'); m.cap(off_poly(P,.3),b-.25,'ta_white',True); ringbeam(m,off_poly(P,-2.2),[b-.36],[b-.30],.12,'ta_soffit',.12); C=off_poly(P,-.9)[::2]; bars(m,v3(C,a),v3(C,b),.6,.6,'ta_band')
        G=off_poly(P,.9); i=np.arange(n); j=(i+1)%n; 
        if lod==0:
            m.add(np.r_[v3(G,a+.2),v3(G,a+1.3)],np.r_[np.c_[i,j,j+n],np.c_[i,j+n,i+n]],'ta_glass'); bars(m,v3(G,a+1.3),v3(G[j],a+1.3),.08,.06,'ta_steel'); T=off_poly(P,-1.9)
            for t in range(1,n,2): tree(m,(*(T[t]+rng.uniform(-.5,.5,2)),a+.1),rng.uniform(3.2,5.4),rng,260)
    a,b=dock; I=off_poly(P,-1.0); drum(I,a,b,'ta_louvre'); ringbeam(m,P,[a-.3,b-.3],[a+.3,b+.3],.45,'ta_steel',.6); C=off_poly(P,-.3); i=np.arange(n)
    for e0,e1 in ed: Q=e0+(e1-e0)*np.linspace(0,1,4)[:,None]; bars(m,v3(Q,a),v3(Q,b),.5,.5,'ta_steel'); bars(m,np.r_[v3(Q[:-1],a),v3(Q[1:],a)],np.r_[v3(Q[1:],b),v3(Q[:-1],b)],.3,.35,'ta_steel')
    # crown: set back drum, tall screen of blades, slim light ring
    m.cap(P,zt+.2,'roof'); Q=off_poly(P,-2.4); drum(Q,zt,zt+7.2,'ta_halo1'); ringbeam(m,Q,[zt+7.1],[zt+7.7],.9,'ta_band',.1); m.cap(Q,zt+7.7,'roof'); S=[]; 
    U=np.linspace(0,1,73 if lod==0 else 37)[:-1]; cum=np.r_[0,np.cumsum(per)]/per.sum(); PP=np.r_[P,P[:1]]; X=np.c_[np.interp(U,cum,PP[:,0]),np.interp(U,cum,PP[:,1])]; c=np.array([cx,0]); dn=(X-c); dn/=np.linalg.norm(dn,axis=1,keepdims=True); hh=top-1.2*(1+np.sin(np.arctan2(dn[:,1],dn[:,0]*sgn)*1.+.6))*2.2
    e=np.array([0,.10,.22,.38,.58,.80,1.]) if lod==0 else np.array([0,.3,1.])
    for f0_,f1_ in zip(e[:-1],e[1:]): vfins(m,X-dn*.9,dn,zt+.2+(hh-zt-.2)*f0_,zt+.2+(hh-zt-.2)*f1_,.16,.75,f'ta_bu{int(round(5*(1-(f0_+f1_)/2)**1.3))}',skip=('-z','+z') if f1_<1 else ('-z',))
    
    for z in (zt+4.,zt+8.,zt+12.): ringbeam(m,off_poly(P,-1.0),[z-.12],[z+.12],.12,'ta_steel',.12)
    ringbeam(m,off_poly(P,-1.35),[zt+.45],[zt+.62],.08,'ta_crown',.08); 
    for y in (-8,8): m.light((cx+sgn*8,y,zt+9.5),(.95,.94,.96),90,.25,rng=26)
    m.box((cx,0,zt+10.7),(11,8,6),'ta_louvre',top='roof'); plant(m,cx-10,cx+10,-8,8,zt+7.7,rng,8); rods(m,[(cx+3,2,zt+13)],[(cx+3,2,top+13)],.16,'metal',6,.04); beacon(m,(cx+3,2,top+13),1.2); beacon(m,(cx-sgn*13,-9,top-1),1.)
    # base
    lobby(m,off_poly(P,-2.),3*fh-.25,rng,4.6,(),lod=lod,npl=5,seg=2.2); C=off_poly(P,.1)[::2]; bars(m,v3(C,0),v3(C,3*fh),.8,.8,'ta_band'); m.cap(off_poly(P,.3),3*fh-.25,'ta_white',True); ringbeam(m,off_poly(P,.2),[5.3],[5.62],2.6,'ta_band',.4); ringbeam(m,off_poly(P,1.6),[5.24],[5.29],.14,'ta_soffit',.14); m.light((cx,-16.6,5.),(1.,.62,.30),40,.3,rng=16)
def halo(lod=0,seed=5):
    """two rounded towers (300 m at x=-37, 268 m at x=+37) carrying an elliptical ring skydeck at 190 m"""
    m=Mesh(); rng=np.random.default_rng(seed); _rt(m,-HX,78,300.,lod,rng,(24,64),-1); _rt(m,HX,69,268.,lod,rng,(38,),1)
    N=144 if lod==0 else 64; th=np.arange(N)/N*2*np.pi; j=(np.arange(N)+1)%N; i=np.arange(N); Eo=np.c_[HA*np.cos(th),HB*np.sin(th)]; Ei=np.c_[HI*np.cos(th),HJ*np.sin(th)]; E=lambda s:Ei+(Eo-Ei)*s
    def band(sa,za,sb,zb,mat,smooth=True,ue=1.):
        """surface of revolution-like strip from (sa,za) to (sb,zb); outside to the right when going up at s=1"""
        G=np.stack([v3(E(sa),za),v3(E(sb),zb)]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[Eo,Eo[:1]],axis=0),axis=1))][:N]; m.grid(G,mat,np.r_[np.c_[L,np.full(N,za)],np.c_[L,np.full(N,zb)]],smooth,True)
    zd=190.4
    # deck slab, roof slab, soffit trough
    band(1.,zd-.1,1.,zd+.5,'ta_white'); band(1.,zd+.5,0.,zd+.5,'ta_wood',False); band(0.,zd+.5,0.,zd-.1,'ta_white'); band(1.015,194.35,1.015,194.95,'ta_white'); band(1.015,194.95,-.015,194.95,'ta_deck',False); band(-.015,194.95,-.015,194.35,'ta_white'); band(-.015,194.35,1.015,194.35,'ta_white',False)
    band(.86,zd-.1,1.,zd-.1,'ta_lining',False); band(0.,zd-.1,.14,zd-.1,'ta_lining',False); band(.64,186.9,.86,zd-.1,'ta_lining'); band(.36,186.9,.64,186.9,'ta_lining',False); band(.14,zd-.1,.36,186.9,'ta_lining')
    # cyan edge: slim line tucked under the slab nose
    band(.985,zd-.20,1.004,zd-.10,'ta_cyan',False); band(1.004,zd-.10,1.004,zd-.02,'ta_cyan',False); band(-.004,zd-.04,-.004,zd-.10,'ta_cyan',False)
    # trusses
    ex=np.arange(0,N,2 if lod==0 else 1); eo,ei=E(.985),E(.015); bo,bi=E(.70),E(.30); zl,zu=186.4,zd-.25; r=lambda P,z:v3(P,z)
    for T,Bt in ((eo,bo),(ei,bi)):
        a=r(T,zu);b=r(Bt,zl); rods(m,a,a[j],.17,'ta_white',6); rods(m,b,b[j],.20,'ta_white',6); k=ex; k1=(ex+(1 if lod==0 else 0))%N; k2=(ex+(2 if lod==0 else 1))%N; rods(m,b[k1 if lod==0 else k],a[k],.11,'ta_white',6); rods(m,b[k1 if lod==0 else k],a[k2],.11,'ta_white',6)
    a,b=r(bo,zl),r(bi,zl); rods(m,a[ex],b[ex],.12,'ta_white',6); rods(m,a[ex],b[(ex+2)%N],.08,'ta_white',5)
    # glazed deck
    for s,sg in ((.93,1),(.07,-1)):
        Q=E(s); A,B=v3(Q,zd+.5),v3(Q,194.35); m.add(np.r_[A,B],np.r_[np.c_[i,j,j+N],np.c_[i,j+N,i+N]] if sg>0 else np.r_[np.c_[j,i,i+N],np.c_[j,i+N,j+N]],'ta_glass',np.r_[np.c_[i*1.7,A[:,2]],np.c_[i*1.7,B[:,2]]]); bars(m,A,B,.06,.14,'ta_steel_dk'); 
        if lod==0: rods(m,v3(E(.86 if sg>0 else .14)[::4],zd+.5),v3(E(.86 if sg>0 else .14)[::4],194.35),.16,'ta_white',8)
    for s in (.80,.62,.24): band(s-.012,194.30,s+.012,194.30,'ta_soffit',False)
    band(.56,zd+.5,.56,193.9,'ta_wood'); band(.44,193.9,.44,zd+.5,'ta_wood'); band(.56,193.9,.44,193.9,'ta_wood',False)
    if lod==0:   # interior: battens, lit niches, doors, counters, seating
        for q in range(0,360,3):
            t=np.radians(q)
            if abs(np.cos(t))>.80: continue
            T_=np.array([-(HI+HA)/2*np.sin(t),(HJ+HB)/2*np.cos(t)]); az=np.arctan2(T_[1],T_[0]); P_=lambda s:((HI+(HA-HI)*s)*np.cos(t),(HJ+(HB-HJ)*s)*np.sin(t))
            for s,sg in ((.565,1),(.435,-1)):
                m.box((*P_(s),zd+2.2),(.10,.14,3.4),'ta_brz_dk',rot=az)
            w=q//3
            if w%5==2: m.box((*P_(.572),zd+2.0),(1.7,.10,1.5),'ta_glow_lo',rot=az); m.box((*P_(.575),zd+1.15),(2.0,.35,.10),'ta_brz_dk',rot=az)
            if w%5==0: m.box((*P_(.575),zd+1.7),(1.5,.12,2.3),'black',rot=az)
            if w%4==1: 
                m.box((*P_(.80),zd+.9),(1.5,.8,.06),'ta_wood',rot=az); m.box((*P_(.80),zd+.7),(.12,.12,.4),'ta_steel_dk',rot=az)
                for e in (-1.05,1.05): c=P_(.80); c=(c[0]+np.cos(az)*e,c[1]+np.sin(az)*e); m.box((*c,zd+.72),(.5,.55,.42),'ta_cloth2',rot=az); m.box((c[0]+np.cos(az)*np.sign(e)*.24,c[1]+np.sin(az)*np.sign(e)*.24,zd+1.05),(.08,.55,.5),'ta_cloth2',rot=az)
            if w%9==4: rods(m,[(*P_(.72),194.3)],[(*P_(.72),193.2)],.015,'ta_cable',4); m.lathe([(.28,0),(.22,.16),(.04,.24)],'ta_soffit',12,(*P_(.72),193.0))
    for t in (52,70,90,108,128,232,250,270,288,308): p=np.array([42*np.cos(np.radians(t)),23.2*np.sin(np.radians(t))]); m.light((p[0]*1.07,p[1]*1.12,194.1),(1.,.62,.30),16,.12,rng=14)
    # terrace: rails, planters, trees, people, path lights
    for s in (.985,.015):
        Q=E(s); A,B=v3(Q,194.95),v3(Q,196.1); m.add(np.r_[A,B],np.r_[np.c_[i,j,j+N],np.c_[i,j+N,i+N]],'ta_glass'); bars(m,B,B[j],.09,.06,'ta_steel'); 
        if lod==0: bars(m,A,B,.05,.07,'ta_steel')
    ph=[t for t in range(0,360,9) if abs(np.cos(np.radians(t)))<.86]
    for w,t in enumerate(ph):
        a0=np.radians(t+np.linspace(0,6,5)); s=.5; F2=lambda s:np.c_[(HI+(HA-HI)*s)*np.cos(a0),(HJ+(HB-HJ)*s)*np.sin(a0)]; hi,lo=F2(.64),F2(.36); poly=np.r_[hi,lo[::-1]]; m.prism(poly,194.95,195.5,'ta_white','soil'); c=poly.mean(0)
        if lod==0:
            tree(m,(*c,195.5),rng.uniform(3.6,6.2),rng,1250,sz=.68); k=220; a1=rng.uniform(0,1,k); s1=rng.uniform(.38,.62,k); th1=np.radians(t+a1*6); pc=np.c_[(HI+(HA-HI)*s1)*np.cos(th1),(HJ+(HB-HJ)*s1)*np.sin(th1),195.5+rng.uniform(.05,.6,k)]; d=rng.normal(size=(k,3))*.16; e=rng.normal(size=(k,3))*.12; q=np.arange(k)*4; m.add(np.stack([pc-d,pc-e,pc+d,pc+e],1).reshape(-1,3),np.r_[np.c_[q,q+1,q+2],np.c_[q,q+2,q+3]],'ta_leaf',np.repeat(rng.random((k,2)),4,0))
        else: m.lathe([(.3,0),(1.5,1.6),(1.9,3.),(1.2,4.4),(.1,5.)],'ta_leaf',7,(*c,195.5))
        m.box((*c,195.42),(.3,.3,.2),'ta_soffit')
        if w%4==1: m.light((*F2(.80)[2],196.),(1.,.62,.30),7,.08,rng=9)
    if lod==0:
        for _ in range(46):
            t=np.radians(rng.choice([90,270])+rng.uniform(-48,48)); s=rng.choice([.80,.88,.74,.2]); z=194.95 if rng.random()<.5 else zd+.5; person(m,((HI+(HA-HI)*s)*np.cos(t),(HJ+(HB-HJ)*s)*np.sin(t),z),rng.uniform(0,6.28),rng)
    # raking struts from the towers
    for sx in (-1,1):
        for sy in (-1,1):
            for x0,t in ((25.5,54.),(25.5,76.),(33.,40.)):
                T=np.array([sx*(HI+.68*(HA-HI))*np.cos(np.radians(t)),sy*(HJ+.68*(HB-HJ))*np.sin(np.radians(t)),186.4]); S=np.array([sx*x0,sy*12.8,164. if x0<30 else 168.]); P=S+(T-S)*np.linspace(0,1,7)[:,None]; m.tube(P,.34+.26*np.sin(np.linspace(0,np.pi,7)),'ta_white',12 if lod==0 else 6)
            m.box((sx*27.,sy*13.3,166.),(6.,1.4,5.),'ta_steel')
    return m
# ==== 4. MAST =================================================================
def _tri(r,ph=np.pi/2): a=ph+np.arange(3)*2*np.pi/3; return np.c_[r*np.cos(a),r*np.sin(a)]
def _dish(m,p,az,r,lod=0):
    c=Mesh(); k=20 if lod==0 else 10; q=np.linspace(0,1,5)
    c.lathe(np.c_[r*q[::-1]+.001,-.32*r*q[::-1]**2],'ta_drum',k); c.lathe([(r,-.32*r),(r*1.03,-.30*r),(r*1.03,.08*r)],'ta_drum',k);
    if r>1.3: c.lathe([(r*1.03,.08*r),(r*1.03,.55*r),(r*.98,.60*r),(.01,.66*r)],'ta_white',k)   # deep shroud with radome
    c.cap(ngon(k,r*1.02),.08*r,'ta_drum'); c.lathe([(.16*r,-.62*r),(.16*r,-.28*r)],'ta_steel_dk',8); c.cap(ngon(8,.16*r),-.62*r,'ta_steel_dk',True); c.box((0,0,-.55*r-.12),(.16,.5,.3),'ta_steel'); rods(c,[(0,-1.5,-.55*r-.32)],[(0,1.2,-.55*r-.32)],.06,'ta_steel',6); return m.merge(c,xform(p,az+np.pi/2,1.,rx=np.pi/2))
def mast(lod=0,seed=9):
    """455 m broadcast mast: three concrete legs merging at 150 m, steel lattice above"""
    m=Mesh(); rng=np.random.default_rng(seed); n=44 if lod==0 else 14; zz=np.linspace(0,1,n)**.9*150
    f=1-zz/150; R=3.6+30.4*(.30*f+.70*f**2.3); W=2.1+1.5*f; D=2.8+2.4*f**1.3
    for a in np.pi/2+np.arange(3)*2*np.pi/3:
        rd=np.array([np.cos(a),np.sin(a)]); tg=np.array([-rd[1],rd[0]]); S=rrect(2.,2.,.55,3 if lod==0 else 1); K=len(S); rings=np.stack([np.c_[rd*r+S[:,:1]*d/2*rd+S[:,1:]*w/2*tg,np.full(K,z)] for r,w,d,z in zip(R,W,D,zz)]); per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rings[0],axis=0),axis=1))]
        zm=(zz[:-1]+zz[1:])/2; side_=S.sum(1)*0+(S[:,0]+np.roll(S[:,0],-1))/2; el=10.2*np.exp(-np.maximum(zm-10,0)/62.)[:,None]-1.5+2.2*side_[None]-(6*np.clip(1-zm/10,0,1))[:,None]; nm=[f'ta_cu{int(round(q))}' if q>=-.4 else 'ta_conc' for q in np.clip(el,-9,11).ravel()]; m.grid(rings,nm*2,np.stack([np.c_[per,np.full(K,z)] for z in zz]).reshape(-1,2),True,True)
        if lod==0:   # formwork joints
            for q in range(2,n-1,2): ringbeam(m,rings[q][:,:2],[zz[q]-.05],[zz[q]+.05],.035,'concrete_dark',.0)
        m.box((*(rd*35),.7),(9,8,1.4),'concrete',rot=a); O=rings[:,:,:].mean(1); In=np.c_[O[:,:2]-rd*(D/2+.05)[:,None],O[:,2]]; bars(m,In[1:-1],In[2:],.5,.10,'ta_steel_dk',(*rd,0))
        m.light((*(rd*44),1.2),(.84,.92,1.05),120,.3,d=(-rd[0]*.5,-rd[1]*.5,1),cone=30,rng=50); m.box((*(rd*44),.6),(1.6,1.6,1.),'ta_steel_dk',rot=a); m.box((*(rd*43.8),1.13),(1.1,1.1,.06),'ta_crown',rot=a)
    for z in (48.,98.):   # triangular tie frames
        r=np.interp(z,zz,R); T=_tri(r); Q=np.r_[T,T[:1]]; bars(m,v3(Q[:-1],z),v3(Q[1:],z),1.5,2.2,'ta_conc'); c=(Q[:-1]+Q[1:])/2; bars(m,v3(c,z),v3(np.roll(c,-1,0),z),.7,1.2,'ta_conc'); 
        bars(m,v3(Q[:-1]*1.03,z+1.9),v3(Q[1:]*1.03,z+1.9),.06,.06,'ta_steel')
    # lift shaft in the middle
    m.lathe([(2.1,0),(2.1,150)],'ta_conc',20); ang=np.arange(3)*2*np.pi/3+np.pi/6; bars(m,[(2.14*np.cos(a),2.14*np.sin(a),6) for a in ang],[(2.14*np.cos(a),2.14*np.sin(a),146) for a in ang],.5,.08,'ta_panel',[(np.cos(a),np.sin(a),0) for a in ang])
    if lod==0: z=np.arange(6,146,3.5); 
    if lod==0: [ringbeam(m,ngon(20,2.1),[q-.06],[q+.06],.05,'concrete_dark') for q in z]
    m.lathe([(3.4,140),(5.6,147),(6.4,150),(6.4,152.4),(5.9,152.6)],'ta_conc',36); m.cap(ngon(36,5.9),152.6,'concrete')
    # lattice
    def rad(z): return np.interp(z,[152,200,262,340,410,428],[5.4,4.7,3.7,2.5,1.25,.8])
    lv=[152.6]
    while lv[-1]<426: lv.append(lv[-1]+max(2.6,1.42*rad(lv[-1])))
    lv=np.array(lv); lv[-1]=428; T=np.stack([v3(_tri(rad(z)),z) for z in lv]); up=np.array([v3(_tri(1.),0)]*1)[0]
    col=lambda z:np.where((np.asarray(z)//22).astype(int)%2==0,0,1)
    for a in range(3):
        b=(a+1)%3; h=np.interp(lv[:-1],[152,428],[.34,.12])
        zl_=lv[:-1]; ee=np.maximum(np.maximum(.17*np.exp(-(zl_-152)/11),np.where(zl_>176,.15*np.exp(-(zl_-177)/24),0)),np.where(zl_>272,.13*np.exp(-(zl_-273)/26),0)); q_=np.clip(np.round(np.log(np.maximum(ee,1e-4)/.014)/np.log(1.6)),-1,5).astype(int)
        for c,qq in [(c,x) for c in (0,1) for x in range(-1,6)]:
            mt=('ta_red','ta_drum')[c] if qq<0 else ('ta_ru','ta_wu')[c]+str(qq); g=(col(lv[:-1])==c)&(q_==qq); A,B=T[:-1][g],T[1:][g]
            if not g.any(): continue
            rods(m,A[:,a],B[:,a],h[g],mt,8 if lod==0 else 5); M=(B[:,a]+B[:,b])/2; rods(m,np.r_[A[:,a],A[:,b]],np.r_[M,M],np.r_[h[g],h[g]]*.48,mt,6 if lod==0 else 4); rods(m,B[:,a],B[:,b],h[g]*.5,mt,6 if lod==0 else 4)
            if lod==0: rods(m,(A[:,a]+M)/2,(A[:,a]+B[:,a])/2,h[g]*.28,mt,4); rods(m,(A[:,b]+M)/2,(A[:,b]+B[:,b])/2,h[g]*.28,mt,4); obb(m,B[:,a],(.42,0,0),(0,.42,0),(0,0,.10),mt)
        if lod==0: M=(T[1:,a]+T[1:,b])/2; rods(m,M,np.roll(np.stack([(T[1:,i]+T[1:,(i+1)%3])/2 for i in range(3)]),-1,0)[a],.05,'ta_drum',4)
    # ladder, feeder cables
    rods(m,[(.5*np.cos(t),.5*np.sin(t),152) for t in np.arange(7)*.9],[(.32*np.cos(t),.32*np.sin(t),424) for t in np.arange(7)*.9],.075,'ta_cable',5)
    if lod==0: z=np.arange(153,424,.6); rods(m,np.c_[np.full(len(z),-.95+.0*z),np.full(len(z),-.25),z],np.c_[np.full(len(z),-.95),np.full(len(z),.25),z],.02,'ta_drum',4); bars(m,[(-.95,-.25,152),(-.95,.25,152)],[(-.95,-.25,424),(-.95,.25,424)],.05,.05,'ta_drum')
    # needle with panel antennas
    m.lathe([(.80,428),(.62,430),(.55,441),(.34,441.3),(.28,449),(.09,449.4),(.05,455)],'ta_drum',14); z=np.arange(382,425,3.4)
    for a in range(3):
        t=np.pi/2+np.pi/3+a*2*np.pi/3; d=np.array([np.cos(t),np.sin(t)]); r=rad(z)*.5+.55; obb(m,np.c_[r*d[0],r*d[1],z],(-.30*d[1],.30*d[0],0),(.10*d[0],.10*d[1],0),(0,0,1.35),'ta_white'); z2=np.arange(431,440.5,2.2); obb(m,np.c_[np.full(len(z2),.75*d[0]),np.full(len(z2),.75*d[1]),z2],(-.2*d[1],.2*d[0],0),(.08*d[0],.08*d[1],0),(0,0,.9),'ta_white')
    # platforms with dishes and drums
    for zp,rp,nd in ((172.,9.2,9),(268.,7.0,7)):
        k=36 if lod==0 else 18; ri=rad(zp)*.55; O=ngon(k,rp); a=np.arange(k); b=(a+1)%k; m.prism(O,zp-.35,zp+.15,'ta_steel','ta_deck',bottom=True); m.prism(ngon(k,rp-.8),zp+5.2,zp+5.5,'ta_steel','ta_deck',bottom=True)
        for z0,rr in ((zp+.15,rp-.1),(zp+5.5,rp-.9)):
            Q=ngon(k,rr); 
            for h in (.55,1.1): bars(m,v3(Q,z0+h),v3(Q[b],z0+h),.05,.05,'ta_steel')
            bars(m,v3(Q,z0),v3(Q,z0+1.1),.05,.05,'ta_steel')
        t=np.arange(12)*np.pi/6; ro=np.c_[np.cos(t),np.sin(t)]; rods(m,v3(ro*(rp-.6),zp-.3),v3(ro*ri*1.4,zp-4.6),.13,'ta_steel',6); rods(m,v3(ro*(rp-1.),zp),v3(ro*(rp-1.),zp+5.3),.10,'ta_steel',6); m.lathe([(rp*.42,zp+.15),(rp*.42,zp+5.2)],'ta_louvre',18); m.lathe([(rp*.42+.05,zp+4.3),(rp*.42+.05,zp+4.6)],'ta_crown',18)
        for q in range(nd):
            t=q/nd*2*np.pi+rng.uniform(-.15,.15); r=rng.choice([.9,1.2,1.5,.6]); up_=rng.random()<.45; z=zp+(7.2 if up_ else 2.3)+rng.uniform(-.3,.4); q0=(rp-(1. if up_ else .1)); _dish(m,(q0*np.cos(t),q0*np.sin(t),z),t+rng.uniform(-.3,.3),r,lod)
        for q in range(8): t=rng.uniform(0,6.28); rods(m,[((rp-.9)*np.cos(t),(rp-.9)*np.sin(t),zp+5.5)],[((rp-.9)*np.cos(t),(rp-.9)*np.sin(t),zp+rng.uniform(8,12.5))],.05,'ta_drum',5)
        
        for q in range(5):   # equipment cabinets against the core
            t=q*1.22+.5; w_,h_=rng.uniform(.8,1.3),rng.uniform(1.5,2.3); c_=((rp*.42+.42)*np.cos(t),(rp*.42+.42)*np.sin(t)); m.box((*c_,zp+.25+h_/2),(w_,.7,h_),('ta_white','ta_drum','ta_louvre')[q%3],rot=t+np.pi/2); d=np.array([np.cos(t),np.sin(t)]); obb(m,[(*(np.array(c_)+d*.36),zp+.25+h_*k_) for k_ in (.25,.33,.41,.49)],(-d[1]*w_*.36,d[0]*w_*.36,0),(d[0]*.02,d[1]*.02,0),(0,0,.025),'ta_steel_dk'); rods(m,[(*c_,zp+.2+h_)],[(*c_,zp+5.2)],.045,'ta_cable',5)
        t=np.arange(24)*np.pi/12; bars(m,v3(np.c_[np.cos(t),np.sin(t)]*(rp*.42+.03),zp+.2),v3(np.c_[np.cos(t),np.sin(t)]*(rp*.42+.03),zp+5.1),.08,.10,'ta_steel_dk'); t=np.arange(12)*np.pi/6+.26; bars(m,v3(np.c_[np.cos(t),np.sin(t)]*rp*.45,zp+5.05),v3(np.c_[np.cos(t),np.sin(t)]*(rp-.9),zp+5.05),.12,.25,'ta_steel')
        
        m.light((0,0,zp+6.3),(.84,.92,1.05),70,.3,d=(0,0,1),cone=40,rng=40)
    for z,r,s in ((270.,7.,1.5),(345.,2.6,1.4),(410.,1.35,1.3)):
        for t in _tri(r,np.pi/2): beacon(m,(*t,z+(.9 if z==270 else .3)),s)
    beacon(m,(0,0,455),.9)
    # base pavilion
    m.prism(ngon(48,13.),0,6.5,'ta_lobby','roof'); m.prism(ngon(48,14.2),6.5,7.2,'ta_white','roof',bottom=True); plant(m,-8,8,-8,8,7.2,rng,5)
    return m
def loom_lo(): return loom(1)
def fold_lo(): return fold(1)
def halo_lo(): return halo(1)
def mast_lo(): return mast(1)
def lineup(lod=0): return [loom(lod),fold(lod),halo(lod),mast(lod)]
