"""Sample a puppy-sized path to every threshold, without using a flight edge."""
from collections import deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from types import SimpleNamespace
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.build import Builder,names

def check(b):
    ids={}
    faces=[[ids.setdefault(p,len(ids)) for p in poly] for poly,t in b.faces]
    tree=BVHTree.FromPolygons(list(ids),faces)
    down=Vector((0,0,-1))
    # Probe the lowest floor below the gallery. Water tiles are traversed
    # on their surface. Sample at one-unit spacing and check the swept width.
    def floor(x,y):
        pt=Vector((x,y,3.25))
        found=None
        for _ in range(8):
            hit,n,i,_=tree.ray_cast(pt,down,11)
            if hit is None or hit.z < -7:break
            if n.z>.75:found=hit
            pt=hit+down*.01
        return found
    cache={}
    def sample(p):
        if p not in cache:cache[p]=floor(*p)
        return cache[p]
    targets={key:sum(map(Vector,pair),Vector())*.5 for key,pair in b.ports.items()}
    start=tuple(b.overlook[0][:2])
    queue=deque([start])
    seen={start}
    while queue and targets:
        x,y=queue.popleft()
        a=sample((x,y))
        assert a is not None,(x,y)
        for k,t in list(targets.items()):
            if (t-a).length<1.4:del targets[k]
        for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
            key=x+dx,y+dy
            if key in seen:continue
            d=sample(key)
            if d is None or abs(d.z-a.z)>.48:continue
            if any(tree.ray_cast(a+Vector((dy*r,-dx*r,h)),d-a,(d-a).length)[0] is not None
                   for r in (-.34,.34) for h in (.27,1.0)):continue
            seen.add(key)
            queue.append(key)
    assert not targets,targets

for i in (0,1,4):
    for seed in (17,0,1):
        b=Builder(SimpleNamespace(index=i,preset=names[i],seed=seed,geometry=2,distortion=10))
        b.mesh=lambda *args:1
        b.attributes=lambda group:()
        for stage in range(12):b.stage(stage)
        print(names[i],seed,flush=True)
        check(b)
