"""Sensitivity of the sparse camera fits to withholding views and observations.
This is an internal check only. Dimensions, priors and the observations themselves
were selected with sight of the campus imagery. Do not interpret as survey error.
"""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import fit_entry as en
import fit_pool as po
import fit_bell as be
import trackfit
import csv,json,math
root=Path(__file__).resolve().parents[1]
e=root/'evidence'
read=lambda name:json.loads((e/(name+'.json')).read_text('utf8'))
def pool_leave_out(i):
    q=po.frames.pop(i)
    try:d,_=po.fit()
    finally:po.frames.insert(i,q)
    return d
def bell_leave_out(i):
    frame=be.frames[i]
    q=frame['sig']
    frame['sig']=np.full_like(q,1.e15)
    try:d,_=be.fit()
    finally:frame['sig']=q
    return d
def calc(f,points,ring):
    ids=list(f['obs'])
    static=[k for k in ids if k in points]
    xx=np.array([points[k] for k in static])
    def project(camera):
        subset=en.projection(camera,f,xx)
        if len(static)==len(ids):return subset
        dyn=en.projection(camera,f,ring)
        allv=dict(zip(static,subset))
        allv.update(join0=dyn[np.argmin(dyn[:,0])],join1=dyn[np.argmax(dyn[:,0])])
        allv.update(edgeL=dyn[np.argmin(dyn[:,0])],edgeR=dyn[np.argmax(dyn[:,0])],near=dyn[np.argmax(dyn[:,1])],far=dyn[np.argmin(dyn[:,1])])
        return np.array([allv[k]for k in ids])
    return project
def sense(row,model,shape=None):
    proj=calc(row,*model)
    sig=row.get('scale',row.get('sig'))
    target=row['goal']
    begin=np.array(row['base'])
    scale=np.array(row['sigma'])
    delta=lambda p:proj(begin+scale*p)-target
    results=[]
    for idx in range(len(target)):
        # Re-estimate the withheld image's camera WITHOUT the point in question.
        # Use the same focal-length and tilt priors as in the full fit.
        mask=np.arange(len(target))!=idx
        def residual(p):
            extra=po.frame_cost(row,shape,begin+scale*p) if shape is not None else np.empty(0)
            return np.concatenate((p,((delta(p)/sig)[mask]).ravel(),extra))
        q=least_squares(residual,np.zeros(9),loss='soft_l1',f_scale=2.4 if 'scale'in row else 2.3,max_nfev=85)
        results.append(delta(q.x)[idx])
    err=np.array(results)
    err[sig>500]=0
    return err
def describe(arr):
    r=np.linalg.norm(arr,axis=1)
    return {k:round(float(v),3) for k,v in zip(['rms','median','p90','max'],[np.mean(r*r)**.5,np.median(r),np.percentile(r,90),r.max()])}
def perform():
    a,b=read('entry-fit'),read('pool-fit')
    stats={
      'method':'Leave one photo out of its geometry fit. Then leave-one-landmark-out for the camera fit in that photo. All other marked positions in that view may inform its camera. Pool views retain the fixed administration-wing anchors. SC12 retains the near-coping visibility constraint in the pose fit. No metric ground truth.',
      'scope':'Sensitivity only. Camera model, scene priors, point selection and manual design decisions considered all reference images. Weights of 10000 represent unconstrained axes.',
      'views':[]}
    c=read('bell-fit')
    tags=['gate','sc34','south','sc33','sc35','sc39','sc12','sc31','sc36']
    rows=[['照片','标记','校准图宽','校准图高','观测 x','观测 y','参与计算的轴','初版残差 px','新版残差 px','新版 Δx','新版 Δy','留出重算残差 px','留出重算 Δx','留出重算 Δy']]
    for i,(v,f) in enumerate(zip(a['views']+b['views']+c['views'],en.views+po.frames+be.frames)):
        if i<4:
            d=a['leave_one_view_out'][i]
            obj=(en.points(d),None)
            init=(en.points(en.original),None)
        elif i<7:
            d=pool_leave_out(i-4)
            obj=po.scene(d)
            init=po.scene(po.first)
        else:
            d=bell_leave_out(i-7)
            obj=be.coords(d)
            init=be.coords(be.start)
        h=sense(f,obj,d if i==6 else None)
        before=sense(f,init,po.first if i==6 else None)
        axes=[('x'if r[0]<500 else '')+('y'if r[1]<500 else '')for r in v['weights_px']]
        for j,(name,obs) in enumerate(v['observed'].items()):
            p=v['final']['residuals_px'][j]
            q=v['initial']['residuals_px'][j]
            rows.append([tags[i],name,*v['size_px'],*obs[:2],axes[j],round(math.hypot(*q),3),round(math.hypot(*p),3),*p,round(math.hypot(*h[j]),3),*np.round(h[j],3)])
        s=dict(key=tags[i],title=v['title'],size_px=v['size_px'],axes=axes,initial_withheld=describe(before),withheld=describe(h),
               geometry_omitting_view=np.round(d,5).tolist(),deltas_withheld=h.round(3).tolist())
        stats['views'].append(s)
        print(tags[i],len(h),s['initial_withheld']['rms'],'to',s['withheld'],flush=True)
    with (e/'landmarks.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp).writerows(rows)
    # 105 observations in the rectified track plane, for the interactive report.
    tr=trackfit
    observed=tr.local(tr.rows[:,:2],tr.a)
    d=tr.res(tr.a,False)
    model_r=120/math.pi-.30
    design=np.hypot(observed[:,0],np.maximum(abs(observed[:,1])-40.,0))-model_r-1.22*tr.rows[:,2]
    stats['track']={'fit':np.column_stack((observed,tr.rows[:,2],d,design)).round(4).tolist(),
       'fields':['E_m','N_m','line_from_infield','residual_to_fit_m','residual_to_3d_design_m'],
       'design_radius_m':round(model_r,5),'design_straight_m':80,'design_rmse_m':round(float(np.mean(design**2)**.5),4)}
    print(len(rows)-1,'landmarks. Track model rms',stats['track']['design_rmse_m'])
    (e/'sensitivity.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':perform()
