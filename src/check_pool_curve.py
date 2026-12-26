"""Check the height of the vaulted pool at its SOUTH END silhouette.
All inputs are 2D markup and geometry. Images are not required. Camera intrinsics are estimated with priors.
"""
from pathlib import Path
import sys, json, argparse
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from fit_north import anchors,views,built,projection,cost
root=Path(__file__).resolve().parents[1]
P0=anchors(built)
base_z=float(built[11]+built[12])
def without(key):
    # Exclude everything with a height tied to the eaves or arch,
    # keeping the visible corners on the ground.
    return key not in {'Lpr','Rpr','Lpn','Rpn','Lparc','Rparc','PC','pill'} and not key.startswith('pool')
def small(v,b):
    use=np.array([b(k)for k in v['keys']])
    return dict(v,keys=list(np.asarray(v['keys'])[use]),xy=v['xy'][use],sig=v['sig'][use])
def cam(v,pts=P0):
    a=least_squares(lambda p:cost(pts,v,p),np.zeros(9),loss='soft_l1',f_scale=2.35,max_nfev=250)
    return v['base']+v['sigma']*a.x
# New trace of the upper metal rim. Values in source-frame pixels, not resized
# comparisons. Aerial marks follow the front joint where the roof meets the face.
# One camera comes from track3.jpg. Convert this camera's projection back from
# the 900 x 506 working plane to 1470 x 827 native pixels before comparing.
READINGS=[
    (0,790,600,1,1,[63,77,91,105,119,133,145],[91,91.5,94,97,103,110,118]),
    (1,0,480,1,1,[18,43,68,93,118,143,168,193,218,243,268,293,318,343],[68,62,58,55,53,52.5,52.5,54,56,59,63,68,72,75]),
    (2,772,344,1,1,[60,80,100,120,140,160,180,200,220,240,260,280,296],[100,94,89,85,82,78,76,75,75,75,76,78,80]),
    (3,0,10,900/1470,506/827,[17,42,67,92,117,142,167,192,217,242,267,292,317],[141,136,132,129,127,126,126.5,128,130,133,137,141,145]),
    (5,1096,270,1,1,[90,115,140,165,190,215,240,265,290,315,340,365,390,415,440,465,490,515,540],[68,65,64,63.5,63.5,64,65,68,72,76,80,86,93,101,111,122,134,146,160]),
]
def rim():
    db=json.loads((root/'work/campus.json').read_bytes())
    poly=[];top=[]
    with np.load(root/'work/campus.npz') as d:
        for g in db['groups']:
            if not g['name'].startswith('游泳馆 · '):continue
            k=g['key']
            verts=d[k+'v']
            top.append(float(verts[:,2].max()))
            if not g['name'].endswith('南侧四跨深窗') or 'zinc' not in g['mats']:continue
            faces=d[k+'f'][d[k+'m']==g['mats'].index('zinc')]
            quads=verts[faces[faces[:,3]>=0]].astype(float)
            take=(quads[:,:,1].max(1)<169)&(quads[:,:,2].min(1)>10.61)&(np.ptp(quads[:,:,0],axis=1)>1.)
            if take.any():poly.extend(quads[take])
    assert len(poly)==224
    return np.array(poly),max(top)
def trace(cam,v,mesh,x,sx,sy):
    uv=projection(cam,v,mesh.reshape(-1,3)).reshape(-1,4,2)/[sx,sy]
    p=uv.reshape(-1,2);q=np.roll(uv,-1,axis=1).reshape(-1,2)
    dx=q[:,0]-p[:,0]
    u=(x[:,None]-p[:,0])/np.where(abs(dx)>1e-10,dx,np.nan)
    r=p[:,1]+(q[:,1]-p[:,1])*u
    return np.where((u>=0)&(u<=1),r,np.inf).min(axis=1)
