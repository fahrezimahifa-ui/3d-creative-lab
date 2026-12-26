"""Pedestrians. Implicit clothing along a posed skeleton: signed distance fields -> narrow band surface nets -> projected on the field -> quadric decimation -> analytic normals.
Person faces +y, right hand side = +x, origin on the ground. person / walk_cycle / stride_length / standing / couple / parent_child / umbrella / crowd_far."""
from mesh import *; import mats as MT
from people_k import _vn,_limb,_loft,_skirt,_pass,_edges,_quadrics
M=MT.mat
# ---------------------------------------------------------------- materials
for n,c in dict(black=(.013,.013,.015),charcoal=(.030,.030,.033),navy=(.014,.019,.036),camel=(.25,.150,.072),grey=(.095,.095,.10),wine=(.085,.012,.017),olive=(.045,.046,.026),cream=(.42,.37,.29),brown=(.050,.028,.017)).items():
    M('ppl_wool_'+n,col=c,rough=.93,vary=.22,f0=.035,wet=False); M('ppl_knit_'+n,col=c,rough=.97,vary=.3,f0=.03,wet=False)
for n,c in dict(black=(.012,.012,.014),navy=(.012,.018,.040),olive=(.040,.044,.024),mustard=(.33,.17,.02),orange=(.42,.10,.018),teal=(.012,.085,.090),grey=(.10,.105,.11),wine=(.10,.010,.018)).items(): M('ppl_nylon_'+n,col=c,rough=.42,vary=.25,f0=.045)
M('ppl_denim',col=(.026,.042,.085),rough=.88,vary=.5); M('ppl_denim_dark',col=(.012,.016,.028),rough=.88,vary=.4); M('ppl_denim_light',col=(.085,.13,.21),rough=.88,vary=.5)
M('ppl_cloth_black',col=(.012,.012,.014),rough=.85,vary=.2,wet=False); M('ppl_cloth_grey',col=(.045,.046,.05),rough=.85,vary=.25,wet=False); M('ppl_cloth_tan',col=(.17,.12,.075),rough=.88,vary=.3,wet=False); M('ppl_shirt',col=(.55,.55,.56),rough=.8,wet=False); M('ppl_tights',col=(.012,.010,.011),rough=.6,wet=False)
M('ppl_leather_black',col=(.012,.012,.012),rough=.34,vary=.3); M('ppl_leather_brown',col=(.060,.026,.012),rough=.38,vary=.4); M('ppl_leather_red',col=(.13,.012,.012),rough=.35,vary=.2); M('ppl_leather_tan',col=(.20,.095,.04),rough=.4,vary=.3)
M('ppl_rubber',col=(.018,.018,.018),rough=.7); M('ppl_sole_white',col=(.50,.49,.46),rough=.6,vary=.3); M('ppl_canvas',col=(.30,.29,.27),rough=.85,vary=.3); M('ppl_steel',col=(.40,.41,.42),rough=.3,metal=.95); M('ppl_reflect',col=(.62,.64,.66),rough=.3,f0=.3)
for n,c in dict(a=(.50,.30,.205),b=(.41,.225,.145),c=(.27,.135,.078),d=(.090,.045,.027)).items(): M('ppl_skin_'+n,col=c,rough=.48,f0=.035,wet=False); M('ppl_lip_'+n,col=(c[0]*.80,c[1]*.56,c[2]*.58),rough=.4,wet=False)
for n,c in dict(black=(.0075,.0068,.0068),brown=(.026,.013,.007),dark=(.013,.008,.006),blond=(.20,.115,.045),grey=(.20,.20,.205),red=(.085,.022,.008)).items(): M('ppl_hair_'+n,col=c,rough=.42,f0=.055,wet=False)
M('ppl_eye',col=(.42,.40,.38),rough=.15,wet=False); M('ppl_iris',col=(.018,.011,.007),rough=.1,wet=False)
M('ppl_umb_black',col=(.010,.010,.012),rough=.33,f0=.05); M('ppl_umb_navy',col=(.010,.014,.030),rough=.33,f0=.05); M('ppl_umb_red',col=(.15,.008,.013),rough=.36,f0=.05); M('ppl_umb_clear',type='glass',col=(.86,.90,.91),f0=.055,vary=.02); M('ppl_umb_clear_rim',col=(.55,.57,.58),rough=.4)
M('ppl_phone',type='emit',ecol=(.72,.86,1.12),emit=2.2,wet=False)
# ---------------------------------------------------------------- field kernels (numba)
_LAT=np.random.default_rng(7).random((32,32,32)).astype(np.float32)
def vn(Q): return _vn(np.asarray(Q,np.float32),_LAT)
_LO=[False]
def ridge(Q):
    if _LO[0]: return np.float32(.55)
    a=2*vn(Q)-1; return 1.05-np.sqrt(a*a+.018)          # 0..1, sharp crests at 1
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def gs(x): return np.exp(-np.minimum(x*x,30))
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nrm(v): v=np.asarray(v,float); return v/max(1e-9,np.linalg.norm(v))
def rc(P,a,b,ra,rb):
    a=np.asarray(a,np.float32);ab=np.asarray(b,np.float32)-a; t=np.clip((P-a)@ab/max(1e-9,float(ab@ab)),0,1); return np.linalg.norm(P-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t)
def ell(P,c,r,R=None):
    q=P-np.asarray(c,np.float32); q=q if R is None else q@np.asarray(R,np.float32); r=np.asarray(r,np.float32); k0=np.linalg.norm(q/r,axis=1); return k0*(k0-1)/np.maximum(np.linalg.norm(q/r/r,axis=1),1e-6)
def rbox(P,c,h,r,R=None):
    q=P-np.asarray(c,np.float32); q=q if R is None else q@np.asarray(R,np.float32); q=np.abs(q)-(np.asarray(h,np.float32)-r); return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def rot(rx=0,ry=0,rz=0): return xform(rx=np.radians(rx),ry=np.radians(ry),rz=np.radians(rz))[:3,:3]
def limbcurve(a,b,c,rad,round_=.30,n=5):
    """smooth 2-bone curve; rad: list of (fraction 0..1 with joint b at .5, radius) -> C,R,S,s_joint"""
    a,b,c=[np.asarray(q,float) for q in(a,b,c)]; p=b+(a-b)*round_; q=b+(c-b)*round_; t=np.linspace(0,1,n+2)[:,None]; bz=(1-t)**2*p+2*t*(1-t)*b+t*t*q; f=lambda u,v,k:u+(v-u)*np.linspace(0,1,k)[:,None]
    C=np.r_[f(a,p,5)[:-1],bz,f(q,c,5)[1:]]; fr=np.r_[np.linspace(0,.5*(1-round_),5)[:-1],np.linspace(.5*(1-round_),.5*(1+round_),n+2),np.linspace(.5*(1+round_),1,5)[1:]]; S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    rad=np.array(rad); return C.astype(np.float32),np.interp(fr,rad[:,0],rad[:,1]).astype(np.float32),S.astype(np.float32),float(np.interp(.5,fr,S))
# ---------------------------------------------------------------- polygoniser
_CO=np.array([(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]); _ED=[(a,b) for a in range(8) for b in range(a+1,8) if np.abs(_CO[a]-_CO[b]).sum()==1]
def grad(f,v,e):
    g=0
    for k in((1,-1,-1),(-1,-1,1),(-1,1,-1),(1,1,1)): k=np.array(k,np.float32); g=g+f(v+k*np.float32(e*.6))[:,None]*k
    return (g/(4*.6*e)).astype(np.float32)
def poly(f,lo,hi,h,target=None,co=4,en=None):
    """field f(P (N,3) float32)->distance. returns v,n,t"""
    lo=np.asarray(lo,float);hi=np.asarray(hi,float); n=np.maximum(np.ceil((hi-lo)/(h*co)).astype(int),1); nf=n*co+1; H=h*co
    I=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3); dc=f((lo+(I+.5)*H).astype(np.float32)).reshape(n); act=np.abs(dc)<H*.95+.012; rep=lambda a:a.repeat(co,0).repeat(co,1).repeat(co,2)
    A=np.zeros(nf,bool); A[:-1,:-1,:-1]=rep(act)
    for ax in range(3): B=np.swapaxes(A,0,ax); B[1:]|=B[:-1].copy()
    V=np.ones(nf,np.float32); V[:-1,:-1,:-1]=rep(np.where(dc<0,-1.,1.).astype(np.float32)); ix=np.argwhere(A); V[A]=f((lo+ix*h).astype(np.float32)); V[0]=V[-1]=1;V[:,0]=V[:,-1]=1;V[:,:,0]=V[:,:,-1]=1
    s=V<0; cnt=sum(s[a:nf[0]-1+a,b:nf[1]-1+b,c:nf[2]-1+c].astype(np.int8) for a,b,c in _CO); cell=np.argwhere((cnt>0)&(cnt<8));
    if len(cell)==0: return np.zeros((0,3),np.float32),np.zeros((0,3),np.float32),np.zeros((0,3),int)
    idx=np.full(nf-1,-1); idx[tuple(cell.T)]=np.arange(len(cell)); cv=np.stack([V[tuple((cell+o).T)] for o in _CO],1); acc=np.zeros((len(cell),3)); c=np.zeros(len(cell))
    for a,b in _ED:
        va,vb=cv[:,a],cv[:,b]; m=(va<0)!=(vb<0); t=np.where(m,va/np.where(m,va-vb,1),0); acc+=(m[:,None])*(_CO[a]+(_CO[b]-_CO[a])*t[:,None]); c+=m
    v=(lo+(cell+acc/c[:,None])*h).astype(np.float32); T=[]
    for ax in range(3):
        u,w=[(1,2),(2,0),(0,1)][ax]; a=np.swapaxes(s,0,ax); df=np.argwhere(np.swapaxes(a[1:]!=a[:-1],0,ax)); df=df[(df[:,u]>0)&(df[:,w]>0)]; ins=s[tuple(df.T)]; q=[]
        for du,dw in((-1,-1),(0,-1),(0,0),(-1,0)): e=df.copy(); e[:,u]+=du;e[:,w]+=dw; q.append(idx[tuple(e.T)])
        q=np.stack(q,1); q=np.where(ins[:,None],q,q[:,::-1]); T+=[q[:,[0,1,2]],q[:,[0,2,3]]]
    t=np.concatenate(T); t=t[(t>=0).all(1)]
    for it in range(3):
        if it==1: # tangential relax
            c_=np.bincount(t.ravel(),minlength=len(v)); s_=np.stack([np.bincount(t.ravel(),v[t[:,[1,2,0]].ravel(),q],len(v)) for q in range(3)],1); v=(v+.5*(s_/np.maximum(c_,1)[:,None]-v)).astype(np.float32)
        g=grad(f,v,h*.35); v=v-np.clip(f(v),-.6*h,.6*h)[:,None]*g/np.maximum((g*g).sum(1),.25)[:,None]
    if target and len(t)>target: v,t=decimate(v,t,int(target))
    g=grad(f,v,en or max(h*.75,.003)); return v,(g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)).astype(np.float32),t
def decimate(v,t,target):
    v=v.astype(np.float64).copy(); t=t.astype(np.int64); Q=_quadrics(v,t)
    for it in range(60):
        nt=len(t)
        if nt<=target: break
        E,X,cost,off,adj=_edges(v,t,Q); lim=max(64,int(len(E)*(.35 if it<45 else 1.))); lim=min(lim,len(E)); order=np.argpartition(cost,lim-1)[:lim]; order=order[np.argsort(cost[order])]
        rem,nt=_pass(v,t,Q,order,E,X,off,adj,target,lim,nt); t=rem[t]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    m=np.zeros(len(v),bool); m[t.ravel()]=True; ix=np.cumsum(m)-1; return v[m].astype(np.float32),ix[t]
