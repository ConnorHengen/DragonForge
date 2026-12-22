from math import sin,cos,pi,tau,ceil,atan2,hypot
from mathutils import Vector
from random import Random
import bpy
from .art import material

# hall centres, high islands in route order, ground islands, basin elevation
plans=[
([(-24,12,0),(21,25,0)], [(-25,-16,5),(0,-25,7),(24,-9,5)],[(0,0,13),(0,24,10)],-2),
([(0,31,2)], [(-27,21,7),(-32,-7,5),(-9,-24,3),(21,-17,6),(30,10,9)],[(0,0,10),(-16,9,8),(13,10,7)],-1),
([(-20,17,1),(21,7,0)], [(-27,-13,6),(-6,-28,4),(19,-23,5)],[(0,0,10),(3,26,9)],-3),
([(26,19,3)], [(-2,32,12),(-29,17,8),(-26,-16,4),(3,-26,6),(30,-13,8)],[(0,0,13),(-7,14,8)],-1),
([(0,28,0),(-29,-2,0)], [(-12,-27,5),(17,-20,7),(29,7,5)],[(0,0,12),(13,9,9)],-1),
([(-23,14,0)], [(-24,-16,5),(2,-28,5),(31,-10,8),(26,18,6),(3,30,5)],[(0,0,11),(9,12,9)],-2),
([(-26,10,2)], [(-25,-19,7),(3,-30,4),(26,-14,7),(30,14,11),(3,29,14)],[(0,0,10),(12,5,8),(-6,13,8)],-1),
([(23,23,0)], [(-6,31,5),(-31,14,7),(-31,-14,4),(0,-28,5),(28,-10,5)],[(0,0,11),(6,12,7)],-1)]
names=['Mall','Swamp Caves','Crypts','Valley','Hotel Gardens','Silos','Jungle Waterfalls','Marina']
stages=['Islands','Cliffs and caves','Facades','Room plans','Ramps','Roof terraces','High routes','Colonnades','Hidden galleries','Landmarks','Planting','Water','Painting atlas','Mapping','Illumination','Assembly']

