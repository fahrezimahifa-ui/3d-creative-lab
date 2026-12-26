from mesh import *; import mats as MT
MT.facade('demo_office',col=(.10,.11,.12),bay=1.5,floor=4.,winx=.94,winy=.80,sill=.12,mull=1,lit=.45,span=6,corr=.7,temp=1,recess=0.,mw=.04,wavy=.02,f0=.14)
MT.facade('demo_res',col=(.42,.36,.30),bay=3.4,floor=3.1,winx=.55,winy=.52,sill=.3,mull=2,lit=.45,span=1,corr=0,temp=0,recess=.22,mw=.05)
def towers():
    a=Mesh(); a.prism(rect(34,30),0,160,'demo_office','roof'); b=Mesh(); b.prism(rect(26,18),0,70,'demo_res','roof'); return [a,b]
