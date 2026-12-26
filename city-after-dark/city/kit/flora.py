"""Trees and planting. Skeletons: hand-guided trunk and scaffold limbs + space colonisation for the fine branching + leafy shoots with single folded leaves."""
from mesh import *; import mats as MT
from scipy.spatial import cKDTree
# ---- materials ---------------------------------------------------------------
for _n,_c in dict(deep=(.035,.075,.020),mid=(.048,.092,.022),dark=(.022,.050,.017),olive=(.070,.080,.020),fresh=(.075,.125,.025),autumn=(.28,.13,.02),yellow=(.33,.215,.03),brown=(.13,.058,.02),russet=(.20,.065,.018),silver=(.105,.125,.075),needle=(.020,.043,.021),needle2=(.032,.058,.024),grass=(.045,.080,.018),grass2=(.075,.095,.026),dry=(.23,.165,.075),plum=(.060,.018,.022),flower=(.55,.50,.42),flower2=(.42,.05,.14)).items(): MT.mat('flora_leaf_'+_n,type='leaf',col=_c)
MT.mat('flora_bark',type='stone',col=(.085,.068,.052),rough=.88,p=(0,0)); MT.mat('flora_bark_dark',type='stone',col=(.036,.029,.023),rough=.93,p=(0,0)); MT.mat('flora_bark_pale',type='stone',col=(.138,.121,.090),rough=.80,p=(0,0)); MT.mat('flora_bark_olive',type='stone',col=(.098,.088,.060),rough=.86,p=(0,0)); MT.mat('flora_bark_mid',type='stone',col=(.112,.094,.068),rough=.86,p=(0,0)); MT.mat('flora_bark_hero',type='stone',col=(.092,.071,.053),rough=.88,p=(0,0)); MT.mat('flora_bark_ridge',type='stone',col=(.112,.088,.067),rough=.86,p=(0,0))
MT.mat('flora_twig',col=(.060,.045,.033),rough=.85,vary=.4); MT.mat('flora_twig_red',col=(.095,.045,.030),rough=.8,vary=.4); MT.mat('flora_cane',col=(.13,.15,.05),rough=.5,vary=.4); MT.mat('flora_core',col=(.012,.014,.008),rough=1.)
MT.mat('flora_corten',col=(.20,.085,.040),rough=.8,vary=.7); MT.mat('flora_terracotta',col=(.34,.145,.080),rough=.85,vary=.4); MT.mat('flora_pot_dark',col=(.045,.046,.050),rough=.55,vary=.3); MT.mat('flora_pot_pale',col=(.42,.40,.37),rough=.7,vary=.35); MT.mat('flora_glaze',col=(.030,.085,.095),rough=.18,vary=.4); MT.mat('flora_mulch',col=(.050,.033,.021),rough=.95,vary=.7)
MT.mat('flora_fairy',type='emit',ecol=(1,.50,.17),emit=34.,nee=True,wet=False); MT.mat('flora_wire',col=(.012,.016,.012),rough=.5)
L_='flora_leaf_'; UP=np.array([0,0,1.])
def nrm(a): a=np.asarray(a,float); return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
_TAB=np.random.default_rng(77).random((32,32,32)).astype(np.float32)
def vn(p,o=0):
    """value noise 0..1, unit lattice"""
    p=np.asarray(p,float)+o*7.31; i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); i&=31; j=(i+1)&31; x,y,z=i.T; X,Y,Z=j.T; a,b,c=f.T
    return ((_TAB[x,y,z]*(1-a)+_TAB[X,y,z]*a)*(1-b)+(_TAB[x,Y,z]*(1-a)+_TAB[X,Y,z]*a)*b)*(1-c)+((_TAB[x,y,Z]*(1-a)+_TAB[X,y,Z]*a)*(1-b)+(_TAB[x,Y,Z]*(1-a)+_TAB[X,Y,Z]*a)*b)*c
def fbm(p,o=0,n=3): p=np.asarray(p,float); return sum(vn(p*2.03**k,o+k*3)*.5**k for k in range(n))/sum(.5**k for k in range(n))
def rdir(rng,n): return nrm(rng.normal(size=(n,3)))
def perp(d,rng):
    r=rdir(rng,len(d)); return nrm(r-d*(r*d).sum(1,keepdims=True))
# ---- skeleton ----------------------------------------------------------------
class Skel:
    def __init__(s): s.P=np.zeros((0,3)); s.par=np.zeros(0,int); s.act=np.zeros(0,bool); s.rmin=np.zeros(0)
    def path(s,parent,pts,act=True,rmin=0.):
        pts=np.atleast_2d(pts); n=len(pts); a=len(s.P); s.P=np.r_[s.P,pts]; s.par=np.r_[s.par,np.r_[parent,np.arange(a,a+n-1)]].astype(int); s.act=np.r_[s.act,np.broadcast_to(act,(n,))]; s.rmin=np.r_[s.rmin,np.broadcast_to(rmin,(n,))]; return np.arange(a,a+n)
    def colonize(s,A,rng,di=1.7,dk=.34,D=.2,inertia=.55,trop=(0,0,.12),noise=.18,maxit=160,maxch=3,far=0.):
        """space colonisation: attractors A pull the nearest active node; trop = constant bias; far = extra gravity that grows with distance along the new branch"""
        P=[s.P]; pos=s.P.copy(); par=list(s.par); n0=len(pos); pd=np.zeros_like(pos); ok=s.par>=0; pd[ok]=nrm(pos[ok]-pos[s.par[ok]]); pd[~ok]=UP; nch=np.bincount(s.par[ok],minlength=n0); ld=np.zeros_like(pos); age=np.zeros(n0)
        ia=np.where(s.act)[0]; d,i=cKDTree(pos[ia]).query(A); near=ia[i]; al=d>dk; A,near,d=A[al],near[al],d[al]
        for _ in range(maxit):
            w=d<di
            if not w.any(): break
            u,iv=np.unique(near[w],return_inverse=True); S=np.zeros((len(u),3)); np.add.at(S,iv,(A[w]-pos[near[w]])/d[w][:,None]); S=nrm(nrm(S)+inertia*pd[u]+np.asarray(trop)-UP*(far*age[u])[:,None]+rng.normal(size=(len(u),3))*noise)
            bad=(nch[u]>=maxch)|((S*ld[u]).sum(1)>.90);
            if bad.any():
                dead=np.isin(near,u[bad]); keep=~dead; u,S=u[~bad],S[~bad]; A,near,d=A[keep],near[keep],d[keep]
                if len(u)==0: continue
            q=pos[u]+S*D; b=len(pos); nch[u]+=1; ld[u]=S; pos=np.r_[pos,q]; par+=list(u); pd=np.r_[pd,S]; nch=np.r_[nch,np.zeros(len(u),int)]; ld=np.r_[ld,np.zeros_like(q)]; age=np.r_[age,age[u]+D]
            if len(A)==0: break
            e,i=cKDTree(q).query(A); better=e<d; near=np.where(better,i+b,near); d=np.where(better,e,d); al=d>dk; A,near,d=A[al],near[al],d[al]
            if len(A)==0: break
        k=len(pos)-n0; s.P=pos; s.par=np.array(par,int); s.act=np.r_[s.act,np.ones(k,bool)]; s.rmin=np.r_[s.rmin,np.zeros(k)]; return s
    def finish(s,R0,tip=.003,smooth=3,lock=0,taper=.0):
        """pipe-model radii, main children, chains"""
        N=len(s.P); par=s.par; ch=np.bincount(par[par>=0],minlength=N); s.tip=ch==0; nt=np.zeros(N); nt[s.tip]=1
        for i in range(N-1,0,-1):
            if par[i]>=0: nt[par[i]]+=nt[i]
        e=np.log(max(nt[0],3))/np.log(R0/tip); r=tip*nt**(1/e); r=np.maximum(r,s.rmin); s.nt=nt
        mc=np.full(N,-1); best=np.zeros(N)
        for i in range(1,N):
            p=par[i]
            if p>=0 and nt[i]>best[p]: best[p]=nt[i]; mc[p]=i
        s.main=mc; q=s.P.copy(); mv=np.arange(N)>=lock; mv&=(par>=0)&(mc>=0); I=np.where(mv)[0]
        for _ in range(smooth): q[I]=q[I]*.5+.25*q[par[I]]+.25*q[mc[I]]
        s.P=q; I=np.where((par>=0)&(mc>=0))[0]
        for _ in range(3): r[I]=r[I]*.5+.25*np.minimum(r[par[I]],r[I]*1.8)+.25*r[mc[I]]
        s.r=r; T=np.zeros((N,3)); a=np.where(par>=0,par,np.arange(N)); b=np.where(mc>=0,mc,np.arange(N)); s.T=nrm(q[b]-q[a]); s.dist=np.zeros(N)
        for i in range(1,N): s.dist[i]=s.dist[par[i]]+np.linalg.norm(q[i]-q[par[i]])
        ism=np.zeros(N,bool); ism[mc[mc>=0]]=True; s.chains=[]
        for i in range(N):
            if ism[i]: continue
            c=[i]; j=mc[i]
            while j>=0: c.append(j); j=mc[j]
            s.chains.append((par[i],np.array(c)))
        return s
