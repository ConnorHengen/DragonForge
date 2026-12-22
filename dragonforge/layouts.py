"""Eight independent architectural programs. No default floor plan."""
from math import sin,cos,hypot,pi
from .perimeter import Plan,cells,smooth

names=['Mall','Swamp Caves','Crypts','Valley','Hotel Gardens','Silos','Jungle Waterfalls','Marina']

def mall(p):
    # Alternating skylit cross streets. The loading dock runs underneath
    # the last street. Party walls between courts force travel past shops.
    n=p.roll(2,3)
    lengths=[p.roll(15,20) for _ in range(n)]
    W=sum(lengths)+14
    H=p.roll(36,43)
    p.site(W,H,16,0,8)
    north=p.roll(6,10)
    x=6
    for i,length in enumerate(lengths):
        x2=x+length
        y=north if i%2==0 else 4
        end=H-p.roll(4,8)
        mid=(x+x2)//2
        p.shell((x,y,x2,end),0,3)
        p.cut((mid-1,y,mid+2,y+1))
        p.cut((mid-1,end-1,mid+1,end))
        p.skylight((x+4,y+4,x2-4,end-4),1,p.roll(4,9),p.pick([3,4,6]))
        p.paint((mid-1,y,mid+1,end),20)
        # Differently sized tenancies with genuine openings off both sides.
        for a in (x+3,x2-4):
            p.wall((a,y+1,a+1,end-1),p.pick([0,21,5]))
            v=y+1
            while v+4<end-1:
                depth=p.roll(4,6)
                p.cut((a,v+1,a+1,v+3))
                p.furniture[a+(-2 if a<mid else 2),v+1,0]=5
                v+=depth
                if v<end-2:p.wall((x+1 if a<mid else a,v,a+1 if a<mid else x2-1,v+1),0)
        if i:
            lane=p.roll(north+3,H-12)
            p.cut((x-4,lane,x+4,lane+3))
            p.paint((x-4,lane,x+4,lane+3),6)
        p.feature(mid,y+2,'spire',0,1)
        x=x2
    # Loading dock under a shopping street. The service ramp enters
    # beneath the gallery through a slab slot, with a vault on either side.
    dock=3
    p.cut((1,3,dock+7,21),-1)
    p.paint((dock-3,3,dock+7,21),5,-1)
    p.wall((dock-1,5,dock,17),0,-1)
    p.cut((dock-1,p.roll(8,13),dock,15),-1)
    p.ramp(dock,5,-1)
    p.route([(4,3),(W-6,3),(W-6,H-4),(5,H-4)],3)
    p.slab((W-8,5,W-2,22),5)
    p.ramp(W-6,6)
    p.feature(W//2,3,'fountain',1)
    p.grove([(3,8),(3,H-9),(W-4,H-6)])
    p.bend=lambda x,y:(x,y+2.2*sin(x*.15))
    p.grade=lambda x,y:3*smooth((y-8)/17)

def swamp(p):
    # A wall-to-wall rock divide with one low, winding tomb entrance.
    W=p.roll(41,48); H=p.roll(56,65)
    p.site(W,H,8,10,16,6)
    neck=p.roll(19,26); mouth=p.roll(11,W-12)
    p.block((1,neck,W-1,neck+8),0,4,10)
    turn=p.pick([-5,5])
    p.cut((mouth-1,neck,mouth+2,neck+5))
    p.cut((min(mouth,mouth+turn)-1,neck+3,max(mouth,mouth+turn)+2,neck+5))
    p.cut((mouth+turn-1,neck+3,mouth+turn+2,neck+8))
    p.paint((1,1,W-1,neck),12)
    p.route([(W//2,2),(p.roll(6,13),7),(W-p.roll(6,13),13),(mouth,neck)],3,8)
    p.grove([(6,7),(W-6,6),(10,15),(W-8,16),(W//2,10)])
    cy=H-15;cx=p.roll(16,W-16)
    # Walk beneath the jaw to reach the rear shrine, flank it for crypts.
    p.block((cx-6,cy-5,cx+7,cy+6),0,2,10)
    p.cut((cx-1,cy-5,cx+2,cy+6))
    p.paint((cx-1,cy-6,cx+2,H-2),15)
    p.feature(cx,cy,'toad',4,1)
    for side in (0,1):
        a,b=(2,cx-8) if not side else (cx+9,W-2)
        y=neck+10+p.roll(0,3)
        p.shell((a,y,b,H-3),10,8)
        door=a if side else b-1
        p.cut((door,cy-1,door+1,cy+1))
        p.wall((a+1,cy+3,b-1,cy+4),15)
        gap=p.pick([a+1,b-3]);p.cut((gap,cy+3,gap+2,cy+4))
        p.feature((a+b)//2,y+2,'shrine',1,1)
    p.feature(cx,H-5,'shrine')
    # Side sanctuaries open onto branching, covered passages.
    for sign in (-1,1):
        if p.pick([0,1]):
            xx=5 if sign<0 else W-8
            p.cut((xx,neck,xx+2,neck+5))
            p.cut((xx-2,neck+3,xx+4,neck+6))
    for j in range(3):
        xx=p.roll(9,W-9)
        p.pond(xx,neck-5,3,3,8)
        p.feature(xx,neck-5,'reed',0)
    p.cliffs=[(4,13,6,8),(W-4,10,6,7)]
    p.grade=lambda x,y:-12*smooth((y-neck+3)/19)
    # A burial gallery in the western or eastern bank rejoins the marsh.
    side=p.pick([2,W-10])
    p.shell((side,4,side+8,neck-2),10,8)
    p.cut((side+3,4,side+5,5))
    p.cut((side+3,neck-3,side+5,neck-2))
    p.wall((side+2,8,side+6,9),22)
    p.bend=lambda x,y:(x+3*sin(.16*y),y+1.3*sin(.25*x))

def crypts(p):
    # Excavation begins with solid bedrock. A spanning tree is cut between
    # selected burial chambers. A second opening provides a return circuit.
    cols=p.roll(3,5); rows=p.roll(3,4)
    W=cols*11+5;H=rows*11+5
    p.site(W,H,15,10,12)
    p.block((1,1,W-1,H-1),0,2,10)
    centres={}
    for i in range(cols):
        for j in range(rows):
            x=7+11*i+p.roll(-1,1);y=7+11*j+p.roll(-1,1)
            centres[i,j]=(x,y)
            a=p.roll(3,4);b=p.roll(3,4)
            p.cut((x-a,y-b,x+a,y+b))
            p.paint((x-a,y-b,x+a,y+b),p.pick([10,15,16]))
            for u in (-2,1):p.furniture[x+u,y+2,0]=22
            if (i+j)%2==0:
                p.block((x-2,y-2,x+2,y+2),1,2,None)
                p.feature(x,y,'shrine')
            else:
                for u in (x-2,x+1):p.wall((u,y-1,u+1,y+1),22)
    start=(p.roll(0,cols-1),0)
    seen={start};queue=[start]
    def join(a,b):
        x,y=centres[a];u,v=centres[b]
        if x>u:x,u=u,x;y,v=v,y
        p.cut((x-1,y-1,u+1,y+1))
        p.cut((u-1,min(y,v)-1,u+1,max(y,v)+1))
    while queue:
        i,j=queue[-1]
        opts=[q for q in [(i-1,j),(i+1,j),(i,j-1),(i,j+1)] if q in centres and q not in seen]
        if not opts:queue.pop();continue
        q=p.pick(opts);join((i,j),q);seen.add(q);queue.append(q)
    for j in range(rows):
        i=p.roll(0,cols-2);join((i,j),(i+1,j))
    x,y=centres[start]
    p.cut((x-1,1,x+1,y))
    # Raised sepulchres mark the shafts on the exposed upper necropolis.
    for (i,j),(x,y) in centres.items():
        if (i+j)%2:
            p.feature(x,y,'spire',1,1)
            p.paint((x-3,y-3,x+3,y+3),15,1)
        else:
            for dx,dy in ((-3,-3),(-3,2),(2,2),(2,-3)):
                p.feature(x+dx,y+dy,'lotus',0,1)
        if p.r.random()<.65:
            p.paint((x-4,y-4,x+4,y-3),2,1)
    p.route([(x,1),(x,4)],2,1)
    p.grade=lambda x,y:-7*smooth(y/H)+1.6*sin(x*.19)
    p.bend=lambda x,y:(x+.9*sin(y*.18),y+1.1*cos(x*.16))

def valley(p):
    W=p.roll(38,45);H=p.roll(63,74)
    p.site(W,H,7,9,19,7)
    phase=p.r.random()*pi
    path=[]
    for j in range(3,H-2,4):
        path.append((int(W*.5+7*sin(j*.16+phase)),j))
    p.route(path,4)
    # Cliff villages occupy alternate banks. Each aqueduct crosses the
    # actual winding valley from a ramped abutment to the opposite ridge.
    start=p.pick([0,1])
    for i,y in enumerate(range(6,H-11,14)):
        west=(i+start)%2==0
        x=4 if west else W-12
        d=p.roll(6,9)
        p.shell((x,y,x+8,y+d),0,p.pick([4,3,16]))
        door=x+7 if west else x
        p.cut((door,y+2,door+1,y+4))
        p.feature(x+4,y+3,'lotus',1,1)
        p.cliffs.append((W-8 if west else 8,y+3,6,p.roll(7,13)))
    y=p.roll(18,H-20)
    p.slab((3,y,W-3,y+3),16)
    for x in range(13,W-11,5):p.wall((x,y+1,x+1,y+2),0)
    p.ramp(12,y-9)
    p.feature(W//2,H-6,'shrine')
    for u,v in path[1::2]:
        p.feature(u+p.pick([-4,4]),v,'tree')
    p.grade=lambda x,y:19*smooth(y/H)
    p.bend=lambda x,y:(x+6*sin(y*.13+phase),y)

def hotel(p):
    W=p.roll(49,57);H=p.roll(48,54)
    p.site(W,H,7,11,10)
    a=p.roll(5,9); b=H-6; right=W-p.roll(5,9)
    front=p.roll(24,27); mid=(a+right)//2
    storeys=p.roll(2,4)
    p.shell((a,front,right,b),0,1,-1)
    p.cut((a+1,front+1,right-1,b-1),-1)
    p.cut((mid-1,front,mid+1,front+1),-1)
    # Stagger guest suites around a full-height daylight court.
    for k in range(storeys):
        p.shell((a,front,right,b),0,6 if k==storeys-1 else 16,k)
        if k==0:p.cut((mid-2,front,mid+2,front+1))
        for x0,x1 in ((a+1,mid-5),(mid+5,right-1)):
            y=b-6
            p.wall((x0,y,x1,y+1),0,k)
            u=x0
            while u+3<x1:
                p.cut((u+1,y,u+3,y+1),k)
                p.cut((u+1,b-1,u+2,b),k)
                p.furniture[u+2,b-3,k]=6
                u+=p.roll(4,6)
                if u<x1:p.wall((u,y,u+1,b-1),0,k)
        if k<storeys-1:p.block((mid-4,front+4,mid+4,front+11),2*k+1,2*k+2,None)
    # A projecting entry loggia and two separate upper balconies.
    p.slab((mid-5,front-3,mid+5,front),1)
    for u in (mid-5,mid+4):p.wall((u,front-3,u+1,front-2),3)
    for k in range(1,storeys):
        p.cut((mid-1,front,mid+1,front+1),k)
        if k>1:p.slab((mid-3,front-2,mid+3,front),1,k)
    p.skylight((mid-4,front+4,mid+4,front+11),storeys,7,3)
    for k in range(-1,storeys-1):
        # Each return landing faces a different flight.
        p.ramp(a+3 if k%2 else right-5,front+2,k)
    p.feature(mid-6,b-4,'lotus',1,storeys)
    p.feature(mid+6,b-4,'lotus',1,storeys)
    # The well drops into a room beneath the orchard, linked to the cellar.
    wx=W-10;wy=11
    p.cut((wx-4,wy-4,wx+5,wy+5),-1)
    p.cut((wx-1,wy,wx+2,front-2),-1)
    p.cut((mid-1,front-4,wx+2,front-1),-1)
    p.cut((mid-1,front-4,mid+1,front+1),-1)
    p.block((wx-1,wy-1,wx+2,wy+2),-1,0,None)
    p.well=(wx,wy)
    p.paint((wx-2,wy-2,wx+3,wy+3),2)
    p.paint((wx-3,wy-3,wx+4,wy+4),20,-1)
    p.maze(4,5,p.roll(4,6),p.roll(4,5),11)
    p.route([(mid,2),(mid,front)],3)
    p.pond(mid+5,8,3,4);p.pond(W-9,19,5,3)
    p.feature(mid,17,'fountain')
    p.feature(mid-6,front+3,'spire',1,storeys)
    p.feature(mid+6,front+3,'spire',1,storeys)
    # Seed chooses a second basement annex and the side of its turn.
    hall=p.pick([a+2,right-8])
    p.cut((hall,front-6,hall+6,front+1),-1)
    p.wall((hall+2,front-5,hall+3,front-2),15,-1)
    for u in range(6,W-4,6):p.feature(u,3,'tree')
    p.grove([(mid-2,6),(mid+3,14),(W-5,6),(W-15,15),(5,22)])
    # Exchange the two garden wings independently of the guest-room block.
    # Reflect the buried approach as well as its entry shaft.
    if p.pick([True,False]):
        def mirror(i):return W-1-i
        for data in (p.solid,p.floor):
            items=[(key,data.pop(key)) for key in list(data)
                   if key[1]<(front if key[2]<0 else front-3)]
            for (x,y,k),v in items:data[mirror(x),y,k]=v
        p.props=[(mirror(x) if y<front-3 else x,y,t,r,k) for x,y,t,r,k in p.props]
        p.well=(mirror(wx),wy)
        p.cut((min(mid,W-mid)-1,front-2,max(mid,W-mid)+1,front),-1)
    p.grade=lambda x,y:2*smooth((y-20)/6)
    p.bend=lambda x,y:(x,y+.85*cos(x*.21))

def silos(p):
    n=p.roll(2,3);W=n*19+8;H=p.roll(44,51)
    p.site(W,H,8,9,9)
    # Square-to-round local coordinates also curve the gallery, stairless
    # internal ascent and doors. Empty eastern bays become loading yards.
    front_y=p.roll(11,14)
    for i in range(n):
        x=13+i*19
        for j,y in enumerate((front_y,H-p.roll(11,13))):
            if j and i and p.r.random()<.34:continue
            p.round.append((x,y,8))
            floors=p.roll(2,4)
            for k in range(floors):
                p.shell((x-8,y-8,x+8,y+8),0,4 if k==floors-1 else 5,k)
                if k==0:
                    p.cut((x-2,y-8,x+2,y-7))
                    p.cut((x-2,y+7,x+2,y+8))
                if k==1:
                    p.cut((x-8,y-1,x-7,y+1),k)
                    p.cut((x+7,y-1,x+8,y+1),k)
                if k==0:
                    p.spirals.append((x,y))
                    p.block((x,y-6,x+6,y+6),1,2,None)
                elif k<floors-1:
                    p.ramp(x-5 if k%2 else x+3,y-5,k)
                    p.block((x-1,y-3,x+1,y+3),2*k+1,2*k+2,None)
            p.feature(x,y,'hopper',2,floors)
            if i and not j:p.slab((x-11,y-1,x-8,y+1),5)
            if j:p.slab((x-1,front_y+8,x+1,y-8),5)
            if j:p.cut((x-1,y-8,x+1,y-7),1)
            if not j:p.cut((x-1,y+7,x+1,y+8),1)
    p.route([(3,H//2),(W-3,H//2)],4,5)
    for x in range(7,W-5,7):p.feature(x,H//2,'urn',0)
    p.grade=lambda x,y:2.5*sin(x*.1)

def jungle(p):
    W=p.roll(45,55);H=p.roll(50,61)
    p.site(W,H,7,9,17)
    # Two distinct water steps and a dry route through the bedrock behind
    # each curtain of water.
    ys=[p.roll(13,18),p.roll(31,36)]
    if p.pick([True,False]):
        ys.append(ys[-1]+p.roll(16,21))
        H=ys[-1]+p.roll(17,21)
        p.site(W,H,7,9,17)
    banks=[]
    for i,y in enumerate(ys):
        x=p.roll(11,W-12);banks.append(x)
        p.block((1,y,W-1,y+6),0,2,9)
        p.paint((1,y,W-1,y+6),7,1)
        p.cut((6,y+2,W-6,y+4))
        for g in (x-5,x+4):p.cut((g,y,g+2,y+3))
        exit=p.pick([7,W-10])
        p.cut((exit,y+3,exit+3,y+6))
        p.pond(x,y-3,7,4)
        for u in range(x-3,x+3):
            p.falls.add((u,y))
            p.paint((u,y,u+1,y+5),12,1)
        p.ramp(4 if exit>10 else W-6,y-9)
        p.grove([(9,y+1),(W-10,y+1)])
        for u in (9,W-9):p.feature(u,y+3,'tree',1,1)
        p.cliffs.append((W-7 if exit>10 else 6,y-5,5,7))
    ax=p.roll(11,W-12)
    p.slab((ax-1,ys[0]+6,ax+1,ys[1]),5)
    p.wall((ax-1,ys[0]+7,ax,ys[0]+8),5)
    p.wall((ax,ys[1]-2,ax+1,ys[1]-1),5)
    # Broken temple on the last terrace.
    for u in (W//2-5,W//2+4):
        p.wall((u,H-10,u+1,H-4),9)
        p.feature(u,H-6,'lotus',0)
    p.slab((W//2-5,H-8,W//2+5,H-5),8)
    p.cut((W//2-5,H-8,W//2-4,H-6))
    if len(ys)==3:
        p.slab((7,ys[1]+6,9,ys[2]),5)
    p.feature(W//2,H-6,'shrine')
    for x in range(8,W-5,6):p.feature(x,H-10,'tree')
    p.grove([(7,5),(W-7,6),(W//2,5)])
    p.grade=lambda x,y:sum(6*smooth((y-v+2)/11) for v in ys)
    p.bend=lambda x,y:(x+2.7*sin(y*.24),y+1.6*sin(x*.22))

def marina(p):
    W=p.roll(57,69);H=p.roll(37,45)
    p.site(W,H,12,9,7)
    shore=p.roll(16,20)
    p.paint((1,shore,W-1,H-1),16)
    p.paint((3,shore-2,W-3,shore),5)
    x=6
    while x<W-13:
        length=p.roll(7,11);depth=p.roll(7,12)
        y=shore+p.roll(2,5)
        depth=min(depth,H-7-y)
        p.shell((x,y,x+length,y+depth),0,p.pick([3,4]))
        p.cut((x+2,y,x+5,y+1))
        p.cut((x+length-1,y+2,x+length,y+4))
        p.cut((x+1,y+depth-1,x+3,y+depth))
        p.paint((x+1,shore-p.roll(6,12),x+4,shore),5)
        p.feature(x+length-2,y+2,'spire',0,1)
        x+=length+p.roll(2,5)
    left=p.pick([True,False])
    bx=10 if left else W-10
    p.pond(bx,8,6,5,0)
    p.paint((bx-1,8,bx+2,shore),5)
    p.feature(bx,8,'beacon',2)
    # A tide passage returns behind the boathouses.
    p.block((3,H-6,W-3,H-1),0,2,9)
    p.cut((6,H-5,W-6,H-3))
    for g in [7,W-10,p.roll(15,W-16)]:p.cut((g,H-6,g+2,H-4))
    p.feature(W//2,shore,'lotus')
    # A hook-shaped quay surrounds a basin; its mouth switches banks.
    tip=p.roll(5,9)
    end=W-7 if left else 7
    join=W//2+p.roll(-5,5)
    p.paint((min(end,join),tip,max(end,join)+2,tip+2),5)
    p.paint((join,tip,join+2,shore),5)
    for u in range(min(end,join),max(end,join),5):p.feature(u,tip,'urn',0)
    p.grove([(5,shore),(W-5,shore)])
    if p.pick([True,False]):
        # An inlet runs between two piers to the market steps.
        u=(join+end)//2
        p.paint((u-1,tip+2,u+2,shore+1),12)
    p.bend=lambda x,y:(x,y+3*sin(x*.11+p.phase))
    p.grade=lambda x,y:3*smooth((y-shore-1)/10)

programs=(mall,swamp,crypts,valley,hotel,silos,jungle,marina)

def draw(c):
    p=Plan(c)
    programs[c.index](p)
    p.finish()
    return p
