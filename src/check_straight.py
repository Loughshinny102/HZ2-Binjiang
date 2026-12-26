"""Check a fitted northline camera against 12 measurements outside the fit.
Usage: python -B src/check_straight.py [--output evidence/straight-check.json]
Uses the lens, object matrix and sensor shifts consumed by season.align.
No original image, optimizer, Blender or additional data files are needed.
"""
from pathlib import Path
import argparse
import json
import math
import numpy as np

# Contractor image no. 4 (track3.jpg), measured at 900 by 506 pixels.
# These readouts must stay out of fit_north.views[3]. The four fitted near
# intersections S0, S2, S5 and S7 do not occur in the independent row below.
MID_Y=326.
MID_X=np.array([377.,345.,312.,280.,247.,214.,181.,147.])
NEAR_IDX=[1,3,4,6]
NEAR_XY=np.array([(314.,421.9),(218.9,422.4),(170.4,422.5),(73.,422.8)])

def lane_edges(y):
    """sports.field: western straight, counting outwards from the grass."""
    a=math.radians(.30)
    x=-(120./math.pi-.30+np.arange(len(MID_X))*1.22)
    return np.column_stack((168.72+x*math.cos(a)-y*math.sin(a),
                            102.48+x*math.sin(a)+y*math.cos(a),
                            np.full(len(x),.153)))

def project(camera,xyz):
    w,h=camera['size_px']
    matrix=np.asarray(camera['camera_to_world'])
    x,y,z=((xyz-camera['pose'][:3])@matrix).T
    if np.any(z>=0.):raise ValueError('Track lies behind the camera')
    focal=w*camera['lens_mm_at_36mm']/36.
    return np.column_stack((w*(.5-camera['horizontal_shift'])-focal*x/z,
                            h*.5+w*camera['vertical_shift']+focal*y/z))

def check(camera):
    if camera['size_px']!=[900,506]:
        raise ValueError('Expected the 900 x 506 contractor view')
    keys={pt[0] for pt in camera['marks']}
    if not {'S0','S2','S5','S7'}<=keys:
        raise ValueError('Missing near-field controls in north-fit.json')
    used=np.asarray([pt[1:3] for pt in camera['marks']])
    independent=np.vstack((np.column_stack((MID_X,np.full(len(MID_X),MID_Y))),NEAR_XY))
    if (any('S'+str(i) in keys for i in NEAR_IDX)
            or np.linalg.norm(independent[:,None]-used,axis=2).min()<2.):
        raise ValueError('A check observation has been used as a control')
    bottom=project(camera,lane_edges(-40.))
    top=project(camera,lane_edges(73.24))
    t=(MID_Y-bottom[:,1])/(top[:,1]-bottom[:,1])
    if not np.all((t>0.)&(t<1.)):raise ValueError('Middle scanline is outside the painted straight')
    pred=bottom[:,0]+t*(top[:,0]-bottom[:,0])
    mid=pred-MID_X
    near=bottom[NEAR_IDX]-NEAR_XY
    mid_rms=float(np.sqrt(np.mean(mid**2)))
    near_rms=float(np.sqrt(np.mean(np.sum(near**2,axis=1))))
    return {
        'view':'northline','source':camera['source'],'size_px':camera['size_px'],
        'source_sha256':'f169fb3272e1001fa5c59022fdd7dfd8e2bab7956fb1f9c047d566071de0efa5',
        'method':'12 image measurements excluded from camera fitting. Same photograph and marked ground plane. Pixel differences assess projection consistency, not survey accuracy.',
        'controls_in_fit':len(camera['marks']),
        'mid':{'n':len(mid),'row_px':MID_Y,'edge_indices':list(range(len(mid))),
               'observed_x_px':MID_X.tolist(),'projected_x_px':pred.round(3).tolist(),
               'dx_px':mid.round(3).tolist(),'rms_x_px':round(mid_rms,3)},
        'start':{'n':len(near),'edge_indices':NEAR_IDX,'observed_xy_px':NEAR_XY.tolist(),
                 'projected_xy_px':bottom[NEAR_IDX].round(3).tolist(),
                 'dxy_px':near.round(3).tolist(),'rms_xy_px':round(near_rms,3)}}

if __name__=='__main__':
    root=next(p for p in Path(__file__).resolve().parents if (p/'evidence/north-fit.json').is_file())
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',type=Path,help='Optional JSON report')
    cli.add_argument('--fit',type=Path,default=root/'evidence/north-fit.json')
    args=cli.parse_args()
    camera=json.loads(args.fit.read_text(encoding='utf-8-sig'))['views'][3]
    report=check(camera)
    middle=report['mid']['rms_x_px']
    start=report['start']['rms_xy_px']
    print(f'northline | 8 mid-straight edges RMS dx {middle:.3f} px | 4 withheld intersections RMS xy {start:.3f} px')
    if args.output:args.output.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    if max(middle,start)>2.:
        raise SystemExit('Inspect the pose: the 2-pixel projection regression check failed.')

