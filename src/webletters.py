"""Make only the visible faces of on-site lettering for glTF. Blender runs in the background."""
import bpy,sys,os,json,numpy as np,math
from mathutils import Vector, Matrix
from pathlib import Path
root=Path(__file__).resolve().parents[1]
db=json.loads((root/'work/campus.json').read_text('utf8'))
sys.path.insert(0,str(root/'src'))
from font_paths import MODEL_FONTS,font_files
fonts={k:bpy.data.fonts.load(str(p)) for k,p in font_files(MODEL_FONTS).items()}
data={};groups={}
for j,(text,x,y,z,ang,w,h,m,fmt,depth,flat,grp) in enumerate(db['labels']):
    if h<.14:continue
    crv=bpy.data.curves.new('cap','FONT');crv.body=text;crv.font=fonts.get(fmt,fonts.get('kai',crv.font))
    crv.align_x='CENTER';crv.align_y='CENTER';crv.resolution_u=4;crv.fill_mode='BOTH'
    ob=bpy.data.objects.new('glyph',crv);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me=ob.to_mesh()
    if not len(me.polygons):continue
    me.calc_loop_triangles()
    pts=np.empty((len(me.vertices),3),'f4')
    me.vertices.foreach_get('co',pts.ravel())
    ids=np.empty((len(me.loop_triangles),3),'i4')
    me.loop_triangles.foreach_get('vertices',ids.ravel())
    size=np.maximum(np.ptp(pts,axis=0),1.e-6);c=(pts.max(axis=0)+pts.min(axis=0))/2.
    pts=(pts-c)*np.array([w/size[0],h/size[1],1])
    pts[:,2]+=.012 if flat else .026
    rot=Matrix.Rotation(ang,3,'Z')@Matrix.Rotation(0 if flat else math.pi/2,3,'X')
    pts=pts@np.array(rot).T+[x,y,z]
    vs,fs,ms=groups.setdefault(grp,([],[],[]))
    fs.extend((ids+len(vs)).tolist());vs.extend(pts.tolist());ms.extend([m]*len(ids))
    ob.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(crv)
summary={}
for i,(k,(v,f,m)) in enumerate(groups.items()):
    key='c'+str(i)
    materials=list(dict.fromkeys(m))
    data[key+'v']=np.array(v,'f4')
    data[key+'f']=np.column_stack([np.array(f,'i4'),np.full(len(f),-1,'i4')])
    data[key+'m']=np.array([materials.index(s) for s in m],'i4')
    summary[key]={'col':k,'mats':materials}
np.savez_compressed(root/'work/glyphs.npz',**data)
(root/'work/glyphs.json').write_text(json.dumps(summary,ensure_ascii=False),'utf8')
print('OK',len(groups),sum(len(f)for v,f,m in groups.values()),'glyph triangles')

