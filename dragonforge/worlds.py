"""Location-specific construction passes for the fourteen ANU environments."""
import numpy as np
from .sectors import (Quarry,AIR,GRASS,STONE,LIME,ROCK,WATER,DARK,WOOD,
                      GOLD,BAND,GLASS,ROOF,grow)

names=['Mall','Swamp Tomb','Crypts','Valley','Hotel Gardens','Silos',
       'Jungle Waterfalls','Marina','Lotus Baths','Sun Dial Heights',
       'Papyrus Delta','Copper Kilns','Ibis Observatory','Moonlit Aqueduct']

def mall(q):
    # Double-height shopping street with a transverse food court, two storeys
    # of independently entered tenancies and a continuous balcony.
    w,d=13+q.a,18+q.b
    cross=q.r.randint(-6,6)
    body=q.rect(0,0,w,d)|q.rect(0,cross,w+8,6)
    q.floor(body,0,LIME)
    q.fill(body,0,13,STONE)
    q.fill(q.rect(0,0,w-1,d-1)|q.rect(0,cross,w+7,5),0,12,AIR)
    q.fill(body,12,13,3)
    q.block(0,0,5,d-2,12,13,15)
    q.block(0,0,4,d-3,12,13,3)
    q.fill(body&~q.rect(0,0,6,d-5),5,6,LIME)
    for sign in (-1,1):
        q.block(sign*11,0,0,d-1,0,11,GLASS)
        for y in range(-d+4,d-1,6):
            q.block(sign*(w+10)//2,y-3,(w-11)//2,0,0,12,STONE)
            for z in (0,6):q.block(sign*11,y,0,1,z,z+4,AIR)
        q.block(sign*11,cross,0,3,0,5,AIR)
        q.block(sign*(w+4),cross,1,3,0,1,WOOD)
        for y in range(-d+6,d-5,6):q.col(sign*7,y,5)
        # Recess stairs into each balcony, opposite approaches.
        q.block(sign*9,sign*5,1,3,5,6,AIR)
        q.stairs(sign*9,sign*2,0,sign,6)
    q.pool(q.oval(0,cross,4,3))
    q.col(0,cross,4,0,13)
    q.fill(q.oval(0,cross,2),3,4,3)
    q.block(0,-cross,7,1,5,6,BAND)
    q.portal(0,-d)
    q.floor(q.rect(0,-d-3,5,2),0,LIME)
    q.entry=(0,-d+2,0)
    q.goal=(0,d-2,6)

def swamp(q):
    s=q.h
    lake=q.oval(0,-10,19+q.a,13+q.b)|q.oval(-16*s,-3,10,8)
    neck=q.path([(0,-9),(s*8,-1),(0,10)],5)
    q.cliffs(lake|neck,depth=5,height=12)
    q.pool(lake&~q.oval(0,-20,6,5))
    for x,y,r in [(-10,-8,4),(7,-12,3),(-16*s,-2,5),(2,-5,2)]:
        q.fill(q.oval(x,y,r),-1,1,GRASS)
    q.fill(q.path([(0,-19),(-10,-8),(0,0),(0,9)],1),0,1,WOOD)
    q.hall(0,21,13,12,-4,15,DARK,9)
    q.block(0,21,12,11,-4,10,AIR)
    q.block(0,9,2,4,-4,6,AIR)
    for j in range(5):q.block(0,6+j,2,0,-4,1-j,STONE)
    # Toad guardian: paired haunches, brow, eyes and a walk-through mouth.
    for sign in (-1,1):
        q.fill(q.oval(sign*5,20,3,5),-4,2,8)
        q.fill(q.oval(sign*3,19,2),3,7,7)
        q.block(sign*3,17,0,0,5,6,21)
    q.fill(q.oval(0,21,6,4),-4,5,8)
    q.block(0,21,1,5,-4,0,AIR)
    q.block(0,17,3,0,0,1,GOLD)
    q.passage([(s*10,26),(s*20,26),(s*20,15)],1,-4)
    q.portal(s*13,26,1,-4)
    q.entry=(0,-20,1)
    q.goal=(0,29,-4)

def crypts(q):
    # Burial vaults carved out of a continuous massif. Side crypts are
    # reconnected selectively behind the niches.
    d=21+q.b
    q.floor(q.rect(0,0,19,d),10,DARK)
    q.block(0,0,2,d,0,6,AIR)
    q.block(0,0,3,d-1,6,7,BAND)
    for j,y in enumerate(range(-d+5,d-3,9)):
        for sign in (-1,1):
            h=q.r.randint(5,9)
            q.block(10*sign,y,6,3,0,h,AIR)
            q.block(3*sign,y,1,1,0,4,AIR)
            q.block(11*sign,y,2,0,0,2,STONE)
            q.block(11*sign,y,2,0,2,3,22)
            for k in (-2,2):q.col(6*sign,y+k,h)
            if j and (sign==q.h or q.r.random()<.45):
                q.block(15*sign,y-4,1,5,0,3,AIR)
    q.block(0,d-3,5,2,0,8,AIR)
    q.portal(0,-d)
    q.floor(q.rect(0,-d-3,5,2),0,LIME)
    q.entry=(0,-d+2,0)
    q.goal=(0,d-3,0)

def valley(q):
    s=q.h
    pts=[(-15*s,-27),(-18*s,-13),(s*q.a,-4),(14*s,8),(8*s,24)]
    shape=q.path(pts,7+q.a)|q.oval(0,0,22,14)
    q.cliffs(shape,depth=6,height=13)
    stream=q.path([(x+4*s,y) for x,y in pts],2)
    q.pool(stream&shape)
    for k in range(10):
        x,y=q.r.randint(-16,16),q.r.randint(-10,10)
        r=q.r.randint(2,5)
        h=q.r.randint(2,9)
        q.fill(q.oval(x,y,r),0,h,ROCK)
        q.fill(q.oval(x,y,r),h,h+1,GRASS)
    q.fill(q.path(pts,2),0,6,AIR)
    q.stairs(8*s,17,0,1,7,width=2)
    q.block(8*s,25,4,2,0,7,STONE)
    q.pavilion(8*s,25,3,7)
    q.entry=(*pts[0],0)
    q.goal=(8*s,25,7)

def hotel(q):
    w=17+q.a
    d=16+q.b
    grounds=q.rect(0,-4,w+2,d)|q.oval(-q.h*w,-7,12,10)
    q.cliffs(grounds,depth=3,height=5)
    q.pool(q.path([(-w+2,-10),(q.h*6,-7),(w-2,-12)],2))
    q.block(0,-8,1,5,0,1,WOOD)
    q.pavilion(-q.h*w,-7,4)
    for j in range(5):
        q.block(q.h*(6+2*j),-2+(j%2)*3,0,3,0,3,8)
    # Reception and guest corridors wrap the court. Rooms open onto a
    # balcony, and a double stair rises beside the open lobby.
    y=d-2
    q.hall(0,y,w,6,0,12)
    q.block(0,y,w-1,5,5,6,LIME)
    q.block(0,y,5,4,5,6,AIR)
    q.portal(0,y-6)
    q.block(0,y+2,2,0,0,2,WOOD)
    for sign in (-1,1):
        q.stairs(sign*4,y-4,0,1,6)
        q.block(sign*(w-2),y,1,5,1,11,GLASS)
        for j in range(6,w-2,4):
            q.block(sign*j,y+3,0,2,0,11,STONE)
            q.block(sign*(j+1),y-6,0,0,2,4,GLASS)
            q.block(sign*(j+1),y-6,0,0,7,10,GLASS)
        q.tower(sign*w,y-5,2,18)
    q.block(0,y-8,9,1,5,6,BAND)
    for x in (-8,-3,3,8):q.col(x,y-9,5)
    for x in (-4,4):q.portal(x,y-6,0,6)
    # A side conservatory on a different wing per seed.
    q.hall(-q.h*(w-5),y-10,4,4,0,8,STONE,3)
    q.portal(-q.h*(w-5),y-14)
    q.portal(-q.h*(w-5),y-6)
    q.entry=(0,-d-1,0)
    q.goal=(0,y-8,6)

def silos(q):
    # Hollow grain bins, internal ring walks and a loading gantry.
    n=q.r.randint(2,4)
    centres=[(j*13-(n-1)*6,sign*9) for j in range(n) for sign in (-1,1)]
    q.floor(q.rect(0,0,n*7,17),0,DARK)
    for x,y in centres:
        h=q.r.randint(10,18)
        q.rounds.append((x,y,5,0,h))
        q.fill(q.oval(x,y,5),0,h,0)
        q.fill(q.oval(x,y,4),0,h,AIR)
        q.dome(x,y,5,h,4)
        q.fill(q.oval(x,y,5)&~q.oval(x,y,3),6,7,BAND)
        q.block(x,4 if y>0 else -4,1,1,0,5,AIR)
        q.block(x,y,1,1,0,4,5)
    q.block(0,0,n*6,1,6,7,5)
    for x,y in centres[::2]:q.col(x,0,6,0,DARK)
    q.block(0,-2,1,1,6,7,WOOD)
    q.block(0,-10,1,7,0,19,AIR)
    q.stairs(0,-9,0,1,7,t=WOOD)
    q.entry=(0,-15,0)
    q.goal=(n*6-1,0,7)

def jungle(q):
    s=q.h
    p=[(0,-22),(-12*s,-10),(6*s,0),(-5*s,12),(0,25)]
    q.cliffs(q.path(p,11+q.a)|q.oval(0,0,22,16),depth=5,height=14)
    q.pool(q.path(p,4))
    for j in range(3):
        y=7+6*j
        q.block(0,y,7,2,0,4+j*4,ROCK)
        q.block(0,y-2,2,0,0,4+j*4,13)
        q.block(0,y,2,2,4+j*4,5+j*4,WATER)
    q.block(0,14,1,10,0,3,AIR)
    for sign in (-1,1):
        for j in range(5):
            x=sign*q.r.randint(10,16)
            y=q.r.randint(-13,3)
            q.col(x,y,7,0,23)
            q.fill(q.oval(x,y,2),6,8,8)
    q.block(0,-4,13,1,0,1,WOOD)
    q.entry=(0,-22,0)
    q.goal=(0,25,0)

def marina(q):
    s=q.h
    q.floor(q.oval(0,0,29,21+q.a),0,WATER)
    q.floor(q.rect(0,15,28,6)|q.rect(22*s,0,5,18),1,STONE)
    for x in range(-19,20,6+q.a):
        length=q.r.randint(10,23)
        q.block(x,9-length//2,1,length//2,0,1,WOOD)
        for k in (-1,1):q.col(x+k,9-length,2,0,23)
    for x in (-18,-4,10):
        q.hall(x,16,5,4,1,7,0,4)
        q.portal(x,12,0,1)
    q.tower(22*s,-10,3,16,DARK,4)
    q.block(0,8,20,1,0,1,WOOD)
    q.entry=(0,8,1)
    q.goal=(-18,16,1)

def baths(q):
    # Pools share a sunken floor under a vaulted hypostyle hall.
    w=16+q.a
    d=20+q.b
    q.hall(0,0,w,d,0,11,0,3)
    q.portal(0,-d)
    q.portal(0,d)
    for sign in (-1,1):
        for y in (-11,0,11):
            q.pool(q.oval(sign*8,y,5,4))
            q.col(sign*8,y,3,0,13)
            q.fill(q.oval(sign*8,y,2),3,4,3)
        q.arcade(sign*2,-16,8,0,h=10)
    q.block(0,0,2,2,11,12,AIR)
    q.dome(0,0,5,12,15)
    q.block(0,0,1,1,12,16,AIR)
    q.passage([(w-2,-13),(w+8,-13),(w+8,12),(w-2,12)])
    q.portal(w,12,1)
    q.portal(w,-13,1)
    q.entry=(0,-d+1,0)
    q.goal=(0,d-1,0)

def sundial(q):
    # Concentric climbing terraces and a triangular gnomon.
    r=23+q.a
    q.floor(q.oval(0,0,r),0,ROCK)
    for j in range(1,9):
        q.rounds.append((0,0,r-2*j,j-1,j))
        q.fill(q.oval(0,0,r-2*j),j-1,j,STONE if j%2 else LIME)
    for j in range(12):
        a=j*np.pi/6
        x,y=round((r-2)*np.cos(a)),round((r-2)*np.sin(a))
        if j!=9:q.tower(x,y,1,5+j%4,DARK,14)
    for j in range(8):q.block(0,j-3,0,0,8,19-j,DARK)
    q.block(0,-r,3,4,-7,0,LIME)
    q.entry=(0,-r-2,0)
    q.goal=(4,0,8)

def delta(q):
    # A braided river with reed islands and two ferry crossings.
    s=q.h
    delta=q.oval(0,0,23+q.a,26)|q.oval(18*s,15,15,11)
    q.floor(delta,0,WATER)
    for _ in range(21):
        x,y=q.r.randint(-19,19),q.r.randint(-21,21)
        island=q.oval(x,y,q.r.randint(2,6),q.r.randint(3,8))&delta
        q.fill(island,0,1,GRASS)
        for k in (-1,0,1):
            if island[x+k+52,y+52]:q.block(x+k,y,0,0,1,q.r.randint(3,7),8)
    pts=[(0,-20),(-12*s,-9),(6*s,1),(18*s,15)]
    q.fill(q.path(pts,1),0,1,WOOD)
    q.fill(q.path(pts,1),1,6,AIR)
    q.floor(q.oval(18*s,15,6),1,LIME)
    q.pavilion(18*s,15,4,1)
    q.entry=(0,-20,1)
    q.goal=(18*s,15,1)

def kilns(q):
    q.floor(q.rect(0,0,21,20),0,DARK)
    for sign in (-1,1):
        for y in (-11,1,13):
            x=sign*q.r.randint(9,14)
            h=q.r.randint(7,12)
            for r,z,k in [(5,0,h),(4,h,h+2),(3,h+2,h+3),(2,h+3,h+9)]:
                q.rounds.append((x,y,r,z,k))
                q.fill(q.oval(x,y,r),z,k,4)
                q.fill(q.oval(x,y,r-1),z,k,AIR)
                q.fill(q.oval(x,y,r)&~q.oval(x,y,r-1),k-1,k,BAND)
            q.block(x-sign*4,y,2,1,0,4,AIR)
            q.block(x,y,1,1,0,1,14)
    q.arcade(-16,20,8,1,h=8,t=10)
    q.block(0,16,5,1,7,8,5)
    q.stairs(0,7,0,1,8)
    q.entry=(0,-18,0)
    q.goal=(0,16,8)

def observatory(q):
    # Long approach, elevated rotunda, split viewing balconies and slit dome.
    r=10+q.a
    q.floor(q.path([(0,-29),(0,5)],4),0,ROCK)
    q.rounds.append((0,6,r,6,16))
    q.floor(q.oval(0,6,r+3),6,STONE)
    q.fill(q.oval(0,6,r)&~q.oval(0,6,r-1),6,16,DARK)
    q.dome(0,6,r,16,3)
    for j in range(r-1):
        q.fill(q.oval(0,6,max(1,((r-1)**2-j*j)**.5)),16+j,17+j,AIR)
    q.block(0,6,1,r,16,31,AIR)
    q.block(0,6-r,1,1,6,12,AIR)
    q.stairs(0,6-r-9,0,1,6,width=2)
    q.col(0,6,5,6,17)
    for j in range(6):q.block(j-2,6,0,0,10+j,12+j,14)
    for sign in (-1,1):
        q.floor(q.oval(sign*(r+9),6,7),6,ROCK)
        q.block(sign*r,6,1,1,6,11,AIR)
        q.pavilion(sign*(r+9),6,4,6)
    q.entry=(0,-28,0)
    q.goal=(q.h*(r+9),6,6)

def aqueduct(q):
    s=q.h
    q.cliffs(q.path([(-28,-7),(0,0),(28,8)],9)|q.oval(0,0,15,18),height=7)
    q.pool(q.path([(-26,-6),(0,0),(26,7)],3))
    q.floor(q.rect(0,0,25,3),0,ROCK)
    q.block(0,0,25,3,0,18,AIR)
    for y in (-2,2):q.arcade(-24,y,12,1,h=9,t=0)
    q.block(0,0,24,1,9,10,WATER)
    q.block(0,0,24,0,10,11,LIME)
    q.block(-18*s,0,5,1,9,11,AIR)
    q.stairs(-22*s,0,s,0,10)
    q.block(-12*s,0,0,0,10,11,LIME)
    q.entry=(-23*s,0,0)
    q.goal=(22*s,0,11)

drawings=(mall,swamp,crypts,valley,hotel,silos,jungle,marina,baths,sundial,
          delta,kilns,observatory,aqueduct)

def generate(c):
    q=Quarry(c)
    drawings[c.index](q)
    extensions(q)
    from .sectors import underpass
    original=q.vol.copy()
    q.secret=underpass(q)
    try:
        q.finish()
    except ValueError:
        if not q.secret:raise
        q.vol=original
        q.secret=False
        q.finish()
    return q

def extensions(q):
    """Secondary routes cut back through the first construction pass."""
    i,s,a,b=q.c.index,q.h,q.a,q.b
    r=q.r
    if i==0:
        # Skylit arcade, with an offset department store and rear loading link.
        w,d=13+a,18+b
        q.block(0,0,6,d-3,12,13,AIR)
        for j in range(7):
            q.block(0,0,6-j,d-3,12+j,13+j,3 if j%2 else 15)
            if j<6:q.block(0,0,5-j,d-4,12+j,13+j,AIR)
        x=s*(w+13)
        y=-d+3 if q.r.random()<.5 else d-3
        q.hall(x,y,8,7,0,8,0,4)
        q.block(x,y,3,1,0,2,WOOD)
        q.passage([(x-6*s,y),(s*(w-2),y)],2)
        if b%2:q.passage([(x,y),(x,0),(s*(w-1),0)])
    elif i==1:
        # Cut a way behind the brow leading out to a flooded stone quay.
        q.block(-s*12,26,3,1,-4,0,AIR)
        q.passage([(-s*12,26),(-s*(22+a),26),(-s*(22+a),35)],1,-4)
        q.floor(q.oval(-s*(22+a),36,8,7),-4,STONE)
        q.pool(q.oval(-s*(22+a),38,5,3),-4)
        q.pavilion(-s*(22+a),39,3,-4)
        for j in range(4):
            q.block(0,21,12-2*j,11-2*j,11+j,12+j,10 if j%2 else 17)
        for x in (-9,9):q.tower(x,10,2,14,10,14)
    elif i==2:
        # Open cuts expose the burial chambers. An outer stair court
        # leads into the central avenue below the ridge.
        d=21+b
        for y in range(-d+5,d-3,9):
            q.block(s*10,y,4,2,4,11,AIR)
            if r.random()<.55:q.block(-s*10,y,2,1,4,11,AIR)
        q.block(0,0,1,d-2,7,11,AIR)
        q.floor(q.oval(0,-d-8,12,10),0,LIME)
        for x in (-5,5):q.tower(x,-d-6,2,11,DARK,14)
        q.entry=(0,-d-10,0)
        q.passage([(s*14,3),(s*28,3),(s*28,-d+5),(s*14,-d+5)],1)
    elif i in (3,6):
        # A blind canyon beyond the rock face with a narrow return cleft.
        x=s*(34+r.randrange(4))
        Y=10 if i==3 else -8
        q.cliffs(q.oval(x,Y,7,9),depth=3,height=8)
        q.passage([(s*14,Y),(s*26,Y),(x,Y)],1)
        q.fill(q.path([(s*14,Y),(0,Y)],1),0,4,AIR)
        q.floor(q.path([(s*14,Y),(0,Y)],1),0,ROCK)
        q.pool(q.oval(x,Y+3,4,4))
        if i==6:
            for k in (-1,1):q.tower(x+k*4,Y-3,1,6,8,7)
        else:q.pavilion(x,Y-4)
    elif i==4:
        # Guest wing above a covered hedge walk and a service tunnel to
        # a sunken courtyard. Tall corner turrets cap the pitched roof.
        w,d=17+a,16+b
        y=d-2
        q.hips.append((0,y,w,6,13))
        for j in range(1,6):
            q.block(0,y,w-j,6-j,12+j,13+j,ROOF if j<5 else 17)
        q.hall(s*(w+4),y-7,4,10,0,9,STONE,4)
        for v in range(y-14,y+3,4):q.block(s*(w+8),v,0,1,3,6,GLASS)
        q.block(s*w,y,1,1,0,4,AIR)
        q.portal(s*(w+4),y-17)
        q.passage([(s*(w+4),y-16),(s*(w+4),-14),(s*10,-14)],1)
        for sign in (-1,1):
            q.tower(sign*(w-2),y+5,3,20,0,3)
        q.block(0,y-6,2,0,0,5,AIR)
    elif i==5:
        q.floor(q.rect(-s*8,-23,14,7),0,LIME)
        q.hall(-s*14,-24,7,5,0,9,0,4)
        q.portal(-s*7,-24,1)
        q.arcade(-s*4,-26,3,0,h=6)
        q.passage([(-s*14,-24),(-s*27,-24),(-s*27,0),(-s*12,0)])
    elif i==7:
        # Warehouse backstreets climb into the harbour gate.
        q.floor(q.rect(0,26,27,6),1,LIME)
        q.arcade(-24,23,12,1,1,6)
        for x in (-18,-4,10):
            q.portal(x,20,0,1)
            q.hips.append((x,16,5,4,9))
            for j in range(1,4):q.block(x,16,5,4-j,8+j,9+j,4)
        q.tower(-s*20,28,3,12,0,3)
        q.floor(q.path([(0,27),(s*12,37)],3),1,LIME)
        q.pavilion(s*12,37,4,1)
    elif i==8:
        w,d=16+a,20+b
        for y in (-11,11):
            q.block(0,y,10,3,11,13,AIR)
            for x in (-8,8):q.arcade(x,y-4,2,0,11,3)
        q.floor(q.oval(-s*(w+8),0,9,14),0,STONE)
        q.portal(-s*w,0,1)
        q.pool(q.oval(-s*(w+9),0,5,9))
        q.block(-s*(w+9),0,5,0,0,1,WOOD)
    elif i==9:
        # Passage bored directly through the dial's lower terraces.
        radius=23+a
        q.block(0,0,radius,1,0,4,AIR)
        for sign in (-1,1):
            x=sign*(radius+8)
            q.floor(q.oval(x,0,9,8),0,LIME)
            if sign==s:q.arcade(x,-6,3,0,h=7)
            else:q.pool(q.oval(x,0,5,4))
    elif i==10:
        x=-s*(27+a)
        q.floor(q.oval(x,-8,12,10),0,GRASS)
        q.hall(x,-8,6,5,0,7,WOOD,7)
        q.portal(x+s*6,-8,1)
        q.fill(q.path([(x+s*7,-8),(-s*12,-9)],1),0,1,WOOD)
        q.arcade(x-4,-15,2,1,h=4,t=WOOD)
    elif i==11:
        q.hall(s*30,0,8,15,0,9,10,4)
        q.passage([(s*18,-6),(s*30,-6),(s*30,8),(s*18,8)])
        q.block(s*30,0,2,12,0,7,AIR)
        for y in (-9,0,9):q.tower(s*35,y,2,16,DARK,4)
    elif i==12:
        for j in range(2+b//2):
            x=(-1)**j*s*(11+2*j)
            y=-22+5*j
            q.floor(q.path([(0,y),(x,y)],2),0,STONE)
            q.floor(q.oval(x,y,5),0,LIME)
            if j%2:q.pavilion(x,y)
            else:q.tower(x,y,2,7,10,3)
    elif i==13:
        q.floor(q.oval(s*31,0,10,11),11,LIME)
        q.pavilion(s*32,0,5,11)
        q.pool(q.oval(s*33,0,4,4),11)
        q.block(s*23,0,1,1,10,11,LIME)
        q.goal=(s*30,0,11)
