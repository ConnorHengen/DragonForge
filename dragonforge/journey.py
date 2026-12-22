"""Find a high route around a real landmark before building any faces."""
from math import cos,sin,pi,hypot,dist
from random import Random
from heapq import heappop,heappush
import numpy as np

# Reserved footprints in the same coordinates as the landscape drawings.
# (x,y,half width,half depth). Include the garden well and the maze.
reserves=[
 [(-19,3,9,9)]+[(x,y,3,3) for x in (-11,11) for y in (-13,19)],
 [(0,60,13,10)],[(0,-40,38,5)],
 [(x,30,8,7) for x in (-67,-48,48,68)],
 [(-12,-41,20,10),(48,9,9,9),(26,-36,10,13),(0,-13,4,4)],
 [(x,-10,7,7) for x in (-25,0,25)],
 [(-6,76,12,10),(-29,50,10,9),(-28,-29,9,8)],
 [(7,-22,14,5),(-12,-7,3,12),(29,-7,3,12)],
 [(-21,-12,12,9),(21,-12,12,9),(0,64,9,9)],
 [(28,-36,19,13)],[(-8,-22,14,5),(-50,12,4,14),(46,12,4,14)],
 [(x,-2,5,5) for x in (-28,0,28)],
 [(-29,47,10,10),(-41,20,7,7)],
 [(x,18,8,7) for x in (-76,-55,55,76)]]

def reserved(c):
    if c.index==4:
        from .hotel import obstacles
        return obstacles(c)
    return reserves[c.index]

def free_space(coast,obstacles,margin):
    # One-unit conservative clearance mask for planning only. No raster
    # vertices are ever transferred into the mesh.
    x,y=np.mgrid[-200:201,-200:201]
    angle=(np.arctan2(y,x)*30/pi+.5)%60
    radius=np.array([hypot(a,b) for a,b,_ in coast])
    j=angle.astype(int)%60
    limit=np.minimum(radius[j],radius[(j+1)%60])
    valid=np.hypot(x,y)<limit-margin
    for a,b,w,d in obstacles:
        valid&=(abs(x-a)>w+margin)|(abs(y-b)>d+margin)
    return valid

def graph(plan,c,rng,margin):
    rooms,_,_,_,coast,*_=plan
    obstacles=reserved(c)+[(x,y,12,12) for x,y in rooms]
    mask=free_space(coast,obstacles,margin)
    candidates=np.argwhere(mask)-200
    chosen=rng.sample(range(len(candidates)),min(440,len(candidates)))
    p=candidates[chosen].astype(float)
    p+=np.array([(rng.uniform(-.38,.38),rng.uniform(-.38,.38)) for _ in chosen])
    dx=p[:,0,None]-p[:,0]
    dy=p[:,1,None]-p[:,1]
    lengths=np.hypot(dx,dy)
    a,b=np.where(np.triu((lengths>16)&(lengths<33)))
    valid=np.ones(len(a),bool)
    for t in np.linspace(.04,.96,17):
        u,v=np.rint(p[a]*(1-t)+p[b]*t).astype(int).T
        valid&=mask[u+200,v+200]
    adj=[[] for _ in chosen]
    for i,j in zip(a[valid].tolist(),b[valid].tolist()):
        d=float(lengths[i,j])
        cost=(d+3)*rng.uniform(.9,1.12)
        adj[i].append((j,cost))
        adj[j].append((i,cost))
    return p.tolist(),adj

def path(points,adj,start,end,allowed):
    queue=[(0,start)]
    costs={start:0}
    parent={}
    while queue:
        cost,i=heappop(queue)
        if cost!=costs[i]:continue
        if i==end:
            result=[end]
            while result[-1]!=start:result.append(parent[result[-1]])
            return result[::-1]
        for j,w in adj[i]:
            if not allowed[j] or cost+w>=costs.get(j,1e9):continue
            costs[j]=cost+w
            parent[j]=i
            heappush(queue,(cost+w,j))
    return []

def circuit(c,plan):
    rng=Random(9109*c.seed+617*c.index)
    focus=list(plan[0])+[(x,y) for x,y,*_ in reserved(c)]
    for margin in (13,11) if c.index==0 else (11,9):
        points,adj=graph(plan,c,rng,margin)
        for attempt in range(120):
            x,y=rng.choice(focus) if attempt%3 else (0,0)
            a=rng.random()*2*pi
            u,v=cos(a),sin(a)
            along=[(p-x)*u+(q-y)*v for p,q in points]
            across=[(q-y)*u-(p-x)*v for p,q in points]
            # Connect the two ends on opposite sides of the selected district.
            ends=[]
            for sign in (-1,1):
                pool=[i for i,t in enumerate(along) if sign*t>25 and abs(across[i])<7 and adj[i]]
                if not pool:break
                ends.append(max(pool,key=lambda i:sign*along[i]+rng.uniform(-37,0)))
            if len(ends)!=2:continue
            halves=[]
            for sign in (1,-1):
                allowed=[sign*t>9 and hypot(along[i],t)>34 and along[ends[0]]-9<along[i]<along[ends[1]]+9 for i,t in enumerate(across)]
                for i in ends:
                    for k,_ in adj[i]:
                        if abs(along[k]-along[i])>1.05*abs(across[k]-across[i]):allowed[k]=False
                    allowed[i]=True
                half=path(points,adj,*ends,allowed)
                if not half:break
                halves.append(half)
            if len(halves)!=2:continue
            loop=[tuple(points[i]) for i in halves[0][:-1]+halves[1][:0:-1]]
            if len(loop)<7:continue
            # Reject hairpins and any non-neighbour too close to a crossing.
            def safe():
                for i,p in enumerate(loop):
                    q=loop[i-1]
                    r=loop[i-2]
                    if dist(p,r)**2<dist(q,r)**2+dist(p,q)**2-.7*dist(q,r)*dist(p,q):return False
                    dx,dy=q[0]-p[0],q[1]-p[1]
                    for s in loop:
                        if s in (p,q):continue
                        t=max(0,min(1,((s[0]-p[0])*dx+(s[1]-p[1])*dy)/(dx*dx+dy*dy)))
                        if hypot(s[0]-p[0]-dx*t,s[1]-p[1]-dy*t)<13:return False
                return True
            if not safe():continue
            choices=[i for i,p in enumerate(loop) if dist(p,loop[i-1])<26]
            if not choices:choices=[min(range(len(loop)),key=lambda i:dist(loop[i],loop[i-1]))]
            k=rng.choice(choices)
            route=loop[k:]+loop[:k]
            return route if rng.randrange(2) else route[::-1]
    return None