def stem(rng,p,d,L,step=.15,wander=.12,trop=(0,0,0),bend=None):
    """random walk with inertia; trop vector per metre, bend(t) optional extra vector per metre"""
    n=max(2,int(round(L/step))); st=L/n; p=np.array(p,float); d=nrm(np.array(d,float)); w=np.zeros(3); out=[]
    for i in range(n):
        w=w*.75+rng.normal(size=3)*wander*.5; g=np.asarray(trop,float)+(0 if bend is None else np.asarray(bend((i+.5)/n),float)); d=nrm(d+w*st*3+g*st); p=p+d*st; out.append(p)
    return np.array(out)
# ---- wood --------------------------------------------------------------------
def tubes(m,sk,mat,thin='flora_twig',kmap=((.0055,3),(.014,4),(.03,6),(.06,9),(9,14)),skip=(),decim=.0055,rough=.10,thin_r=.012):
    """all chains as tapered smooth tubes, vectorised per side count"""
    G={}
    for ci,(p,c) in enumerate(sk.chains):
        if ci in skip: continue
        P=sk.P[c]; r=sk.r[c].copy()
        if p>=0: P=np.r_[sk.P[p][None],P]; r=np.r_[min(r[0]*1.45,sk.r[p]*.92),r]
        if len(P)<2: continue
        r[-1]*=.55; rm=r[min(1,len(r)-1)]
        if p>=0 and rm>.016: sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; r=np.minimum(r*(1+.6*np.exp(-np.maximum(sl-sk.r[p],0)/(2.2*rm))),sk.r[p]*.95)
        if rm<decim and len(P)>4: k=np.r_[np.arange(0,len(P)-1,2),len(P)-1]; P,r=P[k],r[k]
        k=next(k for t,k in kmap if rm<=t); G.setdefault((k,rm<thin_r),[]).append((P,r))
    for (k,th),L in G.items():
        n=np.array([len(P) for P,_ in L]); P=np.concatenate([P for P,_ in L]); r=np.concatenate([r for _,r in L]); cid=np.repeat(np.arange(len(L)),n); s0=np.r_[0,np.cumsum(n)[:-1]]; first=np.zeros(len(P),bool); first[s0]=True; last=np.zeros(len(P),bool); last[s0+n-1]=True; I=np.arange(len(P))
        T=nrm(P[np.where(last,I,I+1-last)]-P[np.where(first,I,I-1)]); D=nrm(P[s0+n-1]-P[s0]); ref=np.where(np.abs(D[:,2:])<.6,[[0,0,1.]],[[1.,0,0]])[cid]; X=nrm(ref-T*(ref*T).sum(1,keepdims=True)); Y=np.cross(T,X); a=np.arange(k)/k*2*np.pi
        N=np.cos(a)[None,:,None]*X[:,None]+np.sin(a)[None,:,None]*Y[:,None]; rr=np.repeat(r[:,None],k,1);
        if k>=6: q=(P[:,None]+N*rr[...,None]).reshape(-1,3); rr=rr*(1+rough*2*(fbm(q*9,3,2).reshape(-1,k)-.5))
        V=P[:,None]+N*rr[...,None]; l=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1)]; l=np.cumsum(l); uv=np.stack([np.broadcast_to(a[None]*r[:,None],(len(P),k)),np.broadcast_to(l[:,None],(len(P),k))],-1)
        i=I[~last]; j=np.arange(k); jn=(j+1)%k; A=(i[:,None]*k+j).ravel(); B=(i[:,None]*k+jn).ravel(); m.add(V.reshape(-1,3),np.r_[np.c_[A,B,B+k],np.c_[A,B+k,A+k]],thin if th else mat,uv.reshape(-1,2),N.reshape(-1,3))
    return m
def resample(P,r,ds):
    """ds scalar or explicit positions along the path"""
    from scipy.interpolate import CubicSpline
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.minimum(np.arange(0,s[-1]+ds*.5,ds),s[-1]) if np.isscalar(ds) else np.clip(ds,0,s[-1]); return CubicSpline(s,P)(t),np.interp(t,s,r),t
def bark(m,P,r,k,ds,mats,rng,style='plane',flare=0.,relief=1.,cell=None,s1=None,ds1=None,tone=1.):
    """one thick limb with real bark relief. style plane: flaking plates in several tones; furrow: deep vertical plates. Grid vertices are snapped to the plate borders, so plates have clean organic outlines.
    s1/ds1: ring spacing grows from ds to ds1 above path length s1. mats = plate materials"""
    P=np.asarray(P,float); r=np.asarray(r,float); Lp=np.linalg.norm(np.diff(P,axis=0),axis=1).sum()
    if s1 is not None and s1<Lp: q=[0.]; 
    if s1 is not None and s1<Lp:
        while q[-1]<Lp: q.append(q[-1]+ds+(ds1-ds)*np.clip((q[-1]-s1)/1.2,0,1))
        ds_=np.array(q)
    else: ds_=ds
    P,r,s=resample(P,r,ds_); n=len(P); T=nrm(np.gradient(P,axis=0)); ref=np.array([1.,0,0]) if abs(T[0,0])<.7 else np.array([0,1.,0]); X=np.zeros_like(P); x=ref
    for i in range(n): x=nrm(x-T[i]*(x@T[i])); X[i]=x
    Y=np.cross(T,X); th=np.arange(k)/k*2*np.pi; TH=np.repeat(th[None],n,0)+(np.arange(n)%2)[:,None]*np.pi/k; SS=np.repeat(s[:,None],k,1); st=np.gradient(s)[:,None]; rb=np.maximum(r,.02)[:,None]; arc=2*np.pi*rb/k; o1=rng.uniform(0,20,3)
    if style=='plane': cw=cell or .11; sc=np.array([1,1,.60]); wa=np.array([.10,.10,.10])
    else: cw=cell or .055; sc=np.array([1,1,.17]); wa=np.array([.045,.045,.20])
    def coord(TH,SS): C=np.stack([np.cos(TH)*rb,np.sin(TH)*rb,SS],-1).reshape(-1,3); q=C*7+o1; wp=np.stack([fbm(q,1,2),fbm(q,5,2),fbm(q,9,2)],-1)-.5; return C,(C+wp*wa)/cw*sc
    C,Q=coord(TH,SS); lo,hi=Q.min(0)-1,Q.max(0)+1; ns=int(min(np.prod(hi-lo),600000)); sd=rng.uniform(lo,hi,(ns,3)); near=np.linalg.norm(sd[:,:2],axis=1)<(r.max()+.08)/cw+1; sd=sd[near]; ns=len(sd); lv=rng.random(ns); KD=cKDTree(sd)
    def border(Q): d,i=KD.query(Q,k=2); a,b=sd[i[:,0]],sd[i[:,1]]; w=np.linalg.norm(b-a,axis=1)+1e-9; return i[:,0],((Q-b)**2-(Q-a)**2).sum(1)/(2*w),(b-a)/w[:,None]
    for _ in range(2):
        _i,e,nq=border(Q); t3=np.c_[-np.sin(TH).ravel(),np.cos(TH).ravel(),np.zeros(n*k)]; a1=(nq*t3*sc/cw).sum(1); a2=nq[:,2]*sc[2]/cw; q=np.maximum(a1*a1+a2*a2,1e-9); da=(e*a1/q).reshape(n,k); dz=(e*a2/q).reshape(n,k); ok=(np.abs(da)<.52*arc)&(np.abs(dz)<.50*st); ok[[0,-1]]=False; TH=TH+np.where(ok,da/rb,0); SS=SS+np.where(ok,dz,0); C,Q=coord(TH,SS)
    ci,e,_n=border(Q); ez=e*cw; fine=fbm(C*[70,70,26]+o1,2,2)
    if style=='plane': H=(lv[ci]*.0055+.0012*fine+.0012*np.clip(ez/.02,0,1))*relief
    else: H=(.016*np.clip(ez/.010,0,1)**.8*(.65+.6*lv[ci])+.0045*fine+.004*np.clip(ez/.022,0,1))*relief
    H=(H-H.mean()).reshape(n,k); lob=sum(np.cos(TH*q+rng.uniform(0,6.3))*w for q,w in ((3,.35),(4,.3),(5,.35),(7,.25))); R=np.repeat(r[:,None],k,1); h=SS; sw=rng.uniform(-3,3,3)
    if flare>0: R=R*(1+flare*np.exp(-h/.16)*(1+.75*lob)+flare*.45*np.exp(-h/.55)*(1+.5*lob))
    R=R*(1+.035*np.sin(TH*2+SS*1.3+sw[0])+.03*np.sin(TH*3-SS*.9+sw[1])+.10*(fbm(C*[3.2,3.2,2.2]+o1,4,2).reshape(n,k)-.5))+H; N=np.cos(TH)[...,None]*X[:,None]+np.sin(TH)[...,None]*Y[:,None]; V=P[:,None]+T[:,None]*(SS-s[:,None])[...,None]+N*R[...,None]
    i=np.arange(n*k).reshape(n,k); j=np.roll(i,-1,1); od=(np.arange(n-1)%2==1)[:,None]*np.ones(k,bool)[None]; A,B,D_,C_=[q.ravel() for q in (i[:-1],j[:-1],i[1:],j[1:])]; od=od.ravel(); t=np.r_[np.where(od[:,None],np.c_[A,B,C_],np.c_[A,B,D_]),np.where(od[:,None],np.c_[A,C_,D_],np.c_[B,C_,D_])]
    v=V.reshape(-1,3); nn=vnormals(v,t); cen=Q[t]; cc=border(cen.mean(1))[0]; q=lv[cc]*997%1.; uv=np.c_[(TH*rb).ravel(),SS.ravel()]
    w=dict(plane=[.40,.25,.19,.16],furrow=[.62,.38])[style] if tone else [1.]; sel=np.searchsorted(np.cumsum(w),q*.9999); 
    for a in range(len(w)):
        if (sel==a).any(): m.add(v,t[sel==a],mats[a],uv,nn)
    return m
