"""Room plans read south to north. Each glyph specifies a roof and interior."""
from random import Random
from math import pi,cos,sin
from .journey import reserves,circuit

# Floor plan, site offset, terrace heights, landscape, silhouette harmonics.
plans={
'Mall':('GDG/.D.',0,17,(2,5,1),'plaza',3),
'Swamp Caves':('.T./TCT',-7,18,(1,2,4),'marsh',5),
'Crypts':('C.C/CTC/.C.',0,9,(5,2,3),'ruin',4),
'Valley':('PG/PP',3,18,(7,4,9),'ridge',3),
'Hotel Gardens':('HLH/H.H',0,16,(3,5,2),'garden',4),
'Silos':('S.S/SGS',0,16,(2,4,7),'yard',5),
'Jungle Waterfalls':('G./TG/.T',-5,8,(6,9,4),'falls',3),
'Marina':('GBG/G..',2,17,(1,2,4),'quay',4),
'Lotus Baths':('D.D/DDD',0,16,(2,3,1),'pool',5),
'Sun Dial Heights':('.P./PDP/.P.',0,7,(5,8,4),'sundial',3),
'Papyrus Delta':('G../GGD',0,15,(1,3,2),'reeds',4),
'Copper Kilns':('KGG/.KK',-1,16,(3,4,6),'kiln',5),
'Ibis Observatory':('.B/BD/G.',3,8,(8,5,6),'peak',3),
'Moonlit Aqueduct':('GGG/..D',0,18,(4,2,7),'falls',4)}
names=list(plans)

# Alternative wings change adjacencies, approach and internal through-routes.
variants=[
    '.D./GDG','CTT/.C.','CCC/.T./.C.','PPG/.P.','HLH/.H.',
    'SSG/.SS','GT/T./T.','BGG/.G.','.D./DDD','PP./.DP/.P.',
    'DGG/.G.','GK./GKK','GD/.B/.B','.GG/DG.'
]

# Eight compass radii define a freeform footprint. Arms are (direction,
# destination, elevation delta, connection). The high route is solved separately.
worlds=[
 ('mall',[(0,'vault',5,'hall'),(2,'bazaar',-3,'hall')],
  [79,89,58,89,79,88,58,88]),
 ('cave',[(1,'vault',-9,'hall'),(3,'grotto',4,'pass')],
  [59,82,74,75,73,59,98,65]),
 ('crypt',[(0,'vault',-6,'hall'),(1,'vault',-9,'hall'),(2,'vault',-4,'hall')],
  [93,64,83,66,92,74,51,72]),
 ('cliffs',[(2,'grotto',-5,'pass'),(0,'spire',9,'bridge')],
  [126,78,64,74,122,76,44,75]),
 ('garden',[(1,'vault',-4,'hall'),(2,'garden',5,'bridge')],
  [74,77,68,91,89,79,73,83]),
 ('yard',[(0,'spire',7,'bridge'),(3,'vault',-5,'hall')],
  [75,94,61,82,68,89,76,81]),
 ('cliffs',[(1,'grotto',9,'pass'),(3,'grotto',-8,'bridge')],
  [71,66,105,83,54,62,109,78]),
 ('dock',[(0,'dock',1,'bridge'),(2,'vault',5,'hall')],
  [113,86,62,84,88,76,72,87]),
 ('bath',[(1,'vault',4,'hall')],
  [73,72,95,71,73,68,66,70]),
 ('spire',[(0,'spire',8,'bridge'),(1,'vault',6,'hall'),(3,'grotto',-7,'pass')],
  [89,70,91,79,74,90,73,80]),
 ('dock',[(0,'dock',2,'bridge'),(2,'grotto',-3,'pass'),(3,'vault',4,'hall')],
  [99,74,58,81,106,87,84,86]),
 ('forge',[(2,'vault',-7,'hall'),(0,'spire',6,'bridge')],
  [91,84,61,81,87,68,60,78]),
 ('spire',[(1,'spire',9,'bridge'),(2,'vault',-5,'hall')],
  [65,78,102,83,77,72,58,65]),
 ('cliffs',[(2,'grotto',6,'bridge'),(0,'dock',-6,'pass')],
  [133,78,58,78,127,65,51,76])
]

def design(c):
    if c.index==4:
        from .hotel import boundary
        return boundary(c)
    form,arms,radii=worlds[c.index]
    rng=Random(1039*c.seed+c.index)
    arms=list(arms)
    # Add one or two destination basins to different sides, without
    # rotating or scaling the local architecture.
    bends=[rng.uniform(0,7) for _ in radii]
    for j in rng.sample(range(8),2+c.seed%2):
        bends[j]+=rng.uniform(13,27)
    radii=[r+d for r,d in zip(radii,bends)]
    if c.seed%2==0:
        free=[i for i in range(4) if all(a[0]!=i for a in arms)]
        if free:arms.append((rng.choice(free),'vault',-5,'hall'))
    if c.seed%5 in (2,3):
        arms=[((a+1)%4,k,dz,mode) for a,k,dz,mode in arms]
    if c.seed%3==0:
        # A different wing conceals the final descent.
        arms=arms[1:]+arms[:1]
    if c.seed%5==1:
        arms=[(a,k,dz,'pass' if mode=='bridge' else 'bridge' if mode=='pass' else mode)
              for a,k,dz,mode in arms]
    return form,arms,radii

