"""Assembles the whole city from plan + kit. build(opts) -> Scene"""
import os,sys,hashlib,time,importlib,traceback,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[p for p in (HERE,os.path.join(HERE,'kit')) if p not in sys.path]
from mesh import *; import mats as MT; from scene import Scene,F; import layout as LY; from layout import GZ
CACHE=os.path.join(HERE,'..','cache','mesh'); os.makedirs(CACHE,exist_ok=True)
def fh(mod): p=mod.__file__; return hashlib.md5(open(p,'rb').read()+open(os.path.join(HERE,'mesh.py'),'rb').read()).hexdigest()[:10]
def imp(n):
    try: return importlib.import_module(n)
    except Exception as e:
        if not isinstance(e,ModuleNotFoundError): print('  (module',n,'not usable yet:',type(e).__name__,e,')',flush=True)
        return None
def kit(mod,fn,*a,**k):
    """cached kit mesh"""
    m=imp(mod)
    if m is None or not hasattr(m,fn): return None
    key=f"{mod}_{fn}_{hashlib.md5(repr((a,sorted(k.items()))).encode()).hexdigest()[:8]}_{fh(m)}.npz"; p=os.path.join(CACHE,key)
    if os.path.exists(p):
        r=Mesh.load(p); q=p[:-4]+'.mats'
        if os.path.exists(q):
            for n,v in __import__('pickle').load(open(q,'rb')).items(): MT.REG.setdefault(n,v)
        if all(n in MT.REG for n in r.mats): return r
    t=time.time()
    try: r=getattr(m,fn)(*a,**k)
    except Exception as e: print('  (kit',mod,fn,'failed:',type(e).__name__,e,')',flush=True); return None
    u=f'.{os.getpid()}'; __import__('pickle').dump({n:MT.REG[n] for n in r.mats if n in MT.REG},open(p+u,'wb')); os.replace(p+u,p[:-4]+'.mats'); r.save(p+u+'.npz'); os.replace(p+u+'.npz',p); print(f'  made {mod}.{fn}{a} {r.ntri} tris {time.time()-t:.1f}s',flush=True); return r
def memo(key,fn):
    import pickle; h=hashlib.md5(open(os.path.join(HERE,'layout.py'),'rb').read()).hexdigest()[:8]; p=os.path.join(CACHE,f'memo_{key}_{h}.pkl')
    if os.path.exists(p):
        with open(p,'rb') as f: return pickle.load(f)
    t=time.time(); r=fn(); tmp=p+f'.{os.getpid()}'; pickle.dump(r,open(tmp,'wb'),4); os.replace(tmp,p); print(f'  memo {key} {time.time()-t:.1f}s',flush=True); return r
def library():
    m=imp('blocks'); m=m if m is not None and hasattr(m,'library') and os.environ.get('NOLIB')!='1' else None
    if m is None:
        import demo; out=[]; rng=np.random.default_rng(4)
        for k,n,(a,b) in (('office',8,(70,230)),('resi',8,(45,170)),('stone',5,(25,85)),('podium',3,(14,32)),('low',6,(10,28)),('far',5,(60,260))):
            for i in range(n): w,d,h=rng.uniform(22,44),rng.uniform(20,40),rng.uniform(a,b); x=Mesh(); x.prism(rect(w,d),0,h,'demo_office' if k in('office','podium') else 'demo_res','roof'); out.append(dict(name=f'{k}{i}',mesh=x,kind=k,w=w,d=d,h=h))
        return out
    import pickle; p=os.path.join(CACHE,f'library_{fh(m)}.pkl')
    if os.path.exists(p):
        L=pickle.load(open(p,'rb'))
        if all(n in MT.REG for x in L for n in x['mesh'].mats): return L
    t=time.time(); L=m.library(); pickle.dump(L,open(p,'wb'),4); print(f'  library {len(L)} buildings {sum(x["mesh"].ntri for x in L)/1e6:.2f}M tris {time.time()-t:.1f}s',flush=True); return L
def xf_many(x,y,z,a=0.,sx=1.,sy=None,sz=None):
    x=np.asarray(x,float); n=len(x); X=np.zeros((n,3,4),F); c,sn=np.cos(a),np.sin(a); sy=sx if sy is None else sy; sz=sx if sz is None else sz; X[:,0,0]=c*sx; X[:,1,0]=sn*sx; X[:,0,1]=-sn*sy; X[:,1,1]=c*sy; X[:,2,2]=sz; X[:,0,3]=x; X[:,1,3]=y; X[:,2,3]=z; return X
