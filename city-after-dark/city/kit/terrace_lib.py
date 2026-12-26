"""Props and vectorised helpers for terrace.py (interiors, planting, people, rooftop plant). Metres, Z up, base at z=0, front -y."""
from mesh import *; import mats as MT
from functools import lru_cache
RG=np.random.default_rng; M=MT.mat; A_=lambda *a:np.array(a,float)
# ---- materials ------------------------------------------------------------------------------
M('ter_bronze',col=(.034,.025,.018),rough=.34,metal=.7,vary=.4); M('ter_bronze_hi',col=(.105,.066,.036),rough=.30,metal=.9,vary=.3); M('ter_brass',col=(.62,.40,.16),rough=.25,metal=1.,vary=.1)
M('ter_spandrel',col=(.145,.130,.115),rough=.72,vary=.95); M('ter_glass',type='glass',col=(.84,.85,.82),f0=.055,vary=.022); M('ter_railglass',type='glass',col=(.64,.71,.69),f0=.085,vary=.012); M('ter_clear',type='glass',col=(.95,.96,.95),f0=.05)
M('ter_steel',col=(.30,.30,.31),rough=.28,metal=.9,vary=.25); M('ter_iron',col=(.035,.034,.035),rough=.5,metal=.4,vary=.4); M('ter_galv',col=(.34,.35,.36),rough=.48,metal=.75,vary=.5); M('ter_paintsteel',col=(.17,.18,.18),rough=.5,metal=.1,vary=.6)
for i,(c,r) in enumerate([((.060,.036,.022),.20),((.045,.028,.019),.15),((.078,.049,.031),.26),((.052,.036,.027),.13)]): M(f'ter_deck{i}',col=c,rough=r,f0=.045,vary=.6)
M('ter_wetstone',col=(.075,.072,.070),rough=.16,f0=.04,vary=.8); M('ter_stone2',type='stone',col=(.20,.185,.17),rough=.6,p=(1.25,.65)); M('ter_podium',col=(.10,.095,.09),rough=.6,vary=.8)
M('ter_wall_warm',col=(.23,.145,.085),rough=.8,vary=.25); M('ter_wall_plaster',col=(.29,.205,.13),rough=.85,vary=.4); M('ter_wall_green',col=(.05,.075,.055),rough=.7,vary=.2); M('ter_walnut',col=(.085,.045,.024),rough=.35,vary=.45); M('ter_oak',col=(.22,.125,.06),rough=.38,vary=.35); M('ter_ceiling',col=(.22,.175,.13),rough=.9,vary=.15)
M('ter_floor_in',col=(.10,.058,.032),rough=.16,vary=.5); M('ter_marble',col=(.42,.38,.33),rough=.12,vary=.35); M('ter_rug',col=(.12,.035,.03),rough=.95,vary=.6); M('ter_linen',col=(.62,.56,.47),rough=.9,vary=.1); M('ter_china',col=(.70,.68,.64),rough=.15); M('ter_leather',col=(.10,.042,.022),rough=.4,vary=.3); M('ter_velvet',col=(.03,.07,.065),rough=.9,vary=.3)
M('ter_sheer',type='leaf',col=(.50,.43,.34),rough=.9); M('ter_drape',type='leaf',col=(.20,.10,.055),rough=.9); M('ter_shade',type='leaf',col=(.62,.48,.32),rough=.9); M('ter_canvas',col=(.16,.145,.12),rough=.9,vary=.3); M('ter_cloth_w',type='leaf',col=(.55,.55,.56),rough=.9); M('ter_cloth_b',type='leaf',col=(.10,.17,.30),rough=.9); M('ter_cloth_r',type='leaf',col=(.38,.08,.06),rough=.9)
M('ter_leaf0',type='leaf',col=(.030,.062,.018),rough=.5); M('ter_leaf1',type='leaf',col=(.045,.075,.022),rough=.5); M('ter_leaf2',type='leaf',col=(.022,.045,.020),rough=.4); M('ter_leaf3',type='leaf',col=(.075,.085,.040),rough=.6); M('ter_grass',type='leaf',col=(.11,.105,.045),rough=.7); M('ter_flower',type='leaf',col=(.55,.42,.40),rough=.7); M('ter_bark',col=(.060,.043,.030),rough=.9,vary=.5); M('ter_soil',col=(.035,.025,.018),rough=.95,vary=.5); M('ter_corten',col=(.095,.045,.025),rough=.75,metal=.2,vary=.7); M('ter_planter',col=(.050,.050,.052),rough=.55,vary=.5)
W=(1,.56,.23); M('ter_globe',type='emit',ecol=(1,.57,.25),emit=8.,nee=True,p=(3,.55),wet=False); M('ter_bulb',type='emit',ecol=(1,.55,.21),emit=45.,nee=True,wet=False); M('ter_lantern',type='emit',ecol=(1,.57,.24),emit=7.,nee=True,wet=False); M('ter_candle',type='emit',ecol=(1,.45,.13),emit=22.,nee=True,wet=False); M('ter_cove',type='emit',ecol=(1,.55,.22),emit=3.4,wet=False); M('ter_glow',type='emit',ecol=(1,.55,.22),emit=1.15,wet=False); M('ter_glow_hi',type='emit',ecol=(1,.54,.21),emit=1.7,wet=False); M('ter_glow_cool',type='emit',ecol=(.75,.85,1.05),emit=1.1,wet=False); [M(f'ter_sky{i}',type='emit',ecol=c,emit=e,wet=False) for i,(c,e) in enumerate([((1,.60,.30),.85),((1,.64,.34),.55),((1,.57,.27),1.15),((.9,.75,.55),.28)])]; M('ter_red',type='emit',ecol=(1.3,.032,.070),emit=1.0,wet=False); M('ter_red_lo',type='emit',ecol=(1.2,.035,.07),emit=.55,wet=False); M('ter_sign_red',type='sign',ecol=(1.3,.05,.10),emit=4.,p=(11,0),wet=False); M('ter_sign_pale',type='sign',ecol=(1.2,.26,.25),emit=1.1,p=(23,1),wet=False)
for n,c in dict(black=(.014,.014,.016),navy=(.018,.022,.040),grey=(.07,.07,.075),white=(.52,.50,.47),red=(.20,.022,.022),beige=(.24,.18,.12),green=(.028,.05,.038)).items(): M('ter_cl_'+n,col=c,rough=.85,vary=.12)
for i,c in enumerate([(.42,.25,.17),(.28,.155,.095),(.12,.065,.042)]): M(f'ter_skin{i}',col=c,rough=.5)
for i,c in enumerate([(.012,.010,.009),(.045,.024,.013),(.10,.060,.030),(.085,.080,.076)]): M(f'ter_hair{i}',col=c,rough=.5)
for i,c in enumerate([(.03,.08,.03),(.10,.035,.012),(.20,.13,.04),(.03,.03,.035),(.35,.33,.30)]): M(f'ter_bottle{i}',col=c,rough=.08,f0=.06)
for i,c in enumerate([(.085,.022,.018),(.022,.032,.055),(.030,.045,.026),(.13,.095,.055),(.04,.027,.021),(.17,.15,.12)]): M(f'ter_book{i}',col=c,rough=.7)
# rooftop
M('ter_conc',col=(.24,.23,.215),rough=.85,vary=.85); M('ter_conc2',col=(.155,.15,.145),rough=.85,vary=.85); M('ter_conc3',col=(.33,.31,.28),rough=.85,vary=.8); M('ter_bitumen',type='asphalt',col=(.050,.050,.052),rough=.55,p=(0,0,0,0,.50,.30)); M('ter_gravel',type='asphalt',col=(.155,.145,.13),rough=.92,p=(0,0,0,0,.60,.35)); M('ter_membrane',col=(.20,.20,.195),rough=.55,vary=.9); M('ter_patch',col=(.030,.030,.032),rough=.5,vary=.6); M('ter_puddle',col=(.012,.012,.012),rough=.02,f0=.035,wet=False); M('ter_damp',col=(.030,.029,.028),rough=.14,f0=.04,vary=.5)
M('ter_brick',type='stone',col=(.20,.095,.062),rough=.88,p=(.24,.075)); M('ter_brick2',type='stone',col=(.24,.17,.12),rough=.88,p=(.24,.075)); M('ter_wood_old',col=(.115,.085,.060),rough=.85,vary=.8); M('ter_rust',col=(.14,.062,.032),rough=.8,metal=.2,vary=.8); M('ter_acwhite',col=(.27,.26,.235),rough=.55,vary=.85); M('ter_grp',col=(.30,.33,.33),rough=.5,vary=.5); M('ter_tarp',col=(.05,.10,.17),rough=.6,vary=.4); M('ter_pvc',col=(.42,.41,.38),rough=.45,vary=.5); M('ter_terracotta',col=(.28,.115,.06),rough=.85,vary=.4); M('ter_net',type='leaf',col=(.05,.10,.07),rough=.9)
# ---- vector helpers ---------------------------------------------------------------------------
def nz(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def frz(m): v,n,uv,t,mm=m.arrays(); m.V=[v];m.N=[n];m.UV=[uv];m.T=[t.astype(np.int64)];m.M=[mm]; return m
def stamp(m,o,X):
    """many transformed copies of mesh o; X list of 4x4"""
    X=np.asarray(X,float).reshape(-1,4,4)
    if not len(X): return m
    v,n,uv,t,mi=o.arrays(); R=X[:,:3,:3]; p=X[:,:3,3]; K=len(X); V=np.einsum('nij,vj->nvi',R,v)+p[:,None]; NN=np.einsum('nji,vj->nvi',np.linalg.inv(R),n); l=np.linalg.norm(NN,axis=2,keepdims=True); NN=np.where(l>1e-8,NN/np.maximum(l,1e-8),0)
    mp=np.array([m.mid(x) for x in o.mats],np.int32); m.V.append(V.reshape(-1,3).astype(F));m.N.append(NN.reshape(-1,3).astype(F));m.UV.append(np.tile(uv,(K,1)));m.T.append((t.astype(np.int64)[None]+(np.arange(K)*len(v))[:,None,None]).reshape(-1,3)+m.nv);m.M.append(np.tile(mp[mi],K));m.nv+=K*len(v)
    for x in X:
        for L in o.lights: m.lights.append(dict(L,p=(x[:3,:3]@L['p']+x[:3,3]).astype(F),d=nz(x[:3,:3]@L['d']).astype(F)))
    return m
def _fr(A,B):
    A=np.asarray(A,float).reshape(-1,3);B=np.asarray(B,float).reshape(-1,3); A,B=np.broadcast_arrays(A,B); T=nz(B-A); up=np.where(np.abs(T[:,2:])<.95,A_(0,0,1),A_(1,0,0)); x=nz(np.cross(up,T)); return A,B,T,x,np.cross(T,x)
def rods(m,A,B,r,mat,k=6,r2=None):
    """N cylinders A->B, smooth"""
    A,B,T,x,y=_fr(A,B); N=len(A); r=np.broadcast_to(np.asarray(r,float),(N,))[:,None,None]; q=r if r2 is None else np.broadcast_to(np.asarray(r2,float),(N,))[:,None,None]; a=np.arange(k)/k*2*np.pi; d=np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]
    V=np.concatenate([A[:,None]+r*d,B[:,None]+q*d],1); i=np.arange(k);j=(i+1)%k; t=np.r_[np.c_[i,j,j+k],np.c_[i,j+k,i+k]]; t=(t[None]+(np.arange(N)*2*k)[:,None,None]).reshape(-1,3); return m.add(V.reshape(-1,3),t,mat,None,np.concatenate([d,d],1).reshape(-1,3))
