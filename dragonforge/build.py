"""Build the level from local contours and explicit shared door edges."""
from random import Random
import bpy,bmesh
from mathutils import Vector
from .art import material,repeat
from math import floor
from .layouts import draw,names,design
from .sections import room
from .landscape import ground,garden,grove,banks
from .districts import main,branch
from .traversal import highroad
from .landmarks import landmarks

stages=['Main area','Upper route','First passage','Side courts','Remote wings']+[f'Wing {k+1}' for k in range(5)]+['Garden','Terrain',
        'Painting atlas','Mapping','Illumination','Assembly']

class Builder:
    def __init__(self,c):
        self.c=c
        self.temp=[];self.results=[]
        self.faces=[];self.groups=[];self.layers=[]
        self.mat=None
        self.plan=draw(c)
        self.design=design(c)
        self.ports={}
        self.routes=[]
        self.bounds=[]
        self.holes=[]
        self.rng=Random(c.seed*17+c.index)

    def emit(self,points,t):
        self.faces.append((tuple(points),t))

    def position(self,v):
        return tuple(a*self.c.scale for a in v)

    def stage(self,k):
        first=len(self.faces)
        rooms=self.plan[0]
        if k==0:main(self)
        elif k==1:highroad(self)
        elif k<5:
            for j in range(k-1,len(self.design[1])+1,3):branch(self,j)
        elif k<10:
            for pt in list(rooms)[k-5::5]:room(self,pt,rooms[pt])
        elif k==10:
            landmarks(self)
            if self.c.index==4:garden(self)
            banks(self)
            grove(self)
        else:ground(self)
        group=self.faces[first:]
        self.groups.append(group)
        self.layers.append(self.attributes(group))
        if not group:return
        if not self.temp:self.temp.append(self.mesh(self.faces,self.c.preset,False))
        else:self.mesh(self.faces,self.c.preset,False,self.temp[0])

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
            self.shadow[v]=shade

    def attributes(self,group):
        uv=[];colors=[]
        for poly,t in group:
            pts=[Vector(self.position(v)) for v in poly]
            a,b,c=pts[:3]
            normal=(b-a).cross(c-a).normalized()
            sun=max(0,normal.dot(Vector((-.48,-.57,.66))))
            if t in repeat:
                # Shared world-space projection keeps adjacent terrain triangles
                # in phase. Vertical surfaces use height as their V coordinate.
                axis=max(range(3),key=lambda i:abs(normal[i]))
                def project(v):
                    x,y,z=v
                    if axis==2:return x,y
                    if axis==0:return (y if normal.x>0 else -y),z
                    return (-x if normal.y>0 else x),z
                raw=[project(p) for p in poly]
                size=8 if t in (0,3,4,10,16) else 10
                coords=[]
                for values in zip(*raw):
                    low=min(values)
                    span=max(values)-low
                    period=max(size,span/1.96)
                    start=floor(low/period)
                    coords.append([.00001+.99998*(v/period-start)/3 for v in values])
                coords=list(zip(*coords))
            else:
                coords=[(0,0),(1,0),(1,1),(0,1)]
                if len(poly)==3:coords[2]=(.5,1)
                elif abs(normal.z)<.6 and abs((b-a).z)>abs((pts[-1]-a).z):
                    coords=[(1,0),(1,1),(0,1),(0,0)]
            for (x,y,z),(u,v) in zip(poly,coords):
                uv.extend(((72*(t%4)+4.001+63.998*u)/288,(72*(t//4)+4.001+63.998*v)/576))
                power=self.c.bright*max(.48,min(1,.8+.025*z))
                if normal.z<-.5:power*=.72
                if z<0:power*=.81
                if self.c.index in (1,2):power*=.8
                colors.extend((power*(.51+.68*sun),power*(.59+.49*sun),power*(.79+.23*sun),1))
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
                    factor=self.shadow[v]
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
        yield stages[12]
        for k in range(12):
            self.stage(k)
            yield stages[k]
        batches={}
        if self.c.mode=='ONE':batches[self.c.preset]=self.faces
        elif self.c.mode=='SOURCE':
            batches={stages[i]:group for i,group in enumerate(self.groups) if group}
        else:
            for poly,t in self.faces:
                key=str(tuple(int(v//16) for v in poly[0][:2]))
                batches.setdefault(key,[]).append((poly,t))
        yield stages[13]
        self.bake_shadows()
        yield stages[14]
        if self.c.mode=='ONE':
            self.mesh(self.faces,self.c.preset,True,self.temp[0])
        else:
            self.clear()
            for name,group in batches.items():self.temp.append(self.mesh(group,name,True))
        yield stages[15]
        self.results=list(self.temp)
        self.temp.clear()
