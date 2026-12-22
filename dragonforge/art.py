import numpy as np
import bpy

palettes=[
'ffcf8f b84d56 26899b 604576 77a84c 36cbcf',
'aa9984 b26141 77bda0 403554 6a963a 378778',
'968bb3 b04662 45b2bb 342b57 477064 34608f',
'ffbb71 c75331 2d9fa4 803955 92b54b 38bddd',
'ffe2af e26e88 4996b6 754266 65aa64 52ccdc',
'e6ac68 a3432d 498994 57394c 999940 508897',
'dcc482 e97542 28a891 424669 58ad48 2acadb',
'ffe0a0 e05243 3975b6 554678 80aa56 209ace',
'ffdab0 c45c75 2e9ba1 534875 70ad65 40d4da',
'ffcb75 c45832 218da6 744661 a4b560 579fda',
'f1cd91 b46338 388e81 3d486d 629b54 2cabab',
'f4ae71 a8402f 35968d 583e58 b39850 359db1',
'ffdea8 ba5472 407ac1 343469 7baf84 45bdbc',
'b4bade 985a91 36bbbf 383867 539778 36bce0']

def paint(p,seed):
    rng=np.random.default_rng(seed)
    s,r,t,d,g,w=[np.array(list(bytes.fromhex(c)),float) for c in palettes[p].split()]
    gold=np.array([255,184,60])
    y,x=np.mgrid[:64,:64]
    sin=lambda a:np.sin(a*np.pi/32)
    def mix(mask,a,b):
        return np.where(mask[...,None],a,b)
    def light(a,v):
        return a*np.asarray(v)[...,None]
    grain=rng.normal(0,.027,x.shape)+.04*sin(x*2+4*sin(y*3))
    tiles=[]
    def add(a):
        tiles.append(np.clip(light(a,1+grain),0,255)/255)
    u=(x+16*(y//16))%32
    v=y%16
    add(light(s,.94+.06*sin(x+y)+.08*(v==1)-.22*((v==0)|(u==0))+.04*(u==1)))
    a=abs(x-31.5)+abs(y-31.5)
    add(mix(abs(a-22)<2,t,mix((a<9)|(abs(a-17)<1),gold,light(s,.85+.15*((x%32>0)&(y%32>0))))))
    # lotus frieze
    u=x%32-16
    petal=(abs(u)<(y-9)*.43)&(abs(u)<(53-y)*.44)
    add(mix((y%56<7)|(abs(y-52)<2),gold,mix(petal,s,mix(abs(abs(u)-(48-y)*.55)<4,t,d))))
    add(light(t,.74+.22*sin(4*x)+.18*(y%16<2)))
    add(light(r,.82+.15*sin(4*x)+.18*(y%32<3)))
    add(light([158,89,53],.87+.1*sin(8*x+4*sin(y))+.05*sin(19*x+y)-.35*(x%16==0)))
    add(mix((x%32<4)|(abs(y-54+5*sin(2*x))<2),gold,light(r,.89+.12*sin(2*x))))
    for base in [g,g*.6+s*.27]:
        b=light(base,.85+.09*sin(x+5*sin(y))+.09*sin(3*y+x))
        for i in range(85):
            X,Y=rng.integers(64,size=2)
            b=mix(((x-X-(y-Y)*.4)%64<2)&((y-Y)%64<4),base*rng.uniform(.6,1.3),b)
        add(b)
    h=(y+3*sin(x)+2*sin(3*x+y))%16
    add(light(.63*s+.37*r,.73+.017*h+.14*(h<2)-.19*(h>14)))
    add(light(d,.99+.18*sin(3*x+y)+.17*sin(4*y+4*sin(x))-.23*((u==0)|(v==0))))
    add(light(g,.89+.24*(x<32)+.31*(abs(x-32)<2)-.2*((y+abs(x-32))%10<2)))
    for k in [1,5]:
        h=sin(y*k+5*sin(2*x))+sin(4*y+6*sin(x))
        add(light(w,.95+.12*h+.44*(h>1.55)))
        x,y=y,x
    add(light(gold,.91+.21*sin(y)+.18*(y%16<3)))
    add(mix(abs(a-18)<3,gold,mix(a<14,r,light(d,1+.14*sin(x-y)))))
    # Second atlas page. Inlaid pavers, mouldings, relief and shore foam.
    gx,gy=x%32,y%32
    inset=np.minimum.reduce((gx,gy,31-gx,31-gy))
    add(light(.78*s+.22*d,.96+.045*sin(x+2*y)-.17*(inset==0)+.1*(inset==1)))
    add(mix((y<5)|(y>58)|((y>12)&(y<15)),gold,
            light(t,.66+.32*sin(2*y)+.14*(x%16==0))))
    q=abs(x-31.5)
    edge=np.maximum(q,abs(y-32)*.9)
    halo=(x-32)**2+(y-40)**2
    wing=(q+abs(y-29)*1.8<30)&(y>18)
    add(mix((edge>27)|(abs(edge-24)<1),s,mix(halo<77,gold,
            mix(wing,light(t,.82+.21*sin(x*8)),d))))
    add(light(w,.83+.11*sin(2*x+y)+.35*(sin(3*y+4*sin(x))+sin(5*x-y)>1.1)))
    # Sunbursts, recessed shop panels, scarab seals, palm bark.
    ring=np.hypot(q,y-32)
    angle=np.arctan2(y-32,x-32)
    add(mix((ring<8)|(abs(ring-25)<2),gold,mix(ring<18+5*np.cos(8*angle),r,t)))
    add(mix((q>28)|(y<4)|(y>59),gold,mix((q%9<2)|(y%13<2),t,
            light(d,.72+.28*sin(y+2*x)))))
    add(mix((ring<22)&(ring>19),gold,mix((q*q+(y-32)**2*.5<124)&(q>1),t,
            mix((q<23)&(abs(y-28-.3*q)%7<2),gold,d))))
    add(light([155,100,56],.9+.17*sin(6*y+abs(x-32)*1.5)+.08*sin(3*x)))
    # One emblem per district, with individually drawn central silhouettes.
    rose=ring<12+6*np.cos(angle*6)
    reeds=(abs(q-8-4*sin(y))<2)&(y<48)
    eye=(q+abs(y-32)*2<25)&(ring>7)
    peaks=(y<47-abs(q-9)*2)&(y>15)
    lily=(q<17)&(y>16+q*.65)&(y<46-abs(q-8))
    sheaf=(q<4+9*(y>24))&(y<50)&(y>12)&((y+q)%8<6)
    fan=(q<.65*(y-10))&(ring<23)&((q+y)%7<5)
    sail=(y>15)&(y<51-q*1.5)&(q>1)
    for mark in (rose,reeds,eye,peaks,lily,sheaf,fan,sail):
        add(mix(mark|((edge>24)&(edge<27)),gold,mix(edge>28,d,light(r,.8+.17*sin(x)))))
    if p==1:
        # Amber eye with a horizontal pupil on the stone toad.
        iris=np.hypot((x-32)*.93,y-32)
        eye=mix(iris<27,light(gold,.92+.16*sin(x*7)),g*.65)
        eye=mix((x-32)**2/420+(y-32)**2/48<1,d*.28,eye)
        eye=mix((x-24)**2+(y-42)**2<19,np.array([255,251,209]),eye)
        tiles[21]=np.clip(eye/255,0,1)
    # Paint on a torus. Brush centres wrap in both directions, including
    # strokes straddling a tile boundary. Broad values precede the accents.
    def stroke(canvas,cx,cy,rx,ry,lean,color,opacity):
        dy=(y-cy+32)%64-32
        dx=(x-cx-lean*dy+32)%64-32
        weight=np.clip(2.6*(1-(dx/rx)**2-(dy/ry)**2),0,1)*opacity
        canvas+=(color-canvas)*weight[...,None]
    def put(i,a):
        tiles[i]=np.clip(a/255,0,1)
    for i,base in ((7,g),(8,g*.56+s*.32)):
        a=light(base,.83+.08*sin(x+5*sin(y))+.06*sin(2*y-x))
        for _ in range(68):
            X,Y=rng.integers(0,64,2)
            stroke(a,X,Y,10,4,-.7,base*rng.uniform(.62,1.16),.45)
        for _ in range(43):
            X,Y=rng.integers(0,64,2)
            for tilt in (-.6,.3,1):
                stroke(a,X+tilt*2,Y,1.2,3,tilt,base*.53,.65)
                stroke(a,X+tilt*2,Y+1,1,2.5,tilt,base*1.13+s*.13,.8)
        put(i,a)
    for i,base in ((0,s),(10,d),(16,s*.8+d*.16)):
        u=(x+16*(y//16) if i!=16 else x)%32
        v=y%(16 if i!=16 else 32)
        stain=.045*sin(x+3*sin(y))+.04*sin(3*x+2*y)
        a=light(base,.88+stain+.08*sin(2*y)-.25*((u==0)|(v==0))+.15*((u==1)|(v==1)))
        for X,Y in ((3,9),(27,28),(42,51),(61,3),(8,44),(34,5)):
            stroke(a,X,Y,6,1.4,-1,base*.58,.35)
            stroke(a,X,Y+2,5,1,-1,s,.31)
        put(i,a)
    band=(y+2*sin(x)+sin(3*x)+1.2*sin(2*y+x))%16
    a=light(s*.58+r*.33,.68+.018*band+.17*(band<2)-.23*(band>14)+.05*sin(x+2*y))
    for X,Y in ((4,14),(45,31),(19,29),(38,48),(51,11),(11,48)):
        stroke(a,X,Y,11,2,-1,d,.25)
        stroke(a,X,Y+2,8,1,1,s,.52)
    put(9,a)
    for i,base in ((3,t),(4,r)):
        u=(x+8*(y//16))%16
        v=(y+2*sin(4*x))%16
        put(i,light(base,.74+.017*v+.15*(v<2)-.21*((v>14)|(u==0))+.07*sin(4*x)))
    wave=sin(y*4+5*sin(x))+sin(y*6+4*sin(x*2+y))
    put(12,light(w,.84+.095*wave+.43*(wave>1.52)))
    put(13,light(w,.91+.12*sin(x*7+3*sin(y))+.18*sin(x*3+y)))
    put(19,light(w,.94+.1*wave+.54*(wave>1)))
    # Painted shop glass, latticed hotel shutters and glazed copper panels.
    if p in (0,4,7,11,12):
        shine=(x-y*.52)%64
        pane=light(d*.51+t*.57,.64+.45*y/64+.23*(shine<6)+.11*(shine<14))
        frame=(x<4)|(x>59)|(y<5)|(y>58)|(abs(x-32)<2)|(abs(y-45)<2)
        if p==4:frame|=((y%8<2)&(y<42))
        if p==12:frame|=(abs(np.hypot(x-32,y-32)-21)<2)
        put(21,mix(frame,light(gold,.67+.28*sin(2*x+y)),pane))
    # Individual scalloped shingles with raised leading edges.
    for i,base in ((3,t),(4,r)):
        course=y//16
        dx=(x+8*course)%16-7.5
        dy=y%16
        lip=2+dx*dx*.064
        shade=.73+.21*dy/16+.06*sin(4*x+y)
        shade+=.17*(abs(dy-lip)<1)-.24*(abs(dy-lip-1.6)<.85)-.18*((abs(dx)>7)&(dy>5))
        put(i,light(base,shade))
    if p==4:
        # Poolside faience with four lotus leaves per repeating floor tile.
        u,v=x%32-15.5,y%32-15.5
        diamond=abs(u)+abs(v)
        border=(diamond>14)&(diamond<16)
        petals=((abs(u)-6)**2+3*v*v<12)|((abs(v)-6)**2+3*u*u<12)
        stone=light(s,.91+.034*sin(x+y)+.03*sin(4*y-x))
        put(16,mix(border,t*.83,mix(petals,r*.48+s*.47,
               mix(diamond<3,gold,stone))))
        hedge=light(g*.55,.81+.13*sin(x-y)+.12*sin(3*y))
        for _ in range(130):
            X,Y=rng.integers(0,64,2)
            tilt=rng.uniform(-1,1)
            stroke(hedge,X,Y,3,5,tilt,g*.3,.82)
            stroke(hedge,X,Y+2,2,4,tilt,g*rng.uniform(.6,1.15),.9)
        put(8,hedge)
    if p in (0,4):
        # A complete recessed arch per bay, repeated only along the wall.
        u=abs(x-31.5)
        arch=35+np.sqrt(np.maximum(0,24**2-u*u))
        glass=light(t*.47+d*.43,.77+.22*sin(x-y)+.48*(abs(x-y-6)<3))
        lead=(u<1.5)|(abs(y-34)<1.5)|(abs(u-14)<1)
        frame=(abs(y-arch)<2)|(abs(u-24)<2)|(abs(y-6)<2)
        pane=mix(lead,gold*.75,glass)
        put(15,mix(frame,gold,mix((y<arch)&(u<24)&(y>6),pane,light(s,.77+.1*sin(x)))))
    if p==0:
        u,v=abs(x-31.5),abs(y-31.5)
        seam=np.minimum(abs(u-16),abs(v-16))
        floor=light(s*.85+t*.11,.93+.04*sin(x+y)+.05*sin(2*x-y))
        put(16,mix(u+v<7,t,mix(seam<1,d*.92,floor)))
    if p==1:
        put(9,light(d*.62+g*.31,.87+.13*sin(x+3*y)+.14*sin(3*x+3*sin(y))+.17*(band<2)))
    return tiles

# Three whole repeats inside each padded slot allow faces to cross a repeat
# without sampling the neighbouring material or requiring shader UV wrapping.
trim={2,17,15}
repeat={0,3,4,5,7,8,9,10,12,13,16,19,23}

def material(cfg):
    n=cfg.res
    pic=paint(cfg.index,cfg.seed)
    pix=np.ones((2*n,n,4),np.float32)
    unit=n//288
    side=72*unit
    for i,tile in enumerate(pic):
        # Identical integer-sized copies keep the phase exact at every resolution.
        single=np.arange(64*unit)//unit
        period=64*unit//3
        triple=np.tile(np.arange(period)*64//period,3)
        xs=triple if i in repeat or i in trim else single
        ys=triple if i in repeat else single
        pad=4*unit
        block=np.pad(tile[ys[:,None],xs],((pad,side-pad-len(ys)),(pad,side-pad-len(xs)),(0,0)),mode='edge')
        x0,y0=i%4*side,i//4*side
        pix[y0:y0+side,x0:x0+side,:3]=block
    im=bpy.data.images.new('DragonForge • '+cfg.preset,n,2*n)
    im.pixels.foreach_set(pix.ravel())
    im.pack()
    m=bpy.data.materials.new(im.name)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    nodes.clear()
    def new(kind,x,y=0):
        a=nodes.new('ShaderNode'+kind)
        a.location=(x,y)
        return a
    tex=new('TexImage',-650)
    tex.image=im
    tex.interpolation='Closest'
    nodes.active=tex
    tex.select=True
    col=new('VertexColor',-600,-330)
    col.layer_name='Light'
    mul=new('MixRGB',-280)
    mul.blend_type='MULTIPLY'
    mul.inputs[0].default_value=1
    em=new('Emission',0)
    out=new('OutputMaterial',210)
    for a,b,i in [(tex,mul,1),(col,mul,2),(mul,em,0),(em,out,0)]:
        m.node_tree.links.new(a.outputs[0],b.inputs[i])
    return m
