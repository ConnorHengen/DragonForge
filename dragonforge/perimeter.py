"""Perimeter sections read counterclockwise, starting at the southwest corner.
One horizontal bay = two metres. Heights are measured from the court datum.
Each gallery is drawn by its doors, floor depth, wall finish and skyline.
"""
from math import sin, cos, pi
from collections import namedtuple
from .layouts import skyline

Section=namedtuple('Section','crest doors depth finish falls')
# The nine heights specify the two corners and seven intermediate crests.
# Doors on each elevation are linked inside the rock by a stepped floor plan.
def side(heights,doors=(),depth=4,finish='rock',falls=()):
    return Section(heights,doors,depth,finish,falls)

drawings=[
 # Mall: south gatehouse, twin shop streets and a high central lantern.
 [side([15,16,22,15,27,15,22,16,15],[-16,-5,5,16],5,'arcade'),
  side([15,13,19,14,16,24,17,16,18],[-17,-7,6,16],4,'arcade'),
  side([18,17,22,19,30,19,22,17,18],[-17,0,17],6,'court'),
  side([18,16,17,24,16,14,19,13,15],[-16,-6,7,17],4,'arcade')],
 # Swamp: slumped basalt shelves, western flooded cave and mossy rear vault.
 [side([18,22,15,13,16,21,14,13,21],[-17,-9],5,'moss',[(7,11)]),
  side([21,26,19,24,28,20,13,16,20],[-15,-3,15],6,'moss'),
  side([20,14,18,25,19,16,21,27,23],[0,14],4,'vault'),
  side([23,27,20,17,25,24,21,14,18],[-16,4,17],6,'moss',[(-12,-9)])],
 # Crypts: deep side chapels, twin obelisk courts and a burial aisle.
 [side([21,19,24,18,32,18,24,19,21],[-11,11],6,'vault'),
  side([21,27,22,16,21,17,22,26,24],[-17,-11,0,11,17],5,'vault'),
  side([24,22,19,25,35,25,19,22,24],[-14,0,14],6,'vault'),
  side([24,26,22,17,21,16,22,27,21],[-17,-11,0,11,17],5,'vault')],
 # Valley: broken sandstone saddle, high river cut and sheltered pass.
 [side([15,13,16,23,17,13,15,18,24],[-18,-9],3,'rock'),
  side([24,29,26,18,14,18,27,21,17],[1,15],5,'rock',[(-13,-9)]),
  side([17,20,24,16,19,23,15,19,22],[-16,0],4,'court'),
  side([22,19,15,13,17,21,20,13,15],[3,17],4,'rock')],
 # Hotel: coloured loggias facing the garden, recessed spa behind the palace.
 [side([16,18,14,17,21,17,14,18,16],[-12,0,12],4,'court'),
  side([16,21,19,14,23,17,18,21,18],[-17,-6,5,16],5,'arcade'),
  side([18,23,16,19,26,19,16,23,18],[-18,0,18],6,'court'),
  side([18,21,18,17,23,14,19,21,16],[-16,-5,6,17],5,'arcade')],
 # Silos: loading arcade opposite high grain stores and recessed docks.
 [side([14,13,18,15,14,16,21,15,18],[-14,5,15],4,'store'),
  side([18,21,18,25,19,24,18,15,16],[-10,0,10],6,'store'),
  side([16,23,20,17,27,21,16,18,19],[-15,0],5,'store'),
  side([19,16,21,24,15,17,21,15,14],[-14,4,15],3,'rock')],
 # Jungle: three spring heads, two rock passages and a temple in the divide.
 [side([21,16,13,18,21,16,15,24,26],[-13,4],4,'moss',[(12,15)]),
  side([26,21,25,31,24,15,18,24,19],[-17,5,14],5,'moss',[(-8,-4)]),
  side([19,21,26,19,27,17,22,28,24],[-13,0,16],4,'court'),
  side([24,29,31,23,18,21,25,27,21],[-17,6,18],6,'moss',[(-10,-4)])],
 # Marina: low harbour arms, taller customs house and twin dock passages.
 [side([14,13,12,13,12,13,12,13,14],[-18,18],3,'quay'),
  side([14,15,17,13,16,21,19,16,17],[-15,-5,8],4,'quay'),
  side([17,20,15,18,25,18,15,20,17],[-15,0,15],5,'court'),
  side([17,21,19,17,15,14,19,14,14],[-11,2,16],4,'quay')]
]

