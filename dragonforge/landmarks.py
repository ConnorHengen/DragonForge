"""Place-specific silhouettes, drawn from holes in the terrain."""
from .mapping import chain
from math import sin,cos,pi,hypot
from .perimeter import profile,fan,circle,strip,between,up
from .landscape import contains

def footprint(b,x,y,w,d,n=16):
    o=(x,y,0)
    ring=[(x+w*cos(i*2*pi/n),y+d*sin(i*2*pi/n),0) for i in range(n)]
    b.holes.append(ring)
    return o,ring

def fountain(b,x,y):
    o,r=footprint(b,x,y,9,9)
    profile(b.emit,r,o,[(1,.7,0),(.9,1,17),(.82,1,14),(.82,.7,3),
        (.28,.7,12),(.21,3,13),(.46,3.6,3),(.46,3.9,14),(.14,3.9,12),
        (.11,6,13),(.2,6.3,14),(.04,7,3)],14)

def toad(b):
    # A broad seated guardian, with projecting eyes on the brow.
    o,r=footprint(b,0,60,12,9)
    prev=r
    for scale,z,t in [(1,1,10),(.92,2,17),(.8,3,8),(.67,7,7),(.9,8,8),
                         (.91,9,10),(.96,9.6,8),(.86,12,7),(.52,14,7)]:
        new=[up(between(o,p,scale),z) for p in r]
        for j in range(16):
            q=[prev[j-1],prev[j],new[j],new[j-1]]
            if z==14 and j in (11,14):
                center=between(q[0],q[2],.5)
                face=[between(center,p,.85) for p in q]
                face=[(a,v-1.4,h+2) for a,v,h in face]
                strip(b.emit,q,face,8)
                b.emit(face,21)
            else:b.emit(q,t)
        prev=new
    fan(b.emit,prev,up(o,14.5),7)

def tower(b,x,y,w,h,kind):
    o,r=footprint(b,x,y,w,w,12)
    if kind=='silo':
        rows=[(1,1,10),(.88,2,17),(.88,h-4,0),(.95,h-3,2),(.94,h-2,4),(.23,h+3,4),(.2,h+4,14)]
    elif kind=='kiln':
        rows=[(.95,1,0),(.79,h*.6,4),(.52,h*.72,10),(.46,h,0),(.58,h+.6,17),(.39,h+.6,10),(.36,h-4,10)]
    elif kind=='lens':
        rows=[(.8,2,0),(.36,h-2,0),(.75,h,17),(.84,h+1,3),(.55,h+4,3),(.12,h+5,14)]
    else:
        rows=[(.78,.85,0),(.57,1.4,17),(.38,h,0),(.06,h+3,14)]
    profile(b.emit,r,o,rows,14)

def cascade(b,x,y,w,h):
    o,r=footprint(b,x,y,w,w*.82)
    prev=r
    chart=chain(r,8)
    for scale,z in ((.96,1),(.86,h*.48),(.61,h*.5),(.47,h),(.35,h+.8)):
        new=[up(between(o,p,scale),z) for p in r]
        for j in range(16):
            stream=11<=j<=14
            u,v=(chart[j-1],chart[j]) if j else (chart[-2],chart[-1])
            low=prev[j][2]/8
            b.emit([prev[j-1],prev[j],new[j],new[j-1]],(13 if z in (h,h*.48) else 19) if stream else 9,
                   [(u,low),(v,low),(v,z/8),(u,z/8)])
        prev=new
    fan(b.emit,prev,up(o,h+.8),12)

def barge(b,x,y):
    o,r=footprint(b,x,y,12,4)
    profile(b.emit,r,o,[(1.12,2,5),(1.1,2.4,17),(.9,2.4,5),(.08,2.4,5),
        (.06,9,23),(.52,9.4,6),(.31,15,6),(.04,15.5,14)],14)

def slab(b,x,y,w,d,h,t):
    o=(x,y,0)
    ring=[(x+a*w,y+v*d,0) for a,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.holes.append(ring)
    profile(b.emit,ring,o,[(.94,h*.8,t),(1,h,17),(.83,h+.4,0)],t)

def landmarks(b):
    i=b.c.index
    if i==0:
        fountain(b,-19,3)
        for y in (-13,19):
            for x in (-11,11):tower(b,x,y,2.5,11,'needle')
    elif i==1:toad(b)
    elif i==2:
        for x in (-31,-18,-5,8,21,34):slab(b,x,-40,3,5,2,10)
    elif i==3:
        for x in (-67,-48,48,68):cascade(b,x,30,8,10)
    elif i==4:
        from .hotel import estate
        _,_,pools,jet,*_=estate(b.c)
        for pool in pools:
            o,r=footprint(b,*pool,24)
            profile(b.emit,r,o,[(.95,.35,0),(.9,.35,17),(.87,-.4,3),(.36,-.4,12),(.29,.8,0)],7)
        fountain(b,*jet)
    elif i==5:
        for x,h in ((-25,19),(0,27),(25,16)):tower(b,x,-10,7,h,'silo')
    elif i==6:
        for x,y,w,h in [(-6,76,12,17),(-29,50,10,12),(-28,-29,9,8)]:cascade(b,x,y,w,h)
    elif i==7:
        barge(b,7,-22)
        for x in (-12,29):slab(b,x,-7,3,12,1.2,5)
    elif i==8:
        for x in (-21,21):
            o,r=footprint(b,x,-12,12,9)
            profile(b.emit,r,o,[(.98,.5,0),(.86,.5,17),(.79,-1,3)],12)
        fountain(b,0,64)
    elif i==9:
        tower(b,28,-29,9,21,'needle')
        for j in range(7):
            a=pi*j/6
            tower(b,28+16*cos(a),-29-16*sin(a),2,3,'needle')
    elif i==10:
        barge(b,-8,-22)
        for x in (-50,46):slab(b,x,12,4,14,2,5)
    elif i==11:
        for x in (-28,0,28):tower(b,x,-2,5,16,'kiln')
    elif i==12:
        tower(b,-29,47,10,19,'lens')
        tower(b,-41,20,7,13,'lens')
    else:
        for x in (-76,-55,55,76):cascade(b,x,18,8,11)
