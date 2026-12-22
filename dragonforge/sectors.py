"""Solid sector modelling. A column can contain any number of stacked rooms."""
from itertools import product
from collections import deque
from random import Random
import numpy as np

# Sector coordinates measure floor centres. Intervals are bottom inclusive.
N=52
Z=10
AIR=-1
ROCK=9
STONE=0
LIME=16
GRASS=7
DARK=10
WATER=12
WOOD=5
GOLD=14
BAND=17
GLASS=15
ROOF=4

class Quarry:
    def __init__(self,c):
        self.c=c
        self.r=Random(c.seed*919+c.index*149)
        self.vol=np.full((2*N+1,2*N+1,42),AIR,np.int8)
        self.x,self.y=np.mgrid[-N:N+1,-N:N+1]
        self.h=self.r.choice([-1,1])
        self.a=self.r.randint(0,4)
        self.b=self.r.randint(0,5)
        self.phase=self.r.random()*6.28
        self.entry=(0,-19,0)
        self.goal=(0,17,0)
        self.water=[]
        self.step=min(1.,getattr(c,'jump_height',1.1)*.89)
        self.pitch=min(2.,getattr(c,'jump',3.5)*.78)

    def rect(self,x,y,w,d):
        return (abs(self.x-x)<=w)&(abs(self.y-y)<=d)

    def oval(self,x,y,w,d=None):
        return ((self.x-x)/w)**2+((self.y-y)/(d or w))**2<=1

    def path(self,points,width):
        field=np.zeros_like(self.x,bool)
        for (x,y),(u,v) in zip(points,points[1:]):
            dx,dy=u-x,v-y
            t=np.clip(((self.x-x)*dx+(self.y-y)*dy)/max(1,dx*dx+dy*dy),0,1)
            field|=(self.x-x-dx*t)**2+(self.y-y-dy*t)**2<=width**2
        return field

    def fill(self,mask,lo,hi,t):
        self.vol[mask,Z+lo:Z+hi]=t

    def block(self,x,y,w,d,lo,hi,t):
        self.fill(self.rect(x,y,w,d),lo,hi,t)

    def floor(self,mask,z,t):
        self.fill(mask,-7,z,t)

    def pool(self,mask,z=0):
        self.fill(mask,z-1,z,WATER)
        self.water.append(mask)

    def cliffs(self,shape,z=0,t=GRASS,depth=4,height=9):
        # Draw shelves outwards from the actual valley rather than enclosing
        # the site's bounding rectangle. Variable erosion leaves open views.
        x,y=self.x,self.y
        f=self.phase
        relief=np.sin(.33*x+f)+np.cos(.28*y-f)+.6*np.sin(.51*y+.33*x)
        rim=shape.copy()
        for j in range(depth):
            rim=grow(rim)
            band=rim&~shape
            self.floor(band,z,ROCK)
            for level in range(1,height+6):
                mask=band&(height*(j+1)/depth+relief*2>=level)
                self.fill(mask,z+level-1,z+level,ROCK)
        self.floor(shape,z,t)

    def stairs(self,x,y,dx,dy,n,lo=0,width=1,t=LIME):
        for j in range(n):
            self.block(x+j*dx,y+j*dy,abs(dy)*width,abs(dx)*width,lo,lo+j+1,t)

    def col(self,x,y,h,z=0,t=STONE):
        self.block(x,y,0,0,z,z+h,t)
        for k in (z,z+h-1):
            self.block(x,y,0,0,k,k+1,BAND)

    def hall(self,x,y,w,d,z,h,t=STONE,roof=ROOF):
        self.floor(self.rect(x,y,w,d),z,LIME)
        self.block(x,y,w,d,z,z+h,t)
        self.block(x,y,w-1,d-1,z,z+h,AIR)
        self.block(x,y,w,d,z+h,z+h+1,roof)
        self.block(x,y,w,d,z+h-1,z+h,BAND)

    def portal(self,x,y,dx=0,z=0):
        self.block(x,y,1-dx,dx,z,z+4,AIR)
        self.block(x,y,0,0,z+4,z+5,AIR)

    def dome(self,x,y,r,z,t=3):
        for j in range(r+1):
            self.fill(self.oval(x,y,max(.6,(r*r-j*j)**.5)),z+j,z+j+1,t if j else BAND)

    def tower(self,x,y,r,h,t=STONE,roof=3):
        m=self.oval(x,y,r)
        self.floor(m,h,t)
        self.fill(m,h-1,h,BAND)
        self.dome(x,y,r,h,roof)

    def pavilion(self,x,y,r=3,z=0):
        for i in (-r+1,r-1):
            for j in (-r+1,r-1):self.col(x+i,y+j,5,z)
        self.dome(x,y,r,5+z)

    def arcade(self,x,y,n,axis,z=0,h=6,t=STONE):
        for j in range(n+1):
            self.col(x+4*j*axis,y+4*j*(1-axis),h,z,t)
            if j==n:break
            for k in range(1,4):
                self.block(x+(4*j+k)*axis,y+(4*j+k)*(1-axis),0,0,z+h-1-(k!=2),z+h,t)
        self.block(x+2*n*axis,y+2*n*(1-axis),2*n*axis,2*n*(1-axis),z+h,z+h+1,BAND)

    def passage(self,points,w=1,z=0):
        m=self.path(points,w)
        self.floor(grow(m),z,DARK)
        self.fill(grow(m),z,z+5,STONE)
        self.fill(m,z,z+4,AIR)

    def finish(self):
        repair(self.vol)
        self.reached=reachable(self)
        if not self.reached:
            raise ValueError('Ground route obstructed')

