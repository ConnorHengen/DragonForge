"""Local roof sections, profiled shop bays and covered walks."""
from math import pi,cos,sin,hypot
from .perimeter import strip,fan,up,between
from .mapping import chain,course

def mall(k):
    # Stepped glazed lantern over the atrium, folded canopies over the shops.
    if k=='D':return [(9,1,17),(8,2,3),(7,4,21),(5,6,3),(3,7,17),(2,8,21)]
    return [(9.7,.6,2),(9.6,1,14),(7,2,4),(6.8,2.4,17),(5,2.6,16)]

def swamp(k):
    return [(9.7,.5,10),(9,1.5,9),(8,2,8),(7.8,3,10),(6,4,9),(5,4.5,8),(4,6 if k=='T' else 5,9)]

def crypt(k):
    return [(9.6,.6,17),(9.2,1,10),(7,1.1,10),(6.8,2.5,0),(7.2,3,2),
            (5,3.5,10),(4,4,17),(1,8 if k=='T' else 5,10)]

def valley(k):
    if k=='P':return [(9,1,0),(8,3,9),(8.5,3.6,17),(7,5,0),(7.4,6,2),(.4,17,4)]
    return [(9,1,0),(9,1.6,17),(6,5,4),(4,6,4)]

def hotel(k):
    if k=='B':return [(9,.8,0),(8,1,17),(7,8,21),(8,8.5,14),(8,9,17),(2,18,3),(.6,21,14)]
    if k=='D':return [(9,.5,17),(8.8,2,3),(8.3,4,3),(7,6,3),(5,7.5,3),(2,8.5,14),(1,10,2)]
    if k=='G':return [(9.8,.4,2),(8,2,4),(7,2.4,14),(6,2.5,16)]
    h=7 if k=='L' else 4
    return [(9.8,.35,14),(9.7,.8,2),(8.7,1,16),(8.7,h,21),(9.4,h+.45,17),
            (9.4,h+.8,14),(6,h+4,4),(5.6,h+4.4,17),(5,h+4.6,16)]

def silos(k):
    if k!='S':return [(9,1,17),(8,1.5,10),(5,3,5)]
    return [(9,1,10),(8.6,2,0),(8.6,8,0),(9,8.4,17),(8.6,8.8,10),
            (8.6,15,0),(9.2,15.5,2),(9.2,16,14),(2,21,4),(1.8,22,17)]

def jungle(k):
    return [(9.7,.7,8),(8,1,9),(8,2,10),(6.8,2.5,8),(6.5,4,0),
            (5.5,4.5,8),(4.6,5,2),(4.5,7 if k=='T' else 5.5,9)]

def marina(k):
    if k!='B':return [(9.7,.4,17),(9.3,1,5),(6,4,4),(1,5,4)]
    return [(8,1,0),(6,3,0),(5,10,0),(4.6,15,4),(4,21,0),(6,22,17),
            (6,22.6,14),(4,23,16),(4,27,21),(5,27.5,17),(.4,32,4)]

def baths(k):
    return [(9.6,.6,17),(8.6,1,0),(8.4,3,2)]+[
        (8.4*cos(i*pi/14),3+6*sin(i*pi/14),3) for i in range(1,7)]+[(1.7,9.3,14)]

def sundial(k):
    if k=='D':return [(9,1,2),(7,3,0),(6,4,17),(2,5,14),(.5,18,3)]
    return [(9,1,17),(8,2,0),(8.4,3,2),(7,4,0),(.36,12,0)]

def delta(k):
    return [(9.8,.6,5),(9.2,1,17),(6,4,11),(6.8,4.3,5),(3,7,11),(.7,8,14)]

def kilns(k):
    if k=='G':return [(9,1,10),(8,2,4),(5,2.6,10)]
    return [(9,1,10),(7,4,4),(6,5,17),(4,7,10),(3,14,0),(3.5,15,4),(3.4,16,17),(2.6,16,10),(2.6,11,10)]

def observatory(k):
    if k=='G':return [(9,1,17),(5,3,3)]
    h=10 if k=='B' else 5
    return [(9,1,0),(7,h,0),(9,h+1,2),(9,h+1.6,14),(7.5,h+2,21)]+[
        (7.5*cos(i*pi/16),h+2+7.5*sin(i*pi/16),3 if i!=5 else 17) for i in range(1,8)]

def aqueduct(k):
    return [(9.6,.5,17),(9.5,2,0),(8,2.5,14),(7.5,2.6,0),(7,1.6,3),(5,1.6,12)]

styles=(mall,swamp,crypt,valley,hotel,silos,jungle,marina,baths,sundial,delta,kilns,observatory,aqueduct)

def crown(b,base,o,kind):
    prev=base
    chart=chain(base,8)
    v=0
    for r,h,t in styles[b.c.index](kind):
        rounded=kind in 'BSK' or (kind=='D' and b.c.index in (0,4,8,12))
        ring=[up(between(o,p,r/hypot(p[0]-o[0],p[1]-o[1]) if rounded else r/10),h) for p in base]
        v=course(b,prev,ring,t,False,v,chart)
        prev=ring
    fan(b.emit,prev,up(o,h),12 if b.c.index==13 else 10 if kind=='K' else 16)

def facade(b,base,dx,dy,bay,stone):
    # All four borders remain welded to the adjacent wall bays.
    i=b.c.index
    glass=i in (0,4,7,12)
    panel=21 if glass else 18 if i in (2,8,9) else 23 if i in (6,10) else stone
    center=between(base[0],base[2],.5)
    prev=base
    if bay==11:
        rows=[(.95,.12,stone),(.86,.65,17),(.8,1.05,stone),(.64,1.18,14)]
        panel=3 if glass else stone
    else:rows=[(.94,.035,stone),(.81,.08,17),(.76,-.19,10)]
    for scale,depth,t in rows:
        ring=[between(center,w,scale) for w in base]
        ring=[(a+dx*depth,d+dy*depth,z) for a,d,z in ring]
        strip(b.emit,prev,ring,t)
        prev=ring
    b.emit(prev,panel)

def frontage(b,point,l,r,gate,stone,style):
    """Street level opening surround, shaded awning and upper window course."""
    def column(s):
        a=abs(s)
        # Fall back into the corner before the neighbouring facade turns.
        spread=min(1,(10-a)/3)
        depth=(2.45 if style in (0,4,7,10) else 1.15)*spread
        spring=3.6+(1.85*cos(s*pi/6) if gate and a<3 else 0)
        return [point(10,s,spring),point(10,s,spring+.55),
                point(10,s,6.15),point(10+depth,s,6.48),
                point(10+depth,s,6.86),point(10,s,6.86),point(10,s,9),point(10,s,10)]
    left,right=column(r),column(l)
    for j,t in enumerate((14 if gate else stone,stone,6 if style in (0,7) else 0,17,16,
                           21 if style in (0,4,7,12) else stone,2)):
        q=[left[j],left[j+1],right[j+1],right[j]]
        if j==4:
            q=list(dict.fromkeys(q))
        b.emit(q,t)
