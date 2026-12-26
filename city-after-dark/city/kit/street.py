"""Street furniture, road surfaces, elevated railway, commuter train, footbridge. Everything is code. See the docstring of each function.
Axis rules: linear things (road, viaduct, train, railing, bollard_chain) run along y. Fronts face -y. Spans (gantry, footbridge) run along x, across the road."""
from mesh import *; import mats as MT
PI=np.pi; _M=MT.mat
VIADUCT_RAIL_Z=11.60; VIADUCT_TRACK_X=2.1; LANE_W=3.3; GUTTER=.5; KERB_W=.18; KERB_H=.15; WALK_W=6.
def road_half(lanes=6): return lanes*LANE_W/2+GUTTER
# ---------------------------------------------------------------- materials
_M('street_iron',col=(.017,.018,.020),rough=.40,f0=.05,vary=.30); _M('street_steel',col=(.034,.036,.040),rough=.36,f0=.05,vary=.25); _M('street_grey',col=(.13,.135,.14),rough=.45,f0=.05,vary=.30); _M('street_galv',col=(.36,.37,.38),rough=.46,metal=.85,vary=.35)
_M('street_inox',col=(.52,.52,.52),rough=.24,metal=1.,vary=.25); _M('street_rubber',col=(.018,.018,.018),rough=.85,vary=.2); _M('street_green',col=(.020,.040,.032),rough=.40,f0=.05,vary=.25); _M('street_white',col=(.60,.60,.58),rough=.35,f0=.05,vary=.2,wet=False)
for i,c in enumerate(((.20,.105,.050),(.165,.085,.040),(.235,.130,.066))): _M(f'street_wood{i}',col=c,rough=.50,f0=.045,vary=.45)
for n,c in dict(conc=(.30,.29,.275),conc_b=(.262,.257,.247),conc_pier=(.305,.295,.28),stain=(.225,.215,.198),stain_d=(.165,.155,.14)).items(): _M('street_'+n,type='stone',col=c,rough=.86,p=(0,0))
_M('street_joint',col=(.05,.05,.05),rough=.9)
_M('street_paint',type='asphalt',col=(.50,.49,.46),rough=.62,p=(0,0,0,0,.50,.42)); _M('street_paint_y',type='asphalt',col=(.50,.32,.06),rough=.62,p=(0,0,0,0,.50,.42)); _M('street_patch',type='asphalt',col=(.030,.030,.032),rough=.86,p=(0,0,0,0,.50,.42)); _M('street_patch_b',type='asphalt',col=(.085,.083,.080),rough=.90,p=(0,0,0,0,.50,.42)); _M('street_gutter',type='asphalt',col=(.17,.165,.16),rough=.85,p=(0,0,0,0,.44,.42)); _M('street_tar',col=(.010,.010,.011),rough=.34,f0=.05)
_M('street_rail',col=(.085,.050,.034),rough=.7,metal=.2,vary=.4); _M('street_castiron',col=(.055,.052,.050),rough=.50,metal=.7,vary=.5); _M('street_pit',col=(.004,.004,.004),rough=.9); _M('street_tactile',col=(.30,.255,.15),rough=.75,vary=.5); _M('street_strip',type='paver',col=(.085,.083,.082),rough=.6,p=(1.2,.3,0,0,.56,.5))
_M('street_opal',type='emit',ecol=(1,.58,.25),emit=11.,nee=True,wet=False); _M('street_led_red',type='emit',ecol=(1.2,.05,.03),emit=30.,wet=False); _M('street_led_amber',type='emit',ecol=(1.1,.42,.05),emit=30.,wet=False); _M('street_led_green',type='emit',ecol=(.06,1.,.50),emit=22.,wet=False)
for n,c in dict(red=(1.2,.05,.03),amber=(1.1,.42,.05),green=(.06,1.,.50)).items(): _M('street_lensdim_'+n,type='emit',ecol=c,emit=3.,wet=False); _M('street_lensoff_'+n,col=tuple(.05*x+.008 for x in c),rough=.12,f0=.06)
_M('street_glow_warm',type='emit',ecol=(1,.62,.33),emit=4.,wet=False); _M('street_glow_white',type='emit',ecol=(1,.86,.70),emit=7.,wet=False); _M('street_panel_white',type='emit',ecol=(1,.90,.78),emit=2.6,wet=False)
_M('street_ad0',type='screen',emit=3.2,p=(0,1.5,0.)); _M('street_ad1',type='screen',emit=3.2,p=(5,1.5,0.)); _M('street_sign_amber',type='sign',ecol=(1.,.36,.045),emit=5.,p=(3,0)); _M('street_sign_white',type='sign',ecol=(1.,.93,.82),emit=2.2,p=(11,0)); _M('street_sign_warm',type='sign',ecol=(1.,.56,.24),emit=1.7,p=(23,1.))
_M('street_signface',col=(.012,.045,.085),rough=.62,f0=.05,vary=.1); _M('street_signface_g',col=(.012,.060,.040),rough=.62,f0=.05,vary=.1); _M('street_dark',col=(.02,.02,.022),rough=.8,vary=.3,wet=False); _M('street_skin',col=(.22,.12,.08),rough=.6,wet=False)
for i,c in enumerate(((.045,.047,.052),(.025,.032,.055),(.085,.065,.048),(.075,.022,.020))): _M(f'street_cl{i}',col=c,rough=.8,vary=.2,wet=False)
_PAL=((.42,.05,.04),(.05,.12,.28),(.55,.38,.08),(.50,.48,.44),(.06,.20,.13),(.30,.08,.22),(.60,.24,.06),(.09,.09,.10),(.08,.30,.38),(.62,.55,.42),(.36,.20,.12),(.55,.16,.24))
for i,c in enumerate(_PAL): _M(f'street_c{i}',col=c,rough=.45,vary=.12,wet=False)
_M('street_tr_body',col=(.50,.51,.52),rough=.24,metal=.35,f0=.06,vary=.12); _M('street_tr_skirt',col=(.045,.047,.052),rough=.42,f0=.05,vary=.35); _M('street_tr_band',col=(.010,.011,.013),rough=.10,f0=.06); _M('street_tr_door',col=(.40,.115,.030),rough=.26,f0=.05,vary=.12); _M('street_tr_roof',col=(.16,.165,.17),rough=.55,f0=.05,vary=.4); _M('street_tr_glass',type='glass',col=(.80,.84,.85),f0=.06,vary=.006)
_M('street_tr_int',col=(.60,.59,.56),rough=.5,vary=.08,wet=False); _M('street_tr_floor',col=(.10,.10,.105),rough=.45,vary=.3,wet=False); _M('street_tr_seat',col=(.03,.11,.13),rough=.75,vary=.2,wet=False); _M('street_tr_led',type='emit',ecol=(1,.88,.72),emit=11.,nee=False,wet=False); _M('street_tr_head',type='emit',ecol=(.95,.96,1.),emit=55.,nee=True,wet=False); _M('street_tr_tail',type='emit',ecol=(1.2,.04,.03),emit=22.,wet=False)
_M('street_leaf',type='leaf',col=(.030,.065,.016),rough=.5); _M('street_leaf_b',type='leaf',col=(.050,.080,.020),rough=.5); _M('street_awn_a',type='leaf',col=(.40,.06,.035),rough=.8); _M('street_awn_b',type='leaf',col=(.52,.47,.38),rough=.8)
_CL=dict(red=(.36,.018,.014),blue=(.02,.05,.20),teal=(.01,.13,.14),ochre=(.42,.20,.03),violet=(.13,.03,.24),white=(.50,.48,.44))
for n,c in _CL.items(): _M('street_cloth_'+n,type='leaf',col=c,rough=.8); _M('street_cloth2_'+n,type='leaf',col=tuple(min(.6,x*1.35+.045) for x in c),rough=.8)
# ---------------------------------------------------------------- geometry helpers
def cs(m,v,t,mat,uv=None,ang=35.):
    """add triangles with crease-angle normals: faces meeting under `ang` degrees are smoothed, sharper edges stay sharp. mat may be a list (one per triangle)"""
    v=np.asarray(v,float).reshape(-1,3); t=np.asarray(t,np.int64).reshape(-1,3); c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); l=np.linalg.norm(c,axis=1); k=l>1e-10; t=t[k]; c=c[k]; l=l[k]
    if not isinstance(mat,str): mat=[x for x,q in zip(mat,k) if q]
    if not len(t): return m
    _,w=np.unique(np.round(v*2e4).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); cv=t.ravel(); cf=np.repeat(np.arange(len(t)),3); key=w[cv]; o=np.argsort(key,kind='stable'); ks=key[o]; st=np.flatnonzero(np.r_[True,ks[1:]!=ks[:-1]]); cnt=np.diff(np.r_[st,len(ks)]); g=np.repeat(np.arange(len(st)),cnt); n=cnt[g]; I=np.repeat(np.arange(len(ks)),n); J=st[g][I]+np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n)
    fi=cf[o][I]; fj=cf[o][J]; u=c/l[:,None]; ok=np.einsum('ij,ij->i',u[fi],u[fj])>np.cos(np.radians(ang)); q=o[I[ok]]; N=np.stack([np.bincount(q,c[fj[ok],a],len(cv)) for a in range(3)],1); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    _,ix,inv=np.unique(np.c_[cv,np.round(N*250).astype(np.int64)],axis=0,return_index=True,return_inverse=True); return m.add(v[cv[ix]],inv.reshape(-1,3),mat,None if uv is None else np.asarray(uv)[cv[ix]],N[ix])
def _gt(H,W,cu=False,cv=False):
    i=np.arange(H*W).reshape(H,W)
    if cu: i=np.c_[i,i[:,:1]]
    if cv: i=np.r_[i,i[:1]]
    a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); return np.stack([np.c_[a,b,c],np.c_[a,c,d]],1).reshape(-1,3)
def gridc(m,P,mat,cu=False,cv=False,ang=35.,uv=None):
    """vertex grid (H,W,3) with creases. mat: name or (h,w) array of names per cell"""
    P=np.asarray(P,float); H,W=P.shape[:2]; mt=mat if isinstance(mat,str) else np.repeat(np.asarray(mat,object).ravel(),2)
    if uv is None: du=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[0],axis=0),axis=1))]; dv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,0],axis=0),axis=1))]; uv=np.stack(np.broadcast_arrays(du[None],dv[:,None]),-1)
    return cs(m,P,_gt(H,W,cu,cv),mt,np.asarray(uv).reshape(-1,2),ang)
def lat(m,prof,mat,k=20,at=(0,0,0),ang=35.,ph=0.,sx=1.,sy=1.):
    p=np.asarray(prof,float); a=np.arange(k)/k*2*PI+ph; P=np.stack([p[:,0,None]*np.cos(a)*sx,p[:,0,None]*np.sin(a)*sy,np.repeat(p[:,1,None],k,1)],-1)+np.asarray(at); return gridc(m,P,mat,True,ang=ang)
def ext(m,poly,a0,a1,mat,axis='y',closed=True,caps=True,ang=35.,capmat=None):
    """extrude a 2D profile along an axis: 'y' -> (x,z), 'x' -> (y,z), 'z' -> (x,y)"""
    p=np.asarray(poly,float); f=lambda a:{'y':np.c_[p[:,0],np.full(len(p),a),p[:,1]],'x':np.c_[np.full(len(p),a),p],'z':np.c_[p,np.full(len(p),a)]}[axis]; A,B=f(a0),f(a1); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; gridc(m,np.stack([A,B]),mat,closed,ang=ang,uv=np.stack([np.c_[d,np.full(len(p),a0)],np.c_[d,np.full(len(p),a1)]]))
    if closed and caps: t=np.array(earclip(p)); m.add(A,t,capmat or mat,p); m.add(B,t,capmat or mat,p)
    return m
def _tmpl():
    T=[];A=[];ix={}
    for a in range(3):
        for s in(-1,1):
            for p in(-1,1):
                for q in(-1,1): r=[0,0,0]; r[a]=s; r[(a+1)%3]=p; r[(a+2)%3]=q; ix[(a,*r)]=len(T); T.append(r); A.append(np.eye(3)[a])
    t=[]
    for a in range(3):
        b,c=(a+1)%3,(a+2)%3
        def g(ax,sa,sb,sc): r=[0,0,0]; r[a]=sa; r[b]=sb; r[c]=sc; return ix[(ax,*r)]
        for s in(-1,1): q=[g(a,s,-1,-1),g(a,s,1,-1),g(a,s,1,1),g(a,s,-1,1)]; q=q if s>0 else q[::-1]; t+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    nf=len(t)
    for a in range(3):
        b,c=(a+1)%3,(a+2)%3
        for sb in(-1,1):
            for sc in(-1,1):
                def g(ax,sa): r=[0,0,0]; r[a]=sa; r[b]=sb; r[c]=sc; return ix[(ax,*r)]
                q=[g(b,-1),g(b,1),g(c,1),g(c,-1)]; t+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1): t.append((ix[(0,x,y,z)],ix[(1,x,y,z)],ix[(2,x,y,z)]))
    return np.array(T,float),np.array(A,float),np.array(t),nf
_T,_A,_TI,_NF=_tmpl()
def bxs(m,C,S,mat,b=.006,R=None,rz=None):
    """many boxes at once with soft bevelled edges (face normals blend over the bevel). C,S (N,3); R (N,3,3) or rz (N,). b=0: 12 triangles each"""
    C=np.atleast_2d(np.asarray(C,float)); S=np.atleast_2d(np.asarray(S,float)); N=max(len(C),len(S)); C=np.broadcast_to(C,(N,3)); S=np.broadcast_to(S,(N,3)); h=S/2; bb=np.minimum(b,h.min(1)*.7)[:,None,None]; P=_T*(h[:,None]-bb*(1-_A)); n=np.broadcast_to(_T*_A,P.shape)
    a=_A.argmax(1); uv=np.stack([np.where(a==0,P[...,1],P[...,0]),np.where(a==2,P[...,1],P[...,2])],-1)
    if rz is not None: rz=np.broadcast_to(np.asarray(rz,float),(N,)); c,s,z=np.cos(rz),np.sin(rz),np.zeros(N); R=np.stack([np.stack([c,-s,z],1),np.stack([s,c,z],1),np.stack([z,z,z+1],1)],1)
    if R is not None: R=np.broadcast_to(np.asarray(R,float),(N,3,3)); P=np.einsum('nij,nkj->nki',R,P); n=np.einsum('nij,nkj->nki',R,n)
    P=P+C[:,None]; t=_TI if b>0 else _TI[:_NF]; T=(t[None]+np.arange(N)[:,None,None]*24).reshape(-1,3); mt=mat if isinstance(mat,str) else np.repeat(np.asarray(mat,object),len(t)); return m.add(P,T,mt,uv,n)
def bx(m,c,s,mat,b=.006,rz=None,R=None): return bxs(m,[c],[s],mat,b,None if R is None else np.asarray(R)[None],rz)
def cyl(m,A,B,r,mat,k=8,caps=True,r1=None):
    """many cylinders / cones A->B"""
    A=np.atleast_2d(np.asarray(A,float)); B=np.atleast_2d(np.asarray(B,float)); N=max(len(A),len(B)); A=np.broadcast_to(A,(N,3)); B=np.broadcast_to(B,(N,3)); r0=np.broadcast_to(np.asarray(r,float),(N,)); r1=r0 if r1 is None else np.broadcast_to(np.asarray(r1,float),(N,)); d=B-A; L=np.linalg.norm(d,axis=1); d=d/np.maximum(L,1e-9)[:,None]; up=np.where(np.abs(d[:,2:])<.9,np.array([[0,0,1.]]),np.array([[1.,0,0]])); x=np.cross(up,d); x/=np.linalg.norm(x,axis=1,keepdims=True); y=np.cross(d,x); a=np.arange(k)/k*2*PI; n=np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]; P0=A[:,None]+n*r0[:,None,None]; P1=B[:,None]+n*r1[:,None,None]; V=np.concatenate([P0,P1],1); i=np.arange(k); j=(i+1)%k; t=np.r_[np.c_[i,j,j+k],np.c_[i,j+k,i+k]]; o=np.arange(N)[:,None,None]*2*k; uv=np.stack([np.tile(np.r_[a,a],(N,1))*r0[:,None],np.concatenate([np.zeros((N,k)),np.repeat(L[:,None],k,1)],1)],-1); m.add(V,(t+o).reshape(-1,3),mat,uv,np.concatenate([n,n],1))
    if caps: f=np.array([(0,q+1,q) for q in range(1,k-1)]); m.add(V,(np.r_[f,f[:,::-1]+k]+o).reshape(-1,3),mat)
    return m
def tor(m,c,R,r,mat,k=24,kk=8,axis=0,a0=0.,a1=2*PI,sr=1.):
    full=abs(a1-a0)>6.28; a=np.linspace(a0,a1,k,endpoint=not full); b=np.arange(kk)/kk*2*PI; q=R+r*np.cos(b)[None]; P=np.stack([np.broadcast_to(r*sr*np.sin(b)[None],(k,kk)),q*np.cos(a)[:,None],q*np.sin(a)[:,None]],-1); P=np.roll(P,axis,axis=-1)+np.asarray(c,float); return m.grid(P,mat,None,True,True,full)
def spl(P,n=8):
    """Catmull-Rom through points"""
    P=np.asarray(P,float); Q=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; o=[]
    for i in range(1,len(Q)-2): t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    return np.r_[np.concatenate(o),[P[-1]]]
def tb(m,P,r,mat,k=8,caps=True): return m.tube(np.asarray(P,float),r,mat,k,caps)
def _R(rx=0,ry=0,rz=0): return xform(rx=rx,ry=ry,rz=rz)[:3,:3]
def _vn(x,y,seed=0):
    h=lambda i,j:np.modf(np.abs(np.sin(i*127.1+j*311.7+seed*74.7)*43758.5453))[0]; i=np.floor(x);j=np.floor(y);f=x-i;g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g); return (h(i,j)*(1-f)+h(i+1,j)*f)*(1-g)+(h(i,j+1)*(1-f)+h(i+1,j+1)*f)*g
def _mg(m,sub,p=(0,0,0),rz=0.,s=1.,rx=0.,ry=0.): return m.merge(sub,xform(p,rz,s,rx,ry))
def disc(m,c,r,mat,k=20,d=(0,-1,0),bulge=0.,rings=1):
    d=np.asarray(d,float); up=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([0,1.,0]); x=np.cross(up,d); x/=np.linalg.norm(x); y=np.cross(d,x); a=np.arange(k)/k*2*PI; V=[np.asarray(c,float)+d*bulge]
    for q in range(1,rings+1): f=q/rings; V+=list(np.asarray(c,float)+r*f*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y)+d*bulge*(1-f*f))
    T=[(0,1+i,1+(i+1)%k) for i in range(k)]
    for q in range(rings-1): o=1+q*k; T+=[(o+i,o+k+i,o+k+(i+1)%k) for i in range(k)]+[(o+i,o+k+(i+1)%k,o+(i+1)%k) for i in range(k)]
    V=np.array(V); return m.add(V,T,mat,np.c_[(V-c)@x,(V-c)@y],vnormals(V,np.array(T)) if bulge else None)