# ---- leaves ------------------------------------------------------------------
def leaves(m,B,A,N,L,W,names,rng,tri=3,fold=.35,curl=.12):
    """single leaves. B base, A long axis, N facing normal (made perpendicular), L length, W half width, names = material per leaf (array of str). tri 1..4"""
    n=len(B); A=nrm(A); N=nrm(N-A*(N*A).sum(1,keepdims=True)); S=np.cross(A,N); L=np.broadcast_to(L,(n,))[:,None]; W=np.broadcast_to(W,(n,))[:,None]; f=(fold*(.5+rng.random((n,1))))*W; c=(curl*(rng.random((n,1))*1.6-.3))*L
    tipP=B+A*L-N*c; k=rng.uniform(.36,.48,(n,1)); g=np.where(rng.random((n,1))<.5,1.,-1.)
    if tri==1: V=np.stack([B-S*W*.8,B+S*W*.8,tipP],1); T=np.array([[0,1,2]])
    elif tri==2: V=np.stack([B,B+A*L*k+S*W+N*f,tipP,B+A*L*k*1.05-S*W+N*f],1); T=np.array([[0,1,2],[0,2,3]])
    elif tri==3: V=np.stack([B,B+A*L*.30+S*W*.92*g+N*f*.9,B+A*L*.63+S*W*.70*g+N*(f*.8-c*.45),tipP,B+A*L*k-S*W*g+N*f],1); T=np.array([[0,1,2],[0,2,3],[0,3,4]])
    else: V=np.stack([B,B+A*L*.28+S*W*.95+N*f*.9,B+A*L*.61+S*W*.70+N*(f*.75-c*.4),tipP,B+A*L*.65-S*W*.62+N*(f*.75-c*.45),B+A*L*.33-S*W*.97+N*f],1); T=np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]])
    K=V.shape[1]; uv=np.repeat(rng.random((n,1,2)),K,1)*.999; names=np.asarray(names)
    for nm in np.unique(names):
        q=np.where(names==nm)[0]; t=(np.arange(len(q))[:,None,None]*K+T[None]).reshape(-1,3); m.add(V[q].reshape(-1,3),t,str(nm),uv[q].reshape(-1,2))
    return m
def pick(rng,n,pal,bias=None):
    """palette = [(name,weight)]. bias (n,) 0..1 shifts the draw: low = first entries, high = last entries (coherent colour patches)"""
    w=np.array([p[1] for p in pal],float); w=np.cumsum(w/w.sum()); u=rng.random(n)
    if bias is not None: u=np.clip(u*.55+bias*.45,0,.9999)
    return np.array([L_+p[0] for p in pal])[np.searchsorted(w,u)]
def shoots(m,B,D,L,rng,pal,nl=9,leaf=.09,wid=.32,droop=.35,hang=.45,tri=3,tw='flora_twig',tr=.0024,bias=None,flat=.7,cup=0.,keep=1.,two=False,t0=.12,twig=True,seg=2,rnd=.5):
    """leafy shoots: curved thin twig + alternate leaves. droop: sag of the twig, hang: how much the leaves point down, flat: how much blades face the sky"""
    n=len(B); D=nrm(D); L=np.broadcast_to(L,(n,)).astype(float); s1=perp(D,rng); s2=np.cross(D,s1); g=droop*(.5+rng.random(n)); f=lambda i,t:B[i]+D[i]*(L[i]*t)[:,None]-UP*(g[i]*L[i]*t*t)[:,None]+s1[i]*((.18*np.sin(t*3.+i%7))*L[i]*.35)[:,None]
    if twig:
        ts=np.linspace(0,1,seg+1); I=np.repeat(np.arange(n),seg+1); t=np.tile(ts,n); P=f(I,t); k=3; a=np.arange(k)/k*2*np.pi; T=D[I]; X=s1[I]; Y=s2[I]; r=tr*(1.15-.85*t); NN=np.cos(a)[None,:,None]*X[:,None]+np.sin(a)[None,:,None]*Y[:,None]; V=(P[:,None]+NN*r[:,None,None]).reshape(-1,3); i=(np.arange(n)[:,None]*(seg+1)+np.arange(seg)).ravel(); j=np.arange(k); A=(i[:,None]*k+j).ravel(); Bb=(i[:,None]*k+(j+1)%k).ravel(); lastseg=np.repeat(i%(seg+1)==seg-1,k); m.add(V,np.r_[np.c_[A,Bb,Bb+k],np.c_[A,Bb+k,A+k][~lastseg]],tw,None,NN.reshape(-1,3))
    cnt=np.maximum(2,np.round(nl*(.65+.7*rng.random(n))).astype(int)); I=np.repeat(np.arange(n),cnt); o=np.concatenate([np.arange(c) for c in cnt]); t=t0+(1-t0)*(o+.6*rng.random(len(o)))/np.maximum(cnt[I]-.4,1); t=np.minimum(t,1.); ph=(o*(np.pi if two else 2.39996))+rng.normal(size=len(o))*.35+(rng.random(n)*6.28)[I]
    if keep<1: q=rng.random(len(I))<keep; I,o,t,ph=I[q],o[q],t[q],ph[q]
    side=np.cos(ph)[:,None]*s1[I]+np.sin(ph)[:,None]*s2[I]; end=(t>.93)[:,None]; tang=nrm(D[I]-UP*(2*g[I]*t)[:,None]); ax=nrm(np.where(end,tang,side*1.+tang*.55)-UP*(hang*(.5+rng.random(len(I))))[:,None]+rng.normal(size=(len(I),3))*.18); Nn=nrm(UP*flat+side*cup+rdir(rng,len(I))*rnd); sz=leaf*(.72+.5*rng.random(len(I)))*(1.05-.35*np.abs(t-.45)*1.2)
    leaves(m,f(I,t),ax,Nn,sz,sz*wid,pick(rng,len(I),pal,None if bias is None else np.asarray(bias)[I]),rng,tri); return len(I)
# ---- crown helpers -------------------------------------------------------------
def crown_points(rng,n,axis,prof,z0,z1,R,seed,lobes=.28,inner=.30,clump=.42,cs=.85,outb=.42):
    """attractors in an irregular envelope round axis(z). prof(u) 0..1 radius profile; clump = share removed by a 3-D noise (gaps in the crown)"""
    out=[]; got=0
    while got<n:
        k=n*3; z=rng.uniform(z0,z1,k); u=(z-z0)/(z1-z0); a=rng.uniform(0,2*np.pi,k); lb=1+lobes*2*(fbm(np.c_[np.cos(a)*1.5,np.sin(a)*1.5,z*.45],seed,2)-.5)*1.7; Rm=R*prof(u)*lb; q=rng.random(k)**outb; r=Rm*q; ac=rng.random(k)<(Rm/(R*1.3))**1.6; p=axis(z)+np.c_[r*np.cos(a),r*np.sin(a),z*0]; keep=ac&(q>inner)&(fbm(p*cs,seed+11,2)>.5-(.5-clump)*.55+.0)
        p=p[keep]; out.append(p); got+=len(p)
    return np.concatenate(out)[:n]
SKEL={}
def _sample_leaf_nodes(sk,rng,rmax,p_in,p_tip=1.,rep=1):
    c=(sk.r<rmax)&sk.act; q=np.where(c&(sk.tip|(rng.random(len(sk.P))<p_in)))[0]; t=np.where(sk.tip&sk.act)[0]; return np.r_[q,np.repeat(t,rep-1)] if rep>1 else q
def _shoot_dirs(sk,I,rng,spread=.9,up=.15,out=.25,c=(0,0)):
    T=sk.T[I]; o=sk.P[I]-np.array([c[0],c[1],0]); o[:,2]=0; tip=sk.tip[I][:,None]; return nrm(T*np.where(tip,1.2,.5)+perp(T,rng)*np.where(tip,.45,1.)*spread+nrm(o)*out+UP*up)
# ---- street trees ----------------------------------------------------------------
def trunk_path(rng,H,clear,az,zs,lean=.02,sway=.9,step=.15,kick=.12):
    """leader that is pushed aside at every limb and keeps coming back to vertical"""
    p=np.array([0,0,-.12]); a=rng.uniform(0,6.28); d=nrm(np.array([np.cos(a)*lean,np.sin(a)*lean,1.])); out=[p]; w=np.zeros(3); k=0; o=np.argsort(zs); zs=np.asarray(zs)[o]; az=np.asarray(az)[o]
    while p[2]<H:
        while k<len(zs) and p[2]>=zs[k]: d=nrm(d-kick*np.array([np.cos(az[k]),np.sin(az[k]),0])); k+=1
        w=w*.8+rng.normal(size=3)*[1,1,0]*.10*sway; d=nrm(d+step*(w+UP*.85-p*[.16,.16,0])); p=p+d*step; out.append(p)
    return np.array(out)
