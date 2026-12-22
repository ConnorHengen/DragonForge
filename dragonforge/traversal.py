"""A continuous upper route with embedded supports, ramps and measured gaps."""
from math import hypot,sin,pi
from .mapping import course,chain
from .perimeter import between,up,strip,fan,profile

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
    # Keep an unobstructed sightline across the last gap. Only the long
    # route gains height. The final drop gives a direct return to the start.
    total=sum(hypot(a[0]-d[0],a[1]-d[1]) for a,d in zip(points,points[1:]))
    travel=0
    target=10.5+((b.c.seed+b.c.index)%4)
    wave_count=2 if b.c.index in (1,2,6,8,13) else 1
    h=.72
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
            travel+=distance
            f=travel/total
            desired=.72+target*f+3.4*sin(wave_count*2*pi*f)*sin(pi*f)
            limit=(distance-9)*slope*.91
            h+=max(-limit,min(limit,desired-h))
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
        # Fold a pair of pylons out of the destination terrace. The side
        # facing the starting pad stays clear for the descent.
        if i==len(points)-1 or (i>1 and i%5==2):
            center=(x,y,h)
            inner=[between(center,p,.61) for p in top]
            for j in range(8):
                k=(j+1)%8
                face=[top[j],top[k],inner[k],inner[j]]
                if j in (2,6) and (i<len(points)-1 or
                        (top[j][0]-x)*(points[0][0]-x)+(top[j][1]-y)*(points[0][1]-y)<0):
                    mid=between(between(*face[:2],.5),between(*face[2:],.5),.5)
                    height=6 if i==len(points)-1 else 2.1
                    profile(b.emit,face,mid,[(.81,.3,0),(.59,height,stone),
                          (.76,height+.5,17),(.07,height+2,14)],14)
                else:b.emit(face,edge)
            fan(b.emit,inner,center,20 if i==len(points)-1 else deck)
        else:fan(b.emit,top,(x,y,h),deck)
        stations.append(top)
    b.landings=[between(r[0],r[4],.5) for r in stations]
    start,end=b.landings[0],b.landings[-1]
    lip=min(stations[-1],key=lambda p:hypot(p[0]-start[0],p[1]-start[1]))
    b.overlook=(up(start,1.7),up(lip,1.7))
    b.jumps=[]
    b.slopes=[]
    cumulative=0
    for i,(A,B) in enumerate(zip(stations,stations[1:])):
        p,q=between(A[0],A[1],.5),between(B[5],B[4],.5)
        run=hypot(q[0]-p[0],q[1]-p[1])
        b.slopes.append(abs(q[2]-p[2])/run)
        jump=(i+b.c.seed)%3==1 or i==len(stations)-2
        if i==0:jump=False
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
            covered=not jump and i>0 and run>12 and (i+b.c.seed)%4==0
            if covered:n=max(n,6)
            def arch(section):
                l,r=section[:2]
                mid=between(l,r,.5)
                return [l,up(l,4.7),up(mid,6.2),up(r,4.7),r],[
                    between(l,r,.14),up(between(l,r,.14),3.7),up(mid,5.2),
                    up(between(l,r,.86),3.7),between(l,r,.86)]
            for j in range(1,n+1):
                new=section(hi if j==n else lo+(hi-lo)*j/n)
                x=(cumulative+run*(lo+(hi-lo)*(j-1)/n))/8
                y=(cumulative+run*(lo+(hi-lo)*j/n))/8
                if covered:
                    out1,in1=arch(old)
                    out2,in2=arch(new)
                    if j==1 or j==n:
                        outer,inside=(out2,in2) if j==1 else (out1,in1)
                        for s in range(4):
                            face=[inside[s],outer[s],outer[s+1],inside[s+1]]
                            b.emit(face if j==1 else face[::-1],2)
                        f=[old[0],new[0],in2[0],in2[-1],new[1],old[1]] if j==1 else [
                            new[1],old[1],in1[-1],in1[0],old[0],new[0]]
                        fan(b.emit,f,between(old[0],new[1],.5),deck)
                    else:
                        for s in range(4):
                            b.emit([out1[s],out2[s],out2[s+1],out1[s+1]],0 if s in (0,3) else 4)
                            b.emit([in1[s+1],in2[s+1],in2[s],in1[s]],10)
                        b.emit([in1[0],in2[0],in2[-1],in1[-1]],deck)
                for k,t in enumerate((deck,edge,soffit,edge)):
                    if k==0 and covered:continue
                    m=(k+1)%4
                    uv=[(0,x),(0,y),(.625,y),(.625,x)] if k==0 else None
                    b.emit([old[k],new[k],new[m],old[m]],t,uv)
                old=new
        if jump and b.c.index==4 and run>15 and abs(q[2]-p[2])*(3+gap)/run<1.4:
            from .hotel import lily_crossing
            lily_crossing(b,p,q,run,gap,span,section)
        elif jump:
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
    points=points+[points[0]]
    result=1e6
    for (a,d),(u,v) in zip(points,points[1:]):
        dx,dy=u-a,v-d
        t=max(0,min(1,((x-a)*dx+(y-d)*dy)/(dx*dx+dy*dy)))
        result=min(result,hypot(x-a-t*dx,y-d-t*dy))
    return result
