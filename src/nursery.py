"""Load and normalize the selected CC0 foliage meshes as locally reusable linked objects."""
import bpy,sys,json,math,os
from pathlib import Path
from mathutils import Matrix,Vector
from math import radians
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
for sub in sorted((root/'assets/nature').iterdir()):
    name=sub.name
    files=list(sub.glob('*.gltf'))
    if not files:continue
    print('READ',name,flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(files[0]),merge_vertices=False,import_pack_images=False,import_shading='NORMALS')
    objs=[o for o in bpy.context.selected_objects if o.type=='MESH']
    for idx,o in enumerate(sorted(objs,key=lambda x:x.name)):
        o.name='Lib_'+name+'__%02d'%idx
        mesh=o.data
        mesh.transform(o.matrix_world)
        o.matrix_world=Matrix.Identity(4)
        bpy.context.view_layer.update()
        bb=[Vector(q) for q in o.bound_box]
        lo=Vector(map(min,zip(*bb))); hi=Vector(map(max,zip(*bb)))
        print(o.name,len(mesh.polygons),[round(x,3) for x in lo],[round(x,3) for x in hi],flush=True)
        center=Vector([(lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z])
        if name in ['tree_small_02','island_tree_02']:
            import numpy as np
            vv=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',vv)
            vv=vv.reshape(-1,3);bot=vv[vv[:,2]<(lo.z+.08*(hi.z-lo.z))]
            if len(bot)>0:center.xy=Vector(np.median(bot[:,:2],axis=0))
        mesh.transform(Matrix.Translation(-center))
        o['plant']=name;o['width']=max(hi.x-lo.x,hi.y-lo.y);o['height']=hi.z-lo.z
for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    n=mat.node_tree.nodes
    pr=next((p for p in n if p.type=='BSDF_PRINCIPLED'),None)
    if not pr:continue
    print('TEX',mat.name,[t.image.name if t.image else 'none' for t in n if t.type=='TEX_IMAGE'],[(v.name,v.links[0].from_node.type) for v in pr.inputs if v.is_linked])
    # a little leaf translucency, using the actual scanned albedo
    pr.inputs['Specular IOR Level'].default_value=.24
    if not any(p in mat.name for p in ['branch','trunk','twig']) and mat.name not in ['island_tree_02','searsia_lucida']:
        l=mat.node_tree.links
        albedo=next((t for t in n if t.type=='TEX_IMAGE' and t.image and 'diff' in t.image.name.lower()),None)
        if albedo:
            hsv=n.new('ShaderNodeHueSaturation');hsv.location=(-361,434)
            hsv.inputs['Saturation'].default_value=1.10;hsv.inputs['Value'].default_value=1.40 if 'tree' in mat.name else 1.1
            l.new(albedo.outputs['Color'],hsv.inputs['Color']);l.new(hsv.outputs[0],pr.inputs['Base Color'])
            l.new(hsv.outputs[0],pr.inputs['Emission Color']);pr.inputs['Emission Strength'].default_value=.069
            pr.inputs['Subsurface Weight'].default_value=0
        if pr.inputs['Alpha'].is_linked:
            test=n.new('ShaderNodeMath');test.operation='GREATER_THAN';test.inputs[1].default_value=.36
            l.new(pr.inputs['Alpha'].links[0].from_socket,test.inputs[0]);l.new(test.outputs[0],pr.inputs['Alpha'])
            test.location=(-350,-570)
        if 'tree' in mat.name:pr.inputs['Sheen Weight'].default_value=.035
for image in bpy.data.images:
    if image.source=='FILE':
        p=bpy.path.abspath(image.filepath)
        if not os.path.isfile(p):print('MISSING',p)
        else:image.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'work/nursery.blend'),compress=True)

