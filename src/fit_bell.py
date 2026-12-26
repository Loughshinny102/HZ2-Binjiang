"""Two-view study of the bronze bell and the stepped library wings.
The 17 mm TS-E frames have different principal points and probably different crops.
Use only clearly visible dimensions for scaling the ring. Other observations
constrain the projected extents of the adjoining walls.
"""
from fit_entry import cam,projection,pose
from pathlib import Path
import numpy as np, math, json
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[1]
frames=[
 cam('SC31 · 赤子之钟 · 2024-03-29',(1056,704),[32.61,122.08,2.07,-90.,0.,0.,499.,0.,120.],[2.,.7,.55,2.4,.4,.46,14.,21.,78.],{
 'a':(448,344,2),'b':(615,344,2),'c':(449,585,3),'d':(615,586,3),
 'min':(490,500,2),'max':(571,500,2),'cap':(532,402,3),'bar':(531,365,2),
 'edgeL':(254,621,4),'edgeR':(820,622,4),'near':(531,681,4),'far':(531,548,3),
 'classL':(410,343,7),'classR':(568,343,7),'stair':(536,512,7),
 'head':(581,298,7),'wing':(625,300,7),'tag':(611,322,6),
 'round':(706,188,13),'east':(820,188,6),'plinth':(628,473,8),
 'l':(713,301,5),'r':(772,241,5),'s':(900,241,5),'p':(955,209,7),
 'wall':(849,298,8),'easel':(788,452,12),
 'curve':(625,229,8),'base':(630,476,9),'edge':(471,515,8)}),
 cam('SC36 · 赤子广场 · 2021-12-01',(1056,675),[39.1,122.10,1.77,-90.,0.,0.,499.,0.,191.],[3.5,.85,.55,2.4,.4,.46,27.,21.,97.],{
 'a':(482,469,2),'b':(580,469,2),'c':(482,609,2),'d':(581,609,2),
 'min':(507,559,2),'max':(555,559,2),'cap':(531,503,3),'bar':(531,478,2),
 'edgeL':(382,619,4),'edgeR':(689,621,4),'near':(533,632,4),'far':(533,600,4),
 'classL':(418,417,6),'classR':(574,417,5),'stair':(531,576,5),
 'head':(579,374,7),'wing':(614,374,9),'tag':(609,396,8),
 'round':(677,290,11),'east':(787,290,5),'plinth':(617,544,7),
 'l':(688,387,5),'r':(733,345,5),'s':(844,345,5),'p':(881,319,7),
 'wall':(807,396,7),'easel':(718,524,10),
 'curve':(615,326,8),'base':(617,545,9),'edge':(448,579,8),'number':(712,324,10)})]
for v in frames:
    m=np.array(list(v['obs'].values()),float)
    v['goal']=m[:,:2];v['sig']=np.repeat(m[:,2:],2,axis=1)
    for j,k in enumerate(v['obs']):
        if k in ('stair','head','wing','plinth','near','far','bar','cap','round'):
            v['sig'][j,0]=10000.
        if k=='edge':v['sig'][j,0]=5000.
        if k=='base':v['sig'][j,1]=5000.
        if k in ('edgeL','edgeR','easel','tag','flower','walk'):v['sig'][j,1]=10000.
names='centerX centerY scale platform elevation rearY cornice high_X high_y high_Y high_z high_R mid_X mid_x mid_y mid_Y mid_z front_X front_y front_z easelX easelY'.split()
start=np.array([22.61,122.09,1.,4.93,.301,114.12,17.61,16.29,131.84,144.14,17.56,6.15,13.22,5.28,129.66,140.45,10.93,15.02,132.35,9.20,20.79,129.97])
std=np.array([2.4,1.61,.122,.45,.034,1.338,.75,3.67,2.6,3.2,2.7,2.15,2.6,2.3,2.94,2.97,1.74,3.74,3.77,3.19,2.,2.])
def coords(d):
    X,Y,scale,r,z,rearY,corn,U,L,R,H,A,m,n,l,q,t,u,j,w,ex,ey=d
    def bell(a,h):return [X,Y+a*scale,z+(h-.301)*scale]
    p=dict(a=bell(-1.63,5.005),b=bell(1.63,5.005),c=[X+.427,Y-1.63*scale,z],d=[X+.427,Y+1.63*scale,z],
           min=bell(-.824,1.819),max=bell(.824,1.819),cap=bell(0,3.827),bar=bell(0,4.526),
           classL=[-17.91,rearY,corn],classR=[-17.91,128.02,corn],stair=[3.67,122.5,.16],
           head=[-17.63,129.04,20.14],wing=[-15.49,132.42,19.61],tag=[-15.81,130.63,17.9],
           round=[U,L+A,H],east=[U,R,H],plinth=[U-A,L,1.14],curve=[U-A,L,H],base=[U-A,L,1.14],edge=[3.2,126.7,.19],
           l=[n,l,t],r=[m,l,t],s=[m,q,t],p=[u,j,w],wall=[m,l+4.018,t-2.841],easel=[ex,ey,2.12],
           flower=[26.26,126.95,.77],walk=[26.26,117.32,.192],number=[U-.36,L+A-.69,H-1.93])
    a=np.linspace(0,math.tau,181)
    return p,np.stack((X+r*np.cos(a),Y+r*np.sin(a),z+0*a),axis=-1)
