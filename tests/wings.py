"""Sample upper guest corridors, bedroom doorways and mall venue ramps."""
from pathlib import Path
from types import SimpleNamespace
import sys
from math import ceil,dist
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.model import surface
from dragonforge.worlds import generate
from dragonforge.contours import mix

def trace(path):
    for a,b in zip(path,path[1:]):
        n=ceil(dist(a,b)*5)
        for j in range(n+1):
            x,y,z=mix(a,b,j/n)
            origin=Vector((x,y,z+.24))
            hit=tree.ray_cast(origin,Vector((0,0,-1)),.45)[0]
            assert hit is not None and abs(hit.z-z)<.2,(seed,index,x,y,z,hit)
            assert tree.ray_cast(origin,Vector((0,0,1)),1.4)[0] is None,(seed,index,origin)

for seed in (17,0,2,42,1):
    for index in (0,1):
        q=generate(SimpleNamespace(index=index,seed=seed))
        ids={}
        fs=[[ids.setdefault(p,len(ids)) for p in f] for f,t in surface(q)]
        tree=BVHTree.FromPolygons(list(ids),fs)
        if index==0:
            assert len(q.rooms) in (6,8,10)
            for x,y,z in q.rooms:
                u=2.3 if x>0 else -2.3
                trace([(u,64,11.1),(u,76,11.07),(u,82,12.27),
                       (u,88,13.47),(u,94,14.07)])
                trace([(u,y,z-.045),(x,y,z)])
        else:
            for x,y,z in q.venues:
                dx,dy=(0,1) if y else (1 if x>0 else -1,0)
                trace([(x-dx*t,y-dy*t,h) for t,h in [(15,7.07),(11,7.09),(1,z),(0,z)]])
        print('Checked',index,seed,len(q.rooms if index==0 else q.venues))
