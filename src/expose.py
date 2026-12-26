"""Apply a camera exported by HZ2_Binjiang.html to a new, unsaved Blender session.
Run in Blender background mode via 渲染我的机位.cmd. Arguments following '--':
   view.hz2.json                  write PNG under 我的画面
   --proof view.hz2.json          render a smaller study
   --validate report.json *.json  evaluate projection matrices only
   --example dir *.json           render 960px evaluation pictures under dir
Camera input is strictly data. No paths or scripts are taken from JSON.
"""
from pathlib import Path
import sys,os,math,json,datetime,argparse,runpy,re
import bpy
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
from solar import sun_position

def require(test,msg='机位文件无效。请重新从校园三维模型导出 JSON。'):
    if not test:raise ValueError(msg)
def scalar(x,a,b):
    return type(x) in (float,int) and math.isfinite(x) and a<=x<=b
def triple(v,limit=5000):
    return type(v)is list and len(v)==3 and all(scalar(a,-limit,limit)for a in v)
def camera_data(p):
    require(p.suffix.lower()=='.json' and p.is_file() and 60<=p.stat().st_size<=16384)
    d=json.loads(p.read_text('utf-8-sig'))
    require(type(d)is dict and d['schema']=='hz2.camera/1' and d['mode']in ('walk','orbit'))
    require(triple(d['eye'])and triple(d['pivot'])and len(d['basis'])==3)
    require(all(triple(k,1.00001)for k in d['basis']))
    eye=Vector(d['eye']);center=Vector(d['pivot'])
    right,up,back=[Vector(k) for k in d['basis']]
    require(max(abs(t.length-1.)for t in (right,up,back))<1e-5)
    require((right.cross(up)-back).length<1e-5 and abs(right.dot(up))<1e-5)
    require(((eye-center).normalized()-back).length<1e-4)
    require(scalar(d['vfov'],31.999,86.001)and scalar(d['aspect'],.05,20)and scalar(d['near'],.01,64))
    f=d['frame'];ratios={'view':d['aspect'],'wide':16/9,'cinema':2.4,'square':1,'tall':9/16}
    aspect=ratios[f['crop']];w,h=f['width'],f['height']
    require(type(w)is int and type(h)is int and min(w,h)>=192 and max(w,h)==3840)
    require(abs(min(w,h)-min(aspect,1/aspect)*3840)<.501)
    tangent=math.tan(math.radians(d['vfov']*.5))*min(1,d['aspect']*h/w)
    require(scalar(f['vertical'],.1,86.001)and abs(f['vertical']-2*math.degrees(math.atan(tangent)))<1e-5)
    require(d['style']in ('auto','hero','warm','ruby','gilt','azure','reflect'))
    require(d['background']in ('full','alpha')and d['light']in ('clear','gold','solar'))
    require(all(type(d['layers'][s])is bool for s in ('west','trees','roof','city','shade','reflect','leafDetail')))
    if d['light']=='solar':
        require(type(d['minute'])is int and 240<=d['minute']<=1200)
        require(re.fullmatch('[0-9]{4}-[0-9]{2}-[0-9]{2}',d['date']) and 2000<=datetime.date.fromisoformat(d['date']).year<=2100)
    return d

def preset(d):
    # Direction is civil time or the preview's indicative sunny / golden bearing.
    if d['style']!='auto':return d['style'],None
    if d['light']=='solar':
        hours,mins=divmod(d['minute'],60)
        s=sun_position('%s %02d:%02d:00'%(d['date'],hours,mins))
    else:
        x,y,z=(264,-261,438)if d['light']=='clear'else (-372,-203,213)
        v=Vector((x,y,z)).normalized()
        s=dict(enu=list(v),azimuth_north_clockwise=math.degrees(math.atan2(v[0],v[1]))%360,
               elevation=math.degrees(math.asin(v[2])),local_time=d['light'])
    alt=s['elevation']
    key='hero' if alt>=30 else 'warm'if alt>=9 else 'ruby'if alt>0 else 'azure'if alt>-4 else 'reflect'
    return key,s