AX=9.; _a=np.radians(AX); RC=np.array([[np.cos(_a),-np.sin(_a)],[np.sin(_a),np.cos(_a)]]); OC=np.array([620.,900.])
def l2w(p): return np.asarray(p,float)[...,:2]@RC.T+OC
def w2l(p): return (np.asarray(p,float)[...,:2]-OC)@RC
AVX,AVY=-10.,-150.   # the two hero boulevards in core coordinates
def corridorA(p): q=w2l(p); x=q[:,0]-AVX; y=q[:,1]; return ((np.abs(x)<29)&(y>-640)&(y<900))|((x>-46)&(x<46)&(y>-450)&(y<-215))
def corridorB(p): q=w2l(p); x=q[:,1]-AVY; y=q[:,0]; return ((np.abs(x)<29)&(np.abs(y)<760))|((x>-46)&(x<36)&(y>10)&(y<250))
def ground(s):
    s.asset('land',memo('land',_land)); s.add('land',np.eye(4))
    w=Mesh(); w.quad((-2e4,-2e4,0),(2e4,-2e4,0),(2e4,2.4e4,0),(-2e4,2.4e4,0),'water'); s.asset('water',w); s.add('water',np.eye(4))
def _land():
    g=Mesh(); ys=np.r_[np.arange(-16000,-1600,100),np.arange(-1600,5000,6),np.arange(5000,20000,60)]; Q=[]; xs=np.r_[np.arange(-16000,-2600,200),np.arange(-2600,3600,8.),np.arange(3600,16001,100)]
    for y0,y1 in zip(ys[:-1],ys[1:]):
        ym=(y0+y1)/2; d,_=LY.river(np.c_[xs,np.full(len(xs),ym)]); L=d>LY.HW+7; e=np.nonzero(np.diff(np.r_[0,L.astype(int),0]))[0]
        for a,b in zip(e[::2],e[1::2]):
            if b-a>1: Q.append((xs[a],xs[min(b,len(xs)-1)],y0,y1))
    Q=np.array(Q); n=len(Q); z=np.full(n,GZ-.02); v=np.stack([np.c_[Q[:,0],Q[:,2],z],np.c_[Q[:,1],Q[:,2],z],np.c_[Q[:,1],Q[:,3],z],np.c_[Q[:,0],Q[:,3],z]],1).reshape(-1,3); k=np.arange(n)*4; g.add(v,np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1).reshape(-1,3),'asphalt'); return g
def pads(P):
    m=Mesh()
    for q,w,d,a,kind,di in P.blocks:
        c,sn=np.cos(a),np.sin(a); R=np.array([[c,-sn],[sn,c]]); p=rrect(w+7,d+7,3.,3); m.prism(p,GZ-.05,GZ+.15,'curb','paver',at=q,rot=a) if np.linalg.norm(q-[600,600])<2600 else m.cap(p@R.T+q,GZ+.15,'paver')
    v,n,uv,t,k=m.arrays(); m.V=[v];m.N=[n];m.UV=[uv];m.T=[t.astype(np.int64)];m.M=[k]; return m
def lines(P):
    """merge per-block street pieces into long straight lines: (p0,p1,width,kind)"""
    seg={}; 
    for a,b,w,k in P.streets:
        d=(b-a)/np.linalg.norm(b-a); 
        if d[0]<0 or (abs(d[0])<1e-9 and d[1]<0): d=-d;a,b=b,a
        n=np.array([-d[1],d[0]]); key=(k,round(np.degrees(np.arctan2(d[1],d[0]))*2),round(a@n/3)); seg.setdefault(key,[]).append((a@d,b@d,a@n,w,d))
    out=[]
    for (k,_,_),L in seg.items():
        L.sort(key=lambda x:x[0]); cur=list(L[0][:2]); d=L[0][4]; n=np.array([-d[1],d[0]]); off=L[0][2]; w=L[0][3]
        for x in L[1:]+[(1e9,1e9,0,0,d)]:
            if x[0]<=cur[1]+25: cur[1]=max(cur[1],x[1]); w=max(w,x[3])
            else:
                if cur[1]-cur[0]>60: out.append((d*cur[0]+n*off,d*cur[1]+n*off,w,k))
                cur=list(x[:2])
    return out
_W=(1.,.58,.27)
WASH=dict(st_lime=(26.,1.9,_W),st_sand=(24.,2.1,_W),st_grey=(28.,2.2,(1.,.70,.42)),st_brick=(22.,3.,_W),st_base=(30.,1.4,_W),of_piers=(52.,1.8,_W),of_gridw=(60.,1.1,(1.,.80,.60)),re_cream=(58.,1.3,_W),re_white=(62.,.9,(.72,.86,1.12)),re_rose=(50.,1.3,_W))
SKY=dict(ribbon=(420,610),terraces=(640,455),sail=(45,690),crownstone=(150,770),cairn=(300,745),spindle=(560,1160),needle=(880,1150),reed=(1050,1270),lattice=(1330,900),abacus=(1120,500))
def skyplan(P):
    """signature towers sit in the middle of the nearest free block, aligned with its streets: name -> (x,y,angle,w,d)"""
    import skyline as SL
    B=[b for b in P.blocks if np.linalg.norm(b[0]-[600,900])<1400]; used=set(); out={}
    for n,(x,y) in SKY.items():
        w,d,_=SL.NAMES[n]; c=[(np.hypot(b[0][0]-x,b[0][1]-y),i) for i,b in enumerate(B) if i not in used and b[1]>=w+8 and b[2]>=d+8 and min(np.hypot(b[0][0]-q[0],b[0][1]-q[1]) for q in LY.LAND.values())>62]; i=min(c)[1]; used.add(i); q=B[i]; out[n]=(q[0][0],q[0][1],q[3],w,d)
    return out
