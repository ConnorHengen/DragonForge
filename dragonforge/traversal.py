"""A continuous upper route with embedded supports, ramps and measured gaps."""
from math import hypot,sin,pi
from .perimeter import between,up,strip,fan

def highroad(b):
    points=b.design[3]
    stone=9 if b.c.index in (1,3,6,10) else 0
    deck=5 if b.c.index in (1,7,10) else 16
    stride=getattr(b.c,'jump',3.5)
    slope=getattr(b.c,'grade',.28)
    stations=[]
    for i,(x,y) in enumerate(points):
        a=points[max(0,i-1)]
        c=points[min(i+1,len(points)-1)]
        dx,dy=c[0]-a[0],c[1]-a[1]
        length=hypot(dx,dy)
        dx,dy=dx/length,dy/length
        # Broad chamfered landings, with a five-unit launch edge at each end.
        outline=[(4,-2.5),(4,2.5),(2.5,4),(-2.5,4),(-4,2.5),(-4,-2.5),(-2.5,-4),(2.5,-4)]
        base=[(x+dx*u-dy*v,y+dy*u+dx*v,0) for u,v in outline]
        b.holes.append(base)
        if i:
            distance=hypot(x-a[0],y-a[1])
            rise=min(2.7,(distance-10)*slope*.78)
            h+=rise if i<=len(points)//2+1 else -rise*.78
        else:h=.72
        top=[up(p,h) for p in base]
        trim=[up(p,h-.46) for p in base]
        waist=[up(between((x,y,0),p,.87),h*.28) for p in base]
        strip(b.emit,base,waist,stone)
        strip(b.emit,waist,trim,stone)
        for j in range(8):
            if (j==0 and i<len(points)-1) or (j==4 and i):continue
            k=(j+1)%8
            b.emit([trim[j],trim[k],top[k],top[j]],17)
        fan(b.emit,top,(x,y,h),deck)
        stations.append(top)
    b.landings=[between(r[0],r[4],.5) for r in stations]
    b.jumps=[]
    b.slopes=[]
    for i,(A,B) in enumerate(zip(stations,stations[1:])):
        p,q=between(A[0],A[1],.5),between(B[5],B[4],.5)
        run=hypot(q[0]-p[0],q[1]-p[1])
        b.slopes.append(abs(q[2]-p[2])/run)
        jump=(i+b.c.seed)%3==1 or i==len(stations)-2
        gap=min(stride*.68,run*.28) if jump else 0
        def section(t):
            l,r=between(A[0],B[5],t),between(A[1],B[4],t)
            return [l,r,up(r,-.46),up(l,-.46)]
        def span(lo,hi):
            old=section(lo)
            n=max(1,round(run*(hi-lo)/3))
            for j in range(1,n+1):
                new=section(hi if j==n else lo+(hi-lo)*j/n)
                for k,t in enumerate((deck,17,10,17)):
                    m=(k+1)%4
                    b.emit([old[k],new[k],new[m],old[m]],t)
                old=new
        if jump:
            lo=.5-gap/(2*run)
            hi=1-lo
            span(0,lo)
            span(hi,1)
            b.emit(section(lo)[::-1],14)
            b.emit(section(hi),14)
            b.jumps.append((between(p,q,lo),between(p,q,hi)))
        else:span(0,1)
        b.routes.append([up(p,1.7),up(q,1.7)])
    if max(b.slopes)>slope+.0001:raise ValueError('Excess ramp grade')

def lane_distance(b,x,y):
    points=b.design[3]
    result=1e6
    for (a,d),(u,v) in zip(points,points[1:]):
        dx,dy=u-a,v-d
        t=max(0,min(1,((x-a)*dx+(y-d)*dy)/(dx*dx+dy*dy)))
        result=min(result,hypot(x-a-t*dx,y-d-t*dy))
    return result
