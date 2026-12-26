"""The ordinary city: offices, residential towers, old masonry, podiums, low blocks, far silhouettes, plus rooftop clutter.
library(seed) -> list of dict(name,mesh,kind,w,d,h). rooftop_clutter(w,d,seed) -> Mesh with z=0 at roof level. Origin of every building: centre of its footprint, ground z=0, front -y."""
from mesh import *; import mats as MT
A=np.asarray
# ============================================================ materials
def fac(name,**k):
    """facade plus '<name>_w': the same wall with no windows (same dirt, joints and tint) for piers, slabs, parapets"""
    MT.facade(name,**k); kk=dict(k); kk.update(winx=0.,winy=0.,lit=0.,recess=0.); MT.facade(name+'_w',**kk); return name
# offices
fac('of_ribbon',col=(.115,.115,.12),bay=1.5,floor=3.9,winx=1.,winy=.50,sill=.27,mull=1,lit=.36,span=6,corr=.55,temp=1,recess=.10,mw=.035,f0=.10,wavy=.02)
fac('of_ribbon_lt',col=(.40,.385,.35),bay=1.6,floor=3.8,winx=1.,winy=.46,sill=.30,mull=1,lit=.30,span=5,corr=.45,temp=1,recess=.22,mw=.04,f0=.08,wavy=.02)
fac('of_blue',col=(.045,.06,.085),bay=1.5,floor=4.1,winx=.955,winy=.84,sill=.10,mull=1,lit=.30,span=5,corr=.6,temp=2,recess=0.,mw=.03,f0=.24,wavy=.022,frame=(.05,.06,.07))
fac('of_bronze',col=(.075,.05,.032),bay=1.4,floor=4.,winx=.93,winy=.78,sill=.14,mull=1,lit=.32,span=6,corr=.5,temp=1,recess=.04,mw=.035,f0=.17,wavy=.018,frame=(.16,.09,.045))
fac('of_grey',col=(.085,.09,.10),bay=1.6,floor=4.2,winx=.95,winy=.80,sill=.12,mull=1,lit=.27,span=4,corr=.65,temp=1,recess=0.,mw=.04,f0=.22,wavy=.028,frame=(.10,.105,.11))
fac('of_green',col=(.040,.058,.055),bay=1.55,floor=3.95,winx=.94,winy=.72,sill=.18,mull=1,lit=.34,span=5,corr=.4,temp=2,recess=.03,mw=.04,f0=.18,wavy=.03,frame=(.05,.07,.065))
fac('of_gridw',col=(.47,.455,.42),bay=3.1,floor=3.9,winx=.68,winy=.64,sill=.20,mull=2,lit=.32,span=2,corr=.3,temp=1,recess=.42,mw=.04,f0=.07)
fac('of_gridd',col=(.062,.062,.068),bay=1.7,floor=4.,winx=.62,winy=.74,sill=.14,mull=1,lit=.38,span=4,corr=.4,temp=1,recess=.30,mw=.04,f0=.10)
fac('of_piers',col=(.35,.295,.225),bay=2.3,floor=3.9,winx=.52,winy=.62,sill=.20,mull=2,lit=.35,span=2,corr=.25,temp=1,recess=.34,mw=.045,f0=.07)
fac('of_silver',col=(.27,.28,.30),bay=1.8,floor=3.7,winx=.90,winy=.52,sill=.26,mull=1,lit=.33,span=4,corr=.35,temp=2,recess=.08,mw=.04,f0=.12,metal=.35,rough=.45)
fac('of_night',col=(.032,.033,.037),bay=1.5,floor=4.1,winx=.90,winy=.86,sill=.08,mull=1,lit=.22,span=7,corr=.6,temp=3,recess=.05,mw=.04,f0=.20,wavy=.025)
fac('of_panel',col=(.23,.215,.20),bay=2.7,floor=3.8,winx=.60,winy=.50,sill=.27,mull=2,lit=.28,span=2,corr=.2,temp=3,recess=.25,mw=.05,f0=.07)
fac('of_lobby',col=(.10,.095,.09),bay=2.4,floor=6.,winx=.94,winy=.90,sill=.03,mull=1,lit=.92,span=8,corr=0.,temp=1,recess=.12,mw=.05,f0=.08,strength=.9)
fac('of_sky',col=(.10,.095,.09),bay=2.2,floor=5.,winx=.95,winy=.92,sill=.03,mull=1,lit=.80,span=3,corr=0.,temp=1,recess=0.,mw=.05,f0=.08,strength=.6)
# residential
fac('re_white',col=(.45,.43,.39),bay=3.3,floor=2.95,winx=.52,winy=.47,sill=.31,mull=2,lit=.33,recess=.16,mw=.045)
fac('re_rose',col=(.33,.255,.215),bay=3.2,floor=2.9,winx=.54,winy=.48,sill=.30,mull=2,lit=.36,recess=.18,mw=.045)
fac('re_brown',col=(.155,.105,.078),bay=3.4,floor=3.,winx=.56,winy=.50,sill=.28,mull=2,lit=.34,recess=.2,mw=.045)
fac('re_grey',col=(.20,.205,.21),bay=3.3,floor=3.,winx=.60,winy=.52,sill=.27,mull=3,lit=.30,recess=.16,mw=.04)
fac('re_cream',col=(.40,.335,.245),bay=3.1,floor=2.95,winx=.50,winy=.48,sill=.30,mull=2,lit=.38,recess=.18,mw=.05)
fac('re_dark',col=(.075,.075,.082),bay=3.4,floor=3.1,winx=.80,winy=.68,sill=.20,mull=2,lit=.32,recess=.10,mw=.04,f0=.11)
fac('re_teal',col=(.175,.20,.185),bay=3.2,floor=2.9,winx=.50,winy=.46,sill=.31,mull=2,lit=.36,recess=.16,mw=.05)
fac('re_small',col=(.40,.38,.34),bay=2.1,floor=2.95,winx=.36,winy=.34,sill=.42,mull=1,lit=.24,recess=.14,mw=.04)
fac('re_smalld',col=(.13,.125,.12),bay=2.1,floor=2.95,winx=.36,winy=.36,sill=.40,mull=1,lit=.22,recess=.14,mw=.04)
fac('re_door',col=(.33,.31,.28),bay=3.5,floor=2.95,winx=.80,winy=.76,sill=.03,mull=3,lit=.40,recess=.10,mw=.04,f0=.07)
fac('re_doord',col=(.10,.095,.09),bay=3.5,floor=2.95,winx=.84,winy=.80,sill=.03,mull=3,lit=.38,recess=.10,mw=.04,f0=.08)
fac('re_stair',col=(.30,.29,.27),bay=2.6,floor=2.95,winx=.34,winy=.80,sill=.10,mull=1,lit=.95,corr=0.,temp=1,recess=.12,mw=.05,strength=.42)
# old masonry
fac('st_lime',col=(.40,.335,.25),bay=2.9,floor=3.9,winx=.44,winy=.58,sill=.20,mull=2,lit=.36,recess=.38,mw=.05,transom=.68,f0=.05,wavy=.035)
fac('st_sand',col=(.34,.265,.185),bay=2.7,floor=3.8,winx=.46,winy=.60,sill=.18,mull=2,lit=.40,recess=.40,mw=.05,transom=.7,wavy=.035)
fac('st_grey',col=(.245,.235,.215),bay=3.,floor=4.,winx=.46,winy=.56,sill=.21,mull=2,lit=.33,recess=.36,mw=.05,transom=.66,wavy=.03)
fac('st_brick',col=(.155,.078,.055),bay=2.8,floor=3.6,winx=.42,winy=.54,sill=.23,mull=2,lit=.38,recess=.30,mw=.055,transom=.55,wavy=.04)
fac('st_umber',col=(.115,.075,.055),bay=2.6,floor=3.7,winx=.46,winy=.56,sill=.21,mull=2,lit=.36,recess=.30,mw=.05,transom=.6,wavy=.035)
fac('st_base',col=(.33,.28,.215),bay=4.2,floor=5.6,winx=.62,winy=.76,sill=.05,mull=3,lit=.82,span=2,temp=0,recess=.5,mw=.06,transom=.74,strength=1.1)
fac('st_based',col=(.15,.125,.10),bay=4.,floor=5.4,winx=.64,winy=.76,sill=.05,mull=3,lit=.80,span=2,temp=0,recess=.5,mw=.06,transom=.74,strength=1.1)
# podiums
fac('po_glass',col=(.07,.07,.075),bay=2.5,floor=5.4,winx=.965,winy=.90,sill=.04,mull=1,lit=.88,span=5,corr=0,temp=3,recess=.03,mw=.045,f0=.09,strength=1.15)
fac('po_warm',col=(.14,.11,.08),bay=3.,floor=5.8,winx=.93,winy=.86,sill=.05,mull=2,lit=.92,span=4,temp=0,recess=.15,mw=.05,f0=.07,strength=1.6)
fac('po_band',col=(.38,.365,.33),bay=2.,floor=4.8,winx=1.,winy=.42,sill=.36,mull=1,lit=.55,span=6,corr=.3,temp=1,recess=.20,mw=.045,f0=.10)
fac('po_slot',col=(.085,.082,.08),bay=1.2,floor=5.,winx=.40,winy=.90,sill=.05,mull=1,lit=.72,span=9,corr=.2,temp=1,recess=.35,mw=.03,f0=.08)
# low city
fac('lo_plaster',col=(.34,.30,.24),bay=3.1,floor=3.1,winx=.42,winy=.50,sill=.28,mull=2,lit=.38,recess=.16,mw=.055)
fac('lo_ochre',col=(.29,.215,.125),bay=3.,floor=3.2,winx=.40,winy=.54,sill=.24,mull=2,lit=.40,recess=.18,mw=.055)
fac('lo_brick',col=(.135,.07,.05),bay=2.9,floor=3.3,winx=.44,winy=.52,sill=.26,mull=2,lit=.36,recess=.22,mw=.055,transom=.5)
fac('lo_mint',col=(.205,.225,.20),bay=3.1,floor=3.,winx=.46,winy=.48,sill=.30,mull=2,lit=.40,recess=.14,mw=.05)
fac('lo_slate',col=(.13,.13,.135),bay=3.2,floor=3.3,winx=.52,winy=.56,sill=.24,mull=2,lit=.34,recess=.16,mw=.05)
fac('lo_work',col=(.20,.185,.165),bay=4.,floor=4.4,winx=.78,winy=.58,sill=.26,mull=5,lit=.42,span=3,corr=.2,temp=3,recess=.15,mw=.03,transom=.5)
fac('lo_shop',col=(.10,.09,.08),bay=3.6,floor=4.,winx=.88,winy=.72,sill=.06,mull=2,lit=.66,temp=3,recess=.35,mw=.05,strength=1.5)
# far
fac('fa_warm',col=(.17,.15,.13),bay=3.2,floor=3.1,winx=.55,winy=.52,sill=.26,mull=1,lit=.34,temp=0,recess=0.,mw=.05)
fac('fa_grey',col=(.13,.135,.14),bay=3.,floor=3.2,winx=.60,winy=.52,sill=.26,mull=1,lit=.26,temp=0,recess=0.,mw=.05)
fac('fa_tile',col=(.30,.27,.23),bay=3.3,floor=3.,winx=.52,winy=.48,sill=.3,mull=1,lit=.30,temp=0,recess=0.,mw=.05)
fac('fa_off',col=(.07,.075,.085),bay=2.4,floor=4.,winx=.9,winy=.66,sill=.2,mull=1,lit=.30,span=5,corr=.5,temp=1,recess=0.,mw=.05,f0=.18)
fac('fa_cool',col=(.05,.06,.075),bay=2.4,floor=4.1,winx=.92,winy=.74,sill=.15,mull=1,lit=.24,span=5,corr=.6,temp=2,recess=0.,mw=.05,f0=.22)
B=MT.mat
B('bk_roof_a',col=(.095,.097,.10),rough=.92,vary=.75); B('bk_roof_b',col=(.175,.165,.15),rough=.92,vary=.7); B('bk_roof_g',col=(.085,.125,.10),rough=.85,vary=.65); B('bk_roof_r',col=(.17,.085,.06),rough=.9,vary=.6); B('bk_roof_patch',col=(.055,.055,.058),rough=.7,vary=.5); B('bk_roof_pale',col=(.33,.325,.30),rough=.88,vary=.6)
B('bk_roofpav',type='paver',col=(.24,.225,.205),rough=.85,p=(.6,.6,0,0,.6,.5))
B('bk_tile_red',type='stone',col=(.125,.062,.042),rough=.8,p=(.28,.34)); B('bk_tile_dk',type='stone',col=(.060,.062,.068),rough=.7,p=(.30,.36)); B('bk_tile_br',type='stone',col=(.13,.075,.05),rough=.8,p=(.26,.32))
B('bk_corr',col=(.30,.31,.315),rough=.5,metal=.5,vary=.55); B('bk_corr_rust',col=(.20,.12,.075),rough=.75,metal=.2,vary=.8); B('bk_corr_blue',col=(.055,.11,.19),rough=.55,metal=.1,vary=.5); B('bk_corr_green',col=(.05,.12,.085),rough=.55,metal=.1,vary=.5)
B('bk_unit',col=(.50,.495,.47),rough=.55,vary=.45); B('bk_unit_g',col=(.27,.275,.27),rough=.55,metal=.2,vary=.4); B('bk_galv',col=(.40,.41,.42),rough=.42,metal=.75,vary=.45); B('bk_pipe',col=(.20,.20,.20),rough=.55,metal=.4,vary=.4); B('bk_pipe_o',col=(.33,.13,.045),rough=.6,vary=.4); B('bk_steel',col=(.085,.08,.075),rough=.6,metal=.4,vary=.5)
B('bk_tank_st',col=(.46,.465,.47),rough=.36,metal=.8,vary=.35); B('bk_tank_wd',col=(.13,.075,.045),rough=.85,vary=.6); B('bk_tank_bl',col=(.045,.10,.20),rough=.5,vary=.3); B('bk_tank_bk',col=(.022,.022,.024),rough=.45,vary=.2); B('bk_tank_co',col=(.30,.285,.26),rough=.9,vary=.7)
B('bk_door',col=(.085,.10,.105),rough=.55,vary=.3); B('bk_door_r',col=(.16,.05,.035),rough=.55,vary=.3); B('bk_grille',col=(.020,.020,.022),rough=.6)
for i,c in enumerate([(.52,.50,.46),(.26,.075,.065),(.075,.10,.17),(.36,.31,.20),(.13,.17,.155),(.22,.21,.21),(.42,.33,.30)]): B(f'bk_cloth{i}',col=c,rough=.95,vary=.2)
B('bk_solar',col=(.010,.014,.032),rough=.10,f0=.06); B('bk_leaf',type='leaf',col=(.045,.085,.025),rough=.5); B('bk_leaf_d',type='leaf',col=(.026,.058,.022),rough=.5); B('bk_pool',col=(.02,.12,.14),rough=.03,emit=.55,ecol=(.05,.62,.72))
B('bk_skylit',col=(.4,.36,.3),rough=.5,emit=.30,ecol=(1,.66,.34),wet=False); B('bk_skyglass',type='glass',col=(.75,.80,.80),f0=.06,vary=.012); B('bk_railglass',type='glass',col=(.62,.70,.70),f0=.07,vary=.01)
B('bk_bulkL',type='emit',ecol=(1,.62,.30),emit=26.,nee=True,wet=False); B('bk_bulkLw',type='emit',ecol=(.92,.96,1.),emit=22.,nee=True,wet=False)
B('bk_awn_r',col=(.28,.04,.03),rough=.9,vary=.3); B('bk_awn_g',col=(.04,.12,.075),rough=.9,vary=.3); B('bk_awn_w',col=(.46,.44,.40),rough=.9,vary=.3); B('bk_awn_b',col=(.05,.08,.16),rough=.9,vary=.3)
for n,k,e in (('warm',(1,.56,.24),3.),('white',(1,.88,.74),2.6),('cool',(.70,.86,1.12),2.6),('cyan',(.05,.7,1.05),3.),('violet',(.46,.13,1.15),3.),('red',(1.15,.06,.04),3.),('magenta',(1.05,.07,.55),3.)): B('bk_crown_'+n,type='emit',ecol=k,emit=e,wet=False); [B(f'bk_glow{j}_{n}',type='emit',ecol=k,emit=q,wet=False) for j,q in enumerate(.62*np.exp(-.33*np.arange(9)))]
B('bk_bulk',type='emit',ecol=(1,.62,.30),emit=9.,wet=False); B('bk_bulk_w',type='emit',ecol=(.95,.95,1.),emit=8.,wet=False); B('bk_corridor',type='emit',ecol=(1,.74,.45),emit=1.1,wet=False); B('bk_soffit',type='emit',ecol=(1,.72,.42),emit=2.2,wet=False)
for i,(n,k) in enumerate(dict(red=(1.2,.06,.04),white=(1,.90,.76),cyan=(.06,.72,1.1),magenta=(1.1,.08,.58),amber=(1,.44,.10),blue=(.10,.26,1.2),violet=(.55,.16,1.2)).items()):
    B('bk_sign_'+n,type='sign',ecol=k,emit=7.,p=(i*17+3,0),wet=False); B('bk_sbox_'+n,type='sign',ecol=k,emit=2.0,p=(i*13+5,1),wet=False)
for i,(asp,cid) in enumerate(((.5,0),(.56,3),(1.7,2),(2.6,1),(1.6,4),(.4,7))): B(f'bk_screen{i}',type='screen',emit=1.7,p=(cid,asp,110.),wet=False)
SCR=(.5,.56,1.7,2.6,1.6,.4)
# ============================================================ vector primitives
def fp(mat): p=MT.REG[mat]['p']; return float(p[0]),float(p[1])
def quads(m,Q,mat,uv=None):
    Q=A(Q,float).reshape(-1,4,3); n=len(Q)
    if n==0: return m
    if uv is None: a=np.linalg.norm(Q[:,1]-Q[:,0],axis=1); b=np.linalg.norm(Q[:,3]-Q[:,0],axis=1); z=np.zeros(n); uv=np.stack([np.c_[z,z],np.c_[a,z],np.c_[a,b],np.c_[z,b]],1)
    k=np.arange(n)*4; return m.add(Q.reshape(-1,3),np.stack([np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],1),mat,A(uv,float).reshape(-1,2))
def boxes(m,c,s,mat,ax=(1.,0.),bottom=True,top=None):
    """N upright boxes. c (N,3) centres, s sizes (along ax, across, height), ax (N,2) unit direction of the local x axis"""
    c=np.atleast_2d(A(c,float)); n=len(c)
    if c.size==0: return m
    s=np.broadcast_to(A(s,float),(n,3))/2; ax=np.broadcast_to(A(ax,float),(n,2)); ay=np.c_[-ax[:,1],ax[:,0]]; sg=np.array([[-1,-1],[1,-1],[1,1],[-1,1]],float)
    P=c[:,None,:2]+sg[None,:,0,None]*(s[:,0,None]*ax)[:,None]+sg[None,:,1,None]*(s[:,1,None]*ay)[:,None]; R=np.roll(P,-1,1); z0=np.broadcast_to((c[:,2]-s[:,2])[:,None],(n,4)); z1=np.broadcast_to((c[:,2]+s[:,2])[:,None],(n,4))
    w=lambda p,z:np.concatenate([p,z[...,None]],-1); Q=np.stack([w(P,z0),w(R,z0),w(R,z1),w(P,z1)],2).reshape(-1,4,3); L=np.stack([s[:,0],s[:,1],s[:,0],s[:,1]],1)*2; O=np.zeros_like(L); uv=np.stack([np.stack([O,z0],-1),np.stack([L,z0],-1),np.stack([L,z1],-1),np.stack([O,z1],-1)],2).reshape(-1,4,2); quads(m,Q,mat,uv)
    quads(m,w(P,z1),top or mat,P)
    if bottom: quads(m,w(P,z0)[:,::-1],mat,P[:,::-1])
    return m
