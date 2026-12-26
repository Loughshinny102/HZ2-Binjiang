"""Render unrotated upper hemispheres from the packed Cycles camera worlds.
The web preview rotates these by each shot's native orientation, then uses
the brightest light of the original HDR environment for directional shadows.
No building geometry or photographic backplate is rendered in this stage.
"""
from pathlib import Path
import os,sys,math,json,hashlib,bpy
root=Path(__file__).resolve().parents[1]
master=root/'model/HZ2_Binjiang.blend'
out=root/'assets/sky'
out.mkdir(parents=True,exist_ok=True)
exposures={'sky':.21,'wet':-.53,'gold':-.062,'blue':.54,'azure':.21,'embers':.225}
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(master),link=False)as (src,dst):
    names=[next(w for w in sorted(src.worlds)if w.startswith(s+' · ')) for s in exposures]
    dst.worlds=names
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.cycles.device='CPU'
scene.cycles.samples=1
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=False
scene.cycles.max_bounces=0
scene.cycles.use_light_tree=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
r=scene.render
r.resolution_x=4096;r.resolution_y=2048;r.resolution_percentage=100
r.use_stamp=False
r.use_compositing=False;r.use_sequencer=False
r.use_border=True;r.use_crop_to_border=True
r.border_min_x=0.;r.border_max_x=1.
r.border_min_y=.5;r.border_max_y=1.
r.filter_size=1.
cam=bpy.data.cameras.new('Upper hemisphere')
cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR'
ob=scene.camera=bpy.data.objects.new('North',cam)
scene.collection.objects.link(ob);ob.rotation_euler=(math.pi*.5,0.,0.)
r.image_settings.file_format='JPEG';r.image_settings.color_mode='RGB';r.image_settings.quality=94
def clear_notes(data):
    # Cycles adds per-run timing in optional JPEG COM markers. Preserve
    # quantisation tables, ICC profile and the entropy-coded scan verbatim.
    pos=2;parts=[data[:2]]
    while data[pos:pos+2]!=b'\xff\xda':
        assert data[pos]==255
        end=pos+2+int.from_bytes(data[pos+2:pos+4],'big')
        assert pos+4<=end<=len(data)
        if data[pos+1]!=254:parts.append(data[pos:end])
        pos=end
    return b''.join(parts+[data[pos:]])
records={}
for i,(k,ev) in enumerate(exposures.items()):
    w=scene.world=dst.worlds[i]
    assert w.name.startswith(k+' · '),w.name
    rot=next(n for n in w.node_tree.nodes if n.bl_idname=='ShaderNodeVectorRotate')
    assert rot.rotation_type=='Z_AXIS'
    img=next(n.image for n in w.node_tree.nodes if n.type=='TEX_ENVIRONMENT')
    assert img.packed_file and img.size[0]>=2048
    rot.inputs['Angle'].default_value=0.
    w.cycles.sampling_method='NONE'
    scene.view_settings.exposure=ev
    path=out/(k+'.jpg')
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    data=clear_notes(path.read_bytes())
    path.write_bytes(data)
    assert data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9'
    records[k]=dict(source=Path(img.filepath).name,exposure=ev,sha256=hashlib.sha256(data).hexdigest())
    print('STUDIO Hemisphere',k,ev,len(data),flush=True)
(root/'evidence/sky-lights.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),'utf8')

