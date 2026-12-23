"""Seeded plans with explicit facade seams and open-air courts."""
from random import Random
from math import pi
from types import SimpleNamespace
names=['Haunted Hippo Hotel','Mummy Mau Mall','Tomb Toad Tomb',
       'Cursed Cobra Crypt','Voodoo Vulture Valley','JarHead Jungle',
       'Necro Nilecrocodile Nautical Marina','Skeletal Scarab Silos Farm']

def generate(c):
    rng=Random(6719*c.index+c.seed)
    q=SimpleNamespace(c=c,rng=rng,pitch=1,step=1)
    if c.index>=3:
        q.phase=rng.uniform(0,2*pi)
        q.swamp=c.index in (4,5)
        return q
    if c.index==1:
        w,d=rng.choice([(35,30),(39,27),(43,34)])
        q.districts=[(0,0,w,d,0,'mall')]
        q.phase=rng.random()*6
        q.anchor=rng.choice([(),(0,),(7,),(0,7)])
        return q
    q.phase=rng.uniform(0,2*pi)
    flip=rng.choice([-1,1])
    q.swamp=c.index==2
    # North-facing court edges are supplied by the landmark itself.
    if not q.swamp:
        sites=[(0,-64,21,17,0,'orchard'),(-37,-25,23,22,2,'maze'),
               (11,-21,25,19,1,'pond'),(51,-24,17,16,4,'stones'),
               (-58,13,14,14,5,'gazebo')]
        q.landmark=(0,48,rng.uniform(33,39),24,5,'hotel')
        path=[(-48,40),(-67,36),(-77,18),(-75,1),(-64,-11),(-65,-37),
              (-50,-54),(-28,-57),(-22,-79),(-7,-88),(17,-85),(28,-68),
              (31,-51),(58,-48),(74,-35),(72,-14),(54,7),(57,29),(45,39)]
    else:
        sites=[(-19,-77,19,16,1,'reeds'),(-47,-31,22,21,5,'ridge'),
               (4,-27,27,22,0,'falls'),(46,-42,19,18,4,'stones'),
               (31,-5,13,13,0,'palms')]
        q.landmark=(0,40,rng.uniform(28,33),25,-4,'tomb')
        path=[(-35,12),(-43,-2),(-63,-6),(-75,-24),(-68,-49),(-41,-61),
              (-43,-83),(-28,-100),(-7,-97),(7,-82),(7,-65),
              (29,-66),(48,-69),(68,-54),(71,-37),(58,-17),(49,1),(36,11)]
    # Exchange complete challenges between the two sides. Move their
    # corresponding terrain silhouette with them, never deform a facade.
    if rng.randrange(2):
        a,b=sites[1],sites[3]
        sites[1]=(*a[:2],*b[2:])
        sites[3]=(*b[:2],*a[2:])
    q.districts=[(flip*x+rng.uniform(-2,2),y+rng.uniform(-2,2),w,d,h,k)
                 for x,y,w,d,h,k in sites]
    q.front=[(x*flip+rng.uniform(-2,2),y+rng.uniform(-2,2)) for x,y in path[::flip]]
    q.rear=[(34,72),(40,90),(28,109),(12,111),(-12,111),(-22,109),
            (-36,94),(-33,79),(-29,71)]
    return q
