"""Cross-check one broad aerial perspective without moving any campus geometry.

The entrance, front pool, glass tower, gym roof, pool roof and first residence
fit a single pinhole, with a soft view-angle prior. All other groups are then
projected as a check. Some distant eaves are uncertain by several pixels.
This is an image-space comparison only. Different crops of scene 46373557
also informed the hall steps, so this is not an independent field survey.
"""
from pathlib import Path
import numpy as np,json,math
from scipy.optimize import least_squares
from fit_entry import projection,pose
from fit_steps import world
root=Path(__file__).resolve().parents[1]
solids={
 'pool':[list(world['pool'+k])for k in ['SW','SE','NE','NW']],
 'gate':[list(world['gate'+k])for k in ['W','E']],
 'gym':[[47.55,17.69,15.86],[104.51,18.10,15.86],[104.27,52.24,15.86],[47.31,51.83,15.86]],
 'poolhall':[[63.52,168.71,10.54],[96.76,168.71,10.54],[96.76,228.9,10.54],[63.52,228.9,10.54]],
 'office':[[-111.06,32.53,17.17],[-63.67,32.53,17.17],[-63.67,47.63,17.17],[-111.06,47.63,17.17]],
 'tower':[[-37.91,62.63,30.2],[-32.81,57.72,30.2],[-27.45,63.28,30.1],[-32.55,68.19,30.1]],
 'zhong':[[25.72,70.32,21.05],[35.04,70.3,21.05],[35.06,80.51,21.05],[25.74,80.53,21.05]],
 'xi':[[26.59,103.24,20.5],[33.14,103.31,20.5],[33.03,113.64,20.5],[26.48,113.57,20.5]],
 'heqin':[[119.46,198.62,46.8],[177.37,198.87,46.8],[177.25,227.00,46.8],[119.34,226.75,46.8]],
 'teacher':[[97.14,178.03,18.33],[108.84,178.03,18.33],[108.84,221.41,18.33],[97.14,221.41,18.33]],
 'dorm1':[[-68.4,188.57,20.36],[-11.22,189.02,20.36],[-11.38,209.27,20.36],[-68.56,208.82,20.36]],
 'dorm2':[[-5.50,189.05,20.36],[51.68,189.50,20.36],[51.52,209.75,20.36],[-5.66,209.30,20.36]],
 'qianning':[[-71.7,133.5,21.35],[-13.86,133.11,21.35],[-13.72,153.73,21.35],[-71.56,154.12,21.35]],
 'book':[[-11.79,142.13,17.66],[9.55,142.13,17.66],[9.55,160.61,17.66],[-11.79,160.61,17.66]],
 'court':[[67.52,155.63,.15],[104.81,155.63,.15]],
 'music':[[-121.78,120.63,15.39],[-112.7,129.2,17.97],[-104.99,136.29,15.39],[-82.52,119.49,12.75]],
 'canteen':[[-127.52,185.88,14.11],[-79.,185.88,14.11],[-79.,213.28,14.11],[-127.52,213.28,14.11]],
}
# Manual image readings on the original 1880 by 1280 default view.
# Abscissa increases to the right and ordinate down, origin upper left.
# For the rendered structure we use physical roof lip corners (not trees).
# The centres of perspective and principal point offsets remain fixed.
screen={
'pool':[[904,878],[969,878],[967,822],[907,822]],
'gate':[[914,958],[958,958]],
'gym':[[1146,874],[1416,873],[1315,746],[1105,748]],
'poolhall':[[1065,562],[1138,562],[1103,509],[1042,509]],
'office':[[427,828],[644,814],[654,770],[470,765]],
'tower':[[775,692],[789,703],[814,690],[799,679]],
'zhong':[[1007,693],[1039,692],[1037,680],[1002,680]],
'xi':[[992,624],[1022,624],[1020,615],[992,615]],
'heqin':[[1194,451],[1329,450],[1300,432],[1171,433]],
'teacher':[[1136,529],[1154,529],[1134,500],[1112,502]],
'dorm1':[[785,523],[897,521],[898,506],[796,506]],
'dorm2':[[916,521],[1018,520],[1012,506],[918,506]],
'qianning':[[727,586],[869,586],[865,568],[738,568]],
'book':[[890,582],[949,581],[947,563],[893,563]],
'court':[[1081,598],[1158,598]],
'music':[[585,628],[618,615],[641,607],[684,628]],
'canteen':[[657,535],[743,535],[753,519],[676,520]]}
labels={'pool':'涌泉池','gate':'南门校名石','gym':'君复体育馆','poolhall':'游泳馆','office':'行政楼西翼','tower':'玻璃塔',
'zhong':'仲云楼东端','xi':'希文楼东端','heqin':'教学综合楼','teacher':'教师公寓','dorm1':'第一学生公寓','dorm2':'第二学生公寓',
'qianning':'钱宁楼','book':'达夫图书馆','court':'篮球区北线','music':'箴华音乐厅','canteen':'食堂北翼'}
controls=('pool','gate','gym','poolhall','tower','dorm1')
validation=tuple(k for k in solids if k not in controls)
weights={'pool':3.5,'gate':4.5,'tower':4.,'gym':5.,'poolhall':4.5,'dorm1':5.}
base=np.array([3.,-42.,121.,.2,-36.01558477,0.,940./math.sqrt(3),0.,0.])
sig=np.array([15.,25.,30.,6.,1.15,1.15,10.,.1,.1])
def proj(p,pts):return projection(p,dict(w=1880,h=1280),pts)
def fit(keys):
    obs=np.vstack([screen[k] for k in keys]);points=np.vstack([solids[k]for k in keys])
    wt=np.asarray([weights.get(k,7.)for k in keys for _ in screen[k]])
    x=least_squares(lambda x:np.r_[x,((proj(base+x*sig,points)-obs)/wt[:,None]).ravel()],np.zeros(len(sig)),loss='soft_l1',f_scale=1.6)
    return base+x.x*sig
