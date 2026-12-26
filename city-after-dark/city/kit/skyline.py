"""Ten more signature towers for the skyline: spindle, ribbon, cairn, crownstone, reed, lattice, sail, abacus, terraces, needle.
Original designs, metres, front = -y. Facades carry a soft wall wash (light from fixtures at the foot of each tier) instead of bright edges."""
from mesh import *; import mats as MT
from towers_b import sweep,boxes,rods,fins,ringb,along,offs,bx,plant,parapet,rail,louvre,bush,fan,A3
B=MT.mat; C_=lambda c,k:tuple(float(v)*k for v in c); WARM=(1.,.58,.26); COOL=(.62,.82,1.15)
MT.facade('sk_blue',col=(.055,.075,.11),rough=.35,bay=1.5,floor=4.,winx=.95,winy=.80,sill=.12,mull=1,lit=.44,span=5,corr=.5,temp=2,recess=0.,mw=.035,wavy=.012,f0=.20,frame=(.10,.12,.15))
MT.facade('sk_dark',col=(.05,.052,.06),rough=.35,bay=1.5,floor=4.,winx=.94,winy=.78,sill=.13,mull=1,lit=.40,span=6,corr=.55,temp=1,recess=.04,mw=.035,wavy=.012,f0=.17,frame=(.12,.12,.13))
MT.facade('sk_champ',col=(.40,.315,.215),rough=.42,metal=.25,bay=1.8,floor=4.,winx=.56,winy=.76,sill=.12,mull=1,lit=.42,span=4,corr=.35,temp=1,recess=.32,mw=.04,wavy=.014,f0=.12,frame=(.16,.12,.08),wash=44.,washc=C_(WARM,1.1))
MT.facade('sk_stone',col=(.46,.385,.285),rough=.75,bay=2.4,floor=3.9,winx=.44,winy=.60,sill=.20,mull=2,lit=.44,span=1,temp=0,recess=.42,mw=.05,transom=.66,wavy=.03,f0=.06,wash=34.,washc=C_(WARM,2.0))
MT.facade('sk_white',col=(.55,.55,.54),rough=.6,bay=2.,floor=3.8,winx=.52,winy=.80,sill=.10,mull=1,lit=.40,span=2,corr=.2,temp=3,recess=.34,mw=.045,wavy=.014,f0=.09,wash=52.,washc=C_(COOL,.55))
MT.facade('sk_whitew',col=(.55,.54,.51),rough=.6,bay=2.,floor=3.8,winx=.52,winy=.80,sill=.10,mull=1,lit=.42,span=2,corr=.2,temp=0,recess=.34,mw=.045,wavy=.014,f0=.09,wash=52.,washc=C_(WARM,.75))
MT.facade('sk_bronze',col=(.13,.085,.052),rough=.42,metal=.35,bay=1.6,floor=4.,winx=.84,winy=.74,sill=.14,mull=1,lit=.44,span=4,corr=.4,temp=1,recess=.14,mw=.04,wavy=.014,f0=.13,frame=(.17,.10,.055))
MT.facade('sk_home',col=(.42,.40,.37),rough=.7,bay=3.2,floor=3.2,winx=.86,winy=.78,sill=.04,mull=3,lit=.50,span=1,temp=0,recess=.14,mw=.04,wavy=.02,f0=.07,frame=(.07,.065,.06),strength=1.1)
MT.facade('sk_hall',col=(.12,.11,.10),bay=2.4,floor=6.5,winx=.95,winy=.90,sill=.03,mull=1,lit=1.4,span=6,temp=1,recess=.12,mw=.05,f0=.08,strength=.9)
B('sk_alu',col=(.42,.43,.45),rough=.34,metal=.8,vary=.15); B('sk_steel',col=(.12,.125,.135),rough=.38,metal=.7,vary=.2); B('sk_black',col=(.030,.031,.034),rough=.42,metal=.3,vary=.2); B('sk_paint',col=(.55,.55,.54),rough=.55,vary=.15); B('sk_copper',col=(.13,.27,.225),rough=.6,metal=.25,vary=.5); B('sk_deck',type='paver',col=(.24,.215,.18),rough=.8,p=(.6,.6,0,0,.6,.5)); B('sk_brass',col=(.62,.42,.17),rough=.3,metal=1.); B('sk_mast',col=(.35,.36,.38),rough=.4,metal=.6)
B('sk_lime',type='stone',col=(.46,.385,.285),rough=.72,p=(1.5,.7),vary=30.,ecol=C_(WARM,1.7)); B('sk_leaf',type='leaf',col=(.050,.085,.022))
def E(n,c,e): B('sk_'+n,type='emit',ecol=c,emit=e,wet=False)
E('cool',COOL,1.7); E('pearl',(1,.93,.84),1.9); E('amber',(1,.52,.18),1.8); E('violet',(.42,.20,1.2),1.9); E('magenta',(1.1,.10,.55),1.7); E('crimson',(1.15,.05,.075),1.5); E('teal',(.05,.80,.78),1.5); E('soffit',(1,.70,.40),1.3); E('soffit_c',(.72,.88,1.1),1.1)
for i in range(9): t=i/8.; E(f'grad{i}',tuple(np.array((.06,.26,1.15))*(1-t)+np.array((.95,.10,.62))*t),1.25)
for i in range(8): E(f'core_c{i}',COOL,.95*np.exp(-.42*i)); E(f'core_w{i}',WARM,1.15*np.exp(-.42*i)); E(f'core_v{i}',(.42,.24,1.2),1.05*np.exp(-.40*i))
B('sk_led_a',type='screen',emit=1.25,p=(0,6.6,170.),wet=False); B('sk_led_b',type='screen',emit=1.15,p=(2,3.2,150.),wet=False); B('sk_led_c',type='screen',emit=1.2,p=(1,1.5,120.),wet=False)
def cell(mat): p=MT.REG[mat]['p']; return float(p[0]),float(p[1])
def skin(m,fn,z0,nf,mat,step=4,fh=None,crease=26.):
    """facade whose outline changes with height: fn(z)->(K,2). Whole window cells per edge, taken from the first outline"""
    b,f=cell(mat); fh=fh or f; P=A3(fn(z0)); K=len(P); L=np.linalg.norm(np.roll(P,-1,0)-P,axis=1); nc=np.maximum(1,np.round(L/b)); u=np.r_[0,np.cumsum(nc)]*b+b*(int(abs(P[0,0]*7+z0))%40); ks=list(range(0,nf,step))+[nf]; i=np.arange(K); j=(i+1)%K; q=np.arange(K)*4; T=np.stack([np.c_[q,q+1,q+2],np.c_[q,q+2,q+3]],1).reshape(-1,3); v0=1+round(z0/f); o=np.ones(K)
    def nrm(P): e=np.roll(P,-1,0)-P; n=np.c_[e[:,1],-e[:,0]]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); a=np.roll(n,1,0); s=(a*n).sum(1)>np.cos(np.radians(crease)); mt=(a+n)/np.maximum(np.linalg.norm(a+n,axis=1,keepdims=True),1e-9); return np.where(s[i,None],mt[i],n[i]),np.where(s[j,None],mt[j],n[i])
    for a,c in zip(ks[:-1],ks[1:]):
        za,zc=z0+a*fh,z0+c*fh; Pa,Pc=A3(fn(za)),A3(fn(zc)); na,nb=nrm(Pa); v=np.stack([np.c_[Pa[i],o*za],np.c_[Pa[j],o*za],np.c_[Pc[j],o*zc],np.c_[Pc[i],o*zc]],1); uv=np.stack([np.c_[u[:-1],o*(v0+a)*f],np.c_[u[1:],o*(v0+a)*f],np.c_[u[1:],o*(v0+c)*f],np.c_[u[:-1],o*(v0+c)*f]],1); N=np.stack([np.c_[na,o*0],np.c_[nb,o*0],np.c_[nb,o*0],np.c_[na,o*0]],1); m.add(v.reshape(-1,3),T,mat,uv.reshape(-1,2),N.reshape(-1,3))
    return z0+nf*fh
