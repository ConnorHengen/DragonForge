"""Build adjoining vaulted rooms directly on the shared terrain boundary."""
from .architecture import crown,frontage,facade
from math import pi,sin,cos,hypot,atan2
from .perimeter import between,up,strip,fan,profile,circle

def room(b,pt,kind):
    rooms,entries=b.plan[:2]
    x,y=pt
    o=(x,y,0)
    floor=[]
    roof=[]
    for dx,dy in ((0,-1),(1,0),(0,1),(-1,0)):
        shared=(x+20*dx,y+20*dy) in rooms
        opened=shared or (pt,(dx,dy)) in entries
        def point(r,t,h=0):
            return (x+r*dx-t*dy,y+r*dy+t*dx,h)
        # The inside corners taper to give the abutting walls real thickness.
        def inside(t):
            return point(8.8,t*.88)
        cuts=(-10,-7,-4,-3,-1.5,0,1.5,3,4,7,10)
        for l,r in zip(cuts,cuts[1:]):
            A,B=inside(l),inside(r)
            C,D=point(10,l),point(10,r)
            floor.append(A)
            roof.append(up(C,10))
            if not shared:b.bounds.append((C,D))
            gate=opened and -3<=l<3
            def spring(t):
                return 3.6+(1.85*cos(t*pi/6) if opened and abs(t)<3 else 0)
            a,d,e,f=up(A,spring(l)),up(B,spring(r)),up(C,spring(l)),up(D,spring(r))
            if gate:
                b.emit([A,C,D,B],16)
                b.emit([a,d,f,e],17)
                if l==-3:b.emit([A,a,e,C],0)
                if r==3:b.emit([B,D,f,d],0)
                if l==0:b.routes.append([up(A,1.7),up(C,1.7)])
            def wall(P,Q,p,q,h,ext):
                stone=10 if kind in 'CT' else 0
                if not gate:
                    if ext and abs(l+r) in (11,17):
                        facade(b,[P,p,q,Q],dx,dy,abs(l+r),stone)
                    else:b.emit([P,p,q,Q],stone)
                if ext:
                    frontage(b,point,l,r,gate,stone,b.c.index)
                    return
                b.emit([p,up(p,.55),up(q,.55),q],14 if gate else stone)
                b.emit([up(p,.55),up(P,h-1),up(Q,h-1),up(q,.55)],stone)
                b.emit([up(P,h-1),up(P,h),up(Q,h),up(Q,h-1)],17)
            wall(A,B,a,d,8,False)
            if not shared:wall(D,C,f,e,10,True)
    # Recessed ceilings and the outer roof use the same architectural axes.
    ceiling=[up(p,8) for p in floor]
    strip(b.emit,ceiling,[between(up(o,8),p,.78) for p in ceiling],0,True)
    fan(b.emit,[between(up(o,8),p,.78) for p in ceiling],up(o,9),10,True)
    crown(b,roof,up(o,10),kind)
    outer=[between(o,p,.89) for p in floor]
    inner=[between(o,p,.56) for p in floor]
    strip(b.emit,floor,outer,16)
    cuts=gallery(b,outer,inner,b.plan[5],kind not in "LK") if kind in 'DLSB' or b.c.index in (0,4,7,10,13) else set()
    for j in range(len(inner)):
        if j not in cuts:b.emit([outer[j-1],outer[j],inner[j],inner[j-1]],16)
    if kind=="L":
        basement(b,o,inner)
        return
    if kind=='T':
        profile(b.emit,inner,o,[(.67,0,16),(.64,.65,10),(.46,.85,14),(.43,2,0)],22)
    elif kind=='K':
        profile(b.emit,inner,o,[(.6,0,16),(.63,2,0),(.48,3,17),(.4,2,10)],14)
    else:fan(b.emit,inner,o,16)

