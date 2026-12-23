"""Direct polygon modelling of landforms, architecture and interiors."""
from math import pi, sin, cos, atan2, hypot, dist
from .mapping import course,chain
from .contours import plane,mix,inside,margin,offset

def up(p,h):return p[0],p[1],p[2]+h

def level(r,h):return [up(p,h) for p in r]

def ellipse(o,w,d,n=20,power=1):
    def axis(a):return (1 if a>0 else -1)*abs(a)**power
    return [(o[0]+w*axis(cos(2*pi*j/n)),o[1]+d*axis(sin(2*pi*j/n)),o[2]) for j in range(n)]

class Model:
    def __init__(self,q,charts):
        self.q=q
        q.pillars=[]
        self.faces=[]
        self.charts=charts
        self.cuts=[]
        self.lights=[]
        self.roofs=set()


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

    def pillar(self,base,h,ceiling=None):
        """Bevel four-sided sockets to true eight-edge shaft loops."""
        center=tuple(sum(c)/len(c) for c in zip(*base))
        def octagon(face):
            return [mix(center,mix(face[i-1],face[i],u),.87)
                    for i in range(4) for u in (.25,.75)]
        def adapter(face,ring,reverse=False):
            for i in range(4):
                a,b,c=ring[2*i],ring[2*i+1],ring[(2*i+2)%8]
                for f in ([face[i-1],face[i],b,a],[face[i],c,b]):
                    self.emit(f[::-1] if reverse else f,14)
        shape=octagon(base) if len(base)==4 else base
        if len(base)==4:adapter(base,shape)
        assert len(shape)==8
        self.q.pillars.append(shape)
        # Shaft taper, neck, spread, abacus, body and collar materials.
        taper,neck,bell,cap,body,collar=[
            (.64,.56,.96,.9,0,2),(.76,.74,.86,1,16,2),
            (.83,.61,1,.79,10,8),(.55,.44,1,.94,10,17),
            (.7,.42,.77,.97,9,14),(.56,.66,.98,.72,23,8),
            (.69,.62,.83,.99,5,17),(.82,.75,.94,.8,0,5)][self.q.c.index]
        rows=[(1,.07,10),(.93,.1,14),(taper,.15,collar),(neck,.7,body),
              (neck+.07,.74,14),(neck,.77,collar),(bell,.91,2),(cap,.95,14),(cap,1,collar)]
        prev=shape
        for size,z,t in rows:
            row=[up(mix(center,p,size),h*z) for p in shape]
            self.band(prev,row,t)
            prev=row
        if ceiling is None:self.cap(prev,up(center,h),14)
        else:adapter(ceiling,prev,True)

    def column(self,o,r,h):
        self.pillar(self.socket(ellipse(o,r,r,8)),h)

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
                self.pillar(a,5,b)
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
            outer.append([pt(-b,0),pt(-b*.96,h*.65+7),pt(-b*.82,h+6),
                          pt(-b*.48,h+7),pt(0,h+8),pt(b*.48,h+7),
                          pt(b*.82,h+6),pt(b*.96,h*.65+7),pt(b,0)])
            ledge=depth+min(1,i/3,(24-i)/3)*1.45
            inside.append([pt(-r,ledge),pt(-r,depth+h*.55),pt(-r*.85,depth+h*.8),
                           pt(-r*.53,depth+h*.96),pt(0,depth+h*1.07),
                           pt(r*.53,depth+h*.96),pt(r*.85,depth+h*.8),
                           pt(r,depth+h*.55),pt(r,ledge)])
            floor.append([inside[-1][0],pt(-r*.66,ledge),pt(-r*.48,depth),
                          pt(r*.48,depth),pt(r*.66,ledge),inside[-1][-1]])
        def seam(i,k,j):
            n=1 if j==0 else -2
            return outer[i][j],outer[k][j],outer[i][n],outer[k][n]
        self.front=seam(0,1,0),seam(0,1,-1)
        self.rear=seam(24,23,-1),seam(24,23,0)
        self.sill=[outer[0][0],*floor[0],outer[0][-1]]
        self.exit=[outer[-1][-1],*floor[-1][::-1],outer[-1][0]]
        self.east=[r[-1] for r in outer[2:-2]]
        self.west=[r[0] for r in outer[2:-2][::-1]]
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
                    if rows is outer and i in (0,23) and j in (0,7):continue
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

    def mall(self):
        """Two storeys share a perimeter. Portals extrude into tenant spaces,
        and two opposing escalator decks stitch the gallery to the plaza."""
        q=self.q
        rng=q.rng
        _,_,w,d,*_=q.districts[0]
        food=rng.choice([-1,1])
        q.food=food
        q.ramps=[]
        q.wings=[]
        q.venues=[]
        limits={-1:0,0:0,1:0}
        def patch(loop,holes=(),tile=16,flip=False):
            points,tris,owners=plane([loop,*holes])
            for tri,g in zip(tris,owners):
                if list(g)==[0]:
                    f=[points[i] for i in tri]
                    self.emit(f[::-1] if flip else f,tile)

        def fixture(face,profile,tile,scale=.76):
            center=tuple(sum(col)/len(col) for col in zip(*face))
            inset=[mix(center,p,scale) for p in face]
            self.band(face,inset,16)
            self.loft(inset,center,profile,tile)

        def tenant(face,depth,sign):
            # face runs right to left along the threshold, then up.
            a,b,c,e=face
            dx,dy=b[0]-a[0],b[1]-a[1]
            length=hypot(dx,dy)
            lo,hi=mix(a,b,.075),mix(a,b,.925)
            height=min(4.6,c[2]-b[2]-.32)
            door=[lo,hi,up(hi,height),up(lo,height)]
            door[:2]=level(door[:2],.055)
            self.band(face,door,2)
            back=[(x-dy*depth/length,y+dx*depth/length,z) for x,y,z in door]
            self.band(door,back,0)
            self.emit(back,sign)

        def wing(face,side,upper,north=False):
            a,b,c,e=face
            x,y,z=a
            serving=side==food and not upper and not north
            length=rng.choice([30,35,41])
            def local(t,v,h):
                return (-v,d+t,h) if north else (x+side*t,v,h)
            q.wings.append(local(length-4,0,z))
            def section(t,r):
                return [local(t,v,h) for v,h in [(side*r,z),(-side*r,z),(-side*r,z+6),(side*r,z+6)]]
            # Narrow arcade opens into a wider anchor hall.
            prev=section(0,5)
            prev=level(prev,.07)
            self.band(face,prev,17)
            for j,(t,r) in enumerate([(7,5),(12,11),(18,11),(length-6,11),(length,11)]):
                row=level(section(t,r),.07)
                for k in range(4):
                    n=(k+1)%4
                    f=[prev[k],prev[n],row[n],row[k]]
                    if k==2:
                        self.roofs.add(len(self.faces))
                        self.emit(f,19 if j>=2 else 0)
                    elif k in (1,3) and j>=2:
                        # Orient the reveal along the floor.
                        if k==1:f=f[3:]+f[:3]
                        else:f=f[1:]+f[:1]
                        if serving:
                            # A projecting concession counter and striped fascia.
                            mid=mix(f[0],f[2],.5)
                            front=[mix(mid,p,.91) for p in f]
                            self.band(f,front,4)
                            self.emit(front,22+j,[(0,0),(1,0),(1,1),(0,1)])
                        else:tenant(f,3,6 if j==3 else 15)
                    elif k==0 and j>=2 and serving:
                        if j==2:
                            middle=mix(f[0],f[1],.5)
                            middle=mix(middle,mix(f[2],f[3],.5),.1)
                            self.emit([f[0],f[1],middle],16)
                            for l,h in zip([0,.13,.31,.45,.55,.69,.87],[.13,.31,.45,.55,.69,.87,1]):
                                self.emit([mix(f[3],f[2],l),middle,mix(f[3],f[2],h)],16)
                            self.emit([f[1],f[2],middle],16)
                            self.emit([f[3],f[0],middle],16)
                            continue
                        # Divide the court into seating aisles and serving counters.
                        for l,h in zip([0,.13,.31,.45,.55,.69,.87],[.13,.31,.45,.55,.69,.87,1]):
                            quad=[mix(f[0],f[1],l),mix(f[0],f[1],h),
                                  mix(f[3],f[2],h),mix(f[3],f[2],l)]
                            if l in (0,.87):fixture(quad,[(1,1.1,3),(1.04,1.27,17)],16,.91)
                            elif l in (.31,.55):fixture(quad,[(.35,.16,14),(.22,1,0),(1,1.13,4)],16,.54)
                            else:self.emit(quad,16)
                    else:self.emit(f,16 if k==0 else 0)
                prev=row
            if serving:
                center=mix(prev[0],prev[2],.5)
                self.cap([mix(prev[0],prev[1],s) for s in [0,.13,.31,.45,.55,.69,.87,1]]+prev[2:],center,3)
                for poly,_ in self.faces[-10:]:
                    self.charts[poly]=[((11-side*v)/7.5,(h-z)/6.2) for u,v,h in poly]
            elif upper:
                # A sloped foyer leads to a raised cinema or games lounge.
                prev_end=prev
                for distance,radius,h in [(0,3,.09),(10,3,3.4),(13,9,3.4),(18,9,3.4),(25,9,3.4)]:
                    row=[local(length+distance,v,z+h+b) for v,b in
                         [(side*radius,0),(-side*radius,0),(-side*radius,4.6),(side*radius,4.6)]]
                    for l in range(4):
                        n=(l+1)%4
                        panel=[prev_end[l],prev_end[n],row[n],row[l]]
                        if l==2:self.roofs.add(len(self.faces))
                        if distance in (18,25) and l in (1,3):
                            f=panel[3:]+panel[:3] if l==1 else panel[1:]+panel[:1]
                            tenant(f,3,6 if side==1 else 15)
                        elif distance in (18,25) and l==0:
                            # Reserve a central aisle and two banks of fixtures.
                            slots=[]
                            for u in (-6,-4,-2,2,4,6):
                                t=length+distance-(2.7 if distance==18 else 4)
                                def base(y0,y1):
                                    return [local(t+dy,side*(u+du),z+h)
                                            for du,dy in [(.76,y0),(-.76,y0),(-.76,y1),(.76,y1)]]
                                foot=base(-.8,.8)
                                slots.append(foot)
                                if side==1:
                                    cushion=level(foot,.62)
                                    rest=level(base(-.8,-.53),.62)
                                    for i in range(4):
                                        k=(i+1)%4
                                        if i in (1,3):
                                            m=rest[2 if i==1 else 3]
                                            self.emit([foot[i],foot[k],m],5)
                                            self.emit([foot[i],m,cushion[i]],5)
                                            self.emit([foot[k],cushion[k],m],5)
                                        else:self.emit([foot[i],foot[k],cushion[k],cushion[i]],5)
                                    self.emit([rest[3],rest[2],cushion[2],cushion[3]],30)
                                    # Continue the rear edge up to the backrest.
                                    high=level(rest,.83)
                                    for i in (0,2):
                                        self.emit([rest[i],rest[i+1],high[i+1],high[i]],30)
                                    for i in (1,3):
                                        k=(i+1)%4
                                        self.emit([rest[i],rest[k],high[k],high[i]],30)
                                    self.emit(high,17)
                                else:
                                    prev_case=foot
                                    for dx,dz,tile in [(-.8,1,10),(-.35,1.18,2),
                                                       (-.16,2.23,31),(-.57,2.48,6)]:
                                        body=level(base(dx,.8),dz)
                                        self.band(prev_case,body,tile)
                                        prev_case=body
                                    self.emit(prev_case,3)
                            patch(panel,slots,10)
                        else:self.emit(panel,2 if not distance else [4,0,10,0][l])
                    prev_end=row
                self.bay(row,31 if side==1 else 6,.14)
                q.venues.append(local(length+11,0,z+3.4))
            else:self.emit(prev,6)
            extent=length+(29 if upper else 4)
            limits[0 if north else side]=max(limits[0 if north else side],extent)


        south=[(-w+6,-d),(-23,-d),(-16,-d),(-8,-d),(8,-d),(16,-d),(23,-d),(w-6,-d)]
        east=[(w,-d+6),(w,-11),(w,11),(w,d-6)]
        half=south+east
        wall=[(x,y,0) for x,y in half+[(-x,-y) for x,y in half]]
        gallery=[(x*.79,y*.76,7) for x,y,z in wall]
        soffit=level(gallery,-.85)
        self.band(level(wall,6.15),soffit,0,True)
        def guard(face,tile):
            # Keep the original four perimeter edges for a welded landing.
            def pt(u,v):return mix(mix(face[0],face[1],u),mix(face[3],face[2],u),v)
            if tile==16:
                inset=[pt(.025,.89),pt(.975,.89),pt(.975,.985),pt(.025,.985)]
                self.band(face,inset,16)
                self.band(inset,level(inset,.81),3)
                self.band(level(inset,.81),level(inset,.94),14)
                self.emit(level(inset,.94),17)
            else:
                center=[pt(.09,.01),pt(.91,.01),pt(.91,.99),pt(.09,.99)]
                self.emit(center,29,[(0,0),(1,0),(1,1),(0,1)])
                for n in range(4):
                    k=(n+1)%4
                    side=[face[n],face[k],center[k],center[n]]
                    if n%2:
                        inset=[mix(mix(side[0],side[2],.5),v,.965) for v in side]
                        self.band(side,inset,14)
                        side=inset
                        self.band(side,level(side,.72),3)
                        self.band(level(side,.72),level(side,.84),2)
                        self.emit(level(side,.84),14)
                    else:self.emit(side,14)
        for j,a in enumerate(wall):
            k=(j+1)%len(wall)
            b=wall[k]
            for h in (0,7):
                face=[up(b,h),up(a,h),up(a,h+6.15),up(b,h+6.15)]
                if j%12==9:wing(face,1 if j==9 else -1,h)
                elif j==15 and h in q.anchor:wing(face,1,h,True)
                else:tenant(face,4.3,15 if j%3 else 6)
            deck=[up(a,7),up(b,7),gallery[k],gallery[j]]
            if j in (1,13):self.emit(deck,16)
            else:guard(deck,16)
            fascia=[gallery[j],gallery[k],soffit[k],soffit[j]]
            if j in (1,13):
                # The last horizontal quad replaces a matching cut in the floor.
                prev=fascia
                direction=1 if j==1 else -1
                route=[]
                for i in range(10):
                    t=min(1,i/8)
                    height=7-6.15*t
                    y=a[1]*.76+direction*i*2.5
                    row=[(p[0],y,height) for p in gallery[j:j+2]]
                    row+=level(row[::-1],-.85)
                    if i==9:row[:2]=level(row[:2],-.73)
                    route.append(mix(row[0],row[1],.5))
                    if i:
                        for l,tile in enumerate([23,17,10,17]):
                            n=(l+1)%4
                            f=[prev[l],prev[n],row[n],row[l]]
                            if i==9 and l==2:self.socket(f[::-1])
                            elif l==0:guard(f,29)
                            else:self.emit(f,tile)
                    prev=row
                self.emit(row,2)
                q.ramps.append(route)
            else:self.emit(fascia,2)

        for side in (-1,1):
            for y in (-13,13):
                self.column((side*10,y,0),1.12,8)
        fountain=self.socket(ellipse((0,0,0),7,7,32))
        q.fountain=fountain
        self.loft(fountain,(0,0,0),[(1,.53,17),(.9,.53,16),(.82,.36,12),
                  (.22,.36,12),(.19,2.4,13),(.51,2.8,2),(.46,3,12),(.1,3,12),(.06,5,13)],14)
        patch(wall,self.cuts)
        start=len(self.faces)
        ceiling=level(wall,13.15)
        glass=ellipse((0,0,17),14,14,32)
        q.oculus=glass
        patch(ceiling,[level(glass,-3.85)],0,True)
        self.band(level(glass,-3.85),glass,19,True)
        # Return the atrium opening through the shell at the skylight.
        # Project tenant depths and anchor halls onto the outside elevations.
        east=w+limits[1]
        west=-w-limits[-1]
        edge=w+7
        cap=d+7
        plan=[(-edge+5,-cap),(-14,-cap),(-10,-cap-3),(10,-cap-3),(14,-cap),
              (edge-5,-cap),(edge,-cap+5),(edge,-17),(east-4,-17),(east,-13),
              (east,13),(east-4,17),(edge,17),(edge,cap-5),(edge-5,cap)]
        if limits[0]:
            tip=d+limits[0]
            plan.extend([(17,cap),(17,tip-4),(13,tip),(-13,tip),(-17,tip-4),(-17,cap)])
        plan.extend([(-edge+5,cap),(-edge,cap-5),(-edge,17),(west+4,17),(west,13),
                     (west,-13),(west+4,-17),(-edge,-17),(-edge,-cap+5)])
        outer=[]
        for i,b in enumerate(plan):
            a=plan[i-1]
            count=max(1,round(dist(a,b)/8))
            outer.extend([(*mix(a,b,k/count),-2) for k in range(count)])
        patch(outer,tile=10,flip=True)
        prev=outer
        for z,t in [(0,10),(5.9,15),(6.8,2),(7,14),(13.2,15),(15.6,4),(16.4,17),(17,0)]:
            row=[(x,y,z) for x,y,_ in outer]
            if t==15:
                for j,p in enumerate(prev):
                    f=[prev[j-1],p,row[j],row[j-1]]
                    x,y,_=mix(*f[::2],.5)
                    marquee=abs(x)<10 and y<-cap
                    anchor=abs(x)>edge+1 or y>cap+1
                    if z<6 and anchor:self.emit(f,0)
                    else:self.bay(f,6 if marquee or (anchor and j%3==0) else 15,.65 if marquee else .3)
            else:self.band(prev,row,t)
            prev=row
        roof=prev
        # The roof steps up above the cinema and over the central light well.
        crown=ellipse((0,0,17),w-2,d-2,32,.58)
        roofs=[crown]
        for vx,vy,_ in q.venues:
            north=bool(vy)
            center=(0,vy+5,17) if north else (vx+(5 if vx>0 else -5),0,17)
            cap=ellipse(center,11,10,16,.55)
            roofs.append(cap)
            self.loft(cap,center,[(1,1,0),(.99,1.4,2),(.88,3,4),(.8,3.5,17)],3)
        patch(roof,roofs,0)
        prev=crown
        for radius,h,t in [(1,1,2),(.94,2,3),(.83,2.4,17),(.7,4,19)]:
            row=ellipse((0,0,17+h),16,16,32) if t==19 else ellipse((0,0,17+h),(w-2)*radius,(d-2)*radius,32,.58)
            self.band(prev,row,t)
            prev=row
        self.band(prev,glass,3)
        self.roofs.update(range(start,len(self.faces)))
        q.roofs=self.roofs
        q.hall=((0,0,0),w+max(limits.values()),d)
        q.entry=(0,-d+4,0)
        q.goal=(food*(w+18),0,.07)
        q.prom=gallery
        q.reached=all(abs(a[2]-b[2])<.45*dist(a[:2],b[:2])
                      for route in q.ramps for a,b in zip(route,route[1:]))

    def bay(self,f,tile=15,depth=.24,span=(.17,.84)):
        """A projecting sill and recessed glazing, in the face's local frame."""
        a,b,c,d=f
        dx=b[0]-a[0]
        dy=b[1]-a[1]
        length=hypot(dx,dy)
        def panel(u,v,out):
            x,y,z=mix(mix(a,b,u),mix(d,c,u),v)
            return (x+out*dy/length,y-out*dx/length,z)
        prev=f
        low,high=span
        for width,h0,h1,out,t in [(.82,low,high,0,0),(.8,low+.01,high-.01,depth,17),
                                  (.7,low+.045,high-.045,depth,14)]:
            row=[panel(u,v,out) for u,v in [((1-width)/2,h0),((1+width)/2,h0),
                                             ((1+width)/2,h1),((1-width)/2,h1)]]
            self.band(prev,row,t)
            prev=row
        self.emit(prev,tile)

    def hotel_wing(self,o,base,top):
        """Two upper passages behind reception. Each bedroom uses the same
        station interval as its exterior bay. The far rooms rise above the lobby."""
        x,y,z=o
        count=self.q.rng.choice((3,4,5))
        self.guest_length=4+6*count
        self.q.rooms=[]
        def point(u,v,h):return (x+u,y+24+v,z+h)
        stations=[0,4]+[4+6*i for i in range(1,count+1)]
        # The envelope grows from two omitted wall panels and continues
        # the plinth around the new footprint.
        right=[base[11]]
        left=[base[13]]
        for v in stations[1:]:
            right.append(point(13,v,0))
            left.append(point(-13,v,0))
        end=self.guest_length
        tip=point(0,end+1,0)
        self.back=base[2:11]+right+[tip]+left[::-1]+base[14:23]
        eaves=[top[11],top[12],top[13]]
        for i in range(1,len(right)):
            a,b=right[i],left[i]
            crown=[up(a,16),point(0,stations[i],20),up(b,16)]
            for j in range(2):
                self.roofs.add(len(self.faces))
                self.emit([eaves[j+1],eaves[j],crown[j],crown[j+1]],3)
            for s,t,l,r in [(right[i-1],a,eaves[0],crown[0]),(b,left[i-1],crown[2],eaves[2])]:
                datum=6.07+min(3,max(0,(stations[i]-7)*.2))
                self.bay([s,t,r,l],15 if i>1 else 6,.4,(datum/16,(datum+4)/16))
            eaves=crown
        self.bay([right[-1],tip,eaves[1],eaves[0]])
        self.bay([tip,left[-1],eaves[2],eaves[1]])

    def guest_passage(self,o,j,face):
        x,y,z=o
        side=1 if j==11 else -1
        def section(v,lo,hi,h):
            u,t=(lo,hi) if side==1 else (-hi,-lo)
            return [(x+a,y+24+v,z+h+b) for a,b in [(u,0),(t,0),(t,4.2),(u,4.2)]]
        a,b,c,d=face
        prev=[up(mix(a,b,u),v) for u,v in [(.13,.07),(.85,.07),(.85,4.27),(.13,4.27)]]
        self.band(face,prev,2)
        end=self.guest_length
        for v in [1,4]+list(range(10,round(end)+1,6)):
            row=section(v,.38,4.3,6.07+min(3,max(0,(v-4)*.2)))
            for k,tile in enumerate([30,0,16,0]):
                n=(k+1)%4
                f=[prev[k],prev[n],row[n],row[k]]
                if k==2:self.roofs.add(len(self.faces))
                if v>=10 and k==(1 if side==1 else 3):
                    # Door cut into corridor, level floor beyond a sloped sill.
                    f=f[3:]+f[:3] if k==1 else f[1:]+f[:1]
                    p,q=f[:2]
                    sill=[up(mix(p,q,u),.045) for u in (.32,.68)]
                    door=sill+level(sill[::-1],3.25)
                    self.band(f,door,5)
                    h=mix(*sill,.5)[2]
                    def jamb(dx,half):
                        return [(x+side*dx,y+24+v-3+side*b,h+c)
                                for b,c in [(half,0),(-half,0),(-half,3.7),(half,3.7)]]
                    near=jamb(5.15,2.67)
                    back=jamb(12,2.67)
                    self.band(door,near,0)
                    for l in range(4):
                        m=(l+1)%4
                        panel=[near[l],near[m],back[m],back[l]]
                        if l==0:
                            center=mix(mix(panel[0],panel[1],.28),mix(panel[3],panel[2],.28),.63)
                            bed=[mix(center,p,.43) for p in panel]
                            self.band(panel,bed,5)
                            self.loft(bed,center,[(1,.42,5),(.98,.65,0),(.92,.7,4)],4)
                            self.q.rooms.append(mix(panel[0],panel[1],.5))
                        else:
                            if l==2:self.roofs.add(len(self.faces))
                            self.emit(panel,0)
                    self.emit(back,15)
                else:self.emit(f,tile)
            prev=row
        self.emit(prev,6)

    def hotel(self,o,w,d):
        """Street shell, inset rooms, rising promenade and central court."""
        n=48
        base=self.socket(ellipse(o,w,d,n,.69))
        def ring(radius,z):
            return [up(mix(o,p,radius),z) for p in base]
        wall=0
        floor=16
        height=14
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
            if style==17:
                # Narrow vestibule opening onto a furnished guest chamber.
                jamb=[mix(back[0],back[1],t) for t in (.22,.78)]
                jamb=level(jamb,.04)+level(jamb[::-1],3.42)
                self.band(back,jamb,5)
                def extend(p,f):
                    return (o[0]+(p[0]-o[0])*f,o[1]+(p[1]-o[1])*f,p[2])
                threshold=[extend(p,1.05) for p in jamb]
                self.band(jamb,threshold,5)
                far=[extend(p,1.27) for p in back]
                near=[extend(p,1.07) for p in back]
                self.band(threshold,near,0)
                room=[near[0],near[1],far[1],far[0]]
                center=mix(room[0],room[2],.56)
                bed=[mix(center,p,.55) for p in room]
                self.band(room,bed,5)
                self.loft(bed,center,[(1,.42,5),(.97,.69,0),(.93,.72,4)],4)
                for i in (1,2,3):
                    k=(i+1)%4
                    self.emit([near[i],near[k],far[k],far[i]],0)
                self.emit(far,15)
            else:self.emit(back,6 if j%3==0 else 15)
        top=ring(1,height)
        self.front=[(base[j],base[k],top[j],top[k]) for j,k in [(24,23),(0,1)]]
        self.sill=base[24:]+base[:1]
        self.hotel_wing(o,base,top)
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
                self.bay([x,y,top[k],top[j]],6 if j in (35,36) else 15,.6)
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
                if j in (11,12):
                    self.guest_passage(o,j,[B,A,crown[j],crown[k]])
                elif j not in (0,23):
                    if j in (10,13):self.emit(f,0)
                    elif rise(j)==rise(k)==6:
                        self.bay(f,15,.45)
                    elif j in (29,30,31,32,39,40,41,42):
                        self.bay(f,15 if j%2 else 6,.48)
                    else:
                        self.band(f,frame,wall)
                        self.emit(frame,15 if j%2==0 else 6)
                if j in (11,12):pass
                elif rise(j)==rise(k) and j%2==0:
                    chamber(B,A,crown[j],crown[k],up(mix(o,b,.95),rise(k)+.08),
                            up(mix(o,a,.95),rise(j)+.08),2)
                else:
                    self.emit([B,A,crown[j],crown[k]],wall)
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
        prev=top
        for size,h,t in rows:
            row=ring(size,height+h)
            for k in range(9,16):row[k]=up(mix(o,base[k],min(size,.99)),height+h)
            self.band(prev,row,t)
            prev=row
        self.band(prev,ring(.39,height+7),17)
        dome=ellipse(up(o,height+8),w*.31,w*.31,48)
        self.band(ring(.39,height+7),dome,4)
        self.loft(dome,up(o,height+8),[(1,1,14),(.98,3,15),(.95,4,17),
                  (.83,7,3),(.53,10,3),(.21,12,3),(.15,13,14),(.02,16,14)],14)
        self.roofs.update(range(start,len(self.faces)))
        # Hotel reception rotunda.
        prev=inner
        for radius,z,t in [(.4,0,16),(.35,0,2),(.23,0,16),(.16,0,16)]:
            row=ring(radius,z)
            for j in range(n):
                k=(j+1)%n
                face=[prev[j],prev[k],row[k],row[j]]
                if radius==.23 and j in (0,5,11,12,18,23,24,29,42,47):
                    # Gilded lobby piers.
                    center=tuple(sum(c)/4 for c in zip(*face))
                    bed=[mix(center,p,.77) for p in face]
                    self.band(face,bed,t)
                    self.pillar(bed,5.8)
                else:self.emit(face,t)
            prev=row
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

    def palm(self,o,r,angle):
        # Flared root, leaning segmented trunk and eight folded fronds.
        h=2.28*r
        def axis(t):
            lean=.34*r*t*t
            return (o[0]+lean*cos(angle),o[1]+lean*sin(angle),o[2]+h*t)
        prev=self.socket(ellipse(o,.25*r,.25*r,32))
        for t,size in [(.08,.17),(.14,.13),(.4,.104),(.69,.09),(.95,.082),(1,.145)]:
            row=ellipse(axis(t),size*r,size*r,32)
            self.band(prev,row,23)
            prev=row
        x,y,z=axis(1)
        for length,height,tile in [(1,-.06,8),(.81,.18,7),(.38,.33,7)]:
            row=[]
            for j in range(32):
                a=2*pi*j/32
                spread=[.22,.8,1,.8][j%4]
                rad=r*(.14+length*spread*(.91+.09*cos(3*a+angle)))
                lift=r*(height+(.085 if j%4==2 and tile==7 else 0))
                row.append((x+rad*cos(a),y+rad*sin(a),z+lift))
            self.band(prev,row,tile)
            prev=row
        self.cap(prev,(x,y,z+.50*r),7)

    def hedge(self,o,r,angle,arc):
        # Closed curved parterres with a dark foot and rounded leaf canopy.
        def row(width,z):
            points=[]
            for side in (1,-1):
                for i in (range(15) if side==1 else range(14,-1,-1)):
                    a=angle+arc*(i/14-.5)
                    s=r+side*width*(.58 if i in (0,14) else 1)
                    points.append((o[0]+s*cos(a),o[1]+s*sin(a),o[2]+z))
            return points
        last=self.socket(row(.77,0))
        for width,z,t in [(1,.3,8),(1.04,2.25,8),(.86,2.8,28),(.5,3.03,28)]:
            nxt=row(width,z)
            self.band(last,nxt,t)
            last=nxt
        for j in range(14):
            self.emit([last[j],last[j+1],last[-2-j],last[-1-j]],28)

    def terraces(self,o,r,steps,build):
        """Reserve the whole rise before inserting the hilltop landmark.
        Each bench has a broad sloped approach opposite the retaining face."""
        base=self.socket(ellipse(o,r,r,32,.88))
        start=len(self.cuts)
        rise=min(1.18,r*.46/steps*.48)
        build(up(o,rise*steps))
        holes=self.cuts[start:]
        del self.cuts[start:]
        prev=base
        for i in range(steps):
            for lip in (True,False):
                row=[]
                for j,p in enumerate(base):
                    a=j*pi/16
                    ramp=max(0,(-sin(a)-.54)/.46)
                    radius=1-(i+((.11+.74*ramp) if lip else 1))*.46/steps
                    q=up(mix(o,p,radius),rise*(i+1))
                    row.append(q)
                for j,p in enumerate(prev):
                    tile=7 if not lip else (16 if j in range(22,28) else 9)
                    self.emit([prev[j-1],p,row[j],row[j-1]],tile)
                prev=row
        pts,faces,groups=plane([prev,*holes])
        if any(len(p)!=3 for p in pts):raise ValueError('Terrace overlap')
        for face,g in zip(faces,groups):
            if list(g)==[0]:self.emit([pts[i] for i in face],7)

    def art(self,kind,o,w,d):
        x,y,z=o
        def at(u,v):return (x+w*u,y+d*v,z)
        if kind=='pond':
            self.feature(o,w*.64,d*.61,[(.88,-.36,8),(.7,-.36,12)],12,28)
            self.crossing(o,w*.86,1.55,min(w*.14,3.5),0,5)
        elif kind=='tomb':self.crypt(o,w*.86,d*.81)
        elif kind=='hotel':
            self.hotel(o,w*.69,d*.64)
            for sign in (-1,1):
                self.building(at(.8*sign,-.44),w*.108,d*.185,'beacon')
        elif kind in ('gazebo','vault','altar'):
            self.terraces(o,min(w,d),2,lambda center:self.pavilion(center,min(w,d)*.44))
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
            size=min(w,d)
            def parterre(center):
                for ring in range(2):
                    for j in range(3):
                        self.hedge(center,size*(.20+.18*ring),2*pi*j/3+ring*pi/3+self.q.phase,1.12+.28*ring)
                self.pavilion(center,size*.115)
            self.terraces(o,size*.86,3,parterre)
        else:
            for i in range(5):
                a=i*2*pi/5+self.q.phase
                self.palm(at(.56*cos(a),.55*sin(a)),min(w,d)*(.166+.024*sin(3*a)),a)

    def curtain(self,path,seams):
        """Join the two exposed facade panels to an open run of wall.
        A seam supplies the inside and outside jamb and both crest points.
        The absent panels are now occupied by the wall's cross section.
        """
        left,right=seams
        floor=[left[0],*path,right[0]]
        normals=offset(floor)
        back=[left[1]]+[(x+dx*.72,y+dy*.72,z) for (x,y,z),(dx,dy)
                         in zip(path,normals[1:-1])]+[right[1]]
        swamp=self.q.swamp
        rise=16 if swamp else 14
        top=[left[2]]+[up(mix(a,b,.28),rise) for a,b in zip(floor[1:-1],back[1:-1])]+[right[2]]
        outer=[left[3]]+[up(p,rise) for p in back[1:-1]]+[right[3]]
        self.q.walls.append((floor,top))
        def strip(a,b,t,reverse=False):
            for j in range(1,len(a)):
                f=[a[j-1],a[j],b[j],b[j-1]]
                self.emit(f[::-1] if reverse else f,t)
        # Faceted buttress, frieze, parapet. End sections use the exact
        # edges left by the building, with no overlapping cap or T junction.
        def kind(i):
            if swamp:
                return 'falls' if floor[i][1]==floor[i+1][1]==111 and max(
                    abs(floor[i][0]),abs(floor[i+1][0]))<=6 else 'rock'
            if floor[i][1]<-47:return 'hedge'
            return 'rock' if i%20 in range(7,15) else 'stone'
        masonry=[(0,0),(.14,.06),(.19,.09),(.68,.15),(.74,.2),(.91,.23),(1,.28)]
        foliage=[(0,0),(.09,.32),(.14,.16),(.63,.07),(.88,.08),(.96,.3),(1,.56)]
        cliff=[(0,0),(.16,.35),(.21,.68),(.45,.42),(.69,.23),(.86,.31),(1,.66)]
        waterfall=[(0,0),(.06,.03),(.13,.13),(.53,.24),(.79,.38),(.94,.46),(1,.73)]
        rows=[[] for _ in masonry]
        for i,(a,b) in enumerate(zip(floor,back)):
            style=kind(min(i,len(floor)-2))
            if i and kind(i-1)=='falls':style='falls'
            profile=dict(hedge=foliage,rock=cliff,stone=masonry,falls=waterfall)[style]
            height=rise
            if style=='rock' and 0<i<len(floor)-1:
                height+=self.q.rng.uniform(-1,4.5)
                outer[i]=up(b,height)
            for row,(h,k) in zip(rows,profile):
                shift=self.q.rng.uniform(-.09,.09) if style=='rock' and 0<h<1 else 0
                row.append(up(mix(a,b,k+shift),h*height))
        rows[0]=floor
        rows[-1][0],rows[-1][-1]=top[0],top[-1]
        top[:]=rows[-1]
        for i in range(len(floor)-1):
            tiles={'rock':[9,8,9,9,9,8],'stone':[10,17,0,2,0,14],
                   'hedge':[10,8,28,28,7,7],'falls':[12,13,13,13,13,13]}[kind(i)]
            if i==0 or i==len(floor)-2:
                # Triangulate only the transition beside each facade.
                f=([floor[i],top[i]]+[r[i+1] for r in reversed(rows)] if not i else
                   [r[i] for r in rows]+[top[i+1],floor[i+1]])
                center=mix(mix(floor[i],floor[i+1],.5),mix(top[i],top[i+1],.5),.5)
                self.cap(f,center,9 if swamp else 0)
            else:
                for a,b,t in zip(rows,rows[1:],tiles):
                    self.emit([a[i],b[i],b[i+1],a[i+1]],t)
        strip(top,outer,7 if swamp else 16,True)
        strip(back,outer,9)
        return back

    def build(self):
        q=self.q
        if q.c.index==1:return self.mall()
        if q.c.index>=3:
            from .provinces import build_province
            return build_province(self)
        sites=q.districts+[q.landmark]
        def height(x,y):
            weights=[(2+hypot(x-u,y-v))**-3 for u,v,*_ in sites]
            raw=sum(a*s[4] for a,s in zip(weights,sites))/sum(weights)
            distance=max(0,q.landmark[1]-q.landmark[3]-y-2)
            return q.landmark[4]+(raw-q.landmark[4])*min(1,distance/18)
        x,y,w,d,z,kind=q.landmark
        o=x,y,z
        q.walls=[]
        if q.swamp:self.crypt(o,w,d)
        else:self.hotel(o,w,d)
        # Keep the landmark's walkable floor faces for route validation.
        passage=[f for f,_ in self.faces]
        self.cuts.clear()
        for a,b,u,v,h,k in q.districts:
            self.art(k,(a,b,h),u*.93,v*.93)
        for sign in (-1,1):
            for u,v in ([(10,10),(15,10)] if q.swamp else [(9,17),(16,17)]):
                self.column((sign*u,v,z),1.32,8 if q.swamp else 9)
        if not q.swamp:
            for sign in (-1,1):
                self.building((sign*(w+5),y-19,z),4,5,'beacon')
        walk=[]
        def court(anchors,path,facade,cuts,datum,tile):
            # Keep authored turns and split long spans for texture density.
            from math import ceil
            points=[anchors[0][0][:2],*path,anchors[1][0][:2]]
            bank=[]
            for a,b in zip(points,points[1:]):
                count=ceil(dist(a,b)/6)
                for k in range(count):
                    if not bank and k==0 and a==points[0]:continue
                    u,v=mix(a,b,k/count)
                    bank.append((u,v,datum(u,v)))
            back=self.curtain(bank,anchors)
            ring=[*bank,*facade[::-1]]
            extra=[]
            for _ in range(430):
                u=q.rng.uniform(-76,76)
                v=q.rng.uniform(-103,114)
                if inside(ring,u,v) and margin(ring,u,v)>2 and not any(
                    inside(c,u,v) or margin(c,u,v)<1.5 for c in cuts):
                    extra.append((u,v,datum(u,v)))
            # Set the approach in the floor triangulation, keeping the
            # doorway and the pool clear of overlapping path geometry.
            if q.swamp and facade is self.exit:
                # The upper lip drains directly into a single bank cut.
                lip=[p for p in bank if p[1]==111 and abs(p[0])<=6]
                basin=lip+[(u,v,z) for u,v in [(-10,108),(-8,105),(0,104),(8,105),(10,108)]]
                cuts.append(basin)
                pool=[up(mix((0,108,z),p,.84),-.38) for p in basin]
                self.band(basin,pool,12)
                self.cap(pool,(0,108,z-.38),12)
            approach=[]
            if facade is self.sill:
                sign=1 if q.districts[2][0]>0 else -1
                spine=([(-19,-54),(-23,-41),(-23,-26),(-21,-14),(-12,-5),(0,6),(0,14)]
                       if q.swamp else
                       [(0,-45),(-10,-36),(-14,-24),(-14,-13),(-9,-4),(0,7),(0,16),(0,23)])
                for dx,dy in spine:
                    u=sign*dx
                    approach.append([(u+s,dy,datum(u+s,dy)) for s in (-3,3)])
                strip=[row[1] for row in approach]+[row[0] for row in reversed(approach)]
            pts,faces,owners=plane([ring,*cuts]+([strip] if approach else []),extra)
            if any(len(p)!=3 for p in pts):raise ValueError('Overlapping footprints')
            for tri,g in zip(faces,owners):
                paved=approach and len(g)==2 and 0 in g and len(cuts)+1 in g
                if list(g)==[0] or paved:
                    f=[pts[i] for i in tri]
                    self.emit(f,(10 if q.swamp else 16) if paved else tile)
                    walk.append(f)
            return back
        outside=court(self.front,q.front,self.sill,self.cuts,height,8 if q.swamp else 7)
        if q.swamp:
            self.cuts.clear()
            self.terraces((0,90,z),13,3,lambda center:self.pavilion(center,6))
            rear=court(self.rear,q.rear,self.exit,self.cuts,lambda u,v:z,16)
            outside+=self.east+rear+self.west

        else:outside+=self.back
        self.route(walk+passage)
        bottom=[(a,b,-18) for a,b,_ in outside]
        self.band(bottom,outside,9)
        pts,faces,groups=plane([bottom])
        for tri,g in zip(faces,groups):
            if g:self.emit([pts[i] for i in reversed(tri)],9)
        q.roofs=self.roofs

    def route(self,walk):
        from mathutils import Vector
        links={}
        centers={}
        for i,f in enumerate(walk):
            a,b,c=map(Vector,f[:3])
            if (b-a).cross(c-a).normalized().z<.81:continue
            centers[i]=tuple(sum(map(Vector,f),Vector())/len(f))
            for j,p in enumerate(f):
                links.setdefault(frozenset((p,f[j-1])),[]).append(i)
        def nearest(site):
            if self.q.c.index>=3:return min(centers,key=lambda k:dist(centers[k],site[:3]))
            x,y,w,d,*_=site
            return min(centers,key=lambda k:dist(centers[k][:2],(x,y)))
        start=nearest(self.q.districts[0])
        target=getattr(self.q,'destination',(0,76,-4) if self.q.swamp else (0,33,5.12))
        goal=min(centers,key=lambda i:dist(centers[i],target))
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
        self.q.reached=goal in seen and dist(centers[goal],target)<8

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
