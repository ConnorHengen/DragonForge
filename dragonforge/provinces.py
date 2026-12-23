"""Plans for the crypt, valley, jungle, marina and grain estate.
Coordinates describe the walking surface, in unscaled scene units.
"""
from math import cos,sin,pi,ceil,dist
from .model import ellipse,up,level
from .contours import inside,margin,plane,mix,offset


def patch(m,ring,holes,tile,extra=(),reverse=False):
    pts,faces,owners=plane([ring,*holes],extra)
    if any(len(p)!=3 for p in pts):raise ValueError('Intersecting footprints')
    for indices,g in zip(faces,owners):
        if list(g)==[0]:
            f=[pts[j] for j in indices]
            m.emit(f[::-1] if reverse else f,tile)


def samples(m,ring,height):
    rng=m.q.rng
    for _ in range(460):
        x,y=rng.uniform(-89,89),rng.uniform(-94,86)
        if inside(ring,x,y) and margin(ring,x,y)>1 and not any(
            inside(c,x,y) or margin(c,x,y)<1 for c in m.cuts):
            yield (x,y,height(x,y))


def hall(m,w,y,z,depth,style):
    """A continuous gate, interior and roof. The missing side panels
    receive the two ends of the court wall."""
    o=(0,y+depth/2,z)
    h={'aerie':12,'sanctum':15,'customs':11,'granary':14}[style]
    front=[(t*w,y,z) for t in (-1,-.74,-.48,-.21,-.105,0,.105,.21,.48,.74,1)]
    back=[(u,y+v,z) for u,v in [(w,3),(w,depth-4),(.74*w,depth),
          (0,depth+1),(-.74*w,depth),(-w,depth-4),(-w,3)]]
    # Each roof follows the rear footprint, including the shrine apse,
    # lookout point, customs quay and wide threshing floor.
    ends={
        'sanctum':[(.78,1),(.47,1.27),(0,1.38),(-.47,1.27),(-.78,1)],
        'aerie':[(.5,1.12),(0,1.55),(-.5,1.12)],
        'customs':[(.91,1),(.42,1.05),(-.46,1.24),(-.91,1.1)],
        'granary':[(.96,1.08),(0,1.08),(-.96,1.08)]}
    back[2:-2]=[(u*w,y+v*depth,z) for u,v in ends[style]]
    shell=front+back
    inner=[mix(o,p,.88) for p in shell]
    roof=level(shell,h)
    ceil=level(inner,h-1)
    def join(i,j):return shell[i],shell[j],roof[i],roof[j]
    seams=join(0,-1),join(10,11)
    def arch(i):return 4.3+3*max(0,1-((i-5)/2)**2)**.5
    for j,a in enumerate(shell):
        k=(j+1)%len(shell)
        b,c,e=shell[k],inner[k],inner[j]
        A,B,C,E=[up(p,arch(n)) for p,n in ((a,j),(b,k),(c,k),(e,j))]
        if 3<=j<7:
            m.emit([a,b,c,e],16)
            m.emit([E,C,B,A],2)
            if j==3:m.emit([e,E,A,a],0)
            if k==7:m.emit([b,B,C,c],0)
            m.emit([A,B,roof[k],roof[j]],2)
            m.emit([E,ceil[j],ceil[k],C],10)
        else:
            if j in (0,9,11,len(shell)-2):
                panel=[a,b,*([B] if j in (0,11) else []),roof[k],roof[j],
                        *([A] if j in (9,len(shell)-2) else [])]
                m.emit(panel if j in (0,11) else panel[1:]+panel[:1],0)
            elif j not in (10,len(shell)-1):
                m.emit([a,b,B,A],5 if style=='granary' else 0)
                m.bay([A,B,roof[k],roof[j]],15 if style in ('customs','aerie') else 6)
            m.emit([e,E,C,c],10)
            m.emit([E,ceil[j],ceil[k],C],0)
    start=len(m.cuts)
    for s in (-1,1):
        for t in (.3,.68):
            m.column((s*w*.52,y+t*depth,z),1.45,h-1.25)
    if style=='granary':
        for side in (-1,1):
            for j in range(3):
                m.feature((w*.73*side,y+6+j*5,z),1.45,1.6,[(1,2,5),(.9,2.3,17)],5,8)
    elif style=='customs':
        m.feature((0,y+depth*.72,z),7,1.3,[(1,1.3,5),(1.05,1.55,17)],5,12,.43)
    else:
        m.feature((0,y+depth*.72,z),4,3,[(.89,.5,17),(.77,.9,0),(.44,1.3,2),
            (.33,4.6,6),(.15,5.3,14)],14,8)
    patch(m,inner,m.cuts[start:],5 if style=='granary' else 16)
    del m.cuts[start:]
    first=len(m.faces)
    m.cap(ceil,up(o,h-.15),10,True)
    prev=roof
    profiles={
        'aerie':[(.99,.7,2),(.93,1.2,14),(.68,5,3),(.36,9,3),(.1,11,17)],
        'sanctum':[(.99,.6,14),(.9,1,8),(.9,3,10),(.72,3.2,8),(.72,6,0),(.46,7,8)],
        'customs':[(.99,.6,17),(.86,3,3),(.75,3.4,2),(.73,5,15),(.5,6.4,3)],
        'granary':[(.99,.5,5),(.97,1,4),(.8,4,4),(.46,7,4)]}
    for scale,rise,t in profiles[style]:
        row=[up(mix(o,p,scale),h+rise) for p in shell]
        if style=='granary':row=[(p[0],b[1],p[2]) for p,b in zip(row,shell)]
        m.band(prev,row,t)
        prev=row
    m.cap(prev,up(o,h+rise+.5),14 if style=='aerie' else 4)
    m.roofs.update(range(first,len(m.faces)))
    return front,back,seams


