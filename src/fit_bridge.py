"""Chunyou Bridge photogrammetry. Fit the masonry, openwork balustrades and
the spacing of the raised lettering on the opposite bank from three stills and two panorama views.
The vertical datum of the water, orientation and scale come from the larger
campus model. Letter positions give approximate, distant controls. We use
relative camera and dimension priors. RMS here describes image alignment.
"""
from pathlib import Path
import json, math, numpy as np
from scipy.interpolate import splprep,splev
from scipy.optimize import least_squares
from shapely.geometry import LineString
from fit_entry import projection,pose,cam
from solar import sun_position
root=Path(__file__).resolve().parents[1]
ps=[(-91.9,122.64),(-86.69,125.23),(-81.4,126.19),(-77.7,126.19),(-72,125.79),(-65.13,124.43),(-59.9,122.1),(-55.4,119.75),(-50.92,117.06),(-46.83,113.37),(-43.6,109.1),(-41.38,103.73),(-40.83,101.53)]
txt='培养有家国情怀与人文精神，追求卓越、引领未来的时代青年'
def gallery():
    tck,u=splprep(np.array(ps).T,s=.49,k=3)
    x,y=splev(np.linspace(0,1,115),tck)
    return LineString(list(zip(x,y)))
line=gallery()
xy=np.array(line.coords)
ds=np.cumsum(np.r_[0,np.linalg.norm(np.diff(xy,axis=0),axis=1)])
indices=np.arange(len(txt))
# Reference marks at original native pixels, via unwarped crop offsets.
def recover(src,r,x0,y0,fac=1.):
    return {k:tuple(round(i,3)for i in ((x0+x*fac)*r,(y0+y*fac)*r,s))for k,(x,y,s)in src.items()}
def doubled(src):return {k:tuple(2*x for x in a)for k,a in src.items()}
v32=recover({
    'A':(260,159,1.3),'B':(420,83,1.4),'C':(653,78,1.3),'D':(845,157,1.5),
    'a':(525,152,2),'b':(691,83,3),'c':(918,80,1.6),'d':(1112,152,1.7),
    'pA':(254,417,2.4),'pB':(416,331,2.4),'pC':(647,337,2.4),'pD':(841,431,2.8),
    'L':(434,201,1.5),'R':(628,203,1.4),'l':(434,305,1.7),'r':(625,310,1.7),
    'rail':(527,140,1.4),'head':(516,455,3.1),'crown':(525,398,3),
    'waterL':(301,649,4.2),'waterR':(749,692,5),
    'lipL':(398,359,2.4),'lipR':(632,368,2.4)},2592/8192,3740,3720)
v32.update(doubled({
    'sign':(692,510,6),'bottom':(685,558,7),
    '文':(634,539,4.2),'精':(665,536,3.1),'神':(695,534,3.6),'追':(750,533,4),'求':(779,531,4),'领':(954,520,6),'未':(989,517,7),'来':(1027,513,7)}))
v29=recover({
    'A':(193,111,1.6),'B':(298,74,1.3),'C':(441,72,1.3),'D':(553,112,1.3),
    'b':(387,73,1.7),'c':(522,72,1.6),'d':(632,108,1.7),
    'pA':(194,235,2),'pB':(299,197,1.9),'pC':(438,200,1.9),'pD':(551,237,2.2),
    'L':(310,133,1.5),'R':(427,133,1.5),'l':(310,185,1.7),'r':(427,186,1.7),
    'rail':(368,103,1.3),'crown':(361,230,2.3),'head':(362,258,2.4),
    'waterL':(227,360,3.3),'waterR':(502,366,8),
    'lipL':(291,212,2.2),'lipR':(436,214,2.1)},2240/2458,352,816)
v29.update(doubled({
    'sign':(117,255,6),'bottom':(116,322,6),
    '文':(61,291,4),'精':(116,290,3),'神':(168,289,3),'追':(268,289,4),'求':(319,289,4),'卓':(367,288,4),'越':(414,288,5),
    '领':(568,287,5),'未':(617,286,4),'来':(667,286,4),'的':(717,285,4.5),'时':(766,284,6)}))
