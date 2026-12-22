"""District scores. Each entry is (east, north, elevation, architecture).
Digits in a route trace a continuous walk through the numbered districts."""
from math import atan2, pi, hypot, cos, sin
from random import Random

scores = {
    'Mall': ('plaza dome bazaar dome terrace vault', '012340 25',
             [(-53,-31,0),(-58,27,5),(0,44,8),(55,20,5),(29,-39,1),(3,103,14)]),
    'Swamp Caves': ('marsh pool grotto tomb vault reeds', '01234 15',
             [(-75,-46,5),(-22,-19,0),(34,-47,-5),(67,8,-10),(19,50,-14),(-49,42,4)]),
    'Crypts': ('ruin crypt vault crypt tomb crypt vault', '01234 315 56',
             [(-84,-49,4),(-31,-20,0),(-41,42,-5),(24,17,-8),(78,51,-13),(23,-49,4),(86,-63,9)]),
    'Valley': ('ridge meadow peak ridge terrace', '01234 13',
             [(-97,20,1),(-42,-12,6),(-9,47,12),(28,-9,15),(87,-38,21)]),
    'Hotel Gardens': ('garden lobby gallery suite garden well suite', '01234 40 45 26',
             [(-55,-43,0),(-62,21,3),(-4,48,9),(59,29,12),(26,-30,4),(82,-64,-4),(-21,107,14)]),
    'Silos': ('yard drum yard drum drum terrace', '01235 241',
             [(-75,31,1),(-37,-21,6),(19,9,11),(71,-29,17),(12,-59,13),(91,33,23)]),
    'Jungle Waterfalls': ('reeds falls pool grotto falls ridge', '0123 245',
             [(-87,-42,0),(-67,19,6),(-9,40,11),(44,77,6),(30,-14,16),(85,-46,22)]),
    'Marina': ('dock quay pool beacon dock gallery', '01234 45 51',
             [(-91,-28,0),(-38,5,1),(-18,68,2),(47,58,9),(74,-4,3),(17,-36,5)]),
    'Lotus Baths': ('pool bath garden bath reeds vault', '01230 24 35',
             [(-43,-26,1),(-35,39,4),(28,51,8),(19,-17,5),(81,20,12),(49,-74,-2)]),
    'Sun Dial Heights': ('ridge sundial peak dome terrace', '012 13 14',
             [(-68,-26,0),(-9,0,6),(8,64,14),(52,17,12),(15,-62,10)]),
    'Papyrus Delta': ('reeds quay marsh reeds gallery dock pool', '0123 145 26',
             [(-88,-51,1),(-37,-14,2),(26,-22,1),(73,-64,0),(-65,47,6),(-5,75,9),(64,31,5)]),
    'Copper Kilns': ('yard kiln drum kiln bazaar gallery', '01234 250',
             [(-65,-31,0),(-70,33,5),(-9,52,11),(51,34,14),(81,-22,10),(-5,-21,6)]),
    'Ibis Observatory': ('meadow gallery dome balcony beacon vault', '01234 25',
             [(-90,31,0),(-55,-24,5),(4,7,11),(59,-32,16),(90,25,23),(-17,68,15)]),
    'Moonlit Aqueduct': ('ruin falls gallery pool bath ridge reeds', '012345 36',
             [(-93,28,15),(-40,61,11),(21,42,7),(45,-18,3),(-12,-48,0),(-76,-36,5),(104,5,-2)]),
}
names=list(scores)

def draw(c):
    rng=Random(c.seed*101+c.index)
    kinds,walk,points=scores[c.preset]
    rooms=kinds.split()
    edges=[(int(a),int(b)) for path in walk.split() for a,b in zip(path,path[1:])]
    # Grow a hidden wing from an exposed side. Choose the side before shaping
    # the rock so the doorway, landing and roof all share the same axis.
    options=[]
    for i,(x,y,z) in enumerate(points):
        for j in range(12):
            u,v=cos(j*pi/6),sin(j*pi/6)
            if all((a-x)*u+(b-y)*v<=.01 for a,b,_ in points):
                options.append((i,x+59*u,y+59*v,z))
    points=list(points)
    for i,x,y,z in rng.sample(options,1):
        edges.append((i,len(points)))
        rooms.append(rng.choice(['vault','suite','grotto']))
        points.append((x,y,z-rng.randint(3,7)))
    # Sometimes close a short loop, keeping every approach clear of other gates.
    choices=[]
    for i,(x,y,z) in enumerate(points):
        for j,(a,b,h) in enumerate(points[:i]):
            if not 56<hypot(x-a,y-b)<76 or abs(z-h)>10:continue
            if (i,j) in edges or (j,i) in edges:continue
            if all(abs((bearing(points,k,l)-bearing(points,k,m)+10)%20-10)>=3
                   for k,l in ((i,j),(j,i)) for e in edges if k in e for m in e if m!=k):
                choices.append((i,j))
    # Replace a link on the resulting cycle only when its removal still
    # leaves every district reachable. A branch may become a through route.
    rng.shuffle(choices)
    for link in choices[:rng.randint(0,2)]:
        edges.append(link)
        if rng.randrange(2):
            for old in rng.sample(edges[:-1],len(edges)-1):
                seen={0}
                for _ in points:
                    for pair in edges:
                        if pair!=old and seen.intersection(pair):seen.update(pair)
                if len(seen)==len(points):
                    edges.remove(old)
                    break
    cx=(min(x for x,y,z in points)+max(x for x,y,z in points))/2
    cy=(min(y for x,y,z in points)+max(y for x,y,z in points))/2
    return [(x-cx,y-cy,z,k) for (x,y,z),k in zip(points,rooms)],edges

def bearing(points,i,j):
    x,y=points[i][:2]
    a,b=points[j][:2]
    return round(10*atan2(b-y,a-x)/pi)%20