# ---------------------------------------------------------------- characters
def _c(**k): d=dict(sex='m',H=1.78,bw=1.,skin='a',hair='short',hc='black',up='coat',hem=.30,um='ppl_wool_charcoal',ease=.016,low='trousers',lm='ppl_cloth_black',shoe='dress',sm='ppl_leather_black',umb='black',bag=None,bagm='ppl_leather_black',scarf=None,belt=False,inner='ppl_shirt',hand='R',lean=3.,sw=1.,collar='notch',vent=True,flare=1.); d.update(k); return d
CAST=[
 _c(H=1.84,bw=1.06,up='coat',hem=.29,um='ppl_wool_black',umb='black',hc='black'),                                                                                              # 0 man, long black overcoat
 _c(sex='f',H=1.69,skin='b',hair='long',hc='brown',um='ppl_wool_camel',hem=.24,belt=True,lm='ppl_denim_dark',inner='ppl_knit_cream',shoe='boot',umb='clear',bag='shoulder',bagm='ppl_leather_brown',flare=1.15),    # 1 woman, belted camel coat
 _c(H=1.79,skin='c',up='parka',hem=.42,um='ppl_nylon_olive',hair='hood',lm='ppl_denim',shoe='sneaker',sm='ppl_canvas',umb=None,arms='pockets',lean=6.,ease=.03),                         # 2 hooded, no umbrella
 _c(sex='f',H=1.63,hair='bun',hc='dark',up='jacket',hem=.50,um='ppl_wool_grey',lm='ppl_denim_dark',inner='ppl_knit_black',shoe='sneaker',sm='ppl_leather_black',umb='black',bag='backpack',bagm='ppl_nylon_black'),  # 3 short coat, backpack
 _c(H=1.76,bw=1.02,skin='b',hair='short',hc='grey',up='coat',hem=.40,um='ppl_wool_navy',lm='ppl_cloth_grey',bag='briefcase',bagm='ppl_leather_brown',umb='black',scarf='ppl_knit_grey'),      # 4 office man, briefcase
 _c(H=1.75,skin='c',up='jacket',hem=.50,um='ppl_nylon_orange',hair='helmet',lm='ppl_cloth_black',shoe='sneaker',sm='ppl_nylon_black',umb=None,bag='courier',collar='stand',bagm='ppl_nylon_teal',ease=.026,lean=8.,vent=False),  # 5 food courier
 _c(sex='f',H=1.72,skin='a',hair='bob',hc='black',um='ppl_wool_wine',hem=.31,low='skirt',inner='ppl_knit_charcoal',shoe='boot',umb='red',bag='tote',bagm='ppl_leather_black',scarf='ppl_knit_black',flare=1.2),        # 6 long coat, tights, boots, red umbrella
 _c(H=1.68,bw=1.14,skin='a',hair='cap',hc='grey',up='coat',hem=.36,um='ppl_wool_brown',lm='ppl_cloth_tan',umb='black',ease=.026,lean=7.,sw=.7,scarf='ppl_knit_wine'),                       # 7 older man, flat cap
 _c(H=1.81,bw=.95,skin='d',hair='beanie',hc='black',up='jacket',hem=.485,um='ppl_denim_dark',lm='ppl_cloth_black',shoe='sneaker',sm='ppl_canvas',umb=None,bag='backpack',bagm='ppl_nylon_grey',inner='ppl_knit_grey',ease=.02,vent=False),  # 8 student, beanie
 _c(sex='f',H=1.66,skin='b',hair='pony',hc='blond',up='puffer',hem=.30,um='ppl_nylon_black',lm='ppl_tights',low='slim',shoe='sneaker',sm='ppl_canvas',umb='navy',ease=.036,vent=False),      # 9 long quilted coat
 _c(H=1.90,bw=1.0,skin='b',hair='short',hc='brown',up='coat',hem=.23,um='ppl_wool_charcoal',lm='ppl_cloth_black',umb='black',scarf='ppl_knit_cream',flare=1.1),                             # 10 very tall, coat to the calf
 _c(sex='f',H=1.61,skin='c',hair='headscarf',hc='black',um='ppl_wool_olive',hem=.20,lm='ppl_cloth_black',shoe='boot',umb='black',bag='shoulder',flare=1.15,scarfc='ppl_knit_cream'),          # 11 headscarf, long coat
 _c(H=1.74,bw=1.05,skin='a',hair='short',hc='dark',up='puffer',hem=.47,um='ppl_nylon_navy',lm='ppl_denim',shoe='sneaker',sm='ppl_leather_brown',umb='clear',ease=.034,vent=False),           # 12 short down jacket
 _c(sex='f',H=1.75,skin='d',hair='bun',hc='black',um='ppl_wool_cream',hem=.27,lm='ppl_cloth_black',shoe='boot',umb='black',bag='tote',belt=True,inner='ppl_knit_charcoal',flare=1.2),                                  # 13 cream coat
]
def _char(seed):
    seed=int(seed); C=dict(CAST[seed%len(CAST)]); C['seed']=seed
    if seed>=len(CAST):
        r=np.random.default_rng(seed); C['H']=float(np.clip(C['H']+r.normal(0,.035),1.55,1.92)); C['bw']*=r.uniform(.95,1.07); C['skin']=r.choice(list('aabbcd')); C['hc']=r.choice(['black','black','dark','brown','grey','blond'])
        if C['up']=='coat': C['um']='ppl_wool_'+r.choice(['black','charcoal','navy','grey','camel','brown','olive','black','charcoal']); C['hem']+=r.uniform(-.03,.05)
        else: C['um']='ppl_nylon_'+r.choice(['black','navy','olive','grey','wine','black']) if C['bag']!='courier' else 'ppl_nylon_'+r.choice(['orange','mustard'])
        if C['umb'] in('black','navy','clear'): C['umb']=r.choice(['black','black','black','navy','clear'])
        if C['hair'] in('short','cap'): C['hair']=r.choice(['short','short','cap','beanie'])
        elif C['sex']=='f' and C['hair']!='headscarf': C['hair']=r.choice(['long','bob','bun','pony'])
    return C
def _child(seed): C=_c(sex='c',H=1.14,bw=.98,skin='a',hair='hood',hc='brown',up='parka',hem=.40,um='ppl_nylon_mustard',lm='ppl_denim',shoe='sneaker',sm='ppl_leather_red',umb=None,ease=.026,vent=False); C['seed']=seed; return C
# ---------------------------------------------------------------- skeleton
def _dims(C):
    H=C['H']; f=C['sex']; k=H/1.78
    return dict(k=k,shw=(.097 if f=='m' else .090 if f=='f' else .092)*H*C['bw']**.5,hipw=.050*H,ua=.172*H,fa=.150*H,th=.243*H,sh=.243*H,ha=.046*H,fs=k*(1. if f!='f' else .92),hs=(H/1.78)**.42*(1. if f=='m' else .955 if f=='f' else 1.0))
def ik(a,c,l1,l2,pole):
    a=np.asarray(a,float);c=np.asarray(c,float); d=c-a; L=np.linalg.norm(d); mx=(l1+l2)*.9985
    if L>mx: c=a+d*mx/L; d=c-a; L=mx
    u=d/L; x=(l1*l1-l2*l2+L*L)/(2*L); y=np.sqrt(max(0,l1*l1-x*x)); p=np.asarray(pole,float); p=nrm(p-u*(p@u)); return a+u*x+p*y,c
def _stride(C): return C.get('S') or {'m':.80,'f':.77,'c':.86}[C['sex']]*C['H']*C['sw']**.5
_PU=np.array([0,.03,.07,.12,.33,.42,.50,.57,.62,.66,.74,.82,.90,.96,1.]); _PV=np.array([21,12,1.5,0,0,-5,-20,-45,-62,-64,-42,-12,10,20,21.])
def _pchip(x): from scipy.interpolate import PchipInterpolator as Q; global _PC; _PC=globals().get('_PC') or Q(_PU,_PV); return float(_PC(x))
def _foot(C,D,u):
    """ankle (y,z), pitch deg (toes up +), toe bend for foot phase u"""
    S=_stride(C); ha=D['ha']; hy=-.062*D['fs']; by=.125*D['fs']; Y0=.262*S; sc=np.sqrt(S/(.8*C['H']))
    def st(u):
        p=_pchip(min(u,1.) if u>=0 else u+1)*sc; a=np.radians(p); g=Y0-S*u; pv=hy if p>0 else by; ry,rz=-pv,ha; return np.array([g+pv+ry*np.cos(a)-rz*np.sin(a),ry*np.sin(a)+rz*np.cos(a)]),p
    if u<=.62: a,p=st(u); return a,p,max(0,-p)*sstep(0,8,-p)
    e=1e-3; P0,_=st(.62); V0=(P0-st(.62-e)[0])/e; a1=np.radians(_pchip(1.)*sc); P1=st(0.)[0]; V1=np.array([-S*.7,-.35*C['H']]); T=.38; t=(u-.62)/T; h=[2*t**3-3*t*t+1,t**3-2*t*t+t,-2*t**3+3*t*t,t**3-t*t]; q=h[0]*P0+h[1]*T*V0*np.array([.8,.55])+h[2]*P1+h[3]*T*V1; p=_pchip(u)*sc; q[1]+=.018*C['H']*np.sin(np.pi*t)**2
    a=np.radians(p); low=min(ha*np.cos(a)-(-hy)*np.sin(a)*1.,ha*np.cos(a)+.20*D['fs']*np.sin(a)*(.62 if p<0 else 0)); q[1]=max(q[1],low+.006); return q,p,max(0,-p)*(1-sstep(0,.45,t))
def _assemble(C,D,P,Rp,Rc,Rh,feet,arms,raise_=(0,0)):
    """arms: per side (R,L) dict(fk=(flex,abd,elbow)) or dict(ik=wrist,pole=..), + hand frame f,p,th,curl"""
    H=C['H'];k=D['k'];P=np.asarray(P,float); J=dict(P=P,Rp=Rp,Rc=Rc,Rh=Rh); w=P+Rp@np.array([0,0,.115*H]); Nb=w+Rc@np.array([0,-.012*k,.215*H]); J['w']=w;J['Nb']=Nb; J['Hc']=Nb+Rh@np.array([0,.030,.0])*k+Rh@np.array([0,0,1.])*(.404-.330)*H*1.0+np.array([0,0,0.]); J['Hc'][2]+=(1-D['hs'])*.02
    J['hip'],J['knee'],J['ank'],J['Rf'],J['tb'],J['sho'],J['elb'],J['wri'],J['hf']=[],[],[],[],[],[],[],[],[]
    for i,s in enumerate((1,-1)):
        a,Rf,tb,pole=feet[i]; hp=P+Rp@np.array([s*D['hipw'],0,0]); kn,an=ik(hp,a,D['th'],D['sh'],pole); J['hip'].append(hp);J['knee'].append(kn);J['ank'].append(an);J['Rf'].append(Rf);J['tb'].append(tb)
        sh=w+Rc@np.array([s*D['shw'],-.004*k,.160*H+raise_[i]]); A=arms[i]
        if 'fk' in A: fl,ab,el=np.radians(A['fk']); d=np.array([s*np.sin(ab),np.sin(fl)*np.cos(ab),-np.cos(fl)*np.cos(ab)]); e=sh+Rc@d*D['ua']; f2=fl+el; d2=np.array([s*np.sin(ab)*.35-s*.10*np.sin(el),np.sin(f2),-np.cos(f2)]); d2=Rc@nrm(d2); wr=e+d2*D['fa']; hf=dict(f=nrm(d2+np.array([-s*.08,.06,-.05])),p=np.array([-s*1.,.0,0]),curl=A.get('curl',26))
        else: e,wr=ik(sh,A['ik'],D['ua'],D['fa'],A['pole']); hf=dict(f=nrm(A.get('f',wr-e)),p=nrm(A.get('p',(-s,0,0))),curl=A.get('curl',30))
        p=hf['p']-hf['f']*(hf['p']@hf['f']); hf['p']=nrm(p); t=np.cross(hf['f'],hf['p'])*s; hf['th']=t*A.get('ts',1); hf['hide']=A.get('hide',False); J['sho'].append(sh);J['elb'].append(e);J['wri'].append(wr);J['hf'].append(hf)
    return J
def _walk(C,phase,umb,over=None):
    """walking pose. phase 0 = right heel strike"""
    D=_dims(C);H=C['H'];S=_stride(C);q=S/(.8*H); ph=float(phase)%1.; w=2*np.pi; am=.016*H*q*q; lat=.012*H
    if 'zb' not in C:
        z=[]
        for f in np.linspace(0,.5,26):
            for u,side in((f,1),((f+.5)%1,-1)):
                if u<.60: a,_,_=_foot(C,D,u); hy=np.sin(np.radians(6*np.cos(w*f)))*D['hipw']*side+.006; L=(D['th']+D['sh'])*(.994 if u<.45 else .985); z.append(a[1]+np.sqrt(max(0,L*L-(a[0]-hy)**2))-am*np.cos(2*w*(f-.30)))
        C['zb']=min(z)
    P=np.array([lat*np.cos(w*(ph-.31)),.006,C['zb']+am*np.cos(2*w*(ph-.30))]); c0=np.cos(w*ph); Rp=rot(-C['lean']*.5,-3.5*q*np.cos(w*(ph-.15)),6.5*q*c0); Rc=rot(-C['lean'],1.5*np.cos(w*(ph-.15)),-5.5*q*c0); Rh=rot(-6-C['lean']*.3,0,1.*c0+C.get('look',0))
    feet=[]
    for s,u in((1,ph),(-1,(ph+.5)%1)): a,p,tb=_foot(C,D,u); to=np.radians(6); feet.append((np.array([s*.045*H*.62,a[0],a[1]]),rot(0,0,-s*6)@rot(p),tb,np.array([s*.10,1,0])))
    arms=[]
    for s,c in((1,-c0),(-1,c0)): sw=17*q*C.get('asw',1.); arms.append(dict(fk=(1+sw*c-C['lean']*.6,8 if C['up']!='puffer' else 13,12+13*(.5+.5*c)),curl=40))
    G=None; rs=[0,0]; hd=0 if C['hand']=='R' else 1
    base=dict(P=P,Rp=Rp,Rc=Rc,D=D)
    wp=P+Rp@np.array([0,0,.115*H]); loc=lambda v:wp+Rc@(np.array(v)*np.array([1,1,1.]))
    if umb:
        s=1-2*hd; g=np.array([s*.105*H,.135*H,.700*H]); g=g+np.array([P[0]*.7,.004*np.sin(w*ph*2),(P[2]-C['zb'])*.8]); ap=np.array([s*.022*H+P[0]*.8,.050*H,1.165*H+(P[2]-C['zb'])*.6]) if 'apex' not in C else np.asarray(C['apex'],float); U=nrm(ap-g); G=(g,U,ap); f=nrm(np.array([-s*.45,1,.25])); p=np.array([-s*1.,-.35,0]); p=nrm(p-U*(p@U)); f=nrm(f-U*(f@U)-p*(f@p)*.6); arms[hd]=dict(ik=g-f*.070-p*.030,pole=(s*.62,-.55,-.6),f=f,p=p,curl=78); rs[hd]=.010*H
    elif C.get('arms')=='pockets':
        for i,s in((0,1),(1,-1)): arms[i]=dict(ik=wp+Rc@np.array([s*.125*H*.98,.052*H,-.105*H]),pole=(s*.55,-1,0),curl=30,hide=True)
    b=1-hd
    if C['bag'] in('briefcase',) : sgn=1-2*b; arms[b]['fk']=(1+5*q*(-c0 if b==0 else c0),7,9); arms[b]['curl']=80
    if C['bag']=='shoulder' and umb: sgn=1-2*b
    if over: over(arms,rs,loc,P,H)
    J=_assemble(C,D,P,Rp,Rc,Rh,feet,arms,rs); J['G']=G; J['ph']=ph; J['walk']=q; return D,J
