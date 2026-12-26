"""test compositions for flora.py (previews only)"""
from mesh import *; import flora as F
def walk():
    """small pavement scene: lit tree, autumn tree, conifer, verge, hedge, planter, pots, litter"""
    m=Mesh(); m.merge(F.lit_tree(1),xform((0,2,0))); m.merge(F.autumn_tree(1),xform((9.5,3,0),1.)); m.merge(F.conifer(0),xform((15.5,6,0)))
    m.merge(F.grass_strip(8.),xform((3.,1.9,0))); m.merge(F.hedge(5.),xform((4.6,4.6,0))); m.merge(F.planter_box(2.4,seed=1),xform((5.6,-.6,0),.12)); m.merge(F.terrace_plants(1),xform((-3.4,.2,0),.2)); m.merge(F.fallen_leaves(12,3.4,420,1,1.),xform((3,-.6,0))); m.merge(F.shrub(1),xform((-1.8,3.6,0))); m.merge(F.shrub(2),xform((8.6,1.,0))); return m
def far():
    m=Mesh(); rng=np.random.default_rng(3)
    for i in range(9): m.merge(F.park_tree_far(i%3),xform((i*11-44+rng.normal(),rng.normal()*2,0),rng.uniform(0,6.28),rng.uniform(.9,1.1)))
    for i in range(3): m.merge(F.park_tree(i),xform((i*13-13,-55,0),i*2.))
    return m