def _bolts(m,P,r=.014,h=.03,mat='street_galv',d=(0,0,1)): P=np.atleast_2d(P); d=np.asarray(d,float); cyl(m,P,P+d*h*.55,r*1.7,mat,6); cyl(m,P,P+d*h,r*.8,mat,6)
def _person(m,p,rz=0.,h=1.72,mat='street_dark',seat=False,seed=0,skin='street_skin'):
    """rough human shape for places behind glass (300 triangles)"""
    r=np.random.default_rng(seed); a=Mesh(); s=h/1.72; w=r.uniform(.9,1.1)
    if seat: tb(a,[(-.09,.05,.50),(-.10,-.38,.52),(-.10,-.42,.06)],(.085,.075,.05),mat,6); tb(a,[(.09,.05,.50),(.10,-.38,.52),(.10,-.42,.06)],(.085,.075,.05),mat,6); z=-.38
    else: tb(a,[(-.09,.02,.04),(-.095,0,.5),(-.085,0,.92)],(.055,.065,.09),mat,6); tb(a,[(.09,-.05,.04),(.095,-.02,.5),(.085,0,.92)],(.055,.065,.09),mat,6); z=0.
    lat(a,[(.02,.84+z),(.15*w,.88+z),(.165*w,1.05+z),(.17*w,1.25+z),(.19*w,1.40+z),(.12,1.47+z),(.05,1.50+z),(.05,1.54+z)],mat,10,ang=70,sx=1.12,sy=.72); up=(not seat) and r.random()<.4
    for q in(-1,1): tb(a,[(q*.205*w,0,1.40+z),(q*.25*w,-.03,1.14+z),(q*.15,-.22,1.02+z)] if not(up and q>0) else [(q*.205*w,0,1.40+z),(q*.27,-.08,1.62),(q*.2,-.12,1.90)],(.052,.045,.035),mat,6)
    lat(a,[(.02,1.50+z),(.062,1.53+z),(.082,1.60+z),(.085,1.66+z),(.066,1.73+z),(.02,1.76+z)],skin,8,ang=80,at=(0,-.02,0)); lat(a,[(.090,1.63+z),(.094,1.69+z),(.075,1.755+z),(.01,1.785+z)],'street_dark',8,ang=80,at=(0,.005,0)); return _mg(m,a,p,rz,s)
# ---------------------------------------------------------------- lamps
def lamp_modern(h=9.5,arm=2.4,ped=False,lit=True):
    """9.5 m dark steel mast, curved 2.4 m arm toward -y, LED head with warm drop lens. Light at (0,-2.4,9.2). ped=True adds a small sidewalk luminaire toward +y at 4.6 m."""
    m=Mesh(); I='street_steel'; bx(m,(0,0,.015),(.46,.46,.03),I,.006); _bolts(m,[(a*.18,b*.18,.03) for a in(-1,1) for b in(-1,1)],.016,.055)
    lat(m,[(.15,.03),(.15,.06),(.128,.10),(.125,.14),(.122,1.18),(.128,1.20),(.135,1.22),(.135,1.27),(.126,1.30),(.100,1.36),(.096,1.40),(.072,h-.75),(.071,h-.62),(.082,h-.61),(.082,h-.50),(.070,h-.49),(.064,h-.10),(.070,h-.09),(.070,h-.05),(.045,h-.01),(.012,h+.015),(0,h+.02)],I,20)
    a=Mesh(); t=np.linspace(-.42,.42,7);
    for q,(r,z0,z1,mt) in enumerate(((.1275,.42,.92,I),)): P=np.stack([np.c_[r*np.sin(t),-r*np.cos(t),np.full(7,z)] for z in(z0,z1)]); gridc(m,P,mt); gridc(m,np.stack([P[0],P[0]*[.95,.95,1]]),mt); gridc(m,np.stack([P[1],P[1]*[.95,.95,1]]),mt); [cyl(m,(r*np.sin(s)*.97,-r*np.cos(s)*.97,z0+.02),(r*np.sin(s)*.97,-r*np.cos(s)*.97,z1-.02),.004,'street_iron',5) for s in(-.42,.42)]
    cyl(m,(.03,-.126,.67),(.03,-.134,.67),.010,'street_inox',8);
    for z in(4.62,7.22): lat(m,[(.088,z-.04),(.098,z-.03),(.098,z+.03),(.088,z+.04)],I,20)
    y1=-arm+.32; P=spl([(0,-.03,h-1.15),(0,-.16,h-.82),(0,-.42,h-.42),(0,-.85,h-.17),(0,-1.35,h-.09),(0,y1,h-.11)],7); tb(m,P,np.linspace(.046,.030,len(P)),I,12)
    Q=spl([(0,-.05,h-.56),(0,-.30,h-.40),(0,-.62,h-.265)],6); tb(m,Q,.018,I,8); cyl(m,(0,y1+.10,h-.105),(0,y1-.08,h-.115),.038,I,12)
    # head: flattened tapering housing, fins, gasket, drop lens
    yc=-arm; zc=h-.13; s=np.linspace(-1,1,17); R=[]
    for q in s: e=(1-abs(q)**3.2)**.42; w=.165*max(e,.12)*(1-.10*q); hh=.050*max(e,.25); k=np.arange(20)/20*2*PI; cx,sz=np.cos(k),np.sin(k); R.append(np.c_[w*np.sign(cx)*np.abs(cx)**.6,np.full(20,yc+q*.40),zc+np.where(sz>0,hh*1.25,hh*.55)*np.sign(sz)*np.abs(sz)**.6])
    gridc(m,np.stack(R),I,True,ang=50); m.cap(R[0][:,[0,2]],0,I) if 0 else None
    bxs(m,[(x,yc+.02,zc+.062) for x in np.linspace(-.085,.085,7)],[(.006,.42,.028)],I,0); bx(m,(0,yc,zc-.030),(.255,.52,.014),'street_inox',.004)
    u=np.linspace(-1,1,11); U,V=np.meshgrid(u,u); d=np.clip((1-U**4)*(1-V**4),0,1)**.6; m.grid(np.stack([U*.112,yc+V*.235,zc-.036-.052*d],-1),'lamp_warm')
    cyl(m,(0,yc+.27,zc+.05),(0,yc+.27,zc+.13),.028,'street_grey',10)
    if lit: m.light((0,-arm,h-.30),(1,.56,.24),180,r=.08,cone=80,rng=60)
    if ped:
        P=spl([(0,.06,4.45),(0,.30,4.78),(0,.62,4.86),(0,.86,4.80)],6); tb(m,P,.022,I,8); lat(m,[(0,4.66),(.085,4.67),(.10,4.70),(.105,4.735),(.06,4.79),(.028,4.83)],I,16,(0,.86,0)); lat(m,[(0,4.645),(.05,4.65),(.08,4.665)],'lamp_warm',14,(0,.86,0)); lit and m.light((0,.86,4.60),(1,.56,.24),40,r=.07,cone=78,rng=25)
    return m
def _lantern(m,x,z,k=6):
    I='street_iron'; a=Mesh(); ph=PI/6; rb,rt,h=.105,.168,.40; lat(a,[(.018,-.10),(.022,-.05),(.055,-.035),(.060,-.015),(.045,0),(.115,.012),(.120,.030),(.105,.036)],I,k*3)
    an=np.arange(k)/k*2*PI+ph; B=np.c_[rb*np.cos(an),rb*np.sin(an),np.full(k,.036)]; T=np.c_[rt*np.cos(an),rt*np.sin(an),np.full(k,.036+h)]; cyl(a,B,T,.0075,I,6); j=(np.arange(k)+1)%k; cyl(a,B,B[j],.008,I,6); cyl(a,T,T[j],.010,I,6); f=.62; M=B*(1-f)+T*f; cyl(a,M,M[j],.0045,I,5)
    for i in range(k): q=[B[i]*[.985,.985,1],B[j[i]]*[.985,.985,1],T[j[i]]*[.985,.985,1],T[i]*[.985,.985,1]]; a.quad(*q,'glass')
    z1=.036+h; lat(a,[(rt+.004,z1-.004),(rt+.030,z1+.006),(rt+.030,z1+.018),(rt-.012,z1+.045),(.105,z1+.10),(.085,z1+.118),(.088,z1+.125),(.088,z1+.150),(.098,z1+.156),(.060,z1+.195),(.026,z1+.215),(.016,z1+.235),(.030,z1+.255),(.032,z1+.272),(.014,z1+.292),(.006,z1+.325),(0,z1+.345)],I,k*3,ang=28)
    b=np.arange(k)/k*2*PI+ph; cyl(a,np.c_[(rt+.032)*np.cos(b),(rt+.032)*np.sin(b),np.full(k,z1+.004)],np.c_[(rt+.038)*np.cos(b),(rt+.038)*np.sin(b),np.full(k,z1+.060)],.011,I,5,r1=.004)
    lat(a,[(0,.07),(.052,.075),(.066,.11),(.072,.24),(.060,.33),(.030,.36),(0,.365)],'street_opal',14,ang=60); lat(a,[(.030,.036),(.030,.07),(.045,.075)],'bronze',10); _mg(m,a,(x,0,z)); m.light((x,0,z+.22),(1,.56,.25),42,r=.09,rng=30)
def lamp_classic(h=4.6):
    """4.6 m cast-iron column with fluted shaft and scroll arms, two six-sided glazed lanterns at x=+-0.47, z about 3.95. Two warm lights."""
    m=Mesh(); I='street_iron'; ph=PI/8
    lat(m,[(.27,0),(.27,.07),(.245,.10),(.235,.12),(.235,.40),(.250,.42),(.250,.46),(.205,.52)],I,8,ang=20,ph=ph)
    for i in range(8): a=i*PI/4; c,s=np.cos(a),np.sin(a); R=_R(rz=a); bx(m,(c*.2185,s*.2185,.26),(.012,.120,.20),I,.004,R=R); bx(m,(c*.2235,s*.2235,.26),(.012,.050,.13),I,.004,R=R)
    lat(m,[(.205,.52),(.175,.56),(.150,.62),(.128,.72),(.120,.78),(.135,.80),(.142,.825),(.135,.85),(.112,.87),(.098,.90)],I,24)
    k=48; a=np.arange(k)/k*2*PI; fl=.0075*np.abs(np.sin(a*6)); P=[]
    for z,r,f in((.90,.092,0),(.93,.090,0),(.96,.092,1),(1.5,.083,1),(2.2,.074,1),(2.86,.067,1),(2.89,.063,0),(2.92,.063,0)): q=r-(.0095-fl if f else 0); P.append(np.c_[q*np.cos(a),q*np.sin(a),np.full(k,z)])
    gridc(m,np.stack(P),I,True,ang=40)
    lat(m,[(.063,2.92),(.085,2.94),(.092,2.965),(.085,2.99),(.060,3.01),(.056,3.05),(.075,3.12),(.088,3.20),(.080,3.28),(.056,3.33),(.052,3.36),(.070,3.38),(.074,3.41),(.066,3.44),(.048,3.46),(.044,3.72),(.060,3.74),(.062,3.77),(.045,3.79),(.036,3.83),(.030,4.10),(.044,4.13),(.046,4.17),(.026,4.21),(.018,4.27),(.040,4.33),(.050,4.39),(.040,4.45),(.018,4.50),(.008,h-.03),(0,h)],I,20)
    for a_ in range(8): a=a_*PI/4; P=np.array([(.074,3.09),(.105,3.15),(.112,3.23),(.128,3.29)]); tb(m,np.c_[P[:,0]*np.cos(a),P[:,0]*np.sin(a),P[:,1]],(.016,.020,.016,.005),I,5)
    for s in(-1,1):
        P=spl([(0,0,3.68),(s*.16,0,3.60),(s*.32,0,3.52),(s*.45,0,3.57),(s*.47,0,3.70)],6); tb(m,P,.019,I,8); t=np.linspace(0,1,34); sp=(.115*(1-t*.86)); q=1.25*PI+t*3.1*PI; tb(m,np.c_[s*(.235+sp*np.cos(q)),np.zeros(34),3.455+sp*np.sin(q)*.9],np.linspace(.013,.008,34),I,6); t=np.linspace(0,1,24); sp=.055*(1-t*.8); q=.1*PI+t*2.6*PI; tb(m,np.c_[s*(.375+sp*np.cos(q)),np.zeros(24),3.625+sp*np.sin(q)],np.linspace(.010,.006,24),I,6)
        lat(m,[(.0,3.455),(.012,3.46),(.024,3.478),(.012,3.50),(.020,3.525),(.020,3.565)],I,10,(s*.445,0,.0)); lat(m,[(.024,3.69),(.040,3.70),(.040,3.72),(.020,3.735)],I,14,(s*.47,0,0)); _lantern(m,s*.47,3.80)
    bx(m,(0,0,3.68),(.10,.05,.06),I,.01); return m
def lamp_simple(h=9.5,arm=2.4,lit=True):
    """distant version of lamp_modern, about 130 triangles, same light"""
    m=Mesh(); I='street_steel'; cyl(m,[(0,0,0),(0,0,1.25)],[(0,0,1.25),(0,0,h)],[.13,.10],I,6,False,r1=[.125,.065]); P=[(0,-.03,h-1.1),(0,-.42,h-.42),(0,-1.35,h-.09),(0,-arm+.3,h-.11)]; m.tube(P,.04,I,4,False); bx(m,(0,-arm,h-.12),(.31,.78,.09),I,0); y=-arm; z=h-.17
    V=np.array([(-.11,y-.23,z),(.11,y-.23,z),(.11,y+.23,z),(-.11,y+.23,z),(0,y,z-.06)]); m.add(V,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'lamp_warm'); lit and m.light((0,-arm,h-.30),(1,.56,.24),180,r=.08,cone=80,rng=60); return m
def banner(color='red',w=.72,z0=4.70,z1=7.14,seed=0,single=False):
    """pair of cloth banners left and right (+-x) of a lamp mast, hung on rods; heights fit lamp_modern (merge/instance at the same transform). color: red blue teal ochre violet white or linear rgb"""
    if not isinstance(color,str): n='rgb%02x%02x%02x'%tuple(int(min(1,x)*255) for x in color); _M('street_cloth_'+n,type='leaf',col=color,rough=.8); _M('street_cloth2_'+n,type='leaf',col=tuple(min(.6,x*1.35+.045) for x in color),rough=.8); color=n
    m=Mesh(); r=np.random.default_rng(seed); I='street_steel'; H,W=47,23
    for s in((1,) if single else (-1,1)):
        x0,x1=.17,.17+w; q0,q1,q2=r.uniform(0,6,3); u=np.linspace(0,1,W); row=np.linspace(0,1,H); U=np.broadcast_to(u,(H,W)); c=.62+0*u; c2=c+.075; k1,k2=14,18; V=np.zeros((H,W)); r1=np.linspace(0,1,k1+1)[:,None]; V[:k1+1]=r1*c; V[k1:k2+1]=c+(c2-c)*np.linspace(0,1,k2-k1+1)[:,None]; V[k2:]=c2+(1-c2)*np.linspace(0,1,H-k2)[:,None]
        pin=np.sin(PI*V)**.6; y=pin*(.055*np.sin(U*3.0+q1+V*1.6)+.018*np.sin(U*9.+q2-V*5)+.010*np.sin(U*17+V*9+q0))+.012*np.sin(U*26+q1)*np.exp(-(1-V)*7); dx=.018*np.sin(V*PI)*(1-2*U)
        P=np.stack([s*(x0+U*w+dx),y,z0+.03+V*(z1-z0-.06)],-1); n=vnormals(P.reshape(-1,3),_gt(H,W)); mt=np.full((H-1,W-1),'street_cloth_'+color,object); mt[k1:k2]='street_cloth2_'+color; m.add(P,_gt(H,W),np.repeat(mt.ravel(),2),None,n)
        for z in(z0,z1): cyl(m,(s*.06,0,z),(s*(x1+.03),0,z),.012,I,8); cyl(m,(s*(x0-.005),0,z),(s*(x1+.005),0,z),.021,'street_cloth_'+color,10,False); lat(m,[(0,-.02),(.018,-.012),(.018,.012),(0,.02)],I,8,(s*(x1+.04),0,z)); bx(m,(s*.10,0,z),(.05,.05,.07),I,.006)
    for z in(z0,z1): lat(m,[(.092,z-.030),(.104,z-.025),(.104,z+.025),(.092,z+.030)],I,16)
    return m
# ---------------------------------------------------------------- signals
def _lens(m,c,kind,on,r=.10,led=True):
    c=np.asarray(c,float)
    if on:
        disc(m,c,r,'street_lensdim_'+kind,22); p=[(i*.0175+(j%2)*.00875,j*.0152) for i in range(-7,8) for j in range(-7,8)]; p=np.array([q for q in p if np.hypot(*q)<r*.93])
        if led: a=np.arange(6)/6*2*PI; V=(c+np.c_[p[:,0],np.full(len(p),-.003),p[:,1]])[:,None]+.0062*np.stack([np.cos(a),0*a,np.sin(a)],1)[None]; m.add(V,(np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,5)])[None]+np.arange(len(p))[:,None,None]*6).reshape(-1,3),'street_led_'+kind)
    else: disc(m,c,r,'street_lensoff_'+kind,22,bulge=.012,rings=3)
def _head(state,vis=True,board=True):
    """three-aspect head, origin at its back centre, faces -y, 0.90 m tall"""
    m=Mesh(); I='street_iron'
    if board: ext(m,rrect(.56,1.16,.08,4),-.075,-.070,I,'y');
    ext(m,rrect(.30,.92,.05,4),-.20,-.02,I,'y',ang=30)
    for i,(k,z) in enumerate((('red',.29),('amber',0.),('green',-.29))):
        on=i==state; _lens(m,(0,-.212,z),k,on); a=np.linspace(0,2*PI,25); P=np.stack([np.c_[.118*np.cos(a),np.full(25,-.20),z+.118*np.sin(a)],np.c_[.112*np.cos(a),np.full(25,-.225),z+.112*np.sin(a)],np.c_[.102*np.cos(a),np.full(25,-.222),z+.102*np.sin(a)],np.c_[.102*np.cos(a),np.full(25,-.21),z+.102*np.sin(a)]]); gridc(m,P,I)
        a=np.linspace(-.28*PI,1.28*PI,23); L=.20*(.35+.65*np.clip(np.sin((a+.28*PI)/(1.56*PI)*PI),0,1)**.5); f=lambda r,y:np.c_[r*np.cos(a),y,z+r*np.sin(a)]; gridc(m,np.stack([f(.112,np.full(23,-.21)),f(.116,-.215-L),f(.112,-.215-L),f(.107,np.full(23,-.21))]),I)
        bx(m,(0,-.11,z),(.302,.17,.004),'street_pit',0) if i else None
    return m
def _pedhead(state):
    """two-aspect pedestrian head, faces -y. state 2 (vehicles go) shows the red standing figure, otherwise the green walking figure"""
    m=Mesh(); I='street_iron'; ext(m,rrect(.27,.54,.04,4),-.18,-.02,I,'y',ang=30); walk=state!=2
    for z,k,on in((.125,'red',not walk),(-.125,'green',walk)):
        bx(m,(0,-.182,z),(.215,.006,.215),'street_pit',.002); mt=('street_led_' if on else 'street_lensoff_')+k; y=-.187; q=lambda P:m.add([(a,y,z+b) for a,b in P],earclip(np.array(P)),mt); a=np.arange(8)/8*2*PI; q([(.016*np.cos(t),.072+.016*np.sin(t)) for t in a])
        if k=='red': q([(-.028,.05),(-.028,-.012),(-.016,-.012),(-.014,-.085),(-.002,-.085),(-.002,-.02),(.002,-.02),(.002,-.085),(.014,-.085),(.016,-.012),(.028,-.012),(.028,.05)][::-1])
        else: q([(-.016,.05),(-.042,.012),(-.034,.004),(-.014,.026),(-.018,-.018),(-.044,-.078),(-.031,-.084),(-.004,-.030),(.018,-.052),(.022,-.086),(.035,-.084),(.030,-.044),(.012,-.012),(.012,.022),(.030,.004),(.040,.010),(.016,.05)][::-1])
        P=[(-.12,-.185,z-.02),(-.12,-.185,z+.115),(.12,-.185,z+.115),(.12,-.185,z-.02)]; Q=[(-.12,-.24,z+.03),(-.12,-.33,z+.115),(.12,-.33,z+.115),(.12,-.24,z+.03)]; gridc(m,np.stack([P,Q]),I)
    return m
