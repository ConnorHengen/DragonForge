"""Run from the repository root with blender -b --factory-startup --python-exit-code 1 -P tests/topology.py"""
import sys
from pathlib import Path
from types import SimpleNamespace
import bpy
import bmesh
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.build import Builder,names

def route_checks(tree,builder):
    """Check actual clearances in world space through every perimeter threshold."""
    from mathutils import Vector
    from dragonforge.perimeter import drawings,point
    def clear(a,b):
        a=Vector(builder.position(a))
        b=Vector(builder.position(b))
        hit=tree.ray_cast(a,b-a,(b-a).length)[0]
        assert hit is None,(builder.c.preset,a,b,hit)
    for side,section in enumerate(drawings[builder.c.index]):
        for u in section.doors:
            for offset in (-.25,.25):
                clear(point(side,u+offset,-.6,1.8),point(side,u+offset,2.6,1.8))
        for x,y in zip(sorted(section.doors),sorted(section.doors)[1:]):
            for u in range(x,y):
                clear(point(side,u,2.6,1.8),point(side,u+1,2.6,1.8))
    for sign,starts in ((-1,builder.west),(1,builder.east)):
        for start in starts:
            for x in range(9,27):
                clear((sign*x,start+1,6.8),(sign*(x+1),start+1,6.8))
    for x,z,start in [(-8,0,6),(6,5,6),(builder.g,0,-21)]:
        for i in range(9):
            clear((x+1,start+i,z+1.8+5*i/9),(x+1,start+i+1,z+1.8+5*(i+1)/9))

def verify(mesh,builder):
    assert not mesh.validate()
    assert len(mesh.loops)==len(mesh.uv_layers.active.data)==len(mesh.color_attributes['Light'].data)
    assert all(0<=c<=1 for uv in mesh.uv_layers.active.data for c in uv.uv)
    assert len(mesh.materials)==1
    nodes=mesh.materials[0].node_tree.nodes
    assert nodes.active.image.packed_file and nodes.active.interpolation=='Closest'
    import numpy as np
    uv=np.empty(len(mesh.loops)*2,np.float32)
    mesh.uv_layers.active.data.foreach_get('uv',uv)
    assert all(len(face.vertices)==3 and face.material_index==0 for face in mesh.polygons)
    uv=uv.reshape(-1,3,2)*[4,8]
    assert (np.floor(uv)==np.floor(uv[:,:1,:])).all()
    assert (uv%1>=4/72).all() and (uv%1<=68/72).all()
    u,v=(uv[:,1]-uv[:,0]),(uv[:,2]-uv[:,0])
    assert (np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])>1e-8).all()
    assert len(mesh.uv_layers)==1 and len(mesh.color_attributes)==1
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
    route_checks(tree,builder)
    bm.free()

for detail,seed,scale in [(2,17,1),(1,0,.05),(3,42,1.5),(4,683,20)]:
    for i,name in enumerate(names):
        cfg=SimpleNamespace(index=i,preset=name,seed=seed,scale=scale,geometry=detail,
                            arch=detail,interior=min(detail,3),terrain=detail,decor=detail,
                            bright=1.15,res=288,mode='ONE')
        builder=Builder(cfg)
        before=set(bpy.context.scene.objects)
        for stage in builder.run():
            assert len(set(bpy.context.scene.objects)-before)==(0 if stage=="Painting atlas" else 1)
        obj,=set(bpy.context.scene.objects)-before
        print(name,detail,len(obj.data.polygons),flush=True)
        verify(obj.data,builder)
        bpy.data.objects.remove(obj,do_unlink=True)
