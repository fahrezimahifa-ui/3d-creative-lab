"""River kit: road bridges, embankments, ferry pontoon, boats. Boats: bow +x, origin at waterline centre. Bridges run along x, deck z=26.
Quays run along x, the water face of the wall is at y=0, promenade behind it at z=4.2 up to y=+14, water (z=0) on the -y side."""
from mesh import *; import mats as MT
from mesh import vnormals
M=MT.mat
# ---- materials -----------------------------------------------------------------
M('rv_white',col=(.56,.56,.54),rough=.32,vary=.16); M('rv_white2',col=(.42,.42,.41),rough=.4,vary=.22); M('rv_navy',col=(.018,.028,.055),rough=.22,vary=.15); M('rv_hullblk',col=(.022,.022,.024),rough=.45,vary=.5); M('rv_hullred',col=(.16,.028,.02),rough=.5,vary=.5); M('rv_hullgrn',col=(.022,.06,.045),rough=.5,vary=.4)
M('rv_anti',col=(.09,.018,.014),rough=.7,vary=.5); M('rv_boot',col=(.02,.02,.021),rough=.5,vary=.4); M('rv_teak',col=(.20,.115,.06),rough=.6,vary=.35); M('rv_wood',col=(.13,.06,.028),rough=.35,vary=.3); M('rv_deckpaint',col=(.10,.115,.115),rough=.75,vary=.5); M('rv_deckred',col=(.13,.05,.035),rough=.8,vary=.5)
M('rv_rubber',col=(.014,.014,.015),rough=.85,vary=.3); M('rv_rope',col=(.28,.23,.15),rough=.95); M('rv_steel',col=(.5,.51,.52),rough=.25,metal=.95); M('rv_galv',col=(.33,.34,.35),rough=.45,metal=.7,vary=.3); M('rv_orange',col=(.62,.13,.02),rough=.5); M('rv_yellow',col=(.55,.33,.03),rough=.55,vary=.4)
M('rv_carpet',col=(.16,.05,.035),rough=.9,emit=.05,ecol=(1,.42,.2),wet=False); M('rv_inner',col=(.42,.28,.17),rough=.6,emit=.16,ecol=(1,.58,.28),wet=False); M('rv_inner2',col=(.30,.17,.09),rough=.5,emit=.09,ecol=(1,.5,.22),wet=False); M('rv_cloth_t',col=(.62,.56,.48),rough=.9,emit=.22,ecol=(1,.66,.38),wet=False)
M('rv_ceil',col=(.55,.48,.40),rough=.8,emit=.42,ecol=(1,.60,.30),wet=False); M('rv_ceil_out',col=(.5,.46,.40),rough=.6,emit=.10,ecol=(1,.56,.26),wet=False)
M('rv_strip',type='emit',ecol=(1,.62,.32),emit=5.,wet=False); M('rv_down',type='emit',ecol=(1,.66,.36),emit=11.,wet=False); M('rv_bulb',type='emit',ecol=(1,.55,.22),emit=26.,nee=True,wet=False); M('rv_bulb_w',type='emit',ecol=(1,.80,.58),emit=26.,nee=True,wet=False)
M('rv_nav_r',type='emit',ecol=(1.2,.03,.02),emit=34.,wet=False); M('rv_nav_g',type='emit',ecol=(.03,1.,.32),emit=26.,wet=False); M('rv_nav_w',type='emit',ecol=(1,.92,.8),emit=34.,wet=False); M('rv_acc_b',type='emit',ecol=(.10,.26,1.2),emit=.95,wet=False); M('rv_acc_m',type='emit',ecol=(1.05,.09,.66),emit=.8,wet=False); M('rv_instr',type='emit',ecol=(.2,.75,.8),emit=.7,wet=False)
M('rv_glass',type='glass',col=(.80,.84,.82),f0=.07,vary=.01); M('rv_glassd',type='glass',col=(.38,.43,.45),f0=.09,vary=.012)
for i,c in enumerate([(.022,.024,.03),(.05,.03,.026),(.03,.035,.03),(.07,.066,.06),(.035,.02,.045),(.12,.11,.10)]): M(f'rv_cl{i}',col=c,rough=.9,wet=False)
M('rv_skin',col=(.24,.13,.085),rough=.6,wet=False)
M('rv_pyl',type='stone',col=(.40,.39,.375),rough=.8,p=(3.2,4.0)); M('rv_conc',type='stone',col=(.29,.28,.27),rough=.85,p=(3.6,2.4)); M('rv_concw',type='stone',col=(.07,.068,.055),rough=.6,p=(3.6,2.4)); M('rv_girder',col=(.24,.24,.235),rough=.8,vary=.4)
M('rv_truss',col=(.085,.10,.115),rough=.5,metal=.1,vary=.35); M('rv_fascia',col=(.20,.215,.225),rough=.42,metal=.2,vary=.25); M('rv_cable',col=(.40,.41,.42),rough=.45,vary=.1); M('rv_road',type='asphalt',col=(.048,.048,.05),rough=.88,p=(0,0,0,0,.56,.42)); M('rv_barrier',col=(.30,.31,.31),rough=.5,metal=.6,vary=.3)
M('rv_iron',col=(.045,.062,.058),rough=.55,metal=.1,vary=.45); M('rv_iron2',col=(.075,.055,.042),rough=.6,metal=.1,vary=.6); M('rv_rivet',col=(.06,.08,.075),rough=.5,metal=.2,vary=.4)
M('rv_ashlar',type='stone',col=(.36,.31,.245),rough=.82,p=(1.9,.8)); M('rv_ashlar_d',type='stone',col=(.10,.092,.075),rough=.7,p=(1.9,.8)); M('rv_lime',col=(.42,.36,.28),rough=.75,vary=.45)
M('rv_qwall',type='stone',col=(.23,.205,.17),rough=.85,p=(1.5,.55)); M('rv_qwet',type='stone',col=(.045,.047,.034),rough=.35,p=(1.5,.55)); M('rv_cope',type='stone',col=(.36,.335,.295),rough=.7,p=(1.5,3.)); M('rv_gran',type='stone',col=(.20,.195,.19),rough=.6,p=(1.2,.9)); M('rv_band',type='stone',col=(.09,.088,.085),rough=.65,p=(.9,.6))
M('rv_cast',col=(.028,.031,.032),rough=.42,metal=.45,vary=.3); M('rv_grass',col=(.030,.040,.014),rough=.95,vary=.9); M('rv_rock',type='stone',col=(.135,.128,.115),rough=.92,p=(0,0)); M('rv_rockw',type='stone',col=(.05,.05,.038),rough=.5,p=(0,0)); M('rv_path',type='asphalt',col=(.16,.145,.12),rough=.9,p=(0,0,0,0,.60,.42)); M('rv_tuft',type='leaf',col=(.055,.085,.022),rough=.8); M('rv_leaf',type='leaf',col=(.030,.062,.018),rough=.5); M('rv_leaf2',type='leaf',col=(.075,.05,.02),rough=.5); M('rv_flower',type='leaf',col=(.33,.09,.15),rough=.6)
M('rv_sand',col=(.30,.22,.125),rough=.95,vary=.35); M('rv_gravel',col=(.13,.125,.12),rough=.95,vary=.6); M('rv_hatch',col=(.13,.16,.17),rough=.55,metal=.3,vary=.4)
for i,c in enumerate([(.20,.045,.025),(.03,.075,.14),(.12,.125,.13),(.05,.10,.07),(.30,.15,.03),(.10,.035,.03),(.33,.33,.32)]): M(f'rv_cont{i}',col=c,rough=.6,metal=.1,vary=.55)
HUE=[(.10,.42,1.05),(.17,.32,1.15),(.30,.22,1.2),(.52,.16,1.1),(.80,.11,.85),(1.05,.08,.55)]; CLV=[.42,.20,.10,.05,.025]
for i,c in enumerate(HUE):
    M(f'rv_anchor{i}',type='emit',ecol=c,emit=3.2,wet=False)
    for j,e in enumerate(CLV): M(f'rv_cbl{i}{j}',col=(.40,.41,.42),rough=.45,emit=e,ecol=c)
# ---- vector helpers -------------------------------------------------------------
def _n(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def _fr(A,B):
    A=np.asarray(A,float).reshape(-1,3); B=np.asarray(B,float).reshape(-1,3); T=_n(B-A); up=np.tile([0,0,1.],(len(A),1)); up[np.abs(T[:,2])>.97]=(1,0,0); s=_n(np.cross(T,up)); return A,B,T,s,np.cross(s,T)
def bars(m,A,B,w,h,mat,caps=False):
    """N rectangular bars A->B, w = horizontal width, h = other width"""
    A,B,T,s,u=_fr(A,B); N=len(A)
    if N==0: return m
    w=np.broadcast_to(np.asarray(w,float),(N,))[:,None]/2; h=np.broadcast_to(np.asarray(h,float),(N,))[:,None]/2; c=[(-1,-1),(1,-1),(1,1),(-1,1)]
    V=np.concatenate([np.stack([E+a*w*s+b*h*u for a,b in c],1) for E in (A,B)],1).reshape(-1,3); q=[]
    for i in range(4): j=(i+1)%4; q+=[(i,4+i,4+j),(i,4+j,j)]
    if caps: q+=[(0,1,2),(0,2,3),(4,6,5),(4,7,6)]
    return m.add(V,(np.arange(N)[:,None,None]*8+np.array(q)[None]).reshape(-1,3),mat)
def rods(m,A,B,r,mat,k=6,r2=None):
    A,B,T,s,u=_fr(A,B); N=len(A)
    if N==0: return m
    r=np.broadcast_to(np.asarray(r,float),(N,)); r2=r if r2 is None else np.broadcast_to(np.asarray(r2,float),(N,)); a=np.arange(k)/k*2*np.pi; n=np.cos(a)[None,:,None]*s[:,None]+np.sin(a)[None,:,None]*u[:,None]
    V=np.concatenate([A[:,None]+n*r[:,None,None],B[:,None]+n*r2[:,None,None]],1).reshape(-1,3); NN=np.concatenate([n,n],1).reshape(-1,3); i=np.arange(k); j=(i+1)%k; q=np.r_[np.c_[i,k+i,k+j],np.c_[i,k+j,j]]
    return m.add(V,(np.arange(N)[:,None,None]*2*k+q[None]).reshape(-1,3),mat,None,NN)
def boxes(m,C,S,mat,rz=0.):
    C=np.asarray(C,float).reshape(-1,3); N=len(C)
    if N==0: return m
    S=np.broadcast_to(np.asarray(S,float),(N,3))/2; rz=np.broadcast_to(np.asarray(rz,float),(N,)); k=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float); P=k[None]*S[:,None]; c,s=np.cos(rz)[:,None],np.sin(rz)[:,None]
    V=np.stack([P[...,0]*c-P[...,1]*s,P[...,0]*s+P[...,1]*c,P[...,2]],-1)+C[:,None]; q=np.array([(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)])
    return m.add(V.reshape(-1,3),(np.arange(N)[:,None,None]*8+q[None]).reshape(-1,3),mat)
_ph=(1+5**.5)/2; _IV=_n(np.array([(-1,_ph,0),(1,_ph,0),(-1,-_ph,0),(1,-_ph,0),(0,-1,_ph),(0,1,_ph),(0,-1,-_ph),(0,1,-_ph),(_ph,0,-1),(_ph,0,1),(-_ph,0,-1),(-_ph,0,1)],float)); _IT=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
def beads(m,P,r,mat):
    P=np.asarray(P,float).reshape(-1,3); N=len(P)
    if N==0: return m
    r=np.broadcast_to(np.asarray(r,float),(N,)); return m.add((P[:,None]+_IV[None]*r[:,None,None]).reshape(-1,3),(np.arange(N)[:,None,None]*12+_IT[None]).reshape(-1,3),mat,None,np.tile(_IV,(N,1)))
def put(m,src,X):
    """merge copies of src at rows (x,y,z,rz[,scale])"""
    v,n,uv,t,mm=src.arrays(); mp=np.array([m.mid(x) for x in src.mats],np.int32); X=np.asarray(X,float).reshape(-1,len(X[0])) if len(X) else []
    for x in X:
        c,s=np.cos(x[3]),np.sin(x[3]); R=np.array([[c,-s,0],[s,c,0],[0,0,1.]]); k=x[4] if len(x)>4 else 1.
        m.V.append((v@R.T*k+x[:3]).astype(F)); m.N.append((n@R.T).astype(F)); m.UV.append(uv); m.T.append(t.astype(np.int64)+m.nv); m.M.append(mp[mm]); m.nv+=len(v)
        for L in src.lights: m.lights.append(dict(L,p=(R@L['p']*k+x[:3]).astype(F),d=(R@L['d']).astype(F)))
    return m
def resamp(P,step=None,n=None,closed=False):
    P=np.asarray(P,float); P=np.r_[P,P[:1]] if closed else P; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=n or max(2,int(round(d[-1]/step))+(0 if closed else 1)); q=np.linspace(0,d[-1],n+1)[:-1] if closed else np.linspace(0,d[-1],n); return np.stack([np.interp(q,d,P[:,k]) for k in range(P.shape[1])],1)
def seg(P,closed=False): P=np.asarray(P,float); return (P,np.roll(P,-1,0)) if closed else (P[:-1],P[1:])
def z3(P,z): P=np.asarray(P,float); return np.c_[P[:,:2],np.broadcast_to(np.asarray(z,float),(len(P),))]
def rail(m,P,h=1.05,step=1.5,mat='rv_steel',mids=(.38,.72),r=.018,top=.028,closed=False,topmat=None):
    """railing on the 3D polyline P"""
    P=np.asarray(P,float); Q=resamp(P,step,closed=closed); up=np.array([0,0,h]); rods(m,Q,Q+up,r*1.3,mat,4); a,b=seg(P,closed); rods(m,a+up,b+up,top,topmat or mat,5)
    for f in mids: rods(m,a+up*f,b+up*f,r,mat,4)
    return m
def offs(P,d):
    """offset CCW polygon outwards"""
    P=np.asarray(P,float); e=_n(np.roll(P,-1,0)-P); n=np.c_[e[:,1],-e[:,0]]; n0=np.roll(n,1,0); b=_n(n+n0); k=np.clip((b*n).sum(1,keepdims=True),.5,1); return P+b*d/k
def inside(poly,Q):
    P=np.asarray(poly,float); Q=np.asarray(Q,float); x,y=Q[:,0:1],Q[:,1:2]; A,B=P,np.roll(P,-1,0); c=((A[:,1]>y)!=(B[:,1]>y))&(x<(B[:,0]-A[:,0])*(y-A[:,1])/np.where(np.abs(B[:,1]-A[:,1])<1e-12,1e-12,B[:,1]-A[:,1])+A[:,0]); return c.sum(1)%2==1
def bands(m,rings,mats,closed=True):
    """stack of 3D rings -> flat quads, one material per band"""
    for a,b,mt in zip(rings[:-1],rings[1:],mats):
        if mt: m.loft([a,b],mt,closed)
    return m
def sweepx(m,poly,xs,mat,zf=lambda x:0*x,capends=True):
    """extrude CCW-in-(y,z) section along x"""
    P=np.asarray(poly,float); xs=np.asarray(xs,float); K=len(P); d=np.linalg.norm(np.roll(P,-1,0)-P,axis=1); u=np.r_[0,np.cumsum(d)]
    for i in range(K):
        j=(i+1)%K; a,b=P[i],P[j]; Z=zf(xs); V=np.stack([np.c_[xs,np.full(len(xs),a[0]),Z+a[1]],np.c_[xs,np.full(len(xs),b[0]),Z+b[1]]]); U=np.stack([np.c_[xs,np.full(len(xs),a[1] if abs(b[1]-a[1])>.01 else a[0])],np.c_[xs,np.full(len(xs),b[1] if abs(b[1]-a[1])>.01 else b[0])]]).reshape(-1,2); m.grid(V,mat,U,False)
    if capends:
        t=np.array(earclip(P))
        for x,fl in((xs[0],1),(xs[-1],0)): m.add(np.c_[np.full(K,x),P[:,0],P[:,1]+zf(np.array([x]))[0]],t[:,::-1] if fl else t,mat,P)
    return m