def tier(m,P,z,nf,mat,**k): return skin(m,lambda q:P,z,nf,mat,step=nf,**k)
def superell(a,b,p,K): t=(np.arange(K)+.5)/K*2*np.pi; c,s=np.cos(t),np.sin(t); return np.c_[a*np.sign(c)*np.abs(c)**(2/p),b*np.sign(s)*np.abs(s)**(2/p)]
def bays(w,d,mat): b,_=cell(mat); return rect(max(1,round(w/b))*b,max(1,round(d/b))*b)
def base(m,P,h=7.,col='sk_black',canopy=None):
    """glazed entrance hall with warm soffit"""
    ringb(m,P,0,.5,.3,'sk_black'); z=skin(m,lambda q:P,.0,1,'sk_hall',step=1,fh=h); ringb(m,P,h-.25,h+.55,.5,col);
    if canopy: lo,hi=P.min(0),P.max(0); w=(hi[0]-lo[0])*canopy; bx(m,-w/2,w/2,lo[1]-3.6,lo[1]+.2,4.4,4.75,'sk_steel'); bx(m,-w/2+.2,w/2-.2,lo[1]-3.4,lo[1],4.36,4.41,'sk_soffit')
    for x in np.linspace(-10,10,4): m.light((x,P.min(0)[1]-2.5,4.2),(1,.62,.32),60,.2,cone=70,rng=20)
    return h+.55