HOUSE=np.array([(1.,1.,1.),(1.08,1.03,.95),(.80,.86,.92),(.98,.82,.74),(.72,.78,.70),(1.25,1.22,1.16),(.55,.55,.58),(1.05,.93,.74),(.86,.78,.79),(.70,.78,.80)])
def quarter(q):
    """some quarters sleep, others are awake"""
    a=.5+.5*np.sin(q[:,0]/93+1.3*np.sin(q[:,1]/140)); b=.5+.5*np.sin(q[:,1]/81+1.7*np.sin(q[:,0]/170+2.)); return .22+1.5*a*b
def tri(rng): return rng.uniform(-1,1)+rng.uniform(-1,1)
def build(cam=None,seed=5,cars=True,trees=True,lamps=True,near=None,sets=(),far_r=9000,view_az=None,boats=True,verbose=True,lit=1.):
    """cam: (x,y,z) used for level of detail. near: radius of full-detail props"""
    t0=time.time(); rng=np.random.default_rng(seed); s=Scene(); cam=np.array(cam if cam is not None else (600,-500,80),float); ground(s); L=library(); by={}
    for n,q in MT.REG.items():   # neutral accent lights of ordinary towers take one colour per building
        if n.startswith('bk_') and int(q['type'])==MT.T['emit'] and any(w in n for w in('crown','glow','line','edge','strip','fin')) and float(np.min(q['ecol']))>.45: q['p'][3]=1.
    for n,q in MT.REG.items():   # part of the old stone houses and pale towers are lit from below at night
        b_=n[:-2] if n.endswith('_w') else n
        if b_ in WASH: q['p'][15]=-WASH[b_][0]; q['ecol']=np.array(WASH[b_][2])*WASH[b_][1]
    for i,b in enumerate(L): s.asset('b%d'%i,b['mesh']); by.setdefault(b['kind'],[]).append((i,b['w'],b['d'],b['h']))
    P=memo('plan',lambda:LY.Plan(reserve=[corridorA,corridorB])); s.asset('pads',memo('pads',lambda:pads(P))); s.add('pads',np.eye(4)); K={k:np.array(v,float) for k,v in by.items()}; cnt=0
    pk=memo('parr',lambda:(np.array([q[0] for q in P.parcels]),np.array([(*q[1],*q[2:7]) for q in P.parcels],float))); kn,PA=pk; PA=PA.copy(); q=PA[:,5]>95; PA[q,5]=95+(PA[q,5]-95)*.56; r2=np.random.default_rng(77)   # ordinary towers stay lower, so the signature towers shape the skyline
    kl=['office','resi','stone','podium','low','far']; AA=np.concatenate([np.c_[K[k],np.full(len(K[k]),i)] for i,k in enumerate(kl)]); ki=np.array([kl.index(q) for q in kn]); dc=np.hypot(PA[:,0]-cam[0],PA[:,1]-cam[1]); sel=np.nonzero(dc<far_r)[0]
    SP=skyplan(P) if os.environ.get('NOSKY')!='1' else {}; keep=np.ones(len(PA),bool)
    for x,y,a,w,d in SP.values(): c,sn=np.cos(a),np.sin(a); q=PA[:,:2]-[x,y]; keep&=~((np.abs(q[:,0]*c+q[:,1]*sn)<(w+PA[:,3])/2+1)&(np.abs(q[:,1]*c-q[:,0]*sn)<(d+PA[:,4])/2+1))
    sel=sel[keep[sel]]
    ki=np.where((dc>4200)&(PA[:,5]>55),5,ki)
    for k in range(6):
        I=sel[ki[sel]==k]
        if not len(I): continue
        A=AA[AA[:,4]==k]; w,d,h=PA[I,3][:,None],PA[I,4][:,None],PA[I,5][:,None]; best=None; n=len(I); U=r2.random((n,len(A)))*.75
        for rot in (0,1):
            W,Dd=(A[:,1],A[:,2]) if rot==0 else (A[:,2],A[:,1]); m=np.clip(np.minimum((w-3)/W,(d-3)/Dd),.05,20); hz=h/np.maximum(A[:,3],1); cost=np.abs(np.log(np.clip(hz,.05,20)))*1.3+np.abs(np.log(m))*np.where(m<1,3.,.9)+U; best=cost if best is None else np.concatenate([best,cost],1)
        j=best.argmin(1); rot=j>=len(A); j=j%len(A); W=np.where(rot,A[j,2],A[j,1]); Dd=np.where(rot,A[j,1],A[j,2]); sx,sy=(w[:,0]-3)/W,(d[:,0]-3)/Dd; sxy=np.clip(np.minimum(sx,sy),.62,1.15); ax,ay=np.clip(sx,sxy,sxy*1.22),np.clip(sy,sxy,sxy*1.22); hz=h[:,0]/np.maximum(A[j,3],1); sz=np.where(h[:,0]>40,np.clip(hz,.80,1.32),np.clip(hz,.9,1.12))
        r4=np.random.default_rng(404); jx,jy,ja=(r4.uniform(-1.3,1.3,n),r4.uniform(-1.3,1.3,n),r4.normal(0,.045,n)) if k==4 else (0.,0.,0.)   # old houses never stand in one exact row
        X=xf_many(PA[I,0]+jx,PA[I,1]+jy,GZ+.1,PA[I,2]+rot*np.pi/2+ja,np.where(rot,ay,ax),np.where(rot,ax,ay),sz); sz=sz*(r2.uniform(.80,1.30,n) if k==4 else 1.); tint=r2.uniform(.75,1.2,(n,1))*(1+r2.uniform(-.08,.08,(n,3)))*(HOUSE[r2.integers(0,len(HOUSE),n)] if k==4 else 1.); X[:,2,2]=sz; lq=quarter(PA[I,:2]) if k==4 else 1.; s.add_many(['b%d'%int(q) for q in A[j,0]],X,PA[I,6].astype(np.int64)&0xffffff,tint,lit*lq*np.clip(r2.lognormal(-.05,.42,n),.25,2.),np.clip(r2.lognormal(0,.25,n),.5,1.8)); cnt+=n
    # landmarks
    mods={'loom':'towers_a','fold':'towers_a','halo':'towers_a','mast':'towers_a','lantern':'towers_b','drum':'towers_b','screenhouse':'towers_b','comb':'towers_b','ledge':'towers_b','twinfin':'towers_b','cascade':'towers_b'}; hts=dict(loom=560,fold=385,halo=300,mast=455,lantern=318,drum=232,screenhouse=304,comb=276,ledge=248,twinfin=335,cascade=205)
    for n,(x,y,ang) in LY.LAND.items():
        m=kit(mods[n],n)
        if m is None: m=Mesh(); import demo; m.prism(rect(40,28),0,hts[n],'demo_office','roof')
        s.asset(n,m); s.add(n,xform((x,y,GZ+.1),np.radians(ang)),hash(n)&0xffff if False else sum(map(ord,n))*77)
    for n,(x,y,a,_,_) in SP.items():
        m=kit('skyline',n)
        if m is not None: s.asset('sk_'+n,m); s.add('sk_'+n,xform((x,y,GZ+.1),a),sum(map(ord,n))*91)
    # quays, lamps, trees
    q=kit('river','quay'); ql=kit('river','quay_low')
    for side,mm,nm in ((1,q,'quay'),(-1,ql or q,'quay_low')):
        if mm is None: mm=Mesh(); mm.box((0,.5,1.35),(60,1,5.7),'stone_dark',top='stone')
        s.asset(nm,mm); B=LY.resample(LY.bank(side,0.),60.); T=np.diff(B,axis=0)
        for b,t in zip(B[:-1],T):
            mid=b+t/2
            if np.hypot(*(mid-cam[:2]))>5000: continue
            _,i=LY._T.query(mid); inw=LY.CL[i]-mid; an=np.arctan2(t[1],t[0]); an+=0 if np.dot(np.array([np.sin(an),-np.cos(an)]),inw)>0 else np.pi; L_=np.linalg.norm(t); s.add(nm,xform((*mid,0),an,(L_/60*1.012,1,1)),rng.integers(1<<20))
    Ln=memo('lines',lambda:lines(P)); s.lines=Ln
    lamp=kit('street','lamp_simple')
    if lamp is None: lamp=Mesh(); lamp.box((0,0,4.5),(.14,.14,9),'metal_dark'); lamp.box((0,-1,9),(.2,2,.1),'metal_dark'); lamp.box((0,-1.9,8.92),(.3,.6,.08),'lamp_warm'); lamp.light((0,-1.9,8.8),(1,.55,.24),180,.15,cone=78,rng=45)
    tr=[kit('flora','park_tree_far',i) for i in range(4)]; tr=[t for t in tr if t is not None]
    if not tr: t=Mesh(); t.tube([(0,0,0),(0,0,4)],.15,'black',5); t.lathe([(.2,3),(2.4,5),(2.8,7),(1.6,9),(.1,10)],'grass',8); tr=[t]
    tn=[kit('flora','park_tree',i) for i in range(3)]; tn=[t for t in tn if t is not None] or tr
    s.asset('lamp',lamp); [s.asset('treef%d'%i,t) for i,t in enumerate(tr)]; [s.asset('treen%d'%i,t) for i,t in enumerate(tn)]
    LP=[];TP=[]
    for p0,p1,w,k in Ln:
        L_=np.linalg.norm(p1-p0); d=(p1-p0)/L_; n=np.array([-d[1],d[0]]); an=np.arctan2(d[1],d[0]); st=32 if k in('core','mid','mid2') else 40
        for side in (-1,1):
            g=np.arange(rng.uniform(4,st),L_,st); X=p0+d*g[:,None]+n*side*(w/2-1.); LP+= [(x[0],x[1],an+(np.pi if side<0 else 0)) for x in X]
            if rng.random()<(.75 if w>24 else .5):
                g=np.arange(rng.uniform(2,10),L_,11.); g=g[rng.random(len(g))<.82]; X=p0+d*g[:,None]+n*side*(w/2+.6); TP+=[(x[0],x[1]) for x in X]
    for side in (1,-1):
        B=LY.resample(LY.bank(side,11.),9.); TP+=[(b[0]+rng.normal(0,1.2),b[1]+rng.normal(0,1.2)) for b in B if rng.random()<.8]; B=LY.resample(LY.bank(side,24.),10.); TP+=[(b[0]+rng.normal(0,2.),b[1]+rng.normal(0,2.)) for b in B if rng.random()<.7]
    gm,gt,gb=memo('fill',lambda:fillers(P)); s.asset('green',gm); s.add('green',np.eye(4)); lo=K['low']; q=rng.integers(0,len(lo),len(gb)); s.add_many(['b%d'%int(lo[i,0]) for i in q],xf_many(gb[:,0],gb[:,1],GZ+.1,gb[:,2],.95),gb[:,3].astype(np.int64),HOUSE[(gb[:,3].astype(np.int64)//7)%len(HOUSE)],lit=lit*quarter(gb))
    TP+=[tuple(q) for q in gt]; s.asset('paint',memo('paint',lambda:paint(Ln))); s.add('paint',np.eye(4)); s.asset('bankroad',memo('bankroad1',bankroad)); s.add('bankroad',np.eye(4)); s.drive=[]
    for side in (1,-1):
        B=LY.resample(LY.bank(side,38.),6.); s.drive.append(B)
        for sd,off in ((1,28.5),(-1,47.5)):
            C_=LY.resample(LY.bank(side,off),30.); d=np.gradient(C_,axis=0); an=np.arctan2(d[:,1],d[:,0]); inn=np.sign(sd*side); LP+=[(c[0],c[1],a_+(np.pi if inn*1.>0 else 0)) for c,a_ in zip(C_,an)]
    LP=np.array(LP); TP=np.array(TP); near=near or 420
    if lamps:
        q=LP[((LP[:,:2]-cam[:2])**2).sum(1)<3800**2]; s.add_many('lamp',xf_many(q[:,0],q[:,1],GZ+.12,q[:,2]),e=rng.uniform(.75,1.2,len(q)))
    if trees:
        dc=np.hypot(TP[:,0]-cam[0],TP[:,1]-cam[1]); q=TP[dc<3200]; dc=dc[dc<3200]; n=len(q); nn=np.where(dc<near,rng.integers(0,len(tn),n),100+rng.integers(0,len(tr),n)); s.add_many([f'treen{k}' if k<100 else f'treef{k-100}' for k in nn],xf_many(q[:,0],q[:,1],GZ+.1,rng.uniform(0,6.28,n),rng.uniform(.62,1.05,n)),rng.integers(0,1<<20,n),np.ones(3)*rng.uniform(.7,1.2,(n,1)))
    # bridges
    br=kit('river','bridge'); bd=kit('river','bridge_deco'); s.meta={}
    if br is not None: s.asset('bridge',br); _,i=LY._T.query((-760,1020)); c=LY.CL[i]; t=LY._tan[i]; s.add('bridge',xform((*c,0),np.arctan2(t[0],-t[1])),7); s.meta['bridge']=c
    if bd is not None: s.asset('bridge_deco',bd); 
    if bd is not None:
        for q_ in ((3000,-230),(-1330,3600)): _,i=LY._T.query(q_); c=LY.CL[i]; t=LY._tan[i]; s.add('bridge_deco',xform((*c,0),np.arctan2(t[0],-t[1])),9)
    if cars: traffic(s,Ln,cam,rng)
    if boats: fleet(s,rng,boats if isinstance(boats,list) else None)
    if verbose: print(f'city: {cnt} buildings, {len(LP)} lamps, {len(TP)} trees, {s.ni} instances, {time.time()-t0:.1f}s',flush=True)
    return s
def fillers(P):
    """what is left between districts, blocks and river: parks, small buildings, paths. Returns (green mesh, trees xy, small building list)"""
    import cv2; r=5.; x0,y0=-2600.,-2200.; W,H=1280,1160; oc=np.zeros((H,W),np.uint8); f=lambda q:np.round((np.asarray(q)-(x0,y0))/r*8).astype(np.int32)
    for q,w,d,a,k,di in P.blocks:
        c,sn=np.cos(a),np.sin(a); R=np.array([[c,-sn],[sn,c]]); cv2.fillPoly(oc,[f(rect(w+30,d+30)@R.T+q)],255,shift=3)
    for a_,b_,w,k in P.streets: cv2.line(oc,tuple(f(a_)),tuple(f(b_)),255,int(w/r)+1,shift=3)
    gx,gy=np.meshgrid(x0+(np.arange(W)+.5)*r,y0+(np.arange(H)+.5)*r); G=np.c_[gx.ravel(),gy.ravel()]; rd=(LY.river(G)[0]-LY.HW).reshape(H,W); oc[(rd<54)]=255
    for c_ in (corridorA,corridorB): oc[c_(G).reshape(H,W)]=255
    for k,(x,y,a) in LY.LAND.items(): cv2.circle(oc,tuple(f((x,y))),int({'halo':72,'loom':36,'fold':44,'mast':40}.get(k,34)/r*8),255,-1,shift=3)
    dt=cv2.distanceTransform(255-oc,cv2.DIST_L2,5)*r; rng=np.random.default_rng(8); B=[]; free=255-oc; order=np.argwhere(dt>17); rng.shuffle(order)
    for iy,ix in order:
        if free[iy,ix]==0 or dt[iy,ix]<17 or rng.random()<.35: continue
        q=free[max(0,iy-4):iy+5,max(0,ix-4):ix+5]
        if (q==0).any(): continue
        cv2.circle(free,(int(ix),int(iy)),7,0,-1); B.append((x0+(ix+.5)*r,y0+(iy+.5)*r,rng.uniform(0,6.28),rng.integers(1<<20)))
    m=Mesh(); T_=[]; g=(255-oc)>0
    for iy in range(H):
        e=np.nonzero(np.diff(np.r_[0,g[iy].astype(int),0]))[0]
        for a_,b_ in zip(e[::2],e[1::2]): m.quad((x0+a_*r,y0+iy*r,GZ+.06),(x0+b_*r,y0+iy*r,GZ+.06),(x0+b_*r,y0+(iy+1)*r,GZ+.06),(x0+a_*r,y0+(iy+1)*r,GZ+.06),'grass')
    c=np.argwhere(free>0); c=c[rng.random(len(c))<.20]; T_=np.c_[x0+(c[:,1]+rng.random(len(c)))*r,y0+(c[:,0]+rng.random(len(c)))*r]; v,n,uv,t,k=m.arrays(); m.V=[v];m.N=[n];m.UV=[uv];m.T=[t.astype(np.int64)];m.M=[k]; return m,T_,np.array(B)
def paint(Ln):
    m=Mesh(); Q=[];Y=[]; c0=np.array([500.,850.])
    def strip(a,b,w,out): d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])*w/2; out.append((a-n,b-n,b+n,a+n))
    for p0,p1,w,k in Ln:
        L=np.linalg.norm(p1-p0); d=(p1-p0)/L; n=np.array([-d[1],d[0]]); u=np.clip((c0-p0)@d,0,L)
        if np.linalg.norm(p0+d*u-c0)>1300: continue
        g=np.arange(max(0,u-1300),min(L,u+1300),9.)
        if w>24:
            for o in (-7.85,-4.55,4.55,7.85): [strip(p0+d*q+n*o,p0+d*(q+3)+n*o,.15,Q) for q in g]
            for o in (-.35,.35): strip(p0+n*o,p1+n*o,.14,Y)
            for o in (-11.2,11.2): strip(p0+n*o,p1+n*o,.12,Q)
        else: [strip(p0+d*q,p0+d*(q+3),.13,Q) for q in g]
    for q,mt in ((Q,'road_paint'),(Y,'road_paint_y')):
        q=np.array(q); k=np.arange(len(q))*4; m.add(np.concatenate([q.reshape(-1,2),np.full((len(q)*4,1),GZ+.012)],1),np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1).reshape(-1,3),mt)
    return m
