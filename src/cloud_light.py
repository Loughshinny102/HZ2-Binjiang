"""Diffuse-light comparisons in the matched camera frames.

Keeps the saved geometry, standby display, lens and pose. A shared diffuse-day
profile adjusts how 8 surface finishes respond under cloudy illumination.
The world is a procedural layer of daylight clouds. No pictures are sampled.
"""
from pathlib import Path
import argparse,os,sys,json,math,hashlib
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import site_angles as angles
frames=['heqin','westcourt','grandstand','canopy']

def dome(key):
    import bpy
    world=bpy.data.worlds.new('层云 · '+key)
    world.use_nodes=True
    t=world.node_tree
    t.nodes.clear()
    def socket(value,target):
        if isinstance(value,bpy.types.NodeSocket):t.links.new(value,target)
        else:target.default_value=value
    def new(kind,x,y,label):
        n=t.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=label
        return n
    def scalar(op,a,b,x,y,label=''):
        n=new('Math',x,y,label);n.operation=op
        socket(a,n.inputs[0]);socket(b,n.inputs[1])
        return n.outputs[0]
    def vector(op,a,b,x,y,label=''):
        n=new('VectorMath',x,y,label);n.operation=op
        socket(a,n.inputs[0]);socket(b,n.inputs[1] if op!='SCALE'else n.inputs[3])
        return n.outputs[1 if op=='DOT_PRODUCT'else 0]
    def wisps(p,scale,details,rough,distort,y,label):
        n=new('TexNoise',-560,y,label)
        n.noise_dimensions='3D'
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=details
        n.inputs['Roughness'].default_value=rough
        n.inputs['Distortion'].default_value=distort
        socket(p,n.inputs['Vector'])
        return n.outputs['Fac']
    uv=new('TexCoord',-2080,120,'天穹坐标').outputs['Generated']
    h=new('SeparateXYZ',-1820,90,'仰角')
    socket(uv,h.inputs[0])
    sine=scalar('MAXIMUM',h.outputs[2],0.,-1560,0)
    # Curved low cloud layer, no screen-space elements.
    div=scalar('ADD',sine,.29,-1310,0)
    angle=scalar('DIVIDE',1.,div,-1090,0)
    p=vector('SCALE',uv,angle,-826,0,'近云底')
    n=wisps(p,1.82,6.5,.57,.34,470,'层云')
    m=wisps(p,6.8,5.,.53,.24,40,'远云丝')
    x=scalar('MULTIPLY',n,.75,-325,490)
    y=scalar('MULTIPLY',m,.25,-325,200)
    density=scalar('ADD',x,y,-94,380)
    # Sky illumination falls off to an open, luminous horizon.
    ramp=new('ValToRGB',126,430,'雨前天光')
    ramp.color_ramp.interpolation='B_SPLINE'
    racc=ramp.color_ramp.elements
    racc[0].position=.16;racc[0].color=(.37,.417,.495,1.)
    racc[1].position=.79;racc[1].color=(1.86,1.96,2.09,1.)
    racc.new(.421).color=(.560,.649,.795,1.)
    racc.new(.532).color=(1.005,1.144,1.372,1.)
    socket(density,ramp.inputs[0])
    # Optical depth and a soft area of increased scattering near the sun.
    radius=scalar('MULTIPLY',sine,-.097,-200,-115)
    height=scalar('ADD',radius,1.097,23,-120)
    dot=vector('DOT_PRODUCT',uv,(.389,-.584,.713),-840,-400,'太阳方向')
    pos=scalar('MAXIMUM',dot,0.,-580,-340)
    peak=scalar('POWER',pos,6.4,-336,-340)
    intensity=scalar('MULTIPLY',peak,.245,-102,-340)
    incident=scalar('ADD',height,intensity,355,-104)
    path=new('LightPath',-180,-686,'天空与环境照明')
    # Reflections keep the contrast of clouds while their illumination stays soft.
    light={'heqin':.949,'westcourt':2.104,'grandstand':1.599,'canopy':1.535}[key]
    sky={'heqin':1.442,'westcourt':2.58,'grandstand':2.72,'canopy':2.082}[key]
    A=scalar('MULTIPLY',path.outputs['Is Camera Ray'],sky-light,116,-530)
    B=scalar('MULTIPLY',path.outputs['Is Glossy Ray'],{'heqin':.742, 'westcourt':1.10}.get(key,.228),116,-765)
    amount=scalar('ADD',A,B,355,-501)
    strength=scalar('ADD',amount,light,590,-325)
    value=scalar('MULTIPLY',strength,incident,820,-120)
    bg=new('Background',1040,188,'薄阴')
    tint=new('MixRGB',657,462,'天光色温')
    tint.blend_type='MULTIPLY'
    socket(path.outputs['Is Camera Ray'],tint.inputs[0])
    socket(ramp.outputs[0],tint.inputs[1])
    tint.inputs[2].default_value=(.958,1.042,1.206,1.)
    socket(value,bg.inputs['Strength']);socket(tint.outputs[0],bg.inputs['Color'])
    output=new('OutputWorld',1310,188,'')
    socket(bg.outputs[0],output.inputs[0])
    return world

