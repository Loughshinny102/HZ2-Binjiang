"""Photo-aligned exterior views for the updated model.

Run with Python. Blender is launched as a separate process and opens the
packed campus read-only. No reference photographs or other media required.
python src/site_angles.py --draft
python src/site_angles.py --select grandstand,canopy
"""
from pathlib import Path
import sys, os, json, math
ROOT=Path(__file__).resolve().parents[1]
# key: frame; packed sky / ambient preset; EV; estimated pinhole extrinsics,
# focal and principal-point offsets, expressed at the calibration frame size.
VIEWS={
'heqin':((1706,1280),'field',.23,[120.69547076,141.07065453,1.88511234,27.97154138,21.17806331,-.95171538,1284.55700874,-18.42053853,-28.90211288]),
'westcourt':((1280,1706),'northstar',.46,[-182.5131,27.85733,2.58098,-19.3248,4.8896,2.98985,1302.09744,-21.36869,63.50822]),
'grandstand':((1706,1280),'track',.31,[137.77245429,170.35385512,1.74684414,-133.67487355,11.61088376,-1.60349277,1340.52376269,-3.16120594,10.67036423]),
'canopy':((1706,1280),'track',.31,[142.8866218,177.6182035,1.8254943,-115.3803204,16.7320238,.946877,1358.4291627,15.3171225,2.3115551]),
'courts':((8192,5464),'layup',.951,[86.063915,158.312309,1.49854,-181.184991,-.093332,.534988,3829.978972,-2.063497,1289.073826]),
'forecourt':((1920,1200),'natatorium',.24,[111.42,159.72,5.09,-39.,10.74,0.,964.,0.,0.]),
'poolvault':((1920,1200),'skywalk',-.016,[43.822,122.015,55.698,28.086,-28.526,0.,1617.,0.,0.]),
'timing':((1280,960),'gum',.423,[198.6199,35.2742,1.6464,102.261,7.6382,.8442,1045.874,0.,0.]),
'gym':((1920,1200),'gum',.27,[23.332,25.981,2.133,71.383,11.607,0.,1161.,0.,0.]),
'redbrick':((1920,1200),'trackside',.159,[174.57,106.71,3.821,-90.,4.751,.0,988.,0.,.0]),
}
def dimensions(key,longside):
    w,h=VIEWS[key][0]
    return (longside,round(longside*h/w)) if w>=h else (round(longside*w/h),longside)
