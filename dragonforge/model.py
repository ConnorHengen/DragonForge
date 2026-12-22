"""Convert a connected set of constraints into faceted terrain and architectural lofts."""
import numpy as np
from math import pi,cos,sin,atan2,hypot
from .sectors import boundary, ROCK,GRASS,WATER,STONE,ROOF,BAND,GOLD,GLASS

def fit(q,p,f,t):
    # Reconstruct a vertex for each mixed cell from solid/air crossing
    # samples. Keep horizontal shores, landings and masonry datums fixed.
    src=f.ravel()
    def total(a):
        return np.bincount(src,weights=a,minlength=len(p))
    count=np.maximum(total(None),1)
    def tag(types):
        flag=np.zeros(len(p),bool)
        flag[f[np.isin(t,types)]]=True
        return flag
    terrain=tag([7,8,9])
    water=tag([WATER])
    stone=tag([0,16,17,2,15,5,4,14,3,23])
    earth=terrain&~stone
    center=p[f].mean(1)
    mid=np.column_stack([total(np.repeat(c,4))/count for c in center.T])
    normal=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,1]])
    gradient=np.column_stack([total(np.repeat(c,4))/count for c in normal.T])
    dst=np.roll(f,-1,axis=1).ravel()
    def field(values):
        return np.column_stack([total(c[dst])/count for c in values.T])
    # Fit an extended tangent plane through nearby samples. Concave and
    # convex cliff breaks get different widths. Preserve narrow passages.
    target=mid.copy()
    g=gradient.copy()
    for _ in range(5):
        target=.16*mid+.84*field(target)
        g=.25*gradient+.75*field(g)
    norm=np.linalg.norm(g,axis=1)
    g/=np.maximum(norm[:,None],.001)
    offset=np.sum((target-p)*g,axis=1)
    delta=target-p
    foot=np.clip((p[:,2]+1)/8,0,1)
    drift=.12*np.sin(p[:,0]*.56+p[:,1]*.37+q.phase)+.1*np.cos(p[:,1]*.83-p[:,2]*.47)
    delta+=g*(.65*offset+drift+.19-.37*foot)[:,None]
    delta[:,2]+=foot*(.24*np.sin(p[:,0]*.41)+.28*np.sin(p[:,1]*.57))
    out=p.copy()
    out[earth]+=np.clip(delta[earth],-.46,.46)
    out[water,:2]=p[water,:2]+np.clip(target[water,:2]-p[water,:2],-.4,.4)
    out[water,2]=p[water,2]
    # Hand-set bevel widths on convex architecture, including cornices.
    corner=(np.abs(gradient)>.001).sum(1)>1
    hard=corner&stone&~water
    out[hard]+=.33*(mid[hard]-p[hard])
    x,y,z=p.T
    # Replace successions of shallow cliff steps with a single height
    # profile per exposed column. Keep stacked rooms and bridge spans
    # separate. Warp monotonically so buried passages keep their clearance.
    from .sectors import N,Z
    vol=q.vol
    solid=vol>=0
    height=vol.shape[2]-np.argmax(solid[:,:,::-1],axis=2)-Z
    filled=solid.any(axis=2)
    i,j=np.indices(height.shape)
    skin=vol[i,j,height+Z-1]
    land=filled & np.isin(skin,[7,9]) & (solid.sum(2)==height+7)
    def corners(grid):
        a=np.pad(grid,1)
        return np.stack([a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]])
    solid4=corners(filled)
    strata=corners(height)
    low=np.min(np.where(solid4,strata,99),axis=0)
    top=np.max(np.where(solid4,strata,-99),axis=0)
    count4=solid4.sum(0)
    exposed=(corners(land).sum(0)==count4)&(count4>0)
    mean=(strata*solid4).sum(0)/np.maximum(count4,1)
    U,V=(p[:,:2]+N+.5).astype(int).T
    lo,hi=low[U,V],top[U,V]
    exposed[U[stone|water],V[stone|water]]=False
    from .sectors import grow
    exposed&=~grow(corners(filled&~land).any(0))
    active=exposed[U,V]&(hi>0)&(lo>=0)
    # Fit a common horizontal contour at every storey so adjoining
    # strips cannot fold through one another on very steep slopes.
    centers=np.stack([corners(i*filled),corners(j*filled)],axis=-1).sum(0)
    centers=centers/np.maximum(count4[:,:,None],1)-N
    move=centers[U,V]-p[:,:2]
    out[active,:2]=p[active,:2]+np.clip(move[active]*.78,-.39,.39)
    # Fair the outside silhouette as a closed planar contour. Use each
    # fitted XY again down the skirt, not one independent warp per layer.
    A,B,C,D=solid4
    ends=[(A!=B,1,0),(C!=D,-1,0),(A!=C,1,1),(B!=D,-1,1)]
    degree=sum(mask.astype(int) for mask,_,_ in ends)
    rim=(degree==2)&exposed
    grid=np.stack(np.indices(rim.shape),axis=2).astype(float)
    line=grid.copy()
    for _ in range(6):
        adjacent=sum(mask[...,None]*np.roll(line,shift,axis=axis) for mask,shift,axis in ends)
        line[rim]=.48*line[rim]+.26*adjacent[rim]
    edge=active&rim[U,V]
    out[edge,:2]=p[edge,:2]+np.clip((line-grid)[U[edge],V[edge]],-.465,.465)
    h=mean[U,V]+.42*np.sin(.48*x+.31*y+q.phase)+.24*np.sin(.71*y-.14*x)
    fitted=lo+np.clip(.64*(h-lo),-.38,1.04)
    below=-7+(z+7)*(fitted+7)/np.maximum(1,lo+7)
    crest=np.maximum(fitted+.34*(z-lo),z-1.1)
    out[active,2]=np.where(z<lo,below,crest)[active]
    for X,Y,r,lo,hi in q.rounds:
        d=np.hypot(x-X,y-Y)
        sel=(abs(d-r)<.78)&(z>=lo)&(z<=hi)
        # A circular contour fitted independently on each storey prevents
        # a narrow bin or an adjacent passage being pulled out of shape.
        vec=p[sel,:2]-[X,Y]
        radius=d[sel,None]
        out[sel,:2]=p[sel,:2]+np.clip(vec*((r+.04)/radius-1),-.46,.46)
    for X,Y,axis,h in q.arcs:
        along=(y-Y) if axis else (x-X)
        across=(x-X) if axis else (y-Y)
        m=(abs(across)<.6)&(abs(along)<.6)&(z>=h-1)&(z<=h)
        out[m,2]=z[m]+np.clip(h-1.5+np.sqrt(np.maximum(0,2.25-along[m]**2))-z[m],-.46,.46)
        # Spread the spring points under the crown to form a faceted arch.
        spring=m&(z==h-1)&(abs(along)<1)
        out[spring,axis]=p[spring,axis]+.44*np.sign(along[spring])
        out[spring,2]=h-.55
    for X,Y,dx,dy,n,h,w in q.runs:
        u=(x-X)*dx+(y-Y)*dy
        v=(y-Y)*dx-(x-X)*dy
        m=(abs(v)<=w+.5)&(u>=-.5)&(u<=n-.5)&(abs(z-h-u-.5)<.6)
        shift=(z[m]-h-u[m]-.5)*.5
        out[m,0]=x[m]+dx*shift
        out[m,1]=y[m]+dy*shift
        out[m,2]=z[m]-shift
    for X,Y,w,d,h in q.hips:
        run=np.minimum(w+.5-abs(x-X),d+.5-abs(y-Y))
        sel=(run>=0)&(abs(z-h-run)<=1)&(z>=h)
        shift=np.clip((z-h-run+.5)*.51,-.45,.45)
        out[sel,2]=z[sel]-shift[sel]
        side=sel&(w+.5-abs(x-X)<=run)
        out[side,0]=x[side]-shift[side]*np.sign(x[side]-X)
        side=sel&(d+.5-abs(y-Y)<=run)
        out[side,1]=y[side]-shift[side]*np.sign(y[side]-Y)
    # Limit the fit only near intersecting features. Both triangles must
    # retain positive projected area relative to their interface.
    for _ in range(10):
        a,b,c,d=out[f].transpose(1,0,2)
        area=np.minimum((np.cross(b-a,c-a)*normal).sum(1),(np.cross(c-a,d-a)*normal).sum(1))
        ix=np.unique(f[area<.025])
        if not len(ix):break
        ix=ix[~active[ix]]
        out[ix]=.5*(out[ix]+p[ix])
    # At the meeting point of two steep ridges a folded bank can cross
    # another surface despite positive local triangle areas. Reduce only
    # those fits, preserving the contour everywhere else.
    if earth.any():
        from mathutils.bvhtree import BVHTree
        tri=np.vstack((f[:,[0,1,2]],f[:,[0,2,3]])).tolist()
        for _ in range(5):
            tree=BVHTree.FromPolygons(out.tolist(),tri,all_triangles=True)
            bad=set()
            for a,b in tree.overlap(tree):
                if a<b and set(tri[a]).isdisjoint(tri[b]):
                    bad.update(tri[a])
                    bad.update(tri[b])
            if not bad:break
            mask=np.zeros(len(out),bool)
            mask[list(bad)]=True
            mask[f[mask[f].any(1)]]=True
            out[mask]=.35*out[mask]+.65*p[mask]
    return out

