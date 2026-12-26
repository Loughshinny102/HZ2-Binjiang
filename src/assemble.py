"""Create the Cycles master from the shared scene description."""
from pathlib import Path
import bpy, sys, math, os, random, time, json, numpy as np
from mathutils import Vector, Matrix
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from surfaces import material,MATS,P
from windows import panes
from illumination import build_lights,set_lights
import argparse
parse=argparse.ArgumentParser()
parse.add_argument('--tag',default='campus')
parse.add_argument('--width',type=int,default=1120)
parse.add_argument('--samples',type=int,default=8)
parse.add_argument('--save',default='')
parse.add_argument('--out',default='work/test')
parse.add_argument('--cams',default='')
parse.add_argument('--primary',default='')
parse.add_argument('--setup-only',action='store_true',help='Prepare one camera and all render settings, then return the scene without rendering')
parse.add_argument('--selection',action='store_true')
parse.add_argument('--plants',type=int,default=1)
parse.add_argument('--step',type=int,default=1)
parse.add_argument('--draft',action='store_true')
parse.add_argument('--cpu',action='store_true')
parse.add_argument('--nofog',action='store_true')
parse.add_argument('--open',default='')
parse.add_argument('--sphere',action='store_true',help='Full equirectangular panorama, north at the centre')
parse.add_argument('--threshold',type=float,default=None)
parse.add_argument('--relight',help='JSON of replacement light preset and exposure by camera key')
parse.add_argument('--tile',type=int,help='Render tile size for memory-constrained GPUs')
parse.add_argument('--keep',action='store_true')
parse.add_argument('--edition',help='One independent seasonal or study camera')
parse.add_argument('--version',default='01')
parse.add_argument('--photo-index',type=int,choices=range(9))
parse.add_argument('--overcast',action='store_true',help='Use the diffuse sky for a matching field perspective')
parse.add_argument('--site-angle',default='',help='One of the calibrated exterior study poses')
args=parse.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
W=root/'work'
argv=args
# Optional short hand-off between processes on a single graphics card.
# A read-only preview or export test can reserve a batch boundary by placing
# its UNIX deadline in work/preview.until. Missing and expired files do nothing.
if args.open and not args.setup_only and os.getenv('HZ2_AUX')!='1' and (W/'preview.until').is_file():
    tmax=time.monotonic()+(930 if (W/'candidate.stage').is_file() else 310)
    while time.monotonic()<tmax:
        try:left=float((W/'preview.until').read_text('ascii'))-time.time()
        except (ValueError,OSError):break
        if left<=0:break
        if not (W/'preview.active').exists():(W/'preview.active').write_text(str(os.getpid()),'ascii')
        time.sleep(min(.9,left))
    (W/'preview.active').unlink(missing_ok=True)
start=time.time()
def log(*s):print('STUDIO %.1f'%(time.time()-start),*s,flush=True)
if args.open:
    if args.save:raise ValueError('Use --save when assembling from source only')
    bpy.ops.wm.open_mainfile(filepath=str(root/args.open),load_ui=args.setup_only,use_scripts=False)
    if bpy.data.texts.get('镜位数据库.json'):
        camDict=json.loads(bpy.data.texts['镜位数据库.json'].as_string())
        db={'cameras':list(camDict.values())}
    else:raise RuntimeError('The model has no saved camera table')
else:
    db=json.loads((W/(args.tag+'.json')).read_text('utf8'))
    camDict={a['key']:a for a in db['cameras']}
    if args.selection:
        selected=json.loads((root/'assets/production.json').read_text('utf8'))
        camDict={k:camDict[k]for k in selected['keep']}
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def col(name):
    c=bpy.data.collections.get(name)
    if not c:
        c=bpy.data.collections.new(name);scene.collection.children.link(c)
        try:c.color_tag='COLOR_%02d'%(1+(int(name[:2])%8))
        except:pass
    return c
def addobj(name,data,target):
    o=bpy.data.objects.new(name,data)
    col(target).objects.link(o)
    return o
