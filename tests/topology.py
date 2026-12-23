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
    from mathutils import Vector
    q=builder.world
    assert q.reached
    assert q.pillars and all(len(set(loop))==8 for loop in q.pillars)
    if builder.c.index==1:
        for ring,radius in ((q.oculus,14),(q.fountain,7)):
            assert all(abs(x*x+y*y-radius**2)<1e-5 for x,y,z in ring)
    for x,y,z in (q.entry,q.goal):
        a=Vector(builder.position((x*q.pitch,y*q.pitch,z*q.step+.48*q.step)))
        hit=tree.ray_cast(a,Vector((0,0,-1)),q.step*builder.c.scale)[0]
        assert hit is not None,(x,y,z)
        
def verify(mesh,builder):
    assert not mesh.validate()
    assert len(mesh.loops)==len(mesh.uv_layers.active.data)==len(mesh.color_attributes['Light'].data)
    assert all(0<=c<=1 for uv in mesh.uv_layers.active.data for c in uv.uv)
    assert len(mesh.materials)==1
    nodes=mesh.materials[0].node_tree.nodes
    assert nodes.active.image.packed_file and nodes.active.interpolation=='Closest'
    import numpy as np
    from dragonforge.art import repeat,trim
    image=nodes.active.image
    data=np.empty(len(image.pixels),np.float32)
    image.pixels.foreach_get(data)
    data=data.reshape(image.size[1],image.size[0],4)
    unit=image.size[0]//288
    period=64*unit//3
    for t in repeat|trim:
        x,y=(72*(t%4)+4)*unit,(72*(t//4)+4)*unit
        block=data[y:y+3*period,x:x+3*period]
        assert np.array_equal(block[:,:period],block[:,period:2*period])
        if t in repeat:assert np.array_equal(block[:period],block[period:2*period])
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
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), [tuple(tuple(v.co) for v in e.verts) for e in bm.edges if not e.is_manifold or not e.is_contiguous][:4]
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
            assert set(bm.faces[a].verts).intersection(bm.faces[b].verts),(a,b,bm.faces[a].calc_center_median(),bm.faces[b].calc_center_median())
    route_checks(tree,builder)
    bm.free()

atlas_hashes=set()
for seed in ((17,0,42) if '--extended' in sys.argv else (17,)):
    for index,name in enumerate(names):
        print(name,seed,flush=True)
        b=Builder(SimpleNamespace(seed=seed,index=index,preset=name,scale=1,
                                  res=288,mode='ONE',bright=1.15))
        list(b.run())
        ob,=b.results
        verify(ob.data,b)
        if seed==17:
            pixels=ob.data.materials[0].node_tree.nodes.active.image.pixels
            signature=hash(tuple(pixels[:]))
            assert signature not in atlas_hashes
            atlas_hashes.add(signature)
        bpy.data.objects.remove(ob,do_unlink=True)