_BT=np.array([(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(4,5,6),(4,6,7),(3,2,1),(3,1,0)])
def bars(m,A,B,w,h,mat,ends=True):
    """N rectangular bars A->B; w sideways, h up"""
    A,B,T,x,y=_fr(A,B); N=len(A); w=np.broadcast_to(np.asarray(w,float),(N,))[:,None]/2;h=np.broadcast_to(np.asarray(h,float),(N,))[:,None]/2; c=[-x*w-y*h,x*w-y*h,x*w+y*h,-x*w+y*h]; V=np.stack([A+q for q in c]+[B+q for q in c],1); return m.add(V.reshape(-1,3),((_BT if ends else _BT[:8])[None]+(np.arange(N)*8)[:,None,None]).reshape(-1,3),mat)
def boxes(m,C,S,mat,rot=0.):
    C=np.asarray(C,float).reshape(-1,3); N=len(C); S=np.broadcast_to(np.asarray(S,float),(N,3))/2; r=np.broadcast_to(np.asarray(rot,float),(N,)); c,s=np.cos(r)[:,None],np.sin(r)[:,None]; q=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float); l=q[None]*S[:,None]; V=np.stack([l[...,0]*c-l[...,1]*s,l[...,0]*s+l[...,1]*c,l[...,2]],-1)+C[:,None]; uv=np.stack([V[...,0]+V[...,1],V[...,2]],-1)
    return m.add(V.reshape(-1,3),(_BT[None]+(np.arange(N)*8)[:,None,None]).reshape(-1,3),mat,uv.reshape(-1,2))
