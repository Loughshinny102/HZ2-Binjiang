"""Camera study for the former buildings in the western parcel.

The original panoramas stay on 720yun. Read pixels on a rectilinear viewport
turned to the west of the general study. The camera and one eaves estimate
per footprint are estimated together, constrained by ground and main-campus
priors. The remaining corners check the pose, not the designer's independence
of the photographs. This is not a survey. See west_specs for design eaves.
"""
from west_specs import EAVES,roof_point
import csv
from pathlib import Path
import numpy as np,json,math
from scipy.optimize import least_squares
from fit_entry import projection,pose,root
from osmdata import ways
def project(par,P):return projection(par,dict(w=1880,h=1280),P)
bp=np.array([5.42804,-43.07864,122.23375,-52.,-26.,0.,1250.,0.,0.])
sd=np.array([4.,5.,3.2,5.,6.,.8,260.,.5,.5])
levels={42:12.1,43:16.6,45:16.6,53:8.2,54:14.5,55:15,58:6,60:16.42,62:11,64:5,66:13.6,68:5,70:10.7,90:4,92:4}
# Each tuple refers to a visible roof corner on the OSM outline (vertex index,
# X pixel, Y pixel). Positions read on scene 46373557 at 1880 x 1280. These
# are not independently measured grades. At #66, indices 8 and 9 denote
# the roof cap corners near the corresponding plan vertices, not a flat eave.
# The original 2-D extrusion conflates the tower and the neighbouring wing.
obs={
  42:[(0,1398,517),(1,1478,548),(2,1382,587),(8,1320,557)],
  43:[(0,1279,547),(1,1343,570),(3,1348,581),(4,1323,592),(8,1279,594),(9,1237,580)],
  45:[(0,1092,472),(1,1133,485),(3,1139,495),(8,1075,502),(9,1045,491)],
  53:[(0,1001,530),(2,951,601),(3,1063,566)],
  54:[(0,847,538),(1,726,571),(2,803,616),(3,935,584)],
  55:[(0,1097,548),(2,1053,562),(3,1135,603),(7,1209,591)],
  58:[(2,1164,668),(3,1210,652)],
  60:[(5,1026,645),(7,1076,665),(8,1012,691),(11,925,655),(12,870,676),(13,896,692),(14,878,699),(15,849,684),(16,806,700),(17,859,737),(20,805,778),(22,763,787),(23,720,752),(25,777,733),(26,759,717),(27,731,693)],
  66:[(0,673,560),(1,690,575),(2,636,587),(8,701,610),(9,670,620),(10,584,613),(12,606,578)],
}
train={42:[0,2],43:[0,4,8],45:[0,8,9],53:[0,2],54:[1,3],55:[0,3],58:[2],60:[7,11,14,16,20,22,25,27],66:[0,2]}
anchors=[
 (-205.66,27.16,.22,525,723),(-198.24,206.43,.04,1223,518),
 (-111.06,32.53,17.17,845,907),(-63.67,32.53,17.17,1104,1091),
 (-71.7,133.5,21.35,1523,742)]
keys=list(obs)
heights=np.array([levels[k]for k in keys])
def locs(key,height):
    coordinates=ways[544755000+key][0].exterior.coords
    return np.array([[*coordinates[i],height]for i,x,y in obs[key]])
def check(cur,z):
    residue=[]
    for key,level in zip(keys,z):
        measured=np.array(obs[key])[:,1:3]
        calc=project(cur,locs(key,level))
        mask=np.isin(np.array(obs[key])[:,0],train[key])
        residue.append((key,measured,calc,mask))
    return residue
def adjust():
    def fun(x):
        cur=bp+x[:9]*sd
        z=heights+x[9:]*1.9
        errs=np.vstack([(q-b)[mask]for k,b,q,mask in check(cur,z)])
        ref=(project(cur,np.array(anchors)[:,:3])-np.array(anchors)[:,3:])
        return np.r_[x,ref.ravel()/11,errs.ravel()/6.]
    opt=least_squares(fun,np.zeros(9+len(obs)),loss='soft_l1',f_scale=1.55)
    return bp+opt.x[:9]*sd,heights+opt.x[9:]*1.9
