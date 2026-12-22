"""Constrained triangulation fills only the ground between authored contours."""
from math import sin,cos,pi,hypot
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from .perimeter import up,between,strip,fan,profile,circle

def ramparts(b):
    rooms,entries,land,heights,coast,phase,flip=b.plan
    prev=coast
    rng=b.rng
    raw=[rng.uniform(-1,1)*getattr(b.c,'distortion',10)/100 for _ in coast]
    # Winding cliff walk climbs out of the meadow, then drops into a cove.
    def elevation(i):
        a=i*pi/32+phase
        return max(0,cos(a*2)+.3)*(3+b.c.terrain)
    for scale,h,t in [(1.045,.4,8),(1.07,1,9),(1.16,1,7),(1.19,1.3,9),(1.21,2,9),(1.25,2.1,8)]:
        ring=[]
        for i,(x,y,z) in enumerate(coast):
            extra=(10+4*cos(i*.41+phase)+2*sin(i*.77)+2*raw[i]) if h>=2 else 0
            ring.append((x*scale,y*scale,min(h,1)*elevation(i)+extra+(h-1)*1.4 if h>1 else h*elevation(i)))
        for j in range(len(ring)):
            base=[prev[j-1],ring[j-1],ring[j],prev[j]]
            if h==2.1 and (j+int(phase*4))%(9-b.c.arch)==0:
                center=between(between(*base[:2],.5),between(*base[2:],.5),.5)
                height=6+3*sin(j*2+phase)
                profile(b.emit,base,center,[(.78,1,0),(.72,height,0),(.9,height+.7,17),
                    (.89,height+1,14),(.07,height+6,4)],14)
            else:b.emit(base,t)
        prev=ring
    bottom=[(p[0],p[1],-12) for p in prev]
    strip(b.emit,prev,bottom,9,True)
    fan(b.emit,bottom,(0,0,-12),10,True)

def site(b,k):
    rooms,entries,land,heights,coast,phase,flip=b.plan
    water=land in ('marsh','pool','quay','falls','reeds','garden')
    if k==0:
        # The foreground watercourse or ridge leaves a wide approach to the door.
        x,y=flip*7,-37
        rx,ry=23,9
        if land=="garden":x,y,rx,ry=-4,-40,16,7
    elif k in (1,2):
        x,y=(45 if k==1 else -45)*flip,(-9 if k==1 else 9)
        rx,ry=9,17
    else:
        x,y=-flip*26,-29
        if land=="garden":x,y=-27,-25
        rx,ry=5,6
    o=(x,y,0)
    ring=[]
    for j in range(24):
        a=j*pi/12
        r=1+.1*sin(3*a+phase)+.06*cos(5*a+phase)*getattr(b.c,'distortion',10)/100
        ring.append((x+rx*r*cos(a),y+ry*r*sin(a),0))
    b.holes.append(ring)
    if k==0 and water:
        rows=[(.92,-.35,8),(.88,-1,19),(.46,-1,12)]
        if land=='falls':rows.extend([(.35,6,13),(.29,6.4,19)])
        profile(b.emit,ring,o,rows,12)
    elif k==3 and land in ('sundial','peak','quay','kiln'):
        profile(b.emit,ring,o,[(.92,.6,0),(.71,1,17),(.36,1,16),(.27,11,0),(.05,14,14)],14)
    else:
        # The two ends feather to grade to give the mesa a traversable approach.
        prev=ring
        for r,h,t in ((.88,.26,8),(.77,.86,9),(.73,1,8),(.42,1,7)):
            row=[up(between(o,p,r),h*heights[k%3]*(.5+.5*cos(j*pi/12+phase+k))) for j,p in enumerate(ring)]
            strip(b.emit,prev,row,t)
            prev=row
        fan(b.emit,prev,up(o,heights[k%3]*.5),7)

def garden(b):
    # Alternating hedge openings on either side of the path.
    for i in range(5):
        x=18+i*4
        y=-36+(4 if i%2 else -3)
        ring=[(x+u,y+v,0) for u,v in [(-.8,-8),(.8,-8),(.8,8),(-.8,8)]]
        b.holes.append(ring)
        profile(b.emit,ring,(x,y,0),[(1,2.6,7),(.79,3,8)],7)

def contains(loop,x,y):
    crossings=0
    for j,(a,c,_) in enumerate(loop):
        d,e,_=loop[j-1]
        if (c>y)!=(e>y) and x<(d-a)*(y-c)/(e-c)+a:crossings+=1
    return crossings%2