def beams(m,a,b,w,mat,h=None):
    """N square bars from a to b (any direction), 8 vertices each"""
    a=np.atleast_2d(A(a,float)); b=np.atleast_2d(A(b,float)); n=max(len(a),len(b))
    if a.size==0 or b.size==0: return m
    a=np.broadcast_to(a,(n,3)); b=np.broadcast_to(b,(n,3)); T=b-a; T=T/np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); up=np.where(np.abs(T[:,2:])>.95,np.array([[1.,0,0]]),np.array([[0,0,1.]])); x=np.cross(up,T); x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9); y=np.cross(T,x)
    w=np.broadcast_to(A(w,float),(n,))[:,None]/2; h=w if h is None else np.broadcast_to(A(h,float),(n,))[:,None]/2; o=[-x*w-y*h,x*w-y*h,x*w+y*h,-x*w+y*h]; V=np.stack([a+q for q in o]+[b+q for q in o],1)
    F_=np.array([(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(4,5,6),(4,6,7),(0,3,2),(0,2,1)]); return m.add(V.reshape(-1,3),(np.arange(n)[:,None,None]*8+F_[None]).reshape(-1,3),mat)
def edges(P):
    P=A(P,float); d=np.roll(P,-1,0)-P; L=np.linalg.norm(d,axis=1); e=d/np.maximum(L,1e-9)[:,None]; return P,e,np.c_[e[:,1],-e[:,0]],L
def offset(P,o):
    P,e,n,L=edges(P); p=np.roll(n,1,0); return P+o*(p+n)/np.maximum(1+(p*n).sum(1),.25)[:,None]
def ring(m,P,o0,o1,z,h,mat,inner=False,bottom=True,top=True):
    """horizontal bands around polygon between offsets o0 (inside) and o1 (outside) at every height in z"""
    z=np.atleast_1d(A(z,float)); 
    if len(z)==0: return m
    I=offset(P,o0); O=offset(P,o1); Ij,Oj=np.roll(I,-1,0),np.roll(O,-1,0); u=np.r_[0,np.cumsum(np.linalg.norm(Oj-O,axis=1))]; K=len(I); Q=[];U=[]
    for q in z:
        a=lambda p,t:np.c_[p,np.full(K,t)]; uv=lambda v0,v1:np.stack([np.c_[u[:-1],np.full(K,v0)],np.c_[u[1:],np.full(K,v0)],np.c_[u[1:],np.full(K,v1)],np.c_[u[:-1],np.full(K,v1)]],1)
        Q.append(np.stack([a(O,q),a(Oj,q),a(Oj,q+h),a(O,q+h)],1)); U.append(uv(q,q+h))
        if top: Q.append(np.stack([a(O,q+h),a(Oj,q+h),a(Ij,q+h),a(I,q+h)],1)); U.append(uv(0,abs(o1-o0)))
        if bottom: Q.append(np.stack([a(I,q),a(Ij,q),a(Oj,q),a(O,q)],1)); U.append(uv(0,abs(o1-o0)))
        if inner: Q.append(np.stack([a(Ij,q),a(I,q),a(I,q+h),a(Ij,q+h)],1)); U.append(uv(q,q+h))
    return quads(m,np.concatenate(Q),mat,np.concatenate(U))
def segs(m,a,b,z0,z1,mat,nc,nf,kv=1,ku=0,ta=None,tb=None):
    """one flat wall piece a->b mapped to exactly nc x nf window cells"""
    bw,f=fp(mat); ta=a if ta is None else ta; tb=b if tb is None else tb
    return quads(m,[[[*a,z0],[*b,z0],[*tb,z1],[*ta,z1]]],mat,[[[ku*bw,kv*f],[(ku+nc)*bw,kv*f],[(ku+nc)*bw,(kv+nf)*f],[ku*bw,(kv+nf)*f]]])
def walls(m,P,z0,n,mat,h=None,top=None,cont=False,kv=None,only=None):
    """facade around polygon, n floors. Cells are fitted per edge so that no window is cut by a corner"""
    b,f=fp(mat); P,e,_,L=edges(P); T=P if top is None else A(top,float); z1=z0+(n*f if h is None else h); K=len(P); kv=1+int(round(z0/f)) if kv is None else kv; ku=int(abs(P[0,0]*3+P[0,1]*5+z0*.7))%64        # different lamps in every tier
    if cont:
        N=max(1,round(L.sum()/b)); u=np.r_[0,np.cumsum(L)]*N*b/L.sum(); u=u+ku*b; J=np.roll(np.arange(K),-1); o=np.ones(K); c=lambda p,z:np.c_[p,o*z]; quads(m,np.stack([c(P,z0),c(P[J],z0),c(T[J],z1),c(T,z1)],1),mat,np.stack([np.c_[u[:-1],o*kv*f],np.c_[u[1:],o*kv*f],np.c_[u[1:],o*(kv+n)*f],np.c_[u[:-1],o*(kv+n)*f]],1)); return z1
    for k in range(K):
        if only is not None and k not in only: continue
        j=(k+1)%K; nc=round(L[k]/b)
        if nc<1 or L[k]<b*.7: quads(m,[[[*P[k],z0],[*P[j],z0],[*T[j],z1],[*T[k],z1]]],mat+'_w',[[[0,z0],[L[k],z0],[L[k],z1],[0,z1]]])
        else: segs(m,P[k],P[j],z0,z1,mat,nc,n,kv,ku,T[k],T[j]); ku+=nc
    return z1
def cells(P,mat,every=1,ends=False,k=None):
    """cell boundary (ends=True) or cell centre positions per edge: arrays p (N,2), e (N,2), n (N,2), w (N,) cell width"""
    b,_=fp(mat); P,e,n,L=edges(P); o=[[],[],[],[]]
    for i in range(len(P)):
        nc=round(L[i]/b)
        if L[i]<b*.7 or nc<1 or (k is not None and i not in k): continue
        s=(np.arange(0,nc+1,every) if ends else np.arange(0,nc,every)+.5)*L[i]/nc
        for q in s: o[0].append(P[i]+e[i]*q); o[1].append(e[i]); o[2].append(n[i]); o[3].append(L[i]/nc)
    return [A(x,float) for x in o]
def slabq(m,a,b,c,d,t,mat,side=None):
    """thin plate, a b c d counter-clockwise seen from above, thickness t downwards"""
    Q=A([a,b,c,d],float); D=Q-[0,0,t]; quads(m,[Q],mat); quads(m,[D[::-1]],side or mat); i=np.arange(4); j=(i+1)%4; return quads(m,np.stack([D[i],D[j],Q[j],Q[i]],1),side or mat)
def cyl(m,p,r,h,mat,k=12,top=None,r1=None):
    r1=r if r1 is None else r1; m.lathe([(r,0),(r1,h)],mat,k,p,True); return m.cap(ngon(k,r1)+A(p[:2]),p[2]+h,top or mat)
def inside(P,q):
    P=A(P,float); q=np.atleast_2d(q); a=P; b=np.roll(P,-1,0); c=((a[None,:,1]>q[:,None,1])!=(b[None,:,1]>q[:,None,1])); dy=b[:,1]-a[:,1]; dy=np.where(np.abs(dy)<1e-9,1e-9,dy); x=a[None,:,0]+(q[:,None,1]-a[None,:,1])/dy[None]*(b-a)[None,:,0]; return ((c&(q[:,None,0]<x)).sum(1)%2)==1
# ---- plans (all counter-clockwise, centred)
def notch(w,d,x,y): a,b=w/2,d/2; return A([[-a+x,-b],[a-x,-b],[a-x,-b+y],[a,-b+y],[a,b-y],[a-x,b-y],[a-x,b],[-a+x,b],[-a+x,b-y],[-a,b-y],[-a,-b+y],[-a+x,-b+y]],float)
def chamfer(w,d,c): a,b=w/2,d/2; return A([[-a+c,-b],[a-c,-b],[a,-b+c],[a,b-c],[a-c,b],[-a+c,b],[-a,b-c],[-a,-b+c]],float)
def comb(w,d,xs,nw,nd,back=True):
    """slab with light wells (slots) at positions xs on the front and the back"""
    a,b=w/2,d/2; f=[[-a,-b]]
    for x in xs: f+=[[x-nw/2,-b],[x-nw/2,-b+nd],[x+nw/2,-b+nd],[x+nw/2,-b]]
    f+=[[a,-b],[a,b]]
    if back:
        for x in xs[::-1]: f+=[[x+nw/2,b],[x+nw/2,b-nd],[x-nw/2,b-nd],[x-nw/2,b]]
    return A(f+[[-a,b]],float)
def bulge(w,d,s,k=14): x=np.linspace(-w/2,w/2,k+1); y=-d/2-s*(1-(2*x/w)**2)+s*.5; return np.r_[np.c_[x,y],[[w/2,d/2],[-w/2,d/2]]]
def ell(w,d,a,b): return A([[-w/2,-d/2],[w/2,-d/2],[w/2,-d/2+b],[-w/2+a,-d/2+b],[-w/2+a,d/2],[-w/2,d/2]],float)
def hexa(w,d,c): return A([[-w/2+c,-d/2],[w/2-c,-d/2],[w/2,0],[w/2-c,d/2],[-w/2+c,d/2],[-w/2,0]],float)
def at(P,x=0,y=0): return A(P,float)+[x,y]
# ============================================================ rooftop parts (z=0 roof level, centred)
def ladder(m,p,n,h,mat='bk_steel'):
    p=A(p,float); n=A(n,float); e=np.array([-n[1],n[0]]); c=p[:2]+n*.12; a=[np.r_[c+e*s,p[2]] for s in(-.2,.2)]; beams(m,a,[q+[0,0,h] for q in a],.045,mat); z=np.arange(.25,h,.38); beams(m,np.c_[np.tile(c-e*.2,(len(z),1)),p[2]+z],np.c_[np.tile(c+e*.2,(len(z),1)),p[2]+z],.03,mat)
def bulkhead(m,p,n,power=11.,cool=False,rng=13.):
    """wall lamp that really lights the roof in front of it. p on the wall, n outward"""
    p=A(p,float); n=A(n,float); boxes(m,[np.r_[p[:2]+n*.05,p[2]]],[.30,.10,.20],'bk_steel',ax=(-n[1],n[0])); boxes(m,[np.r_[p[:2]+n*.12,p[2]]],[.22,.06,.12],'bk_bulkLw' if cool else 'bk_bulkL',ax=(-n[1],n[0])); m.light(np.r_[p[:2]+n*.24,p[2]-.02],(.85,.93,1.) if cool else (1,.60,.28),power,.08,d=(n[0]*.6,n[1]*.6,-1),cone=88,rng=rng)
def rail(m,P,z,mat='bk_steel',h=1.05,step=1.8,o=-.15,closed=True,mid=2):
    Q=offset(P,o) if closed else A(P,float); n=len(Q) if closed else len(Q)-1
    for i in range(n):
        a,b=Q[i],Q[(i+1)%len(Q)]; L=np.linalg.norm(b-a)
        if L<.3: continue
        for k in range(mid): zz=z+h*(1-k/mid); beams(m,[*a,zz],[*b,zz],.045,mat)
        s=np.linspace(0,1,max(2,int(L/step)+1))[:,None]; p=a+(b-a)*s; beams(m,np.c_[p,np.full(len(p),z)],np.c_[p,np.full(len(p),z+h)],.045,mat)
def fan(m,p,r,h=.35,k=12):
    x,y,z=p; m.lathe([(r*1.02,0),(r,h),(r*.88,h),(r*.88,h*.45)],'bk_galv',k,p); m.cap(ngon(k,r*.88)+[x,y],z+h*.45,'bk_grille'); beams(m,[[x-r,y,z+h],[x,y-r,z+h]],[[x+r,y,z+h],[x,y+r,z+h]],.05,'bk_steel')
def it_core(r,wm='concrete'):
    m=Mesh(); w,d,h=r.uniform(3.6,6.5),r.uniform(2.8,4.4),r.uniform(2.6,3.5); boxes(m,[0,0,h/2],[w,d,h],wm,bottom=False); boxes(m,[0,0,h+.09],[w+.5,d+.5,.18],'concrete_dark',top='bk_roof_a'); x=r.uniform(-w/4,w/4); boxes(m,[[x,-d/2-.02,1.05]],[.95,.06,2.1],r.choice(['bk_door','bk_door_r'])); boxes(m,[x,-d/2-.35,2.28],[1.5,.7,.08],'concrete_dark'); (bulkhead(m,(x+.75,-d/2,2.2),(0,-1),r.uniform(8,14),r.random()<.35) if r.random()<.6 else boxes(m,[x+.75,-d/2-.05,2.05],[.22,.1,.12],'bk_unit'))
    boxes(m,[[w/2+.03,.2,h*.68]],[.06,1.3,.8],'bk_grille'); boxes(m,np.c_[np.full(5,w/2+.06),np.full(5,.2),h*.68-.32+.16*np.arange(5)],[.08,1.36,.05],'bk_galv')
    ladder(m,[-w/2,0,0],(-1,0),h+.9)
    if r.random()<.5: m.merge(it_drums(r)[0],xform((r.uniform(-.6,.6),0,h+.18),s=.9))
    elif r.random()<.6: m.merge(it_ant(r,r.uniform(3,6))[0],xform((w*.3,d*.25,h+.18)))
    return m,w+.6,d+1.4
def it_tank(r,mat=None):
    m=Mesh(); R,H,g=r.uniform(1.1,1.9),r.uniform(1.9,3.2),r.choice([.5,1.4,2.6]); mt=mat or r.choice(['bk_tank_st','bk_tank_wd','bk_tank_co','bk_tank_st']); boxes(m,[0,0,g+.08],[R*2.1,R*2.1,.16],'bk_steel')
    a=np.arange(4)*np.pi/2+np.pi/4; q=np.c_[np.cos(a),np.sin(a)]*R*1.2; beams(m,np.c_[q,np.zeros(4)],np.c_[q,np.full(4,g)],.14,'bk_steel')
    if g>1: j=np.roll(q,-1,0); beams(m,np.c_[q,np.full(4,.1)],np.c_[j,np.full(4,g-.1)],.06,'bk_steel'); beams(m,np.c_[j,np.full(4,.1)],np.c_[q,np.full(4,g-.1)],.06,'bk_steel')
    z=g+.16; prof=[(R,0),(R,H)]; m.lathe(prof,mt,18,(0,0,z)); 
    for k in range(4 if mt=='bk_tank_wd' else 2): m.lathe([(R+.03,0),(R+.03,.06)],'bk_steel',18,(0,0,z+H*(k+.5)/4.2))
    m.lathe([(R*1.05,0),(R*.55,R*.32),(.05,R*.5)],'bk_corr' if mt!='bk_tank_co' else mt,18,(0,0,z+H)); ladder(m,[R+.02,0,0],(1,0),z+H); beams(m,[-R*.6,R*.5,0],[-R*.6,R*.5,g+.1],.12,'bk_pipe'); return m,R*2.6,R*2.6
def it_drums(r):
    m=Mesh(); n=r.integers(1,4); mt=r.choice(['bk_tank_bk','bk_tank_bl','bk_tank_co','bk_tank_st']); boxes(m,[0,0,.18],[n*1.35+.2,1.5,.36],'concrete')
    for i in range(n): x=(i-(n-1)/2)*1.35; m.lathe([(.56,0),(.58,.45),(.55,.5),(.58,.55),(.58,1.),(.55,1.05),(.55,1.15),(.35,1.38),(.22,1.42),(.22,1.5),(.01,1.51)],mt,12,(x,0,.36))
    beams(m,[[-n*.7,.7,.3]],[[n*.7,.7,.3]],.06,'bk_pipe'); return m,n*1.35+.4,1.8
def it_cool(r):
    m=Mesh(); n=int(r.integers(1,4)); s=r.uniform(2.6,3.4); H=r.uniform(2.2,3.)
    for i in range(n):
        x=(i-(n-1)/2)*(s+.15); boxes(m,[x,0,.45+H/2],[s,s,H],'bk_unit' if r.random()<.6 else 'bk_unit_g'); k=np.arange(7)
        for y in(-1,1): boxes(m,[x,y*(s/2+.01),.45+H*.32],[s*.88,.04,H*.52],'bk_grille'); boxes(m,np.c_[np.full(7,x),np.full(7,y*(s/2+.05)),.45+H*.08+k*H*.08],[s*.9,.12,.05],'bk_unit')
        fan(m,(x,0,.45+H),s*.38,.55,14); q=A([[-1,-1],[1,-1],[1,1],[-1,1]])*s*.44; beams(m,np.c_[q+[x,0],np.zeros(4)],np.c_[q+[x,0],np.full(4,.45)],.16,'bk_steel')
    W=n*(s+.15); beams(m,[[-W/2,s/2+.45,.8]],[[W/2,s/2+.45,.8]],.3,'bk_pipe'); beams(m,[[W/2-.3,s/2+.45,.8]],[[W/2-.3,s/2+.45,0]],.3,'bk_pipe'); return m,W+.3,s+1.2
def it_chill(r):
    m=Mesh(); n=int(r.integers(2,6)); L=n*1.15+.2; w=r.uniform(1.6,2.3); boxes(m,[0,0,1.05],[L,w,1.35],'bk_unit'); boxes(m,[[0,-w/2-.01,1.0],[0,w/2+.01,1.0]],[L*.94,.04,.95],'bk_grille'); x=np.linspace(-L*.47,L*.47,n+1); 
    for y in(-1,1): boxes(m,np.c_[x,np.full(n+1,y*(w/2+.03)),np.full(n+1,1.0)],[.07,.05,1.],'bk_unit')
    for i in range(n): fan(m,((i-(n-1)/2)*1.15,0,1.72),.48,.22,10)
    boxes(m,[[-L*.4,0,.18],[L*.4,0,.18]],[.2,w,.36],'concrete_dark'); beams(m,[[L/2,.4,.6],[L/2,.7,.6]],[[L/2+1.4,.4,.6],[L/2+1.4,.7,.6]],.13,'bk_pipe'); return m,L+.6,w+.5
def it_ahu(r):
    m=Mesh(); L,w,h=r.uniform(4,8),r.uniform(1.9,2.6),r.uniform(1.8,2.4); boxes(m,[0,0,.3+h/2],[L,w,h],'bk_unit_g' if r.random()<.5 else 'bk_unit'); x=np.linspace(-L/2,L/2,int(L/1.1)+1); ring_x=np.c_[x,np.zeros(len(x)),np.full(len(x),.3+h/2)]; boxes(m,ring_x,[.06,w+.06,h+.05],'bk_galv'); boxes(m,[[0,-w/2+.2,.15],[0,w/2-.2,.15]],[L,.15,.3],'bk_steel'); slabq(m,[-L/2-.8,-w/2,h*.6],[-L/2,-w/2,h+.3],[-L/2,w/2,h+.3],[-L/2-.8,w/2,h*.6],.06,'bk_galv')
    boxes(m,[[L/2+.7,0,.3+h*.5],[L/2+1.1,0,h*.25+.1]],[[1.4,.9,.8],[.8,.9,h*.5+.2]],'bk_galv'); return m,L+3,w+.3
def it_split(r):
    m=Mesh(); n=int(r.integers(3,11)); x=(np.arange(n)-(n-1)/2)*1.12; zz=.35+r.random()*.3; c=np.c_[x,r.uniform(-.05,.05,n),np.full(n,zz+.36)]; boxes(m,c,[.86,.34,.72],'bk_unit'); q=c-[.1,.18,0]; 
    for i in range(n): m.add(np.c_[ngon(8,.27)[:,0]+q[i,0],np.full(8,q[i,1]),ngon(8,.27)[:,1]+q[i,2]],[(0,k,k+1) for k in range(1,7)],'bk_grille')
    beams(m,[[x[0]-.5,-.14,zz-.03],[x[0]-.5,.14,zz-.03]],[[x[-1]+.5,-.14,zz-.03],[x[-1]+.5,.14,zz-.03]],.06,'bk_steel'); k=np.r_[x[::3]]; beams(m,np.c_[k,np.zeros(len(k)),np.zeros(len(k))],np.c_[k,np.zeros(len(k)),np.full(len(k),zz)],.08,'bk_steel'); beams(m,[[x[0],.3,.12]],[[x[-1],.3,.12]],.09,'bk_pipe'); return m,n*1.12+.2,1.
def it_duct(r):
    m=Mesh(); L,s,z=r.uniform(5,12),r.uniform(.5,.9),r.uniform(.5,.9); k=r.uniform(1.5,3.5); boxes(m,[[0,0,z+s/2],[L/2-s/2,k/2+s/2,z+s/2]],[[L,s,s],[s,k,s]],'bk_galv'); x=np.arange(-L/2,L/2,1.2); boxes(m,np.c_[x,0*x,0*x+z+s/2],[.05,s+.08,s+.08],'bk_galv'); boxes(m,[-L/2+s*.6,0,z/2],[s*1.3,s*1.3,z],'bk_galv'); x=np.arange(-L/2+1.5,L/2,2.4); beams(m,np.c_[x,0*x,0*x],np.c_[x,0*x,0*x+z],.09,'bk_steel'); boxes(m,[L/2-s/2,k+s*.6,z*.5+s*.5],[s*1.4,s*1.2,z+s],'bk_unit_g'); return m,L+.4,k*2+s*3
def it_vents(r):
    m=Mesh(); n=int(r.integers(2,6))
    for i in range(n):
        p=(r.uniform(-1.4,1.4),r.uniform(-1,1),0); R,h=r.uniform(.12,.28),r.uniform(.5,1.3)
        if r.random()<.6: m.lathe([(R,0),(R,h),(R*2.1,h+.02),(R*1.7,h+R),(.02,h+R*1.3)],'bk_galv',10,p)
        else: m.tube([p,(p[0],p[1],h),(p[0]+R,p[1],h+R*1.4),(p[0]+R*3,p[1],h+R*1.2),(p[0]+R*3.4,p[1],h+R*.2)],R,'bk_galv',8)
    return m,3.4,2.6
def it_sky(r):
    m=Mesh(); L,w,h=r.uniform(3,8),r.uniform(1.8,3.4),r.uniform(.5,1.1); on=r.random()<.7; ring(m,rect(L,w),-.12,.08,0,.5,'concrete_dark',inner=True); m.cap(rect(L-.2,w-.2),.12,'bk_skylit' if on else 'bk_grille'); a,b=L/2,w/2; z=.5; quads(m,[[[-a,-b,z],[a,-b,z],[a,0,z+h],[-a,0,z+h]],[[a,b,z],[-a,b,z],[-a,0,z+h],[a,0,z+h]]],'bk_skyglass'); m.add([[-a,b,z],[-a,-b,z],[-a,0,z+h],[a,-b,z],[a,b,z],[a,0,z+h]],[(0,1,2),(3,4,5)],'bk_skyglass')
    x=np.linspace(-a,a,int(L/.9)+1); o=0*x; beams(m,np.c_[x,o-b,o+z],np.c_[x,o,o+z+h],.06,'bk_steel'); beams(m,np.c_[x,o+b,o+z],np.c_[x,o,o+z+h],.06,'bk_steel'); beams(m,[-a,0,z+h],[a,0,z+h],.09,'bk_steel'); return m,L+.4,w+.4
def it_ant(r,h=None):
    m=Mesh(); h=h or r.uniform(4,10); beams(m,[0,0,0],[0,0,h],.09,'bk_steel'); boxes(m,[0,0,.15],[.7,.7,.3],'concrete'); n=int(r.integers(2,5)); z=h*np.linspace(.55,.97,n)
    for q in z:
        a=r.uniform(0,3.1); L=r.uniform(.5,1.5); d=np.array([np.cos(a),np.sin(a),0])*L; e=np.array([-np.sin(a),np.cos(a),0]); beams(m,[0,0,q]-d*.3,[0,0,q]+d,.035,'bk_galv'); k=np.linspace(-.2,.95,5)[:,None]; c=np.array([0,0,q])+d*k; s=e*np.linspace(.42,.22,5)[:,None]; beams(m,c-s,c+s,.02,'bk_galv')
    g=np.array([[2.,0,0],[-1.,1.7,0],[-1.,-1.7,0]])*min(1,h/7); beams(m,g,[[0,0,h*.8]]*3,.018,'bk_steel'); beams(m,[0,0,h],[0,0,h+r.uniform(1,2.5)],.03,'bk_galv'); return m,2.,2.
def it_cell(r):
    m=Mesh(); h=r.uniform(3.5,6); beams(m,[0,0,0],[0,0,h],.14,'bk_galv'); a=np.arange(3)*2.094+.3; q=np.c_[np.cos(a),np.sin(a)]; boxes(m,np.c_[q*.55,np.full(3,h-1.)],[.12,.32,1.9],'bk_unit',ax=q); beams(m,np.c_[q*0,np.full(3,h-.5)],np.c_[q*.5,np.full(3,h-.5)],.05,'bk_steel'); boxes(m,np.c_[q*.45,np.full(3,h-2.4)],[.2,.3,.4],'bk_unit_g',ax=q); boxes(m,[[.9,.2,.7]],[.7,.6,1.4],'bk_unit'); boxes(m,[0,0,.1],[1.4,1.4,.2],'concrete'); return m,2.2,2.
def it_dish(r,R=None):
    m=Mesh(); R=R or r.choice([.4,.5,.6,1.1,1.8]); t=np.linspace(.02,1,6); g=Mesh(); g.lathe(np.c_[t*R,t*t*R*.32],'bk_unit',16); g.lathe(np.c_[t[::-1]*R,t[::-1]**2*R*.32-.015],'bk_unit_g',16); a=np.arange(3)*2.09; beams(g,np.c_[np.cos(a)*R*.9,np.sin(a)*R*.9,np.full(3,R*.26)],[[0,0,R*.95]]*3,.025,'bk_steel'); boxes(g,[0,0,R*.95],[.12,.12,.18],'bk_unit_g'); m.merge(g,xform((0,0,R*1.0+.35),rz=r.uniform(-.5,.5),rx=r.uniform(.7,1.05))); beams(m,[0,0,0],[0,0,R+.4],.1,'bk_steel'); boxes(m,[0,0,.08],[R*.9,R*.9,.16],'concrete'); return m,R*2+.2,R*2+.2
def it_solar(r):
    m=Mesh(); n=int(r.integers(2,5)); L=r.uniform(4,9); 
    for i in range(n):
        y=(i-(n-1)/2)*2.; slabq(m,[-L/2,y-.75,.35],[L/2,y-.75,.35],[L/2,y+.7,1.05],[-L/2,y+.7,1.05],.05,'bk_solar','bk_galv'); x=np.arange(-L/2,L/2+.1,L/round(L/1.05)); o=0*x; beams(m,np.c_[x,o+y-.75,o+.36],np.c_[x,o+y+.7,o+1.06],.03,'bk_galv'); x=x[::3]; o=0*x; beams(m,np.c_[x,o+y+.6,o],np.c_[x,o+y+.6,o+1.],.05,'bk_galv')
    return m,L+.2,n*2.
def it_laundry(r):
    m=Mesh(); L=r.uniform(3.5,7); ys=(-.8,0,.8); beams(m,[[-L/2,0,0],[L/2,0,0]],[[-L/2,0,1.95],[L/2,0,1.95]],.06,'bk_steel'); beams(m,[[-L/2,-.9,1.95],[L/2,-.9,1.95]],[[-L/2,.9,1.95],[L/2,.9,1.95]],.05,'bk_steel'); beams(m,[[-L/2,y,1.95] for y in ys],[[L/2,y,1.95] for y in ys],.015,'bk_galv')
    for y in ys:
        x=-L/2+.2
        while x<L/2-.6:
            w=r.uniform(.35,1.5); w=min(w,L/2-x-.1); h=r.uniform(.5,1.25)
            if r.random()<.75: k=max(2,int(w/.25)); s=np.linspace(0,w,k+1); b=.05*np.sin(s*9+x*7); u=np.stack([np.c_[x+s,y+0*s,1.95+0*s],np.c_[x+s,y+b,1.95-h+0*s+.03*np.cos(s*5)]]); m.grid(u,f'bk_cloth{r.integers(7)}')
            x+=w+r.uniform(.05,.4)
    return m,L+.2,2.
def shrub(m,c,R,H,r,n=46,mat=None):
    """n random leaf cards filling an ellipsoid"""
    d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); p=A(c)+d*r.uniform(.5,1.,(n,1))*[R,R,H/2]+[0,0,H/2]; a=r.normal(size=(n,3)); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(a,d+r.normal(size=(n,3))*.5); b/=np.maximum(np.linalg.norm(b,axis=1,keepdims=True),1e-6); s=r.uniform(.12,.30,(n,1))*(R/.6)**.5; quads(m,np.stack([p-a*s-b*s*.6,p+a*s-b*s*.6,p+a*s+b*s*.6,p-a*s+b*s*.6],1),mat or r.choice(['bk_leaf','bk_leaf_d']),np.repeat(r.random((n,1,2)),4,1))