TITLES={
    'heqin':'鹤琴书院 · 北弯道',
    'westcourt':'西区 · 石阶与连廊',
    'grandstand':'主看台 · 沿跑道望去',
    'canopy':'主看台 · 北端与计时杆',
    'courts':'风雨球场 · 篮下',
    'forecourt':'游泳馆 · 东南角与教师公寓',
    'poolvault':'游泳馆 · 筒拱与八道天窗',
    'timing':'东南弯道 · 短臂计时杆',
    'gym':'君复体育馆 · 西门',
    'redbrick':'主看台 · 校史屏幕',
}
def screen(scene):
    import bpy
    name='看台屏幕 · 待机'
    existing=scene.objects.get(name)
    if existing is not None:return existing
    # Daytime site comparison. An unlit display covers the original assembly slide
    # only in the two matching exterior views. This does not modify the master.
    shade=bpy.data.materials.new('LED / 待机')
    shade.use_nodes=True
    bs=next(n for n in shade.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(.014,.015,.018,1.)
    bs.inputs['Roughness'].default_value=.41
    ma=math.radians(89.55)
    va=[(118.65+x*math.cos(ma)-depth*math.sin(ma),
         106.42+x*math.sin(ma)+depth*math.cos(ma),z+.149)
        for depth in [6.57,6.842] for x,z in [(-9.548,3.791),(9.548,3.791),(9.548,9.869),(-9.548,9.869)]]
    plane=bpy.data.meshes.new('Standby')
    plane.from_pydata(va,[],[(0,1,2,3),(1,5,6,2),(0,3,7,4),(2,6,7,3),(0,4,5,1)])
    plane.update()
    visor=bpy.data.objects.new('看台屏幕 · 待机',plane)
    visor.data.materials.append(shade)
    scene.collection.objects.link(visor)
    return visor

def apply_angle(scene,key,longside):
    from mathutils import Matrix,Vector
    visor=screen(scene)
    visor.hide_render=key not in ('grandstand','canopy')
    (w,h),world,ev,pose=VIEWS[key]
    x,y,z,az,el,roll,f,sx,sy=pose
    assert scene.camera.name=='CAM_'+world
    visor.hide_viewport=visor.hide_render
    scene.view_settings.exposure=ev
    c=scene.camera
    a,b,g=map(math.radians,[az,el,roll]);s=math.sin;k=math.cos
    i=Vector((k(a),-s(a),0.))
    j=Vector((-s(a)*s(b),-k(a)*s(b),k(b)))
    d=Vector((s(a)*k(b),k(a)*k(b),s(b)))
    T=Matrix((i*k(g)+j*s(g),j*k(g)-i*s(g),-d)).transposed().to_4x4()
    T.translation=(x,y,z)
    c.matrix_world=T
    lens=c.data;lens.type='PERSP';lens.sensor_fit='HORIZONTAL';lens.sensor_width=36.
    lens.lens=f*36./w;lens.shift_x=-sx/w;lens.shift_y=sy/w;lens.dof.use_dof=False
    scene.render.resolution_x,scene.render.resolution_y=dimensions(key,longside)
    scene.render.image_settings.file_format='PNG'

def render():
    import bpy, runpy
    args=sys.argv[sys.argv.index('--')+1:]
    sel=args[0].split(',')
    longside=int(args[1])
    out=ROOT/args[2]
    out.mkdir(exist_ok=True,parents=True)
    sys.argv=['blender','--','--open','model/HZ2_Binjiang.blend','--width',str(longside),
              '--samples',args[3],'--threshold',args[4],'--tile',args[5]]
    if '--cpu'in args[6:]:sys.argv.append('--cpu')
    module=runpy.run_path(str(ROOT/'src/assemble.py'),run_name='__main__')
    scene=module['scene']
    for key in sel:
        module['worldpreset'](VIEWS[key][1])
        apply_angle(scene,key,longside)
        scene.render.filepath=str(out/(key+'.png'))
        bpy.context.view_layer.update()
        module['log']('Reference view',key,scene.render.resolution_x,scene.render.resolution_y)
        bpy.ops.render.render(write_still=True)
        module['log']('Completed',key)
def launch():
    from argparse import ArgumentParser
    from produce import invoke,locate,valid
    p=ArgumentParser()
    p.add_argument('--select',default=','.join(VIEWS))
    p.add_argument('--blender')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--draft',action='store_true')
    p.add_argument('--force',action='store_true')
    p.add_argument('--long',type=int)
    p.add_argument('--batch',type=int,default=2)
    p.add_argument('--tile',type=int,default=1280)
    p.add_argument('--target')
    p.add_argument('--samples',type=int)
    q=p.parse_args()
    longside=q.long or (1120 if q.draft else 3840)
    out=Path(q.target or ('work/site-angles' if q.draft else 'renders/site'))
    selected=q.select.split(',')
    assert set(selected).issubset(VIEWS) and q.batch>0
    queue=[k for k in selected if q.force or not valid(ROOT/out/(k+'.png'),dimensions(k,longside))]
    for i0 in range(0,len(queue),q.batch):
        names=queue[i0:i0+q.batch]
        invoke(locate(q.blender),'site_angles.py',[','.join(names),str(longside),str(out),str(q.samples or (24 if q.draft else 256)),'.022'if q.draft else '.0085',str(q.tile)]+(['--cpu']if q.cpu else []),'site-'+names[0])
        for name in names:assert valid(ROOT/out/(name+'.png'),dimensions(name,longside))
    print('OK',len(selected),'site angles',flush=True)
if __name__=='__main__':
    if 'bpy' in sys.modules:render()
    else:launch()
