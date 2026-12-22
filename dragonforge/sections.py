from math import sin,cos,pi,hypot

def vault(b,rect,k,rise,skin):
    left,front,right,back=rect
    eye,lining,ribs=.25,21,5
    cx,cy=(left+right)/2,(front+back)/2
    rx,ry=(right-left)/2,(back-front)/2
    rim=([(x,front) for x in range(left,right)] +
         [(right,y) for y in range(front,back)] +
         [(x,back) for x in range(right,left,-1)] +
         [(left,y) for y in range(back,front,-1)])
    # Project the rectangular opening to a drum. Every edge of the opening
    # is consumed exactly once on each side of the roof.
    unit=[]
    for x,y in rim:
        a,h=(x-cx)/rx,(y-cy)/ry
        unit.append((a/hypot(a,h),h/hypot(a,h)))
    upper=[(x,y,5*k) for x,y in rim]
    lower=[(x,y,5*k-.5) for x,y in rim]
    def strip(a,c,t,inside=False,rib=False):
        for i in range(len(a)):
            points=[a[i-1],a[i],c[i],c[i-1]]
            b.emit(points[::-1] if inside else points,14 if rib and i%ribs==0 else t)
    steps=4+b.c.geometry
    bands=[(.94,.018,17),(.88,.12,2),(.82,.16,14)]
    for j in range(1,steps+1):
        a=pi*.5*j/steps
        radius=eye+(.82-eye)*cos(a)
        height=.16+.78*sin(a)
        if b.c.index in (2,5):height=.16+.78*j/steps
        bands.append((radius,height,skin))
    bands.extend([(eye*.94,.955,14),(eye*.82,1,17)])
    for j,(r,h,t) in enumerate(bands):
        outside=[]
        inside=[]
        for i,(dx,dy) in enumerate(unit):
            ripple=1
            if b.c.index in (1,3,6):
                ripple+=.009*sin(i*2.4)*sin(pi*h)
            x=cx+dx*r*rx*ripple
            y=cy+dy*r*ry*ripple
            z=5*k+h*rise
            outside.append((x,y,z))
            inside.append((x,y,z-.5))
        strip(upper,outside,t,rib=3<=j<3+steps and b.c.index not in (1,3,6))
        strip(lower,inside,lining if j>=3 else 2,True)
        upper,lower=outside,inside
    strip(upper,lower,14)

def spiral(b,x,y):
    """Half-turn ribbon with an open underside, welded to both landings."""
    loops=[]
    for i in range(17):
        row=[]
        for radius in (5,4,3):
            if i<=1:u,v=i,-radius
            elif i<=4:u,v=1+(i-1)*(radius-1)/3,-radius
            elif i<=12:u,v=radius,(i-8)*radius/4
            else:u,v=(16-i)*radius/4,radius
            top=0 if not i else .5+4.5*(i-1)/15
            row.append(((x+u,y+v,top),(x+u,y+v,max(0,top-.5))))
        loops.append(row)
    for i,(a,c) in enumerate(zip(loops,loops[1:])):
        for j in (0,1):
            b.emit([a[j][0],c[j][0],c[j+1][0],a[j+1][0]],5)
            if i:b.emit([a[j+1][1],c[j+1][1],c[j][1],a[j][1]],10)
        for j in (0,2):
            side=[a[j][1],c[j][1],c[j][0]]
            if i:side.append(a[j][0])
            b.emit(side[::-1] if j else side,2)

def well(b,x,y):
    """Raised octagonal coping, with a continuous open throat to the cellar."""
    prev=None
    for size,z,t in [(2.5,0,0),(2.25,.2,1),(2.12,1.15,0),(2.25,1.32,2),
                     (2.25,1.55,14),(1.6,1.55,1),(1.5,0,10)]:
        n=12 if size==1.5 and not z else 20
        ring=[]
        for i in range(n):
            edge,u=divmod(i,n//4)
            a,c=(-size+u*2*size/(n//4),-size)
            for _ in range(edge):a,c=-c,a
            if z:
                scale=size/hypot(a,c)
                a*=scale;c*=scale
            ring.append((x+.5+a,y+.5+c,z))
        if prev:
            i=j=0;m=len(prev)
            while i<m or j<n:
                u,v=(2*i+1)*n,(2*j+1)*m
                pts=[prev[i%m]]
                if u<=v:
                    i+=1;pts.append(prev[i%m])
                if v<=u:pts.append(ring[(j+1)%n])
                pts.append(ring[j%n])
                if v<=u:j+=1
                b.emit(pts,t)
        prev=ring