def beacons(m,pts): boxes(m,A3(pts),(.3,.3,.4),'beacon_red')
def glowcore(m,P,z,h,kind='c',n=8,at=(0,0)):
    """backlit inner wall, brightest at the foot"""
    q=np.linspace(0,h,n+1)
    for i in range(n): sweep(m,P,[(0,z+q[i]),(0,z+q[i+1])],f'sk_core_{kind}{i}',at=at)
def roofdeck(m,P,z,rng,w,d,mat='sk_black',h=1.3,fill=.6,at=(0,0)): m.cap(A3(P)+at,z,'roof'); parapet(m,P,z,h,mat,at=at); plant(m,w,d,z,rng,at,fill)
# ---------------------------------------------------------------- 1 spindle: swells, then draws in to an open lantern and a needle
def spindle(seed=0):
    m=Mesh(); H=292.; K=44; f=lambda z:superell(1,1,3.4,K)*(15.6+2.6*np.sin(np.pi*min(1.,z/H*1.25+.12))-(3.2*max(0.,(z/H-.52)/.48)**1.7)); z=base(m,f(0),8,'sk_alu',.8); nf=int((H-z)/4); zt=skin(m,f,z,nf,'sk_blue',3); Z=np.arange(z,zt+.1,12.); G=np.stack([np.c_[f(q)*1.022,np.full(K,q)] for q in Z]); k=np.arange(0,K,2); rods(m,G[:-1][:,k].reshape(-1,3),G[1:][:,k].reshape(-1,3),.20,'sk_alu')
    for q in np.arange(z+48,zt-10,48.): louvre(m,f(q),q,q+3.6,'sk_steel','sk_black',.5,.45)
    # open crown: the ribs run on past the roof and end in one long slanted cut, no spire
    P0=f(zt); m.cap(P0,zt,'roof'); P=P0*1.022; e=np.array([.8,-.6]); T=zt+7+31*((P@e)/np.abs(P@e).max()+1)/2; j=np.roll(np.arange(K),-1); rods(m,np.c_[P[k],np.full(len(k),zt)],np.c_[P[k],T[k]],.18,'sk_alu'); top=np.c_[P,T]; rods(m,top,top[j],.38,'sk_alu'); rods(m,np.c_[P*.98,T-1.],np.c_[P[j]*.98,T[j]-1.],.11,'sk_pearl')
    for q in np.arange(zt+5,T.max()-2,5.):
        g=(T>q+.4)&(T[j]>q+.4); o=np.full(K,q)
        if g.any(): rods(m,np.c_[P,o][g],np.c_[P[j],o][g],.13,'sk_alu')
    glowcore(m,P0*.6,zt,13,'c'); m.cap(P0*.6,zt+13,'sk_black'); i=int(np.argmax(T)); beacons(m,[(*P[i],T[i]+.4),(*P[int(np.argmin(T))],T.min()+.4)]); return m