# ---------------------------------------------------------------- body section tables (z above hip centre at H=1.78, half width, front, back)
_BM=np.array([(-.16,.150,.095,.110),(-.08,.168,.105,.126),(0,.174,.110,.134),(.09,.163,.112,.112),(.19,.152,.115,.100),(.30,.164,.122,.112),(.40,.176,.122,.122),(.47,.168,.104,.118),(.52,.130,.080,.100),(.565,.082,.062,.080),(.61,.058,.056,.062)])
_BF=np.array([(-.16,.152,.092,.112),(-.08,.172,.100,.132),(0,.176,.104,.138),(.09,.156,.102,.110),(.19,.126,.098,.088),(.30,.140,.118,.098),(.38,.150,.128,.106),(.46,.142,.096,.104),(.52,.108,.070,.088),(.565,.066,.054,.070),(.61,.050,.048,.055)])
def _torso(C,D,J,ease,z0=-.10,z1=.61,straight=0.,fr=1.):
    """station arrays for _loft along pelvis->waist->neck base"""
    k=D['k'];H=C['H']; T=(_BF if C['sex']=='f' else _BM).copy();
    if C['sex']=='c': T[:,1:]*=1.10
    if straight: T[:,1]=np.maximum(T[:,1],lerp_(T[:,1],np.where(T[:,0]<.42,.168 if C['sex']!='f' else .152,0),straight)); T[:,2]=np.maximum(T[:,2],np.where(T[:,0]<.40,.118*straight,0)); T[:,3]=np.maximum(T[:,3],np.where(T[:,0]<.40,.116*straight,0))
    K=44; z=np.linspace(z0,z1,K); f=lambda j:np.interp(z,T[:,0],T[:,j]); sm=lambda a:np.convolve(np.r_[a[:1],a[:1],a,a[-1:],a[-1:]],[.1,.2,.4,.2,.1],'valid')
    e=ease*(1-.55*sstep(.47,.60,z)); bw=C['bw']; A=(sm(f(1))*bw+e)*k; BF=(sm(f(2))*bw**1.3+e)*k; BB=(sm(f(3))*bw**1.1+e)*k; zz=z*k; zw=.115*H; up=np.array([0,0,1.]); C_=np.where((zz<zw)[:,None],J['P']+zz[:,None]*(J['Rp']@up),J['w']+(zz-zw)[:,None]*(J['Rc']@up)); C_=C_-(sstep(.40,.61,z)*.016*k)[:,None]*(J['Rc']@np.array([0,1.,0]))
    b=sstep(.05,.36,z)[:,None]; X=J['Rp'][:,0]*(1-b)+J['Rc'][:,0]*b; Y=J['Rp'][:,1]*(1-b)+J['Rc'][:,1]*b; C_=np.stack([sm(C_[:,i]) if 0 else C_[:,i] for i in range(3)],1); a=[q.astype(np.float32) for q in(C_,X,Y,A,BF,BB)]; return a,float((z1-z0)*k)
def lerp_(a,b,t): return a+(b-a)*t
def _legz(J,i,z):
    h,kn,a=J['hip'][i],J['knee'][i],J['ank'][i]; z=np.asarray(z); t=np.clip((h[2]-z)/max(1e-3,h[2]-kn[2]),None,1); u=np.clip((kn[2]-z)/max(1e-3,kn[2]-a[2]),0,1.2); return np.where((z>kn[2])[:,None],h+(kn-h)*t[:,None],kn+(a-kn)*u[:,None])
def _skirtf(C,D,J,zh,ztop,ease,flare,seed,amp=1.,rthigh=.088):
    k=D['k'];K=40; z=np.linspace(zh-.03,ztop,K); y0=J['P'][1]; L=[_legz(J,i,z)[:,:2].copy() for i in(0,1)]
    for l in L: l[:,1]=y0+np.tanh((l[:,1]-y0)/(.30*k))*.30*k*.97
    t=np.clip((J['P'][2]-z)/max(.05,J['P'][2]-zh),0,1); r=(rthigh*(1-.22*t)+ease+.006*t)*k*C['bw']**.7; m=.5*(L[0]+L[1]); T=(_BF if C['sex']=='f' else _BM); zr=(z-J['P'][2])/k; a=np.interp(zr,T[:,0],T[:,1])*C['bw']+ease; bf=np.interp(zr,T[:,0],T[:,2])*C['bw']+ease; bb=np.interp(zr,T[:,0],T[:,3])*C['bw']+ease; fl=(flare-1)*.16*t
    a=np.maximum(a,.168+ease)*(1-.05*t)+fl; bf=np.maximum(bf,.10+ease)+fl; bb=np.maximum(bb,(.118+.022*sstep(.09,-.03,zr))+ease)*(1-.05*t)+fl; cy=lerp_(J['P'][1],m[:,1],.75*t); cx=lerp_(J['P'][0],m[:,0],.5*t); E=np.stack([cx,cy,a*k,bf*k,bb*k],1).astype(np.float32); L=[l.astype(np.float32) for l in L]; r=r.astype(np.float32); z0=float(z[0]);dz=float(z[1]-z[0]); rg=np.random.default_rng(seed+99); N=np.arange(3,12); A=rg.uniform(.4,1.,len(N))/N**.35; ph=rg.uniform(0,6.28,len(N)); tw=rg.uniform(-1.6,1.6,len(N)); pc=J.get('ph',0)*2*np.pi
    def f(P):
        d,th=_skirt(P,z0,dz,L[0],L[1],r,E,.05*k); u=np.clip((ztop-P[:,2])/(ztop-zh),0,1); s=0
        for n,a_,p,w in zip(N,A,ph,tw): s=s+a_*np.sin(n*th+p+w*u+.35*np.sin(pc+p))
        s=s/2.2; s=np.sign(s)*np.abs(s)**.8; return d-amp*(.0020+.0170*u**1.3)*k*s,th
    return f
def _flapstep(x,w=.009): return sstep(-w,w,x)
class Part:
    def __init__(s,f,lo,hi,h,tri,mat,name='',mf=None,en=None): s.f,s.lo,s.hi,s.h,s.tri,s.mat,s.name,s.mf,s.en=f,np.asarray(lo,float),np.asarray(hi,float),h,tri,mat,name,mf,en
def _bb(pts,pad): p=np.asarray(pts,float); return p.min(0)-pad,p.max(0)+pad
def _sleeve(C,D,J,i,ease,rs=1.,puff=0.,seed=0):
    k=D['k']*(1. if C['sex']!='c' else 1.12); s=1-2*i; b=C['bw']*(1. if C['sex']=='m' else .90 if C['sex']=='f' else .95); a,e,w=J['sho'][i],J['elb'][i],J['wri'][i]; wd=nrm(w-e); r=lambda q:(q*b+ease*.8)*k*rs
    C_,R,S,sj=limbcurve(a,e,w+wd*.012*k,[(0,r(.060)),(.12,r(.060)),(.30,r(.053)),(.47,r(.049)),(.55,r(.050)),(.70,r(.046)),(.9,r(.040)),(1.,r(.041))]); bend=1-float(nrm(e-a)@wd); inn=nrm(nrm(a-e)+wd+1e-6*np.array([1.,0,0])) if bend>.01 else np.array([0,1.,0]); L=S[-1]; ax=nrm(w-a); rf=nrm(np.cross(ax,(1.,.2,.1))); r2=np.cross(ax,rf); o=seed*3.7+i*11.; cut=w+wd*.006*k; am=min(1.,.25+bend*1.1); inn=inn.astype(np.float32)
    def f(P):
        d,q,N=_limb(P,C_,R,S); u=N@rf.astype(np.float32); v=N@r2.astype(np.float32); wi=np.clip(.5+.6*(N@inn),0,1); g=gs((q-sj)/(.075*k))
        fo=(np.abs(np.sin(q/(.031*k)*np.pi+1.8*u+2.5*vn(np.stack([u*1.2+o,v*1.2,q*14],1))))**.7-.55); dd=-g*(.15+.85*wi)*am*.0085*k*fo
        tw=np.stack([u*1.5+o+q*7,v*1.5-q*6,q*9+o],1); dd-=(ridge(tw)-.55)*.0098*k*(.6+.4*am); dd-=(ridge(tw*2.1+9)-.55)*.0038*k
        if puff: dd=dd*.35-(np.abs(np.sin(q/puff*np.pi))**.55-.62)*.017*k-(vn(np.stack([u*5+o,v*5,q*30],1))-.5)*.004
        d=d+dd; ex=(P-cut.astype(np.float32))@wd.astype(np.float32); d2=smax(d,ex,.004)
        if _LO[0]: return d2
        cav=np.maximum(d+.018*k,-ex-.026*k); return smax(d2,-cav,.003)
    return f,C_
def _legrad(C):
    b=C['bw']**.8
    if C['low']=='trousers': wide=C.get('wide',1. if C['shoe']!='boot' else .88); return [(0,.086*b),(.2,.085*b),(.38,.071*b),(.5,.062*b),(.62,.060*b),(.8,.054*wide),(1.,.058*wide)]
    return [(0,.080),(.2,.078),(.4,.057),(.5,.050),(.62,.054),(.75,.050),(.9,.037),(1.,.034)]
def _legenv(C,D,J,pad):
    k=D['k']; L=[limbcurve(J['hip'][i],J['knee'][i],J['ank'][i],[(q,(r+pad)*k) for q,r in _legrad(C)],.26)[:3] for i in(0,1)]; gl=[(J['P']+J['Rp']@np.array([s*.076*k,-.058*k,-.045*k])).astype(np.float32) for s in(1,-1)]; p2=pad-(.009 if C['hem']<.47 else -.004); g=(.085+p2)*k,(.078+p2)*k,(.100+p2)*k
    def f(P): return smin(np.minimum(_limb(P,*L[0])[0],_limb(P,*L[1])[0]),np.minimum(ell(P,gl[0],g),ell(P,gl[1],g)),.03*k)
    return f
