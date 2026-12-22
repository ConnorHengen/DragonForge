"""Build adjoining vaulted rooms directly on the shared terrain boundary."""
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
                    if ext and abs(l+r)==11:
                        b.emit([P,p,q,Q],10)
                    else:b.emit([P,p,q,Q],stone)
                for u,v,t in ((up(p,.55),up(q,.55),14 if gate else stone),
                              (up(P,h-1),up(Q,h-1),21 if abs(l+r)==17 and kind in 'HGL' else stone),
                              (up(P,h),up(Q,h),2 if ext else 17)):
                    if ext and abs(l+r)==11 and t==stone and abs(u[2]-p[2])>1:
                        # Buttress is folded directly out of the facade panel.
                        base=[p,u,v,q]
                        mid=between(p,v,.5)
                        raised=[between(mid,w,.88) for w in base]
                        raised=[(a+dx*1.25,d+dy*1.25,z) for a,d,z in raised]
                        strip(b.emit,base,raised,17)
                        b.emit(raised,3)
                    else:b.emit([p,u,v,q],t)
                    p,q=u,v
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
    cuts=gallery(b,outer,inner,b.plan[5]) if kind in 'DLSB' else set()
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

def crown(b,base,o,kind):
    prev=base
    tall={'B':15,'S':10,'K':6,'P':5,'L':4,'D':2,'T':4}.get(kind,0)
    round_top=kind in 'DBSK'
    def layer(r,h,t,rounded=False):
        nonlocal prev
        ring=[up(between(o,p,r/hypot(p[0]-o[0],p[1]-o[1]) if rounded else r/10),h) for p in base]
        strip(b.emit,prev,ring,t)
        prev=ring
    layer(9.5,.5,17)
    layer(8.7,1,0,round_top)
    if tall:
        layer(8.1,tall+1,3 if kind=='B' else 0,round_top)
        layer(8.6,tall+1.6,2,round_top)
    if round_top:
        for i in range(1,5+b.c.arch):
            a=i*pi/(2*(5+b.c.arch))
            layer(8.6*cos(a),1.6+tall+8.6*sin(a),3 if kind in 'DS' else 4,True)
        fan(b.emit,prev,up(o,tall+10.2),14)
    else:
        layer(5,tall+3,4 if kind in 'HGL' else 9)
        layer(4.9,tall+3.6,17)
        fan(b.emit,prev,up(o,tall+(11 if kind in 'PL' else 3.6)),4 if kind in 'PL' else 16)

def gallery(b,outer,inner,phase):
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
        low=0 if i in (0,1,run-1,run) else height-.36
        section=[up(a,height),up(c,height),up(c,low),up(a,low)]
        path.append(up(between(a,c,.5),height+1.7))
        if i:
            for k,t in enumerate([16,17,10,2]):
                if k==2 and i in (1,run):continue
                q=(k+1)%4
                b.emit([prev[k],section[k],section[q],prev[q]],t)
        if i==0:b.emit(section,14)
        if i==run:b.emit(section[::-1],14)
        prev=section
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
            strip(b.emit,base,[up(p,-4) for p in base],0)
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
    b.routes.append([(x,-13,2),(x,-13,-6),(x,y,-6),(x,y,2)])
