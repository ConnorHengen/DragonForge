"""Planar curve unions and constrained triangulation. No spatial raster."""
from math import pi, sin, cos, hypot, dist, atan2
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def plane(loops,extra=()):
    pts=[]
    polygons=[]
    for loop in loops:
        polygons.append(list(range(len(pts),len(pts)+len(loop))))
        pts.extend(loop)
    pts.extend(extra)
    verts,_,faces,ids,_,owners=delaunay_2d_cdt(
        [Vector(p[:2]) for p in pts],[],polygons,0,1e-5)
    return [pts[g[0]] if g else tuple(v) for v,g in zip(verts,ids)],faces,owners

def outline(q):
    shapes=[]
    for x,y,w,d,h,kind in q.districts:
        phase=q.rng.random()*6
        organic=not q.enclosed and kind not in ('hotel','gallery','mill','shops','forge')
        ring=[]
        for k in range(28):
            a=2*pi*k/28
            r=1+(.067*sin(3*a+phase)+.05*sin(5*a-phase)) if organic else 1
            power=1 if organic else .59
            def axis(v):return (1 if v>=0 else -1)*abs(v)**power
            ring.append((x+w*r*axis(cos(a)),y+d*r*axis(sin(a))))
        shapes.append(ring)
    for a,b in q.edges:
        x,y,*_=q.districts[a]
        u,v,*_=q.districts[b]
        length=hypot(u-x,v-y)
        nx,ny=(y-v)/length,(u-x)/length
        bow=length*q.rng.uniform(-.19,.19)
        width=q.rng.uniform(5,9) if not q.enclosed else q.rng.uniform(4.5,7)
        sides=[]
        for sign in (-1,1):
            path=[]
            for k in range(13):
                t=k/12
                off=sin(t*pi)*bow+sign*width*(1+.16*cos(4*pi*t))
                path.append((x+(u-x)*t+nx*off,y+(v-y)*t+ny*off))
            sides.append(path)
        shapes.append(sides[0]+sides[1][::-1])
    pts,faces,owners=plane(shapes)
    edges=set()
    for tri,groups in zip(faces,owners):
        if not groups:continue
        for j,b in enumerate(tri):
            a=tri[j-1]
            if (b,a) in edges:edges.remove((b,a))
            else:edges.add((a,b))
    links=dict(edges)
    if len(links)!=len(edges):raise ValueError('Touching outline')
    rings=[]
    while links:
        start=k=min(links)
        loop=[]
        while k in links:
            pt=pts[k]
            if not loop or dist(pt,loop[-1])>2.4:loop.append(pt)
            k=links.pop(k)
        if k!=start:raise ValueError('Open outline')
        if len(loop)>2 and dist(loop[0],loop[-1])<2.4:loop.pop()
        area=sum(loop[j-1][0]*y-loop[j-1][1]*x for j,(x,y) in enumerate(loop))/2
        if abs(area)<118:continue
        # Round only the footprint, never the buildings inside it.
        curve=[]
        for j,p in enumerate(loop):
            a=loop[j-1]
            curve.extend((mix(a,p,.23),mix(a,p,.77)))
        rings.append((area,curve))
    rings.sort(reverse=True)
    if not rings or rings[0][0]<0:raise ValueError('Empty outline')
    return [p for _,p in rings]

def inside(ring,x,y):
    result=False
    for j,(u,v,*_) in enumerate(ring):
        a,b=ring[j-1][:2]
        if (b>y)!=(v>y) and x<(u-a)*(y-b)/(v-b)+a:result=not result
    return result

def margin(ring,x,y):
    best=1e7
    for j,(u,v,*_) in enumerate(ring):
        a,b=ring[j-1][:2]
        dx,dy=u-a,v-b
        t=min(1,max(0,((x-a)*dx+(y-b)*dy)/max(.00001,dx*dx+dy*dy)))
        best=min(best,hypot(x-a-dx*t,y-b-dy*t))
    return best

def offset(ring):
    result=[]
    for j,(x,y,*_) in enumerate(ring):
        a,b=ring[j-1][:2]
        u,v=ring[(j+1)%len(ring)][:2]
        r=min(3.8,.68*min(hypot(x-a,y-b),hypot(u-x,v-y)))
        l=hypot(x-a,y-b)
        m=hypot(u-x,v-y)
        dx,dy=(x-a)/l+(u-x)/m,(y-b)/l+(v-y)/m
        k=r/max(.01,hypot(dx,dy))
        result.append((dy*k,-dx*k))
    return result
