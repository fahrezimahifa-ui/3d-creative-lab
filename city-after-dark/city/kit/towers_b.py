"""Seven signature towers (set B): lantern, drum, screenhouse, comb, ledge, twinfin, cascade. Original designs, metres, front = -y."""
from mesh import *; import mats as MT
S2=np.sqrt(2.)
# ---------------------------------------------------------------- materials
MT.mat('tb_lime',type='stone',col=(.43,.37,.29),rough=.72,p=(1.6,.8)); MT.mat('tb_lime_pl',type='stone',col=(.46,.40,.32),rough=.7,p=(0,0)); MT.mat('tb_granite',type='stone',col=(.085,.08,.078),rough=.38,p=(1.5,.75)); MT.mat('tb_blade',type='stone',col=(.052,.054,.060),rough=.36,p=(3.0,4.0))
MT.mat('tb_steel',col=(.10,.105,.115),rough=.36,metal=.75,vary=.2); MT.mat('tb_alu',col=(.34,.345,.36),rough=.36,metal=.85,vary=.2); MT.mat('tb_dark',col=(.028,.029,.032),rough=.42,metal=.3,vary=.3); MT.mat('tb_fin',col=(.20,.19,.18),rough=.42,metal=.55,vary=.2); MT.mat('tb_bronze',col=(.20,.125,.065),rough=.38,metal=.85,vary=.25)
MT.mat('tb_unit',col=(.33,.34,.34),rough=.55,metal=.2,vary=.45); MT.mat('tb_slab',col=(.36,.345,.32),rough=.75,vary=.3); MT.mat('tb_white',col=(.60,.57,.52),rough=.65,vary=.2); MT.mat('tb_deck',col=(.17,.115,.075),rough=.7,vary=.5); MT.mat('tb_floor',type='stone',col=(.30,.27,.23),rough=.18,p=(1.2,1.2)); MT.mat('tb_wood',type='stone',col=(.28,.15,.07),rough=.45,p=(.45,14.)); MT.mat('tb_travert',type='stone',col=(.50,.41,.31),rough=.5,p=(1.8,.9))
MT.mat('tb_lattice',col=(.42,.29,.16),rough=.45,metal=.35,vary=.2); MT.mat('tb_person',col=(.03,.03,.035),rough=.8)
MT.mat('tb_glass',type='glass',col=(.86,.90,.89),f0=.05,vary=.006); MT.mat('tb_rail',type='glass',col=(.80,.86,.85),f0=.055,vary=.006); MT.mat('tb_amberglass',type='glass',col=(1.,.72,.36),f0=.05,vary=.01)
MT.mat('tb_leaf',type='leaf',col=(.050,.085,.022)); MT.mat('tb_leaf2',type='leaf',col=(.075,.095,.025)); MT.mat('tb_bark',col=(.07,.05,.035),rough=.95,vary=.5); MT.mat('tb_soil',col=(.05,.038,.026),rough=.95,vary=.5)
def _em(n,c,e,p=()): MT.mat('tb_'+n,type='emit',ecol=c,emit=e,p=p,wet=False)
_em('ceil',(1,.70,.40),2.6); _em('ceil_dim',(1,.66,.35),1.0); _em('line_warm',(1,.62,.30),4.5); _em('line_cool',(.66,.84,1.18),2.6); _em('line_cool_dim',(.70,.86,1.15),1.7); _em('crimson',(1.15,.020,.105),.80); _em('crimson_b',(1.15,.018,.095),.62); _em('crimson_c',(1.15,.026,.125),1.0); _em('crimson_hi',(1.2,.06,.20),2.6); _em('red',(1.2,.030,.030),4.6); _em('red_dim',(1.2,.03,.03),1.3); _em('amber',(1,.45,.12),1.55); _em('stair_w',(1,.70,.40),1.1); _em('stair_c',(.80,.90,1.05),1.0); _em('amber_hi',(1,.55,.20),5.5); _em('gold',(1,.50,.17),.62); _em('onyx',(1,.46,.15),.42); _em('cabin',(1,.80,.55),3.4); _em('magenta',(1.1,.05,.55),2.0); _em('path',(1,.60,.28),7.)
MT.mat('tb_lamp',type='emit',ecol=(1,.66,.34),emit=26.,nee=True,wet=False)
WARM=(1,.62,.30); WARMW=(1,.70,.42)
MT.facade('tb_lan',col=(.15,.115,.082),rough=.6,bay=2.4,floor=4.,winx=.64,winy=.62,sill=.2,mull=2,lit=.36,span=2,corr=.1,temp=3,recess=.22,mw=.045,wavy=.02,f0=.07,frame=(.10,.07,.045),transom=.68)
MT.facade('tb_lan_base',col=(.38,.32,.25),rough=.65,bay=4.8,floor=8.,winx=.62,winy=.76,sill=.1,mull=4,lit=.75,span=2,corr=.1,temp=0,recess=.45,mw=.05,wavy=.02,f0=.07,frame=(.10,.07,.045),transom=.66,strength=1.1)
MT.facade('tb_drum',col=(.045,.044,.046),rough=.4,bay=1.5,floor=4.,winx=.95,winy=.76,sill=.12,mull=1,lit=.37,span=5,corr=.5,temp=1,recess=0.,mw=.035,wavy=.012,f0=.13,frame=(.06,.06,.065))
MT.facade('tb_slot',col=(.10,.095,.09),rough=.5,bay=2.9,floor=4.,winx=.84,winy=.72,sill=.06,mull=2,lit=.80,span=1,corr=.0,temp=0,recess=.1,mw=.05,wavy=.01,f0=.06,strength=.9)
MT.facade('tb_scr',col=(.022,.023,.027),rough=.32,bay=1.5,floor=4.,winx=.96,winy=.82,sill=.09,mull=1,lit=.27,span=6,corr=.5,temp=1,recess=0.,mw=.03,wavy=.012,f0=.20,frame=(.04,.042,.05))
MT.facade('tb_comb',col=(.05,.05,.053),rough=.4,bay=1.5,floor=4.,winx=.93,winy=.70,sill=.17,mull=1,lit=.36,span=4,corr=.62,temp=1,recess=.06,mw=.035,wavy=.014,f0=.12)
MT.facade('tb_end',col=(.075,.076,.08),rough=.55,bay=3.,floor=4.,winx=.52,winy=.5,sill=.28,mull=1,lit=.35,span=1,corr=.0,temp=1,recess=.2,mw=.04,wavy=.02,f0=.08)
MT.facade('tb_ledge',col=(.46,.41,.345),rough=.75,bay=3.,floor=3.2,winx=.84,winy=.76,sill=.05,mull=3,lit=.44,span=1,corr=0.,temp=0,recess=.18,mw=.04,wavy=.02,f0=.06,frame=(.07,.06,.05),strength=1.15)
MT.facade('tb_ledge_b',col=(.12,.105,.09),rough=.6,bay=3.,floor=3.2,winx=.90,winy=.80,sill=.04,mull=2,lit=.52,span=2,corr=0.,temp=0,recess=.12,mw=.04,wavy=.02,f0=.07,frame=(.05,.045,.04),strength=1.15)
MT.facade('tb_twin',col=(.028,.029,.033),rough=.35,bay=1.5,floor=4.,winx=.95,winy=.80,sill=.1,mull=1,lit=.34,span=6,corr=.45,temp=3,recess=0.,mw=.035,wavy=.014,f0=.16)
MT.facade('tb_casc',col=(.085,.08,.075),rough=.5,bay=3.,floor=4.,winx=.90,winy=.74,sill=.12,mull=2,lit=.42,span=2,corr=.25,temp=3,recess=.10,mw=.04,wavy=.016,f0=.10,frame=(.06,.055,.05))
MT.facade('tb_sky',col=(.05,.05,.052),rough=.4,bay=3.,floor=8.,winx=.95,winy=.86,sill=.06,mull=2,lit=1.4,span=3,corr=.0,temp=1,recess=.15,mw=.05,wavy=.012,f0=.08,strength=1.2)
# ---------------------------------------------------------------- geometry helpers
A3=lambda x:np.asarray(x,float)
def _edges(P,closed=True):
    P=A3(P); e=np.roll(P,-1,0)-P; l=np.linalg.norm(e,axis=1); n=np.c_[e[:,1],-e[:,0]]/np.maximum(l,1e-9)[:,None]; 
    if not closed: n[-1]=n[-2]; l[-1]=0
    n0=np.roll(n,1,0)
    if not closed: n0[0]=n[0]
    return P,l,n,n0
def offs(P,d,closed=True):
    """offset CCW outline outwards by d (mitred)"""
    P,l,n,n0=_edges(P,closed); return P+d*(n0+n)/np.maximum(1+(n0*n).sum(1,keepdims=True),.2)
def sweep(m,P,prof,mat,closed=True,crease=28.,at=(0,0),vs=0.):
    """sweep profile [(offset,z),...] (outside, bottom->top) along CCW outline P. metric uv, smooth on curves, hard at corners"""
    P,l,n,n0=_edges(A3(P)+at,closed); K=len(P); i=np.arange(K if closed else K-1); j=(i+1)%K; sm=(n0*n).sum(1)>np.cos(np.radians(crease)); mt=(n0+n)/np.maximum(np.linalg.norm(n0+n,axis=1,keepdims=True),1e-9); mv=(n0+n)/np.maximum(1+(n0*n).sum(1,keepdims=True),.2)
    ni=np.where(sm[i,None],mt[i],n[i]); nj=np.where(sm[j,None],mt[j],n[i]); u=np.r_[0,np.cumsum(l)]; k=np.arange(len(i))*4; T=np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1).reshape(-1,3); mm=[mat]*(len(prof)-1) if isinstance(mat,str) else mat
    for (o0,z0),(o1,z1),mq in zip(prof[:-1],prof[1:],mm):
        A=P+o0*mv; B=P+o1*mv; o=np.ones(len(i)); v=np.stack([np.c_[A[i],o*z0],np.c_[A[j],o*z0],np.c_[B[j],o*z1],np.c_[B[i],o*z1]],1); L=max(np.hypot(o1-o0,z1-z0),1e-9); nr,nz=(z1-z0)/L,-(o1-o0)/L
        N=np.stack([np.c_[ni*nr,o*nz],np.c_[nj*nr,o*nz],np.c_[nj*nr,o*nz],np.c_[ni*nr,o*nz]],1); v0,v1=(z0-vs,z1-vs) if abs(z1-z0)>1e-6 else (o0,o1); uv=np.stack([np.c_[u[i],o*v0],np.c_[u[i]+l[i],o*v0],np.c_[u[i]+l[i],o*v1],np.c_[u[i],o*v1]],1)
        m.add(v.reshape(-1,3),T,mq,uv.reshape(-1,2),N.reshape(-1,3))
    return m
def ringb(m,P,z0,z1,o,mat,inn=0.,closed=True,at=(0,0)): return sweep(m,P,[(inn,z0),(o,z0),(o,z1),(inn,z1)],mat,closed,at=at)
def fan(m,P,z,mat,flip=False,at=(0,0)):
    P=A3(P)+at; K=len(P); c=P.mean(0); i=np.arange(K); j=(i+1)%K; t=np.c_[i,j,np.full(K,K)]; t=t[:,::-1] if flip else t; q=np.r_[P,[c]]; return m.add(np.c_[q,np.full(K+1,z)],t,mat,q)
_F6=np.array([((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)),((1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)),((1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)),((-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)),((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),((-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1))],float)
def boxes(m,C,S,mat,rot=0.):
    """N boxes, centres C (N,3), sizes S (N,3), rot about z"""
    C=np.atleast_2d(A3(C)); N=len(C); 
    if N==0: return m
    S=np.broadcast_to(A3(S),(N,3)); r=np.broadcast_to(A3(rot),(N,)); q=_F6[None]*S[:,None,None,:]/2; c,s=np.cos(r)[:,None,None],np.sin(r)[:,None,None]; X=np.stack([q[...,0]*c-q[...,1]*s,q[...,0]*s+q[...,1]*c,q[...,2]],-1)+C[:,None,None,:]
    uv=np.zeros((N,6,4,2)); z=q[...,2]+C[:,None,None,2]
    for f,(a,b) in enumerate([(0,2),(1,2),(0,2),(1,2),(0,1),(0,1)]): uv[:,f,:,0]=q[:,f,:,a]*(1 if f not in (2,3) else -1); uv[:,f,:,1]=z[:,f] if b==2 else q[:,f,:,1]
    k=np.arange(N*6)*4; return m.add(X.reshape(-1,3),np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1).reshape(-1,3),mat,uv.reshape(-1,2))