def ground(b):
    coast=b.plan[4]
    links=dict(b.bounds)
    while links:
        p=next(iter(links))
        ring=[]
        while p in links:
            ring.append(p)
            p=links.pop(p)
        assert p==ring[0]
        b.holes.append(ring)
    pts=[]
    edges=[]
    for loop in [coast]+b.holes:
        n=len(pts)
        edges.extend((n+i,n+(i+1)%len(loop)) for i in range(len(loop)))
        pts.extend(loop)
    boundary_count=len(pts)
    def keep(x,y):
        return contains(coast,x,y) and not any(contains(loop,x,y) for loop in b.holes)
    phase=b.plan[5]
    spacing=8-.8*b.c.geometry
    for j in range(-16,17):
        for i in range(-17,18):
            x=spacing*(i+.5*(j%2)+b.rng.uniform(-.16,.16))
            y=spacing*(j+b.rng.uniform(-.16,.16))
            if keep(x,y):
                relief=min(1,max(0,(abs(x)-34)/10),max(0,(55-abs(x))/9))
                dist=min(hypot(x-a,y-d) for a,d,_ in pts[:boundary_count])
                roll=min(1,dist/8)*(.95+b.c.terrain*.58)*sin(.095*x+phase)*cos(.13*y)
                pts.append((x,y,roll+relief*(.7+.32*b.c.terrain)*sin(.14*y+phase)))
    verts,_,faces,ids,_,_=delaunay_2d_cdt([Vector(p[:2]) for p in pts],edges,[],0,.00001)
    assert all(ids),[tuple(v) for v,i in zip(verts,ids) if not i]
    resolved=[pts[group[0]] for group in ids]
    for face in faces:
        q=[resolved[i] for i in face]
        x,y=[sum(p[j] for p in q)/3 for j in (0,1)]
        if keep(x,y):
            tile=16 if b.plan[2] in ('plaza','kiln','yard','ruin') else 7
            if abs(x)<5 and -24<y<9:tile=16
            b.emit(q,tile)

def terraces(b):
    """A broken procession of elevated landings along the lower cliff."""
    land=b.plan[2]
    phase=b.plan[5]
    rng=b.rng
    paved=land in ('kiln','ruin','plaza','sundial','yard','quay')
    for j in range(11):
        a=pi+.18+j*.271
        p=b.plan[4][round(a*32/pi)%64]
        scale=.83 if j not in (4,5,6) else .87
        x,y=p[0]*scale,p[1]*scale
        if abs(x)<50 and y>-52:continue
        if abs(x)<56 and abs(y)<28:continue
        if b.c.index==4 and x<46 and x>12 and y>-54:continue
        if j in (2,8) and rng.random()<.45:continue
        o=(x,y,0)
        radius=5.2 if paved else 5.9
        if any(contains(r,x,y) or min(hypot(x-u,y-v) for u,v,_ in r)<radius+2 for r in b.holes):continue
        if not contains(b.plan[4],x,y) or min(hypot(x-u,y-v) for u,v,_ in b.plan[4])<radius+2:continue
        ring=circle(o,radius,10 if paved else 13,phase)
        b.holes.append(ring)
        h=1.4+(1+sin(phase+j*.8))*(1.4+.37*b.c.terrain)
        stone=0 if paved else 9
        profile(b.emit,ring,o,[(.8,.7,stone),(.77,h,stone),(.88,h+.44,17 if paved else 8),
                                 (.85,h+.76,0 if paved else 7)],16 if paved else 7)

def grove(b):
    land=b.plan[2]
    paved=land in ('plaza','ruin','kiln','sundial','yard')
    for i in range(4+b.c.decor*3):
        for _ in range(70):
            x=b.rng.uniform(-58,58)
            y=b.rng.uniform(-50,49)
            if not contains(b.plan[4],x,y) or min(hypot(x-u,y-v) for u,v,_ in b.plan[4])<6:continue
            if abs(x)<10 or (abs(x)<35 and y>-10):continue
            if hypot(x,y)>58:continue
            if any(contains(r,x,y) or min(hypot(x-u,y-v) for u,v,_ in r)<6 for r in b.holes):continue
            if any(abs(x-u)<15 and abs(y-v)<15 for u,v in b.plan[0]):continue
            if b.c.index==4 and 12<x<40 and y<-18:continue
            o=(x,y,0)
            ring=circle(o,2.1,8)
            b.holes.append(ring)
            h=b.rng.uniform(4,8)
            if paved:
                profile(b.emit,ring,o,[(.94,.5,0),(.63,.95,17),(.49,h,0),(.86,h+.95,2),
                   (.86,h+1.2,14),(.49,h+1.5,0),(.07,h+3.5,3)],14)
            else:
                profile(b.emit,ring,o,[(.37,.3,8),(.24,h,23),(1.62,h-.85,11),
                    (1.21,h+.74,7),(.92,h+1.1,11),(.18,h+2,7)],7)
            break
