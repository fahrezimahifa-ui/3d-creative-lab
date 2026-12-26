"""numba kernels for people.py (separate file so that the compile cache survives edits of people.py)"""
import numpy as np
from numba import njit
@njit(cache=True,fastmath=True,nogil=True)
def _vn(Q,L):
    o=np.empty(len(Q),np.float32)
    for i in range(len(Q)):
        x,y,z=Q[i,0],Q[i,1],Q[i,2]; a=np.floor(x);b=np.floor(y);c=np.floor(z); x-=a;y-=b;z-=c; x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z); a0=int(a)&31;b0=int(b)&31;c0=int(c)&31;a1=(a0+1)&31;b1=(b0+1)&31;c1=(c0+1)&31
        o[i]=((L[a0,b0,c0]*(1-x)+L[a1,b0,c0]*x)*(1-y)+(L[a0,b1,c0]*(1-x)+L[a1,b1,c0]*x)*y)*(1-z)+((L[a0,b0,c1]*(1-x)+L[a1,b0,c1]*x)*(1-y)+(L[a0,b1,c1]*(1-x)+L[a1,b1,c1]*x)*y)*z
    return o
@njit(cache=True,fastmath=True,nogil=True)
def _limb(P,C,R,S):
    n=len(P); d=np.empty(n,np.float32); s=np.empty(n,np.float32); N=np.empty((n,3),np.float32)
    for i in range(n):
        be=1e9;bs=0.;nx=0.;ny=0.;nz=0.
        for k in range(len(C)-1):
            ax,ay,az=C[k,0],C[k,1],C[k,2]; bx,by,bz=C[k+1,0]-ax,C[k+1,1]-ay,C[k+1,2]-az; px,py,pz=P[i,0]-ax,P[i,1]-ay,P[i,2]-az; t=(px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz+1e-12); t=min(1.,max(0.,t)); px-=t*bx;py-=t*by;pz-=t*bz; l=np.sqrt(px*px+py*py+pz*pz); e=l-(R[k]+(R[k+1]-R[k])*t)
            if e<be: be=e;bs=S[k]+(S[k+1]-S[k])*t;l=max(l,1e-6);nx=px/l;ny=py/l;nz=pz/l
        d[i]=be;s[i]=bs;N[i,0]=nx;N[i,1]=ny;N[i,2]=nz
    return d,s,N
@njit(cache=True,fastmath=True,nogil=True)
def _loft(P,C,X,Y,A,BF,BB,L,cb,ct):
    """generalised elliptical cylinder. C axis samples uniformly spaced over length L"""
    n=len(P); K=len(C); d=np.empty(n,np.float32); T=np.empty(n,np.float32); th=np.empty(n,np.float32); st=L/(K-1)
    ux=(C[K-1]-C[0]); ux=ux/np.sqrt((ux*ux).sum())
    for i in range(n):
        t=0.
        for j in range(3): t+=(P[i,j]-C[0,j])*ux[j]
        cx=cy=cz=0.;tx=ty=tz=0.;k=0;f=0.
        for it in range(3):
            tc=min(max(t,0.),L-1e-5); k=int(tc/st); f=tc/st-k; tx=(C[k+1,0]-C[k,0])/st;ty=(C[k+1,1]-C[k,1])/st;tz=(C[k+1,2]-C[k,2])/st; cx=C[k,0]+tx*f*st;cy=C[k,1]+ty*f*st;cz=C[k,2]+tz*f*st
            e=(P[i,0]-cx)*tx+(P[i,1]-cy)*ty+(P[i,2]-cz)*tz; t=tc+e
        tc=min(max(t,0.),L); e=t-tc; qx=P[i,0]-cx;qy=P[i,1]-cy;qz=P[i,2]-cz
        u=qx*(X[k,0]*(1-f)+X[k+1,0]*f)+qy*(X[k,1]*(1-f)+X[k+1,1]*f)+qz*(X[k,2]*(1-f)+X[k+1,2]*f); v=qx*(Y[k,0]*(1-f)+Y[k+1,0]*f)+qy*(Y[k,1]*(1-f)+Y[k+1,1]*f)+qz*(Y[k,2]*(1-f)+Y[k+1,2]*f)
        a=A[k]*(1-f)+A[k+1]*f; b=(BF[k]*(1-f)+BF[k+1]*f) if v>0 else (BB[k]*(1-f)+BB[k+1]*f); c=ct if e>0 else cb
        k0=np.sqrt((u/a)**2+(v/b)**2+(e/c)**2)+1e-6; k1=np.sqrt((u/a/a)**2+(v/b/b)**2+(e/c/c)**2)+1e-6; d[i]=k0*(k0-1)/k1; T[i]=t; th[i]=np.arctan2(v,u)
    return d,T,th