def it_garden(r):
    m=Mesh(); L,w=r.uniform(3,7),r.uniform(.8,1.8); ring(m,rect(L,w),-.1,0,0,.55,'concrete',inner=True); m.cap(rect(L-.2,w-.2),.45,'soil'); n=int(L*1.4)
    for i in range(n): shrub(m,(-L/2+L*(i+.5)/n,r.uniform(-.2,.2)*w,.4),r.uniform(.35,.7),r.uniform(.6,1.7),r)
    return m,L+.2,w+.6
def it_shack(r,wm='concrete'):
    m=Mesh(); w,d,h=r.uniform(3,6),r.uniform(2.4,3.8),r.uniform(2.2,2.7); boxes(m,[0,0,h/2],[w,d,h],r.choice([wm,'bk_corr_blue','bk_corr_rust','bk_corr','bk_corr_green']),bottom=False); mt=r.choice(['bk_corr','bk_corr_rust','bk_corr_blue']); a,b=w/2+.35,d/2+.4; slabq(m,[-a,-b,h+.05],[a,-b,h+.05],[a,b,h+.65],[-a,b,h+.65],.05,mt); x=np.arange(-a,a,.42); o=0*x; beams(m,np.c_[x,o-b,o+h+.06],np.c_[x,o+b,o+h+.66],.05,mt)
    boxes(m,[-w*.25,-d/2-.02,1.],[.85,.05,2.],'bk_door'); boxes(m,[w*.2,-d/2-.02,1.4],[1.1,.05,.85],'bk_corridor' if r.random()<.45 else 'bk_grille'); boxes(m,[w*.2,-d/2-.05,1.4],[.05,.05,.85],'bk_unit'); return m,w+.8,d+.9
def it_junk(r):
    m=Mesh(); n=int(r.integers(4,12)); s=np.c_[r.uniform(.2,1.4,n),r.uniform(.15,.8,n),r.uniform(.1,.9,n)]; a=r.uniform(0,3.1,n)
    for i in range(n): boxes(m,[r.uniform(-1.4,1.4),r.uniform(-1,1),s[i,2]/2],s[i],r.choice(['bk_tank_wd','bk_steel','bk_unit','bk_cloth2','concrete','bk_corr_rust']),ax=(np.cos(a[i]),np.sin(a[i])))
    beams(m,[[-1.5,.8,.1],[-1.4,.9,.16]],[[1.5,.6,.2],[1.6,.9,.1]],.09,'bk_pipe_o'); return m,3.4,2.6
ITEMS=dict(core=it_core,tank=it_tank,drums=it_drums,cool=it_cool,chill=it_chill,ahu=it_ahu,split=it_split,duct=it_duct,vents=it_vents,sky=it_sky,ant=it_ant,cell=it_cell,dish=it_dish,solar=it_solar,laundry=it_laundry,garden=it_garden,shack=it_shack,junk=it_junk)
STYLE=dict(office='cool chill chill ahu duct split vents cell ahu cool dish chill duct vents',resi='tank drums split vents dish solar core laundry drums garden vents split ant drums junk',old='shack drums laundry tank vents dish junk split ant laundry drums sky core garden shack solar dish vents ant',stone='tank core split vents chill ant duct dish sky junk vents tank',mall='chill cool ahu duct sky chill ahu vents split cool solar garden ahu sky')
STYLE={k:v.split() for k,v in STYLE.items()}
def scatter(m,P,z,r,style='office',dens=1.,wm='concrete',avoid=(),first=(),mar=.9,pipes=True,cap=60):
    """fill roof polygon P at height z with non-overlapping clutter. avoid: (x0,y0,x1,y1) boxes. first: item names placed first"""
    P=A(P,float); lo,hi=P.min(0),P.max(0); area=abs((P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]).sum())/2-sum((a[2]-a[0])*(a[3]-a[1]) for a in avoid); used=[tuple(a) for a in avoid]; In=offset(P,-mar); n=int(min(cap,max(2,area/17.*dens))); q=list(first)+[r.choice(STYLE[style]) for _ in range(n)]; small=Mesh()
    k=int(area/70)+2                                                          # stains, patches, walkways
    for _ in range(k):
        s=r.uniform(1.,5.,2); c=r.uniform(lo,hi); 
        if inside(P,A([[c[0]+i*s[0]/2,c[1]+j*s[1]/2] for i in(-1,1) for j in(-1,1)])).all(): boxes(m,[*c,z+.012],[*s,.02],r.choice(['bk_roof_patch','bk_roof_pale','bk_roof_b','roof']),bottom=False)
    for name in q:
        f=ITEMS[name]; it,w,d=f(r,wm) if name in('core','shack') else f(r)
        for t in range(14):
            rot=int(r.integers(4)); a,b=(w,d) if rot%2==0 else (d,w); c=r.uniform(lo,hi); bx=(c[0]-a/2,c[1]-b/2,c[0]+a/2,c[1]+b/2)
            if any(bx[0]<u[2]+.35 and bx[2]>u[0]-.35 and bx[1]<u[3]+.35 and bx[3]>u[1]-.35 for u in used): continue
            pt=A([(bx[0],bx[1]),(bx[2],bx[1]),(bx[2],bx[3]),(bx[0],bx[3]),(c[0],bx[1]),(c[0],bx[3]),(bx[0],c[1]),(bx[2],c[1])])
            if not inside(In,pt).all(): continue
            m.merge(it,xform((c[0],c[1],z),rz=rot*np.pi/2)); used.append(bx); break
    if pipes and len(used)>1:                                                  # pipe runs between units
        for _ in range(min(10,len(used))):
            u,v=used[r.integers(len(used))],used[r.integers(len(used))]; a=np.array([(u[0]+u[2])/2,(u[1]+u[3])/2]); b=np.array([(v[0]+v[2])/2,(v[1]+v[3])/2]); c=np.array([b[0],a[1]]); s=np.linspace(0,1,9)[1:-1,None]
            if np.linalg.norm(a-b)<2 or not inside(In,np.r_[a+(c-a)*s,c[None],c+(b-c)*s]).all(): continue
            mt=r.choice(['bk_pipe','bk_galv','bk_pipe','bk_pipe_o']); 
            for i in range(int(r.integers(1,4))): o=i*.24; zz=z+.14; beams(m,[[a[0],a[1]+o,zz],[c[0]+o,c[1],zz]],[[c[0]+o,c[1]+o,zz],[b[0]+o,b[1],zz]],r.uniform(.06,.14),mt)
    return used
def rooftop_clutter(w,d,seed=0,style='mix',dens=1.,wm='concrete'):
    """clutter for a w x d roof, z=0 is the roof surface, no parapet. style office|resi|old|stone|mall|mix"""
    r=np.random.default_rng(seed+901); m=Mesh(); st=['office','resi','old','stone','mall'][seed%5] if style=='mix' else style; scatter(m,rect(w,d),0,r,st,dens,wm,mar=.4,first=('core',) if w*d>120 else ()); return m
def parapet(m,P,z,h,wm,t=.28,cap='metal_dark',o=.04): ring(m,P,-t,o,z-.02,h,wm,inner=True,bottom=False); ring(m,P,-t-.05,o+.07,z-.02+h,.07,cap,inner=True)
def roof(m,P,z,r,wm,style='office',par=1.1,dens=1.,floor=None,avoid=(),first=(),capm='metal_dark',cap=60): m.cap(P,z,floor or r.choice(['bk_roof_a','bk_roof_b','roof','bk_roof_a'])); parapet(m,P,z,par,wm,cap=capm); return scatter(m,P,z,r,style,dens,wm,avoid,first,cap=cap)
def mast(m,p,h,r0=.35,beac=True,arms=0):
    x,y,z=p; m.lathe([(r0,0),(r0*.8,h*.45),(r0*.45,h*.5),(r0*.35,h*.85),(r0*.12,h)],'metal_dark',8,p)
    for k in range(arms): q=z+h*(.35+.12*k); a=k*1.1; d=np.array([np.cos(a),np.sin(a),0])*(1.4-.2*k); beams(m,[x,y,q]-d,[x,y,q]+d,.07,'bk_steel'); boxes(m,[[x,y,q]-d,[x,y,q]+d],[.14,.14,1.2],'bk_unit_g')
    if beac: beacon(m,[(x,y,z+h),(x+r0*.9,y,z+h*.5)])
def beacon(m,ps):
    for p in ps: m.lathe([(.05,0),(.24,.04),(.24,.36),(.05,.46)],'beacon_red',8,p)
def corners_beacon(m,P,z): Q=offset(P,-.2); d=np.array([[1,1],[-1,1],[-1,-1],[1,-1]]); beacon(m,[(*Q[np.argmax(Q@s)],z) for s in d])
def bmu(m,P,z,r):
    """window cleaning rig: rails on the roof, slewing base, jib over the parapet"""
    ring(m,P,-1.9,-1.8,z,.16,'bk_steel'); ring(m,P,-3.1,-3.,z,.16,'bk_steel'); E=edges(offset(P,-2.45)); k=int(np.argmax(E[3])) if r.random()<.6 else int(r.integers(len(P))); p=E[0][k]+E[1][k]*E[3][k]*r.uniform(.25,.75); e,n=E[1][k],E[2][k]; c=lambda s,o,h:np.r_[p+e*s+n*o,z+h]
    boxes(m,[c(0,0,.75)],[2.,1.9,1.1],'bk_unit',ax=e); beams(m,c(0,-.2,1.2),c(0,-.2,3.4),.5,'bk_unit_g'); beams(m,c(-1.6,-1.4,3.1),c(2.2,4.4,3.9),.34,'bk_unit',.45); boxes(m,[c(-1.6,-1.5,3.)],[1.,1.,.8],'bk_steel',ax=e); beams(m,[c(1.,4.3,3.95)],[c(3.2,4.1,3.95)],.16,'bk_steel'); beams(m,[c(1.05,4.3,3.9),c(3.15,4.1,3.9)],[c(1.05,4.3,1.3),c(3.15,4.1,1.3)],.03,'bk_steel')
    a=[c(.9,4.25,.7)]; boxes(m,[c(2.1,4.2,.75)],[2.6,.75,.9],'bk_galv',ax=e)
# ---- light and signs
def sign(m,c,n,w,h,mat,frame=True,depth=.25):
    """sign panel centred at c facing the horizontal direction n"""
    n=A(n,float); e=np.array([-n[1],n[0]]); c=A(c,float); q=lambda s,t:np.r_[c[:2]+e*s+n*.03,c[2]+t]; N=max(1,round(w/h*1.12)); quads(m,[[q(-w/2,-h/2),q(w/2,-h/2),q(w/2,h/2),q(-w/2,h/2)]],mat,[[[0,0],[N,0],[N,1],[0,1]]])
    if frame: boxes(m,[np.r_[c[:2]-n*depth/2,c[2]]],[w+.16,depth,h+.16],'metal_dark',ax=e)
def blade(m,c,n,e,w,h,mat):
    """vertical double-sided blade sign sticking out of a wall. c wall point (centre height), n wall normal"""
    c=A(c,float); n=A(n,float); k=max(1,round(h/w)); p=c[:2]+n*(w/2+.25); boxes(m,[np.r_[p,c[2]]],[w+.1,.22,h+.1],'metal_dark',ax=n); beams(m,[np.r_[c[:2],c[2]+h*.35],np.r_[c[:2],c[2]-h*.35]],[np.r_[p,c[2]+h*.35],np.r_[p,c[2]-h*.35]],.07,'bk_steel'); t=np.array([-n[1],n[0]])
    for s in(-1,1):
        for i in range(k):
            z0=c[2]-h/2+h*i/k; z1=z0+h/k; f=p+t*s*.125; a,b=f-n*w/2*-s,f+n*w/2*-s
            if s<0: a,b=f-n*w/2,f+n*w/2; 
            else: a,b=f+n*w/2,f-n*w/2
            quads(m,[[[*a,z0],[*b,z0],[*b,z1],[*a,z1]]],mat,[[[i+s*9,0],[i+1+s*9,0],[i+1+s*9,1],[i+s*9,1]]])
def roofsign(m,P,z,w,h,mat,edge=0,lift=1.6):
    """letters on a steel lattice standing behind the parapet"""
    Q,e,n,L=edges(offset(P,-1.2)); c=Q[edge]+e[edge]*L[edge]/2; e,n=e[edge],n[edge]; w=min(w,L[edge]*.92); sign(m,[*c,z+lift+h/2],n,w,h,mat,True,.18); s=np.linspace(-w/2+.3,w/2-.3,max(3,int(w/3)+1))[:,None]; f=c+e*s-n*.25; b=f-n*1.9; k=len(s); o=np.ones(k); beams(m,np.c_[f,o*z],np.c_[f,o*(z+lift+h)],.12,'bk_steel'); beams(m,np.c_[b,o*z],np.c_[f,o*(z+lift+h*.85)],.10,'bk_steel'); beams(m,np.c_[b,o*(z+.1)],np.c_[f,o*(z+lift)],.07,'bk_steel')
    for t in(.1,lift,lift+h*.6): beams(m,[*(f[0]),z+t],[*(f[-1]),z+t],.09,'bk_steel')
def screen(m,c,n,w,i):
    asp=SCR[i]; h=w*asp; n=A(n,float); e=np.array([-n[1],n[0]]); c=A(c,float); q=lambda s,t:np.r_[c[:2]+e*s+n*.06,c[2]+t]; quads(m,[[q(-w/2,-h/2),q(w/2,-h/2),q(w/2,h/2),q(-w/2,h/2)]],f'bk_screen{i}',[[[0,0],[1,0],[1,1],[0,1]]]); boxes(m,[np.r_[c[:2]-n*.22,c[2]]],[w+.5,.5,h+.5],'metal_dark',ax=e)
def uplight(m,p,n,power=90,rng=34,col=(1,.55,.23),cone=52):
    """lamp on a ledge washing the wall behind it. p on the wall line, n outward"""
    n=A(n,float); q=np.r_[A(p[:2],float)+n*1.15,p[2]]; beams(m,np.r_[A(p[:2],float),p[2]+.05],q+[0,0,.05],.07,'metal_dark'); boxes(m,[q+[0,0,.1]],[.34,.22,.2],'metal_dark',ax=(-n[1],n[0]),bottom=False); boxes(m,[q+[0,0,.22]],[.28,.16,.04],'lamp_warm',ax=(-n[1],n[0]),bottom=False); m.light(q+[0,0,.34],col,power*1.9,.12,d=(-n[0]*.16,-n[1]*.16,1),cone=cone,rng=rng*1.25)
def louvre(m,P,z,h,mat='bk_unit_g',o=-.25,step=.42): Q=offset(P,o); m.prism(Q,z,z+h,'bk_grille'); ring(m,P,o,.02,z+np.arange(.1,h-.05,step),.07,mat)
def canopy(m,P,edge,z,out,w,r,mat='metal_dark',light='bk_soffit',lamps=1):
    Q,e,n,L=edges(P); w=min(w,L[edge]); c=Q[edge]+e[edge]*L[edge]/2; e,n=e[edge],n[edge]; k=np.r_[c+n*out/2,z]; boxes(m,[k],[w,out,.32],mat,ax=e); boxes(m,[np.r_[c+n*(out+.02),z+.02]],[w+.1,.08,.46],'bk_galv',ax=e); s=np.arange(-w/2+1.2,w/2-.6,2.2)[:,None]; boxes(m,np.c_[c+e*s+n*out*.5,np.full(len(s),z-.17)],[.16,out*.7,.03],light,ax=e); t=np.linspace(-w/2+.5,w/2-.5,max(2,int(w/7)+1))[:,None]; o=np.ones(len(t)); beams(m,np.c_[c+e*t+n*(out-.4),o*(z+.1)],np.c_[c+e*t,o*(z+out*.75)],.07,'bk_steel')
    for i in range(lamps): q=c+e*w*((i+.5)/lamps-.5)+n*out*.6; m.light([*q,z-.3],(1,.66,.36),24,.12,cone=70,rng=18)
def shell(m,P,z0,n,mat,every=0,fw=.14,fo=.32,band=0,bh=.22,bo=.10,fmat=None,bmat=None,cont=False,top=None):
    """facade with optional projecting vertical fins (every k cells) and floor bands (every k floors)"""
    f=fp(mat)[1]; z1=walls(m,P,z0,n,mat,cont=cont,top=top)
    if every: p,e,nn,w=cells(P,mat,every,True); boxes(m,np.c_[p+nn*fo/2,np.full(len(p),(z0+z1)/2)],[fw,fo,z1-z0],fmat or mat+'_w',ax=e)
    if band: ring(m,P,-.05,bo,z0+f*np.arange(0,n+1,band)-bh/2,bh,bmat or mat+'_w')
    return z1
# ============================================================ crowns
def glow(m,P,z,h,light,o=-.9):
    """backlit band behind a crown screen, brightest at the bottom"""
    c=light.replace('bk_crown_','')
    for j in range(9): ring(m,P,o-.05,o,z+h*j/9,h/9,f'bk_glow{j}_{c}',bottom=False,top=False)
def crown_screen(m,P,z,r,wm,h=7.,light='bk_crown_warm',fins=1.5,glass='bk_railglass',lit=True):
    """open-topped screen: fins and rails with a lit floor strip washing them from inside"""
    ring(m,P,-.12,.06,z+np.array([0,h*.45,h-.35]),.35,wm,inner=True); Q,e,n,L=edges(P)
    for i in range(len(Q)):
        k=max(1,round(L[i]/fins)); s=np.linspace(0,L[i],k+1)[:-1,None]; p=Q[i]+e[i]*s; boxes(m,np.c_[p+n[i]*.05,np.full(k,z+h/2)],[.13,.45,h],wm,ax=e[i])
    if glass: ring(m,P,-.06,-.05,z+.3,h-.6,glass,bottom=False,top=False)
    if lit: ring(m,P,-.75,-.45,z+.25,.12,light,bottom=False); glow(m,P,z+.4,h*.72,light)
def crown_fins(m,P,z,r,wm,h=10.,every=2.4,light='bk_crown_warm',lean=0.):
    Q,e,n,L=edges(P)
    for i in range(len(Q)):
        k=max(1,round(L[i]/every)); s=(np.arange(k)+.5)[:,None]*L[i]/k; p=Q[i]+e[i]*s; o=np.ones(k); beams(m,np.c_[p+n[i]*.15,o*(z-3)],np.c_[p+n[i]*(.15-lean),o*(z+h)],.32,wm,.7)
    ring(m,P,-.5,-.2,z+.4,.16,light,bottom=False); glow(m,P,z+.5,h*.6,light,-1.3); ring(m,offset(P,-lean*.95),-.3,.1,z+h-.6,.45,wm,inner=True)
def crown_slant(m,P,z,r,wm,h0=3.,h1=16.,light='bk_crown_white',ax=0,step=1.6):
    """parapet screen whose top line rises across the building"""
    Q,e,n,L=edges(P); lo,hi=P[:,ax].min(),P[:,ax].max(); H=lambda p:h0+(h1-h0)*((p[...,ax]-lo)/(hi-lo))**1.4
    for i in range(len(Q)):
        k=max(1,round(L[i]/step)); s=np.linspace(0,L[i],k+1)[:,None]; p=Q[i]+e[i]*s; hh=H(p); o=np.full(k+1,z); beams(m,np.c_[p,o],np.c_[p,o+hh],.14,wm,.4); beams(m,np.c_[p[:-1],o[:-1]+hh[:-1]],np.c_[p[1:],o[1:]+hh[1:]],.35,wm); 
        for t in(.33,.66): beams(m,np.c_[p[:-1],o[:-1]+hh[:-1]*t],np.c_[p[1:],o[1:]+hh[1:]*t],.1,'bk_steel')
        a,b=p[:-1]-n[i]*.1,p[1:]-n[i]*.1; quads(m,np.stack([np.c_[a,o[:-1]],np.c_[b,o[1:]],np.c_[b,o[1:]+hh[1:]],np.c_[a,o[:-1]+hh[:-1]]],1),'bk_railglass')
    ring(m,P,-.8,-.5,z+.3,.12,light,bottom=False); glow(m,P,z+.4,h0+1.5,light,-1.)