def construct():
    from pond import assign
    for k in db['materials']:
        if k not in P:raise KeyError(k)
        material(k)
    data=np.load(W/(args.tag+'.npz'))
    for g in db['groups']:
        key=g['key'];name=g['name']
        if g['lod']==1:name+=' ‣ 细部'
        elif g['lod']==2:name+=' ‣ 渲染'
        v=data[key+'v'];f=data[key+'f'];mid=data[key+'m'];sm=data[key+'s']
        if not len(v):continue
        orig=(v.max(0)+v.min(0))*.5
        orig[2]=v.min(0)[2];orig=orig.round(3)
        me=bpy.data.meshes.new(name)
        for k in g['mats']:me.materials.append(assign(MATS[k],k,name))
        if args.draft and g['lod']>1:continue
        lengths=(3+(f[:,3]!=-1)).astype(np.int32)
        starts=np.cumsum(lengths,dtype=np.int32)-lengths
        loops=f[f>=0].ravel().astype(np.int32,copy=False)
        me.vertices.add(len(v));me.vertices.foreach_set('co',(v-orig).ravel())
        me.loops.add(len(loops));me.loops.foreach_set('vertex_index',loops)
        me.polygons.add(len(f))
        me.polygons.foreach_set('loop_start',starts)
        me.polygons.foreach_set('material_index',mid.astype('i4'))
        me.polygons.foreach_set('use_smooth',sm.astype(bool))
        me.update(calc_edges=True)
        # Eight different projections are not required for a box. Use a metric orthographic plane per face.
        if key+'uv' in data:
            uv=me.uv_layers.new(name='植物表面')
            uv.data.foreach_set('uv',data[key+'uv'][loops].astype(np.float32).ravel())
            me.update()
        elif any(P[k][3] for k in g['mats']):
            uv=me.uv_layers.new(name='米制表面')
            nor=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
            nor=nor/np.maximum(1e-7,np.linalg.norm(nor,axis=1)[:,None])
            u=np.stack((-nor[:,1],nor[:,0],np.zeros(len(f),np.float32)),1)
            u=u/np.maximum(np.linalg.norm(u,axis=1)[:,None],1e-7)
            u[abs(nor[:,2])>.998]=[1,0,0]
            q=np.cross(nor,u)
            uvco=np.stack([np.sum(v[loops]*np.repeat(t,lengths,axis=0),axis=1) for t in [u,q]],axis=1)
            uv.data.foreach_set('uv',uvco.astype(np.float32).ravel())
            me.update()
        panes(me,g['mats'],v,f,mid,starts,lengths)
        obj=addobj(name,me,g['col']);obj.location=orig
        if g['bevel'] and g['lod']==0 and len(f)<42000 and not args.draft:
            b=obj.modifiers.new('细部倒角','BEVEL');b.width=g['bevel'];b.segments=2;b.limit_method='ANGLE'
            b.angle_limit=math.radians(35);b.use_clamp_overlap=False;b.harden_normals=True
        if '远景' in g['col'] and '远山' in g['name']:obj.visible_shadow=False
    build_lights(db,data,addobj)
    data.close()
    log('Built geometry',len(bpy.data.objects))
def labels():
    from font_paths import MODEL_FONTS,font_files
    fonts={k:bpy.data.fonts.load(str(p)) for k,p in font_files(MODEL_FONTS).items()}
    objs=[]
    for text,x,y,z,theta,w,h,m,fmt,depth,flat,target in db['labels']:
        name='字 · '+text
        font=bpy.data.curves.new(name,'FONT');font.body=text
        font.font=fonts.get(fmt,fonts.get('kai',font.font))
        font.align_x='CENTER';font.align_y='CENTER'
        font.resolution_u=6;font.extrude=depth*.5/max(w/len(text),h);font.bevel_depth=.003
        font.bevel_resolution=1
        o=addobj(name,font,target)
        o.location=(x,y,z);o.rotation_euler=(0 if flat else math.pi/2,0,theta)
        font.materials.append(material(m))
        objs.append((o,w,h))
    bpy.context.view_layer.update()
    for o,w,h in objs:
        # Convert contours to geometry so no proprietary font files need to be packaged.
        bb=np.array(o.bound_box);size=(bb.max(0)-bb.min(0));center=(bb.max(0)+bb.min(0))/2
        if size[0]<.0001:continue
        scl=Vector((w/size[0],h/max(size[1],1e-4),h))
        m=Matrix.Diagonal(scl.to_4d());m[3][3]=1
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.transform(m@Matrix.Translation(Vector((-center[0],-center[1],0.))))
        ob=bpy.data.objects.new(o.name+'_铸字',me)
        o.users_collection[0].objects.link(ob)
        ob.location=o.location;ob.rotation_euler=o.rotation_euler
        bpy.data.objects.remove(o,do_unlink=True)
    for f in list(bpy.data.curves):
        if not f.users:bpy.data.curves.remove(f)
    for font in list(bpy.data.fonts):
        if not font.users and font.name!='Bfont':bpy.data.fonts.remove(font)
