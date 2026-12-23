"""Check high outdoor walls, open sky and connected landmark thresholds."""
import sys
from pathlib import Path
from types import SimpleNamespace
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.worlds import generate
from dragonforge.model import surface
from dragonforge.contours import mix

for i in (0,2):
    variants=set()
    for seed in (0,1,2,17,42):
        q=generate(SimpleNamespace(index=i,seed=seed))
        ids={}
        faces=[[ids.setdefault(p,len(ids)) for p in f] for f,t in surface(q)]
        tree=BVHTree.FromPolygons(list(ids),faces)
        variants.add(tuple(site[-1] for site in q.districts))
        assert q.reached and len(q.walls)==(2 if i else 1)
        for bottom,top in q.walls:
            assert min(b[2]-a[2] for a,b in zip(bottom,top))>=10
            for j in range(1,len(bottom)-2):
                a,b=bottom[j:j+2]
                mid=Vector(mix(a,b,.5))
                normal=Vector((a[1]-b[1],b[0]-a[0],0)).normalized()
                # Shoot from the court towards each section at two elevations.
                for z in (1,9):
                    origin=mid+normal*.35+Vector((0,0,z))
                    assert tree.ray_cast(origin,-normal,3)[0] is not None,(i,seed,j,z)
        for pt in [q.entry]+([q.goal] if i else []):
            assert tree.ray_cast(Vector(pt)+Vector((0,0,2)),Vector((0,0,1)))[0] is None,(i,seed,pt,tree.ray_cast(Vector(pt)+Vector((0,0,2)),Vector((0,0,1))))
        if i:
            assert q.goal[1]>65
            assert tree.ray_cast(Vector((0,15,-2)),Vector((0,0,1)),25)[0] is not None
    assert len(variants)>1
    print('Verified outdoor preset',i)