# ---- people ----------------------------------------------------------------------
def _person(i,sit=False):
    r=np.random.default_rng(900+i); m=Mesh(); H=r.uniform(.94,1.06); c1,c2=f'rv_cl{r.integers(0,6)}',f'rv_cl{r.integers(0,4)}'; w=.21*r.uniform(.9,1.1); st=r.uniform(.05,.16)
    if sit: rods(m,[(0,-.1,.5),(0,.1,.5)],[(.42,-.11,.5),(.42,.11,.5)],.075,c2,5); rods(m,[(.42,-.11,.5),(.42,.11,.5)],[(.44,-.11,.03),(.44,.11,.03)],.055,c2,5); z=-.36
    else: rods(m,[(st,-.09,.02),(-st,.09,.02)],[(0,-.085,.86),(0,.085,.86)],.058,c2,5,.085); z=0
    def ring(z,a,b,x=0): t=np.arange(8)/8*2*np.pi; return np.c_[x+a*np.cos(t),b*np.sin(t),np.full(8,z)]
    m.grid(np.stack([ring(.80+z,.12,.17),ring(1.05+z,.115,.155),ring(1.34+z,.13,w),ring(1.46+z,.08,w*.8),ring(1.50+z,.05,.06),ring(1.56+z,.05,.05)]),c1,None,True,True); beads(m,[(.015,0,1.66+z)],.115,'rv_skin'); beads(m,[(-.02,0,1.69+z)],.118,'rv_cl1' if i%3 else 'rv_cl0')
    b=r.uniform(0,.35); el=np.array([[b*.3,-w-.05,1.12+z],[b*.4,w+.05,1.12+z]]); rods(m,[(0,-w,1.40+z),(0,w,1.40+z)],el,.05,c1,5,.043); rods(m,el,el+[[.1+b*.5,.03,-.2+b*.5],[.08+b,-.03,-.22+b*.6]],.042,c1,5,.035)
    m.V=[v*H if not sit else v for v in m.V]; return m
_PP=None
def crowd(m,P,rz,seed=0,sit=False):
    global _PP
    if _PP is None: _PP=([_person(i) for i in range(9)],[_person(i,True) for i in range(6)])
    r=np.random.default_rng(seed); L=_PP[1 if sit else 0]
    for p,a in zip(P,np.broadcast_to(rz,(len(P),))): put(m,L[r.integers(0,len(L))],[(*p,a)])
    return m
# ---- hull ---------------------------------------------------------------------------
class Hull: pass
def hull(m,L,B,D,T,bowz=1.4,sternz=.35,rake=4.,srake=.6,bf=.62,sa=.16,tr=.8,ew=1.7,ed=3.,bul=(.9,.0),mats=('rv_anti','rv_boot','rv_white','rv_white','rv_teak'),Ns=64,boot=.3,cap='rv_wood',stem=.05,stripe=None):
    """lofted displacement hull with sheer, flare, raked stem and transom. bul=(height at bow, height elsewhere)"""
    t=np.linspace(0,1,Ns); s=t+.10*np.sin(2*np.pi*t)/(2*np.pi)*0; s=1-(1-t)**1.35; H=Hull(); sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    zs=D+bowz*np.clip((s-.42)/.58,0,1)**2.1+sternz*np.clip((.3-s)/.3,0,1)**2
    def half(q):
        e=ew+(ed-ew)*q; w=np.ones(Ns); f=np.clip((s-bf)/(1-bf),0,1); w=(1-f**e)**(.92-.22*q); a=np.clip((sa-s)/sa,0,1); trq=tr-.16*(1-q); w=w*(trq+(1-trq)*np.sqrt(np.clip(1-a*a,0,1))); return np.maximum(w*B/2*(.975+.025*q),stem)
    def xx(q): x1=L/2-rake*(1-q)**1.25; x0=-L/2+srake*(1-q); return x0+s*(x1-x0)
    rows=[]; 
    for f in(1.,.8,.4,0.): rows.append((np.c_[xx(0.)-f*rake*.25*np.clip((s-.8)/.2,0,1)],half(0.)*(1-f**3.2)**(1/2.2)+.02,np.full(Ns,-T*f)))
    rows=[(np.ravel(a),b,c) for a,b,c in rows]; q0=boot/D
    rows.append((xx(q0),half(q0),np.full(Ns,boot))); QQ=np.linspace(q0,1,7)[1:]
    for q in QQ: k=(q-q0)/(1-q0); rows.append((xx(q),half(q),boot+(zs-boot)*k))
    bh=bul[1]+(bul[0]-bul[1])*sm((s-.62)/.18); hs=half(1.); 
    for f in(.5,1.): rows.append((xx(1.)+f*.12*np.clip((s-.7)/.3,0,1)*bh,hs+.04*f*bh,zs+bh*f+.001))
    R=[np.c_[a,-b,c] for a,b,c in rows]; G=np.stack(R); nR=len(rows); bd=[(0,3,mats[0]),(3,4,mats[1]),(4,10,mats[2])]+([(10,12,mats[3])] if max(bul)>0 else [])
    if stripe: bd=[(0,3,mats[0]),(3,4,mats[1]),(4,8,mats[2]),(8,9,stripe),(9,10,mats[2])]+bd[3:]
    for sg in(1,-1):
        P=G*[1,sg,1]; i=np.arange(nR*Ns).reshape(nR,Ns); a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); tt=np.r_[np.c_[a,b,c],np.c_[a,c,d]]; tt=tt if sg==1 else tt[:,::-1]; N=vnormals(P.reshape(-1,3),tt).reshape(P.shape); uv=np.stack([np.c_[g[:,0],g[:,2]] for g in P])
        for r0,r1,mt in bd:
            K=r1-r0+1; j=np.arange(K*Ns).reshape(K,Ns); a,b,c,d=j[:-1,:-1].ravel(),j[:-1,1:].ravel(),j[1:,1:].ravel(),j[1:,:-1].ravel(); q=np.r_[np.c_[a,b,c],np.c_[a,c,d]]; m.add(P[r0:r1+1].reshape(-1,3),q if sg==1 else q[:,::-1],mt,uv[r0:r1+1].reshape(-1,2),N[r0:r1+1].reshape(-1,3))
    top=nR if max(bul)>0 else nR-2
    for r0,r1,mt in bd: g=G[r0:r1+1,0]; m.grid(np.stack([g*[1,-1,1],g],1),mt,np.stack([np.c_[-g[:,1],g[:,2]],np.c_[g[:,1],g[:,2]]],1).reshape(-1,2),False)
    st=G[9]; H.star=st; H.port=st*[1,-1,1]; H.top_s=G[-1]; H.top_p=G[-1]*[1,-1,1]; H.s=s; f=np.linspace(-1,1,5); m.grid(np.stack([np.c_[st[:,0],st[:,1]*-k*.995,zs-.02+.06*(1-k*k)] for k in f]),mats[4],np.stack([np.c_[st[:,0],st[:,1]*k] for k in f]).reshape(-1,2))
    if max(bul)>0 and cap:
        for E in(H.top_s,H.top_p): ii=bh>.05; a,b=seg(E[ii]); rods(m,a,b,.05,cap,6)
    H.y=lambda x:np.interp(x,st[:,0],-st[:,1]); H.z=lambda x:np.interp(x,st[:,0],zs); H.yw=lambda x:np.interp(x,G[4][:,0],-G[4][:,1]); H.G=G; return H
def strake(m,H,dz=-.18,r=.09,mat='rv_rubber',x0=-1e9,x1=1e9,out=.03):
    for sg in(1,-1): E=H.star*[1,sg,1]+[0,-sg*out,dz]; E=E[(E[:,0]>x0)&(E[:,0]<x1)]; a,b=seg(E); rods(m,a,b,r,mat,6)
    return m
def tyres(m,H,xs,z=None,sides=(1,-1),R=.42,r=.13):
    t=np.arange(14)/14*2*np.pi; p=np.arange(6)/6*2*np.pi; src=Mesh(); G=np.stack([np.c_[(R+r*np.cos(q))*np.cos(t),np.full(14,r*1.1*np.sin(q)),(R+r*np.cos(q))*np.sin(t)] for q in p]); src.grid(G,'rv_rubber',None,True,True,True)
    X=[]
    for sg in sides:
        for x in xs: zz=H.z(x)-.75 if z is None else z; X.append((x,-sg*(H.y(x)+r*1.2),zz,0.)); rods(m,[(x,-sg*(H.y(x)+r),zz+R)],[(x,-sg*(H.y(x)),H.z(x)+.1)],.02,'rv_rope',4)
    return put(m,src,X)
def fenders(m,H,xs,sides=(1,-1),l=1.1,r=.14,mat='rv_rubber'):
    A=[];
    for sg in sides:
        for x in xs: A.append((x,-sg*(H.y(x)+r),H.z(x)-.35))
    A=np.array(A); rods(m,A,A-[0,0,l],r,mat,8); beads(m,np.r_[A,A-[0,0,l]],r*.98,mat); rods(m,A,A+[0,0,.55],.014,'rv_rope',4); return m
def mast(m,x,z,h,yard=1.6,mat='rv_white2',lights=True,radar=True,rake=.06):
    t=np.array([x-h*rake,0,z+h]); rods(m,[(x,0,z)],[t],.10,mat,8,.045); rods(m,[(x-.7,-.5,z),(x-.7,.5,z)],[(x-h*rake*.6,0,z+h*.6)]*2,.035,mat,5); c=np.array([x-h*rake*.7,0,z+h*.7]); rods(m,[c-[0,yard,0]],[c+[0,yard,0]],.035,mat,5); rods(m,[c+[0,-yard*.9,0],c+[0,yard*.9,0],t],[c+[-.05,-yard*.9,1.6],c+[-.05,yard*.9,1.3],t+[-.05,0,1.5]],.014,'black',4)
    if radar: b=c+[.55,0,-.35]; rods(m,[c+[0,0,-.4]],[b],.05,mat,5); m.lathe([(.16,0),(.18,.12),(.12,.24)],mat,10,tuple(b)); boxes(m,[b+[0,0,.32]],(.16,1.9,.14),'rv_white',.5)
    if lights: beads(m,[t+[.1,0,-.1],t+[.1,0,-.9]],.085,'rv_nav_w')
    return m
def navs(m,x,y,z,stern=None):
    """red to port (+y), green to starboard (-y), white stern"""
    boxes(m,[(x-.12,y,z),(x-.12,-y,z)],(.5,.06,.34),'black'); beads(m,[(x,y+.10,z)],.10,'rv_nav_r'); beads(m,[(x,-y-.10,z)],.10,'rv_nav_g')
    if stern is not None: beads(m,[stern],.09,'rv_nav_w'); rods(m,[np.array(stern)-[0,0,1.6]],[np.array(stern)-[0,0,.08]],.03,'rv_cast',5)
    return m
def plan(x0,x1,w,nf,na,p=.62,k=9,n=2):
    """boat house plan, CCW, superelliptic nose nf and stern na"""
    a=np.linspace(-np.pi/2,np.pi/2,k); f=lambda q:np.sign(q)*np.abs(q)**p; F1=np.c_[x1-nf+nf*f(np.cos(a)),w/2*f(np.sin(a))]; F0=np.c_[x0+na-na*f(np.cos(a)),-w/2*f(np.sin(a))]; return np.r_[F1,F0]
def lifebuoy(m,p,ry=0.):
    t=np.arange(12)/12*2*np.pi; q=np.arange(5)/5*2*np.pi; G=np.stack([np.c_[(.3+.07*np.cos(b))*np.cos(t),np.full(12,.05*np.sin(b)),(.3+.07*np.cos(b))*np.sin(t)] for b in q])+np.asarray(p); return m.grid(G,'rv_orange',None,True,True,True)
def cabin(m,P0,P1,z0,z1,step=1.5,sill=.55,head=.42,wall='rv_white',gl='rv_glass',seed=0,furn=True,fr='rv_white',mw=.08,ceil='rv_ceil',ppl=.6,strips=True,core=True):
    """glazed deck house: bottom outline P0 (z0) to top outline P1 (z1); real interior with ceiling lights, tables, people"""
    r=np.random.default_rng(seed); K=len(P0); f=lambda z:z3(P0+(P1-P0)*(z-z0)/(z1-z0),z); a,b=z0+sill,z1-head
    bands(m,[f(z0),f(a)],[wall]); bands(m,[f(b),f(z1)],[wall]); bands(m,[f(a),f(b)],[gl]); Q0=resamp(f(a),step,closed=True); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P0,P0[:1]],axis=0),axis=1))]
    n=len(Q0); q=np.linspace(0,d[-1],n+1)[:-1]; I=lambda P:np.stack([np.interp(q,d,np.r_[P[:,k],P[0,k]]) for k in range(3)],1); bars(m,I(f(a)),I(f(b)),mw,mw*1.5,fr); A,B=seg(f(a),True); bars(m,A,B,.10,.05,fr); A,B=seg(f(b),True); bars(m,A,B,.10,.05,fr)
    if ceil: m.cap(offs(P1,-.03),z1-.10,ceil,True); m.cap(offs(P0,-.03),z0+.03,'rv_carpet')
    x0,x1=P0[:,0].min(),P0[:,0].max(); w=P0[:,1].max()
    if strips:
        X=np.arange(x0+1.2,x1-.8,2.1); Y=np.array([-w*.62,0,w*.62]); g=np.array([(x,y) for x in X for y in Y]); g=g[inside(offs(P1,-.5),g)]; boxes(m,np.c_[g,np.full(len(g),z1-.13)],(1.2,.16,.04),'rv_strip'); Q=resamp(offs(P1,-.35),1.4,closed=True); boxes(m,z3(Q,z1-.125),(.2,.2,.05),'rv_down')
    if core:
        c=[]; X=np.arange(x0+5,x1-4,9.); 
        for i,x in enumerate(X): c.append((x,(-1)**i*w*.12,(z0+z1)/2)); 
        boxes(m,c,(2.6,1.5,z1-z0-.14),'rv_inner'); C=np.array(c); boxes(m,C+[1.36,0,-.2],(.06,1.1,1.3),'rv_inner2')
        g=np.array([(x,s*w*.45) for x in np.arange(x0+3,x1-2,4.4) for s in(-1,1)]); g=g[inside(offs(P0,-.6),g)]; rods(m,z3(g,z0),z3(g,z1-.1),.09,'rv_inner2',8)
    if furn:
        g=np.array([(x,y) for x in np.arange(x0+1.4,x1-1,2.2) for y in(-w+1.15,w-1.15,-w*.42,w*.42)]); g=g+r.uniform(-.12,.12,g.shape); g=g[inside(offs(P0,-.75),g)]; g=g[r.random(len(g))<.88]
        T=Mesh(); T.lathe([(.46,.42),(.47,.72),(.44,.75),(.001,.75)],'rv_cloth_t',10); beads(T,[(0,0,.90)],.055,'rv_down'); rods(T,[(0,0,.75)],[(0,0,.88)],.02,'bronze',4); put(m,T,np.c_[g,np.full(len(g),z0+.03),np.zeros(len(g))])
        S=[];A=[]
        for x,y in g:
            for dx in(-1,1):
                boxes(m,[(x+dx*.78,y,z0+.27)],(.42,.46,.46),'rv_inner2'); boxes(m,[(x+dx*.98,y,z0+.65)],(.06,.46,.5),'rv_inner2')
                if r.random()<ppl: S.append((x+dx*.82,y,z0+.03)); A.append(0. if dx<0 else np.pi)
        crowd(m,S,A,seed+1,True); n=int(ppl*(x1-x0)*.5); g=np.c_[r.uniform(x0+1,x1-1,n),r.uniform(-w+.5,w-.5,n)]; g=g[inside(offs(P0,-.5),g)]; crowd(m,z3(g,z0+.03),r.uniform(0,6.28,len(g)),seed+2)
    return m
def slab(m,P,z,t=.16,mat='rv_white',top='rv_teak',soff='rv_ceil_out',edge=None):
    m.prism(P,z-t,z,mat,top); m.cap(P,z-t,soff,True)
    if edge: a,b=seg(z3(offs(P,.015),z-t*.5),True); bars(m,a,b,.03,.045,edge)
    return m
def soffit(m,Pin,Pout,z,step=2.2,mat='rv_down'):
    """downlights in the overhang between two outlines"""
    Q=resamp((offs(Pout,-.38)),step,closed=True); Q=Q[~inside(Pin,Q)]; boxes(m,z3(Q,z-.02),(.17,.17,.05),mat); return m
def bulbs(m,A,B,sag=.35,step=.55,r=.045,mat='rv_bulb'):
    """string lights from A to B"""
    A,B=np.asarray(A,float),np.asarray(B,float); n=max(4,int(np.linalg.norm(B-A)/step)); t=np.linspace(0,1,n+1)[:,None]; P=A+(B-A)*t-[0,0,1]*(4*sag*t*(1-t)); a,b=seg(P); rods(m,a,b,.010,'black',3); beads(m,P[1:-1]-[0,0,.07],r,mat); return m
def ptable(m,X,z,seed=0,umb=False):
    r=np.random.default_rng(seed); T=Mesh(); T.lathe([(.001,.0),(.24,.02),(.03,.05),(.03,.70),(.36,.72),(.36,.75),(.001,.75)],'rv_white2',10); beads(T,[(0,0,.82)],.045,'rv_bulb')
    for a in(.3,2.4,4.5): boxes(T,[(.72*np.cos(a),.72*np.sin(a),.42)],(.42,.42,.06),'rv_wood',a); boxes(T,[(.92*np.cos(a),.92*np.sin(a),.68)],(.05,.42,.45),'rv_wood',a); rods(T,[(.72*np.cos(a),.72*np.sin(a),0)],[(.72*np.cos(a),.72*np.sin(a),.42)],.03,'rv_steel',4)
    X=np.asarray(X,float); put(m,T,np.c_[X,np.full(len(X),z),r.uniform(0,6,len(X))]); return m
