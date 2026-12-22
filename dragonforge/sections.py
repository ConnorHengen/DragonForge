"""Continuous radial vaults, open terraces, cliff sections and arch reveals."""
from math import pi,sin,cos,hypot
from .perimeter import between,up,circle,strip,fan,profile
from .layouts import bearing

inside={'dome','vault','crypt','lobby','gallery','suite','drum','bath','kiln','tomb','grotto'}
water={'reeds','marsh','pool','falls','bath','dock','quay','well'}
wild={'ridge','peak','meadow','falls','marsh','reeds','grotto','pool','garden','valley'}

def district(b,i,rng):
    points,edges=b.plan
    x,y,z,kind=points[i]
    o=(x,y,z)
    closed=kind in inside
    rough=kind in wild
    gates={bearing(points,i,j):j for e in edges if i in e for j in e if j!=i}
    assert len(gates)==sum(i in e for e in edges)
    R={'drum':12,'vault':12,'suite':13,'dome':17,'gallery':14,'grotto':15}.get(kind,16 if closed else 19)
    phase=rng.random()*2*pi
    def radius(a):
        if kind in ('lobby','gallery','suite','crypt','tomb','bazaar'):
            return R*.84/max(.75,abs(cos(a)),abs(sin(a)))
        if closed and not rough:return R
        return R+(1+.22*b.c.terrain)*(1.44*sin(3*a+phase)+.88*cos(5*a-phase)+.42*sin(7*a))
    rim=[]
    for j in range(20):
        a=(j-.5)*pi/10
        r=radius(a)
        rim.append((x+r*cos(a),y+r*sin(a),z))
    outer=[between(o,p,1.12) for p in rim]
    bottom=[up(p,-2) for p in outer]
    fan(b.emit,bottom,up(o,-2),10,True)
    for j in range(20):
        k=(j+1)%20
        if j in gates:
            b.ports[i,gates[j]]=outer[j],outer[k]
        else:b.emit([outer[j],bottom[j],bottom[k],outer[k]],9 if rough else 10)

    # Refine only the entrance bays. Shared spring lines support vaulted doors.
    def refine(ring):
        return [between(p,ring[(j+1)%20],s/4) for j,p in enumerate(ring)
                for s in (range(4) if j in gates else (0,))]
    inner,edge=refine(rim),refine(outer)
    spans=[(j,s) for j in range(20) for s in (range(4) if j in gates else (0,))]
    N=len(inner)
    heights=[(7+2.2*sin(j*1.47+phase)+rng.random()*2 if rough else
              7.6 if closed else 6+1.25*cos(j*.92+phase)) for j in range(20)]
    for j in gates:heights[j]=heights[(j+1)%20]=7.8 if not closed else 7.6
    H=refine([up(p,h) for p,h in zip(rim,heights)])
    E=refine([up(p,h) for p,h in zip(outer,heights)])
    for n,(j,s) in enumerate(spans):
        m=(n+1)%N
        gate=j in gates
        def spring(a,q):
            return up(a,3.25+(1.62*sin(pi*q/4) if gate and q in (1,2,3) else 0))
        A,B=inner[n],inner[m]
        C,D=edge[n],edge[m]
        a,d=spring(A,s),spring(B,s+1)
        e,f=spring(C,s),spring(D,s+1)
        wall=9 if rough else 10 if kind in ('crypt','tomb') else 0
        def sides(l,r,L,U,t):
            b.emit([l,L,U,r],t)
        if gate:
            b.emit([A,C,D,B],16)
            b.emit([a,d,f,e],17)
            if not s:b.emit([A,a,e,C],0)
            if s==3:b.emit([B,D,f,d],0)
            if s==2:
                b.routes.append([up(between(o,A,.78),1.7),up(C,1.7)])
        else:
            sides(A,B,a,d,21 if kind in ('bazaar','lobby','gallery') and j%2 else wall)
            sides(D,C,f,e,wall)
        # Recessed arch band, masonry and overhanging crown.
        def facade(p,q,P,Q):
            prev=p,q
            for L,U,t in [(up(p,.44),up(q,.44),14 if gate else wall),
                          (up(P,-.72),up(Q,-.72),24+b.c.index%8 if gate and s==1 else wall),
                          (P,Q,9 if rough and not gate else 2)]:
                sides(*prev,L,U,t)
                prev=L,U
        facade(a,d,H[n],H[m])
        facade(f,e,E[m],E[n])
        if not closed:
            base=[H[n],E[n],E[m],H[m]]
            if not gate and (j+2*i)%max(3,7-b.c.arch)==0:
                h=rng.uniform(2,5) if rough else rng.uniform(4,9)
                center=between(between(*base[:2],.5),between(*base[2:],.5),.5)
                profile(b.emit,base,center,[(.73,.55,wall),(.65,h,wall),(.81,h+.35,17),
                         (.81,h+.64,14),(.08,h+4,9 if rough else 4)],14)
            else:b.emit(base,8 if rough else 16)
    if closed:
        vault(b,o,H,E,kind)
    court(b,o,inner,kind,phase,rng)

