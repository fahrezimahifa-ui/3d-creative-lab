"""The film: nine shots, one night. Every shot is a function of its own time u (seconds), so any frame can be rendered alone."""
import numpy as np, os, city as C, sets
sets_=sets   # the constructor argument has the same name
FPS=24
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def path(K,x):
    """Catmull-Rom through key poses, x 0..1"""
    K=np.asarray(K,float); n=len(K)-1; P=np.vstack([2*K[0]-K[1],K,2*K[-1]-K[-2]]); q=np.clip(x,0,1)*n; i=min(int(q),n-1); t=q-i; a,b,c,d=P[i:i+4]; return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
def drift(x,s=.12):
    """nearly linear camera travel with soft ends (a drone never starts from zero on screen)"""
    return x+(ease(x)-x)*s
class Shot:
    def __init__(s,name,dur,sky,cam,look,fov,build,env,gr,t0=0.,fovs=None,sets=()): s.__dict__.update(name=name,dur=dur,sky=sky,cam=cam,look=look,fov=fov,build=build,env=env,gr=gr,t0=t0,fovs=fovs,sets=sets or (sets_.boulevards,))
    def pose(s,u): x=drift(u/s.dur); return path(s.cam,x),path(s.look,x),(s.fov if s.fovs is None else s.fovs[0]+(s.fovs[1]-s.fovs[0])*ease(u/s.dur))
S={}
FOGROOFS=[(0,742,-1010,24,176),(3,668,-985,31,150),(1,838,-960,18,140),(4,600,-900,28,128),(2,905,-1035,12,158)]
SUNROOFS=[(1,262,-1115,12,168),(4,352,-1085,20,150),(0,205,-1050,8,140),(0,420,-1120,16,162),(3,300,-985,25,122)]
def shot(*a,**k): S[a[0]]=Shot(*a,**k)
shot('S01',7.0,'crimson',[(690,-520,64),(640,-470,72)],[(262,930,176),(230,930,172)],31.5,dict(cam=(665,-500,70),boats=[(q[0],q[1],(40 if q[:2]==('cruise',1) else q[2]),*q[3:]) for q in C.FLEET]),dict(fog=.00007,fogH=150,glow=.14,ambK=.35,skyFog=.25,wave=.6,skyScale=.52,lit=1.0,fogCol=(.040,.018,.016)),dict(ev=.68,sat=.97,split=((.015,-.004,.02),(0.,0.,0.))))
shot('S02',6.5,'violet',[(1500,-420,150),(1440,-392,146)],[(-200,720,110),(-240,730,112)],34,dict(cam=(1470,-400,150)),dict(fog=.00006,fogH=150,glow=.4,ambK=.5,skyFog=.25,wave=.5,lit=.85,fogCol=(.035,.025,.045)),dict(ev=.75,split=((-.03,0.,.05),(0.,0.,0.))),t0=20,sets=(sets.boulevards,lambda sc:sets.corner_view(sc,(1451,-422,139),47),))
shot('S03',6.5,'neon',[(1010,40,13),(945,58,15)],[(210,610,108),(180,610,110)],40,dict(cam=(975,50,14)),dict(fog=.00005,fogH=150,glow=.35,ambK=.6,skyFog=.5,wave=.5,fogCol=(.004,.007,.014)),dict(ev=1.15,gain=(.95,1.,1.10),sat=1.10),t0=40)
w_=lambda x,y,z:(*[float(q) for q in C.l2w(np.array([x,y],float))],z)
shot('S04',6.5,'blue',[w_(-10,-610,118),w_(-10,-470,126),w_(-4,-330,140)],[w_(-20,-60,122),w_(-30,60,128),w_(-60,190,140)],52,dict(cam=w_(-10,-470,125),near=300),dict(fog=.00007,fogH=150,glow=.3,ambK=.6,skyFog=.5,wave=.5,fogCol=(.012,.016,.028)),dict(ev=.85,sat=1.06),t0=50)
shot('S07',6.5,'moon',[(1080,-560,175),(1020,-530,180)],[(80,820,205),(20,820,205)],34,dict(cam=(1050,-540,175)),dict(fog=.00004,fogH=150,glow=.4,ambK=.6,skyFog=.2,wave=.4,fogCol=(.004,.006,.013),moon=1.25),dict(ev=1.),t0=120)
shot('S08',6.5,'fog',[(820,-1120,215),(790,-1060,212)],[(40,700,130),(10,700,132)],33,dict(cam=(800,-1090,215),lit=.7),dict(fog=.00006,fogH=140,glow=.3,ambK=.5,skyFog=.4,wave=.4,fogCol=(.05,.06,.085),bank=0.),dict(ev=.6),t0=150,sets=(sets.boulevards,lambda sc:sets.roofs(sc,FOGROOFS),))
shot('S09',7.0,'morning',[(330,-1230,205),(300,-1180,214)],[(40,700,165),(20,700,168)],35,dict(cam=(315,-1200,210),lit=.6,lamps=False),dict(lit=.04,fog=.000062,fogH=520,glow=0.,skyFog=.40,ambK=.72,wave=.5,fogCol=(.42,.46,.56),volL=0.),dict(ev=-.45,gain=(.965,1.,1.06),contrast=1.18,sat=1.16),t0=180,sets=(sets.boulevards,lambda sc:sets.roofs(sc,SUNROOFS),sets.hills))
A_=lambda core,rot:(lambda x,y,z:tuple(sets.Street(None,core,rot).world(x,y,z)))
a_=A_((C.AVX,-400),0); b_=A_((200,C.AVY),90)
shot('S05',7.0,'rain',[a_(-11.2,-8,1.9),a_(-11.0,1.5,2.0)],[a_(-2.,40,6.4),a_(-1.4,50,6.6)],42,dict(cam=a_(-11,-4,2),far_r=5200,near=260),dict(fog=.00012,fogH=110,glow=.16,ambK=.5,skyFog=.6,wet=1.,rain=1.,fogCol=(.006,.008,.013)),dict(ev=.42,gain=(.87,1.,1.20),contrast=1.12,sat=1.06,split=((-.05,-.005,.07),(.01,0.,-.01))),t0=60,sets=(lambda sc:sets.boulevards(sc,A=((-20,900),)),sets.rail_street))
shot('S06',6.5,'rain',[b_(-12.6,-9,1.75),b_(-12.2,.5,1.85)],[b_(-9.5,40,6.6),b_(-9.0,50,6.8)],42,dict(cam=b_(-8,-4,2),far_r=5200,near=260),dict(fog=.00012,fogH=110,glow=.16,ambK=.5,skyFog=.6,wet=1.,rain=1.,fogCol=(.006,.008,.013)),dict(ev=.35,gain=(.89,1.,1.17),contrast=1.12,sat=1.06,split=((-.05,-.005,.07),(.01,0.,-.01))),t0=90,sets=(lambda sc:sets.boulevards(sc,B=((-760,-360),(240,760))),sets.arcade_street))
# five aerial shots look at the same finished city, so it is built once
BOATS=[(q[0],q[1],(40 if q[:2]==('cruise',1) else q[2]),*q[3:]) for q in C.FLEET]
def aerial(sc): sets.boulevards(sc); sets.corner_view(sc,(1451,-422,139),47); sets.roofs(sc,FOGROOFS); sets.roof_work(sc,742,-1010,C.GZ+176.2,24)
for n_ in ('S01','S02','S03','S07','S08'): S[n_].skey='aerial'; S[n_].build=dict(cam=(1000,-450,120),near=520,boats=BOATS); S[n_].sets=(aerial,)
S['S08'].env['lit']=.7