def wheelhouse(m,x,w,z,l=4.,h=2.5,seed=0,wall='rv_white',dark=True):
    """bridge house with forward-raked windows, dim instrument light"""
    P0=plan(x-l/2,x+l/2,w,.9,.15,.5,7); P1=P0.copy(); k=np.clip((P0[:,0]-x)/(l/2),0,1); P1[:,0]+=.45*k; cabin(m,P0,P1,z,z+h,1.1,.95,.38,wall,'rv_glassd',seed,False,wall,.07,'rv_white2',0,False,False)
    c=[x+l/2-1.1,0,z]; boxes(m,[(c[0],0,z+.5)],(.7,w*.7,1.),'rv_wood'); boxes(m,[(c[0]-.1,-w*.2,z+1.06),(c[0]-.1,w*.12,z+1.06)],(.4,.55,.1),'rv_instr'); crowd(m,[(x-.1,.3,z+.03)],[0.],seed+5); boxes(m,[(x-l*.3,0,z+h-.14)],(.3,.3,.04),'rv_strip')
    R=offs(P1,.32); slab(m,R,z+h+.12,.14,wall,'rv_white2','rv_white2'); rods(m,[(x+l*.35,w*.3,z+h+.12)],[(x+l*.35,w*.3,z+h+.55)],.04,'rv_steel',5); m.lathe([(.05,0),(.17,.05),(.17,.3),(.13,.34),(.001,.34)],'rv_white2',10,(x+l*.35,w*.3,z+h+.5)); m.lathe([(.001,0),(.28,.0),(.30,.18),(.2,.42),(.001,.5)],'rv_white',12,(x-l*.2,-w*.28,z+h+.12)); return m
# ---- boats ---------------------------------------------------------------------------
def _foredeck(m,H,x,z,w=1.):
    boxes(m,[(x-1.2,0,z+.25)],(1.3,1.5,.4),'rv_white2'); rods(m,[(x,-.75*w,z+.35)],[(x,.75*w,z+.35)],.22,'rv_cast',10); rods(m,[(x,-.35*w,z+.35),(x,.25*w,z+.35)],[(x,-.25*w,z+.35),(x,.35*w,z+.35)],.34,'rv_cast',10)
    for sg in(1,-1):
        for dx in(-2.6,.6): X=x+dx; Y=sg*(H.y(X)-.45); rods(m,[(X-.2,Y,z),(X+.2,Y,z)],[(X-.2,Y,z+.5),(X+.2,Y,z+.5)],.09,'rv_cast',8); m.lathe([(.12,0),(.28,.04),(.30,.11),(.22,.16),(.001,.16)],'rv_rope',10,(X-.9,Y*.9,z+.02))
def _anchor(m,H,x,z):
    for sg in(1,-1): y=sg*(H.y(x)-.02); bars(m,[(x,y+sg*.1,z-.6)],[(x,y+sg*.12,z+.25)],.12,.12,'rv_cast'); bars(m,[(x-.4,y+sg*.12,z-.35)],[(x+.4,y+sg*.12,z-.35)],.22,.1,'rv_cast')
def _ports(m,H,xs,z,seed,lit=.35,r=.20):
    """portholes in the hull side at height z"""
    g=np.random.default_rng(seed)
    for sg in(1,-1):
        for x in xs:
            R=H.G; y=np.interp(z,[np.interp(x,R[k][:,0],R[k][:,2]) for k in range(3,10)],[np.interp(x,R[k][:,0],-R[k][:,1]) for k in range(3,10)]); p=np.array([x,-sg*y,z]); o=np.array([0,-sg,0.]); rods(m,[p-o*.05],[p+o*.045],r*1.3,'rv_steel',12); Q=np.c_[x+r*np.cos(np.arange(12)/12*6.2832),np.full(12,-sg*(y+.05)),z+r*np.sin(np.arange(12)/12*6.2832)]; t=np.array([(0,i,i+1) for i in range(1,11)]); m.add(Q,t if sg>0 else t[:,::-1],'rv_inner' if g.random()<.2 else 'rv_strip' if g.random()<lit else 'black')
def _bowrail(m,H,x0,x1=27.6,dz=0.,h=1.0):
    x=np.linspace(x0,x1,14); a=np.c_[x,np.array([H.y(q) for q in x])-.12,np.array([H.z(q) for q in x])+dz]; a[:,1]=np.maximum(a[:,1],.03); rail(m,a,h,1.5,'rv_steel',(.5,),.014,.022); rail(m,a*[1,-1,1],h,1.5,'rv_steel',(.5,),.014,.022)
