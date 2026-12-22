"""Constrained triangulation fills only the ground between authored contours."""
from math import sin,cos,pi,hypot
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from .perimeter import up,between,strip,fan,profile,circle

def garden(b):
    # Alternating hedge openings on either side of the path.
    from .hotel import estate
    cx,cy=estate(b.c)[4]
    for i in range(5):
        x=cx-10+i*5
        y=cy+(4 if (i+b.c.seed)%2 else -4)
        ring=[(x+u,y+v,0) for u,v in [(-.8,-8),(.8,-8),(.8,8),(-.8,8)]]
        b.holes.append(ring)
        profile(b.emit,ring,(x,y,0),[(1,2.6,8),(.79,3,8)],8)

def contains(loop,x,y):
    crossings=0
    for j,(a,c,_) in enumerate(loop):
        d,e,_=loop[j-1]
        if (c>y)!=(e>y) and x<(d-a)*(y-c)/(e-c)+a:crossings+=1
    return crossings%2

def ground(b):
    coast=b.shore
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
        return contains(coast,x,y) and sum(contains(loop,x,y) for loop in b.holes)%2==0
    phase=b.plan[5]
    spacing=8-.8*b.c.geometry
    for j in range(-36,37):
        for i in range(-39,40):
            x=spacing*(i+.5*(j%2)+b.rng.uniform(-.16,.16))
            y=spacing*(j+b.rng.uniform(-.16,.16))
            if keep(x,y):
                relief=0
                dist=min(hypot(x-a,y-d) for a,d,_ in pts[:boundary_count])
                roll=min(1,dist/8)*(.95+b.c.terrain*.58)*sin(.095*x+phase)*cos(.13*y)
                wet=b.c.index in (1,6,7,8,10,13)
                below=-1.3 if wet else -2.6 if b.c.index in (3,9,12) else -.3
                pts.append((x,y,min(1,dist/5)*(below+roll*.26)))
    verts,_,faces,ids,_,_=delaunay_2d_cdt([Vector(p[:2]) for p in pts],edges,[],0,.00001)
    assert all(ids),[tuple(v) for v,i in zip(verts,ids) if not i]
    resolved=[pts[group[0]] for group in ids]
    for face in faces:
        q=[resolved[i] for i in face]
        # Float CDT can return zero-area slivers along subdivided thresholds.
        a,d,e=q
        if abs((d[0]-a[0])*(e[1]-a[1])-(d[1]-a[1])*(e[0]-a[0]))<1e-9:continue
        x,y=[sum(p[j] for p in q)/3 for j in (0,1)]
        if keep(x,y):
            tile=16 if b.plan[2] in ('plaza','kiln','yard','ruin') else 7
            if b.c.index in (1,6,7,8,10,13):
                if b.c.index==7:wet=y<0
                elif b.c.index==8:wet=abs(x)<30 and y<0
                elif b.c.index==13:wet=abs(y+12+6*sin(x*.06))<10
                elif b.c.index==10:wet=abs(sin(x*.09+y*.04))<.58
                else:wet=abs(x-14*sin(y*.09))<18
                if wet:tile=12
            if b.c.index in (2,11):tile=10
            if b.c.index==0:tile=16
            b.emit(q,tile)

def distance(loop,x,y):
    best=1e6
    for i,(a,d,_) in enumerate(loop):
        u,v,_=loop[i-1]
        dx,dy=u-a,v-d
        t=max(0,min(1,((x-a)*dx+(y-d)*dy)/max(.00001,dx*dx+dy*dy)))
        best=min(best,hypot(x-a-dx*t,y-d-dy*t))
    return best

def grove(b):
    land=b.plan[2]
    paved=land in ('plaza','ruin','kiln','sundial','yard')
    for i in range(4+b.c.decor*3):
        if b.c.index in (0,2,7,8,11):continue
        for _ in range(70):
            x=b.rng.uniform(-58,58)
            y=b.rng.uniform(-50,49)
            if not contains(b.plan[4],x,y) or distance(b.shore,x,y)<6:continue
            from .traversal import lane_distance
            if lane_distance(b,x,y)<10:continue
            if b.c.index in (1,6,10,13) and abs(x)<31:continue
            if abs(x)<10 or (abs(x)<35 and y>-10):continue
            if hypot(x,y)>58:continue
            if any(contains(r,x,y) or distance(r,x,y)<6 for r in b.holes):continue
            if any(abs(x-u)<20 and abs(y-v)<20 for u,v in b.plan[0]):continue

            o=(x,y,0)
            ring=circle(o,2.1,8 if paved else 14)
            b.holes.append(ring)
            h=b.rng.uniform(4,8)
            if paved:
                profile(b.emit,ring,o,[(.94,.5,0),(.63,.95,17),(.49,h,0),(.86,h+.95,2),
                   (.86,h+1.2,14),(.49,h+1.5,0),(.07,h+3.5,3)],14)
            else:
                palm(b,o,ring,h)
            break

def banks(b):
    """Fit sloping shelves in clear space beside the main and lower routes."""
    from .traversal import lane_distance
    indoor=b.c.index in (0,2,8,11)
    for j in range(18):
        a=pi*j/9+b.plan[5]
        x,y,_=b.shore[int(a*len(b.shore)/(2*pi))%len(b.shore)]
        x*=.77
        y*=.77
        if min(abs(x),abs(y))<9:continue
        if any(contains(loop,x,y) for loop in b.holes):continue
        limit=min(distance(b.shore,x,y)-2,lane_distance(b,x,y)-5,
                  min(distance(r,x,y) for r in b.holes)-2,
                  min(hypot(max(abs(x-u)-10,0),max(abs(y-v)-10,0)) for u,v in b.plan[0])-5)
        radius=min(13,limit)
        if radius<5:continue
        ring=[(x+radius*(.65*cos(t)*cos(a)-sin(t)*sin(a)),
               y+radius*(.65*cos(t)*sin(a)+sin(t)*cos(a)),0)
              for t in (i*pi/8 for i in range(16))]
        b.holes.append(ring)
        height=min(8,radius*.61)
        o=(x,y,0)
        prev=ring
        for scale,h,t in ((.89,.17,8),(.77,.88,9),(.81,1,8),(.48,1,7)):
            row=[up(between(o,p,scale),h*height*(.55+.45*sin(k*pi/8))) for k,p in enumerate(ring)]
            strip(b.emit,prev,row,({8:17,9:0,7:16}[t] if indoor else t))
            prev=row
        fan(b.emit,prev,up(o,height*.55),16 if indoor else 7)

def palm(b,o,base,h):
    """Fan leaves alternate long tips and deep notches on a welded crown."""
    x,y,_=o
    prev=base
    for radius,height in ((.94,.45),(.44,h*.62),(.54,h-.5),(.85,h)):
        row=circle((x,y,height),radius,len(base))
        strip(b.emit,prev,row,23)
        prev=row
    for scale,dh in ((.68,.45),(1,-.65),(.95,-.29),(.59,1.08),(.21,1.53)):
        row=[]
        for j in range(len(base)):
            a=2*pi*j/len(base)
            r=scale*(3.96 if j%2 else 1.43)
            row.append((x+r*cos(a),y+r*sin(a),h+dh+(.35 if j%2==0 else .15*cos(3*a))))
        strip(b.emit,prev,row,11)
        prev=row
    fan(b.emit,prev,(x,y,h+2.1),7)
