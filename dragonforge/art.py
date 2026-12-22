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
    """Original low-resolution brushwork in a wrapping 64-pixel canvas."""
    rng=np.random.default_rng(8317+p*311+seed%7)
    sand,red,blue,shade,leaf,lake=[np.array(list(bytes.fromhex(v)),float) for v in palettes[p].split()]
    gold=np.array([247.,181.,80.])
    x,y=np.meshgrid(np.arange(64)+.5,np.arange(64)+.5)
    def wave(v):return np.sin(v*np.pi/32)
    def tint(c,f):return np.asarray(c)*np.asarray(f)[...,None]
    def mix(m,a,b):return np.where(m[...,None],a,b)
    def brush(a,u,v,w,h,angle,color,opacity):
        dy=(y-v+32)%64-32
        dx=(x-u+angle*dy+32)%64-32
        strength=np.clip(2.3*(1-(dx/w)**2-(dy/h)**2),0,1)
        a+=(color-a)*opacity*strength[...,None]
    def ground(c,contrast):
        a=tint(c,.91+.06*wave(x+y)+.04*wave(2*x-y+3*wave(x)))
        for size in (12,6,3):
            for _ in range(26):
                u,v=rng.integers(0,64,2)
                brush(a,u,v,size*1.3,size*.67,.61,c*(1+rng.uniform(-contrast,contrast)),.42)
        return a
    tiles=[None]*32
    def save(slot,a):
        tiles[slot]=np.clip(a/255,0,1)
    # Sandstone with offset courses, painted edge lights and worn corners.
    for slot,base in [(0,sand),(10,.69*shade+.31*sand),(16,.82*sand+.18*blue)]:
        a=ground(base,.16)
        h=32 if slot==16 else 16
        u=(x+16*(y//h) if slot!=16 else x)%32
        v=y%h
        seam=np.minimum(np.minimum(u,32-u),np.minimum(v,h-v))
        chamfer=np.minimum(u,32-u)+np.minimum(v,h-v)
        a=tint(a,1+.065*wave(x+2*y)-.12*(v<2)+.15*(v>h-3)+.08*(u<3))
        a=mix((seam<1)|(chamfer<3),base*.57,a)
        if slot==16:
            a=mix((chamfer>3)&(chamfer<5),blue*.76,a)
            a=mix(chamfer<3,gold*.84,a)
        save(slot,a)
    # River stones, broken strata, tufts and broad colour masses.
    rock=(.47*sand+.53*shade) if p!=1 else .54*shade+.46*leaf
    a=ground(rock,.32)
    seam=(y+3*wave(x)+2*wave(2*x+y)+wave(4*x-2*y))%32
    a=tint(a,.81+.011*seam+.16*(seam>29)-.18*(seam<2))
    for _ in range(28):
        u,v=rng.integers(0,64,2)
        brush(a,u,v,6,1.5,-1.5,rock*.6,.4)
        brush(a,u,v+1,5,1,-1.5,rock*1.2,.52)
    save(9,a)
    for slot,c in [(7,leaf),(8,leaf*.72+rock*.19)]:
        a=ground(c,.34)
        for _ in range(30):
            u,v=rng.integers(0,64,2)
            for tilt in (-.73,.2,1.1):
                brush(a,u-tilt*2,v,1.7,3.8,tilt,c*.53,.64)
                brush(a,u-tilt*2,v+1,1,2.8,tilt,c*1.08+sand*.12,.68)
        save(slot,a)
    for slot,c in [(3,blue),(4,red)]:
        u=(x+8*(y//16))%16-8
        lip=(y%16)-u*u*.062
        save(slot,tint(ground(c,.24),.8+.013*(y%16)-.22*(abs(u)>7)-.19*(lip<0)+.26*((lip>0)&(lip<2))))
    for slot,base in [(5,sand*.61+red*.23),(23,sand*.44+red*.24)]:
        grain=x*5+3*wave(2*y)+4*wave(x+y)
        save(slot,tint(ground(base,.19),.94+.09*wave(grain)+.04*wave(3*grain)-.24*(x%16<1)+.12*(x%16<2)))
    for slot in (12,13,19):
        u,v=(y,x) if slot==13 else (x,y)
        ripples=wave(3*v+6*wave(u+v))+wave(2*v-2*u+3*wave(v))
        save(slot,tint(ground(lake,.14),.89+.085*ripples+.26*(ripples>1.35)+.23*(ripples>1.7)))
    save(14,tint(gold,.88+.12*wave(2*y)+.18*(y%16<3)))
    # Upright lotus border and stepped key pattern. Both wrap along U.
    u=abs(x%32-16)
    lotus=(u<.42*(y-7))&(u<.47*(55-y))
    rim=(y<7)|(y>57)
    save(2,mix(rim,gold,mix(lotus,sand,mix(abs(u-.4*(52-y))<3,blue,shade))))
    save(17,mix(rim|(abs(u+abs(y-32)*.6-15)<2),gold,mix(abs(y-32)<18,blue*.74,shade*.8)))
    u=abs(x-32)
    arch=33+np.sqrt(np.maximum(0,26**2-u*u))
    glass=tint(blue*.6+shade*.36,.65+.38*y/64+.27*(abs(x-y)<6))
    frame=(u<1.6)|(abs(u-14)<1)|(abs(y-34)<1.6)
    save(15,mix((abs(y-arch)<2)|(abs(u-26)<1.5)|(y<5),gold,
                mix((y<arch)&(u<26),mix(frame,gold*.84,glass),sand*.79)))
    # Inlay panels for shrines, brow stones and reliefs.
    r=np.hypot(x-32,y-32)
    angle=np.arctan2(y-32,x-32)
    for j in range(32):
        if tiles[j] is None:
            motif=abs(r-15-5*np.cos((4+j%5)*angle))<2
            save(j,mix(motif|(abs(r-26)<1.7),gold,mix(r<8,red,shade)))
    save(21,mix((x-32)**2/390+(y-32)**2/74<1,shade*.4,mix(r<25,gold,leaf)))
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
