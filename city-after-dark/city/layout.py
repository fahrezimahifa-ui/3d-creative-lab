"""City plan. World: Z up, metres. River z=0, land z=GZ. Core district on the inner (north-east) bank of the river bend."""
import numpy as np
GZ=4.2
C=np.array([(9000,-560),(7000,-500),(3500,-260),(1800,-90),(900,-10),(300,50),(-150,190),(-480,450),(-690,800),(-800,1250),(-880,1900),(-1100,2800),(-1500,4200),(-1700,6500),(-1500,9000),(-1000,14000)],float); HW=232.
def spline(P,step=12.):
    P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]; n=max(2,int(np.linalg.norm(c-b)/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]; out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(out+[P[-2:-1]])
CL=spline(C)
from scipy.spatial import cKDTree
_T=cKDTree(CL); _tan=np.gradient(CL,axis=0); _tan/=np.linalg.norm(_tan,axis=1,keepdims=True)
def river(p):
    """signed side + distance to centreline: returns (dist, side) side +1 = core (north/east) bank"""
    p=np.atleast_2d(p); d,i=_T.query(p[:,:2]); r=p[:,:2]-CL[i]; n=np.c_[_tan[i][:,1],-_tan[i][:,0]]; return d,np.sign((r*n).sum(1))
def bank(side,off):
    """polyline parallel to the river at distance HW+off, side +1 core bank"""
    n=np.c_[_tan[:,1],-_tan[:,0]]*side; P=CL+n*(HW+off); keep=river(P)[0]>=HW+off-1.5; return P[keep]
def resample(P,step):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=np.arange(0,s[-1],step); return np.c_[np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])]
# ---- districts: (x,y,angle deg, block w, block d, street w, kind)
D=[(620,900,9.,118,96,20,'core'),(1750,900,9.,112,88,18,'mid'),(700,2100,3.,120,90,18,'mid'),(2900,800,-6.,118,84,17,'resi'),(2300,2300,14.,124,88,17,'mid2'),(300,3600,-8.,126,90,17,'resi'),(-250,1900,16.,104,86,18,'mid'),
   (400,-900,4.,104,70,15,'old'),(1500,-900,-7.,108,72,15,'old'),(-600,-700,31.,100,72,15,'old'),(-1300,300,52.,108,76,16,'resi2'),(-1700,1500,78.,112,80,16,'resi2'),(-1900,3000,70.,120,84,16,'resi2'),(2800,-1300,2.,112,76,16,'old'),(-1500,-900,24.,112,80,16,'resi'),(900,-2100,10.,118,80,16,'resi'),(-600,-2200,-5.,118,80,16,'resi'),(4400,1500,5.,124,88,17,'resi'),(4200,-1300,-4.,118,80,16,'resi'),(1500,3900,0.,130,94,17,'resi'),(3300,3700,8.,130,94,17,'resi')]
DP=np.array([d[:2] for d in D],float); _DT=cKDTree(DP)
CORE=np.array([560.,900.])
LAND={'loom':(330,980,9),'fold':(735,655,9),'halo':(-65,820,21),'mast':(1240,1560,40),'lantern':(95,1190,9),'drum':(-150,585,9),'screenhouse':(985,735,9),'comb':(545,790,99),'ledge':(1420,640,9),'twinfin':(1180,1010,9),'cascade':(235,545,9)}
def height_field(p,rng):
    d=np.linalg.norm(p-CORE); h=40+215*np.exp(-(d/560)**2)+70*np.exp(-(d/1500)**2); return h