@lru_cache(None)
def ico(sub):
    p=(1+5**.5)/2; v=[(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)]; t=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; v=[np.array(q)/np.linalg.norm(q) for q in v]
    for _ in range(sub):
        c={};o=[]
        def md(a,b):
            k=(min(a,b),max(a,b))
            if k not in c: q=v[a]+v[b]; v.append(q/np.linalg.norm(q)); c[k]=len(v)-1
            return c[k]
        for a,b,d in t: x,y,z=md(a,b),md(b,d),md(d,a); o+=[(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
        t=o
    return np.array(v),np.array(t)
def balls(m,P,R,mat,sub=1):
    v,t=ico(sub); P=np.asarray(P,float).reshape(-1,3); N=len(P); R=np.asarray(R,float); R=np.broadcast_to(R.reshape(-1,1) if R.ndim==1 and R.shape!=(3,) else R,(N,3)); V=P[:,None]+R[:,None]*v[None]; n=nz(v[None]/R[:,None]); return m.add(V.reshape(-1,3),(t[None]+(np.arange(N)*len(v))[:,None,None]).reshape(-1,3),mat,None,n.reshape(-1,3))
def softbox(m,c,size,r,mat,rot=0.,k=3):
    """box with rounded edges, smooth"""
    a,b,h=size; r=min(r,min(size)*.49); rings=[]
    for q in np.linspace(0,np.pi/2,k+1): rings.append((r-r*np.sin(q),r-r*np.cos(q)))
    pr=[(i,-h/2+z) for i,z in rings]+[(i,h/2-z) for i,z in rings[::-1]]; cs,sn=np.cos(rot),np.sin(rot); G=[]
    for i,z in pr: P=rrect(a-2*i,b-2*i,max(r-i*.6,.004),k); G.append(np.c_[P[:,0]*cs-P[:,1]*sn+c[0],P[:,0]*sn+P[:,1]*cs+c[1],np.full(len(P),z+c[2])])
    G=np.stack(G); m.grid(G,mat,None,True,True)
    for g,f in((G[0],-1),(G[-1],1)): K=len(g); m.add(np.r_[g,[g.mean(0)]],[(i,(i+1)%K,K) for i in range(K)],mat)
    return m
class Path:
    """2D polyline with outward normals, parameterised by length"""
    def __init__(s,p,n): s.p=np.asarray(p,float); s.n=nz(np.asarray(n,float)); s.s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.p,axis=0),axis=1))]; s.L=s.s[-1]
    def at(s,q,off=0.): q=np.atleast_1d(np.asarray(q,float)); n=s.nr(q); return np.c_[np.interp(q,s.s,s.p[:,0]),np.interp(q,s.s,s.p[:,1])]+n*off
    def nr(s,q): q=np.atleast_1d(np.asarray(q,float)); return nz(np.c_[np.interp(q,s.s,s.n[:,0]),np.interp(q,s.s,s.n[:,1])])
    def ang(s,q): n=s.nr(q); return np.arctan2(n[:,0],-n[:,1])   # rotation so that local -y = outward normal
    def samp(s,a=0.,b=None):
        b=s.L if b is None else b; k=s.s[(s.s>a+1e-4)&(s.s<b-1e-4)]; return np.r_[a,k,b]
    @staticmethod
    def corner(x0,y0,x1,y1,r,k=20):
        """along y=y0 from x0 to x1, rounded corner, then up along x=x1 to y1"""
        a=np.linspace(0,np.pi/2,k+1); n=np.c_[np.sin(a),-np.cos(a)]; c=A_(x1-r,y0+r); return Path(np.r_[[(x0,y0)],c+r*n,[(x1,y1)]],np.r_[[(0,-1)],n,[(1,0)]])
def band(m,P,a,b,o0,o1,z0,z1,mat,ends=True):
    """rectangular section (offsets o0..o1, heights z0..z1) swept along path"""
    q=P.samp(a,b); I=P.at(q,o0);O=P.at(q,o1); K=len(q); rg=[(O,z0),(O,z1),(I,z1),(I,z0)]
    for i in range(4):
        (p,za),(r,zb)=rg[i],rg[(i+1)%4]; v=np.stack([np.c_[p[:-1],np.full(K-1,za)],np.c_[p[1:],np.full(K-1,za)],np.c_[r[1:],np.full(K-1,zb)],np.c_[r[:-1],np.full(K-1,zb)]],1).reshape(-1,3); w=(z1-z0) if i%2==0 else abs(o1-o0); uv=np.stack([np.c_[q[:-1],np.full(K-1,za)],np.c_[q[1:],np.full(K-1,za)],np.c_[q[1:],np.full(K-1,za+w)],np.c_[q[:-1],np.full(K-1,za+w)]],1).reshape(-1,2); k=np.arange(K-1)*4; m.add(v,np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1).reshape(-1,3),mat,uv)
    if ends:
        for e in(0,-1): m.quad((*I[e],z0),(*O[e],z0),(*O[e],z1),(*I[e],z1),mat)
    return m
def sweep(m,P,a,b,off,z,r,mat,k=8): q=P.samp(a,b); return m.tube(np.c_[P.at(q,off),np.full(len(q),z)],r,mat,k)
# ---- planting ------------------------------------------------------------------------------------
LV=('ter_leaf0','ter_leaf1','ter_leaf2')
def leaves(m,P,D,L,W_,mat,g,fold=.22,droop=.12):
    N=len(P); D=nz(D); L=np.broadcast_to(L,(N,))[:,None]; W_=np.broadcast_to(W_,(N,))[:,None]; s=nz(np.cross(D,A_(0,0,1)+g.normal(0,.55,(N,3)))); u=np.cross(s,D); mid=P+D*L*.45; V=np.stack([P,mid+s*W_/2+u*fold*W_,P+D*L-u*droop*L,mid-s*W_/2+u*fold*W_],1); uv=np.repeat(g.random((N,2)),4,0); b=np.arange(N)*4; t=np.r_[np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]]; return m.add(V.reshape(-1,3),t,mat,uv)
