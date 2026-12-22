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
    def clear(a,b):
        u,v=(Vector(builder.position(pt)) for pt in (a,b))
        assert tree.ray_cast(u,v-u,(v-u).length)[0] is None,(a,b)
    p=builder.plan
    for x,y,k in p.ramps:
        for i in range(9):
            clear((x+1,y+i,k*5+1.7+i*5/9),(x+1,y+i+1,k*5+1.7+(i+1)*5/9))
    for x,y in p.spirals:
        route=[]
        for i in range(17):
            if i<=4:a,b=i,-4
            elif i<=12:a,b=4,i-8
            else:a,b=16-i,4
            route.append((x+a,y+b,1.7+i*5/16))
        for a,b in zip(route,route[1:]):clear(a,b)
    if p.well:
        x,y=p.well
        clear((x+.5,y+.5,3),(x+.5,y+.5,-3))
        clear((x+.5,y+.5,-3),(x+.5,y+5,-3))
    for (x,y,k),(kind,r) in p.sockets.items():
        if kind=='toad':
            for j in range(-5,6):
                clear((x+.5,y+j,2),(x+.5,y+j+1,2))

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

seen_layouts=set()
for detail,seed,scale in [(2,17,1),(1,0,.05),(3,42,1.5),(4,683,20)]:
    for i,name in enumerate(names):
        cfg=SimpleNamespace(index=i,preset=name,seed=seed,scale=scale,geometry=detail,
                            arch=detail,interior=min(detail,3),terrain=detail,decor=detail,
                            bright=1.15,res=288,mode='ONE')
        builder=Builder(cfg)
        # Compare the actual occupied bays, independently of UVs and warping.
        signature=frozenset(key for key in builder.plan.solid if key[2]>=0)
        assert signature not in seen_layouts
        seen_layouts.add(signature)
        assert builder.plan.solid==Builder(cfg).plan.solid
        before=set(bpy.context.scene.objects)
        for stage in builder.run():
            assert len(set(bpy.context.scene.objects)-before)==(0 if stage=="Painting atlas" else 1)
        obj,=set(bpy.context.scene.objects)-before
        print(name,detail,len(obj.data.polygons),flush=True)
        verify(obj.data,builder)
        bpy.data.objects.remove(obj,do_unlink=True)