def _street(seed,key,H,clear,R,R0,pal,nshoot,nl,leaf,natt=5200,keep=1.,hang=.55,droop=.35,leader=.80,nsc=9,prof=None,clump=.42,tri=3,dk=.33,D=.19,di=1.7,tr=.0024,sparse=None,flat=.7,wid=.33,L=(.22,.42),bk=(36,.042),cs=.62,rleaf=.0085,p_in=.55,twig=True,trop=.06,far=.05,sway=.6,twseg=2,kmap=None,decim=.0075,rise=(.10,.22),tip=.0027,outb=.42,inner=.3,rough=.1,two=False,inc0=(38,54),near=False):
    rng=np.random.default_rng(seed*7919+101); sk=Skel(); az=[rng.uniform(0,6.28)]
    for i in range(nsc-1): az.append(az[-1]+2.4+rng.normal()*.35)
    us=np.linspace(0,1,nsc)**1.15*.80; zs=clear+.05+us*(H*leader-clear); tp=trunk_path(rng,H*leader,clear,az,zs,sway=sway); ids=sk.path(-1,tp,act=tp[:,2]>clear+.5); axis=lambda z:np.c_[np.interp(z,tp[:,2],tp[:,0]),np.interp(z,tp[:,2],tp[:,1]),z]
    zc=clear-.25; lift=lambda q:np.c_[q[:,:2],np.where(q[:,2]<zc,zc+(q[:,2]-zc)*.12,q[:,2])]
    prof=prof or (lambda u:np.clip(np.sin(np.pi*np.clip(u*.86+.12,0,1))**.62,0.05,1))
    for i in range(nsc):                                    # scaffold limbs: leave at 45-60 deg, bend up to the light, long low ones, short high ones
        u=us[i]; j=ids[np.argmin(np.abs(tp[:,2]-zs[i]))]; inc=np.radians(rng.uniform(*inc0)+u*14); d=np.array([np.cos(az[i])*np.cos(inc),np.sin(az[i])*np.cos(inc),np.sin(inc)]); Lm=R*(.98-.50*u)*rng.uniform(.80,1.18)
        pt=lift(stem(rng,sk.P[j],d,Lm,.17,.30,(0,0,rng.uniform(*rise)))); k=sk.path(j,pt,act=np.arange(len(pt))>2)
        if Lm>1.6:                                          # one or two strong forks per limb
            for f in rng.choice(np.arange(int(len(k)*.3),max(int(len(k)*.75),int(len(k)*.3)+2)),2 if u<.4 else 1,replace=False):
                t=nrm(sk.P[k[f]]-sk.P[k[f]-1]); s=nrm(np.cross(t,UP))*rng.choice([-1,1]); sk.path(k[f],lift(stem(rng,sk.P[k[f]],t*.8+s*.62+UP*rng.uniform(-.1,.35),Lm*rng.uniform(.4,.62),.17,.32,(0,0,.12))))
    A=crown_points(rng,natt,axis,prof,clear-.35,H,R,seed*5+3,clump=clump,cs=cs,outb=outb,inner=inner); sk.colonize(A,rng,di=di,dk=dk,D=D,inertia=.6,trop=(0,0,trop),far=far,noise=.22); sk.finish(R0,tip,smooth=3); SKEL[key]=sk
    m=Mesh(); c0=sk.chains[0][1]; P,r=sk.P[c0],sk.r[c0]; nb=max(int(np.searchsorted(-r,-R0*.32)),12); nb=min(nb,len(P)-3); rr=r*np.interp(P[:,2],[0,clear],[1.10,.97]); BK=('flora_bark','flora_bark_olive','flora_bark_mid','flora_bark_pale')
    if near: bark(m,P[:nb+1],rr[:nb+1],118,.0145,('flora_bark_hero','flora_bark_ridge'),np.random.default_rng(seed+977),'furrow',relief=.62,cell=.044,flare=.42,s1=clear+.2,ds1=.075)   # close to the lens: real furrows, one calm tone
    else: bark(m,P[:nb+1],rr[:nb+1],*bk,BK,rng,'plane',relief=1.7,cell=.062,flare=.42,s1=clear+.5,ds1=bk[1]*2.4)
    s2=Skel(); s2.__dict__.update(sk.__dict__); s2.chains=[(-1,c0[nb:])]+list(sk.chains[1:]); tubes(m,s2,'flora_bark',decim=decim,rough=rough,**({} if kmap is None else dict(kmap=kmap)))
    I=_sample_leaf_nodes(sk,rng,rleaf,p_in); I=rng.permutation(I)[:nshoot] if len(I)>nshoot else np.r_[I,rng.choice(I,nshoot-len(I))]
    fld=fbm(sk.P[I]*.75,seed+29,2)
    if sparse is not None: q=rng.random(len(I))<np.clip((fld-.5)*sparse[1]+sparse[0],.03,1); I,fld=I[q],fld[q]
    shoots(m,sk.P[I],_shoot_dirs(sk,I,rng,up=.12),rng.uniform(*L,len(I)),rng,pal,nl,leaf,wid,droop,hang,tri,tr=tr,bias=np.clip((fld-.5)*2.4+.5,0,1),keep=keep,flat=flat,twig=twig,seg=twseg,two=two); return m
GREEN=[('dark',2),('deep',5),('mid',4),('olive',2.2),('fresh',.5)]; LATE=[('deep',3),('olive',5),('mid',2),('yellow',.8),('autumn',.5)]; AUT=[('brown',2.2),('autumn',4),('olive',1.6),('yellow',3),('russet',1)]
def _pr(a,b,c): return lambda u:np.clip(np.sin(np.pi*np.clip(u*a+b,0,1))**c,.05,1)
def plane_tree(seed=0,near=False):
    """11 to 15 m boulevard tree, clear stem, airy crown. seeds 0..2 are three different characters"""
    k=seed%3; H,cl,R,R0=((13.2,3.6,4.2,.180),(11.4,3.2,3.7,.150),(14.8,3.9,4.6,.200))[k]
    return _street(seed+1,('plane',seed),H,cl,R,R0,(GREEN,LATE,GREEN)[k],(2750,2350,2560)[k],13.5,(.100,.098,.106)[k],(4300,3500,4300)[k],nsc=(9,8,10)[k],L=(.26,.50),prof=(_pr(.86,.12,.62),_pr(.80,.20,.7),_pr(.92,.05,.55))[k],clump=(.34,.40,.30)[k],tri=2+(k==1),near=near)
def autumn_tree(seed=0,near=False):
    """late autumn: thin yellow-brown foliage, the whole branch structure shows"""
    k=seed%3; H,cl,R,R0=((12.2,3.3,4.3,.175),(13.6,3.7,4.4,.185),(10.8,3.0,3.8,.15))[k]
    return _street(seed+41,('autumn',seed),H,cl,R,R0,AUT,2500,7.5,.092,4200,nsc=9,clump=.36,hang=1.1,droop=.45,sparse=(.42,3.2),keep=.8,tri=3,flat=.35,wid=.36,cs=.55,p_in=.4,near=near)
def young_tree(seed=0,stakes=True):
    m=_street(seed+71,('young',seed),6.1+.3*(seed%3),1.95,1.25,.046,(GREEN,LATE,AUT)[seed%3],1300,9,.082,1500,nsc=9,clump=.40,dk=.20,D=.12,di=1.2,L=(.16,.32),bk=(16,.05),cs=1.1,leader=.86,inc0=(48,62),sway=.6,tri=3,tip=.0022,trop=.14)
    if stakes:
        for sx in (-1,1): m.lathe([(.034,-.05),(.034,1.72),(.030,1.76),(.004,1.78)],'flora_twig',10,(sx*.34,0,0)); m.box((sx*.17,.0,1.52),(.34,.012,.05),'black',bottom=True)
        m.lathe([(.062,1.485),(.066,1.49),(.066,1.55),(.062,1.555)],'black',14)
    return m
def park_tree(seed=0):
    """14 to 18 m full crown for the promenade, light geometry (leaf sprays of 17 to 24 cm)"""
    k=seed%3; H=(15.5,17.6,14.2)[k]; R=(5.4,5.9,5.0)[k]
    return _street(seed+17,('park',seed),H,2.7,R,.26,(GREEN,GREEN,LATE)[k],1420,8,.215,1250,nsc=9,clump=.36,dk=.62,D=.36,di=2.6,L=(.40,.78),bk=(14,.16),cs=.45,tri=2,tip=.008,rleaf=.028,decim=.02,kmap=((.03,3),(.07,4),(.12,6),(9,9)),twig=False,p_in=.8,wid=.36,prof=(_pr(.84,.13,.55),_pr(.90,.07,.5),_pr(.80,.18,.6))[k])