def bankroad():
    """the river roads: promenade, kerbs, pavement, lane lines, exactly under the lanes that the cars use"""
    m=Mesh(); Q={'paver':[],'curb':[],'road_paint':[],'road_paint_y':[]}; c0=np.array([500.,600.])
    for side in (1,-1):
        B=LY.resample(LY.bank(side,38.),6.); B=B[np.hypot(*(B-c0).T)<4200]; d=np.gradient(B,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); n=np.c_[-d[:,1],d[:,0]]; _,i=LY._T.query(B); n*=np.where(((LY.CL[i]-B)*n).sum(1)>0,-1.,1.)[:,None]   # n points away from the water
        ok=np.linalg.norm(np.diff(B,axis=0),axis=1)<9
        def strip(a,b,z,mt,k=slice(None),part=1.):
            A0,A1=B[:-1]+n[:-1]*a,B[:-1]+n[:-1]*b; C0,C1=B[1:]+n[1:]*a,B[1:]+n[1:]*b; C0=A0+(C0-A0)*part; C1=A1+(C1-A1)*part; q=np.stack([A0,A1,C1,C0],1)[ok][k]; Q[mt].append(np.concatenate([q,np.full((len(q),4,1),z)],2))
        strip(-29.,-8.6,GZ+.015,'paver'); strip(8.6,14.5,GZ+.015,'paver')
        for a in (-8.6,8.3): strip(a,a+.3,GZ+.12,'curb')
        for o in (-3.7,3.7): strip(o-.075,o+.075,GZ+.012,'road_paint',slice(None,None,2),.55)
        for o in (-7.7,7.7): strip(o-.07,o+.07,GZ+.012,'road_paint')
        for o in (-.2,.2): strip(o-.07,o+.07,GZ+.012,'road_paint_y')
    for mt,L in Q.items():
        q=np.concatenate(L); f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2]<0; q[f]=q[f][:,::-1]; k=np.arange(len(q))*4; m.add(q.reshape(-1,3),np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1).reshape(-1,3),mt)
    return m
