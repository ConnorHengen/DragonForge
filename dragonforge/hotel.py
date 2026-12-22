"""Hotel estate drawings in local units. Facades face named garden courts."""
from random import Random

# Each drawing sets the room adjacencies, exterior archways, water features,
# parterre centre, eight boundary radii and the excursions beyond the wall.
# L reception, B belvedere, D conservatory, H suites, G arcade.
estates = [
    ('Crescent Court',
     [(-20,0,'BS'),(-20,20,'H'),(0,20,'LS'),(20,20,'H'),(20,0,'BS')],
     [(-32,-35,14,8),(32,-35,14,8)], (0,48), (0,-43),
     [81,56,68,56,81,64,54,64], [(2,'garden',4,'pass'),(0,'spire',8,'bridge')]),
    ('Canal Palace',
     [(-40,18,'BW'),(-20,18,'H'),(0,18,'LS'),(20,18,'G'),(40,18,'DE'),
      (40,38,'HN'),(-40,38,'HN')],
     [(-33,-9,22,6),(33,-9,22,6)], (-48,-41), (36,-42),
     [104,72,42,71,99,62,45,60], [(0,'vault',-6,'hall')]),
    ('Palm Terrace',
     [(-24,8,'LS'),(-24,28,'H'),(-24,48,'BN'),(-4,28,'GE'),
      (35,-16,'DS'),(35,4,'HE')],
     [(3,-21,9,20)], (32,34), (-30,-46),
     [57,75,88,70,50,71,70,50],
     [(1,'spire',8,'bridge'),(3,'vault',-5,'hall'),(0,'garden',3,'pass')]),
    ('Lotus Cloister',
     [(-20,12,'H'),(0,12,'LS'),(20,12,'H'),(-20,32,'BW'),(20,32,'BE'),
      (-20,52,'H'),(0,52,'GN'),(20,52,'H')],
     [(0,32,7,7),(-35,-23,14,11)], (36,-23), (0,-43),
     [53,61,94,60,62,66,46,67], [(3,'garden',5,'bridge'),(1,'vault',-4,'hall')]),
    ('Split Springs',
     [(20,16,'LS'),(40,16,'HE'),(20,36,'BN'),(-40,-8,'HS'),
      (-40,12,'DW'),(-20,12,'GE'),(-40,32,'HN')],
     [(-8,-32,18,12),(44,-24,9,14)], (-17,42), (-44,-37),
     [78,73,49,68,85,82,48,56], [(2,'vault',-5,'hall'),(0,'garden',5,'bridge'),(3,'spire',7,'pass')])
]

def estate(c):
    return estates[c.seed % len(estates)]

def drawing(c):
    _, wings, pools, fountain, maze, radii, arms = estate(c)
    rooms = {(x,y):code[0] for x,y,code in wings}
    axes = dict(N=(0,1), S=(0,-1), E=(1,0), W=(-1,0))
    doors = {((x,y),axes[d]) for x,y,code in wings for d in code[1:]}
    if c.seed % 5 == 3:
        doors.add(((0,12),axes['N']))
        doors.add(((0,52),axes['S']))
    return rooms, doors

def obstacles(c):
    _, wings, pools, fountain, maze, *_ = estate(c)
    x = next(x for x,y,k in wings if k.startswith('L'))
    return pools + [(*fountain,9,9),(*maze,12,13),(x,-13,4,4)]

def boundary(c):
    *_, radii, arms = estate(c)
    rng = Random(c.seed*113)
    return 'garden', arms, [r+rng.uniform(0,9) for r in radii]

def lily_crossing(b, p, q, run, gap, span, section):
    """Split a long bridge around a freestanding, terrain-rooted lotus pier."""
    from .perimeter import between, profile
    from math import hypot
    dx,dy=(q[0]-p[0])/run,(q[1]-p[1])/run
    radius=3
    lo=.5-(radius+gap)/run
    hi=1-lo
    span(0,lo)
    span(hi,1)
    b.emit(section(lo)[::-1],14)
    b.emit(section(hi),14)
    x,y,z=between(p,q,.5)
    rim=[(x+dx*u-dy*v,y+dy*u+dx*v,0) for u,v in
         [(3,-1.6),(3,1.6),(1.6,3),(-1.6,3),(-3,1.6),(-3,-1.6),(-1.6,-3),(1.6,-3)]]
    root=[between((x,y,0),a,.8) for a in rim]
    b.holes.append(root)
    profile(b.emit,root,(x,y,0),[(.85,z*.15,0),(.61,z*.68,3),
             (1.25,z*.92,2),(1.25,z,14),(.98,z,16)],20)
    for a,d in ((between(p,q,lo),(x-3*dx,y-3*dy,z)),((x+3*dx,y+3*dy,z),between(p,q,hi))):
        assert hypot(a[0]-d[0],a[1]-d[1])<=getattr(b.c,'jump',3.5)
        b.jumps.append((a,d))

# Traverse the gaps between the buildings and the water. The first and last
# poses frame the return glide. Other seeds use the free-route solver.
walks = [
    [(-41,-17),(-19,-19),(0,-23),(24,-18),(44,-15),(53,6),(45,32),
     (24,45),(19,65),(-7,71),(-29,53),(-45,31),(-50,4)],
    [(-65,2),(-62,-18),(-38,-21),(-14,-24),(8,-22),(26,-22),(52,-22),
     (71,-9),(77,12),(62,33),(60,54),(37,61),(14,46),(-11,41),
     (-30,59),(-56,60),(-69,34),(-68,17)],
    [(-4,8),(12,10),(15,30),(12,49),(-4,66),(-24,77),(-45,62),(-51,37),
     (-48,11),(-48,-14),(-24,-24),(-13,-10)],
    [(-18,-9),(-41,-5),(-52,15),(-43,38),(-43,64),(-21,81),
     (6,83),(34,74),(48,52),(44,30),(51,9),(38,-5),(17,-10),(0,-23)],
    [(0,6),(0,26),(1,51),(28,61),(53,43),(67,21),(68,-5),
     (68,-27),(52,-47),(29,-44),(20,-25),(1,-9)]
]

def promenade(c):
    if (c.seed//5)%2:
        return None
    points=walks[c.seed%5]
    rng=Random(c.seed*73)
    points=[(x+rng.uniform(-.6,.6),y+rng.uniform(-.6,.6)) for x,y in points]
    if c.seed//10%2:points.reverse()
    return points