def vault(b,o,inner,outer,kind):
    tall=kind in ('drum','kiln')
    round_top=kind in ('dome','bath','drum','kiln','vault')
    rise=12 if tall else 0
    for side,base in enumerate((inner,outer)):
        prev=base
        rows=[(1,0,0)]
        if tall:rows.extend([(1,5,0),(1,6,2),(1,rise,0)])
        if round_top:
            for j in range(1,6+b.c.arch):
                a=j*pi/(2*(6+b.c.arch))
                rows.append((cos(a),rise+sin(a)*(13 if kind=='dome' else 8),3 if side else 10))
        else:rows.extend([(.91,1,17),(.71,3,4 if side else 0)])
        for r,h,t in rows[1:]:
            ring=[up(between(o,p,r),7.6*(1-r)+h+side*.85) for p in base]
            strip(b.emit,prev,ring,t,not side)
            prev=ring
        fan(b.emit,prev,up(o,7.6+h+side*.85+.22),14 if side else 20,not side)

def court(b,o,rim,kind,phase,rng):
    watery=kind in water
    floor=7 if kind in wild else 5 if kind in ('dock','quay') else 16
    prev=rim
    # The outer walking circuit stays level through every threshold. Inner
    # banks rise locally into a crescent ramp or descend into the basin.
    from math import atan2
    relief=kind in ('peak','ridge','terrace','balcony','meadow','ruin','yard','garden')
    shift=(o[0]+2*cos(phase),o[1]+2*sin(phase),o[2])
    upper=kind in ('drum','lobby','gallery','bazaar','dome','plaza','suite','crypt','kiln')
    for row,r in enumerate((.81,.56 if upper else .65,.49,.36)):
        ring=[]
        for p in rim:
            a=atan2(p[1]-o[1],p[0]-o[0])
            dz=(0,.9,2.2,3.2)[row]*(.5+.5*cos(a-phase)) if relief else 0
            if watery:dz=(0,-.45,-.45,-.45)[row]
            ring.append(up(between(shift,p,r),dz))
        tile=(floor,19,12,12)[row] if watery else floor
        cuts=gallery(b,prev,ring,phase) if upper and row==1 else set()
        for j in range(len(rim)):
            if j in cuts:continue
            base=[prev[j-1],prev[j],ring[j],ring[j-1]]
            width=sum((u-v)**2 for u,v in zip(*base[:2]))**.5
            if row==(2 if upper else 1) and width>3 and j%(6-b.c.decor)==0 and kind not in ('marsh','pool','falls'):
                center=between(between(*base[:2],.5),between(*base[2:],.5),.5)
                columns=kind in ('gallery','lobby','tomb','crypt','bath','dome','sundial')
                if upper:rows=[(.73,.01,tile),(.61,1.3,0),(.67,1.6,17)]
                elif columns:
                    rows=[(.58,.01,tile),(.58,.48,0),(.39,.71,14),(.32,4.6,3),
                          (.63,5.35,2),(.64,5.6,14)]
                elif kind in ('garden','meadow','reeds'):
                    rows=[(.31,.02,tile),(.23,3.5,23),(.89,3.15,11),(.25,4.45,7)]
                else:
                    rows=[(.66,.02,tile),(.59,rng.uniform(1,2.4),9),(.65,2.55,17)]
                profile(b.emit,base,center,rows,8 if relief else 16)
            else:b.emit(base,tile)
        prev=ring
    center=up(shift,-.45 if watery else 0)
    # Resolve the irregular bank into a regular polygon for the landmark.
    ring=[between(shift,p,3.45/hypot(p[0]-o[0],p[1]-o[1])) for p in rim]
    ring=[up(p,center[2]-o[2]) for p in ring]
    strip(b.emit,prev,ring,12 if watery else floor)
    rows={
        'beacon':[(.94,2,0),(.58,13,0),(.79,14,17),(.69,17,14),(.06,21,4)],
        'sundial':[(1,.5,0),(.29,.5,20),(.17,9,0),(.01,11,14)],
        'falls':[(.89,6,13),(.72,7,19),(.48,9,13)],
        'peak':[(.86,4,9),(.53,8,9),(.09,12,8)],
        'well':[(.94,.85,0),(.72,.85,17),(.72,-.95,10)],
        'garden':[(.91,1,0),(.84,1.2,17),(.26,1.2,12),(.22,3,13)],
        'kiln':[(.76,1,0),(.78,4,4),(.53,5,17),(.53,4,10)],
        'drum':[(.84,2,0),(.81,2.4,2),(.49,2.4,16),(.45,5,0)],
        'tomb':[(.88,1,10),(.61,1.4,14),(.59,3,0),(.38,3.5,17)],
        'pool':[(.76,.14,19),(.63,.81,9)],
        'ruin':[(.89,2,9),(.75,2.3,0),(.7,4,0)],
    }.get(kind)
    if rows:profile(b.emit,ring,center,rows,12 if kind in ('well','falls') else 16)
    else:fan(b.emit,ring,center,12 if watery else 16)

def gallery(b,outer,inner,phase):
    """Two floor cuts anchor a curved ramp with a clear lower passage."""
    count=len(outer)
    start=int(phase*count/(2*pi))
    run=min(count-3,12+3*b.c.interior)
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