def _upper(C,D,J):
    """coat / jacket / parka / puffer body incl. sleeves, collar step, vent, front opening. -> field, parts, hem z"""
    H=C['H'];k=D['k'];ki=C['up'];ez=C['ease'];sd=C['seed']; P0=J['P']; hem=C['hem']*H; long_=hem<.47*H; belt=C['belt']; ta,TL=_torso(C,D,J,ez,-.09,.61,straight=0. if belt or C['sex']=='f' and ki=='coat' else .75)
    z0=-.09; sl=[_sleeve(C,D,J,i,ez,1.10 if ki=='puffer' else 1.,.062*k if ki=='puffer' else 0.,sd) for i in(0,1)]; nk=J['Nb']; Rc=J['Rc'];X=Rc[:,0].astype(np.float32);Y=Rc[:,1].astype(np.float32);Z=Rc[:,2].astype(np.float32); sh=[(nk+Rc@np.array([(1-2*i)*.062*k,.000,-.018*k]),J['sho'][i]+Rc@np.array([-(1-2*i)*.012*k,0,-.006*k])) for i in(0,1)]
    b=C['bw']; rsh=(.049*b+ez*.8)*k,(.0555*b+ez*.7)*k*(1. if C['sex']=='m' else .92); env=_legenv(C,D,J,.013); sk=_skirtf(C,D,J,hem,P0[2]+.13*k,ez,C['flare'],sd,1. if ki=='coat' else .55) if long_ else None; Rp=J['Rp']; wl=(J['w']+.02*k*Rc[:,2]).astype(np.float32); puf=.092*k if ki=='puffer' else 0
    wrapR=1. if C['sex']!='f' else -1.; zv=C.get('zv',.30)*k  # lapel break above hip
    def f(P,raw=False):
        d,t,th=_loft(P,*ta,TL,.06*k,.05*k); zr=t+z0*k; q=(P-wl)@Rc.astype(np.float32); x,y,zq=q[:,0],q[:,1],q[:,2]; back=y<0
        n=np.stack([np.cos(th)*2.6+sd*1.7,np.sin(th)*2.6,zr*5.5/k+sd],1); fa=1.35 if ki!='puffer' else 1.; dd=-(ridge(n)-.55)*.0085*fa*k-(ridge(n*np.array([2.2,2.2,1.6],np.float32)+5)-.55)*.0045*fa*k; dg=np.stack([np.cos(th)*2.2+zr*5/k,np.sin(th)*2.2-sd,zr*3/k-np.cos(th)*3],1); dd-=(ridge(dg)-.55)*.0060*fa*k*sstep(.12*k,.30*k,zr)
        wz=gs((zr-.19*k)/(.07*k)); dd-=1.25*wz*(ridge(np.stack([np.cos(th)*1.6+3,np.sin(th)*1.6+sd,zr*26/k+np.sin(th*2+sd)*.8],1))-.5)*.0085*k
        if puf: dd=dd*.35-(np.abs(np.sin(zr/puf*np.pi+.12*np.sin(th*3)))**.5-.65)*.022*k-(vn(np.stack([np.cos(th)*9,np.sin(th)*9,zr*22/k],1))-.5)*.007*k
        if belt: dd+=gs((zr-.165*k)/(.030*k))*.012*k
        d=d+dd
        for i in(0,1): d=smin(d,rc(P,*sh[i],*rsh),.045*k)
        if sk is not None:
            ds,ts=sk(P); g=sstep(P0[2]+.15*k,P0[2]-.08*k,P[:,2]); of=np.clip((P[:,2]-P0[2]+.05*k)/(.15*k),0,2); d=smin(d,ds+.055*k*of*of,.06*k)
            if puf: d=d-(np.abs(np.sin(P[:,2]/puf*np.pi+.12*np.sin(ts*3)))**.5-.65)*.020*k*g
        zq2=P[:,2]-P0[2]; d=smin(d,env(P)+.10*np.clip((zq2-.02*k)/(.15*k),0,2)**2,.016*k)
        if raw==2: return d
        for i in(0,1): d=smin(d,sl[i][0](P),.030*k)
        zc=P[:,2]-hem
        if C['vent'] and long_: vz=sstep(.36*H-.0,.30*H,zc+0.*zc)*0+sstep(.24*H,.22*H,zc); xx=P[:,0]-P0[0]; bk=P[:,1]<P0[1]-.02; d=d-np.where(bk,vz*_flapstep(xx)*sstep(.11*k,.05*k,xx)*.0085*k,0); d=d+np.where(bk,gs(xx/(.011))*.0026*k*(1+vz),0)
        elif not puf: d=d+np.where(back,gs(x/.011)*.0022*k,0)
        fx=wrapR*x-.018*k; fr=(y>0)&(np.abs(x)<.16*k); d=d-np.where(fr,_flapstep(fx)*sstep(.12*k,.05*k,fx)*.0075*k,0)   # overlapping front
        if C['collar']=='notch' and ki in('coat','jacket') and C['hair']!='headscarf' and not raw:   # V opening shows shirt / scarf
            hv=zq+(.115*H+.02*k)-zv; wv=np.clip(hv,0,None)*.30; ve=np.maximum(np.abs(x)-wv,-y); ve=np.maximum(ve,-(d+.036*k)); d=smax(d,-ve,.006)
        if long_: zc=zc-.012*k*np.sin(2*np.arctan2(P[:,1]-P0[1],P[:,0]-P0[0])+sd)*0
        else: zc=(P-(P0+Rp@np.array([0,0,hem-.531*H])).astype(np.float32))@Rp[:,2].astype(np.float32)
        hc=np.where(sl_far(P,J,k),-1.,-zc); d2=smax(d,hc,.006)
        if _LO[0]: return d2
        cav=np.maximum(d+.021*k,zc-.07*k); cav=np.where(sl_far(P,J,k),1.,cav); return smax(d2,-cav,.004)
    pts=np.r_[ta[0],sl[0][1],sl[1][1]]; lo,hi=_bb(pts,.0); pad=.12*k; lo-=pad;hi+=pad
    if long_:
        l=np.r_[_legz(J,0,np.linspace(hem,P0[2],8)),_legz(J,1,np.linspace(hem,P0[2],8))]; lo=np.minimum(lo,l.min(0)-.17*k);hi=np.maximum(hi,l.max(0)+.17*k); lo[2]=hem-.02
    else: lo[2]=min(lo[2],hem-.06); lo[:2]=np.minimum(lo[:2],P0[:2]-.27*k);hi[:2]=np.maximum(hi[:2],P0[:2]+.27*k)
    hi[2]=nk[2]+.10*k; return f,lo,hi,hem
def sl_far(P,J,k):
    """points that belong to hands/forearms hanging below the hem of a short jacket"""
    o=np.zeros(len(P),bool)
    for i in(0,1):
        a=J['elb'][i].astype(np.float32);b=J['wri'][i].astype(np.float32);ab=b-a;t=np.clip((P-a)@ab/float(ab@ab),0,1.1); o|=np.linalg.norm(P-a-t[:,None]*ab,axis=1)<.072*k
    return o
def _collar(C,D,J,kind):
    k=D['k'];Rc=J['Rc'];N=J['Nb']; b=.066 if C['sex']=='m' else .058
    if C['sex']=='c': b=.070
    def f(P):
        q=(P-N.astype(np.float32))@Rc.astype(np.float32)/k; x,y,z=q[:,0],q[:,1]-.012,q[:,2]; z=z+y*.42; a=np.arctan2(x,-y)  # 0 = back
        if kind=='notch':   # folded collar: cone falling outwards, points in front
            r=np.hypot(x,y*.92); zt=.040; w=np.clip((zt-z)/.070,0,1); rr=b+.008+w*(.050 if C['hair'] not in('long','bob') else .026); d=np.abs(r-rr)*.86-.0095; bot=-.026-.020*sstep(1.2,2.3,np.abs(a)); d=smax(d,smax(z-zt,bot-z,.004),.005); d=np.maximum(d,(np.abs(a)-2.35)*.07)
        else:               # stand collar, zipped
            r=np.hypot(x,y*.92); z=z-y*.20; d=np.abs(r-(b+.022+np.clip(z,0,.1)*.10))-.0115; d=smax(d,smax(z-.078,-.035-z,.006),.010); d=np.maximum(d,(np.abs(a)-3.02)*.07)
        return (d-(ridge(q*22+C['seed'])-.5)*.003)*k
    return Part(f,N-.17*k,N+.17*k,.0080*k,1100,C['um'],'collar')
def _inner(C,D,J):
    ta,TL=_torso(C,D,J,-.004,.20,.61); N=J['Nb'];Rc=J['Rc'];k=D['k']
    def f(P): d,t,th=_loft(P,*ta,TL,.03,.03); r=rc(P,N,N+Rc@np.array([0,.012,.055])*k,.062*k,.056*k); q=(P-N.astype(np.float32))@Rc.astype(np.float32); return smax(smin(d,r,.02),.02*k-q[:,1]-.0*k,.01)
    c=N-Rc[:,2]*.12*k; return Part(f,c-np.array([.14,.05,.17])*k,c+np.array([.14,.20,.20])*k,.013*k,500,C['inner'],'inner')
def _scarf(C,D,J,mat):
    k=D['k'];Rc=J['Rc'];N=J['Nb'];sd=C['seed']; a=np.linspace(0,2*np.pi,17); r1=np.stack([.078*np.sin(a),.012-.080*np.cos(a),.020-.020*np.cos(a)*-1-.012*np.sin(a*1.)],1); r2=np.stack([.082*np.sin(a+.5),.016-.084*np.cos(a+.5),.052+.012*np.cos(a)],1); tl=np.array([(.045,.085,.03),(.055,.128,-.05),(.052,.160,-.14),(.050,.172,-.24),(.048,.170,-.33)]); g=lambda q:(N+(q*k)@Rc.T).astype(np.float32); c1,c2,c3=g(r1),g(r2),g(tl); ls=lambda c:np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))].astype(np.float32); o=lambda c,r:np.full(len(c),r*k,np.float32); Y=Rc[:,1].astype(np.float32)
    def f(P):
        d1,s1,n1=_limb(P,c1,o(c1,.027),ls(c1)); d2,s2,n2=_limb(P,c2,o(c2,.025),ls(c2)); w=lambda s,n:-(ridge(np.stack([s*9+sd,n[:,2]*2.2,n[:,1]*1.5],1))-.5)*.011*k; q=P+0; yy=(P-c3[2])@Y; q=P+(yy*.9)[:,None]*0; d3,s3,n3=_limb(P,c3,o(c3,.040),ls(c3)); d3=np.maximum(d3,np.abs(_limb(P,c3,o(c3,0),ls(c3))[2]@Y)*np.maximum(d3+.040*k,0)-.011*k); return smin(smin(d1+w(s1,n1),d2+w(s2,n2),.008*k),d3+w(s3,n3)*.5,.012*k)
    return Part(f,N-np.array([.16,.16,.40])*k,N+np.array([.16,.27,.14])*k,.010*k,1700,mat,'scarf')
def _lower(C,D,J,hem):
    """trousers (one field for both legs) or tights"""
    k=D['k'];H=C['H'];sd=C['seed'];out=[]; ty=C['low']; long_=hem<.47*H; legs=[]; b=C['bw']**.8
    for i in(0,1):
        h,kn,a=J['hip'][i],J['knee'][i],J['ank'][i]; dn=nrm(a-kn); boot=C['shoe']=='boot' and ty!='trousers'
        rad=_legrad(C); e=a+dn*(.030 if ty=='trousers' else .01)*k
        C_,R,S,sj=limbcurve(h,kn,e,[(q,r*k) for q,r in rad],.26); bend=1-float(nrm(kn-h)@dn); inn=nrm(nrm(h-kn)+dn+np.array([0,-1e-3,0])); legs.append((C_,R,S,sj,bend,inn.astype(np.float32),e.astype(np.float32),dn.astype(np.float32),i))
    cuttop=hem+(.105 if long_ else .085)*k; tr=ty=='trousers'; cr=C['lm'].startswith('ppl_cloth'); ta,TL=_torso(C,D,J,.004,-.045,.16); gl=[(J['P']+J['Rp']@np.array([s*.076*k,-.058*k,-.045*k])).astype(np.float32) for s in(1,-1)]
    def leg(P,l):
        C_,R,S,sj,bend,inn,e,dn,i=l; d,q,N=_limb(P,C_,R,S); L=float(S[-1]); u=N[:,0];v=N[:,1]; o=sd*2.3+i*7.
        if tr:
            wi=np.clip(.45+.65*(N@inn),0,1); g=gs((q-sj)/(.085*k)); am=min(1.,.18+bend*1.4); fo=np.abs(np.sin(q/(.036*k)*np.pi+2.2*u+2.2*vn(np.stack([u*1.3+o,v*1.3,q*11],1))))**.7-.5; dd=-g*(.12+.88*wi)*am*.010*k*fo
            st=sstep(L-.20*k,L-.03*k,q); dd-=st*(np.abs(np.sin((L-q)/(.040*k)*np.pi+1.6*v+2.6*vn(np.stack([u*1.2+o,v*1.2+4,q*9],1))))**.6-.55)*.0095*k
            tw=np.stack([u*1.3+o+q*3.5,v*1.3-q*3,q*5.5+o],1); dd-=(ridge(tw)-.55)*.0085*k; dd-=(ridge(tw*2.3+3)-.55)*.003*k
            if cr: dd-=gs(u/.10)*.0045*k*(1-g*.7)   # pressed crease
            d=d+dd
        ex=(P-e)@dn; d2=smax(d,ex,.004);
        if tr and not _LO[0]: d2=smax(d2,-np.maximum(d+.0145*k,-ex-.03*k),.003)
        return d2
    def f(P):
        d=smin(leg(P,legs[0]),leg(P,legs[1]),.012*k)
        if long_: return smax(d,P[:,2]-cuttop,.01)
        t,zr,th=_loft(P,*ta,TL,.075*k,.05*k); t=smin(t,smin(ell(P,gl[0],(.085*k,.078*k,.100*k)),ell(P,gl[1],(.085*k,.078*k,.100*k)),.02*k),.05*k); n=np.stack([np.cos(th)*2+sd,np.sin(th)*2,zr*9],1); return smax(smin(d,t-(ridge(n)-.55)*.008*k,.035*k),P[:,2]-cuttop,.01)
    pts=np.concatenate([l[0] for l in legs]); lo,hi=_bb(pts,.125*k)
    if cuttop: hi[2]=cuttop+.02
    else: hi[2]=J['w'][2]+.02
    lo[2]=max(-.02,min(J['ank'][0][2],J['ank'][1][2])-.07*k); out.append(Part(f,lo,hi,.0125*k,3600 if not long_ else 2600,C['lm'] if ty!='skirt' else 'ppl_tights','legs')); return out
