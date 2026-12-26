"""Compare the geometry shipped to the renderer with its source. This measures model/map agreement only."""
from osmdata import *
import shapely as sh, csv, re
from shapely.geometry import mapping
from shapely.affinity import translate
from shapely.ops import unary_union
from collections import Counter
import math
w=root/'work'
out=root/'evidence'
out.mkdir(exist_ok=True)
db=json.loads((w/'campus.json').read_text('utf8'))
geo=np.load(w/'campus.npz')
def projected(pattern,lo=2.7,mats=None):
    parts=[];height=-1000
    for g in db['groups']:
        if g['lod'] or not re.match(pattern,g['name']):continue
        key=g['key']
        v=geo[key+'v'];f=geo[key+'f']
        if mats:
            keep=[n for n,m in enumerate(g['mats']) if m in mats]
            f=f[np.isin(geo[key+'m'],keep)]
        if not len(f):continue
        height=max(height,v[f.ravel()[f.ravel()>=0],2].max())
        for nv in [3,4]:
            t=f[f[:,3]<0,:3] if nv==3 else f[f[:,3]>=0]
            if not len(t):continue
            u=v[t];u=u[np.min(u[:,:,2],axis=1)>=lo]
            pl=u[:,:,:2].astype('f8')
            if not len(pl):continue
            p=sh.polygons(pl)
            p=p[sh.area(p)>.003]
            if not len(p):continue
            p=sh.buffer(p[~sh.is_empty(p)],0)
            parts.append(sh.union_all(p,grid_size=.004))
    q=sh.union_all(parts,grid_size=.004)
    assert q.area>.1,pattern
    return q,float(height)
areas=[
 ('行政楼、两座教学楼与连廊','西翼 · 办公楼|架空门廊|高窗|门廊 · 双柱|时钟|阶梯塔|玻璃灯塔|仲云楼|希文楼|西侧公共交通廊|北端天桥',[501114196,501114204,501180401,501180402]),
 ('钱宁楼与达夫图书馆','实验楼 · 钱宁|钱宁楼|达夫图书馆',[501114197,501180398]),
 ('箴华音乐厅','音乐厅 · 后台|箴华音乐厅|音乐厅 · 竖窗',[501114198,533159467]),
 ('第一学生公寓','第一学生公寓',[501114200]),
 ('第二学生公寓与配楼','第二学生公寓|东侧公寓配楼',[501114199]),
 ('食堂','西北食堂',[501114206]),
 ('教师公寓','教师公寓',[501180403]),
 ('君复体育馆','君复体育馆|体育馆 · 蓝灰',[397891363,626567355]),
 ('游泳馆','游泳馆',[501114201]),
 ('教学综合楼','综合楼 ·',[501114202]),
 ('竺可桢长廊','竺可桢长廊',[501114205]),
 ('风雨球场屋盖','白色张拉膜',[397891367],2.7,['canopy']),
 ('田径场含直道','400 m · 八道',[430805938],.08,['run']),
 ('田径场主草坪含北侧绿块','中央天然草坪',[544755100],.08,['field']),
 ('排球区','东南角排球',[544743357],.09,['courtR']),
 ('赤子广场铺地','赤子广场 · 铺地',[501180400],.02,['paving']),
 ('碎心湖水面','碎心湖 · 水体',[544747729],-2,['lake'])]
for i in [42,43,45,53,54,55,58,60,62,64,66,68,70,90,92]:
    areas.append(('西区原校舍 · '+str(i),'西区 · '+str(i)+'(?: |$)',[544755000+i]))
areas.extend([('南门西侧门房','南门西侧门房',[544751766]),('南门东侧门房','南门东侧门房',[544751446])])
features=[]
west=ways[392184894][0]
def feature(q,category,name,**props):
    features.append({'type':'Feature','properties':dict(name=name,layer=category,**props),'geometry':mapping(sh.transform(q.simplify(.045),lambda pts:np.round(pts/[east,north]+[x0,y0],8)))})
feature(campus,'OSM 场地','杭州二中滨江本部',osm=campusid)
feature(west,'OSM 场地','西区参考范围',osm=392184894)
rows=[];footprints=[]
for j,(title,ps,ids,*opt) in enumerate(areas):
    q,h=projected(ps,*opt)
    o=unary_union([ways[i][0]for i in ids])
    inter=q.intersection(o).area
    t=q.centroid;u=o.centroid
    overlap=inter/o.area
    iou=inter/(o.area+q.area-inter)
    rows.append([title,','.join(str(i)for i in ids),round(o.area,1),round(q.area,1),round(overlap*100,1),round(iou*100,1),round(t.x-u.x,2),round(t.y-u.y,2),round(q.centroid.distance(o.centroid),2),round(h,2)])
    print(title,rows[-1][4:])
    feature(q,'模型投影',title,zmax=round(h,2))
    feature(o,'OSM 参照',title,ways=';'.join(map(str,ids)))
    if j<=10 or j>=17:footprints.append((title,q))
with open(out/'footprints.csv','w',encoding='utf-8-sig',newline='') as fh:
    doc=csv.writer(fh)
    doc.writerow(['对象','OSM way','图上面积 m²','模型投影 m²','地图范围被覆盖 %','交并比 %','质心东差 m','质心北差 m','质心间距 m','所选几何最高点 m'])
    doc.writerows(rows)
outlier=[]
for typ,x,y,z,h,ww,a,seed,grp in db['plants']:
    if int(grp[:2])>14 or typ in ('fern','flowers','shrub','hedge','boxwood','grass','twig','privet','bamboo') or h<3.5:continue
    for name,q in footprints:
        pt=Point(x,y)
        if q.contains(pt) and q.boundary.distance(pt)>1:
            outlier.append([typ,x,y,grp,name,round(q.boundary.distance(pt),2)])
(w/'tree-probes.json').write_text(json.dumps(outlier,ensure_ascii=False,indent=1),'utf8')
print('Tree checks',len(outlier),outlier[:3])
tree=json.loads((w/'tree_validation.json').read_text('utf8'))
shifts=[]
for node,x,y,typ,note in tree:
    xy=Point(x,y);dist=xy.distance(Point(pts[node][0]))
    if note:shifts.append([node,note,round(dist,2)])
    feature(xy,'树位',str(node),move_m=round(dist,3),note=note)
for t in db['cameras']:
    if t['key'] in [k['key']for k in json.loads((root/'assets/panorama.json').read_text('utf8'))]:
        feature(Point(t['pos'][:2]),'全景点',t['title'],key=t['key'],z_m=t['pos'][2])
(out/'campus.geojson').write_text(json.dumps({'type':'FeatureCollection','name':'HZ2 Binjiang | © OpenStreetMap contributors · ODbL 1.0','features':features},ensure_ascii=False),'utf8')
areas_m2={str(i):round(ways[i][0].area,2)for i in (campusid,392184894)}
res={'units':'m','project':'WGS84 · local east, north, up','origin_lon_lat':[x0,y0],'per_degree':[east,north],'area_m2':areas_m2,'tree_count':len(tree),'relocations':shifts,'tree_probes':len(outlier),'geometry_sets':len(rows),'groups':len(db['groups']),'faces':sum(g['faces'] for g in db['groups']),'os_labels':len(db['labels']),'vegetation':len(db['plants']),'source':'© OpenStreetMap contributors / ODbL 1.0'}
(out/'geometry.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),'utf8')
geo.close()