def projection(scene,cam,d,long_edge=3840):
    c=cam.data;f=d['frame'];scale=long_edge/3840
    w,h=[max(8,round(q*scale))for q in [f['width'],f['height']]]
    r=scene.render
    r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1
    cam.rotation_mode='QUATERNION'
    pose=Matrix(d['basis']).transposed().to_4x4();pose.translation=Vector(d['eye'])
    cam.matrix_world=pose
    c.type='PERSP';c.sensor_fit='HORIZONTAL';c.sensor_width=36.
    c.shift_x=c.shift_y=0.;c.dof.use_dof=False
    c.clip_start=d['near'];c.clip_end=14500.
    c.lens=18./(math.tan(math.radians(f['vertical']*.5))*w/h)
    scene.camera=cam
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    evaluated=cam.evaluated_get(dg)
    clip=evaluated.calc_matrix_camera(dg,x=w,y=h,scale_x=1.,scale_y=1.)@evaluated.matrix_world.inverted()
    # Validate rays using the canvas FOV *before* the centred crop. Independent
    # of the stored post-crop angle and the derived Blender lens.
    from numpy import array as arr
    right,up,back=[arr(b,'f8')for b in d['basis']]
    edge=math.tan(math.radians(d['vfov']*.5))*min(1,d['aspect']*f['height']/f['width'])
    M=arr(clip,'f8');worst=0.;n=0
    for z in [max(3.35,d['near']*1.5),35.,198.,520.]:
        for i in range(9):
            for j in range(7):
                a=i/4-1;b=j/3-1
                xyz=arr(d['eye'],'f8')+z*(edge*(a*right*w/h+b*up)-back)
                px=M@[*xyz,1.]
                err=math.hypot((px[0]/px[3]-a)*w*.5,(px[1]/px[3]-b)*h*.5)
                worst=max(worst,err);n+=1
    info={'mode':d['mode'],'resolution':[w,h],'lens36_mm':round(c.lens,6),
          'eye_m':d['eye'],'rays':n,'error_px':round(float(worst),7),'light':preset(d)[0],
          'sky':d['light'],'background':d['background']}
    print('STUDIO 0.0 Reprojection',w,h,n,'rays',info['error_px'],'px',flush=True)
    require(worst<.15,'镜头投影检查失败。')
    return info

def align_sky(scene,key,pos):
    # Match the azimuth of the circumsolar sky. The angular height of the HDR
    # is remapped without moving the horizon. A separate sun drives shadows.
    az=pos['azimuth_north_clockwise'];alt=pos['elevation']
    hdr={'hero':(124.23,47.86),'warm':(126.08,19.12),'ruby':(125.9,2.24),'azure':(130.3,4.61),'reflect':(127.4,15.86)}
    bearing,elevation=hdr[key]
    world=scene.world=scene.world.copy()
    world.name='我的机位 · 天空'
    nt=world.node_tree
    def take(kind):return next(t for t in nt.nodes if t.type==kind)
    rot=take('VECTOR_ROTATE');env=take('TEX_ENVIRONMENT')
    rot.inputs['Angle'].default_value=math.radians(az-bearing)
    if alt<=0:
        scene.view_settings.exposure=.45 if key=='reflect'else .23
        print('STUDIO 0.0 Below horizon',alt,flush=True)
        return
    # Steering the radiance peak separately from the HDR avoids double shadows.
    scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
    scale.label='保持水平线';scale.location=(-535,220)
    s=math.tan(math.radians(elevation))/math.tan(math.radians(max(.6,min(89,alt))))
    scale.inputs[1].default_value=(1.,1.,s)
    nt.links.new(rot.outputs[0],scale.inputs[0]);nt.links.new(scale.outputs[0],env.inputs[0])
    # Keep the full-resolution sky for the camera. Limit indirect radiance from
    # the original sun before adding the physically oriented directional light.
    bound=nt.nodes.new('ShaderNodeVectorMath');bound.operation='MINIMUM';bound.location=(-219,301)
    peak=4.6 if key=='hero'else 4.0
    bound.inputs[1].default_value=(peak,peak,peak)
    ray=take('LIGHT_PATH')
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-57,320);mix.label='只看天空时保留光盘'
    outputs=[l.to_socket for l in env.outputs[0].links]
    nt.links.new(env.outputs[0],bound.inputs[0])
    nt.links.new(bound.outputs[0],mix.inputs[1]);nt.links.new(env.outputs[0],mix.inputs[2])
    nt.links.new(ray.outputs['Is Camera Ray'],mix.inputs[0])
    for dest in outputs:nt.links.new(mix.outputs[0],dest)
    lamp=bpy.data.lights.new('杭州 · 当地日照','SUN')
    lamp.angle=math.radians(.57+max(0,(12-alt)/12)*.24)
    lamp.energy=6.68*(1-math.exp(-alt/8.8))
    f=1-math.exp(-alt/16.7)
    lamp.color=(1.,.43+.498*f,.171+.665*f)
    obj=bpy.data.objects.new(lamp.name,lamp)
    scene.collection.objects.link(obj)
    direction=Vector(pos['enu']).normalized()
    obj.location=direction*191.
    obj.rotation_mode='QUATERNION';obj.rotation_quaternion=(-direction).to_track_quat('-Z','Y')
    scene.view_settings.exposure=.036 if key=='hero'else (.12 if key=='warm'else .29)
    bpy.context.view_layer.update()
    recovered=obj.matrix_world.to_3x3()@Vector((0.,0.,1.))
    require((recovered-direction).length<1e-5)
    print('STUDIO 0.0 Sun',round(az,4),round(alt,4),'vector',tuple(round(t,6)for t in recovered),flush=True)

