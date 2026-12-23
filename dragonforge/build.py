"""Build the level from local contours and explicit shared door edges."""
from random import Random
import bpy,bmesh
from mathutils import Vector
from .art import material,repeat,trim
from .mapping import pack
from .worlds import names,generate
from .model import surface

stages=['Tracing landscapes','Modelling contours','Mapping stone and water','Vertex lighting','Assembly']

class Builder:
    def __init__(self,c):
        self.c=c
        self.temp=[]
        self.results=[]
        self.faces=[]
        self.mat=None
        self.charts={}
        self.layers=[]

    def position(self,v):
        return tuple(a*self.c.scale for a in v)

    def bake_shadows(self):
        """Sample the assembled level before splitting any optional chunks."""
        from mathutils.bvhtree import BVHTree
        ids={}
        polygons=[[ids.setdefault(p,len(ids)) for p in poly] for poly,_ in self.faces]
        vertices=[Vector(self.position(p)) for p in ids]
        tree=BVHTree.FromPolygons(vertices,polygons)
        sun=Vector((-.48,-.57,.66)).normalized()
        sky=Vector((.12,.08,.99)).normalized()
        scale=self.c.scale
        self.shadow={}
        for v,pt in zip(ids,vertices):
            # A small offset keeps rays from rediscovering the source vertex.
            shade=1.
            if tree.ray_cast(pt+sun*(.045*scale),sun,36*scale)[0] is not None:
                shade=.65
            if tree.ray_cast(pt+sky*(.045*scale),sky,6*scale)[0] is not None:
                shade*=.82
            # Contact shade from short diagonal rays catches arch reveals and eaves.
            for ray in (Vector((.76,.1,.64)),Vector((-.76,-.1,.64))):
                hit=tree.ray_cast(pt+ray*(.04*scale),ray,2.8*scale)[0]
                if hit is not None:shade*=.86
            self.shadow[v]=shade

    def attributes(self,group):
        uv=[];colors=[]
        for poly,t in group:
            pts=[Vector(self.position(v)) for v in poly]
            a,b,c=pts[:3]
            normal=(b-a).cross(c-a).normalized()
            sun=max(0,normal.dot(Vector((-.48,-.57,.66))))
            coords=pack(poly,t,normal,self.charts.get(poly))
            unit=self.c.res//288
            w=(64*unit//3)*3/unit if t in repeat or t in trim else 64
            h=w if t in repeat else 64
            for (x,y,z),(u,v) in zip(poly,coords):
                uv.extend(((72*(t%4)+4.001+(w-.002)*u)/288,(72*(t//4)+4.001+(h-.002)*v)/576))
                power=self.c.bright*max(.48,min(1,.8+.025*z))
                if normal.z<-.5:power*=.72
                if z<0:power*=.81
                if self.c.index==2:power*=.9
                warmth=.14 if t in (14,17,20,21) else 0
                cool=.12 if t in (12,13,19) else 0
                colors.extend((power*(.56+.64*sun+warmth),power*(.61+.49*sun+warmth*.5),power*(.82+.2*sun+cool),1))
        return uv,colors

    def mesh(self,group,label,finish,preview=None):
        indices={}
        faces=[[indices.setdefault(v,len(indices)) for v in poly] for poly,t in group]
        if group is self.faces:
            uv=[n for layer in self.layers for n in layer[0]]
            colors=[n for layer in self.layers for n in layer[1]]
        else:uv,colors=self.attributes(group)
        if finish:
            j=0
            for poly,t in group:
                for v in poly:
                    factor=1.12 if t==19 else self.shadow[v]
                    colors[j]*=factor
                    colors[j+1]*=.15+.85*factor
                    colors[j+2]*=.46+.54*factor
                    j+=4
        name='DragonForge • '+label
        if preview:
            m=preview.data
            m.clear_geometry()
        else:m=bpy.data.meshes.new(name)
        m.from_pydata([self.position(point) for point in indices],[],faces)
        m.update()
        layer=m.uv_layers.get('Atlas') or m.uv_layers.new(name='Atlas')
        layer.data.foreach_set('uv',uv)
        m.uv_layers.active=layer
        layer.active_render=True
        light=m.color_attributes.get('Light') or m.color_attributes.new('Light','BYTE_COLOR','CORNER')
        light.data.foreach_set('color',colors)
        if not len(m.materials):m.materials.append(self.mat)
        if finish:
            # Use Blender's own tessellation for contoured terrain. Corner UVs
            # and illumination follow their source loops across each diagonal.
            bm=bmesh.new()
            bm.from_mesh(m)
            bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED')
            bm.to_mesh(m)
            bm.free()
            m.update()
            if m.validate():raise ValueError('Invalid surface topology')
        if preview:return preview
        obj=bpy.data.objects.new(name,m)
        bpy.context.scene.collection.objects.link(obj)
        return obj

    def discard(self):
        self.clear()
        if self.mat and not self.mat.users:
            im=next(a.image for a in self.mat.node_tree.nodes if a.type=='TEX_IMAGE')
            bpy.data.materials.remove(self.mat)
            if not im.users:bpy.data.images.remove(im)
            self.mat=None

    def clear(self):
        for ob in self.temp:
            mesh=ob.data
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.meshes.remove(mesh)
        self.temp.clear()

    def run(self):
        self.mat=material(self.c)
        yield stages[0]
        self.world=generate(self.c)
        def eye(p):
            x,y,z=p
            return (x*self.world.pitch,y*self.world.pitch,z*self.world.step+1.25)
        yield stages[1]
        self.faces=list(surface(self.world,self.charts))
        target=(0,0,3) if self.c.index==1 else self.world.goal
        self.overlook=eye(self.world.entry),eye(target)
        yield stages[2]
        self.layers.append(self.attributes(self.faces))
        self.temp.append(self.mesh(self.faces,self.c.preset,False))
        batches={}
        if self.c.mode!='ONE':
            for poly,t in self.faces:
                key=str(t) if self.c.mode=='SOURCE' else str(tuple(int(v//16) for v in poly[0][:2]))
                batches.setdefault(key,[]).append((poly,t))
        yield stages[3]
        self.bake_shadows()
        yield stages[4]
        if self.c.mode=='ONE':
            self.mesh(self.faces,self.c.preset,True,self.temp[0])
        else:
            self.clear()
            for name,group in batches.items():self.temp.append(self.mesh(group,name,True))
        self.results=list(self.temp)
        self.temp.clear()
