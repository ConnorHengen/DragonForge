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

    def crypt(self,o,w,d):
        # Sweep a continuous vaulted cut through the ridge. Each section
        # shares its ledges, sloping floor, soffit and jambs with the next.
        x,y,z=o
        outer=[]
        inside=[]
        floor=[]
        bend=self.q.rng.choice([-1,1])
        for i in range(25):
            t=i/24
            v=y+d*(2*t-1)
            a=x+bend*w*.13*sin(2*pi*t)
            depth=-d*.34*sin(pi*t)**2
            room=sin(2*pi*t)**2
            r=w*(.16+.4*room)
            h=6+6*room
            def pt(dx,dz):return (a+dx,v,z+dz)
            b=w*(.74+.11*room)
            outer.append([pt(-b,0),pt(-b*.96,h*.65),pt(-b*.82,h+1),
                          pt(-b*.48,h+3),pt(0,h+4),pt(b*.48,h+3),
                          pt(b*.82,h+1),pt(b*.96,h*.65),pt(b,0)])
            ledge=depth+min(1,i/3,(24-i)/3)*1.45
            inside.append([pt(-r,ledge),pt(-r,depth+h*.55),pt(-r*.85,depth+h*.8),
                           pt(-r*.53,depth+h*.96),pt(0,depth+h*1.07),
                           pt(r*.53,depth+h*.96),pt(r*.85,depth+h*.8),
                           pt(r,depth+h*.55),pt(r,ledge)])
            floor.append([inside[-1][0],pt(-r*.66,ledge),pt(-r*.48,depth),
                          pt(r*.48,depth),pt(r*.66,ledge),inside[-1][-1]])
        self.socket([outer[0][0],*floor[0],*[r[-1] for r in outer],
                     *floor[-1][::-1],*[r[0] for r in outer[:0:-1]]])
        for i in (0,24):
            for j in range(8):
                f=[outer[i][j+1],outer[i][j],inside[i][j],inside[i][j+1]]
                self.emit(f if i==0 else f[::-1],2 if j in (1,6) else 10)
        for i in range(24):
            for rows,tiles in [(outer,[9,9,8,7,7,8,9,9]),(inside,[10,2,9,9,9,9,2,10]),
                               (floor,[10,17,16,17,10])]:
                for j,tile in enumerate(tiles):
                    a,b=rows[i],rows[i+1]
                    face=[a[j],a[j+1],b[j+1],b[j]]
                    if rows is not floor and 0<j<7:self.roofs.add(len(self.faces))
                    if rows is inside and j in (0,7) and i in (5,6,17,18):
                        face.reverse()
                        mid=mix(face[0],face[2],.5)
                        frame=[mix(mid,p,.84) for p in face]
                        recess=[(u+(-1 if j==0 else 1)*w*.16,vv,zz) for u,vv,zz in frame]
                        self.band(face,frame,17)
                        self.band(frame,recess,10)
                        self.emit(recess,6)
                    else:self.emit(face[::-1] if rows is inside else face,tile)
        self.q.hall=(o,w,d)

    def hall(self,o,w,d,kind):
        """Street shell, inset rooms, rising promenade and central court."""
        mall=kind=='mall'
        n=48
        base=self.socket(ellipse(o,w,d,n,.52 if mall else .69))
        def ring(radius,z):
            return [up(mix(o,p,radius),z) for p in base]
        wall=0
        floor=16
        height=17 if mall else 14
        rim=ring(.76,0)
        inner=ring(.51,0)
        south=36
        plateau=self.q.rng.choice([10,12,14])
        def rise(j):
            distance=abs((j-south+24)%48-24)
            return .12+5.88*min(1,max(0,(distance-3)/plateau))
        edge=[up(p,rise(j)) for j,p in enumerate(inner)]
        landing=[up(p,rise(j)) for j,p in enumerate(rim)]
        crown=ring(.76,height)
        # Inset a bay with a walkable threshold and flared side reveals.
        def chamber(a,b,c,e,u,v,style):
            front=[a,b,c,e]
            lo=mix(a,b,.09)
            hi=mix(a,b,.91)
            door=[up(lo,.08),up(hi,.08),up(hi,4.65),up(lo,4.65)]
            self.band(front,door,style)
            back=[mix(u,v,.12),mix(u,v,.88)]
            back.extend([up(back[1],4.57),up(back[0],4.57)])
            for k,t in enumerate([floor,wall,2,wall]):
                l=(k+1)%4
                self.emit([door[k],door[l],back[l],back[k]],t)
            self.emit(back,6 if j%3==0 else 15)
        top=ring(1,height)
        for j in range(n):
            k=(j+1)%n
            a,b=base[j],base[k]
            p,q=rim[j],rim[k]
            A,B=landing[j],landing[k]
            C,D=edge[j],edge[k]
            # A single vaulted entrance joins the garden and the lobby.
            if 34<=j<38:
                def arch(i):return 5+2.5*max(0,1-((i-36)/2)**2)**.5
                l,r=arch(j),arch(k)
                x,y=up(a,l),up(b,r)
                u,v=up(p,l),up(q,r)
                self.emit([a,b,B,A],floor)
                self.emit([u,v,y,x],2)
                if j==34:self.emit([A,u,x,a],wall)
                if k==38:self.emit([b,y,v,B],wall)
                self.emit([x,y,top[k],top[j]],wall)
                self.emit([u,crown[j],crown[k],v],wall)
            else:
                if j in (33,38):
                    for l,r,s,t,split in [(a,b,top[k],top[j],j==33),(B,A,crown[j],crown[k],j==38)]:
                        mid=up((b if split else a) if l==a else (p if split else q),5)
                        if split:
                            self.emit([l,r,mid],wall)
                            self.emit([l,mid,s,t],wall)
                        else:
                            self.emit([l,r,mid],wall)
                            self.emit([mid,r,s,t],wall)
                    self.emit([A,B,D,C],floor)
                    self.emit([inner[k],inner[j],C,D],17)
                    continue
                f=[a,b,top[k],top[j]]
                mid=mix(a,b,.5)
                frame=[up(mix(mid,a,.76),6.9),up(mix(mid,b,.76),6.9),
                       up(mix(mid,b,.76),11.7),up(mix(mid,a,.76),11.7)]
                self.band(f,frame,wall)
                self.emit(frame,15)
                if rise(j)==rise(k) and (mall or j%2==0):
                    chamber(B,A,crown[j],crown[k],up(mix(o,b,.95),rise(k)+.08),
                            up(mix(o,a,.95),rise(j)+.08),2)
                else:
                    self.emit([B,A,crown[j],crown[k]],15 if mall else wall)
            self.emit([A,B,D,C],16)
            if rise(j)==rise(k)==6:
                chamber(inner[k],inner[j],C,D,up(q,.08),up(p,.08),17)
            else:
                self.emit([inner[k],inner[j],C,D],17)
        start=len(self.faces)
        prev=crown
        for radius,h,t in [(.66,1,2),(.49,2,0),(.4,3,17),(.37,4,19)]:
            row=ring(radius,height+h)
            self.band(prev,row,t,True)
            prev=row
        for radius in (.28,.19,.1):
            row=ring(radius,height+5-6*radius**2)
            self.band(prev,row,19,True)
            prev=row
        self.cap(prev,up(o,height+5),19,True)
        rows=[(1.03,.6,2),(1.04,1,14),(.84,4,3),(.76,4.5,17),(.7,5,4),(.5,7,4)]
        if mall:
            self.loft(top,up(o,height),rows,3)
        else:
            prev=top
            for size,h,t in rows:
                row=ring(size,height+h)
                self.band(prev,row,t)
                prev=row
            self.band(prev,ring(.39,height+7),17)
            dome=ellipse(up(o,height+8),w*.31,w*.31,48)
            self.band(ring(.39,height+7),dome,4)
            self.loft(dome,up(o,height+8),[(1,1,14),(.98,3,15),(.95,4,17),
                      (.83,7,3),(.53,10,3),(.21,12,3),(.15,13,14),(.02,16,14)],14)
        self.roofs.update(range(start,len(self.faces)))
        # A sunken crypt, garden reception rotunda or tiered fountain.
        prev=inner
        for radius,z,t in [(.4,0,16),(.35,0,2),(.23,0,16),(.16,0,16)]:
            row=ring(radius,z)
            for j in range(n):
                k=(j+1)%n
                face=[prev[j],prev[k],row[k],row[j]]
                if radius==.23 and j in (0,5,11,12,18,23,24,29,42,47):
                    # Planting islands in the concourse and gilded lobby piers.
                    center=tuple(sum(c)/4 for c in zip(*face))
                    bed=[mix(center,p,.77) for p in face]
                    self.band(face,bed,t)
                    if mall:
                        profile=[(1,.58,4),(.95,.71,17),(.74,.74,7),(.3,.98,8),
                                 (.22,4.6,23),(1.12,5.34,8),(.4,6,7)]
                    else:
                        profile=[(1,.42,17),(.7,.69,14),(.63,5,0),(1,5.46,2),
                                 (.93,5.77,14),(.02,7,3)]
                    self.loft(bed,center,profile,7 if mall else 14)
                else:self.emit(face,t)
            prev=row
        if mall:
            self.loft(prev,o,[(.96,.46,17),(.86,.46,16),(.8,.27,12),(.32,.27,12),
                (.26,2.6,13),(.53,3,17),(.49,3.3,12),(.1,3.3,12),(.08,6,13)],14)
        else:
            self.loft(prev,o,[(.93,.18,17),(.6,.18,4),(.48,1.1,5),(.5,1.3,14)],5)
        self.q.hall=(o,w,d)
        self.q.prom=[mix(a,b,.5) for a,b in zip(edge,landing)]

    def cascade(self,o,w,d):
        # Two streams share a single shoreline. Water runs down the
        # inner rock face and meets the pool on the same boundary edges.
        base=self.socket(ellipse(o,w*.76,d*.72,40))
        prev=base
        for radius,h,t in [(.95,1,9),(.86,10,9),(.78,11,8),(.7,9,9),(.67,0,9)]:
            row=[]
            for j,p in enumerate(base):
                strength=max(0,min(1,(sin(j*pi/20)-.26)*3))
                z=h*strength+.12*(1-strength) if h else -.32
                row.append(up(mix(o,p,radius),z))
            for j in range(40):
                wet=j in (6,7,8,12,13,14) and radius<=.78
                self.emit([prev[j-1],prev[j],row[j],row[j-1]],13 if wet else t)
            prev=row
        self.cap(prev,up(o,-.32),12)

    def art(self,kind,o,w,d):
        x,y,z=o
        def at(u,v):return (x+w*u,y+d*v,z)
        if kind=='pond':
            self.feature(o,w*.64,d*.61,[(.88,-.36,8),(.7,-.36,12)],12,28)
            self.crossing(o,w*.86,1.55,min(w*.14,3.5),0,5)
        elif kind=='tomb':self.crypt(o,w*.86,d*.81)
        elif kind in ('hotel','mall'):
            self.hall(o,w*(.92 if kind=='mall' else .69),d*(.92 if kind=='mall' else .64),kind)
            if kind=='hotel':
                for sign in (-1,1):
                    self.building(at(.8*sign,-.44),w*.108,d*.185,'beacon')
        elif kind in ('gazebo','vault','altar'):
            self.pavilion(o,min(w,d)*.5)
        elif kind=='falls':
            self.cascade(o,w,d)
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
                if not any((inside(c,a,b) or margin(c,a,b)<2) for c in self.cuts):
                    extra.append((a,b,height(a,b)))
        rings=[[(x,y,height(x,y)) for x,y in r] for r in self.bounds]
        pts,faces,groups=plane(rings[:1]+[r[::-1] for r in rings[1:]]+self.cuts,extra)
        if any(len(p)!=3 for p in pts):raise ValueError('Crossing footprints')
        def bottom(p):return (*p[:2],-24)
        tile=[7,16,8][self.q.c.index]
        walk=[]
        for tri,g in zip(faces,groups):
            if 0 not in g or any(0<i<len(rings) for i in g):continue
            f=[pts[i] for i in tri]
            if len(g)==1:
                self.emit(f,tile)
                walk.append(f)
            self.emit([bottom(p) for p in reversed(f)],9)
        for r in rings:
            dr=offset(r)
            def flare(row,k):
                return [(x+k*u,y+k*v,z) for (x,y,z),(u,v) in zip(row,dr)]
            foot=flare(level(r,-1),.38)
            self.band(list(map(bottom,r)),foot,9)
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
        if self.q.c.index==1:
            self.q.entry=self.q.prom[36]
            self.q.goal=self.q.prom[12]
            self.q.reached=all(abs(b[2]-a[2])<.7*dist(a[:2],b[:2])
                               for a,b in zip(self.q.prom,self.q.prom[1:]))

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
