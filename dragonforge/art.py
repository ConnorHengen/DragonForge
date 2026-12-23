import numpy as np
import bpy

palettes=[
'ffdfa6 cd506a 417ac0 59346e 64b551 29c6c4',
'f3ccb0 f26192 26bec4 34255a 4ca199 497cde',
'b99c67 b55b32 298879 2b2448 659834 1a927e',
'b09a78 9e335b 45ac9b 24183f 526c50 566aca',
'efb677 bd452b 657cca 452241 948039 36aada',
'dfb376 d86a39 279f96 213d43 48892f 28bb94',
'fff0cd e05241 2286bd 1f315c 55ac85 18bad0',
'e9c373 b34530 518188 573332 a5ab45 47a7aa']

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
    rock=(.47*sand+.53*shade) if p!=2 else .54*shade+.46*leaf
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
    # Backlit glass, with continuous leaded seams at tile boundaries.
    lead=(x%32<2)|(y%32<2)
    glint=abs((x-y)%32-16)<2
    save(19,mix(lead,gold*.75,tint(blue*.55+sand*.58,1+.13*wave(x+y)+.18*glint)))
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
    # Separate painted panels for the garden, shopping arcade and crypt.
    # Pixel brush stamps. Each row is drawn top to bottom in the source.
    def stamp(canvas,rows,inks,left,top,scale):
        for v,row in enumerate(rows):
            for u,key in enumerate(row):
                if key=='.':continue
                a=left+scale*u
                b=64-top-scale*v
                canvas[b-scale:b,a:a+scale]=inks[key]
    foliage=ground(leaf*.66,.17)
    sprig=['...l....','..ll..h.','.lhl.hh.','..hghgg.','...ggg..','..h.g.l.','.hh.g.ll','....g...']
    for v in range(4):
        for u in range(4):
            stamp(foliage,sprig,dict(l=leaf*1.2,h=leaf*.93,g=leaf*.44),u*16,v*16,2)
    save(28,foliage)
    if p==0:
        petals=abs(r-13-7*np.cos(angle*6))<4
        save(6,mix(r<5,gold,mix(petals,red,ground(leaf,.18))))
    elif p==1:
        icons=[
         ['.....gggggg.....','...ggwggggwgg...','..gwggggwggggg..','.gggggggggggggg.',
          '................','.llllllllllllll.','..ll..llll..ll..','.rrrrrrrrrrrrrr.',
          '..bbbbbbbbbbbb..','.yyyyyyyyyyyyyy.','..gggggggggggg..','...gggggggggg...'],
         ['.yyyyyyyyyyyyyy.','..gggggggggggg..','..yrryyyyyyrry..','...rryyyyyyrr...',
          '...yyyyrryyyy...','....yyyrryyy....','....yyyyyyyy....','.....yrryyy.....',
          '.....yrryyy.....','......yyyy......','.......yy.......','.......yy.......'],
         ['......wwww......','....wwrrrrww....','...wrrrwwrrrw...','...rrrrrrrrrr...',
          '..wwwwwwwwwwww..','...gggggggggg...','....gyggyggy....','....ggyggygg....',
          '.....gyggyg.....','......gygg......','.......gg.......','.......gg.......']]
        inks=dict(g=gold,w=np.array([255,251,201]),r=red,l=leaf,y=np.array([255,222,99]),b=shade*.58)
        for i,icon in enumerate(icons):
            board=mix((y<4)|(y>60),[red,blue,gold][i],ground(shade,.08))
            stamp(board,icon,inks,8,13,3)
            save(24+i,board)
        tread=mix((x<4)|(x>60),gold,mix(y%8<1,blue*.75,
                   tint(shade,.84+.42*(x%3<1))))
        save(29,tread)
        neon=abs(abs(x-32)+abs(y-32)-20)<3
        save(6,mix(neon,red*1.5,mix((y%9<2),blue,shade)))
        save(4,mix(x%16<8,ground(red,.09),ground(sand,.1)))
        save(2,mix(rim,blue*1.6,mix(abs(y-32)<4,red*1.5,shade)))
    else:
        eye=abs((x-32)**2/650+(y-32)**2/110-1)<.24
        save(6,mix(eye|(r<6),gold,ground(shade,.31)))
        save(10,mix(y<7+4*wave(2*x),leaf*.62,tiles[10]*255))
    # Wine velvet and an illustrated desert sunset for the screening room.
    if p>=3:
        # Cobra hood, pinion, urn, compass rose and beetle
        a,b=abs(x-32),y-32
        motifs=[(a<14+6*np.sin(b/6))&(abs(b)<23)&((a>9)|(a<3)),
                (a<13-b*.32)&(abs(b)<24)&((b+a)%9<5),
                ((abs(a-15+(.043*(b+4)**2))<3)&(abs(b)<20))|((b>16)&(b<21)&(a<12)),
                (a+abs(b)*.23<6)|(a*.23+abs(b)<6)|(abs(r-18)<2),
                ((a/16)**2+(b/22)**2<1)&((a>2)|(b>9))|(abs(a-21)<2)&(abs(b)<14)]
        mark=motifs[p-3]
        save(6,mix(mark,gold,ground(shade,.21)))
        save(2,mix(rim,gold,mix(mark,sand,mix(abs(b)<25,blue*.79,shade))))
    save(30,tint(ground(red*.63+shade*.2,.14),1+.06*wave(4*x-4*y)))
    poster=tint(blue,.55+.5*y/64)
    poster=mix((x-41)**2+(y-36)**2<145,gold,poster)
    poster=mix(y<17+5*wave(x)+3*wave(2*x),red,poster)
    poster=mix((y<35-2*abs(x-21))|(y<26-2*abs(x-31)),shade,poster)
    save(31,mix((y<5)|(y>59)|(x<2)|(x>62),shade*.4,poster))
    return tiles

# Three whole repeats inside each padded slot allow faces to cross a repeat
# without sampling the neighbouring material or requiring shader UV wrapping.
trim={2,17,15}
repeat={0,3,4,5,7,8,9,10,12,13,16,19,23,28,30}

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
