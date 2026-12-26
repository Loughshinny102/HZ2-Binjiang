"""Recheck the historical basketball court against ten withheld image points.

python -B src/check_early_baskets.py
python -B src/check_early_baskets.py --output evidence/early-baskets.json

Default mode compares the saved report to a fresh calculation. The marked
coordinates suffice. Optional --photos [PROJECT] also checks the original
review frames locally, without putting photographs into the report.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.optimize import least_squares

REPORT=Path('evidence/early-baskets.json')
PANORAMA='https://www.720yun.com/t/dfvksyqms2y?scene_id='
CONTRACTOR='https://www.hzhaige.com/index.php?c=show&id=90'
GROUND_FILE='work/vr-check/92900723_none.jpg'
GROUND_SHA='e4025f5f28c9c17d92d0820ff8cde1c7ed728a2bd500e14c722144d5800ccac6'
# The previous fitted ground camera and far hoop centres are provided here so
# the comparison needs no older version of the project.
OLD=np.array([85.40788730,105.78469615,1.00751613,-9.20292367,-9.65492633,
              -1.14555937,586.47822028,-.92400096,-1.47734113])
NEAR=('baseW','baseM','baseE','ringW','ringM','ringE','edgeN','keyA','keyB','keyW0')
# Full 1880 x 1280 frame, origin at top left. These points were left out of
# the camera solve. The same imagery informed the design of the historical floor.
CHECKS=(
    ('pairW','全场背向篮架柱脚',790.,577.5),
    ('pairM','中列背向篮架柱脚',1087.7,573.7),
    ('pairE','东列背向篮架柱脚',1442.,570.7),
    ('edgeS','北排全场东边线南端',1022.8,573.8),
    ('keyC','中列练习区底线西角',1032.3,584.1),
    ('keyD','中列练习区底线东角',1176.,583.),
    ('keyW1','全场罚球线东端',712.3,616.7),
    ('keyW2','全场禁区底线东角',831.,586.),
    ('arcW','三分线东侧接弧点',977.,597.9),
    ('midTop','北排中列远端篮圈',1048.,507.))
# Nine manual plane marks per view. The separate stripe reading is the peak
# in a 0.1 m transverse scan after plane rectification. The first two frames
# come from one and the same 360-degree panorama.
HIGH=(
    ('上空全景 · 侧向',PANORAMA+'93050370','work/vr-check/93050370_440,456.jpg',
     '8bc27787dcac737aa17937ab299a3f4d53889f8b1601a63a7599b45ab0e3e770',84.05,
     [(937.65,242.94),(1148.38,281.69),(1391.34,326.48),(992.5,321),
      (1022.5,327),(1240,372.5),(1274,379.5),(1532.5,432),(1501,319)]),
    ('上空全景 · 西北',PANORAMA+'93050370','work/vr-check/93050370_1020,5_809,45.jpg',
     'c02dc0f2ac3ed819428615e4d66389da1c4039643eea0446f1e09af068ff70df',84.15,
     [(84,1005),(510,875),(748,802),(266.5,1035.2),(333,1011.4),
      (659.6,890.4),(693.,877.),(870.,810.6),(801.3,766.3)]),
    ('施工方航拍 · 朝北',CONTRACTOR,'references/track0.jpg',
     '927d0eb66458d4ebb21e5e6b4293b947baddcf3ec5a90b3ceed1a5db90321d19',83.95,
     [(283.5,517.6),(331.3,427.9),(371.6,354.8),(388.4,476.3),(393.2,465.8),
      (425.3,394.2),(429.,385.4),(452.2,328.2),(356.5,328.2)]),
    ('施工方航拍 · 斜向',CONTRACTOR,'references/track1.jpg',
     '2d1a3b6345570bdc9119afe7a1f30e3343d4e6890105e1c8d428dcc4857d86e1',84.25,
     [(418.24,194.05),(566.,157.67),(697.25,126.12),(524,206),(540,199),
      (667,167.5),(685.5,163.5),(794,134.5),(730,104)]))

def require(test,message):
    if not test:raise ValueError(message)

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def rms(delta):
    return float(np.sqrt(np.mean(np.sum(np.square(delta),axis=1))))

def rounded(value):
    return round(float(value),3)

def vector(values):
    return np.asarray(values,dtype=float).round(3).tolist()

def project(camera,xyz):
    """Match season.align: use the adopted matrix, 36 mm lens and sensor shifts."""
    w,h=camera['size_px']
    x,y,z=((np.asarray(xyz)-camera['pose'][:3])@np.asarray(camera['camera_to_world'])).T
    require(np.all(z<0),'A check point is behind the camera')
    focal=w*camera['lens_mm_at_36mm']/36.
    return np.column_stack((w*(.5-camera['horizontal_shift'])-focal*x/z,
                            h*.5+w*camera['vertical_shift']+focal*y/z))

def geometry(root,court):
    """Inspect the real transient meshes in memory, without loading Blender."""
    import early_court
    db=read(root/'work/campus.json')
    levels=[g['lod'] for g in db['groups'] if g['name']==court.CURRENT]
    require(levels==[0,1],'Expected both present-day court meshes')
    views=list(early_court.VIEWS)
    require(len(set(views))==7 and 'northcourt' in views,'Unexpected comparison views')
    require(court.ROWS[0]-court.LENGTH/2-court.POLE-.187>court.SOUTH and
            court.ROWS[-1]+court.LENGTH/2+court.POLE+.187<155.48 and
            court.PITCH-court.LENGTH-2*court.POLE>.5 and court.APRON<court.EAST<104.827,
            'Check court margins and pole clearance')
    # Only stub object attachment. The generators and the two visibility rules
    # run as they would for a comparison, with a private in-memory stand-in.
    objects=[SimpleNamespace(name=n,hide_render=False) for n in
             (court.CURRENT,court.CURRENT+' ‣ 细部','other')]
    scene=SimpleNamespace(objects=objects)
    require(court.dress(scene,'hoop')==[] and not any(o.hide_render for o in objects),
            'Historical switch changed the modern scene')
    with patch.object(early_court.Part,'attach',lambda part,scene:part):
        parts=court.dress(scene,'northcourt')
    require([o.hide_render for o in objects]==[True,True,False],'Wrong present-day objects hidden')
    require(len(parts)==3 and len(set(p.name for p in parts))==3,'Unexpected historic mesh set')
    for p in parts:
        xyz=np.asarray(p.v)
        require(set(p.keys)<=set(db['materials']),'Missing material in '+p.name)
        require(np.isfinite(xyz).all() and np.isfinite(p.uv).all() and
                len(p.uv)==2*sum(map(len,p.f)),'Invalid coordinates in '+p.name)
        require(len(p.f)==len(p.slots) and min(p.slots)==0 and max(p.slots)+1==len(p.keys),
                'Invalid face materials in '+p.name)
        indices=np.fromiter((i for face in p.f for i in face),int)
        require(np.array_equal(np.unique(indices),np.arange(len(p.v))),'Invalid indices in '+p.name)
        a,b,d=xyz[np.asarray([face[:3] for face in p.f])].transpose(1,0,2)
        require(np.linalg.norm(np.cross(b-a,d-a),axis=1).min()>1.e-8,'Degenerate face in '+p.name)
    # Confirm that every expected ring centre actually has a rim at playing height.
    equipment=parts[1]
    orange=equipment.keys.index('orange')
    ids={i for f,m in zip(equipment.f,equipment.slots) if m==orange for i in f}
    vertices=np.asarray(equipment.v)[sorted(ids)]
    ring=vertices[np.isclose(vertices[:,2],court.RIM_Z,atol=.001),:2]
    centres=[(x,y+s*(court.LENGTH/2-court.RIM)) for y in court.ROWS
             for s in (-1,1) for x in (court.W,court.M,court.E)]
    for xy in centres:
        dist=np.linalg.norm(ring-xy,axis=1)
        require(np.count_nonzero((dist>.21)&(dist<.26))>=12,'Missing hoop at '+str(xy))
    return dict(views=views,meshes=len(parts),vertices=sum(len(p.v)for p in parts),
                faces=sum(len(p.f)for p in parts),baskets=len(centres))

def camera_report(root,court):
    import fit_north as site
    from fit_entry import pose
    camera=read(root/'evidence/north-fit.json')['views'][2]
    require(camera['size_px']==[1880,1280] and camera['source']==PANORAMA+'92900723',
            'Expected the 1880 by 1280 ground panorama')
    view=site.views[2]
    keys=[m[0]for m in camera['marks']]
    require(len(set(keys))==40 and keys==view['keys'] and set(NEAR)<=set(keys),
            'Expected the original 30 controls and ten near-field controls')
    used=np.asarray([m[1:3]for m in camera['marks']])
    observed=np.asarray([m[2:]for m in CHECKS])
    require(len(set(m[0]for m in CHECKS))==10 and all(m[0] not in keys for m in CHECKS)
            and np.linalg.norm(observed[:,None]-used,axis=2).min()>2.,
            'A withheld point has entered the camera fit')
    require(np.max(abs(used-view['xy']))<.001,'Reference controls changed')
    pts=site.anchors(site.built)
    check_xyz=np.asarray([pts[m[0]]for m in CHECKS])
    near=np.asarray([key in NEAR for key in keys])
    # Compare the archived perspective with a fresh independent optimization.
    sol=least_squares(lambda t:site.cost(pts,view,t),np.zeros(9),
                      loss='soft_l1',f_scale=2.35,max_nfev=250)
    fitted=view['base']+sol.x*view['sigma']
    require(sol.success and np.max(abs(fitted-camera['pose']))<.0001,
            'The court pose differs from the camera solve')
    old=dict(size_px=[1880,1280],pose=OLD.tolist(),camera_to_world=pose(*OLD[3:6]).tolist(),
             lens_mm_at_36mm=float(OLD[6])*36/1880,
             horizontal_shift=-float(OLD[7])/1880,vertical_shift=float(OLD[8])/1880)
    old_pts=dict(pts,basket=[95.11,151.36,3.235],basketW=[76.86,151.36,3.235])
    rows=np.array([760.,1000.,1260.])
    line=np.array([1019.,1016.,1013.])
    line_xyz=[[court.SEAM,court.MID_Y+y,court.PAINT+.0005]for y in (3.,11.)]
    def measure(cam,points):
        pred=site.observations(points,view,np.asarray(cam['pose']))
        delta=pred-used
        checks=project(cam,check_xyz)
        a,b=project(cam,line_xyz)
        across=a[0]+(b[0]-a[0])*(rows-a[1])/(b[1]-a[1])
        summary=dict(centre_xyz_m=vector(cam['pose'][:3]),yaw_pitch_roll_deg=vector(cam['pose'][3:6]),
                     lens_mm_at_36mm=rounded(cam['lens_mm_at_36mm']),
                     retained_rms_px=rounded(rms(delta[~near])),near_rms_px=rounded(rms(delta[near])),
                     checks_rms_px=rounded(rms(checks-observed)))
        return summary,pred,checks,across
    before,_,_,old_line=measure(old,old_pts)
    after,pred,checks,new_line=measure(camera,pts)
    require(np.max(abs(pred-np.asarray([m[3:5]for m in camera['marks']])))<.002,
            'The fitted control projections differ from north-fit.json')
    actual=project(camera,[pts[key]for key in NEAR])
    require(np.max(abs(actual-pred[[keys.index(k)for k in NEAR]]))<.001,
            'The render matrix, lens or sensor shift differs from the solve')
    require(after['near_rms_px']<3 and after['checks_rms_px']<5 and
            after['retained_rms_px']-before['retained_rms_px']<.60 and max(abs(new_line-line))<3,
            'Check the ground-camera regression limits')
    points=[]
    for (key,name,_,_),xy,uv,xyz in zip(CHECKS,observed,checks,check_xyz):
        points.append(dict(key=key,name=name,observed_xy_px=vector(xy),projected_xy_px=vector(uv),
                           dxy_px=vector(uv-xy),error_px=rounded(np.linalg.norm(uv-xy)),xyz_m=vector(xyz)))
    error=pred-used
    report=dict(view='northcourt',source=camera['source'],source_sha256=GROUND_SHA,
                size_px=camera['size_px'],controls_in_fit=len(keys),
                rms_xy_px=rounded(rms(error)),median_xy_px=rounded(np.median(np.linalg.norm(error,axis=1))),
                method='图像坐标从左上角起算，横轴向右，纵轴向下。另留十处位置未参加最终相机拟合。场地推定也参考了同一画面，误差只衡量图像吻合程度。',
                checks=dict(n=len(points),rms_xy_px=after['checks_rms_px'],points=points),
                comparison=dict(old=before,new=after,retained_n=int(sum(~near)),near_n=int(sum(near)),
                    note='两套机位保留原三十个标记，远处两只篮圈各用当时的模型位置。新增十点和另留十点在相同的历史布局上比较。'),
                sideline=dict(row_px=vector(rows),observed_x_px=vector(line),
                    old_projected_x_px=vector(old_line),projected_x_px=vector(new_line),
                    dx_px=vector(new_line-line),
                    note='近景白线约束了相机相对场地的横向位置。这三处横向读数只检查投影走势。'))
    return report,old,camera

def roof(root,old,camera):
    from northern_edge import ENDPOINTS,roof_points
    from osmdata import ways
    saved=read(root/'evidence/north-silhouette.json')['skyline']
    shots=saved['observations']
    require(len(shots)==3 and shots[2]['url']==camera['source'] and
            shots[2]['measured']==[[1033,210],[1153,162]],'Unexpected skyline marks')
    key=list(ENDPOINTS)[1]
    xyz=roof_points(key,ways[key][0])[1:3]
    flat=[(*p[:2],float(ways[key][1]['height']))for p in xyz]
    other=sum([row['errors_px']for row in shots[:2]],[])
    require(len(other)==7,'Expected seven roof checks from the other two views')
    def measure(cam):
        errors=np.column_stack([np.linalg.norm(project(cam,group)-shots[2]['measured'],axis=1)
                                for group in (xyz,flat)])
        med=np.median(np.r_[other,errors],axis=0)
        require(med[0]<14 and med[1]>70,'Contextual roof profile regression')
        return dict(profile_errors_px=vector(errors[:,0]),osm_errors_px=vector(errors[:,1]),
                    profile_median_px=rounded(med[0]),osm_median_px=rounded(med[1]))
    a,b=measure(old),measure(camera)
    diff=np.column_stack((b['profile_errors_px'],b['osm_errors_px']))-shots[2]['errors_px']
    require(np.max(abs(diff))<.011,'Rebuild the skyline report with the current pose')
    return dict(n=9,old=a,new=b,note='篮球场复核两处屋顶轮廓。中位误差合并上空和草坪视角，共九点。')

def aerial_plan(c):
    ends=[cy+d*c.LENGTH/2 for cy in c.ROWS for d in (-1,1)][1:]
    return np.array([(c.W,y)for y in c.ROWS]+[(93.44,y)for y in ends]+[(c.LEFT,ends[-1])])

def plane_fit(plan,marks):
    """Nine point homography calculated from archived readings, without images."""
    xy=(plan-plan.mean(axis=0))/plan.std(axis=0)
    basis=np.c_[xy,np.ones(len(xy))]
    def delta(t):
        uvw=basis@np.r_[t,1.].reshape(3,3).T
        return uvw[:,:2]/uvw[:,2,None]-marks
    initial=np.r_[np.linalg.lstsq(basis,marks,rcond=None)[0].T.ravel(),0.,0.]
    fit=least_squares(lambda t:delta(t).ravel(),initial,x_scale='jac')
    require(fit.success,'Plane registration failed')
    return rms(delta(fit.x))

def layout(c):
    plan=aerial_plan(c)
    frames=[]
    for title,url,path,sha,stripe,marks in HIGH:
        # For equally spaced courts, the projective cross-ratio of the two
        # consecutive transverse gaps is the square of gap / row pitch.
        a,b,d,e=np.asarray(marks[3:7])
        length=np.linalg.norm
        ratio=np.sqrt(length(b-a)*length(e-d)/(length(d-a)*length(e-b)))
        err=plane_fit(plan,np.asarray(marks))
        gap=c.PITCH*ratio
        require(err<2. and abs(gap-(c.PITCH-c.LENGTH))<.35 and abs(stripe-c.SEAM)<.5,
                'Check the court plane in '+title)
        frames.append(dict(name=title,source=url,source_sha256=sha,
                           size_px=[1880,1280] if path.startswith('work/') else [1470,827],
                           observed_xy_px=vector(marks),plane_rms_px=rounded(err),
                           gap_pitch_ratio=round(float(ratio),5),gap_m=rounded(gap),
                           observed_sideline_x_m=stripe))
    return dict(rows_y_m=vector(c.ROWS),pitch_m=rounded(c.PITCH),gap_m=rounded(c.PITCH-c.LENGTH),
                full_width_m=rounded(c.WIDTH),full_length_m=rounded(c.LENGTH),
                west_sideline_x_m=rounded(c.LEFT),east_sideline_x_m=rounded(c.SEAM),
                drill_width_m=rounded(c.DRILL),drill_depth_m=rounded(c.SHORT),
                hoop_columns_x_m=vector([c.W,c.M,c.E]),rim_height_m=rounded(c.RIM_Z-c.LEVEL),
                plane_xy_m=vector(plan),frames=frames,
                note='三排场地各有一片全场和两列练习架。画线尺寸根据公开照片推定，未取得竣工场线测量值。',
                method='平面配准使用三个中圈圆心、红色练习带五个交点和西北角。四个连续交点 A、B、C、D 给出的场间距与排距之比为 √[(AB × CD) / (AC × BD)]。前两帧取自同一全景。',
                stripe_note='各帧记录的纵线位置取自场地平面上每隔 0.1 米采样的亮度峰。保存的读数可与模型比较，有原图时可重新取样。')

def photo_checks(project,c):
    """Optional original-frame checks. Nothing here is embedded or written."""
    import cv2
    cv2.setNumThreads(1)
    def load(name,sha):
        data=(project/name).read_bytes()
        require(hashlib.sha256(data).hexdigest()==sha,'Different review frame: '+name)
        image=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR)
        require(image is not None,'Cannot decode '+name)
        return image
    require(load(GROUND_FILE,GROUND_SHA).shape[:2]==(1280,1880),'Unexpected ground frame size')
    xs=np.arange(70.05,103.95,.1)
    ys=np.arange(81.05,151.05,.1)
    x,y=np.meshgrid(xs,ys)
    locations=np.c_[x.ravel(),y.ravel()][None]
    # Classify the red and green areas for both layouts under one registration.
    previous=np.ones(x.shape,bool)
    for cx in (76.86,95.11):
        for cy in (74.65,106.67,138.69):
            previous[(abs(x-cx)<7.74)&(abs(y-cy)<14.14)]=False
            previous[(abs(x-cx)<2.45)&(abs(y-cy)>8.14)&(abs(y-cy)<14.)]=True
    historical=x<c.APRON
    for cy in c.ROWS:
        historical[(x>=c.LEFT)&(x<93.44)&(abs(y-cy)<c.LENGTH/2)]=False
        historical[(abs(x-c.W)<c.KEY/2)&(abs(y-cy)>c.LENGTH/2-c.FREE)&(abs(y-cy)<c.LENGTH/2)]=True
        historical[(x-c.W)**2+(y-cy)**2<1.8**2]=True
    for name,_,filename,sha,stripe,marks in HIGH:
        img=load(filename,sha)
        H=cv2.findHomography(aerial_plan(c).astype('f'),np.float32(marks))[0]
        u,v=cv2.perspectiveTransform(locations,H)[0].round().astype(int).T
        require(min(u)>=0 and min(v)>=0 and max(u)<img.shape[1] and max(v)<img.shape[0],
                'Sample outside '+filename)
        rgb=img[v,u].reshape((*x.shape,3)).astype('i2')
        blue,green,red=rgb.transpose(2,0,1)
        usable=np.abs(red-green)>8
        errors=[np.mean(a[usable]!=(red>green)[usable]) for a in (previous,historical)]
        mask=abs(xs-c.SEAM)<1.
        peak=xs[mask][(blue[:,mask]+green[:,mask]+red[:,mask]).mean(0).argmax()]
        require(abs(peak-stripe)<.051 and errors[1]<errors[0],'Check colours and stripe in '+name)
        print(f'{name} | stripe X {peak:.2f} m | red/green mismatch {errors[0]:.2%} -> {errors[1]:.2%}')

def build(root,photos=None):
    sys.path.insert(0,str(root/'src'))
    import early_baskets as court
    report,old,new=camera_report(root,court)
    report['layout']=layout(court)
    report['geometry']=geometry(root,court)
    report['roof']=roof(root,old,new)
    if photos is not None:photo_checks(photos,court)
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1],
                        help='Project root with src, evidence, assets and work/campus.json')
    parser.add_argument('--output',type=Path,help='Rebuild JSON at this absolute or project-relative path')
    parser.add_argument('--photos',nargs='?',const='.',type=Path,metavar='PROJECT',
                        help='Also remeasure original review frames in PROJECT, default current directory')
    args=parser.parse_args()
    root=args.root.resolve()
    report=build(root,args.photos)
    if args.output is not None:
        path=root/args.output
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes((json.dumps(report,ensure_ascii=False,allow_nan=False,indent=1)+'\n').encode('utf8'))
        print('Wrote',path)
    else:
        path=root/REPORT
        if not path.is_file() or read(path)!=report:
            raise SystemExit(f'Missing or outdated report {path}. Inspect the inputs and rebuild with --output {REPORT.as_posix()}')
        print('Verified',path)
    print('northcourt | %d controls %.3f px RMS | %d withheld %.3f px RMS | %d hoops'%
          (report['controls_in_fit'],report['rms_xy_px'],report['checks']['n'],
           report['checks']['rms_xy_px'],report['geometry']['baskets']))

if __name__=='__main__':
    main()

