"""Shared contour operations. All rings wind CCW when seen from above."""
from math import pi,sin,cos,hypot

def between(a,b,t):
    if t==0:return a
    if t==1:return b
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def up(p,h):
    return (p[0],p[1],p[2]+h)

def circle(o,r,n,phase=0):
    return [(o[0]+r*cos(phase+2*pi*i/n),o[1]+r*sin(phase+2*pi*i/n),o[2]) for i in range(n)]

def strip(emit,a,b,t,reverse=False):
    for i in range(len(a)):
        q=[a[i-1],a[i],b[i],b[i-1]]
        emit(q[::-1] if reverse else q,t(i) if callable(t) else t)

def fan(emit,a,o,t,reverse=False):
    for i in range(len(a)):
        q=[a[i-1],a[i],o]
        emit(q[::-1] if reverse else q,t)

def profile(emit,base,o,rows,cap):
    prev=base
    for r,h,t in rows:
        ring=[up(between(o,p,r),h) for p in base]
        strip(emit,prev,ring,t)
        prev=ring
    fan(emit,prev,up(o,h),cap)