def run():
    mesh,maximum=rim()
    # Compare two hypothetical changes with the same intent: lift the highest
    # skylight from 13.20 to ~15 m. Only the projected edge needs to be tested.
    # This is a sensitivity test, with no claim on the article's vertical datum.
    raised=mesh.copy()
    raised[:,:,2]+=15-maximum
    deeper=mesh.copy()
    dx=(mesh[:,:,0]-(built[7]-1.968))/(built[9]/2-2.073)
    deeper[:,:,2]+=(15-maximum)*np.clip(1-dx**2,0,1)
    keys=['northa','northfield','northcourt','northline',None,'swfront']
    rows=[]
    for i,x0,y0,sx,sy,x,y in READINGS:
        v=views[i]
        smallv=small(v,without)
        c=cam(smallv)
        xx,yy=np.array(x)+x0+.5,np.array(y)+y0
        models=[mesh,raised,deeper]
        vv=np.asarray([trace(c,v,m,xx,sx,sy) for m in models])
        incl=np.isfinite(vv).all(axis=0)
        n=int(incl.sum())
        assert n>=5
        diffs=vv[:,incl]-yy[incl]
        err=np.abs(diffs)
        tx=np.linspace(xx.min(),xx.max(),97)
        # Keep the axes in the native perspective image. Do not rescale
        # different x and y axes to exaggerate the differences.
        lines=np.asarray([trace(c,v,m,tx,sx,sy) for m in models])
        keep=np.isfinite(lines).all(axis=0)
        def metric(a):return np.round(a,3).tolist()
        rows.append(dict(key=keys[i],title=v['title'],source=v['src'],
               resolution=[int(round(v['w']/sx)),int(round(v['h']/sy))],
               controls=len(smallv['keys']),control_keys=smallv['keys'],
               pose_on_work_plane=c.round(7).tolist(),work_plane=[v['w'],v['h']],
               samples=len(xx),compared=n,
               observed=np.column_stack((xx,yy)).round(3).tolist(),
               in_common_span=incl.tolist(),
               trace=metric(np.vstack([tx[keep],lines[:,keep]]).T),
               evaluation=metric(np.vstack([xx[incl],yy[incl],vv[:,incl]]).T),
               median_abs_y=metric(np.median(err,axis=1)),rms_y=metric(np.sqrt((err**2).mean(1))),
               mean_signed_y=metric(diffs.mean(1))))
    assert sum(r['samples'] for r in rows)==66
    assert sum(r['compared'] for r in rows)==62
    return dict(description='Sensitivity of the south gable line to the assumed roof height. '
        'The five cameras were re-fitted using no pool heights. The adopted site geometry '
        'had previously been fitted to some of the same photographs. Not an independent survey.',
        note='Errors in native view pixels, vertical axis only. Same poses for all three tests. '
        'Points outside any projected horizontal span remain reported but do not enter error metrics. '
        'West view has only 5 other controls. Aerial joint has little contrast.',
        scenario_order=['built','uniform lift to 15 m','increase rise approaching 15 m'],
        reference='https://mqjwb.tidenews.com.cn/epaper/article/2015-08-19/3134178',
        source_unit='m',height_datum='Local model zero, no datum inferred for the 2015 report.',
        shell_m=round(float(base_z),4),front_rim_m=round(float(mesh[:,:,2].max()),4),
        skylight_m=round(maximum,4),uniform_lift_m=round(15-maximum,4),native_quads=len(mesh),
        evaluation_columns=['x','observed_y','built_y','uniform_lift_y','extra_rise_y'],
        trace_columns=['x','built_y','uniform_lift_y','extra_rise_y'],views=rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verify',action='store_true')
    p.add_argument('--output',default='evidence/pool-curve.json')
    args=p.parse_args()
    report=run()
    path=root/args.output
    path.parent.mkdir(parents=True,exist_ok=True)
    if args.verify:assert json.loads(path.read_bytes())==report,'Pool profile evidence needs to be rebuilt.'
    else:path.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf8')
    for r in report['views']:
        print(r['title'],r['compared'],'/',r['samples'],'median |dy|',r['median_abs_y'])
if __name__=='__main__':main()
