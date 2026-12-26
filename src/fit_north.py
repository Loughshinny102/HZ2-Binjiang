"""Triangulate the massing of the north block, indoor pool and teachers' residence.
Coordinates in metres. The controls are manual readings on 5 publicly viewable VR perspectives
and one contractor's field photograph. The separate 105-mark track fit gives ground priors.
Camera images and source panorama pixels are not embedded here. Photogrammetric fit only.
"""
import numpy as np, json, math, sys, csv
from pathlib import Path
from scipy.optimize import least_squares
from fit_entry import projection,pose
from early_baskets import controls as historic_baskets, SEAM, MID_Y
root=Path(__file__).resolve().parents[1]
order='tower_X south_Y width depth high_cornice base_cornice brick_top pool_X pool_Y pool_width pool_length pool_eaves pool_rise teachers_E teachers_S teachers_width teachers_length teachers_height entrance_pitch entrance_return'.split()
base=np.asarray([147.65,200.,56.75,25.68,46.93,8.89,38.45,80.01,167.93,33.23,60.94,9.9,2.6,109.28,178.1,11.66,43.1,18.9,7.56,2.13])
sig=np.asarray([2.76,1.23,2.21,1.53,2.26,.72,1.51,1.442,1.078,1.211,1.626,.88,.653,1.21,1.91,.82,1.379,1.47,.842,1.12])
def anchors(params):
    mx,y0,w,d,top,g,k,px,py,pw,pd,ph,c,fx,fy,fw,fd,fh,pitch,back=params
    p={}
    def add(key,x,y,z):p[key]=[x,y,z]
    def building(key,x,y,z):
        rot=math.radians(.25)
        add(key,mx+x*math.cos(rot)-y*math.sin(rot),y0+x*math.sin(rot)+y*math.cos(rot),z)
    for key,s in [('L',-1.),('R',1.)]:
        building(key+'top',s*(w/2+.723),-.734,top)
        building(key+'brick',s*(w/2+.31),-.412,k)
        building(key+'red',s*w/2,-.315,g+.34)
        building(key+'rim',s*(w/2+.42),-2.025,g+.34)
        building(key+'foot',s*(w/2+.21),-.43,.32)
        building(key+'rear',s*w/2,d,top-.25)
        building(key+'rearM',s*w/2,d,k)
        building(key+'rearB',s*w/2,d,.21)
        building(key+'upper',s*24.96,-.39,42.908)
        building(key+'side',s*24.621,-.17,g+1.85)
        building(key+'outer',s*(pitch*1.5),-back,g-.966)
        building(key+'outbot',s*(pitch*1.5),-back,.583)
        building(key+'inner',s*(pitch*.5),-back+.491,g-1.08)
        building(key+'inbot',s*(pitch*.5),-back+.491,.583)
        building(key+'pot',s*4.742,-back-.837,.982)
        building(key+'step',s*13.22,-back-1.842,.2423333333)
        building(key+'return',s*(pitch*1.5+1.175),-back-.467,g+1.046)
        for j in range(4):
            building(key+'line'+str(j),s*(2*w*.1384+2.909),-1.535,13.787+7.47*j)
        for j in range(3):
            building(key+'band'+str(j),s*w*.346,-1.1585,17.144+7.47*j)
        for j in range(5):
            building(key+'bay'+str(j),(j-2)*w*.1384,-1.267,10.425)
        add(key+'pg',px+s*pw/2,py,.14)
        add(key+'pr',px+s*pw/2,py,ph)
        add(key+'parc',px-1.968+s*(pw*.5-2.073),py+.446,ph+.553)
        add(key+'pn',px+s*pw/2,py+pd,ph)
        add(key+'pback',px+s*pw/2,py+pd,.19)
        xx=fx if s>0 else fx-fw
        add(key+'tg',xx,fy,.23);add(key+'tr',xx,fy,fh);add(key+'tn',xx,fy+fd,fh)
        add(key+'tf',xx,fy+fd,.23)
    add('PC',px-1.968,py+.446,ph+c)
    p['arc']=[[px-1.968+(pw*.5-2.073)*t,py+.446,ph+.553+(c-.553)*(1-t*t)]for t in np.linspace(-1.,1.,91)]
    add('pill',px-pw*.435,py-.084,ph-2.013)
    add('teach',fx-fw+4.33,fy-.331,fh-4.609)
    add('stair',fx-fw-1.163,fy+.226,fh+2.713)
    for i in range(5):
        add('pool'+str(i),px+pw*(i-2)*.133,py-.03,ph-1.962)
    # Independently registered ground controls by the 400 m field and the yellow cross.
    add('T8',120.41,175.40,.162);add('T0',130.103,175.35,.162)
    # The near transverse line and four lane edges are visible in track3.jpg.
    # Use the actual painted intersections of field() in sports.py, in metres.
    aa=math.radians(.30)
    for i in (0,2,5,7):
        x=-(120./math.pi-.30+1.22*i)
        y=-40.
        add('S'+str(i),168.72+x*math.cos(aa)-y*math.sin(aa),
            102.48+x*math.sin(aa)+y*math.cos(aa),.153)
    add('yardNW',125.04,194.09,.06);add('yardNE',154.436,193.83,.06)
    add('yardSW',125.047,185.62,.06);add('yardSE',154.381,185.54,.06)
    add('ballNW',67.54,155.6,.16);add('ballNE',104.81,155.63,.16)
    # Same vertices and floor marks as the comparison-only historical scene.
    p.update(historic_baskets())
    return p