def finishes():
    """One material profile, shared by all four studies. The master stays intact."""
    import bpy
    for k,weight in {
        'westBrick':(1.883,2.493,3.012),
        'brick':(1.249,1.42,1.512),
        'brickCool':(.853,.82,.866),
        'trackPaint':(.646,.574,.506),
        'run':(.956,.47,.288),
        'standLining':(1.401,1.588,1.847),
        'frieze':(.643,.697,.776),
        'punched':(.584,.632,.709),
    }.items():
        m=bpy.data.materials.get('HZ · '+k)
        if not m:continue
        t=m.node_tree
        n=t.nodes
        if n.get('薄阴 · 材料校色'):continue
        b=next((p for p in n if p.type=='BSDF_PRINCIPLED'),None)
        if not b:continue
        q=n.new('ShaderNodeMixRGB')
        q.name=q.label='薄阴 · 材料校色'
        q.blend_type='MULTIPLY';q.inputs[0].default_value=1.;q.inputs[2].default_value=(*weight,1.)
        q.location=(b.location.x-234,b.location.y+361)
        base=b.inputs['Base Color']
        if base.is_linked:t.links.new(base.links[0].from_socket,q.inputs[1])
        else:q.inputs[1].default_value=base.default_value
        t.links.new(q.outputs[0],base)
        if k=='run':b.inputs['Specular IOR Level'].default_value=.195
        if k=='trackPaint':b.inputs['Specular IOR Level'].default_value=.31
        if k=='punched':b.inputs['Specular IOR Level'].default_value=.22
        print('STUDIO calibrated',k,flush=True)

def apply(scene,key,size):
    import bpy
    angles.apply_angle(scene,key,size)
    finishes()
    scene.world=dome(key)
    scene.view_settings.look='None'
    scene.view_settings.exposure={'heqin':.015,'westcourt':.168,'grandstand':.086,'canopy':.035}[key]
    fog=bpy.data.node_groups['空气透视 · 逐光线'].nodes
    fog['空气色'].inputs[1].default_value=(.734,.772,.836,1.)
    fog['空气色'].inputs[2].default_value=(1.256,1.307,1.418,1.)
    fog['消光系数'].inputs[1].default_value=-.000415
    scene.compositing_node_group.nodes['高光柔晕'].inputs['Strength'].default_value=.032

def render():
    import bpy,runpy
    args=sys.argv[sys.argv.index('--')+1:]
    todo=args[0].split(',')
    size=int(args[1]);folder=root/args[2]
    folder.mkdir(exist_ok=True,parents=True)
    sys.argv=['blender','--','--open','model/HZ2_Binjiang.blend','--width',str(size),
              '--samples',args[3],'--threshold',args[4],'--tile',args[5]]
    if '--cpu' in args[6:]:sys.argv.append('--cpu')
    state=runpy.run_path(str(root/'src/assemble.py'),run_name='__main__')
    sc=state['scene']
    for k in todo:
        assert k in frames
        state['worldpreset'](angles.VIEWS[k][1])
        apply(sc,k,size)
        sc.render.filepath=str(folder/(k+'.png'))
        bpy.context.view_layer.update()
        state['log']('Diffuse sky',k,sc.render.resolution_x,sc.render.resolution_y)
        bpy.ops.render.render(write_still=True)
        state['log']('Completed',k)

def main():
    from produce import invoke,locate,valid
    p=argparse.ArgumentParser()
    p.add_argument('--select',default=','.join(frames))
    p.add_argument('--blender')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--draft',action='store_true')
    p.add_argument('--batch',type=int,default=2)
    p.add_argument('--tile',type=int,default=1280)
    p.add_argument('--samples',type=int)
    p.add_argument('--target')
    p.add_argument('--size',type=int)
    q=p.parse_args()
    size=q.size or (1380 if q.draft else 3840)
    out=Path(q.target or ('work/cloud-proof' if q.draft else 'renders/overcast'))
    keys=q.select.split(',')
    assert set(keys).issubset(frames) and q.batch>0 and (root/out).resolve().is_relative_to(root)
    def good(k):
        f=root/out/(k+'.png')
        return valid(f,angles.dimensions(k,size))and f.stat().st_mtime>max(Path(__file__).stat().st_mtime,Path(angles.__file__).stat().st_mtime)
    todo=[k for k in keys if not good(k)]
    for j in range(0,len(todo),q.batch):
        names=todo[j:j+q.batch]
        invoke(locate(q.blender),str(Path(__file__).resolve()),[','.join(names),str(size),str(out),str(q.samples or (24 if q.draft else 256)),'.021'if q.draft else '.0082',str(q.tile)]+(['--cpu']if q.cpu else []),'diffuse-'+names[0])
        for k in names:assert good(k)
    print('Ready',len(keys),'diffuse views',flush=True)
if __name__=='__main__':
    if 'bpy'in sys.modules:render()
    else:main()