def _shoe(C,D,J,i):
    s=D['fs'];ha=D['ha'];R=J['Rf'][i].astype(np.float32);A=J['ank'][i].astype(np.float32);tb=np.radians(J['tb'][i]);ty=C['shoe']; sg=1-2*i; h0=ha/s
    y=np.array([-.074,-.062,-.04,0,.05,.10,.14,.175,.198,.210]); w=np.array([.012,.027,.034,.034,.036,.045,.045,.036,.022,.008]); tp={'dress':[.045,.075,.092,.095,.080,.060,.050,.042,.034,.024],'sneaker':[.05,.082,.098,.102,.090,.074,.062,.054,.044,.030],'boot':[.05,.082,.10,.110,.090,.064,.052,.044,.036,.024]}[ty]; sole=.022 if ty=='dress' else .028 if ty=='sneaker' else .024; sh=nrm(J['knee'][i]-J['ank'][i]).astype(np.float32); bl=.30 if ty=='boot' and C['low']!='trousers' else .13 if ty=='boot' else .035; by=.115
    def loc(P):
        q=(P-A)@R/s; q[:,2]+=h0
        if tb>.01: a=-tb*sstep(by-.035,by+.035,q[:,1]); yy=q[:,1]-by; c,n=np.cos(a),np.sin(a); q=np.stack([q[:,0],np.where(q[:,1]>by-.035,by+yy*c-q[:,2]*n,q[:,1]),np.where(q[:,1]>by-.035,yy*n+q[:,2]*c,q[:,2])],1)
        return q
    def f(P):
        q=loc(P); x=q[:,0]-sg*-.010*sstep(.04,.17,q[:,1]); Y=q[:,1];z=q[:,2]; W=np.interp(Y,y,w);T=np.interp(Y,y,tp); W=np.where(z<sole,W+.0045,W); r=np.sqrt((x/W)**2+(np.maximum(z-.018,0)/(T-.018))**2)+1e-6; d=(r-1)*np.minimum(W,T-.018)*.9; d=np.where(z<sole,np.maximum(np.abs(x)-W,-1),d); d=np.maximum(d,np.maximum(Y-.211,-.075-Y)); d=smax(d,-z,.003)
        if ty!='sneaker': d=smax(d,-np.maximum(np.maximum(.013-z,0)*-1+0,np.maximum(np.abs(Y-.035)-.035,z-.012)),.004)
        l=(P-A)/s; t=l@sh; rr=.036+.02*np.clip(t/.3,0,1) if ty=='boot' else .037; ax=np.linalg.norm(l+(sh*-1)*np.clip(t,0,bl)[:,None]+R[:,1]*.006,axis=1)-rr; ax=smax(ax,t-bl,.005); ax=smax(ax,-np.maximum(ax+.007,bl-.03-t),.003); d=smin(d,ax,.020)
        d-=(ridge(q*np.array([14,34,20],np.float32)+C['seed'])-.5)*.0022*sstep(.03,.05,z); return d*s
    def fs(P): q=loc(P); x=q[:,0]-sg*-.010*sstep(.04,.17,q[:,1]); W=np.interp(q[:,1],y,w)+.0055; d=smax(np.abs(x)-W,np.maximum(q[:,1]-.214,-.079-q[:,1]),.006); d=smax(d,q[:,2]-sole,.004); d=smax(d,-q[:,2],.004); return (d if ty=='sneaker' else smax(d,-np.maximum(np.abs(q[:,1]-.035)-.036,q[:,2]-.011),.003))*s
    lo,hi=_bb([A,A+R[:,1]*.21*s,A-R[:,1]*.075*s,A-R[:,2]*ha,A-R[:,2]*ha+R[:,1]*.2*s,A+sh*bl*s],.062*s); so='ppl_sole_white' if ty=='sneaker' else 'ppl_rubber'; return [Part(lambda P:smax(f(P),(sole*.6-loc(P)[:,2])*s,.003),lo,hi,.0085*s,760,C['sm'] if ty!='boot' else 'ppl_leather_black','shoe'),Part(fs,lo,hi,.0072*s,420,so,'sole')]
def _handf(W,hf,s,glove=0.):
    f0,p0,t0=[hf[q].astype(np.float32) for q in('f','p','th')]; B=np.stack([t0,f0,p0],1); cu=np.radians(hf['curl']); seg=[]
    for j,(x,l) in enumerate(((.029,.070),(.0095,.079),(-.0105,.073),(-.029,.057))):
        a=np.array([x,.088-abs(j-1.2)*.004,.002]); an=cu*(.35 if cu<1 else .75)+.04*j
        for m,q in enumerate((.48,.30,.22)): b=a+np.array([x*.02,np.cos(an),np.sin(an)])*l*q; seg.append((a,b,.0098-.0011*m,.0090-.0011*m)); a=b; an+=cu*(.75 if cu<1 else 1.05)
    a=np.array([.026,.022,.006]); g=cu>1; b=a+np.array([.024,.030,.014 if not g else .022]); c=b+np.array([.006,.030,.010]) if not g else b+np.array([-.004,.022,.024]); seg+=[(a,b,.0135,.0115),(b,c,.0112,.0085)]
    seg=[(np.float32(a),np.float32(b),ra+glove,rb+glove) for a,b,ra,rb in seg]
    def fn(P):
        q=(P-W)@B/s; d=rc(q,np.float32((0,-.035,0)),np.float32((0,.015,0)),.0255,.0235)
        for x in(.029,.0095,-.0105,-.029): d=smin(d,rc(q,np.float32((x*.55,.008,-.001)),np.float32((x,.086,.001)),.0155+glove,.0118+glove),.012)
        d=smin(d,ell(q,(.022,.030,.008),(.016,.028,.013)),.010)
        for a,b,ra,rb in seg: d=smin(d,rc(q,a,b,ra,rb),.0045)
        return d*s
    return fn
def _hand(C,D,J,i):
    W=(J['wri'][i]).astype(np.float32);h=J['hf'][i];s=float((C['H']/1.78)**.8*(1. if C['sex']!='f' else .90)); f=_handf(W,h,s,.0025 if C.get('gloves') else 0); c=W+h['f']*.085*s+h['p']*.02*s; return Part(f,c-.125*s,c+.125*s,.0056*s,900,'ppl_leather_black' if C.get('gloves') else 'ppl_skin_'+C['skin'],'hand',en=.0025)
def _headf(C,D,J):
    s=D['hs'];f=C['sex'];w=1. if f=='m' else .955; R=J['Rh'].astype(np.float32);O=J['Hc'].astype(np.float32); N=((J['Nb']-J['Rc'][:,2]*.02*D['k']-O)@R/s).astype(np.float32); jw=1. if f=='m' else .86 if f=='f' else .82; nr=.056 if f=='m' else .046 if f=='f' else .046; rs=np.random.default_rng(C['seed']+5).normal(0,1,8)*.5
    A=lambda *a:np.float32(a)
    def f_(P):
        q=(P-O)@R/s; q=np.stack([np.abs(q[:,0]),q[:,1],q[:,2]],1)   # mirror
        d=ell(q,(0,-.013,.034),(.0745*w,.0945,.0865)); d=smin(d,ell(q,(0,.030,-.022),(.059*w,.062,.082)),.030); d=smin(d,rc(q,A(.047*jw,.006,-.052),A(.013*jw,.070,-.097+.002*rs[0]),.021,.0165),.026); d=smin(d,ell(q,(.044*w,.052,-.012),(.022,.024,.018)),.022); d=smin(d,ell(q,(.036*w,.050,-.038),(.024,.026,.030) if f!='m' else (.021,.024,.028)),.022); ns=1. if f=='m' else .84
        d=smin(d,rc(q,A(0,.079,.024),A(.036,.066,.021),.0125 if f=='m' else .0100,.010),.014); d=smax(d,-ell(q,(.0320,.0985,.0045),(.0195,.0180,.0120)),.013); d=smax(d,-ell(q,(.0318,.0895,.0030),(.0145,.0150,.0056)),.002)
        d=smin(d,rc(q,A(0,.084,.013),A(0,.0845+(.0205+.002*rs[1])*ns,-.022),.0058*ns,.0088*ns),.010); d=smin(d,ell(q,(.0105*ns,.0935,-.0265),(.0072*ns,.0095,.0064*ns)),.006); d=smax(d,-ell(q,(.0062*ns,.0975,-.0335),(.0034,.0052,.0032)),.003)
        d=smin(d,ell(q,(0,.084,-.050),(.024,.0135,.018)),.012); d=smin(d,ell(q,(0,.0928,-.0490),(.0225,.0068,.0044)),.0045); d=smin(d,ell(q,(0,.0925,-.0580),(.0190,.0068,.0050)),.0045); d=smax(d,-ell(q,(0,.1015,-.0535),(.0235,.0052,.0012)),.002)
        d=smin(d,ell(q,(0,.080,-.092),(.017*jw,.012,.013)),.012); e=q-A(.0765*w,-.008,-.002); er=ell(q,(.0775*w,-.010,-.002),(.0085,.0185,.0310),rot(-12,0,20)); er=smax(er,-ell(q,(.0860*w,-.004,.000),(.0065,.0110,.0200),rot(-12,0,20)),.004); d=smin(d,er,.005)
        d=smin(d,rc(q,A(0,-.022,-.045),A(0,N[1],N[2]),nr*1.02,nr*1.12),.022); d=smin(d,rc(q,A(.030,-.030,-.045),A(.010,N[1]+.045,N[2]+.02),.011,.009),.014)
        return d*s
    return f_,O,R,s
def _head(C,D,J):
    f,O,R,s=_headf(C,D,J); hid=C['hair'] in('helmet',);
    def mf(c): q=(c-O)@R/s; return (np.abs(q[:,0])<.0225)&(q[:,1]>.084)&(q[:,2]<-.0435)&(q[:,2]>-.0645)
    lo=O-np.array([.115,.13,.20])*s;hi=O+np.array([.115,.14,.135])*s; ps=[Part(f,lo,hi,0.0054*s,3200,('ppl_skin_'+C['skin'],'ppl_lip_'+C['skin']),'head',mf,en=.0022)]
    return ps
def _eyes(m,C,D,J):
    s=D['hs'];R=J['Rh'];O=J['Hc']; k=10
    for x in(-.0315,.0315):
        a=np.linspace(0,np.pi*.5,5); r=.0118; pr=[(r*np.sin(t),r*np.cos(t)) for t in a][::-1]; e=Mesh(); e.lathe(pr,'ppl_eye',k); g=Mesh(); g.lathe([(.0058,.0106),(.0001,.0126)],'ppl_iris',k); e.merge(g); X=np.eye(4); X[:3,:3]=R@rot(-90-4)*s; X[:3,:3]=R@np.array([[1,0,0],[0,0,1],[0,-1,0]]).astype(float)*s; X[:3,3]=O+R@np.array([x,.0675,.0035])*s; m.merge(e,X)
    if C['hair']!='headscarf' or 1:
        hf,_,_,_=_headf(C,D,J)
        for q in(1,-1): ribbon(m,hf,[O+R@np.array([q*x,.105,z])*s for x,z in((.013,.0215),(.024,.0255),(.036,.0265),(.049,.0205))],.0078*s,.0002,'ppl_hair_'+C['hc'],.0016,9,taper=[.8,1.,.8,.3])