views=[]
def add(title,src,dim,camera,sigma,crop,marks,default=2.7):
    x,y,zoom=crop
    pts={key:[v[0]/zoom+x,v[1]/zoom+y,(v[2] if len(v)==3 else default)/zoom]for key,v in marks.items()}
    views.append(dict(title=title,src=src,w=dim[0],h=dim[1],base=camera+[0.,0.],sigma=sigma+[2.11,2.11],obs=pts))
vr='https://www.720yun.com/t/dfvksyqms2y?scene_id='
# a) Northern view of the drone panorama, measured on the right part of the frame.
add('操场航拍 · 向西北',vr+'93050370',(1880,1280),
    [169.,123.,26.43,-36.,-12.23,.0,554.],[8.,22.,9.,20.,17.,1.21,54.],(780,413,1.),{
 'Ltop':[402,99],'Rtop':[1077,53],'Lbrick':[400,154],'Rbrick':[1044,157],
 'Lred':[391,321],'Rred':[978,462],'Lrim':[386,322],'Rrim':[996,467,5.],
 'Lfoot':[388,369,7.],'Rfoot':[955,557,6.],
 'Lupper':[425,124],'Rupper':[991,101],
 'Lside':[414,310,4.],'Rside':[910,426,4.],
 'Lband0':[450,288],'Lband1':[453,243],'Lband2':[458,197],
 'Rband0':[844,357],'Rband1':[853,287],'Rband2':[865,217],
 'Louter':[494,360],'Router':[716,420],'Loutbot':[489,410],'Routbot':[708,483],
 'Linner':[556,382],'Rinner':[630,400],'Linbot':[551,431],'Rinbot':[626,459],
 'Lpot':[544,432],'Rpot':[622,459],
 'Lreturn':[484,349],'Rreturn':[738,414],
 'Lpg':[68,336,8.],'Rpg':[172,377],'Lpr':[66,285],'Rpr':[172,326],
 'PC':[105,288,8.],
 'Rtg':[253,380],'Rtr':[253,272],'Rtn':[386,242],'Rtf':[385,325,5.],
 'T8':[302,423,4.],'T0':[362,454,5.],'ballNW':[25,354,5.],'ballNE':[146,418,3.],
 'yardNW':[413,393,9.],'yardSE':[616,499,6.],'yardNE':[635,475,6.]})
