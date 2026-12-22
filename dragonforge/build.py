"""Construct the exposed skin directly from shared floor and section drawings."""
from math import sin,cos,pi,hypot,atan2
from mathutils import Vector
import bpy
from .art import material
from .layouts import sites

names=[site.name for site in sites]
stages=['South basin','Lower paths','Terraces','Upper paths','Courtyard','North ridge',
        'Ground rooms','Upper rooms','Galleries','Ramp bays','Colonnades','Landmarks',
        'Painting atlas','Mapping','Illumination','Assembly']
# Every cross-section uses these same sill, lintel and slab elevations.
levels=(0,1,3.8,4.5,5,6,8.8,9.5,10)
corners=((0,0),(1,0),(1,1),(0,1))
directions=((0,-1),(1,0),(0,1),(-1,0))
def square(x,y,z):
    return [(x+i,y+j,z) for i,j in corners]

def distance(x,y,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
    return hypot(x-a[0]-t*dx,y-a[1]-t*dy)

class Builder:
    def __init__(self,c):
        self.c=c
        self.site=s=sites[c.index]
        self.temp=[]
        self.mat=None
        self.faces=[]
        self.groups=[]
        self.heights={}
        self.solid={}
        self.holes=set()
        self.features=[]
        self.paths=[(a,b) for line in s.walks for a,b in zip(line,line[1:])]
        self.g=s.gate
        self.pillars=[]
        self.ramps=[(-8,0),(6,5)]
        self.design()

    def design(self):
        # Occupancy is a plan of usable space. Never instantiate the cells.
        s=self.site
        for x in range(-10,10):
            for y in range(3,19):
                for k in range(8):
                    storey,bay=divmod(k,4)
                    tile=None
                    if bay==3:
                        if not (-3<=x<3 and 7<=y<13):
                            tile=1 if not storey else s.trim
                        if 5<=y<15 and (x in (-8,-7) if not storey else x in (6,7)):
                            tile=None
                    elif x in (-10,9) or y in (3,18):
                        door=y in (3,18) and -1<=x<1
                        door|=y==3 and storey and self.g<=x<self.g+2
                        window=bay==1 and ((y in (3,18) and abs(x+.5) in (3.5,6.5))
                                          or (x in (-10,9) and y in (6,10,14,16)))
                        if not door and not window:tile=0 if bay!=2 else 2
                    elif not storey:
                        for wall,start,end,opening in s.screens:
                            if x==wall and start<=y-3<end and (bay==2 or not opening<=y-3<opening+2):
                                tile=0 if bay!=2 else s.trim
                        # Rear screened passage to the treasury
                        if y==16 and -2<=x<2:tile=15
                    if tile is not None:self.solid[x,y,k]=tile
        for x,z in self.ramps:
            for i in (x,x+1):
                for k in range(4):
                    self.solid[i,15,k+int(z/5)*4]=0
        # A raised processional gallery shares a threshold with the upper floor.
        for x in range(self.g,self.g+2):
            for y in range(-12,3):
                self.solid[x,y,3]=5 if self.c.index in (1,7) else 1
        for x in range(-8,8):
            for y in range(0,3):
                self.solid[x,y,3]=1
        for x in (-8,-4,3,7):
            if not self.g<=x<self.g+2:self.pillars.append((x,0))
        for x in (self.g,self.g+1):
            for k in range(3):self.solid[x,-12,k]=0
        for y in (-6,1):
            for x in (self.g,self.g+1):
                self.pillars.append((x,y))
        for x,y,kind in s.features:
            radius=2 if kind in ('silo','beacon') else 1
            patch={(i,j) for i in range(x-radius,x+radius+1) for j in range(y-radius,y+radius+1)}
            if any((i,j,3) in self.solid or self.g<=i<self.g+2 and -21<=j<-12 for i,j in patch):continue
            if patch & self.holes or any(-10<=i<10 and 3<=j<19 for i,j in patch):continue
            self.holes.update(patch)
            self.features.append((x,y,kind,radius))
        # Interior lotus shafts stitch the gallery soffit to the floor.
        for x in (-5,-4,3,4):
            for y in (5,10,14):
                if all((x,y,k) not in self.solid for k in range(3)) and (x,y,3) in self.solid:
                    if not any((u,y) in self.pillars for u in (x-1,x+1)):
                        self.pillars.append((x,y))
        # Roof finials grow out of the terrace rather than sitting on a cap.
        self.finials={(x,y) for x in (-9,8) for y in (4,17)}
        if self.c.arch>=2:self.finials.update([(-4,4),(3,4)])
        if self.c.arch>=3:self.finials.update([(-4,17),(3,17)])
        if self.c.arch>=4:self.finials.update([(-9,11),(8,11)])

    def height(self,x,y):
        if (x,y) in self.heights:return self.heights[x,y]
        s=self.site
        h=max([0]+[z*max(0,1-(hypot(x-i,y-j)/r)**2)**1.5 for i,j,r,z in s.ridges])
        seed=self.c.seed*.17
        h*=1+.04*self.c.terrain*sin(x*1.24+seed)*cos(.63*y)
        if any(((x-i)/a)**2+((y-j)/b)**2<1 for i,j,a,b in s.pools):h=-1
        if self.c.index==6 and y in range(-11,-6) and abs(x+11)<5:
            h=max(-1,(abs(x)-9)*2)
        if -10<=x<=10 and 0<=y<=19 or self.g<=x<=self.g+2 and -21<=y<=3:
            h=0
        if any(max(abs(x-i-.5),abs(y-j-.5))<=r+.5 for i,j,kind,r in self.features):h=0
        self.heights[x,y]=h
        return h

    def ground(self,x,y):
        return (x,y,self.height(x,y))

    def emit(self,points,t):
        self.faces.append((tuple(points),t))

    def terrain(self,start,end):
        for x in range(-26,26):
            for y in range(start,end):
                p=[self.ground(x+i,y+j) for i,j in corners]
                self.emit(square(x,y,-4)[::-1],10)
                for i,(dx,dy) in enumerate(directions):
                    if -26<=x+dx<26 and -26<=y+dy<26:continue
                    a,b=p[i],p[(i+1)%4]
                    self.emit([(*a[:2],-4),(*b[:2],-4),b,a],9)
                if (x,y) in self.holes or (x,y) in self.pillars or (x,y,0) in self.solid:continue
                if self.g<=x<self.g+2 and -21<=y<-12:continue
                if any(i<=x<i+2 and not z and 6<=y<15 for i,z in self.ramps):continue
                h=[a[2] for a in p]
                d=min(distance(x+.5,y+.5,a,b) for a,b in self.paths)
                t=[1,8,10,7,7,8,7,0][self.c.index]
                if max(h)==-1:t=12
                elif self.c.index==6 and -11<=y<-7 and -15<=x<-9:t=13
                elif max(h)-min(h)>1.25:t=10 if self.c.index in (1,2) else 9
                elif d<1.2:t=5 if self.c.index in (1,7) else 1
                elif -10<=x<10 and 3<=y<19:
                    t=15 if y>=16 else 1
                    if -1<=x<1 and y<16:t=self.site.trim
                    if self.c.interior>=2 and x in (-3,2):t=2
                    if self.c.interior==3 and y in (5,14):t=3
                self.emit(p,t)

    def walls(self,start,end,exterior=False):
        for (x,y,k),t in self.solid.items():
            if not start<=k<end or (y<3)!=exterior:continue
            lo,hi=levels[k:k+2]
            a,b=square(x,y,lo),square(x,y,hi)
            for i,(dx,dy) in enumerate(directions):
                if (x+dx,y+dy,k) in self.solid:continue
                if y==-12 and i==0:continue
                if y==15 and any(rx<=x<rx+2 and z<=lo<z+5 for rx,z in self.ramps) and i==0:continue
                j=(i+1)%4
                if y==14 and ((k==3 and (x,i) in ((-9,1),(-6,3))) or (k==7 and (x,i) in ((5,1),(8,3)))):
                    self.emit([a[i] if i==1 else a[j],b[j],b[i]],2)
                else:self.emit([a[i],a[j],b[j],b[i]],2 if k%4==3 else t)
            if k and (x,y,k-1) not in self.solid and not (k==3 and (x,y) in self.pillars):
                self.emit(a[::-1],10 if k==3 else 0)
            if (x,y,k+1) in self.solid:continue
            if k==3 and 6<=x<8 and 6<=y<15:continue
            if k==7 and (x,y) in self.finials:continue
            self.emit(b,t)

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
                if y==start+8:side.extend((i,start+9,z+h) for h in levels[1:4])
                if y<start+8 or start<0:side.append((i,y+1,b))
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
            ring=[(cx+radius*cos(2*pi*i/n-3*pi/4),cy+radius*sin(2*pi*i/n-3*pi/4),z) for i in range(n)]
            connect(prev,ring,t)
            prev=ring
        if ceiling is not None:connect(prev,[(i,j,ceiling) for i,j in rim],14)
        else:
            for i,v in enumerate(prev):self.emit([prev[i-1],v,(cx,cy,z)],t)

    def landmark(self,x,y,kind,r):
        rows={
            'silo':[(0,2,0),(.55,2,2),(1,1.82,14),(5,1.82,0),(10,1.82,0),(11,1.94,2),(12,1.94,4),(16,.52,4),(16.4,.52,14)],
            'beacon':[(0,2,0),(6,1.65,0),(11,1.4,4),(17,1.1,0),(18,1.7,2),(18.5,1.7,14),(19,1,3),(22,1,14),(22.6,1.6,3),(26,.1,4)],
            'spire':[(0,1,0),(.7,1,15),(1,.64,14),(8,.42,0),(9,.42,2),(11,.05,14)],
            'tree':[(0,.85,8),(.8,.48,5),(5,.2,5),(6,.36,5),(5.2,1.25,11),(6.5,1.4,11),(8,.68,11),(8.4,.15,11)],
            'shrine':[(0,1.25,10),(1,1.25,2),(1.3,.94,14),(5,.8,15),(6,1.3,2),(7,1.3,10),(9,.25,14)],
            'lotus':[(0,1,1),(.45,.78,15),(1,.44,14),(5,.32,0),(5.4,.43,3),(6.4,1.05,3),(6.65,1.1,14),(7,.55,2),(8,.08,14)],
            'fountain':[(0,1.2,1),(.9,1.44,3),(1,1.44,14),(1,1.28,14),(.78,1.2,3),(.78,.33,12),(2.5,.23,0),(3,.94,3),(3.25,.94,14),(3.25,.2,12),(4.6,.09,14)]
        }[kind]
        if kind=='tree':
            rows=rows[:4]+[(5.6+.18*i,1.32-.09*i,11) for i in range(self.c.decor)]+rows[5:]
        if kind!='tree':
            rows[1:1]=[(.08+.06*i,rows[0][1]-.04*(i%2),14 if i%2 else 2)
                       for i in range(self.c.decor)]
        self.loft(x,y,r,rows)

    def stage(self,k):
        first=len(self.faces)
        if k<6:
            bounds=(-26,-17,-8,1,10,19,26)
            self.terrain(*bounds[k:k+2])
        if k==6:self.walls(0,4)
        if k==7:self.walls(4,8)
        if k==8:self.walls(0,4,True)
        if k==9:
            for a in self.ramps:self.incline(*a)
            self.incline(self.g,0,-21)
        if k==10:
            for x,y in self.pillars:
                self.loft(x,y,0,[(0,.44,0),(.42,.44,15),(.58,.29,14),(3.5,.22,0),(3.7,.24,14),(4.22,.46,3),(4.38,.46,2)],0,4.5)
            for x,y in sorted(self.finials):
                height=[5,3,8,7,5,4,6,8][self.c.index] if abs(x)>5 else 3
                self.loft(x,y,0,[(10,.44,1),(10.5,.44,2),(10.7,1.1,14),
                     (10+height,.75,0),(10.6+height,1.1,3),(10.9+height,1.1,14),
                     (13+height,.07,self.site.trim)],10)
        if k==11:
            for args in self.features:self.landmark(*args)
        group=self.faces[first:]
        self.groups.append(group)
        if not self.temp:self.temp.append(self.mesh(self.faces,self.c.preset,False))
        else:self.mesh(self.faces,self.c.preset,False,self.temp[0])

    def position(self,v):
        x,y,z=v
        # Bend the entire floor plan, including its foundations, together.
        # The shear is invertible and preserves the height of every threshold.
        curve=(.018,-.024,0,.014,-.019,0,.023,-.012)[self.c.index]
        if abs(x)>10:
            bend=100+20*(abs(x)-10)
        else:bend=x*x
        y+=curve*bend
        scale=self.c.scale
        return (2*x*scale,2*y*scale,z*scale)

    def mesh(self,group,label,finish,preview=None):
        indices={};faces=[];uv=[];colors=[]
        for poly,t in group:
            faces.append([indices.setdefault(v,len(indices)) for v in poly])
            if not finish:continue
            a,b,c=map(Vector,poly[:3])
            normal=(b-a).cross(c-a).normalized()
            sun=max(0,normal.dot(Vector((-.48,-.57,.66))))
            for (x,y,z),(u,v) in zip(poly,[(0,0),(1,0),(.5 if len(poly)==3 else 1,1),(0,1)]):
                uv.extend(((72*(t%4)+4.5+63*u)/288,(72*(t//4)+4.5+63*v)/288))
                power=self.c.bright*max(.48,min(1,.8+.035*z))
                if -10<x<10 and 3<y<19 and z<9.6:power*=.73
                if self.c.index in (1,2):power*=.8
                colors.extend((power*(.51+.68*sun),power*(.59+.49*sun),power*(.79+.23*sun),1))
        name='DragonForge • '+label
        if preview:
            m=preview.data
            m.clear_geometry()
        else:m=bpy.data.meshes.new(name)
        m.from_pydata([self.position(point) for point in indices],[],faces)
        m.update()
        if finish:
            m.uv_layers.new().data.foreach_set('uv',uv)
            m.color_attributes.new('Light','BYTE_COLOR','CORNER').data.foreach_set('color',colors)
            m.materials.append(self.mat)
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
        for k in range(12):
            self.stage(k)
            yield stages[k]
        self.mat=material(self.c)
        yield stages[12]
        batches={}
        if self.c.mode=='ONE':batches[self.c.preset]=self.faces
        elif self.c.mode=='SOURCE':
            batches={stages[i]:group for i,group in enumerate(self.groups) if group}
        else:
            for poly,t in self.faces:
                key=str(tuple(int(v//16) for v in poly[0][:2]))
                batches.setdefault(key,[]).append((poly,t))
        yield stages[13]
        if self.c.mode=='ONE':
            self.mesh(self.faces,self.c.preset,True,self.temp[0])
        else:
            self.clear()
            for name,group in batches.items():self.temp.append(self.mesh(group,name,True))
        yield stages[14]
        self.temp.clear()