def crown_frame(m,P,z,r,wm,h=8.,step=5.,light=None):
    """open concrete frame, one or two storeys of nothing but columns and beams"""
    Q,e,n,L=edges(P); 
    for i in range(len(Q)):
        k=max(1,round(L[i]/step)); s=(np.arange(k))[:,None]*L[i]/k; p=Q[i]+e[i]*s-n[i]*.4; boxes(m,np.c_[p,np.full(k,z+h/2)],[.7,.7,h],wm,ax=e[i])
    ring(m,P,-.95,.12,[z+h-.9],.9,wm,inner=True); ring(m,P,-.7,-.1,[z+h*.5-.2],.4,wm,inner=True)
    if light: ring(m,P,-1.1,-.96,[z+h-1.],.14,light)
def plantbox(m,P,z,h,r,wm,style='office',lit=False):
    """louvred plant room with its own cluttered roof"""
    louvre(m,P,z+.5,h-1.3,'bk_unit_g' if r.random()<.5 else wm,step=.4); ring(m,P,-.3,.06,z-.02,.55,wm); ring(m,P,-.3,.10,z+h-.85,.85,wm); p,e,n,w=cells(P,'of_gridw',1,True); boxes(m,np.c_[p-n*.05,np.full(len(p),z+h/2)],[.25,.3,h],wm,ax=e); q=edges(P); i=int(np.argmax(q[3]*(q[2][:,1]<.1))); bulkhead(m,(*(q[0][i]+q[1][i]*q[3][i]*.3),z+2.6),q[2][i],15,r.random()<.6,16); roof(m,P,z+h,r,wm,style,.5,1.2,cap=12)
def lobby(m,P,r,h=6.,mat='of_lobby',wm=None,edge=0,cols=True):
    """double height entrance storey, set back behind columns"""
    Q=offset(P,-1.6); walls(m,Q,0,1,mat,h=h); wm=wm or mat+'_w'; ring(m,P,-1.8,.05,[h-.5],.55,wm); q,e,n,L=edges(P); E=[]
    for i in range(len(q)):
        k=max(1,round(L[i]/6.)); s=np.arange(k)[:,None]*L[i]/k; p=q[i]+e[i]*s-n[i]*.45; boxes(m,np.c_[p,np.full(k,h/2)],[.8,.8,h],wm,ax=e[i])
    if cols: canopy(m,P,edge,h*.62,3.4,12,r,lamps=2)
    ring(m,Q,.25,.45,[h-.56],.05,'bk_soffit',top=False)
def skylobby(m,P,z,h):
    """recessed lit floor with plants between two bands"""
    Q=offset(P,-1.8); m.cap(P,z,'concrete_dark'); walls(m,Q,z,1,'of_sky',h=h); m.cap(P,z+h,'concrete_dark',True); q,e,n,L=edges(P); r=np.random.default_rng(int(z*10)); ring(m,P,-.05,-.03,z,1.1,'bk_railglass',bottom=False,top=False)
    for i in range(len(q)):
        k=max(1,round(L[i]/7.)); s=np.arange(k)[:,None]*L[i]/k; p=q[i]+e[i]*s-n[i]*.5; boxes(m,np.c_[p,np.full(k,z+h/2)],[.6,.6,h],'metal_dark',ax=e[i])
        for t in np.arange(2.5,L[i]-1.5,4.6): shrub(m,(*(q[i]+e[i]*t-n[i]*.9),z+.1),.6,r.uniform(1.2,2.8),r,26)
    return z+h
def podium_base(m,w,d,n,r,mat='po_glass',fl2=None,wm=None,dens=1.,hole=None,sgn=None):
    """2 to 4 storey base under a tower, returns roof level"""
    P=rect(w,d); f=fp(mat)[1]; h=walls(m,P,0,n,mat); wm=wm or mat+'_w'; ring(m,P,-.1,.18,f*np.arange(1,n+1)-.5,.55,wm); p,e,nn,_=cells(P,mat,3,True); boxes(m,np.c_[p+nn*.12,np.full(len(p),h/2)],[.4,.3,h],wm,ax=e); canopy(m,P,0,f*.78,3.2,w*.36,r,lamps=2)
    if sgn: sign(m,[w*.28,-d/2-.35,h-1.6],(0,-1),w*.22,1.5,sgn)
    roof(m,P,h,r,wm,'mall',1.2,dens,'bk_roofpav' if r.random()<.5 else None,avoid=[hole] if hole else ()); return h
def bb(P,x=0.): lo,hi=P.min(0)-x,P.max(0)+x; return (lo[0],lo[1],hi[0],hi[1])
def out(name,m,kind,hint=None):
    v=np.concatenate(m.V); lo,hi=v.min(0),v.max(0); return dict(name=name,mesh=m,kind=kind,w=float(hi[0]-lo[0]),d=float(hi[1]-lo[1]),h=float(hi[2]))
# ============================================================ offices
def office(i,seed=0):
    r=np.random.default_rng(1000+i+seed*97); m=Mesh(); k=i%16
    if k==0:                                                                  # ribbon slab with a roof sign
        P=rect(46,24); z=podium_base(m,60,38,2,r,'po_glass',hole=bb(P,.5),sgn='bk_sign_white'); z=shell(m,P,z,27,'of_ribbon',band=1,bh=.5,bo=.16); louvre(m,P,z,4.2); z+=4.2; ring(m,P,-.3,.12,z-.3,.9,'of_ribbon_w'); C=rect(20,11); roof(m,P,z+.5,r,'of_ribbon_w','office',.9,1.,avoid=[bb(C)]); plantbox(m,C,z+.5,5.,r,'of_ribbon_w'); roofsign(m,P,z+.5,26,4.2,'bk_sign_red')
        boxes(m,[[-23.2,0,8+27*1.95],[23.2,0,8+27*1.95]],[[.9,5,27*3.9+4],[.9,5,27*3.9+4]],'of_ribbon_w')
    elif k==1:                                                                # notched dark tower, deep piers, lit fin crown
        P=notch(38,38,5,5); lobby(m,P,r,8.); z=shell(m,P,8.,17,'of_gridd',every=2,fw=.4,fo=.55); louvre(m,P,z,4.); z=shell(m,P,z+4,20,'of_gridd',every=2,fw=.4,fo=.55); Q=notch(33,33,5,5); roof(m,P,z,r,'of_gridd_w',avoid=[bb(Q)],cap=8); z2=shell(m,Q,z,4,'of_gridd',every=2,fw=.4,fo=.5); crown_fins(m,Q,z2,r,'of_gridd_w',9,3.2,'bk_crown_warm'); roof(m,Q,z2,r,'of_gridd_w',par=.6,first=('cool','chill')); plantbox(m,rect(12,12),z2,6.5,r,'of_gridd_w'); mast(m,(0,0,z2+6.5),17,arms=3); corners_beacon(m,Q,z2+9)
    elif k==2:                                                                # round-cornered blue glass, glowing screen
        P=rrect(40,40,9,6); lobby(m,P,r,9.,cols=False); canopy(m,rect(40,40),0,6.2,3.5,14,r,lamps=2); z=shell(m,P,9.,20,'of_blue',cont=True,band=1,bh=.16,bo=.12,bmat='metal_dark'); louvre(m,P,z,4.1); z=shell(m,P,z+4.1,12,'of_blue',cont=True,band=1,bh=.16,bo=.12,bmat='metal_dark'); roof(m,P,z,r,'of_blue_w',par=1.,first=('cool','cool','chill')); crown_screen(m,P,z,r,'metal_dark',7.5,'bk_crown_cool',fins=1.6); plantbox(m,rect(16,12),z,5,r,'of_blue_w'); corners_beacon(m,P,z+7.6); bmu(m,offset(P,-1),z,r)
    elif k==3:                                                                # bronze tower with four setbacks and a lantern
        z=podium_base(m,58,56,3,r,'po_warm',hole=(-22,-22,22,22)); w=42.; sx=sy=0.
        for n,dw in((16,5.),(12,5.),(9,6.),(5,8.)):
            P=at(chamfer(w,w,3.2),sx,sy); sx2,sy2=sx+dw*.42,sy+dw*.30; Q=at(chamfer(w-dw,w-dw,3.2),sx2,sy2); z=shell(m,P,z,n,'of_bronze',every=3,fw=.22,fo=.45,fmat='bronze',band=1,bh=.5,bo=.06); ring(m,P,-.2,.5,z-.5,.8,'of_bronze_w'); roof(m,P,z,r,'of_bronze_w',avoid=[bb(Q)],cap=7,capm='bronze'); (ring(m,Q,.06,.16,z+.35,.10,'bk_soffit') if n in(12,5) else None); w-=dw; sx,sy=sx2,sy2
        P=at(chamfer(w,w,3.),sx,sy); m.cap(P,z,'bk_roof_a'); walls(m,at(rect(w-6,w-6),sx,sy),z,1,'of_sky',h=6.8); m.cap(at(rect(w-6,w-6),sx,sy),z+6.8,'bk_roof_a'); crown_slant(m,P,z,r,'bronze',8,17,'bk_crown_warm',1,1.9); plantbox(m,at(rect(w*.5,w*.45),sx+1,sy+2),z+6.8,5,r,'of_bronze_w'); mast(m,(sx+w*.3,sy+w*.32,z+6),21,.3,arms=2); beacon(m,[(sx+w*.4,sy+w/2-.3,z+17.2),(sx-w*.4,sy+w/2-.3,z+17.2)])
    elif k==4:                                                                # two slipped slabs, silver
        a,b=at(rect(54,13),-3,-7.2),at(rect(54,13),3,7.2); L_=rect(46,1.6); walls(m,a,0,1,'of_lobby',h=7); walls(m,b,0,1,'of_lobby',h=7); canopy(m,a,0,5,3.2,16,r,lamps=2); za=shell(m,a,7,30,'of_silver',band=1,bh=.55,bo=.22); zb=shell(m,b,7,35,'of_silver',band=1,bh=.55,bo=.22); walls(m,L_,0,32,'of_night',h=za-3); 
        for q,z in((a,za),(b,zb)): roof(m,q,z,r,'of_silver_w',cap=9,first=('chill','cool'))
        plantbox(m,at(rect(22,8),5,7.2),zb,5,r,'of_silver_w'); sign(m,[-12,-13.95,za-3.2],(0,-1),18,3.2,'bk_sign_white'); boxes(m,[[-30.3,-7.2,za/2],[30.3,7.2,zb/2]],[[.7,13.6,za],[.7,13.6,zb]],'of_panel_w')
    elif k==5:                                                                # tall chamfered curtain wall
        P=chamfer(40,40,6.5); lobby(m,P,r,11.); z=11.
        for n in(14,16,17): z=shell(m,P,z,n,'of_grey',band=1,bh=.12,bo=.10,bmat='metal_dark',every=4,fw=.12,fo=.4,fmat='metal'); louvre(m,P,z,4.2,step=.5); z+=4.2; z=skylobby(m,P,z,5.6) if n==16 else z
        roof(m,P,z,r,'of_grey_w',first=('cool','cool')); crown_screen(m,P,z,r,'metal_dark',11,'bk_crown_white',2.2); plantbox(m,chamfer(20,20,4),z,8,r,'of_grey_w'); corners_beacon(m,P,z+11.1); mast(m,(5,4,z+8),12,arms=3)
    elif k==6:                                                                # slightly tapered, sloping top
        P=rect(40,34); T=P*.82; lobby(m,P,r,9.); z=shell(m,P,9,42,'of_night',top=T,cont=False); 
        for t in np.linspace(0,1,8)[1:-1]: Q=P*(1-.18*t); ring(m,Q,-.1,.22,9+42*4.1*t,.45,'metal_dark')
        c=np.array([[1,1],[-1,1],[-1,-1],[1,-1]]); 
        for f in np.linspace(-.5,.5,9): 
            for s in(-1,1): beams(m,[f*40,s*17.15,9],[f*40*.82,s*17.15*.82,z],.16,'metal',.35)
        roof(m,T,z,r,'of_night_w',first=('cool','chill')); crown_slant(m,T,z,r,'metal_dark',3,19,'bk_crown_white'); plantbox(m,at(rect(11,14),7,0),z,8,r,'of_night_w'); corners_beacon(m,T[[1,2]],z+19.2)
    elif k==7:                                                                # white concrete grid, mid-rise
        P=rect(36,48); lobby(m,P,r,6.,wm='of_gridw_w'); z=shell(m,P,6,21,'of_gridw',every=1,fw=.55,fo=.5,band=1,bh=.5,bo=.42); C=at(rect(16,20),2,6); roof(m,P,z,r,'of_gridw_w',par=1.4,avoid=[bb(C)],dens=1.3); plantbox(m,C,z,5.5,r,'of_gridw_w'); sign(m,[9,-24.6,z-2.2],(0,-1),12,2.6,'bk_sign_amber'); bmu(m,P,z,r)
    elif k==8:                                                                # stone piers, stepped lit crown
        P=notch(36,36,3,3); base=offset(P,.5); walls(m,base,0,2,'st_base'); ring(m,base,-.6,.5,11.2,.7,'of_piers_w'); z=shell(m,P,11.6,26,'of_piers',every=1,fw=.75,fo=.45); ring(m,P,-.3,.7,z-.6,1.2,'of_piers_w'); w=30
        for n in(3,3,2): Q=notch(w,w,3,3); roof(m,P,z,r,'of_piers_w',avoid=[bb(Q)],cap=4); z=shell(m,Q,z,n,'of_piers',every=1,fw=.75,fo=.45); ring(m,Q,-.3,.6,z-.5,1.,'of_piers_w'); [uplight(m,(*(edges(Q)[0][i]+edges(Q)[1][i]*edges(Q)[3][i]/2),z-n*3.9),edges(Q)[2][i],45,20) for i in(0,3,6,9) if n==3 and w>28]; P=Q; w-=6.5
        for s in(-1,1): uplight(m,(s*10,-18,12.1),(0,-1),130,45); uplight(m,(s*18,8*s,12.1),(s,0),130,45)
        roof(m,P,z,r,'of_piers_w',first=('tank',)); crown_frame(m,P,z,r,'of_piers_w',6,2.8,'bk_crown_warm'); mast(m,(0,0,z),16)
    elif k==9:                                                                # curved front, light ribbon windows
        P=bulge(50,27,7,16); lobby(m,P,r,6.,cols=False); canopy(m,at(rect(50,30),0,-1.8),0,4.4,3.,14,r,lamps=2); z=shell(m,P,6,25,'of_ribbon_lt',band=1,bh=.7,bo=.45); C=at(rect(22,12),0,3); roof(m,P,z,r,'of_ribbon_lt_w',par=1.5,avoid=[bb(C)]); plantbox(m,C,z,6,r,'of_ribbon_lt_w'); sign(m,[0,-3.05,z+4.2],(0,-1),17,2.8,'bk_sign_white'); boxes(m,[[25.2,2,z/2+.75]],[.8,22,z+1.5],'of_ribbon_lt_w')
    elif k==10:                                                               # two joined heights
        a,b=at(rect(25,38),-12.5,0),at(rect(23,31),11.5,2); z0=podium_base(m,58,46,2,r,'po_glass',hole=(-25.5,-19.5,23.5,18)); za=shell(m,a,z0,37,'of_green',every=3,fw=.18,fo=.5,fmat='metal_dark',band=1,bh=.45,bo=.06); zb=shell(m,b,z0,24,'of_panel',band=1,bh=.3,bo=.12); roof(m,b,zb,r,'of_panel_w',par=1.2); roof(m,a,za,r,'of_green_w',first=('cool','chill','ahu')); crown_screen(m,a,za,r,'metal_dark',6,'bk_crown_cool',2.,None); plantbox(m,at(rect(11,16),-12.5,3),za,7,r,'of_green_w'); corners_beacon(m,a,za+6.1); screen(m,[11.5,-13.7,zb-17],(0,-1),14,2)
    elif k==11:                                                               # long hexagon, open frame top
        P=hexa(44,32,9); lobby(m,P,r,10.); z=10.
        for n in(18,21): z=shell(m,P,z,n,'of_green',band=1,bh=.14,bo=.14,bmat='metal_dark',every=2,fw=.1,fo=.28,fmat='metal'); louvre(m,P,z,4.); z+=4.
        roof(m,P,z,r,'of_green_w'); crown_frame(m,P,z,r,'metal_dark',12,4.4,'bk_crown_warm'); plantbox(m,hexa(22,16,5),z,9,r,'of_green_w'); corners_beacon(m,P[[0,2,3,5]],z+12.1)
    elif k==12:                                                               # small dark mid-rise between bigger ones
        P=rect(24,26); walls(m,P,0,1,'lo_shop',h=4.6); ring(m,P,-.1,.35,4.4,.5,'of_gridd_w'); canopy(m,P,0,3.6,2.2,9,r); z=shell(m,P,4.8,16,'of_gridd',every=3,fw=.5,fo=.35,band=2,bh=.35,bo=.2); roof(m,P,z,r,'of_gridd_w','old',1.3,1.6,first=('core','tank','cool')); blade(m,[12,-8,20],(1,0),(0,1),1.8,11,'bk_sign_cyan')
    elif k==13:                                                               # long older slab, sign
        P=rect(64,18); lobby(m,P,r,5.4); z=shell(m,P,5.4,20,'of_ribbon_lt',every=5,fw=.6,fo=.4,band=1,bh=.35,bo=.18); a,b=at(rect(9,7),-19,3),at(rect(12,8),16,2); roof(m,P,z,r,'of_ribbon_lt_w','office',1.1,1.5,avoid=[bb(a),bb(b)],cap=34); plantbox(m,a,z,5.5,r,'of_ribbon_lt_w'); plantbox(m,b,z,7,r,'of_ribbon_lt_w'); roofsign(m,P,z,24,3.6,'bk_sign_magenta',lift=2.2); boxes(m,[[-32.4,0,z/2+.5],[32.4,0,z/2+.5]],[.9,18.6,z+1],'of_ribbon_lt_w')
    elif k==14:                                                               # tall dark blade with two vertical light lines
        P=notch(32,42,2.5,2.5); lobby(m,P,r,12.); z=12.
        for n in(19,28): z=shell(m,P,z,n,'of_night',every=2,fw=.16,fo=.6,fmat='metal_dark'); louvre(m,P,z,4.1); z+=4.1; z=skylobby(m,P,z,5.) if n==19 else z
        for s in(-1,1): boxes(m,[s*13.7,-18.6-2.5+.45,(z+12)/2],[.16,.16,z-16],'bk_crown_cool'); boxes(m,[s*13.7,18.6+2.5-.45,(z+12)/2],[.16,.16,z-16],'bk_crown_cool')
        roof(m,P,z,r,'of_night_w',first=('cool','cool')); crown_fins(m,P,z,r,'metal_dark',14,1.9,'bk_crown_cool',1.); plantbox(m,rect(14,20),z,8,r,'of_night_w'); corners_beacon(m,P,z+14.2); mast(m,(0,-4,z+8),15,arms=2)
    else:                                                                     # shifted boxes with planted terraces
        z=6.; P0=rect(34,34); lobby(m,P0,r,6.); mm=['of_bronze','of_grey','of_bronze','of_grey']
        for j,(n,w,d,x,y) in enumerate(((7,38,34,0,0),(8,33,38,3,1),(8,38,32,-2,2),(7,30,30,2,-1))):
            P=at(rect(w,d),x,y); m.cap(P,z,mm[j]+'_w',True); z1=shell(m,P,z,n,mm[j],every=2,fw=.14,fo=.32,fmat='metal_dark',band=1,bh=.4,bo=.08); ring(m,P,-.2,.35,z1-.4,.8,mm[j]+'_w'); ring(m,P,-.2,.35,z-.1,.6,mm[j]+'_w')
            if j<3: nx=[(33,38,3,1),(38,32,-2,2),(30,30,2,-1)][j]; H=bb(at(rect(nx[0],nx[1]),nx[2],nx[3]),.3); roof(m,P,z1+.4,r,mm[j]+'_w','old',1.,avoid=[H],first=('garden',)*3,cap=2,floor='bk_roofpav')
            z=z1+.5
        roof(m,P,z-.1,r,'of_bronze_w','office',1.2,1.3,first=('garden','cool','chill')); plantbox(m,at(rect(12,12),2,-1),z,5,r,'of_grey_w')
    return out(f'office_{k:02d}',m,'office')