def vault(m):
    # A descending processional nave with opposed burial chapels and
    # narrow throats. The oculus pierces both surfaces of the ceiling.
    q=m.q
    span=q.rng.choice([28,34,40])
    left=[(-10,-76),(-19,-68),(-19,-51),(-8,-43),(-8,-34),(-26,-32),
          (-span,-23),(-span,-7),(-19,-2),(-15,8),(-8,12),(-8,23),
          (-29,26),(-36,38),(-32,55),(-18,65),(-8,68)]
    outline=left+[(-x,y) for x,y in left[::-1]]
    def depth(x,y):return -max(0,min(14,(y+55)*.14))
    ring=[(x,y,depth(x,y)) for x,y in outline[::-1]]
    for sign in (-1,1):
        for y in (-60,-37,-24,-12,0,15,32,47,56):
            x=sign*(5 if y in (-37,15) else 9)
            m.column((x,y,depth(x,y)),1.65,9+q.rng.random()*3)
        for u,v in ((span-8,-18),(22,36),(20,50)):
            m.feature((u*sign,v,depth(u,v)),3.6,5,[(.95,.48,0),(.72,1,17),
                      (.72,2.2,10),(.84,2.5,2),(.71,2.9,14)],6,12,.5)
    # Hooded serpent above the final altar.
    o=(0,56,depth(0,56))
    prev=m.socket(ellipse(o,5,4,16))
    for w,d,h,t in [(4,3,.7,17),(2,1.5,1,14),(1.4,1.4,4,10),(4.3,1,7,2),
                    (4,1.4,9,6),(2.7,2,10,14),(1,1,10.6,10)]:
        row=ellipse(up(o,h),w,d,16)
        m.band(prev,row,t)
        prev=row
    m.cap(prev,up(o,11),14)
    patch(m,ring,m.cuts,10,list(samples(m,ring,depth)))
    outer=[(x+a*.68,y+b*.68,z) for (x,y,z),(a,b) in zip(ring,offset(ring))]
    bottom=[(x,y,-24) for x,y,z in outer]
    patch(m,bottom,[],9,reverse=True)
    prev=ring
    for h,t in [(1,0),(2,17),(10,10),(11,2),(15,0)]:
        row=level(ring,h)
        m.band(prev,row,t,True)
        prev=row
    first=len(m.faces)
    crown=level(outer,18)
    m.band(bottom,crown,9)
    hole=ellipse((0,42,4),6,6,16)
    patch(m,prev,[hole],10,reverse=True)
    m.band(hole,level(hole,3),17,True)
    patch(m,crown,[level(hole,3)],9)
    m.roofs.update(range(first,len(m.faces)))
    return (0,-67,0),(0,45,-14)


def valley(m):
    q=m.q
    def height(x,y):return min(14,max(0,(y+62)*.126))
    path=[(-33,49),(-59,48),(-71,30),(-65,12),(-37,5),(-36,-13),
          (-60,-32),(-54,-53),(-23,-62),(-12,-81),(11,-86),(32,-68),
          (29,-50),(49,-38),(72,-9),(66,15),(46,24),(29,45)]
    for x,y,r in [(-46,27,17),(44,-6,18),(-31,-38,15)]:
        if q.rng.randrange(2):m.art('ridge',(x,y,height(x,y)),r,r)
        else:m.terraces((x,y,height(x,y)),r,3,lambda c:m.pavilion(c,6))
    for x,y in [(-16,3),(16,3),(-9,-52),(9,-52),(-11,39),(11,39)]:
        m.column((x,y,height(x,y)),2.2,8+q.rng.random()*6)
    # The crossing is welded to the two lips of the ravine.
    o=(0,-16,height(0,-16))
    m.feature(o,22,10,[(.9,-5,9),(.72,-10,9)],8,28)
    m.crossing(o,15,2,2,pi/2,5)
    return path,height,(20,55,14,22,'aerie'),(0,-69,0),9