def shrub(m,g,c,rad,n,size=.08,mat=None,nb=None,twigs=True,asp=.48):
    """leafy mass around c (centre); rad = 3 radii"""
    c=np.asarray(c,float); rad=np.broadcast_to(np.asarray(rad,float),(3,)); nb=nb or int(g.integers(9,15)); d=nz(g.normal(0,1,(nb,3))*A_(1,1,.8)+A_(0,0,.25)); bc=c+d*rad*g.uniform(.35,.80,(nb,1)); br=rad*g.uniform(.28,.52,(nb,1)); k=g.integers(0,nb,n); u=nz(g.normal(0,1,(n,3))); P=bc[k]+u*br[k]*g.uniform(.45,1.08,(n,1)); D=u*.8+g.normal(0,.55,(n,3))+A_(0,0,.18); f=g.random(n)
    for i,mt in enumerate((mat,) if mat else LV):
        q=np.ones(n,bool) if mat else (k%3==i)^(f<.12)
        if q.any(): s=size*g.uniform(.65,1.35,q.sum()); leaves(m,P[q],D[q],s,s*asp,mt,g)
    if twigs: b=c-A_(0,0,rad[2]*.9); rods(m,np.repeat(b[None],nb,0),bc,.012,'ter_bark',4,.005); e=bc[k[:nb*5]]; rods(m,e,P[:nb*5],.005,'ter_bark',3,.002)
    return m
def tree(m,g,b,h,r,n,size=.075,mat=None,trunk=.05,lean=.12,flat=.8):
    b=np.asarray(b,float); t=np.linspace(0,1,7); top=b+A_(g.normal(0,lean),g.normal(0,lean),h-r*flat*.9); w=np.cumsum(g.normal(0,.035,(7,3))*A_(1,1,0),0)*h*.35; w-=w[0]; P=b+(top-b)*t[:,None]+w; m.tube(P,trunk*np.linspace(1.15,.55,7),'ter_bark',7); c=P[-1]+A_(0,0,r*.25); nb=int(g.integers(11,17)); d=nz(g.normal(0,1,(nb,3))*A_(1,1,.75)+A_(0,0,.3)); e=c+d*A_(r*g.uniform(.8,1.25),r*g.uniform(.8,1.25),r*flat*g.uniform(.9,1.3))*g.uniform(.25,1.12,(nb,1)); s=P[g.integers(4,7,nb)]; mid=(s+e)/2+g.normal(0,.05*r,(nb,3))-A_(0,0,.05*r); rods(m,s,mid,trunk*.42,'ter_bark',5,trunk*.28); rods(m,mid,e,trunk*.28,'ter_bark',4,trunk*.1)
    k=g.integers(0,nb,n); u=nz(g.normal(0,1,(n,3))); br=r*g.uniform(.16,.52,(nb,1)); Q=e[k]+u*br[k]*A_(1,1,.8)*g.uniform(.3,1.1,(n,1)); D=u*.7+g.normal(0,.6,(n,3))
    for i,mt in enumerate((mat,) if mat else LV):
        q=np.ones(n,bool) if mat else (k%3==i); s_=size*g.uniform(.6,1.35,q.sum()); leaves(m,Q[q],D[q],s_,s_*.45,mt,g)
    return m
def grass(m,g,P,h,n,mat='ter_grass',w=.012,spread=.08,bend=.5):
    """n blades around each root in P"""
    P=np.repeat(np.asarray(P,float).reshape(-1,3),n,0); N=len(P); P=P+np.c_[g.normal(0,spread,(N,2)),np.zeros(N)]; a=g.uniform(0,2*np.pi,N); d=np.c_[np.cos(a),np.sin(a),np.zeros(N)]; s=np.c_[-np.sin(a),np.cos(a),np.zeros(N)]; H=h*g.uniform(.55,1.2,N)[:,None]; B=H*bend*g.uniform(.2,1.3,N)[:,None]; V=[]
    for q,ww in((0,1.),(.4,.9),(.75,.6)): c=P+A_(0,0,1)*H*(q-.18*q*q)+d*B*q*q; V+= [c-s*w*ww/2,c+s*w*ww/2]
    V.append(P+A_(0,0,1)*H*.82+d*B); V=np.stack(V,1); t=np.array([(0,1,3),(0,3,2),(2,3,5),(2,5,4),(4,5,6)]); return m.add(V.reshape(-1,3),(t[None]+(np.arange(N)*7)[:,None,None]).reshape(-1,3),mat,np.repeat(g.random((N,2)),7,0))
def fronds(m,g,c,n,L,W_,mat='ter_leaf2',up=.9,z0=.0,seg=7,stalk=.42):
    """big arching blades on stalks (strelitzia, banana)"""
    c=np.asarray(c,float)
    for i in range(n):
        a=i*2.399+g.normal(0,.3); el=np.radians(g.uniform(48,84)); l=L*g.uniform(.65,1.15); d=A_(np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)); o=A_(np.cos(a),np.sin(a),0); q=np.linspace(0,1,seg+3); C=c+A_(0,0,z0)+d*l*q[:,None]+(o*.30-A_(0,0,.42))*l*(q**2.6)[:,None]; ns=3; rods(m,C[:ns],C[1:ns+1],.012,'ter_leaf1',5); B=C[ns:]; T=nz(np.gradient(B,axis=0)); s=nz(np.cross(T,A_(0,0,1)+o*.02)); u=np.cross(s,T); w=np.sin(np.clip(np.linspace(.12,1,len(B)),0,1)*np.pi)**.6*W_*.5*g.uniform(.8,1.15); G=np.stack([B-s*w[:,None]+u*w[:,None]*.35,B,B+s*w[:,None]+u*w[:,None]*.35],1); m.grid(G,mat,np.tile(g.random(2),(G.shape[0]*3,1)),True)
    return m
def palm(m,g,c,n,L,mat='ter_leaf0',nl=26,z0=0.):
    """feathered fronds: silhouettes of kentia palms / ferns"""
    c=np.asarray(c,float)+A_(0,0,z0)
    for i in range(n):
        a=i*2.399+g.normal(0,.25); el=np.radians(g.uniform(35,82)); l=L*g.uniform(.7,1.1); o=A_(np.cos(a),np.sin(a),0); q=np.linspace(0,1,nl); C=c+(o*np.cos(el)+A_(0,0,np.sin(el)))*l*q[:,None]+(o*.18-A_(0,0,.55))*l*(q**2.3)[:,None]; rods(m,C[:-1:3],C[1::3] if len(C[1::3])==len(C[:-1:3]) else C[3::3],.006,'ter_leaf1',4) if False else m.tube(C[::3],np.linspace(.010,.003,len(C[::3])),'ter_leaf1',4,False); T=nz(np.gradient(C,axis=0)); s=nz(np.cross(T,A_(0,0,1))); k=q>.22; w=np.sin(np.clip((q[k]-.15)/.9,0,1)*np.pi)**.5*l*.24
        for sg in(-1,1): D=s[k]*sg+T[k]*.55-A_(0,0,.28)+g.normal(0,.06,(k.sum(),3)); leaves(m,C[k],D,w,l*.032+.012,mat,g,.1,.15)
    return m