def flow(s,poly,names,rng,lanes,gap,z=GZ,tints=None,vr=(9,13)):
    """traffic along a curved line"""
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(poly,axis=0),axis=1))]; A=[];N=[];S=[];T=[]; TI=getattr(imp('vehicles'),'TINTS',[(.02,.02,.02),(.4,.4,.4),(.1,.1,.11),(.6,.6,.6)])
    for o in lanes:
        n=int(L[-1]/gap); u=np.sort(rng.random(n))*L[-1]; v=rng.uniform(*vr)
        for x in u: A.append((o,x,v)); N.append(names[rng.integers(len(names))]); S.append(int(rng.integers(1<<20))); T.append(tuple(TI[rng.integers(len(TI))]))
    A=np.array(A)
    def fn(t):
        sg=np.where(A[:,0]<0,1.,-1.); u=np.mod(A[:,1]+sg*A[:,2]*t,L[-1]-6); P=lambda q:np.c_[np.interp(q,L,poly[:,0]),np.interp(q,L,poly[:,1])]; p=P(u); d=P(u+5)-p; d/=np.linalg.norm(d,axis=1,keepdims=True); p=p+np.c_[-d[:,1],d[:,0]]*A[:,:1]; f=d*sg[:,None]; X=np.zeros((len(A),3,4),F); X[:,0,0]=f[:,1]; X[:,1,0]=-f[:,0]; X[:,0,1]=f[:,0]; X[:,1,1]=f[:,1]; X[:,2,2]=1; X[:,:2,3]=p; X[:,2,3]=z; return X
    s.add_dyn(N,fn,seeds=S,tints=T)
