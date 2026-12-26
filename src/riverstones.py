"""Estimated offsets and proportions of three irregular pool stones.
The waterline and silhouette are evaluated on the camera planes. Values of
the clearance and the heights under water are artistic decisions.
"""
import math, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
orig=np.array([[-6.539,2.058,.729,1.105,.518,.295,-26],[4.177,4.155,1.063,.717,.654,.266,21],[-2.819,-3.607,.897,.971,.452,.301,41]])
seeds=np.array([[-6.376,1.679,.495,.884,.596,.326,-14.09],[3.687,3.894,.809,.634,.663,.266,25.13],[-2.466,-3.559,.907,.899,.423,.299,38.09]])
design=np.array([[-6.286,1.719,.421,.869,.558,.386,-6.04],[3.685,3.884,.789,.604,.671,.267,25.69],[-2.451,-3.540,.904,.880,.415,.328,40.59]])
def shape(i,u,v,t):
    if i==2:
        return (u*(1.+.038*np.sin(4*v+5*t)),v*(1.+.031*np.sin(6*u+4*t)),t*(1.-.12*np.cos(2*v))+.667*v+.181*u-.155*t*u)
    if i==0:
        q=1+.05*np.sin(6*u+5*v)*np.sin(3*u-9*t)+.018*np.cos(7*v+5*t)
        return (u*q-.113*t,v*q+.105*t,t*q+.28*v+.039*u)
    a=11*1.321
    k=1.+.128*(.51*np.sin(u*5+v*3+a)*np.sin(v*6+t*5)+.29*np.cos(t*8-a+2*u)+.32*np.sin(9*u-3*t+a)+.09*np.cos(17*t+7*u+a))
    def s(x):return np.sign(x)*np.abs(x)**.84
    return k*s(u)+t*.1,k*s(v)-.14*t,k*s(t)+.06*u-.13*v
# SC35 shown after scaling to 1760px and taking a crop beginning at (320,510).
# SC39 is scaled to 1192 px. SC12 and SC42 use the original images.
masks=[
 {0:[[361,99],[378,93],[395,93],[405,102],[371,104]],2:[[172,650],[185,604],[212,582],[232,567],[271,566],[377,585],[421,610],[446,646],[424,652],[255,664],[178,656]]},
 {0:[[617,105],[632,99],[658,88],[660,102],[645,107]],2:[[337,513],[351,501],[369,488],[380,487],[394,503],[399,513],[388,516],[342,516]]},
 {0:[[326,109],[352,102],[362,99],[375,103],[383,109],[381,111],[335,110]],1:[[421,499],[420,487],[440,473],[470,458],[497,454],[545,464],[607,475],[649,489],[465,504],[436,503]],2:[[764,550],[769,531],[781,526],[813,532],[868,546],[925,554],[932,562],[881,568],[816,565],[778,557]],3:[[553,399],[572,392],[593,382],[612,379],[652,384],[702,401],[696,403],[632,407],[573,405]]}]
def surface(i,row,dense=64):
    x,y,rx,ry,rz,z,deg=row
    a=np.linspace(0,math.tau,dense,endpoint=False)[None,:]
    h=np.linspace(-np.pi/2,np.pi/2,43)[:,None]
    u,v,t=shape(i,np.cos(a)*np.cos(h),np.sin(a)*np.cos(h),np.sin(h))
    cs,sn=np.cos(np.radians(deg)),np.sin(np.radians(deg))
    g=np.stack([x+cs*rx*u-sn*ry*v,y+sn*rx*u+cs*ry*v,z+rz*t],axis=2)
    s=g[...,2]-.398
    # Intersect each longitude segment crossing the water surface.
    m=(s[1:]>0)&(s[:-1]<=0)
    t=s[1:][m]/(s[1:][m]-s[:-1][m])
    water=g[1:][m]*(1.-t[:,None])+g[:-1][m]*t[:,None]
    return np.concatenate([g[s>=0],water])
def run():
    from reverse import well
    from fit_entry import projection
    from scipy.optimize import least_squares
    import json
    e=root/'evidence'
    cams=json.loads((e/'pool-fit.json').read_text('utf8'))['views']+[json.loads((e/'reverse-fit.json').read_text('utf8'))]
    angle=np.linspace(0,math.tau,24,endpoint=False)
    axes=np.stack([np.cos(angle),np.sin(angle)])
    scale=np.array([.78,.53,.26,.33,.177,.093,25.])
    rows=[]
    for i,mask in enumerate(masks):
        def errors(row):
            pts=well(surface(i,row))
            err=[]
            for j,points in mask.items():
                c=cams[j];w,h=c['size_px']
                uv=projection(c['pose'],dict(w=w,h=h),pts)*[1760/1300,1192/940,1080/860,1][j]
                if j==0:uv-=[320.,510.]
                err.append((uv@axes).max(0)-(np.asarray(points)@axes).max(0))
            return np.array(err)
        def loss(t):
            r=orig[i]+t*scale
            diffs=errors(r)
            penalty=np.array([3.2,8.5,6.4,9.1])[list(mask)]
            clearance=surface(i,r)[:,:2]
            return np.r_[t,(diffs/penalty[:,None]).ravel()*.47,np.maximum(0,np.abs(clearance).max(0)-7.259)/.035]
        sol=min([least_squares(loss,(q-orig[i])/scale,bounds=([-1.5,-2,-1.2,-1.9,-1.3,-1.9,-2.7],2.7),loss='soft_l1',f_scale=2.2,max_nfev=60) for q in [orig[i],seeds[i],seeds[i]+[.35,.18,.045,.051,-.08,0,0]]],key=lambda c:c.cost)
        r=orig[i]+sol.x*scale
        def stats(a):return np.sqrt(np.mean(errors(a)**2,axis=1)).round(2).tolist()
        print(i,r.round(4).tolist(),stats(orig[i]),stats(r),stats(design[i]))
        rows.append(dict(cameras=list(mask),observations=mask,original=orig[i].tolist(),fit=r.round(6).tolist(),built=design[i].tolist(),rms_before=stats(orig[i]),rms_after=stats(design[i])))
    doc=dict(method='Secondary rocks, heights partly under water. Weighted approximation in support directions, not observed dimensions. The first reference is a cropped panel at (320,510) after scaling to width 1760. SC39 width 1192. Other views use original images. Marks partially occluded by spray, stone, shadow or snow. Index order SC35, SC39, SC12, SC42.',parameters='pool offset x y, radii rx ry rz, centre z in m and heading in degrees',rocks=rows)
    (e/'pool-stones.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':run()
