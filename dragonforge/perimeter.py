"""Shared contour operations. All rings wind CCW when seen from above."""
from .mapping import course,chain
from math import pi,sin,cos,hypot

def between(a,b,t):
    if t==0:return a
    if t==1:return b
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def up(p,h):
    return (p[0],p[1],p[2]+h)

def circle(o,r,n,phase=0):
    return [(o[0]+r*cos(phase+2*pi*i/n),o[1]+r*sin(phase+2*pi*i/n),o[2]) for i in range(n)]

def strip(emit,a,b,t,reverse=False):
    for i in range(len(a)):
        q=[a[i-1],a[i],b[i],b[i-1]]
        emit(q[::-1] if reverse else q,t(i) if callable(t) else t)

def fan(emit,a,o,t,reverse=False):
    for i in range(len(a)):
        q=[a[i-1],a[i],o]
        emit(q[::-1] if reverse else q,t)

def profile(emit,base,o,rows,cap):
    prev=base
    chart=chain(base,8)
    v=0
    for r,h,t in rows:
        ring=[up(between(o,p,r),h) for p in base]
        v=course(emit.__self__,prev,ring,t,False,v,chart)
        prev=ring
    fan(emit,prev,up(o,h),cap)

def bridge(b,a,d,style,rng,mode):
    """Sweep a deck between exact wall thresholds, with a shallow camber."""
    l,r=a
    v,u=d
    x,y,z=between(l,r,.5)
    X,Y,Z=between(u,v,.5)
    length=hypot(X-x,Y-y)
    bend=rng.uniform(-.125,.125)*length
    steps=max(6,round(length/(4-.44*b.c.geometry)))
    route=[]
    length_uv=0
    hall=mode=='hall'
    cliff=mode=='pass'
    def arch(c):
        return [c[0],up(c[0],5.6),up(c[2],7.4),up(c[4],5.6),c[4]], [
            c[1],up(c[1],3.6),up(c[2],5.2),up(c[3],3.6),c[3]]
    def close(c,reverse):
        outer,inner=arch(c)
        for j in range(4):
            face=[inner[j],outer[j],outer[j+1],inner[j+1]]
            b.emit(face[::-1] if reverse else face,2)
    for i in range(steps+1):
        t=i/steps
        offset=sin(pi*t)**2 if 0<i<steps else 0
        def sweep(p,q):
            if i==0:return p
            if i==steps:return q
            h,k,w=between(p,q,t)
            return (h-(Y-y)*bend*offset/length,k+(X-x)*bend*offset/length,w+offset*(min(1.15,length*.032) if getattr(b,"site",None) else 1.15))
        A,B=sweep(l,u),sweep(r,v)
        if offset:
            # Widen normal to the route, keeping the side slopes outside the lane.
            gain=(4.8 if cliff else 2.3 if hall else .65)*offset
            dx,dy=-(Y-y)*gain/length,(X-x)*gain/length
            A=(A[0]-dx,A[1]-dy,A[2])
            B=(B[0]+dx,B[1]+dy,B[2])
        route.append(up(between(A,B,.5),1.7))
        cross=[between(A,B,j/4) for j in range(5)]
        if i==steps:cross=[between(v,u,j/4) for j in range(4,-1,-1)]
        # Raised border stones taper into flush thresholds.
        cross[1]=up(cross[1],-.09*offset)
        cross[3]=up(cross[3],-.09*offset)
        if cliff:
            cross[0]=up(A,offset*(6+sin(8*t)))
            cross[4]=up(B,offset*(7+cos(12*t)))
        section=cross+[up(B,-12),up(A,-12)]
        if i:
            end_uv=length_uv+hypot(A[0]-prev[0][0],A[1]-prev[0][1])/8
            covered=hall and 1<i<steps
            if hall and i==1:close(cross,False)
            if hall and i==steps:close(prev,True)
            if covered:
                for side,(old,new) in enumerate(zip(arch(prev),arch(cross))):
                    for j in range(4):
                        q=[old[j],new[j],new[j+1],old[j+1]]
                        b.emit(q[::-1] if side else q,0 if j in (0,3) else 10 if side else 4)
            tiles=[9,7,7,9,9,10,9] if cliff else [17,style,style,17,0,10,0]
            for j,tile in enumerate(tiles):
                if covered and j in (0,3):continue
                k=(j+1)%7
                uv=None
                if j<4:
                    offset_u=j/5
                    uv=[(offset_u,length_uv),(offset_u,end_uv),(offset_u+.2,end_uv),(offset_u+.2,length_uv)]
                b.emit([prev[j],section[j],section[k],prev[k]],tile,uv)
            length_uv=end_uv
        prev=section
    b.routes.append(route)
