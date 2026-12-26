"""Exterior camera sanity checks on the packed mesh input.
Rays ignore leaf instancing (the centre of the trunk is reported separately),
letters, render-time bevels, lights and the exterior city. Review frames visually as well.
"""
from heightfield import *
from math import atan2,cos,sin,pi,hypot
def directions(n):
    radial=2.39996322972865*np.arange(n)
    z=1-2*(np.arange(n)+.5)/n
    q=np.sqrt(1-z*z)
    return np.vstack((q*np.cos(radial),q*np.sin(radial),z)).T
def check(poses,plants,verbose=False):
    S,mesh,count=mesh_scene(15)
    total=8192
    rays=directions(total)
    rows=[]
    for name,x,y,z,yaw,pitch in poses:
        horizontal=np.array([sin(yaw),cos(yaw),0.])
        forward=horizontal*cos(pitch)+np.array([.0,.0,sin(pitch)])
        p=np.tile(np.array([x,y,z],dtype='f4'),(total+3,1))
        dirs=np.vstack((rays,[[0,0,-1],[0,0,1]],forward)).astype('f4')
        d=S.run(p,dirs,query='DISTANCE')
        main=d[:-3]
        context=main[rays@forward>.73]
        near=np.min(main)
        trunk=min(hypot(x-u,y-v)for sp,u,v,b,h,w,*_ in plants if h>3.2 and b-.1<z<b+h and sp not in ['bamboo','palm','tulip','grass']) if z<12 else 9999.
        r=dict(camera=name,origin=[x,y,z],nearest=round(float(near),4),
               axis=round(min(float(d[-1]),1000.),4),floor=round(min(float(d[-3]),1000.),4),
               near_fwd_percent=round(float((context<2.).mean()*100.),3),
               open_rays_percent=round(float((main>500).mean()*100.),3),
               within_1m_percent=round(float((main<1.).mean()*100.),3),
               trunk_distance_xy=round(trunk,4))
        if verbose:print(name,*list(r.values())[2:])
        rows.append(r)
    return dict(method='Fibonacci sphere over modeled surfaces, plus optical axis and vertical rays. No foliage or city. Positions in metres and percentages of rays. 1000 = beyond tested range, 9999 = aerial.',triangles=count,rays_each=total+3,panoramas=rows)
if __name__=='__main__':
    read=lambda p:json.loads(p.read_text('utf8'))
    data=read(W/'campus.json')
    cam={p['key']:p['pos']for p in data['cameras']}
    if 'draft' in sys.argv:
        import build
        build.views();cam.update({p['key']:p['pos'] for p in build.CAMERAS})
    p=read(R/'assets/panorama.json')
    result=check([(s['key'],*cam[s['key']],s['yaw']*pi/180,s['pitch']*pi/180)for s in p],data['plants'],True)
    if 'draft' not in sys.argv:
        assert min(v['nearest'] for v in result['panoramas'])>.10
        assert min(v['axis'] for v in result['panoramas'])>2.
        assert min(v['open_rays_percent'] for v in result['panoramas'])>0.
        assert max(v['near_fwd_percent'] for v in result['panoramas'])<16.
        assert min(v['trunk_distance_xy'] for v in result['panoramas'])>.65
        (R/'evidence/camera-clearance.json').write_text(json.dumps(result,indent=1),'utf8')