# ============================================================ residential towers
UW=dict(B=3.7,W=3.2,S=2.1,X=.9,Y=3.3,T=2.6,D=3.6)                              # unit widths: balcony, window, small window, blank, bay window, stair strip, open loggia
def balconies(m,U,zs,dep,style,r,wm,accent=None,encl=.12,main='re_door',laundry=.22,ac=.35):
    """U list of (point a, point b, normal). One slab per unit and floor, rails, enclosures, clutter"""
    if not U: return
    a=A([u[0] for u in U]); b=A([u[1] for u in U]); n=A([u[2] for u in U]); L=np.linalg.norm(b-a,axis=1); e=(b-a)/L[:,None]; nu,nz=len(U),len(zs); I=np.repeat(np.arange(nu),nz); Z=np.tile(zs,nu); c=(a+b)[I]/2; e=e[I]; n=n[I]; W=L[I]*.94; N=len(I); C=lambda s,o,z:np.c_[c+e*A(s)[:,None]+n*A(o)[:,None],z]; o1=np.ones(N); am=accent or wm
    boxes(m,C(0*o1,o1*dep/2,Z-.07),np.c_[W,o1*dep,o1*.15],wm,ax=e); en=r.random(N)<encl; op=~en
    if en.any():
        f=fp(main)[1]; q=lambda s,o,z:C(s,o,z)[en]; H=f-.16; bw=fp(main)[0]; uv=np.array([[[0,0],[1,0],[1,1],[0,1]]])+np.c_[I[en]*3+90,np.round(Z[en]/f)+1][:,None]; uv=uv*[bw,f]; quads(m,np.stack([q(-W/2,o1*dep,Z),q(W/2,o1*dep,Z),q(W/2,o1*dep,Z+H),q(-W/2,o1*dep,Z+H)],1),main,uv)
        for s in(-1,1): Q=np.stack([q(s*W/2,o1*0,Z),q(s*W/2,o1*dep,Z),q(s*W/2,o1*dep,Z+H),q(s*W/2,o1*0,Z+H)],1); quads(m,Q[:,::-1] if s>0 else Q,wm)
        boxes(m,q(0*o1,o1*dep,Z+.5),np.c_[W[en],np.full(en.sum(),.08),np.full(en.sum(),1.)],am,ax=e[en])
    k=np.where(op)[0]; S=lambda s,o,z:C(s,o,z)[k]; o2=np.ones(len(k)); Wk=W[k]; ek=e[k]; nk=n[k]
    if style=='solid':
        boxes(m,S(0*o1,o1*(dep-.05),Z+.5),np.c_[Wk,o2*.1,o2*1.],am,ax=ek)
        for s in(-1,1): boxes(m,S(s*(W/2-.05),o1*dep/2,Z+.5),np.c_[o2*dep,o2*.09,o2*1.],am,ax=nk)
        beams(m,S(-W/2,o1*(dep-.05),Z+1.07),S(W/2,o1*(dep-.05),Z+1.07),.05,'bk_steel')
    elif style=='glass':
        quads(m,np.stack([S(-W/2,o1*dep,Z+.08),S(W/2,o1*dep,Z+.08),S(W/2,o1*dep,Z+1.05),S(-W/2,o1*dep,Z+1.05)],1),'bk_railglass')
        for s in(-1,1): quads(m,np.stack([S(s*W/2,o1*.05,Z+.08),S(s*W/2,o1*dep,Z+.08),S(s*W/2,o1*dep,Z+1.05),S(s*W/2,o1*.05,Z+1.05)],1),'bk_railglass')
        beams(m,S(-W/2,o1*dep,Z+1.07),S(W/2,o1*dep,Z+1.07),.06,'metal')
    else:                                                                      # bars
        for h in(1.06,.12): beams(m,S(-W/2,o1*(dep-.04),Z+h),S(W/2,o1*(dep-.04),Z+h),.05,'bk_steel')
        for t in np.linspace(-.5,.5,10): p=S(t*W,o1*(dep-.04),Z); d=ek*.014; quads(m,np.stack([np.c_[p[:,:2]-d,p[:,2]],np.c_[p[:,:2]+d,p[:,2]],np.c_[p[:,:2]+d,p[:,2]+1.05],np.c_[p[:,:2]-d,p[:,2]+1.05]],1),'bk_steel')
        for s in(-1,1):
            beams(m,S(s*W/2,o1*0,Z+1.06),S(s*W/2,o1*dep,Z+1.06),.05,'bk_steel')
            for t in(.25,.5,.75): p=S(s*W/2,o1*dep*t,Z); d=nk*.014; quads(m,np.stack([np.c_[p[:,:2]-d,p[:,2]],np.c_[p[:,:2]+d,p[:,2]],np.c_[p[:,:2]+d,p[:,2]+1.05],np.c_[p[:,:2]-d,p[:,2]+1.05]],1),'bk_steel')
    u=r.random(N); s0=r.uniform(-.3,.3,N)
    j=np.where(op&(u<ac))[0]; acs(m,C(np.sign(s0)*(W/2-.6),o1*.32,Z+.42)[j],e[j],n[j])
    j=np.where(op&(u>1-laundry))[0]
    if len(j):
        w=r.uniform(.5,1.6,len(j)); h=r.uniform(.6,1.2,len(j)); p=C(s0*W*.5,o1*(dep-.25),Z+2.3)[j]; d=e[j]*w[:,None]/2; mt=r.integers(7,size=len(j))
        for q in range(7): t=mt==q; quads(m,np.stack([np.c_[p[:,:2]-d,p[:,2]-h],np.c_[p[:,:2]+d,p[:,2]-h],np.c_[p[:,:2]+d,p[:,2]],np.c_[p[:,:2]-d,p[:,2]]],1)[t],f'bk_cloth{q}')
    j=np.where(op&(u>ac)&(u<ac+.10))[0]; boxes(m,C(s0*W,o1*(dep-.3),Z+.45)[j],np.c_[r.uniform(.4,1.2,len(j)),np.full(len(j),.35),r.uniform(.5,1.1,len(j))],r.choice(['bk_leaf_d','bk_tank_wd','bk_unit']),ax=e[j])
    j=np.where(op&(u>.40)&(u<.49))[0]; boxes(m,C(0*o1,o1*dep*.45,Z+fp(main)[1]-.22)[j],[.42,.42,.07],'bk_bulk',ax=e[j])
def acs(m,p,e,n,mat='bk_unit'):
    """split condensers hung on a wall: box, fan, bracket"""
    if len(p)==0: return
    boxes(m,p,[.82,.32,.58],mat,ax=e); a=ngon(8,.22); c=p[:,:2]+n*.165; V=np.concatenate([(c[:,None]+e[:,None]*(a[None,:,:1]-.08)),np.broadcast_to((p[:,2:3]+a[None,:,1]),(len(p),8))[...,None]],-1); m.add(V.reshape(-1,3),(np.arange(len(p))[:,None,None]*8+A([(0,k,k+1) for k in range(1,7)])[None]).reshape(-1,3),'bk_grille'); boxes(m,p-[0,0,.32],[.9,.36,.05],'bk_steel',ax=e)
def resi_body(m,P,z0,n,r,sp):
    """residential shaft. sp: main, small, door materials, pattern for outer edges, balc style ..."""
    main,small,door,stair=sp.get('main','re_white'),sp.get('small','re_small'),sp.get('door','re_door'),sp.get('stair','re_stair'); wm=main+'_w'; f=fp(main)[1]; z1=z0+n*f; Q,e,nn,L=edges(P); zs=z0+np.arange(n)*f; kv=1+int(round(z0/f)); ku=int(abs(P[0,0]*3+z0))%64; BU=[];AC=[];ACe=[];ACn=[]; pat=sp['pat']; dep=sp.get('dep',1.35); wall=lambda a,b,mt:quads(m,[[[*a,z0],[*b,z0],[*b,z1],[*a,z1]]],mt,[[[0,z0],[np.linalg.norm(b-a),z0],[np.linalg.norm(b-a),z1],[0,z1]]])
    for i in range(len(Q)):
        outer=abs((Q[i]+e[i]*L[i]/2)@nn[i]-(Q@nn[i]).max())<.3
        if outer and L[i]>5: pt=pat[i%len(pat)] if isinstance(pat,(list,tuple)) else pat
        elif L[i]>4.6 and abs(nn[i][0])>.5: pt='SXS'
        elif L[i]>=2.4: pt='T' if (not outer and abs(nn[i][1])>.5 and sp.get('strip',True)) else ('S' if L[i]<4 else 'XSX')
        else: pt='X'
        w=sum(UW[c] for c in pt); reps=max(1,round(L[i]/w)); pt=pt*reps; W=A([UW[c] for c in pt]); W=W*L[i]/W.sum(); s=np.r_[0,np.cumsum(W)]
        for j,c in enumerate(pt):
            a,b=Q[i]+e[i]*s[j],Q[i]+e[i]*s[j+1]; mid=(a+b)/2
            if c=='X':
                wall(a,b,wm)
                if r.random()<.55: q=mid+nn[i]*.09; beams(m,[*q,z0],[*q,z1],.13,'bk_pipe' if r.random()<.6 else wm)
            elif c=='Y':
                o=nn[i]*.75; g=.35; a2,b2=a+e[i]*g,b-e[i]*g; wall(a,a2,wm); wall(b2,b,wm); segs(m,a2+o,b2+o,z0,z1,sp.get('bayw',door),1,n,kv,ku); wall(a2,a2+o,wm); wall(b2+o,b2,wm); C=A([a2,a2+o,b2+o,b2]); m.cap(C,z1,wm); m.cap(C,z0,wm,True); k=np.ones(n); boxes(m,np.c_[k[:,None]*(mid+nn[i]*.42),zs-.02],[np.linalg.norm(b2-a2)+.16,.86,.32],wm,ax=e[i])
            else:
                mt=dict(B=door,W=main,S=small,T=stair,D=door)[c]; segs(m,a,b,z0,z1,mt,1,n,kv,ku)
                if c=='B': BU.append((a+e[i]*.05,b-e[i]*.05,nn[i]))
                if c in 'WS' and L[i]>3:
                    k=np.where(r.random(n)<(sp.get('acp',.3) if c=='W' else .5))[0]; side=e[i]*W[j]*(.30 if c=='W' else .24); AC+=[[*(mid+side+nn[i]*.2),z0+q*f+.42] for q in k]; ACe+=[e[i]]*len(k); ACn+=[nn[i]]*len(k)
                if c=='S' and r.random()<.5: q=a+nn[i]*.1; beams(m,[*q,z0],[*q,z1],.12,'bk_pipe')
            ku+=1
    if AC: acs(m,A(AC),A(ACe),A(ACn))
    if sp.get('band',True): ring(m,P,-.05,sp.get('bo',.09),zs-.10,.2,sp.get('bandm',wm),)
    balconies(m,BU,zs[sp.get('bfrom',0):],dep,sp.get('style','solid'),r,wm,sp.get('accent'),sp.get('encl',.12),door,sp.get('laundry',.2),sp.get('acb',.35)); return z1
def resi_top(m,P,z,r,wm,cores,h=5.5,frame=None,sgn=None,beac=False,tanks=2,dens=1.1,floor=None):
    """parapet, stair and lift heads, tanks on top of them, optional frame"""
    av=[]; hh=[]
    for j,(x,y,w,d) in enumerate(cores):
        C=at(rect(w,d),x,y); H=h*(1 if j==0 else r.uniform(.65,.95)); av.append(bb(C)); boxes(m,[x,y,z+H/2],[w,d,H],wm,bottom=False); ring(m,C,-.2,.35,[z+H-.2],.25,wm); m.cap(C,z+H,'bk_roof_b'); hh.append(z+H); boxes(m,[[x-w/4,y-d/2-.03,z+1.05]],[1.,.08,2.1],'bk_door'); boxes(m,[[x+w/5,y-d/2-.03,z+H*.62]],[w*.3,.06,H*.3],'bk_grille'); (bulkhead(m,(x-w/4,y-d/2,z+2.5),(0,-1),r.uniform(9,15),r.random()<.4) if j<2 else None); ladder(m,[x+w/2,y,z],(1,0),H+.8)
        for t in range(tanks if j==0 else 1): tk,a,b=(it_tank(r) if r.random()<.55 else it_drums(r)); s=min(1,(d-.4)/b,(w/tanks-.2)/a); m.merge(tk,xform((x+(t-(tanks-1)/2)*w/tanks,y,z+H),s=s))
        rail(m,C,z+H,h=.95,o=-.1)
        if j==0: q=it_ant(r,r.uniform(5,9)); m.merge(q[0],xform((x+w*.42,y+d*.35,z+H)))
    roof(m,P,z,r,wm,'resi',1.25,dens,floor or r.choice(['bk_roof_g','bk_roof_r','bk_roof_b','bk_roof_a','bk_roofpav']),avoid=av,cap=44)
    if frame: crown_frame(m,P,z,r,wm,frame,5.4)
    if beac: corners_beacon(m,at(rect(cores[0][2],cores[0][3]),*cores[0][:2]),hh[0]+1.)
    if sgn: roofsign(m,P,z,min(16,(P[:,0].max()-P[:,0].min())*.5),2.6,sgn)
    return max(hh)
def resi_base(m,P,r,wm,w=None,d=None,shops=True,h=4.4,n=1):
    """street level: shop row or a two storey podium with garden deck"""
    if w:
        Q=rect(w,d); walls(m,Q,0,n,'lo_shop',h=n*h); ring(m,Q,-.1,.7,[h*k-.55 for k in range(1,n+1)],.3,wm); p,e,nn,_=cells(Q,'lo_shop',2,True); boxes(m,np.c_[p+nn*.08,np.full(len(p),n*h/2)],[.5,.3,n*h],wm,ax=e); H=bb(P,.5); roof(m,Q,n*h,r,wm,'old',1.1,.7,'bk_roofpav',avoid=[H],first=('garden',)*8,cap=16); awnings(m,Q,h,r); return n*h
    walls(m,P,0,1,'lo_shop' if shops else 'of_lobby',h=h); ring(m,P,-.1,.8,[h-.35],.35,wm); awnings(m,P,h,r); return h
def awnings(m,P,h,r,p_=.45,signs=.4):
    p,e,n,w=cells(P,'lo_shop')
    for i in range(len(p)):
        W=w[i]*.92; a,b=p[i]-e[i]*W/2,p[i]+e[i]*W/2; u=r.random()
        if u<p_: o=r.uniform(.9,1.6); z=h*.74; mt=r.choice(['bk_awn_r','bk_awn_g','bk_awn_w','bk_awn_b','bk_corr']); c=lambda q,t,zz:[*(q+n[i]*t),zz]; quads(m,[[c(a,o,z-.55),c(b,o,z-.55),c(b,.05,z),c(a,.05,z)],[c(a,o,z-.8),c(b,o,z-.8),c(b,o,z-.55),c(a,o,z-.55)]],mt)
        if r.random()<signs: sign(m,[*(p[i]+n[i]*.32),h*.86],n[i],W*r.uniform(.6,1.),.62,r.choice(['bk_sbox_white','bk_sbox_amber','bk_sbox_red','bk_sign_white','bk_sbox_cyan','bk_sign_amber','bk_sbox_magenta']),depth=.2)
def resi(i,seed=0):
    r=np.random.default_rng(3000+i+seed*97); m=Mesh(); k=i%16; X=lambda **q:q
    if k==0:   # cruciform white, solid balconies
        P=notch(30,30,8.5,8.5); sp=X(main='re_white',pat='SBBS',style='solid',accent='re_white_w'); z=resi_base(m,P,r,'re_white_w',42,40,n=2); z=resi_body(m,P,z,38,r,sp); resi_top(m,P,z,r,'re_white_w',[(0,0,9,7),(0,9.5,5,4)],6)
    elif k==1: # H plan rose, bars
        P=comb(40,19,[0],7,5.5); sp=X(main='re_rose',small='re_small',pat='WBBW',style='bars',encl=.22); z=resi_base(m,P,r,'re_rose_w'); z=resi_body(m,P,z,32,r,sp); resi_top(m,P,z,r,'re_rose_w',[(-10,0,7,6),(10,0,7,6)],5,frame=7)
    elif k==2: # long slab with three wells, cream
        P=comb(62,17,[-16,0,16],5,4.8); sp=X(main='re_cream',pat='BWB',style='solid',accent='re_brown_w',encl=.25,acp=.4); z=resi_base(m,P,r,'re_cream_w'); z=resi_body(m,P,z,24,r,sp); resi_top(m,P,z,r,'re_cream_w',[(-16,0,6,5),(0,0,8,6),(16,0,6,5)],5)
    elif k==3: # slim dark glass tower, tall
        P=notch(27,27,4,4); sp=X(main='re_dark',small='re_smalld',door='re_doord',pat='WBBW',style='glass',encl=0.,laundry=.03,acb=.1,acp=.05,dep=1.7,strip=False); lobby(m,P,r,7.,wm='re_dark_w'); z=resi_body(m,P,7,27,r,sp); louvre(m,P,z,3.4); z=resi_body(m,P,z+3.4,21,r,sp); t=resi_top(m,P,z,r,'re_dark_w',[(0,0,10,9)],7); crown_screen(m,P,z,r,'metal_dark',5,'bk_crown_warm',1.5,None); beacon(m,[(4,4,t+.5),(-4,-4,t+.5)])
    elif k==4: # brown brick point block, bay windows
        P=notch(25,23,3.5,5.5); sp=X(main='re_brown',small='re_smalld',door='re_doord',pat='YBY',style='bars',bayw='re_brown'); z=resi_base(m,P,r,'re_brown_w'); z=resi_body(m,P,z,27,r,sp); resi_top(m,P,z,r,'re_brown_w',[(0,0,8,8)],6,frame=5)
    elif k==5: # comb estate block, dense, old and enclosed
        P=comb(50,20,[-12.5,12.5],6,6); sp=X(main='re_teal',pat='SBWB',style='solid',encl=.5,laundry=.4,acp=.55,accent='re_white_w'); z=resi_base(m,P,r,'re_teal_w'); z=resi_body(m,P,z,20,r,sp); resi_top(m,P,z,r,'re_teal_w',[(-12.5,0,7,7),(12.5,0,7,7),(0,2,5,5)],5,dens=1.4)
    elif k==6: # tall twin core slab, grey, frame crown
        P=comb(48,20,[-8,8],4.6,5.6); sp=X(main='re_grey',small='re_small',pat='BWWB',style='glass',encl=.08); z=resi_base(m,P,r,'re_grey_w',64,42,n=2); z=resi_body(m,P,z,47,r,sp); t=resi_top(m,P,z,r,'re_grey_w',[(-8,0,8,8),(8,0,8,8)],7,frame=10); beacon(m,[(-23,-9,z+10),(23,-9,z+10),(-23,9,z+10),(23,9,z+10)])
    elif k==7: # exposed concrete frame, deep wrap balconies, Latin
        P=rect(28,18); sp=X(main='re_dark',small='re_smalld',door='re_doord',pat='D',band=False,strip=False,acp=.1); wm='concrete'; lobby(m,offset(P,1.8),r,5.,wm='concrete'); z=5; nf=19; f=3.1
        z1=z; zz=z+np.arange(nf+1)*f; z1=walls(m,P,z,nf,'re_dark'); ring(m,P,-.1,2.,zz-.2,.24,'re_grey_w'); O=offset(P,1.92); ring(m,O,-.03,0,zz[:-1]+.12,.92,'bk_railglass',bottom=False,top=False); ring(m,O,-.05,.02,zz[:-1]+1.05,.05,'metal'); q,e,nn,L=edges(offset(P,1.75))
        for a in range(4): s=np.linspace(0,L[a],5 if a%2==0 else 4)[:-1,None]; p=q[a]+e[a]*s; boxes(m,np.c_[p,np.full(len(p),(z+z1)/2)],[.55,.55,z1-z],'re_grey_w',ax=e[a])
        p,e,nn,w=cells(P,'re_dark'); I=np.where(r.random((len(p),nf))<.10); 
        for a,b in zip(*I): shrub(m,[*(p[a]+nn[a]*1.55),z+b*f+.1],.5,r.uniform(.7,1.5),r,16)
        I=np.where(r.random((len(p),nf))<.10); boxes(m,np.c_[p[I[0]]+nn[I[0]]*1.,z+I[1]*f+2.78],[.4,.4,.06],'bk_bulk'); resi_top(m,offset(P,1.95),z1,r,'re_grey_w',[(0,2,9,7)],5.5)
    elif k==8: # cruciform rose very tall, two tone
        P=notch(33,33,10,10); sp=X(main='re_cream',pat='SBBS',style='glass',encl=.1,accent='re_brown_w'); z=resi_base(m,P,r,'re_cream_w',46,46,n=3,h=4.6); z=resi_body(m,P,z,20,r,sp); ring(m,P,-.1,.5,z-.2,.5,'re_brown_w'); sp['main']='re_brown'; sp['bandm']='re_cream_w'; z=resi_body(m,P,z+.3,24,r,sp); t=resi_top(m,P,z,r,'re_cream_w',[(0,0,11,11)],8,frame=6); corners_beacon(m,P,z+6.2)
    elif k==9: # thin infill tower on a tiny lot
        P=rect(14,17); sp=X(main='re_grey',small='re_smalld',pat=['BB','SXS','WW','SXS'],style='bars',encl=.3,laundry=.35,acp=.5); z=resi_base(m,P,r,'re_grey_w'); z=resi_body(m,P,z,17,r,sp); resi_top(m,P,z,r,'re_grey_w',[(2,3,6,6)],5,tanks=1); blade(m,[-7,-5,14],(-1,0),(0,1),1.3,7.8,'bk_sign_red')
    elif k==10: # T shaped slab, stepped top
        P=comb(44,18,[0],5,5); a=at(rect(18.5,18),-12.75,0); sp=X(main='re_white',pat='BWWB',style='solid',accent='re_teal_w'); z=resi_base(m,P,r,'re_white_w'); z=resi_body(m,P,z,28,r,sp); roof(m,P,z,r,'re_white_w','resi',avoid=[bb(a)],cap=14,floor='bk_roof_g'); z2=resi_body(m,a,z,6,r,sp); resi_top(m,a,z2,r,'re_white_w',[(0-12.75,2,8,7)],6)
    elif k==11: # stepped wedge terraces
        z=resi_base(m,rect(40,24),r,'re_rose_w'); sp=X(main='re_rose',pat='BWB',style='glass',encl=.05,laundry=.1); hs=[14,5,4]; w=40; x=0
        for j,n in enumerate(hs):
            P=at(rect(w,24-3*j),x,1.5*j); z=resi_body(m,P,z,n,r,sp)
            if j<2: Q=at(rect(w-11,24-3*(j+1)),x-5.5,1.5*(j+1)); roof(m,P,z,r,'re_rose_w','old',1.1,avoid=[bb(Q)],first=('garden','garden','laundry'),cap=5,floor='bk_roofpav'); w-=11; x-=5.5
        resi_top(m,P,z,r,'re_rose_w',[(x,5,7,6)],5)
    elif k==12: # tallest residential, notched and slim
        P=comb(34,24,[0],6,6); sp=X(main='re_grey',door='re_doord',small='re_smalld',pat='BWB',style='glass',encl=.0,laundry=.04,acb=.12,acp=.1,dep=1.6); lobby(m,P,r,8.,wm='re_grey_w'); z=8.
        for n in(25,24): z=resi_body(m,P,z,n,r,sp); louvre(m,P,z,3.2); z+=3.2
        t=resi_top(m,P,z,r,'re_grey_w',[(0,0,14,10)],9); crown_slant(m,P,z,r,'metal_dark',4,11,'bk_crown_warm'); beacon(m,[(-6,-4,t+.2),(6,4,t+.2),(16.6,11.6,z+11),(16.6,-11.6,z+11)])
    elif k==13: # estate slab with outside corridors on the back, 1970s
        P=rect(56,12); wm='re_cream_w'; z=resi_base(m,P,r,wm); sp=X(main='re_cream',small='re_small',pat=['SBS','SXS','SW','SXS'],style='solid',encl=.38,laundry=.5,acp=.5,accent='re_teal_w'); z0=z; z=resi_body(m,P,z,15,r,sp); zs=z0+np.arange(15)*2.95; boxes(m,np.c_[np.zeros(15),np.full(15,6.8),zs-.08],[56,1.7,.16],wm); boxes(m,np.c_[np.zeros(15),np.full(15,7.6),zs+.5],[56,.1,1.],'re_teal_w'); x=np.arange(-26,27,6.5); G=A([(a,6.8,b+2.62) for a in x for b in zs]); boxes(m,G,[.9,.12,.06],'bk_bulk_w'); boxes(m,[[-29.8,2,z/2+1.5],[29.8,2,z/2+1.5]],[3.6,7,z+3],wm); quads(m,[[[-31.62,4,3],[-31.62,1,3],[-31.62,1,z],[-31.62,4,z]],[[31.62,1,3],[31.62,4,3],[31.62,4,z],[31.62,1,z]]],'re_stair',[[[0,2.95],[2.6,2.95],[2.6,2.95*16],[0,2.95*16]]]*2); m.cap(at(rect(3.6,7),-29.8,2),z+3.02,'bk_roof_b'); m.cap(at(rect(3.6,7),29.8,2),z+3.02,'bk_roof_b'); resi_top(m,P,z,r,wm,[(-8,1,8,5),(17,1,6,5)],4.5,dens=1.4)
    elif k==14: # cluster of two towers on one deck
        z0=resi_base(m,rect(70,30),r,'re_brown_w',76,38,n=2); sp=X(main='re_brown',small='re_smalld',door='re_door',pat='SBS',style='bars',encl=.15,acp=.35)
        for x,n in((-20,31),(20,26)): P=at(notch(23,21,5.5,5.5),x,0); z=resi_body(m,P,z0,n,r,sp); resi_top(m,P,z,r,'re_brown_w',[(x,0,8,7)],6)
        boxes(m,[-2,-9,z0+.06],[9,5,.12],'bk_roofpav'); boxes(m,[-2,-9,z0+.14],[7.6,3.6,.05],'bk_pool')
    else:      # yellowed mid-rise with projecting bays and sign
        P=rect(30,20); sp=X(main='re_teal',small='re_small',pat=['YXYXY','WSW','YWY','WSW'],bayw='re_teal',style='bars',acp=.6); z=resi_base(m,P,r,'re_teal_w'); z=resi_body(m,P,z,16,r,sp); resi_top(m,P,z,r,'re_teal_w',[(-4,2,8,6)],5,sgn='bk_sign_amber',dens=1.5)
    return out(f'resi_{k:02d}',m,'resi')
