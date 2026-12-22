"""A continuous upper route with embedded supports, ramps and measured gaps."""
from math import hypot,sin,pi
from .mapping import course,chain
from .perimeter import between,up,strip,fan

# Support footprint, cross-section at the neck, cap, deck, edge and soffit.
sections=[
    (.66,.48,0,16,17,10), (1.05,.89,9,8,9,9), (.89,.76,10,16,2,10),
    (1.10,.93,9,7,8,9), (.84,.66,0,16,2,0), (.91,.79,0,5,17,10),
    (1.08,.92,9,5,23,5), (.6,.53,23,5,23,5), (.94,.72,0,16,3,0),
    (.9,.57,0,16,14,0), (.69,.48,23,5,5,23), (.95,.75,10,4,14,10),
    (.82,.66,0,16,3,10), (1.,.75,0,16,17,0)]

def highroad(b):
    points=b.design[3]
    foot,neck,stone,deck,edge,soffit=sections[b.c.index]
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
        root=[between((x,y,0),p,foot) for p in base]
        b.holes.append(root)
        if i:
            distance=hypot(x-a[0],y-a[1])
            rise=min(2.7,(distance-10)*slope*.78)
            h+=rise if i<=len(points)//2+1 else -rise*.78
        else:h=.72
        top=[up(p,h) for p in base]
        trim=[up(p,h-.46) for p in base]
        chart=chain(root,8)
        prev=root
        v=0
        rows=[(.13,foot,stone),(.22,neck,edge),(.74,neck,stone),(.88,neck+.09,edge)]
        if b.c.index in (1,3,6):rows=[(.18,.91,9),(.68,.82,9),(.91,.97,8)]
        for level,width,tile in rows:
            row=[up(between((x,y,0),p,width),level*(h-.46)) for p in base]
            v=course(b,prev,row,tile,False,v,chart)
            prev=row
        course(b,prev,trim,stone,False,v,chart)
        for j in range(8):
            if (j==0 and i<len(points)-1) or (j==4 and i):continue
            k=(j+1)%8
            b.emit([trim[j],trim[k],top[k],top[j]],edge)
        fan(b.emit,top,(x,y,h),deck)
        stations.append(top)
    b.landings=[between(r[0],r[4],.5) for r in stations]
    b.jumps=[]
    b.slopes=[]
    cumulative=0
    for i,(A,B) in enumerate(zip(stations,stations[1:])):
        p,q=between(A[0],A[1],.5),between(B[5],B[4],.5)
        run=hypot(q[0]-p[0],q[1]-p[1])
        b.slopes.append(abs(q[2]-p[2])/run)
        jump=(i+b.c.seed)%3==1 or i==len(stations)-2
        gap=min(stride*.68,run*.28) if jump else 0
        def section(t):
            l,r=between(A[0],B[5],t),between(A[1],B[4],t)
            # Widen cliff paths, narrow timber walks and give masonry
            # crossings a shallow arch cut into the underside.
            middle=between(l,r,.5)
            wave=sin(pi*t) if 0<t<1 else 0
            gain=.55 if b.c.index in (1,3,6) else -.22 if deck==5 else .1
            l,r=between(middle,l,1+gain*wave),between(middle,r,1+gain*wave)
            depth=.46
            if not jump and i>0 and b.c.index in (0,2,4,8,9,13):
                depth+=min(2.8,p[2]-.8,q[2]-.8)*sin(2*pi*t)**2 if wave else 0
            return [l,r,up(r,-depth),up(l,-depth)]
        def span(lo,hi):
            old=section(lo)
            n=max(1,round(run*(hi-lo)/3))
            for j in range(1,n+1):
                new=section(hi if j==n else lo+(hi-lo)*j/n)
                x=(cumulative+run*(lo+(hi-lo)*(j-1)/n))/8
                y=(cumulative+run*(lo+(hi-lo)*j/n))/8
                for k,t in enumerate((deck,edge,soffit,edge)):
                    m=(k+1)%4
                    uv=[(0,x),(0,y),(.625,y),(.625,x)] if k==0 else None
                    b.emit([old[k],new[k],new[m],old[m]],t,uv)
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
        cumulative+=run+8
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