def car_lod():
    c=Mesh(); c.box((0,0,.75),(1.8,4.4,.9),'black'); c.box((0,-.2,1.35),(1.6,2.2,.6),'black'); c.quad((-.8,2.22,.5),(-.45,2.22,.5),(-.45,2.22,.75),(-.8,2.22,.75),'emit_white'); c.quad((.45,2.22,.5),(.8,2.22,.5),(.8,2.22,.75),(.45,2.22,.75),'emit_white'); c.quad((-.45,-2.22,.6),(-.85,-2.22,.6),(-.85,-2.22,.85),(-.45,-2.22,.85),'emit_red'); c.quad((.85,-2.22,.6),(.45,-2.22,.6),(.45,-2.22,.85),(.85,-2.22,.85),'emit_red'); return c
def traffic(s,Ln,cam,rng,maxd=2600,skip=None):
    v=imp('vehicles'); names=[]
    for i,n in enumerate(('sedan','suv','hatch','taxi','van','bus','truck')):
        m=kit('vehicles','lod',n)
        if m is None: m=car_lod()
        m.lights=[]; m.light((0,3.2,.7),(1,.86,.66),130,.25,d=(0,1,-.12),cone=34,rng=26); s.asset('carlod%d'%i,m); names.append('carlod%d'%i)
    pr=np.array([.34,.2,.14,.17,.07,.05,.03]); TI=getattr(v,'TINTS',[(.02,.02,.02),(.4,.4,.4),(.1,.1,.11),(.6,.6,.6)]); A=[];N=[];S=[];Tt=[]
    for p0,p1,w,k in Ln:
        m=(p0+p1)/2; L=np.linalg.norm(p1-p0); d=(p1-p0)/L
        dd=np.abs((cam[:2]-p0)@np.array([-d[1],d[0]])); al=np.clip((cam[:2]-p0)@d,0,L); 
        if np.hypot(dd,np.linalg.norm(cam[:2]-(p0+d*al))*0)>maxd: continue
        big=w>24; lanes=(-9.5,-6.2,-2.9,2.9,6.2,9.5) if big else (-2.3,2.3); gap=30. if big else 85.
        for o in lanes:
            n=int(L/gap*rng.uniform(.5,1.4)); u=np.sort(rng.random(n))*L
            if n: u=np.maximum.accumulate(u+np.arange(n)*0); sp=(rng.uniform(9,13.5) if big else rng.uniform(5,8))
            for x in u: c=rng.choice(7,p=pr); A.append((*p0,*d,L,o,x,sp)); N.append(names[c]); S.append(rng.integers(1<<20)); Tt.append((.75,.42,.05) if c==3 and rng.random()<.7 else tuple(TI[rng.integers(len(TI))]))
    for B in getattr(s,'drive',[]):
        c=B[np.hypot(B[:,0]-cam[0],B[:,1]-cam[1])<3000]; len(c)>20 and flow(s,c,names,rng,(-5.4,-2.,2.,5.4),42.)
    A=np.array(A)
    if len(A)==0: return
    def fn(t):
        sg=np.where(A[:,5]<0,1.,-1.); u=np.mod(A[:,6]+sg*A[:,7]*t,A[:,4]); p=A[:,:2]+A[:,2:4]*u[:,None]+np.c_[-A[:,3],A[:,2]]*A[:,5:6]; f=A[:,2:4]*sg[:,None]; X=np.zeros((len(A),3,4),F); X[:,0,0]=f[:,1]; X[:,1,0]=-f[:,0]; X[:,0,1]=f[:,0]; X[:,1,1]=f[:,1]; X[:,2,2]=1; X[:,:2,3]=p; X[:,2,3]=GZ; return X
    s.add_dyn(names=N,fn=fn,seeds=S,tints=Tt)