def project(d,cc):
    pts,circle=coords(d)
    out=[]
    for v,c in zip(frames,cc):
        u=projection(c,v,circle)
        q={k:u[f(u[:,j])] for k,f,j in [('edgeL',np.argmin,0),('edgeR',np.argmax,0),('near',np.argmax,1),('far',np.argmin,1)]}
        ks=[k for k in v['obs'] if k in pts]
        q.update(dict(zip(ks,projection(c,v,[pts[k]for k in ks]))))
        out.append(np.array([q[k]for k in v['obs']]))
    return out
def fit(base=start,fixed=False):
    basis=np.array([v['base']for v in frames]);sig=np.array([v['sigma']for v in frames])
    basis[:,0]=[38.6,46.8];sig[:,0]=[5.58,6.4]
    prior=np.array([28.81,122.39,.937,4.63,.284,112.74,17.26,8.01,133.91,140.68,18.69,5.94,14.31,5.81,135.01,141.09,12.69,17.61,141.63,14.41,21.66,130.13])
    spread=np.array([4.8,1.18,.103,.422,.035,.51,.794,1.39,1.14,2.21,1.473,1.36,1.81,1.38,1.04,1.61,1.86,1.01,1.13,1.36,1.82,.95])
    def decode(x):
        d=base if fixed else prior+spread*x[:len(std)]
        return d,basis+x[-basis.size:].reshape(basis.shape)*sig
    def cost(x):
        d,c=decode(x)
        p=project(d,c)
        diff=[x]+[((t-v['goal'])/v['sig']).ravel() for t,v in zip(p,frames)]
        diff.append(np.array([max(0,d[7]-d[12]+2.7),max(0,d[8]+d[11]+2.9-d[9]),max(0,d[8]-d[14]+.2),max(0,d[12]+.4-d[17]),max(0,d[15]-d[18]+.1),max(0,d[19]-.51-d[10]),max(0,2.36-d[11]),max(0,d[7]-8.83),max(0,4.76-d[7]),max(0,1.07-d[7]+d[11])*3,max(0,132.73-d[8])*2.38,max(0,d[7]-d[13]-2.63)])*1.3)
        return np.concatenate(diff)
    sol=least_squares(cost,np.zeros(basis.size+(0 if fixed else len(std))),loss='soft_l1',f_scale=2.9,max_nfev=190)
    return decode(sol.x)
def describe(d,cc):
    print(' '.join('%s:%.2f'%v for v in zip(names,d)))
    for f,p,c in zip(frames,project(d,cc),cc):
        res=p-f['goal'];res[f['sig']>900]=0
        print(np.round(c,3),'RMS',round(np.sqrt(np.mean(np.sum(res**2,1))),3))
        print(' '.join('%s:%d,%d'%(k,*np.round(r)) for k,r in zip(f['obs'],res)))
chosen=np.array([28.09,122.916,.903,4.45,.291,112.65,17.18,6.506,131.914,141.27,19.58,5.196,13.26,5.36,134.98,141.15,13.274,16.38,141.05,13.407,22.79,130.21])
def record():
    from solar import TIMES,sun_position
    initial,old=fit(start,True)
    free,f=fit()
    d,c=fit(chosen,True)
    report={'order':names,'unit':'metres except module scale','initial':initial.tolist(),'free_estimate':free.round(5).tolist(),'adopted':chosen.tolist(),
       'description':'Two TS-E 17 mm images taken over two years apart. Tower and masonry extents are approximate anchors. Compare the bell cradle, plinth, stepped wings and upper levels. Near or far ellipse extrema contribute one coordinate only. The other image was consulted when identifying points. This is an internal fit, not an independent survey.','views':[]}
    for i,(q,b,view,u) in enumerate(zip(frames,c,project(d,c),project(initial,old))):
        def residual(p):
            r=p-q['goal']
            r[q['sig']>500]=0.
            t=np.linalg.norm(r,axis=1)
            return dict(n=len(r),rms=round(float(np.sqrt(np.mean(t*t))),3),median=round(float(np.median(t)),3),max=round(float(t.max()),3),residuals_px=r.round(2).tolist())
        rep=dict(title=q['title'],size_px=[q['w'],q['h']],observed=q['obs'],weights_px=q['sig'].tolist(),pose=b.tolist(),solar=sun_position(TIMES[i+7]),camera_to_world=pose(*b[3:6]).tolist(),
                 lens_mm_at_36mm=b[6]*36/q['w'],horizontal_shift=-b[7]/q['w'],vertical_shift=b[8]/q['w'],initial=residual(u),final=residual(view))
        print(q['title'],rep['initial']['rms'],'->',rep['final']['rms'],'Median',rep['final']['median'])
        report['views'].append(rep)
    (root/'evidence/bell-fit.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':record()
