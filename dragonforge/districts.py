"""Exterior cliffs, atria and branches share the same door section."""
from .mapping import chain,course
from math import sin,cos,pi,atan2
from .perimeter import up,between,strip,fan,profile,circle,bridge

def shell(b,i,rim,o,gates,kind):
    rng=b.rng
    phase=b.plan[5]
    closed=kind in ('mall','cave','crypt','bath','forge','vault')
    rough=kind in ('cave','cliffs','grotto')
    count=len(rim)
    outer=[between(o,p,1.12) for p in rim]
    bottom=[up(p,-12) for p in outer]
    fan(b.emit,bottom,up(o,-12),10,True)
    for j in range(count):
        k=(j+1)%count
        if j in gates:
            b.ports[i,gates[j]]=outer[j],outer[k]
        else:b.emit([outer[j],bottom[j],bottom[k],outer[k]],9 if rough else 10)

    # Refine only the entrance bays. Shared spring lines support vaulted doors.
    def refine(ring):
        return [between(p,ring[(j+1)%count],s/4) for j,p in enumerate(ring)
                for s in (range(4) if j in gates else (0,))]
    inner,edge=refine(rim),refine(outer)
    spans=[(j,s) for j in range(count) for s in (range(4) if j in gates else (0,))]
    N=len(inner)
    chart=chain(inner,8)
    heights=[(7+2.2*sin(j*1.47+phase)+rng.random()*2 if rough else
              7.6 if closed else 6+1.25*cos(j*.92+phase)) for j in range(count)]
    for j in gates:heights[j]=heights[(j+1)%count]=7.8 if not closed else 7.6
    if not i:
        heights=[(26 if closed else 10)+(4*sin(j*.54+phase) if rough else 2*cos(j*.61)) for j in range(count)]
    H=refine([up(p,h) for p,h in zip(rim,heights)])
    E=refine([up(p,h) for p,h in zip(outer,heights)])
    if kind=='mall':
        # Choose the midpoint of the widest uninterrupted shopping arcade.
        descent=max(range(count),key=lambda j:min(abs((j-g+30)%60-30) for g in gates))
    for n,(j,s) in enumerate(spans):
        m=(n+1)%N
        gate=j in gates
        def walk(p):
            if kind!='mall':return 6
            index=atan2(p[1],p[0])*30/pi
            return min(6,.14+1.55*max(0,abs((index-descent+30)%60-30)-.55))
        def spring(a,q):
            return up(a,min(3.25,walk(a)*.55)+(1.62*sin(pi*q/4) if gate and q in (1,2,3) else 0))
        A,B=inner[n],inner[m]
        C,D=edge[n],edge[m]
        a,d=spring(A,s),spring(B,s+1)
        e,f=spring(C,s),spring(D,s+1)
        wall=9 if rough else 10 if kind in ('crypt','tomb') else 0
        def sides(l,r,L,U,t):
            u,v=chart[n:n+2]
            if l[:2]==edge[m][:2]:u,v=-v,-u
            b.emit([l,L,U,r],t,[(u,l[2]/8),(u,L[2]/8),(v,U[2]/8),(v,r[2]/8)])
        if gate:
            b.emit([A,C,D,B],16)
            b.emit([a,d,f,e],17)
            if not s:b.emit([A,a,e,C],0)
            if s==3:b.emit([B,D,f,d],0)
            if s==2:
                b.routes.append([up(between(o,A,.96),1.7),up(C,1.7)])
        else:
            sides(A,B,a,d,21 if kind=="mall" else 21 if kind in ('bazaar','lobby','gallery') and j%2 else wall)
            sides(D,C,f,e,wall)
        # Recessed arch band, masonry and overhanging crown.
        def facade(p,q,P,Q):
            prev=p,q
            for L,U,t in [(up(p,.44),up(q,.44),14 if gate else wall),
                          (up(P,-.72),up(Q,-.72),24+b.c.index%8 if gate and s==1 else wall),
                          (P,Q,9 if rough and not gate else 2)]:
                sides(*prev,L,U,t)
                prev=L,U
        if kind=='mall':
            # A continuous cantilevered concourse above the entrance arches.
            p,q=a,d
            h,k=walk(A),walk(B)
            for L,U,t in [(up(A,h),up(B,k),0),
                          (up(between(o,A,.935),h),up(between(o,B,.935),k),10),
                          (up(between(o,A,.935),h+.7),up(between(o,B,.935),k+.7),17),
                          (up(A,h+.7),up(B,k+.7),16),
                          (up(A,8),up(B,8),0),(up(A,13),up(B,13),21),
                          (up(A,14),up(B,14),2),(H[n],H[m],0)]:
                sides(p,q,L,U,t)
                p,q=L,U
            b.routes.append([up(between(o,A,.9675),h+2.4),up(between(o,B,.9675),k+2.4)])
        else:facade(a,d,H[n],H[m])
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
        roof(b,o,H,E,kind,i)
    return inner

