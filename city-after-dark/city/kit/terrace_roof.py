"""Rooftop plant and clutter + roof_old(seed,h). Used by terrace.py"""
from mesh import *; import mats as MT
from terrace_lib import *
def _f(n,col,**k): MT.facade(n,**{**dict(col=col,rough=.85,mull=2,span=1,corr=0.,temp=0,recess=.22,mw=.045,wavy=.03,f0=.06,strength=1.35,transom=.7),**k})
_f('ter_res0',(.21,.20,.185),bay=3.3,floor=3.0,winx=.50,winy=.50,sill=.30,lit=.24); _f('ter_res1',(.150,.078,.055),bay=2.6,floor=3.2,winx=.44,winy=.55,sill=.25,lit=.25,recess=.28); _f('ter_res2',(.115,.112,.11),bay=3.0,floor=3.0,winx=.42,winy=.48,sill=.3,lit=.20); _f('ter_off3',(.14,.14,.138),bay=3.0,floor=3.6,winx=.84,winy=.50,sill=.26,lit=.26,span=3,corr=.25,temp=3,recess=.18,strength=1.); _f('ter_res4',(.25,.225,.19),bay=3.4,floor=3.1,winx=.52,winy=.54,sill=.26,lit=.25,recess=.26); _f('ter_pent',(.20,.19,.175),bay=2.8,floor=3.2,winx=.58,winy=.55,sill=.26,lit=.8,recess=.15,strength=1.2)
def _in(m,L,p,rot): return m.merge(L,xform(p,rot))
def _ring(c,r,z,k=24): a=np.arange(k)/k*2*np.pi; return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(k,z)]
def _hoop(m,c,r,z,w,mat,k=24): R=_ring(c,r,z,k); rods(m,R,np.roll(R,-1,0),w,mat,3 if w<.01 else 5)
def ladder(m,p,z0,z1,face=0.,cage=True,mat='ter_galv'):
    """cat ladder; p = foot (x,y), face = direction (rad) the climber's back points to"""
    L=Mesh(); X=(-.22,.22); rods(L,[(x,0,z0) for x in X],[(x,0,z1+1.0) for x in X],.02,mat,6); z=np.arange(z0+.25,z1+.05,.28); n=len(z); rods(L,np.c_[np.full(n,-.22),np.zeros(n),z],np.c_[np.full(n,.22),np.zeros(n),z],.012,mat,5); zb=np.arange(z0+.6,z1,1.8); rods(L,[(x,0,q) for x in X for q in zb],[(x,.18,q) for x in X for q in zb],.014,mat,5)
    if cage and z1-z0>3:
        a=np.linspace(0,np.pi,9); H=np.arange(z0+2.2,z1+1.0,.75); C=np.c_[.36*np.cos(a),-.70*np.sin(a)]
        for h in H: P=np.c_[C,np.full(9,h)]; bars(L,P[:-1],P[1:],.008,.045,mat)
        bars(L,np.c_[C[1:-1:2],np.full(4,H[0])],np.c_[C[1:-1:2],np.full(4,H[-1])],.035,.008,mat)
    return _in(m,L,(p[0],p[1],0),face)
def rail(m,pts,z,h=1.05,mat='ter_galv',step=1.6,closed=False):
    P=np.asarray(pts,float); Q=np.r_[P,P[:1]] if closed else P
    for a,b in zip(Q[:-1],Q[1:]):
        n=max(1,int(np.linalg.norm(b-a)/step)); t=np.linspace(0,1,n+1)[:,None]; C=np.c_[a+(b-a)*t,np.full(n+1,z)]; rods(m,C,C+A_(0,0,h),.021,mat,6); boxes(m,C+A_(0,0,.01),(.11,.11,.02),mat)
        for q in(1.,.55): rods(m,[(*a,z+h*q)],[(*b,z+h*q)],.021 if q==1 else .016,mat,6)
    return m
def stair_hut(m,g,p,w=4.,d=3.4,h=2.9,rot=0.,mat='ter_conc',lamp=9.,top=True):
    L=Mesh(); hw,hd=w/2,d/2; L.prism(rect(w,d),0,h,mat,'ter_bitumen'); boxes(L,[(0,0,h+.07)],(w+.5,d+.5,.16),mat); boxes(L,[(0,0,h+.17)],(w+.36,d+.36,.05),'ter_patch'); boxes(L,[(-hw*.35,-hd-.03,1.06)],(1.06,.08,2.16),'ter_paintsteel'); boxes(L,[(-hw*.35,-hd-.06,1.04)],(.92,.06,2.04),'ter_rust' if g.random()<.4 else 'ter_iron'); boxes(L,[(-hw*.35+.36,-hd-.12,1.02)],(.03,.06,.16),'ter_steel'); boxes(L,[(-hw*.35,-hd-.30,2.36)],(1.5,.6,.07),mat); boxes(L,[(-hw*.35,-hd-.35,.05)],(1.3,.7,.10),mat)
    n=9; boxes(L,[(hw*.5,-hd-.04,1.45+.085*i) for i in range(n)],(.95,.07,.022),'ter_galv'); boxes(L,[(hw*.5,-hd-.015,1.79)],(1.05,.04,.86),'ter_iron'); rods(L,[(hw+.06,-hd+.3,0),(-hw-.07,hd-.4,0)],[(hw+.06,-hd+.3,h),(-hw-.07,hd-.4,h)],.05,'ter_pvc',8); ladder(L,(hw+.22,.3),.2,h,np.pi/2,False); boxes(L,[(-hw*.35+.95,-hd-.05,1.5),(hw+.05,hd*.4,1.3)],[(.3,.1,.42),(.1,.4,.55)],'ter_acwhite'); rods(L,[(-hw*.35+.95,-hd-.03,1.7)],[(-hw*.35+.95,-hd-.03,h)],.015,'ter_iron',5)
    if lamp: q=A_(-hw*.35,-hd-.10,2.22); boxes(L,[q],(.24,.10,.10),'lamp_warm'); boxes(L,[q+A_(0,0,.07)],(.30,.16,.03),'ter_iron'); L.light(q+A_(0,-.12,-.03),(1,.55,.24),lamp,.07,rng=18.)
    if top: rods(L,[(-hw+.3,hd-.3,h)],[(-hw+.3,hd-.3,h+1.6)],.03,'ter_galv',6); boxes(L,[(hw*.3,hd*.2,h+.36)],(.9,.7,.36),'ter_acwhite')
    return _in(m,L,p,rot)
def tank_wood(m,g,p,r=1.9,h=3.3,leg=3.2,rot=0.):
    """old timber water tank on a steel frame"""
    L=Mesh(); z0=leg+.32; k=40; a=np.arange(k)/k*2*np.pi; c=np.c_[(r)*np.cos(a),(r)*np.sin(a),np.full(k,z0+h/2)]; boxes(L,c,np.c_[np.full(k,.07),np.full(k,2*np.pi*r/k*.965),h*(1+g.normal(0,.006,k))],'ter_wood_old',a); L.lathe([(r-.03,z0),(r-.03,z0+h)],'ter_iron',28); [_hoop(L,(0,0),r+.045,z0+q*h,.017,'ter_rust',28) for q in(.05,.16,.28,.42,.58,.76,.93)]
    L.lathe([(r+.22,z0+h-.06),(r+.24,z0+h),(r*.55,z0+h+.62),(.12,z0+h+1.05),(.12,z0+h+1.18),(.01,z0+h+1.22)],'ter_patch',24,smooth=False); boxes(L,[(0,i*.55-1.65,leg+.24) for i in range(7)],(2*r+.3,.14,.18),'ter_wood_old'); s=r*.80; C=[(-s,-s),(s,-s),(s,s),(-s,s)]; bars(L,[(*q,0) for q in C],[(*q,leg+.02) for q in C],.17,.17,'ter_rust'); boxes(L,[(*q,.05) for q in C],(.42,.42,.10),'ter_conc2');
    for i in range(4): A,B=C[i],C[(i+1)%4]; bars(L,[(*A,leg),(*A,leg*.5)],[(*B,leg),(*B,leg*.5)],.12,.18,'ter_rust'); bars(L,[(*A,.2),(*B,.2),(*A,leg*.5),(*B,leg*.5)],[(*B,leg*.5),(*A,leg*.5),(*B,leg-.1),(*A,leg-.1)],.05,.05,'ter_rust')
    rods(L,[(0,0,0),(r*.5,0,0)],[(0,0,z0),(r*.5,0,z0)],[.09,.05],'ter_iron',8); ladder(L,(r+.30,0),0,z0+h-.2,np.pi/2,True,'ter_rust'); return _in(m,L,p,rot)
def tank_steel(m,g,p,r=1.2,h=2.4,rot=0.,leg=.9,horiz=False):
    L=Mesh()
    if horiz:
        a=np.linspace(0,np.pi/2,5); pr=[(r*np.sin(q),-h/2-r*.35*np.cos(q)) for q in a]+[(r*np.cos(q),h/2+r*.35*np.sin(q)) for q in a]; O=Mesh(); O.lathe([(max(x,.01),z) for x,z in pr],'ter_galv',24); L.merge(O,xform((0,0,leg+r),0,1,np.pi/2) if False else xform((0,0,leg+r),0.,1,0,np.pi/2)); boxes(L,[(x,0,(leg+r*.4)/2) for x in(-h*.3,h*.3)],(.16,r*1.5,leg+r*.4),'ter_conc2'); rods(L,[(0,0,leg+2*r)],[(0,0,leg+2*r+.3)],.22,'ter_galv',14); rods(L,[(h*.4,0,leg)],[(h*.4,0,0)],.05,'ter_iron',7); ladder(L,(0,-r-.12),0,leg+2*r,0,False)
    else:
        L.lathe([(r,leg),(r,leg+h),(r*.92,leg+h+.12),(r*.3,leg+h+.35),(.25,leg+h+.38),(.25,leg+h+.5),(.01,leg+h+.52)],'ter_galv',28); [_hoop(L,(0,0),r+.005,leg+h*q,.022,'ter_galv',28) for q in(.02,.22,.42,.62,.82,.99)]; s=r*.72; C=[(-s,-s),(s,-s),(s,s),(-s,s)]; bars(L,[(*q,0) for q in C],[(*q,leg) for q in C],.10,.10,'ter_iron'); [bars(L,[(*C[i],leg-.05),(*C[i],.1)],[(*C[(i+1)%4],leg-.05),(*C[(i+1)%4],leg-.1)],.07,.07,'ter_iron') for i in range(4)]; ladder(L,(0,-r-.16),0,leg+h,0,False); rods(L,[(r+.12,0,0)],[(r+.12,0,leg+h*.85)],.04,'ter_pvc',7); rods(L,[(r+.12,0,leg+h*.85)],[(r-.1,0,leg+h*.85)],.04,'ter_pvc',7)
    return _in(m,L,p,rot)