def _hair(C,D,J):
    s=D['hs'];R=J['Rh'].astype(np.float32);O=J['Hc'].astype(np.float32);ty=C['hair'];mat='ppl_hair_'+C['hc'];sd=C['seed'];w=1. if C['sex']=='m' else .955; out=[]; ph=J.get('ph',0)*2*np.pi; A=lambda *a:np.float32(a); Rc=J['Rc']; b=lambda P:(P-O)@R/s
    cran=lambda q,e:ell(q,(0,-.014,.036),(.0745*w+e,.0945+e,.0865+e))
    def strands(q,flow,am,fr=1.):   # combed grooves; flow: coordinate that is constant along a strand
        return -(ridge(flow*fr)-.5)*am-(ridge(flow*fr*2.3+4)-.5)*am*.45
    def line(q,front=.072,temple=.030,ear=-.018,nape=-.060):  # + where skin shows (below the hairline)
        y=q[:,1]; z=np.interp(y,[-.12,-.075,-.035,-.012,.018,.036,.060,.085,.12],[nape,nape,-.045,ear+.030,ear,temple,front-.010,front,front+.004]); return z-q[:,2]
    if ty in('short','cap','beanie','helmet'):
        def f(P):
            q=b(P); up=sstep(.03,.10,q[:,2]); ln=line(q); tp=sstep(.004,-.030,ln); th=(.0070+.0165*up+.004*sstep(.02,.08,q[:,1])*up)*(.30+.70*tp); az=np.arctan2(q[:,0],-(q[:,1]+.03)); d=cran(q,0)-th; fl=np.stack([az*5+q[:,2]*4,q[:,1]*18+az,np.full(len(q),sd*1.3)+q[:,2]*12],1); d=d+strands(q,fl,.0058*(.5+up),1.)*1.; d=d-(vn(q*42+sd)-.5)*.005*(.4+up); d=smax(d,ln+(vn(q*90)-.5)*.010,.003); return (smax(d,q[:,2]-(.052 if ty=='cap' else .022)-(q[:,1]*.10),.004) if ty!='short' else d)*s
        if ty!='helmet': out.append(Part(f,O-.135*s,O+.145*s,.0068*s,2000,mat,'hair',en=.002))
    if ty in('bun','pony'):
        def f(P):
            q=b(P); ln=line(q,.070,.034,-.006,-.052); d=cran(q,.0008)-.0062*sstep(.002,-.022,ln); fl=np.stack([np.arctan2(q[:,0],q[:,2]-.02)*6,np.hypot(q[:,0],q[:,2]-.03)*6,np.full(len(q),sd*1.)],1); d=d+strands(q,fl,.0045); d=smax(d,ln+(vn(q*80)-.5)*.006,.003)
            if ty=='bun': c=A(0,-.108,.062); u=q-c; a=np.arctan2(u[:,0],u[:,2]); r=np.linalg.norm(u,axis=1); e=ell(q,c,(.040,.034,.038)); e=e-(ridge(np.stack([a*1.6+r*70,r*20,u[:,1]*20],1))-.5)*.008; d=smin(d,e,.010)
            else:
                sw=.030*np.sin(ph+1.); c=np.float32([(0,-.100,.050),(0,-.135,.045),(sw*.3,-.150,.0),(sw*.7,-.150,-.07),(sw,-.142,-.15),(sw*1.1,-.135,-.21)]); S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))].astype(np.float32); e,t,n=_limb(q,c,np.float32([.014,.020,.026,.026,.019,.005]),S); e=e-(ridge(np.stack([np.arctan2(n[:,0],n[:,1])*1.6,t*8,t*0+sd],1))-.5)*.009; d=smin(d,e,.008)
            return d*s
        out.append(Part(f,O-np.array([.13,.20,.25 if ty=='pony' else .13])*s,O+np.array([.13,.13,.145])*s,.0068*s,2300,mat,'hair',en=.002))
        if C['sex']=='f': pass
    if ty in('bob','long'):
        L=-.115 if ty=='bob' else -.215; Nq=((J['Nb']-O)@R/s)
        def f(P):
            q=b(P); y=q[:,1];z=q[:,2]; d=cran(q,.013); t=np.clip((.03-z)/(.03-L),0,1); dn=np.clip(.03-z,0,None); wd=.0745+.013+(.012+.018*np.sin(t*3.1))*(1 if ty=='bob' else .8); yc=-.022-.066*t*(1 if ty=='long' else .25); bk=.088-.018*t if ty=='bob' else .080-.018*t; e=np.sqrt((q[:,0]/wd)**2+((y-yc)/bk)**2)+1e-6; e=(e-1)*np.minimum(wd,bk); e=smax(e,z-.04,.03); e=smax(e,L-.02*np.cos(q[:,0]*30)*(ty=='long')-z,.012); d=smin(d,e,.02); a=np.arctan2(q[:,0],-(y+.02)); fl=np.stack([a*5.5+.6*np.sin(z*16+sd),z*3+sd,y*0+q[:,0]*2],1); lo_=sstep(.02,-.10,z); d=d+strands(q,fl,.0065+.0075*lo_); d=d-(ridge(np.stack([a*2.2,z*5,z*0+sd],1))-.5)*.012*lo_
            fc=np.maximum(np.abs(q[:,0]+.012)-(.050+.02*sstep(-.02,-.10,z)),np.maximum(.012-y,z-.064+.45*np.abs(q[:,0]+.02))); d=smax(d,-fc,.010); inn=ell(q,(0,.02,-.05),(.060,.075,.14)); d=smax(d,-inn,.006); return d*s
        out.append(Part(f,O+np.array([-.14,-.17,L-.03])*s,O+np.array([.14,.13,.145])*s,.0070*s,2700,mat,'hair',en=.002))
    if ty=='cap':
        def f(P): q=b(P); r=q@rot(9).astype(np.float32); d=ell(r,(0,-.004,.075),(.096,.118,.043)); d=smax(d,.052-r[:,2]+.10*np.clip(-r[:,1]-.02,0,None)*-1,.006); br=ell(r,(0,.095,.052),(.072,.062,.0085)); br=smax(br,.075-r[:,1],.01); d=smin(d,br,.012); return (d-(ridge(r*13+sd)-.5)*.005)*s
        out.append(Part(f,O+np.array([-.13,-.16,.0])*s,O+np.array([.13,.18,.16])*s,.0075*s,1400,'ppl_wool_grey','cap'))
    if ty=='beanie':
        def f(P): q=b(P); a=np.arctan2(q[:,0],q[:,1]+.01); d=cran(q,.014)-.010*sstep(.09,.13,q[:,2]); cf=.040+.18*-(q[:,1])*0+.10*np.clip(q[:,1],-.1,.1)*.35; z=q[:,2]-cf; d=d-.006*sstep(.045,.040,z)-.0022*np.cos(a*46)*sstep(.13,.06,q[:,2]); return smax(d,-z-.032,.006)*s
        out.append(Part(f,O-.135*s,O+.16*s,.0065*s,2200,'ppl_knit_olive','beanie'))
    if ty=='helmet':
        def f(P): q=b(P); d=ell(q,(0,-.012,.050),(.106,.132,.106)); d=smax(d,.020+.25*np.clip(-q[:,1]-.04,0,None)*-1-q[:,2],.006); v=np.abs(np.abs(q[:,0])-.030)-.0075; v=np.maximum(v,np.abs(q[:,1]+.02)-.075); d=smax(d,-np.maximum(v,-(d+.014)),.004); pk=ell(q,(0,.115,.052),(.070,.045,.008)); return smin(d,pk,.01)*s
        def hr(P): q=b(P); return smax(cran(q,.006)-(ridge(q*60)-.5)*.004,line(q),.006)*s
        out+= [Part(f,O+np.array([-.13,-.17,-.02])*s,O+np.array([.13,.18,.18])*s,.0072*s,1800,'ppl_nylon_grey','helmet'),Part(hr,O-.12*s,O+np.array([.12,.12,.06])*s,.008*s,500,mat,'hair')]
    if ty in('hood','headscarf'):
        cl=ty=='headscarf'; Nq=((J['Nb']-O)@R/s).astype(np.float32); g=.0 if cl else .020; wm=C.get('scarfc','ppl_knit_cream') if cl else C['um']
        def f(P):
            q=b(P); d=ell(q,(0,-.018,.034),(.088+g,.108+g,.103+g)); d=smin(d,rc(q,A(0,-.018,-.03),A(0,Nq[1]-.0,Nq[2]+.005),.080+g*.6,.092+g),.05)
            if not cl: d=smin(d,rc(q,A(0,-.08,.05),A(0,-.142,.040),.055,.030),.06); d=smin(d,ell(q,(0,Nq[1]-.045,Nq[2]+.010),(.108,.062,.050)),.05)
            else: d=smin(d,ell(q,(0,Nq[1]+.03,Nq[2]+.01),(.125,.105,.050)),.05)
            fo=np.stack([q[:,0]*9+q[:,1]*6+sd,q[:,1]*9+q[:,2]*14,q[:,2]*13-q[:,1]*8],1); d=d-(ridge(fo)-.5)*(.011 if not cl else .009)-(ridge(fo*2.2+3)-.5)*.004
            op=ell(q,(0,.135,-.018 if cl else -.010),(.056 if cl else .078,.125,.082 if cl else .108)); rim=(.0 if cl else .007)*gs(op/.012); cav=np.maximum(d+.010,-op-.10); d=d-rim; d=smax(d,-op,.008); inn=smin(ell(q,(0,-.0,.020),(.078+g*.7,.090+g*.8,.095+g*.8)),ell(q,(0,.05,-.03),(.068,.09,.10)),.02) if not cl else ell(q,(0,.03,-.015),(.063,.075,.090)); return smax(d,-inn,.006)*s
        lo=np.minimum(O-.18*s,J['Nb']-.12);hi=O+np.array([.17,.17,.19])*s; hi[:2]=np.maximum(hi[:2],J['Nb'][:2]+.16); lo[:2]=np.minimum(lo[:2],J['Nb'][:2]-.18); out.append(Part(f,lo,hi,.0088*s,2900,wm,'hood'))
    return out
# ---------------------------------------------------------------- straps, bags, umbrella
def ribbon(m,f,path,w,off,mat,th=.004,n=26,taper=None):
    """strap lying on the surface of field f"""
    P=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    from scipy.interpolate import PchipInterpolator as Q
    p=Q(L,P)(np.linspace(0,L[-1],n)).astype(np.float32)
    for it in range(7):
        g=grad(f,p,.008); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); p=p-np.clip(f(p)-off,-.05,.05)[:,None]*g
        q=p.copy(); q[1:-1]=.25*p[:-2]+.5*p[1:-1]+.25*p[2:]; p=q
    g=grad(f,p,.012); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); T=np.gradient(p,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-6); S=np.cross(T,g); S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-6); g=np.cross(S,T); a=np.full(n,w/2) if taper is None else np.interp(np.linspace(0,1,n),np.linspace(0,1,len(taper)),taper)*w/2; cs=[(-1,-.006),(-1,th*.6),(-.8,th),(.8,th),(1,th*.6),(1,-.006)]; m.grid(np.stack([p+S*(x*a)[:,None]+g*y for x,y in cs],1),mat,smooth=True); return p