class Builder:
    def __init__(self,c):
        self.c=c
        self.p=c.index
        self.rand=Random(c.seed)
        self.halls,self.high,self.low,self.water=plans[self.p]
        self.n=6+2*c.geometry
        self.parts=[]
        self.temp=[]
        self.mat=None
        self.origin=(0,0,0)

    def face(self,pts,t,shade=1):
        x,y,z=self.origin
        vs=[(x+i,y+j,z+k) for i,j,k in pts]
        a,b,c=map(Vector,vs[:3])
        normal=(b-a).cross(c-a)
        if normal.length<.00001:return
        normal.normalize()
        sun=max(0,normal.dot(Vector((-.48,-.57,.66))))
        uv=[(0,0),(1,0),(1,1),(0,1)]
        if len(vs)==3:uv[2]=(.5,1)
        for (i,j,k),(u,v) in zip(vs,uv):
            self.verts.append((i*self.c.scale,j*self.c.scale,k*self.c.scale))
            self.uv.extend(((72*(t%4)+4.5+63*u)/288,(72*(t//4)+4.5+63*v)/288))
            if self.origin in self.halls and k<z+9.6:
                shadeFactor=.64+.27*min(1,abs(j-y)/10)+.07*sin(i)
                if abs(k-z)<.08 or abs(k-z-5)<.08:shadeFactor*=.87
            else:shadeFactor=1
            power=shadeFactor*shade*self.c.bright*max(.49,min(1,.81+.029*k))
            if self.p in (1,2):power*=.83
            self.colors.extend((power*(.51+.68*sun),power*(.59+.49*sun),power*(.79+.23*sun),1))
        self.faces.append(tuple(range(len(self.verts)-len(vs),len(self.verts))))

    def quad(self,a,b,c,d,t,shade=1):
        # tile long planar spans
        n=max(1,ceil((Vector(b)-Vector(a)).length/5.5))
        m=max(1,ceil((Vector(d)-Vector(a)).length/5.5))
        if n*m==1:return self.face([a,b,c,d],t,shade)
        a,b,c,d=map(Vector,(a,b,c,d))
        def pt(i,j):return a.lerp(b,i/n).lerp(d.lerp(c,i/n),j/m)
        for i in range(n):
            for j in range(m):
                self.face([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],t,shade)

    def box(self,x,y,z,w,l,h,t=0,shade=1):
        self.boundaries.add(len(self.verts))
        a=[(x+i*w/2,y+j*l/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        b=[(i,j,z+h) for i,j,k in a]
        for i in range(4):self.quad(a[i-1],a[i],b[i],b[i-1],t,shade)
        self.quad(*b,t,shade)
        self.quad(*a[::-1],t,shade*.75)

    def profile(self,x,y,z,rows,n=None,rough=0):
        self.boundaries.add(len(self.verts))
        n=n or self.n
        ring=[(cos(i*tau/n),sin(i*tau/n),1+self.rand.uniform(-rough,rough)) for i in range(n)]
        for j,(h,r,t) in enumerate(rows):
            b=[(x+u*r*q,y+v*r*q,z+h) for u,v,q in ring]
            if j:
                for i in range(n):self.quad(a[i-1],a[i],b[i],b[i-1],t)
            if j in (0,len(rows)-1):
                for i in range(n):
                    points=[b[i-1],b[i],(x,y,z+h)]
                    if j and r>4:
                        self.cap(points,t)
                    else:self.face(points if j else points[::-1],t)
            a=b

    def cap(self,points,t):
        # Clip planar caps to atlas repeat boundaries in world units.
        size=5
        def clip(poly,axis,value,sign):
            out=[]
            for i,b in enumerate(poly):
                a=poly[i-1]
                u=(a[axis]-value)*sign
                v=(b[axis]-value)*sign
                if u*v<0:out.append(a.lerp(b,u/(u-v)))
                if v>=0:out.append(b)
            return out
        def cells(k):
            return range(int(min(v[k] for v in points)//size),int(max(v[k] for v in points)//size)+1)
        for x in cells(0):
            for y in cells(1):
                poly=list(map(Vector,points))
                for axis,q in enumerate((x,y)):
                    poly=clip(clip(poly,axis,q*size,1),axis,(q+1)*size,-1)
                for i in range(2,len(poly)):
                    tri=[poly[0],poly[i-1],poly[i]]
                    n=len(self.uv)
                    self.face(tri,t)
                    if len(self.uv)>n:
                        self.uv[n:]=[v for a,b,_ in tri for v in ((72*(t%4)+4.5+63*(a/size-x))/288,(72*(t//4)+4.5+63*(b/size-y))/288)]

    def rock(self,x,y,h,r):
        t=10 if self.p in (1,2) else 9
        top=[1,8,15,7,7,8,7,0][self.p]
        self.profile(x,y,0,[(-7,r*1.15,t),(h-2,r*.91,t),(h-.8,r*1.04,t),(h-.23,r,t),(h,r*.97,top)],9+3*self.c.terrain,.13)

    def path(self,a,b,w=4,t=1,trim=True):
        self.boundaries.add(len(self.verts))
        x,y,z=a
        X,Y,Z=b
        ang=atan2(Y-y,X-x)
        def point(end,s,h):
            i,j,k=end
            return (i-s*sin(ang),j+s*cos(ang),k+h)
        for s,r,h,f in [(-w/2,w/2,0,t)]+([(-w/2-.18,-w/2,.12,14),(w/2,w/2+.18,.12,14)] if trim else []):
            A,B,C,D=[point(e,u,h) for e,u in [(a,s),(b,s),(b,r),(a,r)]]
            self.quad(A,B,C,D,f)
            low=[(i,j,k-.48) for i,j,k in (A,B,C,D)]
            self.quad(*low[::-1],10)
            for i in range(4):self.quad(low[i-1],low[i],[A,B,C,D][i],[A,B,C,D][i-1],2 if trim else f)

    def column(self,x,y,z,h=5):
        self.profile(x,y,z,[(0,.76,0),(.32,.76,15),(.5,.49,14),(h-.99,.38,0),(h-.85,.43,14),(h-.35,.8,3),(h-.17,.82,2),(h,.84,14)])

    def jar(self,x,y,z):
        self.profile(x,y,z,[(0,.36,4),(.8,.68,4),(1,.64,2),(1.32,.29,3),(1.44,.42,14),(1.44,.27,14),(1.1,.22,10)])

    def palm(self,x,y,z,h):
        self.profile(x,y,z,[(0,.52,5),(h*.6,.26,5),(h,.4,5)],7)
        for j in range(8+self.c.decor):
            a=j*2.4
            def leaf(r,s,k):return (x+r*cos(a)-s*sin(a),y+r*sin(a)+s*cos(a),z+h+k)
            tip=leaf(3+j%3*.5,0,-1+j%4*.58)
            for sign in [-1,1]:
                mid=leaf(1.8,.74*sign,.48)
                self.face([leaf(0,0,0),leaf(1.9,0,1),mid],11)
                self.face([leaf(1.9,0,1),tip,mid],11)

    def fountain(self,x,y,z):
        self.profile(x,y,z,[(0,3,0),(.6,3.4,3),(.7,3.5,14),(.7,3.1,14),(.58,3,12)])
        self.profile(x,y,z,[(.5,.86,3),(1.9,.4,0),(2.5,2,3),(2.7,2,14),(2.72,1.8,12)])
        self.profile(x,y,z,[(2.7,.35,3),(3.5,.21,14),(4,.55,3),(4.9,.03,14)])
        for i in range(8):
            a=i*pi/4
            self.path((x+2*cos(a),y+2*sin(a),z+2.7),(x+2.6*cos(a),y+2.6*sin(a),z+.6),.19,13,False)

    def hall(self,stage):
        B=self.box
        accent=[3,5,15,4,6,5,3,4][self.p]
        if stage==2:
            for s in [-1,1]:
                for y in [-10,10]:
                    for x in [3.5,9,11.8]:
                        B(x*s,y,0,1.4,.75,10)
                    for z in [0,5]:
                        B(s*6.25,y,z,4.2,.67,1,accent)
                        B(s*6.25,y,z+3.8,4.2,.67,1.2)
                        B(s*10.4,y,z,1.5,.7,5)
                    B(0,y,4,5.8,.7,1,2)
                    B(0,y,9,5.8,.7,1,2)
                for y in [-7,-3,3,7]:
                    B(12*s,y,0,.65,1,10)
                for z in [0,5]:
                    B(12*s,0,z,.65,20,1)
                    B(12*s,0,z+3.7,.65,20,1.3)
                # battered entrance towers
                self.profile(4*s,-11,0,[(0,1.9,0),(9.6,1.25,0),(10,1.3,2),(10.65,1.75,3),(10.87,1.78,14)],4)
            B(0,-11,8.6,7.4,1.3,.85,2)
        if stage==3:
            B(0,0,-.55,25,21,.55,1)
            for s in [-1,1]:
                for y in [-6,6]:
                    B(s*5,y,0,.5,7.5,4.7,0,.73)
                for y in [-3.5,3.5]:
                    B(s*6.6,y,0,3,.5,4.7,0,.8)
                B(s*6.6,0,4,.46,6.8,.6,2)
                for j in range(self.c.interior):
                    self.jar(s*6.5,5+j*1.5,0)
                    B(s*6.5,-5-j*1.4,0,2,.85,.65,5)
                B(4.65*s,6,1,.12,2.6,2.5,15)
            B(0,0,.015,4.6,15,.035,[6,5,15,1,3,5,8,3][self.p])
            if self.p==0:
                for side in (-1,1):
                    for y in [-4,4]:
                        B(side*3.8,y,0,1.4,3,1,5)
                        self.jar(side*3.8,y,1)
                        self.path((side*4.8,y,4),(side*2.4,y,3.3),3.6,6,False)
            elif self.p==1:
                for y in [-4,4]:
                    B(0,y,5,10,.55,.5,5)
                    for x in range(-4,5):
                        self.face([(x,y,5),(x+.6,y,5),(x+.35,y,2.7+.6*sin(x))],11)
                B(0,0,.06,2,11,.12,12)
            elif self.p==2:
                for y in range(-6,7,3):
                    B(0,y,5,9,.65,.6,10)
                    for sign in [-1,1]:
                        self.path((sign*4,y,3.5),(sign*1.7,y,5),.6,15,False)
                B(0,1,.05,2.3,4,1,10)
                B(0,1,1.05,2.6,4.3,.36,2)
                B(0,1,1.41,2,3.7,.21,14)
            elif self.p==3:
                for sign in [-1,1]:
                    B(sign*2.8,4,3,1.6,.14,5,6)
                    self.profile(sign*2.8,4,0,[(0,.7,15),(2,.37,0),(2.7,.01,14)],4)
            elif self.p==4:
                for sign in [-1,1]:
                    self.palm(sign*2.4,2,0,5)
                    for y in [-6,6]:
                        B(6.7*sign,y,.74,2.2,3,.35,6)
                self.profile(0,0,.06,[(0,1.7,3),(.6,2,14),(.61,1.8,12)])
                self.profile(0,0,.68,[(0,.35,3),(1,.2,0),(1.36,1,14),(1.4,.93,12)])
            elif self.p==5:
                for sign in [-1,1]:
                    for j in range(3):
                        B(sign*2.9,2*j-2,0,1.6,1.8,1.8,5)
                        self.jar(sign*2.9,2*j-2,1.8)
                    B(sign*2.9,0,5,.7,14,.5,5)
            elif self.p==6:
                for sign in [-1,1]:
                    self.palm(sign*2.5,3,0,6)
                    B(sign*2.7,-3,.02,1.6,5,.2,8)
                    B(sign*2.7,-3,.22,1.4,4.6,.05,12)
                    B(sign*2.7,-.8,.27,1.4,.18,4.7,13)
            else:
                for y in [-4,3]:
                    B(0,y,6,9,.4,.4,5)
                    self.face([(-4,y,6),(4,y,6),(1,y,3)],6)
                for sign in [-1,1]:B(sign*2.7,0,0,1,9,.55,5)
        if stage==4:
            for s in [-1,1]:
                self.path((10*s,-8,0),(10*s,7,5),3.1,0)
                self.path((6.6*s,6,5),(6.6*s,-7,10),3,0)
        if stage==5:
            for s in [-1,1]:
                B(0,8.5*s,4.55,24 if s==1 else 16,3,.45,1)
                B(6*s,0,4.55,4.6,14,.45,1)
                B(10.4*s,0,9.58,4,20,.42,accent)
                B(3.9*s,0,9.58,1.1,14,.42,1)
                B(0,s*8.5,9.58,17,3,.42,1)
                B(s*8,-10,9.6,8,1,.67,2)
                B(12*s,0,10,.6,20,.6,2)
                B(s*3.75,0,5,.28,12,.55,3)
            B(0,-11.4,4.55,9,3,.45,1)
            B(0,-13,4.55,9,.4,.49,2)
        if stage==7:
            for s in [-1,1]:
                for y in [-6,0,6]:self.column(s*3.8,y,0,4.55)
        if stage==8:
            # screened rear annex, enter around either end
            B(0,13,-.5,12,6,.5,15)
            B(0,15.8,0,12,.5,4)
            B(0,13,4,12,6,.4,1)
            B(0,12,0,6,.5,4,10)
            B(0,11.7,.4,3,.14,3.3,15)
            for s in [-1,1]:
                B(s*5.8,13,0,.4,6,4)
                self.jar(s*2,14,0)
            B(0,15.45,.3,4,.15,3.4,2)
        if stage==9:
            for s in [-1,1]:
                for j in range(self.c.arch):
                    B(6*s,-10.49,4.5+j*.21,4,.45,.15,14)
                B(6.4*s,-10.52,5.3,2,.18,3,6)
                if self.p in (0,4,7):
                    self.path((6.4*s,-10.5,3.8),(6.4*s,-13,3),4,6,False)
                for y in [-7,7]:
                    self.column(s*10,y,10,3.8)
                B(10*s,0,13.8,2.6,16,.5,2)
                self.profile(10*s,0,14.3,[(0,1.9,4),(1,1.27,4),(1.6,.12,14)],4)

    def tunnel(self,x,y,z,L):
        self.boundaries.add(len(self.verts))
        # ribbed, open-ended grotto
        self.box(x,y,z-.4,8,L,.4,8)
        prev=None
        for i in range(7):
            ring=[]
            for j in range(11):
                a=j*pi/10
                r=self.rand.uniform(4,5)
                ring.append((x+r*cos(a),y+L*(i/6-.5),z+6*sin(a)))
            if prev:
                for j in range(10):
                    self.quad(prev[j+1],ring[j+1],ring[j],prev[j],10)
                    outer=lambda v:(x+(v[0]-x)*1.24,v[1],z+(v[2]-z)*1.22)
                    self.quad(*map(outer,[prev[j],ring[j],ring[j+1],prev[j+1]]),9)
                    for q in ([prev] if i==1 else [ring] if i==6 else []):
                        self.quad(q[j],q[j+1],outer(q[j+1]),outer(q[j]),9)
            prev=ring

    def spiral(self,x,y,z,h):
        last=None
        for i in range(33):
            a=tau*i/32
            pt=(x+5*cos(a),y+5*sin(a),z+h*i/32)
            if last:self.path(last,pt,2.7,0,False)
            last=pt
        self.column(x,y,z,h)
        self.profile(x,y,z+h,[(-.5,5,2),(0,6,1)])
        self.profile(x,y,z+h,[(0,.85,15),(5,.44,0),(6,.04,14)],4)

    def special(self):
        B=self.box
        if self.p==0:
            for x in [-10,10]:
                for y in [-6,0,6]:
                    B(x,y,0,3,4,.9,5)
                    for s in [-1,1]:self.column(x,y+s*1.8,0,3)
                    self.path((x*1.17,y,4),(x*.74,y,3),5,6,False)
                    self.jar(x,y,.9)
        elif self.p==1:
            for x,y,h in self.high[:2]+self.high[-1:]:
                self.tunnel(x,y,h,13)
                for s in [-1,1]:
                    self.rock(x+s*7,y,h+6,3.6)
        elif self.p==2:
            self.tunnel(0,-8,0,17)
            for x in [-7,7]:
                for y in [-6,0,6]:
                    B(x,y,0,2.6,4,1,10)
                    B(x,y,1,2.8,4.3,.35,2)
                    B(x,y,1.35,2,3.6,.4,15)
        elif self.p==3:
            for x in range(-21,16,6):
                self.column(x,11,-3,13)
                B(x,11,10,6,3,.7,2)
                B(x,11,10.7,6,2,.1,12)
                for s in [-1,1]:B(x,11+s*1.25,10.7,6,.5,.5)
        elif self.p==4:
            for s in [-1,1]:
                B(6*s,0,.06,3.5,15,.12,12)
                for y in [-8,8]:
                    B(6*s,y,0,4,1,.65,3)
                    self.palm(6*s,y,.65,5)
                for x in [4,8]:B(x*s,0,0,.5,16,.4,14)
        elif self.p==5:
            for x,y,h in self.high[1:4]:
                self.profile(x,y,h,[(0,3.6,15),(1,3.5,2),(10,3.5,0),(11,3.7,2),(12,3.7,4),(15,1,4),(15.4,1,14)])
                for j in range(8):
                    a=j*pi/4
                    self.column(x+3.6*cos(a),y+3.6*sin(a),h,11)
        elif self.p==6:
            for x,y,h in self.high[-2:]:
                for j in [-1,1]:self.palm(x+j*5,y,h,7)
            self.tunnel(0,-9,0,14)
        else:
            self.profile(-31,14,7,[(0,4,0),(5,3,4),(10,2.5,0),(14,2,4),(15,3,2),(18,2,14),(18.4,3,3),(21,.15,4)])
            for y in [-8,6]:
                B(-16,y,-.55,15,3,.6,5)
                self.profile(-18,y-4,-1,[(0,1,5),(1.6,2.3,5),(1.75,2.3,14)],8)
                B(-18,y-4,.7,.2,.2,5,5)
                self.face([(-18,y-4,5.7),(-18,y-4,1.7),(-14,y-4,2)],6)

    def stage(self,k):
        self.boundaries=set()
        self.verts,self.faces,self.uv,self.colors=[],[],[],[]
        for pos in self.halls:
            self.origin=pos
            self.hall(k)
        self.origin=(0,0,0)
        if k==0:
            for x,y,z in self.halls:self.rock(x,y,z-.54,17)
            for x,y,r in self.low:self.rock(x,y,0,r)
            for a in self.high:self.rock(*a,8)
        if k==1:
            count=18+4*self.c.terrain
            for i in range(count):
                a=tau*i/count
                if self.p==7 and sin(a)<-.2:continue
                r=55+4*sin(5*a)
                h=7+6*sin(3*a)+self.rand.uniform(2,9)
                X,Y=r*cos(a),r*sin(a)
                R=self.rand.uniform(9,15)
                self.profile(X,Y,0,[(-6,R*1.4,9),(h*.3,R,9),(h*.52,R*1.08,9),(h*.55,R*.81,8),(h*.8,R*.74,9),(h,R*.45,9),(h+.5,R*.38,8)],8+self.c.terrain,.28)
                if self.p in (1,2,6):
                    self.rock(r*cos(a),r*sin(a),h+10,7)
            x,y,z=self.high[0]
            if self.p not in (1,7):self.tunnel(x,y,z,10)
        if k==4:
            for x,y,z in self.halls:
                self.path((x,y-10.5,z),(x,y-15,z+.06),5)
                self.path((x,y-15,z+.06),(0,0,.04),5)
            for x,y,z in sorted(self.high,key=lambda a:a[2])[:2]:
                self.path((x*.19,y*.19,.08),(x,y,z+.07),4)
        if k==6:
            for a,b in zip(self.high,self.high[1:]):
                self.path(a,b,3.7,5 if self.p in (1,7) else 1)
                for u in [.28,.72]:
                    x,y,z=[i+(j-i)*u for i,j in zip(a,b)]
                    self.column(x,y,-5,z+4.55)
            for x,y,z in self.halls:
                a=min(self.high,key=lambda v:hypot(v[0]-x,v[1]-y))
                self.path((x,y-12,5+z),(x,y-16,5+z),3.5)
                self.path((x,y-16,5+z),a,3.5)
            x,y,z=self.high[-1]
            self.spiral(x,y,z,7)
        if k==7:
            if self.p not in (2,6):self.fountain(0,0,.04)
            for x,y,z in self.high[1:2]:
                for s in [-1,1]:
                    self.column(x+s*4,y,z,5)
                self.box(x,y,z+5,10,2,.65,2)
        if k==9:self.special()
        if k==10:
            for x,y,z in self.high+self.halls:
                for i in range(self.c.decor):
                    a=i*2.4+.6
                    X,Y=x+6*cos(a),y+6*sin(a)
                    if (x,y,z) in self.halls:X=x+14*cos(a);Y=y+14*sin(a)
                    if self.p==2:self.jar(X,Y,z)
                    else:self.palm(X,Y,z,self.rand.uniform(4,7))
            for x,y,r in self.low:
                for j in range(5*self.c.decor):
                    a=tau*j/(5*self.c.decor)
                    X,Y=x+.85*r*cos(a),y+.85*r*sin(a)
                    for i in range(5):
                        self.face([(X-.21,Y,0),(X+.21,Y,0),(X+cos(i*2),Y+sin(i*2),self.rand.uniform(.4,1.35))],11)
        if k==11:
            self.quad((-68,-68,self.water),(68,-68,self.water),(68,68,self.water),(-68,68,self.water),12)
            if self.p in (1,3,6):
                for x,y,z in self.high[-2:]:
                    a=atan2(-y,-x)
                    def v(r,s,h):return (x+r*cos(a)-s*sin(a),y+r*sin(a)+s*cos(a),h)
                    for r,h,R,H in [(4,z+.08,9,z+.08),(9,z+.08,11,self.water+.05)]:
                        self.quad(v(r,-3,h),v(r,3,h),v(R,3,H),v(R,-3,H),13)
        if self.faces:
            # Share exact positions only inside one construction primitive.
            local={}
            vertices=[]
            polygons=[]
            for face in self.faces:
                if face[0] in self.boundaries:local.clear()
                ids=[]
                for idx in face:
                    point=self.verts[idx]
                    if point not in local:
                        local[point]=len(vertices)
                        vertices.append(point)
                    ids.append(local[point])
                polygons.append(tuple(ids))
            part=(stages[k],vertices,polygons,self.uv,self.colors)
            self.parts.append(part)
            self.temp.append(self.mesh([part],False))

    def mesh(self,parts,finished):
        verts=[];faces=[];uv=[];colors=[]
        for name,v,f,u,c in parts:
            off=len(verts)
            faces.extend(tuple(i+off for i in face) for face in f)
            verts.extend(v);uv.extend(u);colors.extend(c)
        name='DragonForge • '+(self.c.preset if len(parts)>1 else parts[0][0])
        m=bpy.data.meshes.new(name)
        m.from_pydata(verts,[],faces)
        m.update()
        if finished:
            m.uv_layers.new().data.foreach_set('uv',uv)
            m.color_attributes.new('Light','BYTE_COLOR','CORNER').data.foreach_set('color',colors)
            m.materials.append(self.mat)
            m.validate()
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
        for ob,part in zip(self.temp,self.parts):
            ob.data.uv_layers.new().data.foreach_set('uv',part[3])
            ob.data.materials.append(self.mat)
        yield stages[13]
        for ob,part in zip(self.temp,self.parts):
            ob.data.color_attributes.new('Light','BYTE_COLOR','CORNER').data.foreach_set('color',part[4])
        yield stages[14]
        if self.c.mode!='SOURCE':
            if self.c.mode=='ONE':self.mesh(self.parts,True)
            else:
                chunks={}
                for name,v,f,u,c in self.parts:
                    loop=0
                    for face in f:
                        key=tuple(int(v[face[0]][i]//(32*self.c.scale)) for i in range(2))
                        label,V,F,U,C=chunks.setdefault(key,(str(key),[],[],[],[]))
                        F.append(tuple(range(len(V),len(V)+len(face))))
                        for j in face:
                            V.append(v[j]);U.extend(u[2*loop:2*loop+2]);C.extend(c[4*loop:4*loop+4]);loop+=1
                for part in chunks.values():self.mesh([part],True)
            self.clear()
        else:self.temp.clear()
