"""Ground-based sites. Positions are threshold-to-threshold drawings in model units."""
from math import pi, sin, cos, hypot, dist
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from .perimeter import between, up, strip, fan, profile, circle, bridge
from .mapping import chain, course
from .landmarks import footprint, fountain, toad
from .architecture import facade

def site(c):
    # Centre, half extents and floor elevation. Each link cuts both walls.
    variant=c.seed%3
    if c.index==4:
        rooms=[('estate',0,0,43,34,0),('lobby',0,50,24,13,0),
               ('suites',51,50,18,11,1),('terrace',66,0,15,16,1),
               ('cellar',-45,50,14,10,-1),('orchard',-68,0,16,18,0)]
        links=[(0,1,'door'),(1,2,'hall'),(2,3,'bridge'),(3,0,'bridge'),
               (1,4,'hall'),(4,5,'hall')]
        if variant==1:
            rooms[3]=('terrace',78,0,20,22,2)
            links[-1]=(0,5,'pass')
            rooms.append(('baths',0,86,19,14,-1))
            links.append((1,6,'hall'))
        elif variant==2:
            rooms[2]=('suites',61,50,26,12,1)
            rooms[5]=('orchard',-79,0,23,15,0)
            links.extend([(0,5,'pass')])
            rooms.append(('baths',-79,-45,17,16,-1))
            links.append((5,6,'bridge'))
        else:links.append((0,5,'pass'))
    elif c.index==0:
        rooms=[('atrium',0,0,35,31,0),('food',0,59,26,19,0),
               ('shops',-61,0,19,15,0),('shops',63,0,20,23,0),
               ('service',63,59,12,12,-2),('foyer',0,-53,16,14,0)]
        links=[(5,0,'hall'),(0,1,'hall'),(0,2,'hall'),(0,3,'hall'),(3,4,'hall'),(4,1,'hall')]
        if variant==1:
            rooms[4]=('service',-61,59,15,13,-2)
            links[-2]=(2,4,'hall')
            rooms.append(('shops',63,-53,23,17,0))
            links.extend([(3,6,'hall'),(6,5,'hall')])
        if variant==2:
            rooms[0]=('atrium',0,0,32,36,0)
            rooms[1]=('food',0,74,37,22,1)
            rooms[4]=('service',63,74,15,15,-1)
            rooms.append(('foyer',-61,74,14,14,1))
            links.extend([(2,6,'hall'),(6,1,'hall')])
    else:
        rooms=[('marsh',0,0,38,32,0),('guardian',0,60,31,22,-1),
               ('crypt',57,60,17,16,-3),('vault',61,0,14,16,-2),
               ('grotto',-70,0,20,17,1)]
        links=[(0,1,'pass'),(1,2,'hall'),(2,3,'hall'),(3,0,'hall'),(0,4,'pass')]
        if variant==1:
            rooms[4]=('grotto',-75,60,22,20,-2)
            links[-1]=(1,4,'hall')
            rooms.append(('marsh',-75,0,26,23,0))
            links.extend([(4,5,'pass'),(5,0,'pass')])
        if variant==2:
            rooms[2]=('crypt',68,60,23,18,-3)
            rooms[3]=('vault',68,0,21,20,-4)
            rooms.append(('crypt',68,-53,16,18,-5))
            links.append((3,5,'hall'))
    # Change the distance to the remote wings without distorting their bays.
    from random import Random
    rng=Random(c.seed*313+c.index)
    sx,sy=rng.uniform(0,8),rng.uniform(0,8)
    rooms=[(k,x+(sx if x>0 else -sx if x<0 else 0),
            y+(sy if y>0 else -sy if y<0 else 0),w,d,z)
           for k,x,y,w,d,z in rooms]
    return rooms,links