def park_tree_far(seed=0):
    """under 6k triangles; coarse sprays but real limbs and gaps, for 150 m and more"""
    k=seed%3; H=(15.5,17.6,14.2)[k]; R=(5.4,5.9,5.0)[k]
    return _street(seed+17,('parkfar',seed),H,2.7,R,.26,(GREEN,GREEN,LATE)[k],530,6.2,.49,185,nsc=6,clump=.36,dk=1.25,D=.75,di=4.,L=(.7,1.3),bk=(6,.8),cs=.45,tri=1,tip=.022,rleaf=.08,decim=.09,kmap=((.12,3),(9,4)),twig=False,p_in=.9,wid=.42,prof=(_pr(.84,.13,.55),_pr(.90,.07,.5),_pr(.80,.18,.6))[k])
# ---- hero tree -----------------------------------------------------------------
def hero_branch_tree(seed=0):
    """close-up tree. Trunk at the origin (0.6 m thick, furrowed bark geometry), long limbs arch over +x (the street). Leaves hang between 3.4 and 6 m."""
    rng=np.random.default_rng(seed*331+9); sk=Skel(); z=np.arange(-.12,10.3,.15); ph=rng.uniform(0,6.28,3); amp=np.interp(z,[0,3,10],[0,.10,.55])
    tp=np.c_[-.10*np.sin(z*.55)+amp*np.sin(z*.9+ph[0])*.55-np.interp(z,[3,10],[0,.5]),amp*np.sin(z*.75+ph[1])*.6,z]; tp[:,:2]-=tp[0,:2]*np.interp(z,[0,1],[1,.0])[:,None]; tr=sk.path(-1,tp)
    LI=[(3.05,.12,30,7.6,.55,-.42),(3.75,-.62,40,6.4,.45,-.40),(4.15,.95,42,6.0,.42,-.38),(4.6,2.75,40,4.4,.35,-.2),(5.2,-1.75,44,4.6,.35,-.25),(5.7,.25,46,5.4,.25,-.32),(6.3,3.7,46,3.6,.25,-.15),(6.9,1.7,48,3.6,.2,-.15),(7.6,-.7,50,3.4,.2,-.15),(8.3,2.9,52,2.8,.2,-.1),(9.0,-2.0,55,2.4,.2,0),(9.5,.6,55,2.2,.2,0)]
    sec=[]; ter=[]
    for li,(h,a,inc,Lm,b0,b1) in enumerate(LI):
        a+=rng.normal()*.10; inc=np.radians(inc+rng.normal()*3); j=tr[np.argmin(np.abs(z-h))]; d=np.array([np.cos(a)*np.cos(inc),np.sin(a)*np.cos(inc),np.sin(inc)]); k=sk.path(j,stem(rng,sk.P[j],d,Lm,.12,.34,(0,0,0),lambda t:UP*(b0*(1-t)+b1*t*1.1)))
        sd=rng.choice([-1,1]); s=.16*Lm+.35
        while s<Lm*.97:
            i=k[min(int(s/.12),len(k)-1)]; sec.append((i,sd,(1.05+2.0*(1-s/Lm))*rng.uniform(.65,1.15)*min(1,Lm/4.6),li)); sd=-sd; s+=rng.uniform(.15,.34)
        sec.append((k[-1],0,.9,li))
    for i,sd,Ls,li in sec:
        t=nrm(sk.P[i]-sk.P[sk.par[i]]); s=nrm(np.cross(t,UP)); d=t*rng.uniform(.6,1.)+s*sd*rng.uniform(.6,1.)+UP*rng.uniform(-.05,.55); g=rng.uniform(.5,1.0); k=sk.path(i,stem(rng,sk.P[i],d,Ls,.09,.42,(0,0,0),lambda t:UP*(.30-(1.+g)*t*.95)))
        s=.18; sd=rng.choice([-1,1])
        while s<Ls: ter.append((k[min(int(s/.09),len(k)-1)],sd,rng.uniform(.22,.62)*(1.15-.5*s/Ls))); sd=-sd; s+=rng.uniform(.13,.30)
    for i,sd,Lt in ter:
        t=nrm(sk.P[i]-sk.P[sk.par[i]]); s=nrm(np.cross(t,UP)+1e-6); sk.path(i,stem(rng,sk.P[i],t*rng.uniform(.5,.9)+s*sd*rng.uniform(.5,1.)+UP*rng.uniform(-.4,.35),Lt,.07,.45,(0,0,-.75)))
    sk.finish(.285,.0021,smooth=1); SKEL[('hero',seed)]=sk; m=Mesh(); c0=sk.chains[0][1]; P,r=sk.P[c0],sk.r[c0]; r=np.maximum(r,np.interp(P[:,2],[0,3.2,6,10],[.285,.235,.12,.02])); q2=int(np.searchsorted(P[:,2],7.2)); BK=('flora_bark_hero','flora_bark_ridge')
    bark(m,P[:q2+1],r[:q2+1],134,.0175,BK,rng,'furrow',flare=.5,s1=3.9,ds1=.075)
    ch=[(-1,c0[q2:])]
    for p,c in sk.chains[1:]:                                # thick limbs get bark relief too
        rr=sk.r[c]
        if rr[0]>.052 and len(c)>12:
            e=max(int(np.searchsorted(-rr,-.030)),10); e=min(e,len(c)-2); PP=np.r_[sk.P[p][None],sk.P[c[:e+1]]]; R_=np.r_[rr[0],rr[:e+1]]; sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PP,axis=0),axis=1))]; rp=max(sk.r[p],float(np.interp(sk.P[p][2],P[:,2],r)) if p in c0 else 0); R_=np.minimum(R_*(1+.85*np.exp(-np.maximum(sl-rp,0)/(1.5*rr[0]))),rp*.9); bark(m,PP,R_,int(np.clip(rr[0]*220,12,26)),.045,BK,rng,'furrow',relief=.42,cell=.036); ch.append((-1,c[e:]))
        else: ch.append((p,c))
    s2=Skel(); s2.__dict__.update(sk.__dict__); s2.chains=ch; tubes(m,s2,'flora_bark_hero',kmap=((.0045,3),(.010,4),(.02,6),(.04,9),(9,14)),decim=.0033,rough=.16,thin_r=.009)
    I=np.where((sk.r<.0062)&(sk.tip|(rng.random(len(sk.P))<.255)))[0]; fld=fbm(sk.P[I]*.9,seed+3,2); q=rng.random(len(I))<np.clip((fld-.5)*2.6+.72,.12,1); I,fld=I[q],fld[q]; T=nrm(sk.T[I]+perp(sk.T[I],rng)*.7-UP*.35)
    shoots(m,sk.P[I],T,rng.uniform(.16,.34,len(I)),rng,[('deep',4),('olive',4),('mid',2),('yellow',1.1),('autumn',.9),('brown',.4)],8,.100,.31,.6,1.25,4,tr=.0019,bias=np.clip((fld-.5)*2.2+.5,0,1),flat=.30,seg=2,rnd=.6); return m
# ---- conifer ---------------------------------------------------------------------
def conifer(seed=0):
    """loose mountain pine / cedar, 9 to 12 m: irregular whorls, drooping boughs, needle sprays"""
    rng=np.random.default_rng(seed*97+5); sk=Skel(); H=(10.6,12.2,9.2)[seed%3]; tp=trunk_path(rng,H,0,[],[],sway=.35); tr=sk.path(-1,tp); hz=[]; z=1.1; lat=[]
    while z<H-.35:
        u=(z-1.1)/(H-1.1); n=rng.integers(3,6); a0=rng.uniform(0,6.28)
        for i in range(n):
            if rng.random()<.14: continue
            a=a0+i/n*6.283+rng.normal()*.22; Lb=(2.75*(1-u)**.72+.22)*rng.uniform(.62,1.16)*min(1,.72+u*2.2); inc=np.radians(-4+46*u+rng.normal()*7); j=tr[np.argmin(np.abs(tp[:,2]-z-rng.normal()*.07))]; d=np.array([np.cos(a)*np.cos(inc),np.sin(a)*np.cos(inc),np.sin(inc)])
            k=sk.path(j,stem(rng,sk.P[j],d,Lb,.11,.20,(0,0,0),lambda t:UP*(-.42*(1-t)+.55*t*t))); s=.22*Lb+.08; sd=1
            while s<Lb: lat.append((k[min(int(s/.11),len(k)-1)],sd,(.20+.62*(1-s/Lb)*min(1,Lb/1.6))*rng.uniform(.7,1.2))); sd=-sd; s+=rng.uniform(.07,.13)
            lat.append((k[-1],0,.22))
        z+=rng.uniform(.26,.46)*(1.15-.35*u)
    I=[]; 
    for i,sd,Ls in lat:
        t=nrm(sk.P[i]-sk.P[sk.par[i]]); s=nrm(np.cross(t,UP)); I.append(sk.path(i,stem(rng,sk.P[i],t*.75+s*sd*.8+UP*rng.normal()*.12,Ls,.11,.25,(0,0,-.35))))
    sk.finish(.155,.0028,smooth=1); SKEL[('conifer',seed)]=sk; m=Mesh(); c0=sk.chains[0][1]; bark(m,sk.P[c0][:-6],np.interp(sk.P[c0][:-6,2],[0,H],[.16,.018]),22,.08,('flora_bark_hero','flora_bark_ridge'),rng,'furrow',flare=.25,cell=.07); tubes(m,sk,'flora_bark_dark',skip=(0,),kmap=((.010,3),(.03,4),(9,6)),decim=.02)
    J=np.concatenate(I); per=22; B=np.repeat(sk.P[J],per,0); T=np.repeat(sk.T[J],per,0); B=B-T*(rng.random(len(B))*.12)[:,None]; pr=perp(T,rng); pr=nrm(pr*[1,1,.75]+UP*.22); fl=np.repeat(fbm(sk.P[J]*1.1,seed+2,2),per); L=rng.uniform(.07,.125,len(B)); leaves(m,B,pr*.85+T*.75,np.cross(pr,T),L,.0105,np.where(rng.random(len(B))<np.clip(fl*1.6-.35,.1,.9),L_+'needle2',L_+'needle'),rng,1,fold=0,curl=.2); return m
