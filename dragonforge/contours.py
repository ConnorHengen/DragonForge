"""Planar curve unions and constrained triangulation. No spatial raster."""
from math import hypot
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