v04=recover({
    'A':(651,146,3.8),'B':(858,33,3.4),'C':(1092,42,4.2),'D':(1247,144,4.5),
    'a':(238,121,4.2),'b':(448,29,3.9),'c':(685,34,4.3),
    'pA':(645,541,6),'pB':(854,390,5),'pC':(1097,375,6),
    'pa':(234,477,5),'pb':(439,363,6),
    'L':(892,202,3),'R':(1090,198,3),'l':(893,351,4),'r':(1086,337,4),
    'rail':(993,120,3.5),'crown':(1021,467,11),'head':(1012,542,14),
    'lipL':(878,428,9),'lipR':(1125,408,9)},1.,472,800)
# Rounded upper-floor observations. The two types of classroom bay repeat.
lab32={
 'west':(175,106,3.8),'tvL':(256,311,4),'tvR':(308,344,4),
 'bwL':(368,509,7),'bwR':(573,599,5),'awL':(623,537,6),'awR':(814,599,5),
 'centreL':(863,362,4),'centreR':(1041,461,4),
 'edgeL':(1085,379,4),'edgeR':(1250,477,5),
 'flL':(366,361,5),'flR':(579,435,5),'fgL':(623,376,5),'fgR':(817,449,4),
 'hL':(1297,407,5),'hR':(1470,487,13)}
for j,(x,y,X,Y)in enumerate([(366,151,454,263),(485,167,572,274),(624,183,706,282),(735,192,815,295),(863,207,942,307),(967,216,1041,315),(1087,229,1162,324),(1183,240,1256,332),(1296,250,1365,340),(1389,260,1456,349)]):
    lab32[f't{j}L']=x,y,4.5 if j<8 else 9
    lab32[f't{j}R']=X,Y,5.0 if j<8 else 11
v32.update(recover(lab32,2592/8192,1440,1240,5150/1820))
lab29={
 'edgeR':(522,180,5),'joint':(1086,57,5),'hL':(596,109,3.4),'hR':(814,222,3.2),
 'iL':(873,159,3.2),'iR':(1067,268,4),'h2L':(595,342,5),
 'i2L':(872,366,17),'acL':(272,4,8),'acR':(390,145,7),
 'top29':(1073,55,5),'transomL':(596,52,5),'transomR':(1068,177,4.4)}
v29.update(recover(lab29,2240/2458,0,0))
vaerial=recover({'A':(425,158,2.1),'B':(366,210,2.1),'C':(315,270,2.1),'D':(243,318,2.2),
     'a':(508,253,2.3),'b':(450,301,1.9),'c':(375,363,2.1),'d':(303,416,1.9)},1.,1031,563,.25)
# The six column bases are from the western elevation of the teaching block.
vaerial.update({'col0':(652,1238,12),'col1':(746,1226,12),'col2':(854,1207,12),'col3':(962,1189,12),'col4':(1061,1168,12),'col5':(1157,1156,12),
 'gstart':(1618,207,15),'gend':(1171,1081,11),
 'logo':(1615,327,11)})
for ch,(x,y) in zip(txt,[(450,185),(450,217),(443,249),(438,281),(434,313),(428,344),(420,377),(411,410),(401,439),(389,469),(377,498),(364,528),(348,553),(339,582),(320,612),(300,640),(280,665),(260,686),(241,716),(220,741),(195,764),(174,786),(149,807),(124,829),(99,850),(73,870),(47,890)]):
    vaerial[ch]=(x+1165,y+172,5.25)
# Independent ground-level panorama, looking back through the arch at the
# west corridor and at the reverse edge of the folded roof over the tower.
vwest=recover({'A':(338,122,4),'B':(457,77,2.5),'C':(592,75,2.3),'D':(693,110,3),
   'a':(214,117,3.3),'d':(551,114,3.3),'head':(521,289,2.5),'waterL':(388,443,3),'waterR':(651,410,3)},1,905,561,.25)
vwest.update(recover({'revpeak':(935,100,4.8),'revsky':(979,96,4.7),'revarch':(1141,31,5)},1,747,111,953/1180))
for j,x in enumerate([307,389,478,565]):
    vwest.update(recover({'hi'+str(5-j):(x,332+3*j,5.),'low'+str(5-j):(x,378+2*j,5.)},1,747,111,953/1180))
from fit_entry import adopted,points
old=points(adopted)
anchorpoints={'rev'+k:(np.asarray(old[k])+np.asarray(old['left'])-np.asarray(old['arch'])+[0.,0.,.325]).tolist()for k in ('peak','sky','arch')}
for i in range(6):
    anchorpoints['hi'+str(i)]=[-35.22,80.05+i*4.84,16.056]
    anchorpoints['low'+str(i)]=[-35.22,80.05+i*4.84,13.16]