# b) View near the pitch, long view facing north.
add('草坪 · 鹤琴书院',vr+'92896426',(1880,1280),
    [153.,100.,1.91,-3.2,5.1,.0,554.],[11.,28.,.46,10.,9.,.66,28.],(0,348,1.),{
 'Ltop':[665,21],'Rtop':[1000,26],'Lbrick':[666,72],'Rbrick':[999,77],
 'Lred':[666,239],'Rred':[997,241],'Lrim':[663,241,4.],'Rrim':[1000,242],
 'Lfoot':[669,297,6.],'Rfoot':[996,297],
 'Lupper':[688,46],'Rupper':[979,53],
 'Lside':[689,229],'Rside':[975,230],
 'Lband0':[721,196],'Lband1':[721,156],'Lband2':[721,112],
 'Rband0':[945,197],'Rband1':[945,158],'Rband2':[945,115],
 'Louter':[760,249],'Router':[904,249],'Loutbot':[760,296],'Routbot':[904,296],
 'Linner':[807,254],'Rinner':[856,255],'Linbot':[807,296],'Rinbot':[856,296],
 'Lreturn':[754,241],'Rreturn':[912,242],
 'Rpr':[329,211],'Rpg':[330,306,8.],'PC':[162,186,7.],
 'teach':[444,192],'Rtr':[486,157],'Rtg':[486,296],'Rtn':[654,211],'Rtf':[654,287,5.],
 'Ltr':[407,157],'pool1':[123,229],'pool2':[169,229],'pool3':[215,229],'pool4':[261,229]})
# c) Far touchline and foreground of the former open basketball courts.
# The panorama looks along the east sideline of the full court. Its bottom
# edge lies beyond the halfway line. The tight local priors are conditional
# on that painted layout, and give no absolute survey precision.
add('篮球场 · 北望',vr+'92900723',(1880,1280),
    [SEAM+.010,MID_Y-.20,1.50,-9.,-9.,-.7,587.],[.008,.105,.24,3.,3.,.721,38.],(568,60,1.),{
 'Ltop':[733,119],'Rtop':[1260,55],'Lbrick':[729,187],'Rbrick':[1245,144],
 'Lrear':[659,217],'LrearM':[659,263],
 'Lred':[711,406],'Lrim':[704,414,5.],'Lfoot':[703,478,4.],
 'Lupper':[759,153],'Rupper':[1211,110],
 'Lside':[735,397,6.],
 'Lband0':[786,349],'Lband1':[792,300],'Lband2':[799,237],
 'Rband0':[1119,332,5.],'Rband1':[1138,273],'Rband2':[1144,207],
 'Lpr':[247,393],'PC':[410,359],
 'Rtr':[663,307],'Rtg':[661,482,5.],'Ltr':[572,313],'teach':[613,355],
 'pool0':[334,410],'pool1':[373,407],'pool2':[419,406],'pool3':[465,404],
 'basket':[605,447,6.],'basketW':[360,455,6.],
 # The three near foot plates, three rims, end of the long white sideline,
 # both corners at the practice free-throw line, and the full-court key.
 'baseW':[196.5,523.,3.6],'baseM':[528.3,518.,3.6],'baseE':[929.5,515.6,3.6],
 'ringW':[132.,404.5,4.4],'ringM':[549.2,384.2,4.4],'ringE':[1081.4,363.7,4.4],
 'edgeN':[454.5,524.,1.9],'keyA':[469.8,556.9,2.],'keyB':[718.,556.9,2.],
 'keyW0':[-101.,557.8,3.2]})