def gallery(b,outer,inner,phase,crossing=False):
    """Two floor cuts anchor a curved ramp with a clear lower passage."""
    count=len(outer)
    start=int(phase*count/(2*pi))
    run=min(count-3,19+4*b.c.interior)
    # Keep both rising sections clear of every entrance. Doorway segments
    # are quarter-bays, identifiable by their short edge lengths.
    def clearance(k):
        return hypot(outer[k%count][0]-outer[(k-1)%count][0],
                     outer[k%count][1]-outer[(k-1)%count][1])
    start=max(((start+j)%count for j in range(count)),
              key=lambda k: min(clearance(k+d) for d in (1,2,3,run-2,run-1,run)))
    if crossing:
        start,run=6,37
    rails={}
    cuts={(start+1)%count,(start+run)%count}
    path=[]
    distances=[0]
    for i in range(run+1):
        j=(start+i)%count
        if i:distances.append(distances[-1]+hypot(outer[j][0]-outer[j-1][0],outer[j][1]-outer[j-1][1]))
    for i,d in enumerate(distances):
        j=(start+i)%count
        a,c=outer[j],inner[j]
        height=.18+min(4.05,.31*d,.31*(distances[-1]-d))
        if crossing and (13<=j<=17 or 33<=j<=37):height=4.05
        low=0 if i in (0,1,run-1,run) else height-.36
        section=[up(a,height),up(c,height),up(c,low),up(a,low)]
        rails[j]=section[1:3]
        path.append(up(between(a,c,.5),height+1.7))
        if i:
            for k,t in enumerate([16,17,10,2]):
                if crossing and k==1 and (13<j<=17 or 33<j<=37):continue
                if k==2 and i in (1,run):continue
                q=(k+1)%4
                b.emit([prev[k],section[k],section[q],prev[q]],t)
        if i==0:b.emit(section,14)
        if i==run:b.emit(section[::-1],14)
        prev=section
    if crossing:
        for j in range(13,18):
            A,B=rails[j],rails[50-j]
            if j>13:
                b.emit([oldA[0],A[0],B[0],oldB[0]],5 if b.c.index in (7,10) else 16)
                b.emit([oldB[1],B[1],A[1],oldA[1]],10)
            end=[A[0],B[0],B[1],A[1]]
            if j==13:b.emit(end,17)
            if j==17:b.emit(end[::-1],17)
            oldA,oldB=A,B
        b.routes.append([up(rails[j][0],1.7) for j in (15,35)])
    b.routes.append(path)
    return cuts

def basement(b,o,inner):
    """A concealed passage through the ground solid between two shafts."""
    x,y,z=o
    portals=[]
    for outside in (False,True):
        center=(x,-13,0) if outside else o
        base=[between(o,p,3/4.928) for p in inner]
        if outside:
            base=[(a,v-y-13,h) for a,v,h in base]
            b.holes.append(base)
            lip=[up(p,.6) for p in base]
            strip(b.emit,base,lip,0)
            narrow=[between(up(center,.6),p,.83) for p in lip]
            strip(b.emit,lip,narrow,17)
            strip(b.emit,narrow,[up(p,-4) for p in base],10)
        else:
            strip(b.emit,inner,base,16)
            # The lobby end rises under the facade, then opens onto a
            # flight of ten steps. Match all ten threshold edges exactly.
            head=[up(p,-.75) for p in base]
            low=[up(p,-4) for p in base]
            portals.append((head[:11],low[:11]))
            for j in range(10):
                b.emit([base[j],base[j+1],head[j+1],head[j]],0)
            for j in range(10):
                l,r=base[40-j if j else 0],base[10+j]
                L,R=base[39-j],base[11+j]
                h=(-400+38*j)/100
                a,d,e,f=[up(p,h) for p in (l,r,R,L)]
                if j:
                    b.emit([up(l,prev_h),up(r,prev_h),d,a],17)
                # Split the long wall edge at the following riser.
                left=[L,l,a,f]
                right=[r,R,e,d]
                if not j:
                    left.insert(2,head[0])
                    right.append(head[10])
                if j<9:
                    next_h=(-400+38*(j+1))/100
                    left.append(up(L,next_h))
                    right.insert(2,up(R,next_h))
                fan(b.emit,left,between(L,a,.5),0)
                fan(b.emit,right,between(R,d,.5),0)
                prev_h=h
                tread=[a,d,e,f]
                if j==0:tread=low[:11]+[e,f]
                if j==9:tread=[a,d]+[up(p,h) for p in base[20:31]]
                fan(b.emit,tread,between(a,e,.5),16)
            for j in range(20,30):
                b.emit([base[j],base[j+1],up(base[j+1],h),up(base[j],h)],0)
            continue
        a=[up(p,-4) for p in base]
        d=[up(p,-8) for p in base]
        start=20 if outside else 0
        portals.append((a[start:start+11],d[start:start+11]))
        for j in range(len(a)):
            if start<j<=start+10:continue
            b.emit([a[j-1],a[j],d[j],d[j-1]],10)
        fan(b.emit,d,up(center,-8),16)
    (A,B),(C,D)=portals
    C=C[::-1]
    D=D[::-1]
    for j in range(10):
        b.emit([A[j],A[j+1],C[j+1],C[j]],10)
        b.emit([B[j],D[j],D[j+1],B[j+1]],16)
    b.emit([A[0],C[0],D[0],B[0]],0)
    b.emit([A[-1],B[-1],D[-1],C[-1]],0)
    b.routes.append([(x,-13,2),(x,-13,-6),(x,y-3,-2.3),(x,y+3,1.7)])
