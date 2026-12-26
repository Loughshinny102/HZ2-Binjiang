"""Use the independent 2020 CNBH grid for a scale check, never as a fit target.
Within each unshifted 10 m UTM cell, sample 20 by 20 vertical rays. Require a
single building footprint to occupy >=75% of all samples at z >= 3 m.
Report sensitivity to this screen, including missing predictions.
"""
from pathlib import Path
import time,json,math,hashlib,csv,sys
import numpy as np
import shapely
from shapely.geometry import shape
from osmdata import xy,x0,y0,east,north
from heightfield import mesh_scene
root=Path(__file__).resolve().parents[1]
E=root/'evidence'
def load(p):return json.loads(p.read_text('utf8'))
def median(q):
    return round(float(np.median(q)),3)if len(q)else None
def mean(q):
    return round(float(np.mean(q)),3)if len(q)else None
def result(group,cell_ids,cut):
    good=[i for i in cell_ids if i['area']>=cut]
    valid=[i for i in good if i['value'] is not None]
    pred=np.array([x['value']for x in valid]);model=np.array([x['model']for x in valid])
    diff=model-pred
    return dict(group=group,threshold=cut,screened=len(good),missing=len(good)-len(valid),pairs=len(valid),
            predicted_m=median(pred),model_m=median(model),model_minus_pred_m=median(diff),
            median_abs_delta_m=median(abs(diff)),mae_m=mean(abs(diff)))
def run():
    t=time.time()
    ras=root/'assets/cnbh.json';db=load(ras)
    co=np.array(db['enu_corners'],dtype='f8')
    pred=np.array(db['cells'],dtype='f8')
    assert np.isfinite(pred).sum()==1736 and pred.shape==(49,75)
    geo=load(E/'campus.geojson')
    outlines=[e for e in geo['features']if e['properties']['layer']=='模型投影']
    assert len(outlines)==34
    K=20
    pts=co[:-1,:-1];a=co[:-1,1:]-pts;b=co[1:,:-1]-pts
    centers=pts+.5*(a+b)
    mask=(centers[:,:,0]>-254)&(centers[:,:,0]<299)&(centers[:,:,1]>-19)&(centers[:,:,1]<254)
    ix=np.argwhere(mask)
    start=pts[mask];ax=a[mask];ay=b[mask]
    u,v=np.meshgrid((np.arange(K)+.5)/K,(np.arange(K)+.5)/K)
    assert abs(np.max(np.linalg.norm(ax,axis=-1))-10)<.03
    p=start[:,None,:]+ax[:,None,:]*u.reshape(1,-1,1)+ay[:,None,:]*v.reshape(1,-1,1)
    # The largest interpolation correction across one nearly-affine UTM cell
    # is smaller than one millimetre. Keep it to avoid hidden approximations.
    p+=(co[1:,1:][mask]-start-ax-ay)[:,None,:]*(u*v).reshape(1,-1,1)
    scene,mesh,count=mesh_scene(14)
    origin=np.ones((*p.shape[:2],3),'f4')*84;origin[:,:,:2]=p
    origin=origin.reshape(-1,3);rays=np.zeros_like(origin);rays[:,2]=-1.
    z=84.-scene.run(origin,rays,query='DISTANCE').reshape(p.shape[:2])
    del scene,mesh,origin,rays
    assert 49.9<np.max(z)<51.1
    lng=x0+p[:,:,0]/east;lat=y0+p[:,:,1]/north
    roof=np.where(z>=3,z,0.)
    active=list(range(12))+list(range(17,34))
    names=[];areas=[];models=[]
    for k,outline in enumerate(outlines):
        label=outline['properties']['name']
        names.append(label)
        if k not in active:
            areas.append(np.zeros(len(p)));models.append(np.zeros(len(p)));continue
        g=shape(outline['geometry']);shapely.prepare(g)
        ok=shapely.contains_xy(g,lng,lat)&(roof>0)
        area=ok.mean(axis=1);areas.append(area)
        h=np.zeros(len(p))
        for n in np.flatnonzero(area>0):h[n]=np.median(roof[n][ok[n]])
        models.append(h)
    assert names[9]=='教学综合楼'and names[11]=='风雨球场屋盖'
    areas=np.asarray(areas);models=np.asarray(models)
    chosen=np.argmax(areas,axis=0);cells=[]
    for n,(i,j)in enumerate(ix):
        k=int(chosen[n]);part=float(areas[k,n])
        if part==0:k=-1
        data=pred[i,j]
        model=round(float(models[k,n]),3)if k>=0 else None
        val=round(float(data),5)if np.isfinite(data)else None
        cells.append(dict(col=int(j+db['col0']),row=int(i+db['row0']),id=k,area=part,
                         value=val,model=model,delta=None if val is None or model is None else round(model-val,3),
                         polygon=np.round(co[[i,i,i+1,i+1],[j,j+1,j+1,j]],3).tolist()))
    summaries=[]
    for threshold in (.5,.75,.9):
        for key in active+['main','west']:
            if key=='main':group=[x for x in cells if 0<=x['id']<=9]
            elif key=='west':group=[x for x in cells if 17<=x['id']<=31]
            else:group=[x for x in cells if x['id']==key]
            summaries.append(result(key,group,threshold))
    output=dict(source=db['doi'],date=2020,source_sha256=hashlib.sha256(ras.read_bytes()).hexdigest(),
          method='2020 CNBH raster, 10 m UTM 51N, original cells and no height fitting. 20x20 first-surface rays per cell from z=84 m. Assign the footprint with the most roof hits at z>=3 m. Apply a 75% area screen; include sensitivity to 50% and 90%. Compare like-for-like cell medians, omit missing raster values. Main aggregates IDs 0-9; west aggregates 17-31. Small installations, corridors and a later membrane roof are not pooled.',
          names=names,cells=cells,summary=summaries,triangles=count,rays=int(p.shape[0]*K*K))
    (E/'roof-grid.json').write_bytes(json.dumps(output,ensure_ascii=False,separators=(',',':')).encode('utf8'))
    with (E/'屋面高度对照.csv').open('w',encoding='utf-8-sig',newline='')as fp:
        out=csv.writer(fp)
        out.writerow(['分组','最小单组覆盖率','通过筛选格数','无预测格数','配对格数','CNBH 中位 m','模型中位 m','模型减预测的中位差 m','绝对差中位 m','平均绝对差 m'])
        for s in summaries:
            k=s['group'];name=names[k]if type(k)is int else '本部主要建筑'if k=='main'else '西区原校舍'
            out.writerow([name,*list(s.values())[1:]])
            if s['threshold']==.75 and (k in range(12)or k in ['main','west']):
                print(name,s['pairs'],s['predicted_m'],s['model_m'],s['model_minus_pred_m'])
    print('Vertical rays',output['rays'],'time',round(time.time()-t,2),flush=True)
if __name__=='__main__':run()

