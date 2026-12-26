"""Verify the extension-free GLB in a clean Blender process independently of Three.js."""
import bpy, math, os, sys, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
p=root/'model/HZ2_Binjiang.glb'
assert bpy.ops.import_scene.gltf(filepath=str(p))=={'FINISHED'}
bpy.context.view_layer.update()
objects=list(bpy.context.scene.objects)
geo=[ob for ob in objects if ob.type=='MESH']
plants=[ob for ob in geo if ob.name.startswith('树木')]
rooms=[ob for ob in geo if ob.name[:2].isdigit()]
vertices=[ob.matrix_world@Vector(q) for ob in geo for q in ob.bound_box]
a=[round(min(p[i]for p in vertices),4) for i in range(3)]
b=[round(max(p[i]for p in vertices),4) for i in range(3)]
info={'importer':'Blender '+bpy.app.version_string,'GLB':p.name,'meshes':len(bpy.data.meshes),'objects':len(objects),
    'materials':len(bpy.data.materials),'images':len(bpy.data.images),'zones':len(rooms),'plants':len(plants),'aabb_m':[a,b],
    'bad_images':[q.name for q in bpy.data.images if q.source=='FILE' and q.size[0]==0]}
print(json.dumps(info,ensure_ascii=False))
assert len(plants)==json.loads((root/'evidence/instancing.json').read_text('utf8'))['placements']
assert len(rooms)==14 and not info['bad_images']
assert a[0]<-220 and b[0]>268 and a[1]<10 and b[1]>222 and 50<b[2]<60
(root/'evidence/portable-import.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')