def planter(m,c,size,mat='ter_planter',rot=0.):
    x,y,z=c; a,b,h=size; m.box((x,y,z+h/2),(a,b,h),mat,rot,None); boxes(m,[(x,y,z+h-.02)],(a+.05,b+.05,.05),mat,rot); boxes(m,[(x,y,z+h+.004)],(a-.08,b-.08,.02),'ter_soil',rot); return m
def pot(m,c,r,h,mat='ter_planter'):
    m.lathe([(r*.62,0),(r*.66,.02),(r*.95,h*.8),(r,h*.86),(r,h),(r*.9,h),(r*.88,h-.05),(.01,h-.05)],mat,16,c); return m
# ---- people -----------------------------------------------------------------------------------------
def person(seed=0,pose='stand',cloth=None):
    """clothed figure facing -y. pose: stand, talk, glass, lean (arms on a 1.1 m rail), sit (seat .46), waiter"""
    g=RG(seed+1000); m=Mesh(); fem=g.random()<.5; s=(g.uniform(1.58,1.74) if fem else g.uniform(1.70,1.88))/1.75; top=cloth or 'ter_cl_'+str(g.choice(['black','black','navy','grey','white','red','beige','green'],p=[.27,.15,.17,.13,.09,.05,.08,.06])); bot='ter_cl_'+str(g.choice(['black','navy','grey'],p=[.6,.25,.15])); skin=f'ter_skin{g.integers(0,3)}'; hair=f'ter_hair{g.choice(4,p=[.5,.3,.13,.07])}'; sit=pose=='sit'; hz=.54 if sit else .92; dress=fem and not sit and g.random()<.5; lean=.10 if sit else(.22 if pose=='lean' else g.normal(.0,.03)); tw=g.normal(0,.12)
    cor=lambda z:A_(0,-lean*max(z,0)**1.2*1.2,0)
    rg=[(-.12 if sit else -.21,.176,.128),(-.05,.180,.128),(.08,.164,.116),(.20,.148,.106),(.33,.168,.122),(.44,.188,.116),(.500,.172,.098),(.535,.112,.080),(.565,.066,.064),(.64,.057,.060)]
    if fem: rg=[(z,a*(.93 if z<.1 else .86),b*(1.05 if z==.33 else .92)) for z,a,b in rg]
    if dress: rg=[(-.50,.25,.20),(-.30,.215,.17)]+rg
    elif not sit and g.random()<.35: rg=[(-.38,.20,.145),(-.2,.185,.135)]+rg   # coat
    a=np.arange(12)/12*2*np.pi; G=[]
    for z,rx,ry in rg: o=cor(z); q=tw*max(z,0); X=rx*np.cos(a);Y=ry*np.sin(a); G.append(np.c_[X*np.cos(q)-Y*np.sin(q)+o[0],X*np.sin(q)+Y*np.cos(q)+o[1],np.full(12,hz+z)])
    G=np.stack(G); m.grid(G[:-2],top,None,True,True); m.grid(G[-3:],skin,None,True,True); sh=hz+.475; o=cor(.47); hc=cor(.73)+A_(0,-.012,hz+.722); balls(m,[hc],A_(.073,.092,.112),skin,1 if sit else 2); balls(m,[hc+A_(0,.017,.032)],A_(.082,.096,.106),hair,1 if sit else 2); balls(m,[hc+A_(x*.029,-.079,.010) for x in(-1,1)],A_(.015,.012,.009),'ter_hair0',0); balls(m,[hc+A_(0,-.094,-.014)],A_(.011,.016,.021),skin,0); balls(m,[hc+A_(x*.074,.005,-.005) for x in(-1,1)],A_(.010,.020,.028),skin,0); balls(m,[hc+A_(0,-.080,-.052)],A_(.022,.010,.006),'ter_cl_red' if fem else 'ter_skin2',0)
    if fem:
        if g.random()<.5: balls(m,[hc+A_(0,.10,.05)],A_(.045,.045,.045),hair,1)
        else: balls(m,[hc+A_(0,.055,-.09)],A_(.080,.055,.150),hair,1)
    for i,x in enumerate((-.092,.092)):
        w=g.normal(0,.03)
        if sit: J=[(x,0,hz-.0),(x*1.2,-.24,hz+.0),(x*1.35+w,-.45,hz-.03),(x*1.3+w,-.44,.30),(x*1.3+w,-.42,.08)]; r=[.082,.076,.058,.054,.036]
        else: st=.06*(1 if i else -1)*g.uniform(.3,1.2); J=[(x*.85,0,hz-.02),(x*.86,st*.3-.01,.70),(x*.88,st*.6-.02,.50),(x*.90,st*.9,.30),(x*.95,st,.07)]; r=[.092,.082,.066,.056,.040] if dress else [.094,.088,.077,.070,.066]
        m.tube(J,r,skin if dress else bot,8); e=A_(*J[-1]); balls(m,[e+A_(0,-.055,-.035)],A_(.044,.118,.042),'ter_cl_black',1)
    for i,x in enumerate((-1,1)):
        S=A_(x*.185*(.88 if fem else 1),o[1],sh)
        if sit: E=S+A_(x*.05,-.13,-.24); Wr=E+A_(-x*.05,-.23,g.uniform(-.02,.10))
        elif pose=='lean': E=S+A_(x*.03,-.20,-.21); Wr=E+A_(-x*.09,-.20,-.01)
        elif pose=='waiter' and i==0: E=S+A_(-.05,-.10,-.26); Wr=E+A_(.02,-.20,.16)
        elif (pose=='glass' and i==1) or (pose=='talk' and g.random()<.6): E=S+A_(x*.07,-.05,-.27); Wr=E+A_(-x*.08,-.20,g.uniform(.08,.18))
        else: E=S+A_(x*.045,.03,-.27); Wr=E+A_(-x*.015,-.07,-.24)
        m.tube([S+A_(-x*.03,0,.02),S+A_(x*.012,0,-.03),(S+E)/2,E,(E+Wr)/2,Wr],[.050,.056,.048,.041,.036,.027],skin if (dress and g.random()<.7) else top,8); balls(m,[Wr+(Wr-E)*.22],A_(.032,.038,.045),skin,0)
        if pose=='glass' and i==1: m.lathe([(.03,0),(.004,.01),(.004,.08),(.03,.11),(.036,.15),(.030,.19)],'ter_clear',8,Wr+A_(-x*.0,-.07,-.03))
        if pose=='waiter' and i==0: m.lathe([(.01,0),(.18,0),(.19,.02)],'ter_steel',16,Wr+A_(0,-.05,.05))
    r=Mesh(); r.merge(frz(m),xform(s=s if not sit else (s,s,.5+.5*s))); return frz(r)