def tank_panel(m,g,p,w=5.,d=3.,h=2.5,rot=0.,leg=.7):
    """sectional pressed panel tank on dunnage"""
    L=Mesh(); boxes(L,[(0,0,leg+h/2)],(w,d,h),'ter_grp'); nx,ny,nz_=int(w),int(d),max(1,int(round(h))); R=[];S=[]
    for i in range(nx+1):
        for s in(-1,1): R.append((-w/2+i*w/nx,s*d/2,leg+h/2)); S.append((.05,.07,h+.02))
    for i in range(ny+1):
        for s in(-1,1): R.append((s*w/2,-d/2+i*d/ny,leg+h/2)); S.append((.07,.05,h+.02))
    for i in range(nz_+1): R.append((0,0,leg+h*i/nz_)); S.append((w+.07,d+.07,.05))
    for i in range(nx):
        for j in range(nz_):
            for s in(-1,1): R.append((-w/2+(i+.5)*w/nx,s*(d/2+.015),leg+(j+.5)*h/nz_)); S.append((w/nx*.55,.05,h/nz_*.55))
    boxes(L,R,S,'ter_grp'); bars(L,[(-w/2-.1,-d/2+(i+.5)*d/4,leg-.12) for i in range(4)],[(w/2+.1,-d/2+(i+.5)*d/4,leg-.12) for i in range(4)],.12,.2,'ter_iron'); boxes(L,[(x,y,(leg-.2)/2) for x in(-w*.4,0,w*.4) for y in(-d*.35,d*.35)],(.35,.35,leg-.2),'ter_conc2'); boxes(L,[(w*.3,0,leg+h+.08)],(.7,.7,.14),'ter_grp'); ladder(L,(-w*.3,-d/2-.2),0,leg+h,0,False); rods(L,[(w/2+.15,d*.2,0),(w/2+.15,-d*.2,0)],[(w/2+.15,d*.2,leg+h*.9),(w/2+.15,-d*.2,leg+.4)],.055,'ter_pvc',8); balls(L,[(w*.1,0,leg+h+.2)],.14,'ter_pvc',1); return _in(m,L,p,rot)
def chimney(m,g,p,w=1.6,d=.8,h=2.6,rot=0.,mat='ter_brick',pots=3):
    L=Mesh(); L.prism(rect(w,d),0,h,mat,mat); L.prism(rect(w+.14,d+.14),h-.45,h-.30,mat,mat,bottom=True); L.prism(rect(w+.10,d+.10),h-.16,h,mat,mat,bottom=True); L.prism(rect(w+.22,d+.22),h,h+.10,'ter_conc','ter_conc',bottom=True); boxes(L,[(0,0,.10)],(w+.12,d+.12,.22),'ter_galv')
    for i in range(pots): x=(-.5+(i+.5)/pots)*w; hh=g.uniform(.45,.8); L.lathe([(.17,h+.08),(.16,h+.16),(.125,h+.22),(.12,h+hh),(.15,h+hh+.03),(.15,h+hh+.09),(.10,h+hh+.09),(.10,h+hh-.2)],'ter_terracotta',14,(x,0,0)); (g.random()<.4) and L.lathe([(.18,h+hh+.22),(.02,h+hh+.36)],'ter_galv',12,(x,0,0))
    return _in(m,L,p,rot)
@lru_cache(None)
def fan(r=.24):
    m=Mesh(); m.lathe([(r*1.12,0),(r*1.12,.05),(r*1.0,.05),(r*.98,-.06),(.01,-.06)],'ter_iron',14); a=np.arange(5)/5*2*np.pi; c=np.c_[np.cos(a),np.sin(a)]*r*.5; boxes(m,np.c_[c,np.full(5,0)],(r*.9,r*.42,.012),'ter_galv',a+.35); [_hoop(m,(0,0),r*q,.05,.006,'ter_galv',12) for q in(.3,.65,1.)]; bars(m,[(0,-r,.05),(-r,0,.05)],[(0,r,.05),(r,0,.05)],.012,.012,'ter_galv'); m.lathe([(r*.2,.03),(r*.2,.06),(.01,.065)],'ter_iron',10); return frz(m)
@lru_cache(None)
def ac_small(kind=0):
    """split unit condenser, wall or floor. centre bottom at origin, front -y"""
    m=Mesh(); mt=('ter_acwhite','ter_galv')[kind]; softbox(m,(0,0,.30),(.82,.30,.56),.02,mt,k=1); m.merge(fan(.21),xform((-.12,-.155,.30),0,1,np.pi/2)); boxes(m,[(.31,-.155,.16+.05*i) for i in range(6)],(.13,.012,.018),'ter_iron'); boxes(m,[(0,.155,.31)],(.74,.012,.46),'ter_iron'); bars(m,[(x,-.18,0) for x in(-.28,.28)],[(x,.30,0) for x in(-.28,.28)],.035,.035,'ter_galv'); bars(m,[(x,-.12,-.01) for x in(-.28,.28)],[(x,.30,-.32) for x in(-.28,.28)],.03,.03,'ter_galv'); rods(m,[(.40,.1,.2),(.46,.1,.2)],[(.46,.1,.2),(.46,.28,.0)],.018,'ter_pvc',5); return frz(m)
@lru_cache(None)
def vrf():
    m=Mesh(); softbox(m,(0,0,.92),(1.24,.76,1.62),.03,'ter_acwhite',k=1); boxes(m,[(x,y,.055) for x in(-.5,.5) for y in(-.3,.3)],(.14,.14,.11),'ter_iron'); [m.merge(fan(.26),xform((x,0,1.76))) for x in(-.31,.31)]; n=16; boxes(m,[(0,-.385,.30+.072*i) for i in range(n)],(1.10,.016,.022),'ter_iron'); boxes(m,[(s*.625,0,.30+.072*i) for i in range(n) for s in(-1,1)],(.016,.64,.022),'ter_iron'); boxes(m,[(0,-.383,1.02),(0,-.383,.22)],[(.02,.02,1.4),(1.2,.02,.02)],'ter_iron'); return frz(m)
def condenser_row(m,g,p,n=4,rot=0.):
    L=Mesh(); boxes(L,[((n-1)*.72,y,.06) for y in(-.32,.32)],(n*1.44,.14,.12),'ter_conc2'); stamp(L,vrf(),[xform((i*1.44,g.normal(0,.02),.12),g.normal(0,.012)) for i in range(n)]); rods(L,[(-.6,.62,.30),(-.6,.70,.38)],[(n*1.44-.4,.62,.30),(n*1.44-.4,.70,.38)],.045,'ter_pvc',7); rods(L,[(i*1.44+.2,.36,.30) for i in range(n)],[(i*1.44+.2,.62,.30) for i in range(n)],.022,'ter_iron',5); return _in(m,L,p,rot)
def chiller(m,g,p,w=6.,rot=0.):
    L=Mesh(); n=int(w/1.25); boxes(L,[(0,0,.25)],(w,2.1,.22),'ter_iron'); boxes(L,[(x,y,.07) for x in np.linspace(-w*.45,w*.45,4) for y in(-.9,.9)],(.3,.25,.14),'ter_conc2'); boxes(L,[(0,0,2.32)],(w,2.24,.18),'ter_acwhite'); boxes(L,[(-w/2+i*w/n,s*1.06,1.3) for i in range(n+1) for s in(-1,1)],(.07,.07,1.9),'ter_acwhite')
    for s in(-1,1):
        for i in range(n): x=-w/2+(i+.5)*w/n; L.quad((x-w/n*.46,s*.98,2.22),(x+w/n*.46,s*.98,2.22),(x+w/n*.46,s*.30,.75),(x-w/n*.46,s*.30,.75),'ter_iron')
    boxes(L,[(-w*.42,0,1.2)],(.8,1.5,1.6),'ter_acwhite'); rods(L,[(-w*.25,0,.70),(-w*.25,.35,.62)],[(w*.45,0,.70),(w*.45,.35,.62)],[.24,.15],'ter_iron',12); [L.merge(fan(.48),xform((-w/2+(i+.5)*w/n,s*.54,2.42))) for i in range(n) for s in(-1,1)]; rods(L,[(w*.5,-.4,.8),(w*.5,.1,.8)],[(w*.5+.9,-.4,.8),(w*.5+.9,.1,.8)],.11,'ter_galv',10); rods(L,[(w*.5+.9,-.4,.8),(w*.5+.9,.1,.8)],[(w*.5+.9,-.4,0),(w*.5+.9,.1,0)],.11,'ter_galv',10); return _in(m,L,p,rot)
def cooling_tower(m,g,p,s=2.6,h=3.2,rot=0.):
    L=Mesh(); boxes(L,[(0,0,h*.55+.35)],(s*.93,s*.93,h*.86),'ter_iron'); n=int(h/.16); z=np.linspace(.75,h*.62,n); [boxes(L,np.c_[np.full(n,a*s*.49),np.full(n,b*s*.49),z],(s*.96 if b else .10,s*.96 if a else .10,.05),'ter_grp') for a,b in((1,0),(-1,0),(0,1),(0,-1))]; boxes(L,[(0,0,h*.83),(0,0,.45)],[(s,s,h*.36),(s,s,.5)],'ter_grp'); boxes(L,[(a*s*.49,b*s*.49,h/2+.2) for a in(-1,1) for b in(-1,1)],(.10,.10,h),'ter_galv'); L.lathe([(s*.44,h),(s*.40,h+.25),(s*.42,h+.62),(s*.39,h+.62),(s*.37,h+.2),(.01,h+.2)],'ter_grp',28); L.merge(fan(s*.34),xform((0,0,h+.35))); ladder(L,(s*.62,.4),0,h,np.pi/2,False); rods(L,[(-s*.3,-s*.6,0),(-s*.3,-s*.6,h*.72)],[(-s*.3,-s*.6,h*.72),(-s*.3,-s*.4,h*.72)],.11,'ter_galv',10); return _in(m,L,p,rot)
def duct(m,pts,w=.7,h=.5,mat='ter_galv',stand=True):
    """rectangular sheet metal duct with flanges and stands along a 3D polyline (axis parallel)"""
    P=np.asarray(pts,float)
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
        d=nz(b-a); e=b+d*(w/2 if i<len(P)-2 else 0); s=a-d*(0); bars(m,[s],[e],w,h if abs(d[2])<.5 else w*.8,mat); L=np.linalg.norm(e-s); n=max(1,int(L/1.15)); t=np.linspace(0,1,n+1)[:,None]; C=s+(e-s)*t; bars(m,C-d*.018,C+d*.018,w+.07,(h if abs(d[2])<.5 else w*.8)+.07,mat)
        if stand and abs(d[2])<.5 and a[2]>.2:
            q=C[::2]+0; zz=np.full(len(q),0.)
            side=np.cross(A_(0,0,1),d); z0=a[2]-stand_z(a) if False else None
    return m
def ducts(m,p0,pts,w=.7,h=.5,mat='ter_galv'):
    """duct at height above roof level p0 (z); adds goal-post stands"""
    P=np.asarray(pts,float); duct(m,P+A_(0,0,p0),w,h,mat)
    for a,b in zip(P[:-1],P[1:]):
        d=b-a; L=np.linalg.norm(d[:2])
        if L<1 or a[2]<.3: continue
        d=nz(d); s=np.cross(A_(0,0,1),d); n=max(1,int(L/2.4)); C=a+(b-a)*((np.arange(n)+.5)/n)[:,None]; zt=a[2]-h/2
        for sg in(-1,1): q=C+s*sg*(w/2+.05); bars(m,np.c_[q[:,:2],np.full(n,p0)],np.c_[q[:,:2],np.full(n,p0+zt+h)],.045,.045,'ter_galv')
        q1=C-s*(w/2+.08);q2=C+s*(w/2+.08); bars(m,np.c_[q1[:,:2],np.full(n,p0+zt-.02)],np.c_[q2[:,:2],np.full(n,p0+zt-.02)],.05,.05,'ter_galv')
    return m
