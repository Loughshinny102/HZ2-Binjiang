"""Hold out one image observation from each pose fit. Geometry is kept fixed.
Create a single data table of 21 views for the local evidence viewer.
"""
from pathlib import Path
import sys,csv,json,math
import numpy as np
from scipy.optimize import least_squares
import fit_north as site
R=Path(__file__).resolve().parents[1]
E=R/'evidence'
def load(k):return json.loads((E/(k+'.json')).read_text('utf8'))
def tab(name):
    with (E/(name+'.csv')).open(encoding='utf-8-sig',newline='') as fp:
        return list(csv.reader(fp))[1:]
def stats(arr):
    return {k:round(float(q),3) for k,q in zip(['median','rms','max'],[np.median(arr),np.sqrt(np.mean(np.asarray(arr)**2)),max(arr)])}
def err(q):
    return [round(float(n),3)for n in [math.hypot(*q),*q]]
def north():
    doc=load('north-fit')
    pts=site.anchors(site.built)
    poses0=site.evaluate(site.base)
    nominal=site.anchors(site.base)
    output=[]
    for k,(v,d,a) in enumerate(zip(site.views,doc['views'],poses0)):
        uv=site.observations(pts,v,d['pose'])-v['xy']
        delta=site.observations(nominal,v,a)-v['xy']
        points=[]
        for j,name in enumerate(v['keys']):
            keep=np.arange(len(v['keys']))!=j
            def loss(t):
                camera=v['base']+t*v['sigma']
                residual=(site.observations(pts,v,camera)-v['xy'])/v['sig']
                return np.r_[residual[keep].ravel(),t]
            start=(np.asarray(d['pose'])-v['base'])/v['sigma']
            fit=least_squares(loss,start,loss='soft_l1',f_scale=2.35,max_nfev=250)
            pred=site.observations(pts,v,v['base']+fit.x*v['sigma'])[j]
            held=pred-v['xy'][j]
            assert np.linalg.norm(uv[j]-(np.asarray(d['marks'][j][3:])-v['xy'][j]))<.002
            points.append([name,*map(float,np.round(v['xy'][j],3)),'xy',err(delta[j])[0],*err(uv[j]),*err(held)])
        output.append(dict(title=d['title'],initial=stats([q[4]for q in points]),final=stats([q[5]for q in points]),
            reserved=stats([q[8]for q in points]),points=points))
        print(d['title'],len(points),output[-1]['reserved'])
    report=dict(method='Each camera re-optimized at the final model dimensions. Omit both axes of one mark in turn. Same camera priors, robust loss and arc projection as fit_north. The landmarks have influenced the building solution, so these holdouts are a sensitivity test only.',views=output)
    (E/'north-holdout.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    return output
def aggregate():
    seeds=json.loads((R/'assets/editions.json').read_text('utf8'))['matched']
    table={};dims={}
    for q in tab('landmarks'):
        dims[q[0]]=q[2:4]
        table.setdefault(q[0],[]).append([q[1],float(q[4]),float(q[5]),q[6],*map(float,q[7:])])
    doc=load('garden-fit')
    rows=tab('garden-landmarks')
    for e,d in zip(seeds,doc['views']):
        k=e['id'];source=d['title'].split(' ')[0]
        dims[k]=d['size_px']
        pts=[r for r in rows if r[0]==source];assert len(pts)==d['final']['n']
        assert list(d['observed'])==[q[1]for q in pts]
        for j,q in enumerate(pts):
            initial=err(d['initial_nominal']['residuals_px'][j])[0]
            table.setdefault(k,[]).append([q[1],float(q[4]),float(q[5]),q[6],initial,*map(float,[q[9],q[7],q[8],q[12],q[10],q[11]])])
    doc=load('north-fit')
    for e,v,t in zip(seeds[5:11],doc['views'],north()):
        k=e['id'];table[k]=t['points'];dims[k]=v['size_px']
    q=load('reverse-fit')
    k='snowview';dims[k]=q['size_px']
    for j,(name,(x,y))in enumerate(q['observed'].items()):
        axis=''.join(ax for ax,w in zip('xy',q['weights_px'][j])if w<5000)
        table.setdefault(k,[]).append([name,x,y,axis,err(q['previous_residuals_px'][j])[0],*err(q['residuals_px'][j]),*err(q['held_residuals_px'][j])])
    assert sum(len(t)for t in table.values())==594 and len(table)==21
    summary={}
    with (E/'all-landmarks.csv').open('w',newline='',encoding='utf-8-sig')as output:
        w=csv.writer(output)
        w.writerow(['视角','点位','参考图宽','参考图高','观测 x','观测 y','约束轴','基准偏差 px','拟合偏差 px','拟合 Δx','拟合 Δy','留出重算偏差 px','留出 Δx','留出 Δy'])
        for name,points in table.items():
            size=list(map(int,dims[name]))
            for p in points:
                assert len(p)==11 and p[3]in ('x','y','xy'),p
                for idx in [5,8]:assert abs(p[idx]-math.hypot(*p[idx+1:idx+3]))<.0041,(idx,p)
                w.writerow([name,p[0],*size,*p[1:]])
            summary[name]=dict(n=len(points),size=size,initial=stats([p[4]for p in points]),final=stats([p[5]for p in points]),
                withheld=stats([p[8]for p in points]),kind='omit-view-and-mark'if name not in [q['id']for q in seeds]else'fixed-geometry-omit-mark')
    (E/'study-index.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
    print('21 views and 594 landmark records checked.')
if __name__=='__main__':aggregate()