frames=[
 cam('SC32 · 碎心湖全景 · 2024-03-29',(2592,1729),[-68.,82.,1.63,19.,.5,0.,1728.,0.,415.],[4.8,3.3,.28,13.,1.02,.76,43.,267.,245.],v32),
 cam('SC29 · 淳佑桥 · 2024-03-29',(2240,1494),[-70.6,79.5,1.67,30.,.8,0.,3111.,0.,0.],[6.1,5.6,.28,14.,1.62,.8,94.,298.,187.],v29),
 cam('SC04 · 桥畔花枝',(2400,1600),[-79.,87.6,1.66,74.,.8,0.,4667.,0.,0.],[6.,6.,.45,15.,5.,1.5,317.,39.,40.],v04),
 cam('VR46186780 · 中心花园上空',(1880,1280),[-60.1,92.7,33.,-80.,-90.,0.,730.,0.,0.],[5.6,5.2,11.,12.,2.6,2.6,218.,1.,1.],vaerial),
 cam('VR46131560 · 碎心湖西岸',(1880,1280),[-76.,105.,1.78,89.,-4.,0.,580.,0.,0.],[3.2,5.,.317,14.,4.6,1.23,118.,2.,2.],vwest)]
for frame in frames:
    frame['goal']=np.array(list(frame['obs'].values()),float)[:,:2]
    frame['sig']=np.repeat(np.array(list(frame['obs'].values()),float)[:,2:],2,axis=1)
    for i,k in enumerate(frame['obs']):
        if k.startswith('col'):frame['sig'][i]=4.7
        if k in ('sign','bottom'):frame['sig'][i,0]=1.e6
        if len(k)==1 and k in txt and frame is not frames[3]:frame['sig'][i,1]*=1.36