# ============================================================ old masonry
def cornice(m,P,z,s,wm,dent=True):
    """stepped cornice with brackets, top at z+1.05*s"""
    for o,q,h in((.14,0,.22),(.30,.20,.20),(.62,.62,.18),(.82,.78,.27)): ring(m,P,-.1,o*s,z+q*s,h*s,wm)
    if dent:
        Q,e,n,L=edges(P)
        for i in range(len(Q)):
            k=int(L[i]/(.85*s)); 
            if k>1: t=(np.arange(k)+.5)[:,None]*L[i]/k; p=Q[i]+e[i]*t+n[i]*.36*s; boxes(m,np.c_[p,np.full(k,z+.50*s)],[.26*s,.44*s,.26*s],wm,ax=e[i])
def balustrade(m,P,z,wm,h=1.05):
    ring(m,P,-.35,.05,[z,z+h-.2],.2,wm,inner=True); Q,e,n,L=edges(P)
    for i in range(len(Q)):
        k=max(2,int(L[i]/.55)); t=np.linspace(0,L[i],k+1)[:,None]; big=np.arange(k+1)%8==0; p=Q[i]+e[i]*t-n[i]*.15; boxes(m,np.c_[p,np.full(k+1,z+h/2)],np.c_[np.where(big,.55,.2),np.where(big,.5,.2),np.where(big,h+.25,h-.3)],wm,ax=e[i],bottom=False)
def masonry(m,P,z,n,mat,wm=None,pil=2,pw=.7,po=.28,sills=True,heads=True,course=0):
    """window wall with pilasters, sills, lintels and string courses"""
    wm=wm or mat+'_w'; f=fp(mat)[1]; q=MT.REG[mat]['p']; z1=walls(m,P,z,n,mat); zs=z+np.arange(n)*f
    if pil: p,e,nn,w=cells(P,mat,pil,True); boxes(m,np.c_[p+nn*po/2,np.full(len(p),(z+z1)/2)],[pw,po,z1-z],wm,ax=e); boxes(m,np.c_[p+nn*(po*.7),np.full(len(p),z1-.45)],[pw*1.35,po*1.8,.5],wm,ax=e); boxes(m,np.c_[p+nn*(po*.7),np.full(len(p),z+.3)],[pw*1.25,po*1.6,.6],wm,ax=e)
    p,e,nn,w=cells(P,mat); K=len(p)
    if K and (sills or heads):
        rep=lambda o,dz:np.c_[np.repeat(p+nn*o,n,0),np.tile(zs+dz,K)]; E=np.repeat(e,n,0); W=np.repeat(w,n)*q[2]
        if sills: boxes(m,rep(.10,f*q[4]-.09),np.c_[W+.34,np.full(K*n,.32),np.full(K*n,.17)],wm,ax=E)
        if heads: boxes(m,rep(.06,f*(q[4]+q[3])+.17),np.c_[W+.42,np.full(K*n,.22),np.full(K*n,.30)],wm,ax=E,bottom=False); boxes(m,rep(.11,f*(q[4]+q[3])+.20),np.c_[np.full(K*n,.28),np.full(K*n,.30),np.full(K*n,.44)],wm,ax=E,bottom=False)
    if course: ring(m,P,-.1,.18,zs[::course]-.14,.28,wm)
    return z1
def fire_stair(m,a,e,n,z0,k,fh,L=3.4,w=1.):
    """steel escape stair on a wall: platforms, rails, flights. a = wall point below its middle"""
    a=A(a,float); C=lambda s,o,z:np.r_[a+e*s+n*o,z]; mt='bk_steel'
    for i in range(k):
        z=z0+i*fh; boxes(m,[C(0,w/2+.05,z)],[L,w,.07],mt,ax=e); f=[C(-L/2,.05,z),C(-L/2,w,z),C(L/2,w,z),C(L/2,.05,z)]
        for h in(.55,1.05): beams(m,[q+[0,0,h] for q in f[:-1]],[q+[0,0,h] for q in f[1:]],.04,mt)
        beams(m,[C(s,w,z) for s in np.linspace(-L/2,L/2,5)],[C(s,w,z+1.05) for s in np.linspace(-L/2,L/2,5)],.035,mt); beams(m,[C(-L/2+.2,w*.95,z),C(L/2-.2,w*.95,z)],[C(-L/2+.2,.02,z-.8),C(L/2-.2,.02,z-.8)],.05,mt)
        if i<k-1:
            s=1 if i%2 else -1; p0,p1=C(s*L*.38,w*.32,z),C(-s*L*.30,w*.32,z+fh)
            for o in(-.28,.28): beams(m,[p0+[*(n*o),0]],[p1+[*(n*o),0]],.05,mt,.16)
            t=np.linspace(.05,.95,11)[:,None]; boxes(m,p0+(p1-p0)*t,[.22,.56,.03],mt,ax=e); beams(m,[p0+[*(n*.28),.95]],[p1+[*(n*.28),.95]],.04,mt)
    beams(m,[C(-L/2+.3,w*.6,z0-3.2),C(-L/2+.7,w*.6,z0-3.2)],[C(-L/2+.3,w*.6,z0),C(-L/2+.7,w*.6,z0)],.04,mt); t=np.arange(-3.1,0,.32); beams(m,[C(-L/2+.3,w*.6,z0+q) for q in t],[C(-L/2+.7,w*.6,z0+q) for q in t],.03,mt)
def turret(m,x,y,R,z0,z1,mat,r,cap='dome',k=8):
    wm=mat+'_w'; P=at(ngon(k,R,np.pi/k),x,y); f=fp(mat)[1]; n=max(1,round((z1-z0)/f)); walls(m,P,z0,n,mat,h=z1-z0,cont=True); ring(m,P,-.1,.3,z0+(z1-z0)*np.arange(1,n)/n-.15,.3,wm); cornice(m,P,z1,.7,wm,False); z=z1+.75
    if cap=='dome': a=np.linspace(0,np.pi/2,7); m.lathe(np.c_[R*1.02*np.cos(a)+.05,R*1.15*np.sin(a)],'bk_tile_dk',16,(x,y,z)); q=ngon(k,1); t=np.linspace(0,np.pi/2,6); [m.tube(np.c_[x+q[i,0]*R*1.04*np.cos(t),y+q[i,1]*R*1.04*np.cos(t),z+R*1.17*np.sin(t)],.09,'bk_steel',5) for i in range(k)]; zt=z+R*1.15
    elif cap=='lantern': Q=at(ngon(k,R*.72,np.pi/k),x,y); m.cap(P,z,'bk_roof_a'); boxes(m,np.c_[Q,np.full(k,z+1.4)],[.35,.35,2.8],wm); m.lathe([(R*.4,0),(R*.4,2.7)],'bk_corridor',12,(x,y,z)); m.lathe([(R*.98,0),(R*.98,.35),(R*.6,.9),(R*.18,2.4),(.05,3.2)],'bk_tile_dk',k,(x,y,z+2.8)); zt=z+6
    else: m.lathe([(R*1.1,0),(R*.62,R*.9),(R*.2,R*2.1),(.04,R*2.9)],'bk_tile_dk',k,(x,y,z),smooth=False); zt=z+R*2.9
    m.lathe([(.10,0),(.05,.7),(.17,.95),(.04,1.2),(.02,2.6)],'metal_dark',8,(x,y,zt-.1))
def mansard(m,P,z,h,inn,mat,wm,r,lit=.5):
    """steep tiled roof with dormers, flat deck on top. returns deck polygon and height"""
    Q=offset(P,-inn); m.loft([np.c_[P,np.full(len(P),z)],np.c_[Q,np.full(len(P),z+h)]],mat); ring(m,Q,-.2,.2,z+h-.1,.3,'metal_dark'); E,e,n,L=edges(P)
    for i in range(len(P)):
        if L[i]<7: continue
        k=int((L[i]-2*inn)/3.4); t=(np.arange(k)+.5)*(L[i]-2*inn)/max(k,1)+inn
        for s in t: c=E[i]+e[i]*s-n[i]*(inn*.45); boxes(m,[*c,z+1.15],[1.5,inn*.9,2.1],wm,ax=e[i],bottom=False); g=c+n[i]*(inn*.45+.02); boxes(m,[*g,z+1.15],[.95,.05,1.45],'bk_corridor' if r.random()<lit else 'bk_grille',ax=e[i]); boxes(m,[[*(g+n[i]*.03),z+1.15]],[.06,.05,1.45],'bk_unit',ax=e[i]); a,b=c-e[i]*.95,c+e[i]*.95; o=n[i]*(inn*.45+.2); w=n[i]*(-inn*.45); C=lambda p,q:[*p,q]; slabq(m,C(a+o,z+2.2),C(c+o,z+2.75),C(c+w,z+2.75),C(a+w,z+2.2),.08,mat); slabq(m,C(c+o,z+2.75),C(b+o,z+2.2),C(b+w,z+2.2),C(c+w,z+2.75),.08,mat); m.add([C(a+o*.8,z+2.15),C(b+o*.8,z+2.15),C(c+o*.8,z+2.7)],[(0,1,2)],wm)
    return Q,z+h
def ups(m,P,z,r,every=3,mx=8,power=95,rng=32):
    p,e,n,w=cells(P,'st_lime',1,True); I=np.arange(1,len(p),every); I=I if len(I)<=mx else r.permutation(I)[:mx]
    for i in I: uplight(m,(*p[i],z),n[i],power,rng)
def stone(i,seed=0):
    r=np.random.default_rng(5000+i+seed*97); m=Mesh(); k=i%10
    def base(P,mat='st_base',n=1,edge=0,can=True): wm=mat+'_w'; z=masonry(m,P,0,n,mat,pil=1,pw=.95,po=.4,sills=False,heads=False); cornice(m,P,z-.1,.75,wm); (canopy(m,P,edge,4.,2.4,6,r) if can else None); return z+.7
    if k==0:   # limestone block, attic storey, balustrade
        P=notch(34,26,1.2,1.2); z=base(P); z0=z; z=masonry(m,P,z,7,'st_lime',course=3); cornice(m,P,z,1.5,'st_lime_w'); ups(m,P,z0,r,3,7); z+=1.5; Q=offset(P,-2.2); balustrade(m,P,z,'st_lime_w'); m.cap(P,z,'bk_roof_b'); z=masonry(m,Q,z,2,'st_lime',pil=2); cornice(m,Q,z,.8,'st_lime_w'); roof(m,Q,z+.8,r,'st_lime_w','stone',.9,1.3,first=('tank','core'))
    elif k==1: # sand corner building with a domed turret
        P=A([[-15,-11],[11,-11],[15,-7],[15,15],[-15,15]],float); P=P-(P.min(0)+P.max(0))/2; z=base(P); z0=z; z=masonry(m,P,z,6,'st_sand',course=2); cornice(m,P,z,1.3,'st_sand_w'); ups(m,P,z0,r,3,6); z+=1.3; D,zz=mansard(m,offset(P,-.5),z,4.4,2.2,'bk_tile_dk','st_sand_w',r); roof(m,D,zz,r,'bk_roof_b','stone',.5,1.2); c=(P[1]+P[2])/2; turret(m,c[0]-1.2,c[1]+1.2,3.4,5.5,z+3.5,'st_sand',r,'dome'); m.light([c[0]+3.,c[1]-3.,z+1],(1,.55,.23),90,.12,d=(-.4,.4,1),cone=60,rng=24)
    elif k==2: # tall stepped masonry tower
        P=chamfer(34,30,2.5); z=base(P,n=2); z0=z; z=masonry(m,P,z,9,'st_grey',course=4); cornice(m,P,z,1.2,'st_grey_w'); ups(m,P,z0,r,4,4,120,40); z+=1.2; zz=z
        for j,(w,d,n) in enumerate(((25,22,5),(17,15,3))): Q=chamfer(w,d,2.); m.cap(P,z,'bk_roof_b'); balustrade(m,P,z,'st_grey_w'); scatter(m,P,z,r,'stone',.8,'st_grey_w',avoid=[bb(Q)],cap=8); z=masonry(m,Q,z,n,'st_grey',pil=1); cornice(m,Q,z,1.,'st_grey_w'); z+=1.; P=Q
        ups(m,chamfer(25,22,2.),zz,r,3,4,85); roof(m,P,z,r,'st_grey_w','stone',.9,first=('tank',)); C=chamfer(8,7,1.4); walls(m,C,z,1,'st_grey',h=5); cornice(m,C,z+5,.7,'st_grey_w'); m.loft([np.c_[C,np.full(8,z+5.7)],np.c_[C*.5,np.full(8,z+8.4)],np.c_[C*.42,np.full(8,z+9.6)]],'bk_tile_dk',capmat='bk_tile_dk'); mast(m,(0,0,z+9.5),8,.2,beac=False)
    elif k==3: # brick warehouse block with escapes
        P=rect(30,22); z=base(P,'st_based',can=False); z0=z; z=masonry(m,P,z,6,'st_brick',pil=3,course=0); cornice(m,P,z,1.1,'st_umber_w'); z+=1.1; roof(m,P,z,r,'st_brick_w','old',1.,1.6,first=('tank','core','tank','sky')); 
        for x in(-8,7): fire_stair(m,(x,-11),np.array([1.,0]),np.array([0,-1.]),z0+.6,6,3.6)
        fire_stair(m,(15,2),np.array([0,1.]),np.array([1.,0]),z0+.6,6,3.6); awnings(m,P,5.4,r,.5,.5); ups(m,P,z0,r,5,3,60)
    elif k==4: # umber apartment house, setbacks, tanks
        P=ell(32,28,15,13); z=base(P,'st_based'); z0=z; z=masonry(m,P,z,9,'st_umber',pil=0,course=3); cornice(m,P,z,1.,'st_umber_w'); z+=1.; Q=offset(P,-2.4); m.cap(P,z,'bk_roof_r'); balustrade(m,P,z,'st_umber_w'); ups(m,Q,z,r,4,5,60,22); z=masonry(m,Q,z,3,'st_umber',pil=2); cornice(m,Q,z,.8,'st_umber_w'); roof(m,Q,z+.8,r,'st_umber_w','stone',1.,1.5,first=('tank','core','tank')); fire_stair(m,(-1,2.),np.array([0,1.]),np.array([1.,0]),z0+.5,9,3.7)
    elif k==5: # lime mansard, long
        P=notch(46,18,2.2,1.); z=base(P); z0=z; z=masonry(m,P,z,4,'st_lime',pil=2,pw=.6,course=1); cornice(m,P,z,1.3,'st_lime_w'); ups(m,P,z0,r,3,9,80,26); z+=1.3; D,zz=mansard(m,P,z,5.,2.6,'bk_tile_dk','st_lime_w',r,.55); roof(m,D,zz,r,'st_lime_w','stone',.5,1.3); p=np.array([[-14,1],[-5,2],[6,1],[15,2]]); boxes(m,np.c_[p,np.full(4,zz+1.3)],[2.2,1.1,3.2],'st_brick_w'); boxes(m,[[q[0]+s,q[1],zz+3.1] for q in p for s in(-.7,0,.7)],[.34,.34,.6],'bk_tile_red')
    elif k==6: # grey bank-like hall with columns, roof pavilion
        P=rect(30,30); z=1.4; m.prism(offset(P,1.),0,z,'st_base_w','st_base_w'); W=offset(P,-2.2); walls(m,W,z,2,'st_base'); H=z+11.2; q,e,n,L=edges(P)
        for a in range(4): 
            for t in np.linspace(1.1,L[a]-1.1,8)[:-1]: c=q[a]+e[a]*t-n[a]*1.; m.lathe([(.85,0),(.85,.3),(.68,.5),(.60,9.6),(.8,9.9),(.95,10.2)],'st_lime_w',14,(*c,z)); boxes(m,[*c,z+10.5],[2.,2.,.6],'st_lime_w')
        m.prism(offset(P,0),H-.4,H+1.8,'st_lime_w','bk_roof_b',bottom=True); cornice(m,P,H+1.7,1.3,'st_lime_w'); z=H+3; ups(m,offset(P,-1.4),1.5,r,3,6,60,20); Q=offset(P,-3); balustrade(m,P,z,'st_lime_w'); m.cap(P,z,'bk_roof_b'); z=masonry(m,Q,z,5,'st_grey',pil=1); cornice(m,Q,z,1.1,'st_grey_w'); roof(m,Q,z+1.1,r,'st_grey_w','stone',.9,1.3,first=('tank','sky','sky'))
    elif k==7: # slim ochre infill with four corner turrets
        P=rect(20,24); z=base(P,'st_base'); z0=z; z=masonry(m,P,z,10,'st_sand',pil=1,pw=.5,course=5); cornice(m,P,z,1.3,'st_sand_w'); ups(m,P,z0,r,4,4,110,38); z+=1.3; roof(m,P,z,r,'st_sand_w','stone',1.,1.,first=('tank','core')); [turret(m,x*8.4,-10.4,2.3,z-9,z+2.2,'st_sand',r,c,8) for x,c in((-1,'dome'),(1,'dome'))]; boxes(m,[0,0,z+2.5],[9,10,5],'st_sand_w',top='bk_roof_a')
        for s in(-1,1): m.light([s*6,-12.8,z+.4],(1,.55,.23),80,.12,d=(0,.2,1),cone=60,rng=20)
    elif k==8: # brick with light court, U plan
        P=comb(36,24,[0],9,12,back=False); z=base(P,'st_based',can=False); z0=z; z=masonry(m,P,z,8,'st_brick',pil=0,course=4); cornice(m,P,z,1.2,'st_lime_w'); z+=1.2; roof(m,P,z,r,'st_brick_w','old',1.1,1.5,first=('tank','core','drums')); fire_stair(m,(-4.5,-6.),np.array([0,1.]),np.array([1.,0]),z0+.5,8,3.6,3.); ups(m,P,z0,r,4,4,80); blade(m,[18,-7,15],(1,0),(0,1),1.4,9.8,'bk_sign_amber')
    else:      # tall grey-lime tower with pyramid roof
        P=notch(28,28,2,2); z=base(P,n=2); z0=z; z=masonry(m,P,z,12,'st_lime',pil=1,pw=.8,po=.4,course=6); cornice(m,P,z,1.4,'st_lime_w'); ups(m,P,z0,r,4,4,130,45); z+=1.4; Q=notch(21,21,2,2); m.cap(P,z,'bk_roof_b'); balustrade(m,P,z,'st_lime_w'); z2=z; z=masonry(m,Q,z,3,'st_lime',pil=1,pw=.7,po=.35); cornice(m,Q,z,1.,'st_lime_w'); z+=1.; ups(m,Q,z2,r,3,4,95,28); R=rect(17,17); m.cap(Q,z,'bk_roof_b'); m.loft([np.c_[R,np.full(4,z)],np.c_[R*.55,np.full(4,z+6.5)]],'bk_tile_dk',capmat='bk_roof_a'); rail(m,R*.55,z+6.5,h=1.); boxes(m,[0,0,z+7.8],[3.4,3.4,2.6],'st_lime_w',top='bk_tile_dk'); mast(m,(0,0,z+9),9,.18,beac=False)
        for s in(-1,1): boxes(m,[s*7.3,0,z+1.5],[1.6,2.2,3.],'st_lime_w'); boxes(m,[s*8.12,0,z+1.5],[.05,1.3,1.7],'bk_corridor')
    return out(f'stone_{k:02d}',m,'stone')