def stats(residual):
    e=np.linalg.norm(residual,axis=1)
    return dict(n=len(e),median=round(float(np.median(e)),3),rms=round(float(np.mean(e**2)**.5),3),worst=round(float(np.max(e)),3))
def rounded(t):return np.round(t,4).tolist()
def report():
    from osmdata import ways
    p=fit(controls)
    field={'resolution':[1880,1280],'pose':p.tolist(),'source':'https://www.720yun.com/t/dfvksyqms2y?scene_id=46373557',
      'method':'A single 1880 × 1280 rectilinear aerial view over the south gate. Manual readings. Only the first six listed sets determine the camera. Other roof marks were set aside from that fit. Multi-angle model development also used other views from this tour. These are projected distances in the reference image, not surveyed coordinates.',
      'groups':[],'controls':controls,'holdouts':validation}
    def err(q,keys):return np.vstack([proj(q,solids[k])-np.asarray(screen[k])for k in keys])
    for key in (*controls,*validation):
        pts=proj(p,solids[key])
        field['groups'].append(dict(key=key,label=labels[key],ref=screen[key],projected=rounded(pts),site=rounded(solids[key]),**stats(err(p,[key]))))
    for k,v in [('fit',controls),('test',validation)]:field[k]=stats(err(p,v))
    # Compare the simple OSM rectangle at the same eaves height, not raw ground corners.
    # Its SW, SE, NE and NW corners are entries 1, 0, 3 and 2 respectively.
    outline=ways[501114202][0].exterior.coords
    mapped=[[*outline[i],46.8] for i in [1,0,3,2]]
    q=proj(p,mapped)
    field['building_check']={'label':'教学综合楼','osm':501114202,'proxy':rounded(mapped),'projected':rounded(q),'osm_at_equal_height':stats(q-screen['heqin']),'modeled':stats(err(p,['heqin']))}
    # Sensitivity to replacing each calibration group by its prior.
    field['stability']=[]
    for k in controls:
        pk=fit(tuple(q for q in controls if q!=k))
        field['stability'].append(dict(excluded=k,holdouts=stats(err(pk,validation)),tower_block=stats(err(pk,['heqin'])),osm_box=stats(proj(pk,mapped)-screen['heqin'])))
    (root/'evidence/campus-flight.json').write_text(json.dumps(field,ensure_ascii=False,indent=1),'utf8')
    print(p.round(3),'\nControl',field['fit'],'Holdout',field['test'])
    print('Groups',[(g['key'],g['median'])for g in field['groups']])
    print('North roof comparison',field['building_check']['modeled'],field['building_check']['osm_at_equal_height'])
    print('Sensitivity',[(x['excluded'],x['tower_block']['median'],x['osm_box']['median'])for x in field['stability']])
if __name__=='__main__':report()