old_floors={42:3,43:4,45:4,53:2,54:2,55:3,58:4,60:4,66:3}
names={42:'北端低楼',43:'东侧方楼',45:'西侧方楼',53:'北侧白屋面',54:'南侧白屋面',55:'连廊北楼',58:'雨棚北楼',60:'南侧长楼',66:'入口塔与西翼'}
def old_edge(k):
    return old_floors[k]*(5.67 if k in (53,54)else 3.67)+.22+.011+.48
def rounded(a):return np.round(np.asarray(a,dtype='float64'),4).tolist()
def summary(rows):
    def stat(arr):
        return {k:round(float(v),3)for k,v in zip(('median','p90','max'),np.percentile(arr,[50,90,100]))}
    return {'n':len(rows),**{key:stat([p[key]for p in rows])for key in ('before','after')}}
def report():
    q,h=adjust()
    marks=[];groups=[]
    for key,elev in zip(keys,h):
        pts=locs(key,old_edge(key))
        new=np.array([roof_point(key,i,ab[:2])for (i,x,y),ab in zip(obs[key],pts)])
        before=project(q,pts)
        after=project(q,new)
        group=[]
        for n,(i,x,y)in enumerate(obs[key]):
            def err(a):return round(float(np.linalg.norm(a[n]-[x,y])),4)
            group.append(dict(way=544755000+key,tag=str(key)+'-'+str(i),fit=i in train[key],
                  ref=[x,y],site=rounded(new[n]),initial=rounded(pts[n]),proxy=rounded(before[n]),
                  projected=rounded(after[n]),before=err(before),after=err(after)))
        groups.append(dict(k=key,name=names[key],initial=round(old_edge(key),3),
            fitted=round(float(elev),3),eaves=sorted(set(float(t)for t in new[:,2])),
            **summary(group),points=group))
        marks.extend(group)
    field=dict(resolution=[1880,1280],source='https://www.720yun.com/t/dfvksyqms2y?scene_id=46373557',
        method='Same panorama as the main aerial study, looking west. Manual readings on a rectilinear projection. Jointly estimate pose and nine approximate eaves, using 25 roof corners, 5 context anchors and regularization. For comparison keep this pose fixed. The other 26 corners did not enter the optimization, but the model also uses the photographs for design. Before is a height-by-storey OSM extrusion. After is the selected architectural roof edge, including roof extensions, not the result of a free image warp. All errors are pixels in this view.',
        pose=q.tolist(),camera_to_world=pose(*q[3:6]).tolist(),groups=groups,anchors=[
          dict(site=list(p[:3]),ref=list(p[3:]),projected=rounded(v),error=round(float(np.linalg.norm(v-p[3:])),3))for p,v in zip(anchors,project(q,np.array(anchors)[:,:3]))],
        fit=summary([row for row in marks if row['fit']]),test=summary([row for row in marks if not row['fit']]),total=summary(marks))
    assert field['fit']['n']==25 and field['test']['n']==26
    (root/'evidence/west-flight.json').write_text(json.dumps(field,indent=1,ensure_ascii=False),'utf8')
    with (root/'evidence/西区屋面投影.csv').open('w',encoding='utf-8-sig',newline='')as out:
        w=csv.writer(out)
        w.writerow(['OSM way','建筑','点号','用途','参考 u','参考 v','模型东 m','模型北 m','模型高 m','原推定 u','原推定 v','复原 u','复原 v','原偏差 px','复原偏差 px'])
        for g in groups:
            for p in g['points']:
                w.writerow([p['way'],g['name'],p['tag'],'定机位' if p['fit'] else '留出',*p['ref'],*p['site'],*p['proxy'],*p['projected'],p['before'],p['after']])
    print('Fit',field['fit'],'Test',field['test'],'Overall',field['total'])
    print([(g['k'],g['after']['median'],g['after']['max'])for g in groups])
if __name__=='__main__':report()