# ---- furniture ----------------------------------------------------------------------------------------
@lru_cache(None)
def chair(kind=0):
    m=Mesh()
    if kind==0:  # upholstered dining chair with curved back
        softbox(m,(0,0,.445),(.46,.46,.09),.035,'ter_leather'); a=np.radians(np.linspace(20,160,9)); P=np.c_[.235*np.cos(a),.235*np.sin(a)-.01]; Q=np.c_[.270*np.cos(a),.270*np.sin(a)-.01]
        for A,B in((P,Q),(Q,P)): m.grid(np.stack([np.c_[A,np.full(9,.50)],np.c_[A*1.04,np.full(9,.82)]]),'ter_leather')
        m.grid(np.stack([np.c_[P*1.04,np.full(9,.82)],np.c_[Q*1.04,np.full(9,.82)]]),'ter_leather'); rods(m,[(x,y,.42) for x in(-.19,.19) for y in(-.19,.19)],[(x*1.12,y*1.12,0) for x in(-.19,.19) for y in(-.19,.19)],.017,'ter_walnut',6,.011)
    elif kind==1:  # outdoor steel/wood chair
        boxes(m,[(0,-.2+.08*i,.45) for i in range(6)],(.46,.065,.022),'ter_oak'); boxes(m,[(0,.225+.012*i,.60+.09*i) for i in range(3)],(.46,.02,.06),'ter_oak'); X=(-.23,.23); rods(m,[(x,y,0) for x in X for y in(-.22,.22)]+[(x,.22,.44) for x in X]+[(x,-.22,.44) for x in X]+[(x,-.22,.64) for x in X]+[(x,-.22,.44) for x in X],[(x,y,.44) for x in X for y in(-.22,.22)]+[(x,.262,.86) for x in X]+[(x,.22,.44) for x in X]+[(x,.24,.64) for x in X]+[(x,-.22,.64) for x in X],.012,'ter_iron',5)
    elif kind==2:  # bar stool
        m.lathe([(.01,.72),(.19,.72),(.20,.75),(.19,.79),(.01,.80)],'ter_leather',14); m.lathe([(.21,0),(.21,.015),(.03,.035),(.025,.1),(.025,.72)],'ter_brass',14); rods(m,[(.15*np.cos(a),.15*np.sin(a),.30) for a in np.arange(12)/12*6.283],[(.15*np.cos(a),.15*np.sin(a),.30) for a in (np.arange(12)+1)/12*6.283],.009,'ter_brass',5)
    elif kind==3:  # armchair
        softbox(m,(0,0,.32),(.78,.74,.24),.07,'ter_velvet'); softbox(m,(0,.30,.60),(.78,.20,.50),.08,'ter_velvet'); softbox(m,(-.36,-.02,.46),(.16,.70,.34),.07,'ter_velvet'); softbox(m,(.36,-.02,.46),(.16,.70,.34),.07,'ter_velvet'); rods(m,[(x,y,.2) for x in(-.3,.3) for y in(-.28,.28)],[(x,y,0) for x in(-.33,.33) for y in(-.31,.31)],.016,'ter_brass',5)
    elif kind==4:  # sofa
        softbox(m,(0,0,.30),(2.2,.86,.24),.07,'ter_leather'); softbox(m,(0,.36,.58),(2.2,.22,.52),.09,'ter_leather'); [softbox(m,(x,-.03,.46),(.70,.68,.14),.05,'ter_leather') for x in(-.71,0,.71)]; [softbox(m,(x,-.02,.44),(.18,.84,.42),.07,'ter_leather') for x in(-1.08,1.08)]; softbox(m,(-.75,.15,.66),(.42,.14,.40),.06,'ter_linen'); softbox(m,(.72,.14,.66),(.42,.14,.40),.06,'ter_rug')
    return frz(m)
@lru_cache(None)
def setting(kind=0):
    m=Mesh(); m.lathe([(.01,.004),(.07,.004),(.135,.018),(.137,.022),(.07,.010),(.01,.010)],'ter_china',14); boxes(m,[(0,0,.022)],(.06,.13,.018),'ter_linen'); boxes(m,[(-.17,0,.004),(.17,0,.004),(.19,0,.004)],(.012,.19,.006),'ter_steel'); m.lathe([(.035,0),(.004,.008),(.004,.085),(.034,.115),(.042,.155),(.034,.205)],'ter_clear',8,(.13,-.0+.15,0)); m.lathe([(.030,0),(.033,.10)],'ter_clear',8,(.21,.10,0)); return frz(m)
@lru_cache(None)
def table(kind=0,seats=4,deck=False):
    """0 round with cloth, 1 square cloth, 2 bare timber round, 3 outdoor teak"""
    m=Mesh(); r=.52 if seats>2 else .40
    if kind==0:
        a=np.arange(48)/48*2*np.pi; G=[np.c_[(r+q*(.035*np.sin(a*9)+.02*np.sin(a*5+1))+q*.04)*np.cos(a),(r+q*(.035*np.sin(a*9)+.02*np.sin(a*5+1))+q*.04)*np.sin(a),np.full(48,.75-q*.62)] for q in(0,.15,.5,1.)]; m.grid(np.stack(G),'ter_linen',None,True,True); m.lathe([(.01,.75),(r,.75)],'ter_linen',48)
    elif kind==1: boxes(m,[(0,0,.735)],(2*r*.9,2*r*.9,.03),'ter_walnut'); m.lathe([(.23,0),(.23,.015),(.035,.04),(.03,.72)],'ter_iron',12); boxes(m,[(0,0,.753)],(.34,2*r*.9,.004),'ter_linen')
    elif kind==2: m.lathe([(.01,.70),(r*.95,.70),(r,.72),(r,.745),(.01,.75)],'ter_walnut',28); m.lathe([(.25,0),(.24,.02),(.05,.06),(.04,.70)],'ter_brass',14)
    else: boxes(m,[(-r*.9+.075+i*.1*(r*1.8/ (0.1*round(r*18))),0,.735) for i in range(int(round(r*18)))],(.085,r*1.8,.026),'ter_oak'); rods(m,[(x*r*.8,y*r*.8,0) for x in(-1,1) for y in(-1,1)],[(x*r*.8,y*r*.8,.72) for x in(-1,1) for y in(-1,1)],.017,'ter_iron',6); boxes(m,[(0,0,.71)],(r*1.65,r*1.65,.025),'ter_iron')
    for i in range(seats): an=i/seats*2*np.pi; rr=r-.17; m.merge(setting(),xform((rr*np.sin(an),-rr*np.cos(an),.752),an))
    m.lathe([(.035,0),(.04,.09)],'ter_clear',8,(0,0,.752)); m.lathe([(.014,0),(.014,.035),(.004,.05)],'ter_candle',6,(0,0,.765)); m.lathe([(.022,0),(.032,.05),(.014,.12),(.02,.15)],'ter_china',8,(.08,.06,.752)); g=RG(4); shrub(m,g,(.08,.06,.97),(.07,.07,.08),26,.05,'ter_flower',4,False,.8); return frz(m)