# ---- low planting ----------------------------------------------------------------
def blades(m,B,D,H,bow,W,names,rng,seg=2):
    """curved grass blades. D horizontal bend direction, H length, bow 0 upright..1 arching to the ground"""
    n=len(B); D=nrm(D*[1,1,0]); S=np.cross(D,UP); H=np.broadcast_to(H,(n,))[:,None]; bow=np.broadcast_to(bow,(n,))[:,None]; W=np.broadcast_to(W,(n,))[:,None]; ts=np.linspace(0,1,seg+1); V=[]
    for t in ts[:-1]: c=B+UP*H*(t-bow*.62*t**2.4)+D*H*bow*.85*t*t*1.0+D*H*.10*t; w=W*(1-t**2.2)*.5*(1 if t>0 else .75); V+=[c-S*w,c+S*w]
    t=1.; V.append(B+UP*H*(1-bow*.62)+D*H*(bow*.85+.10)); V=np.stack(V,1); K=V.shape[1]; T=[]
    for i in range(seg-1): T+=[(i*2,i*2+1,i*2+3),(i*2,i*2+3,i*2+2)]
    T=np.array(T+[(K-3,K-2,K-1)]); uv=np.repeat(rng.random((n,1,2)),K,1)*.999; names=np.asarray(names)
    for nm in np.unique(names): q=np.where(names==nm)[0]; m.add(V[q].reshape(-1,3),(np.arange(len(q))[:,None,None]*K+T[None]).reshape(-1,3),str(nm),uv[q].reshape(-1,2))
    return m
def tuft(m,at,rng,n=140,h=.7,r=.07,bow=(.25,.95),w=.006,pal=(('grass',3),('grass2',3),('dry',1)),seg=3):
    a=rng.uniform(0,6.283,n); q=rng.random(n)**.5; o=np.c_[np.cos(a),np.sin(a),a*0]; B=np.asarray(at,float)+o*(q*r)[:,None]; D=o+rdir(rng,n)*.45; return blades(m,B,D,h*rng.uniform(.55,1.1,n),bow[0]+(bow[1]-bow[0])*q*rng.uniform(.5,1.1,n),w*rng.uniform(.7,1.25,n),pick(rng,n,pal),rng,seg)
def bush(m,at,rng,R=.45,H=.8,natt=520,leaf=.05,pal=GREEN,nl=8,L=(.09,.17),shape=.6,tri=2,z0=.0,wid=.34,seed=0,hang=.2,ball=False,nst=6,wood='flora_twig',maxs=1400,fill=1.):
    """multi-stem bush, space colonised"""
    sk=Skel(); sk.path(-1,[[0,0,z0-.04]],act=False)
    for i in range(nst): a=i/nst*6.283+rng.normal()*.3; sk.path(0,stem(rng,[0,0,z0-.04],[np.cos(a)*.6,np.sin(a)*.6,1.],H*rng.uniform(.25,.42),.05,.5,(0,0,.4)))
    A=[]; got=0
    while got<natt:
        p=rng.uniform(-1,1,(natt*3,3)); q=np.linalg.norm(p*[1,1,1],axis=1); lb=.78+.5*fbm(p*1.7,seed+3,2); k=(q<(1. if ball else lb*1.05))&(q>.35)&(fbm(p*2.6,seed+7,2)>(.0 if ball else .38)); p=p[k]; A.append(p); got+=len(p)
    A=np.concatenate(A)[:natt]*[R,R,H*.5]+[0,0,z0+H*(.53 if not ball else .5)]; A=A[A[:,2]>z0+.03]; sk.colonize(A,rng,di=max(R,H)*.9,dk=R*.13,D=R*.09,inertia=.5,trop=(0,0,.12),noise=.25,maxit=70); sk.finish(.012+.012*H,.0016,smooth=2); sk.P=sk.P+np.asarray(at,float); tubes(m,sk,wood,thin=wood,kmap=((.004,3),(9,5)),decim=.004)
    I=np.where((sk.r<.005)&(sk.tip|(rng.random(len(sk.P))<.5)))[0]; I=I[sk.P[I,2]>at[2]+z0+H*.08]; I=np.r_[I,rng.choice(I,int(len(I)*(fill-1)))] if fill>1 else I; I=rng.permutation(I)[:maxs]; c=np.asarray(at,float)+[0,0,z0+H*.45]; d=nrm(nrm(sk.P[I]-c)*.8+sk.T[I]*.6+rdir(rng,len(I))*.5+UP*.25); shoots(m,sk.P[I],d,rng.uniform(*L,len(I)),rng,pal,nl,leaf,wid,.2,hang,tri,tw=wood,tr=.0013,bias=fbm(sk.P[I]*2.5,seed+5,2),flat=.55,seg=1); return sk
def shrub(seed=0):
    """garden shrub, 0.8 to 1.3 m"""
    rng=np.random.default_rng(seed*53+3); m=Mesh(); k=seed%4; bush(m,(0,0,0),rng,(.58,.70,.50,.62)[k],(1.0,.85,1.25,.95)[k],(720,850,620,760)[k],(.055,.045,.06,.05)[k],(GREEN,LATE,[('plum',5),('russet',1),('dark',2)],[('silver',5),('deep',2),('olive',2)])[k],8,(.10,.20),seed=seed,maxs=(1250,1700,1100,1500)[k],fill=(1.9,2.6,1.7,2.3)[k]); return m
def hedge(length=4.,seed=0,width=.55,height=.95):
    """clipped hedge along x: uneven leaf shell over a dark twig core"""
    rng=np.random.default_rng(seed*71+7); m=Mesh(); a,b,h=length/2,width/2,height; core=.10; m.box((0,0,h/2+.02),(length-2*core,width-2*core,h-core-.16),'flora_core',top='flora_core',bottom=True); kt=int(length*46); xt=np.c_[rng.uniform(-a+.05,a-.05,kt),rng.choice([-1,1],kt)*rng.uniform(b-.13,b-.04,kt)]; tw=Skel(); [tw.path(-1,np.c_[xt[i]+np.cumsum(rng.normal(size=(5,2))*.012,0),np.linspace(0,rng.uniform(.3,h-.05),5)]) for i in range(kt)]; tw.r=rng.uniform(.002,.006,len(tw.P)); tw.chains=[(-1,np.arange(i*5,i*5+5)) for i in range(kt)]; tubes(m,tw,'flora_twig',kmap=((9,3),),decim=0)
    ar=np.array([length*h,length*h,length*width,width*h,width*h]); n=int(ar.sum()*1650); f=rng.choice(5,n,p=ar/ar.sum()); u=rng.uniform(-1,1,n); v=rng.random(n); P=np.zeros((n,3)); N=np.zeros((n,3))
    for i,(pp,nn) in enumerate(((lambda u,v:np.c_[u*a,u*0-b,v*h],(0,-1,0)),(lambda u,v:np.c_[u*a,u*0+b,v*h],(0,1,0)),(lambda u,v:np.c_[u*a,(v*2-1)*b,u*0+h],(0,0,1)),(lambda u,v:np.c_[u*0-a,u*b,v*h],(-1,0,0)),(lambda u,v:np.c_[u*0+a,u*b,v*h],(1,0,0)))): q=f==i; P[q]=pp(u[q],v[q]); N[q]=nn
    ed=.06; c=np.clip(P,[-a+ed,-b+ed,-1],[a-ed,b-ed,h-ed]); N=nrm(np.where(np.linalg.norm(P-c,axis=1,keepdims=True)>1e-6,P-c,N)); P=c+N*ed; P=P+N*((fbm(P*3.1,seed,2)-.5)*.09-rng.random(n)**1.5*.085+(rng.random(n)<.04)*.045)[:,None]; P[:,2]=np.maximum(P[:,2],.02); bare=(fbm(P*1.7,seed+4,2)<.34)&(P[:,2]<h*.28)&(rng.random(n)<.55); P,N=P[~bare],N[~bare]; n=len(P)
    leaves(m,P-N*.02,N*.55+UP*.35+rdir(rng,n)*.75,N*.6+rdir(rng,n)*.6+UP*.3,rng.uniform(.034,.058,n),.0125,pick(rng,n,[('dark',4),('deep',5),('mid',2.5),('fresh',.8),('olive',.7)],fbm(P*2.,seed+9,2)),rng,2)
    k=int(length*26); x=rng.uniform(-a,a,k); y=rng.uniform(-b,b,k)*.9; shoots(m,np.c_[x,y,np.full(k,h-.03)],np.c_[rng.normal(size=(k,2))*.3,np.ones(k)],rng.uniform(.05,.13,k),rng,[('fresh',2),('mid',3)],5,.04,.3,.1,.0,2,tr=.0012,seg=1); return m
