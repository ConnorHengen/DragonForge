"""Extract only exposed surfaces from a preset's drawing."""
from math import sin,cos,hypot,pi
from mathutils import Vector
import bpy,bmesh
from .art import material
from .layouts import draw,names
from .sections import vault,spiral,well
from .perimeter import smooth

stages=['Foundations','South district','Courts','North district','Lower rooms',
        'Upper rooms','Terraces','Roofs','Ramp bays','Vaults','Landmarks','Ornaments',
        'Painting atlas','Mapping','Illumination','Assembly']
directions=((0,-1),(1,0),(0,1),(-1,0))

def level(i):
    return (i//2)*5+4.5*(i%2)

def square(x,y,z):
    return [(x,y,z),(x+1,y,z),(x+1,y+1,z),(x,y+1,z)]

class Builder:
    def __init__(self,c):
        self.c=c
        self.temp=[];self.results=[]
        self.faces=[];self.groups=[];self.layers=[]
        self.positions={}
        self.mat=None
        self.plan=p=draw(c)
        self.sockets=p.sockets
        self.bays=[[] for _ in range(8)]
        for key in p.solid:
            x,y,k=key
            group=(0 if k< -1 else 1+min(2,3*y//p.h) if k==-1 else min(7,4+k//2))
            self.bays[group].append(key)
        self.voids={(i,y+9,2*k) for x,y,k in p.ramps for i in (x,x+1)}

    def emit(self,points,t):
        self.faces.append((tuple(points),t))

    def ground(self,x,y):
        return x,y,0

    def surface(self,key):
        x,y,k=key
        p=self.plan
        s=p.solid
        t=s[key]
        a=square(x,y,level(k));b=square(x,y,level(k+1))
        for i,(dx,dy) in enumerate(directions):
            if (x+dx,y+dy,k) in s:continue
            if i==0 and (x,y,k-k%2) in self.voids:continue
            if k==1 and i==1 and any(x==cx-1 and cy+3<=y<cy+5 for cx,cy in p.spirals):continue
            if k%2 and any(k==2*z-1 and l<=x+dx<r and f<=y+dy<back
                           for (l,f,r,back),z,_,_ in p.domes):continue
            j=(i+1)%4
            face=[a[i],a[j],b[j],b[i]]
            if i==0 and (x,y) in p.falls:tile=13
            elif k%2 and k>0:tile=2 if t not in (8,9,10) else 9
            elif k>=0 and not k%2 and self.c.index in (4,7) and t==0 and i in (0,2) and x%3!=0:
                self.panel(face,21)
                continue
            elif k>=0 and t==0 and (x+y)%max(3,7-self.c.arch)==2 and self.c.arch>1 and not p.round:
                self.panel(face,24+self.c.index)
                continue
            else:tile=t
            self.emit(face,tile)
        if (x,y,k-1) not in s:self.emit([a[0],a[3],a[2],a[1]],10 if k<1 or t==9 else 0)
        if (x,y,k+1) in s:return
        if k%2 and (x,y,(k+1)//2) in p.reserved:return
        top=p.floor.get((x,y,(k+1)//2),p.ground if k==-1 else t)
        if k==-1:
            if min(x,y,p.w-1-x,p.h-1-y)<p.depth-1:top=p.rock
            h=[self.position(v)[2]/self.c.scale for v in b]
            if max(h)-min(h)>1.45 and top!=12:top=p.rock
        fixture=p.furniture.get((x,y,(k+1)//2))
        if fixture and k%2 and (self.c.interior>=2 or (x+y)%2==0):
            ring=b
            for r,h,tile in ((.12,0,top),(.12,.55,5 if self.c.interior<3 else 17),(.07,.65,14),(.07,.85,fixture)):
                new=[(x+u,y+v,b[0][2]+h) for u,v in ((r,r),(1-r,r),(1-r,1-r),(r,1-r))]
                for j in range(4):self.emit([ring[j-1],ring[j],new[j],new[j-1]],tile)
                ring=new
            self.emit(ring,fixture)
        else:self.emit(b,top)

    def position(self,v):
        if v in self.positions:return self.positions[v]
        x,y,z=v
        p=self.plan
        d=min(x,y,p.w-x,p.h-y)
        phase=p.phase
        edge=smooth(1-d/p.depth)
        rise=p.rise*edge*(1+.23*sin(.39*x+.34*y+phase)+.07*self.c.terrain*cos(.85*x-.77*y))
        if self.c.index in (1,3,6):
            rise+=.48*sin(x*.61)*sin(y*.49)*smooth(d/4)
        # A ridged cap above vaults leaves corridor floors and thresholds level.
        if self.c.index==2 and z>=4.5:
            rise+=(.75+.66*sin(.56*x)*cos(.56*y))*smooth((z-4.5)/.5)
        if p.water and d>1 and any((x+i,y+j) in p.water for i,j in ((0,0),(-1,0),(0,-1),(-1,-1))):
            rise-=.58
        for i,j,r,h in p.cliffs:
            rise+=h*smooth((r-hypot(x-i,y-j))/(r*.67))
        # Round each silo's actual interior, walls and catwalks together.
        for cx,cy,r in p.round:
            a,b=x-cx,y-cy
            rad=max(abs(a),abs(b))
            if .001<rad<=r:
                f=1-.83*(1-rad/hypot(a,b))*smooth(rad/4)
                x,y=cx+f*a,cy+f*b
                break
        z+=rise+p.grade(x,y)
        x,y=p.bend(x,y)
        x-=p.w/2;y-=p.h/2
        x+=p.skew*y+.65*sin(.25*y+phase)
        y+=.65*cos(.23*x+phase)
        scale=self.c.scale
        self.positions[v]=(2*x*scale,2*y*scale,z*scale)
        return self.positions[v]
    def panel(self,quad,center,depth=.11):
        """Carve a stepped frame inside one wall bay, preserving its four edges."""
        a,b,c,d=map(Vector,quad)
        normal=(b-a).cross(d-a).normalized()
        prev=quad
        for inset,offset,t in ((.075,.032,17),(.12,.06,14),(.15,-depth,10)):
            ring=[]
            for u,v in ((inset,inset),(1-inset,inset),(1-inset,1-inset),(inset,1-inset)):
                ring.append(tuple(a.lerp(b,u).lerp(d.lerp(c,u),v)+normal*offset))
            for j in range(4):
                self.emit([prev[j-1],prev[j],ring[j],ring[j-1]],t)
            prev=ring
        self.emit(prev,center)

    def incline(self,x,z,start=6):
        # The two sloped strips replace their floor. Terminate at the pier,
        # splitting the cheek at every corresponding lintel and sill.
        for y in range(start,start+9):
            a=z+4.5*(y-start)/8
            b=z+4.5*(y-start+1)/8 if y<start+8 else z+5
            for i in (x,x+1):
                self.emit([(i,y,a),(i+1,y,a),(i+1,y+1,b),(i,y+1,b)],1)
            for i in (x,x+2):
                side=[(i,y,z),(i,y+1,z)]
                if y==start+8:side.extend((i,start+9,z+h) for h in (4.5,))
                side.append((i,y+1,b))
                if y>start:side.append((i,y,a))
                if i==x:side.reverse()
                if y==start+8:
                    center=(i,start+8.5,z+2)
                    for j,v in enumerate(side):self.emit([side[j-1],v,center],0)
                else:self.emit(side,0)

    def loft(self,x,y,r,rows,base=None,ceiling=None):
        """Replace a patch with a succession of cross sections on its boundary."""
        a=x-r;b=y-r;w=2*r+1
        rim=[(a+i,b) for i in range(w)]+[(a+w,b+i) for i in range(w)]
        rim+=[(a+w-i,b+w) for i in range(w)]+[(a,b+w-i) for i in range(w)]
        prev=[self.ground(i,j) if base is None else (i,j,base) for i,j in rim]
        cx=x+.5;cy=y+.5
        def connect(A,B,t):
            # Stitch loops of different resolutions with no T junctions.
            i=j=0
            while i<len(A) or j<len(B):
                m,n=len(A),len(B)
                u=(2*i+1)*n;v=(2*j+1)*m
                pts=[A[i%m]]
                if u<=v:
                    i+=1
                    pts.append(A[i%m])
                if v<=u:pts.append(B[(j+1)%n])
                pts.append(B[j%n])
                if v<=u:j+=1
                self.emit(pts,t)
        for z,radius,t in rows:
            n=4*(self.c.geometry+1)
            ring=[]
            for i in range(n):
                angle=2*pi*i/n-3*pi/4
                leaf=t==11 and radius>.5
                length=radius*(.54 if leaf and i%2 else 1)
                ring.append((cx+length*cos(angle),cy+length*sin(angle),z-(.63 if leaf and not i%2 else 0)))
            connect(prev,ring,t)
            prev=ring
        if ceiling is not None:connect(prev,[(i,j,ceiling) for i,j in rim],14)
        else:
            for i,v in enumerate(prev):self.emit([prev[i-1],v,(cx,cy,z)],t)

    def landmark(self,x,y,kind,r,k):
        rows={
            'silo':[(0,2,0),(.55,2,2),(1,1.82,14),(5,1.82,0),(10,1.82,0),(11,1.94,2),(12,1.94,4),(16,.52,4),(16.4,.52,14)],
            'beacon':[(0,2,0),(6,1.65,0),(11,1.4,4),(17,1.1,0),(18,1.7,2),(18.5,1.7,14),(19,1,3),(22,1,14),(22.6,1.6,3),(26,.1,4)],
            'spire':[(0,1,0),(.7,1,15),(1,.64,14),(8,.42,0),(9,.42,2),(11,.05,14)],
            'tree':[(0,.85,8),(.8,.48,23),(5,.2,23),(6,.36,23),(5.2,1.25,11),(6.5,1.4,11),(8,.68,11),(8.4,.15,11)],
            'shrine':[(0,1.25,10),(1,1.25,2),(1.3,.94,14),(5,.8,15),(6,1.3,2),(7,1.3,10),(9,.25,14)],
            'lotus':[(0,1,1),(.45,.78,15),(1,.44,14),(5,.32,0),(5.4,.43,3),(6.4,1.05,3),(6.65,1.1,14),(7,.55,2),(8,.08,14)],
            'fountain':[(0,1.2,1),(.9,1.44,3),(1,1.44,14),(1,1.28,14),(.78,1.2,3),(.78,.33,12),(2.5,.23,0),(3,.94,3),(3.25,.94,14),(3.25,.2,12),(4.6,.09,14)]
        }[kind]
        if kind=='tree':
            rows=rows[:3]+[(5.4,.34,23),(6.4,1.35,11),(7.4,1.12,11),(8.5,.4,11)]
        if kind!='tree':
            rows[1:1]=[(.08+.06*i,rows[0][1]-.04*(i%2),14 if i%2 else 2)
                       for i in range(self.c.decor)]
        self.loft(x,y,r,[(5*k+h,w*(.4 if not r else 1),t) for h,w,t in rows],5*k)

    def ornament(self,x,y,k,kind,r):
        z=5*k
        if kind=='reed':
            self.loft(x,y,0,[(0,.41,8),(1,.14,11),(2.4,.05,11)],0)
        elif kind=='toad':
            # Orbital ridges, splayed haunches and a broad lip over the portal.
            n=8+4*self.c.geometry
            q=2*r+1
            a=x-r;b=y-r
            ring=[(a+i,b,z) for i in range(q)]+[(a+q,b+i,z) for i in range(q)]
            ring+=[(a+q-i,b+q,z) for i in range(q)]+[(a,b+q-i,z) for i in range(q)]
            n=len(ring)
            for h,w,d,t in [(0,4.15,4.1,15),(.8,4.3,4,14),(1,4,3.9,10),
                            (2,4.2,4.2,8),(3.5,4.3,4,8),(4,3.4,4.1,10),
                            (4.4,3.85,4.25,14),(5.1,4,4.1,8),(6.7,3.6,3.8,8),
                            (7.7,3.35,3,8),(8.3,2.85,2.5,8),(9,1.5,1.65,8)]:
                upper=[]
                for i in range(n):
                    angle=2*pi*i/n-3*pi/4
                    eye=sin(angle)<-.44 and .24<abs(cos(angle))<.84
                    bulge=1.7 if eye and 6.7<=h<=8.3 else 0
                    upper.append((x+.5+w*cos(angle),y+.5+d*sin(angle),z+h+bulge))
                for i in range(n):
                    tile=21 if h==6.7 and i in (2,8) else t
                    if h==4.4:tile=10
                    if h==5.1:tile=8
                    self.emit([ring[i-1],ring[i],upper[i],upper[i-1]],tile)
                ring=upper
            for i,v in enumerate(ring):self.emit([ring[i-1],v,(x+.5,y+.5,z+9.5)],8)
        elif kind=='hopper':
            self.loft(x,y,r,[(z,2,2),(z+.6,2.1,14),(z+4,.67,4),(z+5,.66,17)],z)
        elif kind=='urn':
            self.loft(x,y,0,[(0,.32,16),(.22,.28,14),(.96,.44,4),(1.17,.41,2),(1.39,.2,3),(1.48,.28,14)],0)
        else:self.landmark(x,y,kind,r,k)

    def stage(self,k):
        first=len(self.faces)
        if k<8:
            for key in self.bays[k]:self.surface(key)
        elif k==8:
            for x,y in self.plan.spirals:spiral(self,x,y)
            if self.plan.well:well(self,*self.plan.well)
            for x,y,f in self.plan.ramps:self.incline(x,f*5,y)
        elif k==9:
            for spec in self.plan.domes:vault(self,*spec)
        else:
            for (x,y,f),(kind,r) in self.sockets.items():
                if (kind in ('tree','urn','lotus'))==(k==11):self.ornament(x,y,f,kind,r)
        group=self.faces[first:]
        self.groups.append(group)
        self.layers.append(self.attributes(group))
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
            # Preserve a trim or emblem as a whole. Crop repeating artwork
            # to the surface aspect ratio instead of stretching thin strips.
            width=(b-a).length
            height=(pts[-1]-a).length
            if len(pts)==4:
                width=(width+(pts[2]-pts[3]).length)*.5
                height=(height+(pts[2]-b).length)*.5
            u_span=v_span=1.
            if t in (0,4,5,7,8,9,10,11,12,13,16,19,23):
                extent=max(width,height,1.6*self.c.scale)
                u_span=max(.06,width/extent)
                v_span=max(.06,height/extent)
            coords=[(0,0),(1,0),(1,1),(0,1)]
            if len(poly)==3:
                apex=(c-a).dot(b-a)/max(1e-14,(b-a).length_squared)
                coords[2]=(max(0,min(1,apex)),1)
            for (x,y,z),(u,v) in zip(poly,coords):
                u=.5+(u-.5)*u_span
                v=.5+(v-.5)*v_span
                uv.extend(((72*(t%4)+4.5+63*u)/288,(72*(t//4)+4.5+63*v)/576))
                power=self.c.bright*max(.48,min(1,.8+.025*z))
                if normal.z<-.5:power*=.72
                if z<0:power*=.81
                if z==0 and (int(x),int(y)) in self.sockets:power*=.8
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
            # Use Blender's own tessellation for warped terrain. Corner UVs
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