def plants():
    if not args.plants:return
    with bpy.data.libraries.load(str(W/'nursery.blend'),link=False) as (src,tgt):
        tgt.objects=[x for x in src.objects if x.startswith('Lib_')]
    lib={}
    for a in tgt.objects:lib.setdefault(a['plant'],[]).append(a)
    for k in lib:lib[k].sort(key=lambda o:o.name)
    log('Vegetation library',list(lib))
    rng=random.Random(1188)
    mapping={'tree':'tree_small_02','oak':'island_tree_02','sapling':'tree_small_02','boxwood':'searsia_lucida','shrub':'shrub_02','hedge':'searsia_lucida','fern':'fern_02','grass':'grass_medium_01','flowers':'shrub_04','twig':'searsia_lucida'}
    cache=np.load(W/'plants.npz')
    for k,spec in json.loads((W/'plants.json').read_text('utf8')).items():
        f=cache[k+'_f'];v=cache[k+'_v']
        me=bpy.data.meshes.new('四季 · '+k)
        for m in spec['m']:me.materials.append(material(m))
        me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
        me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
        me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32))
        me.polygons.foreach_set('material_index',cache[k+'_m']);me.polygons.foreach_set('use_smooth',cache[k+'_s'].astype(bool))
        me.update(calc_edges=True)
        ob=bpy.data.objects.new('spec_'+k,me);ob['width']=spec['w'];ob['height']=spec['h']
        lib[k]=[ob];mapping[k]=k
    cache.close()
    for i,(typ,x,y,z,h,w,a,seed,grp) in enumerate(db['plants']):
        if typ not in mapping:continue
        if args.plants==2 and (x>67 or y>90 or x<-86):continue
        if args.step>1 and i%args.step and min(x,0)**2+(y-43)**2>3200:continue
        choices=lib[mapping[typ]]
        if typ=='twig':choices=choices[1:5]
        if typ=='grass':choices=choices[:8]
        base=choices[seed%len(choices)]
        ob=addobj(typ,base.data,grp+' · 植栽')
        ow=max(.01,base['width']);oh=max(.01,base['height'])
        ob.scale=(w/ow,w/ow*rng.uniform(.86,1.08),h/oh)
        if typ in ('flowers','hedge','privet'):ob.scale.y*=1.04
        ob.rotation_euler=(rng.uniform(-.04,.04),rng.uniform(-.04,.04),a)
        ob.location=(x,y,z-h*.015)
        ob.display_type='BOUNDS'
        if typ in ['tree','oak','cam0','cam1','cam2','platanus','willow','cherry','orange']:ob.display_bounds_type='SPHERE'
    for group in lib.values():
        for ob in group:bpy.data.objects.remove(ob,do_unlink=True)
    log('Instanced plants',len(db['plants']))
def cameras():
    for k,info in camDict.items():
        ca=bpy.data.cameras.new(info['title'])
        ob=addobj('CAM_'+k,ca,'00  预置镜位')
        ob.location=Vector(info['pos'])
        ob.rotation_euler=(Vector(info['look'])-ob.location).to_track_quat('-Z','Y').to_euler()
        ca.lens=info['lens'];ca.shift_y=info['shift'];ca.sensor_width=36
        ca.clip_start=.055;ca.clip_end=14500;ca.passepartout_alpha=1
        ca.display_size=.65
        if info['focus']:
            ca.dof.use_dof=True;ca.dof.focus_distance=info['focus'];ca.dof.aperture_fstop=5.6;ca.dof.aperture_blades=9
        if info['ortho']:ca.type='ORTHO';ca.ortho_scale=info['ortho']
        ob['view']=info['title']