def dinner(m,g,p,kind=0,seats=4,occ=.55,rot=None,ch=0,ppl=None):
    """table + chairs + guests at p=(x,y,z)"""
    rot=g.uniform(0,2*np.pi) if rot is None else rot; X=xform(p,rot); m.merge(table(kind,seats),X); r=(.52 if seats>2 else .40)
    for i in range(seats):
        an=i/seats*2*np.pi; d=r+.24+g.uniform(-.03,.10); Y=X@xform((d*np.sin(an)*1.0,-d*np.cos(an),0),an+np.pi+g.normal(0,.12)); m.merge(chair(ch),Y)
        if g.random()<occ: m.merge(ppl[g.integers(len(ppl))],Y@xform((0,.03,0)))
    return m
# ---- lamps ----------------------------------------------------------------------------------------------
def globes(m,g,c,zc,n=11,spread=.75,drop=1.5,r=(.10,.19),power=55.,rng=9.):
    """cluster of glass globes on stems hanging from ceiling zc; c = centre of the cluster"""
    c=np.asarray(c,float); a=np.arange(n)*2.399; q=np.sqrt((np.arange(n)+.5)/n)*spread; P=np.c_[c[0]+q*np.cos(a),c[1]+q*np.sin(a),c[2]+g.uniform(-.5,.5,n)*drop]; R=g.uniform(*r,n); balls(m,P,R,'ter_globe',2); rods(m,P+np.c_[np.zeros((n,2)),R],np.c_[P[:,:2]*.35+c[:2]*.65,np.full(n,zc-.05)],.007,'ter_brass',4); rods(m,P+np.c_[np.zeros((n,2)),R*.93],P+np.c_[np.zeros((n,2)),R+.07],.030,'ter_brass',8,.02); m.lathe([(.01,-.07),(.30,-.06),(.32,0)],'ter_brass',20,(c[0],c[1],zc)); power and m.light((c[0],c[1],c[2]-.1),(1,.57,.25),power,.35,cone=108,rng=rng); return m
def ringlight(m,c,zc,R=.95,n=30,tiers=2,power=70.,rng=10.):
    """brass ring chandelier with many small candle bulbs and crystal strings"""
    c=np.asarray(c,float)
    for k in range(tiers):
        r=R*(1-.42*k); z=c[2]+.42*k; nn=int(n*(1-.35*k)); a=np.arange(48)/48*2*np.pi; ring=np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(48,z)]; bars(m,ring,np.roll(ring,-1,0),.05,.035,'ter_brass'); b=np.arange(nn)/nn*2*np.pi; P=np.c_[c[0]+r*np.cos(b),c[1]+r*np.sin(b),np.full(nn,z)]; rods(m,P,P+A_(0,0,.10),.011,'ter_linen',5); balls(m,P+A_(0,0,.135),A_(.017,.017,.036),'ter_bulb',1); K=np.arange(nn*2)/nn/2*2*np.pi; Q=np.c_[c[0]+r*np.cos(K),c[1]+r*np.sin(K),np.full(nn*2,z-.05)]
        for j in range(3): balls(m,Q-A_(0,0,.06*j+.02),A_(.014,.014,.026),'ter_china',0)
        e=np.arange(6)/6*2*np.pi; rods(m,np.c_[c[0]+r*np.cos(e),c[1]+r*np.sin(e),np.full(6,z)],np.repeat(A_(c[0],c[1],c[2]+.42*(k+1)+.12)[None],6,0),.006,'ter_brass',4)
    rods(m,[(c[0],c[1],c[2]+.3)],[(c[0],c[1],zc)],.014,'ter_brass',6); m.lathe([(.01,-.08),(.12,-.06),(.14,0)],'ter_brass',14,(c[0],c[1],zc)); m.light((c[0],c[1],c[2]+.05),(1,.56,.24),power,.5,cone=108,rng=rng); return m
def pendant(m,p,zc,r=.16,power=0.,rng=6.):
    x,y,z=p; m.lathe([(r,0),(r*.97,.03),(r*.55,.15),(.05,.24),(.03,.30)],'ter_bronze_hi',18,(x,y,z)); m.lathe([(.01,.03),(r*.6,.05),(.03,.10)],'ter_globe',10,(x,y,z)); rods(m,[(x,y,z+.28)],[(x,y,zc)],.006,'ter_iron',4)
    if power: m.light((x,y,z-.02),(1,.58,.26),power,.08,cone=70,rng=rng)
    return m
def floorlamp(m,p,h=1.65,power=16.): x,y,z=p; m.lathe([(.15,0),(.15,.02),(.015,.04),(.012,h-.1)],'ter_brass',12,p); m.lathe([(.23,h-.32),(.17,h)],'ter_shade',20,p); balls(m,[(x,y,z+h-.17)],.05,'ter_globe',1); power and m.light((x,y,z+h-.17),(1,.55,.23),power,.07,rng=6.); return m
def lantern(m,p,power=24.,post=.95,h=.62,w=.24):
    """terrace lantern on a post: frosted body, bronze frame, cap"""
    x,y,z=p; boxes(m,[(x,y,z+.03)],(w*1.5,w*1.5,.06),'ter_bronze'); boxes(m,[(x,y,z+post/2)],(w*.62,w*.62,post),'ter_bronze'); boxes(m,[(x,y,z+post+.02)],(w*1.12,w*1.12,.04),'ter_bronze_hi'); boxes(m,[(x,y,z+post+.04+h/2)],(w*.80,w*.80,h),'ter_lantern'); q=w*.46; bars(m,[(x+a*q,y+b*q,z+post+.04) for a in(-1,1) for b in(-1,1)],[(x+a*q,y+b*q,z+post+.04+h) for a in(-1,1) for b in(-1,1)],.022,.022,'ter_bronze'); boxes(m,[(x,y,z+post+h+.06),(x,y,z+post+h+.10)],[(w*1.25,w*1.25,.04),(w*.8,w*.8,.05)],'ter_bronze')
    m.light((x,y,z+post+.04+h*.5),(1,.58,.26),power,w*.62,rng=22.); return m