# ============================================================ podiums, malls, hubs
def podium(i,seed=0):
    r=np.random.default_rng(7000+i+seed*97); m=Mesh(); k=i%8; f=fp('po_glass')[1]
    def light_line(P,z,mat='bk_soffit',o=.5): ring(m,P,o-.10,o,z,.07,mat)
    if k==0:   # glass mall, long canopy, LED wall
        P=rrect(86,52,8,5); z=walls(m,P,0,3,'po_glass',cont=True); ring(m,P,-.1,1.1,[5.0,10.4],.7,'po_band_w'); light_line(P,4.94,'bk_soffit',1.); ring(m,P,-.2,.5,z-.3,1.6,'po_band_w'); canopy(m,rect(86,52),0,4.2,5.5,44,r,lamps=5); C=at(rect(26,14),18,6); roof(m,P,z+1.,r,'po_band_w','mall',1.,1.,avoid=[bb(C),(-34,-10,-6,10)],cap=46); plantbox(m,C,z+1,5.5,r,'po_band_w'); it=rect(24,12); ring(m,at(it,-20,0),-.3,.3,z+.9,1.3,'metal_dark',inner=True); m.cap(at(it,-20,0),z+1.2,'bk_skylit')
        for y in(-6,0): x=np.linspace(-32,-8,13); beams(m,np.c_[x,0*x-6,0*x+z+2.2],np.c_[x,0*x,0*x+z+4.4],.14,'bk_steel'); beams(m,np.c_[x,0*x+6,0*x+z+2.2],np.c_[x,0*x,0*x+z+4.4],.14,'bk_steel')
        quads(m,[[[-32,-6,z+2.3],[-8,-6,z+2.3],[-8,0,z+4.5],[-32,0,z+4.5]],[[-8,6,z+2.3],[-32,6,z+2.3],[-32,0,z+4.5],[-8,0,z+4.5]]],'bk_skyglass'); screen(m,[-22,-26.6,10.4],(0,-1),18,1); sign(m,[14,-27.2,z-.2],(0,-1),13,1.8,'bk_sign_white')
    elif k==1: # transport hub, folded roof on tree columns
        P=rect(92,44); z=12.; walls(m,offset(P,-4),0,2,'po_glass'); ring(m,offset(P,-4),-.1,.3,[5.2],.5,'metal_dark'); xs=np.linspace(-46,46,9)
        for j in range(8):
            a,b=xs[j],xs[j+1]; za,zb=(z+1.2,z+4.4) if j%2==0 else (z+4.4,z+1.2); slabq(m,[a,-26,za],[b,-26,zb],[b,24,zb],[a,24,za],.5,'bk_corr','po_band_w'); t=np.linspace(.12,.88,5)[:,None]; o=np.ones((5,1)); beams(m,np.c_[a+(b-a)*t,o*-26,za+(zb-za)*t+.06],np.c_[a+(b-a)*t,o*24,za+(zb-za)*t+.06],.10,'bk_galv'); 
            if j%2==0: q=lambda x,y,zz:[x,y,zz+.12]; s=(a+b)/2; zm=(za+zb)/2; quads(m,[[q(s-2,-18,zm-.56),q(s+2,-18,zm+.56),q(s+2,14,zm+.56),q(s-2,14,zm-.56)]],'bk_skylit')
            boxes(m,[(a+b)/2,-25.,(za+zb)/2-.75],[6,.18,.06],'bk_soffit')
        for x in xs[1:-1:2]:
            for y in(-23,20): m.lathe([(.55,0),(.42,8.5)],'po_band_w',12,(x,y,0)); q=[[x+dx,y+dy,13.8 if dx else 15.5] for dx,dy in((-5,0),(5,0),(0,-2.6),(0,4))]; beams(m,[[x,y,8.4]]*4,q,.32,'po_band_w')
            m.light([x,-22,11.6],(1,.72,.42),45,.15,cone=75,rng=24)
        zz=11.; boxes(m,[0,0,zz],[84,36,.4],'po_band_w'); sign(m,[0,-18.4,9.2],(0,-1),20,1.9,'bk_sign_cyan')
    elif k==2: # stacked shifted trays, department store
        z=0
        for j,(w,d,x,y) in enumerate(((64,48,0,0),(68,46,2,-1.5),(60,50,-1,0),(50,38,-3,2))):
            P=at(rrect(w,d,3,3),x,y); mt=('po_glass','po_slot','po_warm','po_slot')[j]; m.cap(P,z,mt+'_w',True); z1=walls(m,P,z,1,mt,cont=True); ring(m,P,-.1,.35,[z,z1-.6],.6,'po_band_w'); light_line(P,z+.66 if j else 5.0,'bk_soffit',.42); m.cap(P,z1,'bk_roof_b'); 
            if j==2: parapet(m,P,z1,1.,'po_band_w'); scatter(m,P,z1,r,'mall',.8,avoid=[bb(at(rect(50,38),-3,2))],cap=9)
            z=z1
        roof(m,P,z,r,'po_band_w','mall',1.4,1.4,first=('cool','cool')); canopy(m,at(rect(64,48),0,-2),0,4.,4.5,26,r,lamps=4); screen(m,[20.5,-25.95,12.6],(0,-1),8.6,4); sign(m,[-14,-25.4,z-2.5],(0,-1),14,2.2,'bk_sign_red')
    elif k==3: # parking deck over shops
        P=rect(60,40); walls(m,P,0,1,'lo_shop',h=4.6); awnings(m,P,4.6,r,.3,.7); n=5; fz=4.6+np.arange(n+1)*3.1; ring(m,P,-.1,.15,fz-.05,1.05,'po_band_w',inner=True); [m.cap(offset(P,-.12),z,'concrete',False) for z in fz[:-1]]; [m.cap(offset(P,-.12),z-.25,'concrete',True) for z in fz[1:]]; q=A([(x,y) for x in np.linspace(-28,28,8) for y in(-18.5,-6,6,18.5)]); boxes(m,np.c_[q,np.full(len(q),(fz[0]+fz[-1])/2)],[.6,.6,fz[-1]-fz[0]],'concrete'); L=A([(x,y,z-.34) for x in np.linspace(-24,24,5) for y in(-14,0,14) for z in fz[1:]]); boxes(m,L,[2.2,.18,.08],'bk_bulk_w'); boxes(m,[-22,10,fz[-1]+1.8],[8,7,3.6],'po_band_w',top='bk_roof_a'); m.cap(offset(P,-.12),fz[-1],'bk_roof_a'); scatter(m,P,fz[-1],r,'mall',.45,avoid=[(-27,6,-17,14)],cap=16); C=[(x,y) for x in(-26,-13,0,13,26) for y in(-10,10)]; beams(m,[[*c,fz[-1]] for c in C],[[*c,fz[-1]+5] for c in C],.13,'bk_steel'); boxes(m,[[*c,fz[-1]+5] for c in C],[1.2,.3,.1],'bk_bulk'); [m.light([x,y,fz[-1]+4.8],(1,.6,.28),45,.15,cone=75,rng=26) for x,y in((-13,-10),(13,-10),(13,10))]; sign(m,[0,-20.35,16],(0,-1),12,2.2,'bk_sign_amber')
    elif k==4: # stone-faced department store with tall lit piers
        P=notch(70,42,3,3); z=masonry(m,P,0,1,'st_base',pil=1,pw=1.1,po=.5,sills=False,heads=False); ring(m,P,-.1,1.3,z-.1,.5,'st_lime_w'); light_line(P,z-.16,'bk_soffit',1.2); z=walls(m,P,z+.4,3,'po_slot'); p,e,n,w=cells(P,'po_slot',4,True); boxes(m,np.c_[p+n*.35,np.full(len(p),z/2+3.4)],[.9,.7,z-6.6],'st_lime_w',ax=e); cornice(m,P,z,1.5,'st_lime_w'); ups(m,P,z-15.0,r,4,8,75,24); C=at(rect(20,14),-14,4); roof(m,P,z+1.5,r,'st_lime_w','mall',1.,1.1,avoid=[bb(C)],cap=40); plantbox(m,C,z+1.5,5,r,'st_lime_w'); roofsign(m,P,z+1.5,20,3.,'bk_sign_red')
    elif k==5: # market hall, long vault with rooflights
        w,d=54,36; P=rect(w,d); walls(m,P,0,1,'po_warm',h=6.4); ring(m,P,-.2,1.5,[6.1],.35,'metal_dark'); light_line(P,6.05,'bk_soffit',1.3); a=np.linspace(0,np.pi,19); R=np.c_[-np.cos(a)*d/2,6.4+np.sin(a)*8.6]
        G=np.stack([np.stack([np.full(len(R),x),R[:,0],R[:,1]],-1) for x in np.linspace(-w/2,w/2,2)]); m.grid(G,'bk_corr'); 
        for x in np.linspace(-w/2,w/2,13): m.tube(np.c_[np.full(len(R),x),R[:,0]*1.012,(R[:,1]-6.4)*1.015+6.4],.16,'metal_dark',5)
        for x in(-w/2,w/2): Q=np.c_[np.full(len(R),x),R]; g=A([(0,j,j+1) for j in range(1,len(R)-1)]); m.add(Q,g if x<0 else g[:,::-1],'bk_glasswall'); [beams(m,[x*1.002,y,6.4],[x*1.002,y,6.4+np.sqrt(max(0,1-(2*y/d)**2))*8.6],.12,'metal_dark') for y in np.linspace(-15,15,9)]
        x=np.linspace(-23,23,8); [boxes(m,[q,0,15.25],[3.4,6,.5],'metal_dark',top='bk_skylit') for q in x]; sign(m,[0,-19.7,7.6],(0,-1),16,1.8,'bk_sign_amber'); boxes(m,[[-20,14,11],[18,14,11]],[2.5,2.5,8],'po_warm_w'); canopy(m,P,0,4.8,4.,18,r,lamps=3)
    elif k==6: # corner entertainment block, big screens, blades
        P=chamfer(48,48,9); z=walls(m,P,0,1,'po_warm'); ring(m,P,-.1,1.4,z-.2,.5,'metal_dark'); light_line(P,z-.26,'bk_soffit',1.3); z=walls(m,P,z,4,'po_slot'); p,e,n,w=cells(P,'po_slot',5,True); boxes(m,np.c_[p+n*.25,np.full(len(p),z/2+3)],[.3,.5,z-6],'metal_dark',ax=e); C=at(rect(20,18),4,4); roof(m,P,z,r,'po_slot_w','mall',1.3,1.2,avoid=[bb(C)]); plantbox(m,C,z,6,r,'po_slot_w'); s=.7071; c=(P[0]+P[7])/2; screen(m,[c[0]-.4,c[1]-.4,z-10],(-s,-s),11,0); screen(m,[6,-24.6,z-8],(0,-1),20,5); 
        for y,q in((-12,'bk_sign_magenta'),(4,'bk_sign_white')): blade(m,[24,y,z-9],(1,0),(0,1),2.,14,q)
        roofsign(m,P,z,18,3.2,'bk_sign_magenta'); canopy(m,P,0,4.6,3.8,20,r,lamps=3); canopy(m,P,2,4.6,3.,14,r,lamps=2)
    else:      # white low civic centre, terraces with gardens
        z=0
        for j,(w,d,x) in enumerate(((78,46,0),(60,38,-6),(38,26,-12))):
            P=at(rrect(w,d,6,4),x,0); z1=walls(m,P,z,1 if j else 2,'po_band' if j else 'po_warm',cont=True); ring(m,P,-.1,1.6,z1-.4,.8,'po_band_w'); light_line(P,z1-.46,'bk_soffit',1.4); H=None if j==2 else bb(at(rect((60,38)[j],(38,26)[j]),(-6,-12)[j],0)); z=z1+.4; roof(m,offset(P,1.5),z,r,'po_band_w','old' if j<2 else 'mall',1.,.6 if j<2 else 1.3,avoid=[H] if H else (),first=('garden',)*6 if j<2 else (),cap=12,floor='bk_roofpav' if j<2 else None)
        canopy(m,rect(78,46),0,5.2,5,24,r,lamps=4); mast(m,(-12,4,z),9,.2,beac=False)
    return out(f'podium_{k:02d}',m,'podium')
B('bk_glasswall',type='glass',col=(.8,.76,.66),f0=.06,vary=.012)
# ============================================================ low city
def gable(m,x0,x1,y0,y1,z,h,mat,wm,axis='x',ov=.45,chim=None,r=None):
    """pitched roof, ridge along x or y"""
    if axis=='x': p=lambda s,t,q:[s,t,q]; a0,a1,b0,b1=x0,x1,y0,y1
    else: p=lambda s,t,q:[t,s,q]; a0,a1,b0,b1=y0,y1,x0,x1
    c=(b0+b1)/2; g=h/(c-b0); fl=(lambda Q:Q) if axis=='x' else (lambda Q:Q[::-1]); lo=z-ov*g; S=lambda Q:slabq(m,*fl(Q),.14,mat,'bk_tank_wd'); S([p(a0-ov,b0-ov,lo),p(a1+ov,b0-ov,lo),p(a1+ov,c,z+h),p(a0-ov,c,z+h)]); S([p(a0-ov,c,z+h),p(a1+ov,c,z+h),p(a1+ov,b1+ov,lo),p(a0-ov,b1+ov,lo)]); T=[p(a0,b0,z-.1),p(a0,b1,z-.1),p(a0,c,z+h-.1),p(a1,b0,z-.1),p(a1,b1,z-.1),p(a1,c,z+h-.1)]; m.add(T,[(0,1,2),(3,4,5)],wm); beams(m,p(a0-ov,c,z+h+.03),p(a1+ov,c,z+h+.03),.24,mat); beams(m,[p(a0-ov,b0-ov-.05,lo-.1),p(a0-ov,b1+ov+.05,lo-.1)],[p(a1+ov,b0-ov-.05,lo-.1),p(a1+ov,b1+ov+.05,lo-.1)],.13,'bk_pipe')
    if r is not None:
        for _ in range(int(r.integers(1,3))): s=r.uniform(a0+.8,a1-.8); t=c+r.uniform(-.25,.25)*(b1-b0); q=p(s,t,z+h+.1); boxes(m,q,[.7,.55,2.2],wm); boxes(m,[q[0],q[1],q[2]+1.15],[.85,.7,.12],'concrete_dark'); boxes(m,[[q[0]-.15,q[1],q[2]+1.4],[q[0]+.18,q[1],q[2]+1.4]],[.2,.2,.45],'bk_tile_red')
        if r.random()<.6: s=(a0+a1)/2+r.uniform(-1,1); t=(b0+c)/2; q=p(s,t,z+h*.5+.12); slabq(m,*fl([p(s-.4,t-.5,z+h*.5-.5*g+.10),p(s+.4,t-.5,z+h*.5-.5*g+.10),p(s+.4,t+.5,z+h*.5+.5*g+.10),p(s-.4,t+.5,z+h*.5+.5*g+.10)]),.06,'bk_skylit' if r.random()<.5 else 'bk_solar','bk_steel')
        if r.random()<.6: s=r.uniform(a0+.5,a1-.5); q=np.array(p(s,c,z+h)); beams(m,q,q+[0,0,2.2],.04,'bk_steel'); beams(m,q+[-.6,0,2.],q+[.6,0,2.],.025,'bk_galv'); k=np.linspace(-.55,.55,6); beams(m,[q+[u,-.3,2.] for u in k],[q+[u,.3,2.] for u in k],.015,'bk_galv')
def wallstuff(m,P,z0,n,mat,r,ac=.3,pipes=.35,grid=.12,skip=()):
    """AC units, downpipes, cables, small window hoods on an ordinary wall"""
    f=fp(mat)[1]; p,e,nn,w=cells(P,mat); K=len(p)
    if K==0: return
    q=MT.REG[mat]['p']; I=np.where(r.random((K,n))<ac); c=p[I[0]]+e[I[0]]*(w[I[0]]*.44)[:,None]+nn[I[0]]*.2; acs(m,np.c_[c,z0+I[1]*f+f*.32],e[I[0]],nn[I[0]]); j=np.where(r.random(K)<pipes)[0]; b=p[j]+e[j]*(w[j]*.5)[:,None]+nn[j]*.09; o=np.ones(len(j)); beams(m,np.c_[b,o*z0],np.c_[b,o*(z0+n*f)],.11,'bk_pipe')
    I=np.where(r.random((K,n))<grid); c=p[I[0]]+nn[I[0]]*.32; W=w[I[0]]*q[2]+.3; boxes(m,np.c_[c,z0+I[1]*f+f*(q[4]+q[3])+.14],np.c_[W,np.full(len(W),.62),np.full(len(W),.05)],'bk_corr',ax=e[I[0]])
    I=np.where(r.random((K,n))<grid); W=w[I[0]]*q[2]+.2; c=p[I[0]]; zz=z0+I[1]*f+f*q[4]; o=np.ones(len(zz))
    for t in np.linspace(-.5,.5,7): a=c+nn[I[0]]*.34+e[I[0]]*(W*t)[:,None]; d=e[I[0]]*.012; h=f*q[3]; quads(m,np.stack([np.c_[a-d,zz],np.c_[a+d,zz],np.c_[a+d,zz+h],np.c_[a-d,zz+h]],1),'bk_steel')
    for h in(.02,.5,.98): a=c+nn[I[0]]*.34; beams(m,np.c_[a-e[I[0]]*(W/2)[:,None],zz+h*f*q[3]],np.c_[a+e[I[0]]*(W/2)[:,None],zz+h*f*q[3]],.035,'bk_steel')
    boxes(m,np.c_[c+nn[I[0]]*.17,zz-.02],np.c_[W,o*.34,o*.04],'bk_steel',ax=e[I[0]])
def lowroof(m,P,z,r,wm,first=(),dens=1.6,par=.9,av=()): u=roof(m,P,z,r,wm,'old',par,dens,r.choice(['bk_roof_g','bk_roof_r','bk_roof_b','bk_roof_a','bk_roof_pale']),avoid=av,first=first,capm='concrete_dark',cap=30); return u
def walkup(m,P,r,mat,n,balc=0,shop=True,first=('core','laundry'),z=0.,signs=True,dens=1.6,enc=.45):
    wm=mat+'_w'; f=fp(mat)[1]
    if shop: walls(m,P,z,1,'lo_shop',h=4.); ring(m,P,-.1,.55,[z+3.75],.25,wm); awnings(m,P,4.+z,r); z+=4.
    z0=z; z=walls(m,P,z,n,mat); ring(m,P,-.05,.07,z0+f*np.arange(0,n)-.08,.18,wm); wallstuff(m,P,z0,n,mat,r); p,e,nn,w=cells(P,mat); ring(m,P,-.2,.35,z-.1,.22,wm)
    if balc: Q,ee,n2,L=edges(P); U=[(p[j]-e[j]*w[j]*.47,p[j]+e[j]*w[j]*.47,nn[j]) for j in range(len(p)) if (abs(nn[j][1])>.7 if balc==1 else True) and j%2==0]; balconies(m,U,z0+f*np.arange(0,n),1.15,r.choice(['bars','solid']),r,wm,None,enc,'re_door',.4,.4)
    lowroof(m,P,z+.1,r,wm,first,dens); return z
def sawtooth(m,w,d,z,k,h,r,wm='lo_work_w'):
    s=w/k
    for j in range(k): x=-w/2+j*s; slabq(m,[x,-d/2-.2,z+h],[x+s,-d/2-.2,z+.1],[x+s,d/2+.2,z+.1],[x,d/2+.2,z+h],.14,'bk_corr_rust' if j%3==1 else 'bk_corr'); quads(m,[[[x+.05,d/2,z+.1],[x+.05,-d/2,z+.1],[x+.05,-d/2,z+h-.12],[x+.05,d/2,z+h-.12]]],'lo_work',[[[j*44,1.1],[j*44+d,1.1],[j*44+d,3.7],[j*44,3.7]]]); m.add([[x,-d/2,z],[x+s,-d/2,z],[x,-d/2,z+h-.1],[x,d/2,z],[x+s,d/2,z],[x,d/2,z+h-.1]],[(0,1,2),(4,3,5)],wm); y=np.arange(-d/2,d/2,1.1); o=0*y; beams(m,np.c_[o+x,y,o+z+h+.02],np.c_[o+x+s,y,o+z+.13],.07,'bk_corr')
B('bk_tile_or',type='stone',col=(.175,.088,.050),rough=.8,p=(.27,.33)); B('bk_tile_sl',type='stone',col=(.088,.094,.104),rough=.65,p=(.32,.26)); B('bk_tile_pl',type='stone',col=(.205,.190,.165),rough=.85,p=(.26,.32)); B('bk_tile_gn',type='stone',col=(.074,.098,.082),rough=.6,p=(.50,2.2))
TILES=['bk_tile_red','bk_tile_dk','bk_tile_br','bk_tile_or','bk_tile_sl','bk_tile_pl','bk_tile_gn']; LOW=['lo_plaster','lo_ochre','lo_brick','lo_mint','lo_slate','st_brick','st_grey']
def hip(m,x0,x1,y0,y1,z,h,mat,ov=.45):
    """hipped roof, ridge along the longer side"""
    P=A([[x0,y0],[x1,y0],[x1,y1],[x0,y1]],float); ring(m,P,-.1,ov,z-.16,.16,'bk_tank_wd'); X0,X1,Y0,Y1=x0-ov,x1+ov,y0-ov,y1+ov; c=[X0,Y0,z],[X1,Y0,z],[X1,Y1,z],[X0,Y1,z]
    if X1-X0>=Y1-Y0: s=(Y1-Y0)*.46; a,b=[X0+s,(Y0+Y1)/2,z+h],[X1-s,(Y0+Y1)/2,z+h]; Q=[(c[0],c[1],b,a),(c[2],c[3],a,b)]; T=[(c[1],c[2],b),(c[3],c[0],a)]
    else: s=(X1-X0)*.46; a,b=[(X0+X1)/2,Y0+s,z+h],[(X0+X1)/2,Y1-s,z+h]; Q=[(c[1],c[2],b,a),(c[3],c[0],a,b)]; T=[(c[0],c[1],a),(c[2],c[3],b)]
    quads(m,Q,mat); L=lambda p,q:float(np.linalg.norm(A(p,float)-A(q,float)))
    for t in T: w=L(t[0],t[1]); m.add(t,[(0,1,2)],mat,[[0,0],[w,0],[w/2,L(t[0],t[2])]])
    beams(m,[a,a,a,b,b],[b,c[0],c[3] if X1-X0>=Y1-Y0 else c[1],c[1] if X1-X0>=Y1-Y0 else c[2],c[2] if X1-X0>=Y1-Y0 else c[3]],.18,mat)
def smalltree(m,x,y,r,s=1.):
    h=r.uniform(2.,3.)*s; beams(m,[x,y,0],[x+r.uniform(-.3,.3),y,h+1.],.22*s,'bk_tank_wd'); shrub(m,(x,y,h),r.uniform(1.5,2.4)*s,r.uniform(3.2,5.)*s,r,170,r.choice(['bk_leaf','bk_leaf_d']))
def chimneys(m,Q,wm):
    for x,y,z in Q: boxes(m,[x,y,z],[.7,.55,2.4],wm); boxes(m,[x,y,z+1.25],[.85,.7,.12],'concrete_dark'); boxes(m,[[x-.16,y,z+1.5],[x+.16,y,z+1.5]],[.2,.2,.45],'bk_tile_red')