@njit(cache=True,fastmath=True,nogil=True)
def _skirt(P,z0,dz,LA,LB,R,E,k):
    """cloth hanging round two legs: hull of both leg sections united with a base ellipse E=(cx,cy,a,bf,bb)"""
    n=len(P);K=len(R); d=np.empty(n,np.float32); th=np.empty(n,np.float32)
    for i in range(n):
        x,y=P[i,0],P[i,1]; g=min(max((P[i,2]-z0)/dz,0.),K-1.001); j=int(g); f=g-j; ax=LA[j,0]*(1-f)+LA[j+1,0]*f;ay=LA[j,1]*(1-f)+LA[j+1,1]*f;bx=LB[j,0]*(1-f)+LB[j+1,0]*f-ax;by=LB[j,1]*(1-f)+LB[j+1,1]*f-ay; r=R[j]*(1-f)+R[j+1]*f
        px=x-ax;py=y-ay; t=min(1.,max(0.,(px*bx+py*by)/(bx*bx+by*by+1e-9))); d1=np.sqrt((px-t*bx)**2+(py-t*by)**2)-r
        cx=E[j,0]*(1-f)+E[j+1,0]*f;cy=E[j,1]*(1-f)+E[j+1,1]*f;a=E[j,2]*(1-f)+E[j+1,2]*f;v=y-cy;u=x-cx;b=(E[j,3]*(1-f)+E[j+1,3]*f) if v>0 else (E[j,4]*(1-f)+E[j+1,4]*f); k0=np.sqrt((u/a)**2+(v/b)**2)+1e-6;k1=np.sqrt((u/a/a)**2+(v/b/b)**2)+1e-6; d2=k0*(k0-1)/k1
        h=min(1.,max(0.,.5+.5*(d2-d1)/k)); d[i]=d2+(d1-d2)*h-k*h*(1-h); th[i]=np.arctan2(v,u)
    return d,th
@njit(cache=True,nogil=True)
def _pass(V,T,Q,order,E,X,off,adj,target,limit,nt):
    nv=len(V); lock=np.zeros(nv,np.bool_); rem=np.arange(nv); mark=np.full(nv,-1)
    for oi in range(limit):
        e=order[oi]; a,b=E[e,0],E[e,1]
        if lock[a] or lock[b]: continue
        p=X[e]; cm=0; ok=True
        for q in range(off[a],off[a+1]):
            for c in range(3): mark[T[adj[q],c]]=e
        for q in range(off[b],off[b+1]):
            for c in range(3):
                w=T[adj[q],c]
                if mark[w]==e and w!=a and w!=b: cm+=1; mark[w]=-1
        if cm!=2: continue
        for (x,y) in ((a,b),(b,a)):
            for q in range(off[x],off[x+1]):
                f=T[adj[q]]
                if f[0]==y or f[1]==y or f[2]==y: continue
                A=V[f[0]];B=V[f[1]];C=V[f[2]]; n0=np.cross(B-A,C-A); A2=p if f[0]==x else A;B2=p if f[1]==x else B;C2=p if f[2]==x else C; n1=np.cross(B2-A2,C2-A2); l0=np.sqrt((n0*n0).sum());l1=np.sqrt((n1*n1).sum()); lm=max(((B2-A2)**2).sum(),((C2-A2)**2).sum(),((C2-B2)**2).sum())
                if (n0*n1).sum()<.35*l0*l1 or l1<.06*lm: ok=False; break
            if not ok: break
        if not ok: continue
        for x in(a,b):
            for q in range(off[x],off[x+1]):
                for c in range(3): lock[T[adj[q],c]]=True
        V[a]=p; Q[a]+=Q[b]; rem[b]=a; nt-=2
        if nt<=target: break
    return rem,nt
@njit(cache=True,fastmath=True,nogil=True)
def _edges(V,T,Q):
    n=0
    for i in range(len(T)):
        for k in range(3): n+=T[i,k]<T[i,(k+1)%3]
    E=np.empty((n,2),np.int64);X=np.empty((n,3));co=np.empty(n); n=0
    for i in range(len(T)):
        for k in range(3):
            a=T[i,k];b=T[i,(k+1)%3]
            if a>=b: continue
            best=1e30; ln=0.
            for c in range(3): ln+=(V[a,c]-V[b,c])**2
            for w in (.5,0.,1.):
                x=V[a,0]+(V[b,0]-V[a,0])*w;y=V[a,1]+(V[b,1]-V[a,1])*w;z=V[a,2]+(V[b,2]-V[a,2])*w; q=0.; p=(x,y,z,1.)
                for r in range(4):
                    for c in range(4): q+=(Q[a,r,c]+Q[b,r,c])*p[r]*p[c]
                if q<best*.98: best=q;X[n,0]=x;X[n,1]=y;X[n,2]=z
            E[n,0]=a;E[n,1]=b;co[n]=max(best,0.)+ln*ln*2e-4; n+=1
    off=np.zeros(len(V)+1,np.int64)
    for i in range(len(T)):
        for k in range(3): off[T[i,k]+1]+=1
    off=np.cumsum(off); pos=off.copy(); adj=np.empty(3*len(T),np.int64)
    for i in range(len(T)):
        for k in range(3): adj[pos[T[i,k]]]=i; pos[T[i,k]]+=1
    return E,X,co,off,adj
@njit(cache=True,fastmath=True,nogil=True)
def _quadrics(V,T):
    Q=np.zeros((len(V),4,4))
    for i in range(len(T)):
        a,b,c=V[T[i,0]],V[T[i,1]],V[T[i,2]]; n=np.cross(b-a,c-a); l=np.sqrt((n*n).sum())
        if l<1e-14: continue
        n=n/l; p=(n[0],n[1],n[2],-(n*a).sum())
        for k in range(3):
            for r in range(4):
                for q in range(4): Q[T[i,k],r,q]+=p[r]*p[q]*l
    return Q
