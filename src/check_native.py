"""Check the saved Blender file, including every packed image and the two vegetation representations."""
from pathlib import Path
import bpy,json,sys
root=Path(__file__).resolve().parents[1]
arg=sys.argv[sys.argv.index('--')+1:]
path=root/arg[0]
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
scene=bpy.context.scene
images=[im for im in bpy.data.images if im.source in ['FILE','TILED']]
data={'format':'Blender '+bpy.app.version_string,'file':path.name,'camera':scene.camera.name,
'resolution':[scene.render.resolution_x,scene.render.resolution_y],'engine':scene.render.engine,'samples':scene.cycles.samples,
'objects':len(scene.objects),'collections':len(bpy.data.collections),'materials':len(bpy.data.materials),
'cameras':len(bpy.data.cameras),'worlds':len(bpy.data.worlds),'images':len(images),
'unpacked':[im.name for im in images if len(im.packed_files)==0],
'libraries':[l.name for l in bpy.data.libraries],
'detached_fonts':[f.name for f in bpy.data.fonts if not f.is_builtin and f.users],
'viewport_plants':sum(len(c.objects)for c in bpy.data.collections if '视口树冠' in c.name and c.hide_render),
'render_plants':sum(len(c.objects)for c in bpy.data.collections if ' · 植栽' in c.name and not c.hide_render),
'collections_top':[c.name for c in scene.collection.children],
'texts':[t.name for t in bpy.data.texts],
'bad_images':[im.name for im in images if min(im.size)<=0]}
print('VERIFIED_FILE',json.dumps(data,ensure_ascii=False),flush=True)
(root/(arg[1] if len(arg)>1 else 'evidence/blender-report.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
assert not (data['unpacked'] or data['libraries'] or data['detached_fonts'] or data['bad_images'])
assert data['resolution']==[3840,2160] and data['viewport_plants']==data['render_plants'] and data['render_plants']>500
assert not bpy.data.texts['切换镜位.py'].use_module
# Exercise only the freshly generated text inside this build, on an in-memory copy.
import math
scope={'__name__':'hz2_camera_check'}
exec(compile(bpy.data.texts['切换镜位.py'].as_string(),'HZ2-views','exec'),scope)
db=scope['camDict']
assert len(db)==data['cameras']
assert list(db)==json.loads((root/'assets/production.json').read_text('utf8'))['keep']
for key,q in db.items():
    camera=scope['apply_view'](key)
    assert camera.name=='CAM_'+key and scene.world.name==q['sun']+' · '+str(q['rot'])
    assert abs(scene.view_settings.exposure-q['ev'])<.0001
    assert all(abs(camera.location[i]-q['pos'][i])<.002 for i in range(3))
    assert bpy.data.collections['光 · 暮色照明'].hide_render==(q['sun'] not in ['blue','rose','gold','azure','embers'])
    if key in ['cover','hero','gilt','atlas']:
        for mat in bpy.data.materials:
            if mat.node_tree and (node:=mat.node_tree.nodes.get('雨后湿度')):
                assert abs(node.outputs[0].default_value-(.89 if key=='gilt' else 0))<.001
scope['register']()
assert bpy.ops.hz2.switch(key='gilt')=={'FINISHED'} and scene.camera.name=='CAM_gilt'
assert bpy.ops.hz2.switch(key='cover')=={'FINISHED'} and scene.camera.name=='CAM_cover'
scope['unregister']()
data['switched']=list(db)
data['lights']=len(bpy.data.lights)
data['no_auto_run']=True
data['verified_switches']=len(db)
data['model_polygons']=sum(len(i.polygons)for i in bpy.data.meshes)
(root/(arg[1] if len(arg)>1 else 'evidence/blender-report.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
print('PANEL_OK',len(db),'presets verified')