# ---------------------------------------------------------------- 2 ribbon: glass slab with one tall picture band per side
def ribbon(seed=0):
    m=Mesh(); P=bays(36,27,'sk_dark'); w,d=P[1]-P[0],P[2]-P[1]; w,d=w[0],d[1]; z=base(m,P,8,'sk_steel',.7); zt=tier(m,P,z,62,'sk_dark');
    for s in (-1,1):
        y=s*(d/2+.55); a,b=(-9.5,9.5) if s<0 else (9.5,-9.5); z0,z1=z+58,z+58+124; bx(m,-10.6,10.6,min(y,s*d/2),max(y,s*d/2)-(.06 if s>0 else -.06)*0,z0-1.2,z1+1.2,'sk_black'); m.quad((a,y+s*.04,z0),(b,y+s*.04,z0),(b,y+s*.04,z1),(a,y+s*.04,z1),'sk_led_a')
        for x in (-10.6,10.6): bx(m,x-.35,x+.35,min(s*d/2,s*(d/2+1.5)),max(s*d/2,s*(d/2+1.5)),z,zt+13,'sk_steel')
    fins(m,P,4.5,.22,.55,z,zt,'sk_steel'); roofdeck(m,P,zt,np.random.default_rng(3),w-6,d-6); Q=offs(P,-.3)
    for y in (-d/2,d/2): rods(m,[(-w/2,y,zt+4)],[(w/2,y,zt+15)],.28,'sk_steel'); X=np.linspace(-w/2,w/2,19); rods(m,np.c_[X,np.full(19,y),np.full(19,zt)],np.c_[X,np.full(19,y),zt+4+11*(X+w/2)/w],.12,'sk_steel')
    for x,h in ((-w/2,4),(w/2,15)): Y=np.linspace(-d/2,d/2,14); rods(m,np.c_[np.full(14,x),Y,np.full(14,zt)],np.c_[np.full(14,x),Y,np.full(14,zt+h)],.12,'sk_steel'); rods(m,[(x,-d/2,zt+h)],[(x,d/2,zt+h)],.26,'sk_steel')
    glowcore(m,rect(w-7,d-7),zt,9,'v'); m.cap(rect(w-7,d-7),zt+9,'sk_black'); beacons(m,[(w/2,-d/2,zt+15.4),(w/2,d/2,zt+15.4)]); return m
# ---------------------------------------------------------------- 3 cairn: five shifted blocks with glowing garden floors between
def cairn(seed=0):
    m=Mesh(); r=np.random.default_rng(12); z=0.; S=[(36,30,0,0,13,'sk_whitew'),(30,34,2.4,-1,12,'sk_bronze'),(36,26,-2.2,1.2,13,'sk_whitew'),(28,32,1.6,.6,11,'sk_bronze'),(32,24,-1.2,-1.4,10,'sk_whitew')]
    for i,(w,d,x,y,nf,mt) in enumerate(S):
        P=bays(w,d,mt)+[x,y]
        if i==0: z=base(m,P,8,'sk_paint',.7)
        else:
            Q=rect(min(w,S[i-1][0])-7,min(d,S[i-1][1])-7)+[(x+S[i-1][2])/2,(y+S[i-1][3])/2]; skin(m,lambda q:Q,z,1,'sk_hall',step=1,fh=5.6); O=bays(S[i-1][0],S[i-1][1],S[i-1][5])+[S[i-1][2],S[i-1][3]]; rail(m,O,z,post=2.5); c,_,_,_=along(offs(O,-1.6),2.6); [bush(m,(*q,z+.3),r.uniform(.7,1.25),46,r,'sk_leaf',.36) for q in c if r.random()<.6]; z+=5.6; m.cap(P[::-1],z-.02,'sk_soffit_c' if i%2 else 'sk_soffit',True) if False else fan(m,P,z-.04,'sk_soffit',True)
        ringb(m,P,z-.1,z+.8,.35,'sk_paint' if 'white' in mt else 'sk_brass'); z=tier(m,P,z+.8,nf,mt); ringb(m,P,z-.2,z+.7,.3,'sk_paint' if 'white' in mt else 'sk_steel'); m.cap(P,z,'sk_deck'); z+=.02
    P=bays(S[-1][0],S[-1][1],S[-1][5])+[S[-1][2],S[-1][3]]; parapet(m,P,z,1.3,'sk_paint'); plant(m,20,14,z,r,(-1.2,-1.4),.7); beacons(m,[(*P[0],z+1.6),(*P[2],z+1.6)]); return m