def haze_materials():
    if bpy.data.node_groups.get('空气透视 · 逐光线'):return
    tree=bpy.data.node_groups.new('空气透视 · 逐光线','ShaderNodeTree')
    tree.interface.new_socket(name='材质',in_out='INPUT',socket_type='NodeSocketShader')
    tree.interface.new_socket(name='表面',in_out='OUTPUT',socket_type='NodeSocketShader')
    link=tree.links.new
    def node(ty,x,y,name=''):
        ob=tree.nodes.new(ty);ob.location=x,y
        if name:ob.name=ob.label=name
        return ob
    def mathn(op,a,b,x,y,clip=False,name=''):
        n=node('ShaderNodeMath',x,y,name);n.operation=op;n.use_clamp=clip
        for s,i in [(a,0),(b,1)]:
            if isinstance(s,(float,int)):n.inputs[i].default_value=s
            else:link(s,n.inputs[i])
        return n.outputs[0]
    inc=node('NodeGroupInput',-90,160);cam=node('ShaderNodeCameraData',-1420,60)
    d=mathn('SUBTRACT',cam.outputs['View Distance'],15,-1220,0,name='清晰带')
    t=mathn('MULTIPLY',d,-.00025,-1030,0,name='消光系数')
    ex=mathn('EXPONENT',t,1.,-825,0)
    alpha=mathn('SUBTRACT',1.,ex,-631,0,True)
    path=node('ShaderNodeLightPath',-628,-241)
    mix=mathn('MULTIPLY',alpha,path.outputs['Is Camera Ray'],-387,-80,True)
    air=node('ShaderNodeEmission',-95,-249,'空气透视')
    air.inputs[0].default_value=(.45,.617,.83,1)
    distfade=node('ShaderNodeMapRange',-820,-530,'远层消隐')
    distfade.interpolation_type='SMOOTHERSTEP'
    link(cam.outputs['View Distance'],distfade.inputs[0])
    distfade.inputs[1].default_value=2630.
    distfade.inputs[2].default_value=9800.
    film=node('ShaderNodeMixRGB',-427,-500,'空气色')
    link(distfade.outputs[0],film.inputs[0])
    link(film.outputs[0],air.inputs[0])
    mx=node('ShaderNodeMixShader',140,82)
    link(mix,mx.inputs[0]);link(inc.outputs[0],mx.inputs[1]);link(air.outputs[0],mx.inputs[2])
    out=node('NodeGroupOutput',368,142)
    link(mx.outputs[0],out.inputs[0])
    for m in bpy.data.materials:
        if not m.node_tree:continue
        n=m.node_tree.nodes
        target=next((p for p in n if p.type=='OUTPUT_MATERIAL' and p.is_active_output),None)
        if not target or not target.inputs[0].is_linked:continue
        if m.name!='HZ · light':m.cycles.emission_sampling='NONE'
        source=target.inputs[0].links[0].from_socket
        w=n.new('ShaderNodeGroup');w.node_tree=tree
        w.location=target.location;target.location.x+=260
        m.node_tree.links.new(source,w.inputs[0]);m.node_tree.links.new(w.outputs[0],target.inputs[0])
def atmosphere():
    if args.nofog:return
    haze_materials()
    tree=scene.compositing_node_group
    if tree and tree.nodes.get('高光柔晕'):return
    tree=bpy.data.node_groups.new('日光 · 高光柔晕','CompositorNodeTree')
    scene.compositing_node_group=tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    img=tree.nodes.new('CompositorNodeRLayers');img.location=(-230,140)
    glow=tree.nodes.new('CompositorNodeGlare');glow.name=glow.label='高光柔晕';glow.location=(120,143)
    glow.inputs['Type'].default_value='Fog Glow';glow.inputs['Quality'].default_value='High'
    glow.inputs['Threshold'].default_value=1.41;glow.inputs['Strength'].default_value=.088;glow.inputs['Size'].default_value=.49
    tree.links.new(img.outputs[0],glow.inputs[0])
    out=tree.nodes.new('NodeGroupOutput');out.location=(460,143)
    tree.links.new(glow.outputs[0],out.inputs[0])