def pipes(m,g,pts,z,n=3,r=.05,gap=.18,mat=('ter_pvc','ter_galv','ter_rust')):
    P=np.asarray(pts,float)
    for i in range(n):
        o=(i-(n-1)/2)*gap; Q=[]
        for j in range(len(P)):
            a=nz(P[j]-P[j-1]) if j else nz(P[1]-P[0]); b=nz(P[j+1]-P[j]) if j<len(P)-1 else a; na=A_(-a[1],a[0]);nb=A_(-b[1],b[0]); Q.append(P[j]+(na+nb)*o/(1+na@nb))
        Q=np.array(Q); rr=r*(1,.7,1.3,.55)[i%4]; mt=mat[i%len(mat)]; Q=np.c_[Q,np.full(len(Q),z+.16+rr)]; rods(m,Q[:-1],Q[1:],rr,mt,8); balls(m,Q,rr*1.12,mt,1)
        for a,b in zip(Q[:-1],Q[1:]): k=int(np.linalg.norm(b-a)/3.); t=((np.arange(k)+.5)/max(k,1))[:,None]; C=a+(b-a)*t; d=nz(b-a); (k>0) and rods(m,C-d*.05,C+d*.05,rr*1.25,mt,8)
    for a,b in zip(P[:-1],P[1:]): L=np.linalg.norm(b-a); k=max(1,int(L/1.9)); d=nz(b-a); C=a+(b-a)*((np.arange(k)+.5)/k)[:,None]; boxes(m,np.c_[C,np.full(k,z+.07)],(.12,n*gap+.18,.14),'ter_conc2',np.arctan2(d[1],d[0]))
    return m
def cable(m,g,a,b,z,r=.014,n=1,mat='black'):
    a,b=A_(*a),A_(*b); d=nz(b-a); s=A_(-d[1],d[0]); k=max(6,int(np.linalg.norm(b-a)/.7)); t=np.linspace(0,1,k)
    for i in range(n): w=np.cumsum(g.normal(0,.10,k)); w-=w[-1]*t; C=a+(b-a)*t[:,None]+s*(w+i*.05)[:,None]; m.tube(np.c_[C,np.full(k,z+r)],r,mat,5,False)
    return m
def wire(m,a,b,sag=.3,r=.008,mat='black',n=12): a,b=A_(*a),A_(*b); t=np.linspace(0,1,n+1); C=a+(b-a)*t[:,None]; C[:,2]-=sag*4*t*(1-t); return rods(m,C[:-1],C[1:],r,mat,4)
def vent(m,p,kind=0,s=1.):
    L=Mesh()
    if kind==0: L.lathe([(.20,0),(.20,.06),(.11,.08),(.11,.62),(.24,.62),(.26,.70),(.14,.84),(.01,.86)],'ter_galv',16)
    elif kind==1:   # turbine ventilator
        L.lathe([(.26,0),(.26,.05),(.17,.07),(.17,.45),(.01,.45)],'ter_galv',16); a=np.arange(18)/18*2*np.pi; q=np.linspace(-1.15,1.15,6)
        for i in range(5): z0,z1=q[i],q[i+1]; A=np.c_[.27*np.cos(z0)*np.cos(a+z0*.4),.27*np.cos(z0)*np.sin(a+z0*.4),np.full(18,.70+.24*np.sin(z0))]; B=np.c_[.27*np.cos(z1)*np.cos(a+z1*.4),.27*np.cos(z1)*np.sin(a+z1*.4),np.full(18,.70+.24*np.sin(z1))]; bars(L,A,B,.012,.075,'ter_steel')
        L.lathe([(.13,.90),(.11,.95),(.01,.96)],'ter_steel',12)
    elif kind==2: a=np.linspace(0,np.pi,9); P=np.r_[[(0,0,0),(0,0,.7)],np.c_[.16-.16*np.cos(a),np.zeros(9),.7+.16*np.sin(a)],[(.32,0,.6)]]; L.tube(P,.055,'ter_pvc',9); L.lathe([(.12,0),(.07,.05)],'ter_patch',12)
    elif kind==3: L.prism(rect(1.1,1.1),0,.35,'ter_conc2','ter_conc2'); boxes(L,[(0,0,.40)],(1.2,1.2,.08),'ter_galv'); L.lathe([(.52,.42),(.50,.60),(.62,.62),(.64,.74),(.40,.95),(.01,.98)],'ter_galv',22)   # curb fan
    else:   # louvred vent box
        boxes(L,[(0,0,.45)],(1.2,.8,.9),'ter_paintsteel'); boxes(L,[(0,-.41,.18+.09*i) for i in range(8)],(1.05,.04,.03),'ter_galv'); boxes(L,[(0,0,.94)],(1.35,.95,.06),'ter_galv')
    return _in(m,frz(L),p,(p[0]*7.3+p[1]*3.1)%6.28) if s==1. else m.merge(L,xform(p,0,s))
def yagi(m,p,az,L_=1.5,n=11,mat='ter_steel'):
    p=A_(*p); d=A_(np.cos(az),np.sin(az),0); s=A_(-d[1],d[0],0); rods(m,[p-d*L_*.35],[p+d*L_*.65],.012,mat,5); t=np.linspace(-.35,.65,n)*L_; w=np.linspace(.42,.20,n); C=p+d*t[:,None]; rods(m,C-s*w[:,None],C+s*w[:,None],.006,mat,4); return m
def antenna_mast(m,g,p,h=6.,yag=3,guy=3.,mat='ter_galv',beacon=False):
    x,y,z=p; rods(m,[(x,y,z),(x,y,z+h*.55)],[(x,y,z+h*.55),(x,y,z+h)],[.045,.028],mat,7); boxes(m,[(x,y,z+.04)],(.35,.35,.08),'ter_iron')
    for i in range(yag): yagi(m,(x,y,z+h*(.95-.17*i)),g.uniform(0,6.28),g.uniform(1.,1.9),int(g.integers(7,14)))
    if guy: a=np.arange(3)*2.094+g.uniform(0,2); rods(m,np.repeat(A_(x,y,z+h*.7)[None],3,0),np.c_[x+guy*np.cos(a),y+guy*np.sin(a),np.full(3,z+.05)],.005,'ter_iron',3)
    if beacon: balls(m,[(x,y,z+h+.1)],.12,'beacon_red',1)
    return m
def lattice(m,p,w0,w1,h,n,mat='ter_iron',b=.07,top=True):
    """square lattice mast"""
    x,y,z=p; q=np.linspace(0,1,n+1); W_=w0+(w1-w0)*q; Z=z+h*q; C=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])/2; P=A_(x,y,0)+np.concatenate([C[None]*W_[:,None,None],np.zeros((n+1,4,1))],2); P[...,2]=Z[:,None]; bars(m,P[:-1].reshape(-1,3),P[1:].reshape(-1,3),b,b,mat); N=np.roll(P,-1,1); bars(m,P.reshape(-1,3),N.reshape(-1,3),b*.6,b*.6,mat); e=np.arange(n)%2==0; A=np.where(e[:,None,None],P[:-1],N[:-1]); B=np.where(e[:,None,None],N[1:],P[1:]); bars(m,A.reshape(-1,3),B.reshape(-1,3),b*.5,b*.5,mat); return m
def telecom(m,g,p,h=5.,n=3):
    x,y,z=p; rods(m,[(x,y,z)],[(x,y,z+h)],.07,'ter_galv',10); a0=g.uniform(0,2)
    for i in range(n):
        a=a0+i*2.094
        for k,zz in((0,h-1.1),(1,h-3.)) if h>4 else((0,h-1.1),):
            c=A_(x+.55*np.cos(a),y+.55*np.sin(a),z+zz); boxes(m,[c],(.16,.32,1.7 if k==0 else 1.2),'ter_acwhite',a); rods(m,[(x,y,c[2]+.5),(x,y,c[2]-.5)],[c+A_(0,0,.5),c-A_(0,0,.5)],.022,'ter_galv',5); boxes(m,[(x+.22*np.cos(a),y+.22*np.sin(a),c[2]-1.)],(.14,.26,.36),'ter_galv',a)
    rods(m,[(x,y,z+h)],[(x,y,z+h+1.6)],.015,'ter_galv',5); return m
def dish(m,p,r=.45,az=0.,el=.6,mount=.5):
    L=Mesh(); q=np.linspace(0.02,1,7); a=np.arange(24)/24*2*np.pi; G=np.stack([np.c_[r*t*np.cos(a),r*t*np.sin(a),np.full(24,.28*r*t*t)] for t in q]); L.grid(G,'ter_acwhite',None,True,True); _hoop(L,(0,0),r,.28*r,.012,'ter_acwhite',24); f=A_(0,0,r*.95); rods(L,[(r*.95,0,.27*r),(-r*.5,r*.8,.27*r),(-r*.5,-r*.8,.27*r)],[f]*3,.009,'ter_galv',4); rods(L,[f-A_(0,0,.08)],[f+A_(0,0,.05)],.045,'ter_iron',8); m.merge(L,xform((p[0],p[1],p[2]+mount+r*.5),az)@xform(rz=0,rx=0,ry=np.pi/2-el)); rods(m,[p],[(p[0],p[1],p[2]+mount+r*.45)],.03,'ter_galv',7); boxes(m,[(p[0],p[1],p[2]+.03)],(.45,.45,.06),'ter_conc2'); return m
def skylight(m,p,w=3.,d=2.,rot=0.,glow=None,power=0.,rise=.7,ribs=5):
    """ridge skylight, dirty opal panes glowing from the room below"""
    L=Mesh(); L.prism(rect(w+.24,d+.24),0,.38,'ter_conc2'); boxes(L,[(0,s*(d/2+.06),.42) for s in(-1,1)]+[(s*(w/2+.06),0,.42) for s in(-1,1)],[(w+.3,.14,.08)]*2+[(.14,d+.3,.08)]*2,'ter_galv'); g=RG(int(w*31+d*7+p[0]*3)); ribs=max(ribs,int(w/.62)); z0,z1=.46,.46+rise; x=np.linspace(-w/2,w/2,ribs+1); zm=(z0+z1)/2
    for s in(-1,1): [L.quad((x[i],s*d/2*(1-q),z0+rise*q),(x[i+1],s*d/2*(1-q),z0+rise*q),(x[i+1],s*d/2*(.5-q),z0+rise*(q+.5)),(x[i],s*d/2*(.5-q),z0+rise*(q+.5)),'ter_glass' if q_>.93 else f'ter_sky{int(q_*4.3)}') for i in range(ribs) for q in(0,.5) for q_ in(g.random(),)]; bars(L,[(-w/2,s*d/4,zm)],[(w/2,s*d/4,zm)],.05,.07,'ter_iron'); bars(L,np.c_[x,np.full(ribs+1,s*d/2),np.full(ribs+1,z0)],np.c_[x,np.zeros(ribs+1),np.full(ribs+1,z1)],.05,.06,'ter_iron')
    bars(L,[(-w/2,0,z1)],[(w/2,0,z1)],.10,.08,'ter_iron')
    for s in(-1,1): L.add([(s*w/2,-d/2,z0),(s*w/2,d/2,z0),(s*w/2,0,z1)],[(0,1,2)],'ter_sky3')
    if power: L.light((0,0,z1+.25),(1,.62,.32),power,.4,rng=14.)
    return _in(m,L,p,rot)