FLEET=[('cruise',0,820,-60,3.2,1),('cruise',1,180,70,2.6,-1),('ferry',None,1250,-120,4.2,1),('barge',0,1650,95,1.8,1),('barge',1,-180,-90,1.6,-1),('launch',None,560,-150,6.,1),('cruise',2,2500,40,2.8,1),('ferry',None,-1150,60,4.,-1),('barge',2,3300,-70,1.7,-1),('launch',None,-520,40,5.,-1),('cruise',0,-1900,-30,2.6,1)]
def fleet(s,rng,F_=None):
    """boats follow the river centreline: (type,arg,start arc length offset near origin,lateral,speed,dir)"""
    cl=LY.CL; al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cl,axis=0),axis=1))]; a0=al[np.argmin(np.linalg.norm(cl-[600,20],axis=1))]; LB=dict(cruise=(58,11),ferry=(34,9),barge=(85,11),launch=(12,3.4)); N=[];Q=[]
    for ty,ar,st,la,sp,di in (F_ or FLEET):
        nm=f'boat_{ty}_{ar}'
        if nm not in s.assets:
            m=kit('river',ty,*(() if ar is None else (ar,)))
            if m is None: m=Mesh(); l,b=LB[ty]; m.box((0,0,2),(l,b,4),'metal_white'); m.box((0,0,5.),(l*.7,b*.7,2.4),'demo_office')
            s.asset(nm,m)
        N.append(nm); Q.append((a0-st,la,sp,di,*LB[ty]))
    Q=np.array(Q); s.fleet=Q
    def pos(t):
        u=Q[:,0]+Q[:,3]*Q[:,2]*t; p=np.c_[np.interp(u,al,cl[:,0]),np.interp(u,al,cl[:,1])]; p2=np.c_[np.interp(u+4,al,cl[:,0]),np.interp(u+4,al,cl[:,1])]; d=(p2-p)/np.linalg.norm(p2-p,axis=1,keepdims=True); n=np.c_[-d[:,1],d[:,0]]; return p+n*Q[:,1:2],d*Q[:,3:4]
    def fn(t):
        p,d=pos(t); X=np.zeros((len(Q),3,4),F); X[:,0,0]=d[:,0]; X[:,1,0]=d[:,1]; X[:,0,1]=-d[:,1]; X[:,1,1]=d[:,0]; X[:,2,2]=1; X[:,:2,3]=p; X[:,2,3]=.05*np.sin(t*.9+np.arange(len(Q))*2.1); s.boats=np.c_[p,np.arctan2(d[:,1],d[:,0]),Q[:,2]*1.0,Q[:,4],Q[:,5],np.full(len(Q),1.),np.zeros(len(Q))].astype(F)[:8]; return X
    s.add_dyn(names=N,fn=fn,seeds=[17*i+3 for i in range(len(Q))])