def outline(b,room):
    kind,x,y,w,d,z=room
    natural=kind in ('marsh','grotto','orchard','terrace')
    # Four straight door sills and fitted corner contours.
    rim=[]
    for i in range(4):
        u,v=((1,0),(0,1),(-1,0),(0,-1))[i]
        a,h=(w,d) if i%2==0 else (d,w)
        for j in range(10):
            if j==0:A,B=a,-3.6
            elif j==1:A,B=a,3.6
            else:
                t=(j-1)/9
                angle=(1-t)*3.6/h+t*(pi/2-3.6/a)
                power=.91 if natural or kind=='atrium' else .38
                f=1
                if natural:
                    f=.967+.031*sin(i*4+t*6+b.c.seed)+b.rng.uniform(-.045,.045)*getattr(b.c,'distortion',10)/100
                A,B=a*cos(angle)**power*f,h*sin(angle)**power*f
            rim.append((x+u*A-v*B,y+v*A+u*B,z))
    return rim

def enclosure(b,i,room,gates):
    kind,x,y,w,d,z=room
    o=x,y,z
    rim=outline(b,room)
    rock=kind in ('marsh','grotto')
    outdoors=kind in ('estate','terrace','orchard','marsh')
    garden=outdoors and not rock
    mall=b.c.index==0
    masonry=10 if b.c.index==1 else 0
    inner=[between(o,p,.81 if outdoors else .91) for p in rim]
    bottom=[up(p,-12) for p in rim]
    fan(b.emit,bottom,up(o,-12),10,True)
    walltop=[]
    ridge=[]
    floor=[]
    for j,p in enumerate(rim):
        a=inner[j]
        hotel=kind=='estate' and p[1]-y>16
        h=18 if kind=='atrium' else 19 if kind=='guardian' else 12
        if outdoors:
            h=16 if hotel else 7+2*sin(j*1.24)+1.8*cos(j*.78)
            if rock:h+=4+4*sin(j*2.6)+1.3*cos(j*.78+b.c.seed)
        if j in gates or (j-1)%40 in gates:h=max(8,h)
        h=max(h,4.8)
        walltop.append(up(between(o,a,1.18 if kind=='marsh' else 1.13 if outdoors and not hotel else 1),h))
        ridge.append(up(p,h+(.75 if not outdoors else 0)))
    chart=chain(inner,6)
    balcony=kind=='atrium'
    def deck(q):
        # Walk down into the north-east concourse between the two portals.
        return min(5.1,.36+1.1*abs(q-5))

    for j,A in enumerate(inner):
        k=(j+1)%40
        B=inner[k]
        C,D=rim[j],rim[k]
        H,J=walltop[j],walltop[k]
        E,F=ridge[j],ridge[k]
        gate=j in gates
        hotel=kind=='estate' and min(A[1],B[1])-y>13
        turf=garden and not hotel and (j//4)%3!=0
        if gate:b.ports[i,gates[j]]=C,D
        else:b.emit([C,bottom[j],bottom[k],D],9 if rock or turf else masonry)
        # Keep the jamb profile identical on opposite sides of each span.
        def bands(l,r,h,g,outer):
            u,v=chart[j:j+2]
            if outer:u,v=-v,-u
            stone=9 if rock or turf else masonry
            prev=l,r
            def band(a,d,t):
                nonlocal prev
                P,Q=prev
                b.emit([P,a,d,Q],t,[(u,P[2]/6),(u,a[2]/6),(v,d[2]/6),(v,Q[2]/6)])
                prev=a,d
            L,R=up(l,3.4),up(r,3.4)
            if not outer and (rock or garden):
                def toe(p,n):
                    if n%10 in (0,1) or (kind=='estate' and p[1]>13):return up(p,3.4)
                    return up(between(o,p,1.055+.035*sin(n*1.6)),3.4)
                L,R=toe(l,j),toe(r,k)
            if balcony and not outer:
                L,R=up(l,min(3.4,deck(j)*.74)),up(r,min(3.4,deck(k)*.74))
                if gate:L,R=up(l,3.4),up(r,3.4)
            if not gate:
                if not outer and (not balcony or min(deck(j),deck(k))>4) and (mall or hotel or kind=='lobby'):
                    length=dist(l,r)
                    facade(b,[l,L,R,r],(l[1]-r[1])/length,(r[0]-l[0])/length,17,stone)
                    prev=L,R
                else:band(L,R,stone)
            else:prev=L,R
            if balcony and not outer:
                def ledge(p,q):
                    depth=deck(q)
                    a=up(p,depth)
                    d=between(up(o,depth),a,.878)
                    thickness=min(.48,.19*depth)
                    return [up(a,-thickness),up(d,-thickness),d,a,up(p,7),up(p,11),up(p,12)]
                for a,d,t in zip(ledge(l,j),ledge(r,k),(0,10,17,16,0,21,2)):
                    if t in (10,16):
                        b.emit([prev[0],a,d,prev[1]],t)
                        prev=a,d
                    else:band(a,d,t)
                band(h,g,0)
                return
            # Adjacent bays share the same courses, including the
            # transition from the hotel facade into the hillside.
            for fraction,t in zip((.1,.4,.8,.88),(17,stone,21,2)):
                panel=not outer and (hotel or mall or kind in ('lobby','suites'))
                band(between(L,h,fraction),between(R,g,fraction),
                     t if panel else 8 if turf else stone)
            band(h,g,7 if turf else 9 if rock else 17)
        bands(A,B,H,J,False)
        bands(D,C,F,E,True)
        if gate:
            # Four floor strips meet the swept passage. Split the lintel
            # independently so no T-junction is left at the stairs.
            for s in range(4):
                a,c=between(A,B,s/4),between(C,D,s/4)
                floor.append(a)
                b.emit([a,c,between(C,D,(s+1)/4),between(A,B,(s+1)/4)],16)
            b.emit([up(p,3.4) for p in (A,B,D,C)],2)
            b.emit([A,up(A,3.4),up(C,3.4),C],masonry)
            b.emit([B,D,up(D,3.4),up(B,3.4)],masonry)
        else:floor.append(A)
        if outdoors:
            patch=[H,E,F,J]
            center=between(between(H,F,.5),between(E,J,.5),.5)
            if hotel and j in (7,13):
                profile(b.emit,patch,center,[(.96,1,17),(.92,6,21),(.98,6.7,2),
                         (.81,7,14),(.12,13,3),(.04,14,14)],14)
            elif hotel or (rock and j%3==1):
                profile(b.emit,patch,center,[(.94,.5,17 if hotel else 9),
                        (.36 if hotel else .08,4 if hotel else 8,4 if hotel else 9)],14 if hotel else 9)
            else:b.emit(patch,7 if garden else 9)
    if not outdoors:
        first=len(b.faces)
        for side,start in enumerate((walltop,ridge)):
            prev=start
            for n in range(1,7):
                r=1-n/7
                if side and kind in ('guardian','crypt','vault','service'):
                    r=(.96,.94,.71,.69,.46,.44)[n-1]
                row=[up(between(o,p,r), (1-r)*(p[2]-z)+(6 if mall else 4)*sin(n*pi/12)+side) for p in start]
                tile=9 if rock else 3 if side else 17 if n in (1,5) else 19 if mall and n>3 else 10
                if side:
                    if kind in ('guardian','crypt','vault','service'):
                        row=[(u,v,z+(19 if kind=='guardian' else 12)+1+(n//2)*2.3) for u,v,_ in row]
                        tile=2 if n%2==0 else 10
                    elif kind=='atrium':
                        row=[(u,v,z+20+(1,1.5,2,3,6,8)[n-1]) for u,v,_ in row]
                        tile=(17,16,2,21,3,21)[n-1]
                    elif kind in ('lobby','suites','foyer','shops','food'):
                        tile=(2,4,4,17,4,3)[n-1]
                if not side and mall and n>=4:tile=3 if n%2 else 21
                course(b,prev,row,tile,not side,chart=chain(start,6))
                prev=row
            fan(b.emit,prev,up(o,prev[0][2]-z+.25),3 if side else 20,not side)
        b.roof_faces.update(range(first,len(b.faces)))
    return floor

def pave(b,border,tile):
    # Triangulate only exposed ground. Retain the exact vertices at every cut.
    points=[]
    edges=[]
    for loop in [border]+b.holes:
        off=len(points)
        edges.extend((off+j,off+(j+1)%len(loop)) for j in range(len(loop)))
        points.extend(loop)
    from .landscape import contains, distance
    # Keep floor triangles smaller than a repeat block, so neighbouring
    # faces sample the same world-space phase even in broad plazas.
    center=sum(p[0] for p in border)/len(border)
    for row in range(-12,13):
        y=border[0][1]+row*4
        for col in range(-12,13):
            x=center+col*4+row%2*2
            if contains(border,x,y) and distance(border,x,y)>1 and not any(
                    contains(loop,x,y) or distance(loop,x,y)<1 for loop in b.holes):
                points.append((x,y,border[0][2]))
    verts,_,faces,ids,_,_=delaunay_2d_cdt([Vector(p[:2]) for p in points],edges,[],0,.00001)
    if not all(ids):raise ValueError('Landscape boundaries cross',border[0],[tuple(v) for v,i in zip(verts,ids) if not i])
    vertices=[points[group[0]] for group in ids]
    for f in faces:
        a,d,e=[vertices[k] for k in f]
        if abs((d[0]-a[0])*(e[1]-a[1])-(d[1]-a[1])*(e[0]-a[0]))<1e-8:continue
        x,y=[(a[t]+d[t]+e[t])/3 for t in (0,1)]
        if contains(border,x,y) and not any(contains(h,x,y) for h in b.holes):
            b.emit([a,d,e],tile)

def bed(b,o,w,d,rows,t,n=16):
    rim=[(o[0]+w*cos(j*2*pi/n),o[1]+d*sin(j*2*pi/n),o[2]) for j in range(n)]
    b.holes.append(rim)
    if t in (12,19):
        # Shore and water share a boundary, while all horizontal water
        # faces use a single world-space chart including the centre.
        prev=rim
        for scale,h,mat in rows:
            ring=[up(between(o,p,scale),h) for p in rim]
            strip(b.emit,prev,ring,mat)
            prev=ring
        fan(b.emit,prev,up(o,h),t)
    else:profile(b.emit,rim,o,rows,t)

def pavilion(b,o,r):
    """Open colonnade. Six columns share both the plinth and canopy."""
    base=circle(o,r,24)
    b.holes.append(base)
    rim=[up(p,.28) for p in base]
    strip(b.emit,base,rim,17)
    core=[between(up(o,.28),p,.6) for p in rim]
    roof=[up(p,4.8) for p in rim]
    inside=[up(p,4.8) for p in core]
    fan(b.emit,core,up(o,.28),16)
    fan(b.emit,inside,up(o,5.08),10,True)
    for j in range(24):
        k=(j+1)%24
        foot=[rim[j],rim[k],core[k],core[j]]
        head=[roof[j],roof[k],inside[k],inside[j]]
        if j%4:
            b.emit(foot,16)
            b.emit(head[::-1],0)
        else:
            center=between(foot[0],foot[2],.5)
            prev=foot
            for s,h,t in [(.84,.35,2),(.53,.65,17),(.53,4,0),(.89,4.4,2)]:
                row=[up(between(center,p,s),h) for p in foot]
                strip(b.emit,prev,row,t)
                prev=row
            strip(b.emit,prev,head,14)
    profile(b.emit,roof,up(o,5.08),[(1,.43,17),(.84,1,3),(.3,3.1,3),(.17,3.45,14),(.04,4.6,14)],14)

def walk(b,o,length,width,rise,tile,vertical=False):
    # Fold the ends into the terrain. Underpasses remain open below the span.
    x,y,z=o
    def cut(s,h,depth):
        def pt(t):
            return (x-t,y+s,z+h) if vertical else (x+s,y+t,z+h)
        a,d=pt(-width),pt(width)
        return [a,d,up(d,-depth),up(a,-depth)]
    steps=max(4,round(length/3))
    route=[]
    for j in range(-steps,steps+1):
        s=j*length/steps
        h=.12+min(rise,(length-abs(s))*min(.245,getattr(b.c,"grade",.28)))
        solid=abs(j)>=steps-1
        sec=cut(s,h,h if solid else .36)
        if solid:
            sec[2:]=cut(s,0,0)[2:]
        route.append(up(between(*sec[:2],.5),1))
        if j==-steps:b.emit(sec,17)
        else:
            for k,t in enumerate((tile,17,10,17)):
                l=(k+1)%4
                face=[old[k],sec[k],sec[l],old[l]]
                if k==2 and j in (-steps+1,steps):
                    b.holes.append(face[::-1])
                else:b.emit(face,t)
        old=sec
    b.emit(sec[::-1],17)
    b.routes.append(route)

def features(b,room):
    kind,x,y,w,d,z=room
    water=[(.86,-.25,8),(.7,-.25,12)]
    wet=[(.86,-.25,9),(.7,-.25,19)]
    col=[(.92,.45,17),(.62,1,2),(.61,6,0),(.9,6.4,17),(.88,7,2)]
    side=1 if b.c.seed%2 else -1
    def counter(a,v,width,depth,h,t):
        loop=[(x+a+u,y+v+q,z) for u,q in [(-width,-depth),(width,-depth),(width,depth),(-width,depth)]]
        b.holes.append(loop)
        profile(b.emit,loop,(x+a,y+v,z),[(1,h-.22,t),(.99,h,17)],16)
    if kind in ('marsh','estate') and w>30:
        from .landscape import palm
        for k in (-1,1):
            for a,v in ([(29,7),(27,-15),(7,20)] if kind=='estate' else [(22,8),(19,-12)]):
                pt=(a*k,v,0)
                base=circle(pt,1.25,14)
                b.holes.append(base)
                palm(b,pt,base,b.rng.uniform(5,9))
    if kind=='estate':
        # A low timber bridge crosses the swimming channel. Two sloped banks
        # give a puppy an exit even after missing a jump.
        bed(b,(0,-9,z),11,6,water,12,24)
        walk(b,(0,-9,z),17,1.65,1.65,5)
        pavilion(b,(side*19,11,z),5)
        for i in range(4):
            X=-side*(11+i*4)
            Y=10+(-2 if i%2 else 2)
            ring=[(X+a,Y+c,z) for a,c in [(-.8,-6),(.8,-6),(.8,6),(-.8,6)]]
            b.holes.append(ring)
            profile(b.emit,ring,(X,Y,z),[(1,2,8),(.78,2.5,8)],7)
        for k in (-1,1):
            bed(b,(k*21,-11,z),3.3,4,[(.89,.4,8),(.8,1.1,9),(.7,1.2,8)],7)
    elif kind=='atrium':
        walk(b,(x,y,z),25,2.25,4.8,16)
        for k in (-1,1):
            bed(b,(0,k*12,z),7,7,[(.99,.7,0),(.92,.85,17),(.86,.6,3),
                (.28,.6,12),(.17,3,13),(.46,3.6,3),(.41,3.8,14),(.1,3.8,12),(.04,6,13)],12,24)
            for s in (-1,1):
                bed(b,(s*17,k*11,z),2,2,col,14,8)
    elif kind in ('lobby','suites','shops','food','foyer'):
        if kind=='food':
            for k in (-1,1):
                for j in (-1,1):
                    bed(b,(x+k*4,y+(8 if j>0 else -5),z),2,2,[(.4,.15,17),(.23,.85,5),(.91,1,5),(.91,1.18,17)],16,8)
        if kind in ('food','shops','suites'):
            for k in (-1,1):
                counter(k*w*.27,-d*.51,.53,d*.26,5.8,0)
                counter(k*w*.53,-d*.69,w*.13,1.2,1.05,5 if kind=='suites' else 21)
        if kind=='lobby':
            counter(-5,-6,3.7,1,1.3,5)
            counter(6,-7,3,1,1,4)
        walk(b,(x,y+3,z),w*.71,1.45,min(3.4,w*.115),16)
        for k in (-1,1):
            bed(b,(x+k*w*.48,y-3,z),1.35,1.35,col,14,8)
    elif kind=='guardian':
        # Model the guardian in its local floor frame.
        start=len(b.faces)
        toad(b)
        def local(p):return (p[0]+x,p[1]+y-56,p[2]+z)
        b.holes[-1]=list(map(local,b.holes[-1]))
        for j in range(start,len(b.faces)):
            poly,t=b.faces[j]
            b.faces[j]=(tuple(map(local,poly)),t)
        for k in (-1,1):
            for dy in (-9,5):
                bed(b,(x+k*18,y+dy,z),2.2,2.2,col,14,8)
    elif kind=='marsh':
        bed(b,(x,y,z),w*.44,d*.425,wet,19,28)
        walk(b,(x,y,z),w*.62,1.6,1.5,5)
        for k in ((-1,1) if w>30 else ()):
            bed(b,(x+k*w*.38,y+d*.37,z),3.2,3.1,[(.86,1,9),(.72,1.3,8),(.67,3,9)],7)
    elif kind in ('baths','grotto'):
        bed(b,(x,y,z),w*.52,d*.5,water,12,20)
    elif kind in ('orchard','terrace'):
        pavilion(b,(x,y,z),5.6)
    else:
        for k in (-1,1):
            bed(b,(x+k*5,y,z),2,2.5,[(.9,.55,10),(.82,.8,17),(.76,1,0)],22,8)

def jumps(b,room):
    kind,x,y,w,d,z=room
    if kind not in ('marsh','estate','atrium'):return
    # An optional stepped crossing with ground recovery on either side.
    Y=y-d*.61 if kind!='atrium' else y+d*.73
    stride=min(1.65,getattr(b.c,'jump',3.5)*.52)
    step=min(.55,getattr(b.c,'jump_height',1.1)*.5)
    for k in range(-2,3):
        X=x+k*(3.6+stride)
        h=z+(3-abs(k))*step
        b.landings.append((X,Y,h))
        bed(b,(X,Y,z),1.8,1.8,[(1,h-z-.14,0),(.98,h-z,17)],16,12)
        if k>-2:
            a,_,v=b.landings[-2]
            b.jumps.append(((a+1.75,Y,v),(X-1.75,Y,h)))

def construct(b,k):
    rooms,links=b.site
    if k<len(rooms):
        room=rooms[k]
        _,x,y,w,d,z=room
        gates={}
        for a,c,mode in links:
            if k not in (a,c):continue
            other=a+c-k
            _,u,v,*_=rooms[other]
            gate=(0 if u>x else 20) if abs(u-x)>abs(v-y) else (10 if v>y else 30)
            if gate in gates:raise ValueError('Duplicate portal')
            gates[gate]=other
        b.holes=[]
        border=enclosure(b,k,room,gates)
        features(b,room)
        if k==0:jumps(b,room)
        pave(b,border,7 if room[0] in ('estate','terrace','orchard','marsh') else 10 if b.c.index==1 else 16)
    elif k==len(rooms):
        for a,c,mode in links:
            bridge(b,b.ports[a,c],b.ports[c,a],16,b.rng,mode)
