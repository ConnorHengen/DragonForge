"""Run from the repository root with blender -b --factory-startup --python-exit-code 1 -P tests/topology.py"""
import sys
from pathlib import Path
from types import SimpleNamespace
import bpy
import bmesh
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.build import Builder,names

def verify(mesh):
    assert not mesh.validate()
    assert len(mesh.loops)==len(mesh.uv_layers.active.data)==len(mesh.color_attributes['Light'].data)
    assert all(0<=c<=1 for uv in mesh.uv_layers.active.data for c in uv.uv)
    assert mesh.materials[0].node_tree.nodes.get('Image Texture').image.packed_file
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(v.is_manifold for v in bm.verts)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    seen=set()
    stack=[next(iter(bm.faces))]
    while stack:
        face=stack.pop()
        if face in seen:continue
        seen.add(face)
        stack.extend(g for e in face.edges for g in e.link_faces)
    assert len(seen)==len(bm.faces)
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    for a,b in tree.overlap(tree):
        if a<b:
            assert set(bm.faces[a].verts).intersection(bm.faces[b].verts),(a,b)
    bm.free()

for detail,seed,scale in [(2,17,1),(1,0,.05),(3,42,1.5),(4,683,20)]:
    for i,name in enumerate(names):
        cfg=SimpleNamespace(index=i,preset=name,seed=seed,scale=scale,geometry=detail,
                            arch=detail,interior=min(detail,3),terrain=detail,decor=detail,
                            bright=1.15,res=288,mode='ONE')
        builder=Builder(cfg)
        before=set(bpy.context.scene.objects)
        for stage in builder.run():
            assert len(set(bpy.context.scene.objects)-before)==1
        obj,=set(bpy.context.scene.objects)-before
        print(name,detail,len(obj.data.polygons),flush=True)
        verify(obj.data)
        bpy.data.objects.remove(obj,do_unlink=True)
