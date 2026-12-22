"""Room plans read south to north. Each glyph specifies a roof and interior."""
from random import Random
from math import pi,cos,sin
from .perimeter import circle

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
# destination, elevation delta, connection). Waypoints describe the high road
# in local space. The low road remains open beneath and around the landings.
worlds=[
 ('mall',[(0,'vault',5,'hall'),(2,'bazaar',-3,'hall')],
  [79,89,58,89,79,88,58,88], [(-47,-31),(-23,-31),(0,-20),(0,6),(23,6),(23,33),(44,33)]),
 ('cave',[(1,'vault',-9,'hall'),(3,'grotto',4,'pass')],
  [59,82,74,75,73,59,98,65],[(14,-75),(14,-53),(-9,-43),(-27,-24),(-9,-12),(20,-13),(38,5)]),
 ('crypt',[(0,'vault',-6,'hall'),(1,'vault',-9,'hall'),(2,'vault',-4,'hall')],
  [93,64,83,66,92,74,51,72],[(-69,3),(-50,-13),(-29,-26),(0,-26),(26,-26),(49,-12),(65,4)]),
 ('cliffs',[(2,'grotto',-5,'pass'),(0,'spire',9,'bridge')],
  [126,78,64,74,122,76,44,75],[(-96,0),(-71,11),(-47,-4),(-31,-23),(-5,-23),(20,-13),(53,-12),(80,3)]),
 ('garden',[(1,'vault',-4,'hall'),(2,'garden',5,'bridge')],
  [74,77,68,91,89,79,73,83],[(-65,-12),(-46,-11),(-42,11),(-46,38),(-27,56),(0,56),(22,55)]),
 ('yard',[(0,'spire',7,'bridge'),(3,'vault',-5,'hall')],
  [75,94,61,82,68,89,76,81],[(-47,30),(-47,4),(-40,-21),(-19,-37),(8,-37),(33,-22),(46,0),(46,24)]),
 ('cliffs',[(1,'grotto',9,'pass'),(3,'grotto',-8,'bridge')],
  [71,66,105,83,54,62,109,78],[(-7,-85),(-7,-61),(11,-42),(33,-26),(40,-1),(37,24),(33,49),(13,72)]),
 ('dock',[(0,'dock',1,'bridge'),(2,'vault',5,'hall')],
  [113,86,62,84,88,76,72,87],[(-63,-14),(-38,-16),(-33,-39),(-9,-49),(17,-47),(42,-33),(56,-10),(80,-9)]),
 ('bath',[(1,'vault',4,'hall')],
  [73,72,95,71,73,68,66,70],[(-47,0),(-43,-25),(-22,-43),(0,-28),(24,-43),(43,-24),(47,2)]),
 ('spire',[(0,'spire',8,'bridge'),(1,'vault',6,'hall'),(3,'grotto',-7,'pass')],
  [89,70,91,79,74,90,73,80],[(0,-54),(-24,-48),(-44,-31),(-49,-6),(-48,20),(-35,41),(-17,63),(7,68)]),
 ('dock',[(0,'dock',2,'bridge'),(2,'grotto',-3,'pass'),(3,'vault',4,'hall')],
  [99,74,58,81,106,87,84,86],[(-79,-7),(-57,-22),(-33,-22),(-18,-44),(7,-55),(31,-44),(49,-24),(73,-14)]),
 ('forge',[(2,'vault',-7,'hall'),(0,'spire',6,'bridge')],
  [91,84,61,81,87,68,60,78],[(-60,12),(-48,-9),(-25,-16),(-5,-34),(20,-34),(39,-15),(60,-1)]),
 ('spire',[(1,'spire',9,'bridge'),(2,'vault',-5,'hall')],
  [65,78,102,83,77,72,58,65],[(-53,-13),(-30,-28),(-6,-36),(18,-30),(38,-16),(43,11),(40,36),(28,60),(6,78)]),
 ('cliffs',[(2,'grotto',6,'bridge'),(0,'dock',-6,'pass')],
  [133,78,58,78,127,65,51,76],[(-106,0),(-81,-5),(-56,-13),(-30,-13),(-5,-18),(21,-18),(47,-12),(73,-5),(99,3)])
]

def design(c):
    form,arms,radii,route=worlds[c.index]
    rng=Random(1039*c.seed+c.index)
    arms=list(arms)
    if c.seed%2==0:
        free=[i for i in range(4) if all(a[0]!=i for a in arms)]
        if free:arms.append((rng.choice(free),'vault',-5,'hall'))
        route=route[::-1]
    if c.seed%3==0:
        # A different wing conceals the final descent.
        arms=arms[1:]+arms[:1]
    if c.seed%5==1:
        arms=[(a,k,dz,'pass' if mode=='bridge' else 'bridge' if mode=='pass' else mode)
              for a,k,dz,mode in arms]
    return form,arms,radii,route

def draw(c):
    rng=Random(c.seed*137+c.index)
    plan,x,y,heights,land,freq=plans[c.preset]
    if c.seed%2==0:plan=variants[c.index]
    lines=plan.split('/')
    flip=rng.choice([-1,1])
    rooms={(flip*(2*i-len(line)+1)*10+x,y+j*20):ch
           for j,line in enumerate(lines) for i,ch in enumerate(line) if ch!='.'}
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
    if c.index==4:entries.add(((0,16),(0,-1)))
    for pt in rooms:
        if not any(p==pt for p,d in entries) and not any((pt[0]+dx,pt[1]+dy) in rooms for dx,dy in ((20,0),(-20,0),(0,20),(0,-20))):
            entries.add((pt,(0,-1)))
    if c.index==0:
        entries={(p,(1 if p[0]<0 else -1,0)) for p in rooms if p[0]}|{((0,35),(0,-1))}
    coast=[]
    form,arms,radii,route=design(c)
    for i in range(60):
        a=(i-.5)*pi/30
        u=(i-.5)/7.5
        j=int(u//1)
        w=(u-j)**2*(3-2*(u-j))
        r=radii[j%8]*(1-w)+radii[(j+1)%8]*w
        if i%15 not in (0,1):
            r+=sin(a*5+phase)*1.8+distort*2.5*sin(a*11+phase)
        coast.append((r*cos(a),r*sin(a),0))
    return rooms,entries,land,heights,coast,phase,flip