# ---------------------------------------------------------------- 4 crownstone: lit limestone tower with a green copper roof and an open bell storey
def crownstone(seed=0):
    m=Mesh(); r=np.random.default_rng(5); corn=lambda P,z,s=1.:sweep(m,P,[(0,z-1.2*s),(.35*s,z-1.*s),(.45*s,z-.4*s),(1.0*s,z-.1*s),(1.0*s,z+.35*s),(0,z+.4*s)],'sk_lime')
    def notch(w,d,c): a,b=w/2,d/2; return A3([[-a+c,-b],[a-c,-b],[a-c,-b+c],[a,-b+c],[a,b-c],[a-c,b-c],[a-c,b],[-a+c,b],[-a+c,b-c],[-a,b-c],[-a,-b+c],[-a+c,-b+c]])
    P0=bays(38.4,33.6,'sk_stone'); z=base(m,P0,8.5,'sk_lime',.45); z=tier(m,P0,z,11,'sk_stone'); corn(P0,z); m.cap(P0,z,'sk_deck'); z1=z; Ps=[P0]
    for w,d,c,nf in ((31.2,28.8,2.4,17),(24.,24.,2.4,12)):
        P=notch(w,d,c); z=tier(m,P,z,nf,'sk_stone'); corn(P,z); m.cap(P,z,'sk_deck'); sweep(m,P,[(-.5,z+.4),(-.5,z+1.5),(-.9,z+1.5),(-.9,z+.4)],'sk_lime')
        Ps.append(P)
    for P,zz,s in ((P0,z1,1.),(Ps[1],z1+17*3.9,.8)):
        for x,y in rect(np.ptp(P[:,0])-3,np.ptp(P[:,1])-3): bx(m,x-1.1*s,x+1.1*s,y-1.1*s,y+1.1*s,zz,zz+4.5*s,'sk_lime'); m.lathe([(1.45*s,0),(1.5*s,.35*s),(1.2*s,.5*s),(.02,.55*s)],'sk_copper',4,(x,y,zz+4.5*s),False)
        for a in range(4):
            c,sn=np.cos(a*np.pi/2),np.sin(a*np.pi/2); q=np.array([0,-(np.ptp(P[:,1]) if a%2==0 else np.ptp(P[:,0]))/2+1.2])
            for o in (-7.,0,7.): p=np.array([c*o-sn*q[1],sn*o+c*q[1]]); m.light((*p,zz+.6),WARM,70,.15,d=(-p[0]*.10,-p[1]*.10,1),cone=34,rng=42)
    O=ngon(8,9.6,np.pi/8); z=z+.1; zb=z; sweep(m,O,[(0,z),(0,z+3.2)],'sk_lime'); corn(O,z+3.2,.6); z+=3.4; a=np.arange(16)*np.pi/8+np.pi/16*0; bx_=np.c_[np.cos(a)*8.6,np.sin(a)*8.6]; boxes(m,np.c_[bx_,np.full(16,z+4.4)],(1.25,1.25,8.8),'sk_lime',a+np.pi/2); glowcore(m,ngon(16,6.0),z,8.8,'w'); fan(m,O,z+8.8,'sk_lime',True); corn(O,z+9.6,.7); z+=9.9; fan(m,O,z,'sk_deck')   # a second, smaller ring of tall slim columns under a wide flat bronze disc: no pyramid, no spire
    k=np.arange(12)*np.pi/6; boxes(m,np.c_[np.cos(k)*6.6,np.sin(k)*6.6,np.full(12,z+5.6)],(.62,.62,11.2),'sk_lime',k+np.pi/2); glowcore(m,ngon(16,4.2),z,11.2,'w'); m.lathe([(4.2,0),(8.2,.25),(8.9,.7),(8.9,1.25),(8.3,1.5),(.02,1.7)],'sk_brass',36,(0,0,z+11.2),True); m.lathe([(7.4,0),(7.4,.05)],'sk_soffit',36,(0,0,z+11.35),True); z+=12.9; rods(m,[(0,0,z)],[(0,0,z+3.2)],.16,'sk_mast',6); beacons(m,[(0,0,z+3.4)]); return m