def signal(state=0,arm=5.6,mirror=False):
    """traffic light: 6.4 m pole, arm toward -x (over the lanes) with two heads, a third on the pole, pedestrian head turned to the crossing, push button. Heads face -y. state 0 red, 1 amber, 2 green"""
    m=Mesh(); I='street_steel'; bx(m,(0,0,.015),(.42,.42,.03),I); _bolts(m,[(a*.16,b*.16,.03) for a in(-1,1) for b in(-1,1)],.016,.055); lat(m,[(.13,.03),(.13,.07),(.112,.10),(.110,1.15),(.118,1.17),(.118,1.21),(.096,1.24),(.078,6.30),(.086,6.31),(.086,6.40),(.05,6.44),(0,6.45)],I,18)
    bx(m,(0,-.110,.62),(.12,.012,.42),I,.004); P=spl([(-.05,0,5.72),(-.6,0,5.92),(-1.8,0,6.06),(-arm-.25,0,6.12)],8); tb(m,P,np.linspace(.062,.036,len(P)),I,12); bx(m,(-.10,0,5.74),(.10,.20,.30),I,.01); tb(m,[(-.05,0,6.32),(-1.5,0,6.09)],.010,'street_galv',6); hd=_head(state)
    for x in(-arm,-arm+2.9): z=6.09-(.02 if x>-arm else 0); _mg(m,hd,(x,-.06,z-.02)); bx(m,(x,-.05,z),(.10,.10,.12),I,.006); tb(m,spl([(x+.12,0,z+.03),(x+.17,-.04,z-.12),(x+.10,-.05,z-.30)],5),.009,'street_rubber',6)
    _mg(m,_head(state,board=False),(0,-.12,3.15)); [bx(m,(0,-.11,z),(.06,.12,.04),I,.004) for z in(2.80,3.50)]; _mg(m,_pedhead(state),(-.12,0,2.46),-PI/2); [bx(m,(-.10,0,z),(.10,.05,.03),I,.004) for z in(2.28,2.64)]
    bx(m,(0,-.125,1.10),(.10,.07,.20),'street_c2',.012); disc(m,(0,-.162,1.07),.026,'street_inox',14,bulge=.01,rings=2); disc(m,(0,-.162,1.15),.010,'street_led_red',8); lat(m,[(.0,6.40),(.09,6.44),(.10,6.50),(.09,6.56),(.03,6.60),(0,6.60)],'street_white',12,(0,0,.02))
    if mirror: q=Mesh(); q.merge(m,xform(s=(-1,1,1))); return q
    return m
# ---------------------------------------------------------------- small furniture
def bollard(h=1.02):
    """black cast-iron kerb bollard with collar rings, domed cap, 1.02 m"""
    m=Mesh(); k=h/1.02; lat(m,[(.125,0),(.125,.05),(.112,.075),(.098,.09),(.092,.13),(.086,.16),(.080,.62*k),(.088,.635*k),(.093,.65*k),(.088,.665*k),(.076,.68*k),(.073,.80*k),(.074,.83*k),(.094,.845*k),(.100,.865*k),(.100,.885*k),(.092,.90*k),(.074,.915*k),(.070,.93*k),(.082,.955*k),(.080,.985*k),(.055,1.008*k),(.020,1.018*k),(0,1.02*k)],'street_iron',22); lat(m,[(.0755,.712*k),(.0785,.716*k),(.0785,.772*k),(.0755,.776*k)],'street_c3',22); return m
def _links(m,P,mat,L=.052,w=.030,r=.0052):
    """real chain links along a polyline"""
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(round(d[-1]/(L*.74)))); s=(np.arange(n)+.5)/n*d[-1]; C=np.stack([np.interp(s,d,P[:,a]) for a in range(3)],1); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=np.array([0,0,1.]); X=np.cross(T,up); X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-9); Y=np.cross(X,T); k,kk=10,5; a=np.arange(k)/k*2*PI; ce=np.c_[np.cos(a)*(w/2-r)+0*a,np.sin(a)*(w/2-r)+np.sign(np.sin(a)+1e-9)*(L-w)/2]; b=np.arange(kk)/kk*2*PI; rad=np.c_[np.cos(a),np.sin(a)]; V=[]
    p=ce[:,None]+rad[:,None]*r*np.cos(b)[None,:,None]; q=np.broadcast_to(r*np.sin(b),(k,kk)); n0=np.concatenate([rad[:,None]*np.cos(b)[None,:,None],np.broadcast_to(np.sin(b)[None,:,None],(k,kk,1))],-1).reshape(-1,3); L0=np.c_[p.reshape(-1,2),q.reshape(-1)]; t=_gt(k,kk,True,True)
    for i in range(n): A,B=(X[i],Y[i]) if i%2 else (Y[i],-X[i]); R=np.stack([A,T[i],B],1); V.append((L0@R.T+C[i],n0@R.T))
    m.add(np.concatenate([v[0] for v in V]),(t[None]+np.arange(n)[:,None,None]*k*kk).reshape(-1,3),mat,None,np.concatenate([v[1] for v in V]))
def bollard_chain(length=12.,step=2.0):
    """row of bollards along y joined by sagging chains, centred on the origin"""
    m=Mesh(); n=max(1,int(round(length/step))); b=bollard(); ys=np.linspace(-length/2,length/2,n+1)
    for y in ys: _mg(m,b,(0,y,0)); [tor(m,(0,y+s*.106,.865),.018,.006,'street_iron',10,5,0) for s in(-1,1)]
    for a,c in zip(ys[:-1],ys[1:]): t=np.linspace(0,1,24); _links(m,np.c_[0*t,a+.115+(c-a-.23)*t,.855-.20*4*t*(1-t)],'street_iron')
    return m
def railing(length=12.,h=1.05):
    """steel pedestrian guard rail along y with posts every 2 m, round top rail and vertical bars"""
    m=Mesh(); I='street_steel'; n=max(1,int(round(length/2.))); ys=np.linspace(-length/2,length/2,n+1); lat_=Mesh(); lat(lat_,[(.055,0),(.055,.012),(.036,.022),(.030,.03),(.030,h-.02),(.036,h-.01),(.036,h+.03),(.026,h+.05),(.032,h+.075),(.024,h+.10),(0,h+.108)],I,14)
    for y in ys: _mg(m,lat_,(0,y,0)); _bolts(m,[(a,y,.012) for a in(-.042,.042)],.006,.014)
    cyl(m,(0,-length/2,h),(0,length/2,h),.022,I,10); cyl(m,(0,-length/2,.90*h),(0,length/2,.90*h),.013,I,8); cyl(m,(0,-length/2,.14),(0,length/2,.14),.013,I,8); b=np.concatenate([np.linspace(a,c,17)[1:-1] for a,c in zip(ys[:-1],ys[1:])]); z=np.zeros(len(b)); cyl(m,np.c_[z,b,z+.14],np.c_[z,b,z+.90*h],.0075,I,6,False); return m
def bench(w=1.9,seed=0):
    """cast-iron and hardwood bench with back and arm rests, seat faces -y"""
    m=Mesh(); r=np.random.default_rng(seed); I='street_iron'
    S=[(-.235,.440,-.06),(-.160,.446,-.03),(-.085,.446,0.),(-.010,.440,.04),(.065,.432,.06)]; B=[(.128,.520,1.28),(.150,.605,1.30),(.172,.690,1.32),(.192,.775,1.34)]
    for y,z,a in S+B: bx(m,(0,y,z),(w,.066,.032),f'street_wood{r.integers(3)}',.006,R=_R(rx=a)); [cyl(m,np.array([(x,y,z)])+_R(rx=a)@np.array([0,0,.015]),np.array([(x,y,z)])+_R(rx=a)@np.array([0,0,.019]),.009,'street_galv',6) for x in(-w/2+.10,0,w/2-.10)]
    for x in(-w/2+.10,0,w/2-.10):
        tb(m,spl([(x,-.30,.0),(x,-.262,.18),(x,-.255,.40),(x,-.10,.418),(x,.07,.405),(x,.118,.47),(x,.155,.64),(x,.215,.83)],6),.018,I,8); tb(m,spl([(x,.23,0),(x,.17,.20),(x,.085,.40)],5),.018,I,8); tb(m,spl([(x,-.275,.12),(x,-.03,.19),(x,.185,.13)],5),.011,I,6); [bx(m,(x,y,.008),(.06,.09,.016),I,.004) for y in(-.30,.23)]
        if x: tb(m,spl([(x,-.255,.41),(x,-.268,.56),(x,-.215,.655),(x,-.05,.668),(x,.155,.650)],6),.016,I,8); bx(m,(x,-.08,.684),(.055,.27,.022),'street_wood0',.006)
    return m
def bin(seed=0):
    """litter bin: slatted steel drum, rain hood, bag edge, ash plate; 1.05 m"""
    m=Mesh(); I='street_steel'; lat(m,[(.16,0),(.20,.01),(.20,.05),(.225,.06),(.225,.085),(.215,.09)],I,24); lat(m,[(.198,.09),(.198,.76)],'street_pit',24); n=22; a=np.arange(n)/n*2*PI; bxs(m,np.c_[.222*np.cos(a),.222*np.sin(a),np.full(n,.43)],[(.010,.042,.68)],I,.003,rz=a)
    for z in(.10,.43,.76): lat(m,[(.226,z-.018),(.234,z-.014),(.234,z+.014),(.226,z+.018)],I,24)
    lat(m,[(.19,.70),(.205,.80),(.232,.815),(.236,.80),(.232,.77)],'street_rubber',24,ang=60); r=np.random.default_rng(seed); k=24; q=np.arange(k)/k*2*PI; P=np.stack([np.c_[(.237+.006*r.random(k)*f)*np.cos(q),(.237+.006*r.random(k)*f)*np.sin(q),.80-.10*f*(.7+.5*r.random(k))] for f in(0,.5,1.)]); gridc(m,P,'street_c7',True,ang=60)
    for i in range(4): t=PI/4+i*PI/2; cyl(m,(.205*np.cos(t),.205*np.sin(t),.78),(.205*np.cos(t),.205*np.sin(t),.96),.010,I,8)
    lat(m,[(.0,.955),(.238,.955),(.250,.962),(.250,.980),(.215,1.015),(.12,1.045),(0,1.052)],I,24); bx(m,(0,-.225,.875),(.13,.012,.08),'street_inox',.004); tor(m,(0,0,1.055),.035,.006,'street_inox',12,6,1); return m
def valve_box():
    """hydrant-like cast valve post, 0.82 m, two capped outlets"""
    m=Mesh(); I='street_c6'; lat(m,[(.15,0),(.15,.03),(.11,.04),(.105,.10),(.120,.11),(.120,.14),(.100,.15),(.096,.50),(.112,.51),(.118,.535),(.112,.56),(.108,.60),(.085,.68),(.045,.725),(.030,.73),(.030,.76)],I,20); lat(m,[(.026,.76),(.026,.80),(0,.80)],'street_castiron',5,ang=20); _bolts(m,[(.133*np.cos(a),.133*np.sin(a),.03) for a in np.arange(8)*PI/4],.007,.02)
    for s,r,z in((-1,.045,.44),(1,.045,.44)): a=Mesh(); lat(a,[(r,.08),(r,.13),(r+.016,.132),(r+.016,.150),(r+.006,.152),(r+.006,.185),(r-.006,.20),(.014,.205),(.014,.225),(0,.225)],I,14,ang=30); _mg(m,a,(0,0,z),ry=s*PI/2)
    a=Mesh(); lat(a,[(.06,.08),(.06,.12),(.078,.122),(.078,.142),(.066,.145),(.066,.18),(.05,.195),(.016,.20),(.016,.22),(0,.22)],I,16,ang=30); _mg(m,a,(0,0,.40),rx=PI/2); t=np.linspace(0,1,14); tb(m,np.c_[.05+.12*t,-.21+.06*t-.0*t,.44-.10*4*t*(1-t)],.004,'street_castiron',5); return m
def cabinet(w=1.1,h=1.35,d=.42,seed=0):
    """grey-green utility cabinet: plinth, two doors, louvres, roof lid, locks, stickers and grime"""
    m=Mesh(); r=np.random.default_rng(seed); G='street_grey'; bx(m,(0,0,.06),(w+.02,d+.02,.12),'concrete',.012); bx(m,(0,0,.12+(h-.18)/2),(w,d,h-.18),G,.008); bx(m,(0,-.01,h-.03),(w+.07,d+.09,.045),G,.014); bx(m,(0,0,h),(w-.05,d-.05,.03),G,.012)
    for s in(-1,1):
        x=s*w/4; bx(m,(x,-d/2-.006,.12+(h-.18)/2),(w/2-.022,.016,h-.25),G,.004); z=np.r_[np.arange(6)*.022+.22,np.arange(6)*.022+h-.24]; bxs(m,np.c_[np.full(12,x),np.full(12,-d/2-.018),z],[(w/2-.17,.012,.011)],G,.002,R=_R(rx=.5)); bxs(m,np.c_[np.full(12,x),np.full(12,-d/2-.0148),z+.010],[(w/2-.17,.001,.008)],'street_pit',0); [cyl(m,(x+s*(w/4-.016),-d/2-.012,q),(x+s*(w/4-.016),-d/2-.012,q+.07),.008,G,6) for q in(.3,h-.35)]
    bx(m,(-.035,-d/2-.022,.72),(.028,.020,.12),'street_inox',.005); cyl(m,(-.035,-d/2-.03,.75),(-.035,-d/2-.038,.75),.009,'street_castiron',8)
    for i in range(5): c=(r.uniform(-w/2+.1,w/2-.1),-d/2-.0152,r.uniform(.45,h-.35)); s=r.uniform(.03,.10,2); bx(m,c,(s[0],.0012,s[1]),f'street_c{r.integers(12)}',0,R=_R(ry=r.uniform(-.25,.25)))
    return m
def bicycle(color=1,seed=0,steer=None):
    """city bicycle along y (front +y), 1.75 m, mudguards, rack, basket on odd seeds"""
    m=Mesh(); r=np.random.default_rng(seed+77); C=f'street_c{color%12}'; K='street_rubber'; X='street_inox'; W=.34; st=r.uniform(-.35,.35) if steer is None else steer
    def wheel(q):
        tor(q,(0,0,0),W-.018,.0175,K,32,8,0); tor(q,(0,0,0),W-.042,.010,X,32,6,0,sr=1.3); a=np.arange(20)/20*2*PI; b=a+np.where(np.arange(20)%2,.35,-.35); s=np.where(np.arange(20)%4<2,1.,-1.); cyl(q,np.c_[s*.028,.02*np.cos(b),.02*np.sin(b)],np.c_[s*0,(W-.045)*np.cos(a),(W-.045)*np.sin(a)],.0012,X,3,False); cyl(q,(-.05,0,0),(.05,0,0),.016,X,10); return q
    def guard(q,a0,a1): a=np.linspace(a0,a1,18); x=np.linspace(-1,1,5); P=np.stack([np.c_[x*.026,(W+.022-.012*x*x)*np.cos(t),(W+.022-.012*x*x)*np.sin(t)][:,[0,1,2]] if 0 else np.c_[x*.026,(W+.022-.012*x*x)*np.cos(t)*np.ones(5),(W+.022-.012*x*x)*np.sin(t)*np.ones(5)] for t in a]); gridc(q,P,'street_iron',ang=60); e=a0; [cyl(q,(s*.045,0,0),(s*.026,(W+.012)*np.cos(e),(W+.012)*np.sin(e)),.0028,X,4,False) for s in(-1,1)]
    rw=Mesh(); wheel(rw); guard(rw,PI*1.02,PI*.30); _mg(m,rw,(0,-.53,W)); BB=np.array([0,-.10,.285]); ST=np.array([0,-.235,.78]); H1=np.array([0,.325,.90]); H0=np.array([0,.375,.70]); RH=np.array([0,-.53,W])
    cyl(m,[BB,BB,ST+[0,.02,-.06]],[ST,H0+[0,-.01,.03],H1+[0,.008,-.04]],[.0155,.0175,.0150],C,10); [cyl(m,[BB+[s*.02,0,0],ST+[s*.012,0,-.05]],[RH+[s*.045,0,0],RH+[s*.045,0,0]],[.0095,.0075],C,8) for s in(-1,1)]; cyl(m,H0,H1,.020,C,12); cyl(m,ST,ST+[0,-.035,.14],.0125,X,8)
    sd=ST+np.array([0,-.045,.16]); t=np.linspace(0,1,9); hw=np.interp(t,[0,.25,.45,1],[.055,.078,.055,.017]); k=np.arange(12)/12*2*PI; R=[np.c_[w_*np.cos(k),np.full(12,sd[1]-.13+.27*q),sd[2]+.02+.018*np.sin(k)-.012*np.sin(q*PI)] for q,w_ in zip(t,hw)]; gridc(m,np.stack(R),K,True,ang=60)
    cyl(m,(-.045,-.10,.285),(.045,-.10,.285),.018,X,10); tor(m,(.052,-.10,.285),.088,.005,X,24,4,0); a=np.arange(5)/5*2*PI; cyl(m,np.repeat([(.052,-.10,.285)],5,0),np.c_[np.full(5,.052),-.10+.085*np.cos(a),.285+.085*np.sin(a)],.006,X,4,False)
    ca=r.uniform(0,6); [(cyl(m,(s*.062,-.10,.285),(s*.075,-.10+s*.17*np.cos(ca),.285+s*.17*np.sin(ca)),.009,X,6),bx(m,(s*.125,-.10+s*.17*np.cos(ca),.285+s*.17*np.sin(ca)),(.09,.075,.022),K,.005)) for s in(-1,1)]
    P=[(.052,-.53+.032*np.sin(q)*-1,W+.032*np.cos(q)) for q in np.linspace(0,PI,6)]+[(.052,-.10+.09*np.cos(q),.285+.09*np.sin(q)) for q in np.linspace(-PI/2,PI/2,9)]; tb(m,P+P[:1],.004,'street_castiron',4,False); bx(m,(.066,-.30,.372),(.006,.42,.05),'street_iron',.003,R=_R(rx=-.02))
    tb(m,[(s*.055,-.46,.72) for s in(-1,)]+[(-.055,-.86,.72),(.055,-.86,.72),(.055,-.46,.72)],.005,'street_iron',6); cyl(m,[(x,-.46,.722) for x in(-.028,0,.028)],[(x,-.86,.722) for x in(-.028,0,.028)],.004,'street_iron',5); cyl(m,[(s*.055,-.72,.72) for s in(-1,1)],[(s*.05,-.53,W) for s in(-1,1)],.004,'street_iron',5); cyl(m,(-.05,-.22,.27),(-.15,-.16,.0),.007,X,6); bx(m,(0,-.875,.66),(.06,.015,.04),'street_c0',.006)
    f=Mesh(); fw=Mesh(); wheel(fw); guard(fw,PI*.92,PI*.18); _mg(f,fw,(0,.045,-.30)); [tb(f,spl([(0,-.0,.06),(s*.045,.0,.02),(s*.052,.01,-.10),(s*.052,.045,-.30)],4),.0105,C,8) for s in(-1,1)]; cyl(f,(0,-.0,.05),(0,-.085,.42),.0125,X,8); cyl(f,(0,-.075,.38),(0,-.02,.42),.013,X,8); hb=spl([(-.29,-.22,.42),(-.285,-.10,.43),(-.18,-.02,.45),(0,-.01,.42),(.18,-.02,.45),(.285,-.10,.43),(.29,-.22,.42)],5); tb(f,hb,.0105,X,8); [cyl(f,(s*.29,-.24,.42),(s*.287,-.11,.43),.016,K,8) for s in(-1,1)]; [tb(f,[(s*.27,-.09,.43),(s*.245,-.13,.405),(s*.25,-.20,.40)],.005,X,5) for s in(-1,1)]; tb(f,spl([(-.24,-.09,.42),(-.12,.06,.40),(-.01,.045,.22),(-.02,.03,.08)],5),.003,K,5); lat(f,[(0,0),(.028,.005),(.032,.03),(.02,.05),(0,.055)],'street_iron',10,(0,.05,.14))
    if seed%2:
        w,d,h=.34,.25,.22; z0,y0=.20,.19; B=rrect(w*.82,d*.82,.04,2); T=rrect(w,d,.05,2); n=len(B); [tb(f,np.c_[(np.r_[Q,Q[:1]]*1.0),np.full(n+1,z)]+[0,y0,0],.004,'street_iron',4,False) for Q,z in((B,z0),((B+T)/2,z0+h/2),(T,z0+h))]; cyl(f,np.c_[B,np.full(n,z0)]+[0,y0,0],np.c_[T,np.full(n,z0+h)]+[0,y0,0],.002,'street_iron',3,False); cyl(f,[(x,y0-d*.4,z0) for x in np.linspace(-.12,.12,7)],[(x,y0+d*.4,z0) for x in np.linspace(-.12,.12,7)],.002,'street_iron',3,False)
    _mg(m,f,(0,.495,.655),0) if abs(st)<1e-3 else m.merge(f,xform((0,.42,.655),st)@xform((0,.0,0)) if 0 else xform((0,.36,.70),st)@xform((0,.125,-.045))); return m