# d) Track contractor photograph no. 4, 900 px review width.
add('施工方 · 直道望北','https://www.hzhaige.com/index.php?c=show&id=90',(900,506),
    [133.,22.,4.5,.0,-9.,.0,821.],[6.,23.,2.77,8.,7.,.91,237.],(0,0,1.),{
 # Keep every original landmark and add four near-field control points.
 'S0':[361.0,421.8],'S2':[266.6,422.1],'S5':[121.8,422.7],'S7':[24.4,423.1],
 'Lred':[359,107],'Rred':[615,107],'Lrim':[354,108],'Rrim':[618,108],
 'Lfoot':[360,154,4.],'Rfoot':[613,154],
 'Lband0':[401,73],'Lband1':[403,38],'Lband2':[403,2],
 'Rband0':[579,72],'Rband1':[579,37],'Rband2':[580,1],
 'Lside':[377,98],'Rside':[598,98],
 'Louter':[435,117],'Router':[544,117],'Loutbot':[433,154],'Routbot':[543,154],
 'Linner':[470,117],'Rinner':[508,117],'Linbot':[469,154],'Rinbot':[508,154],
 'Rpr':[208,99],'Rpg':[210,158,5.],'PC':[89,84,3.],
 'Rtr':[277,56],'Rtg':[280,156,6.],'Rtn':[309,76],'Ltr':[213,56],
 'teach':[249,81],'T8':[347,160,4.],'T0':[401,160,4.]},1.69)
# e) Building entrance near the base of the north tower.
add('鹤琴书院 · 南门厅',vr+'92896428',(1040,708),
    [147.6,187.15,2.034,0.,.0,.0,308.],[2.11,2.06,.32,7.,5.,.334,18.],(0,0,1.),{
 'Louter':[163,130,6.],'Router':[934,111,6.],'Loutbot':[163,376,6.],'Routbot':[933,377,6.],
 'Linner':[411,144,4.],'Rinner':[649,138,4.],'Linbot':[412,377,4.],'Rinbot':[650,377,4.],
 'Lpot':[354,369,11.],'Rpot':[697,368,11.],
 'Lreturn':[106,57,8.],'Rreturn':[1011,19,8.]},4.)
# f) Trees and the recessed pool glazing, looking diagonally from the south-west corner.
add('游泳馆 · 西南角',vr+'46373559',(1880,1280),
    [56.4,160.,2.057,22.,6.,.0,554.],[2.77,3.66,.35,17.,9.3,.674,48.],(908,264,1.),{
 'Lpg':[267,397,6.],'Lpr':[268,84,4.],'PC':[418,74,7.],'Rparc':[738,183,7.],
 'pill':[321,147,6.],'Lbrick':[492,54,6.],'Rbrick':[740,108,5.],'Rtop':[742,66],
 'Ltop':[492,-21,5.],'pool1':[526,196,5.],'pool2':[600,211,5.],'pool3':[668,219,7.]})
for v in views:
    v['keys']=list(v['obs']);v['xy']=np.asarray([m[:2]for m in v['obs'].values()])
    v['sig']=np.asarray([m[2]for m in v['obs'].values()])[:,None]
    v['base']=np.asarray(v['base']);v['sigma']=np.asarray(v['sigma'])
def observations(d,v,pose9):
    a=projection(pose9,v,np.array([d[k]for k in v['keys']]))
    if 'PC' in v['keys']:
        curve=projection(pose9,v,np.asarray(d['arc']))
        # Extremum of the projected arch. Use smooth parabolic interpolation.
        j=curve[:,1].argmin();q=curve[j]
        if j and j<len(curve)-1:
            lo,hi=curve[j-1],curve[j+1]
            dx=.5*(lo[1]-hi[1])/(lo[1]+hi[1]-2*q[1])
            q=q+.5*dx*(hi-lo)+.5*dx*dx*(lo+hi-2*q)
        a[v['keys'].index('PC')]=q
    return a
def cost(d,v,param):
    cam=v['base']+param*v['sigma']
    return np.r_[((observations(d,v,cam)-v['xy'])/v['sig']).ravel(),param]
def raws(b):
    pts=anchors(b)
    return np.hstack([least_squares(lambda q:cost(pts,v,q),np.zeros(9),loss='soft_l1',f_scale=2.35,max_nfev=250).x for v in views])