def edge_loop(faces):
    edges=set()
    for face in faces.tolist():
        for i,b in enumerate(face):
            a=face[i-1]
            if (b,a) in edges:edges.remove((b,a))
            else:edges.add((a,b))
    links=dict(edges)
    if not links or len(links)!=len(edges):return []
    start=min(links)
    order=[]
    j=start
    while j in links:
        order.append(j)
        j=links.pop(j)
    return order if not links and j==start else []

def surface(q,charts=None):
    p,f,t=boundary(q)
    xyz=fit(q,p,f,t)
    scale=np.array([q.pitch,q.pitch,q.step])
    coords=list(map(tuple,(xyz*scale).tolist()))
    centers=p[f].mean(1)
    x,y,z=centers.T
    used=np.zeros(len(f),bool)
    extra=[]
    def loft(lower,upper,tile):
        # Complete an integer number of repeats around a curved profile.
        for j,b in enumerate(lower):
            face=(lower[j-1],b,upper[j],upper[j-1])
            if charts is not None:
                a,d=chart[j:j+2]
                charts[face]=[(a,b[2]/5),(d,b[2]/5),(d,upper[j][2]/5),(a,upper[j][2]/5)]
            extra.append((face,tile))
    def ring(X,Y,h,r,angles):
        return [((X+r*cos(a))*q.pitch,(Y+r*sin(a))*q.pitch,h*q.step) for a in angles]
    # Replace isolated crowns up to the eaves. Joined and slit roofs must
    # keep their shared apertures, so only a simple circular mouth qualifies.
    for X,Y,r,H,tile in q.caps:
        cut=(z>H)&(z<=H+r+1)&(np.hypot(x-X,y-Y)<r+.86)
        if used[cut].any():continue
        loop=edge_loop(f[cut])
        if len(loop)<8 or np.any(p[loop,2]!=H):continue
        angles=np.unwrap(np.arctan2(p[loop,1]-Y,p[loop,0]-X))
        if np.any(np.diff(angles)<.001) or angles[-1]-angles[0]<4:continue
        used|=cut
        span=max(1,round(2*pi*q.pitch*r/6))
        chart=(np.r_[angles[-1]-2*pi,angles]-angles[0])*span/(2*pi)
        prev=[coords[j] for j in loop]
        rise=r*q.pitch/q.step
        for w,h,mat in [(1.02,.11,BAND),(1.045,.18,GOLD),(.94,.23,tile),
                         (.88,.47,tile),(.69,.75,tile),(.41,.94,tile),
                         (.2,1.03,BAND),(.13,1.12,GOLD)]:
            row=ring(X,Y,H+h*rise,r*w,angles)
            loft(prev,row,mat)
            prev=row
        tip=(X*q.pitch,Y*q.pitch,(H+1.32*rise)*q.step)
        for j,b in enumerate(prev):extra.append(((prev[j-1],b,tip),GOLD))
    # Swap square shaft walls for independent octagonal mouldings. Bridge
    # the four original sill edges to eight sides without splitting a seam.
    for X,Y,H,h,mat in q.shafts:
        lo,hi=H+1,H+h-1
        if hi-lo<2:continue
        from .sectors import N,Z
        while hi-lo>=2 and (q.vol[N+X-1:N+X+2,N+Y-1:N+Y+2,Z+hi-1]>=0).sum()>1:
            hi-=1
        if hi-lo<2 or (q.vol[N+X-1:N+X+2,N+Y-1:N+Y+2,Z+lo:Z+hi]>=0).sum()!=hi-lo:continue
        cut=(abs(x-X)<=.5)&(abs(y-Y)<=.5)&(z>lo)&(z<hi)
        if used[cut].any() or cut.sum()!=4*(hi-lo):continue
        corners=[(X+i,Y+j) for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
        lookup={tuple(p[j]):coords[j] for j in np.unique(f[cut])}
        if not all((i,j,k) in lookup for i,j in corners for k in range(lo,hi+1)):continue
        used|=cut
        chart=np.linspace(0,1,9)
        angles=[-3*pi/4+j*pi/4 for j in range(8)]
        for k,sign in ((lo,1),(hi,-1)):
            row=ring(X,Y,k+sign*.22,.48,angles)
            for j,(i,v) in enumerate(corners):
                a=lookup[(*corners[j-1],k)]
                b=lookup[(i,v,k)]
                for face in [(a,b,row[2*j-1]),(a,row[2*j-1],row[2*j-2]),(b,row[2*j],row[2*j-1])]:
                    extra.append((face if sign>0 else face[::-1],BAND))
        prev=ring(X,Y,lo+.22,.48,angles)
        for height,width,stone in [(lo+.44,.34,GOLD),(hi-.53,.30,mat),(hi-.22,.48,BAND)]:
            row=ring(X,Y,height,width,angles)
            loft(prev,row,stone)
            prev=row
    # Retessellate broad coplanar floors/walls in atlas-sized patches.
    # Retain all perimeter vertices (also owned by the adjacent profiles).
    remaining=np.flatnonzero(~used & np.isin(t,[0,3,4,5,7,8,9,10,12,16]))
    flat=remaining[np.all(abs(p[f[remaining]]-xyz[f[remaining]])<1e-7,axis=(1,2))]
    groups={}
    for j in flat:
        u,v,w=centers[j]
        key=(int(t[j]),int(u//4),int(v//4),int(w//4),u if u%1 else None,
             v if v%1 else None,w if w%1==0 else None)
        groups.setdefault(key,[]).append(j)
    for ids in groups.values():
        if len(ids)<9:continue
        span=np.ptp(centers[ids],axis=0)
        if np.prod(span+1)!=len(ids):continue
        loop=edge_loop(f[ids])
        if not loop or len(loop)>=len(ids)*2:continue
        center=tuple((centers[ids].mean(0)*scale).tolist())
        for j,k in enumerate(loop):
            extra.append(((coords[loop[j-1]],coords[k],center),int(t[ids[0]])))
        used[ids]=True
    for face,tile in zip(f[~used].tolist(),t[~used].tolist()):
        poly=tuple(coords[j] for j in face)
        if tile==GLASS and q.c.index in (0,4,7):
            a,b,c,d=np.asarray(poly)
            n=np.cross(b-a,c-a)
            n/=np.linalg.norm(n)
            if abs(n[2])<.05 and abs(np.dot(n,d-a))<.02:
                center=(a+b+c+d)*.25
                prev=poly
                for ratio,depth,trim in [(.91,.04,STONE),(.81,.09,GOLD),(.76,-.11,STONE)]:
                    row=[tuple(center+(pt-center)*ratio+n*depth) for pt in poly]
                    for k in range(4):
                        yield (prev[k-1],prev[k],row[k],row[k-1]),trim
                    prev=row
                yield tuple(prev),tile
                continue
        yield poly,tile
    yield from extra