def bike_rack(n=4,seed=0):
    """steel hoop rack along x with n parked bicycles standing across it"""
    m=Mesh(); r=np.random.default_rng(seed); dx=.72; W=(n-1)*dx
    for i in range(n):
        x=-W/2+i*dx; P=spl([(x,-.38,0),(x,-.38,.55),(x,-.30,.74),(x,-.15,.80),(x,.15,.80),(x,.30,.74),(x,.38,.55),(x,.38,0)],5); tb(m,P,.022,'street_inox',10); [lat(m,[(.055,0),(.055,.010),(.024,.014)],'street_inox',12,(x,y,0)) for y in(-.38,.38)]
        b=bicycle([1,3,4,7,0,8][int(r.integers(6))] if i else 6,seed*7+i); fl=r.random()<.45; _mg(m,b,(x+.13,r.uniform(-.10,.10),0),(PI if fl else 0)+r.uniform(-.06,.06),1.,ry=r.uniform(.03,.07)*(-1 if not fl else 1)); t=np.linspace(0,1,16); a=t*2*PI; tb(m,np.c_[x+.06+.09*np.cos(a),-.10+.05*np.sin(2*a),.50+.13*np.sin(a)],.008,f'street_c{r.integers(9)}',6,False)
    return m
def planter(w=1.6,d=.6,h=.62,seed=0):
    """stone-grey planter box with dense low shrubs and a few flowers"""
    m=Mesh(); r=np.random.default_rng(seed); q=lambda s,z:np.c_[rrect(w+s,d+s,.05,3),np.full(16,z)]; gridc(m,np.stack([q(-.14,0),q(-.14,.05),q(-.02,.055),q(0,.09),q(0,h-.09),q(.05,h-.08),q(.05,h),q(-.10,h),q(-.10,h-.07)]),'stone_dark' if 0 else 'street_conc_b',True,ang=30); m.add(q(-.10,h-.07),earclip(rrect(w-.1,d-.1,.05,3)),'soil')
    _foliage(m,(0,0,h-.08),(w*.5-.02,d*.5,.42),900,r); _blooms(m,np.c_[r.uniform(-w*.45,w*.45,26),r.uniform(-d*.42,d*.42,26),h+.20+r.uniform(0,.14,26)],.024,r,r.choice([5,11,3,0],26)); return m
def _foliage(m,c,e,n,r,L=.075,mat=('street_leaf','street_leaf_b')):
    """n leaves (4 tris each) filling a half ellipsoid of radii e, pointing outward"""
    a=r.uniform(0,2*PI,n); z=r.random(n); q=r.uniform(.55,1.,n); d=np.c_[np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z]; bump=1+.22*np.sin(d[:,0]*9+c[0]*7)*np.sin(d[:,1]*7+1); p=np.asarray(c)+d*q[:,None]*np.asarray(e)*bump[:,None]; t=d+r.normal(0,.55,(n,3)); t[:,2]+=.3; t/=np.linalg.norm(t,axis=1,keepdims=True); s=np.cross(t,r.normal(0,1,(n,3))); s/=np.linalg.norm(s,axis=1,keepdims=True); u=np.cross(s,t); l=L*r.uniform(.7,1.35,n)[:,None]; w=l*.24
    V=np.stack([p,p+t*l*.5+s*w+u*w*.35,p+t*l,p+t*l*.5-s*w+u*w*.35,p+t*l*.5],1); T=np.array([(0,1,4),(1,2,4),(2,3,4),(3,0,4)]); uv=np.repeat(r.random((n,2))[:,None]+.001,5,1); m.add(V,(T[None]+np.arange(n)[:,None,None]*5).reshape(-1,3),np.repeat(np.asarray(mat,object)[r.integers(len(mat),size=n)],4),uv); return m
def _blooms(m,P,rad,r,cols,stem=None):
    """flower heads: two whorls of petals (24 tris) + centre"""
    n=len(P); k=6; a=np.arange(k)/k*2*PI; rad=np.broadcast_to(rad,(n,))*r.uniform(.8,1.25,n); tl=np.c_[r.normal(0,.35,(n,2)),np.ones(n)]; tl/=np.linalg.norm(tl,axis=1,keepdims=True); x=np.cross(tl,[0,1.,0]); x/=np.linalg.norm(x,axis=1,keepdims=True); y=np.cross(tl,x); V=[];T=[];o=0
    for ly,(sc,up,ph) in enumerate(((1.,.25,0),(.62,.60,.5))):
        for q in a+ph: f=lambda b,rr,h:P+(x*np.cos(b)+y*np.sin(b))*(rad*rr*sc)[:,None]+tl*(rad*h)[:,None]; V+=[f(q,0,0),f(q-.42,.62,up*.8),f(q,1.,up*1.2),f(q+.42,.62,up*.8)]; T+=[(o,o+1,o+2),(o,o+2,o+3)]; o+=4
    V=np.stack(V,1); m.add(V,(np.array(T)[None]+np.arange(n)[:,None,None]*o).reshape(-1,3),np.repeat(np.array([f'street_c{c}' for c in cols],object),len(T)))
    if stem is not None: cyl(m,stem,P,.0022,'street_leaf',3,False)
def manhole(r=.33):
    """cast cover with raised stud pattern and frame, sits 4 to 9 mm above the road"""
    m=Mesh(); C='street_castiron'; lat(m,[(r+.075,.0005),(r+.070,.006),(r+.012,.008),(r+.010,.002)],C,36); lat(m,[(r+.010,.0025),(r+.002,.0025)],'street_pit',36); lat(m,[(r+.002,.002),(r,.0075),(r-.02,.008),(r-.024,.005),(0,.005)],C,36); g=np.arange(-9,10)*.034; X,Y=np.meshgrid(g,g); k=np.hypot(X,Y)<r-.045; X,Y=X[k],Y[k]; al=(np.round((X+Y)/.034).astype(int)%2)*PI/2; bxs(m,np.c_[X,Y,np.full(len(X),.0062)],[(.024,.011,.006)],C,0,rz=al+PI/4); [bx(m,(s*(r-.05),0,.007),(.05,.022,.004),'street_pit',0) for s in(-1,1)]; return m
def drain_grate(w=.42,l=.62):
    """gutter grate, bars across, w along x, l along y, 8 mm proud"""
    m=Mesh(); C='street_castiron'; bx(m,(0,0,.0015),(w-.03,l-.03,.001),'street_pit',0); [bx(m,(s*(w/2-.0175),0,.004),(.035,l,.009),C,.002) for s in(-1,1)]; [bx(m,(0,s*(l/2-.0175),.004),(w,.035,.009),C,.002) for s in(-1,0,1)]; n=int(l/.036); y=np.linspace(-l/2+.05,l/2-.05,n); bxs(m,np.c_[y*0,y,y*0+.0035],[(w-.06,.014,.007)],C,.002); return m
def tree_grate(size=1.5,hole=.30):
    """cast-iron tree grate, four quarters with slotted rings, soil below, 1 cm proud"""
    m=Mesh(); C='street_castiron'; h=size/2; m.quad((-h,-h,.001),(h,-h,.001),(h,h,.001),(-h,h,.001),'soil'); [bx(m,(q*(h-.03),0,.006),(.06,size,.012),C,.003) for q in(-1,1)]; [bx(m,(0,q*(h-.03),.006),(size,.06,.012),C,.003) for q in(-1,1)]; [bx(m,(q*(h+hole)/2,0,.0065),(h-hole,.05,.012),C,.002) for q in(-1,1)]; [bx(m,(0,q*(h+hole)/2,.0065),(.05,h-hole,.012),C,.002) for q in(-1,1)]
    for R_ in np.arange(hole,h-.05,.045): lat(m,[(R_,.001),(R_,.009),(R_+.022,.009),(R_+.022,.001)],C,40)
    a=np.arange(16)/16*2*PI+PI/16; r1=(h-.05); bxs(m,np.c_[(hole+r1)/2*np.cos(a),(hole+r1)/2*np.sin(a),np.full(16,.006)],[(r1-hole,.028,.010)],C,0,rz=a); return m
def wires(p0,p1,sag=.5,r=.012,mat='street_rubber',n=24,k=5):
    """hanging cable between two points (parabola)"""
    m=Mesh(); t=np.linspace(0,1,n)[:,None]; P=np.asarray(p0,float)*(1-t)+np.asarray(p1,float)*t; P[:,2]-=sag*4*t[:,0]*(1-t[:,0]); return tb(m,P,r,mat,k)
def _script(m,x,y,z,g,n,r,mat='street_white'):
    """n invented glyphs of height g from strokes, on a wall facing -y, lower left corner x,z"""
    C=[];S_=[]; w=g*.12; u=g*.30; v=g*.27
    for i in range(n):
        if i and r.random()<.12: continue
        x0=x+i*g*.80
        for k in range(int(r.integers(4,6))):
            h=k%2==0; a=int(r.integers(0,2 if h else 3)); b=int(r.integers(0,4 if h else 3)); l=int(r.integers(1,(2-a if h else 3-b)+1)); px,pz=x0+a*u*.85,z+w+b*v; e=l*(u*.85 if h else v); C.append((px+(e/2 if h else 0),y,pz+(0 if h else e/2))); S_.append((e+w if h else w,.0012,w if h else e+w))
    return bxs(m,C,S_,mat,0)
def _panel(m,x,z,w,h,kind,seed,y=0.):
    """abstract road sign board facing -y"""
    I='street_grey'; r=np.random.default_rng(seed); ext(m,rrect(w,h,.10,5)+[x,z],y-.02,y+.02,I,'y'); f=Mesh()
    if kind=='led':
        ext(m,rrect(w-.06,h-.06,.05,3)+[x,z],y-.10,y+.08,'street_iron','y'); rows=2 if h>1.1 else 1; g=h*.74/rows;
        for q in range(rows): zz=z+h*.37-g*(q+1); n=int((w-.4)/(g*.72)); ww=n*g*.72; m.quad((x-ww/2,y-.106,zz+.06*g),(x+ww/2,y-.106,zz+.06*g),(x+ww/2,y-.106,zz+.94*g),(x-ww/2,y-.106,zz+.94*g),'street_sign_amber',((q*31,0),(q*31+n,0),(q*31+n,1),(q*31,1)))
        return
    F='street_signface' if kind==0 else 'street_signface_g'; p=rrect(w-.03,h-.03,.09,5)+[x,z]; m.add(np.c_[p[:,0],np.full(len(p),y-.022),p[:,1]],earclip(p),F); a=rrect(w-.08,h-.08,.08,5)+[x,z]; b=rrect(w-.13,h-.13,.06,5)+[x,z]; gridc(m,np.stack([np.c_[a[:,0],np.full(len(a),y-.0235),a[:,1]],np.c_[b[:,0],np.full(len(b),y-.0235),b[:,1]]]),'street_white',True)
    g=h*.24; L=x-w/2+.30
    for q in range(2): n=int(r.integers(4,7)); _script(m,L,y-.0232-.0006*q,z+h*(.10 if q==0 else -.30),g*(1. if q==0 else .85),n,r)
    ax=x+w/2-.74; s=h*.30; m.add([(ax+a*s,y-.024,z-.05+b*s) for a,b in((-.14,-1.05),(.14,-1.05),(.14,.35),(.62,.35),(0,1.15),(-.62,.35),(-.14,.35))],[(0,1,2),(0,2,6),(5,3,4)],'street_white')
def gantry(span=22.,clear=5.9,panels=None,seed=0):
    """overhead sign gantry across the road along x (legs at +-span/2), panels face -y: abstract script and arrows, one amber LED board, walkway, floodlights (3 lights)"""
    m=Mesh(); G='street_galv'; X=span/2; z0,z1=clear+.25,clear+1.55
    for s in(-1,1):
        for y in(-.45,.45): cyl(m,(s*X,y,.35),(s*X,y,z1+.1),.10,G,14); bx(m,(s*X,y,.36),(.34,.34,.03),G); _bolts(m,[(s*X+a*.13,y+b*.13,.375) for a in(-1,1) for b in(-1,1)],.014,.05)
        bx(m,(s*X,0,.17),(.85,1.75,.36),'concrete',.03); zz=np.arange(1.0,z1-.4,1.25); cyl(m,np.c_[np.full(len(zz),s*X),np.full(len(zz),-.45),zz],np.c_[np.full(len(zz),s*X),np.full(len(zz),.45),zz+np.where(np.arange(len(zz))%2,0,1.25)*0+1.0],.028,G,8,False); cyl(m,np.c_[np.full(len(zz),s*X),np.full(len(zz),-.45),zz],np.c_[np.full(len(zz),s*X),np.full(len(zz),.45),zz],.028,G,8,False)
    C=[(y,z) for y in(-.45,.45) for z in(z0,z1)]; cyl(m,[(-X-.15,y,z) for y,z in C],[(X+.15,y,z) for y,z in C],.062,G,12); n=int(round(span/1.35)); x=np.linspace(-X,X,n+1); o=np.arange(n)%2
    for y in(-.45,.45): cyl(m,np.c_[x[:-1],np.full(n,y),np.where(o,z0,z1)],np.c_[x[1:],np.full(n,y),np.where(o,z1,z0)],.026,G,8,False); cyl(m,np.c_[x,np.full(n+1,y),np.full(n+1,z0)],np.c_[x,np.full(n+1,y),np.full(n+1,z1)],.022,G,8,False)
    for z in(z0,z1): cyl(m,np.c_[x,np.full(n+1,-.45),np.full(n+1,z)],np.c_[x,np.full(n+1,.45),np.full(n+1,z)],.022,G,8,False); cyl(m,np.c_[x[:-1],np.where(o,-.45,.45),np.full(n,z)],np.c_[x[1:],np.where(o,.45,-.45),np.full(n,z)],.018,G,8,False)
    b=np.arange(-X+.2,X-.2,.05); bxs(m,np.c_[b,np.full(len(b),0.),np.full(len(b),z0+.08)],[(.006,.62,.03)],G,0); cyl(m,[(-X,.62,z1+.45),(-X,.62,z1+.95)],[(X,.62,z1+.45),(X,.62,z1+.95)],.018,G,8); cyl(m,np.c_[x,np.full(n+1,.50),np.full(n+1,z1)],np.c_[x,np.full(n+1,.62),np.full(n+1,z1+.95)],.016,G,6)
    P=panels or [(-span*.31,5.2,2.5,0),(0,5.0,1.5,'led'),(span*.31,5.2,2.5,1)]
    for i,(px,w,h,k) in enumerate(P):
        z=(z0+z1)/2+.1; _panel(m,px,z,w,h,k,seed+i*3,-.72); [bx(m,(px+s*w*.33,-.60,z),(.07,.20,min(h,1.7)),G,.006) for s in(-1,1)]
        if k!='led':
            for s in(-1,1): fx=px+s*w*.27; tb(m,[(fx,-.45,z0),(fx,-1.35,z-h/2-.30)],.018,G,6); bx(m,(fx,-1.40,z-h/2-.28),(.42,.14,.07),'street_iron',.01,R=_R(rx=-.7)); m.quad((fx-.18,-1.40,z-h/2-.235),(fx+.18,-1.40,z-h/2-.235),(fx+.18,-1.35,z-h/2-.205),(fx-.18,-1.35,z-h/2-.205),'lamp_white')
            m.light((px,-1.45,z-h/2-.20),(1,.86,.68),4.5,r=.06,d=(0,.55,1),cone=72,rng=8)
    return m
