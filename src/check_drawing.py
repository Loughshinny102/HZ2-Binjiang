"""Compare rays used for building plates against evaluated Blender lens and pose."""
from pathlib import Path
import csv,json,os,sys,math
from ink import cams,shots,W,ROOT,load,basis,np,Image,digest
projections=load('evidence/camera-projection.json')
w,h=projections['dimensions']
assert (w,h)==(3840,2160)
assert set(cams)==set(projections['cameras']) and len(cams)==61
def test(key):
    item=projections['cameras'][key]
    m=np.float64(item['clip_from_world'])
    cam=cams[key]
    assert np.linalg.norm(np.array(cam['pos'])-item['location'])<.0003
    if cam['ortho']:assert math.isclose(item['ortho'],cam['ortho'],rel_tol=2e-6)
    else:assert math.isclose(item['lens'],cam['lens'],rel_tol=2e-6)
    assert abs(cam['shift']-item['shift'][1])<.00002
    # Trace rays through the same sample centres used in supersampling. Check
    # both a very near plane and distant roof/ground planes in Blender pixels.
    us=np.linspace(0,2*w-1,13,dtype=int)
    vs=np.linspace(0,2*h-1,9,dtype=int)
    samples=[]
    for y in vs:
        origins,directions=basis(cam,w*2,h*2,int(y),int(y+1))
        for depth in (5.,25.,150.,520.):
            P=origins[us].astype('f8')+directions[us].astype('f8')*depth
            C=P@m[:,:3].T+m[:,3]
            assert np.all(C[:,3]>0)
            pts=C[:,:2]/C[:,3:]*[w*.5,-h*.5]+[w*.5,h*.5]
            delta=np.hypot(pts[:,0]-.5*(us+.5),pts[:,1]-.5*(y+.5))
            samples.extend(delta)
    assert np.max(samples)<.04,(key,np.max(samples))
    return {'n':len(samples),'max_px':float(np.max(samples)),'rms_px':float(np.sqrt(np.mean(np.square(samples))))}
def check():
    reports={k:test(k)for k in cams}
    details={'method':'16:9 frames, sensor and lens shift read from the packed Blender file; 13 by 9 rays, four planes at 5, 25, 150 and 520 camera-axis metres. Error is round-trip inconsistency of two projection implementations in 3840 × 2160 pixels. It does not estimate geographic or photographic accuracy.',
        'cameras':reports,'rays':sum(q['n']for q in reports.values()),'worst_px':max(q['max_px']for q in reports.values())}
    print('Ray pairs',details['rays'],'on',len(reports),'native cameras. Worst Δ = %.6f px.'%details['worst_px'],flush=True)
    if '--cameras'not in sys.argv:
        info=load('evidence/drawings.json')
        groups=info['groups']
        check_count=0
        assert len(info['plates'])==len(shots)==36 and info['size']==[3840,2160] and info['index_size']==[1920,1080]
        assert info['samples']==4
        found=set(); files=set()
        for shot in shots:
            key=shot['key'];plate=info['plates'][key]
            img=ROOT/'drawings'/shot['file'];layer=W/'ink'/(key+'.id.png')
            assert plate['path']==img.relative_to(ROOT).as_posix()
            assert digest(img)==plate['sha256']and digest(layer)==plate['index_sha256']
            files.add(img)
            with Image.open(img)as a:
                assert a.size==(w,h)and a.mode=='RGB'
                a.verify()
            with Image.open(img)as a:
                v=np.array(a.resize((320,180),Image.Resampling.BOX).convert('L'))
                assert 60<v.mean()<249 and v.std()>6,(key,v.mean(),v.std())
            with Image.open(layer)as a:
                assert a.size==(1920,1080)
                u,c=np.unique(np.array(a),return_counts=True)
                assert u.max()<len(groups) and u.min()>=0
                assert plate['component_pixels']==dict(zip(map(str,u),map(int,c)))
                found.update(map(int,u[u!=0]))
            check_count+=1
        assert files==set((ROOT/'drawings').glob('*.png'))
        details['plates']={'n':check_count,'samples':info['samples'],'components_total':len(groups)-1,'components_visible':len(found),'triangles':info['faces']}
        print('Checked',details['plates'])
    path=W/'check-axes.json'if '--cameras'in sys.argv else ROOT/'evidence/plate-check.json'
    path.write_text(json.dumps(details,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':check()

