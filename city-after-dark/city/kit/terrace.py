"""Foreground architecture for the high views: corner_house() (glass corner building with restaurant floors and terrace) and roof_old(seed,h) (five old block tops with rich roofs)."""
from mesh import *; import mats as MT
from terrace_lib import *
MT.facade('ter_podfac',col=(.11,.10,.09),rough=.6,bay=2.4,floor=5.2,winx=.74,winy=.62,sill=.2,mull=2,lit=.45,span=3,corr=.3,temp=1,recess=.35,mw=.05,wavy=.015,f0=.08,emit=.8)
MT.facade('ter_back',col=(.12,.11,.10),rough=.6,bay=2.6,floor=5.2,winx=.5,winy=.6,sill=.2,mull=2,lit=.35,span=2,corr=.1,temp=0,recess=.3,mw=.05,wavy=.015,f0=.08)
FH=5.2
def _people(n,pose,s0=0,cloth=None): return [person(s0+i,pose,cloth) for i in range(n)]
# ======================================================================= A: corner house
def _facade(m,FP):
    top=4*FH; Lf,La=20.,6*np.pi/2; S1=Lf+La; piers=[0.,5.,10.,15.,20.]+[S1+4.8*i for i in range(6)]; arc=[Lf+La*i/6 for i in range(1,6)]; mids=[2.5,7.5,12.5,17.5]+[S1+2.4+4.8*i for i in range(5)]; z0,z1=-10.4,top+.35
    def posts(S,w,d,off,mat,a=z0,b=z1): S=np.array(S); C=FP.at(S,off); boxes(m,np.c_[C,np.full(len(S),(a+b)/2)],(w,d,b-a),mat,FP.ang(S))
    posts(piers,.40,.42,.12,'ter_bronze'); posts([p-.235 for p in piers[1:]]+[p+.235 for p in piers[:-1]],.035,.16,.36,'ter_bronze_hi'); posts(piers,.10,.10,.36,'ter_bronze'); posts(arc,.13,.34,.10,'ter_bronze'); posts(arc,.035,.10,.31,'ter_bronze_hi'); posts(mids,.085,.24,.06,'ter_bronze',0); posts([p+o for p in mids for o in(-.055,.055)],.012,.05,.20,'ter_bronze_hi',0)
    side=[S1+4.8*i+1.2*j for i in range(5) for j in(1,3)]; posts(side,.055,.20,.10,'ter_bronze',0)
    st=np.sort(np.array(piers+arc+mids+side)); E=FP.L
    for f in range(4):
        z=f*FH; g0,g1=z+.14,z+4.16
        P=FP.at(st,0.); A,B=P[:-1],P[1:]; K=len(A); g=RG(f+3)
        for za,zb in((g0,g1),):   # panes, each very slightly out of plane like real glazing
            N=FP.nr((st[:-1]+st[1:])/2); t=g.normal(0,.006,(K,3)); V=np.stack([np.c_[A+N*t[:,:1],np.full(K,za)],np.c_[B+N*t[:,1:2],np.full(K,za)],np.c_[B+N*t[:,2:3],np.full(K,zb)],np.c_[A,np.full(K,zb)]],1); b=np.arange(K)*4; m.add(V.reshape(-1,3),np.r_[np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]],'ter_glass')
        tz=z+(3.05 if f==0 else 1.62); Q=FP.at(st,.03); bars(m,np.c_[Q[:-1],np.full(K,tz)],np.c_[Q[1:],np.full(K,tz)],.13,.075,'ter_bronze')
        for zz,h in((g0,.09),(g1,.10)): bars(m,np.c_[Q[:-1],np.full(K,zz)],np.c_[Q[1:],np.full(K,zz)],.16,h,'ter_bronze')
        # spandrel: panel, channels, joints, drip edge
        s0,s1=z+4.18,z+FH+.10; band(m,FP,0,E,-.10,.07,s0,s1,'ter_spandrel'); band(m,FP,0,E,-.05,.17,s0-.02,s0+.09,'ter_bronze'); band(m,FP,0,E,-.05,.20,s1-.10,s1+.02,'ter_bronze'); j=np.sort(np.r_[st[(st*10%10>0)|True]]); C=FP.at(j,.075); boxes(m,np.c_[C,np.full(len(j),(s0+s1)/2)],(.018,.02,s1-s0),'black',FP.ang(j)); k=np.arange(.4,E,.8); C=FP.at(k,.075); boxes(m,np.c_[C,np.full(len(k),s0+.17)],(.022,.012,.022),'ter_steel',FP.ang(k))
    # crown: parapet, projecting cornice with brackets, glass balustrade behind
    band(m,FP,0,E,-.35,.12,top+.10,top+1.15,'ter_spandrel'); band(m,FP,0,E,-.45,.62,top+1.12,top+1.26,'ter_bronze'); band(m,FP,0,E,-.42,.52,top+1.02,top+1.12,'ter_bronze'); band(m,FP,0,E,-.40,.66,top+1.26,top+1.285,'ter_bronze_hi'); k=np.r_[np.arange(.62,20,1.25),20+np.arange(.4,La,.785),np.arange(S1+.6,E,1.2)]; C=FP.at(k,.30); boxes(m,np.c_[C,np.full(len(k),top+.86)],(.10,.40,.34),'ter_bronze',FP.ang(k)); C=FP.at(k,.46); boxes(m,np.c_[C,np.full(len(k),top+.72)],(.13,.10,.16),'ter_bronze_hi',FP.ang(k))
    q=np.arange(.1,E,1.25); C=FP.at(q,-.55); rods(m,np.c_[C,np.full(len(q),top+1.1)],np.c_[C,np.full(len(q),top+2.15)],.022,'ter_steel',6); A=np.c_[FP.at(q,-.55),np.full(len(q),0)]; b=np.arange(len(q)-1)*4; m.add(np.stack([A[:-1]+A_(0,0,top+1.32),A[1:]+A_(0,0,top+1.32),A[1:]+A_(0,0,top+2.08),A[:-1]+A_(0,0,top+2.08)],1).reshape(-1,3),np.r_[np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]],'ter_railglass'); sweep(m,FP,.1,E-.1,-.55,top+2.17,.028,'ter_steel')
    # below the terrace slab: solid storeys
    q=FP.samp(0,E); I=FP.at(q,-.02); K=len(q); b=np.arange(K-1)*4; m.add(np.stack([np.c_[I[:-1],np.full(K-1,-10.4)],np.c_[I[1:],np.full(K-1,-10.4)],np.c_[I[1:],np.full(K-1,.12)],np.c_[I[:-1],np.full(K-1,.12)]],1).reshape(-1,3),np.stack([np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]],1).reshape(-1,3),'ter_podfac',np.stack([np.c_[q[:-1],np.full(K-1,-10.4)],np.c_[q[1:],np.full(K-1,-10.4)],np.c_[q[1:],np.full(K-1,0.)],np.c_[q[:-1],np.full(K-1,0.)]],1).reshape(-1,2))
    return st,piers,arc,mids
