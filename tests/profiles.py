"""Run in Blender to check the reconstructed profiles before atlas assembly."""
from pathlib import Path
import sys
from types import SimpleNamespace
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.build import names,generate,surface

for seed in (17,2,0,42,1):
    for index,name in enumerate(names):
        world=generate(SimpleNamespace(seed=seed,index=index))
        ids={}
        faces=[[ids.setdefault(pt,len(ids)) for pt in poly] for poly,t in surface(world)]
        # Match the fixed quad diagonal used on export.
        triangles=[(f[0],f[k-1],f[k]) for f in faces for k in range(2,len(f))]
        tree=BVHTree.FromPolygons(list(ids),triangles,all_triangles=True)
        for a,b in tree.overlap(tree):
            if a<b:
                assert set(triangles[a]).intersection(triangles[b]),(seed,name,a,b)
    print('Checked',seed,flush=True)
