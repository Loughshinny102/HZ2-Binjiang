"""Artist studies. Each shot starts from the complete packed exterior model."""
from pathlib import Path
from math import radians,cos,sin,pi,tau
import math,random,json,numpy as np
root=Path(__file__).resolve().parents[1]

def early_courts(scene,id):
    """Remove later sports additions only in comparisons with early photographs."""
    glyphs=0
    for ob in scene.objects:
        if any(t in ob.name for t in ('拱形桁架','白色张拉膜','司令台','东南弯道 · 计时')):
            ob.hide_render=True
        elif any('司令台 · 植栽' in c.name for c in ob.users_collection):
            ob.hide_render=True
        elif ob.name.startswith('字 · ') and any(c.name.startswith('09  风雨球场与看台') for c in ob.users_collection):
            ob.hide_render=True
            glyphs+=1
    if glyphs not in (10,12):
        raise RuntimeError(f'Historical screen: expected 10 or 12 detached titles, found {glyphs}')
    from early_court import dress
    dress(scene,id)
    print(f'STUDIO Historical court. Removed later stand, canopy and {glyphs} title meshes.',flush=True)

def align(scene,file,width,index=None):
    from mathutils import Vector,Matrix
    v=json.loads((root/'evidence'/file).read_text('utf8'))
    if index is not None:v=v['views'][index]
    c=scene.camera
    m=Matrix(v['camera_to_world']).to_4x4()
    m.translation=Vector(v['pose'][:3])
    c.matrix_world=m
    cam=c.data;cam.type='PERSP';cam.sensor_fit='HORIZONTAL';cam.sensor_width=36.
    cam.lens=v['lens_mm_at_36mm'];cam.shift_x=v['horizontal_shift'];cam.shift_y=v['vertical_shift']
    cam.dof.use_dof=False
    w,h=v['size_px'];scene.render.resolution_y=round(width*h/w)
def arrange(scene,id,width):
    import bpy
    if id in ('roofbay','panels','crowns'):
        from mathutils import Vector
        stations=json.loads((root/'assets/editions.json').read_bytes())['studies']
        pose=next(q['station'] for q in stations if q['id']==id)
        c=scene.camera
        c.data.type='PERSP';c.data.sensor_fit='HORIZONTAL';c.data.sensor_width=36.
        c.data.lens=pose['lens'];c.data.dof.use_dof=False
        c.data.shift_x=c.data.shift_y=0.
        c.location=Vector(pose['eye'])
        c.rotation_euler=(Vector(pose['aim'])-c.location).to_track_quat('-Z','Y').to_euler()
        scene.render.resolution_y=round(width*1280/1880)
        return
    if id.startswith('art_'):
        from vision import art
        art(scene,id[4:],width)
        return
    if id=='interreflections':
        # The sky and buildings seen by the polished metals, from their own centres.
        # Remove the centre on all ray types. Camera-only invisibility leaves
        # black silhouettes in the downward directions inside the sculpture.
        key=scene.camera.name[4:]
        cam,hide={
           'hero':((7.39,35.56,2.26),('涌泉池 · 泉石','金石交界')),
           'leaf':((-62.13,77.05,1.88),('三水一生 · 镜面水滴',))
        }[key]
        scene.camera.location=cam
        activated=[]
        for ob in scene.objects:
            if any(s in ob.name for s in ('涌泉池 · 泉石','金石交界','三水一生 · 镜面水滴')):
                hit=any(s in ob.name for s in hide)
                ob.hide_render=hit
                if hit:activated.append(ob.name)
        assert activated
        bpy.context.view_layer.update()
        print('STUDIO Local light probe',key,cam,activated,flush=True)
        return
    if id.startswith('close_'):
        from finery import finish_greenery
        finish_greenery(scene,id[6:])
        return
    if id in ('gatecourt','abovehall','flightfit','westfit'):
        from mathutils import Matrix, Vector
        f={'gatecourt':'flag-court','abovehall':'terrace-fit','flightfit':'campus-flight','westfit':'west-flight'}[id]
        data=json.loads((root/('evidence/'+f+'.json')).read_text('utf8'))
        p=data['views'][0]['pose'] if id=='gatecourt'else data['pose']
        x,y,z,yaw,pitch,roll,focal,sx,sy=p
        w,h=data.get('resolution',(1880,1280))
        a,b,c=map(radians,[yaw,pitch,roll])
        u=Vector((cos(a),-sin(a),0.));v=Vector((-sin(a)*sin(b),-cos(a)*sin(b),cos(b)))
        f=Vector((sin(a)*cos(b),cos(a)*cos(b),sin(b)))
        matrix=Matrix((u*cos(c)+v*sin(c),v*cos(c)-u*sin(c),-f)).transposed().to_4x4()
        matrix.translation=Vector((x,y,z))
        camera=scene.camera
        camera.matrix_world=matrix
        lens=camera.data;lens.type='PERSP';lens.sensor_fit='HORIZONTAL';lens.sensor_width=36.
        lens.lens=36.*focal/w;lens.shift_x=-sx/w;lens.shift_y=sy/w;lens.dof.use_dof=False
        scene.render.resolution_y=round(width*h/w)
        scene.view_settings.exposure+=.34
        if id in ('flightfit','westfit'):
            early_courts(scene,id)
    north_ids=('northa','northfield','northcourt','northline','heqin','swfront')
    if id in north_ids:
        n=north_ids.index(id)
        align(scene,'north-fit.json',width,n)
        scene.view_settings.exposure+=(.296,.263,.211,.237,.638,.462)[n]
        # These reference plates predate the new grandstand.
        if id in ('northa','northfield','northcourt','northline','swfront'):
            early_courts(scene,id)
    match_ids=('sc32','sc29','sc04','vrgarden','vrwest')
    if id in match_ids:
        n=match_ids.index(id)
        align(scene,'garden-fit.json',width,n)
        if n in (3,4):scene.view_settings.exposure+=.42
        if n<3:
            for ob in scene.objects:
                if '睡莲与荷花' in ob.name or '粉荷' in ob.name:ob.hide_render=True
        if n<=1:
            from solar import photo_daylight
            when=json.loads((root/'evidence/garden-fit.json').read_text('utf8'))['views'][n]['solar']
            photo_daylight(scene,1,when['local_time'])
            scene.view_settings.exposure+=.528 if n==0 else .648
        if n==2:
            scene.view_settings.exposure+=.911
            scene.camera.data.dof.use_dof=True
            scene.camera.data.dof.focus_distance=11.946
            scene.camera.data.dof.aperture_fstop=5.1
    if id in ('reference','snowview'):align(scene,'reverse-fit.json',width)
    if id.startswith('snow'):
        from snowfield import winter
        winter(scene,'eve' in id)
    if id.startswith(('harvest','early')) or id in ('green','daybreak','showers','lily'):
        from leaves import season
        season(scene,id)
    bpy.context.view_layer.update()