def mist(info):
    if args.nofog:return
    N=bpy.data.node_groups['空气透视 · 逐光线'].nodes
    typ=info['sun']
    day=typ in ('sky','fresh')
    d=math.dist(info['pos'],info['look'])
    start=max(6.,d-44) if info['pos'][2]>57 else 5.
    if info['ortho']:start=900
    N['清晰带'].inputs[1].default_value=start
    N['消光系数'].inputs[1].default_value=-.000247 if day else -.000311
    near=(.356,.539,.804,1.) if day else ((.61,.716,.852,1.) if typ=='rain' else (.834,.639,.52,1.))
    if typ in ('blue','rose','embers','azure','gold'):near=(.069,.096,.173,1.) if typ=='blue' else (.218,.171,.219,1.)
    if '空气色' in N:
        N['空气色'].inputs[1].default_value=near
        N['空气色'].inputs[2].default_value=(1.053,1.305,1.563,1) if day else ((1.33,1.53,1.64,1) if typ=='rain' else (1.806,1.419,1.15,1))
        if typ in ('blue','rose','embers','azure','gold'):
            N['空气色'].inputs[2].default_value=(.178,.215,.31,1.) if typ=='blue' else (.435,.321,.442,1.)
    else:N['空气透视'].inputs[0].default_value=near
    scene.compositing_node_group.nodes['高光柔晕'].inputs['Strength'].default_value=.073 if day else (.234 if typ in ['blue','rose','embers','azure','gold'] else .127)
