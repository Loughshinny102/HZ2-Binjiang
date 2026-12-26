"""Two crops of a single on-site panorama. Estimate the poles in front of the gate and a spacing for plaza slabs. Both headings share one viewpoint."""
from fit_steps import hall,pool,gate,pose,projection,least_squares,ROOT,np,math,json
frame={'w':1128,'h':768}
marks=np.array([gate([4.34,1.18,2.84]),gate([-4.34,1.18,2.84]),
 gate([4.34,1.18,1.29]),gate([-4.34,1.18,1.29]),gate([-7.2,.74,.14]),
 pool([7.55,-7.55,.443]),pool([-7.55,-7.55,.443]),pool([7.55,7.55,.443]),
 pool([7.55,-7.55,.064]),pool([7.55,7.55,.064]),
 hall([5.92,-.115,18.18]),hall([9.1,0.,6.94]),
 hall([15.1,-.33,7.]),hall([18.37,-.33,7.]),hall([31.35,-.33,7.]),hall([34.57,-.33,7.])])
img=[
np.array([[416,344],[469,346],[416,356],[469,357],[488,364],[581,376],[669,364],[1092,403],[581,383],[1090,418],[776,271],[787,325],[813,322],[830,321],[915,315],[945,311]],float),
np.array([[511,279],[561,280],[511,290],[561,291],[580,300],[675,315],[782,305],[2000,351],[675,324],[2000,390],[976,173],[974,252],[1013,248],[1046,244],[1160,229],[1210,221]],float)]
sigma=np.array([[5,5,5,5,6,2,3,2,2,2,6,5,5,5,5,5],[5,5,5,5,6,2,3,5000,2,5000,6,5,6,7,5000,5000]])
prior=np.array([28,28,1.54,241,-4,0.,226,-9,0.,470.])
spread=np.array([8,7,.17,25,10,1,30,10,1,106.])
def cams(t):
    p=prior+t*spread
    return [np.r_[p[:3],p[k:k+3],p[-1],0.,0.]for k in [3,6]]
def fit():
    def cost(t):
        return np.r_[t,np.stack([(projection(c,frame,marks)-uv)/s[:,None]for c,uv,s in zip(cams(t),img,sigma)]).ravel()]
    s=least_squares(cost,np.zeros(len(prior)),loss='soft_l1',f_scale=2.18,max_nfev=300)
    return cams(s.x)
def ground(cam,xy,offset=.064):
    a,b,c,f=cam[3:7]
    q=pose(a,b,c)@np.array([xy[0]-564,384-xy[1],-f])
    return cam[:3]+q*(offset-cam[2])/q[2]
flag_uv=[[(65,385),(103,384),(139,382)],[(269,312),(291,312),(312,311)]]
flag_tops=[[(17,76),(60,56),(109,109)],[(207,44),(232,23),(266,66)]]
def flag(cam,bottom,top,offset=.197):
    p=ground(cam,bottom,offset)
    a,b,c,f=cam[3:7]
    q=pose(a,b,c)@np.array([top[0]-564,384-top[1],-f])
    up=cam[:3]+q*np.dot(q[:2],p[:2]-cam[:2])/np.dot(q[:2],q[:2])
    return np.r_[p[:2],up[2]]
def record():
    q=dict(viewpoint='https://www.720yun.com/t/dfvksyqms2y?scene_id=46131553',
        notes='The two framings are directions in the same public panorama. They are not a stereo pair. Back-projecting the bottom of a distant pole is very sensitive to the assumed ground and camera heights. The arrangement is approximate. The central flag follows the official 3:2 construction. Secondary emblems not reconstructed.',
        source='https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_5e1206b52a484dfdba6ea8b76d75a7f0.html',
        resolution=[1128,768],views=[],centre_design_m=[26.28,15.61],tops_m=[10.88,12.2,10.88],lateral_spacing_m=2.17)
    for c,uv,S,b,t in zip(fit(),img,sigma,flag_uv,flag_tops):
        print(c.round(3))
        print((projection(c,frame,marks)-uv)[S<40].round(1).T)
        poles=np.stack([flag(c,x,y)for x,y in zip(b,t)]).round(3)
        q['views'].append(dict(pose=c.round(5).tolist(),pole_estimates_xyz=poles.tolist(),base=b,tops=t))
        print('poles',poles)
    (ROOT/'evidence/flag-court.json').write_text(json.dumps(q,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':record()