def grass_strip(length=4.,width=1.1,seed=0,density=4200,leaves_on=True):
    """rough verge along x: soil with a soft crown, blades 5 to 15 cm in uneven tufts, weeds, a few fallen leaves"""
    rng=np.random.default_rng(seed*13+1); m=Mesh(); a,b=length/2,width/2; nx,ny=int(length/.12)+1,int(width/.10)+1; X,Y=np.meshgrid(np.linspace(-a,a,nx),np.linspace(-b,b,ny)); hz=lambda x,y:.05*np.clip(1-(np.abs(y)/b)**4,0,1)+.035*(fbm(np.c_[np.ravel(x)*1.9,np.ravel(y)*1.9,np.ravel(x)*0],seed,3).reshape(np.shape(x))-.5)+.004; Z=hz(X,Y); m.grid(np.stack([X,Y,Z],-1),'soil',np.stack([X,Y],-1).reshape(-1,2))
    n=int(length*width*density); n0=int(n*2.2); x=rng.uniform(-a,a,n0); y=rng.uniform(-b,b,n0); q=fbm(np.c_[x*2.3,y*2.3,x*0],seed+5,3); keep=rng.random(n0)<np.clip((q-.24)*3.2,.12,1); x,y,q=x[keep][:n],y[keep][:n],q[keep][:n]; k=len(x); cl=fbm(np.c_[x*.8,y*.8,x*0],seed+8,2); an=rng.uniform(0,6.283,k)
    blades(m,np.c_[x,y,hz(x,y)-.006],np.c_[np.cos(an)+.35,np.sin(an),an*0],(.060+.20*np.clip(q-.25,0,1)*rng.uniform(.5,1.5,k))*rng.uniform(.65,1.3,k),rng.uniform(.1,.9,k),rng.uniform(.0045,.0085,k),pick(rng,k,[('grass',6),('grass2',4),('dry',.5)],cl),rng,1)
    k=int(length*width*5); c=rng.uniform([-a,-b],[a,b],(k,2)); 
    for i in range(k): tuft(m,(c[i,0]*.97,c[i,1]*.93,float(hz(c[i,:1],c[i,1:])[0])-.01),rng,16,rng.uniform(.10,.24),.02,(.3,1.),.007,(('grass',2),('grass2',3),('dry',1)),2)
    if leaves_on: k=int(length*width*14); _litter(m,rng,rng.uniform(-a,a,k),rng.uniform(-b,b,k),lambda x,y:hz(x,y)+.022)
    return m
def _litter(m,rng,x,y,z=lambda x,y:x*0+.004,size=(.06,.105),pal=(('autumn',4),('yellow',3),('brown',4),('russet',1),('olive',1)),tilt=.22):
    n=len(x); a=rng.uniform(0,6.283,n); leaves(m,np.c_[x,y,z(x,y)+rng.random(n)*.008],np.c_[np.cos(a),np.sin(a),rng.normal(size=n)*tilt*.4],UP*(1 if True else 1)+rdir(rng,n)*tilt,rng.uniform(*size,n),rng.uniform(.021,.036,n),pick(rng,n,pal),rng,4,fold=.25,curl=.10)
def fallen_leaves(w=4.,d=2.,n=160,seed=0,edge=0.):
    """single fallen leaves lying on the pavement in drifts. edge>0 gathers them toward +y (a kerb)"""
    rng=np.random.default_rng(seed*29+4); m=Mesh(); x=rng.uniform(-w/2,w/2,n*6); y=rng.uniform(-d/2,d/2,n*6); q=fbm(np.c_[x*.9,y*.9,x*0],seed+2,3); k=rng.random(n*6)<np.clip((q-.36)*2.2,.02,1)*(1 if edge<=0 else np.clip(.12+np.exp((y-d/2)/edge),0,1)); _litter(m,rng,x[k][:n],y[k][:n]); return m
# ---- planters and pots --------------------------------------------------------------
def _soil(m,poly,z,rng): m.cap(poly,z,'flora_mulch'); lo,hi=np.min(poly,0),np.max(poly,0); n=int(np.prod(hi-lo)*420)+6; p=lo+(hi-lo)*(.06+.88*rng.random((n,2))); leaves(m,np.c_[p,np.full(n,z+.004)],rdir(rng,n)*[1,1,.25],rdir(rng,n)*.5+UP,rng.uniform(.02,.05,n),.006,np.where(rng.random(n)<.5,L_+'brown',L_+'russet'),rng,2)
def _plant(m,at,rng,kind,s=1.,seed=0):
    x,y,z=at
    if kind=='grass': tuft(m,at,rng,int(170*s+40),.72*s+.1,.06*s+.02,(.2,.95),.0062)
    elif kind=='reed':
        tuft(m,at,rng,130,1.05*s,.07,(.08,.55),.0065,(('grass2',3),('dry',3),('olive',1))); k=14; a=rng.uniform(0,6.28,k); B=np.c_[np.cos(a)*.05+x,np.sin(a)*.05+y,np.full(k,z)]; D=np.c_[np.cos(a)*.22,np.sin(a)*.22,np.ones(k)]; L=rng.uniform(1.05,1.4,k)*s
        shoots(m,B,D,L,rng,[('dry',5),('flower',1)],26,.05,.10,.06,.1,1,t0=.78,tr=.0022,flat=0,seg=3,rnd=1.)
    elif kind=='ball': bush(m,at,rng,.27*s,.54*s,420,.028,[('dark',3),('deep',5),('mid',2)],8,(.04,.085),ball=True,seed=seed,maxs=900,wid=.38)
    elif kind=='bush': bush(m,at,rng,.33*s,.62*s,360,.042,[GREEN,LATE,[('silver',5),('olive',1),('deep',1)],[('plum',4),('russet',1),('dark',2)]][seed%4],8,(.07,.14),seed=seed,maxs=620)
    elif kind=='flower': bush(m,at,rng,.24*s,.36*s,240,.034,[('mid',4),('deep',4),(('flower','flower2')[seed%2],3.2)],8,(.05,.11),seed=seed,maxs=430)
    elif kind=='trail':
        k=int(26*s); a=rng.uniform(-2.9,-.25,k); B=np.c_[x+rng.uniform(-.22,.22,k)*s,np.full(k,y)+rng.uniform(-.03,.05,k),np.full(k,z)]; shoots(m,B,np.c_[np.cos(a)*.55,np.sin(a)*1.,rng.uniform(.25,.6,k)],rng.uniform(.28,.62,k)*s,rng,[('mid',4),('fresh',2),('deep',2)],17,.032,.42,1.25,.6,2,tr=.0014,seg=4)
    elif kind=='bamboo':
        k=int(9+5*s); a=rng.uniform(0,6.28,k); B=np.c_[x+np.cos(a)*.09*s,y+np.sin(a)*.07*s,np.full(k,z)]
        for i in range(k):
            H=rng.uniform(1.5,2.5)*s; p=np.r_[B[i][None],stem(rng,B[i],[np.cos(a[i])*.10,np.sin(a[i])*.10,1.],H,.16,.10,(0,0,0),lambda t:np.array([np.cos(a[i]),np.sin(a[i]),-.6])*t*t*.75)]; r=np.linspace(.0085,.0028,len(p)); m.tube(p,r,'flora_cane',6,False); q=np.arange(max(2,int(len(p)*.28)),len(p)); q=np.repeat(q,2); d=rdir(rng,len(q))*[1,1,.5]+[0,0,.35]; shoots(m,p[q],d,rng.uniform(.14,.34,len(q)),rng,[('mid',4),('fresh',3),('deep',2),('dry',.4)],7,.105,.075,.55,.55,2,tw='flora_cane',tr=.0013,seg=2)
    elif kind=='agave': n=34; g=np.arange(n)*2.39996; q=np.linspace(0,1,n); D=np.c_[np.cos(g),np.sin(g),g*0]; blades(m,np.c_[x+np.cos(g)*.02,y+np.sin(g)*.02,np.full(n,z)],D,(.30+.22*np.sin(np.pi*(.2+.7*q)))*s,.95-.80*q,.055*s,pick(rng,n,[('silver',4),('deep',2)]),rng,4)
    elif kind=='fern':
        n=22; g=np.arange(n)*2.39996+rng.normal(size=n)*.2; D=np.c_[np.cos(g)*.75,np.sin(g)*.75,rng.uniform(.5,1.2,n)]; shoots(m,np.repeat([[x,y,z]],n,0),D,rng.uniform(.34,.58,n)*s,rng,[('mid',4),('fresh',3),('deep',2)],34,.085*s,.14,.75,.12,2,two=True,tr=.0018,flat=1.3,rnd=.15,seg=4)
    elif kind=='olive':
        sk=Skel(); H=1.55*s; tp=np.r_[[[0,0,-.03]],stem(rng,[0,0,-.03],[.12*rng.normal(),.1,1],H*.62,.06,.5,(0,0,.3))]; ids=sk.path(-1,tp,act=tp[:,2]>H*.42); p=nrm(rng.normal(size=(420,3)))*(rng.random((420,1))**.4)*[.40*s,.40*s,.36*s]+[tp[-1,0],tp[-1,1],H*.80]; p=p[fbm(p*5,seed,2)>.42]; sk.colonize(p,rng,di=.6,dk=.055,D=.04,inertia=.5,trop=(0,0,.1),noise=.25,maxit=60); sk.finish(.024*s,.0014,smooth=2); sk.P=sk.P+np.array(at); tubes(m,sk,'flora_bark',kmap=((.004,3),(.012,5),(9,9)),decim=.003,rough=.3); I=np.where((sk.r<.004)&(sk.tip|(rng.random(len(sk.P))<.4))&sk.act)[0]; I=rng.permutation(I)[:620]; shoots(m,sk.P[I],_shoot_dirs(sk,I,rng,out=.5,c=(x,y)),rng.uniform(.08,.18,len(I)),rng,[('silver',6),('olive',2),('deep',2)],10,.046,.13,.3,.1,2,tr=.0011,seg=1)
