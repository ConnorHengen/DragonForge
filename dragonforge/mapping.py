"""UV charts in model units. Only the atlas packing pass knows pixel sizes."""
from math import dist, floor
from .art import repeat, trim

def chain(points,period):
    lengths=[0.]
    for a,b in zip(points,points[1:]+points[:1]):
        lengths.append(lengths[-1]+dist(a,b))
    count=max(1,round(lengths[-1]/period))
    return [v*count/lengths[-1] for v in lengths]

def course(b,a,d,t,reverse=False,origin=0,chart=None):
    """Carry the same meridians across every band of a tower or roof."""
    if chart is None:chart=chain(a,8)
    end=origin+sum(dist(p,q) for p,q in zip(a,d))/len(a)/8
    for i,p in enumerate(a):
        j=(i+1)%len(a)
        q=[p,a[j],d[j],d[i]]
        u,v=chart[i:i+2]
        uv=[(u,origin),(v,origin),(v,end),(u,end)]
        if reverse:q.reverse();uv.reverse()
        b.emit(q,t,uv)
    return end

def pack(poly,t,normal,hint):
    axis=max(range(3),key=lambda i:abs(normal[i]))
    if t not in repeat and t not in trim:
        coords=[(0,0),(1,0),(1,1),(0,1)]
        if len(poly)==3:coords[2]=(.5,1)
        elif abs(poly[1][2]-poly[0][2])>abs(poly[-1][2]-poly[0][2]):
            coords=[(1,0),(1,1),(0,1),(0,0)]
        return coords
    if hint is None:
        size=4 if t==15 else 8 if t in (0,3,4,10,16) else 10
        def project(p):
            x,y,z=p
            if axis==2:return x/size,y/size
            return ((y if normal.x>0 else -y) if axis==0 else (-x if normal.y>0 else x))/size,z/size
        hint=[project(p) for p in poly]
    coords=[]
    for k,values in enumerate(zip(*hint)):
        low=min(values)
        span=max(values)-low
        if t in trim and k==1:
            coords.append([(v-low)/max(span,1e-9) for v in values])
        else:
            # Long underside triangles can exceed the available three repeats.
            scale=1 if max(values)-floor(low)<=3 else 2/max(span,1e-9)
            start=floor(low*scale)
            coords.append([(v*scale-start)/3 for v in values])
    result=list(zip(*coords))
    def area(i,j):
        a,b,c=result[0],result[i],result[j]
        return abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
    if area(1,2)<1e-7 or (len(poly)==4 and area(2,3)<1e-7):
        result=[(0,0),(1/3,0),(1/3,1),(0,1)][:len(poly)]
    return result