def low_more(j,r,m):
    """second family of old town buildings"""
    mt=str(r.choice(LOW)); wm=mt+'_w'; f=fp(mt)[1]; tl=str(r.choice(TILES))
    if j==0:   # terrace under one long roof, every front painted differently
        W=r.uniform(24,33); d=r.uniform(9.5,11.5); n=int(r.integers(2,4)); k=int(W/r.uniform(5.2,6.6)); x=np.linspace(-W/2,W/2,k+1); H=n*3.2; last=''
        for a,b in zip(x[:-1],x[1:]): q=str(r.choice([t for t in LOW[:5] if t!=last])); last=q; P=rect(b-a-.02,d)+[(a+b)/2,0]; walls(m,P,0,n,q,h=H); wallstuff(m,P,0,n,q,r,.12,.5,.08); boxes(m,[a+.9,-d/2-.45,.15],[1.3,.9,.3],'concrete'); boxes(m,[a+.9,-d/2-.03,1.25],[1.,.07,2.2],r.choice(['bk_door','bk_door_r']))
        gable(m,-W/2,W/2,-d/2,d/2,H,r.uniform(2.6,3.6),tl,wm,'x',.4,r=r); h=3.
        for a,b in zip(x[:-1],x[1:]):
            c=(a+b)/2
            if r.random()<.7: boxes(m,[c,-d*.30,H+1.35],[1.7,2.2,1.9],wm); boxes(m,[c,-d*.30-1.13,H+1.4],[1.1,.05,1.2],'bk_grille'); slabq(m,[c-1.05,-d*.30-1.35,H+2.3],[c+1.05,-d*.30-1.35,H+2.3],[c+1.05,-d*.30+1.3,H+2.6],[c-1.05,-d*.30+1.3,H+2.6],.09,'metal_dark')
        chimneys(m,[(q,.4,H+3.2) for q in x[1:-1]],wm)
        for q in x[:-1]:
            if r.random()<.6: smalltree(m,q+2.5,d/2+4.,r,.8)
    elif j==1:  # corner block with steep roof and dormers
        w,d=r.uniform(17,23),r.uniform(13,17); n=int(r.integers(3,5)); P=chamfer(w,d,2.2); walls(m,P,0,1,'lo_shop',h=4.); ring(m,P,-.1,.5,[3.75],.25,wm); awnings(m,P,4.,r); z=walls(m,P,4.,n,mt); ring(m,P,-.05,.10,4.+f*np.arange(0,n)-.08,.2,wm); wallstuff(m,P,4.,n,mt,r,.18,.4,.05); cornice(m,P,z-.1,.8,wm); D,zz=mansard(m,P,z+.6,3.7,2.,tl,wm,r,.35); roof(m,D,zz,r,wm,'old',.5,1.2,cap=12); chimneys(m,[(-w*.28,d*.2,zz+.6),(w*.24,-d*.12,zz+.6)],wm)
    elif j==2:  # two villas with hipped roofs, hedges and trees
        for s_ in (-1,1):
            q=str(r.choice(LOW)); w,d=r.uniform(8.5,11),r.uniform(9,12); n=int(r.integers(2,4)); x,y=s_*7.6,r.uniform(-1.5,1.5); P=rect(w,d)+[x,y]; z=walls(m,P,0,n,q); ring(m,P,-.05,.09,[z*.5-.1],.16,q+'_w'); hip(m,x-w/2,x+w/2,y-d/2,y+d/2,z+.1,r.uniform(2.4,3.4),str(r.choice(TILES)),.6); boxes(m,[x,y-d/2-1.1,2.75],[3.4,2.2,.18],'concrete_dark'); beams(m,[[x-1.5,y-d/2-2.,0],[x+1.5,y-d/2-2.,0]],[[x-1.5,y-d/2-2.,2.7],[x+1.5,y-d/2-2.,2.7]],.18,q+'_w'); chimneys(m,[(x+w*.2,y+.8,z+2.6)],q+'_w')
        for x in np.arange(-13.5,13.6,1.5): shrub(m,(x,-9.6,0),.85,1.5,r,26,'bk_leaf_d')
        for _ in range(5): smalltree(m,r.uniform(-13,13),r.choice([-8.,8.5])+r.uniform(-.6,.6),r)
    elif j==3:  # brick storehouse, three gables to the street
        k=int(r.integers(2,5)); w,d=7.2,r.uniform(18,24); H=r.uniform(6.6,9.9); q=str(r.choice(['lo_brick','st_brick','lo_work']))
        for i in range(k): x=(i-(k-1)/2)*w; P=rect(w-.02,d)+[x,0]; n=max(1,round(H/fp(q)[1])); H_=n*fp(q)[1]; walls(m,P,0,n,q); gable(m,x-w/2,x+w/2,-d/2,d/2,H_,2.7,str(r.choice(['bk_corr_rust','bk_corr',tl])),q+'_w','y',.2); boxes(m,[x,-d/2-.05,1.9],[3.,.1,3.6],'bk_corr_blue' if r.random()<.4 else 'bk_corr')
        boxes(m,[0,-d/2-1.5,4.1],[k*w,3.,.15],'bk_corr'); m.light([0,-d/2-2.4,3.8],(1,.62,.30),26,.1,cone=75,rng=16)
    elif j==4:  # low houses around a planted yard
        a=r.uniform(24,30)
        for x,y,w,d in ((0,9.5,a,7.),(-a/2+3.5,-1.5,7.,15.),(a/2-3.5,-3.,7.,12.)): q=str(r.choice(LOW)); n=int(r.integers(1,4)); P=rect(w,d)+[x,y]; z=walls(m,P,0,n,q); hip(m,x-w/2,x+w/2,y-d/2,y+d/2,z+.1,r.uniform(1.9,2.6),str(r.choice(TILES)),.5); wallstuff(m,P,0,n,q,r,.1,.5,.05)
        m.cap(rect(a-15,11)+[0,-1],.05,'grass'); [smalltree(m,r.uniform(-a/2+9,a/2-9),r.uniform(-6,4),r,1.15) for _ in range(5)]
    elif j==5:  # hall with a curved roof
        w,d=r.uniform(15,20),r.uniform(24,32); H=5.2; P=rect(w,d); walls(m,P,0,1,'lo_work',h=H); ring(m,P,-.1,.15,[H-.3],.4,'lo_work_w'); t=np.linspace(0,np.pi,15); xs,zs=-np.cos(t)*(w/2+.3),H+np.sin(t)*w*.21; mr=str(r.choice(['bk_corr','bk_corr_green','bk_corr_rust','bk_roof_pale']))
        quads(m,[[[xs[i+1],-d/2-.3,zs[i+1]],[xs[i+1],d/2+.3,zs[i+1]],[xs[i],d/2+.3,zs[i]],[xs[i],-d/2-.3,zs[i]]] for i in range(14)],mr)
        for y,o in ((-d/2,1),(d/2,-1)): v=[[0,y,H]]+[[xs[i],y,zs[i]] for i in range(15)]; m.add(v,[(0,i+2,i+1) if o>0 else (0,i+1,i+2) for i in range(14)],'lo_work_w')
        boxes(m,[[0,y,H+w*.21+.35] for y in np.arange(-d/2+3,d/2-2,4.)],[2.2,2.6,.7],'bk_grille',top='bk_roof_pale'); S=rect(8,10)+[w/2+4.,-d*.2]; z=walls(m,S,0,2,mt); lowroof(m,S,z,r,wm,('split','tank'))
    elif j==6:  # apartment house with balconies and a hipped roof
        w,d=r.uniform(18,26),r.uniform(12,14); n=int(r.integers(4,7)); P=rect(w,d); z=walls(m,P,0,n,mt); ring(m,P,-.05,.08,f*np.arange(1,n)-.08,.18,wm); p,e,nn,ww=cells(P,mt); U=[(p[i]-e[i]*ww[i]*.47,p[i]+e[i]*ww[i]*.47,nn[i]) for i in range(len(p)) if abs(nn[i][1])>.7 and i%3==0]; balconies(m,U,f*np.arange(1,n),1.2,r.choice(['bars','solid']),r,wm,None,.25,'re_door',.3,.2); wallstuff(m,P,0,n,mt,r,.15,.35,.04); hip(m,-w/2,w/2,-d/2,d/2,z+.1,r.uniform(3.,4.2),tl,.7); chimneys(m,[(-w*.25,.6,z+3.),(w*.2,-.5,z+3.)],wm)
    elif j==7:  # stepped flats with roof gardens
        w=r.uniform(20,28); z=0.; d=16.; y=0.
        for s_ in range(int(r.integers(3,5))):
            n=int(r.integers(1,3)); P=rect(w-s_*2.4,d)+[0,y]; z0=z; z=walls(m,P,z,n,mt); wallstuff(m,P,z0,n,mt,r,.1,.2,.03); ring(m,P,-.2,.25,[z-.1],.3,wm); lowroof(m,P,z+.15,r,wm,('garden','garden','laundry'),1.1); d-=3.6; y+=1.6
    else:       # three cottages in a big garden
        for x,y in ((-8.5,3.),(1.,-3.5),(9.,4.)): q=str(r.choice(LOW)); w,d=r.uniform(6,8.5),r.uniform(7,9.5); n=int(r.integers(1,3)); P=rect(w,d)+[x,y]; z=walls(m,P,0,n,q); (hip(m,x-w/2,x+w/2,y-d/2,y+d/2,z+.1,2.3,str(r.choice(TILES)),.55) if r.random()<.5 else gable(m,x-w/2,x+w/2,y-d/2,y+d/2,z,2.7,str(r.choice(TILES)),q+'_w',str(r.choice(['x','y'])),.45,r=r)); boxes(m,[x+w/2+1.6,y,1.3],[3.,4.4,2.6],q+'_w',top='bk_roof_a')
        m.cap(rect(30,22),.04,'grass'); [smalltree(m,r.uniform(-13,13),r.uniform(-10,10),r,1.1) for _ in range(9)]
def low(i,seed=0):
    r=np.random.default_rng(9000+i+seed*97); m=Mesh(); k=i%14
    if i>=28: low_more((i-28)%9,r,m); return out(f'low_{i:02d}',m,'low')
    if k==0: walkup(m,rect(24,12),r,'lo_plaster',5,1,first=('core','laundry','drums')); blade(m,[-7,-6,9],(0,-1),(1,0),.9,4.5,'bk_sign_red')
    elif k==1: walkup(m,rect(14,16),r,'lo_mint',7,2,first=('core','tank','shack'))
    elif k==2: P=ell(26,24,12,11); walkup(m,P,r,'lo_brick',4,0,first=('tank','core','sky','laundry')); fire_stair(m,(-1,3.5),np.array([0,1.]),np.array([1.,0]),4.6,4,3.3,3.)
    elif k==3:   # three stuck-together infill blocks of different height
        x=-15.5
        for w,d,n,mt,b in((9,14,6,'lo_ochre',1),(11,16,4,'lo_slate',0),(11,13,7,'lo_plaster',1)): s=Mesh(); walkup(s,rect(w-.06,d),r,mt,n,b,first=('core',)); m.merge(s,xform((x+w/2,(16-d)/2-1,0))); x+=w
        blade(m,[-1,-8.2,10],(0,-1),(1,0),1.1,6.6,'bk_sign_cyan')
    elif k==4:   # workshop with north lights
        P=rect(34,22); walls(m,P,0,1,'lo_work',h=5.2); z=5.2; ring(m,P,-.1,.15,[z-.3],.4,'lo_work_w'); m.cap(P,z,'bk_roof_a'); sawtooth(m,34,22,z,6,3.4,r); wallstuff(m,P,0,1,'lo_work',r,.2,.6,0); S=Mesh(); walkup(S,rect(10,12),r,'lo_brick',3,0,False,first=('tank','split')); m.merge(S,xform((22.2,-3,0))); boxes(m,[-22,6,4.],[6,9,.3],'bk_corr_blue'); beams(m,[[-24.6,2,0],[-24.6,10,0]],[[-24.6,2,4],[-24.6,10,4]],.16,'bk_steel'); m.tube([(-19,11.6,0),(-19,11.6,12),(-19,11.6,13.4)],.42,'bk_corr_rust',12); boxes(m,[4,-11.1,3.2],[1.,.2,.14],'bk_bulk'); m.light([4,-11.5,3.1],(1,.62,.30),26,.1,cone=75,rng=16)
    elif k==5:   # large-window works building, 4 floors, sign
        P=rect(30,18); z=walls(m,P,0,4,'lo_work'); p,e,nn,w=cells(P,'lo_work',1,True); boxes(m,np.c_[p+nn*.14,np.full(len(p),z/2)],[.62,.36,z],'lo_work_w',ax=e); ring(m,P,-.1,.22,4.4*np.arange(1,5)-.35,.5,'lo_work_w'); lowroof(m,P,z+.15,r,'lo_work_w',('tank','cool','core','sky','sky')); roofsign(m,P,z+.2,15,2.2,'bk_sign_amber'); fire_stair(m,(15,-3),np.array([0,1.]),np.array([1.,0]),4.6,3,4.4); wallstuff(m,P,4.4,3,'lo_work',r,.15,.2,0); boxes(m,[-6,-10,3.6],[9,2.4,.2],'bk_corr_rust')
    elif k in(6,7,8,9): # old district clusters: rows of narrow houses with tiled roofs and add-ons
        rows={6:[(-6.5,0)],7:[(-7.6,0),(7.6,1)],8:[(0,0)],9:[(-8,0),(6,1)]}[k]; wd={6:26,7:30,8:20,9:34}[k]
        for y0,fl in rows:
            x=-wd/2
            while x<wd/2-2.5:
                w=min(r.uniform(4.2,7.4),wd/2-x); w=wd/2-x if wd/2-x-w<3.6 else w; d=r.uniform(8.5,12.5); n=int(r.integers(2,5)); mt=r.choice(['lo_plaster','lo_ochre','lo_brick','lo_mint','lo_slate','lo_plaster','st_brick']); wm=mt+'_w'; f=fp(mt)[1]; s=Mesh(); P=rect(w-.05,d); z=3.6 if r.random()<.5 else 0; 
                if z: walls(s,P,0,1,'lo_shop',h=3.6); awnings(s,P,3.6,r,.4,.35)
                z0=z; z=walls(s,P,z,n,mt); wallstuff(s,P,z0,n,mt,r,.25,.4,.16)
                if r.random()<.72:
                    ax='x' if r.random()<.6 else 'y'; hh=r.uniform(1.8,3.2); gable(s,-w/2,w/2,-d/2,d/2,z,hh,str(r.choice(TILES if i>=14 else ['bk_tile_red','bk_tile_dk','bk_tile_br','bk_tile_sl'])),wm,ax,.3,r=r); m_=it_dish(r,.4)[0]; s.merge(m_,xform((w*.25,-d*.42,z-.2)))
                else: lowroof(s,P,z,r,wm,('shack' if r.random()<.6 else 'laundry','drums'),2.2)
                if r.random()<.5: p,e,nn,ww=cells(P,mt,k=(0,)); 
                if r.random()<.5: balconies(s,[(A([-w*.36,-d/2]),A([w*.36,-d/2]),A([0,-1.]))],z0+f*np.arange(0,n),.95,'bars',r,wm,None,.15,'re_door',.4,.3)
                m.merge(s,xform((x+w/2,y0+(d-10)/2*(1 if fl==0 else -1),0),rz=np.pi if fl else 0)); x+=w
        if k in(7,9): boxes(m,[wd*.2,.2,2.4],[5,3,.12],'bk_corr_rust'); m.light([-3,0,4.2],(1,.55,.24),30,.1,cone=80,rng=18); boxes(m,[-3,0,4.3],[.3,.3,.1],'lamp_warm')
    elif k==10:  # rounded corner block with rooftop shacks
        P=A([[-10,-9],[5,-9],[8,-8],[10,-5],[10,9],[-10,9]],float); walkup(m,P,r,'lo_ochre',5,0,first=('shack','shack','tank','laundry'),dens=2.4); z=4+3.2*np.arange(5); Q=A([[-10,-9],[5,-9],[8,-8],[10,-5],[10,9]]); ring(m,P,-.05,1.05,z-.05,.14,'lo_ochre_w'); [rail(m,offset(P,1.),q+.09,h=.95,o=0,closed=True,step=1.1,mid=2) for q in z]
    elif k==11:  # tall narrow tube houses, five in a row
        x=-13
        for j in range(5): w=r.uniform(4.4,5.8); n=int(r.integers(4,8)); s=Mesh(); walkup(s,rect(w-.05,15),r,r.choice(['lo_mint','lo_plaster','lo_ochre','lo_slate','lo_brick']),n,1,first=('shack' if j%2 else 'drums','laundry'),dens=2.,enc=.3); m.merge(s,xform((x+w/2,r.uniform(-.4,.4),0))); x+=w
        blade(m,[-6,-7.8,8],(0,-1),(1,0),.8,4.,'bk_sign_magenta')
    elif k==12:  # courtyard block
        P=comb(32,26,[0],12,15,back=False); walkup(m,P,r,'lo_slate',4,0,first=('core','core','garden','garden','sky','tank'),dens=1.3); boxes(m,[0,-7,.25],[8,5,.5],'concrete'); shrub(m,(0,-7,.5),2.4,5.5,r,220,'bk_leaf_d'); beams(m,[0,-7,0],[0,-7,3],.3,'bk_tank_wd'); m.light([0,-10.6,3.6],(1,.55,.24),28,.1,cone=80,rng=18); boxes(m,[0,-10.6,3.7],[.3,.3,.1],'lamp_warm')
    else:        # low flat district hall with lean-tos and a big roof
        P=rect(28,18); walkup(m,P,r,'lo_plaster',2,0,first=('ahu','duct','sky','sky','solar'),dens=1.4); S=Mesh(); walls(S,rect(9,18),0,3,'lo_brick'); lowroof(S,rect(9,18),9.9,r,'lo_brick_w',('tank','shack')); wallstuff(S,rect(9,18),0,3,'lo_brick',r); m.merge(S,xform((18.6,0,0))); slabq(m,[-19,-8,3],[-14,-8,4],[-14,8,4],[-19,8,3],.08,'bk_corr_green'); beams(m,[[-18.6,y,0] for y in(-7.5,0,7.5)],[[-18.6,y,3] for y in(-7.5,0,7.5)],.14,'bk_steel')
    return out(f'low_{i:02d}',m,'low')
# ============================================================ far silhouettes (under 400 triangles)
def far(i,seed=0):
    r=np.random.default_rng(11000+i+seed*97); m=Mesh(); k=i%10
    def top(P,z,h,mat='bk_roof_a'): lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; w=hi-lo; boxes(m,[[c[0],c[1],z+h/2],[c[0]+w[0]*.22,c[1]-w[1]*.2,z+h*.3],[c[0]-w[0]*.27,c[1]+w[1]*.18,z+h*.22]],[[w[0]*.34,w[1]*.36,h],[w[0]*.2,w[1]*.2,h*.6],[w[0]*.16,w[1]*.22,h*.44]],'concrete_dark',bottom=False,top=mat); ring(m,P,-.3,.1,z-.05,1.2,'concrete_dark',inner=True,bottom=False)
    def tw(P,z,n,mat): z1=walls(m,P,z,n,mat); m.cap(P,z1,'bk_roof_a'); return z1
    if k==0: P=notch(26,26,7,7); z=tw(P,0,30,'fa_tile'); top(P,z,6)
    elif k==1: P=comb(46,18,[0],6,5); z=tw(P,0,24,'fa_warm'); top(P,z,5)
    elif k==2: P=rect(36,30); z=tw(P,0,32,'fa_off'); Q=rect(28,22); ring(m,P,-.2,.2,z-.4,1.,'metal_dark'); z=tw(Q,z,6,'fa_off'); ring(m,Q,-.1,.12,z-.9,.5,'bk_crown_white'); top(Q,z,7); beacon(m,[(0,0,z+7)])
    elif k==3: P=rect(22,20); z=tw(P,0,19,'fa_grey'); top(P,z,5)
    elif k==4: P=chamfer(38,38,6); z=tw(P,0,38,'fa_cool'); Q=chamfer(30,30,5); z=tw(Q,z,17,'fa_cool'); ring(m,Q,-.2,.2,z-.3,.8,'bk_crown_cool'); top(Q,z,9); beams(m,[0,0,z+8],[0,0,z+26],.7,'metal_dark'); beacon(m,[(0,0,z+26)])
    elif k==5: 
        for x,n in((-19,27),(17,31)): P=at(rect(22,18),x,0); z=tw(P,0,n,'fa_warm'); top(P,z,5)
        m.prism(rect(66,32),0,8,'fa_warm_w','bk_roof_b')
    elif k==6: P=rect(60,17); z=tw(P,0,20,'fa_tile'); top(P,z,5); boxes(m,[-14,2,z+2.4],[7,7,4.8],'concrete_dark',top='bk_roof_b')
    elif k==7: P=hexa(40,30,8); z=tw(P,0,44,'fa_cool'); ring(m,P,-.3,.1,z,5,'metal_dark',inner=True,bottom=False); ring(m,P,-1.2,-.9,z+.2,.3,'bk_crown_warm',bottom=False); top(P,z,8); beacon(m,[(14,0,z+5)])
    elif k==8: P=notch(30,24,4,4); z=tw(P,0,41,'fa_grey'); top(P,z,7); boxes(m,[0,0,z+7.6],[7,7,1.2],'concrete_dark'); beams(m,[2,0,z+7],[2,0,z+17],.4,'metal_dark')
    else: P=rect(30,30); z=tw(P,0,26,'fa_off'); Q=rect(22,22); z=tw(Q,z,20,'fa_off'); R=rect(14,14); z=tw(R,z,9,'fa_off'); ring(m,R,-.1,.15,z-.6,.6,'bk_crown_warm'); boxes(m,[0,0,z+3],[7,7,6],'concrete_dark'); beams(m,[0,0,z+6],[0,0,z+30],.8,'metal_dark'); beacon(m,[(0,0,z+30)])
    return out(f'far_{k:02d}',m,'far')
KINDS=dict(office=(office,16),resi=(resi,16),stone=(stone,10),podium=(podium,8),low=(low,46),far=(far,10))
def library(seed=0):
    """all 74 buildings: dicts name, mesh, kind, w, d, h"""
    return [f(i,seed) for f,n in KINDS.values() for i in range(n)]
def show(kind,ids,seed=0):
    """preview helper: list of meshes of one kind"""
    ids=[ids] if isinstance(ids,int) else ids; return [KINDS[kind][0](i,seed)['mesh'] for i in ids]

def demo_city(kind='low',nx=6,ny=5,seed=0,pitch=0):
    """preview helper: a small quarter merged into one mesh. kind low|mix|core"""
    r=np.random.default_rng(seed+5); m=Mesh(); c={}; pool=dict(low=[('low',i) for i in range(14)]+[('stone',i) for i in(1,3,5,8)],mix=[('low',i) for i in range(14)]+[('resi',i) for i in(4,5,9,13,15,1)]+[('stone',i) for i in range(10)],core=[('office',i) for i in range(16)]+[('stone',2),('podium',2),('podium',6),('resi',3)])[kind]; order=[pool[i] for i in r.permutation(len(pool))]; y=0
    for a in range(ny):
        x=0; row=0
        for b in range(nx):
            k=order[(a*nx+b)%len(order)]; c.setdefault(k,KINDS[k[0]][0](k[1],0)); d=c[k]; m.merge(d['mesh'],xform((x+d['w']/2,y+d['d']/2,0))); x+=d['w']+(1.5 if b%3!=2 else 13); row=max(row,d['d'])
        y+=row+(14 if a%2 else 5)
    v=m.arrays()[0]; print('quarter',v.min(0),v.max(0)); return m
