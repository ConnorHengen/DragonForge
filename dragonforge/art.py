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
'ffe0a0 e05243 3975b6 554678 80aa56 209ace']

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
    return np.vstack([np.hstack([np.pad(i,((4,4),(4,4),(0,0)),mode='edge') for i in tiles[j:j+4]]) for j in range(0,16,4)])
    
def material(cfg):
    n=cfg.res
    pic=paint(cfg.index,cfg.seed)
    pix=np.ones((n,n,4),np.float32)
    ids=np.arange(n)*288//n
    pix[:,:,:3]=pic[ids[:,None],ids]
    im=bpy.data.images.new('DragonForge • '+cfg.preset,n,n)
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