# ---------------------------------------------------------------- bus shelter and kiosk
def bus_shelter(w=4.8,d=1.65,h=2.62,seed=0,passengers=False):
    """glass bus shelter open to -y, back and side glass, thin roof with light panel, bench, double-sided lit advert at the +x end, route panel. 2 downlights + 1 advert light"""
    m=Mesh(); I='street_steel'; X=w/2; Y=d/2
    for x in(-X+.10,-X/3,X/3,X-.10): bx(m,(x,Y-.08,h/2),(.075,.075,h),I,.012); bx(m,(x,Y-.08,.012),(.17,.17,.024),I); _bolts(m,[(x+a*.062,Y-.08+b*.062,.024) for a in(-1,1) for b in(-1,1)],.007,.02)
    P=np.array([(-Y-.28,h+.035),(-Y-.25,h),(Y-.25,h-.01),(Y+.06,h+.02),(Y+.08,h+.10),(Y+.02,h+.14),(0,h+.155),(-Y-.22,h+.125),(-Y-.28,h+.085)]); ext(m,P,-X-.12,X+.12,I,'x',ang=25); cyl(m,(-X-.05,Y+.09,h+.06),(X+.05,Y+.09,h+.06),.035,I,8); cyl(m,(-X+.10,Y+.05,h+.04),(-X+.10,Y+.05,.05),.028,I,8)
    for y in(-.62,.18): bx(m,(0,y,h-.012),(w-.5,.13,.022),'street_white',.004); m.quad((-X+.30,y-.05,h-.0245),(X-.30,y-.05,h-.0245),(X-.30,y+.05,h-.0245),(-X+.30,y+.05,h-.0245),'street_glow_white')
    m.quad((-X-.05,-Y-.2,h-.0125),(X+.05,-Y-.2,h-.0125),(X+.05,Y-.2,h-.0125),(-X-.05,Y-.2,h-.0125),'street_white')
    xs=[-X+.10,-X/3,X/3,X-.10]
    for a,b in zip(xs[:-1],xs[1:]):
        a+=.05;b-=.05; y=Y-.08; m.quad((a,y,.16),(b,y,.16),(b,y,h-.14),(a,y,h-.14),'glass_wet',((0,0),(b-a,0),(b-a,h),(0,h))); [bx(m,((a+b)/2,y,z),(b-a,.035,.030),I,.005) for z in(.15,h-.13)]; q=np.arange(a+.12,b-.08,.115); bxs(m,np.c_[q,np.full(len(q),y-.003),np.full(len(q),1.42)],[(.055,.0012,.055)],'street_white',0,R=_R(ry=PI/4)); [cyl(m,(x,y-.02,z),(x,y+.02,z),.016,'street_inox',10) for x in(a+.02,b-.02) for z in(.5,1.95)]
    x=-X+.10; m.quad((x,-Y+.35,.16),(x,Y-.13,.16),(x,Y-.13,h-.14),(x,-Y+.35,h-.14),'glass_wet',((0,0),(1.2,0),(1.2,h),(0,h))); bx(m,(x,-Y+.32,h/2),(.05,.05,h),I,.01); [bx(m,(x,(.45-.13)/2,z),(.035,d-.55,.03),I,.005) for z in(.15,h-.13)]
    # advert
    x=X-.10; ah=1.86; aw=1.24; yc=-.06; bx(m,(x,yc,1.24),(.17,aw+.14,ah+.30),I,.022); bx(m,(x,yc,.06),(.13,aw-.1,.12),I)
    for s,mt in((-1,'street_ad0'),(1,'street_ad1')): X_=x+s*.0865; a,b=(yc+aw/2,yc-aw/2) if s<0 else (yc-aw/2,yc+aw/2); m.quad((X_,a,1.24-ah/2),(X_,b,1.24-ah/2),(X_,b,1.24+ah/2),(X_,a,1.24+ah/2),mt); X2=x+s*.092; m.quad((X2,a,1.24-ah/2),(X2,b,1.24-ah/2),(X2,b,1.24+ah/2),(X2,a,1.24+ah/2),'glass')
    bx(m,(-.55,Y-.32,.455),(2.3,.32,.035),'street_wood1',.008); bx(m,(-.55,Y-.32,.432),(2.2,.10,.02),I); [tb(m,[(x,Y-.32,.43),(x,Y-.32,0)],.022,'street_inox',8) for x in(-1.45,-.55,.35)]; [tb(m,spl([(x,Y-.46,.47),(x,Y-.45,.62),(x,Y-.32,.66),(x,Y-.20,.62),(x,Y-.18,.47)],4),.012,'street_inox',6) for x in(-.95,-.15)]
    # route panel
    bx(m,(1.05,Y-.125,1.50),(.62,.03,.95),'street_white',.006); m.quad((.77,Y-.1415,1.76),(1.33,Y-.1415,1.76),(1.33,Y-.1415,1.92),(.77,Y-.1415,1.92),'street_sign_warm',((0,0),(4,0),(4,1),(0,1))); r=np.random.default_rng(seed); z=np.linspace(1.10,1.70,12); L=r.uniform(.18,.40,12); bxs(m,np.c_[.79+L/2,np.full(12,Y-.1412),z],np.c_[L,np.full(12,.001),np.full(12,.016)],'street_c7',0); [bx(m,(1.26,Y-.1412,q),(.08,.001,.026),f'street_c{int(r.integers(6))}',0) for q in z[::2]]
    bx(m,(-X+.6,-Y-.10,h+.30),(.9,.09,.26),'street_iron',.015); [m.quad((-X+.6+s*.40,-Y-.10+s*.0465,h+.21),(-X+.6-s*.40,-Y-.10+s*.0465,h+.21),(-X+.6-s*.40,-Y-.10+s*.0465,h+.39),(-X+.6+s*.40,-Y-.10+s*.0465,h+.39),'street_sign_amber',((40,0),(46,0),(46,1),(40,1))) for s in(-1,1)]; [cyl(m,(x,-Y-.10,h+.08),(x,-Y-.10,h+.18),.014,I,6) for x in(-X+.35,-X+.85)]
    m.light((-1.2,-.10,h-.05),(1,.84,.66),11,r=.12,cone=82,rng=14); m.light((1.2,-.10,h-.05),(1,.84,.66),11,r=.12,cone=82,rng=14)
    if passengers: _person(m,(-1.3,Y-.34,0),0,1.70,seat=True,seed=3); _person(m,(.9,-.2,0),.3,1.78,seed=5); _person(m,(-.2,-.35,0),-.4,1.66,seed=8)
    return m
def _mags(m,x0,x1,y,z,r,w=.215,h=.285,tilt=-.28):
    """row of magazines leaning on a shelf, facing -y"""
    n=int((x1-x0)/(w+.012)); R=_R(rx=tilt)
    for i in range(n):
        if r.random()<.06: continue
        c=np.array([x0+(i+.5)*(x1-x0)/n+r.normal(0,.004),y+r.uniform(-.006,.006),z+h/2]); k=r.integers(12); s=r.uniform(.92,1.03); q=int(r.integers(1,4)); Ri=R@_R(ry=r.normal(0,.02))
        for t in range(q): bx(m,c+R@[r.normal(0,.004),.004*t,r.normal(0,.004)],(w*s,.0035,h*s),f'street_c{k}' if t==0 else 'street_c3',0,R=Ri)
        f=lambda dx,dz,sx,sz,col:bx(m,c+Ri@np.array([dx*w,-.0024,dz*h]),(sx*w,.0008,sz*h),f'street_c{col}',0,R=Ri); f(0,.36,.78,.12,int(r.choice([3,9,2,7]))); f(r.uniform(-.12,.12),-.06,r.uniform(.45,.75),r.uniform(.35,.5),int(r.integers(12))); f(-.18,-.40,.42,.04,3); f(.2,-.34,.3,.03,9)
def kiosk(kind=0,seed=0,w=3.3,d=2.1):
    """warm lit street kiosk open to -y. kind 0 news and drinks, 1 flowers. Steel body with panels, counter, striped awning, lit sign band, goods, vendor. 2 lights inside"""
    m=Mesh(); r=np.random.default_rng(seed+kind*50); G='street_green' if kind==0 else 'street_steel'; X=w/2; Y=d/2; zs=.96; zt=2.44; zr=2.82
    bx(m,(0,0,.05),(w+.06,d+.06,.10),'street_iron',.01); W='street_wood0'
    # shell: back, sides, front parapet
    bx(m,(0,Y-.03,zr/2+.05),(w,.06,zr-.1),G,.006); [bx(m,(s*(X-.03),0,zr/2+.05),(.06,d,zr-.1),G,.006) for s in(-1,1)]; bx(m,(0,-Y+.03,(zs+.1)/2),(w,.06,zs-.1),G,.006); bx(m,(0,-Y+.03,(zt+zr)/2),(w,.06,zr-zt),G,.006); bx(m,(0,0,.11),(w-.1,d-.1,.02),'street_tr_floor',0); bx(m,(0,0,zr-.05),(w,d,.05),W,0)
    m.quad((-X+.061,Y-.062,.1),(X-.061,Y-.062,.1),(X-.061,Y-.062,zr-.08),(-X+.061,Y-.062,zr-.08),W); [m.quad((s*(X-.062),-Y+.06,.1),(s*(X-.062),Y-.06,.1),(s*(X-.062),Y-.06,zr-.08),(s*(X-.062),-Y+.06,zr-.08),W) for s in(-1,1)]
    # corner posts and panel mouldings
    [bx(m,(a*(X-.0),b*(Y-.0),zr/2+.06),(.085,.085,zr-.06),'street_iron',.014) for a in(-1,1) for b in(-1,1)]; n=4
    for i in range(n): x=-X+(i+.5)*w/n; [bx(m,(x+s*(w/n/2-.07),-Y-.006,.53),(.022,.018,.70),G,.005) for s in(-1,1)]; [bx(m,(x,-Y-.006,z),(w/n-.12,.018,.022),G,.005) for z in(.18,.88)]
    for s in(-1,1):
        for i in range(3): y=-Y+(i+.5)*d/3; [bx(m,(s*(X+.006),y+q*(d/6-.06),1.3),(.018,.022,2.1),G,.005) for q in(-1,1)]; [bx(m,(s*(X+.006),y,z),(.018,d/3-.10,.022),G,.005) for z in(.25,1.15,2.35)]
    # roof: cornice, low hipped lid, vent, cooling unit
    q=lambda e,z:np.c_[rect(w+e,d+e),np.full(4,z)]; gridc(m,np.stack([q(0,zr-.02),q(.10,zr),q(.10,zr+.05),q(.18,zr+.07),q(.18,zr+.13),q(.10,zr+.16),q(-.6,zr+.34),q(-.75,zr+.35)]),'street_iron',True,ang=20); m.cap(rect(w-.75,d-.75),zr+.35,'street_iron'); bx(m,(.7,.25,zr+.47),(.62,.42,.30),'street_grey',.02); tor(m,(.7,.03,zr+.47),.11,.008,'street_iron',18,5,1); tor(m,(.7,.03,zr+.47),.05,.006,'street_iron',12,5,1); lat(m,[(.06,zr+.3),(.06,zr+.55),(.11,zr+.56),(.11,zr+.60),(0,zr+.66)],'street_galv',12,(-.8,.2,0))
    # lit sign band
    bx(m,(0,-Y-.05,(zt+zr)/2+.02),(w-.3,.10,.30),'street_iron',.012); n=11; m.quad((-X+.2,-Y-.1015,zt+.09),(X-.2,-Y-.1015,zt+.09),(X-.2,-Y-.1015,zt+.33),(-X+.2,-Y-.1015,zt+.33),'street_sign_warm',((seed*20,0),(seed*20+n,0),(seed*20+n,1),(seed*20,1)))
    # awning: striped cloth with scalloped valance, on arms
    k=22; x=np.linspace(-X+.05,X-.05,k*4+1); u=np.linspace(0,1,9); sagx=-.012*np.abs(np.sin((x+X)/(w-.1)*PI*3)); P=np.stack([np.c_[x,np.full(len(x),-Y-.11-1.02*t),zt+.02-.28*t+.03*t*t+sagx*np.sin(t*PI)*2] for t in u]); sc=.035*np.abs(np.sin((np.arange(len(x)))/4*PI)); V=np.stack([np.c_[x,np.full(len(x),-Y-1.13-.006*q),zt-.23-.12*q-sc*q] for q in(0,.5,1)]); mt=np.array(['street_awn_a','street_awn_b'],object)[(np.arange(k*4)//4)%2]; gridc(m,P,np.tile(mt,(8,1)),ang=60); gridc(m,V,np.tile(mt,(2,1)),ang=60); cyl(m,(-X+.05,-Y-1.13,zt-.235),(X-.05,-Y-1.13,zt-.235),.014,'street_galv',8); [tb(m,[(s*(X-.07),-Y-.02,zt-.42),(s*(X-.07),-Y-1.11,zt-.245)],.011,'street_galv',6) for s in(-1,1)]
    # interior light and vendor
    for y in(-.45,.45): bx(m,(0,y,zr-.09),(w-.6,.12,.03),'street_white',.004); m.quad((-X+.32,y-.05,zr-.107),(X-.32,y-.05,zr-.107),(X-.32,y+.05,zr-.107),(-X+.32,y+.05,zr-.107),'street_glow_warm')
    m.light((-.75,-.2,zr-.20),(1,.70,.42),5.5,r=.12,rng=14); m.light((.75,-.2,zr-.20),(1,.70,.42),5.5,r=.12,rng=14); _person(m,(.55,.15,.12),.2,1.70,'street_cl2',seed=4+seed)
    bx(m,(0,-Y-.12,zs),(w-.06,.48,.045),'street_wood1',.008); [bx(m,(x,-Y-.13,zs-.12),(.03,.30,.20),'street_iron',.005) for x in(-X+.2,0,X-.2)]
    # back wall shelves
    for z in(.95,1.30,1.65,1.98,2.30):
        bx(m,(0,Y-.20,z),(w-.2,.26,.022),'street_wood2',.004)
        if kind==0:
            if z<1.5: _mags(m,-X+.15,X-.15,Y-.22,z+.012,r)
            else: k=int((w-.35)/.075); x=np.linspace(-X+.2,X-.2,k)+r.normal(0,.006,k); c=np.repeat(r.integers(0,12,k),r.integers(2,7,k))[:k]; kp=r.random(k)>.09; c,x=c[kp],x[kp]; [(lat(m,[(.028,0),(.031,.01),(.031,.15),(.012,.19),(.012,.215),(0,.216)],f'street_c{a}',9,(b,Y-.20,z+.011)) if z<1.7 or z>2.2 else bx(m,(b,Y-.20+r.normal(0,.008),z+.011+(.13+.05*(a%4))/2),(.066,.12,.13+.05*(a%4)),f'street_c{a}',.004)) for a,b in zip(c,x)]
        else: [_bucket(m,(x,Y-.22,z+.01),r,.55) for x in np.arange(-X+.3,X-.2,.36)] if z<2.2 else None
    if kind==0:
        for i,(y,z) in enumerate(((-Y-.22,zs+.025),(-Y-.04,zs+.085))): _mags(m,-X+.12,X-1.05,y,z,r,tilt=-1.05)
        bx(m,(X-.62,-Y-.10,zs+.16),(.62,.34,.26),'street_inox',.012); m.quad((X-.90,-Y-.272,zs+.05),(X-.34,-Y-.272,zs+.05),(X-.34,-Y-.272,zs+.27),(X-.90,-Y-.272,zs+.27),'street_panel_white')
        for i in range(14): bx(m,(X-.88+.055*(i%7)+.12,-Y-.276,zs+.10+.10*(i//7)),(.04,.004,.07),f'street_c{r.integers(12)}',.001)
        # side racks and paper stacks on the ground, crates
        for q in range(4): bx(m,(-X-.17,0,.42+q*.42),(.025,d-.3,.03),'street_galv',.003) if 0 else None
        a=Mesh(); [bx(a,(0,.02+.055*q,.30+.36*q),(1.5,.09,.018),'street_galv',.003) for q in range(5)]; [bx(a,(s*.75,.16,.95),(.03,.05,1.9),'street_iron',.005) for s in(-1,1)]; [_mags(a,-.73,.73,.02+.055*q,.31+.36*q,r) for q in range(5)]; _mg(m,a,(-X-.24,0,0),-PI/2)
        for i in range(5): x=-X+.3+i*.42; bx(m,(x,-Y-.35,.10+.05*(i%3)),(.33,.27,.10+.10*(i%3)),'street_c3',.006,rz=r.normal(0,.08)); bx(m,(x,-Y-.35,.155+.10*(i%3)),(.24,.20,.004),f'street_c{r.integers(12)}',0)
    else:
        for i in range(8): _bucket(m,(-X+.22+i*.41,-Y-.13,zs+.02),r,.62)
        a=Mesh(); [bx(a,(0,-Y-.42-.36*q,.60-.26*q),(w+.5,.36,.025),'street_wood0',.005) for q in range(3)]; [bx(a,(x,-Y-.78,.26),(.03,1.1,.03),'street_iron',.004) for x in(-X,0,X)]; [cyl(a,(x,y,0),(x,y,z),.014,'street_iron',6) for x in(-X-.15,0,X+.15) for y,z in((-Y-.30,.58),(-Y-.66,.32))]; m.merge(a)
        for q in range(3): [_bucket(m,(x+r.normal(0,.02),-Y-.42-.36*q,.615-.26*q),r,1.) for x in np.arange(-X-.10,X+.2,.37)]
    return m
def _bucket(m,p,r,s=1.):
    """zinc bucket with one bouquet, about 0.55 m tall"""
    a=Mesh(); lat(a,[(.085,0),(.090,.01),(.115,.24),(.121,.245),(.121,.255),(.110,.25),(.108,.20)],'street_galv',14); n=int(r.integers(12,20)); c=int(r.choice([0,5,11,3,2,6,9])); t=r.uniform(0,2*PI,n); q=np.sqrt(r.random(n))*.17; P=np.c_[q*np.cos(t),q*np.sin(t),.52-.9*q*q*3+r.uniform(-.05,.05,n)]; _blooms(a,P,.042,r,np.where(r.random(n)<.85,c,3),np.c_[P[:,:2]*.35,np.full(n,.2)]); _foliage(a,(0,0,.24),(.15,.15,.24),46,r,.11); return _mg(m,a,p,r.uniform(0,6),s)
# ---------------------------------------------------------------- road
def _paint(m,P,mat='street_paint',z=.004,wear=.22,seed=0):
    """worn paint sheet from a (H,W,2) vertex grid: cells chip off where the noise says so, more at the rims"""
    P=np.asarray(P,float); H,W=P.shape[:2]; r=np.random.default_rng(seed); J=r.normal(0,.0075,P.shape); J[[0,-1]]*=.35; J[:,[0,-1]]*=.35; Q=P+J; t=_gt(H,W); c=P.reshape(-1,2)[t].mean(1); x,y=c[:,0],c[:,1]; n=.34*_vn(x*.9,y*.45,seed)+.40*_vn(x*9,y*7,seed+3)+.26*r.random(len(x)); ii=np.arange(H*W).reshape(H,W); rim=np.zeros(H*W); rim[ii[:,[0,-1]].ravel()]=1; w=wear+.018*rim[t].sum(1); t=t[n>w]
    if len(t): u,i=np.unique(t,return_inverse=True); V=np.c_[Q.reshape(-1,2),np.full(H*W,z)][u]; m.add(V,i.reshape(-1,3),mat,V[:,:2])
def _band(x0,x1,y0,y1,c=.05): nx=max(2,int(round((x1-x0)/min(c,.036 if x1-x0<.3 else c)))+1); ny=max(2,int(round((y1-y0)/c))+1); X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); return np.stack([X,Y],-1)
def _arrow(m,x,y,kind=0,s=1,seed=0,wear=.24):
    """lane arrow 4.2 m long pointing +y (s=1) or -y (s=-1). kind 0 straight, 1 right, -1 left, 2 straight+right"""
    def put(G): G=np.asarray(G,float); _paint(m,G*s+[x,y],seed=seed,wear=wear)
    def head(c,a,L=1.2,w=.52): t=np.linspace(0,1,22)[:,None]; u=np.linspace(-1,1,16)[None]; X=u*w*(1-t)*1.; Y=np.broadcast_to(t*L,X.shape); put(np.stack([c[0]+X*np.cos(a)-Y*np.sin(a),c[1]+X*np.sin(a)+Y*np.cos(a)],-1))
    if kind in(0,2): put(_band(-.085,.085,-2.1,.9,.045)); head((0,.9),0.)
    if kind:
        q=-1 if kind==-1 else 1
        y0=-1.0 if kind==2 else -.1
        if kind!=2: put(_band(-.085,.085,-2.1,y0,.045))
        t=np.linspace(0,PI/2,18)[:,None]; u=np.linspace(-.085,.085,5)[None]; R=.55; put(np.stack([q*(R-(R-u*q)*np.cos(t)),y0+(R-u*q)*np.sin(t)],-1)); head((q*R*1.0,y0+R),-q*PI/2,.62,.40)
def _patch(m,x0,x1,y0,y1,mat,r,z=.0028):
    """repair patch with a poured tar seam"""
    n=lambda a,b:np.linspace(a,b,max(4,int(abs(b-a)/.22))); A=np.r_[np.c_[n(x0,x1),n(x0,x1)*0+y0][:-1],np.c_[n(y0,y1)*0+x1,n(y0,y1)][:-1],np.c_[n(x1,x0),n(x0,x1)*0+y1][:-1],np.c_[n(y1,y0)*0+x0,n(y1,y0)][:-1]]; A=A+r.normal(0,.010,A.shape); c=A.mean(0); d=A-c; o=np.sign(d)*(np.abs(np.abs(d)-np.abs(d).max(0))<.05); ln=np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1); w=r.uniform(.018,.045,(len(A),1)); m.add(np.c_[A,np.full(len(A),z)],earclip(A),mat); B=A+o/ln*w; C=A-o/ln*w*.7; gridc(m,np.stack([np.c_[C,np.full(len(A),z+.0008)],np.c_[A,np.full(len(A),z+.0024)],np.c_[B,np.full(len(A),z+.0004)]]),'street_tar',True,ang=60)
def _crack(m,p,a,L,r,z=.0032):
    n=int(L/.12); t=np.cumsum(r.normal(0,.16,n))*.6; d=np.c_[np.cos(a+t),np.sin(a+t)]; P=np.asarray(p)+np.cumsum(d*.12,0); nrm=np.c_[-d[:,1],d[:,0]]; w=(.010+.012*_vn(np.arange(n)*.4,np.zeros(n),int(r.integers(99))))[:,None]*np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/3+.15)[:,None]; gridc(m,np.stack([np.c_[P-nrm*w,np.full(n,z-.0012)],np.c_[P,np.full(n,z+.001)],np.c_[P+nrm*w,np.full(n,z-.0012)]]),'street_tar',ang=70)
def road_segment(length=60.,lanes=6,zebra=None,arrows=True,median=False,seed=0,tactile=True,walks=(1,1),bus_lane=False):
    """boulevard piece along y, road surface z=0, sidewalks z=0.15. Half width of the road = lanes*3.3/2+0.5 (road_half), kerb 0.18, sidewalk 6 m. zebra: y position of a crossing (stop lines, dropped kerbs) or None. Right-hand traffic: lanes at x>0 drive +y. Tiles along y."""
    m=Mesh(); r=np.random.default_rng(seed+1000); L=length/2; H=road_half(lanes); E=H-GUTTER; q=lambda x0,x1,z,mt,y0=-L,y1=L:m.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),mt,((x0,y0),(x1,y0),(x1,y1),(x0,y1)))
    q(-E,E,0.,'asphalt'); zy=zebra
    for s in(-1,1):
        # gutter: slightly dished concrete band with joints
        x=np.array([E,E+.02,E+.30,E+GUTTER])*s; z=np.array([0,-.002,-.022,-.012]); gridc(m,np.stack([np.c_[x,np.full(4,-L),z],np.c_[x,np.full(4,L),z]]),'street_gutter',ang=30); j=np.arange(-L+1.,L,2.); bxs(m,np.c_[np.full(len(j),s*(E+GUTTER/2)),j,np.full(len(j),-.0135)],[(GUTTER-.03,.010,.006)],'street_joint',0); m.quad((s*E-.012,-L,.0015),(s*E+.012,-L,.0015),(s*E+.012,L,.0015),(s*E-.012,L,.0015),'street_tar')
        g=drain_grate(); [ _mg(m,g,(s*(E+.27),y,-.014)) for y in np.arange(-L+7.5,L,15.)]
        # kerb stones, 1 m, each a little different
        n=int(round(length)); y=(np.arange(n)+.5)/n*length-L; zt=np.full(n,KERB_H);
        if zy is not None: zt=np.interp(np.abs(y-zy),[2.4,3.4],[.022,KERB_H])
        if s<0 and not walks[0] or s>0 and not walks[1]: pass
        bxs(m,np.c_[np.full(n,s*(H+KERB_W/2))+r.normal(0,.0022,n),y,zt/2-.06+r.normal(0,.0015,n)],np.c_[np.full(n,KERB_W),np.full(n,length/n-.007),zt+.12],'curb',.014,rz=r.normal(0,.0018,n)); q(s*(H+.01),s*(H+KERB_W-.01),.004,'street_joint')
        if not walks[0 if s<0 else 1]: continue
        a=H+KERB_W; zb=KERB_H; ye=[-L,L] if zy is None else [-L,zy-3.4,zy-2.4,zy+2.4,zy+3.4,L]; zz=[zb,zb] if zy is None else [zb,zb,.022,.022,zb,zb]; P=np.stack([np.stack([(s*(a+.002),y_,z_),(s*(a+1.2),y_,zb)]) for y_,z_ in zip(ye,zz)]); gridc(m,P,'paver_small',ang=1.)
        q(s*(a+1.2),s*(a+1.5),zb,'street_strip'); q(s*(a+1.5),s*(a+WALK_W-.3),zb,'paver'); q(s*(a+WALK_W-.3),s*(a+WALK_W),zb,'street_strip')
        if tactile:
            y=np.arange(-L+.15,L,.30); xx=a+3.2+np.arange(4)*.095; X,Y=np.meshgrid(xx,y); q(s*(a+3.145),s*(a+3.545),zb+.0012,'street_tactile'); bxs(m,np.c_[s*X.ravel(),Y.ravel(),np.full(X.size,zb+.004)],[(.034,.275,.007)],'street_tactile',0)
            if zy is not None: X,Y=np.meshgrid(a+.62+np.arange(9)*.06,np.arange(zy-2.3,zy+2.31,.06));
        # service covers in the sidewalk
        for k in range(2): y0=r.uniform(-L+2,L-2); w_,l_=r.choice([.6,.75]),r.choice([.6,.9,1.2]); c=(s*(a+r.uniform(1.9,2.6) if k else a+r.uniform(4.2,5.0)),y0); bx(m,(*c,zb+.001),(w_+.06,l_+.06,.004),'street_castiron',.001); bx(m,(*c,zb+.0025),(w_,l_,.004),'street_grey',.001); [bx(m,(c[0],c[1]+t*l_*.35,zb+.005),(.09,.02,.002),'street_pit',0) for t in(-1,1)]
    k0=lambda y0,y1:zy is not None and y1>zy-4.4 and y0<zy+4.4
    def line(x,y0,y1,w=.12,mt='street_paint',wear=.20,sd=0):
        segs=[(y0,y1)] if not k0(y0,y1) else [(y0,min(y1,zy-4.4)),(max(y0,zy+4.4),y1)]
        for a,b in segs:
            if b-a>.2: _paint(m,_band(x-w/2,x+w/2,a,b,.05 if b-a<8 else .06),mt,wear=wear,seed=abs(seed*31+sd*3+int(a*7)+int(x*13)+5000))
    [line(s*(E-.14),-L,L,.13,wear=.24,sd=s+3) for s in(-1,1)]; hl=lanes//2
    if lanes%2==0 and lanes>1 and not median: [line(s*.13,-L,L,.12,'street_paint_y',.21,s+8) for s in(-1,1)]
    for i in range(1,lanes):
        x=-E+i*LANE_W
        if lanes%2==0 and i==hl: continue
        for y in np.arange(-L+1.5,L-.1,6.): line(x,y,y+3.,.12,wear=.23,sd=i)
    if zy is not None:
        n=int(2*E/1.0); xs=np.linspace(-E+.35,E-.35,n); [_paint(m,_band(x-.24,x+.24,zy-2.,zy+2.,.06),wear=.25,seed=seed*17+i) for i,x in enumerate(xs)]; _paint(m,_band(.35,E-.3,zy-3.9,zy-3.5,.06),wear=.23,seed=seed+5); _paint(m,_band(-E+.3,-.35,zy+3.5,zy+3.9,.06),wear=.23,seed=seed+6)
    if arrows and lanes>=2:
        base=(zy-10.) if zy is not None and zy-13>-L else -L+9.; b2=(zy+10.) if zy is not None and zy+13<L else L-9.
        for i in range(hl): kd=(-1 if i==0 else 2 if i==hl-1 else 0) if lanes>=4 else 0; _arrow(m,(i+.5)*LANE_W,base,kd,1,seed+i); _arrow(m,-(i+.5)*LANE_W,b2,kd,-1,seed+i+40)
    if median: bx(m,(0,0,.09),(.62,length-.02,.22),'curb',.02); _mg(m,railing(length),(0,0,.20))
    # wear: patches, trench, cracks, covers
    for i in range(3): x=r.uniform(-E+.6,E-2.6); y=r.uniform(-L+2,L-6); w,l=r.uniform(.8,2.2),r.uniform(1.2,4.5); _patch(m,x,x+w,y,y+l,['street_patch','street_patch_b','street_patch'][i],r,.0028 if i else .0052)
    y=r.uniform(-L+4,L-4); _patch(m,-E+.02,E*r.uniform(.1,.9),y,y+.62,'street_patch',r,.0050); [_crack(m,(r.uniform(-E+1,E-1),r.uniform(-L+4,L-6)),r.choice([PI/2,0.2,2.2]),r.uniform(2,7),r) for _ in range(7)]; [_crack(m,(-E+LANE_W*(i+.5)+r.uniform(-.2,.2),-L+.5+r.uniform(0,length*.5)),PI/2,r.uniform(4,12),r) for i in range(lanes) if r.random()<.6]
    M=manhole(); [_mg(m,M,(-E+LANE_W*(int(r.integers(lanes))+.5)+r.uniform(-.4,.4),r.uniform(-L+2,L-2),.0055),r.uniform(0,3)) for _ in range(3)]; return m
