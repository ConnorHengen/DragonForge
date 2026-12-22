"""World plans are measured in scene units. Each district has its own
outline, elevation, and architectural program. Routes can cross or merge."""
from random import Random
from math import hypot, sin, cos, pi
from types import SimpleNamespace
names=['Mall','Swamp Tomb','Crypts','Valley','Hotel Gardens','Silos',
       'Jungle Waterfalls','Marina','Lotus Baths','Sun Dial Heights',
       'Papyrus Delta','Copper Kilns','Ibis Observatory','Moonlit Aqueduct']

# x, y, radii, floor datum, landmark. Each string traces a traversable
# sequence. Overlaps create a shared space without a door or artificial seam.
sites=[
([(0,-38,19,16,0,'arcade'),(0,0,39,32,1,'atrium'),(-49,15,23,18,3,'shops'),
 (45,24,21,29,5,'bazaar'),(5,53,22,19,7,'gallery'),(-46,57,15,12,1,'vault')],
 ['012','1342','25','30']),
([(0,-47,20,19,2,'reeds'),(-20,-10,32,31,0,'bog'),(25,10,24,18,-3,'stones'),
 (4,48,30,21,-8,'toad'),(-41,31,15,19,-5,'vault'),(49,46,13,17,-8,'crypt')],
 ['01234','14','35']),
([(-7,-52,18,16,0,'pylons'),(-8,-13,16,30,-4,'tombs'),(26,12,19,16,-7,'crypt'),
 (-24,26,25,19,-9,'crypt'),(9,61,19,16,-12,'altar'),(-50,-9,13,12,-4,'vault')],
 ['01243','1351','23']),
([(-58,-29,20,13,-3,'palms'),(-23,-7,23,27,0,'mesa'),(16,23,35,24,7,'ridge'),
 (59,8,19,21,10,'pylons'),(28,-29,21,13,2,'waterfall'),(-31,44,15,14,8,'vault')],
 ['012341','25']),
([(0,-42,27,16,0,'orchard'),(-29,-9,23,22,1,'maze'),(21,-6,29,23,0,'pond'),
 (0,34,43,25,4,'hotel'),(-51,29,16,17,2,'gazebo'),(52,46,17,15,7,'suites')],
 ['01320','1435','12']),
([(-32,-36,27,17,0,'yard'),(-36,4,21,25,1,'bins'),(3,29,21,20,6,'mill'),
 (40,2,23,29,4,'bins'),(20,-40,23,15,1,'yard'),(47,55,17,14,9,'gallery')],
 ['012340','14','25']),
([(-13,-63,18,15,-3,'reeds'),(14,-29,23,21,0,'waterfall'),(-21,6,29,21,4,'bog'),
 (7,46,31,23,11,'falls'),(55,17,13,21,7,'palms'),(-54,49,15,17,10,'altar')],
 ['012341','235']),
([(-53,3,13,24,3,'beacon'),(-17,19,27,19,2,'wharf'),(29,14,29,18,1,'market'),
 (51,-22,16,21,0,'beacon'),(-3,-25,26,21,0,'lagoon'),(16,55,31,13,5,'gallery')],
 ['012340','152','14']),
([(0,-49,16,15,0,'pylons'),(-24,-12,23,23,1,'bath'),(25,-7,20,27,0,'bath'),
 (-7,34,30,22,4,'lotus'),(40,40,15,12,6,'gazebo'),(-50,22,14,12,0,'vault')],
 ['01320','15342','12']),
([(-51,-28,16,16,-5,'pylons'),(-13,-7,34,33,0,'dial'),(35,-27,17,14,5,'stones'),
 (52,12,19,15,10,'altar'),(17,44,24,19,8,'mesa'),(-33,47,18,16,5,'ridge')],
 ['0123451','14']),
([(-12,-57,25,13,0,'wharf'),(-39,-15,18,27,1,'reeds'),(5,-16,17,19,0,'gazebo'),
 (42,0,19,33,1,'lagoon'),(1,35,26,21,2,'village'),(-45,50,14,13,3,'altar')],
 ['014320','24','45','12']),
([(-46,0,19,26,0,'yard'),(-9,-34,22,17,3,'kilns'),(38,-19,23,20,0,'forge'),
 (27,30,24,23,4,'kilns'),(-21,39,19,15,8,'mill'),(68,26,13,17,2,'vault')],
 ['012340','13','253']),
([(0,-61,14,13,-5,'pylons'),(-22,-26,17,19,1,'clock'),(10,7,31,28,7,'lens'),
 (48,41,20,16,13,'beacon'),(-14,58,25,18,14,'gallery'),(-57,9,16,14,5,'vault')],
 ['012342','154']),
([(-67,-12,14,19,1,'bath'),(-28,2,19,16,6,'aqua'),(14,9,21,15,9,'aqua'),
 (58,26,19,22,12,'lotus'),(42,-22,20,13,6,'waterfall'),(-5,-37,20,13,1,'stones')],
 ['0123450','24'])]

def generate(c):
    rng=Random(6719*c.index+c.seed)
    drawing,paths=sites[c.index]
    districts=[]
    flip=rng.choice([-1,1])
    for x,y,w,d,h,kind in drawing:
        # Swing whole wings around the main space, preserving local proportions.
        turn=rng.uniform(-.27,.27)
        x,y=flip*(x*cos(turn)-y*sin(turn)),x*sin(turn)+y*cos(turn)
        districts.append((x+rng.uniform(-3,3),y+rng.uniform(-3,3),
                          w*rng.uniform(.96,1.08),d*rng.uniform(.96,1.08),h,kind))
    # Keep the principal route. Choose which secondary streets, secret
    # entrances and secluded branches are exposed on this drawing.
    edges=[]
    for j,route in enumerate(paths):
        for a,b in zip(route,route[1:]):
            if j and a in ''.join(paths[:j]) and b in ''.join(paths[:j]) and rng.random()<.46:continue
            edges.append((int(a),int(b)))
    # Attach any missed spur to the nearest reachable district.
    seen={0}
    while len(seen)<len(districts):
        old=len(seen)
        for a,b in edges:
            if a in seen or b in seen:seen.update([a,b])
        if old==len(seen):
            _,a,b=min((hypot(x-u,y-v),i,j) for i,(x,y,*_) in enumerate(districts) if i in seen
                       for j,(u,v,*_) in enumerate(districts) if j not in seen)
            edges.append((a,b))
    if rng.random()<.65:
        a=rng.choice([0,2,3,4,5])
        x,y,w,d,h,_=districts[a]
        l=hypot(x,y) or 1
        angle=rng.uniform(-.6,.6)
        u,v=(x*cos(angle)-y*sin(angle))/l,(x*sin(angle)+y*cos(angle))/l
        X,Y=x+u*(max(w,d)+26),y+v*(max(w,d)+26)
        if all(hypot(X-p,Y-q)>max(i,j)+16 for p,q,i,j,*_ in districts):
            edges.append((a,len(districts)))
            districts.append((X,Y,13,12,h+rng.choice([-4,4]),rng.choice(['vault','gazebo','altar'])))
    enclosed=c.index in (0,2,8)
    return SimpleNamespace(c=c,rng=rng,districts=districts,edges=edges,enclosed=enclosed,
                           phase=rng.uniform(0,2*pi),pitch=1,step=1)
