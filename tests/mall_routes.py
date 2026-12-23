"""Blender geometry probes for the mall's ramps, balconies and wings."""
from pathlib import Path
from types import SimpleNamespace
import sys
from math import dist,ceil
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.model import surface
from dragonforge.worlds import generate
from dragonforge.contours import mix

def check(seed):
    q=generate(SimpleNamespace(index=1,seed=seed))
    ids={}
    faces=[[ids.setdefault(v,len(ids)) for v in poly] for poly,t in surface(q)]
    tree=BVHTree.FromPolygons(list(ids),faces)
    def probe(p):
        x,y,z=p
        hit=tree.ray_cast(Vector((x,y,z+.24)),Vector((0,0,-1)),.45)[0]
        assert hit is not None and abs(hit.z-z)<.15,(seed,p,hit)
        assert tree.ray_cast(hit+Vector((0,0,.02)),Vector((0,0,1)),1.58)[0] is None
    def trace(path):
        for a,b in zip(path,path[1:]):
            n=ceil(dist(a,b)*4)
            for i in range(n+1):probe(mix(a,b,i/n))
    _,_,w,d,*_=q.districts[0]
    for ramp in q.ramps:
        x,y,z=ramp[0]
        _,v,_=ramp[-1]
        trace([(x,.88*d*(1 if y>0 else -1),7),*ramp,(x,v+(-1 if y>0 else 1),0)])
    trace([(x*w*.9,y*d*.88,7) for x,y in [(1,1),(-1,1),(-1,-1),(1,-1),(1,1)]])
    for x,y,z in q.wings:
        trace([(0,d*.88,z) if y else ((1 if x>0 else -1)*w*.9,0,z),(x,y,z)])
    return q.anchor

print('Verified anchor variants',set(check(seed) for seed in range(12)))
