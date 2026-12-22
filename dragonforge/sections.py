"""Long sections, rock shelves and atrium vaults in construction coordinates."""
from math import sin, cos, pi, hypot

# left/right, front/back, crown rise, throat, cladding, soffit, rib spacing
vaults = [
    (-5,5,5,16,12,.21,3,21,5),     # sun court
    (-4,3,7,14,6,.54,10,10,7),     # collapsed basalt cap
    (-4,4,6,15,14,.12,15,22,4),    # lantern vault
    (-5,3,6,15,7,.45,9,0,6),       # wind-cut arch
    (-5,5,5,16,11,.32,4,6,5),      # conservatory
    (-3,3,6,14,9,.24,5,5,4),       # threshing rotunda
    (-4,5,6,15,6,.63,8,10,6),      # canopy
    (-5,4,6,14,9,.26,4,3,4)]       # customs cupola

# Each longitude describes a gradual ascent from the lower court to the
# elevated neighbourhood. The ramp and its landing use the same section.
# (upper elevation, lateral offset of the approach, width, depth)
sections=[(5,3,1.06,.94),(8,-6,.91,1.15),(7,1,.93,1.06),
          (11,7,1.14,.91),(4,-3,1.08,.95),(6,5,.94,1.07),
          (10,-7,.9,1.12),(5,4,1.15,.92)]

def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def shape(index,x,y,z):
    rise,shift,wide,deep=sections[index]
    f=smooth((y+14)/18)
    # Shift all storeys, including passages, by the same amount.
    z+=rise*f
    x+=shift*(f-.5)
    return x*wide,y*deep,z

def vault(b):
    left,right,front,back,rise,eye,skin,lining,ribs=vaults[b.c.index]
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
    upper=[(x,y,10) for x,y in rim]
    lower=[(x,y,9.5) for x,y in rim]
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
            z=10+h*rise
            outside.append((x,y,z))
            inside.append((x,y,z-.5))
        strip(upper,outside,t,rib=3<=j<3+steps and b.c.index not in (1,3,6))
        strip(lower,inside,lining if j>=3 else 2,True)
        upper,lower=outside,inside
    strip(upper,lower,14)