def apply_frame(d,proof=False,cpu=False,long_edge=3840):
    key,sun=preset(d)
    args=['--open','model/HZ2_Binjiang.blend','--width',str(long_edge),'--samples','32'if proof else '320',
          '--threshold','.019' if proof else '.0075','--tile','1536','--primary',key]
    if cpu:args+=['--cpu']
    earlier=sys.argv
    try:
        sys.argv=[str(HERE/'assemble.py'),'--',*args]
        scene_lib=runpy.run_path(str(HERE/'assemble.py'))
    finally:sys.argv=earlier
    scene=scene_lib['scene']
    cam=bpy.data.objects.new('我的机位',bpy.data.cameras.new('我的镜头'))
    scene.collection.objects.link(cam)
    info=projection(scene,cam,d,long_edge)
    scene_lib['mist']({**scene_lib['camDict'][key],'pos':d['eye'],'look':d['pivot'],'ortho':False})
    if sun:align_sky(scene,key,sun)
    alpha=d['background']=='alpha'
    scene.render.film_transparent=alpha
    scene.render.image_settings.color_mode='RGBA' if alpha else 'RGB'
    bpy.data.collections['C  校外街景与地形'].hide_render=alpha
    bpy.data.collections['B  西区 · 原有校舍'].hide_render=not d['layers']['west']
    if not d['layers']['trees']:
        for g in bpy.data.collections:
            if ' · 植栽'in g.name:g.hide_render=True
    if not d['layers']['roof']:
        for obj in scene.objects:
            if obj.name.startswith('白色张拉膜'):obj.hide_render=True
    return scene,info
def choose_file(title='选择从杭州二中三维预览导出的机位',filters='机位文件 (*.json)\0*.json\0\0',initial=None):
    if os.name!='nt':raise ValueError('请在命令行指定机位 JSON。')
    from ctypes import Structure,c_void_p,c_uint,c_ushort,c_wchar_p,c_size_t,cast,sizeof,create_unicode_buffer,windll,byref
    class Picker(Structure):
        _fields_=[('size',c_uint),('owner',c_void_p),('instance',c_void_p),('filters',c_wchar_p),
                  ('customFilter',c_void_p),('maxFilter',c_uint),('filterIndex',c_uint),('file',c_wchar_p),
                  ('maxFile',c_uint),('titleFile',c_void_p),('maxTitle',c_uint),('initialDir',c_wchar_p),
                  ('title',c_wchar_p),('flags',c_uint),('offset',c_ushort),('ext',c_ushort),
                  ('extension',c_wchar_p),('private',c_size_t),('hook',c_void_p),('template',c_wchar_p),
                  ('reserved',c_void_p),('reserved1',c_uint),('extraFlags',c_uint)]
    dialog=Picker();dialog.size=sizeof(Picker)
    name=create_unicode_buffer(32000)
    dialog.maxFile=len(name);dialog.file=cast(name,c_wchar_p)
    dialog.title=title
    dialog.filters=filters
    dialog.filterIndex=1;dialog.flags=0x80000|0x1000|0x800|8
    folder=initial or Path.home()/'Downloads'
    if folder.is_dir():dialog.initialDir=str(folder)
    if windll.comdlg32.GetOpenFileNameW(byref(dialog))==0:return None
    return Path(name.value)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--validate',type=Path)
    p.add_argument('--example',type=Path)
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--proof',action='store_true')
    p.add_argument('files',type=Path,nargs='*')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not args.files:
        f=choose_file()
        if not f:return
        args.files=[f]
    if args.validate:
        scene=bpy.context.scene;cam=scene.camera
        reports=[]
        for f in args.files:
            d=camera_data(f);r=projection(scene,cam,d)
            reports.append(dict(sample=f.stem,**r))
        args.validate.write_text(json.dumps(reports,indent=1,ensure_ascii=False),'utf8');return
    trial=args.proof or args.example
    if not args.example:
        folder=ROOT/'我的画面'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        folder.mkdir(exist_ok=False,parents=True)
    else:
        folder=args.example.resolve()
        folder.mkdir(exist_ok=True,parents=True)
    for i,f in enumerate(args.files):
        d=camera_data(f.resolve())
        scene,info=apply_frame(d,trial,args.cpu,960 if trial else 3840)
        token=('试片'if trial else '滨江校园')+'_'+str(i+1).zfill(2)
        dst=folder/(token+'.png')
        print('STUDIO 0.0 Rendering',dst,flush=True)
        scene.render.filepath=str(dst)
        bpy.ops.render.render(write_still=True)
        require(dst.is_file(),'Blender 未能写入目标图像，请检查输出文件夹。')
        (folder/(token+'.hz2.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
        print('STUDIO 0.0 Saved',dst,flush=True)
if __name__=='__main__':main()