def bx(m,x0,x1,y0,y1,z0,z1,mat): return boxes(m,[((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)],[(x1-x0,y1-y0,z1-z0)],mat)
def rods(m,A,B,r,mat,k=4):
    A=np.atleast_2d(A3(A)); B=np.atleast_2d(A3(B)); N=len(A)
    if N==0: return m
    d=B-A; L=np.linalg.norm(d,axis=1); d=d/np.maximum(L,1e-9)[:,None]; up=np.where(np.abs(d[:,2:])<.9,np.array([[0,0,1.]]),np.array([[1.,0,0]])); x=np.cross(up,d); x/=np.linalg.norm(x,axis=1,keepdims=True); y=np.cross(d,x); a=(np.arange(k)+.5)/k*2*np.pi; rr=np.broadcast_to(A3(r),(N,))[:,None,None]*(S2 if k==4 else 1)
    o=(np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]); p0=A[:,None]+o*rr; p1=B[:,None]+o*rr; i=np.arange(k); j=(i+1)%k; v=np.stack([p0[:,i],p0[:,j],p1[:,j],p1[:,i]],2); n=np.stack([o[:,i],o[:,j],o[:,j],o[:,i]],2) if k>4 else None
    q=np.arange(N*k)*4; uv=np.zeros((N,k,4,2)); uv[:,:,2:,1]=L[:,None,None]; uv[:,:,1:3,0]=.1; return m.add(v.reshape(-1,3),np.stack([np.c_[q,q+1,q+2],np.c_[q,q+2,q+3]],1).reshape(-1,3),mat,uv.reshape(-1,2),None if n is None else n.reshape(-1,3))
def along(P,sp,closed=True,ends=True,at=(0,0)):
    """points along each edge at ~sp: positions (N,2), outward normals (N,2), box rotation (N,), edge id"""
    P,l,n,_=_edges(A3(P)+at,closed); O=[];Nn=[];E=[]; K=len(P)
    for i in range(K if closed else K-1):
        c=max(1,int(round(l[i]/sp))); q=np.arange(0 if ends else 1,c)/c; d=P[(i+1)%K]-P[i]; O.append(P[i]+q[:,None]*d); Nn.append(np.repeat(n[i:i+1],len(q),0)); E.append(np.full(len(q),i))
    O=np.concatenate(O); Nn=np.concatenate(Nn); return O,Nn,np.arctan2(Nn[:,0],-Nn[:,1]),np.concatenate(E)
def fins(m,P,sp,w,d,z0,z1,mat,closed=True,ends=False,at=(0,0),out=0.,every=1,sel=None):
    O,N,r,E=along(P,sp,closed,ends,at); k=np.arange(len(O))[::every] if sel is None else sel; O,N,r=O[k],N[k],r[k]; z0=np.broadcast_to(A3(z0),(len(O),)); z1=np.broadcast_to(A3(z1),(len(O),)); c=O+N*(out+d/2); return boxes(m,np.c_[c,(z0+z1)/2],np.c_[np.full(len(O),w),np.full(len(O),d),z1-z0],mat,r)
def rail(m,P,z,closed=True,h=1.1,mat='tb_rail',at=(0,0),post=2.,top='tb_alu'):
    """glass balustrade along outline"""
    sweep(m,P,[(0,z+.08),(0,z+h)],mat,closed,at=at); sweep(m,P,[(-.03,z+h),(.03,z+h),(.03,z+h+.05),(-.03,z+h+.05)],top,closed,at=at)
    if post: fins(m,P,post,.05,.05,z,z+h,top,closed,True,at,out=-.06)
    return m
def louvre(m,P,z0,z1,mat='tb_steel',back='tb_dark',step=.45,o=.35,closed=True,at=(0,0)):
    sweep(m,P,[(.02,z0),(.02,z1)],back,closed,at=at)
    for z in np.arange(z0+.1,z1-.1,step): sweep(m,P,[(.08,z+.16),(o,z),(o,z+.05),(.08,z+.21)],mat,closed,at=at)
    return m
def leaves(m,P,size,rng,mat='tb_leaf'):
    P=A3(P); N=len(P)
    if N==0: return m
    d=rng.normal(size=(N,3)); d[:,2]=np.abs(d[:,2])+.3; d/=np.linalg.norm(d,axis=1,keepdims=True); a=np.cross(d,rng.normal(size=(N,3))); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); s=(size*rng.uniform(.6,1.3,N))[:,None]; v=np.stack([P-a*s*.5,P-b*s*.3+a*s*.05,P+a*s*.5,P+b*s*.3+a*s*.05],1); k=np.arange(N)*4; uv=np.repeat(rng.random((N,2)),4,0); return m.add(v.reshape(-1,3),np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1).reshape(-1,3),mat,uv)
def bush(m,c,r,n,rng,mat='tb_leaf',size=.34,flat=.8):
    d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d[:,2]=np.abs(d[:,2])*1.1-.1; q=A3(c)+d*A3((r,r,r*flat))*(rng.uniform(.45,1.,(n,1))**.5)*(1+.25*np.sin(d[:,:1]*5+c[0])); return leaves(m,q,size,rng,mat)