def _shell(m,FP):
    top=4*FH; q=FP.samp(); I=FP.at(q,-.12); foot=np.r_[I,[(0-.12,30),(-26,30)]] if False else np.r_[I,[(-26,30)]]
    fl=['ter_floor_in','ter_floor_in','ter_floor_in','ter_floor_in']
    for f in range(4):
        z=f*FH; m.cap(foot,z+.02,fl[f]); m.cap(foot,z+4.18,'ter_ceiling')
    m.cap(foot,top+.12,'ter_gravel'); m.cap(foot,-10.4,'ter_podium')
    m.box((-26.15,15,(top-10.4)/2),(.3,30,top+10.4+1.2),'ter_back'); m.box((-13,30.15,(top-10.4)/2),(26.3,.3,top+10.4+1.2),'ter_back')
    for f,mt in enumerate(('ter_wall_warm','ter_wall_plaster','ter_walnut','ter_wall_plaster')):   # core
        z=f*FH; m.prism([(-26,9),(-9,9),(-9,30),(-26,30)],z,z+4.2,mt); boxes(m,[(-17.5,8.97,z+.09),(-8.97,19.5,z+.09)],[(17,.05,.18),(.05,21,.18)],'ter_walnut'); boxes(m,[(-17.5,8.8,z+3.92),(-8.8,19.5,z+3.92)],[(17,.36,.10),(.36,21,.10)],'ter_ceiling'); m.quad((-26,8.66,z+3.985),(-9,8.66,z+3.985),(-9,8.95,z+3.985),(-26,8.95,z+3.985),'ter_cove' if f<2 else 'ter_glow'); m.quad((-8.95,9,z+3.985),(-8.66,9,z+3.985),(-8.66,30,z+3.985),(-8.95,30,z+3.985),'ter_cove' if f<2 else 'ter_glow')
        for x in(-22,-16,-10):
            if f!=0 or x!=-16: m.lathe([(.24,z+.02),(.24,z+.10),(.21,z+.16),(.21,z+3.8),(.27,z+3.95),(.30,z+4.18)],'ter_wall_plaster' if f%2 else 'ter_walnut',20,(x,5.9,0))
        for y in(13,19,25): m.lathe([(.24,z+.02),(.24,z+.10),(.21,z+.16),(.21,z+3.8),(.27,z+3.95),(.30,z+4.18)],'ter_wall_plaster' if f%2 else 'ter_walnut',20,(-5.6,y,0))
        # ceiling beams, downlights, sprinkler/duct run
        X=np.arange(-24.5,-6,2.5); bars(m,np.c_[X,np.full(len(X),.3),np.full(len(X),z+4.08)],np.c_[X,np.full(len(X),8.6),np.full(len(X),z+4.08)],.16,.2,'ter_walnut' if f!=1 else 'ter_ceiling'); Y=np.arange(9.5,29.5,2.4); bars(m,np.c_[np.full(len(Y),-8.6),Y,np.full(len(Y),z+4.08)],np.c_[np.full(len(Y),-.3),Y,np.full(len(Y),z+4.08)],.16,.2,'ter_walnut' if f!=1 else 'ter_ceiling')
        D=[(x+1.25,y,z+4.165) for x in X for y in(1.6,4.4,7.2)]+[(x,y+1.2,z+4.165) for y in Y for x in(-1.8,-4.6,-7.4)]; rods(m,D,np.array(D)-A_(0,0,.03),.055,'ter_bronze',10); D=np.array(D)[RG(f).random(len(D))<(.75 if f<3 else .3)]; rods(m,D-A_(0,0,.02),D-A_(0,0,.034),.040,'ter_globe',8); balls(m,D-A_(0,0,.03),A_(.038,.038,.008),'ter_globe',0)