def draw(c):
    rng=Random(c.seed*137+c.index)
    plan,x,y,heights,land,freq=plans[c.preset]
    if c.seed%2==0:plan=variants[c.index]
    lines=plan.split('/')
    flip=rng.choice([-1,1])
    rooms={(flip*(2*i-len(line)+1)*10+x,y+j*20):ch
           for j,line in enumerate(lines) for i,ch in enumerate(line) if ch!='.'}
    # Mirroring an asymmetric wing can put a room across a fixed waterfall.
    if c.index not in (0,4) and any(abs(a-i)<w+11 and abs(b-j)<d+11
                          for a,b in rooms for i,j,w,d in reserves[c.index]):
        flip=-flip
        rooms={(2*x-a,b):k for (a,b),k in rooms.items()}
    # Add an attached, accessible wing only where the landmark drawing
    # leaves room for it. Two-sided adjacency rejects diagonal pinches.
    if c.index not in (0,4):
        for _ in range((c.seed+c.index)%3):
            candidates=[]
            for a,b in rooms:
                for u,v in ((a+20,b),(a-20,b),(a,b+20),(a,b-20)):
                    if (u,v) in rooms or abs(u)>48 or abs(v)>50:continue
                    if any(abs(u-i)<w+14 and abs(v-j)<d+14 for i,j,w,d in reserves[c.index]):continue
                    if any((u+i,v+j) in rooms and (u+i,v) not in rooms and (u,v+j) not in rooms
                           for i in (-20,20) for j in (-20,20)):continue
                    candidates.append((u,v))
            if candidates:rooms[rng.choice(candidates)]=rng.choice([k for k in rooms.values() if k!='L'])
    # Rotate the approach and choose which rooms open out to the landscape.
    entries=set()
    for direction in [(0,-1),(1,0),(-1,0),(0,1)]:
        dx,dy=direction
        facing=[p for p in rooms if (p[0]+20*dx,p[1]+20*dy) not in rooms]
        if dy<0 or rng.random()<.7:entries.add((rng.choice(facing),direction))
    phase=rng.random()*2*pi
    distort=getattr(c,'distortion',10)/100
    if c.index==0:
        rooms={(-43,8):'G',(-43,28):'H',(44,0):'H',(44,-20):'G',(0,35):'D'}
        if c.seed%3==0:rooms[(20,35)]='G'
        if c.seed%3==1:rooms[(-43,-12)]='G'
        if c.seed%3==2:rooms[(44,20)]='H'
    if c.index==4:
        from .hotel import drawing
        rooms,entries=drawing(c)
    for pt in rooms:
        if not any(p==pt for p,d in entries) and not any((pt[0]+dx,pt[1]+dy) in rooms for dx,dy in ((20,0),(-20,0),(0,20),(0,-20))):
            entries.add((pt,(0,-1)))
    if c.index==0:
        entries={(p,(1 if p[0]<0 else -1,0)) for p in rooms if p[0]}|{((0,35),(0,-1))}
    coast=[]
    form,arms,radii=design(c)
    for i in range(60):
        a=(i-.5)*pi/30
        u=(i-.5)/7.5
        j=int(u//1)
        w=(u-j)**2*(3-2*(u-j))
        r=(31 if c.index in (1,3) else 20)+radii[j%8]*(1-w)+radii[(j+1)%8]*w
        if i%15 not in (0,1):
            r+=sin(a*5+phase)*1.8+distort*2.5*sin(a*11+phase)
        coast.append((r*cos(a),r*sin(a),0))
    # Level the return arch along one radius to avoid skewed door jambs.
    idx=(arms[0][0]*15+(-4 if c.seed%2 else 4))%60
    radius=max((coast[j][0]**2+coast[j][1]**2)**.5 for j in (idx,idx+1))
    for j in (idx,idx+1):
        a=(j-.5)*pi/30
        coast[j]=(radius*cos(a),radius*sin(a),0)
    # Reserve a wider valley if the two sides of the route cannot both
    # clear an expanded floor plan. Keep building dimensions unchanged.
    for growth in (0,14,30,48):
        shore=[(a*(1+growth/(a*a+b*b)**.5),b*(1+growth/(a*a+b*b)**.5),0) for a,b,_ in coast]
        plan=(rooms,entries,land,heights,shore,phase,flip)
        if c.index==4:
            from .hotel import promenade
            walk=promenade(c)
            if walk:return plan,walk
        path=circuit(c,plan)
        if path:return plan,path
    raise ValueError('No clear route through the selected landscape')