def drying(m,g,p,w=7.,n=4,rot=0.,fill=.6):
    L=Mesh(); X=(-w/2,w/2); rods(L,[(x,0,0) for x in X],[(x,0,2.15) for x in X],.03,'ter_rust',7); rods(L,[(x,-.75,2.12) for x in X],[(x,.75,2.12) for x in X],.022,'ter_rust',6); boxes(L,[(x,0,.06) for x in X],(.4,.4,.12),'ter_conc2')
    for i in range(n):
        y=-.7+1.4*i/(n-1); wire(L,(X[0],y,2.12),(X[1],y,2.12),.12,.005,'ter_steel',14); x=X[0]+.3
        while x<X[1]-.4:
            ww=g.uniform(.45,1.9); hh=g.uniform(.5,1.5); x+=g.uniform(.03,.25)
            if x+ww>X[1]-.2: break
            if g.random()<fill: q=np.linspace(0,1,11); t=(x+q*ww-X[0])/w; z=2.12-.12*4*t*(1-t); f=g.normal(0,1); G=[np.c_[x+q*ww*(1-.03*k),y+k*(.05*np.sin(q*17+f*3)+.03*np.sin(q*7+f)+.05*f),z-hh*k] for k in(0,.35,.7,1.)]; L.grid(np.stack(G),str(g.choice(['ter_cloth_w','ter_cloth_w','ter_cloth_b','ter_cloth_r','ter_sheer'])),np.full((44,2),g.uniform(.2,.8)))
            x+=ww
    return _in(m,L,p,rot)
def scaffold(m,g,A,B,z0,z1,depth=1.1,mat='ter_galv',net=.25,out=None):
    """tube scaffolding along the wall A->B (outside = right hand side)"""
    A,B=A_(*A),A_(*B); d=nz(B-A); nn=A_(d[1],-d[0]) if out is None else A_(*out); L=np.linalg.norm(B-A); n=max(1,int(round(L/2.1))); t=np.linspace(0,L,n+1); zs=np.arange(z0,z1+.01,2.); P=[A+d*q+nn*o for o in(.22,.22+depth) for q in t]; ext=g.uniform(.2,1.5,len(P)); rods(m,[(*q,z0-.05) for q in P],[(*q,z1+e) for q,e in zip(P,ext)],.026,mat,6)
    for z in zs:
        for o in(.22,.22+depth): rods(m,[(*(A+nn*o-d*.2),z),(*(A+nn*o-d*.2),z+1.)],[(*(B+nn*o+d*.2),z),(*(B+nn*o+d*.2),z+1.)],[.024,.018],mat,5)
        rods(m,[(*(A+d*q+nn*.1),z-.05) for q in t],[(*(A+d*q+nn*(.45+depth)),z-.05) for q in t],.022,mat,5)
        for k in range(4):
            if g.random()<.85: s=g.uniform(0,.12)*L; e=L*g.uniform(.85,1); c=(A+B)/2+nn*(.36+k*.25); bars(m,[(*(A+d*s+nn*(.36+k*.25)),z+.02)],[(*(A+d*e+nn*(.36+k*.25)),z+.02)],.225,.04,'ter_wood_old')
    for i in range(0,n,2):
        for j,z in enumerate(zs[:-1]): a,b=(i,i+1) if j%2 else(i+1,i); rods(m,[(*(A+d*t[a]+nn*(.24+depth)),z)],[(*(A+d*t[b]+nn*(.24+depth)),z+2)],.02,mat,5)
    if net:
        for i in range(n):
            for z in zs[:-1]:
                if g.random()<net: q=np.linspace(0,1,7); G=np.stack([np.c_[A+d*(t[i]+(t[i+1]-t[i])*q)[:,None]+nn*(.27+depth+.05*np.sin(q*5+k*3+i))[:,None],np.full(7,z+2*k)] for k in(0,.5,1)]); m.grid(G,'ter_net',np.full((21,2),.3+.05*i))
    return m
def signframe(m,g,p,w=15.,h=4.6,rot=0.,cells=6,base=1.8,depth=2.2):
    """big red roof sign seen from behind (viewer at -y): lattice, back stays, glowing boxes facing +y"""
    L=Mesh(); X=np.linspace(-w/2,w/2,cells+1); z0,z1=base,base+h
    for y in(0,-.55): rods(L,[(x,y,0) for x in X],[(x,y,z1+.3) for x in X],.05,'ter_iron',6); [rods(L,[(X[0]-.4,y,z)],[(X[-1]+.4,y,z)],.04,'ter_iron',6) for z in np.linspace(z0-.15,z1+.15,5)]
    zz=np.linspace(z0-.15,z1+.15,5); rods(L,[(x,0,z) for x in X for z in zz],[(x,-.55,z) for x in X for z in zz],.028,'ter_iron',5); rods(L,[(x,0,a) for x in X for a in zz[:-1]],[(x,-.55,b) for x in X for b in zz[1:]],.022,'ter_iron',5); A=[(X[i],-.55,zz[j]) for i in range(cells) for j in range(4)]; B=[(X[i+1],-.55,zz[j+1]) for i in range(cells) for j in range(4)]; rods(L,A[::2],B[::2],.02,'ter_iron',5); rods(L,[(x,-.55,z1*.82) for x in X],[(x,-.55-depth,.05) for x in X],.045,'ter_iron',6); rods(L,[(x,-.55,z0) for x in X],[(x,-.55-depth*.5,z1*.41) for x in X],.03,'ter_iron',5); boxes(L,[(x,-.55-depth,.08) for x in X]+[(x,-.27,.08) for x in X],[(.6,.6,.18)]*(cells+1)+[(.5,1.1,.16)]*(cells+1),'ter_conc2')
    for i in range(cells):   # light boxes
        a,b=X[i]+.12,X[i+1]-.12; mt='ter_sign_pale' if i in(1,2) else 'ter_red'; y=.16; q=.08; L.quad((a+q,y,z0+q),(b-q,y,z0+q),(b-q,y,z1-q),(a+q,y,z1-q),mt,((i+.02,0),(i+.98,0),(i+.98,1),(i+.02,1))); L.quad((a,y+.35,z0),(b,y+.35,z0),(b,y+.35,z1),(a,y+.35,z1),'ter_sign_red',((i,0),(i+1,0),(i+1,1),(i,1))); boxes(L,[((a+b)/2,y+.17,z0),((a+b)/2,y+.17,z1),(a,y+.17,(z0+z1)/2),(b,y+.17,(z0+z1)/2)],[(b-a,.36,.05)]*2+[(.05,.36,h)]*2,'ter_iron'); m_=(a+b)/2; bars(L,[(m_,y-.03,z0),(a,y-.03,z0+h*.5)],[(m_,y-.03,z1),(b,y-.03,z0+h*.5)],.10,.06,'ter_iron')
    boxes(L,[(0,-1.0,z0-.32)],(w,.75,.05),'ter_galv'); rail(L,[(-w/2,-1.36),(w/2,-1.36)],z0-.3,1.,'ter_iron',2.); ladder(L,(-w/2+.8,-1.5),0,z0-.3,0,False); boxes(L,[(x,-.8,.5) for x in(-w*.3,w*.2)],(.7,.35,.9),'ter_paintsteel')
    for x in(-w*.32,w*.05,w*.36): L.light((x,-.75,z0+h*.45),(1.2,.06,.10),15,.4,rng=26.); L.light((x,1.4,z0+h*.5),(1.2,.05,.10),26,.5,rng=30.)
    return _in(m,L,p,rot)
def blob(g,r,asp=1.,k=44,rough=.32):
    a=np.arange(k)/k*2*np.pi; q=1+sum(g.normal(0,rough/(j**.8))*np.cos(j*a+g.uniform(0,6.28)) for j in range(1,8)); q=np.clip(q,.25,2.); t=g.uniform(0,3.14); P=np.c_[r*q*np.cos(a)*asp,r*q*np.sin(a)/asp]; c,s=np.cos(t),np.sin(t); return P@np.array([[c,s],[-s,c]])
def puddle(m,g,p,r,inside=None):
    B=blob(g,r,g.uniform(1.,1.7)); k=len(B)
    for s,z,mt in((1.18,.004,'ter_damp'),(1.,.007,'ter_puddle')):
        Q=B*s+A_(*p[:2]);
        if inside: Q=np.clip(Q,A_(inside[0],inside[1]),A_(inside[2],inside[3]))
        m.add(np.r_[np.c_[Q,np.full(k,p[2]+z)],[(p[0],p[1],p[2]+z)]],[(i,(i+1)%k,k) for i in range(k)],mt)
    return m