def _paint(m,x,y,z,w,h,face,g,axis='y'):
    c=[f'ter_book{k}' for k in g.permutation(6)[:3]]; fr='ter_brass'
    if axis=='y': boxes(m,[(x,y-.03,z)],(w+.08,.05,h+.08),fr); boxes(m,[(x,y-.055,z)],(w,.02,h),c[0]); boxes(m,[(x+g.uniform(-.2,.2)*w,y-.068,z+g.uniform(-.2,.2)*h) for _ in range(3)],[(w*g.uniform(.15,.6),.006,h*g.uniform(.1,.5)) for _ in range(3)],c[1])
    else: boxes(m,[(x+.03,y,z)],(.05,w+.08,h+.08),fr); boxes(m,[(x+.055,y,z)],(.02,w,h),c[0]); boxes(m,[(x+.068,y+g.uniform(-.2,.2)*w,z+g.uniform(-.2,.2)*h) for _ in range(3)],[(.006,w*g.uniform(.15,.6),h*g.uniform(.1,.5)) for _ in range(3)],c[1])
def _sconce(m,p,face,_=0,power=0):
    x,y,z=p; dx,dy=face; rods(m,[(x+dx*.10,y+dy*.10,z-.14)],[(x+dx*.10,y+dy*.10,z+.14)],.05,'ter_shade',10); rods(m,[(x+dx*.10,y+dy*.10,z-.11)],[(x+dx*.10,y+dy*.10,z+.11)],.056,'ter_glow_hi',10); boxes(m,[(x+dx*.03,y+dy*.03,z)],(.06,.06,.12),'ter_brass')
    if power: m.light((x+dx*.16,y+dy*.16,z),(1,.55,.23),power,.05,rng=5.)