def planter_box(length=2.4,width=.55,height=.55,seed=0,mat=None):
    """street or terrace planter along x with thick rim, feet and mixed planting"""
    rng=np.random.default_rng(seed*17+2); m=Mesh(); a,b=length/2,width/2; mt=mat or ('flora_corten','flora_pot_dark','concrete','flora_pot_pale')[seed%4]; w=.035; f=.03; o=rrect(length,width,.02,3); i_=rrect(length-2*w,width-2*w,.012,3)
    for x in np.linspace(-a+.12,a-.12,max(2,int(length/1.1)+1)): m.box((x,0,f/2),(.10,width*.8,f),'metal_dark',bottom=True)
    m.prism(o,f,height-.008,mt,None,bottom=True); c=lambda p,z:np.c_[p,np.full(len(p),z)]; m.loft([c(o,height-.008),c(rrect(length-.012,width-.012,.015,3),height),c(i_,height),c(i_,height-.075)],mt)
    if mt=='flora_corten':
        for x in np.arange(-a+.6,a-.2,.6): m.box((x,-b-.004,height*.5+f/2),(.03,.010,height-f-.02),mt); m.box((x,b+.004,height*.5+f/2),(.03,.010,height-f-.02),mt)
    z=height-.075; _soil(m,i_,z,rng); kinds=(['reed','ball','grass','bush','grass','flower'],['bush','grass','flower','bush','reed','fern'],['ball','grass','ball','grass','flower','grass'],['reed','grass','agave','bush','flower','fern'])[seed%4]; x=-a+.24; n=int(rng.integers(0,6))
    while x<a-.18:
        k=kinds[n%6]; s=rng.uniform(.8,1.1); _plant(m,(x,rng.normal()*.05,z),rng,k,s*min(1.1,width/.5),seed+n); x+=dict(reed=.34,ball=.44,grass=.30,bush=.43,flower=.32,fern=.40,agave=.42)[k]*s; n+=1
    for x in np.arange(-a+.3,a-.1,.62): 
        if rng.random()<.75: _plant(m,(x+rng.normal()*.08,-b+w+.05,z),rng,'trail',rng.uniform(.6,1.05)*min(1,height/.72),seed)
    return m
def pot(m,at,rng,r=.2,h=.36,style=0,mat='flora_terracotta'):
    x,y,z=at; t=.018+.02*r
    if style==3:                                              # square planter
        c=lambda q,zz:np.c_[rrect(2*r*q,2*r*q,.012,3)+[x,y],np.full(16,z+zz)]; m.loft([c(.92,.0),c(1.,h-.01),c(.985,h),c(.86,h),c(.86,h-.06)],mat); s=rrect(2*r*.87,2*r*.87,.012,3)+[x,y]
    else:
        pr={0:[(.62,0),(.66,.02),(.93,.80),(1.04,.805),(1.06,.83),(1.06,.98),(1.03,1)],1:[(.55,0),(.80,.12),(1.0,.42),(1.02,.62),(.90,.90),(.92,.97),(.90,1)],2:[(.94,0),(.97,.015),(1.0,.50),(1.0,.985),(.985,1)]}[style]; p=[(q*r,k*h) for q,k in pr]; e=p[-1][0]-t; p+= [(e,h),(e,h-.06)]; m.lathe(p,mat,36,(x,y,z)); s=ngon(28,e+.004)+[x,y]
    m.cap(s,z+h-.055,'flora_mulch'); return (x,y,z+h-.057)
def terrace_plants(seed=0):
    """6 or 7 different pots with mixed plants grouped along x (about 3.2 x 1 m), tall ones at the back (+y)"""
    rng=np.random.default_rng(seed*61+8); m=Mesh(); back=[['bamboo','olive','reed'],['olive','bamboo','bush'],['reed','olive','bamboo']][seed%3]; front=[['agave','ball','flower','grass'],['fern','flower','ball','agave'],['ball','grass','fern','flower']][seed%3]; mats=['flora_terracotta','flora_pot_dark','flora_pot_pale','flora_glaze','flora_corten']; x=-1.15
    for i,k in enumerate(back): r=rng.uniform(.21,.27); at=pot(m,(x+rng.normal()*.06,.24+rng.normal()*.05,0),rng,r,rng.uniform(.42,.58),int(rng.choice([1,2,3])),mats[int(rng.integers(0,5))]); _plant(m,at,rng,k,rng.uniform(.85,1.1),seed+i); x+=1.12
    x=-1.42
    for i,k in enumerate(front): r=rng.uniform(.13,.19); at=pot(m,(x+rng.normal()*.05,-.30+rng.normal()*.08,0),rng,r,rng.uniform(.20,.34),int(rng.choice([0,0,1,2])),mats[int(rng.integers(0,4))]); _plant(m,at,rng,k,rng.uniform(.55,.75),seed+i+1); x+=rng.uniform(.68,.98)
    return m
# ---- fairy lights ------------------------------------------------------------------------
def string_lights(tree=None,seed=0,n=200,rmin=.022,pitch=.17,spacing=.085,lights=4,power=2.2):
    """cable with n small warm bulbs wound round trunk and limbs of a tree of this module. string_lights(plane_tree,0) fits plane_tree(0): place it with the same transform. Bulbs are visible emitters, `lights` soft point lights stand for their total."""
    tree=tree or plane_tree; nm=dict(plane_tree='plane',autumn_tree='autumn',young_tree='young',park_tree='park',park_tree_far='parkfar',hero_branch_tree='hero',conifer='conifer')[tree.__name__]
    if (nm,seed) not in SKEL: tree(seed)
    sk=SKEL[(nm,seed)]; rng=np.random.default_rng(seed+500); m=Mesh(); runs=[]; r_tr=sk.r[0]
    for ci,(p,c) in enumerate(sk.chains):
        z=sk.P[c]; r=sk.r[c]; q=(r>rmin)&(z[:,2]>(1.9 if ci==0 else 0)); e=int(np.argmin(q)) if ci and not q.all() else len(c)
        if ci==0: I=np.where(q)[0]; c=c[I] if len(I) else c[:0]
        else: c=c[:e]
        if len(c)<5: continue
        runs.append((sk.P[c],sk.r[c]))
    runs.sort(key=lambda a:-a[1].mean()); tot=[]
    hel=[]
    for P,r in runs:
        P2,r2,s=resample(P,r,.02); T=nrm(np.gradient(P2,axis=0)); x=nrm(np.cross(T,[.3,.5,.8])); y=np.cross(T,x); ph=s/pitch*2*np.pi+rng.uniform(0,6.28); rr=r2*1.10+.012; hel.append(P2+(np.cos(ph)*rr)[:,None]*x+(np.sin(ph)*rr)[:,None]*y)
    ln=np.array([np.linalg.norm(np.diff(h,axis=0),axis=1).sum() for h in hel]); k=int(np.searchsorted(np.cumsum(ln),n*spacing*1.0))+1; hel,ln=hel[:max(k,3)],ln[:max(k,3)]; sp=ln.sum()/n; B=[]; X=[]
    for h in hel:
        m.tube(h[::2],.0021,'flora_wire',3,False); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))]; t=np.arange(sp*.5,s[-1],sp); B.append(np.stack([np.interp(t,s,h[:,i]) for i in range(3)],1))
    B=np.concatenate(B)[:n]; B=B+rdir(rng,len(B))*.012-UP*.008; O=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,1.35],[0,0,-1.35]])*.0105; F_=np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4],[1,0,5],[2,1,5],[3,2,5],[0,3,5]]); K=len(B); m.add((B[:,None]+O[None]).reshape(-1,3),(np.arange(K)[:,None,None]*6+F_[None]).reshape(-1,3),'flora_fairy',None,np.tile(nrm(O),(K,1)))
    if lights:
        g=np.array_split(np.argsort(B[:,2]),lights); c0=np.array([sk.P[0,0],sk.P[0,1],0])
        for q in g: c=B[q].mean(0); m.light(c+nrm((c-c0)*[1,1,0]+[.01,0,0])*.85,(1,.50,.17),power,.35,rng=12.)
    return m
def lit_tree(seed=0): m=plane_tree(seed); return m.merge(string_lights(plane_tree,seed))