class Plan:
    """blocks -> parcels -> (kind, position, angle, size, target height)"""
    def __init__(s,seed=11,reserve=()):
        """reserve: list of (x,y,r) discs or callables p->bool mask kept free"""
        rng=np.random.default_rng(seed); s.parcels=[]; s.blocks=[]; s.streets=[]; res=[(x,y,{'halo':78,'loom':44,'fold':52,'mast':50}.get(k,42)) for k,(x,y,a) in LAND.items()]+[r for r in reserve if not callable(r)]; fr=[r for r in reserve if callable(r)]
        for di,(dx,dy,ang,bw,bd,sw,kind) in enumerate(D):
            a=np.radians(ang); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); ext=1500 if di<18 else 1900; xs=[-ext]; ys=[-ext]; k=0
            while xs[-1]<ext: k+=1; xs.append(xs[-1]+bw*rng.uniform(.82,1.2)+(16 if k%4==0 else 0))
            k=0
            while ys[-1]<ext: k+=1; ys.append(ys[-1]+bd*rng.uniform(.85,1.2)+(16 if k%4==0 else 0))
            for i in range(len(xs)-1):
                for j in range(len(ys)-1):
                    av=(16 if (i+1)%4==0 else 0); ah=(16 if (j+1)%4==0 else 0); x0,x1=xs[i]+sw/2,xs[i+1]-sw/2-av; y0,y1=ys[j]+sw/2,ys[j+1]-sw/2-ah; c=np.array([(x0+x1)/2,(y0+y1)/2]); q=R@c+(dx,dy); w,d=x1-x0,y1-y0
                    if _DT.query(q)[1]!=di: continue
                    cs=np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])@R.T+(dx,dy); rd=river(cs)[0]
                    if rd.min()<HW+58: continue
                    if any(f(cs).any() or f(q[None])[0] for f in fr): continue
                    s.blocks.append((q,w,d,a,kind,di)); s._par(q,w,d,a,kind,rng,res)
                    if i%1==0: s.streets.append((R@np.array([x1+(sw+av)/2,y0-sw/2])+(dx,dy),R@np.array([x1+(sw+av)/2,y1+sw/2])+(dx,dy),sw+av,kind)); s.streets.append((R@np.array([x0-sw/2,y1+(sw+ah)/2])+(dx,dy),R@np.array([x1+sw/2,y1+(sw+ah)/2])+(dx,dy),sw+ah,kind))
        s.rng=rng
    def _par(s,q,w,d,a,kind,rng,res):
        c,sn=np.cos(a),np.sin(a); nx=max(1,int(round(w/rng.choice([34,42,50])))); ny=max(1,int(round(d/rng.choice([32,40,46])))); 
        if kind in('old',): nx=max(1,int(round(w/rng.choice([18,24,30])))); ny=max(2,int(round(d/28)))
        if kind=='core' and rng.random()<.5: nx=max(1,nx-1); ny=max(1,ny-1)
        ex=np.sort(np.r_[0,1,np.linspace(0,1,nx+1)[1:-1]+rng.uniform(-.06,.06,nx-1)])*w-w/2; ey=np.sort(np.r_[0,1,np.linspace(0,1,ny+1)[1:-1]+rng.uniform(-.05,.05,ny-1)])*d-d/2
        for i in range(nx):
            for j in range(ny):
                l=np.array([(ex[i]+ex[i+1])/2,(ey[j]+ey[j+1])/2]); p=q+np.array([l[0]*c-l[1]*sn,l[0]*sn+l[1]*c]); pw,pd=ex[i+1]-ex[i],ey[j+1]-ey[j]
                if any((p[0]-x)**2+(p[1]-y)**2<(r+min(pw,pd)*.5)**2 for x,y,r in res): continue
                H=height_field(p,rng); u=rng.random(); rv=rng.lognormal(0,.38)
                if kind=='core':
                    tall=rng.random()<np.clip(.30+.45*(H-60)/250,.2,.62); k,h=('office',np.clip(H*1.08*rv,60,330)) if tall and u<.80 else ('resi',np.clip(H*.70*rv,50,210)) if tall else ('stone',rng.uniform(24,62)) if u<.42 else ('office',rng.uniform(38,92)) if u<.66 else ('podium',rng.uniform(16,30)) if u<.86 else ('open',0.)
                    if k=='open': continue
                elif kind in('mid','mid2'): k,h=('office',H*.82*rv) if u<.38 else ('resi',H*.8*rv) if u<.70 else ('stone',H*.45*rv) if u<.86 else ('podium',22) if u<.93 else ('low',18)
                elif kind=='old': k,h=('low',17*rv) if u<.56 else ('stone',38*rv) if u<.80 else ('resi',62*rv) if u<.97 else ('podium',20)
                else: k,h=('resi',(70+.25*H)*rv) if u<.58 else ('low',18*rv) if u<.78 else ('office',85*rv) if u<.88 else ('stone',36*rv) if u<.95 else ('podium',20)
                rd=river(p)[0][0]-HW
                if kind=='core' and rd<120: h=min(h,70+rd*.6)
                if kind=='old' and rd<560 and -900<p[0]<2900: h=min(h,10+rd*.045); k='low' if h<30 else k
                s.parcels.append((k,p,a+rng.integers(0,2)*np.pi,pw,pd,h,rng.integers(1<<30)))
if __name__=='__main__':
    import cv2; P=Plan(); im=np.zeros((1500,1500,3),np.uint8); f=lambda p:tuple(int(v) for v in ((p[0]+3000)/5,(4500-p[1])/5))
    for a,b in zip(CL[:-1],CL[1:]): cv2.line(im,f(a),f(b),(90,50,20),int(2*HW/5))
    for q,w,d,a,k,di in P.blocks: b=cv2.boxPoints(((float((q[0]+3000)/5),float((4500-q[1])/5)),(w/5,d/5),-np.degrees(a))); cv2.fillPoly(im,[b.astype(np.int32)],(60,60,60))
    for k,p,a,w,d,h,sd in P.parcels: b=cv2.boxPoints(((float((p[0]+3000)/5),float((4500-p[1])/5)),(w/5*.85,d/5*.85),-np.degrees(a))); v=min(255,int(50+h)); cv2.fillPoly(im,[b.astype(np.int32)],{'office':(v,v*.6,.3*v),'resi':(.4*v,.7*v,v),'stone':(.5*v,.9*v,.9*v),'podium':(v,0,v),'low':(.3*v,v,.3*v)}[k])
    for k,(x,y,a) in LAND.items(): cv2.circle(im,f((x,y)),9,(0,0,255),-1); cv2.putText(im,k,f((x+40,y)),0,.5,(255,255,255),1)
    cv2.imwrite('out/stills/plan.png',im); print(len(P.blocks),'blocks',len(P.parcels),'parcels'); from collections import Counter; print(Counter(p[0] for p in P.parcels), max(p[5] for p in P.parcels))