def _interiors(m,FP):
    g=RG(77); sit=_people(12,'sit'); st=_people(10,'stand',40); tk=_people(8,'talk',60); gl=_people(8,'glass',80); wt=_people(3,'waiter',95,'ter_cl_white')
    def put(L,x,y,z,a): m.merge(L[g.integers(len(L))],xform((x,y,z),a))
    # ---- floor 0: restaurant with bar
    z=.02; bottleshelf(m,g,-21.4,-13.4,8.96,z+1.15,6,.42); boxes(m,[(-17.4,8.75,z+.56)],(8.2,.45,1.1),'ter_walnut'); boxes(m,[(-17.4,6.75,z+.54)],(8.4,.55,1.06),'ter_walnut'); boxes(m,[(-17.4,6.68,z+1.10)],(8.7,.80,.05),'ter_marble'); X=np.arange(-21.4,-13.3,.16); bars(m,np.c_[X,np.full(len(X),6.46),np.full(len(X),z+.1)],np.c_[X,np.full(len(X),6.46),np.full(len(X),z+1.0)],.05,.04,'ter_oak'); m.quad((-21.5,6.42,z+1.065),(-13.3,6.42,z+1.065),(-13.3,6.34,z+1.065),(-21.5,6.34,z+1.065),'ter_cove'); rods(m,[(-21.5,6.2,z+.2)],[(-13.3,6.2,z+.2)],.022,'ter_brass')
    for x in np.arange(-20.9,-13.6,.82):
        a=g.normal(0,.25); m.merge(chair(2),xform((x,5.95,z),a))
        if g.random()<.55: m.merge(sit[g.integers(12)],xform((x,5.97,z+.30),np.pi+a))
    for x in np.arange(-20.6,-13.6,1.35): pendant(m,(x,6.7,z+2.15),z+4.1,.17)
    for x in(-20.,-17.4,-14.8): m.light((x,6.5,z+2.1),(1,.55,.23),28,.12,cone=80,rng=8.)
    for x in(-19.6,-16.2,-14.4): put(st,x,7.7,z,g.normal(0,.4))
    put(wt,-12.4,4.6,z,.8); put(wt,-22.6,3.1,z,-1.2); put(st,-9.9,1.5,z,.5); put(tk,-9.3,1.1,z,-2.2); put(gl,-8.6,1.6,z,2.0); put(tk,-16.6,3.0,z,1.0)
    for i,x in enumerate(np.arange(-24.6,-6,2.35)):
        for y in(1.75,4.25):
            if (x>-10.5 and y<2) : continue
            dinner(m,g,(x+g.normal(0,.12),y+g.normal(0,.1),z),kind=int(i%2),seats=4 if y>2 else 2 if g.random()<.6 else 4,occ=.62,ppl=sit)
    for y in np.arange(9.5,28.5,2.7):
        for x in(-2.0,-4.7,-7.4):
            if g.random()<.9: dinner(m,g,(x+g.normal(0,.1),y,z),kind=int(g.integers(0,2)),seats=4,occ=.55,ppl=sit)
    dinner(m,g,(-3.6,4.6,z),0,6,.8,ppl=sit)
    for x,y in((-23.3,3.0),(-11.2,4.4),(-4.2,5.2),(-4.6,15.5),(-4.6,23.)): globes(m,g,(x,y,z+2.95),z+4.1,7,.42,.7,(.09,.15),34.,8.)
    for x,y,k in((-25.2,.9,0),(-19.9,.8,1),(-14.6,.75,0),(-6.3,1.2,1),(-1.6,4.4,0),(-.95,12.,1),(-.95,21.,0)):
        pot(m,(x,y,z),.24,.5); (palm(m,g,(x,y,z+.45),13,1.35) if k==0 else tree(m,g,(x,y,z+.45),1.75,.58,900,.09,None,.03))
    for x in(-24.6,-12.4,-10.6): _paint(m,x,8.98,z+1.9,1.1,1.4,0,g)
    for x in(-25.5,-23.6,-11.5,-9.6): _sconce(m,(x,8.98,z+2.0),(0,-1),6)
    for y in(12,16,20,24,28): _paint(m,-8.98,y,z+1.9,1.3,1.5,0,g,'x'); _sconce(m,(-8.98,y+1.6,z+2.0),(1,0),6)
    boxes(m,[(-11.2,4.4,z+.004),(-4,17,z+.004)],[(4,5.5,.012),(5.5,20,.012)],'ter_rug')
    C=Mesh(); bottleshelf(C,g,-1.7,1.7,0,.75,7,.42,.30,'ter_glow'); boxes(C,[(0,-.2,.38)],(3.6,.42,.74),'ter_walnut'); boxes(C,[(s*1.8,-.2,1.9) for s in(-1,1)],(.14,.46,3.8),'ter_walnut'); C=frz(C); m.merge(C,xform((-8.97,11.3,z),np.pi/2)); boxes(m,[(-9.0,9.0,z+2.)],(.5,.5,4.0),'ter_walnut'); boxes(m,[(-7.6,7.9,z+.55)],(1.3,.5,1.1),'ter_walnut',.8); put(wt,-6.4,7.2,z,.8)
    # ---- floor 1: grand dining room
    z=FH+.02
    for x,y in((-22.6,4.4),(-16.2,4.2),(-9.9,4.4),(-4.4,6.2),(-4.6,15.8),(-4.6,24.)):
        ringlight(m,(x,y,z+2.75),z+4.1,.95,28,2,56.,9.5); globes(m,g,(x+g.uniform(-.2,.2),y-.2,z+3.1),z+4.1,9,.75,.8,(.08,.16),0.,6.)
    P=np.arange(-26,-9,.42); bars(m,np.c_[P,np.full(len(P),8.96),np.full(len(P),z+.9)],np.c_[P,np.full(len(P),8.96),np.full(len(P),z+3.7)],.05,.06,'ter_brass'); boxes(m,[(-17.5,8.95,z+.9)],(17,.10,.06),'ter_brass'); boxes(m,[(x,8.93,z+2.1) for x in(-23.8,-19.4,-13.,-10.4)],[(1.5,.05,2.4)]*4,'ter_wall_green')
    for x in(-24.9,-22.6,-20.5,-18.3,-14.2,-11.7,-9.4): _sconce(m,(x,8.9,z+2.2),(0,-1),6)
    m.quad((-17.4,8.9,z+.02),(-15.2,8.9,z+.02),(-15.2,8.9,z+2.7),(-17.4,8.9,z+2.7),'ter_glow_hi'); boxes(m,[(-17.45,8.88,z+1.36),(-15.15,8.88,z+1.36),(-16.3,8.88,z+2.74),(-16.3,8.87,z+1.36)],[(.12,.12,2.75),(.12,.12,2.75),(2.4,.12,.12),(.05,.05,2.7)],'ter_walnut')   # lit doorway
    for i,x in enumerate(np.arange(-24.,-6.5,2.6)):
        for y in(2.0,4.6,7.0):
            if (y<3 and -15<x<-9) or(y>6.5 and -18.5<x<-14): continue
            dinner(m,g,(x+g.normal(0,.12),y+g.normal(0,.1),z),kind=0 if (i+int(y))%3 else 2,seats=4,occ=.6,ppl=sit)
    for y in np.arange(9.5,28.5,2.8):
        for x in(-2.1,-5.0,-7.6): dinner(m,g,(x+g.normal(0,.1),y,z),kind=0,seats=4,occ=.55,ppl=sit)
    for x,y,a,L in((-14.0,1.25,.6,gl),(-13.2,1.0,-1.1,tk),(-12.6,1.75,2.4,gl),(-10.4,1.2,.4,st),(-9.8,1.5,-.9,tk),(-20.6,1.0,.2,gl),(-20.0,1.2,-1.2,tk),(-4.3,2.6,.8,gl),(-3.6,3.1,-1.8,tk),(-1.2,9.,1.4,st),(-18.,5.9,0,wt),(-7.,3.2,1.9,wt)): put(L,x,y,z,a)
    for x,y,k in((-25.1,1.0,0),(-23.6,.9,2),(-22.4,.8,1),(-17.2,.85,0),(-16.,.9,2),(-7.6,.9,1),(-6.4,1.2,0),(-2.4,3.6,2),(-1.0,7.4,0),(-1.,14.4,1),(-1.,20.4,0),(-1.,26.,1)):
        pot(m,(x,y,z),.28,.55,'ter_corten' if k else 'ter_planter'); (palm(m,g,(x,y,z+.5),15,1.75) if k==0 else tree(m,g,(x,y,z+.5),2.1,.72,1500,.09,None,.035) if k==1 else fronds(m,g,(x,y,z+.5),9,1.9,.34))
    for y in(12,17,22,27): _paint(m,-8.98,y,z+2.,1.8,1.5,0,g,'x'); _sconce(m,(-8.98,y+2.2,z+2.1),(1,0),6)
    # ---- floor 2: library lounge, lower light
    z=2*FH+.02; bookshelf(m,g,-25.6,-17.2,8.98,z+.1,9,.38); bookshelf(m,g,-15.2,-9.2,8.98,z+.1,9,.38); m.quad((-17.1,8.9,z+.1),(-15.3,8.9,z+.1),(-15.3,8.9,z+2.6),(-17.1,8.9,z+2.6),'ter_glow')
    for x,y,a in((-22.8,3.4,0),(-14.6,3.2,.1),(-4.6,8.,1.57),(-4.4,20,1.5)):
        X=xform((x,y,z),a); boxes(m,[(x,y,z+.005)],(4.2,3.6,.012),'ter_rug',a); m.merge(chair(4),X@xform((0,1.2,0))); m.merge(chair(3),X@xform((-1.6,-.9,0),2.6)); m.merge(chair(3),X@xform((1.5,-1.0,0),-2.5)); q=(X@A_(0,0,0,1))[:3]; m.lathe([(.01,.38),(.5,.38),(.52,.40),(.5,.42),(.01,.42)],'ter_marble',24,q); m.lathe([(.28,0),(.26,.02),(.05,.05),(.05,.38)],'ter_brass',12,q); m.merge(sit[g.integers(12)],X@xform((-.7,1.15,-.03))); m.merge(sit[g.integers(12)],X@xform((1.5,-1.0,-.03),-2.5)); q=(X@A_(1.65,1.35,0,1))[:3]; floorlamp(m,q,1.7,32.); q=(X@A_(-1.9,.6,0,1))[:3]; floorlamp(m,q,1.55,0.)
    for x,y in((-18.6,4.2),(-9.6,4.4),(-4.6,14.)): globes(m,g,(x,y,z+3.0),z+4.1,7,.45,.7,(.09,.16),44.,8.)
    for x,y,a,L in((-17.2,1.3,.3,gl),(-16.5,1.6,-1.4,tk),(-8.2,1.2,.5,st),(-3.1,3.3,.9,gl),(-20.4,7.6,3.,st),(-1.1,17,1.5,st)): put(L,x,y,z,a)
    for x,y,k in((-25.,1.0,1),(-19.7,.9,2),(-11.8,.9,0),(-5.4,1.6,2),(-1.7,5.4,1),(-1.,12.,0),(-1.,24.,2)): pot(m,(x,y,z),.27,.5); (palm(m,g,(x,y,z+.45),13,1.5) if k==0 else tree(m,g,(x,y,z+.45),1.9,.62,1100,.09,None,.03) if k==1 else fronds(m,g,(x,y,z+.45),9,1.8,.32))
    for a,b in((.3,1.2),(3.9,4.75),(5.25,6.3),(9.0,9.75),(10.25,11.0),(14.,14.75),(18.9,19.75),(29.7,30.5),(33.5,34.),(34.5,35.2),(38.4,39.),(43.,44.)): curtain(m,FP,a,b,z+.03,z+4.12,seed=int(a*10))
    # ---- floor 3: private rooms, mostly curtained, few lamps
    z=3*FH+.02
    for x in(-20.,-11.5): m.box((x,4.6,z+2.08),(.16,8.8,4.16),'ter_wall_plaster')
    m.box((-4.5,11.2,z+2.08),(9,.16,4.16),'ter_wall_plaster')
    for a,b in((.3,1.6),(2.6,4.7),(5.3,6.),(7.6,9.7),(10.3,12.2),(14.,14.7),(15.3,17.3),(19.,19.8),(20.3,21.4),(24.9,26.2),(29.8,31.8),(33.,34.),(36.8,38.9),(41.,43.6),(47.,48.6)): curtain(m,FP,a,b,z+.03,z+4.12,mat='ter_drape' if int(a)%3==0 else 'ter_sheer',seed=int(a*10)+1)
    for x,y,p in((-23.8,5.6,22),(-15.3,5.2,20),(-7.4,6.4,18),(-3.4,15.,0),(-6.5,24.,18)): floorlamp(m,(x,y,z),1.7,p); m.merge(chair(4),xform((x+1.7,y+1.6,z),0)); m.merge(chair(3),xform((x+1.4,y-1.4,z),2.7))
    globes(m,g,(-15.8,3.4,z+2.9),z+4.1,8,.5,.8,(.09,.15),34.,8.); globes(m,g,(-4.4,5.,z+2.9),z+4.1,7,.5,.8,(.09,.15),26.,8.)
    for x,y,a,L in((-16.4,1.2,.2,gl),(-15.7,1.5,-1.2,tk),(-6.,1.6,.4,st)): put(L,x,y,z,a)
    for x,y,k in((-25.,.9,1),(-21.,.9,0),(-18.6,.9,2),(-13.4,.8,0),(-12.4,.9,1),(-8.8,.9,2),(-3.,2.9,1),(-1.6,5.6,0),(-1.,10.,2),(-1.,20.,1)): pot(m,(x,y,z),.28,.5); (palm(m,g,(x,y,z+.45),14,1.7) if k==0 else tree(m,g,(x,y,z+.45),2.0,.70,1300,.09,None,.03) if k==1 else fronds(m,g,(x,y,z+.45),9,1.9,.34))