def cruise(seed=0):
    """58 m three-deck river cruise boat. even seed: tiered, raked rounded fronts; odd seed: gallery boat with columns, arched rib canopy and funnel. (seed//2)%3: accent none / blue / magenta"""
    r=np.random.default_rng(100+seed); m=Mesh(); acc=[None,'rv_acc_b','rv_acc_m'][(seed//2)%3]; wh='rv_white'
    if seed%2==0:
        H=hull(m,58,12.6,1.75,1.6,1.5,.35,4.6,.8,.60,.13,.82,bul=(.95,.0),mats=('rv_anti','rv_boot',wh if seed%4==0 else 'rv_navy',wh,'rv_teak'),stripe='rv_navy' if seed%4==0 else wh); z1,z2,z3_=1.76,4.52,7.20
        strake(m,H,-.12,.10,'rv_rubber'); fenders(m,H,[-18,-9,0,9],(1,),1.2,.15)
        A0=plan(-25,17,10.7,8.5,2.2); A1=A0.copy(); A1[:,0]-=1.7*np.clip((A0[:,0]-9)/8,0,1)**1.5; cabin(m,A0,A1,z1,z2-.16,1.9,.50,.36,wh,'rv_glass',seed,ppl=.6)
        S1=plan(-28,17.2,12.5,9.5,3.); slab(m,S1,z2,.18,wh,'rv_teak','rv_ceil_out',acc); soffit(m,A1,S1,z2-.18,2.4); T=offs(S1,-.10); rail(m,z3(T,z2),1.05,1.6,'rv_steel',(.28,.52,.78),closed=True,topmat='rv_wood')
        B0=plan(-20.5,12.6,9.3,7.5,2.2); B1=B0.copy(); B1[:,0]-=1.5*np.clip((B0[:,0]-5.5)/7,0,1)**1.5; cabin(m,B0,B1,z2,z3_-.16,1.9,.50,.36,wh,'rv_glass',seed+7,ppl=.5)
        S2=plan(-24.5,13.2,11.4,8.5,3.); slab(m,S2,z3_,.18,wh,'rv_teak','rv_ceil_out',acc); soffit(m,B1,S2,z3_-.18,2.6); T=offs(S2,-.12); rail(m,z3(T,z3_),1.05,1.6,'rv_steel',(.28,.52,.78),closed=True,topmat='rv_wood')
        cols=[(x,s*5.85) for x in np.arange(-24,8,4.) for s in(-1,1)]; rods(m,z3(cols,z1),z3(cols,z2-.16),.05,wh,6); cols=[(x,s*5.3) for x in np.arange(-20.5,6,4.) for s in(-1,1)]; rods(m,z3(cols,z2),z3(cols,z3_-.16),.045,wh,6)
        # top deck: wheelhouse, lounge pavilion with canopy, open deck aft
        wheelhouse(m,7.4,5.6,z3_,4.6,2.5,seed); C0=plan(-5.5,3.6,6.8,2.,.5); cabin(m,C0,C0,z3_,z3_+2.45,1.9,.35,.3,wh,'rv_glass',seed+3,ppl=.4,core=False); R=plan(-12.5,4.6,8.6,2.4,2.5); zr=z3_+2.62; slab(m,R,zr,.17,wh,'rv_white2','rv_ceil_out',acc); soffit(m,C0,R,zr-.17,2.0); g=[(x,s*3.7) for x in(-11.2,-7.5) for s in(-1,1)]; rods(m,z3(g,z3_),z3(g,zr-.1),.06,wh,8)
        boxes(m,[(-1.5,1.7,zr+.35),(-4.5,-1.2,zr+.3),(-8,1.1,zr+.22)],[(2.2,1.1,.7),(1.5,1.5,.6),(1.8,1.2,.44)],'rv_white2'); mast(m,1.8,zr,4.6,1.7)
        for sg in(1,-1): m.loft([np.c_[rrect(1.7,.9,.35,3)+[-9.4-.35*k,sg*3.0],np.full(16,zr+k*2.1)] for k in(0,.72)],wh,True,True); m.loft([np.c_[rrect(1.7,.9,.35,3)*1.02+[-9.4-.35*k,sg*3.0],np.full(16,zr+k*2.1)] for k in(.72,1.)],'rv_navy',True,True,'black')
        poles=[(-23.2,-3.6),(-23.2,3.6),(-17.6,-5.0),(-17.6,5.0)]; rods(m,z3(poles,z3_),z3(poles,z3_+3.),.04,'rv_steel',6); ph=[np.r_[p,z3_+2.95] for p in poles]; e=[(-12.4,-3.4,zr),(-12.4,3.4,zr),(-12.4,0,zr)]
        for a,b in((e[0],ph[2]),(e[1],ph[3]),(ph[2],ph[0]),(ph[3],ph[1]),(ph[0],ph[1]),(e[2],ph[2]),(e[2],ph[3]),(ph[2],ph[3]),(e[2],ph[0]),(e[2],ph[1]),(ph[2],ph[1]),(ph[3],ph[0])): bulbs(m,a,b,.32,.6)
        t=np.array([(x,y) for x in(-21.6,-18.8,-16,-13.4) for y in(-3.4,0,3.4)])+r.uniform(-.3,.3,(12,2)); ptable(m,t,z3_+.01,seed); n=26; pp=np.c_[r.uniform(-23.4,-11,n),r.uniform(-4.7,4.7,n),np.full(n,z3_+.02)]; crowd(m,pp,r.uniform(0,6.3,n),seed+9)
        n=9; x=r.uniform(-20,6,n); crowd(m,np.c_[x,np.sign(r.random(n)-.5)*5.6,np.full(n,z2+.02)],r.uniform(0,6.3,n),seed+10); crowd(m,[(15.2,.8,z2+.02),(15.6,-.6,z2+.02),(14.6,2.4,z2+.02)],[0,.4,.2],seed+11)
        for p in((-18.5,0,z3_+2.4),(-13.6,0,z3_+2.5)): m.light(p,(1,.56,.25),16,.25,rng=14)
        zf=H.z(20.); _foredeck(m,H,21.5,H.z(21.5)); navs(m,8.8,3.05,z3_+1.9,(-27.8,0,z2+1.5)); L=(19.,0,2.9)
        for x in(-14,-4,4): 
            for s in(-1,1): lifebuoy(m,(x,s*(6.28),z2+.55))
        _ports(m,H,np.arange(-20,17,2.6),.98,seed); _bowrail(m,H,17.4,27.8,.62,.55); j=(27.6,0,H.z(27.6)); rods(m,[j],[(27.6,0,j[2]+3.4)],.045,'rv_white2',6); bulbs(m,(27.6,0,j[2]+3.3),(1.55,0,zr+4.4),1.1,.85,.055); bulbs(m,(1.5,0,zr+4.4),(-23.2,0,z3_+2.95),1.0,.85,.055); m.light((22.,0,H.z(22)+2.4),(1,.58,.28),7,.2,rng=11)
    else:
        H=hull(m,58,12.8,1.70,1.6,1.2,.25,3.4,-.6,.66,.17,.66,1.9,3.4,bul=(.8,.0),mats=('rv_anti','rv_boot','rv_navy' if seed%4==1 else 'rv_hullblk','rv_navy' if seed%4==1 else 'rv_hullblk','rv_teak'),stripe='bronze'); z1,z2,z3_=1.71,4.60,7.42
        strake(m,H,-.12,.11,'rv_rubber'); fenders(m,H,[-20,-11,-2,7],(1,),1.2,.15)
        def deck(x0,x1,wo,wi,za,zb,sd,xi0,xi1,wall='rv_white'):
            O=plan(x0,x1,wo,8.,6.,.55,11); I=plan(xi0,xi1,wi,5.,3.5,.55,9); cabin(m,I,I,za,zb-.2,1.55,.42,.40,'rv_wood','rv_glass',sd,ppl=.55,fr='rv_wood'); slab(m,O,zb,.22,wall,'rv_teak','rv_ceil_out',acc); soffit(m,I,O,zb-.22,1.9)
            c=resamp(offs(O,-.22),3.1,closed=True); rods(m,z3(c,za),z3(c,zb-.2),.065,wall,8); m2=c.copy(); d=_n(np.roll(c,-1,0)-np.roll(c,1,0))
            for s in(-1,1): e=z3(c+s*d*.75,zb-.24); mid=z3(c+s*d*.28,zb-.36); rods(m,z3(c,zb-.95),mid,.035,wall,5); rods(m,mid,e,.035,wall,5)
            return O
        O1=deck(-28.4,20.,12.6,8.9,z1,z2,seed,-24,15.5); rail(m,z3(offs(plan(-28.4,20,12.6,8.,6.,.55,11),-.2),z1),1.05,1.5,'rv_white2',(.2,.4,.6,.8),closed=True,topmat='rv_wood')
        O2=deck(-25.5,16.5,12.0,8.3,z2,z3_,seed+4,-21,11.5); rail(m,z3(offs(plan(-28.4,20,12.6,8.,6.,.55,11),-.22),z2),1.05,1.5,'rv_white2',(.2,.4,.6,.8),closed=True,topmat='rv_wood'); rail(m,z3(offs(O2,-.2),z3_),1.05,1.5,'rv_white2',(.2,.4,.6,.8),closed=True,topmat='rv_wood')
        wheelhouse(m,9.6,4.8,z3_+.55,4.2,2.5,seed,'rv_white'); m.prism(plan(7.2,12.2,5.2,1.,.3),z3_,z3_+.55,'rv_wood','rv_teak')
        # arched rib canopy
        X=np.arange(-20.5,3.6,2.4); t=np.linspace(0,np.pi,17); arc=lambda x:np.c_[np.full(17,x),4.9*np.cos(t),z3_+1.5+2.6*np.sin(t)**.8]
        for i,x in enumerate(X):
            P=arc(x); a,b=seg(P); rods(m,a,b,.055,'rv_white',6); rods(m,[(x,-4.9,z3_),(x,4.9,z3_)],[(x,-4.9,z3_+1.5),(x,4.9,z3_+1.5)],.055,'rv_white',6)
            Q=resamp(P,.62)[1:-1]; beads(m,Q-[0,0,.10],.05,'rv_bulb_w' if i%1==0 else 'rv_bulb')
        for q in(3,5,8,11,13): rods(m,[arc(X[0])[q]],[arc(X[-1])[q]],.035,'rv_white',5)
        V=np.stack([arc(x)[3:14]+[0,0,.06] for x in X[4:]]); m.grid(V,'rv_cloth_t',None,True)
        for x in X[::3]: m.light((x+1.2,0,z3_+3.6),(1,.60,.30),12,.3,rng=13)
        # funnel
        f=lambda k,z,g=1.:np.c_[rrect(2.6*g,1.7*g,.8,5)+[5.6-.28*(z-z3_),0],np.full(24,z)]
        m.loft([f(0,z3_),f(0,z3_+3.4)],'rv_hullred',True,True); m.loft([f(0,z3_+3.4,1.03),f(0,z3_+4.0,1.03)],'rv_strip' if seed%4==3 else 'bronze',True,True); m.loft([f(0,z3_+4.0),f(0,z3_+4.9)],'black',True,True,'black'); mast(m,11.,z3_+3.2,4.2,1.5)
        tt=np.array([(x,y) for x in np.arange(-19.5,2.,2.9) for y in(-2.6,.2,2.7)]); tt=tt+r.uniform(-.25,.25,tt.shape); ptable(m,tt,z3_+.01,seed); n=26; crowd(m,np.c_[r.uniform(-23,3,n),r.uniform(-5,5,n),np.full(n,z3_+.02)],r.uniform(0,6.3,n),seed+9)
        n=20; x=r.uniform(-20,10,n); crowd(m,np.c_[x,np.sign(r.random(n)-.5)*5.4,np.where(r.random(n)<.5,z1+.05,z2+.02)],r.uniform(0,6.3,n),seed+10)
        _foredeck(m,H,22.,H.z(22.),.8); navs(m,11.2,2.7,z3_+2.6,(-28.1,0,z2+1.5))
        for x in(-12,2): 
            for s in(-1,1): lifebuoy(m,(x,s*6.2,z2+.55))
        _ports(m,H,np.arange(-21,18,2.1),.92,seed,.5,.17); _bowrail(m,H,18.,27.4,.5,.6); j=(27.4,0,H.z(27.4)); rods(m,[j],[(27.4,0,j[2]+3.)],.045,'rv_white2',6); bulbs(m,(27.4,0,j[2]+2.9),(10.75,0,z3_+7.3),.9,.8,.055,'rv_bulb_w'); m.light((21.5,0,H.z(21.5)+2.4),(1,.58,.28),7,.2,rng=11)
        c=resamp(np.array([[-26.,-4.6],[-26.8,-2],[-26.8,2],[-26,4.6]]),1.2); bulbs(m,(-24.6,-4.,z3_+2.9),(-24.6,4.,z3_+2.9),.3,.55); rods(m,[(-24.6,-4,z3_),(-24.6,4,z3_)],[(-24.6,-4,z3_+3),(-24.6,4,z3_+3)],.04,'rv_steel',5)
        for s in(-1,1): bulbs(m,(-24.6,s*4,z3_+2.9),(X[0],s*3.6,z3_+3.4),.25,.55)
    if acc: # thin glow line just above the boot stripe
        for sg in(1,-1): E=H.G[4]*[1,sg,1]+[0,-sg*.03,.10]; E=E[(E[:,0]>-27)&(E[:,0]<20)][::2]; a,b=seg(E); bars(m,a,b,.03,.05,acc)
    for s in(-1,1): m.light((-6,s*7.6,3.6),(1,.58,.28),9,.5,rng=16); m.light((8,s*7.3,3.6),(1,.58,.28),7,.5,rng=14)
    _anchor(m,H,24.2 if seed%2==0 else 24.6,2.3); return m
def ferry():
    """34 m commuter ferry"""
    r=np.random.default_rng(5); m=Mesh(); H=hull(m,34,9.8,1.5,1.4,1.0,.25,2.2,.5,.70,.14,.86,2.0,3.6,bul=(.9,.45),mats=('rv_anti','rv_boot','rv_hullgrn','rv_hullgrn','rv_deckpaint'),stripe='rv_white',cap='rv_yellow'); strake(m,H,-.05,.13); strake(m,H,-.62,.09); tyres(m,H,np.arange(-13,11,3.4),1.05)
    z1,z2=1.52,4.22; A0=plan(-12.4,10.4,8.7,3.2,.6,.45,9); A1=A0.copy(); A1[:,0]-=.7*np.clip((A0[:,0]-7)/3,0,1); cabin(m,A0,A1,z1,z2-.14,1.8,.85,.40,'rv_white','rv_glass',31,False,ppl=.55,core=False)
    for x in np.arange(-10.8,7.6,1.25): # rows of seats either side of a centre aisle, engine casing amidships
        for sg in(-1,1): boxes(m,[(x,sg*2.35,z1+.45),(x-.24,sg*2.35,z1+.82)],[(.45,2.7,.09),(.07,2.7,.62)],'rv_navy' if x<0 else 'rv_hullgrn'); boxes(m,[(x,sg*q,z1+.22) for q in(1.15,3.5)],(.4,.06,.44),'rv_white2')
    crowd(m,[(x-.02,sg*(1.35+.6*j),z1+.0) for x in np.arange(-10.8,7.6,1.25) for sg in(-1,1) for j in range(4) if r.random()<.42],0.,61,True); crowd(m,[(-8.,.2,z1+.02),(-3.1,-.3,z1+.02),(8.6,.6,z1+.02),(9.2,-1.1,z1+.02),(5.2,.1,z1+.02)],[.2,3.1,.1,.4,3.],62); boxes(m,[(-6.2,0,(z1+z2)/2-.07)],(2.4,1.3,z2-z1-.2),'rv_inner'); boxes(m,[(3.4,0,z1+1.)],(.5,1.4,1.1),'rv_wood')
    S=plan(-14.6,11.2,9.7,3.6,1.,.5); slab(m,S,z2,.18,'rv_white','rv_deckpaint','rv_ceil_out'); soffit(m,A1,S,z2-.18,2.6); bars(m,*seg(z3(offs(S,.03),z2-.09),True),.05,.07,'rv_yellow'); rail(m,z3(offs(S,-.12),z2),1.05,1.3,'rv_white2',(.25,.5,.75),closed=True)
    # upper deck: half open under a canopy, benches, cool tubes
    R=plan(-12.6,5.4,8.8,.8,.8,.5); zr=z2+2.5; slab(m,R,zr,.14,'rv_white','rv_white2','rv_white2'); c=[(x,s*4.15) for x in np.arange(-12,5.4,3.35) for s in(-1,1)]; rods(m,z3(c,z2),z3(c,zr-.1),.055,'rv_white',6); X=np.arange(-11.4,4.4,2.6); boxes(m,[(x,y,zr-.19) for x in X for y in(-2.2,2.2)],(1.3,.12,.07),'emit_white')
    for x in np.arange(-11,4,1.55):
        for s in(-1,1): boxes(m,[(x,s*2.2,z2+.44),(x-.26,s*2.2,z2+.75)],[(.46,2.9,.07),(.06,2.9,.5)],'rv_wood'); boxes(m,[(x,s*2.2+d,z2+.2) for d in(-1.2,1.2)],(.4,.06,.42),'rv_white2')
    k=[(x+.02,s*(1.1+.62*j),z2) for x in np.arange(-11,4,1.55) for s in(-1,1) for j in range(4) if r.random()<.4]; crowd(m,k,0.,41,True); crowd(m,[(-13.6,y,z2+.02) for y in(-2.6,-1.2,.4,3.)],[2.8,3.3,3.1,3.6],42)
    wheelhouse(m,8.3,4.6,z2,3.6,2.45,6); mast(m,6.2,zr+.1,3.6,1.3); m.loft([np.c_[rrect(1.9,1.1,.4,4)+[-9-.3*k,0],np.full(20,zr+k)] for k in(0,1.5)],'rv_yellow',True,True); m.loft([np.c_[rrect(1.9,1.1,.4,4)*1.02+[-9.3-.3*k,0],np.full(20,zr+1.5+k)] for k in(0,.6)],'black',True,True,'black')
    boxes(m,[(-3,1.6,zr+.2),(-5,-1.5,zr+.2),(1.5,-1.8,zr+.18)],[(1.8,.8,.4),(.9,.9,.4),(1.2,.8,.35)],'rv_white2'); _foredeck(m,H,13.2,H.z(13.2),.7); navs(m,9.,2.6,z2+1.95,(-14.4,0,z2+1.5))
    for x in(-9,-2,5):
        for s in(-1,1): lifebuoy(m,(x,s*4.98,z2+.55))
    for s in(-1,1): m.light((-4,s*6.2,3.4),(1,.62,.32),8,.4,rng=13)
    m.light((-7,0,zr-.4),(1,.86,.70),12,.4,rng=10); m.light((1,0,zr-.4),(1,.86,.70),12,.4,rng=10); crowd(m,[(12.4,1.2,H.z(12.4)),(12.,-1.6,H.z(12.))],[0,.5],43); return m
def barge(load=0):
    """85 m motor barge. load 0 containers, 1 sand and gravel heaps, 2 covered hold"""
    r=np.random.default_rng(20+load); m=Mesh(); c=['rv_hullblk','rv_hullred','rv_navy'][load]; H=hull(m,85,11.2,[1.15,.85,1.35][load],2.2,1.9,.9,2.2,.8,.80,.10,.80,1.9,4.2,bul=(1.0,.0),mats=('rv_anti','rv_boot',c,c,'rv_deckred'),Ns=72,cap='rv_white2',boot=.22); D=[1.15,.85,1.35][load]; strake(m,H,-.10,.10,'rv_hullblk'); tyres(m,H,[-31,-14,6,26],None,(1,-1),.5,.16)
    x0,x1,hw=-25.5,34.5,4.55; ch=1.35; Z=D+ch # hold coaming
    for s in(-1,1): boxes(m,[((x0+x1)/2,s*hw,D+ch/2)],(x1-x0,.14,ch),c if load!=2 else 'rv_hatch'); boxes(m,[((x0+x1)/2,s*(hw+.1),Z)],(x1-x0,.34,.09),'rv_white2'); X=np.arange(x0+.8,x1,1.7); bars(m,np.c_[X,np.full(len(X),s*(hw+.5)),np.full(len(X),D)],np.c_[X,np.full(len(X),s*(hw+.06)),np.full(len(X),Z-.05)],.07,.12,c)
    for x in(x0,x1): boxes(m,[(x,0,D+ch/2)],(.14,2*hw,ch),c)
    m.quad((x0,-hw,.2),(x1,-hw,.2),(x1,hw,.2),(x0,hw,.2),'rust')
    if load==0:
        for i,x in enumerate(np.arange(x0+3.25,x1-3,6.22)):
            for j in(-1,0,1):
                n=int(r.choice([1,2,2,3,3])) if 0<i<8 else int(r.choice([1,1,2]))
                for k in range(n): _cont(m,(x,j*2.53+r.uniform(-.03,.03),.25+2.62*k+1.3),r)
    elif load==1:
        nx,ny=150,26; X=np.linspace(x0+.1,x1-.1,nx); Y=np.linspace(-hw+.08,hw-.08,ny); XX,YY=np.meshgrid(X,Y); h=np.zeros_like(XX)+.7
        for cx in np.arange(x0+4,x1-2,5.6): cy=r.uniform(-.5,.5); h=np.maximum(h,r.uniform(3.4,4.5)-np.hypot((XX-cx)*.9,YY-cy)*r.uniform(.60,.68))
        h=np.maximum(h+r.normal(0,.03,h.shape)+.09*np.sin(XX*2.1+YY)+.06*np.sin(XX*5.3-YY*3),.5); cut=int(nx*.62); m.grid(np.stack([XX,YY,h],-1)[:,:cut+1],'rv_sand'); m.grid(np.stack([XX,YY,h],-1)[:,cut:],'rv_gravel'); boxes(m,[((X[cut]),0,D+ch*.5+.3)],(.12,2*hw,ch+.6),c)
    else:
        n=10; w=(x1-x0)/n; t=np.linspace(-1,1,9)
        for i in range(n):
            up=.16*(i%2); G=np.stack([np.stack([np.full(9,x0+i*w+q),t*(hw+.18),Z+.12+up+.95*(1-t**2)],1) for q in(.03,w-.03)],1); m.grid(G,'rv_hatch',None,False,flip=True)
            for q in np.linspace(.12,w-.12,6): P=np.stack([np.full(9,x0+i*w+q),t*(hw+.2),Z+.16+up+.95*(1-t**2)],1); a,b=seg(P); bars(m,a,b,.09,.10,'rv_hatch')
            for s in(-1,1): boxes(m,[(x0+(i+.5)*w,s*(hw+.18),Z+.1+up)],(w-.06,.08,.3),'rv_white2')
    # aft house
    P=plan(-39.5,-28.6,8.2,1.,1.2,.45,7); zd=H.z(-34); hh=[2.9,2.5,2.6][load]; m.loft([z3(P,zd-.1),z3(P,zd+hh)],'rv_white2'); slab(m,offs(P,.35),zd+hh+.1,.14,'rv_white2','rv_deckpaint','rv_white2'); rail(m,z3(offs(P,.22),zd+hh+.1),1.,1.5,'rv_white2',(.35,.7),closed=True)
    for s in(-1,1):
        X=[-37.6,-35.6,-33.4,-31.2]; 
        for i,x in enumerate(X): boxes(m,[(x,s*4.12,zd+1.55)],(1.0,.05,.72),'rv_white'); boxes(m,[(x,s*4.155,zd+1.55)],(.82,.03,.54),['black','rv_strip','black','rv_inner'][(i+load+(s>0))%4])
    zw=zd+hh+.1+(2.6 if load==0 else .5); m.prism(rect(3.4,3.6),zd+hh+.1,zw,'rv_white2','rv_deckpaint',(-32.4,0)); wheelhouse(m,-32.2,4.4,zw,4.2,2.4,8+load,'rv_white'); mast(m,-34.2,zw+2.5,3.,1.4); navs(m,-31.,2.5,zw+1.9,(-41.4,0,zd+1.55)); boxes(m,[(-31.5,1.9,zw+2.75)],(.9,.3,.25),'rv_white2')
    m.prism(rect(1.4,1.4),zd+hh+.1,zd+hh+2.6,'rv_hullred','black',(-37.,-1.6)); rods(m,[(-37.2,-1.8,zd+hh+2.5),(-36.8,-1.4,zd+hh+2.5)],[(-37.3,-1.8,zd+hh+3.4),(-36.9,-1.4,zd+hh+3.3)],.12,'black',8)
    m.merge(launch(),xform((-37.3,2.1,zd+hh+.65),0.,.32)); rods(m,[(-38.6,3.2,zd+hh)],[(-38.6,3.2,zd+hh+2.6)],.07,'rv_yellow',6); rods(m,[(-38.6,3.2,zd+hh+2.6)],[(-36.2,2.4,zd+hh+3.1)],.06,'rv_yellow',6)
    boxes(m,[(-41,1.2,zd+.4),(-41,-1.4,zd+.3)],[(.9,1.2,.8),(1.,.9,.6)],'rv_white2'); zf=H.z(38.); _foredeck(m,H,38.4,H.z(38.4)); rods(m,[(37.,0,H.z(37))],[(37.,0,H.z(37)+4.2)],.09,'rv_white2',6); beads(m,[(37.12,0,H.z(37)+4.1)],.09,'rv_nav_w'); _anchor(m,H,39.9,2.5)
    for sg in(1,-1): E=np.array([(x,sg*(H.y(x)-.12),H.z(x)) for x in np.linspace(-27,36,30)]); rail(m,E,.95,3.2,'rv_white2',(.5,),.012,.014)
    beads(m,[(-28.3,2.2,zd+hh-.25),(-28.3,-2.2,zd+hh-.25)],.07,'lamp_warm'); m.light((-27.9,0,zd+hh-.3),(1,.62,.30),14,.15,rng=16); m.light((-40.4,0,zd+2.3),(1,.62,.30),5,.15,rng=9); beads(m,[(-40.3,0,zd+2.3)],.06,'lamp_warm'); crowd(m,[(-41.6,.2,zd+.02),(36.,1.5,H.z(36))],[2.,1.],77+load); return m
def _cont(m,p,r):
    c=f'rv_cont{r.integers(0,7)}'; L,W,Hh=6.06,2.44,2.59; boxes(m,[p],(L-.08,W-.08,Hh-.06),c); x,y,z=p; k=np.array([(a,b) for a in(-1,1) for b in(-1,1)])
    q=np.c_[x+k[:,0]*(L/2-.06),y+k[:,1]*(W/2-.05)]; bars(m,z3(q,z-Hh/2),z3(q,z+Hh/2),.12,.12,c)
    for s in(-1,1): e=y+s*(W/2-.02); bars(m,[(x-L/2,e,z+Hh/2-.05),(x-L/2,e,z-Hh/2+.08)],[(x+L/2,e,z+Hh/2-.05),(x+L/2,e,z-Hh/2+.08)],.08,.13,c); X=np.linspace(x-L/2+.3,x+L/2-.3,20); bars(m,np.c_[X,np.full(20,e-s*.02),np.full(20,z-Hh/2+.1)],np.c_[X,np.full(20,e-s*.02),np.full(20,z+Hh/2-.1)],.05,.13,c)
def launch():
    """12 m river launch / water taxi"""
    m=Mesh(); H=hull(m,12,3.5,.95,.6,.45,.05,1.5,.3,.45,.12,.86,1.6,2.6,bul=(.28,.18),mats=('rv_anti','rv_boot','rv_navy','rv_navy','rv_teak'),Ns=40,boot=.14,stripe='rv_white',stem=.02); strake(m,H,-.06,.05,'rv_white'); fenders(m,H,[-3.4,.2],(1,-1),.6,.09)
    P0=plan(-1.4,3.4,2.5,1.4,.15,.6,7); P1=P0.copy(); P1[:,0]-=.75*np.clip((P0[:,0]-1.6)/1.6,0,1); P1[:,1]*=.92; cabin(m,P0,P1,.95,2.65,1.05,.55,.18,'rv_white','rv_glass',3,False,'rv_wood',.06,'rv_ceil',0,False,False); slab(m,offs(P1,.12),2.75,.09,'rv_white','rv_white2','rv_white2'); boxes(m,[(.4,0,2.58)],(1.2,.12,.03),'rv_strip')
    boxes(m,[(-.6,.7,1.25),(-.6,-.7,1.25),(-3.6,.0,1.2),(-2.6,1.2,1.2),(-2.6,-1.2,1.2)],[(1.2,.5,.5),(1.2,.5,.5),(.6,2.4,.45),(1.6,.5,.45),(1.6,.5,.45)],'rv_wood'); C=[(x,s*1.25) for x in(-4.1,-1.5) for s in(-1,1)]; rods(m,z3(C,1.),z3(C,2.7),.03,'rv_steel',6); G=np.stack([np.c_[np.linspace(-4.4,-1.2,6),np.full(6,y),2.72+.18*(1-(y/1.4)**2)+0*np.linspace(0,1,6)] for y in np.linspace(-1.4,1.4,7)]); m.grid(G,'rv_cloth_t'); beads(m,[(-2.8,0,2.72)],.05,'rv_bulb'); m.light((-2.8,0,2.6),(1,.6,.3),3.,.1,rng=7)
    crowd(m,[(1.5,.35,.98)],[0.],2); crowd(m,[(-3.5,-.5,.95),(-3.5,.5,.95),(-2.6,1.2,.95)],[0.,0.,-1.57],3,True); rods(m,[(.6,0,2.75)],[(.4,0,3.9)],.03,'rv_steel',6); beads(m,[(.4,0,3.95)],.06,'rv_nav_w'); beads(m,[(2.0,1.12,2.45)],.05,'rv_nav_r'); beads(m,[(2.0,-1.12,2.45)],.05,'rv_nav_g'); beads(m,[(-5.7,0,1.5)],.05,'rv_nav_w'); a=np.array([(x,s*max(.05,H.y(x)-.1),H.z(x)+.05) for s in(1,) for x in np.linspace(2.6,5.6,6)]); b=(a*[1,-1,1])[::-1]; rail(m,np.r_[a,b],.55,.8,'rv_steel',(.5,),.012,.016); boxes(m,[(4.2,0,1.34)],(.6,.6,.06),'rv_wood'); return m
def _skiff(L=5.2,B=1.7,mat='rv_white',inn='rv_wood',D=.55):
    m=Mesh(); H=hull(m,L,B,D,.25,.22,.06,.7,.15,.35,.15,.75,1.5,2.4,bul=(0,0),mats=(mat,mat,mat,mat,inn),Ns=22,boot=.12,stem=.015); z=H.z(0.); boxes(m,[(x,0,z+.02) for x in(-1.4,.1,1.4)],(.26,B*.92,.05),'rv_teak'); a,b=seg(H.star+[0,0,.03]); rods(m,a,b,.035,'rv_wood',5); a,b=seg(H.port+[0,0,.03]); rods(m,a,b,.035,'rv_wood',5); return m
def _shell(L=9.,mat='rv_white'):
    m=Mesh(); x=np.linspace(-L/2,L/2,15); w=.28*np.sqrt(np.clip(1-(2*x/L)**2,0,1))+.01; t=np.arange(8)/8*2*np.pi; m.grid(np.stack([np.c_[x,w*np.cos(q),.13*np.sin(q)*(w/.29)**.5] for q in t]),mat,None,True,False,True,True); boxes(m,[(0,0,.10)],(1.6,.34,.08),'black'); return m
def rowdock():
    """floating rowing dock with shells, dinghies, oars and clutter; gangway up to z=4.2 at y=+13"""
    r=np.random.default_rng(3); m=Mesh(); boxes(m,[(0,0,.28)],(22,6.4,.34),'rv_wood'); X=np.arange(-10.95,11,.145); boxes(m,np.c_[X,np.zeros(len(X)),np.full(len(X),.47)],(.13,6.5,.05),'rv_teak'); boxes(m,[(x,y,.0) for x in np.arange(-9.5,10,3.1) for y in(-2.4,2.4)],(2.3,1.1,.62),'rv_rubber')
    P=[(x,y) for x in(-10,-3.3,3.3,10) for y in(-3.45,3.45)]; rods(m,z3(P,-1),z3(P,2.4),.14,'rv_galv',8); boxes(m,z3(P,.5),(.5,.5,.1),'rv_cast')
    # racks with shells
    for x in(-8.5,-3.2): bars(m,[(x,1.2,.5),(x,2.9,.5)],[(x,1.2,2.3),(x,2.9,2.3)],.08,.08,'rv_galv'); bars(m,[(x,.9,z) for z in(.95,1.55,2.15)],[(x,3.2,z) for z in(.95,1.55,2.15)],.06,.06,'rv_galv')
    for k,z in enumerate((1.12,1.72,2.32)):
        for j,y in enumerate((1.4,2.1,2.75)): 
            if r.random()<.85: m.merge(_shell(r.uniform(7.6,9.),['rv_white','rv_yellow','rv_hullred','rv_navy'][r.integers(0,4)]),xform((-5.8+r.uniform(-.4,.4),y,z)))
    for i,(x,y,a) in enumerate([(-6.5,-4.9,.05),(-.2,-4.8,3.2),(6.4,-4.9,-.06),(12.6,.8,1.5)]): m.merge(_skiff(5.2,1.7,['rv_white','rv_hullgrn','rv_white2','rv_navy'][i]),xform((x,y,.0),a)); rods(m,[(x,y+1.2,.55)] if i<3 else [(11,y,.5)],[(x,y+.7,.5)] if i<3 else [(11.8,y,.5)],.02,'rv_rope',4)
    m.merge(_skiff(4.6,1.6,'rv_hullred'),xform((4.6,1.6,1.05),.2,1.,np.pi)); boxes(m,[(3.2,1.4,.62),(6.,1.9,.62)],(.12,1.6,.28),'rv_teak'); a=np.c_[r.uniform(.4,1.4,7),np.full(7,2.95),np.full(7,.5)]; rods(m,a,a+np.c_[r.uniform(-.3,.3,7),np.full(7,.15),np.full(7,2.8)],.022,'rv_teak',5); boxes(m,a+np.c_[r.uniform(-.3,.3,7)*0,np.full(7,.14),np.full(7,2.6)],(.16,.03,.5),'rv_white')
    boxes(m,[(9.2,2.3,.85),(9.9,1.5,.72),(8.3,2.6,.75),(9.3,2.2,1.35)],[(1.1,.8,.7),(.7,.7,.45),(.6,.6,.5),(.7,.6,.35)],'rv_teak',[.1,.4,-.2,.3]); beads(m,[(7.4,2.5,.75),(7.9,2.1,.72),(7.1,1.9,.7)],[.26,.22,.2],'rv_orange')
    for x,y in((2.,-1.6),(8.4,-1.),(-9.6,-2.)): m.lathe([(.14,0),(.34,.04),(.36,.13),(.26,.2),(.001,.2)],'rv_rope',12,(x,y,.5))
    bars(m,[(8.,3.2,.55),(9.8,3.2,.55)],[(8.,13,4.2),(9.8,13,4.2)],.12,.3,'rv_galv'); t=np.linspace(0,1,40); boxes(m,np.c_[np.full(40,8.9),3.3+9.7*t,.66+3.6*t],(1.7,.2,.05),'rv_teak'); rail(m,np.array([(8.,3.3,.7),(8.,13,4.3)]),1.05,1.6,'rv_galv'); rail(m,np.array([(9.8,3.3,.7),(9.8,13,4.3)]),1.05,1.6,'rv_galv')
    for x in(-10.4,10.4): rods(m,[(x,-2.6,.5)],[(x,-2.6,3.4)],.05,'rv_cast',6); beads(m,[(x,-2.6,3.46)],.11,'lamp_warm'); m.light((x,-2.6,3.46),(1,.56,.24),12,.13,rng=18)
    crowd(m,[(-1.6,-1.2,.5),(-1.,-1.7,.5),(5.2,-.6,.5)],[.8,3.,1.2],8); return m
def pontoon():
    """ferry pier: 42 x 9 m floating pontoon (berth on -y), lit canopy, glazed waiting room, two gangways up to z=4.2 at y=+17"""
    r=np.random.default_rng(12); m=Mesh(); boxes(m,[(0,0,.25)],(42,9,1.5),'rv_hullblk'); boxes(m,[(0,0,1.02)],(42.2,9.2,.10),'rv_white2'); m.quad((-21,-4.5,1.08),(21,-4.5,1.08),(21,4.5,1.08),(-21,4.5,1.08),'rv_deckpaint'); boxes(m,[(0,-4.2,1.085)],(41.6,.18,.01),'rv_yellow')
    F0=Mesh(); t=np.arange(14)/14*2*np.pi; p=np.arange(6)/6*2*np.pi; F0.grid(np.stack([np.c_[(.45+.15*np.cos(q))*np.cos(t),np.full(14,.16*np.sin(q)),(.45+.15*np.cos(q))*np.sin(t)] for q in p]),'rv_rubber',None,True,True,True); put(m,F0,[(x,-4.68,.45,0) for x in np.arange(-20,20.5,2.5)])
    P=[(x,s*4.95) for x in(-19,19) for s in(-1,1)]+[(0,4.95)]; rods(m,z3(P,-2),z3(P,6.6),.36,'rv_galv',14); 
    for q in P: m.lathe([(.44,0),(.44,.25),(.02,.55)],'rv_white2',14,(*q,6.6)); boxes(m,[(q[0],q[1],1.1)],(1.1,1.0,.25),'rv_cast'); rods(m,[(*q,7.1)],[(*q,7.18)],.05,'rv_cast',5); beads(m,[(*q,7.25)] if q[1]<0 else [],.09,'rv_nav_g' if q[0]>0 else 'rv_nav_r')
    # canopy, asymmetric wing section
    y=np.array([-4.9,-3.6,-2.,0,2.,3.6,4.6]); zt=np.array([4.95,4.75,4.62,4.60,4.72,4.95,5.25]); xs=np.linspace(-17.5,17.5,2); sec=np.r_[np.c_[y,zt-.16-.12*np.cos(y/5*1.5)],np.c_[y,zt][::-1]]; sweepx(m,sec,xs,'rv_white'); X=np.arange(-16.4,16.5,2.05)
    for yy in(-3.,-.9,1.2,3.2): zz=np.interp(yy,y,zt-.16-.12*np.cos(y/5*1.5)); boxes(m,np.c_[X,np.full(len(X),yy),np.full(len(X),zz-.03)],(1.45,.14,.05),'rv_strip')
    zt_=lambda q:np.interp(q,y,zt); X=np.arange(-17.2,17.6,1.15) # standing seams, translucent ridge lights, lit front edge, roof units
    for q0,q1 in zip(y[:-1],y[1:]): bars(m,np.c_[X,np.full(len(X),q0),np.full(len(X),zt_(q0)+.03)],np.c_[X,np.full(len(X),q1),np.full(len(X),zt_(q1)+.03)],.05,.07,'rv_white2')
    boxes(m,[(q,-.75,zt_(-.75)+.03) for q in np.arange(-15.5,16,3.1)],(2.3,.85,.10),'emit_dim_warm'); boxes(m,[(q,-.75,zt_(-.75)+.01) for q in np.arange(-15.5,16,3.1)],(2.5,1.05,.12),'rv_white2'); boxes(m,[(q,-4.93,4.87) for q in np.arange(-16.2,17,3.6)],(3.3,.04,.05),'rv_strip'); boxes(m,[(9.,2.4,zt_(2.4)+.3),(-12.,2.2,zt_(2.2)+.22)],[(1.6,.9,.6),(1.,1.,.44)],'rv_galv')
    C=np.arange(-15.5,16,6.2); rods(m,[(x,1.1,1.08) for x in C],[(x,1.1,3.2) for x in C],.13,'rv_white',10)
    for dy in(-3.4,-1.3,1.6): rods(m,[(x,1.1,3.2) for x in C],[(x,1.1+dy,np.interp(1.1+dy,y,zt)-.3) for x in C],.07,'rv_white',8)
    W=plan(-9,5,4.2,.5,.5,.4,5)+[0,2.1]; cabin(m,W,W,1.08,3.75,1.6,.3,.3,'rv_white2','rv_glass',5,False,'rv_cast',.06,'rv_ceil',.5,True,False); boxes(m,[(x,2.6,1.5) for x in np.arange(-8,4.5,2.4)],(1.9,.5,.1),'rv_wood'); crowd(m,[(x,2.6,1.05) for x in np.arange(-8.4,4.5,1.1) if r.random()<.6],-1.57,50,True); crowd(m,np.c_[r.uniform(-16,16,22),r.uniform(-3.4,-.6,22),np.full(22,1.08)],r.uniform(0,6.3,22),51)
    boxes(m,[(x,-.2,1.6) for x in(7.5,8.7,9.9,11.1)],(.22,1.2,1.),'rv_steel'); boxes(m,[(7.5,-.2,2.2),(9.9,-.2,2.2)],(.18,.3,.18),'emit_dim_green'); boxes(m,[(13.4,1.2,2.)],(.9,.7,1.85),'rv_navy'); boxes(m,[(13.4,.84,2.2)],(.66,.02,1.1),'emit_dim_cool'); boxes(m,[(14.8,1.4,1.7)],(.5,.5,1.2),'rv_hullgrn')
    X=np.arange(-20.4,20.6,1.); e=[x for x in X if abs(x)>14.5]; 
    for a,b in((-20.8,-14),(-9,-2.),(3.,9.),(14.,20.8)): rail(m,np.array([(a,-4.3,1.08),(b,-4.3,1.08)]),1.05,1.4,'rv_white2',(.35,.7))
    rail(m,np.array([(-20.8,-4.3,1.08),(-20.8,4.3,1.08),(-14.6,4.3,1.08)]),1.05,1.4,'rv_white2'); rail(m,np.array([(20.8,-4.3,1.08),(20.8,4.3,1.08),(14.6,4.3,1.08)]),1.05,1.4,'rv_white2')
    for x in(-18,-11,11,18): rods(m,[(x-.25,-3.9,1.08),(x+.25,-3.9,1.08)],[(x-.25,-3.9,1.6),(x+.25,-3.9,1.6)],.12,'rv_cast',8)
    for x in(-12.6,12.6): # gangways: light trusses
        A=np.array([(x-1.2,4.2,1.15),(x+1.2,4.2,1.15)]); B=np.array([(x-1.2,17,4.2),(x+1.2,17,4.2)]); bars(m,A,B,.14,.22,'rv_white2'); bars(m,A+[0,0,1.15],B+[0,0,1.15],.10,.10,'rv_white2'); t=np.linspace(0,1,9)[:,None]
        for a,b in zip(A,B): L0=a+(b-a)*t; U=L0+[0,0,1.15]; rods(m,L0,U,.03,'rv_white2',5); rods(m,L0[:-1:2],U[1::2],.025,'rv_white2',5); rods(m,U[1:-1:2],L0[2::2],.025,'rv_white2',5); beads(m,(L0[1:-1:2]+U[1:-1:2])/2,.05,'rv_down')
        m.quad(tuple(A[0]+[0,0,.12]),tuple(A[1]+[0,0,.12]),tuple(B[1]+[0,0,.12]),tuple(B[0]+[0,0,.12]),'rv_deckpaint')
    for x in(-20.2,20.2): beads(m,[(x,-4.4,2.5)],.09,'rv_nav_w'); rods(m,[(x,-4.4,1.08)],[(x,-4.4,2.45)],.03,'rv_cast',5)
    for x in(-11.5,0,11.5): m.light((x,-1.6,4.0),(1,.62,.32),26,.5,rng=22)
    return m
# ---- bridges ---------------------------------------------------------------------------
def _lamp(h=9.,arm=2.2,mat='rv_cast'):
    """street lamp on a parapet, arm towards +y; light centre (0,arm,h)"""
    m=Mesh(); t=np.linspace(0,1,7); P=np.c_[np.zeros(7),arm*.86*(1-np.cos(t*np.pi/2)),h-1.7+1.75*np.sin(t*np.pi/2)]; rods(m,[(0,0,0)],[(0,0,h-1.7)],.10,mat,8,.065); m.tube(P,np.linspace(.065,.04,7),mat,6); m.lathe([(.17,0),(.17,.7),(.11,.85)],mat,8); boxes(m,[(0,arm*.95,h+.03)],(.26,.85,.10),mat); boxes(m,[(0,arm*.98,h-.035)],(.18,.55,.035),'lamp_warm'); beads(m,[(0,arm*.86,h-.07),(0,arm*1.08,h-.07)],.13,'lamp_warm'); return m
def _truss(m,T,B,mat,chord=.42,web=.26,alt=0):
    """planar truss between top nodes T and bottom nodes B (N,3)"""
    a,b=seg(T); bars(m,a,b,chord,chord*1.1,mat); a,b=seg(B); bars(m,a,b,chord,chord*1.1,mat); bars(m,B,T,web,web*.8,mat); n=len(T); i=np.arange(n-1); up=((i+alt)%2==0)[:,None]; bars(m,np.where(up,B[:-1],T[:-1]),np.where(up,T[1:],B[1:]),web*1.05,web*.8,mat); return m
def bridge_lanes(span=620,approach=200):
    """[(y, dir)] traffic lanes of bridge(): road surface z=26, |x| < span/2+approach"""
    return [(-10.2,1),(-6.8,1),(-3.4,1),(3.4,-1),(6.8,-1),(10.2,-1)]
def _road(m,X0,X1,Z,hw,lanes,mat='rv_road',walk=(13.6,16.4),walkmat='rv_girder'):
    m.quad((X0,-hw,Z),(X1,-hw,Z),(X1,hw,Z),(X0,hw,Z),mat,((X0,-hw),(X1,-hw),(X1,hw),(X0,hw)))
    for y in lanes: x=np.arange(X0+4,X1-4,12.); boxes(m,np.c_[x,np.full(len(x),y),np.full(len(x),Z+.006)],(4.,.15,.012),'road_paint')
    for y in(-hw+.35,hw-.35,-1.45,1.45): boxes(m,[((X0+X1)/2,y,Z+.006)],(X1-X0,.15,.012),'road_paint')
def _pylon(m,x0,H,lean,flip,hue,Zd=26.,cable_side=None):
    """asymmetric A: near-vertical blade leg on +y (or -y when flip), raking leg on the other side joining it at 0.74 H; returns f(z)->anchor point on the blade"""
    sg=-1 if flip else 1; k=H/150; X=lambda z:x0+lean*(z/H)**1.0*H
    def sec(c,a,b,z,ch=.8): p=np.array([[-a/2+ch,-b/2],[a/2-ch,-b/2],[a/2,-b/2+ch],[a/2,b/2-ch],[a/2-ch,b/2],[-a/2+ch,b/2],[-a/2,b/2-ch],[-a/2,-b/2+ch]]); return np.c_[p+c,np.full(8,z)]
    yb=lambda z:sg*(24.2-(z/H)**.92*21.2); zj=H*.74
    yl=lambda z:sg*(-24.2+(z/zj)**1.25*(24.2+sg*yb(zj)-1.2)); zs=np.r_[np.linspace(2.6,zj,15),np.linspace(zj,H,7)[1:]]; w=lambda z:(8.2-4.6*z/H)*k**.5; d=lambda z:(5.4-2.7*z/H)*k**.5
    R=[sec((X(z),yb(z)),w(z),d(z),z) for z in zs]; R[-1]=R[-1]+np.c_[np.zeros((8,2)),(R[-1][:,0]-X(H))*(1.1 if lean>0 else -1.1)+1.8]; m.loft(R[:4],'rv_pyl'); m.loft(R[3:],'rv_pyl',capmat='rv_pyl'); zl=np.linspace(2.6,zj+1.5,14); m.loft([sec((X(z),yl(z)),w(z)*.92,d(z)*.9,z) for z in zl],'rv_pyl',capmat='rv_pyl')
    # recessed grooves with a thin light slot high on the blade, facing the river on both sides
    for s in(-1,1):
        z=np.linspace(zj+4,H-3,9); P=np.array([(X(q)+s*(w(q)/2+.02),yb(q),q) for q in z]); a,b=seg(P); bars(m,a,b,.9,.14,'rv_cast'); a,b=seg(P+[s*.09,0,0]); bars(m,a,b,.13,.06,f'rv_anchor{hue}')
    # cross beams: below deck and a slim tie over the road
    for z,h,mt in((Zd-9.2,3.6,'rv_pyl'),(Zd+22*k,1.5,'rv_fascia')):
        y0,y1=sorted((yl(z),yb(z))); m.loft([np.array([(X(z)-w(z)*.36,y0,q),(X(z)+w(z)*.36,y0,q),(X(z)+w(z)*.36,y1,q),(X(z)-w(z)*.36,y1,q)]) for q in(z-h/2,z+h/2)],mt,capmat=mt); m.cap(np.array([(X(z)-w(z)*.36,y0),(X(z)+w(z)*.36,y0),(X(z)+w(z)*.36,y1),(X(z)-w(z)*.36,y1)]),z-h/2,mt,True)
    # pier foot: rounded cofferdam cap, stained base, timber fender ring, nav lights
    F0=rrect(17,64,8,8); m.prism(F0,-3,.9,'rv_concw',None,(x0,0)); m.prism(F0,.9,2.7,'rv_conc','rv_girder',(x0,0)); 
    for s in(-1,1): m.prism(rrect(12,13,2.5,4),2.7,4.4,'rv_conc','rv_girder',(X(3),s*23.8))
    Q=resamp(offs(F0,.35)+[x0,0],2.1,closed=True); rods(m,z3(Q,-1),z3(Q,2.3),.22,'rv_rubber',6); a,b=seg(z3(offs(F0,.5)+[x0,0],1.5),True); bars(m,a,b,.25,.4,'rv_hullblk'); rail(m,z3(offs(F0,-.5)+[x0,0],2.7),1.1,2.4,'rv_galv',(.5,),closed=True)
    for s in(-1,1): beads(m,[(x0+s*8.9,-25,3.9),(x0+s*8.9,25,3.9)],.22,'rv_nav_r' if s*x0>0 else 'rv_nav_w'); rods(m,[(x0+s*8.9,-24,2.3),(x0+s*8.9,24,2.3)],[(x0+s*8.9,-24,3.8),(x0+s*8.9,24,3.8)],.05,'rv_cast',5)
    # access: ladder cage, platforms, aviation beacons
    for z in(H*.5,H*.86): c=np.array([X(z),yb(z)]); P=rect(w(z)+2.4,d(z)+2.4)+c; m.prism(P,z,z+.18,'rv_cast','rv_cast'); rail(m,z3(offs(P,-.1),z+.18),1.1,1.4,'rv_galv',(.55,),closed=True)
    zt=H+4.8*abs(1)*k; c=(X(H),yb(H)); rods(m,[(*c,H)],[(*c,H+7*k)],.12,'rv_cast',6,.05); beads(m,[(*c,H+7*k)],.32,'beacon_red'); z=H*.5; beads(m,[(X(z)+s*(w(z)/2+1.),yb(z)+t*(d(z)/2+1.),z+1.4) for s in(-1,1) for t in(-1,1)],.2,'beacon_red')
    # uplights from the deck: cool to magenta wash, low
    for s in(-1,1):
        for yy in(yb,yl):
            for q in(1,-1): p=np.array([X(Zd)+q*(w(Zd)/2+3.2),yy(Zd)*1.0+0*s,Zd-1.2]); 
            p=np.array([X(Zd)+s*(w(Zd)/2+3.4),yy(Zd),Zd+1.2]); q=np.array([X(H*.7),yy(H*.62),H*.62]); m.light(p,HUE[hue],880*k,.25,q-p,20,rng=H*1.1); m.light(p*[1,1,0]+[0,0,21.],(1,.55,.26),120,.25,(x0-p[0]*1.,0,-18.),38,rng=34)
    return (lambda z:np.array([X(z),yb(z),z])),d
def bridge(span=620,approach=200):
    """asymmetric cable-stayed road bridge along x, deck z=26, 33 m wide, pylons 150 m (x=-0.306 span) and 118 m (x=+0.371 span)"""
    m=Mesh(); Zd=26.; xa,xb=-.306*span,.371*span; e=span/2; E=e+approach; W=16.5; lerpx=lambda x:np.clip((x-xa+90)/(xb-xa+150),0,1)
    fa,da=_pylon(m,xa,150,-.055,False,1); fb,db=_pylon(m,xb,118,.055,True,4)
    # ---- stays: one plane pair, single tubes, fanned
    mid=xa+(xb-xa)*.565; An=[]
    def fan(fp,d,x0,H,far,back,n,nb):
        for tgt,k,z0,z1,o in((far,n,.60,.955,1),(back,nb,.62,.965,-1)):
            t=np.linspace(0,1,k); xd=x0+np.sign(tgt-x0)*13+(tgt-x0-np.sign(tgt-x0)*13)*(t if o>0 else t**.85); zz=H*(z0+(z1-z0)*t**.8)
            for x,z in zip(xd,zz):
                for s in(-1,1): p=fp(z); An.append((x,s*14.9,Zd+.1,p[0]+np.sign(tgt-x0)*1.2,p[1]+s*d(z)*.42,p[2]))
    fan(fa,da,xa,150,mid-6,-e+4,18,16); fan(fb,db,xb,118,mid+6,e-4,14,13); An=np.array(An); A,B=An[:,:3],An[:,3:]; L=np.linalg.norm(B-A,axis=1); tt=[0,.05,.13,.27,.50,.75,1.]; pt=lambda t:A+(B-A)*t-np.c_[0*L,0*L,L*L*.00009*4*t*(1-t)]; hue=np.clip((lerpx(A[:,0])*6).astype(int),0,5)
    for i in range(6):
        h=hue==i
        if not h.any(): continue
        for j,(a,b) in enumerate(zip(tt[:-1],tt[1:])): rods(m,pt(a)[h],pt(b)[h],.125,f'rv_cbl{i}{min(j,4)}' if j<5 else 'rv_cable',6)
        d=_n(B-A)[h]; a=A[h]; rods(m,a-d*1.2,a+d*2.4,.21,'rv_fascia',8); rods(m,a+d*2.4,a+d*3.5,.225,f'rv_anchor{i}',8)
    # ---- steel deck, 6 m panels
    n=int(round(2*e/6)); X=np.linspace(-e,e,n+1); mid_=np.linspace(-e,e,2); zf=lambda x:0*x+Zd
    _road(m,-E,E,Zd,12.6,(-8.5,-5.1,5.1,8.5)); sweepx(m,[(-12.6,-.45),(12.6,-.45),(12.6,-.04),(-12.6,-.04)],mid_,'rv_fascia',zf)
    for s in(-1,1): # edge girder + walkway + nose fairing
        P=[(13.2,-1.5),(15.6,-1.45),(17.0,-.55),(16.75,.12),(12.6,.12),(12.6,-.5)]; P=P if s>0 else [(-a,b) for a,b in P[::-1]]; sweepx(m,P,X[::3],'rv_fascia',zf); bars(m,*seg(np.c_[mid_,[s*16.9]*2,[Zd-.62]*2]),.1,.28,'rv_cast')
        T=np.c_[X,np.full(n+1,s*12.2),np.full(n+1,Zd-1.55)]; Bm=T-[0,0,3.7]; _truss(m,T,Bm,'rv_truss',.44,.28); boxes(m,np.r_[Bm,T],(1.1,.5,.62),'rv_truss')
    bars(m,np.c_[X,np.full(n+1,-12.2),np.full(n+1,Zd-1.2)],np.c_[X,np.full(n+1,12.2),np.full(n+1,Zd-1.2)],.35,1.1,'rv_truss'); bars(m,np.c_[X,np.full(n+1,-12.2),np.full(n+1,Zd-5.25)],np.c_[X,np.full(n+1,12.2),np.full(n+1,Zd-5.25)],.3,.34,'rv_truss'); i=np.arange(n); s=np.where(i%2==0,1,-1); bars(m,np.c_[X[:-1],-12.2*s,np.full(n,Zd-5.25)],np.c_[X[1:],12.2*s,np.full(n,Zd-5.25)],.24,.24,'rv_truss')
    bars(m,[(-e,y,Zd-4.4) for y in(-6.5,6.8)],[(e,y,Zd-4.4) for y in(-6.5,6.8)],.5,.35,'rv_galv'); bars(m,[(-e,1.,Zd-4.9)],[(e,1.,Zd-4.9)],1.4,.12,'rv_galv')
    # ---- approach viaducts
    for sg in(-1,1):
        xs=np.linspace(e,E,11)*sg; xs=np.sort(xs); sec=[(-5.4,-3.0),(5.4,-3.0),(7.2,-.75),(16.6,-.42),(16.75,.12),(12.6,.12),(12.6,-.04),(-12.6,-.04),(-12.6,.12),(-16.75,.12),(-16.6,-.42),(-7.2,-.75)]; sweepx(m,sec,xs,'rv_conc',zf)
        for k in range(int(approach//40)+1):
            x=sg*(e+k*40-(2. if k==5 else 0)); big=k==0; R=lambda z,a,b:np.c_[rrect(a,b,min(a,b)*.3,4)+[x,0],np.full(20,z)]; a=4.2 if big else 2.7
            for yy in((-9.5,9.5) if big else (0,)):
                G=[R(z,p,q)+[0,yy,0] for z,p,q in((1.8,a,8.6 if big else 7.),(13,a*.86,7.2 if big else 5.6),(18.6,a*.9,7.6 if big else 6.6),(21.6,a*1.1,10 if big else 11.6),(22.9,a*1.1,10.4 if big else 12.2))]; m.loft(G,'rv_pyl' if big else 'rv_conc',True,False,'rv_girder')
            m.prism(rrect(8 if big else 6.5,32 if big else 13,2.6,5),-3,.8,'rv_concw',None,(x,0)); m.prism(rrect(8 if big else 6.5,32 if big else 13,2.6,5),.8,1.9,'rv_conc','rv_girder',(x,0))
            if big: bars(m,[(x,-12,21.6)],[(x,12,21.6)],3.4,2.2,'rv_pyl')
            boxes(m,[(x,s*4.4,22.96) for s in(-1,1)],(1.2,1.2,.24),'rv_cast'); rods(m,[(x+a*.4,-3.3,2)],[(x+a*.4,-3.3,22.5)],.13,'rv_galv',6)
    # ---- parapets, barriers, median
    for s in(-1,1):
        rail(m,np.array([(-E,s*16.5,Zd+.12),(E,s*16.5,Zd+.12)]),1.25,2.,'rv_galv',(.18,.34,.50,.66,.82),.016,.04)
        for y,h in((12.95,.95),(.55,.85)): X2=np.arange(-E+1,E,3.); bars(m,np.c_[X2,np.full(len(X2),s*y),np.full(len(X2),Zd)],np.c_[X2,np.full(len(X2),s*y),np.full(len(X2),Zd+h)],.14,.10,'rv_barrier'); bars(m,[(-E,s*(y-.1),Zd+h*.62),(-E,s*(y-.1),Zd+h)],[(E,s*(y-.1),Zd+h*.62),(E,s*(y-.1),Zd+h)],.08,.26,'rv_barrier')
    for x in(-e,e,-E+.3,E-.3): boxes(m,[(x,0,Zd+.01)],(.5,25,.02),'rv_cast')
    # ---- lamps every 30 m, both kerbs, staggered; one scene light per post
    lp=_lamp(9.5,2.6); k=int(E//30); X=np.arange(-k,k+1)*30.; X=X[np.abs(X)<E-3]
    put(m,lp,[(x,-13.4,Zd,0) for x in X]); put(m,lp,[(x+15,13.4,Zd,np.pi) for x in X if x+15<E-3])
    for x in X: m.light((x,-10.7,Zd+9.35),(1,.56,.25),210,.22,(0,.15,-1),76,rng=44)
    for x in X:
        if x+15<E-3: m.light((x+15,10.7,Zd+9.35),(1,.56,.25),210,.22,(0,-.15,-1),76,rng=44)
    # ---- navigation lights under the main span, sign gantries, maintenance traveller
    for y in(-17.2,17.2): beads(m,[(mid,y,Zd-1.9)],.26,'rv_nav_g'); beads(m,[(mid,y,Zd+q) for q in(-1.1,-.3)],.2,'rv_nav_w'); beads(m,[(mid-70,y,Zd-1.7),(mid+70,y,Zd-1.7)],.24,'rv_nav_r')
    for x,s in((-e-30,1),(e+30,-1)):
        ys=np.linspace(1.2,13.6,9)*(-s); T=np.c_[np.full(9,x),ys,np.full(9,Zd+8.1)]
        for dx in(-.4,.4): _truss(m,T+[dx,0,0],T+[dx,0,-1.1],'rv_galv',.10,.06)
        bars(m,[(x,ys[-1],Zd),(x,ys[0],Zd)],[(x,ys[-1],Zd+8),(x,ys[0],Zd+8)],.3,.3,'rv_galv'); boxes(m,[(x-s*.65,-s*y,Zd+7.4) for y in(4.6,9.6)],(.16,4.2,2.3),'rv_cast'); boxes(m,[(x-s*.75,-s*y,Zd+7.4) for y in(4.6,9.6)],(.04,4.0,2.1),'rv_navy'); boxes(m,[(x-s*.8,-s*(y+q),Zd+7.4) for y in(4.6,9.6) for q in(-1.2,.8)],(.03,.9,.9),'emit_dim_white' if s>0 else 'emit_dim_cool')
    bars(m,[(60,-13,Zd-6.4),(60,13,Zd-6.4)],[(68,-13,Zd-6.4),(68,13,Zd-6.4)],.2,.4,'rv_yellow'); boxes(m,[(64,0,Zd-6.5)],(7,26,.12),'rv_galv'); rail(m,z3(rect(7,26)+[64,0],Zd-6.4),1.1,2.,'rv_yellow',(.5,),closed=True); return m
def bridge_deco(span=520,approach=120):
    """older riveted steel bridge: three sickle-shaped arch trusses of falling size (big one at -x) on stone piers with stepped lantern towers; deck z=26, 21 m wide"""
    m=Mesh(); Zd=26.; e=span/2; W=9.2; E=e+approach
    def arch(xc,hs,rise,deep,N,z0,hang=True):
        t=np.linspace(-1,1,N+1); x=xc+t*hs; zb=z0+rise*(1-np.abs(t)**2.15); zt=zb+deep*(1-np.abs(t)**3.2)*(1-.10*np.abs(t))+1.2; 
        for s in(-1,1):
            T=np.c_[x,np.full(N+1,s*W*1.09),zt]; B=np.c_[x,np.full(N+1,s*W*1.09),zb]; c=deep/11; a,b=seg(T); bars(m,a,b,.95*c+.15,1.0*c+.1,'rv_iron'); a,b=seg(B); bars(m,a,b,1.05*c+.15,1.2*c+.1,'rv_iron'); bars(m,B,T,.5*c+.1,.5*c+.1,'rv_iron'); i=np.arange(N); up=(t[:-1]<-1e-6)[:,None]; bars(m,np.where(up,T[:-1],B[:-1]),np.where(up,B[1:],T[1:]),.45*c+.1,.42*c+.1,'rv_iron'); boxes(m,np.r_[T,B],(1.7*c+.3,.72*c+.2,1.6*c+.2),'rv_rivet')
            k=(zb>Zd+3)&(np.arange(N+1)>0)
            if hang: rods(m,B[k],np.c_[B[k][:,:2],np.full(k.sum(),Zd)],.085,'rv_iron',6); rods(m,B[k]+[.45,0,0],np.c_[B[k][:,:2]+[.45,0],np.full(k.sum(),Zd)],.085,'rv_iron',6)
            k=zb<Zd-3; bars(m,B[k],np.c_[B[k][:,:2],np.full(k.sum(),Zd-1.5)],.4,.4,'rv_iron')
            if deep>6: Q=resamp(T,3.4)+[0,0,.95*c+.25]; Q=Q[Q[:,2]>Zd+9]; beads(m,Q,.10,'rv_bulb')
        for P,o in((zt,.0),(zb,.0)): # lateral bracing between the planes, clear of the road
            k=(P>Zd+7.5)|(P<Zd-3); y=W*1.09; a=np.c_[x,np.full(N+1,-y),P][k]; b=np.c_[x,np.full(N+1,y),P][k]; bars(m,a,b,.45,.5,'rv_iron'); ok=k[:-1]&k[1:]; i=np.where(ok)[0]; s=np.where(i%2==0,1,-1); bars(m,np.c_[x[i],-y*s,P[i]],np.c_[x[i+1],y*s,P[i+1]],.3,.3,'rv_iron'); bars(m,np.c_[x[i],y*s,P[i]],np.c_[x[i+1],-y*s,P[i+1]],.3,.3,'rv_iron')
    # three sickle arches of falling size, like a stone skipping over the water
    q=(2*e-3*13.)/496.; SP=[232*q,158*q,106*q]; PR=[-e]; 
    for l in SP: PR.append(PR[-1]+l+13.)
    for (x0,l,rise,deep,N) in zip(PR,SP,(60,39,22.5),(12.,8.,5.),(26,20,14)): arch(x0+6.5+l/2,l/2,rise*(.4+.6*q),deep,N,10.5)
    # deck
    n=int(round(2*e/5)); X=np.linspace(-e,e,n+1); _road(m,-E,E,Zd,8.,(-4.,4.),walk=None)
    for s in(-1,1): bars(m,[(-e,s*8.3,Zd-1.)],[(e,s*8.3,Zd-1.)],.5,2.0,'rv_iron'); bars(m,[(-e,s*11.9,Zd-.25)],[(e,s*11.9,Zd-.25)],.2,.75,'rv_iron'); boxes(m,[(0,s*10.2,Zd+.05)],(2*e,3.3,.16),'rv_girder'); Q=np.c_[X[::1],np.full(n+1,s*8.6),np.full(n+1,Zd-1.3)]; bars(m,Q,np.c_[X,np.full(n+1,s*11.8),np.full(n+1,Zd-.3)],.16,.2,'rv_iron'); bars(m,np.c_[X,np.full(n+1,s*8.58),np.full(n+1,Zd-1.9)],np.c_[X,np.full(n+1,s*8.58),np.full(n+1,Zd-.1)],.12,.14,'rv_iron')
    bars(m,np.c_[X,np.full(n+1,-8.3),np.full(n+1,Zd-.9)],np.c_[X,np.full(n+1,8.3),np.full(n+1,Zd-.9)],.35,1.3,'rv_iron'); i=np.arange(n); s=np.where(i%2==0,1,-1); bars(m,np.c_[X[:-1],-8.3*s,np.full(n,Zd-1.7)],np.c_[X[1:],8.3*s,np.full(n,Zd-1.7)],.2,.2,'rv_iron')
    for s in(-1,1):
        X3=np.arange(-E+1,E,2.5); P=np.c_[X3,np.full(len(X3),s*11.8),np.full(len(X3),Zd+.1)]; bars(m,P,P+[0,0,1.25],.13,.13,'rv_iron'); bars(m,[(-E,s*11.8,Zd+q) for q in(.25,1.3)],[(E,s*11.8,Zd+q) for q in(.25,1.3)],.12,.1,'rv_iron'); a,b=P[:-1]+[0,0,.2],P[1:]+[0,0,1.2]; bars(m,a,b,.04,.05,'rv_iron'); bars(m,a*[1,1,0]+[0,0,Zd+1.3],b*[1,1,0]+[0,0,Zd+.3],.04,.05,'rv_iron')
    # stone piers with stepped lantern towers
    def tower(x,y,big,hk):
        w,d=(9.5,7.) if big else (6.5,5.5); hz=(lambda v:26+(v-26)*hk); Z=[(26,hz(31),1.0),(hz(31),hz(43 if big else 36),.86),(hz(43 if big else 36),hz(51 if big else 40),.70),(hz(51 if big else 40),hz(55 if big else 42.5),.54)]
        for z0,z1,k in Z:
            m.prism(rect(w*k,d*k),z0,z1,'rv_ashlar','rv_lime',(x,y)); m.prism(rect(w*k+.7,d*k+.7),z1-.75,z1-.05,'rv_lime','rv_lime',(x,y),bottom=True)
            if z1-z0>7: 
                for sx in(-1,1): boxes(m,[(x+sx*w*k*.36,y+q*d*k/2,(z0+z1)/2-.4) for q in(-1,1)],(w*k*.2,.5,z1-z0-1.),'rv_ashlar'); boxes(m,[(x+sx*w*k/2,y+q*d*k*.36,(z0+z1)/2-.4) for q in(-1,1)],(.5,d*k*.2,z1-z0-1.),'rv_ashlar')
        z=Z[-1][1]; k=.42; a,b=w*k,d*k; q=[(x+i*a/2,y+j*b/2) for i in(-1,1) for j in(-1,1)]; bars(m,z3(q,z),z3(q,z+3.6),.4,.4,'bronze'); m.prism(rect(a*.72,b*.72),z+.3,z+3.4,'emit_dim_warm',None,(x,y)); g=[(x+i*a*.38,y+j*b*.38) for i,j in((-1,-.3),(-1,.3),(1,-.3),(1,.3),(-.3,-1),(.3,-1),(-.3,1),(.3,1))]; bars(m,z3(g,z),z3(g,z+3.6),.09,.09,'bronze'); m.prism(rect(a+.8,b+.8),z+3.6,z+4.2,'rv_lime','rv_lime',(x,y),bottom=True); m.loft([np.c_[rect(a*s_,b*s_)+[x,y],np.full(4,zz)] for s_,zz in((1.,z+4.2),(.55,z+5.6),(.18,z+6.4))],'rv_rivet',capmat='rv_rivet'); rods(m,[(x,y,z+6.4)],[(x,y,z+9.4)],.09,'bronze',6,.03)
        if big: beads(m,[(x,y,z+9.5)],.22,'beacon_red')
    for x,big,hk in zip(PR,(1,1,1,0),(.86,1.,.72,.8)):
        if 1:
            s=1 if x>0 else -1
            L=(16,30) if big else (11,28); m.prism(rrect(*L,L[0]*.45,6),-3,.9,'rv_ashlar_d',None,(x,0)); m.prism(rrect(*L,L[0]*.45,6),.9,7,'rv_ashlar','rv_lime',(x,0)); m.prism(rrect(L[0]*.86,L[1]-2,L[0]*.32,6),7,22,'rv_ashlar','rv_lime',(x,0),scale_top=.95); m.prism(rect(L[0]*.9,L[1]+.5),22,Zd-.1,'rv_ashlar','rv_lime',(x,0)); m.prism(rect(L[0]*.98,L[1]+1.4),22,23,'rv_lime','rv_lime',(x,0),bottom=True)
            for y in(-1,1): 
                yy=y*(14.6 if big else 13.9); m.prism(rect(L[0]*.72,6.5),20.,Zd,'rv_ashlar','rv_lime',(x,yy-y*1.)); tower(x,yy,big,hk)
                for q in(-1,1): m.light((x+q*(L[0]*.5+1.5),yy+y*1.5,Zd+1.),(1,.56,.24),110 if big else 45,.2,(-q*.10,-y*.05,1),30,rng=38)
                beads(m,[(x+q*(L[0]*.5+.4),y*9,4.6) for q in(-1,1)],.2,'rv_nav_r' if s>0 else 'rv_nav_g')
    # stone arcade approaches
    for sg in(-1,1):
        n=max(1,int(round((approach-5)/23))); L=(approach-5)/n
        for k in range(n):
            x0=sg*(e+5)+sg*k*L; x1=x0+sg*L; a,b=min(x0,x1),max(x0,x1); r=(b-a)/2-2.; c=(a+b)/2; t=np.linspace(np.pi,0,17); P=np.r_[[(a,-2.)],[(c-r,-2.)],np.c_[c+r*np.cos(t),13.+r*.95*np.sin(t)],[(c+r,-2.)],[(b,-2.)],[(b,Zd-.12)],[(a,Zd-.12)]]
            tr=np.array(earclip(P)); 
            for y,fl in((-10.8,0),(10.8,1)): m.add(np.c_[P[:,0],np.full(len(P),y),P[:,1]],tr[:,::-1] if fl else tr,'rv_ashlar',P); Q=np.c_[c+(r+.5)*np.cos(t),np.full(17,y+(.12 if fl else -.12)),13+(r*.95+.5)*np.sin(t)]; aa,bb=seg(Q); bars(m,aa,bb,.3,1.0,'rv_lime')
            q=P[1:20]; m.grid(np.stack([np.c_[q[:,0],np.full(19,y),q[:,1]] for y in(-10.8,10.8)]),'rv_ashlar',np.stack([np.c_[np.full(19,y),np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]] for y in(-10.8,10.8)]).reshape(-1,2))
            boxes(m,[(b if sg>0 else a,y,12.5) for y in(-10.9,10.9)],(2.6,1.1,27),'rv_lime')
        boxes(m,[(sg*(e+approach/2),y*11.1,Zd-.25) for y in(-1,1)],(approach,1.7,.5),'rv_lime'); m.quad(*[(sg*(e+approach/2)+i*approach/2,j*11.8,Zd-.05) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],'rv_girder')
    # twin-globe lamps
    G=Mesh(); rods(G,[(0,0,0)],[(0,0,5.2)],.10,'rv_iron',8,.06); G.lathe([(.22,0),(.22,.5),(.10,.8)],'rv_iron',10); bars(G,[(0,-.75,5.)],[(0,.75,5.)],.07,.09,'rv_iron'); rods(G,[(0,s*.75,5.) for s in(-1,1)],[(0,s*.75,5.25) for s in(-1,1)],.05,'rv_iron',6); beads(G,[(0,-.75,5.45),(0,.75,5.45)],.2,'lamp_warm'); X=np.arange(-E+13,E-5,26.)
    for s in(-1,1): put(m,G,[(x,s*8.9,Zd+.1,0) for x in X]); 
    for i,x in enumerate(X): m.light((x,(-1)**i*8.9,Zd+5.9),(1,.52,.21),85,.3,rng=36)
    beads(m,[(PR[0]+6.5+SP[0]/2,y,Zd-1.9) for y in(-10.5,10.5)],.25,'rv_nav_g'); return m
# ---- embankments -----------------------------------------------------------------------
ZP=4.2
def _shrub(m,c,s,n,seed,mat='rv_leaf',size=.15):
    """leaf-card mound centred at c with half sizes s"""
    r=np.random.default_rng(seed); d=_n(r.normal(size=(n,3))); d[:,2]=np.abs(d[:,2]); p=d*(r.random((n,1))**.33)*(1+.22*np.sin(d[:,:1]*7+d[:,1:2]*5))*np.asarray(s)+np.asarray(c); a=_n(r.normal(size=(n,3))+d*.8); b=_n(np.cross(a,r.normal(size=(n,3)))); c2=np.cross(a,b); k=size*r.uniform(.6,1.3,(n,1)); V=np.stack([p-b*k,p+c2*k*.45,p+b*k,p-c2*k*.45],1).reshape(-1,3); i=np.arange(n)[:,None,None]*4; uv=np.repeat(r.random((n,2)),4,0); m.add(V,(i+np.array([(0,1,2),(0,2,3)])[None]).reshape(-1,3),mat,uv); return m
def _qlamp(h=5.6):
    m=Mesh(); m.lathe([(.26,0),(.26,.12),(.17,.3),(.12,.75),(.085,.9),(.065,h-.7),(.10,h-.62),(.05,h-.5)],'rv_cast',10); m.lathe([(.06,h-.5),(.17,h-.42),(.21,h),(.05,h+.02)],'lamp_warm',10); m.lathe([(.34,h-.02),(.30,h+.08),(.10,h+.26),(.02,h+.42)],'rv_cast',12); a=np.array([(np.cos(q)*.2,np.sin(q)*.2,0) for q in(.4,1.97,3.54,5.11)]); rods(m,a+[0,0,h-.5],a*1.25+[0,0,h+.02],.016,'rv_cast',4); return m
def _bench():
    m=Mesh(); boxes(m,[(0,y,.45) for y in(-.2,-.07,.06,.19)],(1.9,.11,.045),'rv_wood'); boxes(m,[(0,.30+.03*i,.62+.13*i) for i in range(3)],(1.9,.035,.10),'rv_wood'); bars(m,[(x,-.22,0) for x in(-.75,.75)],[(x,-.2,.43) for x in(-.75,.75)],.06,.08,'rv_cast'); bars(m,[(x,.24,0) for x in(-.75,.75)],[(x,.38,.95) for x in(-.75,.75)],.06,.08,'rv_cast'); bars(m,[(x,-.25,.42) for x in(-.75,.75)],[(x,.28,.42) for x in(-.75,.75)],.06,.06,'rv_cast'); return m
def quay(length=60,seed=0,steps=True):
    """city embankment along x. Wall water face at y=0 (slight batter), promenade z=4.2 from y=0 to y=+14"""
    r=np.random.default_rng(300+seed); m=Mesh(); L=length; e=L/2; U=lambda P,z:P
    m.quad((-e,-.42,-1.5),(e,-.42,-1.5),(e,-.30,.75),(-e,-.30,.75),'rv_qwet',((0,-1.5),(L,-1.5),(L,.75),(0,.75))); m.quad((-e,-.30,.75),(e,-.30,.75),(e,-.02,3.75),(-e,-.02,3.75),'rv_qwall',((0,.75),(L,.75),(L,3.75),(0,3.75)))
    sweepx(m,[(-.22,3.72),(.75,3.72),(.75,4.26),(-.22,4.26),(-.28,4.2),(-.28,3.8)],[-e,e],'rv_cope'); sweepx(m,[(-.42,1.95),(.1,1.95),(.1,2.22),(-.36,2.22)],[-e,e],'rv_cope')
    nb=max(1,int(round(L/10))); X=-e+(np.arange(nb)+.5)*L/nb; skip=(lambda x:steps and -7.5<x<7.5)
    for x in X: # buttresses, fender timbers, mooring rings, ladder, drain
        if not skip(x): m.box((x,-.38,1.2),(1.1,.75,5.2),'rv_qwall'); m.box((x,-.38,3.86),(1.3,.95,.24),'rv_cope')
        xx=x+L/nb*.5
        if xx<e-1 and not skip(xx): t=np.arange(12)/12*2*np.pi; Q=np.c_[xx+.24*np.cos(t),np.full(12,-.34),2.75+.24*np.sin(t)]; rods(m,*seg(Q,True),.035,'rv_cast',5); boxes(m,[(xx,-.22,3.0)],(.34,.16,.3),'rv_cast'); rods(m,[(xx-2.,-.36,-1.),(xx+2.,-.36,-1.)],[(xx-2.,-.22,3.5),(xx+2.,-.22,3.5)],.17,'rv_hullblk',7)
    x=-e+L*.12; rods(m,[(x-.24,-.5,-.6),(x+.24,-.5,-.6)],[(x-.24,-.32,4.9),(x+.24,-.32,4.9)],.03,'rv_galv',5); z=np.arange(-.3,4.2,.3); rods(m,np.c_[np.full(len(z),x-.24),np.full(len(z),-.48),z],np.c_[np.full(len(z),x+.24),np.full(len(z),-.48),z],.02,'rv_galv',4)
    # paving with granite bands
    m.quad((-e,.75,ZP),(e,.75,ZP),(e,14,ZP),(-e,14,ZP),'paver_small',((-e,.75),(e,.75),(e,14),(-e,14))); boxes(m,[(0,1.55,ZP+.004),(0,9.6,ZP+.004)],[(L,.5,.012),(L,.45,.012)],'rv_band'); n=max(1,int(round(L/7.5))); boxes(m,np.c_[-e+(np.arange(n)+.5)*L/n,np.full(n,5.6),np.full(n,ZP+.004)],(.45,7.6,.012),'rv_band'); boxes(m,[(0,13.8,ZP+.05)],(L,.4,.14),'rv_cope')
    # balustrade: stone posts, cast panels, bronze handrail (gap at the stairs)
    np_=max(2,int(round(L/3.))); PX=-e+np.arange(np_)*L/np_; gap=lambda x:steps and -1.6<x<1.6; k=[x for x in PX if not gap(x)]; boxes(m,[(x,.22,ZP+.58) for x in k],(.36,.36,1.05),'rv_lime'); boxes(m,[(x,.22,ZP+1.14) for x in k],(.46,.46,.09),'rv_lime'); s=L/np_
    for x in PX:
        if gap(x) or gap(x+s) or gap(x+s/2): continue
        a,b=x+.18,x+s-.18; q=np.arange(a+.13,b,.155); bars(m,[(a,.22,ZP+.18),(a,.22,ZP+.86)],[(b,.22,ZP+.18),(b,.22,ZP+.86)],.05,.05,'rv_cast'); bars(m,np.c_[q,np.full(len(q),.22),np.full(len(q),ZP+.18)],np.c_[q,np.full(len(q),.22),np.full(len(q),ZP+.86)],.022,.022,'rv_cast'); rods(m,[(a-.1,.22,ZP+1.06)],[(b+.1,.22,ZP+1.06)],.045,'bronze',6)
    # river stairs parallel to the wall with a low landing
    if steps:
        N=20; rise=(ZP-.55)/N; w=2.2; lx=5.6
        for sg in(-1,1): 
            x=sg*(1.4+(np.arange(N)+.5)*.30); zt=ZP-(np.arange(N)+1)*rise; boxes(m,np.c_[x,np.full(N,-w/2-.1),(zt-1.5)/2],np.c_[np.full(N,.302),np.full(N,w),zt+1.5],'rv_gran'); a=np.array([(sg*1.4,-w-.1,ZP),(sg*7.4,-w-.1,.55),(sg*9.6,-w-.1,.55)]); rail(m,a,1.0,1.2,'rv_cast',(.5,),.016,.03,topmat='bronze'); m.box((sg*8.5,-w/2-.1,-.5),(2.2,w,2.1),'rv_qwet',top='rv_gran'); rods(m,[(sg*9.4,-w+.05,.55)],[(sg*9.4,-w+.05,1.62)],.05,'rv_cast',6); beads(m,[(sg*9.4,-w+.05,1.68)],.075,'lamp_warm'); m.light((sg*9.4,-w+.05,1.68),(1,.54,.23),5.,.1,rng=9)
            P=np.array([(sg*1.4,-1.5),(sg*7.4,-1.5),(sg*7.4,.55),(sg*1.4,ZP-.08)]); m.add(np.c_[P[:,0],np.full(4,-w-.115),P[:,1]],[(0,1,2),(0,2,3)] if sg>0 else [(0,2,1),(0,3,2)],'rv_qwall',P); bars(m,[(sg*1.4,-w-.12,ZP-.05)],[(sg*7.4,-w-.12,.60)],.16,.24,'rv_lime')
        m.box((0,-w/2-.1,1.35),(2.8,w,5.7),'rv_qwall',top='rv_gran'); rail(m,np.array([(-1.4,-w-.1,ZP),(1.4,-w-.1,ZP)]),1.0,1.4,'rv_cast',(.33,.66),.016,.03,topmat='bronze'); boxes(m,[(x,-w-.12,.9) for x in(-1.2,1.2)],(.3,.3,2.6),'rv_hullblk')
    # bollard path lights, lamps
    n=max(1,int(round(L/6))); BX=-e+(np.arange(n)+.5)*L/n; b=Mesh(); b.lathe([(.11,0),(.10,.05),(.085,.62)],'rv_cast',10); b.lathe([(.075,.62),(.075,.76)],'lamp_warm',10); b.lathe([(.10,.76),(.10,.82),(.04,.87),(.001,.87)],'rv_cast',10); put(m,b,[(x,1.15,ZP,0) for x in BX if not gap(x)])
    for x in BX[::2]: m.light((x,1.45,ZP+.7),(1,.52,.21),4.5,.09,rng=8)
    n=max(1,int(round(L/20))); LX=-e+(np.arange(n)+.5)*L/n; put(m,_qlamp(),[(x,3.1,ZP,0) for x in LX])
    for x in LX: m.light((x,3.1,ZP+5.15),(1,.54,.23),75,.22,rng=26)
    # benches, planters with hedge and flowers, bins, back lamp row handled by the street module
    bn=_bench(); X=[x for x in np.r_[LX-3.4,LX+3.4] if abs(x)<e-1.5]; put(m,bn,[(x,3.0,ZP,0.) for x in X]); np2=max(1,int(round(L/15))); W=L/np2
    for i in range(np2):
        x=-e+(i+.5)*W; l=W-4.2; m.prism(rrect(l,2.3,.35,3),ZP,ZP+.52,'rv_gran',None,(x,11.6)); P=rrect(l-.36,1.94,.2,3)+[x,11.6]; O=rrect(l,2.3,.35,3)+[x,11.6]; m.grid(np.stack([z3(O,ZP+.52),z3(P,ZP+.52)]),'rv_cope',np.stack([O,P]).reshape(-1,2),False,True); m.cap(P,ZP+.44,'soil'); sd=seed*50+i
        for q in np.arange(-l/2+.7,l/2-.4,.95): _shrub(m,(x+q,11.7+r.uniform(-.1,.1),ZP+.42),(.62,.72,r.uniform(.5,.85)),170,sd*97+int(q*10)+500,'rv_leaf' if r.random()<.8 else 'rv_leaf2',.10)
        _shrub(m,(x,10.78,ZP+.46),(l/2-.4,.16,.22),240,sd+9000,'rv_flower' if i%2 else 'rv_leaf2',.06); boxes(m,[(x,10.35,ZP+.40)],(l-1.4,.42,.07),'rv_wood')
    m.lathe([(.26,0),(.26,.85),(.29,.9),(.2,.98)],'rv_cast',12,(-e+W-.1 if np2>1 else 0,10.6,ZP)); return m
_RK=None
def _rocks():
    global _RK
    if _RK is None:
        _RK=[]
        for i in range(12):
            r=np.random.default_rng(700+i); v=_IV; t=_IT; E={}; V=list(v); T=[]
            def md(a,b):
                k=(min(a,b),max(a,b))
                if k not in E: E[k]=len(V); V.append(_n(V[a]+V[b]))
                return E[k]
            for a,b,c in t: x,y,z=md(a,b),md(b,c),md(c,a); T+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]
            V=np.array(V); 
            for _ in range(9): n=_n(r.normal(size=3)); d=r.uniform(.55,.85); s=V@n; V=V-np.maximum(s-d,0)[:,None]*n
            V=V*r.uniform(.7,1.2,3)*[1,1,.75]; _RK.append((V,np.array(T)))
    return _RK
def quay_low(length=60,seed=0):
    """park edge: riprap slope from y=0 (water line region) up to grass, gravel path at z=4.2 between y=9 and y=12.5, module 14 m deep"""
    r=np.random.default_rng(400+seed); m=Mesh(); L=length; e=L/2; RK=_rocks()
    # ground profile: y -> z
    PY=np.array([-3.5,-1.,1.,3.2,4.4,6.,7.6,8.8,9.,12.5,12.7,14.]); PZ=np.array([-1.5,-.6,.5,1.75,2.35,3.05,3.7,4.12,4.18,4.2,4.2,4.2]); nx=int(L/1.5)+1; X=np.linspace(-e,e,nx); Y=np.concatenate([np.linspace(PY[i],PY[i+1],3)[:-1] for i in range(len(PY)-1)]+[PY[-1:]]); XX,YY=np.meshgrid(X,Y); ZZ=np.interp(YY,PY,PZ); w=np.clip((YY-3.6)/1.5,0,1)*np.clip((8.9-YY)/1.5,0,1); per=2*np.pi/L; ZZ=ZZ+w*(.13*np.sin(XX*per*5+YY)+.09*np.sin(XX*per*11-YY*1.7+seed))
    G=np.stack([XX,YY,ZZ],-1); j=int(np.searchsorted(Y,3.8)); k0=int(np.searchsorted(Y,8.99)); k1=int(np.searchsorted(Y,12.49)); m.grid(G[:j+1],'rv_rockw'); m.grid(G[j:k0+1],'rv_grass'); m.grid(G[k0:k1+1],'rv_path',np.stack([XX,YY],-1)[k0:k1+1].reshape(-1,2)); m.grid(G[k1:],'rv_grass'); bars(m,[(-e,8.95,4.17),(-e,12.6,4.19)],[(e,8.95,4.17),(e,12.6,4.19)],.12,.16,'rv_galv')
    zg=lambda y:np.interp(y,PY,PZ); n=int(L*17)
    for i in range(n):
        x=r.uniform(-e,e); u=r.random(); y=-2.6+6.8*u+r.normal(0,.12); s=r.uniform(.24,.62)*(1.2-.35*u) if r.random()<.80 else r.uniform(.65,1.05)*(1.1-.4*u); V,T=RK[r.integers(0,12)]; a=r.uniform(0,6.28); c,q=np.cos(a),np.sin(a); b=r.uniform(-.5,.5); Rm=np.array([[c,-q,0],[q,c,0],[0,0,1]])@np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); p=V@Rm.T*s+[x,y,zg(y)+s*.18]; m.add(p,T,'rv_rockw' if zg(y)<.35 else 'rv_rock')
    n=int(L*75); x=r.uniform(-e,e,n); y=np.where(r.random(n)<.55,3.9+np.abs(r.normal(0,.9,n)),np.where(r.random(n)<.6,8.6+r.normal(0,.2,n),13.2+r.normal(0,.35,n))); y=np.clip(y,3.4,13.9); y=np.where((y>8.85)&(y<12.75),8.7,y); z=zg(y)-.03 # tufts, five blades each
    h=r.uniform(.14,.42,n)*np.where(y<6,1.5,.8); P=np.c_[x,y,z]; B0=[];
    for b in range(5): a=r.uniform(0,6.28,n); d=np.c_[np.cos(a),np.sin(a),0*a]; o=np.c_[-d[:,1],d[:,0],0*a]*.016; q=P+d*r.uniform(0,.12,(n,1)); tip=q+d*(h*r.uniform(.2,.6,n))[:,None]+[0,0,1]*h[:,None]; B0.append(np.stack([q-o,q+o,tip],1))
    V=np.concatenate(B0).reshape(-1,3); N=len(V)//3; m.add(V,np.arange(3*N).reshape(-1,3),'rv_tuft',np.repeat(r.random((N,2)),3,0))
    for i in range(int(L/7)): _shrub(m,(r.uniform(-e+1,e-1),r.uniform(5.,7.4),0),(r.uniform(.6,1.2),r.uniform(.5,.9),r.uniform(.5,1.1)),220,seed*31+i,'rv_leaf' if i%3 else 'rv_leaf2',.12); m.V[-1][:,2]+=float(zg(np.mean(m.V[-1][:,1])))-.05
    # low rail, lamps, benches
    np_=int(round(L/2.5)); X=-e+(np.arange(np_)+.5)*L/np_; bars(m,np.c_[X,np.full(np_,8.55),np.full(np_,3.95)],np.c_[X,np.full(np_,8.55),np.full(np_,5.05)],.10,.10,'rv_wood',True); rods(m,[(-e,8.55,z) for z in(4.55,4.98)],[(e,8.55,z) for z in(4.55,4.98)],.03,'rv_galv',5); n=max(1,int(round(L/20))); LX=-e+(np.arange(n)+.5)*L/n; put(m,_qlamp(4.6),[(x,13.1,4.2,0) for x in LX]); put(m,_bench(),[(x+3.2,12.95,4.2,0) for x in LX])
    for x in LX: m.light((x,13.1,4.2+4.15),(1,.54,.23),48,.22,rng=22)
    return m
def buoy(kind=0):
    """channel buoy 3.6 m high, slightly heeled; 0 red can (red light), 1 green cone (green light)"""
    m=Mesh(); c=('rv_hullred','rv_hullgrn')[kind]; m.lathe([(.001,-.5),(.85,-.45),(1.02,0),(1.0,.35),(.35,.62),(.001,.64)],c,16); a=np.arange(4)*np.pi/2+.4; A=np.c_[.42*np.cos(a),.42*np.sin(a),np.full(4,.5)]; B=np.c_[.2*np.cos(a),.2*np.sin(a),np.full(4,2.7)]; rods(m,A,B,.035,c,5); Q=(A*.5+B*.5); rods(m,Q,np.roll(Q,-1,0),.025,c,4); rods(m,(A*.75+B*.25),np.roll(Q,-1,0),.02,c,4); m.lathe([(.30,1.75),(.30,2.45)] if kind==0 else [(.36,1.75),(.02,2.5)],c,12); m.lathe([(.001,2.68),(.24,2.7),(.24,2.76),(.001,2.78)],'rv_cast',10); m.lathe([(.09,2.78),(.10,3.0),(.03,3.08)],('rv_nav_r','rv_nav_g')[kind],8); boxes(m,[(0,-.3,2.35)],(.4,.04,.3),'rv_navy')
    o=Mesh(); o.merge(m,xform((0,0,0),0,1,.05,.07)); return o
def dolphin():
    """mooring dolphin: three raking steel piles with cap, tyre fenders and a small light, z -3..5.2"""
    m=Mesh(); a=np.arange(3)*2*np.pi/3+.5; A=np.c_[1.7*np.cos(a),1.7*np.sin(a),np.full(3,-3.)]; B=np.c_[.62*np.cos(a),.62*np.sin(a),np.full(3,4.6)]; rods(m,A,B,.30,'rv_hullblk',12); m.lathe([(1.15,3.7),(1.15,4.75),(.001,4.8)],'rv_conc',14); m.lathe([(.001,3.7),(1.15,3.7)],'rv_conc',14); rods(m,[(0,0,4.8)],[(0,0,5.9)],.05,'rv_cast',6); beads(m,[(0,0,5.98)],.09,'rv_nav_w'); m.lathe([(.16,4.8),(.12,4.9),(.12,5.2),(.2,5.24),(.001,5.3)],'rv_cast',10,(.5,.3,0)); t=np.arange(12)/12*2*np.pi; Q=np.c_[1.2*np.cos(t),1.2*np.sin(t),np.full(12,2.6)]; rods(m,*seg(Q,True),.13,'rv_rubber',6); rail(m,z3(ngon(8,1.05),4.78)[:6],.9,1.,'rv_galv',(.5,)); return m
def moored():
    """rafted small craft for quay walls and basins: two launches, three skiffs, one ferry-size work boat hull-to-hull, about 26 x 9 m, bow +x"""
    m=Mesh(); L=launch(); m.merge(L,xform((-6.2,.2,0),.03)); m.merge(L,xform((7.0,.6,0),-.04)); 
    for i,(x,y,a,c) in enumerate([(-9,-3.3,.12,'rv_hullgrn'),(-2.2,-3.0,-.08,'rv_white2'),(4.4,-3.1,.05,'rv_navy')]): m.merge(_skiff(5.2,1.7,c),xform((x,y,0),a))
    for a,b in(((-1.,1.7,1.2),(1.6,2.1,1.3)),((-9,1.9,1.),(-10,4.2,3.6)),((9,2.3,1.),(10.5,4.2,3.6)),((-8,-2.5,.6),(-7.5,-1.5,1.)),((3,-2.3,.6),(3.8,-1.2,1.))): t=np.linspace(0,1,8)[:,None]; P=np.array(a)+(np.array(b)-np.array(a))*t-[0,0,.5]*(t*(1-t)*4*.5); m.tube(P,.022,'rv_rope',5)
    return m