def grow(m):
    return m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)

def reachable(q):
    # Search actual stacked walking surfaces including water and stairs.
    solid=q.vol>=0
    free=solid & ~np.roll(solid,-1,2) & ~np.roll(solid,-2,2)
    def cell(p):return (p[0]+N,p[1]+N,p[2]+Z-1)
    a=cell(q.entry)
    end=cell(q.goal)
    if not free[a] or not free[end]:return False
    todo=deque([a])
    free[a]=False
    while todo:
        x,y,z=todo.popleft()
        if (x,y,z)==end:return True
        for u,v in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            for h in (z,z+1,z-1):
                if free[u,v,h] and not solid[u,v,z+2] and not solid[x,y,h+2]:
                    free[u,v,h]=False
                    todo.append((u,v,h))
    return False

def repair(vol):
    # Edge-only and point-only contacts have no valid manifold surface.
    # Thicken one incident sector at each ambiguous contact, then recheck.
    for _ in range(48):
        changed=False
        for axis in range(3):
            a=np.moveaxis(vol,axis,2)
            p,q,r,s=a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]
            for u,v,w,t in ((p,q,r,s),(q,r,s,p)):
                bad=(u>=0)&(w>=0)&(v<0)&(t<0)
                if bad.any():
                    v[bad]=u[bad]
                    changed=True
        if changed:continue
        # A mixed cube without checkerboard faces is ambiguous only if
        # the two opposite corners are the sole solid or empty pair.
        views=[vol[i:i+vol.shape[0]-1,j:j+vol.shape[1]-1,k:k+vol.shape[2]-1]
               for i,j,k in product(range(2),repeat=3)]
        count=sum((v>=0).astype(np.uint8) for v in views)
        for i in range(4):
            v,w=views[i],views[7-i]
            bad=(count==2)&(v>=0)&(w>=0)
            if bad.any():
                views[i^1][bad]=v[bad]
                changed=True
            bad=(count==6)&(v<0)&(w<0)
            if bad.any():
                v[bad]=views[i^1][bad]
                changed=True
        if not changed:return
    raise ValueError('Unresolved sector contact')