def worldpreset(key):
    info=camDict[key];scene.camera=bpy.data.objects.get('CAM_'+key)
    scene.view_settings.exposure=info['ev']
    set_lights(info['sun'])
    for m in bpy.data.materials:
        if m.node_tree and (p:=m.node_tree.nodes.get('雨后湿度')):
            p.outputs[0].default_value=.89 if info['sun'] in ['wet','rain','blue','rose','last','embers','azure','gold'] else 0.
    suffix=' · '+str(info['rot'])
    typ=info['sun'];worldname=typ+suffix
    old=bpy.data.worlds.get(worldname)
    if old:scene.world=old;mist(info);return
    world=scene.world=bpy.data.worlds.new(worldname);world.use_nodes=True
    world.use_fake_user=True
    nodes=world.node_tree.nodes;nodes.clear();link=world.node_tree.links.new
    def node(kind,x,y):
        n=nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    typmap={'sky':'kloofendal_48d_partly_cloudy_puresky','warm':'qwantani_late_afternoon_puresky','wet':'qwantani_late_afternoon_puresky','dusk':'qwantani_sunset_puresky','rain':'kloppenheim_06_puresky','fresh':'qwantani_mid_morning_puresky','last':'lonely_road_afternoon_puresky','rose':'rosendal_park_sunset_puresky','blue':'qwantani_dusk_2_puresky','embers':'industrial_sunset_02_puresky','azure':'kloppenheim_06_puresky','gold':'belfast_sunset_puresky'}
    out=node('OutputWorld',360,0);bg=node('Background',70,0)
    tc=node('TexCoord',-970,0);rot=node('VectorRotate',-720,0);rot.rotation_type='Z_AXIS'
    rot.inputs['Angle'].default_value=math.radians(-35.0-info['rot'])
    link(tc.outputs['Generated'],rot.inputs['Vector'])
    hdr=node('TexEnvironment',-390,0)
    hdr.image=bpy.data.images.load(str(root/'assets/light'/(typmap[typ]+'.hdr')),check_existing=True)
    link(rot.outputs[0],hdr.inputs[0]);link(hdr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.0
    if not args.nofog:
        tc.location.x=-1470
        path=node('LightPath',-1320,-695)
        sep=node('SeparateXYZ',-1100,-350);link(tc.outputs['Generated'],sep.inputs[0])
        absolute=node('Math',-905,-360);absolute.operation='ABSOLUTE';link(sep.outputs[2],absolute.inputs[0])
        m=node('MapRange',-704,-391);m.interpolation_type='SMOOTHERSTEP'
        link(absolute.outputs[0],m.inputs[0]);m.inputs[1].default_value=.001;m.inputs[2].default_value=.202 if typ=='sky' else .227
        m.inputs[3].default_value=.87 if typ not in ('blue','rose','last','fresh','embers','azure','gold') else .42;m.inputs[4].default_value=.018
        f=node('Math',-412,-439);f.operation='MULTIPLY'
        link(path.outputs['Is Camera Ray'],f.inputs[0]);link(m.outputs[0],f.inputs[1])
        rgb=node('MixRGB',-139,-242);link(f.outputs[0],rgb.inputs[0]);link(hdr.outputs[0],rgb.inputs[1])
        rgb.inputs[2].default_value=(.789,.975,1.202,1) if typ=='sky' else (1.685,1.358,1.095,1) if typ!='rain' else (1.02,1.2,1.33,1)
        if typ in ('blue','rose','embers','azure','gold'):
            rgb.inputs[2].default_value=(.491,.647,.961,1) if typ=='blue' else (1.14,1.169,1.58,1)
            rgb2=node('MixRGB',106,-251);rgb2.blend_type='MULTIPLY'
            rgb2.inputs[0].default_value=1.;link(rgb.outputs[0],rgb2.inputs[1])
            rgb2.inputs[2].default_value=(.631,.792,1.218,1) if typ in ('blue','azure') else (.916,.874,1.146,1)
            if typ in ('gold','azure','embers'):
                hue=node('HueSaturation',332,-230)
                hue.inputs['Saturation'].default_value=1.44 if typ=='gold' else 1.17
                link(rgb2.outputs[0],hue.inputs['Color']);link(hue.outputs[0],bg.inputs[0])
            else:link(rgb2.outputs[0],bg.inputs[0])
        else:link(rgb.outputs[0],bg.inputs[0])
        light=node('Math',-44,-525);light.operation='MULTIPLY_ADD'
        link(path.outputs['Is Camera Ray'],light.inputs[0]);light.inputs[1].default_value=.39 if typ=='sky' else .17
        light.inputs[2].default_value=1.
        if typ in ('blue','rose','embers','azure','gold'):
            light.inputs[2].default_value=.197 if typ in ('blue','azure') else .243
            light.inputs[1].default_value=.113 if typ in ('blue','azure') else .136
            if typ=='azure':
                light.inputs[2].default_value=.201
                light.inputs[1].default_value=.015
                rgb2.inputs[2].default_value=(.677,.717,1.254,1)
            if typ=='gold':
                light.inputs[2].default_value=.228
                light.inputs[1].default_value=.039
                rgb2.inputs[2].default_value=(1.108,.863,1.053,1)
        link(light.outputs[0],bg.inputs[1])
    link(bg.outputs[0],out.inputs[0])
    mist(info)
    world.cycles.sampling_method='MANUAL';world.cycles.sample_map_resolution=2048
def setup():
    scene.render.engine='CYCLES'
    scene.render.resolution_x=args.width;scene.render.resolution_y=(args.width//2 if args.sphere else round(args.width*9/16))
    scene.render.resolution_percentage=100;scene.unit_settings.system='METRIC'
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8';scene.render.image_settings.compression=25
    scene.render.film_transparent=False
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.use_persistent_data=True
    scene.render.filter_size=1.25
    cy=scene.cycles;cy.samples=args.samples;cy.preview_samples=16
    cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE'
    if hasattr(cy,'denoising_use_gpu'):cy.denoising_use_gpu=False
    cy.max_bounces=7;cy.diffuse_bounces=3 if args.samples>=72 else 2;cy.glossy_bounces=3;cy.transmission_bounces=4;cy.transparent_max_bounces=12
    cy.sample_clamp_indirect=6.0;cy.sample_clamp_direct=15
    cy.use_adaptive_sampling=True;cy.adaptive_threshold=args.threshold or (.024 if args.samples<64 else (.014 if args.samples<160 else .0085))
    cy.use_light_tree=True;cy.use_fast_gi=False
    if args.tile:
        cy.use_auto_tile=True
        cy.tile_size=args.tile
        # Optional local ceiling for limited device memory. It changes the work
        # division only, never the camera, pixel count or sampling thresholds.
        hint=W/'cycles.tile'
        if args.open and not args.setup_only and hint.is_file():
            try:cap=int(hint.read_text('ascii').strip())
            except (OSError,ValueError):cap=0
            if 512<=cap<args.tile:
                cy.tile_size=cap
                log('Local tile size',cap)
    if not args.cpu:
        cp=bpy.context.preferences.addons['cycles'].preferences
        for kind in ['OPTIX','CUDA']:
            try:
                cp.compute_device_type=kind;cp.get_devices()
                devices=[a for a in cp.devices if a.type==kind]
                if devices:
                    for d in cp.devices:d.use=d.type==kind
                    cy.device='GPU'
                    log('Device',kind,devices[0].name);break
            except Exception as e:log(e)
    else:cy.device='CPU'
def savefile():
    from viewport import proxies,group_scene,explain
    proxies(db,col,addobj);group_scene(scene,col);explain(scene,camDict)
    # Write a fully independent optional navigation panel into this file. No auto-run scripts.
    import inspect
    preset=inspect.getsource(worldpreset).split('    world=scene.world=bpy.data.worlds.new')[0]
    preset+="    raise KeyError('所选世界环境已移除')\n"
    functions=inspect.getsource(set_lights)+'\n'+inspect.getsource(mist)+'\n'+preset
    source=(root/'src/camera_panel.py').read_text('utf8').replace('# <RENDER_FUNCTIONS>',functions)
    panel=bpy.data.texts.new('切换镜位.py')
    panel.write(source);panel.use_fake_user=True;panel.use_module=False
    panel.cursor_set(0,character=0)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':
                area.spaces.active.text=panel
                area.spaces.active.show_line_numbers=True
    scene['当前镜位']=scene.camera.name[4:]
    scene.name='杭州第二中学 · 滨江校区'
    scene['比例']='1 Blender unit = 1 m'
    scene['资料']='OpenFreeMap · © OpenMapTiles · © OpenStreetMap contributors (ODbL 1.0) · Overture Maps Foundation | 校方校园掠影 | 2025 Huandy618 南门照片 CC0 | Poly Haven CC0'
    scene['方位']='X 东 · Y 北 · Z 上'
    scene['用途']='公开资料复原，供视效与艺术展示。详见校核说明。'
    for ws in bpy.data.screens:
        for a in ws.areas:
            if a.type=='VIEW_3D':
                s=a.spaces.active;s.clip_end=14500;s.overlay.show_overlays=False
                s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=7.5
                s.shading.type='SOLID';s.shading.color_type='MATERIAL';s.shading.show_cavity=True
                s.shading.cavity_type='WORLD';s.shading.show_shadows=True
                s.region_3d.view_location=Vector((26,115,3.2));s.region_3d.view_distance=335
                s.region_3d.view_rotation=Vector((-.24,.6,-.53)).to_track_quat('-Z','Y')
                s.region_3d.view_perspective='CAMERA'
                s.shading.light='STUDIO';s.shading.background_type='WORLD'
                s.shading.studiolight_rotate_z=.37
    scene.render.filepath='//../renders/personal_'+scene.camera.name[4:]+'.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    from pack_paths import assets as check_packed_paths
    check_packed_paths(root,touch=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(root/args.save),compress=True,relative_remap=False)
    log('Saved',args.save)
if not args.open:
    construct();labels();plants();cameras()
setup()
atmosphere()
if args.save:
    for k in camDict:worldpreset(k)
if db['cameras']:
    worldpreset(args.primary or next(iter(camDict)))
if args.save:savefile()
lookups=json.loads((root/args.relight).read_text('utf8')) if args.relight else {}
for k in (args.cams.split(',') if args.cams!='all' else list(camDict)):
    if not k:continue
    info=camDict[k]
    if args.relight:
        ref,ev=lookups[k]
        # Use the selected HDRI, material wetness, lamps and fog. Camera projection
        # and translation stay with k, so registered comparisons share every ray.
        source=camDict[ref]
        camDict[k]={**info,'sun':source['sun'],'rot':source['rot'],'ev':ev}
        log('Paired light',k,ref,ev)
    worldpreset(k)
    cam=scene.camera
    if args.photo_index is not None:
        from solar import panel_camera
        panel_camera(scene,args.photo_index,args.width)
    if args.edition:
        from season import arrange
        arrange(scene,args.edition,args.width)
    if args.site_angle:
        from site_angles import apply_angle
        if args.overcast:
            from cloud_light import apply as diffuse_light
            diffuse_light(scene,args.site_angle,3840)
        else:
            apply_angle(scene,args.site_angle,3840)
    log('Camera axis',k,*[round(v,5) for v in cam.location],scene.world.name,round(scene.view_settings.exposure,5))
    if args.relight:camDict[k]=info
    if args.sphere:
        c=scene.camera
        c.data.type='PANO';c.data.panorama_type='EQUIRECTANGULAR'
        c.data.shift_x=c.data.shift_y=0.
        c.data.dof.use_dof=False
        c.rotation_euler=(math.pi*.5,0.,0.)
        scene.render.resolution_y=args.width//2
    if args.setup_only:
        bpy.context.view_layer.update()
        continue
    target=root/args.out/(k+'.png')
    target.parent.mkdir(exist_ok=True,parents=True)
    scene.render.filepath=str(target)
    scene.render.image_settings.file_format='PNG'
    log('Render',k,scene.render.filepath)
    bpy.ops.render.render(write_still=True)
    log('Completed',k)