names='east north angle pier_x end_x rail_y deck_z slope height post rise top low lintel arch_height radius ring platform near_y start interval mid first bay pair ww z5 wh z4 wd ztransom zfirst fsign galleryHeight guide_a guide_b guide_c guide_d guide_e lab_dx lab_dy'.split()
start=np.array([-60.751,97.812,-32.38,.692,2.14,.704,1.438,.488,.949,.151,.0,.496,.114,.73,.876,1.11,.207,.111,.787,5.49,1.73,4.533,4.94,6.42,2.87,2.205,20.16,2.47,15.28,1.77,16.44,4.07,17.17,1.59,0.,0.,0.,0.,0.,0.,0.])
std=np.array([.992,1.01,7.5,.164,.513,.212,.239,.16,.191,.043,.146,.164,.066,.178,.184,.268,.065,.053,.233,4.8,.19,.187,.958,.63,.397,.356,.672,.306,.821,.32,.77,.213,.72,.201,1.18,1.46,1.46,1.46,1.18,1.28,1.38])
from scipy.interpolate import CubicSpline
knots=[0,14,26,38,50,62.38]
basis=CubicSpline(knots,np.r_[np.zeros((1,5)),np.eye(5)],bc_type='natural')(ds)
t=np.gradient(xy,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
nn=t[:,[1,0]]*[-1.,1.]
def line_data(d):
    coords=xy+nn*(basis@d[34:39])[:,None]
    lengths=np.cumsum(np.r_[0,np.linalg.norm(np.diff(coords,axis=0),axis=1)])
    return coords,lengths
def point_at(d,l,s=-.106):
    coords,measure=line_data(d)
    ix=np.searchsorted(measure,l).clip(1,len(measure)-1)
    t=(coords[ix]-coords[ix-1])/(measure[ix]-measure[ix-1])[:,None]
    q=coords[ix-1]+(l-measure[ix-1])[:,None]*t
    q[:,0]-=s*t[:,1];q[:,1]+=s*t[:,0]
    return q
chosen=np.array([-59.77,105.4,-61.23,0.569,1.436,0.71,1.277,0.329,0.917,0.19,0.008,0.483,0.101,0.698,0.745,1.097,0.201,0.094,0.82,24.616,1.263,5.123,4.515,5.933,2.655,1.995,20.185,2.29,15.452,1.393,16.361,3.9,18,1.678,-0.047,-0.014,-0.117,-0.856,-0.973,6.305,2.085])
def scene(d):
    cx,cy,angle,ix,ex,w,ht,slope,cap,post,rise,top,low,lintel,h,rad,rim,slab,outer,begin,it,mid,xw,bay,gap,ww,z5,wh,z4,wd,zt,floor,wing,gh=d[:34]
    m=math.radians(angle);u,v=math.cos(m),math.sin(m)
    def p(x,y,z):return [cx+u*x-v*y,cy+v*x+u*y,z]
    ps=anchorpoints.copy()
    for k,x in zip('ABCD',[-ex,-ix,ix,ex]):
        drop=slope*max(0.,abs(x)-ix)
        for tag,y in ((k,-w),(k.lower(),w)):
            ps[tag]=p(x,y,ht+cap-drop+(rise if abs(x)>ix else 0))
            ps['p'+tag]=p(x,y,ht-drop)
    for k,x in zip('LR',[-ix+.5*post,ix-.5*post]):
        ps[k]=p(x,-w-.045,ht+top)
        ps[k.lower()]=p(x,-w-.045,ht+low)
        ps['lip'+k]=p(np.sign(x)*ix,-outer,ht-slab)
    ps['rail']=p(0,-w,ht+lintel)
    ps['head']=p(0,-outer,h+.116)
    ps['crown']=p(0,-outer,h+.116+rim)
    ps['waterL']=p(-rad,-outer,.116);ps['waterR']=p(rad,-outer,.116)
    def lab(x,z,y=0):return [-77.91+x+d[39],131.498-x*.00681+y+d[40],z]
    ps['west']=lab(0,z5+1.021)
    ps['tvL']=lab(1.97,zt);ps['tvR']=lab(3.36,zt-.659)
    for j in range(12):
        x=xw+j//2*bay+(j%2)*gap
        ps['t%dL'%j]=lab(x,z5);ps['t%dR'%j]=lab(x+ww,z5-wh)
    for i,k in enumerate(('fl','fg','centre','edge','h','i')):
        x=xw+i*bay
        tall=i in [2,3]
        ps[k+'L']=lab(x,zt if tall else z4)
        ps[k+'R']=lab(x+gap+ww,z4-wd)
        ps[k+'2L']=lab(x,z4-floor)
    for i,k in enumerate(('bw','aw')):
        x=xw+i*bay;ps[k+'L']=lab(x,z4-floor);ps[k+'R']=lab(x+gap+ww,z4-floor-wd)
    x=xw+3*bay
    ps['acL']=lab(x,zt);ps['acR']=lab(x+ww,z4-wd)
    ps['joint']=lab(xw+5*bay+gap+ww+.47,wing)
    ps['top29']=lab(xw+5*bay+gap+ww,z5-wh)
    ps['transomL']=lab(xw+4*bay,zt)
    ps['transomR']=lab(xw+5*bay+gap+ww,zt-.675)
    taglist=['gstart','logo']+list(txt)+['gend']
    q=point_at(d,np.r_[begin-6.042,begin-1.366,begin+it*indices,begin+it*26+1.92])
    ps.update(zip(taglist,np.column_stack([q,np.full(len(q),mid)])))
    ps['sign']=[*ps['神'][:2],mid+gh/2];ps['bottom']=[*ps['神'][:2],mid-gh/2]
    for k in range(6):ps['col'+str(k)]=[-35.,80.05+4.84*k,.52]
    ps['flower']=[-62.12,77.03,.15]
    ps['linkend']=[-74.03,132.08,5.33]
    return ps
def project(d,cameras):
    ps=scene(d)
    return [projection(c,f,[ps[k]for k in f['obs']])for c,f in zip(cameras,frames)]
def fit(initial=start,fixed=False,anchor=1.75):
    basis=np.array([q['base']for q in frames]);weights=np.array([q['sigma']for q in frames])
    def decode(x):
        d=initial+(0. if fixed else std*x[:len(initial)])
        return d,basis+x[-basis.size:].reshape(basis.shape)*weights
    def cost(x,robust=False):
        d,c=decode(x)
        r=project(d,c)
        result=np.concatenate([((p-f['goal'])/f['sig']).ravel() for p,f in zip(r,frames)])
        if robust:result*=np.sqrt(2./(np.sqrt(1+(result/2.55)**2)+1))
        return np.concatenate([x,result,np.diff(d[34:39],2)/.753,np.array([(d[34]-d[35])/1.16,(d[35]-d[36])/1.088,(d[37]-d[38])/.976,(d[20]*26+d[19]+1.38-line_data(d)[1][-1])/.619,(c[1,6]-3111.)/44.,(c[0,6]-1728.)/29.,(c[1,2]-1.824)/.161,(c[0,2]-1.815)/.179,(c[2,2]-1.83)/.215,(c[0,4]-.23)/.546,(c[1,4]-.116)/.68,(d[32]-17.51)/.401,(c[3,4]+90)/1.12,(c[3,3]+80.4)/2.81,(c[3,5])/.72,(c[3,6]/c[3,2]-21.77)/.596,(d[0]+60.76)/anchor,(d[1]-97.81)/2.31,(d[2]+30.)/12.,(d[21]-4.58)/.384,(d[18]-d[5]-.5*d[9]-.012)/.021,(d[28]+1.12-d[30])/.186,(d[14]+d[16]+d[17]+.116+.094-d[6])/.067])])
    sol=least_squares(cost,np.zeros(basis.size+(0 if fixed else len(initial))),max_nfev=38)
    sol=least_squares(cost,sol.x,args=(True,),max_nfev=116)
    return decode(sol.x)
def describe(d,cc):
    print(' '.join('%s:%.4f'%v for v in zip(names,d)))
    for f,p,c in zip(frames,project(d,cc),cc):
        res=p-f['goal'];res[f['sig']>900]=0
        print(np.round(c,3),'RMS',round(np.sqrt(np.mean(np.sum(res**2,1))),3))
        print(' '.join('%s:%d,%d'%(k,*np.round(r)) for k,r in zip(f['obs'],res)))
# The outlines below are sparse points digitised on the 1880 x 1280
# public 360-degree viewer. Occluded sections are explicitly interpolated.
bank_pixels=[[715,473],[725,428],[742,385],[778,355],[865,345],[904,356],[945,382],[962,426],[997,445],[1037,420],[1071,407],[1104,395],[1168,428],[1198,455],[1219,509],[1196,553],[1157,581],[1162,601],[1209,575],[1253,536],[1250,458],[1258,432],[1283,401],[1321,412],[1350,479],[1353,535],[1316,605],[1243,674],[1205,712],[1179,782],[1140,834],[1102,851],[1046,829],[1012,790],[1016,730],[1048,696],[1076,649],[1042,633],[994,661],[937,691],[862,706],[855,667],[795,590],[740,550]]
lilies_px=[[850,476],[858,428],[879,399],[908,395],[937,414],[961,444],[990,452],[1013,466],[1065,433],[1103,427],[1142,453],[1180,463],[1166,504],[1152,559],[1096,581],[1066,581],[1010,616],[959,598],[928,576],[913,525],[875,500]]
def ground(c,pixels,z=.116):
    px=np.asarray(pixels,float).reshape(-1,2)
    m=pose(*c[3:6])
    xy=(px-[940.+c[7],640.+c[8]])*[1,-1]
    rays=np.column_stack((xy,np.full(len(xy),-c[6])))@m.T
    return c[:2]+rays[:,:2]*(z-c[2])/rays[:,2:]
def brief(vals):
    r=np.linalg.norm(vals,axis=1)
    return dict(n=len(vals),median=round(float(np.median(r)),3),rms=round(float(np.mean(r*r)**.5),3),max=round(float(np.max(r)),3),residuals_px=vals.round(3).tolist())
def record():
    import csv
    from shapely.geometry import Polygon,Point
    from osmdata import ways
    from sys import argv
    geo,cp=fit()
    d,c=fit(chosen,True)
    a,b=fit(start,True)
    views=[]
    table=[['照片','标记','图宽','图高','观测 x','观测 y','约束轴','拟合 Δx','拟合 Δy','拟合残差 px','留一控制点 Δx','留一控制点 Δy','留一控制点残差 px']]
    xyz=scene(d)
    times=['2024-03-29 10:14:49','2024-03-29 10:25:50',None,None,None]
    for i,(ref,v,r,orig)in enumerate(zip(frames,c,project(d,c),project(a,b))):
        v=v.copy()
        q=ref['goal'];sigma=ref['sig'];pos=np.array([xyz[k]for k in ref['obs']])
        raw=r-q;raw[sigma>500]=0
        before=orig-q;before[sigma>500]=0
        # Vary only this camera. Do not call this test a blind trial of the geometry.
        base=np.array(ref['base']);scale=np.array(ref['sigma'])
        left=[]
        for j in range(len(q)):
            mask=np.arange(len(q))!=j
            def residual(p):
                M=projection(base+p*scale,ref,pos)
                data=((M-q)/sigma)[mask].ravel()
                data*=np.sqrt(2./(1.+np.sqrt(1.+(data/2.55)**2)))
                return np.r_[p,data]
            p=least_squares(residual,(v-base)/scale,max_nfev=55)
            diff=projection(base+p.x*scale,ref,pos)[j]-q[j]
            diff[sigma[j]>500]=0;left.append(diff)
            table.append([ref['title'].split(' ·')[0],list(ref['obs'])[j],ref['w'],ref['h'],*q[j],''.join(k for k,x in zip('xy',sigma[j]) if x<500),*raw[j].round(3),round(np.linalg.norm(raw[j]),3),*diff.round(3),round(np.linalg.norm(diff),3)])
        rep=dict(title=ref['title'],size_px=[ref['w'],ref['h']],observed=ref['obs'],weights_px=sigma.tolist(),pose=v.tolist(),
            camera_to_world=pose(*v[3:6]).tolist(),lens_mm_at_36mm=v[6]*36/ref['w'],horizontal_shift=-v[7]/ref['w'],vertical_shift=v[8]/ref['w'],
            solar=sun_position(times[i]) if times[i] else None,initial_nominal=brief(before),final=brief(raw),camera_loo=brief(np.array(left)))
        views.append(rep)
        print(rep['title'],len(q),rep['final']['median'],rep['final']['rms'],rep['camera_loo']['median'],flush=True)
    # Distinguish the mapped path including the approaches from the shorter span.
    l=ways[544747738][0];pt=Point(d[:2])
    w=ground(c[3],bank_pixels);lily=ground(c[3],lilies_px,.158)
    report=dict(description='Three photos and two rectilinear browser views of public 720yun scenes. Pixel landmarks, never reference textures. A perspective approximation is used for panorama views. The 24 mm tilt-shift image and 50 mm image allow lens shifts. Heights, drainage and the approach walks are approximate. The laboratory and curved walkway can move within model priors. Ground datum, camera intrinsics, horizontal scale, facing and lens distortion remain sources of uncertainty. Camera leave-one-out omits one measurement while holding the final geometry fixed. It tests the camera fit only. The same pictures informed model design. Initial nominal coordinates share landmark definitions with the new fit and are not an archived render.',order=names,initial_nominal=start.tolist(),fit=geo.round(6).tolist(),adopted=d.tolist(),
         views=views,marks_total=sum(len(v['observed'])for v in views),points_world={k:np.array(y).round(6).tolist()for k,y in xyz.items()},
         bank_pixels=bank_pixels,lilies_pixels=lilies_px,base_area_m2=round(float(Polygon(w).area),2),
         osm=dict(crossing_id=544747738,basin_id=544747729,path_length_m=round(l.length,3),osm_center=np.array(l.interpolate(.5,normalized=True).coords[0]).round(4).tolist(),
                  centre_distance_m=round(l.interpolate(.5,normalized=True).distance(pt),2),distance_to_line_m=round(l.distance(pt),2),
                  reason='The visible bridge is offset from the mapped footway. The five views agree more closely with each other than with the mapped water boundary. The difference is reported rather than absorbed into a fictitious geolocation precision.'),
         centre_sculpture_m=ground(c[3],[[518,668]],.15)[0].round(4).tolist())
    layout=dict(note='Generated from the public views by fit_bridge.py. Coordinates are locally estimated in metres.',order=names,adopted=chosen.tolist(),
                bank=w.round(4).tolist(),lilies=lily.round(4).tolist(),
                gallery_points=line_data(d)[0].round(6).tolist(),letter_centers={k:[round(float(t),4) for t in xyz[k]]for k in list(txt)+['logo','gstart','gend']})
    path=root/'assets/garden-layout.json'
    if '--export' in argv or not path.exists():
        path.write_text(json.dumps(layout,ensure_ascii=False,indent=1),'utf8')
    else:
        previous=json.loads(path.read_text('utf8'))
        assert np.allclose(layout['bank'],previous['bank'],atol=.01)
        assert np.allclose(layout['adopted'],previous['adopted'],atol=.002)
    with (root/'evidence/garden-landmarks.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(table)
    (root/'evidence/garden-fit.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':record()