def fit():
    init=raws(base)
    def residual(p):
        d=anchors(base+sig*p[:len(base)])
        c=base+sig*p[:len(base)]
        return np.concatenate([p[:len(base)]*1.73,np.array([(c[13]-c[15]-c[7]-c[9]/2.-.21)*2.2,(c[4]-c[6]-7.86)*2.1])]+[cost(d,v,param) for v,param in zip(views,p[len(base):].reshape(-1,9))])
    params=least_squares(residual,np.r_[np.zeros(len(base)),init],loss='soft_l1',f_scale=2.22,ftol=1e-10,max_nfev=120)
    adopt=base+sig*params.x[:len(base)]
    cams=[v['base']+v['sigma']*p for v,p in zip(views,params.x[len(base):].reshape(-1,9))]
    return adopt,cams
def stats(pp,cameras,limit=7):
    d=anchors(pp)
    print(dict(zip(order,pp.round(3).tolist())))
    for v,c in zip(views,cameras):
        er=observations(d,v,c)-v['xy'];norm=np.linalg.norm(er,axis=-1)
        print(v['title'],c.round(2).tolist(),len(norm),'median',round(float(np.median(norm)),2),'rmse',round(float(np.mean(norm**2)**.5),2))
        print(' '.join(key+' '+str(list(map(round,r)))for key,r,n in zip(v['keys'],er,norm)if n>limit))
# The setting-out keeps the roof line, shared wall and two connected entrances
# compatible with the street and adjoining floor plates. Values in metres.
built=np.asarray([148.41,199.588,56.22,26.44,47.01,9.44,39.,80.13,168.32,34.17,60.97,10.22,2.794,106.75,178.2,9.5,43.08,18.65,7.939,3.105])
def evaluate(p):
    return [v['base']+v['sigma']*q for v,q in zip(views,raws(p).reshape(-1,9))]
def export():
    result,unrestricted=fit()
    stats(result,unrestricted,18)
    after=evaluate(built)
    pts=anchors(built)
    rows=[]
    document={'site':'North precinct','order':order,'nominal':base.tolist(),'joint_fit':result.tolist(),'adopted':built.tolist(),'note':'The court and athletics shots predate the membrane and the new grandstand. The present-day model shows both additions. The historical comparisons hide them, including the contractor straightaway. The straightaway has 36 controls including four near finish-line intersections. The basketball panorama has 40 controls including ten on the earlier outdoor layout. Local sideline priors are relative to the estimated court paint, not survey tolerances. Residuals compare sparse measurements to nominal geometric features in the fitted projections, not as-built tolerances. The camera from each furnished view is fitted independently at the adopted dimensions. No original images.','views':rows}
    for i,(v,a,b) in enumerate(zip(views,evaluate(base),after)):
        uv=observations(pts,v,b)
        before=observations(anchors(base),v,a)
        D=lambda p:np.linalg.norm(p-v['xy'],axis=1)
        norm=D(uv)
        res={'title':v['title'],'source':v['src'],'size_px':[v['w'],v['h']],'pose':b.tolist(),'camera_to_world':pose(*b[3:6]).tolist(),'lens_mm_at_36mm':b[6]*36./v['w'],'horizontal_shift':-b[7]/v['w'],'vertical_shift':b[8]/v['w'],'rmse':float(np.mean(norm**2)**.5),'median':float(np.median(norm)),'baseline_median':float(np.median(D(before))),'max':float(max(norm)),'marks':[]}
        for name,xy,proj in zip(v['keys'],v['xy'],uv):
            res['marks'].append([name,*xy.round(3).tolist(),*proj.round(3).tolist()])
        rows.append(res)
    document['observations']=sum(len(r['marks'])for r in rows)
    folder=root/'evidence'
    (folder/'north-fit.json').write_text(json.dumps(document,ensure_ascii=False,indent=1),'utf8')
    with (folder/'north-landmarks.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['视角','宽','高','参考点','图像 x','图像 y','投影 x','投影 y','距离 px'])
        for r in rows:
            print(r['title'],*[round(r[k],2)for k in ['baseline_median','median','rmse','max']])
            for k,x,y,u,v in r['marks']:w.writerow([r['title'],*r['size_px'],k,x,y,u,v,round(math.hypot(u-x,v-y),3)])
if __name__=='__main__':export()