def surface(q):
    """Collect exposed faces, weld, keep the exterior shell and soften rock."""
    vol=q.vol
    groups=[]
    for axis in range(3):
        for sign in (-1,1):
            mask=(vol>=0)&(np.roll(vol,-sign,axis)<0)
            pos=np.argwhere(mask)
            mat=vol[mask].copy()
            if axis!=2:
                mat[mat==WATER]=ROCK
                mat[mat==GRASS]=8
            elif sign<0:mat[:]=DARK
            else:mat[mat==ROCK]=8 if q.c.index in (1,3,4,6,10) else ROCK
            pos[:,axis]+=int(sign>0)
            u,v=np.eye(3,dtype=int)[[(axis+1)%3,(axis+2)%3]]
            face=np.stack([pos,pos+u,pos+u+v,pos+v],axis=1)
            groups.append((face if sign>0 else face[:,::-1],mat))
    raw=np.concatenate([a for a,t in groups])
    tiles=np.concatenate([t for a,t in groups])
    verts,idx=np.unique(raw.reshape(-1,3),axis=0,return_inverse=True)
    faces=idx.reshape(-1,4)
    # Remove sealed voids and isolated scraps, never join overlapping solids.
    incident=[[] for _ in verts]
    for i,f in enumerate(faces.tolist()):
        for k in f:incident[k].append(i)
    used=set()
    largest=set()
    for start in range(len(faces)):
        if start in used:continue
        stack=[start]
        seen=set()
        while stack:
            j=stack.pop()
            if j in seen:continue
            seen.add(j)
            for k in faces[j]:stack.extend(incident[k])
        used.update(seen)
        if len(seen)>len(largest):largest=seen
    keep=sorted(largest)
    faces,tiles=faces[keep],tiles[keep]
    points=verts.astype(float)-[N+.5,N+.5,Z]
    fixed=points.copy()
    soft=np.ones(len(points),bool)
    soft[faces[~np.isin(tiles,[7,8,9,12,10])]]=False
    water=np.zeros(len(points),bool)
    water[faces[tiles==12]]=True
    src=faces.ravel()
    dst=np.roll(faces,-1,axis=1).ravel()
    degree=np.maximum(np.bincount(src,minlength=len(points)),1)
    for _ in range(5):
        avg=np.stack([np.bincount(src,weights=points[dst,k],minlength=len(points))/degree for k in range(3)],axis=1)
        points+=np.where(soft[:,None],.59,.05)*(avg-points)
        points=fixed+np.clip(points-fixed,-.42,.42)
    points[water,2]=fixed[water,2]
    points*= [q.pitch,q.pitch,q.step]
    coords=list(map(tuple,points.tolist()))
    for f,t in zip(faces.tolist(),tiles.tolist()):
        yield tuple(coords[k] for k in f),t

def underpass(q):
    """Bore a seeded return route between two dry, level strips.
    The lower passage stays within existing foundations, with three units
    of headroom, a continuous ceiling and a full sector of supporting rock.
    """
    v=q.vol
    base=(v[:,:,Z-6:Z]>=0).all(2)
    dry=base&(v[:,:,Z-1]!=WATER)&(v[:,:,Z:Z+3]<0).all(2)
    for x,y,_ in (q.entry,q.goal):
        dry[q.rect(x,y,2,2)]=False
    safe=~grow(~base)
    choices=[]
    for axis in (0,1):
        strip=dry.copy()
        for j in range(-3,4):
            for k in (-1,0,1):
                strip&=np.roll(dry,(j,k),(axis,1-axis))
        for x,y in np.argwhere(strip).tolist():
            choices.append((x,y,axis))
    q.r.shuffle(choices)
    for x,y,axis in choices[:32]:
        for u,w,other in choices[:80]:
            if axis!=other or not 13<=abs(x-u)+abs(y-w)<=46:continue
            if axis==1:x0,y0,x1,y1=y,x,w,u
            else:x0,y0,x1,y1=x,y,u,w
            if x1-x0<12:continue
            mid=q.r.randint(x0+5,x1-5)
            def mask(a,b,c,d):
                path=q.path([(a-N,b-N),(c-N,d-N)],1)
                return path.T if axis else path
            tunnel=mask(x0+2,y0,mid,y0)|mask(mid,y0,mid,y1)|mask(mid,y1,x1-2,y1)
            if (tunnel&~safe).any():continue
            q.fill(tunnel,-5,-2,AIR)
            for center,row,sign in [(x0,y0,1),(x1,y1,-1)]:
                for j in range(6):
                    a=center+sign*(j-3)
                    if axis:q.block(row-N,a-N,1,0,-min(j+1,5),0,AIR)
                    else:q.block(a-N,row-N,0,1,-min(j+1,5),0,AIR)
            return True
    return False
