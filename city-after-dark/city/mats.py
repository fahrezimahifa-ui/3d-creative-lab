"""Material registry. mat(name, type, ...) registers; meshes refer to materials by NAME. Shader types live in shaders/mats.slang."""
import numpy as np
T=dict(pbr=0,facade=1,water=2,asphalt=3,screen=4,sign=5,leaf=6,glass=7,paint=8,emit=9,paver=10,shop=11,stone=12)
DT=np.dtype([('type','<u4'),('flags','<u4'),('rough','<f4'),('metal','<f4'),('col','<f4',3),('f0','<f4'),('col2','<f4',3),('emit','<f4'),('ecol','<f4',3),('vary','<f4'),('p','<f4',16)])
REG={}
def mat(name,type='pbr',col=(.5,.5,.5),rough=.6,metal=0.,f0=.04,col2=(.1,.1,.1),emit=0.,ecol=(1,1,1),vary=0.,p=(),nee=False,wet=True):
    """nee=True: this emitter is ALSO represented by Mesh.light() entries, so diffuse bounces must not count it twice. wet: darkens/shines when raining"""
    r=np.zeros((),DT); r['type']=T[type]; r['flags']=(1 if nee else 0)|(2 if wet else 0); r['rough']=rough; r['metal']=metal; r['col']=col; r['f0']=f0; r['col2']=col2; r['emit']=emit; r['ecol']=ecol; r['vary']=vary; q=np.zeros(16,np.float32); q[:len(p)]=p; r['p']=q; REG[name]=r; return name
def facade(name,col=(.3,.3,.3),rough=.7,bay=3.2,floor=3.6,winx=.72,winy=.6,sill=.24,mull=2,lit=.35,span=1,corr=0.,temp=0,recess=.15,mw=.05,wavy=.02,strength=1.,transom=0.,frame=(.08,.08,.09),f0=.06,emit=1.,metal=0.,type='facade',wash=0.,washc=(0,0,0)):
    """Window-grid facade with real ray-traced-looking rooms behind each pane. Mesh UV must be metres: u along the wall, v = height above the building's own ground.
    bay/floor: cell size m. winx/winy: glazed fraction of the cell. sill: bottom of the glass as fraction of the floor height. mull: panes per window. lit: share of lit rooms at night. span: bays per room (office 3-8). corr 0..1: whole floors on/off together (office .5-.9).
    temp: 0 residential warm, 1 office neutral, 2 office cool, 3 mixed. recess: window set back in metres. mw: mullion half width m. wavy: pane tilt (reflections look real at .01-.03). f0: glass reflectance (.05 clear, .15-.35 coated curtain wall)."""
    # wash: the wall is lit from below, new row of fixtures every `wash` metres, washc = colour and strength. Negative = only on some buildings (chosen by seed)
    return mat(name,type,col,rough,metal,f0,frame,emit,washc if wash else (1,1,1),0.,(bay,floor,winx,winy, sill,mull,lit,span, corr,temp,recess,mw, wavy,strength,transom,wash))
def table(names): return np.array([REG[n] for n in names],DT)
# ---- shared basics (modules may add their own with a module prefix) -----------------
mat('concrete',col=(.32,.31,.30),rough=.85,vary=.5); mat('concrete_dark',col=(.14,.14,.145),rough=.8,vary=.5); mat('roof',col=(.13,.13,.135),rough=.9,vary=.7); mat('roof_light',col=(.30,.30,.29),rough=.9,vary=.6)
mat('metal_dark',col=(.05,.05,.055),rough=.4,metal=.6,vary=.2); mat('metal',col=(.45,.46,.48),rough=.32,metal=.9,vary=.2); mat('metal_white',col=(.62,.63,.64),rough=.4,metal=.1,vary=.15); mat('bronze',col=(.32,.19,.09),rough=.35,metal=.9,vary=.2); mat('gold',col=(.75,.50,.20),rough=.28,metal=1.); mat('black',col=(.012,.012,.013),rough=.5); mat('rust',col=(.22,.10,.05),rough=.8,vary=.6)
mat('glass',type='glass',col=(.92,.95,.95),f0=.05,vary=.01); mat('glass_tint',type='glass',col=(.35,.40,.42),f0=.07,vary=.012); mat('glass_wet',type='glass',col=(.92,.95,.95),f0=.05,vary=.01,p=(1,))
mat('stone',type='stone',col=(.46,.42,.36),rough=.75,p=(1.2,.55)); mat('stone_dark',type='stone',col=(.20,.19,.18),rough=.7,p=(1.0,.5)); mat('stone_plain',type='stone',col=(.46,.42,.36),rough=.7,p=(0,0)); mat('brick',type='stone',col=(.26,.12,.075),rough=.85,p=(.24,.075))
mat('asphalt',type='asphalt',col=(.055,.055,.058),rough=.88,p=(0,0,0,0,.50,.42)); mat('paver',type='paver',col=(.17,.165,.16),rough=.75,p=(.9,.6,0,0,.56,.5)); mat('paver_small',type='paver',col=(.20,.185,.17),rough=.75,p=(.3,.2,0,0,.56,.5)); mat('curb',type='stone',col=(.30,.30,.29),rough=.8,p=(1.,.4)); mat('road_paint',col=(.62,.61,.57),rough=.6,vary=.6); mat('road_paint_y',col=(.62,.42,.08),rough=.6,vary=.6)
mat('grass',col=(.035,.06,.018),rough=.95,vary=.7); mat('soil',col=(.06,.045,.03),rough=.95,vary=.5); mat('water',type='water',col=(.01,.02,.02),wet=False)
for n,k in dict(warm=(1,.52,.20),amber=(1,.40,.09),white=(1,.86,.70),cool=(.72,.86,1.12),cyan=(.05,.75,1.1),blue=(.08,.22,1.25),violet=(.50,.12,1.2),magenta=(1.1,.06,.62),red=(1.2,.05,.035),pink=(1.1,.25,.55),green=(.08,1.,.45)).items():
    mat('emit_'+n,type='emit',ecol=k,emit=6.,wet=False); mat('emit_dim_'+n,type='emit',ecol=k,emit=1.6,wet=False); mat('lamp_'+n,type='emit',ecol=k,emit=40.,nee=True,wet=False); mat('chase_'+n,type='emit',ecol=k,emit=6.,p=(2,.05,.8),wet=False)
mat('beacon_red',type='emit',ecol=(1.2,.04,.02),emit=60.,p=(1,),wet=False)
