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
    coast=[]
    for i in range(64):
        a=i*pi/32
        r=1+.085*cos(freq*a+phase)+.047*sin(2*a+phase)+distort*.046*sin(11*a+phase)
        coast.append((81*r*cos(a),74*r*sin(a),0))
    return rooms,entries,land,heights,coast,phase,flip