def _strappath(J,pts): return [J['w']+J['Rc']@np.array(q) for q in pts]
def _bag(m,C,D,J,f,parts):
    k=D['k'];H=C['H'];Rc=J['Rc'];w=J['w'];ty=C['bag'];mt=C['bagm']; bb=(_BF if C['sex']=='f' else _BM)[6,3]*C['bw']+C['ease']
    if ty=='backpack':
        c=w+Rc@np.array([0,-(bb+.040)*k,.205*k]); Ri=(Rc@rot(3)).astype(np.float32); sd=C['seed']
        def g(P): q=(P-c.astype(np.float32))@Ri/k; hw=.142+.010*np.cos(q[:,2]*9); d=rbox(q*np.array([.142,1,1],np.float32)/np.stack([hw,hw*0+1,hw*0+1],1),(0,0,0),(.134,.062,.200),.052); p=rbox(q,(0,-.062,-.080),(.104,.034,.096),.028); d=smin(d,p,.010); z=np.abs(q[:,2]-.115); d=d+.004*gs(z/.006)*(q[:,1]<-.02); d=d-(ridge(q*np.array([7,7,10],np.float32)+sd)-.5)*.007; d=smin(d,rc(np.stack([np.abs(q[:,0]),q[:,1],q[:,2]],1),np.float32((0,.035,.220)),np.float32((.035,.035,.200)),.007,.007),.004); return d*k
        parts.append(Part(g,c-np.array([.20,.20,.27])*k,c+np.array([.20,.20,.27])*k,.0105*k,2200,mt,'bag'))
        for s in(1,-1): ribbon(m,f,_strappath(J,[(s*.070*k,-(bb+.01)*k,.385*k),(s*.078*k,-.05*k,.47*k),(s*.088*k,.07*k,.45*k),(s*.105*k,.15*k,.32*k),(s*.125*k,.14*k,.20*k),(s*.165*k,.03*k,.13*k),(s*.10*k,-.13*k,.09*k)]),.044*k,.005,mt,.008)
    if ty=='courier':
        a,h,b=.200,.210,.165; c=w+Rc@np.array([0,-(bb+b+.018)*k,.30*k]); X=np.eye(4); X[:3,:3]=Rc@rot(2)*k; X[:3,3]=c; e=Mesh()
        def g(P): q=P; d=rbox(q,(0,0,0),(a,b,h),.022); z=np.abs(q[:,2]-h+.055); d=d-.006*sstep(.055,.050,np.abs(q[:,2]-h+.02))+.003*gs(z/.004); return d-(vn(q*np.array([6,6,5],np.float32)+3)-.5)*.010*np.clip(1-np.abs(q).max(1)*0,0,1)
        v,n,t=poly(g,(-.24,-.21,-.25),(.24,.21,.25),.013,2200); e.add(v,t,mt,None,n)
        def st(P,mat,w_): ribbon(e,lambda p:g(p),P,w_,.0005,mat,.002,14)
        z=-.045; st([(-a-.01,b*.6,z),(-a-.01,-b*.6,z)],'ppl_reflect',.045); st([(a+.01,-b*.6,z),(a+.01,b*.6,z)],'ppl_reflect',.045); st([(-a*.86,-b-.01,z),(a*.86,-b-.01,z)],'ppl_reflect',.045)
        e.box((0,-b-.006,.05),(.16,.012,.10),'ppl_nylon_grey'); e.box((0,b+.02,-.02),(.30,.045,.36),'ppl_nylon_black'); m.merge(e,X)
        for s in(1,-1): ribbon(m,f,_strappath(J,[(s*.090*k,-(bb+.01)*k,.42*k),(s*.088*k,-.05*k,.48*k),(s*.092*k,.07*k,.46*k),(s*.108*k,.15*k,.32*k),(s*.128*k,.14*k,.20*k),(s*.165*k,.03*k,.13*k),(s*.13*k,-.11*k,.08*k)]),.058*k,.005,'ppl_nylon_black',.010)
        ribbon(m,f,_strappath(J,[(-.115*k,.15*k,.27*k),(0,.17*k,.265*k),(.115*k,.15*k,.27*k)]),.024*k,.006,'ppl_nylon_black',.004,12)
    if ty=='briefcase':
        i=1 if C['hand']=='R' else 0; W=J['wri'][i];h=J['hf'][i]; g=W+h['f']*.088+h['p']*.018; e=Mesh(); b_=lambda P:rbox(P,(0,0,-.21),(.038,.195,.135),.020)-(vn(P*9)-.5)*.004+.0035*gs((P[:,2]+.150)/.004); v,n,t=poly(b_,(-.06,-.22,-.37),(.06,.22,-.05),.011,1100); e.add(v,t,mt,None,n); a=np.linspace(0,np.pi,9); e.tube(np.c_[a*0,-.062*np.cos(a),-.078+.075*np.sin(a)**.7],.0075,mt,7)
        for y in(-.10,.10): e.box((0,y,-.135),(.082,.022,.05),'ppl_steel' if y>0 else 'ppl_steel')
        yaw=np.arctan2(J['Rp'][1,0],J['Rp'][0,0]); X=xform(g,yaw,1.,rx=.10*np.sin(2*np.pi*J.get('ph',0))); m.merge(e,X)
    if ty in('shoulder','tote'):
        s=-1 if C['hand']=='R' else 1;
        if C['umb'] is None: s=1
        i=0 if s>0 else 1; big=ty=='tote'; sz=np.array([.045,.155,.115]) if not big else np.array([.055,.170,.150]); sz=sz*k; hz=.045*k if not big else .015*k; c=J['P']+J['Rp']@np.array([s*(.178*C['bw']+C['ease']+.050+.02*(C['flare']-1)*5)*k,-.045*k,hz]); sw=.035*np.sin(2*np.pi*J.get('ph',0)+1); c[1]+=sw*.5; Ri=(J['Rp']@rot(sw*150,s*-7,0)).astype(np.float32); sd=C['seed']
        def g(P): q=(P-c.astype(np.float32))@Ri; z=q[:,2]/sz[2]; q=q*np.float32([1,1,1]); hx=sz[0]*(1.05-.45*sstep(-.6,1,z)); hy=sz[1]*(1-.10*sstep(-1,1,z)); d=rbox(np.stack([q[:,0]/hx*sz[0],q[:,1]/hy*sz[1],q[:,2]],1),(0,0,0),sz,.024*k); d=d-(ridge(np.stack([q[:,0]*8,q[:,1]*13+sd,q[:,2]*9],1))-.5)*.009; return d+(0 if big else .004*gs((q[:,2]-.015+.03*np.cos(q[:,1]*12)*0)/.004))
        parts.append(Part(g,c-sz-.05,c+sz+.05,.0095*k,1300,mt,'bag')); T=c+Ri[:,2]*sz[2]; tp=J['sho'][i]+Rc@np.array([-s*.052*k,-.0,.080*k])
        for q in((.10,.055),(-.10,-.05)) if big else ((.115,.02),(-.115,-.02)): ribbon2(m,f,[T+Ri[:,1]*q[0]*k,lerp_(T+Ri[:,1]*q[0]*k,tp,.5)+Rc@np.array([s*.03,q[1]*1.4,0]),tp+Rc@np.array([s*.012,q[1],-.03*k]),tp],.018*k if big else .014*k,mt)
def ribbon2(m,f,path,w,mat,n=16):
    """free strap: stays outside field f"""
    from scipy.interpolate import PchipInterpolator as Q
    P=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; p=Q(L,P)(np.linspace(0,L[-1],n)).astype(np.float32)
    for it in range(8): d=f(p); g=grad(f,p,.01); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); p=p+np.maximum(.006-d,0)[:,None]*g; q=p.copy(); q[1:-1]=.2*p[:-2]+.6*p[1:-1]+.2*p[2:]; p=q
    m.tube(p,[w*.42]*len(p),mat,6)
def umbrella(seed=0,kind=None,detail=1.,R=None,length=None,crook=None):
    """origin at the grip point, shaft along +z. 8 ribs, taut panels with scalloped edge"""
    r=np.random.default_rng(seed+31); kind=kind or ['black','black','clear','black','navy','black','red','black'][seed%8]; R=R or r.uniform(.54,.60); L=length or .80; m=Mesh(); K=8; al=np.radians(56 if kind!='clear' else 72); mat='ppl_umb_'+kind; nu=max(2,int(8*detail+.5));nv=max(3,int(13*detail+.5)); u=np.linspace(0,1,nu+1); s=np.linspace(0.012,1,nv+1)
    pr=lambda s:(R*np.sin(s*al)/np.sin(al),L-R*(1-np.cos(s*al))/np.sin(al)); wob=r.uniform(-.006,.006,(K,3))
    for i in range(K):
        a0,a1=2*np.pi*i/K,2*np.pi*(i+1)/K; sc=1-.062*(1-(2*u-1)**2); G=np.zeros((nv+1,nu+1,3))
        for j,uu in enumerate(u):
            ss=s*lerp_(1,sc[j],s**2); rr,zz=pr(ss); a=a0+(a1-a0)*uu; ch=np.cos(np.pi/K)/np.cos(a-a0-np.pi/K); f=1-.80*(1-ch)*(.55+.45*ss); bl=np.sin(np.pi*uu); sg=.007*np.sin(uu*np.pi*3+i*1.7)*ss**5*bl; G[:,j]=np.c_[rr*f*np.cos(a),rr*f*np.sin(a),zz-.010*bl*np.sin(np.pi*ss)+sg]
        m.grid(G,mat,smooth=True,flip=True)
        if detail>=.8:
            t=np.linspace(.03,1.012,9); rr,zz=pr(t); c,sn=np.cos(a0),np.sin(a0); m.tube(np.c_[rr*c,rr*sn,zz-.0045],.0021,'ppl_steel',4,False); x,z=pr(.50); m.tube([(.010*c,.010*sn,L-.235),(x*c,x*sn,z-.006)],.0018,'ppl_steel',4,False); x,z=pr(1.); m.tube([(x*c*.985,x*sn*.985,z+.004),(x*c*1.02,x*sn*1.02,z-.008)],.0035,'ppl_steel' if kind=='clear' else 'ppl_rubber',5)
        if kind=='clear' and detail>=.8: e=G[-1]; m.tube(e,.0022,'ppl_umb_clear_rim',4,False)
    kk=8 if detail>=.8 else 4; m.tube([(0,0,-.03),(0,0,L+.004)],.0058,'ppl_steel',kk,False)
    if detail>=.8: m.lathe([(.0075,L-.006),(.022,L-.004),(.012,L+.006),(.006,L+.012),(.0045,L+.055),(.001,L+.06)],'ppl_rubber' if kind!='clear' else 'ppl_umb_clear_rim',kk)
    if detail>=.8:
        m.lathe([(.011,L-.26),(.013,L-.255),(.013,L-.225),(.009,L-.215)],'ppl_rubber',8); hm='ppl_leather_brown' if r.random()<.4 else 'ppl_rubber'
        if (crook if crook is not None else r.random()<.55): a=np.linspace(0,np.pi*1.05,9); m.tube(np.r_[[(0,0,.055),(0,0,-.03)],np.c_[a*0+0,.032*(1-np.cos(a)),-.075-.040*np.sin(a)]],.0115,hm,8)
        else: m.lathe([(.002,-.095),(.013,-.090),(.0155,-.06),(.0135,.0),(.0145,.04),(.009,.06)],hm,10)
    return m
def _place(m,o,p,U,rz=0.):
    U=nrm(U); x=nrm(np.cross((0,1.,0),U)); y=np.cross(U,x); X=np.eye(4); X[:3,:3]=np.stack([x,y,U],1)@rot(0,0,rz); X[:3,3]=p; return m.merge(o,X)
# ---------------------------------------------------------------- assembly
def _build(C,D,J,detail=1.,lod=None,umb=True):
    """lod None: full. lod=n: n triangles in total, coarse"""
    m=Mesh(); parts=[]; f,lo,hi,hem=_upper(C,D,J); k=D['k']; ki=C['up']; long_=hem<.47*C['H']; tri=7800 if long_ else 7200; parts.append(Part(f,lo,hi,.0125*k,tri,C['um'],'upper')); L=lod is not None; notch=ki in('coat','jacket') and C['hair']!='headscarf' and C['collar']=='notch'
    if C['hair'] not in('hood','headscarf'): parts.append(_collar(C,D,J,'notch' if notch else 'stand'))
    if notch and not L: parts.append(_inner(C,D,J))
    if C['scarf']: parts.append(_scarf(C,D,J,C['scarf']))
    parts+=_lower(C,D,J,hem)
    if C['low']=='skirt' and False: pass
    parts+=[q for i in(0,1) for q in _shoe(C,D,J,i)]+_head(C,D,J)+_hair(C,D,J)+[_hand(C,D,J,i) for i in(0,1) if not J['hf'][i]['hide']]
    if C['bag']and not(L and C['bag'] not in('backpack','courier')): _bag(m,C,D,J,f,parts)
    if not L and C['hair']!='x': _eyes(m,C,D,J)
    if notch and not L and C['hair']!='headscarf':   # lapels cover the edge of the V opening
        zv=C.get('zv',.30)*k-.115*C['H']; zt=.200*C['H']; b=.068 if C['sex']=='m' else .060
        fw=lambda P:f(P,True)
        for q in(1,-1): pth=[(q*(.012+.018*(q<0))*k,.17*k,zv-.01*k),(q*.030*k,.17*k,zv+.07*k),(q*.056*k,.15*k,zv+.15*k),(q*.078*k,.10*k,zt-.03*k),(q*b*1.12*k,.035*k,zt+.030*k)]; ribbon(m,fw,_strappath(J,pth),.066*k,.003,C['um'],.009,22,taper=[.22,.62,1.0,1.12,.80,.7])
    if C['belt'] and not L:
        a=np.linspace(np.pi/2,-1.5*np.pi,17); z=.052*k; ribbon(m,lambda P:f(P,2),_strappath(J,[(np.cos(t)*.17*k,np.sin(t)*.14*k,-.042*k) for t in a]),.040*k,.003,C['um'],.007,48)
    if L:   # low detail: few coarse closed shapes, total = lod triangles
        w=dict(upper=(.034,180),legs=(.024,96),head=(.026,40),hair=(.022,44),hood=(.028,64),cap=(.022,30),beanie=(.024,36),helmet=(.026,36),shoe=(.021,26),hand=(.021,14),bag=(.036,34),scarf=(.026,40)); q=lod/520.
        for p in parts:
            if p.name not in w: continue
            if p.name=='head': p.f=_simplehead(C,J,D)
            h,n=w[p.name]; v,nn,t=poly(p.f,p.lo-h,p.hi+h,h,max(10,int(n*q)),en=.025)
            if len(t): m.add(v,t,p.mat[0] if isinstance(p.mat,tuple) else p.mat,None,nn)
    else:
        for p in parts:
            v,n,t=poly(p.f,p.lo,p.hi,p.h/detail**.5,int(p.tri*detail),en=p.en)
            if not len(t): continue
            if isinstance(p.mat,tuple): a=p.mf(v[t].mean(1)); mt=[p.mat[1] if q else p.mat[0] for q in a]
            else: mt=p.mat
            m.add(v,t,mt,None,n)
    if umb and J.get('G') and C['umb']: g,U,ap=J['G']; _place(m,umbrella(C['seed'],C['umb'],1. if not L else .25,length=float(np.linalg.norm(ap-g)),R=C.get('uR')),g,U,C['seed']*13.)
    return m
def _simplehead(C,J,D):
    O=J['Hc'].astype(np.float32);R=J['Rh'].astype(np.float32);s=D['hs'];N=J['Nb'].astype(np.float32); return lambda P:smin(smin(ell((P-O)@R/s,(0,-.013,.034),(.0745,.0945,.0865)),ell((P-O)@R/s,(0,.035,-.03),(.056,.062,.082)),.03)*s,rc(P,O,N,.05*s,.055*s),.02)
# ---------------------------------------------------------------- public
def stride_length(seed): return float(_stride(_char(seed)))
def person(seed=0,phase=0.,umbrella=True,detail=1.):
    """walking person. 14 characters (seed 0..13), higher seeds = recoloured/resized variations"""
    C=_char(seed); u=bool(umbrella) and C['umb'] is not None;
    if not u and C.get('arms') is None and False: pass
    D,J=_walk(C,phase,u); return _build(C,D,J,detail,umb=u)