def point(side,u,d,z):
    # Fan the strata out toward the corners. Shared corner positions are exact.
    x=u if d==0 else u/26*(26+d)
    y=-26-d
    return ((x,y,z),(-y,x,z),(-x,-y,z),(y,-x,z))[side]

def crest(s,u):
    k=min(7,int((u+26)/6.5))
    t=(u+26)/6.5-k
    return (1-t)*s.crest[k]+t*s.crest[k+1]

def elevation(builder,side,levels):
    s=drawings[builder.c.index][side]
    natural=s.finish in ('rock','moss')
    base={'rock':9,'moss':10,'court':0,'arcade':0,'vault':10,'store':0,'quay':0}[s.finish]
    crown={'rock':7,'moss':8,'court':3,'arcade':4,'vault':15,'store':5,'quay':4}[s.finish]
    emit=builder.emit
    def p(u,d,z):
        # Keep the entrance seam, floors and outer shell locked. Vary the
        # cross sections of subterranean spaces behind that seam.
        if natural and d==int(d) and 1<=d<=8 and z in (1,3.8,4.5,6,8.8,9.5):
            wave=.5+.5*sin(u*1.82+side)*cos(d*1.65)
            if z in (3.8,4.5,8.8,9.5):z-=.16+.68*wave
            u+=.18*sin(d*2.1+z*.32)
            d+=.13*cos(u*1.7+z*.4)
        return point(side,u,d,z)
    # Draw occupied air first. Only its boundary becomes geometry.
    rooms=set()
    for door in s.doors:
        for u in range(door-1,door+1):
            for d in range(3):rooms.add((u,d))
        for u in range(door-3,door+3):
            for d in range(2,s.depth+1):rooms.add((u,d))
    if s.doors:
        for u in range(min(s.doors),max(s.doors)+1):
            for d in (2,3):rooms.add((u,d))
    # A blind turn off the main passage conceals a side chamber.
    if len(s.doors)>1:
        u=s.doors[0] if s.depth==6 else (s.doors[0]+s.doors[1])//2
        for i in range(u-1,u+1):
            for j in range(3,7):rooms.add((i,j))
        for i in range(u-2,u+3):
            for j in range(7,8):rooms.add((i,j))
    for u,d in sorted(rooms):
        ring=((u,d),(u,d+1),(u+1,d+1),(u+1,d))
        emit([p(a,b,0) for a,b in ring],8 if natural else (15 if d>5 else 1))
        emit([p(a,b,4.5) for a,b in reversed(ring)],10 if natural else 16)
        for j,(du,dd) in enumerate(((-1,0),(0,1),(1,0),(0,-1))):
            if (u+du,d+dd) in rooms or d+dd<0:continue
            a,b=ring[j],ring[(j+1)%4]
            for k in range(3):
                lo,hi=levels[k:k+2]
                tile=base if natural else (17,18 if d>=5 else base,2)[k]
                emit([p(*b,lo),p(*a,lo),p(*a,hi),p(*b,hi)],tile)
    starts=builder.east if side==1 else builder.west if side==3 else ()
    doors=[v+1 if side==1 else -v-1 for v in starts]
    gallery=set()
    if doors:
        for center in doors:
            for u in range(center-1,center+1):
                for d in (0,1):gallery.add((u,d))
            for u in range(center-3,center+3):
                for d in range(2,6):gallery.add((u,d))
        for u in range(min(doors),max(doors)+1):
            for d in (3,4):gallery.add((u,d))
    for u,d in sorted(gallery):
        loop=((u,d),(u,d+1),(u+1,d+1),(u+1,d))
        emit([p(i,j,5) for i,j in loop],16 if d<5 else 20)
        emit([p(i,j,9.5) for i,j in reversed(loop)],base)
        for j,(du,dd) in enumerate(((-1,0),(0,1),(1,0),(0,-1))):
            if (u+du,d+dd) in gallery or d+dd<0:continue
            a,b=loop[j],loop[(j+1)%4]
            for k in range(4,7):
                lo,hi=levels[k:k+2]
                t=base if natural else (17,24+builder.c.index if d==5 else base,2)[k-4]
                emit([p(*b,lo),p(*a,lo),p(*a,hi),p(*b,hi)],t)
    def profile(u):
        h=crest(s,u)
        # Break up the cliff line without separating adjoining elevations.
        fade=min(1,(26-abs(u))/3)
        if natural:h+=fade*(.75*sin(1.37*u)+.4*cos(u*.7))
        lip=.65*fade if natural else .22*fade
        return [(0,10),(.52,10+(h-10)*.23),(.52-lip,10+(h-10)*.32),
                (1.3,h-.8),(1.3-lip,h-.28),(1.3-lip,h),
                (4,h+.2),(7,h-.4),(9,h-1),(9,h*.55),(9,0),(9,-4),(6,-4),(3,-4),(0,-4)]
    def crown_patch(start):
        # The outer rim is an six-edge loop, shared with the terrace.
        coords=[(start+i,4) for i in (2,1,0)]+[(start+i,7) for i in (0,1,2)]
        rim=[p(u,d,profile(u)[6 if d==4 else 7][1]) for u,d in coords]
        rise=max(v[2] for v in rim)
        if natural:
            rows=[(.9,1.35,base),(3,1.2,base),(4,.9,8),(7,.18,23),
                  (8,1.4,11),(9,.45,11)]
        elif s.finish=='quay':
            rows=[(1,1.23,0),(4,1.05,4),(7,.8,0),(8,1.05,14),(10,.78,3),(12,.12,4)]
        elif s.finish=='vault':
            rows=[(1,1.24,10),(2,1.25,2),(8,.65,10),(9,.66,14),(12,.05,15)]
        elif s.finish=='store':
            rows=[(1,1.15,17),(6,1.15,0),(7,1.2,2),(10,.25,4)]
        else:
            rows=[(1,1.15,0),(4,.85,0),(5,1.18,2),(5.4,1.23,14),(7,.89,crown),(8.5,.14,14)]
        for h,r,t in rows:
            ring=[p(start+1+r*i,5.5+r*j,rise+h) for i,j in
                  ((.86,-.8),(0,-1),(-.86,-.8),(-.86,.8),(0,1),(.86,.8))]
            for i in range(6):emit([rim[i-1],rim[i],ring[i],ring[i-1]],t)
            rim=ring
        for i in range(6):emit([rim[i-1],rim[i],p(start+1,5.5,rise+h)],t)
    cuts=set()
    for start in skyline[builder.c.index][side]:
        crown_patch(start)
        cuts.update((start,start+1))
    for u in range(-26,26):
        falls=any(i<=u<j for i,j in s.falls)
        jamb=any(u in (a-2,a+1) for a in s.doors)
        for k in range(8):
            if 3<=k<7 and (u,0) in gallery:continue
            if k<3 and (u,0) in rooms:continue
            if side==2 and (-u-1,25,k) in builder.solid:continue
            z,Z=levels[k:k+2]
            tile=base
            if falls:tile=13
            elif jamb:tile=(17,3,14,2,17,3,14,2)[k]
            elif not natural:
                tile=(17,base,2,14,17,18 if u%6 in (1,2) else base,2,17)[k]
            quad=[p(u+1,0,z),p(u,0,z),p(u,0,Z),p(u+1,0,Z)]
            if tile==18 and not natural:
                builder.panel(quad,24+builder.c.index if u%2 else 21)
            else:emit(quad,tile)
        A,B=profile(u),profile(u+1)
        for i,tile in enumerate([base,17,base,2,14,crown,crown,base,base,base,base,10,10,10]):
            if i==6 and u in cuts:continue
            if natural and i<5:tile=base if i!=4 else crown
            if falls and i<7:tile=13 if i<5 else 12
            # Repeat the material along tall strata. Both bays split the
            # common edge at precisely the same section parameters.
            count={2:4,8:3,9:3}.get(i,1)
            def station(points,k):
                if k==0:return points[i]
                if k==count:return points[i+1]
                return tuple(a+(b-a)*k/count for a,b in zip(points[i],points[i+1]))
            for k in range(count):
                emit([p(u+1,*station(B,k)),p(u,*station(A,k)),
                      p(u,*station(A,k+1)),p(u+1,*station(B,k+1))],tile)