def tree(m,c,h,rng,n=420,mat=None):
    x,y,z=c; mat=mat or ('tb_leaf' if rng.random()<.6 else 'tb_leaf2'); lean=rng.normal(size=2)*.05*h; top=np.array([x+lean[0],y+lean[1],z+h*.42]); rods(m,[(x,y,z)],[top],.04+.011*h,'tb_bark',5); K=8; a=rng.uniform(0,6.28)+np.arange(K)*2.4+rng.uniform(-.4,.4,K); rr=np.sqrt((np.arange(K)+.4)/K)*h*.27; q=top+np.c_[np.cos(a)*rr,np.sin(a)*rr,(.40-.26*(rr/(h*.27))**2+rng.uniform(-.05,.06,K))*h]; rods(m,np.repeat(top[None]-[0,0,h*.05],K,0),q,.02+.004*h,'tb_bark',4)
    for p in q: bush(m,p,h*rng.uniform(.17,.23),n//K,rng,mat,.16+.05*h,.75)
def person(m,x,y,z,rng,mat='tb_person'):
    h=rng.uniform(1.6,1.86); r=rng.uniform(.9,1.1); k=8; m.lathe([(.10,0),(.15*r,.45*h),(.22*r,.70*h),(.23*r,.80*h),(.07,.86*h),(.055,.88*h),(.10,.91*h),(.10,.97*h),(.02,h)],mat,k,(x,y,z))
def hedge(m,x0,x1,y0,y1,z,rng,h=.8,box='tb_granite',dens=9.,tall=0.):
    """planter with shrubs"""
    bx(m,x0,x1,y0,y1,z,z+.55,box); bx(m,x0+.12,x1-.12,y0+.12,y1-.12,z+.5,z+.57,'tb_soil'); A=(x1-x0)*(y1-y0); n=int(A*dens*3); q=np.c_[rng.uniform(x0+.1,x1-.1,n),rng.uniform(y0+.05,y1-.05,n),np.zeros(n)]; q[:,2]=z+.55+h*rng.random(n)**.7*(.55+.45*np.sin(q[:,0]*1.7+q[:,1]*2.3+x0)); leaves(m,q,.34,rng,'tb_leaf' if rng.random()<.5 else 'tb_leaf2')
# ---------------------------------------------------------------- roof plant
def _ahu(L=5.,W=2.2,H=2.1,n=3):
    m=Mesh(); bx(m,-L/2,L/2,-W/2,W/2,.35,.35+H,'tb_unit'); boxes(m,[(0,-W/2+.2,.17),(0,W/2-.2,.17)],(L+.3,.16,.34),'tb_steel'); z=np.arange(.6,.35+H-.2,.17); boxes(m,np.c_[np.zeros(len(z)),np.full(len(z),-W/2-.03),z],(L*.92,.08,.05),'tb_steel'); boxes(m,np.c_[np.zeros(len(z)),np.full(len(z),W/2+.03),z],(L*.92,.08,.05),'tb_steel')
    for i in range(n): m.lathe([(W*.34,.35+H),(W*.36,.35+H+.28),(W*.32,.35+H+.28),(W*.31,.35+H+.06),(.02,.35+H+.05)],'tb_dark',12,((i-(n-1)/2)*L/n,0,0),False)
    return m
def _ctower(W=4.2,H=4.4):
    m=Mesh(); bx(m,-W/2,W/2,-W/2,W/2,.6,H,'tb_unit'); louvre(m,rect(W,W),1.2,H-.7,'tb_unit','tb_dark',.34,.22); boxes(m,[(a*W*.42,b*W*.42,.3) for a in(-1,1) for b in(-1,1)],(.3,.3,.6),'tb_steel'); m.lathe([(W*.36,H),(W*.33,H+.5),(W*.36,H+1.1),(W*.33,H+1.1),(W*.30,H+.2),(.05,H+.15)],'tb_dark',18); rods(m,[(-W*.33,0,H+1.05),(0,-W*.33,H+1.05)],[(W*.33,0,H+1.05),(0,W*.33,H+1.05)],.03,'tb_alu'); return m
def _tank(r=1.5,h=3.):
    m=Mesh(); m.lathe([(r*.98,.4),(r,.42),(r,h),(r*.7,h+.35),(.01,h+.45)],'tb_unit',18); boxes(m,[(np.cos(a)*r*.8,np.sin(a)*r*.8,.2) for a in np.arange(4)*1.57],(.18,.18,.4),'tb_steel'); return m
def _dish(r=1.1):
    m=Mesh(); D=Mesh(); D.lathe([(.05,0),(r*.5,r*.10),(r*.85,r*.27),(r,r*.40),(r*.97,r*.42),(r*.8,r*.29),(r*.45,r*.13),(.02,r*.04)],'tb_white',18); rods(D,[(0,0,.05)],[(0,0,r*.8)],.03,'tb_steel'); m.merge(D,xform((0,0,1.5),0.,1.,.9)); rods(m,[(0,0,0)],[(0,0,1.5)],.07,'tb_steel',6); return m
def plant(m,w,d,z,rng,at=(0,0),fill=.62,big=False):
    """scatter roof plant in a w x d zone"""
    cx=max(1,int(w//(7. if big else 6.))); cy=max(1,int(d//(6. if big else 5.)))
    for i in range(cx):
        for j in range(cy):
            if rng.random()>fill: continue
            x=at[0]+(i+.5)*w/cx-w/2+rng.uniform(-.4,.4); y=at[1]+(j+.5)*d/cy-d/2+rng.uniform(-.3,.3); k=rng.random(); r=rng.integers(0,2)*np.pi/2 if min(w/cx,d/cy)>5.4 else 0
            if big and k<.45: u=_ctower(rng.uniform(3.6,4.4),rng.uniform(3.8,4.8))
            elif k<.66: u=_ahu(rng.uniform(3.6,5.),rng.uniform(1.9,2.4),rng.uniform(1.6,2.4),int(rng.integers(2,4)))
            elif k<.78: u=_tank(rng.uniform(1.,1.6),rng.uniform(2.2,3.2))
            elif k<.86: u=_dish(rng.uniform(.8,1.4)); r=rng.uniform(0,6.28)
            else: u=Mesh(); bx(u,-1.6,1.6,-1.3,1.3,0,2.7,'tb_slab'); bx(u,-1.8,1.8,-1.5,1.5,2.7,2.85,'tb_steel'); bx(u,-.5,.5,-1.36,-1.28,0,2.1,'tb_dark'); bx(u,-.25,.25,-1.42,-1.3,2.3,2.42,'tb_line_warm')
            m.merge(u,xform((x,y,z),r))
    n=max(2,cx); y0=rng.uniform(-.4,.4,n)*d; L=rng.uniform(.3,.8,n)*w; x0=rng.uniform(-.1,.1,n)*w; boxes(m,np.c_[at[0]+x0,at[1]+y0,np.full(n,z+.45)],np.c_[L,np.full(n,.5),np.full(n,.4)],'tb_alu'); return m
def mast(m,x,y,z0,z1,w=1.6,arms=3,rng=None,mat='tb_steel',lat=.72):
    """tapered lattice mast ending in a whip, aviation beacons"""
    zl=z0+(z1-z0)*lat; n=max(3,int((zl-z0)/(w*1.25))); z=np.linspace(z0,zl,n+1); r=np.linspace(w/2,w*.16,n+1); a=np.arange(4)*np.pi/2+np.pi/4; Q=np.stack([np.c_[x+S2*r[i]*np.cos(a),y+S2*r[i]*np.sin(a),np.full(4,z[i])] for i in range(n+1)]); rods(m,Q[:-1].reshape(-1,3),Q[1:].reshape(-1,3),.05+.02*w,mat); rods(m,Q.reshape(-1,3),np.roll(Q,-1,1).reshape(-1,3),.025+.008*w,mat); rods(m,Q[:-1].reshape(-1,3),np.roll(Q,-1,1)[1:].reshape(-1,3),.02+.008*w,mat); rods(m,np.roll(Q,-1,1)[:-1].reshape(-1,3),Q[1:].reshape(-1,3),.02+.008*w,mat)
    rods(m,[(x,y,zl-.5)],[(x,y,zl+(z1-zl)*.55)],.05*w+.05,'tb_alu',8); rods(m,[(x,y,zl+(z1-zl)*.5)],[(x,y,z1)],.028*w+.02,'tb_alu',6); k=np.linspace(.25,.9,arms); zz=z0+(zl-z0)*k
    for i,q in enumerate(zz): 
        t=i*2.1; e=np.array([np.cos(t),np.sin(t)]); R=w*.5+.9; rods(m,[(x,y,q)],[(x+e[0]*R,y+e[1]*R,q)],.05,mat); boxes(m,[(x+e[0]*R,y+e[1]*R,q+.6)],(.35,.18,2.2),'tb_white',t+1.57)
    boxes(m,[(x,y,z1),(x+w*.3,y,(z0+zl)/2),(x-w*.3,y,(z0+zl)/2)],(.28,.28,.34),'beacon_red')
def bmu(m,x,y,z,rot,reach=9.):
    """window cleaning crane"""
    u=Mesh(); bx(u,-1.6,1.6,-1.1,1.1,.3,1.5,'tb_unit'); boxes(u,[(-1.2,0,.15),(1.2,0,.15)],(.4,2.6,.3),'tb_steel'); rods(u,[(0,0,1.4)],[(0,0,4.)],.28,'tb_unit',8); rods(u,[(0,2.4,4.2),(0,-reach*.5,4.6)],[(0,-reach*.5,4.6),(0,-reach,4.1)],.2,'tb_unit',6); bx(u,-.6,.6,1.8,3.2,3.7,4.6,'tb_steel'); boxes(u,[(0,-reach,3.9)],(3.,.25,.25),'tb_steel'); rods(u,[(-1.3,-reach,3.9),(1.3,-reach,3.9)],[(-1.3,-reach,2.),(1.3,-reach,2.)],.02,'tb_steel'); bx(u,-1.5,1.5,-reach-.4,-reach+.4,1.2,2.2,'tb_alu'); m.merge(u,xform((x,y,z),rot))
def parapet(m,P,z,h=1.2,mat='tb_steel',at=(0,0),cap='tb_alu'): sweep(m,P,[(-.35,z+h),(-.35,z)][::-1] if False else [(0,z-.02),(.0,z+h),(.12,z+h),(.12,z+h+.12),(-.42,z+h+.12),(-.42,z+h),(-.35,z+h),(-.35,z)],[mat,cap,cap,cap,cap,cap,mat],at=at)
# ---------------------------------------------------------------- lobby
def lobby(m,P,z1,core,rng,wall='tb_travert',mull=3.,col=None,colr=.55,colmat='tb_granite',power=230.,frame='tb_bronze',at=(0,0),nl=4,doors=True,style=0,people=9,square=False):
    """transparent ground hall: outline P (glass line), core outline inside, height z1. style 0 vertical light lines, 1 backlit onyx panels, 2 horizontal coves, 3 timber slats with pendants"""
    P=A3(P)+at; core=A3(core)+at; zc=z1-.7; ringb(m,P,0,.16,.35,'tb_granite'); fan(m,offs(P,.35),.16,'tb_floor'); G=P; sweep(m,G,[(0,.2),(0,zc)],'tb_glass'); O,N,r,E=along(G,mull); boxes(m,np.c_[O-N*.06,np.full(len(O),(zc+.16)/2)],(.09,.24,zc-.16),frame,r)
    for z in (.2,3.1,zc*.62): ringb(m,G,z-.05,z+.05,.05,frame,-.08)
    fan(m,P,zc,'tb_white',True); sweep(m,P,[(0,zc),(0,z1)],'tb_steel'); sweep(m,core,[(0,.16),(0,zc)],wall)
    lo,hi=P.min(0),P.max(0); sp=3.6 if style!=1 else 2.7; X,Y=np.meshgrid(np.arange(lo[0]+2.2,hi[0]-1,sp),np.arange(lo[1]+2.2,hi[1]-1,sp)); q=np.c_[X.ravel(),Y.ravel()]
    def inside(q,R): 
        c=np.zeros(len(q),bool); a=R; b=np.roll(R,-1,0)
        for (x0,y0),(x1,y1) in zip(a,b): c^=((y0>q[:,1])!=(y1>q[:,1]))&(q[:,0]<(x1-x0)*(q[:,1]-y0)/((y1-y0) if abs(y1-y0)>1e-9 else 1e-9)+x0)
        return c
    k=inside(q,offs(P,-1.4))&~inside(q,offs(core,.5)); q=q[k]; o=np.full(len(q),zc-.04)
    if style==0: boxes(m,np.c_[q,o],(1.9,.16,.07),'tb_ceil')
    elif style==1: boxes(m,np.c_[q,o],(.34,.34,.07),'tb_ceil')
    elif style==2:
        for d in (1.2,3.4): ringb(m,offs(P,-d),zc-.14,zc-.03,.10,'tb_ceil')
    else:
        boxes(m,np.c_[q,o],(.16,.16,.06),'tb_ceil'); w=q[rng.random(len(q))<.5]; 
        for j in range(4): e=w+rng.uniform(-.8,.8,(len(w),2)); L=rng.uniform(2.,5.5,len(w)); boxes(m,np.c_[e,zc-L-.5],(.09,.09,1.0),'tb_ceil'); rods(m,np.c_[e,zc-L],np.c_[e,np.full(len(w),zc)],.012,'tb_dark')
    if style==0: O,N,r,E=along(core,3.6,ends=False); boxes(m,np.c_[O+N*.05,np.full(len(O),zc*.5)],(.07,.09,zc*.72),'tb_line_warm',r); ringb(m,core,zc-.35,zc-.2,.12,'tb_ceil')
    elif style==1:
        P2,l,n,_=_edges(core)
        for i in range(len(core)):
            c=max(1,int(l[i]//2.6)); t=(np.roll(core,-1,0)[i]-core[i])/l[i]; k=(np.arange(c)+.5)*l[i]/c; ro=np.arctan2(n[i][0],-n[i][1])
            for zz in np.arange(2.0,zc-1.,2.1): boxes(m,np.c_[core[i]+k[:,None]*t+n[i]*.06,np.full(c,zz)],(l[i]/c-.35,.12,1.75),'tb_onyx',ro)
    elif style==2:
        for zz in np.arange(2.6,zc,2.5): ringb(m,core,zz,zz+.09,.06,'tb_ceil'); ringb(m,core,zz-.12,zz,.16,'tb_bronze')
    else: fins(m,core,.42,.10,.22,.16,zc,'tb_wood',ends=True); ringb(m,core,zc-.5,zc-.38,.42,'tb_ceil'); ringb(m,core,.2,.3,.42,'tb_ceil')
    if len(q):
        s=q[rng.permutation(len(q))[:max(3,len(q)//6)]]; boxes(m,np.c_[s,np.full(len(s),.16+.24)],(2.2,.7,.46),'tb_wood',rng.integers(0,2,len(s))*1.57)
        for u in q[rng.permutation(len(q))[:people]]: person(m,u[0]+rng.uniform(-1.4,1.4),u[1]+rng.uniform(-1.4,1.4),.16,rng)
    if doors:
        f=np.array([(G[:,0].min()+G[:,0].max())/2,G[:,1].min()])
        for dx in (-5.4,0,5.4): 
            x,y=f[0]+dx,f[1]-.2; m.lathe([(1.35,.16),(1.35,2.7)],'tb_glass',20,(x,y,0)); m.lathe([(1.35,2.7),(1.45,2.7),(1.45,3.05),(.01,3.05)],frame,20,(x,y,0),False); m.lathe([(1.36,.16),(1.42,.16),(1.42,.3),(1.36,.3)],frame,20,(x,y,0),False); a=np.arange(4)*np.pi/2+dx+.5; e=np.c_[x+1.28*np.cos(a),y+1.28*np.sin(a)]; rods(m,[(x,y,.2)],[(x,y,2.7)],.05,frame,6); rods(m,np.c_[e,np.full(4,.2)],np.c_[e,np.full(4,2.7)],.03,frame)
            for (ex,ey) in e: m.quad((x,y,.25),(ex,ey,.25),(ex,ey,2.65),(x,y,2.65),'tb_glass'); rods(m,[(x,y,.3),(x,y,1.1)],[(ex,ey,.3),(ex,ey,1.1)],.025,frame)
    if col is not None:
        for x,y in A3(col)+at:
            if square: bx(m,x-colr,x+colr,y-colr,y+colr,.1,zc+.6,colmat); bx(m,x-colr*1.25,x+colr*1.25,y-colr*1.25,y+colr*1.25,.05,.7,'tb_granite')
            else: m.lathe([(colr*1.25,.1),(colr*1.25,.45),(colr,.55),(colr,zc+.6)],colmat,20,(x,y,0))
    c=P.mean(0); a=np.arange(nl)/nl*2*np.pi+np.pi/4; R=(np.abs(P-c).max(0)+np.abs(core-core.mean(0)).max(0))/2
    for t in a: 
        p=c+R*np.array([np.cos(t),np.sin(t)])*1.05; boxes(m,[(p[0],p[1],zc-.12)],(.5,.5,.12),'tb_lamp'); m.light((p[0],p[1],zc-.35),WARMW,power,.25,(0,0,-1),82,45.)
    return m
def canopy(m,x0,x1,y0,y1,z,mat='tb_bronze',ties=None,lines=3,edge='tb_line_warm'):
    bx(m,x0,x1,y0,y1,z,z+.32,mat); bx(m,x0+.2,x1-.2,y0+.2,y1-.1,z+.32,z+.40,'tb_dark'); bx(m,x0-.02,x1+.02,y0-.04,y0,z+.10,z+.16,edge); ys=np.linspace(y0+.8,y1-.6,lines); boxes(m,np.c_[np.full(lines,(x0+x1)/2),ys,np.full(lines,z-.02)],((x1-x0)*.94,.14,.06),'tb_ceil')
    if ties is not None: xs=np.linspace(x0+1.5,x1-1.5,ties[0]); rods(m,np.c_[xs,np.full(len(xs),y0+.7),np.full(len(xs),z+.3)],np.c_[xs,np.full(len(xs),y1),np.full(len(xs),z+ties[1])],.05,'tb_alu',6)
def _res(P,step,closed=True,exact=True):
    """resample outline to equal chords ~step, scaled so that chords are exactly step"""
    P=A3(P); Q=np.r_[P,P[:1]] if closed else P; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; n=int(round(l[-1]/step)); s=np.linspace(0,l[-1],n+1); R=np.c_[np.interp(s,l,Q[:,0]),np.interp(s,l,Q[:,1])]
    if exact: R*=step/np.linalg.norm(np.diff(R,axis=0),axis=1).mean()
    return R[:-1] if closed else R
# ================================================================ 1 LANTERN
def _octo(nx,ny,k,b=4.8): c=k*b/S2; hx=nx*b/2; hy=ny*b/2; return np.array([(-hx,-hy-c),(hx,-hy-c),(hx+c,-hy),(hx+c,hy),(hx,hy+c),(-hx,hy+c),(-hx-c,hy),(-hx-c,-hy)])
def lantern(seed=1):
    """318 m stepped masonry tower: octagonal tiers whose setbacks spiral around the shaft, amber glass lantern between four unequal piers, mast off centre"""
    m=Mesh(); rng=np.random.default_rng(seed); b=4.8
    T=[((11,9,1),12,36,(0,0)),((8,7,2),36,112,(2.6,.6)),((5,6,2),112,184,(8.6,1.8)),((5,4,2),184,232,(8.6,5.4)),((5,4,1),232,244,(10.,4.4))]
    B=_octo(11,9,1); O,N,r,E=along(B,b); lobby(m,offs(B,-2.4),12,rect(30,24),rng,col=O-N*.35,colr=.72,colmat='tb_lime',power=300,nl=4,style=1,square=True)
    ringb(m,B,0,.45,1.9,'tb_granite',-3.); ringb(m,B,.45,.85,1.1,'tb_granite',-1.); fan(m,B,11.3,'tb_white',True); k=np.arange(0,len(O),1); boxes(m,np.c_[(O+N*.62)[k],np.full(len(k),5.2)],(.34,.34,1.1),'tb_amber_hi',r[k]); 
    for z,h in ((4.5,.14),(5.8,.2)): boxes(m,np.c_[(O+N*.6)[k],np.full(len(k),z)],(.46,.5,h),'tb_bronze',r[k])
    for t,((nx,ny,k),z0,z1,at) in enumerate(T):
        P=_octo(nx,ny,k)+at; sweep(m,P,[(0,z0),(0,z1)],'tb_lan_base' if t==0 else 'tb_lan',vs=4. if t==0 else 0.); fan(m,P,z1,'roof'); up=1.9 if t<4 else .6
        fins(m,P,b,1.15,.95,z0,z1+up,'tb_lime'); O,N,r,E=along(P,b,ends=False); boxes(m,np.c_[O+N*.55,np.full(len(O),z1+up+.2)],(.85,.75,.4),'tb_lime_pl',r); boxes(m,np.c_[O+N*.97,np.full(len(O),(z0+z1)/2)],(.42,.14,z1-z0-5),'tb_lime_pl',r)
        if t: O,N,r,E=along(P,b/2); q=np.linalg.norm(O-P[E],axis=1); kk=np.nonzero(np.abs((q/b)%1-.5)<.1)[0]; fins(m,P,b/2,.5,.42,z0,z1-1.5,'tb_lime',ends=True,sel=kk)
        Pp,l,n,n0=_edges(P); c=(n+n0)/np.linalg.norm(n+n0,axis=1,keepdims=True); boxes(m,np.c_[P+c*.35,np.full(8,(z0+z1+up+1)/2)],np.c_[np.full(8,2.3),np.full(8,1.7),np.full(8,z1+up+1-z0)],'tb_lime',np.arctan2(c[:,0],-c[:,1])); boxes(m,np.c_[P+c*.35,np.full(8,z1+up+1.2)],(1.7,1.2,.5),'tb_lime_pl',np.arctan2(c[:,0],-c[:,1]))
        sweep(m,P,[(0,z1-2.6),(.55,z1-2.3),(.55,z1-.4),(1.1,z1),(1.1,z1+.35),(.5,z1+.45),(.5,z1+1.25),(-.35,z1+1.25),(-.35,z1)],'tb_lime_pl'); fins(m,P,.8,.34,.22,z1-2.0,z1-.7,'tb_lime_pl',ends=True,out=.55)
        for zb in ([z0+.0,z0+8] if t else [z0]): sweep(m,P,[(0,zb-.3),(.5,zb-.1),(.62,zb+.35),(.62,zb+.55),(0,zb+.8)],'tb_lime_pl')
        if t in (1,2): zb=(z0+z1)//8*4; louvre(m,P,zb+.6,zb+3.4,'tb_bronze','tb_dark',.4,.3); sweep(m,P,[(0,zb-.2),(.5,zb),(.5,zb+.5),(0,zb+.6)],'tb_lime_pl'); sweep(m,P,[(0,zb+3.4),(.5,zb+3.5),(.5,zb+4),(0,zb+4.2)],'tb_lime_pl')
        if t==0:
            for x in (-19.2,-9.6,9.6,19.2): boxes(m,[(x+2.4,-25-1.6,12.25)],(1.,.4,.3),'tb_lamp'); m.light((x+2.4,-25-1.7,12.6),WARM,420,.2,(0,.12,1),44,34.)
        if t:   # uplights on the terrace below this tier
            low=T[t-1]; PL=_octo(*low[0])+low[3]; J=np.roll(P,-1,0)
            for i in range(8):
                M=(P[i]+J[i])/2; gap=(PL[i]-M)@n[i]; ro=np.arctan2(n[i][0],-n[i][1])
                if gap<1.9: continue
                dd=np.clip(gap-1.3,1.1,3.0); 
                for f in ((-.27,.27) if l[i]>20 else (0,)): p=M+(J[i]-P[i])*f+n[i]*dd; boxes(m,[(p[0],p[1],z0+.35)],(1.1,.4,.5),'tb_dark',ro); boxes(m,[(p[0],p[1],z0+.62)],(.9,.26,.06),'tb_lamp',ro); m.light((p[0],p[1],z0+.85),WARM,(560 if i%2==0 else 400)*(dd/2.4)**.8,.2,(-n[i][0]*.12,-n[i][1]*.12,1),42,42.)
    # gardens on the two wide terraces
    z=112.; hedge(m,-22.,-20.6,-12,13,z,rng,.8,'tb_lime_pl'); 
    for y in np.linspace(-13,14,7): tree(m,(-19.+rng.uniform(-.6,.6),y,z+.3),rng.uniform(4.5,6.5),rng); boxes(m,[(-15.6,y+1.8,z+.35)],(.14,.14,.7),'tb_path')
    z=184.; hedge(m,-1.,18,-18.2,-16.8,z,rng,.8,'tb_lime_pl')
    for x in np.linspace(-1,18,6): tree(m,(x,-15.4+rng.uniform(-.5,.5),z+.3),rng.uniform(4.,6.),rng); boxes(m,[(x+1.7,-13.2,z+.35)],(.14,.14,.7),'tb_path')
    for x,y in ((-26.8,-14),(-26.8,4)): m.merge(_ahu(4.5,2.,2.),xform((x,y,36),np.pi/2))
    # ---- crown
    at=np.array(T[4][3]); z=244.; gx,gy=10.6,8.4; PT=_octo(5,4,1)+at; sweep(m,PT,[(-1.5,z),(-1.5,z+2.2),(-2.0,z+2.6),(-3.,z+2.6)],'tb_lime_pl'); fan(m,offs(PT,-3.),z+2.6,'roof_light'); Hp=((-1,-1,261.),(1,-1,300.),(1,1,280.),(-1,1,290.))
    for sx,sy,h in Hp:
        c=at+np.array([sx*(gx+1.2),sy*(gy+1.2)]); zs=[z+1.5,z+(h-z)*.55,z+(h-z)*.84,h]
        for w,za,zb in zip((4.6,3.7,2.7),zs[:-1],zs[1:]):
            q=rrect(w,w,w*.17,1); m.prism(q,za,zb,'tb_lime','tb_lime_pl',c); sweep(m,q,[(0,zb-1.5),(.22,zb-1.3),(.22,zb-.5),(.42,zb-.35),(.42,zb),(-.3,zb+.25)],'tb_lime_pl',at=c)
            for d in ((0,-1),(1,0),(0,1),(-1,0)):
                ro=np.arctan2(d[0],-d[1]); t=np.array([-d[1],d[0]]); d=np.array(d,float)
                for f in (-.2,.2): pp=c+d*(w/2+.02)+t*f*w; boxes(m,[(pp[0],pp[1],(za+zb-1.5)/2)],(w*.13,.10,zb-za-3.),'tb_dark',ro)
        boxes(m,[(c[0],c[1],h+.45)],(.3,.3,.4),'beacon_red'); 
        for ox,oy in ((2.95,-1.),(-1.,2.85)): p=c+np.array([sx*ox,sy*oy]); boxes(m,[(p[0],p[1],z+2.75)],(.5,.5,.4),'tb_dark'); boxes(m,[(p[0],p[1],z+2.97)],(.36,.36,.06),'tb_lamp'); m.light((p[0],p[1],z+3.2),WARM,230,.2,(-sx*(ox>1)*.10,-sy*(oy>1)*.10,1),44,46.)
    G=rect(2*gx,2*gy)+at; zg0,zg1=z+2.6,273.; sweep(m,G,[(0,zg0),(0,zg1)],'tb_amberglass'); fins(m,G,1.4,.10,.34,zg0,zg1+.5,'tb_bronze',ends=True,out=-.12); H=(zg1-zg0)/12
    for q in zg0+H*np.arange(13): ringb(m,G,q-.07,q+.07,.16,'tb_bronze',-.1)
    ringb(m,G,zg1,zg1+.6,.6,'tb_bronze',-gy); fan(m,G,zg1+.6,'tb_bronze'); ringb(m,G,zg1+.6,zg1+1.1,.1,'tb_bronze',-.5); IN=rect(16.,11.6)+at; sweep(m,IN,[(0,zg0),(0,zg1)],'tb_amber'); fins(m,IN,.7,.14,.5,zg0,zg1,'tb_bronze',ends=True); plant(m,16,12,zg1+.6,rng,at,.9)
    for q in zg0+H*(np.arange(12)+.5): ringb(m,IN,q,q+.14,1.1,'tb_bronze')
    O=rect(18.6,14.2)+at; n=20; A_=[(*O[i%4],zg0+i*1.3) for i in range(n)]; B_=[(*O[(i+1)%4],zg0+(i+1)*1.3) for i in range(n)]; rods(m,A_,B_,.16,'tb_dark'); boxes(m,np.c_[(A3(A_)+A3(B_))/2+[0,0,.3]],(.3,.3,.12),'tb_amber_hi')
    for dx,dy in ((0,-1),(0,1),(1,0),(-1,0)): m.light((at[0]+dx*(gx+.9),at[1]+dy*(gy+.9),z+15),(1,.47,.14),60,.6,(dx,dy,0),None,26.)
    c=at+np.array([gx+1.2,-gy-1.2]); mast(m,c[0],c[1],300,318,1.5,2); canopy(m,-9,9,-31.5,-24,5.6,ties=(4,4.),lines=4); 
    for s in(-1,1): boxes(m,[(s*8.6,-31.1,2.8)],(.3,.3,5.6),'tb_bronze')
    return m
# ================================================================ 2 DRUM
DRUM=dict(R=132/(2*np.pi),shafts=((-3.6,-17.3),(0,-17.3),(3.6,-17.3)),z=(13.,212.))   # elevator shafts (x,y) and travel range, for animation
def drum_cabin():
    """one glowing elevator car 2.6 x 2.3 x 3.4 m, origin at car floor. Animate z between DRUM['z'] at DRUM['shafts']"""
    m=Mesh(); bx(m,-1.3,1.3,-1.15,1.15,-.25,.05,'tb_steel'); bx(m,-1.3,1.3,-1.15,1.15,3.0,3.35,'tb_steel'); bx(m,-1.1,1.1,-.95,.95,2.9,3.0,'tb_cabin'); bx(m,-1.2,1.2,.95,1.1,.05,3.,'tb_ceil_dim'); boxes(m,[(a,b,1.5) for a in(-1.25,1.25) for b in(-1.1,1.1)],(.1,.1,3.),'tb_alu'); sweep(m,rect(2.5,2.2),[(0,.05),(0,3.)],'tb_glass'); bx(m,-1.25,1.25,-1.18,-1.12,-.2,-.1,'tb_line_cool'); r=np.random.default_rng(3); person(m,-.5,.2,.05,r); person(m,.35,-.15,.05,r); return m
def drum(cabins=True,seed=2):
    """232 m cylinder, thin slab rings, crimson ring at the parapet, full-height elevator slot at the front"""
    m=Mesh(); rng=np.random.default_rng(seed); R=DRUM['R']; N=88; ns=8; a=np.radians(-90)+(np.arange(ns/2,N-ns/2+1))/N*2*np.pi; arc=R*np.c_[np.cos(a),np.sin(a)]; p0,p1=arc[0],arc[-1]; hw=p0[0]; ys=-14.6; Z0,Z1=12,220; full=ngon(N,R,np.radians(-90)); out=np.r_[arc,[(-hw,ys)],[(hw,ys)]]
    sweep(m,arc,[(0,Z0),(0,Z1)],'tb_drum',False)
    belts=(72,148)
    for z in np.arange(Z0,Z1+.1,4.): ringb(m,arc,z-.16,z+.12,.62,'tb_slab',closed=False)
    for z in belts: louvre(m,arc,z+.3,z+3.7,'tb_steel','tb_dark',.42,.5,False); ringb(m,arc,z+3.8,z+4.2,.95,'tb_alu',closed=False); ringb(m,arc,z-.3,z+.15,.95,'tb_alu',closed=False)
    k=np.arange(0,len(arc),2); O=arc[k]; nn=O/R; boxes(m,np.c_[O+nn*.2,np.full(len(k),(Z0+Z1)/2)],(.10,.42,Z1-Z0),'tb_fin',np.arctan2(nn[:,0],-nn[:,1]))
    k=np.arange(4,len(arc),12); O=arc[k]; nn=O/R; boxes(m,np.c_[O+nn*.35,np.full(len(k),(Z0+Z1)/2)],(.55,.8,Z1-Z0),'tb_alu',np.arctan2(nn[:,0],-nn[:,1]))
    # ---- slot
    m.quad((-hw,ys,Z0),(hw,ys,Z0),(hw,ys,Z1+9),(-hw,ys,Z1+9),'tb_slot',((0,Z0),(2*hw,Z0),(2*hw,Z1+9),(0,Z1+9))); m.quad((-hw,p1[1],0),(-hw,ys,0),(-hw,ys,Z1+10),(-hw,p1[1],Z1+10),'tb_steel'); m.quad((hw,ys,0),(hw,p0[1],0),(hw,p0[1],Z1+10),(hw,ys,Z1+10),'tb_steel')
    for s in(-1,1): boxes(m,[(s*(hw+.05),p0[1]-.55,(Z0+Z1+10.4)/2)],(.45,1.9,Z1+10.4-Z0),'tb_alu'); boxes(m,[(s*(hw-.24),p0[1]-1.2,(Z0+Z1+9)/2)],(.05,.10,Z1+9-Z0),'tb_line_cool_dim'); boxes(m,[(s*(hw-.10),ys+.5,(Z0+Z1+9)/2)],(.10,.25,Z1+9-Z0),'tb_line_warm')
    for x,y in DRUM['shafts']: 
        for s in(-1.55,1.55): boxes(m,[(x+s,y+.9,(Z0+Z1)/2)],(.12,.22,Z1-Z0),'tb_alu')
    zt=np.arange(Z0,Z1+1,4.); boxes(m,np.c_[np.zeros(len(zt)),np.full(len(zt),ys-.5),zt],(2*hw,1.0,.3),'tb_steel'); boxes(m,np.c_[np.zeros(len(zt)),np.full(len(zt),ys-1.02),zt-.02],(2*hw,.05,.08),'tb_ceil'); zt=np.arange(Z0+8,Z1,24.); boxes(m,np.c_[np.zeros(len(zt)),np.full(len(zt),p0[1]+.7),zt],(2*hw,.35,.45),'tb_alu')
    if cabins:
        C=drum_cabin()
        for (x,y),zs in zip(DRUM['shafts'],((34,121,190),(17,78,158,206),(52,100,173))):
            for z in zs: m.merge(C,xform((x,y,z)))
    # ---- crown ring, two storeys
    zr=Z1+1.; sweep(m,arc,[(0,Z1),(0,zr)],'tb_steel',False); ch=rng.integers(0,3,(2,len(arc)-1))
    for lv in (0,1):
        for i in range(len(arc)-1): sweep(m,arc[i:i+2],[(.12,zr+lv*3.9),(.12,zr+3.9+lv*3.9)],('tb_crimson','tb_crimson_b','tb_crimson_c')[ch[lv,i]],False)
    for z,o,h in ((zr-.35,1.25,.4),(zr+3.75,.75,.28),(zr+7.8,1.35,.5)): ringb(m,arc,z,z+h,o,'tb_steel',closed=False)
    for z in (zr+.12,zr+7.62): ringb(m,arc,z,z+.12,.5,'tb_crimson_hi',closed=False)
    fins(m,arc,1.5,.09,.62,zr,zr+7.8,'tb_dark',False,True,out=.1); sweep(m,arc,[(-.6,zr+8.3),(-.6,Z1)][::-1] if False else [(1.35,zr+8.3),(-.7,zr+8.3)],'tb_steel',False); sweep(m,arc[::-1],[(.7,Z1),(.7,zr+8.3)],'tb_steel',False)
    rail(m,offs(arc,.9,False),zr+8.3,False,1.0,post=3.); fan(m,out,Z1,'roof')
    inn=ngon(40,9.5); sweep(m,inn,[(0,Z1),(0,Z1+7.5)],'tb_dark',at=(0,3)); louvre(m,inn,Z1+1.5,Z1+7,'tb_steel','tb_dark',.5,.4,at=(0,3)); fan(m,inn,Z1+7.5,'roof_light',at=(0,3)); plant(m,13,11,Z1+7.5,rng,(0,3),.9)
    for t in np.arange(8)*np.pi/4+.5: m.merge(_ahu(4.2,2.,2.),xform((14.5*np.cos(t),14.5*np.sin(t) if np.sin(t)>-.6 else -9,Z1),t+1.57))
    bmu(m,13.5,-8,zr+8.3-7,2.3,8.); rods(m,[(3,8,Z1+7),(-4,6,Z1+7)],[(3,8,Z1+13.2),(-4,6,Z1+11.)],.06,'tb_alu',6); boxes(m,[(3,8,Z1+13.3)],(.25,.25,.3),'beacon_red')
    # ---- base
    ci=ngon(56,R-3.4,np.pi/2); lobby(m,ci,12,ngon(24,9.),rng,col=(R-1.1)*np.c_[np.cos(np.arange(16)*np.pi/8+.196),np.sin(np.arange(16)*np.pi/8+.196)],colr=.6,colmat='tb_alu',frame='tb_steel',power=260,style=2); fan(m,full,11.3,'tb_white',True); sweep(m,full,[(0,11.3),(.5,11.3),(.7,12.2),(0,12.4)],'tb_alu'); ringb(m,ngon(N,R,-np.pi/2),0,.12,2.2,'paver_small',-3)
    q=np.arange(48)/48*2*np.pi; boxes(m,np.c_[(R-1.9)*np.cos(q),(R-1.9)*np.sin(q),np.full(48,11.24)],(.5,.5,.08),'tb_ceil',q)
    can=offs(ngon(64,R,np.radians(-90)),0)[np.r_[56:64,0:9]]; sweep(m,can,[(-3.2,5.2),(3.6,5.0),(3.8,5.2),(3.6,5.55),(-3.2,5.5)],'tb_alu',False); 
    for o in (-1.,.6,2.2): sweep(m,can,[(o,5.02),(o+.16,5.0)],'tb_ceil',False); sweep(m,can,[(o+.16,4.99),(o,4.99)][::-1],'tb_ceil',False)
    sweep(m,can,[(3.82,5.15),(3.82,5.3)],'tb_line_warm',False); return m
# ================================================================ 3 SCREENHOUSE
def _bow(w=46.,back=19.,fr=17.,r=5.):
    t=np.linspace(np.pi,2*np.pi,181); f=np.c_[np.sign(np.cos(t))*np.abs(np.cos(t))**.82*w/2,-2+fr*np.sign(np.sin(t))*np.abs(np.sin(t))**.92]; b=[]
    for cx,a0 in ((w/2-r,0),(-w/2+r,90)):
        for a in np.radians(np.linspace(a0,a0+90,13)): b.append((cx+r*np.cos(a),back-r+r*np.sin(a)))
    P=_res(np.r_[f,b],1.5); i=int(np.argmin(np.abs(P[:,0])+1e3*(P[:,1]>0))); return np.roll(P,-i,0)
SCREEN=dict(w=34.,h=120.,z0=112.)
def screenhouse(cid=0,seed=3):
    """304 m bow-fronted dark glass tower with a curved 34 x 120 m LED wall and a stepped golden lattice crown. Screen content id = cid + instance_seed%16; use cid=0 with instance seeds that are multiples of 16 (0 = violet silk, 12 = blue silk)"""
    nm=f'tb_screen{int(cid)}'; MT.mat(nm,type='screen',emit=.50,p=(float(cid),SCREEN['h']/SCREEN['w'],300.),wet=False)
    m=Mesh(); rng=np.random.default_rng(seed); P=_bow(); Z0,Z1=12,252; K=len(P)
    sweep(m,P,[(0,Z0),(0,Z1)],'tb_scr'); zs,ze=SCREEN['z0'],SCREEN['z0']+SCREEN['h']
    Q=offs(P,1.15); h=40; Fp=np.r_[Q[-h:],Q[:h+1]]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Fp,axis=0),axis=1))]; l-=l[h]; s=np.linspace(-SCREEN['w']/2,SCREEN['w']/2,49); A=np.c_[np.interp(s,l,Fp[:,0]),np.interp(s,l,Fp[:,1])]
    # floors: slab line every floor, fins; behind the screen nothing is lost
    for z in np.arange(Z0,Z1+.1,4.): ringb(m,P,z-.10,z+.10,.16,'tb_steel')
    fins(m,P,1.5,.07,.26,Z0,Z1,'tb_steel',ends=True,every=2); hid=np.linalg.norm(P[:,None]-A[None],axis=2).min(1)<1.6; vis=np.nonzero(~hid)[0]
    k=np.array([i for i in range(K) if i%8==4]); fins(m,P,1.5,.32,.75,Z0,np.where(hid[k],zs-1.,Z1+2.),'tb_fin',ends=True,sel=k)
    k=np.array([i for i in range(K) if i%8==0 and not hid[i]]); fins(m,P,1.5,.32,.75,Z0,Z1+2,'tb_fin',ends=True,sel=k)
    # ---- LED wall
    G=np.stack([np.c_[A,np.full(49,z)] for z in np.linspace(zs,ze,2)]); uv=np.stack([np.c_[np.linspace(0,1,49),np.full(49,v)] for v in(0,1)]).reshape(-1,2); m.grid(G,nm,uv)
    for za,zb in ((zs-1.1,zs),(ze,ze+1.1)): sweep(m,A,[(-1.1,za),(.35,za),(.35,zb),(-1.1,zb)],'tb_dark',False)
    for e,sg in ((0,-1),(-1,1)):
        p=A[e]; d=A[1]-A[0] if e==0 else A[-1]-A[-2]; d/=np.linalg.norm(d); n=np.array([d[1],-d[0]]); c=p+d*sg*.45-n*.35; boxes(m,[(c[0],c[1],(zs+ze)/2)],(.9,1.5,ze-zs+2.2),'tb_dark',np.arctan2(n[0],-n[1])); c=p+d*sg*.95; boxes(m,[(c[0],c[1],(zs+ze)/2)],(.07,.07,ze-zs+2.2),'tb_line_cool_dim',np.arctan2(n[0],-n[1]))
    zz=np.arange(zs+10,ze-1,10.); 
    for z in zz: sweep(m,A,[(.012,z),(.012,z+.05)],'tb_dark',False)
    k=np.arange(6,48,6); an=(A[k]-A[k-1]); an/=np.linalg.norm(an,axis=1,keepdims=True); nn=np.c_[an[:,1],-an[:,0]]; boxes(m,np.c_[A[k]-nn*.03,np.full(len(k),(zs+ze)/2)],(.05,.09,ze-zs),'tb_dark',np.arctan2(nn[:,0],-nn[:,1]))
    for z in (zs-1.1,ze+1.1): rail(m,offs(A,.8,False),z if z>zs else z-1.2,False,1.0,'tb_rail') if z>zs else None
    # belts
    for z in (60,): louvre(m,P,z+.2,z+7.8,'tb_steel','tb_dark',.5,.45); ringb(m,P,z-.4,z+.2,.9,'tb_alu'); ringb(m,P,z+7.8,z+8.4,.9,'tb_alu')
    for z in (100,): sweep(m,P,[(.04,z),(.04,z+4)],'tb_scr'); ringb(m,P,z-.2,z+.2,.8,'tb_alu'); ringb(m,P,z+3.8,z+4.2,.8,'tb_alu')
    # ---- crown, three lattice steps moving to the back-right
    parapet(m,P,Z1,1.4); fan(m,P,Z1,'roof'); steps=((.90,(0,.6),Z1,267.),(.68,(2.5,2.4),267.,281.),(.43,(5.5,4.0),281.,292.))
    for i,(sc,at,za,zb) in enumerate(steps):
        q=offs(P,0)*sc+at; q=_res(q,1.6,exact=False); n=len(q); z=np.arange(za,zb+.01,(zb-za)/round((zb-za)/2.0)); j=(np.arange(n)+1)%n; r=.13
        rods(m,np.c_[q[::2],np.full((n+1)//2,za)],np.c_[q[::2],np.full((n+1)//2,zb+1.2)],.17,'tb_lattice')
        for zi in z: ringb(m,q,zi-.13,zi+.13,.2,'tb_lattice',-.2)
        ii=np.arange(0,n-1,2); 
        for f in range(0,len(z)-2,2): rods(m,np.c_[q[ii],np.full(len(ii),z[f])],np.c_[q[(ii+2)%n],np.full(len(ii),z[f+2])],.09,'tb_lattice'); rods(m,np.c_[q[(ii+2)%n],np.full(len(ii),z[f])],np.c_[q[ii],np.full(len(ii),z[f+2])],.09,'tb_lattice')
        ringb(m,q,zb+1.,zb+1.45,.5,'tb_lattice',-.5); C=_res(offs(q,-3.4),2.4,exact=False); sweep(m,C,[(0,za),(0,zb-1.)],'tb_lattice'); fins(m,C,2.4,.22,.12,za+.8,zb-2.5,'tb_gold',ends=True); fan(m,offs(q,-.2),zb-.9,'roof'); fan(m,offs(q,-.2),zb-1.,'tb_white',True); ringb(m,C,za+.2,za+.34,.5,'tb_amber_hi'); ringb(m,offs(q,.5),zb+.75,zb+.86,.06,'tb_ceil')
        c=q.mean(0); nq=8 if i==0 else 6 if i==1 else 4
        for t in np.arange(nq):   # half outside grazing the lattice, half inside washing the core
            j0=int((t+.5)*n/nq)%n; nn=(q[j0]-c)/np.linalg.norm(q[j0]-c); p=q[j0]+nn*(1.0 if t%2==0 else -1.7); boxes(m,[(p[0],p[1],za+.4)],(.5,.5,.25),'tb_lamp'); m.light((p[0],p[1],za+.85),(1,.58,.24),190 if t%2==0 else 110,.3,(-nn[0]*.15,-nn[1]*.15,1) if t%2==0 else (0,0,1),62 if t%2==0 else None,24.)
    plant(m,10,8,291.1,rng,(5.5,3),.8); mast(m,9.,4.5,291.,304.,1.0,2); boxes(m,[(5.5,-3.5,294.)],(.3,.3,.4),'beacon_red'); bmu(m,-14,-6,Z1,.6,9)
    # ---- base
    L=offs(P,-2.6); lobby(m,_res(L,2.,exact=False),12,rect(26,16),rng,col=[p for i,p in enumerate(offs(P,-1.)) if i%6==3],colr=.6,colmat='tb_granite',frame='tb_steel',mull=2.,power=280,style=0); fan(m,P,11.3,'tb_white',True); sweep(m,P,[(0,11.3),(.6,11.3),(.6,12.3),(0,12.3)],'tb_alu')
    cq=np.r_[P[-11:],P[:12]]; sweep(m,cq,[(-2.6,5.6),(4.2,5.3),(4.4,5.5),(4.2,5.9),(-2.6,6.)],'tb_steel',False); sweep(m,cq,[(4.42,5.45),(4.42,5.6)],'tb_line_warm',False)
    for o in(-.8,.9,2.6): sweep(m,cq,[(o,5.45-o*.045),(o+.18,5.44-o*.045)],'tb_ceil',False)
    return m
def _stairwall(m,x,sg,y,z0,z1,rng,step=4.,w=.55,h=1.9,lit=.55):
    """column of narrow stair windows with frames on a wall facing +-x"""
    z=np.arange(z0,z1,step); n=len(z); boxes(m,np.c_[np.full(n,x+sg*.05),np.full(n,y),z],(.14,w+.24,h+.24),'tb_steel'); k=rng.random(n); c=rng.random(n)
    for q,mt in ((k>=lit,'tb_dark'),((k<lit)&(c<.7),'tb_stair_w'),((k<lit)&(c>=.7),'tb_stair_c')): boxes(m,np.c_[np.full(q.sum(),x+sg*.10),np.full(q.sum(),y),z[q]],(.08,w,h),mt)
# ================================================================ 4 COMB
def comb(seed=4):
    """276 m slab, deep fins of alternating length standing free above the roof, cool lines on every third fin (top 60 m)"""
    m=Mesh(); rng=np.random.default_rng(seed); W,D=57.,24.; P=rect(W,D); Z0,Z1=12,240
    for y,f in ((-D/2,0),(D/2,2)):
        a,b=((-W/2,y),(W/2,y)) if f==0 else ((W/2,y),(-W/2,y)); m.quad((*a,Z0),(*b,Z0),(*b,Z1),(*a,Z1),'tb_comb',((0,Z0),(W,Z0),(W,Z1),(0,Z1)))
    for x,sg in ((-W/2,-1),(W/2,1)):
        a,b=((x,D/2),(x,-D/2)) if sg<0 else ((x,-D/2),(x,D/2)); m.quad((*a,Z0),(*b,Z0),(*b,Z1),(*a,Z1),'tb_end',((0,Z0),(D,Z0),(D,Z1),(0,Z1)))
        for y0,y1,h in ((-D/2,-D/2+6.5,Z1+7),(D/2-8.,D/2,Z1+3)): bx(m,min(x,x+sg*1.3),max(x,x+sg*1.3),y0,y1,0,h,'tb_blade')
        _stairwall(m,x+sg*1.3,sg,-D/2+3.4,Z0+3,Z1+4,rng); _stairwall(m,x+sg*1.3,sg,D/2-2.4,Z0+5,Z1,rng,4.,.4,1.2,.35)
        for z in np.arange(Z0,Z1,24.): bx(m,min(x,x+sg*1.36),max(x,x+sg*1.36),-D/2,-D/2+6.5,z-.1,z+.1,'tb_steel'); bx(m,min(x,x+sg*1.36),max(x,x+sg*1.36),D/2-8.,D/2,z-.1,z+.1,'tb_steel')
        for yy in np.arange(-4.5,3.,1.5): bx(m,min(x,x+sg*.5),max(x,x+sg*.5),yy-.06,yy+.06,Z0,Z1,'tb_fin')
        for z in np.arange(Z0,Z1,4.): bx(m,min(x,x+sg*.7),max(x,x+sg*.7),-D/2+6.5,D/2-8.,z-.12,z+.12,'tb_steel')
    n=20; xs=np.linspace(-W/2,W/2,n); H=np.array([276.,254.,267.,250.]); belts=(76,156)
    for z in np.arange(Z0,Z1+.1,4.): boxes(m,[(0,-D/2-.2,z),(0,D/2+.2,z)],(W,.42,.26),'tb_steel')
    for z in belts:
        for s in(-1,1): 
            zz=np.arange(z+.3,z+7.8,.45); bx(m,-W/2,W/2,min(s*(D/2),s*(D/2+.12)),max(s*(D/2),s*(D/2+.12)),z,z+8,'tb_dark'); boxes(m,np.c_[np.zeros(len(zz)),np.full(len(zz),s*(D/2+.3)),zz],(W,.3,.06),'tb_steel'); boxes(m,[(0,s*(D/2+.4),z),(0,s*(D/2+.4),z+8)],(W,.8,.4),'tb_alu')
    for s in(-1,1):
        h=H[(np.arange(n)+(0 if s<0 else 2))%4]; dp=1.7; y=s*(D/2+dp/2); boxes(m,np.c_[xs,np.full(n,y),(h+0)/2],np.c_[np.full(n,.42),np.full(n,dp),h],'tb_fin')
        dy=np.where(np.arange(n)%2==0,2.6,1.6); boxes(m,np.c_[xs,s*(D/2-dy/2),(Z1-2+h)/2],np.c_[np.full(n,.42),dy,h-Z1+2],'tb_fin')   # above the roof the fins get deeper
        k=np.arange(0,n,3); boxes(m,np.c_[xs[k],np.full(len(k),s*(D/2+dp+.03)),h[k]-30],(.13,.09,60.),'tb_line_cool'); boxes(m,np.c_[xs,np.full(n,s*(D/2+dp)),np.full(n,Z0/2+3)],(.5,.12,Z0-6),'tb_alu')
        xm=(xs[1:]+xs[:-1])/2; boxes(m,np.c_[xm,np.full(n-1,s*(D/2+.16)),np.full(n-1,(Z0+Z1)/2)],(.09,.3,Z1-Z0),'tb_steel')
        for z in (Z1+4.,Z1+9.): boxes(m,[(0,s*(D/2-.6),z)],(W,.22,.35),'tb_steel')
    # teeth ties across the roof
    k=np.arange(0,n,4); rods(m,np.c_[xs[k],np.full(len(k),-D/2),np.full(len(k),Z1+9.)],np.c_[xs[k],np.full(len(k),D/2),np.full(len(k),Z1+9.)],.2,'tb_steel')
    fan(m,P,Z1,'roof'); parapet(m,rect(W-.4,D-.4),Z1,1.2); B=rect(40,11); sweep(m,B,[(0,Z1),(0,Z1+6)],'tb_dark'); louvre(m,B,Z1+.8,Z1+5.6,'tb_steel','tb_dark',.45,.35); fan(m,B,Z1+6,'roof_light'); plant(m,38,10,Z1+6,rng,(0,0),.95,True); plant(m,50,4.5,Z1,rng,(0,-8.6),.6); plant(m,50,4.5,Z1,rng,(0,8.6),.6); mast(m,-17,2,Z1+6,274,1.2,3); bmu(m,24.5,-4,Z1,1.2,7)
    for x in(-18.,0.,18.):
        for y in(-9.,9.): boxes(m,[(x,y,Z1+1.9)],(.5,.5,.25),'tb_lamp'); m.light((x,y,Z1+2.3),(.74,.88,1.12),105,.25,(0,0,1),None,30.)
    boxes(m,[(xs[0],-D/2-.8,276.3),(xs[16],-D/2-.8,276.3),(xs[2],D/2+.8,276.3)],(.3,.3,.4),'beacon_red')
    # base: glazed hall behind the fins, long canopy, stair plinth
    lobby(m,rect(W-3,D-3),12,rect(34,9),rng,wall='tb_white',style=2,frame='tb_steel',power=300,nl=4,col=[(x,y) for x in xs[1:-1:3] for y in(-8.2,8.2)],colr=.5,colmat='tb_white'); fan(m,P,11.3,'tb_white',True); sweep(m,P,[(0,11.3),(.3,11.3),(.3,12),(0,12)],'tb_alu'); canopy(m,-15,15,-19.5,-12.2,5.4,'tb_steel',(6,5.5)); boxes(m,[(x,-19.,2.75) for x in(-14.2,-5,5,14.2)],(.28,.28,5.4),'tb_alu')
    for i,(o,h) in enumerate(((3.4,.0),(2.8,.0))): ringb(m,P,0,.16*(2-i)*.5,o+1.2-i*.5,'paver_small',-2)
    k=np.arange(1,n,2); boxes(m,np.c_[xs[k],np.full(len(k),-D/2-1.95),np.full(len(k),.25)],(.3,.3,.2),'tb_path'); return m
# ================================================================ 5 LEDGE
def ledge(seed=5):
    """248 m residential tower of shifted 5-storey boxes with planted terraces and glass balconies"""
    m=Mesh(); rng=np.random.default_rng(seed); fl=3.2; Z0=12.8; NB=14; prev=None; shift=[(0,0),(3,0),(-1.5,3),(-3.5,-1.5),(1.5,-3.),(4,1.),(0,3),(-4,0),(-1.,-3),(3.5,-1.5),(2.,2.5),(-3,2.),(-2,-2.5),(1.5,0)]
    R=[]
    for i in range(NB):
        w=(30 if i%3 else 33)-(3 if i>9 else 0); d=(24 if i%2 else 27)-(3 if i>10 else 0); R.append((np.array(shift[i],float),w,d))
    for i,(c,w,d) in enumerate(R):
        z0=Z0+i*5*fl; z1=z0+5*fl; P=rect(w,d)+c; fm='tb_ledge' if i%4!=2 else 'tb_ledge_b'; sm='tb_white' if i%4!=2 else 'tb_bronze'; sweep(m,P,[(0,z0+.0),(0,z1)],fm); fan(m,P,z0,'tb_white',True); fan(m,P,z1,'tb_deck')
        # box frame: strong slab at top and bottom, corner posts
        ringb(m,P,z0-.05,z0+.42,.38,sm,-.2); ringb(m,P,z1-.5,z1-.02,.38,sm,-.2); boxes(m,np.c_[P,np.full(4,(z0+z1)/2)],(.75,.75,5*fl),sm)
        O,N,r,E=along(P,3.); q=rng.random(len(O))<.45; boxes(m,np.c_[(O+N*.1)[q],np.full(q.sum(),(z0+z1)/2)],(.32,.36,5*fl-.4),sm,r[q])
        # recess soffit lights under overhangs
        if prev is not None:
            pc,pw,pd=prev; lo,hi=P.min(0),P.max(0); X,Y=np.meshgrid(np.arange(lo[0]+.9,hi[0],3.),np.arange(lo[1]+.9,hi[1],3.)); q=np.c_[X.ravel(),Y.ravel()]; o=(np.abs(q-pc)>np.array([pw/2+.3,pd/2+.3])).any(1); q=q[o]; boxes(m,np.c_[q,np.full(len(q),z0-.03)],(.22,.22,.05),'tb_ceil')
        # balconies: runs along each side on floors 1..4
        for e in range(4):
            a=P[e]; b=P[(e+1)%4]; L=np.linalg.norm(b-a); t=(b-a)/L; nn=np.array([t[1],-t[0]]); ro=np.arctan2(nn[0],-nn[1]); nb=int(round(L/3)); dp=1.75 if e%2==0 else 1.45
            for f in range(1,5):
                k=0
                while k<nb:
                    run=int(rng.integers(2,5)); gap=int(rng.integers(0,3)); run=min(run,nb-k)
                    if rng.random()<(.78 if (i+e)%3 else .4):
                        s0=k*3+.25; s1=(k+run)*3-.25; z=z0+f*fl; mid=a+t*(s0+s1)/2; bw=s1-s0; boxes(m,[(*(mid+nn*dp/2),z-.09)],(bw,dp,.2),sm,ro); q=np.array([a+t*s0,a+t*s0+nn*(dp-.06),a+t*s1+nn*(dp-.06),a+t*s1]); rail(m,q,z,False,1.08,post=1.5)
                        if run>2 and rng.random()<.7: pm=a+t*(k+run//2)*3; boxes(m,[(*(pm+nn*dp*.46),z+1.3)],(.08,dp*.9,2.5),'tb_wood',ro)
                        u=rng.random()
                        if u<.5: p=a+t*(s0+.7)+nn*(dp-.45); boxes(m,[(*p,z+.3)],(1.1,.4,.5),'tb_granite',ro); bush(m,(*p,z+.75),.55,34,rng,'tb_leaf',.24)
                        if u>.45: p=a+t*(s1-1.2)+nn*(dp*.5); boxes(m,[(*p,z+.4)],(.9,.7,.7),'tb_dark',ro)
                        if rng.random()<.25: p=a+t*(s0+bw*.5)+nn*(dp*.5); boxes(m,[(*p,z+fl-.24)],(.3,.3,.06),'tb_ceil')
                    k+=run+gap
        # terraces on the roof of this box, outside the next one
        if i<NB-1:
            nc,nw,nd=R[i+1]; lo,hi=P.min(0),P.max(0); a,b=nc-[nw/2,nd/2],nc+[nw/2,nd/2]; rail(m,offs(P,.1),z1,True,1.05)
            for x0,x1,y0,y1 in ((lo[0],a[0],lo[1],hi[1]),(b[0],hi[0],lo[1],hi[1]),(max(lo[0],a[0]),min(hi[0],b[0]),lo[1],a[1]),(max(lo[0],a[0]),min(hi[0],b[0]),b[1],hi[1])):
                if x1-x0<1.3 or y1-y0<1.3: continue
                X=x1-x0>y1-y0; L=(x1-x0) if X else (y1-y0); wd=(y1-y0) if X else (x1-x0); s=.8
                while s<L-3:
                    ln=rng.uniform(2.5,6.); ln=min(ln,L-s-.6); bw=min(1.3,wd*.55); outer=(y0<nc[1]) if X else (x0<nc[0]); o0=.3 if outer else wd-.3-bw
                    if X: hedge(m,x0+s,x0+s+ln,y0+o0,y0+o0+bw,z1,rng,.9,'tb_white'); tc=(x0+s+ln/2,y0+o0+bw/2)
                    else: hedge(m,x0+o0,x0+o0+bw,y0+s,y0+s+ln,z1,rng,.9,'tb_white'); tc=(x0+o0+bw/2,y0+s+ln/2)
                    if wd>2.2 and rng.random()<.8: tree(m,(*tc,z1+.5),rng.uniform(3.2,5.2),rng,330)
                    s+=ln+rng.uniform(.8,2.2)
                p=((x0+x1)/2,(y0+y1)/2); k=np.arange(1.5,L-1,3.4); boxes(m,np.c_[(x0+k,np.full(len(k),p[1])) if X else (np.full(len(k),p[0]),y0+k)].T.reshape(-1,2) if False else np.c_[x0+k if X else np.full(len(k),p[0]),np.full(len(k),p[1]) if X else y0+k,np.full(len(k),z1+.32)],(.12,.12,.6),'tb_dark'); boxes(m,np.c_[x0+k if X else np.full(len(k),p[0]),np.full(len(k),p[1]) if X else y0+k,np.full(len(k),z1+.65)],(.14,.14,.08),'tb_path')
                if wd>2.4: m.light((p[0],p[1],z1+2.6),WARMW,16,.15,(0,0,-1),None,14.)
        prev=(c,w,d)
    # crown: penthouse pavilion, pergola, plant screen
    c,w,d=R[-1]; z=Z0+NB*5*fl; P=rect(w,d)+c; rail(m,offs(P,.1),z,True,1.1); H=rect(w-9,d-9)+c+[1.5,1.]; sweep(m,H,[(0,z),(0,z+3.2)],'tb_ledge_b'); ringb(m,H,z+3.2,z+3.6,1.6,'tb_white',-.2); fan(m,H,z+3.6,'roof_light'); L=rect(w-15,d-13)+c+[2.,1.]; louvre(m,L,z+3.6,z+8,'tb_wood','tb_dark',.35,.2); fan(m,L,z+7.4,'roof'); plant(m,w-16,d-14,z+7.4,rng,c+[2.,1.],.9); fan(m,H,z+3.55,'roof_light')
    lo=P.min(0); hi=P.max(0)
    for x in np.arange(lo[0]+2,hi[0]-1,4.2): tree(m,(x,lo[1]+1.4,z+.5),rng.uniform(3.4,5.),rng,380)
    hedge(m,lo[0]+.4,hi[0]-.4,lo[1]+.4,lo[1]+1.9,z,rng,.9,'tb_white'); hedge(m,lo[0]+.4,lo[0]+1.7,lo[1]+3,hi[1]-1,z,rng,.9,'tb_white'); xs=np.arange(lo[0]+4,hi[0]-3,1.2); boxes(m,np.c_[xs,np.full(len(xs),lo[1]+3.4),np.full(len(xs),z+3.)],(.1,2.6,.18),'tb_wood'); m.light((c[0],lo[1]+3.4,z+2.6),WARMW,26,.15,(0,0,-1),None,16.); mast(m,hi[0]-5,hi[1]-5,z+3.6,248.,.6,1); 
    # base
    B=rect(33,27); lobby(m,rect(30,24),Z0,rect(15,11),rng,wall='tb_wood',style=3,frame='tb_bronze',colmat='tb_white',col=[(x,y) for x in(-15.4,-5.2,5.2,15.4) for y in(-12.4,12.4)],colr=.55,power=260); ringb(m,B,Z0-1.2,Z0-.05,.8,'tb_white',-1.8); canopy(m,-8,8,-19.5,-12,4.6,'tb_wood',(4,4.)); fan(m,B,Z0-1.2,'tb_white',True); ringb(m,B,0,.15,4.,'paver_small',-2.)
    for x0,x1 in ((-20,-9.5),(9.5,20)): hedge(m,x0,x1,-17,-14.8,0.15,rng,1.1); tree(m,((x0+x1)/2,-16,.6),7.5,rng,900); tree(m,((x0+x1)/2+3.4,-15.8,.6),6.2,rng,800)
    return m
# ================================================================ 6 TWINFIN
def _yz(m,poly,x0,x1,mat):
    """extrude polygon given in (y,z), CCW seen from +x, from x0 to x1"""
    P=A3(poly); K=len(P); t=np.array(earclip(P)); m.add(np.c_[np.full(K,x1),P],t,mat,P); m.add(np.c_[np.full(K,x0),P],t[:,::-1],mat,P); i=np.arange(K); j=(i+1)%K; o=np.ones(K); v=np.stack([np.c_[o*x0,P[i]],np.c_[o*x0,P[j]],np.c_[o*x1,P[j]],np.c_[o*x1,P[i]]],1); L=np.linalg.norm(P[j]-P[i],axis=1); vert=np.abs(P[j]-P[i])[:,1]>np.abs(P[j]-P[i])[:,0]
    uv=np.stack([np.c_[np.where(vert,x0,P[i,0]),np.where(vert,P[i,1],x0)],np.c_[np.where(vert,x0,P[j,0]),np.where(vert,P[j,1],x0)],np.c_[np.where(vert,x1,P[j,0]),np.where(vert,P[j,1],x1)],np.c_[np.where(vert,x1,P[i,0]),np.where(vert,P[i,1],x1)]],1); k=i*4; m.add(v.reshape(-1,3),np.stack([np.c_[k,k+2,k+1],np.c_[k,k+3,k+2]],1).reshape(-1,3),mat,uv.reshape(-1,2)); return m
def twinfin(seed=6):
    """335 m slim tower between two end blades rising 30 m over the roof, red light slots inside the blades"""
    m=Mesh(); rng=np.random.default_rng(seed); W,D=27.,27.; Z0,Z1=12,304; nt=2.4; nw=1.5
    P=np.array([(-W/2,-D/2),(-nw,-D/2),(-nw,-D/2+nt),(nw,-D/2+nt),(nw,-D/2),(W/2,-D/2),(W/2,D/2),(-W/2,D/2)]); sweep(m,P,[(0,Z0),(0,Z1)],'tb_twin')
    for z in np.arange(Z0,Z1+.1,4.): boxes(m,[(-(W/2+nw)/2,-D/2-.14,z),((W/2+nw)/2,-D/2-.14,z)],(W/2-nw,.30,.22),'tb_alu'); boxes(m,[(0,D/2+.14,z)],(W,.30,.22),'tb_alu'); boxes(m,[(0,-D/2+nt-.12,z)],(2*nw,.25,.5),'tb_steel')
    for s in(-1,1):
        x=np.arange(-W/2,W/2+.1,1.5); x=x[np.abs(x)>=nw-.01] if s<0 else x; boxes(m,np.c_[x,np.full(len(x),s*(D/2+.12)),np.full(len(x),(Z0+Z1)/2)],(.07,.30,Z1-Z0),'tb_steel'); x=np.array([-W/2+4.5,-nw,nw,W/2-4.5]); boxes(m,np.c_[x,np.full(4,s*(D/2+.35)),np.full(4,(Z0+Z1+1.3)/2)],(.4,.8,Z1+1.3-Z0),'tb_fin')
    boxes(m,[(0,-D/2+nt-.3,(Z0+Z1)/2)],(.10,.12,Z1-Z0-8),'tb_line_cool_dim')
    for z in (100,204):   # sky lobbies
        for s in(-1,1): y=s*(D/2+.02); a,b=((-W/2,y),(W/2,y)) if s<0 else ((W/2,y),(-W/2,y)); m.quad((*a,z),(*b,z),(*b,z+8),(*a,z+8),'tb_sky',((0,0),(W,0),(W,8),(0,8))) if s>0 else [m.quad((c0,y,z),(c1,y,z),(c1,y,z+8),(c0,y,z+8),'tb_sky',((0,0),(12,0),(12,8),(0,8))) for c0,c1 in((-W/2,-nw),(nw,W/2))]; boxes(m,[(0,s*(D/2+.5),z-.1),(0,s*(D/2+.5),z+8.1)],(W,1.,.5),'tb_alu')
        X=np.linspace(-W/2,W/2,7)
        for s in(-1,1): y=s*(D/2+.7); rods(m,np.r_[np.c_[X[:-1],np.full(6,y),np.full(6,z)],np.c_[X[1:],np.full(6,y),np.full(6,z)]],np.r_[np.c_[X[1:],np.full(6,y),np.full(6,z+8)],np.c_[X[:-1],np.full(6,y),np.full(6,z+8)]],.16,'tb_alu')
    # ---- blades: 3 m thick, 35 m deep, sloped heads, tall slit lit red
    for sg,top in ((-1,335.),(1,328.)):
        a,b=(W/2,W/2+2.8); x0,x1=(a,b) if sg>0 else (-b,-a); y0,y1=-17.6,17.4; s0,s1=-6.6,-4.2; zs0,zs1=214.,top-7.
        dz=9.; hz=lambda y:top-dz*(y-y0)/(y1-y0)
        _yz(m,[(y0,0),(s0,0),(s0,hz(s0)),(y0,hz(y0))],x0,x1,'tb_blade'); _yz(m,[(s1,0),(y1,0),(y1,hz(y1)),(s1,hz(s1))],x0,x1,'tb_blade'); _yz(m,[(s0,0),(s1,0),(s1,zs0),(s0,zs0)],x0,x1,'tb_blade'); _yz(m,[(s0,zs1),(s1,zs1),(s1,hz(s1)),(s0,hz(s0))],x0,x1,'tb_blade')
        xm=(x0+x1)/2; boxes(m,[(xm,s0+.05,(zs0+zs1)/2),(xm,s1-.05,(zs0+zs1)/2)],(.5,.10,zs1-zs0),'tb_red'); zz=np.arange(zs0+4,zs1,8.); boxes(m,np.c_[np.full(len(zz),xm),np.full(len(zz),(s0+s1)/2),zz],(1.6,s1-s0,.35),'tb_steel')
        # metal edge trims on the blade noses, horizontal reveals
        boxes(m,[(xm,y0-.12,hz(y0)/2)],(.5,.24,hz(y0)-1),'tb_alu'); boxes(m,[(xm,y1+.12,hz(y1)/2)],(.5,.24,hz(y1)-1),'tb_alu')
        for z in (100,108,204,212,304): boxes(m,[(xm,(y0+y1)/2,z)],(2.8+.5,y1-y0+.5,.35),'tb_steel')
        # outer faces: shallow vertical ribs and a service slot
        xo=x1 if sg>0 else x0; Y=np.arange(y0+2.2,y1-1,2.7); Y=Y[(Y<s0-.5)|(Y>s1+.5)]; boxes(m,np.c_[np.full(len(Y),xo+sg*.13),Y,np.full(len(Y),160.)],(.26,.22,318.-12),'tb_steel'); 
        _stairwall(m,xo,sg,8.95,18.,300.,rng); _stairwall(m,xo,sg,11.65,20.,300.,rng,8.,.55,1.2,.4)
        for z in np.arange(36,300,24.): boxes(m,[(xm,(y0+y1)/2,z)],(2.8+.14,y1-y0+.14,.22),'tb_dark')
        # inner faces above the roof: recessed red slots between raised cladding panels
        xi=x0 if sg>0 else x1; S=np.linspace(-13.5,14.,8); 
        for ya,yb in zip(S[:-1],S[1:]): 
            c=(ya+yb)/2; h=hz(yb)-1.4
            if yb<s0-.1 or ya>s1+.1: boxes(m,[(xi-sg*.22,c,(Z1+h)/2)],(.44,yb-ya-.62,h-Z1),'tb_blade')
        for y in S[1:-1]:
            if abs(y-(s0+s1)/2)>2.: h=hz(y)-2.; boxes(m,[(xi-sg*.05,y,(Z1+2+h)/2)],(.08,.34,h-Z1-2),'tb_red')
        for y in(-9.,7.): boxes(m,[(xi-sg*1.4,y,Z1+1.9)],(.4,.8,.3),'tb_dark'); m.light((xi-sg*1.4,y,Z1+2.4),(1.,.03,.02),150,.3,(sg*.35,0,1),60,34.)
        boxes(m,[(xm,y0+1.,hz(y0)+.2),(xm,y1-1.,hz(y1)+.5)],(.3,.3,.4),'beacon_red')
    # roof between the blades
    fan(m,rect(W,D),Z1,'roof'); parapet(m,rect(W,D),Z1,1.1); C=rect(15,12); louvre(m,C,Z1+.4,Z1+6,'tb_steel','tb_dark',.45,.35,at=(0,1)); fan(m,C,Z1+6,'roof_light',at=(0,1)); plant(m,13,11,Z1+6,rng,(0,1),.95,True); plant(m,22,5,Z1,rng,(0,-9),.8); plant(m,22,4.5,Z1,rng,(0,10.5),.8)
    for y,z in ((-14.,322),(-1,320.),(12.,317.)): rods(m,[(-W/2,y,z)],[(W/2,y,z)],.30,'tb_steel',8); rods(m,[(-W/2,y,z-5),(W/2,y,z-5)],[(0,y,z),(0,y,z)],.10,'tb_steel',6)
    mast(m,3.,4.,Z1+6,331.,1.1,3)
    # ---- base
    lobby(m,rect(W-.2,D-2),12,rect(13,11),rng,wall='tb_granite',style=1,frame='tb_bronze',col=[(x,y) for x in(-9,-3,3,9) for y in(-11,11)],colr=.55,power=280); fan(m,rect(W,D),11.3,'tb_white',True); sweep(m,rect(W,D),[(0,11.3),(.4,11.3),(.4,12),(0,12)],'tb_alu'); canopy(m,-W/2,W/2,-22.,-12.6,6.2,'tb_steel',(4,5.)); boxes(m,[(x,-21.2,3.1) for x in(-12,-4,4,12)],(.32,.32,6.2),'tb_alu'); ringb(m,rect(37,38),0,.15,2.5,'paver_small',-6)
    for sg in(-1,1): boxes(m,[(sg*(W/2+1.4),-17.75,4.5)],(.9,.12,7.),'tb_red_dim')
    return m
# ================================================================ 7 CASCADE
MT.mat('tb_sign',type='sign',ecol=(1.1,.028,.38),emit=.80,p=(11.,1.),wet=False)
def cascade(seed=7):
    """205 m tower stepping down towards +x, a lit garden on every step, magenta sign band on the top step"""
    m=Mesh(); rng=np.random.default_rng(seed); D=27.; wd=(21,9,9,12,9,9,9); top=(188,172,144,124,96,68,44); x0=-39.; Z0=12; X=[]; x=x0
    for w in wd: X.append((x,x+w)); x+=w
    xe=x
    for i,((a,b),z1) in enumerate(zip(X,top)):
        lo=top[i+1] if i<6 else Z0; dd=D-(i%2)*0; y=dd/2
        # front/back walls of this step, side wall above the next step
        for f in(0,1): A,B=((a,-y),(b,-y)) if f==0 else ((b,y),(a,y)); u=a-x0 if f==0 else xe-b; m.quad((*A,Z0),(*B,Z0),(*B,z1),(*A,z1),'tb_casc',((u,Z0),(u+b-a,Z0),(u+b-a,z1),(u,z1)))
        m.quad((b,-y,lo),(b,y,lo),(b,y,z1),(b,-y,z1),'tb_casc',((0,lo),(D,lo),(D,z1),(0,z1))); bx(m,a,b,-y,y,z1-.6,z1,'tb_slab')
        zs=np.arange(Z0,z1+.1,4.); L=b-a; boxes(m,np.r_[np.c_[np.full(len(zs),(a+b)/2),np.full(len(zs),-y-.35),zs],np.c_[np.full(len(zs),(a+b)/2),np.full(len(zs),y+.35),zs]],(L,.75,.3),'tb_slab'); zq=np.arange(lo+4,z1+.1,4.); boxes(m,np.c_[np.full(len(zq),b+.35),np.zeros(len(zq)),zq],(.75,D+1.4,.3),'tb_slab')
        # vertical party fins between steps and slender fins
        for s in(-1,1): boxes(m,[(b,s*(y+.55),(z1+1.6)/2)],(.55,1.3,z1+1.6),'tb_fin'); xs=np.arange(a+3,b-.1,3.); boxes(m,np.c_[xs,np.full(len(xs),s*(y+.3)),np.full(len(xs),(Z0+z1)/2)],(.14,.6,z1-Z0),'tb_bronze')
        ys=np.arange(-y+3,y-.1,3.); boxes(m,np.c_[np.full(len(ys),b+.3),ys,np.full(len(ys),(lo+z1)/2+1.5)],(.6,.14,z1-lo-3),'tb_bronze')
        # warm cove line under each step edge
        boxes(m,[((a+b)/2,-y-.70,z1-.28)],(L-.4,.05,.10),'tb_line_warm')
        if i==0: continue
        # ---- garden on step i: between x=a..b, wall of the higher step at x=a
        z=z1; bx(m,a,b,-y,y,z,z+.12,'tb_deck'); q=np.array([(a,-y-.5),(b+.5,-y-.5),(b+.5,y+.5),(a,y+.5)]); rail(m,q[:4],z+.1,False,1.15); hedge(m,b-1.5,b-.2,-y+.4,-2.2,z+.1,rng,1.); hedge(m,b-1.5,b-.2,2.,y-.4,z+.1,rng,1.); hedge(m,a+2.5,b-2.2,-y+.3,-y+1.6,z+.1,rng,1.); hedge(m,a+2.5,b-2.2,y-1.6,y-.3,z+.1,rng,1.)
        for ty in np.linspace(-y+3.,y-3.,5): 
            if rng.random()<.92: tree(m,(rng.uniform(b-3.4,b-1.2),ty+rng.uniform(-1,1),z+.3),rng.uniform(4.6,7.4),rng,480)
        tree(m,(a+3.6,-y+1.,z+.5),rng.uniform(4,5.5),rng,380); tree(m,(a+3.6,y-1.,z+.5),rng.uniform(4,5.5),rng,380)
        py=np.arange(-6,6.1,1.1); boxes(m,np.c_[np.full(len(py),a+2.3),py,np.full(len(py),z+3.2)],(4.2,.10,.2),'tb_wood'); boxes(m,[(a+4.2,s*5.8,z+1.6) for s in(-1,1)],(.16,.16,3.2),'tb_wood'); boxes(m,[(a+4.2,0,z+3.06)],(.14,12.4,.2),'tb_wood'); boxes(m,[(a+.12,0,z+3.45)],(.10,24.,.10),'tb_line_warm'); boxes(m,[(a+2.3,-2.5,z+.5),(a+2.3,2.6,z+.5)],(1.1,2.2,.75),'tb_dark')
        by=np.arange(-y+2.4,y-1,3.2); boxes(m,np.c_[np.full(len(by),b-2.1),by,np.full(len(by),z+.45)],(.13,.13,.7),'tb_dark'); boxes(m,np.c_[np.full(len(by),b-2.1),by,np.full(len(by),z+.84)],(.16,.16,.09),'tb_path')
        for ly in(-7.,7.): boxes(m,[(a+2.4,ly*.86,z+3.02)],(.25,.25,.1),'tb_lamp'); m.light((a+2.8,ly,z+2.9),WARMW,60,.15,(.25,0,-1),None,15.)
    # left end wall
    m.quad((x0,D/2,Z0),(x0,-D/2,Z0),(x0,-D/2,top[0]),(x0,D/2,top[0]),'tb_casc',((0,Z0),(D,Z0),(D,top[0]),(0,top[0]))); zs=np.arange(Z0,top[0]+.1,4.); boxes(m,np.c_[np.full(len(zs),x0-.35),np.zeros(len(zs)),zs],(.75,D+1.4,.3),'tb_slab'); bx(m,x0-1.6,x0,-4.5,4.5,0,top[0]+4,'tb_blade'); _stairwall(m,x0-1.6,-1,-2.2,Z0+3,top[0],rng); _stairwall(m,x0-1.6,-1,1.9,Z0+5,top[0],rng,4.,.4,1.2,.35); boxes(m,[(x0-.2,s*(D/2+.4),(top[0]+1.6)/2) for s in(-1,1)],(.8,1.3,top[0]+1.6),'tb_fin')
    # belts
    for z,i1 in ((40,7),(92,5)):
        L=X[i1-1][1]-x0; zz=np.arange(z+.3,z+3.8,.42)
        for s in(-1,1): bx(m,x0,x0+L,min(s*D/2,s*(D/2+.1)),max(s*D/2,s*(D/2+.1)),z,z+4,'tb_dark'); boxes(m,np.c_[np.full(len(zz),x0+L/2),np.full(len(zz),s*(D/2+.35)),zz],(L,.45,.06),'tb_bronze')
    # ---- top step: magenta sign band, crown
    a,b=X[0]; z=float(top[0]); Q=np.array([(a,-D/2),(b,-D/2),(b,D/2),(a,D/2)]); sweep(m,Q,[(0,z),(0,z+8.2)],'tb_dark'); fan(m,Q,z+2,'roof'); zb,hb=z+1.6,5.2; G=offs(Q,.55); u=0.
    for e in range(4):
        p,q=G[e],G[(e+1)%4]; L=np.linalg.norm(q-p); n=round(L/hb); m.quad((*p,zb),(*q,zb),(*q,zb+hb),(*p,zb+hb),'tb_sign',((u,0),(u+n,0),(u+n,1),(u,1))); u+=n
    for zz,mt,o,h in ((zb-.5,'tb_steel',1.,.5),(zb+hb,'tb_steel',1.,.5),(zb-.62,'tb_magenta',.75,.12),(zb+hb+.5,'tb_magenta',.75,.12)): ringb(m,Q,zz,zz+h,o,mt)
    ringb(m,Q,z+8.0,z+8.4,.35,'tb_alu',-.6); sweep(m,offs(Q,-.6)[::-1],[(0,z+2),(0,z+8.4)],'tb_steel'); plant(m,17,22,z+2,rng,(a+10.5,0),.85,True); louvre(m,rect(9,12),z+2,z+7.5,at=(a+11,1)); fan(m,rect(9,12),z+7.5,'roof_light',at=(a+11,1)); mast(m,a+8,4,z+7.5,205.,1.0,2)
    # ---- base
    W=xe-x0; cx=(x0+xe)/2; lobby(m,rect(W-3,D-3),12,rect(44,10),rng,wall='tb_travert',frame='tb_bronze',at=(cx,0),power=280,nl=6,style=0,col=[(x,y) for x in np.arange(-W/2+1,W/2,9.4) for y in(-12.8,12.8)],colr=.5,colmat='tb_lime_pl'); fan(m,rect(W,D),11.3,'tb_white',True,at=(cx,0)); sweep(m,rect(W,D),[(0,11.3),(.7,11.3),(.7,12.1),(0,12.1)],'tb_bronze',at=(cx,0)); canopy(m,cx-16,cx+10,-21,-12.4,5.2,'tb_bronze',(6,5.)); ringb(m,rect(W,D),0,.15,5.,'paver_small',-3,at=(cx,0))
    for x in np.arange(cx+15,xe-1,6.5): hedge(m,x,x+4.6,-18,-16,.15,rng,.9); tree(m,(x+2.3,-17,.6),rng.uniform(6.,8.),rng,900)
    return m
def all7(): return [lantern(),drum(),screenhouse(cid=5),comb(),ledge(),twinfin(),cascade()]
