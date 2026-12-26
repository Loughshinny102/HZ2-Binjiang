"""Read calibrated per-camera matrices directly from the packed master, without editing it."""
from pathlib import Path
import sys,bpy,json,math,csv
import numpy as np
root=Path(__file__).resolve().parents[1]
file=root/'model/HZ2_Binjiang.blend'
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
scene=bpy.context.scene
graph=bpy.context.evaluated_depsgraph_get()
width,height=3840,2160
spec=json.loads((root/'assets/production.json').read_text('utf-8'))
rows=json.loads(bpy.data.texts['镜位数据库.json'].as_string())
pano={p['key']:p for p in json.loads((root/'assets/panorama.json').read_text('utf8'))}
book={a['key']:a for a in spec['stills']}
matrix={}; outrows=[]
for key in spec['keep']:
    item=rows[key]
    ob=bpy.data.objects['CAM_'+key]
    cam=ob.data
    assert cam.type in {'PERSP','ORTHO'} and cam.sensor_fit=='AUTO'
    obj=ob.evaluated_get(graph)
    pw=obj.calc_matrix_camera(graph,x=width,y=height,scale_x=1.0,scale_y=1.0)
    view=np.linalg.inv(np.array(obj.matrix_world,'f8'))
    vp=np.array(pw,'f8')@view
    axis=-np.array(obj.matrix_world,'f8')[:3,2]
    yaw=math.degrees(math.atan2(axis[0],axis[1]))%360 if np.linalg.norm(axis[:2])>.00001 else None
    pitch=math.degrees(math.asin(float(np.clip(axis[2],-1,1))))
    loc=list(obj.matrix_world.translation)
    assert math.dist(loc,item['pos'])<.0003
    lens=cam.lens if cam.type=='PERSP'else None
    ortho=cam.ortho_scale if cam.type=='ORTHO'else None
    name=book.get(key,pano.get(key,item))['title']
    matrix[key]=dict(title=name,location=loc,axis=axis.tolist(),sensor_width=cam.sensor_width,lens=lens,ortho=ortho,
                     shift=[cam.shift_x,cam.shift_y],view=view.tolist(),clip_from_world=vp.tolist(),yaw=yaw,pitch=pitch)
    outrows.append([key,name,book.get(key,{}).get('file',''),pano.get(key,{}).get('file',''),
        *[round(float(k),4)for k in loc],''if yaw is None else round(yaw,4),round(pitch,4),round(lens,4)if lens else '',
        round(cam.shift_y,5),round(ortho,3)if ortho else '',item['sun'],item['ev']])
assert len(matrix)==61
(root/'evidence/camera-projection.json').write_text(json.dumps(dict(dimensions=[width,height],units='m',convention='Blender, X east, Y north, Z up. Clip coordinates before perspective divide. Matrices read from the evaluated native camera. Rectilinear images only.',cameras=matrix),indent=1,ensure_ascii=False),'utf8')
with (root/'evidence/镜位表.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f)
    w.writerow(['镜位','名称','主图','同地点全景','东 m','北 m','高 m','方位角 °','仰角 °','焦距 mm','垂直偏移','正射宽度 m','照明','曝光 EV'])
    w.writerows(outrows)
print('Read optics of',len(matrix),'native cameras.')