def jungle(m):
    def height(x,y):return min(6,max(0,(y+50)*.06))
    path=[(-38,53),(-63,36),(-64,12),(-41,-6),(-58,-22),(-53,-48),
          (-28,-64),(1,-57),(33,-78),(54,-66),(53,-40),(68,-23),
          (59,-6),(36,0),(54,22),(48,43),(31,48)]
    m.cascade((-35,24,height(0,24)),19,17)
    m.art('pond',(14,-22,height(0,-22)),26,18)
    m.terraces((19,23,height(0,23)),16,3,lambda c:m.pavilion(c,6))
    for x,y in [(-30,-32),(39,-51)]:
        for j in range(m.q.rng.choice([3,4,5])):
            a=m.q.phase+j*2*pi/5
            u,v=x+10*cos(a),y+10*sin(a)
            m.palm((u,v,height(u,v)),3,a)
        # Hollow storage jars with a narrow neck and painted rim.
        m.feature((x,y,height(x,y)),4,4,[(.74,.8,10),(1.13,3,4),(.98,5,6),
                  (.55,6.5,4),(.7,7,17),(.49,7,14),(.47,4,10)],10,12)
    for x in (-6,6):
        for y in (36,45):m.column((x,y,height(x,y)),1.6,8)
    return path,height,(21,56,6,19,'sanctum'),(31,-64,0),7


def marina(m):
    def height(x,y):return 0
    path=[(-42,47),(-72,43),(-84,22),(-83,-26),(-63,-47),(-33,-50),
          (-27,-61),(28,-61),(37,-47),(74,-44),(85,-18),(81,26),(64,40),(31,43)]
    # Finger piers are land cut into the shoreline, sharing its waterline.
    edge=[(-51,-32)]
    piers=m.q.rng.choice([(-32,-11,12,34),(-35,0,35),(-40,-20,0,20,40)])
    for x in piers:
        y=m.q.rng.uniform(-14,9)
        edge.extend([(x-3,-32),(x-3,y),(x+3,y),(x+3,-32)])
    edge.extend([(52,-32),(58,-16),(58,16),(43,24),(-44,24),(-57,17),(-57,-17)])
    shore=m.socket([(x,y,0) for x,y in edge])
    water=level(shore,-.45)
    m.band(shore,water,5)
    patch(m,water,[],12)
    for x in (-66,66):
        m.building((x,1,0),6.5,8,'beacon')
    for x in (-44,44):
        m.building((x,33,0),10,6,'market')
    for x in piers:
        for side in (-1,1):m.column((x+side*4.3,-35,0),1.05,4.5)
    for x in (-13,13):m.column((x,34,0),1.7,8)
    return path,height,(24,48,0,22,'customs'),(0,-52,0),5


def farm(m):
    def height(x,y):return min(4,max(0,(y+45)*.05))
    path=[(-38,50),(-51,57),(-73,40),(-76,8),(-61,-7),(-70,-32),
          (-57,-58),(-23,-61),(-12,-76),(22,-72),(34,-53),(64,-49),
          (77,-14),(68,17),(52,19),(49,44),(30,55)]
    for x,y in [(-48,31),(-28,23),(-49,9),(38,4)]:
        o=x,y,height(x,y)
        m.feature(o,8,8,[(1,.8,10),(.92,2,17),(.92,14,0),(.97,15,2),
                  (.97,17+m.q.rng.randrange(5),5),(.18,24,4),(.13,25,14)],3,16)
    m.building((27,32,height(0,32)),11,9,'mill')
    for side in (-1,1):
        for x in m.q.rng.choice([(17,24,31,38,45),(18,27,36,45)]):
            m.feature((side*x,-31,height(x,-31)),2.5,14,
                      [(.96,.48,9),(.91,1,8)],7,16,.41)
        m.feature((side*9,-29,height(0,-29)),2,20,[(.83,-.44,10)],12,20,.45)
        for y in (-55,2,15,41):m.column((side*6,y,height(0,y)),1.4,6)
    return path,height,(22,58,4,24,'granary'),(0,-64,0),9


def build_province(m):
    q=m.q
    q.walls=[]
    if q.c.index==3:
        start,target=vault(m)
    else:
        path,height,params,start,tile={4:valley,5:jungle,6:marina,7:farm}[q.c.index](m)
        w,y,z,depth,style=params
        front,back,seams=hall(m,*params)
        chain=[front[0][:2],*path,front[-1][:2]]
        bank=[]
        for i,(a,b) in enumerate(zip(chain,chain[1:])):
            n=ceil(dist(a,b)/6)
            for k in range(0 if i else 1,n):
                x,v=mix(a,b,k/n)
                bank.append((x,v,height(x,v)))
        outside=m.curtain(bank,seams)+back[1:-1]
        boundary=bank+front[::-1]
        patch(m,boundary,m.cuts,tile,list(samples(m,boundary,height)))
        bottom=[(u,v,-24) for u,v,h in outside]
        m.band(bottom,outside,9)
        patch(m,bottom,[],9,reverse=True)
        target=(0,y+depth*.38,z)
    q.districts=[start+(1,1,'arrival')]
    q.destination=target
    q.roofs=m.roofs
    m.route([f for f,t in m.faces if t!=12])