# ---------------------------------------------------------------- viaduct
def _streaks(m,O,U,V,n,r,lmin=.3,lmax=1.4,w=.045,mat=('street_stain','street_stain_d'),off=.0025):
    """dirt runs on a flat face: O corner, U along the edge, V downwards (full vectors). Tapered irregular slivers in clusters"""
    O,U,V=(np.asarray(a,float) for a in(O,U,V)); lu,lv=np.linalg.norm(U),np.linalg.norm(V); u,v=U/lu,V/lv; N=np.cross(u,v); cl=r.uniform(.03,.97,max(1,n//6))*lu
    for i in range(n):
        c=float(np.clip(r.choice(cl)+r.normal(0,.10),.04,lu-.04)); L=min(lv*.98,r.uniform(lmin,lmax)*r.uniform(.4,1.)); ww=w*r.uniform(.25,1.1); k=9; t=np.linspace(0,1,k); hw=ww*.5*(1-t)**.7*(1+.35*np.sin(t*11+r.uniform(0,6)))+.0015*(1-t); dx=np.cumsum(r.normal(0,.0035,k)); P=O+np.outer(c+dx,u)+np.outer(t*L,v); f=off*r.uniform(.6,1.5)
        for q in(1,-1) if False else (np.sign(N@N) ,): V_=np.stack([P-np.outer(hw,u),P+np.outer(hw,u)],1)
        for sg in(-1,1): m.add(V_+N*f*sg,_gt(k,2),mat[0] if r.random()<.80 else mat[1])
def _pier(m,x,y,top,r,w0=1.95,w1=6.5,dp=1.75,lights=True):
    """T pier: slim shaft with a shadow groove, curving out into the crosshead"""
    a=Mesh(); K='street_conc_pier'; nw=.24; nd=.10
    def ring(z,e=0.):
        t=np.clip((z-(top-3.1))/2.45,0,1); f=t*t*(1.6-.6*t) if t<1 else 1.; w=w0+(w1-w0)*f**1.35-e*2; d=dp+.22*t-e*2; c=.10; X=w/2; Y=d/2; k=np.radians(np.linspace(0,90,4)); C=np.c_[np.cos(k),np.sin(k)]*c; q=[]
        q+=[(-nw,-Y),(-nw+.03,-Y+nd),(nw-.03,-Y+nd),(nw,-Y)]; q+=[(X-c+C[i,1],-Y+c-C[i,0]) for i in range(4)]; q+=[(X-c+C[i,0],Y-c+C[i,1]) for i in range(4)]; q+=[(nw,Y),(nw-.03,Y-nd),(-nw+.03,Y-nd),(-nw,Y)]; q+=[(-X+c-C[i,1],Y-c+C[i,0]) for i in range(4)]; q+=[(-X+c-C[i,0],-Y+c-C[i,1]) for i in range(4)]; return np.c_[np.array(q),np.full(len(q),z)]
    zs=[.40]; R=[ring(.40)]
    for z in np.r_[np.arange(2.0,top-3.1,1.6),]: R+=[ring(z-.014),ring(z-.008,.010),ring(z+.008,.010),ring(z+.014)]
    R+=[ring(z) for z in np.linspace(top-3.1,top-.65,18)]; R+=[ring(top-.62),ring(top-.02),ring(top,.03)]; gridc(a,np.stack(R),K,True,ang=24); a.add(R[-1],earclip(R[-1][:,:2]),K)
    bx(a,(0,0,.21),(w0+.55,dp+.55,.46),'street_conc_b',.05); s=np.array([(sx*(w0/2+.012),sy*(dp/2+.012),.95) for sx in(-1,1) for sy in(-1,1)]); bxs(a,s,[(.12,.12,1.1)],'street_steel',.03)
    for sx in(-1,1):
        for z in np.arange(1.1,top-3.4,1.6): cyl(a,[(sx*(w0/2-.01),q,z) for q in(-.45,.45)],[(sx*(w0/2+.002),q,z) for q in(-.45,.45)],.022,'street_joint',10)
    for sy in(-1,1):
        for q in(-1,1): _streaks(a,(q*(w1/2-.2),sy*(dp/2+.11),top-.03),(-q*(w1/2-.2-nw-.04),0,0),(0,0,-.6),16,r,.2,.6,.05); _streaks(a,(q*(w0/2-.14),sy*(dp/2),top-3.15),(-q*(w0/2-.14-nw-.04),0,0),(0,0,-3.),7,r,.8,2.6,.04)
        for sx in(-1,1): _streaks(a,(sx*(w1/2),-dp/2,top-.02),(0,dp,0),(0,0,-.6),8,r,.2,.6,.05)
    # bearings
    for bx_ in(-1.55,1.55): bx(a,(bx_,0,top+.04),(.75,.75,.08),K,.01); cyl(a,(bx_,0,top+.08),(bx_,0,top+.15),.28,'street_iron',18)
    # drain pipe on +y face
    Y=dp/2+.22+.02; P=spl([(3.85,Y+.10,10.75),(3.85,Y+.10,9.35),(3.55,Y+.08,8.95),(1.05,Y+.08,6.95),(.72,Y-.02,6.45),(.72,Y-.12,5.8),(.72,Y-.12,1.2),(.72,Y-.12,.75),(.74,Y+.02,.55)],6); tb(a,P,.075,'street_galv',12); [(cyl(a,(.72,Y-.12,z-.03),(.72,Y-.12,z+.03),.092,'street_galv',12),bx(a,(.72,Y-.20,z),(.24,.05,.05),'street_galv',.004)) for z in(1.6,3.2,4.8)]; lat(a,[(.10,10.72),(.20,10.92)],'street_galv',12,(3.85,Y+.10,0))
    # conduit and a junction box on -y face
    cyl(a,(-.75,-dp/2-.03,.45),(-.75,-dp/2-.03,6.0),.022,'street_galv',8); bx(a,(-.75,-dp/2-.07,1.55),(.30,.14,.42),'street_grey',.012); _mg(m,a,(x,y,0))
def viaduct(length=40.,lights=True,catenary=True,seed=0,line=None):
    """elevated railway along y: soffit 9.0 m, deck 10 m wide, rail top VIADUCT_RAIL_Z=11.60, two tracks at x=+-2.1, T pier every 40 m (one at y=0 for length=40), parapets, cable trays, catenary (contact wire 5.3 m above rail), drains, stains. Tiles every `length`. 4 downlights + 2 pier washers per 40 m."""
    m=Mesh(); r=np.random.default_rng(seed+300); L=length/2; np_=max(1,int(round(length/40.))); py=(np.arange(np_)+.5)*length/np_-L
    # box girder, segmental: rings pulled in at the joints
    c=np.array([(-2.05,9.0),(2.05,9.0),(2.22,9.05),(2.72,10.42),(2.95,10.62),(3.5,10.76),(4.72,10.94),(4.80,10.96),(4.80,11.25),(-4.80,11.25),(-4.80,10.96),(-4.72,10.94),(-3.5,10.76),(-2.95,10.62),(-2.72,10.42),(-2.22,9.05)]); ce=np.array([0,10.2]); n=int(round(length/2.5)); yy=np.linspace(-L,L,n+1); R=[];mt=[]
    f=lambda y,e:np.c_[c[:,0]-np.sign(c[:,0])*e,np.full(len(c),y),c[:,1]+np.where(c[:,1]<11,1,-1)*e]
    for i in range(n): a,b=yy[i]+(.02 if i==0 else .006),yy[i+1]-(.02 if i==n-1 else .006); k='street_conc' if r.random()<.6 else 'street_conc_b'; R+=[f(a-.004,.014),f(a+.010,0),f(b-.010,0),f(b+.004,.014)]; mt+=[k]*3+['street_joint']
    gridc(m,np.stack(R),np.repeat(np.array(mt[:-1],object)[:,None],len(c),1),True,ang=24); [m.add(f(y,.014),earclip(c),'street_conc_b') for y in(-L+.02,L-.02)]
    U=np.array([0,length-.4,0]); w=np.array([-.50,0,-1.37])
    for s in(-1,1):
        _streaks(m,(s*(2.72),-L+.2,10.42),U,(s*-.50,0,-1.37),int(length*1.1),r,.25,1.35,.07); _streaks(m,(s*4.72,-L+.2,10.94),U,(-s*1.22,0,-.18),int(length*.5),r,.2,.8,.05)
        # parapet panels 2.5 m with an inset band, coping, handrail
        P=np.array([(4.80,10.86),(4.98,10.84),(5.0,10.87),(5.0,11.28),(4.975,11.30),(4.975,11.92),(5.0,11.94),(5.0,12.28),(4.98,12.30),(4.80,12.30),(4.78,12.28),(4.78,11.24)]); P[:,0]*=s; n2=int(round(length/2.5));
        for i in range(n2): a=-L+i*length/n2; ext(m,P,a+.010,a+length/n2-.010,'street_conc' if r.random()<.55 else 'street_conc_b','y',ang=24)
        q=np.array([(4.80,10.9),(4.96,10.9),(4.96,12.27),(4.80,12.27)]); ext(m,q*[s,1],-L+.02,L-.02,'street_joint','y',caps=False); m.quad((s*4.99,-L,10.88),(s*4.99,L,10.88),(s*4.81,L,10.88),(s*4.81,-L,10.88),'street_joint') if 0 else None
        ext(m,np.array([(4.74,12.30),(5.04,12.30),(5.04,12.355),(5.00,12.375),(4.78,12.375),(4.74,12.355)])*[s,1],-L,L,'street_grey','y',ang=25); y=np.arange(-L+1.25,L,2.5); cyl(m,np.c_[np.full(len(y),s*4.89),y,np.full(len(y),12.37)],np.c_[np.full(len(y),s*4.89),y,np.full(len(y),12.72)],.018,'street_galv',8); cyl(m,(s*4.89,-L,12.72),(s*4.89,L,12.72),.024,'street_galv',10); cyl(m,(s*4.89,-L,12.55),(s*4.89,L,12.55),.012,'street_galv',8)
        _streaks(m,(s*5.0,-L+.1,12.27),U,(0,0,-.33),int(length*1.6),r,.08,.33,.045); _streaks(m,(s*4.975,-L+.1,11.91),U,(0,0,-.6),int(length*1.4),r,.15,.6,.05); _streaks(m,(s*5.0,-L+.1,11.27),U,(0,0,-.40),int(length*1.6),r,.1,.4,.05)
        # cable tray under the wing with cables and hangers
        x=s*3.55; bx(m,(x,0,10.42),(.34,length,.012),'street_galv',0); [bx(m,(x+t*.17,0,10.46),(.010,length,.09),'street_galv',0) for t in(-1,1)]; [tb(m,np.c_[x+o+.012*np.sin(np.linspace(0,length*.8,40)+o*40),np.linspace(-L,L,40),np.full(40,10.445+rr)],rr,'street_rubber',6,False) for o,rr in((-.11,.028),(-.05,.020),(.01,.024),(.07,.018),(.12,.022))]; y=np.arange(-L+1.,L,2.); k=len(y); [cyl(m,np.c_[np.full(k,x+t*.185),y,np.full(k,10.40)],np.c_[np.full(k,x+t*.185),y,np.full(k,10.74)],.008,'street_galv',5) for t in(-1,1)]; bxs(m,np.c_[np.full(k,x),y,np.full(k,10.405)],[(.42,.045,.025)],'street_galv',.004)
        cyl(m,(s*4.1,-L,10.72),(s*4.1,L,10.72),.032,'street_galv',8); bxs(m,np.c_[np.full(k,s*4.1),y,np.full(k,10.77)],[(.05,.03,.12)],'street_galv',0)
        # track
        X=s*VIADUCT_TRACK_X; bx(m,(X,0,11.32),(2.45,length-.04,.14),'street_conc_b',.03); [bx(m,(X+t*.75,0,11.405),(.42,length-.04,.045),'street_conc_b',.01) for t in(-1,1)]; rp=np.array([(-.075,0),(.075,0),(.075,.014),(.012,.035),(.010,.120),(.036,.130),(.036,.165),(.028,.172),(-.028,.172),(-.036,.165),(-.036,.130),(-.010,.120),(-.012,.035),(-.075,.014)]); yf=np.arange(-L+.3,L,.62)
        for t in(-1,1): ext(m,rp+[X+t*.7535,VIADUCT_RAIL_Z-.172],-L,L,'street_rail','y',ang=24); bx(m,(X+t*.7535,0,VIADUCT_RAIL_Z),(.050,length,.002),'street_inox',0); [bxs(m,np.c_[np.full(len(yf),X+t*.7535+o),yf,np.full(len(yf),11.45)],[(.09,.11,.045)],'street_castiron',0) for o in(-.10,.10)]
        # walkway kerb with cable duct lids
        bx(m,(s*4.25,0,11.36),(.62,length-.04,.22),'street_conc_b',.02); y=np.arange(-L+.5,L,1.); bxs(m,np.c_[np.full(len(y),s*4.25),y,np.full(len(y),11.485)],[(.52,.965,.04)],'street_conc',.008)
    bx(m,(0,0,11.262),(.9,length-.04,.03),'street_conc_b',.0); [_mg(m,drain_grate(.3,.5),(0,y,11.277)) for y in np.arange(-L+5,L,10.)]
    # inspection hatches / lifting points on the soffit
    for y in np.arange(-L+6.25,L,12.5): bx(m,(0,y,8.997),(.72,.72,.02),'street_grey',.004); _bolts(m,[(a*.3,y+b*.3,8.985) for a in(-1,1) for b in(-1,1)],.012,.02,d=(0,0,-1))
    for y in py:
        _pier(m,0,y,8.85,r)
        if catenary:
            for s in(-1,1):
                x=s*4.52; bx(m,(x,y,11.60),(.40,.40,.05),'street_galv'); _bolts(m,[(x+a*.15,y+b*.15,11.62) for a in(-1,1) for b in(-1,1)],.014,.06); H=np.array([(-.10,-.10),(.10,-.10),(.10,-.088),(.007,-.080),(.007,.080),(.10,.088),(.10,.10),(-.10,.10),(-.10,.088),(-.007,.080),(-.007,-.080),(-.10,-.088)]); ext(m,H+[x,y],11.6,18.9,'street_galv','z',ang=24); X=s*VIADUCT_TRACK_X; zc=VIADUCT_RAIL_Z+5.3; bx(m,(s*4.55,y,18.95),(.24,.24,.04),'street_galv')
                A=np.array([(x-s*.12,y,18.0),(x-s*.12,y,16.95)]); T=np.array([(X,y,zc+1.25),(X+s*.25,y,zc+.32)]); I0=A+(T-A)*.12; I1=A+(T-A)*.26; cyl(m,A,I0,.022,'street_galv',8); cyl(m,I1,T,.022,'street_galv',8); [[lat(q:=Mesh(),[(.022,0),(.05,.015),(.022,.03)],'street_c10',10),m.merge(q,_look(I0[i]+(I1[i]-I0[i])*t,A[i],T[i]))] for i in(0,1) for t in np.linspace(0,.9,8)]; cyl(m,I0,I1,.022,'street_c10',8); cyl(m,T[0]+[0,0,0],T[1],.018,'street_galv',8); cyl(m,(X+s*.75,y,zc+.42),(X-s*.25,y,zc+.02),.014,'street_galv',6)
                bx(m,(s*4.75,y,18.6),(.5,.06,.06),'street_galv',.006); lat(m,[(.03,18.63),(.055,18.65),(.03,18.67),(.055,18.69),(.03,18.71),(.055,18.73),(.02,18.76)],'street_c10',10,(s*4.95,y,0))
        if lights:
            for sy in(-1,1): z=6.3; p=(0,y+sy*(1.75/2+.42),.60); bx(m,(0,y+sy*(1.75/2+.42),.50),(.34,.12,.10),'street_iron',.012); m.quad((-.14,p[1]-.04,.553),(.14,p[1]-.04,.553),(.14,p[1]+.04,.553),(-.14,p[1]+.04,.553),'lamp_warm'); m.light((0,p[1],.66),(1,.62,.32),26,r=.05,d=(0,-sy*.16,1),cone=34,rng=12)
    if catenary:
        for s in(-1,1):
            X=s*VIADUCT_TRACK_X; zc=VIADUCT_RAIL_Z+5.3; sp=length/np_; t=np.linspace(0,1,17);
            for i in range(np_):
                y0=-L+i*sp; ys=y0+t*sp; u=np.abs(t*2-1); zm=zc+.45+.80*(1-u)**2*1.; cyl(m,(X+s*.0,y0,zc),(X,y0+sp,zc),.0075,'street_castiron',5,False); tb(m,np.c_[np.full(17,X),ys,zm],.0065,'street_castiron',5,False); j=np.arange(1,16,2); cyl(m,np.c_[np.full(len(j),X),ys[j],np.full(len(j),zc)],np.c_[np.full(len(j),X),ys[j],zm[j]],.0035,'street_castiron',4,False); tb(m,np.c_[np.full(17,s*4.95),ys,18.78-.9*u**2],.010,'street_rubber',5,False)
    if lights:
        for y in np.r_[py-10*1.,py+10*1.]:
            for s in(-1,1): x=s*4.30; bx(m,(x,y,10.80),(.30,.62,.11),'street_iron',.015); u=np.linspace(-1,1,7); U_,V_=np.meshgrid(u,u); m.grid(np.stack([x+U_*.11,y+V_*.26,10.742-.03*(1-U_**4)*(1-V_**4)],-1),'lamp_white'); m.light((x,y,10.62),(1,.74,.46),70,r=.08,cone=70,rng=32)
    if line: [bx(m,(s*5.012,0,11.86),(.02,length,.035),'emit_dim_'+line,0) for s in(-1,1)]
    return m
def _look(p,a,b):
    d=np.asarray(b,float)-a; d/=np.linalg.norm(d); x=np.cross([0,1.,0],d); x/=np.linalg.norm(x); M=np.eye(4); M[:3,:3]=np.stack([x,np.cross(d,x),d],1); M[:3,3]=p; return M
# ---------------------------------------------------------------- train
_TP=np.array([(1.34,.34),(1.42,.62),(1.475,1.05),(1.495,1.35),(1.50,1.80),(1.485,2.45),(1.455,2.95),(1.42,3.12),(1.34,3.32),(1.20,3.50),(.98,3.65),(.65,3.76),(.30,3.81),(0,3.82)])
def _tx(z): return np.interp(z,_TP[:,1],_TP[:,0])
def _side(m,y0,y1,z0,z1,mat,s,inset=0.,n=5,bev=0.):
    z=np.unique(np.r_[z0,z1,_TP[(_TP[:,1]>z0)&(_TP[:,1]<z1)][:,1]]); x=s*(_tx(z)-inset); P=np.stack([np.c_[x,np.full(len(z),y),z] for y in(y0,y1)]); return gridc(m,P,mat,ang=40)
def _bogie(m,y):
    K='street_castiron'
    for dy in(-1.05,1.05):
        for s in(-1,1): a=Mesh(); lat(a,[(0,-.07),(.30,-.07),(.42,-.065),(.42,.04),(.455,.045),(.455,.07),(.30,.075),(.28,.05),(.12,.05),(.10,.09),(0,.09)],K,28); _mg(m,a,(s*.7535,y+dy,.42),ry=-s*PI/2)
        cyl(m,(-.72,y+dy,.42),(.72,y+dy,.42),.08,K,10); [bx(m,(s*1.08,y+dy,.42),(.22,.32,.30),'street_tr_skirt',.03) for s in(-1,1)]; [cyl(m,[(s*1.08,y+dy+q,.42) for q in(-.27,.27)],[(s*1.08,y+dy+q,.66) for q in(-.27,.27)],.085,'street_iron',10) for s in(-1,1)]
    [bx(m,(s*1.08,y,.62),(.20,2.6,.18),'street_tr_skirt',.04) for s in(-1,1)]; bx(m,(0,y,.62),(2.0,.55,.22),'street_tr_skirt',.04); [cyl(m,(s*1.12,y,.70),(s*1.12,y,.92),.20,'street_rubber',14) for s in(-1,1)]
def _car(L=18.4,cab=0,seed=0,pax=16,panto=False):
    """one car centred on y=0. cab -1: driving end at -y, +1: at +y (nose adds about 1.9 m)"""
    m=Mesh(); r=np.random.default_rng(seed); B='street_tr_body'; Y=L/2; dc=np.array([-6.75,-2.25,2.25,6.75]); dw=.72; z0,zw0,zw1,zd=.34,1.78,2.92,3.04
    # window bays between doors
    e=np.r_[-Y,np.stack([dc-dw,dc+dw],1).ravel(),Y].reshape(-1,2)
    for s in(-1,1):
        _side(m,-Y,Y,z0,1.02,'street_tr_skirt',s); _side(m,-Y,Y,1.02,1.08,'street_tr_door',s,-.004)
        for a,b in e:
            _side(m,a,b,1.08,zw0,B,s); _side(m,a,b,zw1,zd,'street_tr_band',s); n=1 if b-a<2 else 2; pw=.055; xs=np.linspace(a,b,n+1); _side(m,a,b,zw0,zw0+.05,'street_tr_band',s)
            for i in range(n): y0,y1=xs[i]+pw,xs[i+1]-pw; _side(m,y0,y1,zw0+.05,zw1,'street_tr_glass',s,.014)
            for q in xs: _side(m,max(a,q-pw),min(b,q+pw),zw0+.05,zw1,'street_tr_band',s)
            [gridc(m,np.stack([np.c_[[s*_tx(1.08),s*(_tx(1.08)-.10)],[q,q],[1.08,1.08]],np.c_[[s*_tx(2.)]*1+[s*(_tx(2.)-.10)],[q,q],[2.,2.]],np.c_[[s*_tx(zd),s*(_tx(zd)-.10)],[q,q],[zd,zd]]]),'street_tr_band') for q in(a,b)]
        for d in dc:
            for q in(-1,1):
                y0,y1=(d-dw+.012,d-.006) if q<0 else (d+.006,d+dw-.012); wy0,wy1=y0+.10,y1-.10; D='street_tr_door'; I=.035
                _side(m,y0,y1,1.10,1.72,D,s,I); _side(m,y0,y1,2.80,zd-.01,D,s,I); _side(m,y0,wy0,1.72,2.80,D,s,I); _side(m,wy1,y1,1.72,2.80,D,s,I); _side(m,wy0,wy1,1.72,2.80,'street_tr_glass',s,I+.012); [cyl(m,(s*(_tx(1.72)-I),yy,1.72),(s*(_tx(2.8)-I),yy,2.80),.007,'street_tr_band',5) for yy in(wy0,wy1)]; [cyl(m,(s*(_tx(zz)-I),wy0,zz),(s*(_tx(zz)-I),wy1,zz),.007,'street_tr_band',5) for zz in(1.72,2.80)]
            cyl(m,(s*(_tx(1.72)-.03),d,1.10),(s*(_tx(2.9)-.03),d,3.0),.006,'street_rubber',4); bx(m,(s*1.47,d,1.065),(.08,1.40,.03),'street_inox',.005); bx(m,(s*1.452,d+dw+.11,3.0),(.02,.05,.03),'street_led_amber' if r.random()<.0 else 'street_tr_band',.004); bx(m,(s*(_tx(1.5)+.004),d+dw+.14,1.55),(.012,.05,.09),'street_inox',.004)
        # advertising-free ornament: slim angled accent blades on the body side
        for a,b in e: P=[(a+.12,1.20),(b-.12,1.20),(b-.12,1.225),(a+.12,1.225)]; m.add([(s*(_tx(p[1])+.0025),p[0],p[1]) for p in P],[(0,1,2),(0,2,3)],'street_tr_door')
        q=np.r_[-Y+.03,(dc-dw-.03),(dc+dw+.03),Y-.03]; [_side(m,y_-.004,y_+.004,1.09,1.74,'street_joint',s,-.0012) for y_ in q]; y_=np.arange(-Y+1.2,Y-1,1.55); [(_side(m,h-.55,h-.542,.42,.96,'street_pit',s,-.0015),_side(m,h+.542,h+.55,.42,.96,'street_pit',s,-.0015),bx(m,(s*(_tx(.9)+.004),h,.9),(.012,.10,.03),'street_inox',.003)) for h in y_]
        # side number / route display
        yq=e[1:4].mean(1)[1]+.0; w=.62; X=s*(_tx(2.98)+.004); m.quad(*[(X,yq+s*q*w,z) for q,z in((-1,zw1+.015),(1,zw1+.015),(1,zd-.015),(-1,zd-.015))],'street_sign_amber',((seed*9,0),(seed*9+9,0),(seed*9+9,1),(seed*9,1)))
        # interior lining, seats, luggage rail
        [(m.quad((s*1.40,a+.02,1.12),(s*1.40,b-.02,1.12),(s*1.40,b-.02,zw0),(s*1.40,a+.02,zw0),'street_tr_int')) for a,b in e]; m.quad((s*1.38,-Y,zw1),(s*1.38,Y,zw1),(s*1.22,Y,3.22),(s*1.22,-Y,3.22),'street_tr_int')
        for a,b in e:
            if b-a>1.: bx(m,(s*1.14,(a+b)/2,1.52),(.46,b-a-.30,.09),'street_tr_seat',.03); bx(m,(s*1.33,(a+b)/2,1.80),(.07,b-a-.30,.52),'street_tr_seat',.03); bx(m,(s*1.18,(a+b)/2,1.30),(.30,b-a-.34,.34),'street_tr_int',.01); [(tb(m,spl([(s*.93,q,1.50),(s*.90,q,2.0),(s*.90,q,3.15)],4),.016,'street_inox',7),m.quad((s*.93,q,1.5),(s*1.38,q,1.5),(s*1.38,q,2.35),(s*.93,q,2.35),'glass')) for q in(a+.10,b-.10)]; k=int((b-a-.3)/.44); [bx(m,(s*1.14,a+.15+(j+.5)*(b-a-.3)/k,1.57),(.42,.02,.03),'street_tr_int',.004) for j in range(1,k)]
        cyl(m,(s*.82,-Y+.4,2.98),(s*.82,Y-.4,2.98),.015,'street_inox',8); hy=np.arange(-Y+.7,Y-.6,.42); [(tb(m,[(s*.82,h,2.97),(s*.82,h,2.80)],.006,'street_c3',4),tor(m,(s*.82,h,2.75),.05,.007,'street_c3',12,5,0)) for h in hy]
    # roof, floor, ceiling
    top=_TP[_TP[:,1]>=zd-.02]; z=np.r_[zd,_TP[_TP[:,1]>zd][:,1]]; x=_tx(z); P=np.r_[np.c_[x,z],np.c_[-x[-2::-1],z[-2::-1]]]; k=len(P); mats=np.array([B if 3.0<(P[i,1]+P[i+1,1])/2<3.36 else 'street_tr_roof' for i in range(k-1)],object); gridc(m,np.stack([np.c_[P[:,0],np.full(k,y),P[:,1]] for y in(-Y,Y)]),mats[None],ang=50)
    cr=np.linspace(-Y+.5,Y-.5,30); bxs(m,np.c_[np.zeros(30),cr,np.full(30,3.815)],[(1.3,.03,.02)],'street_tr_roof',.0)
    for yy in(-Y*.52,Y*.52): bx(m,(0,yy,3.86),(1.75,3.3,.46),'street_tr_roof',.09); bx(m,(0,yy,3.70),(2.02,3.7,.20),'street_tr_skirt',.05); [bxs(m,np.c_[np.full(16,s_*.878),yy+np.linspace(-1.3,1.3,16),np.full(16,3.92)],[(.012,.09,.17)],'street_iron',.002) for s_ in(-1,1)]; bxs(m,[(x_,yy+q,4.092) for x_ in(-.4,.4) for q in(-.8,.8)],[(.62,1.1,.012)],'street_iron',.004); [tor(m,(x_,yy+q,4.10),.24,.012,'street_grey',20,5,2) for x_ in(-.4,.4) for q in(-.8,.8)]
    [cyl(m,(x_,-Y+.3,3.86),(x_,Y-.3,3.86),.03,'street_iron',6) for x_ in(-.98,.98)] if 0 else None
    bx(m,(0,0,1.06),(2.86,L-.02,.12),'street_tr_floor',0); m.quad((-1.23,-Y,3.22),(1.23,-Y,3.22),(1.23,Y,3.22),(-1.23,Y,3.22),'street_tr_int')
    for s in(-1,1): m.quad((s*.62-.075,-Y+.25,3.205),(s*.62+.075,-Y+.25,3.205),(s*.62+.075,Y-.25,3.205),(s*.62-.075,Y-.25,3.205),'street_tr_led')
    bxs(m,[(0,q,3.19) for q in np.arange(-Y+1.5,Y-1,2.4)],[(.34,.9,.025)],'street_grey',.006); [cyl(m,(0,d,1.12),(0,d,3.21),.017,'street_inox',8) for d in dc]
    # ends and underframe
    for s in(-1,1):
        z=_TP[:,1]; ring=np.r_[_TP,np.c_[-_TP[-2::-1,0],_TP[-2::-1,1]]]; y=s*(Y-.01); dr=.55
        if s==cab: m.quad((-1.4,y-s*.02,1.1),(1.4,y-s*.02,1.1),(1.4,y-s*.02,3.22),(-1.4,y-s*.02,3.22),'street_tr_int'); continue
        for sx in(-1,1): hp=np.array([(sx*dr,.34),(sx*dr,3.0)]+[(sx*dr*.0+0,3.0)]+[(0,3.82)]+[(sx*p[0],p[1]) for p in _TP[-2::-1]]); hp=hp if 0 else np.array([(sx*dr,.34)]+[(sx*p[0],p[1]) for p in _TP]+[(0,3.05),(sx*dr,3.05)]); hp=hp[::sx]; m.add(np.c_[hp[:,0],np.full(len(hp),y),hp[:,1]],earclip(hp),'street_tr_skirt')
        q=rrect(1.5,2.35,.15,4)+[0,2.15]
        for i in range(5): t=.045+.055*i; ext(m,rrect(1.5-.10*(i%2),2.35-.10*(i%2),.15,4)+[0,2.15],y+s*(t-.025),y+s*(t+.028),'street_rubber','y',ang=60)
    [_bogie(m,s*(Y-3.1)) for s in(-1,1)]
    for i in range(6): y=r.uniform(-Y+5.4,Y-5.4) if 0 else -Y+5.6+i*(L-11.2)/5; bx(m,(r.choice([-.6,.6]),y,.70),(r.uniform(.9,1.3),r.uniform(.7,1.25),r.uniform(.35,.55)),'street_tr_skirt',.03)
    # people
    slots=[(s,y) for s in(-1,1) for a,b in e if b-a>1 for y in np.arange(a+.45,b-.3,.46)]; r.shuffle(slots); [_person(m,(s*1.10,y,1.06),s*PI/2*-1,r.uniform(1.58,1.8),['street_dark','street_cl0','street_cl1','street_cl2','street_cl3'][int(r.integers(5))],True,int(r.integers(999))) for s,y in slots[:int(pax*.55)]]
    [_person(m,(r.uniform(-.62,.62),r.uniform(-Y+.8,Y-.8),1.12),r.uniform(0,6.28),r.uniform(1.6,1.86),['street_dark','street_cl0','street_cl1','street_cl2'][int(r.integers(4))],False,int(r.integers(999))) for _ in range(int(pax*.6))]
    if panto:
        y=-Y*.02; bx(m,(0,y,3.90),(1.3,1.5,.08),'street_iron',.02); [lat(m,[(.03,3.8),(.06,3.83),(.03,3.86),(.06,3.89),(.03,3.94)],'street_c10',10,(a,y+b,0)) for a in(-.5,.5) for b in(-.6,.6)]; K='street_galv'; cyl(m,[(0,y+.6,3.98),(.1,y+.55,3.98)],[(0,y-.75,4.55),(.1,y-.80,4.50)],[.04,.015],K,8); cyl(m,[(s*.05,y-.75,4.55) for s in(-1,1)],[(s*.42,y+.25,5.20) for s in(-1,1)],.02,K,8); [tb(m,spl([(-.92,y+q,5.02),(-.75,y+q,5.22),(-.55,y+q,5.27),(.55,y+q,5.27),(.75,y+q,5.22),(.92,y+q,5.02)],4),.018,'street_iron',8) for q in(.12,.38)]; cyl(m,[(s*.42,y+.12,5.25) for s in(-1,1)],[(s*.42,y+.38,5.25) for s in(-1,1)],.014,K,6)
    m.light((0,-Y*.5,3.08),(1,.88,.72),21,r=.15,rng=14); m.light((0,Y*.5,3.08),(1,.88,.72),21,r=.15,rng=14)
    if cab: n=Mesh(); _nose(n,tail=cab>0); _mg(m,n,(0,cab*Y,0),0 if cab<0 else PI)
    return m
def _nose(m,D=1.95,tail=False):
    """driving end pointing -y from y=0: rounded front, black screen, light blades, destination display"""
    zr=np.r_[.34,.48,.66,.90,1.05,1.16,1.28,1.36,1.50,1.70,1.92,1.96,2.2,2.5,2.8,3.02,3.06,3.22,3.30,3.45,3.56,3.65,3.72,3.77,3.80,3.815]; u=np.r_[-1,-.995,-.98,-.95,-.90,-.86,-.84,-.72,-.56,-.40,-.20,0]; u=np.r_[u,-u[-2::-1]]; H=len(zr);W=len(u); dz=np.interp(zr,[.34,.66,1.2,1.9,2.6,3.1,3.45,3.65,3.77,3.815],[.80,.93,1.,.95,.80,.63,.45,.29,.13,.03]); P=np.zeros((H,W,3))
    for i,z in enumerate(zr): hw=_tx(z); P[i,:,0]=u*hw; P[i,:,1]=-D*dz[i]*(1-np.abs(u)**2.6)**.62; P[i,:,2]=z
    mt=np.full((H-1,W-1),'street_tr_body',object); zc=(zr[1:]+zr[:-1])/2; uc=(u[1:]+u[:-1])/2; mt[zc<1.05]='street_tr_skirt'; mt[(zc>1.05)&(zc<1.16)]='street_tr_door'; Z,U=np.meshgrid(zc,np.abs(uc),indexing='ij'); mt[(Z>1.92)&(Z<3.30)&(U<.90)]='street_tr_band'; mt[Z>3.45]='street_tr_roof'; mt[(Z>1.16)&(Z<1.50)&(U>.40)&(U<.90)]='street_tr_band'; lit=(Z>1.28)&(Z<1.36)&(U>.40)&(U<.84); mt[lit]='street_tr_tail' if tail else 'street_tr_head'; gridc(m,P,mt,ang=48)
    ex=lambda z,a:np.array([a*_tx(z),-D*np.interp(z,zr,dz)*(1-abs(a)**2.6)**.62,z]); g=lambda z,a,o=.012:ex(z,a)+[0,-o,.0]
    a=np.linspace(-.42,.42,9); A=np.array([g(3.09,q) for q in a]); B_=np.array([g(3.20,q) for q in a]); n=9; uv=np.r_[np.c_[np.linspace(0,n,9),np.zeros(9)],np.c_[np.linspace(0,n,9),np.ones(9)]]; m.add(np.r_[A,B_],_gt(2,9),'street_sign_amber',uv); [tb(m,[g(1.98,s*.10,.03),g(2.55,s*.38,.035)],.009,'street_rubber',5) for s in(-1,1)]; tb(m,[g(z,0.,.008) for z in(1.96,2.5,3.02)],.010,'street_rubber',5)
    bx(m,(0,-D*.93,.52),(.36,.30,.26),'street_iron',.03); cyl(m,(0,-D*.93-.05,.52),(0,-D*.93-.30,.52),.09,'street_castiron',12); [tb(m,spl([g(.95,s*.80,.02),g(1.5,s*.90,.10),g(1.9,s*.92,.02)],5),.012,'street_inox',6) for s in(-1,1)]
    for s in(-1,1):
        p=g(1.32,s*.62,.10 if tail else .55); d=(0,-1,-.05)
        if tail: m.light(p,(1.2,.05,.035),4,r=.08,d=(0,-1,-.1),cone=70,rng=18)
        else: m.light(p,(.95,.96,1.),260,r=.08,d=d,cone=20,rng=110)
def train(cars=4,seed=0,pax=18):
    """original commuter train along y on z=0 rail level, head at -y. 3 m wide, 3.9 m high (pantograph 5.3), cars 19.1 m pitch: total length 19.1*cars+3.2. Lit interior with seats, poles, passengers. 2 lights per car, 2 head, 2 tail."""
    m=Mesh(); p=19.1; y0=-(cars-1)*p/2
    for i in range(cars): _mg(m,_car(18.4,0 if 0<i<cars-1 else (-1 if i==0 else 1),seed*10+i,pax,panto=(i%2==1)),(0,y0+i*p,0))
    return m
# ---------------------------------------------------------------- footbridge
def _stairs(m,x,y,z1,w=2.3,sgn=1,mat='street_steel'):
    """flight from height z1 down to the ground, starting at y and running toward sgn*y, one landing halfway"""
    n=int(round(z1/.165)); h=z1/n; tr=.31; k=n//2; P=[]; yy=0.
    for i in range(n): P.append((yy,z1-(i+1)*h)); yy+=tr+(1.35 if i==k else 0)
    Y=lambda q:y+sgn*q; T=np.array(P); dl=np.where(np.arange(n)==k,tr+1.35,tr); bxs(m,np.c_[np.full(n,x),Y(T[:,0]+dl/2),T[:,1]-.02],np.c_[np.full(n,w),dl+.03,np.full(n,.04)],'street_conc',.006); bxs(m,np.c_[np.full(n,x),Y(T[:,0]),T[:,1]+h/2],np.c_[np.full(n,w),np.full(n,.012),np.full(n,h)],mat,0); bxs(m,np.c_[np.full(n,x),Y(T[:,0]+.035),T[:,1]+.0025],np.c_[np.full(n,w-.1),np.full(n,.05),np.full(n,.006)],'street_paint_y' if 0 else 'street_tactile',0)
    a=[(0.,z1),(T[k,0],T[k,1]),(T[k,0]+tr+1.35,T[k,1]),(yy,0.)];
    for s in(-1,1):
        X=x+s*(w/2+.045)
        for (p,q) in zip(a[:-1],a[1:]): V=np.array([(p[0],p[1]-.34),(q[0],q[1]-.34),(q[0],q[1]+.10),(p[0],p[1]+.10)]); V[:,1]=np.maximum(V[:,1],0.); ext(m,np.c_[Y(V[:,0]),V[:,1]],X-.045,X+.045,mat,'x')
        L=[];
        for (p,q) in zip(a[:-1],a[1:]):
            d=np.hypot(q[0]-p[0],q[1]-p[1]); c=max(1,int(round((q[0]-p[0])/1.4)))
            for i in range(c):
                A=np.array(p)+(np.array(q)-p)*i/c; B=np.array(p)+(np.array(q)-p)*(i+1)/c; e=(B-A)*.03; A2,B2=A+e,B-e; m.quad((X,Y(A2[0]),A2[1]+.16),(X,Y(B2[0]),B2[1]+.16),(X,Y(B2[0]),B2[1]+1.02),(X,Y(A2[0]),A2[1]+1.02),'glass_wet',((A2[0],A2[1]),(B2[0],B2[1]),(B2[0],B2[1]+1),(A2[0],A2[1]+1))); bx(m,(X,Y(A[0]),A[1]+.55),(.045,.045,1.10),'street_inox',.006)
        R=np.array([(X,Y(p[0]),p[1]+1.12) for p in a]); tb(m,R,.026,'street_inox',10); R2=R-[s*.10,0,.22]; tb(m,R2,.018,'street_inox',8); bx(m,(X,Y(yy),.56),(.06,.06,1.12),'street_inox',.008)
    ym=T[k,0]+(tr+1.35)/2; [cyl(m,(x+s*.8,Y(ym),0),(x+s*.8,Y(ym),T[k,1]-.1),.085,mat,14) for s in(-1,1)]; bx(m,(x,Y(ym),T[k,1]-.14),(w+.1,.16,.18),mat,.01); return yy
def footbridge(span=34.,clear=5.4,w=3.2,roof=True,stairs=(1,1)):
    """pedestrian bridge along x over the road, walking surface at clear+0.62 = 6.02 m, steel box girder, glass sides, light ribbed glass roof with a warm LED line, stairs at both ends (direction +1 = +y, -1 = -y, 0 none). 7 soft downlights"""
    m=Mesh(); I='street_steel'; X=span/2; zt=clear+.62; Y=w/2
    n=24; x=np.linspace(-X,X,n+1); d=.34+.28*(np.abs(x)/X)**2; sec=lambda x_,d_:np.array([(-Y-.12,zt-.02),(-Y-.12,zt-.20),(-Y+.10,zt-.26),(-.55,zt-d_),(.55,zt-d_),(Y-.10,zt-.26),(Y+.12,zt-.20),(Y+.12,zt-.02)]); G=np.stack([np.c_[np.full(8,a),sec(a,b)] for a,b in zip(x,d)]); gridc(m,G,I,True,ang=24); [m.add(G[i],earclip(G[i][:,1:]),I) for i in(0,-1)]; bxs(m,[(a,0,zt-.155) for a in x[1:-1:2]],[(.012,w+.30,.30)],I,0) if 0 else None
    b=np.arange(-X+.15,X,.30); bxs(m,np.c_[b,np.zeros(len(b)),np.full(len(b),zt-.012)],[(.292,w-.02,.03)],'street_conc',.004); [bx(m,(0,s*(Y+.02),zt+.05),(span,.10,.13),I,.012) for s in(-1,1)]
    k=int(round((span-4.8)/1.7))+2; xs=np.r_[-X,np.linspace(-X+2.4,X-2.4,k-1),X]
    for s in(-1,1):
        y=s*(Y+.02); bxs(m,np.c_[xs,np.full(k+1,y),np.full(k+1,zt+.62)],[(.05,.035,1.20)],'street_inox',.006)
        for i,(a,c) in enumerate(zip(xs[:-1],xs[1:])):
            op=lambda e:stairs[0 if e<0 else 1]
            if (i==0 and op(-1)==s) or (i==k-1 and op(1)==s): continue
            m.quad((a+.045,y,zt+.14),(c-.045,y,zt+.14),(c-.045,y,zt+1.14),(a+.045,y,zt+1.14),'glass_wet',((a,0),(c,0),(c,1),(a,1))); [bx(m,(q,y,zt+z),(.06,.05,.05),'street_inox',.006) for q in(a+.04,c-.04) for z in(.32,.98)]
        a0=-X+(2.4 if stairs[0]==s else 0); a1=X-(2.4 if stairs[1]==s else 0); cyl(m,(a0,y,zt+1.22),(a1,y,zt+1.22),.028,'street_inox',12); bx(m,((a0+a1)/2,y-s*.012,zt+1.188),(a1-a0-.05,.018,.010),'emit_dim_warm',0); cyl(m,(a0,y-s*.09,zt+.92),(a1,y-s*.09,zt+.92),.018,'street_inox',8)
    for e in(-1,1):
        xe=e*(X-.03); bx(m,(xe,0,zt+.05),(.10,w,.13),I,.012); ye=np.linspace(-Y,Y,4); bxs(m,np.c_[np.full(4,xe),ye,np.full(4,zt+.62)],[(.035,.05,1.20)],'street_inox',.006); [m.quad((xe,a+.045,zt+.14),(xe,c-.045,zt+.14),(xe,c-.045,zt+1.14),(xe,a+.045,zt+1.14),'glass_wet',((a,0),(c,0),(c,1),(a,1))) for a,c in zip(ye[:-1],ye[1:])]; cyl(m,(xe,-Y,zt+1.22),(xe,Y,zt+1.22),.028,'street_inox',12); bx(m,(xe-e*.012,0,zt+1.188),(.018,w-.05,.010),'emit_dim_warm',0)
    if roof:
        zr=zt+2.75; nr=int(round(span/3.4)); xr=np.linspace(-X+.06,X-.06,nr+1); t=np.linspace(-1,1,13); cur=lambda t,o=0:np.c_[t*(Y+.45),zr+.34*(1-t*t)+o]
        for a in xr:
            C=cur(t); ext(m,np.r_[C,cur(t[::-1],.09)],a-.04,a+.04,I,'x'); [tb(m,[(a,s*(Y+.02),zt+.05),(a,s*(Y+.10),zt+1.7),(a,s*(Y+.18),zr+.10)],.038,I,10) for s in(-1,1)]
        for a,c in zip(xr[:-1],xr[1:]): C=cur(t,.10); gridc(m,np.stack([np.c_[np.full(13,a),C],np.c_[np.full(13,c),C]]),'glass_tint',ang=60)
        [cyl(m,(-X-.1,p[0],p[1]),(X+.1,p[0],p[1]),.028,I,8) for p in cur(np.array([-1,-.5,.5,1.]),.05)]; bx(m,(0,0,zr+.33),(span-.4,.12,.07),I,.01); m.quad((-X+.25,-.035,zr+.293),(X-.25,-.035,zr+.293),(X-.25,.035,zr+.293),(-X+.25,.035,zr+.293),'street_glow_warm'); [m.light((a,0,zr+.20),(1,.68,.40),12,r=.10,cone=85,rng=16) for a in np.linspace(-X+3.4,X-3.4,5)]
    for s in(-1,1):
        x0=s*(X-1.15); bx(m,(x0,0,zt-.42),(1.0,w-.1,.35),I,.03)
        for q in(-1,1): P=np.array([(x0,q*.42,.0),(x0,q*.45,2.4),(x0,q*.80,4.2),(x0,q*1.25,zt-.55)]); P=spl(P,6); tb(m,P,np.linspace(.15,.11,len(P)),I,16)
        bx(m,(x0,0,.10),(1.0,1.9,.22),'street_conc_b',.03); bx(m,(x0,0,2.4),(.10,.95,.16),I,.02)
        if stairs[0 if s<0 else 1]: sg=stairs[0 if s<0 else 1]; _stairs(m,s*(X-1.2) ,sg*(Y+.07),zt,2.2,sg)
    for a in(-X*.45,X*.45): bx(m,(a,0,zt-.42),(.30,.30,.07),'street_iron',.012); disc(m,(a,0,zt-.458),.10,'lamp_warm',16,(0,0,-1),.02,2); m.light((a,0,zt-.56),(1,.62,.32),45,r=.08,cone=72,rng=22)
    return m
# ---------------------------------------------------------------- preview helpers
def sheet(what,gap=.8):
    """lay several assets out in one mesh (for previews)"""
    m=Mesh(); x=0.
    for f in what.split(','):
        n,*a=f.split('|'); q=globals()[n](*[eval(i) for i in a]); v=q.arrays()[0]; lo,hi=v.min(0),v.max(0); _mg(m,q,(x-lo[0],0,0)); print(n,q.ntri,np.round(hi-lo,2),len(q.lights)); x+=hi[0]-lo[0]+gap
    return m
def demo(rain=True):
    """test street: road, lamps, banners, kerb chain, viaduct with train, shelter, signal"""
    m=Mesh(); H=road_half(6); m.merge(road_segment(60,6,-14.,seed=2)); L=lamp_modern(); B=banner('red'); 
    for y in(-24,0,24): _mg(m,L,(-H-.75,y,.15),PI/2); _mg(m,B,(-H-.75,y,.15),0 if y else 0); _mg(m,lamp_simple(),(H+.75,y,.15),-PI/2)
    _mg(m,bollard_chain(26.,2.),(-H-.45,8,.15)); _mg(m,railing(20.),(H+.45,10,.15)); _mg(m,bus_shelter(),(H+2.2,8,.15),PI*.5); _mg(m,signal(0),(H+.7,-18.6,.15)); _mg(m,signal(0),(-H-.7,-9.4,.15),PI); _mg(m,bench(),(-H-3.2,4,.15),PI/2); _mg(m,bin(),(-H-1.1,1.4,.15)); _mg(m,lamp_classic(),(-H-5.2,-3,.15),PI/2); _mg(m,lamp_classic(),(-H-5.2,12,.15),PI/2); _mg(m,bike_rack(),(-H-1.3,-5.5,.15),PI/2); _mg(m,kiosk(1),(-H-4.6,20,.15),PI*.5); _mg(m,planter(),(-H-3.4,8,.15),PI/2); _mg(m,cabinet(),(H+5.2,-2,.15),-PI/2)
    _mg(m,viaduct(60.),(H+10.,0,.0)); _mg(m,train(2),(H+10.-VIADUCT_TRACK_X,2,VIADUCT_RAIL_Z)); _mg(m,gantry(2*H+2.4),(0,27,.15)); _mg(m,kiosk(0),(-H-4.8,-8.5,.15),PI*.5); _mg(m,valve_box(),(-H-1.0,-1.2,.15)); _mg(m,footbridge(33.),(0,-27,0)); return m