def _terrace(m,FP):
    g=RG(5); X1=7.; TP=Path.corner(-26,-14,X1,14,5.5); E=TP.L; q=TP.samp(); O=TP.at(q,-.02); poly=np.r_[O,[(-.5,14),(-.5,7),(-7,.5),(-26,.5)]]
    m.prism(poly,-.95,-.05,'ter_podium','ter_iron',bottom=True); band(m,TP,0,E,-1.02,.10,-.10,.045,'ter_wetstone'); band(m,TP,0,E,-.3,.05,-.50,-.10,'ter_podium'); band(m,TP,0,E,-.3,.10,-.96,-.86,'ter_podium'); j=np.arange(1.2,E,1.2); C=TP.at(j,-.46); boxes(m,np.c_[C,np.full(len(j),.046)],(.012,1.12,.004),'black',TP.ang(j))
    # deck boards
    pit=.145; B=[[] for _ in range(4)]; S=[[] for _ in range(4)]; r=5.5; yin=-14+1.0
    for i in range(int((14+13)/pit)):
        y=yin+pit*(i+.5);
        if y>13.9: break
        xe=X1-1.02; dy=(-14+r)-y; rr=r-1.02
        if dy>0: xe=X1-r+np.sqrt(max(rr*rr-dy*dy,0))
        xs=-26. if y<.2 else(-6.4 if y<6 else -.3); x=xs-g.uniform(0,2.)
        while x<xe:
            l=g.uniform(1.8,3.8); a,b=max(x,xs),min(x+l,xe); x+=l
            if b-a>.05: k=g.integers(0,4); B[k].append(((a+b)/2,y,-.018+g.normal(0,.0012))); S[k].append((b-a-.005,pit-.011,.036))
    for k in range(4): boxes(m,B[k],S[k],f'ter_deck{k}')
    band(m,FP,0,45,.02,.62,-.02,.012,'ter_wetstone')
    # railing: posts, glass, handrail, base shoe
    off=-.72; n=int(E/1.32); s=np.linspace(.15,E-.15,n+1); P=TP.at(s,off); a=TP.ang(s); z=lambda h:np.full(len(s),h);
    for o in(-.018,.018): t=np.c_[np.cos(a),np.sin(a)]; boxes(m,np.c_[P+t*o,z(.60)],(.012,.075,1.14),'ter_iron',a)
    boxes(m,np.c_[P,z(.06)],(.13,.16,.03),'ter_iron',a); A=P[:-1]+t[:-1]*.055; Bq=P[1:]-t[1:]*.055; K=len(A); b=np.arange(K)*4; m.add(np.stack([np.c_[A,np.full(K,.14)],np.c_[Bq,np.full(K,.14)],np.c_[Bq,np.full(K,1.02)],np.c_[A,np.full(K,1.02)]],1).reshape(-1,3),np.r_[np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]],'ter_railglass'); bars(m,np.c_[A,np.full(K,.14)],np.c_[Bq,np.full(K,.14)],.03,.035,'ter_iron'); bars(m,np.c_[A,np.full(K,1.03)],np.c_[Bq,np.full(K,1.03)],.025,.02,'ter_iron'); sweep(m,TP,.05,E-.05,off,1.185,.031,'ter_steel',10); rods(m,np.c_[P,z(1.1)],np.c_[P,z(1.17)],.011,'ter_steel',6); boxes(m,[(-25.95,-6.6,.62)],(.05,13.2,1.1),'ter_iron')
    # planters with dense planting along the railing and against the facade
    def bed(c,size,rot=0.,trees=0,h=.75,kind=0,n=1.):
        planter(m,c,size,'ter_corten' if kind==1 else 'ter_planter',rot); L=size[0]; k=max(1,int(L/.75)); ca,sa=np.cos(rot),np.sin(rot)
        for i in range(k):
            u=-L/2+(i+.5)*L/k; x,y=c[0]+u*ca,c[1]+u*sa; hh=h*g.uniform(.7,1.35); w=g.random()
            if w<.62: shrub(m,g,(x+g.normal(0,.05),y+g.normal(0,.05),c[2]+size[2]+hh*.42),(.62,.52,hh*.70),int(2300*n),.066)
            elif w<.82: grass(m,g,[(x+g.normal(0,.15),y+g.normal(0,.10),c[2]+size[2]) for _ in range(5)],hh*1.25,55)
            else: shrub(m,g,(x,y,c[2]+size[2]+hh*.3),(.45,.4,hh*.42),int(1100*n),.05,'ter_leaf3'); shrub(m,g,(x,y,c[2]+size[2]+hh*.55),(.42,.38,hh*.35),160,.045,'ter_flower',9,False,.8)
        for i in range(trees): u=-L/2+(i+.5)*L/trees+g.normal(0,.15); tree(m,g,(c[0]+u*ca,c[1]+u*sa,c[2]+size[2]),g.uniform(2.1,3.0),g.uniform(.85,1.25),4600,.072,None,.045,.3)
        # a few tiny lights tucked into the leaves
        k=int(L*1.7); u=g.uniform(-L/2,L/2,k); balls(m,np.c_[c[0]+u*ca+g.normal(0,.2,k),c[1]+u*sa+g.normal(0,.2,k),c[2]+size[2]+g.uniform(.05,h,k)],.009,'ter_bulb',0)
    bed((-23.2,-12.55,.045),(4.0,.62,.52),0,1); bed((-13.6,-12.55,.045),(3.4,.62,.52),0,0,.6,1); bed((-6.4,-12.55,.045),(2.8,.62,.52),0,1,.7)
    bed((3.0,-9.9,.0),(4.4,.8,.62),np.pi/4,2,1.05,0,1.25); bed((4.2,-7.6,.0),(3.4,1.0,.62),np.pi/2+.35,1,1.25,0,1.25); bed((5.25,-1.5,.0),(5.2,.8,.62),np.pi/2,1,.95); bed((5.25,6.8,.0),(7.,.8,.62),np.pi/2,2,.9)
    bed((-23.4,-.75,.012),(3.6,.6,.5),0,0,.8); bed((-14.9,-.72,.012),(2.2,.6,.5),0,1,.7,1); bed((-9.6,-.75,.012),(2.0,.6,.5),0,0,.75); bed((-2.0,.35,.012),(2.8,.7,.5),np.pi/4*.9,1,1.0,0,1.2); bed((.85,9.6,.012),(4.,.6,.5),np.pi/2,0,.9)
    for x,y,L,k in((1.9,-8.7,1.9,11),(3.5,-6.0,1.7,10),(-1.0,1.2,1.7,10),(4.9,1.0,1.6,9)): fronds(m,g,(x,y,.6),k,L,.34)
    for x,y in((2.6,-10.9),(4.7,-8.9),(5.2,-3.6),(-7.6,-12.4)): palm(m,g,(x,y,.55),16,1.35)
    q=np.r_[g.uniform(17.5,31.,30),g.uniform(2,14,12)]; C=TP.at(q,.03); ivy(m,g,np.c_[C,np.full(len(q),.05)],70,.9)
    s=np.arange(17.8,31,.42); C=TP.at(s,-.95); [shrub(m,g,(x,y,.20),(.34,.30,.22),260,.055,None,6,False) for x,y in C]
    # lanterns
    lantern(m,(1.1,-12.35,.04),30,.98,.66,.26)
    for x,y,p in((-9.6,-12.45,24),(-18.6,-12.45,24),(5.55,2.2,20)): lantern(m,(x,y,.04),p)
    for x,y,p in((-6.2,-1.0,15),(-12.2,-.9,0),(-20.4,-.9,15),(.75,6.4,15)): lantern(m,(x,y,.012),p,.02,.55,.26)
    # dining sets, folded parasols, people
    sit=_people(8,'sit',20);
    for x,y,k,o in((-22.8,-8.9,4,.5),(-19.4,-5.6,4,.75),(-16.0,-9.4,4,.5),(-12.0,-6.0,4,.75),(-8.6,-9.3,2,1.),(-4.4,-6.0,4,.5),(-1.2,-9.2,4,.25),(1.6,-4.0,2,1.),(-23.6,-4.2,2,.5),(2.4,2.6,2,.5)): dinner(m,g,(x,y,0),3,k,o,rot=g.normal(0,.2),ch=1,ppl=sit); (g.random()<.8) and parasol(m,(x+1.25,y+.9,0),2.85,'ter_canvas',int(x*3)%50)
    for x,y,a,p,s in((-3.4,-12.55,0.,'lean',3),(-2.6,-12.5,.25,'lean',8),(-11.,-12.2,2.6,'glass',12),(-10.4,-11.7,-.6,'talk',13),(-14.8,-3.4,.7,'waiter',14),(-6.8,-3.0,.4,'talk',17),(-6.1,-3.3,-1.9,'glass',19),(3.1,-7.0,.9,'stand',22)): m.merge(person(300+s,p,'ter_cl_white' if p=='waiter' else None),xform((x,y,.0),a))
    # festoon lines from the facade to poles at the railing
    for x in(-21.,-14.):
        rods(m,[(x,-12.2,0)],[(x,-12.2,3.6)],.03,'ter_iron',8); boxes(m,[(x,-12.2,.02)],(.22,.22,.04),'ter_iron')
        for x2 in(x-2.5,x+2.5):
            t=np.linspace(0,1,25); C=np.c_[x+(x2-x)*t,-12.2+12.*t,3.55+.35*t-.75*4*t*(1-t)*.9]; rods(m,C[:-1],C[1:],.006,'ter_iron',4); balls(m,C[2:-1:2]-A_(0,0,.075),A_(.024,.024,.034),'ter_bulb',1); rods(m,C[2:-1:2],C[2:-1:2]-A_(0,0,.05),.012,'ter_iron',5)
        m.light((x,-6.4,2.75),(1,.52,.20),13,.3,rng=11.)
    # podium below: recessed wall, ledge, brackets
    q=TP.samp(); I=TP.at(q,-1.5); K=len(q); b=np.arange(K-1)*4; zz=lambda h:np.full(K-1,h); m.add(np.stack([np.c_[I[:-1],zz(-10.4)],np.c_[I[1:],zz(-10.4)],np.c_[I[1:],zz(-.9)],np.c_[I[:-1],zz(-.9)]],1).reshape(-1,3),np.stack([np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]],1).reshape(-1,3),'ter_podfac',np.stack([np.c_[q[:-1],zz(-10.4)],np.c_[q[1:],zz(-10.4)],np.c_[q[1:],zz(-.9)],np.c_[q[:-1],zz(-.9)]],1).reshape(-1,2)); band(m,TP,0,E,-1.6,-1.05,-5.4,-5.05,'ter_podium'); band(m,TP,0,E,-1.6,-1.0,-5.05,-4.98,'ter_wetstone'); k=np.arange(1.2,E,2.4); C=TP.at(k,-1.35); boxes(m,np.c_[C,np.full(len(k),-5.6)],(.34,.42,9.6),'ter_podium',TP.ang(k)); C=TP.at(k,-.75); boxes(m,np.c_[C,np.full(len(k),-1.12)],(.22,1.3,.34),'ter_podium',TP.ang(k))
    m.box((X1/2-.75,13.9,-5.65),(X1-1.5+.6,.2,9.5),'ter_podfac')
