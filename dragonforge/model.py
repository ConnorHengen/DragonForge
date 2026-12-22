"""Direct polygon modelling of landforms, architecture and interiors."""
from math import pi, sin, cos, atan2, hypot, dist
from .mapping import course,chain
from .contours import outline,plane,mix,inside,margin,offset

def up(p,h):return p[0],p[1],p[2]+h

def level(r,h):return [up(p,h) for p in r]

def ellipse(o,w,d,n=20,power=1):
    def axis(a):return (1 if a>0 else -1)*abs(a)**power
    return [(o[0]+w*axis(cos(2*pi*j/n)),o[1]+d*axis(sin(2*pi*j/n)),o[2]) for j in range(n)]

class Model:
    def __init__(self,q,charts):
        self.q=q
        self.faces=[]
        self.charts=charts
        self.cuts=[]
        self.lights=[]
        self.roofs=set()
        self.bounds=outline(q)

    def emit(self,face,tile,uv=None):
        face=tuple(face)
        if uv is not None:self.charts[face]=uv
        self.faces.append((face,tile))

    def cap(self,r,o,tile,reverse=False):
        for j,b in enumerate(r):
            face=[r[j-1],b,o]
            self.emit(face[::-1] if reverse else face,tile)

    def band(self,a,b,tile,reverse=False):
        for j,p in enumerate(a):
            face=[a[j-1],p,b[j],b[j-1]]
            self.emit(face[::-1] if reverse else face,tile)

    def socket(self,r):
        self.cuts.append(r)
        return r

    def loft(self,r,o,rows,tile):
        prev=r
        v=0
        chart=chain(r,6)
        for w,h,t in rows:
            row=[up(mix(o,p,w),h) for p in r]
            if h==prev[0][2]-o[2]:self.band(prev,row,t)
            else:v=course(self,prev,row,t,False,v,chart)
            prev=row
        self.cap(prev,up(o,h),tile)

    def feature(self,o,w,d,rows,tile,n=16,power=1):
        self.loft(self.socket(ellipse(o,w,d,n,power)),o,rows,tile)

    def column(self,o,r,h,t=0):
        self.feature(o,r,r,[(1,.34,0),(.88,.56,17),(.64,.88,t),(.51,h-.85,t),
            (.83,h-.46,2),(1,h-.21,14),(1,h,17)],16,10)

    def pavilion(self,o,r):
        base=self.socket(ellipse(o,r,r,32))
        row=level(base,.32)
        self.band(base,row,17)
        inner=[mix(up(o,.32),p,.67) for p in row]
        self.cap(inner,up(o,.32),16)
        roof=level(row,5)
        ceil=level(inner,5)
        self.cap(ceil,up(o,6),0,True)
        for i in range(32):
            a=[row[i-1],row[i],inner[i],inner[i-1]]
            b=[roof[i-1],roof[i],ceil[i],ceil[i-1]]
            if i%4:
                self.emit(a,16)
                self.emit(b[::-1],0)
            else:
                center=mix(a[0],a[2],.5)
                prev=a
                for size,h,t in [(.87,.4,2),(.54,.68,0),(.5,4,0),(.89,4.65,2)]:
                    ring=[up(mix(center,p,size),h) for p in a]
                    self.band(prev,ring,t)
                    prev=ring
                self.band(prev,b,14)
        self.loft(roof,up(o,5.32),[(1.09,.5,2),(.92,1,3),(.48,2.7,3),(.2,4,3),(.12,4.3,14),(.03,5.6,14)],14)

    def building(self,o,w,d,kind):
        # The arch cuts through the entire wall. Its two exact thresholds
        # are shared by the landscape, vaulted reveal and internal floor.
        square=kind in ('hotel','suites','shops','gallery','mill','crypt','market')
        base=self.socket(ellipse(o,w,d,40,.62 if square else 1))
        inner=[mix(o,p,.88) for p in base]
        h=12 if kind in ('hotel','mill','beacon','bins','lens') else 8
        stone=10 if kind in ('crypt','forge','kilns') else 0
        roof=3 if kind in ('lens','beacon','suites','mill') else 4
        slots=[10,30] if kind not in ('hotel','gallery','market') else [0,10,20,30]
        def spring(j):
            m=min(abs((j-k+20)%40-20) for k in slots)
            return 3.1+1.85*max(0,1-(m/2)**2)**.5
        for j,a in enumerate(base):
            k=(j+1)%40
            b,c,e=base[k],inner[k],inner[j]
            A,B,C,E=[up(p,spring(n)) for p,n in ((a,j),(b,k),(c,k),(e,j))]
            gate=any(-2<=(j-m+20)%40-20<2 for m in slots)
            if gate:
                self.emit([a,b,c,e],16)
                self.emit([E,C,B,A],2)
                if j in [(m-2)%40 for m in slots]:self.emit([e,E,A,a],stone)
                if k in [(m+2)%40 for m in slots]:self.emit([b,B,C,c],stone)
            else:
                self.emit([a,b,B,A],stone)
                self.emit([e,E,C,c],stone)
            self.emit([E,up(e,h-1),up(c,h-1),C],stone)
            # A continuous cornice and recessed bays around the upper storey.
            def point(p,s,z):return up(mix(o,p,s),z)
            prev=A,B
            for f,z,t in [(1,5.2,stone),(1.025,5.5,17),(1.025,5.8,14),
                          (1,6,0),(1,h-.9,stone),(1.05,h-.5,2),(1.05,h,14)]:
                L,R=point(a,f,z),point(b,f,z)
                face=[*prev,R,L]
                if z==h-.9 and j%3!=1 and stone==0:
                    mid=mix(face[0],face[2],.5)
                    inset=[mix(mid,p,.78) for p in face]
                    self.band(face,inset,17)
                    recess=[(x+(o[0]-x)*.035,y+(o[1]-y)*.035,Z) for x,y,Z in inset]
                    self.band(inset,recess,0)
                    self.emit(recess,15)
                else:self.emit(face,t)
                prev=L,R
        self.cap(level(inner,h-1),up(o,h-.15),10,True)
        rim=[up(mix(o,p,1.05),h) for p in base]
        first=len(self.faces)
        rows=[(.94,.5,roof),(.62,3,roof),(.52,3.4,17),(.48,3.7,0)] if square else [
            (.99,.4,17),(.93,1.7,roof),(.78,w*.49,roof),(.57,w*.68,roof),
            (.26,w*.8,roof),(.15,w*.83,14),(.04,w*1.07,14)]
        self.loft(rim,up(o,h),rows,16 if square else 14)
        self.roofs.update(range(first,len(self.faces)))
        self.cap(inner,o,16)

    def crossing(self,o,length,w,h,angle,t):
        # Curved, graded deck with an open underpass and two welded feet.
        x,y,z=o
        old=None
        for i in range(17):
            a=(i-8)/8
            u=a*length
            center=length*.095*cos(a*pi/2)
            def pt(v):
                return (x+u*cos(angle)-(v+center)*sin(angle),y+u*sin(angle)+(v+center)*cos(angle),z)
            l,r=pt(-w),pt(w)
            rise=.17+h*cos(a*pi/2)
            low=0 if abs(i-8)>=7 else rise-.42
            row=[up(l,rise),up(r,rise),up(r,low),up(l,low)]
            if old:
                for j,mat in enumerate([t,17,10,17]):
                    k=(j+1)%4
                    face=[old[j],row[j],row[k],old[k]]
                    if j==2 and i in (1,16):self.socket(face[::-1])
                    else:self.emit(face,mat)
            else:self.emit(row,2)
            old=row
        self.emit(row[::-1],2)

    def art(self,kind,o,w,d):
        x,y,z=o
        def at(u,v):return (x+w*u,y+d*v,z)
        if kind in ('pond','bog','lagoon','lotus','bath','wharf','atrium','aqua'):
            self.feature(o,w*.64,d*.61,[(.88,-.36,8),(.7,-.36,12)],12,28)
            self.crossing(o,w*.86,1.55,min(w*.14,3.5),0,5 if kind in ('wharf','lagoon','pond','bog') else 16)
            if kind=='atrium':
                for i in (-1,1):
                    for j in (-1,1):self.column(at(i*.54,j*.53),1.48,9)
        elif kind in ('hotel','suites','shops','gallery','mill','beacon','lens','forge','crypt','market'):
            self.building(o,w*.65,d*.61,kind)
            if kind=='hotel':
                for sign in (-1,1):self.building(at(sign*.78,-.42),w*.12,d*.21,'beacon')
        elif kind in ('kilns','bins','village','bazaar'):
            for i in range(3):
                a=2*pi*i/3+pi/2
                self.building(at(.49*cos(a),.49*sin(a)),w*.27,d*.27,kind)
        elif kind in ('gazebo','vault','clock','altar'):
            self.pavilion(o,min(w,d)*.5)
        elif kind in ('pylons','arcade','yard','tombs'):
            for i in (-1,1):
                for j in (-.5,0,.5):
                    self.column(at(i*.52,j),min(w,d)*.12,5+3*(1-abs(j)))
        elif kind in ('mesa','ridge','dial','stones'):
            # Climb a partial spiral, then turn inward onto the high ledge.
            from math import asin
            reach=getattr(self.q.c,'jump',3.5)
            rise=getattr(self.q.c,'jump_height',1.1)
            radius=min(w,d)*.69
            pad=min(2.25,radius*.23)
            gap=min(reach*.52,radius*.2)
            step=2*asin((2*pad+gap)/(2*radius))
            count=int(2*pi/step)
            summit=min(5.4,(count+1)*rise*.68)
            core=radius-pad-gap
            self.feature(o,core,core,[(.87,.14*summit,9),(.75,.84*summit,0),
                (.99,.92*summit,17),(1,summit,8)],7,18)
            for i in range(count):
                a=self.q.phase+i*step
                h=summit*(i+1)/(count+1)
                self.feature((x+radius*cos(a),y+radius*sin(a),z),pad,pad,
                             [(.85,h*.8,9),(1,h,17)],16,10)
        elif kind=='maze':
            for i in range(-2,3):
                self.feature(at(i*.27,.13*(-1)**i),.93,d*.48,[(1,2.8,8),(.85,3.3,7)],7,16,.48)
        elif kind=='toad':
            self.feature(o,w*.41,d*.5,[(.88,1,10),(.68,5,8),(.96,7,8),(.97,8,10),(.85,9,7),(.5,12,8)],7,24)
            for sign in (-1,1):self.column(at(.62*sign,0),2,7,10)
        elif kind in ('waterfall','falls'):
            self.feature(at(0,-.32),w*.64,d*.4,[(.86,-.38,9),(.65,-.38,12)],12)
            base=self.socket(ellipse(at(0,.39),w*.55,d*.23,24,.55))
            prev=base
            for k in range(1,6):
                row=[(u,v+k*.48,z+k*2.25) for u,v,_ in base]
                for j in range(24):
                    self.emit([prev[j-1],prev[j],row[j],row[j-1]],13 if 16<=j<=21 else 9)
                prev=row
            self.cap(prev,(x,y+d*.39+2.4,z+11.25),12)
        else:
            for i in range(6):
                a=i*pi/3
                pt=at(.57*cos(a),.55*sin(a))
                self.feature(pt,1.05,1.05,[(.62,.7,23),(.42,5+i%3,23),
                     (2.75,5.5+i%3,8),(.59,7+i%3,7)],7,10)

    def build(self):
        sites=self.q.districts
        def height(x,y):
            weights=[(2+hypot(x-u,y-v))**-3 for u,v,*_ in sites]
            return sum(a*s[4] for a,s in zip(weights,sites))/sum(weights)
        extra=[]
        for x,y,w,d,z,kind in sites:
            scale=.94
            for u,v,r,s,*_ in sites:
                a,b=x-u,y-v
                L=hypot(a,b)
                if L:
                    scale=min(scale,L*(L-2)/(hypot(a*w,b*d)+hypot(a*r,b*s)))
            self.art(kind,(x,y,z),w*scale,d*scale)
            for j in range(34):
                t=self.q.rng.random()*2*pi
                radius=self.q.rng.uniform(.67,.97)
                a,b=x+w*radius*cos(t),y+d*radius*sin(t)
                if not any(abs(a-c[0][0])<60 and abs(b-c[0][1])<55 and (inside(c,a,b) or margin(c,a,b)<2) for c in self.cuts):
                    extra.append((a,b,height(a,b)))
        rings=[[(x,y,height(x,y)) for x,y in r] for r in self.bounds]
        pts,faces,groups=plane(rings[:1]+[r[::-1] for r in rings[1:]]+self.cuts,extra)
        if any(len(p)!=3 for p in pts):raise ValueError('Crossing footprints')
        def bottom(p):return (*p[:2],-24)
        def ceiling(p):return up(p,25+2*sin(p[0]*.09)*cos(p[1]*.08))
        enclosed=self.q.enclosed
        tile=[16,8,10,7,7,9,7,9,16,9,7,10,9,16][self.q.c.index]
        walk=[]
        for tri,g in zip(faces,groups):
            if 0 not in g or any(0<i<len(rings) for i in g):continue
            f=[pts[i] for i in tri]
            if len(g)==1:
                self.emit(f,tile)
                walk.append(f)
            self.emit([bottom(p) for p in reversed(f)],9)
            if enclosed and len(rings) not in g:
                roof=list(map(ceiling,f))
                self.roofs.update((len(self.faces),len(self.faces)+1))
                self.emit(roof[::-1],0)
                self.emit(level(roof,2),3)
        if enclosed:
            skylight=list(map(ceiling,self.cuts[0]))
            self.band(skylight,level(skylight,2),17,True)
        for r in rings:
            dr=offset(r)
            def flare(row,k):
                return [(x+k*u,y+k*v,z) for (x,y,z),(u,v) in zip(row,dr)]
            foot=flare(level(r,-1),.38)
            self.band(list(map(bottom,r)),foot,9)
            if enclosed:
                top=list(map(ceiling,r))
                self.band(r,top,0,True)
                self.band(foot,flare(top,.38),10)
                self.band(flare(top,.38),level(top,2),10)
            else:
                crest=[]
                for x,y,z in r:
                    a=sin(x*.087+y*.052+self.q.phase)+cos(y*.125-x*.032)
                    crest.append((x,y,z+.46+max(0,a+.31)*5.4))
                top=flare(crest,.12)
                self.band(r,top,9,True)
                lip=flare(level(crest,.3),.18)
                self.band(top,lip,8,True)
                outer=flare(level(crest,.3),.38)
                self.band(lip,outer,7,True)
                self.band(foot,outer,9)
        self.q.roofs=self.roofs
        self.route(walk)

    def route(self,walk):
        from mathutils import Vector
        links={}
        centers={}
        for i,f in enumerate(walk):
            a,b,c=map(Vector,f)
            if (b-a).cross(c-a).normalized().z<.81:continue
            centers[i]=tuple((a+b+c)/3)
            for j,p in enumerate(f):
                links.setdefault(frozenset((p,f[j-1])),[]).append(i)
        def nearest(site):
            x,y,w,d,*_=site
            return min(centers,key=lambda k:dist(centers[k][:2],(x,y-.75*d)))
        start=nearest(self.q.districts[0])
        goal=nearest(self.q.districts[-1])
        stack=[start]
        seen=set(stack)
        while stack:
            i=stack.pop()
            for j,p in enumerate(walk[i]):
                for n in links[frozenset((p,walk[i][j-1]))]:
                    if n not in seen:
                        seen.add(n)
                        stack.append(n)
        self.q.entry=centers[start]
        self.q.goal=centers[goal]
        self.q.reached=goal in seen

    def valid(self):
        from mathutils.bvhtree import BVHTree
        ids={}
        triangles=[]
        edges=set()
        for face,_ in self.faces:
            f=[ids.setdefault(p,len(ids)) for p in face]
            for j,b in enumerate(f):
                edge=(f[j-1],b)
                if edge in edges:return False
                edges.add(edge)
            triangles.extend((f[0],f[k-1],f[k]) for k in range(2,len(f)))
        if any((b,a) not in edges for a,b in edges):return False
        tree=BVHTree.FromPolygons(list(ids),triangles,all_triangles=True)
        return all(a>=b or set(triangles[a]).intersection(triangles[b])
                   for a,b in tree.overlap(tree))

def surface(q,charts=None):
    from .worlds import generate
    from types import SimpleNamespace
    for attempt in range(12):
        # Draw reproducibly even when an earlier footprint folds back on itself.
        plan=generate(SimpleNamespace(index=q.c.index,seed=q.c.seed+104729*attempt))
        plan.c=q.c
        try:
            m=Model(plan,{})
            m.build()
        except ValueError:
            continue
        if plan.reached and m.valid():
            vars(q).update(vars(plan))
            if charts is not None:charts.update(m.charts)
            return m.faces
    raise ValueError('Unable to fit a continuous walkable landscape for this seed')