def junk(m,g,p,n=8,r=1.6):
    x,y,z=p
    for _ in range(n):
        q=g.random(); c=A_(x+g.normal(0,r*.5),y+g.normal(0,r*.5),z); a=g.uniform(0,3.1)
        if q<.22: boxes(m,[c+A_(0,0,.075+.15*i) for i in range(int(g.integers(1,5)))],(1.1,.9,.13),'ter_wood_old',a)
        elif q<.38: m.lathe([(.13,0),(.16,.30),(.145,.30),(.12,.02)],['ter_acwhite','ter_tarp','ter_iron'][g.integers(3)],12,c)
        elif q<.55: s=g.uniform(.3,.7,3); boxes(m,[c+A_(0,0,s[2]/2)],s,['ter_paintsteel','ter_wood_old','ter_acwhite'][g.integers(3)],a)
        elif q<.70: k=int(g.integers(3,7)); rods(m,[c+A_(0,.07*i,.05+.0*i) for i in range(k)],[c+A_(np.cos(a)*2.4,np.sin(a)*2.4+.07*i,.05) for i in range(k)],.03,'ter_rust',6)
        elif q<.82: k=12; boxes(m,[c+A_((i%4)*.22-.4,g.normal(0,.01),.04+.075*(i//4)) for i in range(k)],(.21,.10,.065),'ter_brick',0)
        elif q<.92: m.lathe([(.29,0),(.29,.86),(.01,.87)],['ter_rust','ter_tarp'][g.integers(2)],16,c); _hoop(m,c[:2],.295,z+.3,.012,'ter_iron',16); _hoop(m,c[:2],.295,z+.58,.012,'ter_iron',16)
        else: G=np.stack([np.c_[np.linspace(-1,1,9)*.9+c[0],np.full(9,v)+c[1],z+.05+.42*np.exp(-(np.linspace(-1,1,9)**2+(v/.7)**2)*1.5)*(1+.2*np.sin(np.arange(9)*2.1+v*7))] for v in np.linspace(-.8,.8,7)]); m.grid(G,'ter_tarp',None,False)
    return m
def garden(m,g,p,w=9.,d=6.,rot=0.,lamp=True):
    """roof garden: timber deck, raised beds, pergola with climbers, small trees, bench, table, string lights"""
    L=Mesh(); n=int(d/.15); [boxes(L,[(0,-d/2+(i+.5)*.15,.05) for i in range(k,n,3)],(w,.14,.05),f'ter_deck{k}') for k in range(3)]
    for c,s in(((-w/2+.4,0),(.8,d)),((0,d/2-.4),(w-1.8,.8)),((w/2-.4,.8),(.8,d-1.8))):
        planter(L,(*c,.05),(*s,.55),'ter_corten' if c[0] else 'ter_wood_old'); k=int(max(s)/.8)
        for i in range(k): u=(-.5+(i+.5)/k)*max(s); q=(c[0]+(u if s[0]>s[1] else 0),c[1]+(u if s[1]>s[0] else 0)); h=g.uniform(.6,1.2); shrub(L,g,(*q,.6+h*.42),(.5,.45,h*.6),650,.085) if g.random()<.7 else grass(L,g,[(q[0]+g.normal(0,.12),q[1]+g.normal(0,.12),.6) for _ in range(5)],h*1.2,30,w=.018)
    for x,y in((-w/2+.4,d*.3),(w*.18,d/2-.4),(w/2-.4,d*.05)): tree(L,g,(x,y,.6),g.uniform(2.2,3.2),g.uniform(.9,1.3),2600,.10,None,.05)
    X=(-w*.22,w*.18);Y=(-d*.38,d*.12); bars(L,[(x,y,.05) for x in X for y in Y],[(x,y,2.5) for x in X for y in Y],.11,.11,'ter_wood_old'); bars(L,[(X[0]-.4,y,2.56) for y in Y],[(X[1]+.4,y,2.56) for y in Y],.07,.15,'ter_wood_old'); k=np.linspace(X[0]-.2,X[1]+.2,9); bars(L,[(x,Y[0]-.4,2.68) for x in k],[(x,Y[1]+.4,2.68) for x in k],.05,.11,'ter_wood_old'); shrub(L,g,((X[0]+X[1])/2+.4,Y[1],2.72),((X[1]-X[0])*.45,.8,.28),1700,.09); dinner(L,g,((X[0]+X[1])/2,(Y[0]+Y[1])/2,.075),3,4,0,rot=.1,ch=1); boxes(L,[(w*.33,-d*.36,.42),(w*.33,-d*.36,.22)],[(1.6,.4,.05),(1.4,.3,.35)],'ter_oak')
    if lamp:
        for y in Y: t=np.linspace(X[0],X[1],15); C=np.c_[t,np.full(15,y),2.42-.10*np.sin(np.linspace(0,2*np.pi,15))**2]; balls(L,C,.028,'ter_bulb',1); rods(L,C[:-1],C[1:],.005,'black',4)
        L.light(((X[0]+X[1])/2,(Y[0]+Y[1])/2,2.25),(1,.54,.22),16,.3,rng=13.)
    return _in(m,L,p,rot)
def roofdeck(m,g,x0,y0,x1,y1,z,mat='ter_bitumen',para=1.05,pmat='ter_conc',npud=5,seams=True,cope='ter_galv',rail_=False,sides='SENW'):
    """flat roof surface at z with felt seams, patches, puddles, parapet + coping. rectangle x0..x1,y0..y1 = inner face of the walls"""
    m.cap([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,mat); W_,D=x1-x0,y1-y0; t=.24
    if seams:
        X=np.arange(x0+1.05,x1-.2,1.05); n=len(X); boxes(m,np.c_[X,np.full(n,(y0+y1)/2),np.full(n,z+.002)],(.07,D-.1,.012),'ter_patch'); k=int(W_*D/26)
        if k: boxes(m,np.c_[g.uniform(x0+1.5,x1-1.5,k),g.uniform(y0+1.5,y1-1.5,k),np.full(k,z+.003)],np.c_[g.uniform(.5,2.6,k),g.uniform(.5,2.2,k),np.full(k,.016)],'ter_patch',g.normal(0,.05,k)); boxes(m,np.c_[g.uniform(x0+1.5,x1-1.5,k),g.uniform(y0+1.5,y1-1.5,k),np.full(k,z+.003)],np.c_[g.uniform(.5,3.,k),g.uniform(.4,1.6,k),np.full(k,.014)],'ter_membrane',g.normal(0,.05,k))
    for _ in range(int(npud*1.8)): r=g.uniform(.35,1.)**1.3*2.6; puddle(m,g,(g.uniform(x0+1.2,x1-1.2),g.uniform(y0+1.2,y1-1.2),z+.012),r,(x0+.05,y0+.05,x1-.05,y1-.05))
    if para:
        E=dict(S=((x0-t,y0-t/2),(x1+t,y0-t/2)),N=((x0-t,y1+t/2),(x1+t,y1+t/2)),W=((x0-t/2,y0-t),(x0-t/2,y1+t)),E=((x1+t/2,y0-t),(x1+t/2,y1+t)))
        for s in sides:
            a,b=map(np.array,E[s]); c=(a+b)/2; L=np.linalg.norm(b-a); h_=s in'SN'; m.box((*c,z+para/2-.15),(L if h_ else t,t if h_ else L,para+.3),pmat); n=max(1,int(L/2.4)); q=(np.arange(n)+.5)/n; C=np.c_[a+(b-a)*q[:,None],np.full(n,z+para+.02)]; S=(L/n-.012,t+.12,.05) if h_ else(t+.12,L/n-.012,.05); boxes(m,C,S,cope)
            i=A_(*{'S':(0,1),'N':(0,-1),'W':(1,0),'E':(-1,0)}[s]); f=c+i*(t/2+.02); boxes(m,[(*f,z+.14)],(L-2*t,.05,.28) if h_ else(.05,L-2*t,.28),'ter_patch')   # felt upstand
            if rail_: e=.0; rail(m,[a,b],z+para+.04,.75,'ter_galv',2.)
    return m
def wallclutter(m,g,A,B,z0,z1,bay,fl,ac=.2,pipe=.22,bands='ter_conc',bal=(),balmat='ter_conc',sill=.3,winx=.5,ledge=.07,pier=0.,awn=0.,dish_=.02):
    """things on the wall A->B (CCW, outside right hand): floor bands, sills, condensers, balconies, down pipes, cables"""
    A,B=A_(*A),A_(*B); d=nz(B-A); n=A_(d[1],-d[0]); L=np.linalg.norm(B-A); nb=int(round(L/bay)); a=np.arctan2(d[1],d[0]); F0=int(np.ceil(z0/fl)); F1=int(round(z1/fl)); fl_=np.arange(F0,F1); at=lambda s,o,z:np.c_[A+d*np.atleast_1d(s)[:,None]+n*np.atleast_1d(o)[:,None] if np.ndim(o) else A+d*np.atleast_1d(s)[:,None]+n*o,np.broadcast_to(z,(len(np.atleast_1d(s)),))]
    if ledge: k=len(fl_)+1; zz=np.r_[fl_,F1]*fl; boxes(m,at(np.full(k,L/2),ledge/2,zz),(L+.02,ledge,.16),bands,a)
    I,J=np.meshgrid(np.arange(nb),fl_); I=I.ravel();J=J.ravel(); free=~np.isin(I,bal); s=(I+.5)*bay; z=J*fl; k=free; boxes(m,at(s[k],.07,z[k]+fl*sill-.03),(bay*winx+.24,.16,.06),bands,a)
    q=free&(g.random(len(I))<ac);
    if q.any(): s_=s[q]+bay*winx*g.choice([-.25,.2,.62],q.sum()); X=[xform((*(A+d*u+n*.32),w),a) for u,w in zip(s_,z[q]+fl*sill-.72)]; h=g.random(len(X))<.6; stamp(m,ac_small(0),[x for x,y in zip(X,h) if y]); stamp(m,ac_small(1),[x for x,y in zip(X,h) if not y])
    for i in range(nb+1):
        if g.random()<pipe: o=g.uniform(-.2,.2); u=np.clip(i*bay+o,.2,L-.2); mt=str(g.choice(['ter_pvc','ter_rust','ter_galv'])); rods(m,at(u,.10,z0),at(u,.10,z1+.2),.055,mt,7); zz=np.arange(z0+1,z1,3.); rods(m,at(np.full(len(zz),u),.10,zz),at(np.full(len(zz),u),.10,zz+.12),.07,mt,7)
        if g.random()<pipe*.8: u=np.clip(i*bay+g.uniform(-.35,.35),.1,L-.1); rods(m,at(u,.02,z0),at(u,.02,z1),.015,'black',4)
    if pier: u=np.arange(nb+1)*bay; u=np.clip(u,.2,L-.2); boxes(m,at(u,pier/2,(z0+z1)/2),(.42,pier,z1-z0),bands,a)
    q=free&(g.random(len(I))<awn)
    if q.any(): c=at(s[q],.35,z[q]+fl*(sill+.56)); boxes(m,c,(bay*winx+.3,.75,.035),'ter_rust',a)
    q=free&(g.random(len(I))<dish_)
    for u,w in zip(s[q],z[q]): P=A+d*(u+bay*.36)+n*.3; dish(m,(*P,w+fl*.3),.36,a-np.pi/2+g.normal(0,.5),.7,.15)
    q=np.isin(I,bal)
    if q.any():
        S=s[q];Z=z[q]; dp=1.25; w=bay-.12; K=len(S); boxes(m,at(S,dp/2,Z-.02),(w,dp,.15),bands,a); t=g.random(K); solid=t<.35
        if solid.any(): boxes(m,at(S[solid],dp-.05,Z[solid]+.55),(w,.09,1.0),balmat,a); [boxes(m,at(S[solid]+x*(w/2-.045),dp/2,Z[solid]+.55),(.09,dp,1.0),balmat,a) for x in(-1,1)]
        o=~solid; So,Zo=S[o],Z[o]; ko=len(So)
        for x in(-1,1): bars(m,at(So+x*(w/2-.03),.05,Zo+1.02),at(So+x*(w/2-.03),dp-.03,Zo+1.02),.04,.04,'ter_iron')
        bars(m,at(So-w/2,dp-.03,Zo+1.02),at(So+w/2,dp-.03,Zo+1.02),.045,.045,'ter_iron'); u=np.arange(0,w+.01,.17); U=np.repeat(So,len(u))+np.tile(u,ko)-w/2; bars(m,at(U,dp-.03,np.repeat(Zo,len(u))+.06),at(U,dp-.03,np.repeat(Zo,len(u))+1.02),.016,.016,'ter_iron',False); v=np.arange(.1,dp-.05,.19); U=np.repeat(np.r_[So-w/2+.03,So+w/2-.03],len(v)); V=np.tile(v,2*ko); ZZ=np.repeat(np.r_[Zo,Zo],len(v)); bars(m,at(U,V,ZZ+.06),at(U,V,ZZ+1.02),.016,.016,'ter_iron',False)
        for u,zz,r in zip(S,Z,g.random((K,4))):
            P=lambda x,y,h:(*(A+d*(u+x)+n*y),zz+h)
            if r[0]<.35: X=xform(P(g.uniform(-.8,.8),.45,.08),a); m.merge(ac_small(0),X)
            if r[1]<.45:
                for x in np.arange(-w/2+.35,w/2-.3,.34):
                    if g.random()<.6: ww=.28;hh=g.uniform(.4,.9); G=np.stack([np.c_[[P(x+e*ww+.0,dp-.35+.03*np.sin(e*9+x*5),2.25-hh*k_) for e in np.linspace(0,1,5)]] for k_ in(0,.5,1)]); m.grid(G,str(g.choice(['ter_cloth_w','ter_cloth_b','ter_cloth_r','ter_sheer'])),np.full((15,2),g.random()))
                rods(m,[P(-w/2,dp-.35,2.26)],[P(w/2,dp-.35,2.26)],.012,'ter_steel',5)
            if r[2]<.30: [shrub(m,g,P(x,dp-.25,.95 if r[3]<.5 else .5),(.32,.22,.3),150,.09,None,5,False) for x in g.uniform(-w/2+.3,w/2-.3,3)]
            if r[3]<.25: boxes(m,[P(g.uniform(-1,1),.5,.45)],(.7,.5,.8),'ter_wood_old',a)
    return m
def shaft(m,g,x0,y0,x1,y1,zt,zb,mat,**k):
    """rectangular shaft zb..zt with facade material, clutter only on the top 60 m"""
    P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; r=MT.REG[mat]['p']; bay,fl,winx,_,sill=[float(q) for q in r[:5]]; bal=k.pop('bal',{}); skip=k.pop('skip','')
    for i,s in enumerate('SENW'):
        A,B=P[i],P[(i+1)%4]; L=np.hypot(B[0]-A[0],B[1]-A[1]); m.quad((*A,zb),(*B,zb),(*B,zt),(*A,zt),mat,((i*bay*200,zb),(i*bay*200+L,zb),(i*bay*200+L,zt),(i*bay*200,zt)))
        if s not in skip: wallclutter(m,g,A,B,max(zb,zt-60),zt,bay,fl,winx=winx,sill=sill,bal=bal.get(s,()),**k)
    return m
def clutter(m,g,x0,y0,x1,y1,z,n,avoid=()):
    """scatter of small vents, pots, cables, dishes, aerials; avoid = list of (x,y,r)"""
    av=list(avoid); T=0;c=0
    while c<n and T<n*30:
        T+=1; x,y=g.uniform(x0+.8,x1-.8),g.uniform(y0+.8,y1-.8)
        if any((x-a)**2+(y-b)**2<(r+.5)**2 for a,b,r in av): continue
        q=g.random(); r=.6
        if q<.44: vent(m,(x,y,z),int(g.choice([0,0,1,1,2,2,2,3,4])))
        elif q<.60: dish(m,(x,y,z),g.uniform(.3,.62),g.uniform(0,6.28),g.uniform(.5,.9),g.uniform(.3,.8))
        elif q<.72: antenna_mast(m,g,(x,y,z),g.uniform(2.,5.),int(g.integers(1,4)),g.uniform(1.2,2.2)); r=1.
        elif q<.82: m.merge(ac_small(int(g.integers(2))),xform((x,y,z+.12),g.uniform(0,6.28))); boxes(m,[(x,y,z+.05)],(.9,.5,.10),'ter_conc2')
        else: junk(m,g,(x,y,z),int(g.integers(2,6)),1.1); r=1.3
        av.append((x,y,r)); c+=1
    for _ in range(max(2,n//3)): a=A_(g.uniform(x0+.5,x1-.5),g.uniform(y0+.5,y1-.5)); b=a+g.normal(0,1,2)*A_(x1-x0,y1-y0)*.35; b=np.clip(b,A_(x0+.4,y0+.4),A_(x1-.4,y1-.4)); cable(m,g,a,b,z+.02,g.uniform(.010,.022),int(g.integers(1,4)))
    return av
# ============================================================================ the five blocks
def _r0(m,g,h):
    """0: residential slab, 39.6 x 19.8, balcony stacks, laundry, tanks, garden"""
    fl=3.0; H=round(h/fl)*fl; X,Y=19.8,9.9; shaft(m,g,-X,-Y,X,Y,H,0,'ter_res0',bal=dict(S=(1,2,5,6,9,10),N=(0,3,4,7,8,11),E=(2,3),W=(2,3)),ac=.28,bands='ter_conc')
    t=.24; roofdeck(m,g,-X+t,-Y+t,X-t,Y-t,H,'ter_bitumen',1.1,'ter_conc',8); z=H
    for x,hh in((-9.9,5.6),(9.9,3.1)): stair_hut(m,g,(x,3.6,z),6.2,5.4,hh,0.,'ter_conc',10.);
    tank_panel(m,g,(-9.9,3.6,z+5.7),4.2,3.2,2.2,0,.5); antenna_mast(m,g,(-12.4,5.6,z+5.7),7.5,4,2.6); rail(m,[(-12.8,1.1),(-7.,1.1),(-7.,6.1),(-12.8,6.1)],z+5.75,1.0,closed=True); ladder(m,(-6.6,3.),z+.2,z+5.7,np.pi/2)
    tank_steel(m,g,(2.2,5.2,z),1.25,2.3,.4); tank_steel(m,g,(-1.0,5.6,z),1.05,2.0,1.2); tank_steel(m,g,(4.9,6.6,z),.9,1.7,.2)
    drying(m,g,(1.0,-4.6,z),8.5,4,.04); drying(m,g,(-11.8,-5.,z),7.,4,-.03,.75); garden(m,g,(14.6,-4.6,z),8.4,7.4,0.); condenser_row(m,g,(12.6,7.6,z),4); condenser_row(m,g,(-19.0,7.9,z),3)
    pipes(m,g,[(-6.,2.),(6.2,2.),(6.2,-1.),(9.4,-1.)],z,4); pipes(m,g,[(-18.8,0),(-18.8,6.6)],z,3); ducts(m,z,[(13.2,3.2,.75),(18.4,3.2,.75),(18.4,8.6,.75)],.6,.45)
    skylight(m,(-4.2,-7.4,z),2.6,1.6,0.,power=5.); telecom(m,g,(9.0,5.2,z+3.2),5.2); dish(m,(11.6,5.4,z+3.2),.75,-1.2,.7,.6)
    for x in(-19.2,-3.,7.): wire(m,(-12.4,5.6,z+11.),(x,-9.4,z+1.2),1.2)
    walkway(m,[(-6.4,-1.2),(6.,-1.2)],z); bristle(m,g,-X+t,-Y+t,X-t,Y-t,z,24); bristle(m,g,-12.8,1.1,-7.,6.1,z+5.7,7); clutter(m,g,-X+1,-Y+1,X-1,Y-1,z,36,[(-9.9,3.6,4.2),(9.9,3.6,4.2),(1,-4.6,4),(-11.8,-5,3.4),(14.6,-4.6,5.2),(2.2,5.2,1.6),(-1,5.6,1.4),(4.9,6.6,1.2),(14.8,7.6,3.2),(-16.8,7.9,2.8),(-4.2,-7.4,1.6),(0,2,1),(4,2,1),(18.4,5,1)])
def _r1(m,g,h):
    """1: old brick apartment house 36.4 x 26, setback penthouse, chimneys, timber water tank, skylights"""
    fl=3.2; H=round(h/fl)*fl; Z=H-2*fl; X,Y=18.2,13.; shaft(m,g,-X,-Y,X,Y,Z,0,'ter_res1',ac=.16,bands='ter_conc3',pipe=.3,awn=.05,bal=dict(W=(4,5)),balmat='ter_brick')
    for q,(o,hh) in enumerate(((.18,.25),(.34,.18),(.50,.22))): [boxes(m,[(x,y,Z-.95+q*.30)],s,'ter_conc3') for x,y,s in((0,-Y-o/2,(2*X+2*o,o,hh)),(0,Y+o/2,(2*X+2*o,o,hh)),(-X-o/2,0,(o,2*Y,hh)),(X+o/2,0,(o,2*Y,hh)))]   # cornice
    k=np.arange(-X+.4,X,.9); boxes(m,np.r_[np.c_[k,np.full(len(k),-Y-.2),np.full(len(k),Z-.72)],np.c_[k,np.full(len(k),Y+.2),np.full(len(k),Z-.72)]],(.16,.38,.36),'ter_conc3'); k=np.arange(-Y+.4,Y,.9); boxes(m,np.r_[np.c_[np.full(len(k),-X-.2),k,np.full(len(k),Z-.72)],np.c_[np.full(len(k),X+.2),k,np.full(len(k),Z-.72)]],(.38,.16,.36),'ter_conc3')
    t=.3; roofdeck(m,g,-X+t,-Y+t,X-t,Y-t,Z,'ter_gravel',.95,'ter_brick',5,True,'ter_conc3')
    x0,y0,x1,y1=-11.2,-2.4,5.6,8.8; m.prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],Z,H,'ter_pent'); [wallclutter(m,g,a,b,Z,H,2.8,3.2,ac=.2,winx=.58,sill=.26,bands='ter_conc3',dish_=0) for a,b in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0)))]; roofdeck(m,g,x0+t,y0+t,x1-t,y1-t,H,'ter_bitumen',.7,'ter_brick',3,True,'ter_conc3')
    tank_wood(m,g,(-7.4,4.6,H),1.95,3.4,3.4,.3); stair_hut(m,g,(1.6,5.2,H),3.8,3.4,2.8,0,'ter_brick',7.); chimney(m,g,(4.6,.2,H),1.5,.9,2.9,np.pi/2); chimney(m,g,(-10.2,-1.0,H),1.9,.8,2.4,0); antenna_mast(m,g,(-.6,1.2,H),5.5,3,2.2); [vent(m,(x,y,H),q) for x,y,q in((-3.6,-.8,1),(-1.8,7.4,3),(3.4,2.2,2),(-4.2,7.4,0),(-9.8,7.6,2))]; dish(m,(2.6,1.0,H),.6,-1.7,.7)
    chimney(m,g,(-16.6,9.4,Z),2.4,.95,3.6,np.pi/2,'ter_brick',4); chimney(m,g,(16.8,6.2,Z),2.2,.95,4.6,np.pi/2,'ter_brick2',4); chimney(m,g,(16.8,-6.6,Z),2.2,.95,4.2,np.pi/2,'ter_brick',3); chimney(m,g,(-16.6,-7.2,Z),1.7,.9,3.4,np.pi/2,'ter_brick2',3)
    skylight(m,(9.8,-8.2,Z),5.2,2.6,0,power=9.); skylight(m,(-7.4,-8.6,Z),3.6,2.,0,power=6.); skylight(m,(10.4,3.6,Z),2.2,4.2,0,power=6.,ribs=3); garden(m,g,(-13.0,-.4,Z),6.4,7.,np.pi/2) if False else None
    drying(m,g,(.6,-7.6,Z),7.5,4,.05,.7); condenser_row(m,g,(8.4,10.8,Z),5); pipes(m,g,[(6.2,8.8),(6.2,-4.4),(-12.6,-4.4)],Z,3); ducts(m,Z,[(7.4,6.8,.7),(12.8,6.8,.7),(12.8,-3.6,.7)],.65,.5); tank_steel(m,g,(-14.6,3.2,Z),1.1,2.2,0,1.4); stair_hut(m,g,(13.6,-10.6,Z),2.6,2.4,2.5,0,'ter_brick',7.)
    rail(m,[(x0+.4,y0+.4),(x1-.4,y0+.4)],H+.72,.6,'ter_iron'); ladder(m,(5.95,2.),Z+.1,H+.6,np.pi/2); wire(m,(-.6,1.2,H+5.2),(16.8,6.2,Z+5.),1.); wire(m,(-.6,1.2,H+5.),(-16.6,-7.2,Z+3.8),1.2); bristle(m,g,-X+t,-Y+t,X-t,Y-t,Z,24); bristle(m,g,x0+t,y0+t,x1-t,y1-t,H,14); clutter(m,g,-X+1,-Y+1,X-1,-3.2,Z,20,[(9.8,-8.2,3),(-7.4,-8.6,2.2),(.6,-7.6,4),(13.6,-10.6,2),(-16.6,-7.2,1.4)]); clutter(m,g,6.6,-3,X-1,Y-1,Z,8,[(10.4,3.6,2.4),(11,10.8,3.6),(12.8,2,1),(16.8,6.2,1.4)]); clutter(m,g,-X+1,-3,x0-.8,Y-1,Z,8,[(-14.6,3.2,1.6),(-16.6,9.4,1.5)])
def _r2(m,g,h):
    """2: dark concrete tower 30 x 24 with ribs, scaffolded flank, crane rails and the red sign frame seen from behind"""
    fl=3.0; H=round(h/fl)*fl; X,Y=15.,12.; shaft(m,g,-X,-Y,X,Y,H,0,'ter_res2',ac=.24,bands='ter_conc2',pier=.30,pipe=.15,bal=dict(S=(4,5)),balmat='ter_conc2')
    m.box((-X-1.6,2,H/2-2.2),(3.2,8,H-4.4),'ter_conc2'); boxes(m,[(-X-1.6,2,H-4.3)],(3.5,8.3,.25),'ter_conc'); wz=np.arange(H-60,H-6,fl); boxes(m,np.c_[np.full(len(wz),-X-3.21),np.full(len(wz),2.),wz+1.2],(.04,.9,1.1),'ter_glow'); bars(m,[(-X-3.24,2.,q+.65) for q in wz],[(-X-3.24,2.,q+1.75) for q in wz],.05,.05,'ter_iron')
    t=.26; roofdeck(m,g,-X+t,-Y+t,X-t,Y-t,H,'ter_membrane',1.2,'ter_conc2',7,True,'ter_galv'); z=H
    scaffold(m,g,(-X,-2.4),(-X,-12.),H-20,H+3.8,1.1,net=.22); scaffold(m,g,(-X+.2,-Y),(-X+6.4,-Y),H-8,H+3.8,1.0,net=.15); scaffold(m,g,(X,3.),(X,11.8),H-4,H+2.,1.,net=.1); lattice(m,(-X-2.0,-8.6,H-22),1.4,1.4,31,16,'ter_rust',.08)
    signframe(m,g,(4.4,9.2,z),17.,4.4,0.,7,2.2); stair_hut(m,g,(-7.4,5.4,z),7.2,6.4,5.2,0,'ter_conc2',9.); tank_panel(m,g,(-7.4,5.4,z+5.35),4.6,3.6,2.1,0,.5); lattice(m,(-10.0,8.0,z+5.3),.9,.35,9.,10,'ter_iron',.06); telecom(m,g,(-4.6,8.,z+5.3),4.6); antenna_mast(m,g,(-10.4,2.8,z+5.3),5.,3,2.); rail(m,[(-10.8,2.4),(-4.,2.4),(-4.,8.4),(-10.8,8.4)],z+5.4,1.,closed=True); ladder(m,(-3.6,4.4),z+.2,z+5.4,np.pi/2)
    chiller(m,g,(7.,-1.6,z),6.); cooling_tower(m,g,(1.2,-7.2,z),2.4,3.); cooling_tower(m,g,(4.6,-7.2,z),2.4,3.); pipes(m,g,[(-2.6,-4.6),(11.,-4.6),(11.,-9.6)],z,4,.08,.26); ducts(m,z,[(-3.6,1.2,.8),(2.6,1.2,.8),(2.6,4.6,.8)],.8,.6); condenser_row(m,g,(-9.6,-9.6,z),4); skylight(m,(10.4,-8.4,z),3.2,2.2,0.,power=6.)
    for s in(-1,1): bars(m,[(-X+1.1,s*(Y-1.1),z+.34)],[(X-1.1,s*(Y-1.1),z+.34)],.12,.16,'ter_iron'); q=np.arange(-X+1.4,X-1,2.6); boxes(m,np.c_[q,np.full(len(q),s*(Y-1.1)),np.full(len(q),z+.13)],(.3,.4,.26),'ter_conc2')
    junk(m,g,(-11.6,-4.,z),12,2.4); junk(m,g,(12.2,3.4,z),8,1.6); walkway(m,[(-3.,-1.8),(3.2,-1.8)],z); bristle(m,g,-X+t,-Y+t,X-t,Y-t,z,20); bristle(m,g,-10.8,2.4,-4.,8.4,z+5.4,8); clutter(m,g,-X+1,-Y+1,X-1,Y-1,z,28,[(4.4,7.8,9),(-7.4,5.4,4.8),(7,-1.6,4),(2.9,-7.2,3.6),(-7.4,-9.6,3.6),(10.4,-8.4,2.2),(11,-6,1),(0,1.2,1),(-11.6,-4,2.2)])
def _r3(m,g,h):
    """3: office block 45 x 30, stepped L roof, chillers, ducts, puddles, guard rails, light line on the parapet, tall pole"""
    fl=3.6; H=round(h/fl)*fl; X,Y=22.5,15.; Zl=H-2*fl; xs=4.5   # low wing x>xs
    shaft(m,g,-X,-Y,xs,Y,H,0,'ter_off3',ac=.06,bands='ter_conc',pier=.22,pipe=.1,skip='E'); shaft(m,g,xs,-Y,X,Y,Zl,0,'ter_off3',ac=.06,bands='ter_conc',pier=.22,pipe=.1,skip='W'); m.quad((xs,-Y,Zl),(xs,Y,Zl),(xs,Y,H),(xs,-Y,H),'ter_off3',((0,Zl),(30,Zl),(30,H),(0,H))); wallclutter(m,g,(xs,-Y),(xs,Y),Zl,H,3.,3.6,ac=.3,winx=.84,sill=.26,bands='ter_conc',pipe=.4)
    t=.3; roofdeck(m,g,-X+t,-Y+t,xs-t,Y-t,H,'ter_bitumen',.95,'ter_conc',9,True,'ter_galv'); roofdeck(m,g,xs+.02,-Y+t,X-t,Y-t,Zl,'ter_bitumen',.95,'ter_conc',10,True,'ter_galv',True,'SEN')
    for (a,b,z) in(((-X,-Y),(xs,-Y),H),((-X,-Y),(-X,Y),H),((xs,-Y),(X,-Y),Zl),((X,-Y),(X,Y),Zl)):   # warm light line under the coping, inside
        a,b=A_(*a),A_(*b); d=nz(b-a); c=(a+b)/2; i=-c/np.linalg.norm(c) if False else (A_(0,1) if abs(d[0])>.5 else(A_(1,0) if a[0]<0 else A_(-1,0))); L=np.linalg.norm(b-a); n=int(L/3); q=(np.arange(n)+.5)/n; keep=g.random(n)<.86; P=(a+(b-a)*q[:,None]+i*.56)[keep]; boxes(m,np.c_[P,np.full(len(P),z+.80)],(2.5,.05,.05) if abs(d[0])>.5 else(.05,2.5,.05),'ter_glow_hi'); [m.light((*(a+(b-a)*q_+i*.66),z+.72),(1,.56,.24),9,.3,rng=12.) for q_ in np.linspace(.12,.88,max(2,int(L/9)))]
    z=H; stair_hut(m,g,(-15.2,8.,z),7.6,6.,4.4,0,'ter_conc',11.); tank_panel(m,g,(-15.2,8.,z+4.6),5.,3.4,2.3,0,.5); telecom(m,g,(-12.2,10.,z+4.6),5.4); antenna_mast(m,g,(-18.2,10.4,z+4.6),8.,4,2.6); rail(m,[(-18.8,5.2),(-11.6,5.2),(-11.6,10.8),(-18.8,10.8)],z+4.65,1.,closed=True)
    chiller(m,g,(-5.2,9.6,z),7.2); chiller(m,g,(-5.2,5.2,z),7.2); cooling_tower(m,g,(-18.8,-1.2,z),3.,3.6); cooling_tower(m,g,(-15.2,-1.2,z),3.,3.6); ducts(m,z,[(-11.2,6.6,1.),(-9.8,6.6,1.),(-9.8,-6.2,1.),(1.6,-6.2,1.),(1.6,2.,1.)],1.1,.8); ducts(m,z,[(-8.,-6.2,.55),(-8.,-12.4,.55)],.6,.45); pipes(m,g,[(-13.4,-4.4),(-6.2,-4.4),(-6.2,3.2),(2.4,3.2)],z,4,.10,.32); skylight(m,(-15.6,-10.2,z),6.,3.,0.,power=11.,rise=1.); condenser_row(m,g,(-4.4,-11.4,z),5); rods(m,[(3.2,-12.6,z)],[(3.2,-12.6,z+14.)],.13,'ter_iron',10,.06); [boxes(m,[(3.2,-12.6,z+q)],(1.6,.08,.08),'ter_iron',.5) for q in(8.,11.)]; rods(m,[(3.2,-12.6,z+11.)]*3,[(3.2+3.*np.cos(a),-12.6+3.*np.sin(a) if False else -12.6+1.8*np.sin(a),z) for a in(.6,2.2,2.9)],.006,'ter_iron',3)
    walkway(m,[(-12.6,-7.6),(3.,-7.6)],z); walkway(m,[(-20.6,4.),(-20.6,-13.)],z); bristle(m,g,-X+t,-Y+t,xs-t,Y-t,z,22); bristle(m,g,-18.8,5.2,-11.6,10.8,z+4.6,8); clutter(m,g,-X+1,-Y+1,xs-1,Y-1,z,30,[(-15.2,8,5),(-5.2,7.4,5),(-17,-1.2,4.2),(-15.6,-10.2,3.6),(-4.,-6.2,4),(-9.8,0,1.4),(-1.6,-11.4,4),(1.6,-2,1.4),(3.2,-12.6,1),(-9,-4.4,2.4),(-6.2,0,1)])
    z=Zl; stair_hut(m,g,(8.6,9.8,z),6.4,5.6,3.2,0,'ter_conc',10.); stair_hut(m,g,(15.8,-9.6,z),4.4,7.6,4.6,0,'ter_conc2',0.); ducts(m,z,[(12.,8.,.8),(19.2,8.,.8),(19.2,-2.,.8)],.9,.7); condenser_row(m,g,(13.,11.8,z),5); tank_steel(m,g,(8.6,-10.6,z),1.1,3.4,np.pi/2,.6,True); pipes(m,g,[(6.2,5.4),(6.2,-7.),(12.8,-7.)],z,3,.07,.24); skylight(m,(12.6,.6,z),6.4,3.,0.,power=11.,rise=.9); antenna_mast(m,g,(15.8,-11.4,z+4.7),6.,3,2.); lattice(m,(15.4,-7.4,z+4.7),.7,.3,7.,9,'ter_iron',.05); bristle(m,g,xs+t,-Y+t,X-t,Y-t,z,18); walkway(m,[(17.6,5.),(17.6,-4.8)],z); clutter(m,g,xs+1,-Y+1,X-1,Y-1,z,26,[(8.6,9.8,4.4),(15.8,-9.6,4.8),(15.8,8,3),(16,11.8,3.6),(8.6,-10.6,2.8),(6.2,-1,1.),(12.6,.6,4),(19.2,2,1.4)])
def walkway(m,pts,z,w=.7):
    """galvanised grating walkway on low bearers"""
    P=np.asarray(pts,float)
    for a,b in zip(P[:-1],P[1:]):
        L=np.linalg.norm(b-a); d=nz(b-a); s=A_(-d[1],d[0]); n=int(L/.12); C=a+(b-a)*((np.arange(n)+.5)/n)[:,None]; bars(m,np.c_[C-s*w/2,np.full(n,z+.20)],np.c_[C+s*w/2,np.full(n,z+.20)],.035,.03,'ter_galv'); bars(m,[(*(a+s*q),z+.19) for q in(-w/2,0,w/2)],[(*(b+s*q),z+.19) for q in(-w/2,0,w/2)],.03,.06,'ter_galv'); k=max(2,int(L/1.8)); C=a+(b-a)*((np.arange(k)+.5)/k)[:,None]; boxes(m,np.c_[C,np.full(k,z+.08)],(.16,w+.1,.16),'ter_conc2',np.arctan2(d[1],d[0]))
    return m
def bristle(m,g,x0,y0,x1,y1,z,n=22,hut=None):
    """thin aerials, poles, conduit stubs and short posts along the parapets: the bristling roof line of old blocks"""
    for _ in range(n):
        q=g.random(); s=g.integers(4); u=g.uniform(.04,.96); x,y=((x0+(x1-x0)*u,y0+.35),(x1-.35,y0+(y1-y0)*u),(x0+(x1-x0)*u,y1-.35),(x0+.35,y0+(y1-y0)*u))[s]; h=g.uniform(1.6,4.2)*(1.35 if g.random()<.2 else 1)
        if q<.42: rods(m,[(x,y,z)],[(x+g.normal(0,.05),y+g.normal(0,.05),z+h)],g.uniform(.012,.03),'ter_iron' if q<.2 else 'ter_galv',5,.008)
        elif q<.62: antenna_mast(m,g,(x,y,z),h*1.1,int(g.integers(1,4)),0)
        elif q<.76: rods(m,[(x,y,z)],[(x,y,z+h)],.022,'ter_galv',5); k=int(g.integers(3,6)); a=g.uniform(0,3.1); d=A_(np.cos(a),np.sin(a),0); zz=z+h-np.arange(k)*.22; rods(m,np.c_[np.full((k,1),x),np.full((k,1),y),zz]-d*.45,np.c_[np.full((k,1),x),np.full((k,1),y),zz]+d*.45,.008,'ter_steel',4)   # dipole array
        elif q<.88:   # H frame carrying cables
            a=0 if s in(0,2) else np.pi/2; d=A_(np.cos(a),np.sin(a),0); p=A_(x,y,z); rods(m,[p-d*.8,p+d*.8],[p-d*.8+A_(0,0,h*.7),p+d*.8+A_(0,0,h*.7)],.028,'ter_rust',6); rods(m,[p-d*1.0+A_(0,0,h*q_) for q_ in(.45,.66)],[p+d*1.0+A_(0,0,h*q_) for q_ in(.45,.66)],.024,'ter_rust',6)
        else: dish(m,(x,y,z),g.uniform(.35,.6),g.uniform(0,6.28),g.uniform(.5,.9),g.uniform(.6,1.4))
    P=np.c_[g.uniform(x0+.5,x1-.5,(6,1)),g.uniform(y0+.4,y1-.4,(6,1)),z+g.uniform(1.6,3.2,(6,1))]
    for a,b in zip(P[:-1],P[1:]): wire(m,a,b,.4,.007)
    return m
def _finial(m,g,p,h=3.2):
    """ornamental cast iron exhaust stack with rings (dark silhouettes in the lower centre of R08)"""
    x,y,z=p; m.box((x,y,z+.45),(1.1,1.1,.9),'ter_brick2',0,'ter_conc3'); m.lathe([(.48,.9),(.48,1.0),(.26,1.12),(.20,1.3),(.18,h*.55),(.36,h*.56),(.38,h*.60),(.20,h*.64),(.17,h*.80),(.42,h*.82),(.46,h*.87),(.24,h*.90),(.20,h*.97),(.32,h),(.05,h+.28),(.03,h+.75),(.01,h+.78)],'ter_iron',20,(x,y,z)); a=np.arange(6)/6*6.283
    for q,r in((.60,.55),(.87,.62)): C=np.c_[x+r*np.cos(a),y+r*np.sin(a),np.full(6,z+h*q)]; rods(m,np.repeat(A_(x,y,z+h*q-.12)[None],6,0),C,.025,'ter_iron',5); balls(m,C,.07,'ter_iron',1); rods(m,C,C+A_(0,0,.22),.022,'ter_iron',5,.006)
    return m
def _r4(m,g,h):
    """4: stepped tower 34 x 27.2 with planted setbacks, lift core with mast, iron exhaust stacks, glasshouse"""
    fl=3.1; H=round(h/fl)*fl; Z1=H-5*fl; Z2=H-2*fl; X,Y=17.,13.6; shaft(m,g,-X,-Y,X,Y,Z1,0,'ter_res4',ac=.18,bands='ter_conc3',pipe=.2,bal=dict(S=(0,4,5,9),N=(1,2,7,8),E=(3,4),W=(3,4)),balmat='ter_conc3',awn=.04); t=.28
    roofdeck(m,g,-X+t,-Y+t,X-t,Y-t,Z1,'ter_membrane',1.,'ter_conc3',5,True,'ter_conc'); a0,b0,a1,b1=-10.2,-6.8,13.6,10.2; shaft(m,g,a0,b0,a1,b1,Z2,Z1,'ter_res4',ac=.25,bands='ter_conc3',pipe=.3,bal=dict(S=(1,2)),balmat='ter_conc3'); roofdeck(m,g,a0+t,b0+t,a1-t,b1-t,Z2,'ter_bitumen',1.,'ter_conc3',4,True,'ter_conc'); c0,d0,c1,d1=-3.4,-1.,6.8,9.2; shaft(m,g,c0,d0,c1,d1,H,Z2,'ter_res4',ac=.2,bands='ter_conc3',pipe=.3); roofdeck(m,g,c0+t,d0+t,c1-t,d1-t,H,'ter_gravel',.9,'ter_conc3',2,True,'ter_conc')
    stair_hut(m,g,(1.4,5.,H),4.6,4.2,5.4,0,'ter_conc3',0.); boxes(m,[(1.4,5.,H+5.7)],(5.6,5.2,.22),'ter_conc'); lattice(m,(1.4,5.,H+5.8),1.1,.4,7.,8,'ter_iron',.07); rods(m,[(1.4,5.,H+12.8)],[(1.4,5.,H+18.5)],.06,'ter_iron',7,.02); balls(m,[(1.4,5.,H+18.6)],.13,'beacon_red',1); telecom(m,g,(3.2,6.6,H+5.8),3.4); dish(m,(-.4,3.6,H+5.8),.8,-1.9,.5,.5); dish(m,(3.,3.4,H+5.8),.6,-1.1,.6,.5); tank_steel(m,g,(-1.7,1.2,H),.95,1.9,0,.8); tank_steel(m,g,(5.2,1.2,H),.95,1.9,1,.8); antenna_mast(m,g,(5.6,7.8,H),6.,4,1.); rail(m,[(c0+.2,d0+.2),(c1-.2,d0+.2),(c1-.2,d1-.2),(c0+.2,d1-.2)],H+.95,.6,'ter_iron',2.,True)
    # planted setbacks
    garden(m,g,(8.6,-10.3,Z1),11.,5.6,0.); garden(m,g,(-13.6,1.2,Z1),9.,5.8,-np.pi/2); garden(m,g,(9.9,-3.7,Z2),6.4,5.4,0.)
    for x in np.arange(-X+1.2,2.,2.6): planter(m,(x,-Y+.75,Z1),(2.2,.6,.6)); shrub(m,g,(x,-Y+.75,Z1+1.1),(1.05,.5,.7),1100,.085)
    # glasshouse
    x,y,z,w,d=-6.4,-3.4,Z2,5.6,4.4; planter(m,(x,y+1.,z),(4.6,.9,.6),'ter_wood_old'); [shrub(m,g,(x+u,y+1.,z+1.1),(.7,.5,.7),700,.10) for u in(-1.7,-.5,.7,1.8)]; [palm(m,g,(x+u,y-.8,z),12,1.4) for u in(-1.6,1.4)]; X_=np.linspace(-w/2,w/2,7)
    for s in(-1,1): m.quad((x-w/2,y+s*d/2,z+.3),(x+w/2,y+s*d/2,z+.3),(x+w/2,y+s*d/2,z+2.2),(x-w/2,y+s*d/2,z+2.2),'ter_glass'); m.quad((x-w/2,y+s*d/2,z+2.2),(x+w/2,y+s*d/2,z+2.2),(x+w/2,y,z+3.3),(x-w/2,y,z+3.3),'ter_glass'); bars(m,[(x+u,y+s*d/2,z) for u in X_],[(x+u,y+s*d/2,z+2.2) for u in X_],.05,.05,'metal_white'); bars(m,[(x+u,y+s*d/2,z+2.2) for u in X_],[(x+u,y,z+3.3) for u in X_],.04,.05,'metal_white'); bars(m,[(x-w/2,y+s*d/2,z+q) for q in(.3,1.25,2.2)],[(x+w/2,y+s*d/2,z+q) for q in(.3,1.25,2.2)],.05,.05,'metal_white'); boxes(m,[(x,y+s*d/2,z+.15)],(w,.14,.3),'ter_brick2'); m.add([(x+s*w/2,y-d/2,z+.0),(x+s*w/2,y+d/2,z+.0),(x+s*w/2,y+d/2,z+2.2),(x+s*w/2,y,z+3.3),(x+s*w/2,y-d/2,z+2.2)],[(0,1,2),(0,2,4),(4,2,3)],'ter_glass'); bars(m,[(x+s*w/2,y+u,z) for u in(-d/2,-.5,.5,d/2)],[(x+s*w/2,y+u,z+q) for u,q in((-d/2,2.2),(-.5,3.05),(.5,3.05),(d/2,2.2))],.05,.05,'metal_white')
    bars(m,[(x-w/2,y,z+3.3)],[(x+w/2,y,z+3.3)],.08,.08,'metal_white'); [balls(m,[(x+u,y,z+2.75)],.10,'ter_globe',1) for u in(-1.4,1.4)]; m.light((x,y,z+2.6),(1,.62,.32),26,.3,rng=13.)
    for x_,y_ in((-15.2,-10.6),(-12.4,-10.6),(15.4,10.6),(15.4,7.4)): _finial(m,g,(x_,y_,Z1),3.6)
    condenser_row(m,g,(-9.6,11.9,Z1),6); pipes(m,g,[(0,11.9),(12.,11.9)],Z1,3); ducts(m,Z2,[(8.,4.,.6),(12.6,4.,.6),(12.6,8.8,.6)],.6,.45); drying(m,g,(-6.8,6.,Z2),5.4,4,np.pi/2,.7); skylight(m,(-6.8,-11.0,Z1),4.2,2.2,0,power=7.) ; bristle(m,g,a0+t,b0+t,a1-t,b1-t,Z2,14); bristle(m,g,-X+t,-Y+t,X-t,Y-t,Z1,16); bristle(m,g,c0+t,d0+t,c1-t,d1-t,H,8); clutter(m,g,a0+1,b0+1,a1-1,b1-1,Z2,16,[(-6.4,-3.4,3.8),(9.9,-3.7,4.4),(1.7,4.1,7.4),(-6.8,6,3.2),(12.,6.,2.4)]); clutter(m,g,-X+1,-Y+1.4,X-1,Y-1,Z1,12,[(1.7,1.7,14),(8.6,-10.3,6.2),(-13.6,1.2,5.4),(-6.8,-11.,2.8),(-13.8,-10.6,2.4),(15.4,9,2.6),(-5.4,11.9,5)])
def roof_old(seed=0,h=150.):
    """five old block tops, total height h (roof level), detailed top 60 m, plain facade shaft below. seed 0..4 picks the design (seed+5k = same design, other clutter)"""
    m=Mesh(); g=RG(seed*101+7); [_r0,_r1,_r2,_r3,_r4][int(seed)%5](m,g,float(h)); return m
def roofs(h=66.): return [roof_old(i,h) for i in range(5)]