# ---------------------------------------------------------------- 5 reed: bundle of round shafts with cut tops
def reed(seed=0):
    m=Mesh(); R=[(0,0,10.2,70),(12.6,4.6,8.2,61),(-9.8,9.4,8.4,54),(4.2,-12.6,8.0,47),(-12.6,-4.8,7.6,39)]; bd,fl=cell('sk_blue')
    for i,(x,y,r,nf) in enumerate(R):
        K=int(round(2*np.pi*r/bd)); P=ngon(K,r)+[x,y]; z=skin(m,lambda q:P,0,1,'sk_hall',step=1,fh=8.); mt='sk_dark' if i%2 else 'sk_blue'; zt=skin(m,lambda q:P,z,nf,mt,step=nf); ang=[2.2,.6,3.4,5.2,4.][i]; e=np.array([np.cos(ang),np.sin(ang)]); h=lambda Q:zt+4+ (((Q-[x,y])@e)/r+1)*6.5; j=np.roll(np.arange(K),-1); T=h(P); m.add(np.concatenate([np.c_[P,np.full(K,zt)],np.c_[P,T]]),np.r_[np.c_[np.arange(K),j,K+j],np.c_[np.arange(K),K+j,K+np.arange(K)]],'sk_steel'); m.cap(P,zt+3,'roof'); q=np.c_[P*1.,T]; rods(m,q,q[j],.20,'sk_alu'); rods(m,np.c_[(P-[x,y])*.97+[x,y],T-1.1],np.c_[(P-[x,y])[j]*.97+[x,y],T[j]-1.1],.10,'sk_cool' if i in(0,2,4) else 'sk_teal'); glowcore(m,ngon(20,r*.55)+[x,y],zt+3,6,'c'); m.cap(ngon(20,r*.55)+[x,y],zt+9,'sk_black')
        k=np.arange(0,K,4); rods(m,np.c_[(P[k]-[x,y])*1.012+[x,y],np.full(len(k),8.)],np.c_[(P[k]-[x,y])*1.012+[x,y],np.full(len(k),zt+3)],.10,'sk_alu')
        for zz in np.arange(60,zt-20,64.): ringb(m,P,zz,zz+3.4,.18,'sk_black')
        beacons(m,[(*(np.array([x,y])+e*r*.97),zt+17.6)])
    return m