def parasol(m,p,h=2.75,mat='ter_canvas',seed=0):
    """folded parasol: pleated closed canopy tied with a strap, slab base"""
    g=RG(seed); x,y,z=p; boxes(m,[(x,y,z+.05)],(.62,.62,.10),'ter_podium',g.uniform(0,.3)); rods(m,[(x,y,z)],[(x,y,z+h)],.024,'ter_oak',8); a=np.arange(48)/48*2*np.pi; G=[]
    for q,r in((0,.13),(.06,.155),(.25,.145),(.42,.10),(.5,.085),(.60,.115),(.8,.085),(.95,.05),(1,.02)): rr=r*(1+.30*np.sin(a*8+q*1.2)*(1 if q<.95 else 0))+.0; G.append(np.c_[x+rr*np.cos(a),y+rr*np.sin(a)+.02*np.sin(q*4),np.full(48,z+h-1.95+1.92*q)])
    m.grid(np.stack(G),mat,None,True,True); m.lathe([(.092,0),(.098,.03),(.092,.06)],'ter_linen',16,(x,y,z+h-1.95+.93)); balls(m,[(x,y,z+h+.02)],.035,'ter_brass',1); return m
def ivy(m,g,P,n=60,L=1.2,size=.07,mat=None):
    """hanging strands from points P (N,3)"""
    for p in np.asarray(P,float).reshape(-1,3):
        l=L*g.uniform(.35,1.2); k=int(n*l); t=np.sort(g.random(k)); d=g.normal(0,.10,2); C=np.c_[p[0]+d[0]*t+.03*np.sin(t*9+p[0]*5),p[1]+d[1]*t+.03*np.cos(t*8+p[1]*3),p[2]-l*t]; m.tube(C[::max(1,k//7)],.005,'ter_bark',3,False); D=g.normal(0,1,(k,3))*A_(1,1,.4)-A_(0,0,.5); leaves(m,C+D*.02,D,size*g.uniform(.6,1.2,k)*(1.1-.5*t),size*.75,mat or LV[int(g.integers(3))],g)
    return m
def curtain(m,P,s0,s1,z0,z1,off=-.32,mat='ter_sheer',amp=.055,wl=.17,seed=0):
    g=RG(seed); n=max(8,int((s1-s0)/wl*8)); q=np.linspace(s0,s1,n); ph=g.uniform(0,6.28); f=np.sin((q-s0)/wl*2*np.pi+ph+.9*np.sin(q*2.1+ph)); f2=np.sin(q*7.3+ph); G=[np.c_[P.at(q,0)+P.nr(q)*(off+amp*(f*(.75+.45*k)+.3*f2*k))[:,None],np.full(n,z1+(z0-z1)*k)] for k in(0,.12,.5,1.)]; m.grid(np.stack(G),mat,np.full((n*4,2),g.uniform(.2,.8)),True); return m
@lru_cache(None)
def bottles():
    out=[]
    for i,(r,h) in enumerate([(.037,.30),(.040,.27),(.034,.32),(.045,.23),(.037,.29)]): m=Mesh(); m.lathe([(r,0),(r,h*.62),(r*.35,h*.76),(r*.33,h),(.003,h)],f'ter_bottle{i}',8); m.lathe([(r*1.02,h*.18),(r*1.02,h*.46)],'ter_linen',8); out.append(frz(m))
    return out
def bottleshelf(m,g,x0,x1,y,z,rows=4,dz=.42,depth=.28,glow='ter_glow_hi'):
    """back-lit bar shelves on a wall at y (facing -y)"""
    H=rows*dz; m.quad((x0,y-.02,z),(x1,y-.02,z),(x1,y-.02,z+H),(x0,y-.02,z+H),glow); boxes(m,[((x0+x1)/2,y-depth/2,z+dz*i) for i in range(rows+1)],(x1-x0,depth,.025),'ter_walnut'); n=int((x1-x0)/1.2)+1; boxes(m,[(x,y-depth/2,z+H/2) for x in np.linspace(x0,x1,n+1)],(.04,depth+.02,H),'ter_walnut'); X=np.arange(x0+.09,x1-.06,.092); T=[[] for _ in range(5)]
    for r in range(rows):
        k=0
        for x in X:
            if g.random()<.10: k=g.integers(0,5); continue
            if g.random()<.25: k=g.integers(0,5)
            T[k].append(xform((x+g.normal(0,.008),y-.13+g.normal(0,.03),z+dz*r+.013)))
    for k,b in enumerate(bottles()): stamp(m,b,T[k]) if T[k] else None
    return m
def bookshelf(m,g,x0,x1,y,z,rows=7,dz=.38,depth=.32):
    H=rows*dz; m.quad((x0,y-.01,z),(x1,y-.01,z),(x1,y-.01,z+H),(x0,y-.01,z+H),'ter_oak'); boxes(m,[((x0+x1)/2,y-depth/2,z+dz*i) for i in range(rows+1)],(x1-x0,depth,.03),'ter_walnut'); n=int((x1-x0)/1.1)+1; boxes(m,[(x,y-depth/2,z+H/2) for x in np.linspace(x0,x1,n+1)],(.035,depth,H),'ter_walnut')
    for r in range(rows):
        x=x0+.05
        while x<x1-.1:
            if g.random()<.07: x+=g.uniform(.15,.6); continue
            n=int(g.integers(1,6)); w=g.uniform(.018,.05,n); X=x+np.cumsum(w)-w/2; k=X<x1-.05; h=g.uniform(.20,.31,n); c=g.integers(0,6)
            if k.any(): boxes(m,np.c_[X,np.full(n,y-.14),z+dz*r+.015+h/2][k],np.c_[w*.93,np.full(n,.20),h][k],f'ter_book{c}')
            x=X[-1]+.02
    return m