def roof(b,o,H,E,kind,i):
    # Two skins leave clear headroom for upper galleries even at the eaves.
    for side,base in enumerate((H,E)):
        prev=base
        chart=chain(base,8)
        height=0
        for j in range(1,9):
            r=1-j/9
            h=(7.6 if i else 26)+(9 if i else 19)*sin(j*pi/18)+side*2
            ring=[]
            for k,p in enumerate(base):
                relief=2.6*cos(.63*k+j)*sin(j*pi/9) if kind=='cave' else 0
                x,y,_=between(o,p,r)
                ring.append((x,y,o[2]+h+relief))
            t=9 if kind=='cave' else (3 if side else 10)
            if j in (2,7) and kind!='cave':t=17
            height=course(b,prev,ring,t,not side,height,chart)
            prev=ring
        fan(b.emit,prev,up(o,h+.4),20,not side)

def main(b):
    form,arms=b.design[:2]
    rim=b.plan[4]
    gates={15*direction:j for j,(direction,*_) in enumerate(arms,1)}
    sign=-1 if b.c.seed%2 else 1
    gates[(15*arms[0][0]+sign*4)%60]=99
    b.shore=shell(b,0,rim,(0,0,0),gates,form)

def branch(b,i):
    direction,kind,dz,passage=b.design[1][i-1]
    a=direction*pi/2
    port=b.ports[0,i]
    x,y,_=between(*port,.5)
    r=14 if kind=='vault' else 20
    length=32+r*1.12+b.rng.uniform(0,9)
    if i==1:
        sign=-1 if b.c.seed%2 else 1
        tx,ty,_=between(*b.ports[0,99],.5)
        lateral=max(54,sign*((ty-y)*cos(a)-(tx-x)*sin(a)))
        length=max(length,54+(tx-x)*cos(a)+(ty-y)*sin(a))
    o=(x+length*cos(a),y+length*sin(a),dz)
    rim=circle(o,r,24,a+pi-pi/24)
    # Shape the distal end independently while keeping the entrance and
    # side passage perpendicular to their bridge axes.
    shape=b.c.index%4
    for j,p in enumerate(rim):
        if j in (0,1,6,7,18,19):continue
        angle=(j-.5)*pi/12
        u,v=cos(angle),sin(angle)
        factor=(1/max(.79,abs(u),abs(v)) if shape==0 else
                1+.13*sin(3*angle+b.plan[5]) if shape==1 else
                1+.32*max(0,-u) if shape==2 else 1+.12*cos(4*angle))
        rim[j]=between(o,p,factor)
    gates={0:0}
    if i==1:gates[6 if b.c.seed%2 else 18]=99
    inner=shell(b,i,rim,o,gates,kind)
    if i==1:
        angle=a+(-pi/2 if b.c.seed%2 else pi/2)
        secret=(o[0]+lateral*cos(angle),o[1]+lateral*sin(angle),dz-5)
        wall=circle(secret,12,16,angle+pi-pi/16)
        inset=shell(b,99,wall,secret,{0:1,(-sign*4)%16:0},'vault')
        bridge(b,b.ports[0,99],b.ports[99,0],16,b.rng,'hall')
        bridge(b,b.ports[1,99],b.ports[99,1],10,b.rng,'hall')
        profile(b.emit,inset,secret,[(.68,0,16),(.32,.45,0),(.31,1,17)],22)
    bridge(b,port,b.ports[i,0],5 if kind=='dock' else 16,b.rng,passage)
    # Side courts contain a raised horseshoe walk and an inset shrine or pool.
    from .sections import gallery
    outer=[between(o,p,.83) for p in inner]
    middle=[between(o,p,.55) for p in inner]
    strip(b.emit,inner,outer,16 if kind=='vault' else 7)
    cuts=gallery(b,outer,middle,b.plan[5])
    for j in range(len(inner)):
        if j not in cuts:b.emit([outer[j-1],outer[j],middle[j],middle[j-1]],16)
    if kind=='spire':
        profile(b.emit,middle,o,[(.7,0,16),(.57,1,0),(.52,1.3,17),(.33,1.5,14),
            (.21,10,0),(.02,13,14)],14)
    elif kind=='garden':
        profile(b.emit,middle,o,[(.83,0,7),(.75,1,0),(.62,1.2,17),(.2,1.2,12),
            (.15,4,13),(.35,4.4,3),(.11,4.6,12)],14)
    elif kind=='bazaar':
        profile(b.emit,middle,o,[(.7,0,16),(.6,.65,0),(.3,.65,16),(.19,5,23),
            (.73,5.6,6),(.13,7.6,4)],14)
    elif kind in ('dock','grotto'):
        profile(b.emit,middle,o,[(.8,-.6,19),(.43,-.6,12),(.4,1.4,9)],8)
    else:
        profile(b.emit,middle,o,[(.66,0,16),(.6,.6,0),(.5,.9,17),(.4,2,0)],22)
