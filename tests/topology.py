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
    from math import hypot
    if builder.site:
        assert len(builder.ports)==2*len(builder.site[1])
        assert builder.jumps
        for a,b in builder.jumps:
            assert hypot(a[0]-b[0],a[1]-b[1])<=getattr(builder.c,'jump',3.5)
            assert abs(a[2]-b[2])<=getattr(builder.c,'jump_height',1.1)
            clear(tuple(v+(.8 if k==2 else 0) for k,v in enumerate(a)),
                  tuple(v+(.8 if k==2 else 0) for k,v in enumerate(b)))
        for route in builder.routes:
            for a,b in zip(route,route[1:]):clear(a,b)
        return
    assert len(builder.ports)==2*(len(builder.design[1])+2)
    assert builder.jumps and max(builder.slopes)<=getattr(builder.c,'grade',.28)
    clear(*builder.overlook)
    assert builder.landings[-1][2]-builder.landings[0][2]>6
    assert (0,99) in builder.ports and (1,99) in builder.ports
    for a,b in builder.jumps:
        assert hypot(a[0]-b[0],a[1]-b[1])<=getattr(builder.c,'jump',3.5)
        assert abs(a[2]-b[2])<1.5
        for i in range(8):
            def arc(j):
                t=j/8
                return tuple(u+(v-u)*t+(1.6+5*t*(1-t) if k==2 else 0) for k,(u,v) in enumerate(zip(a,b)))
            clear(arc(i),arc(i+1))
    for x,y,z in builder.landings:
        for dx,dy in ((-1,-1),(-1,1),(1,-1),(1,1)):
            p=Vector(builder.position((x+dx,y+dy,z+2.3)))
            hit=tree.ray_cast(p,Vector((0,0,-1)),2.4*builder.c.scale)[0]
            assert hit and abs(hit.z-z*builder.c.scale)<.01
    for route in builder.routes:
        for a,b in zip(route,route[1:]):clear(a,b)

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

seen_layouts=set()
cases=[(2,17,1)]
if "--hotel" in sys.argv:cases=[(2,k,1) for k in range(5)]
if "--extended" in sys.argv:cases.extend([(1,0,.05),(3,42,1.5),(4,683,20)])
for detail,seed,scale in cases:
    for i,name in enumerate(names):
        if "--places" in sys.argv and i not in (0,1,4):continue
        if "--hotel" in sys.argv and i!=4:continue
        cfg=SimpleNamespace(index=i,preset=name,seed=seed,scale=scale,geometry=detail,
                            arch=detail,interior=min(detail,3),terrain=detail,decor=detail,
                            bright=1.15,res=288,mode='ONE',distortion=10)
        builder=Builder(cfg)
        signature=repr(builder.site if builder.site else builder.plan)
        assert signature not in seen_layouts
        seen_layouts.add(signature)
        again=Builder(cfg)
        if builder.site:assert builder.site==again.site
        else:assert (builder.plan,builder.design[3])==(again.plan,again.design[3])
        before=set(bpy.context.scene.objects)
        for stage in builder.run():
            assert len(set(bpy.context.scene.objects)-before)==(0 if stage=="Painting atlas" else 1)
        obj,=set(bpy.context.scene.objects)-before
        print(name,detail,len(obj.data.polygons),flush=True)
        verify(obj.data,builder)
        bpy.data.objects.remove(obj,do_unlink=True)


# Local distortion may affect natural contours but never stretch architecture.
from dragonforge.places import outline
for index in (0,1,4):
    cfg=SimpleNamespace(index=index,preset=names[index],seed=42,distortion=0)
    def contours():
        b=Builder(cfg)
        return {room: outline(b,room) for room in b.site[0]}
    fixed=contours()
    cfg.distortion=100
    for room,path in contours().items():
        natural=room[0] in ('marsh','grotto','orchard','terrace')
        assert (path!=fixed[room])==natural