# ---------------------------------------------------------------- 6 lattice: glass body inside a load bearing diagonal net
def lattice(seed=0):
    m=Mesh(); P=bays(30,30,'sk_dark'); w=np.ptp(P[:,0]); z=base(m,P,8,'sk_alu',.6); zt=tier(m,P,z,58,'sk_dark'); n=4; s=w/n; h=s*1.9; Z=np.arange(0,zt+30,h); Z=Z[:int((zt+26)//h)+1]; o=w/2+1.0
    for a in range(4):
        c,sn=np.cos(a*np.pi/2),np.sin(a*np.pi/2); t=lambda X,z_:np.c_[c*X+sn*o,sn*X-c*o,z_]; X=(np.linspace(-o,o,n+1));
        for k,(z0,z1) in enumerate(zip(Z[:-1],Z[1:])):
            for i in range(n): x0,x1=X[i],X[i+1]; xm=(x0+x1)/2; zm=(z0+z1)/2; A=t(np.array([x0,x1,xm,xm]),np.array([z0,z0,zm,zm])); B_=t(np.array([xm,xm,x0,x1]),np.array([zm,zm,z1,z1])); rods(m,A,B_,.34,'sk_alu')
            zz=np.full(n+1,z1); q=t(X,zz);
            if k%2: rods(m,q[:-1],q[1:],.20,'sk_alu')
        if a%2==0: q=np.concatenate([t(X[1:-1],np.full(n-1,zz)) for zz in Z[4::2]]); boxes(m,q,(.42,.42,.42),'sk_cool')
    roofdeck(m,P,zt,np.random.default_rng(8),w-9,w-9); glowcore(m,rect(w*.58,w*.58),zt,18,'c'); m.cap(rect(w*.58,w*.58),zt+18,'sk_black'); zc=Z[-1]; sweep(m,rect(2*o,2*o),[(-.5,zc-.4),(.4,zc-.4),(.4,zc+.5),(-.5,zc+.5),(-.5,zc-.4)],'sk_alu'); beacons(m,[(o,o,zc+.8),(-o,-o,zc+.8)]); return m
# ---------------------------------------------------------------- 7 sail: lens plan, one edge rises in a long curve, colour lines that change with height
def sail(seed=0):
    m=Mesh(); L,D=50.,21.; K=20; x=np.linspace(-1,1,K+1); lens=lambda a:np.r_[np.c_[x*L/2,-(1-x**2)*D/2-1.2],np.c_[x[::-1]*L/2,(1-x[::-1]**2)*D/2+1.2]]; P=lens(0); z=base(m,P,8,'sk_alu',.4); z=skin(m,lambda q:P,z,38,'sk_blue',step=38); zb=z; Hc=84.
    def f(q): t=np.clip((q-zb)/Hc,0,1); lim=-L/2+L*.93*t**1.55; Q=P.copy(); s=(Q[:,0]+L/2)/L; X=lim+s*(L/2-lim); y=(1-(2*X/L)**2)*D/2+1.2; return np.c_[X,np.where(Q[:,1]<0,-1,1)*np.maximum(y,1.2)]
    zt=skin(m,f,z,20,'sk_blue',2)
    m.cap(f(zt),zt,'sk_black'); i=0
    for q in np.arange(26,zt-2,12.): t=(q-26)/(zt-28); Q=P if q<zb else f(q); ringb(m,Q,q-.10,q+.10,.42,f'sk_grad{int(round(t*8))}',.30); ringb(m,Q,q+.10,q+.34,.46,'sk_alu')
    G=[(*f(q)[0],q) for q in np.linspace(zb,zt,22)]; G=A3(G); rods(m,G[:-1],G[1:],.42,'sk_alu',6); rods(m,[(L/2-1,0,zt)],[(L/2-1,0,zt+17)],.3,'sk_mast',6); beacons(m,[(L/2-1,0,zt+17.3)]); return m
# ---------------------------------------------------------------- 8 abacus: rounded homes slab, a thin white deck on every floor, red crown rings
def abacus(seed=0):
    m=Mesh(); r=np.random.default_rng(9); P=rrect(46,20,9.6,5); z=base(m,P,7,'sk_paint',.5); z0=z; nf=54; z=skin(m,lambda q:P,z,nf,'sk_home',step=nf); O=offs(P,1.5)
    for i in range(nf): q=z0+i*3.2; sweep(m,P,[(0,q-.22),(1.5,q-.16),(1.5,q+.06),(0,q+.06)],'sk_paint')
    for i in range(nf): q=z0+i*3.2; sweep(m,O,[(-.05,q+.10),(-.05,q+1.0)],'tb_rail')
    A,N,rt,_=along(P,6.4);
    for i in range(nf): q=z0+i*3.2; boxes(m,np.c_[A+N*.75,np.full(len(A),q+1.5)],(.12,1.4,2.9),'sk_paint',rt)
    m.cap(P,z,'roof'); plant(m,30,9,z,r,(0,0),.75);
    for k in range(4): q=z+1.4+k*2.6; ringb(m,offs(P,-.6),q,q+1.5,.5,'sk_steel',-.15); ringb(m,offs(P,-.6),q+1.5,q+1.72,.42,'sk_crimson',.0)
    A,N,rt,_=along(offs(P,-.6),4.); boxes(m,np.c_[A,np.full(len(A),z+5.5)],(.3,.5,11.),'sk_steel',rt); beacons(m,[(20,0,z+11.4),(-20,0,z+11.4)]); return m
# ---------------------------------------------------------------- 9 terraces: stepped waterfront hotel with planted balconies
def terraces(seed=0):
    m=Mesh(); r=np.random.default_rng(21); W=54.4; z=0.; d0=34.; z=base(m,rect(W,d0),7.5,'sk_paint',.5); y1=d0/2
    for k,nf in enumerate((4,4,4,4,5,6)):
        w=W-k*6.4; d=d0-k*4.2; P=bays(w,d,'sk_home'); P=P+[0,y1-P[:,1].max()]; za=z; z=tier(m,P,z,nf,'sk_home'); m.cap(P,z,'sk_deck'); O=offs(P,-.4); rail(m,O,z,post=2.5)
        for i in range(nf): q=za+i*3.2; sweep(m,P,[(0,q-.2),(1.3,q-.15),(1.3,q+.08),(0,q+.08)],'sk_paint'); sweep(m,offs(P,1.3),[(-.04,q+.1),(-.04,q+1.)],'tb_rail');
        A,N,rt,_=along(offs(P,-1.3),2.2); [bush(m,(*q,z+.25),r.uniform(.6,1.2),40,r,'sk_leaf',.34) for q in A if r.random()<.62]; A,N,rt,_=along(offs(P,.7),6.4); [bush(m,(*q,za+3.2*int(r.integers(0,nf))+.2),r.uniform(.45,.8),26,r,'sk_leaf',.30) for q in A if r.random()<.7]; ringb(m,P,z-.55,z-.42,.05,'sk_soffit')
    plant(m,14,8,z,r,(0,y1-7),.8); bx(m,-9,9,y1-9,y1-2,z,z+5,'sk_paint'); beacons(m,[(8,y1-3,z+5.3)]); return m
# ---------------------------------------------------------------- 10 needle: very slim white tower, corner piers run past the roof into a mast
def needle(seed=0):
    m=Mesh(); w=18.; c=3.; a=w/2; P=A3([[-a+c,-a],[a-c,-a],[a-c,-a+1],[a,-a+c],[a,a-c],[a-c,a-1],[a-c,a],[-a+c,a],[-a+c,a-1],[-a,a-c],[-a,-a+c],[-a+c,-a+1]]); P=rect(w,w); z=base(m,P,9,'sk_paint',.8); n=0
    for nf in (24,24,20):
        z=tier(m,P,z,nf,'sk_white'); zz=z; skin(m,lambda q:rect(w-3,w-3),z,1,'sk_hall',step=1,fh=6.); fan(m,P,z,'sk_paint'); z+=6.; fan(m,P,z-.03,'sk_soffit_c',True); boxes(m,np.c_[rect(w-1.2,w-1.2),np.full(4,zz+3)],(1.2,1.2,6.),'sk_paint')
    zt=z; m.cap(P,zt,'roof'); boxes(m,np.c_[rect(w+.6,w+.6),np.full(4,(zt+30)/2)],(1.5,1.5,zt+30),'sk_paint');
    for q in (zt+9.5,zt+19.5,zt+29.5): sweep(m,rect(w+.6,w+.6),[(-.5,q-.5),(.4,q-.5),(.4,q+.5),(-.5,q+.5),(-.5,q-.5)],'sk_paint')
    glowcore(m,rect(w*.5,w*.5),zt,26,'c'); m.cap(rect(w*.5,w*.5),zt+26,'sk_black'); q=np.c_[rect(w+.6,w+.6),np.full(4,zt+30)]; rods(m,q,[[0,0,zt+42]]*4,.22,'sk_mast',5); rods(m,[(0,0,zt+20)],[(0,0,zt+58)],.42,'sk_mast',8); rods(m,[(0,0,zt+58)],[(0,0,zt+78)],.18,'sk_mast',6); beacons(m,[(0,0,zt+78.3),(a,a,zt+30.8),(-a,-a,zt+30.8)]); return m
NAMES=dict(spindle=(37,37,378),ribbon=(36,27,271),cairn=(37,35,262),crownstone=(39,34,236),reed=(42,40,304),lattice=(33,33,266),sail=(50,24,254),abacus=(49,23,191),terraces=(57,37,98),needle=(20,20,372))