def _roof(m,FP):
    z=4*FH+.12; g=RG(9); stair_hut(m,g,(-19,20,z),5,4,3.,0.); condenser_row(m,g,(-12,24,z),5,0.); tank_steel(m,g,(-22,12,z),1.5,2.6); duct(m,[(-16,18,z+.7),(-10,18,z+.7),(-10,10,z+.7)],.8,.6); antenna_mast(m,g,(-17,21,z+3.),7.); dish(m,(-20.4,18.6,z+3.1),.9,.6,.5); [vent(m,(x,y,z),k) for x,y,k in((-24,8,0),(-21,7,1),(-8,20,2),(-5,24,0),(-13,8,1))]
    for s in np.arange(1.2,28,2.2):
        p=FP.at(s,-1.15)[0]; a=FP.ang(s)[0]; planter(m,(p[0],p[1],z),(1.7,.55,.6),'ter_planter',a); shrub(m,g,(p[0],p[1],z+1.15+g.uniform(0,.3)),(.95,.55,g.uniform(.6,1.1)),1700,.075) if g.random()<.75 else grass(m,g,[(p[0]+g.normal(0,.3),p[1]+g.normal(0,.12),z+.6) for _ in range(6)],1.2,50)
        if g.random()<.3: tree(m,g,(p[0]+g.normal(0,.4),p[1],z+.6),g.uniform(1.6,2.9),g.uniform(.7,1.2),2800,.078,None,.04,.35,g.uniform(.7,1.2))
    s=np.r_[g.uniform(12,31,26),g.uniform(0,10,8)]; C=FP.at(s,.64); ivy(m,g,np.c_[C,np.full(len(s),z+1.18)],80,1.1); [shrub(m,g,(*FP.at(q,.1)[0],z+1.35),(.6,.5,.28),500,.065,None,7,False) for q in(13.2,14.,18.9,22.3,23.1,27.4,28.2)]
def corner_house():
    m=Mesh(); FP=Path.corner(-26,0,0,30,6.); _facade(m,FP); _shell(m,FP); _interiors(m,FP); _terrace(m,FP); _roof(m,FP); return m
from terrace_roof import *
