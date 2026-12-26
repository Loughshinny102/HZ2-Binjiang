"""Check PV surfaces and roof projections. Reads the actual model arrays.
The manual image marks are for comparing alternatives, not independent survey
coordinates. The contextual towers were seen when choosing the roof profile.
"""
from pathlib import Path
import json,numpy as np,math,hashlib
from shapely.geometry import box
from fit_entry import projection
from fit_north import built
from roof_plant import BANKS, DECK, STEP, RISERS, field_limits
from northern_edge import ENDPOINTS, LOW, HIGH, BRIDGE, roof_points, FAR
from osmdata import ways
root=Path(__file__).resolve().parents[1]
def data(rel):return json.loads((root/rel).read_bytes())
def sha(rel):
    with (root/rel).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def verify():
    db=data('work/campus.json')
    sets=[q for q in db['groups'] if q['name']=='综合楼 · 浅色顶层和屋面 · 屋面设备']
    towers=next(q for q in db['groups'] if q['name']=='北岸 · 双塔与连廊')
    assert [g['lod']for g in sets]==[0,1]
    g=sets[0];key=g['key']
    with np.load(root/'work/campus.npz') as z:
        for block in sets+[towers]:
            k=block['key'];v=z[k+'v'];f=z[k+'f']
            assert np.isfinite(v).all() and f[:,:3].min()>=0 and f.max()<len(v)
            assert np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1).min()>1.e-9
        v=z[key+'v'].astype(float)
        # Invert the two local() transforms in heqin.py, including the 0.25-degree turn.
        t=math.radians(.25);c=math.cos(t);s=math.sin(t)
        v[:,:2]=(v[:,:2]-built[:2])@[[c,-s],[s,c]]-[0,built[3]*.5]
        assert np.max(np.abs(v[:,0]))<26.36 and np.max(np.abs(v[:,1]))<11.49
        # The machine-room plinth penetrates the deck by 3 mm to avoid a coplanar bottom.
        assert abs(v[:,2].min()-(DECK-.003))<.0001 and abs(v[:,2].max()-50.8)<.0001
        f=z[key+'f'];m=z[key+'m']
        limit=box(-26.39,-11.391,26.39,11.391)
        blocks=[box(x-w/2-.18,y-d/2-.18,x+w/2+.18,y+d/2+.18)for x,y,w,d,_ in RISERS]
        checks=[];selected=[]
        for row in BANKS:
            title,x,y,n,rows,dy,dx,degrees,colour=row
            region=box(*field_limits(row))
            assert limit.contains(region) and all(not region.intersects(b)for b in blocks)
            blocks.append(region)
            ids=np.where(m==g['mats'].index(colour))[0]
            assert f[ids].min()>=0
            allpanels=v[f[ids]];centres=allpanels.mean(axis=1)
            inside=(centres[:,0]>x)&(centres[:,1]>y)&(centres[:,0]<x+dx*n)&(centres[:,1]<y+(rows-1)*dy+STEP*2)
            panels=allpanels[inside]
            assert len(panels)==2*n*rows
            expectations=np.array([(x+(k+.5)*dx,y+i*dy+(j+.5)*STEP)for i in range(rows)for k in range(n)for j in range(2)])
            err=np.linalg.norm(panels.mean(axis=1)[:,:2]-expectations,axis=1)
            assert err.max()<.00012
            diff=panels[:,2]-panels[:,1]
            pitch=np.degrees(np.arctan2(diff[:,2],diff[:,1]))
            assert abs(pitch-degrees).max()<.002
            assert panels[:,:,2].min()>DECK+.79
            selected.extend(ids[inside].tolist())
            checks.append(dict(name=title,model_divisions=len(panels),tilt_deg=degrees,clearance_m=round(float(panels[:,:,2].min()-DECK),3),bounds=[round(q,4) for q in region.bounds]))
        assert len(set(selected))==len(selected)==sum(np.count_nonzero(m==g['mats'].index(q))for q in ('solar','blueWall'))
        vertices=z[towers['key']+'v'].astype(float)
        crowns=[roof_points(k,ways[k][0])for k in ENDPOINTS]
        for x,y,h in sum(crowns,[]):
            assert np.hypot(np.hypot(vertices[:,0]-x,vertices[:,1]-y),vertices[:,2]-h).min()<.00008
        assert vertices[:,2].max()<=HIGH+.45
    # Image-space check, same calibrated poses as the comparisons of campus buildings.
    a=data('evidence/campus-flight.json');b=data('evidence/north-fit.json')
    cams=[('南门上空',a['source'],a['pose'],[(0,0,1030,299),(0,1,1039,284),(1,0,1076,288),(1,1,1088,308),(1,2,1148,291),(1,3,1153,289)]),
            ('草坪',b['views'][1]['source'],b['views'][1]['pose'],[(1,2,788,340)]),
            ('篮球场',b['views'][2]['source'],b['views'][2]['pose'],[(1,1,1033,210),(1,2,1153,162)])]
    out=[];diffs=[]
    for title,src,pose,refs in cams:
        xyz=[crowns[t][i]for t,i,_,_ in refs];xy=np.array([[x,y]for _,_,x,y in refs])
        base=[(*pos[:2],float(ways[list(ENDPOINTS)[t]][1]['height']))for pos,(t,i,x,y)in zip(xyz,refs)]
        def project(points):return projection(np.array(pose),dict(w=1880,h=1280),points)
        estimated,osm=project(xyz),project(base)
        errors=np.c_[np.linalg.norm(estimated-xy,axis=1),np.linalg.norm(osm-xy,axis=1)]
        diffs.extend(errors.tolist())
        out.append(dict(name=title,url=src,measured=xy.tolist(),estimated=estimated.round(2).tolist(),flat_osm=osm.round(2).tolist(),errors_px=errors.round(2).tolist()))
    md=np.median(diffs,axis=0)
    assert md[0]<14 and md[1]>70
    report=dict(model_sha256=sha('work/campus.npz'),deck_m=DECK,arrays=checks,project_photos='https://www.igreen.org/uploadfile/2021/0527/20210527115052627.pdf#page=13',
        layout_source=a['source'],reference_scope='影像用于辨认设备分区与轮廓。板的细分、支架、机房背面和管道均为估设。中间蓝色板组的类型没有确认。板数不能用来估计实装容量。',
        rated_kw_if_378_at_335w=378*335/1000,stated_kw=300.16,
        skyline=dict(ways=list(ENDPOINTS),edge_z_m=[LOW,HIGH],bridge_sill_and_roof_m=list(BRIDGE[-2:]),observations=out,reference_px=[1880,1280],
            mark_count=len(diffs),median_px={'profile':round(float(md[0]),2),'osm_160':round(float(md[1]),2)},
            source_scope='三视角同一对塔的屋顶读点，已用于选择轮廓。比较量为图像误差，不能解释为楼高的测量精度。连桥标高、背面屋架与西北远景仍为估计。',
            northwest_mass_heights=[dict(anchor_xy=list(k),height_m=h)for k,h in FAR.items()]))
    (root/'evidence/north-silhouette.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=1)+'\n').encode('utf8'))
    print('Roof planes',len(selected),'in',len(checks),'regions, tower envelope median image errors',report['skyline']['median_px'])
if __name__=='__main__':verify()

