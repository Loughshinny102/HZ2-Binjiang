"""Export the native light positions and beam parameters for the web renderer."""
from pathlib import Path
import bpy, json, math
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'model/HZ2_Binjiang.blend'),load_ui=False)
# Hidden objects may have uninitialised matrix_world until evaluated.
for c in bpy.data.collections:
    if c.name.startswith('光 · '):c.hide_viewport=False
bpy.context.view_layer.update()
items=[]
def vec(a):return [round(x,6) for x in a]
for o in bpy.context.scene.objects:
    if o.type!='LIGHT' or o.data.type not in ['SPOT','AREA','POINT']:continue
    d=o.data
    assert o.parent is None and (o.matrix_world.translation-o.location).length<.0001 and o.location.length>.1
    p=o.location
    q=(o.matrix_world.to_quaternion()@Vector((0,0,-1))).normalized()
    item=dict(name=o.name,pos=vec(p),dir=vec(q),kind=d.type,color=vec(d.color),power=round(d.energy,4))
    if d.type=='AREA':item.update(width=round(d.size,4),height=round(d.size_y,4),spread=round(d.spread,6))
    if d.type=='SPOT':item.update(cone=round(d.spot_size,6),blend=round(d.spot_blend,4),radius=round(d.shadow_soft_size,4))
    items.append(item)
doc={'unit':'metres, Blender scene east/north/up, artistic lighting','count':len(items),'lights':sorted(items,key=lambda d:d['name'])}
(root/'assets/luminaires.json').write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':')),'utf8')
print('Lamps',len(items))