def _par(fs,w=6):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(w) as e: return list(e.map(lambda f:f(),fs))
def walk_cycle(seed=0,frames=16,umbrella=True,detail=1.): return _par([lambda i=i:person(seed,i/frames,umbrella,detail) for i in range(frames)])
def _pairchars(seed):
    a=_char([0,10,4,12][seed%4]); b=_char([1,6,13,9][(seed+seed//4)%4]); a['bag']=None; a['hand']='R'; b['bag']='shoulder' if b['bag'] else None; b['hand']='L'; S=min(_stride(a),_stride(b)); a['S']=b['S']=S; a['uR']=.66; a['umb']='black' if seed%3 else 'red'; return a,b,S
def couple_stride(seed): return float(_pairchars(seed)[2])
def couple(seed=0,phase=0.,detail=1.):
    """man left, woman right, arm in arm under one large umbrella"""
    a,b,S=_pairchars(seed); dx=.225; a['apex']=np.array([dx*.92,.06,1.165*a['H']]); a['look']=-9; b['look']=11; Da,Ja=_walk(a,phase,True)
    e=Ja['elb'][0];
    def ov(arms,rs,loc,P,H): arms[1]=dict(ik=e+np.array([-2*dx+.050,.045,.030]),pole=(-.55,-1,-.5),f=(-.35,.9,.05),p=(0,-.4,-1),curl=52)
    Db,Jb=_walk(b,phase+.02,False,ov); m=Mesh(); m.merge(_build(a,Da,Ja,detail,umb=True),xform((-dx,0,0))); m.merge(_build(b,Db,Jb,detail,umb=False),xform((dx,0,0))); return m
def parent_child_stride(seed): return 1.02
def parent_child(seed=0,phase=0.,detail=1.):
    """adult with umbrella, child in a yellow raincoat on the left hand side, holding hands"""
    a=_char([3,1,7,13][seed%4]); a['bag']='backpack' if seed%4==0 else None; a['S']=1.02; c=_child(seed); c['S']=1.02; c['um']=['ppl_nylon_mustard','ppl_nylon_wine','ppl_nylon_teal'][seed%3]; hx=-.27; hz=.40*a['H']+.02; G=np.array([hx,.06+.03*np.sin(2*np.pi*phase),hz]);
    def oa(arms,rs,loc,P,H): arms[1]=dict(ik=G+np.array([.030,-.005,.070]),pole=(-.3,-1,0),f=(-.25,.15,-1),p=(-.6,-.1,.1),curl=60)
    def oc(arms,rs,loc,P,H): arms[0]=dict(ik=G+np.array([.50-.020,0,-.055]),pole=(.8,-.4,-.4),f=(.1,.1,1),p=(1,0,0),curl=58)
    a['look']=8; c['look']=-14; Da,Ja=_walk(a,phase,True,oa); Dc,Jc=_walk(c,phase+.5,False,oc); m=Mesh(); m.merge(_build(a,Da,Ja,detail,umb=True),xform((.12,0,0))); m.merge(_build(c,Dc,Jc,detail,umb=False),xform((-.50+.12,0,0))); return m
def standing(seed=0,pose='wait',umbrella=False,detail=1.):
    """pose: wait | pockets | talk | phone | lean (forearms on a rail at y=+.46, z=1.06) | umbrella"""
    C=_char(seed);D=_dims(C);H=C['H'];r=np.random.default_rng(seed+77); w=1 if r.random()<.5 else -1; C['arms']=None; um=umbrella or pose=='umbrella'; J=None; lg=D['th']+D['sh']
    sh=.030*H*w; P=np.array([sh,0,D['ha']+lg*.992]); Rp=rot(1,-4.*w,-6*w); Rc=rot(-1,3.*w,4*w); Rh=rot(-4,0,r.uniform(-22,22)); fx=[.055*H*.8,-.055*H*.8]; fy=[0,0]; yaw=[-14,14]; i=0 if w>0 else 1; o=1-i; fx[i]=w*.030*H; fx[o]=-w*.085*H; fy[o]=.055*H; yaw[o]=w*24
    arms=[dict(fk=(2+r.uniform(-3,4),7,14+r.uniform(0,10))) for _ in(0,1)]; pk=lambda s:dict(ik=np.array([sh+s*.120*H,.050*H,.520*H+.0]),pole=(s*.6,-1,0),hide=True); G=None; rs=[0,0]; ph=None
    if pose in('wait','pockets','umbrella'):
        if C['up'] in('parka','puffer','jacket') or pose=='pockets' or r.random()<.35: arms=[pk(1),pk(-1)] if pose!='wait' or r.random()<.6 else [arms[0],pk(-1)]
    if pose=='talk': g=np.array([.115*H,.185*H,.66*H]); arms[0]=dict(ik=g,pole=(.5,-.6,-1),f=(-.35,.85,.45),p=(-.5,.1,1),curl=22); arms[1]=dict(ik=np.array([-.10*H,.13*H,.60*H]),pole=(-.6,-.7,-.5),f=(.9,.35,.1),p=(.1,-.6,.6),curl=34) if r.random()<.5 else pk(-1); Rh=rot(-3,4,-12)
    if pose=='phone': ph=np.array([.030*H,.170*H,.715*H]); fd=nrm((-.25,.35,.9)); pn=nrm((-.15,-.85,.50)); arms[0]=dict(ik=ph-fd*.085+pn*-.018,pole=(.55,-.5,-1),f=fd,p=pn,curl=34); Rh=rot(-27,0,-5); Rc=rot(-5,2*w,2*w); arms[1]=pk(-1) if r.random()<.6 else dict(ik=np.array([-.055*H,.150*H,.645*H]),pole=(-.6,-.5,-1),f=(.65,.4,.6),p=(.2,-.5,.7),curl=44)
    feet=[]
    if pose=='lean':
        P=np.array([0,-.06,D['ha']+lg*.975]); Rp=rot(-20); Rc=rot(-46,0,3*w); Rh=rot(-4,0,r.uniform(-25,25)); fx=[.055*H,-.06*H]; fy=[-.10*H,-.02*H]; yaw=[-10,10]
        for j,s in((0,1),(1,-1)): arms[j]=dict(ik=np.array([s*.045,.545+.02*s,1.095+.012*s]),pole=(s*.9,-.15,-.75),f=(-s*.75,.62,-.15),p=(0,.1,-1),curl=40)
    if um:
        g=np.array([.100*H+sh*.5,.130*H,.700*H]); ap=np.array([.020*H+sh,.045*H,1.165*H]); U=nrm(ap-g); G=(g,U,ap); f=nrm((-.45,1,.25)); p=np.array([-1.,-.35,0]); p=nrm(p-U*(p@U)); f=nrm(f-U*(f@U)); arms[0]=dict(ik=g-f*.070-p*.030,pole=(.62,-.55,-.6),f=f,p=p,curl=78); rs[0]=.010*H
    if C['bag']=='briefcase' and pose!='lean': arms[1]=dict(fk=(0,7,8),curl=80)
    elif C['bag']=='briefcase': C['bag']=None
    for j,s in((0,1),(1,-1)): feet.append((np.array([fx[j],fy[j],D['ha']]),rot(0,0,yaw[j]),0.,np.array([np.sin(-np.radians(yaw[j]))*.8,1,0])))
    # drop the pelvis until both legs reach
    for _ in range(30):
        if all(np.linalg.norm(P+Rp@np.array([s*D['hipw'],0,0])-feet[j][0])<lg*.9975 for j,s in((0,1),(1,-1))): break
        P[2]-=.004
    J=_assemble(C,D,P,Rp,Rc,Rh,feet,arms,rs); J['G']=G; J['ph']=0.; m=_build(C,D,J,detail,umb=um)
    if ph is not None:
        hf=J['hf'][0]; c=J['wri'][0]+hf['f']*.098+hf['p']*.026; X=np.eye(4); X[:3,:3]=np.stack([np.cross(hf['f'],hf['p']),hf['f'],hf['p']],1); X[:3,3]=c; e=Mesh(); e.box((0,0,0),(.074,.152,.008),'black',bottom=True); e.quad((-.033,-.070,.0046),(.033,-.070,.0046),(.033,.070,.0046),(-.033,.070,.0046),'ppl_phone'); e.light((0,0,.02),(.72,.86,1.12),.022,.03,d=(0,0,1),cone=80,rng=2.); m.merge(e,X)
    return m
def crowd_far(seed=0,n=30,area=(14.,40.),tris=440,both=True):
    """one merged mesh of n cheap walkers on area (x,y) centred at the origin, walking +-y"""
    r=np.random.default_rng(seed); m=Mesh(); lib=_farlib(tris); pts=[]
    while len(pts)<n:
        p=np.array([r.uniform(-area[0]/2,area[0]/2),r.uniform(-area[1]/2,area[1]/2)]);
        if all(np.hypot(*(p-q))>.85*min(1,np.sqrt(area[0]*area[1]/n)/1.6) for q in pts): pts.append(p)
    for p in pts: a=lib[r.integers(len(lib))]; m.merge(a,xform((p[0],p[1],0),(np.pi if both and r.random()<.5 else 0)+r.normal(0,.10),r.uniform(.95,1.04)))
    return m
_FAR={}
def _farlib(tris):
    if tris not in _FAR:
        L=[]; _LO[0]=True
        for s,ph in((0,.02),(1,.30),(2,.55),(3,.80),(4,.12),(6,.45),(7,.62),(9,.90),(10,.25),(12,.70),(0,.52),(13,.08),(8,.36),(11,.16)): C=_char(s); D,J=_walk(C,ph,C['umb'] is not None); L.append(_build(C,D,J,lod=tris,umb=True))
        _FAR[tris]=L; _LO[0]=False
    return _FAR[tris]
# ---- preview helpers
def lineup(a=0,b=5,ph=.05,umb=1,rz=180):
    out=[]
    for i in range(a,b): m=Mesh(); m.merge(person(i,ph+i*.13,bool(umb)),xform(rz=np.radians(rz))); out.append(m)
    return out
def turned(seed=0,ph=.05,umb=1,det=1.): return [Mesh().merge(person(seed,ph,bool(umb),det),xform(rz=np.radians(a))) for a in(180,90,0,-45)]
def clay(m,c=(.42,.41,.40)):
    M('ppl_clay',col=c,rough=.8,wet=False); m.mats=['ppl_clay' if x.startswith('ppl') and 'umb' not in x and x not in('ppl_iris','ppl_eye') else x for x in m.mats]; return m
def clayturn(seed=0,ph=.05,umb=0,det=1.,az=(180,90,0,-45)): return [clay(x) for x in [Mesh().merge(person(seed,ph,bool(umb),det),xform(rz=np.radians(a))) for a in az]]
def street(n=0,first=0.):
    """test set: wet pavement at night seen from behind. bounds start at x=-4.6"""
    m=Mesh()
    for i in range(7): y=-2+i*4.; m.box((-4.55,y+1.9,3.6),(.1,.25,7.2),'metal_dark'); m.quad((-4.5,y,.5),(-4.5,y+3.6,.5),(-4.5,y+3.6,3.4),(-4.5,y,3.4),'ppl_test_shop'); m.box((-4.55,y+1.9,.25),(.12,3.9,.5),'stone_dark')
    for x,y,c in((3.4,9.,'warm'),(3.4,24.,'warm'),(-3.6,16.,'warm')): m.tube([(x,y,0),(x,y,6.)],.06,'metal_dark',10); m.lathe([(.02,0),(.14,.05),(.14,.22),(.02,.26)],'lamp_warm',12,(x,y,6.)); m.light((x,y,5.9),(1,.52,.22),85,.16,rng=45)
    for i in range(4): x=5.5+(i%2)*3; y=12+i*7.; m.box((x-.6,y,.8),(.28,.05,.14),'emit_red'); m.box((x+.6,y,.8),(.28,.05,.14),'emit_red'); m.box((x,y+.8,.8),(1.7,1.5,.9),'black')
    for i in range(5): m.box((7+i*2.2,42,3+i%3*3.),(1.2,.1,4.+i%2*5),['emit_dim_cyan','emit_dim_magenta','emit_dim_warm','emit_dim_violet','emit_dim_red'][i])
    P=[(0,.15,.4,.02,0),(3,-1.75,2.6,.32,0),(6,1.45,3.4,.55,0),(4,-.7,6.4,.70,0),(5,2.5,6.2,.20,0),(1,-2.9,8.0,.45,0),(2,.75,9.4,.12,0),(11,-1.6,11.5,.85,0),(9,1.6,12.5,.40,1),(10,-.3,14.5,.60,1),(7,-2.7,5.0,.10,1)]
    for q,x,y,ph,back in P: m.merge(person(q,ph),xform((x,y,0),np.pi if back else 0))
    m.merge(crowd_far(3,34,(7.,26.)),xform((-.4,31,0))); return m
M('ppl_test_shop',type='emit',ecol=(1,.56,.24),emit=.55,wet=False)
