# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent view of the school during the 2026 summer training.

Set the camera from one plane only, using Heqin's first twelve visible paired
window bands. Withhold the entire residence. No facade is moved. This tests
image consistency, not measured metric accuracy. No photographs are needed.
"""
from pathlib import Path
import sys,json,math
import numpy as np
from scipy.optimize import least_squares
from fit_north import built

ROOT=Path(__file__).resolve().parents[1]
ARTICLE='https://ori.hangzhou.com.cn/ornews/content/2026-08/25/content_9289254.htm'
IMAGE='https://ori.hangzhou.com.cn/ornews/images/2026-08/25/22a23f5f-8a4d-4515-8ea7-b77a97608d73.png'
SIZE=(809,607)
mx,y0,w,d,top,g,k,px,py,pw,pd,ph,rise,fx,fy,fw,fd,fh,pitch,back=built
A=math.radians(.25)   # See heqin.heqin / geom.local
C,S=math.cos(A),math.sin(A)
def south(x,y,z):
    return [mx+C*x-S*y,y0+S*x+C*y,z]
def project(p,pts):
    x,y,z,yaw,pitch_angle,roll,f=p
    yaw,pitch_angle,roll=np.deg2rad([yaw,pitch_angle,roll])
    co,si=np.cos(yaw),np.sin(yaw)
    t,u=np.cos(pitch_angle),np.sin(pitch_angle)
    rotation=np.array([[co,-si,0],[si*u,co*u,-t],[si*t,co*t,u]])
    sr,cr=np.sin(roll),np.cos(roll)
    D=((np.array(pts)-[x,y,z])@rotation.T)
    assert np.all(D[:,2]>0)
    return (D[:,:2]/D[:,2:])@np.array([[cr,sr],[-sr,cr]])*f+np.array(SIZE)*.5

def bands():
    # Endpoints along the centre of the light-coloured stone strips,
    # from west to east. The top row runs off the edge of the photo.
    pixels=[
        [(406,170,432,165),(442,163,473,157),(483,154,520,148),(533,144,576,136),(593,131,645,121)],
        [(407,108,433,100),(443,95,474,87),(485,81,522,71),(535,65,578,52),(595,45,648,28)],
        [(408,45,435,34),(444,27,475,14)]]
    marks={}
    for n,row in enumerate(pixels):
        for j,(x1,y1,x2,y2) in enumerate(row):
            for u,v,s in ((x1,y1,-1),(x2,y2,1)):
                # Geometry from heqin.south_classrooms, not a planar homography
                # fitted to the residence. x is the centre ± half the width.
                pt=south((j-2)*w*.1384+s*5.818*.5,-1.535,13.787+n*7.47)
                marks[f'band-{n+1}-{j+1}-'+('L'if s<0 else'R')]=(pt,[u,v])
    return marks

def holdout():
    # Approximate roof corners and the centres of the top faces of two
    # housings. The back corner of the stair tower has a soft edge.
    return {'parapet-SE':([fx,fy,fh],[195,138]),
        'stair-SE':([fx-fw+2.055,fy+.126,21.477],[183,126.5]),
        'stair-SW':([fx-fw-3.653,fy+.126,21.477],[173.8,131.5]),
        'stair-NE':([fx-fw+2.055,fy+4.728,21.477],[206.5,129]),
        'plant-1':([fx-fw*.5,fy+7.08,fh+1.422],[236,136]),
        'plant-2':([fx-fw*.5,fy+19.92,fh+1.422],[325,146.3])}

def fit(marks):
    P=np.array([t[0] for t in marks.values()])
    Q=np.array([t[1] for t in marks.values()])
    def loss(p):
        return np.r_[((project(p,P)-Q)/1.7).ravel(),(p[2]-1.65)/.55,p[5]/1.52]
    result=least_squares(loss,[189,144,1.6,-43,-4,0,675],
        bounds=([145,46,.5,-82,-30,-8,280],[239,181,4,10,23,8,1780]),loss='soft_l1',f_scale=1.8)
    assert result.success
    return result.x

def validation(p,rows):
    records=[]
    for key,(xyz,obs)in rows.items():
        point=project(p,[xyz])[0]
        delta=float(np.linalg.norm(point-obs))
        records.append(dict(key=key,xyz_m=np.round(xyz,4).tolist(),observed_px=obs,
            projected_px=np.round(point,3).tolist(),error_px=round(delta,3)))
    norms=[r['error_px']for r in records]
    return dict(count=len(norms),rmse_px=round(math.sqrt(np.mean(np.square(norms))),3),
        median_px=round(float(np.median(norms)),3),max_px=max(norms),points=records)

def check():
    M=bands()
    pose=fit(M)
    train=validation(pose,M)
    test=validation(pose,holdout())
    # Leave out BOTH ends of one band for each of twelve perturbations.
    trials=[]
    for j in range(12):
        subset={k:v for i,(k,v)in enumerate(M.items()) if i//2!=j}
        trials.append(validation(fit(subset),holdout())['rmse_px'])
    # Check whether the third housing could appear in the open gap.
    # Intersect its centre ray with the red-brick mass, in local coordinates.
    plant=np.array([fx-fw*.5,fy+33.42,fh+1.422])
    def local(p):
        x,y,z=p
        return np.array([C*(x-mx)+S*(y-y0),-S*(x-mx)+C*(y-y0),z])
    origin=local(pose[:3]);goal=local(plant)
    t=-origin[1]/(goal[1]-origin[1])
    hit=origin+t*(goal-origin)
    blocked=bool(0<t<1 and -w/2<hit[0]<w/2 and g<hit[2]<k)
    assert train['count']==24 and train['rmse_px']<1.5
    assert test['count']==6 and test['rmse_px']<10 and blocked
    return {'article':ARTICLE,'image':IMAGE,'published':'2026-08-25','size_px':SIZE,
            'method':'Fixed intrinsics centre, square pixels. Elevation and roll priors 1.65 ± 0.55 m and 0 ± 1.52 degrees. Twelve bands on one elevation constrain the camera. The residence never enters the fit.',
            'limits':'Date is the publication date. The pose is not unique in survey terms. People occlude the ground. This check cannot determine the presence of a shed or the number of roof housings.',
            'pose':dict(zip(('east_m','north_m','height_m','yaw_deg','pitch_deg','roll_deg','f_px'),pose.round(7).tolist())),
            'fit':train,'residence':test,'omit_one_band_range_px':[min(trials),max(trials)],
            'third_roof_unit':{'centre_px':project(pose,[plant])[0].round(2).tolist(),
                'heqin_local_hit_m':hit.round(3).tolist(),'centre_occluded':blocked}}

if __name__=='__main__':
    report=check()
    dest=ROOT/'evidence/august-sightline.json'
    raw=json.dumps(report,ensure_ascii=False,indent=1)+'\n'
    if '--verify'in sys.argv:
        stored=json.loads(dest.read_bytes())
        for key in ('fit','residence'):
            assert abs(stored[key]['rmse_px']-report[key]['rmse_px'])<.01
        assert stored['third_roof_unit']['centre_occluded']
    else:
        dest.parent.mkdir(exist_ok=True,parents=True)
        dest.write_text(raw,encoding='utf8',newline='\r\n')
    print('Heqin',report['fit']['rmse_px'],'px. Residence',report['residence']['rmse_px'],
          'px. Dropping one band',report['omit_one_band_range_px'],'px. Third centre blocked',report['third_roof_unit']['centre_occluded'])
