"""World plans are measured in scene units. Each district has its own
outline, elevation, and architectural program. Routes can cross or merge."""
from random import Random
from math import hypot, sin, cos, pi
from types import SimpleNamespace
names=['Hotel Gardens','Mummy Mau Mall','Swamp Tomb']
sites=[
([(0,-55,22,16,0,'orchard'),(-34,-19,25,24,1,'maze'),(16,-16,26,21,0,'pond'),
 (0,44,54,38,4,'hotel'),(-62,20,16,17,2,'gazebo'),(55,-17,18,16,3,'stones')],
 ['01320','143','253']),
([(0,-49,16,12,0,'yard'),(0,0,68,51,0,'mall')],['01']),
([(-34,-60,19,17,2,'reeds'),(-43,-16,26,22,4,'stones'),(11,-20,29,24,1,'falls'),
 (24,45,42,34,-6,'tomb'),(-39,35,20,21,8,'ridge'),(58,-11,16,19,4,'palms')],
 ['0143250','12','42'])]

def generate(c):
    rng=Random(6719*c.index+c.seed)
    drawing,paths=sites[c.index]
    districts=[]
    if c.index==1:
        w,d=rng.choice([(35,30),(39,27),(43,34)])
        return SimpleNamespace(c=c,rng=rng,districts=[(0,0,w,d,0,'mall')],
            phase=rng.random()*6,anchor=rng.choice([(),(0,),(7,),(0,7)]),edges=[],enclosed=False,pitch=1,step=1)
    flip=rng.choice([-1,1])
    for x,y,w,d,h,kind in drawing:
        # Swing whole wings around the main space, preserving local proportions.
        turn=rng.uniform(-.14,.14)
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
    enclosed=False
    return SimpleNamespace(c=c,rng=rng,districts=districts,edges=edges,enclosed=enclosed,
                           phase=rng.uniform(0,2*pi),pitch=1,step=1)
