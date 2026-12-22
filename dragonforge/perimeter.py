"""Shared drafting operations. Rectangles use half-open bounds in two-metre bays.
Even sections are occupied walls, odd sections are floor/ceiling slabs.
"""
from math import hypot, sin, cos, pi
from random import Random

def cells(rect):
    a,b,c,d=rect
    return ((x,y) for x in range(a,c) for y in range(b,d))

def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

class Plan:
    def __init__(self,c):
        self.c=c
        self.r=Random(c.seed*97+c.index)
        self.pick=self.r.choice
        self.roll=self.r.randint
        self.solid={}
        self.floor={}
        self.props=[]
        self.domes=[]
        self.ramps=[]
        self.round=[]
        self.spirals=[]
        self.well=None
        self.furniture={}
        self.routes=[]
        self.falls=set()
        self.bend=lambda x,y:(x,y)
        self.grade=lambda x,y:0
        self.cliffs=[]
        self.detail=c.decor

    def site(self,w,h,tile,wall,rise,depth=4):
        self.w,self.h,self.ground,self.rock,self.rise,self.depth=w,h,tile,wall,rise,depth
        self.phase=self.r.random()*6.28
        self.skew=self.r.uniform(-.09,.09)
        self.block((0,0,w,h),-3,0,wall)

    def block(self,rect,lo,hi,t):
        for x,y in cells(rect):
            for z in range(lo,hi):
                if t is None:self.solid.pop((x,y,z),None)
                else:self.solid[x,y,z]=t

    def paint(self,rect,t,k=0):
        for x,y in cells(rect):self.floor[x,y,k]=t

    def cut(self,rect,k=0):
        self.block(rect,2*k,2*k+1,None)

    def wall(self,rect,t=0,k=0):
        self.block(rect,2*k,2*k+1,t)

    def slab(self,rect,t=1,k=1):
        self.block(rect,2*k-1,2*k,t)

    def shell(self,rect,t=0,roof=4,k=0):
        # Only the perimeter of this room is occupied.
        a,b,c,d=rect
        self.wall((a,b,c,b+1),t,k)
        self.wall((a,d-1,c,d),t,k)
        self.wall((a,b+1,a+1,d-1),t,k)
        self.wall((c-1,b+1,c,d-1),t,k)
        self.slab(rect,roof,k+1)
        self.paint((a+1,b+1,c-1,d-1),16,k)

    def ramp(self,x,y,k=0):
        # Two bays of rise, an open side aisle and a solid landing pier.
        self.ramps.append((x,y,k))
        self.cut((x-1,y-1,x+3,y+11),k)
        self.block((x-1,y,x+3,y+9),2*k+1,2*k+2,None)
        self.wall((x,y+9,x+2,y+10),0,k)
        self.slab((x,y+9,x+2,y+10),1,k+1)

    def feature(self,x,y,kind,r=1,k=0):
        self.props.append((x,y,kind,r,k))

    def skylight(self,rect,k,rise,t):
        self.block(rect,2*k-1,2*k,None)
        self.domes.append((rect,k,rise,t))

    def pond(self,x,y,a,b,water=12):
        for i,j in cells((x-a,y-b,x+a,y+b)):
            if ((i+.5-x)/a)**2+((j+.5-y)/b)**2<=1:
                self.floor[i,j,0]=water

    def grove(self,pts):
        for x,y in pts:self.feature(x,y,'tree')

    def route(self,pts,width=2,t=16):
        self.routes.append(pts)
        for (x,y),(a,b) in zip(pts,pts[1:]):
            n=max(abs(a-x),abs(b-y),1)
            for i in range(n+1):
                u=round(x+(a-x)*i/n)
                v=round(y+(b-y)*i/n)
                self.paint((u-width//2,v-width//2,u+(width+1)//2,v+(width+1)//2),t)

    def maze(self,x,y,n,m,t,carve=False):
        # Seeded depth-first spanning tree. Every cell has a return route.
        rect=(x,y,x+3*n+1,y+3*m+1)
        self.wall(rect,t)
        seen={(0,0)}
        stack=[(0,0)]
        while stack:
            i,j=stack[-1]
            u=x+1+3*i
            v=y+1+3*j
            self.cut((u,v,u+2,v+2))
            opts=[(a,b) for a,b in ((i-1,j),(i,j+1),(i+1,j),(i,j-1))
                  if 0<=a<n and 0<=b<m and (a,b) not in seen]
            if not opts:
                stack.pop()
                continue
            a,b=self.pick(opts)
            seen.add((a,b))
            stack.append((a,b))
            self.cut((min(u,x+1+3*a),min(v,y+1+3*b),max(u,x+1+3*a)+2,max(v,y+1+3*b)+2))
        self.cut((x,y+1,x+1,y+3))
        self.cut((x+3*n,y+3*m-2,x+3*n+1,y+3*m))
        if carve:self.slab(rect,10)

    def finish(self):
        # A diagonal-only contact is not a joint. Close the inside corner on
        # the solid side before extracting faces, never weld nearby vertices.
        from collections import deque
        s=self.solid
        # Check reachability from the open sky through room and shaft cells.
        # A leftover sealed bay is filled before constructing the shell.
        top=max(k for x,y,k in s)+1
        air={(x,y,k) for x in range(self.w) for y in range(self.h)
             for k in range(-2,top+1) if (x,y,k) not in s}
        q=deque([(0,0,top)])
        air.remove((0,0,top))
        while q:
            x,y,z=q.pop()
            for v in ((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z-1),(x,y,z+1)):
                if v in air:air.remove(v);q.append(v)
        for v in sorted(air):s[v]=self.rock
        q=deque(s)
        while q:
            p=q.popleft()
            for i,j in ((0,1),(1,2),(0,2)):
                for a in (-1,1):
                    e=list(p);e[i]+=a;e=tuple(e)
                    if e in s:continue
                    for b in (-1,1):
                        f=list(p);f[j]+=b;f=tuple(f)
                        if f in s:continue
                        g=list(e);g[j]+=b;g=tuple(g)
                        if g in s:
                            fill=f if j==2 and f[2]%2 else e
                            s[fill]=s[p];q.append(fill)
                            break
        # Reserve exposed patches for sockets and ramp transitions.
        self.sockets={}
        self.reserved=set()
        for x,y in self.spirals:
            self.reserved.update((x,y+i,0) for i in (-5,-4))
        if self.well:
            x,y=self.well
            self.reserved.update((i,j,0) for i,j in cells((x-2,y-2,x+3,y+3)))
        for x,y,k in self.ramps:
            self.reserved.update((i,j,k) for i,j in cells((x,y,x+2,y+9)))
        for x,y,kind,r,k in self.props:
            patch={(i,j,k) for i,j in cells((x-r,y-r,x+r+1,y+r+1))}
            if patch & self.reserved:continue
            if any((i,j,2*k-1) not in s or any((i,j,z) in s for z in range(2*k,10)) for i,j,_ in patch):continue
            self.reserved.update(patch)
            self.sockets[x,y,k]=(kind,r)
        self.water=set()
        for x,y,k in self.floor:
            if self.floor[x,y,k]==12:self.water.add((x,y))
