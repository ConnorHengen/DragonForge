"""Check five seeds per preset in background Blender without baking textures."""
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dragonforge.build import Builder, names

for i, name in enumerate(names):
    if "--places" in sys.argv and i not in (0,1,4):continue
    routes = set()
    for seed in (17, 42, 0, 1, 2):
        print("Checking", name, seed, flush=True)
        cfg = SimpleNamespace(seed=seed, index=i, preset=name, scale=1, arch=2,
                              interior=2, geometry=2, terrain=2, decor=2, bright=1, distortion=10)
        b = Builder(cfg)
        routes.add(repr(b.site if b.site else b.design[3]))
        b.mesh = lambda *args: 1
        b.attributes = lambda g: ()
        for stage in range(12):
            b.stage(stage)
        ids = {}
        faces = [[ids.setdefault(p, len(ids)) for p in poly] for poly, _ in b.faces]
        edges = Counter(tuple(sorted((poly[k-1], p))) for poly in faces for k, p in enumerate(poly))
        assert set(edges.values()) == {2}
        tree = BVHTree.FromPolygons(list(ids), faces)
        u, w = map(Vector, b.overlook)
        if not b.site:assert tree.ray_cast(u, w-u, (w-u).length)[0] is None
        assert all(set(faces[a]).intersection(faces[d]) for a, d in tree.overlap(tree) if a < d)
    assert len(routes) == 5, name
