"""Check the lending pavilion geometry and walking surface from delivered inputs.
Counts below are model features and should not be read as counts from a survey.
"""
import gzip, json, math, hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
def load(f):return json.loads((root/f).read_text('utf8'))
def inspect():
    payload=root/'work/campus.npz'
    g=[q for q in load('work/campus.json')['groups'] if q['col'].startswith('06 ') and any(name in q['name'] for name in ('书亭','借还柜'))]
    assert len(g)==9
    points=[]
    with np.load(payload)as z:
        for part in g:
            pos=z[part['key']+'v']
            face=z[part['key']+'f']
            points.append(pos)
            assert np.isfinite(pos).all() and np.isin(face[:,:3],-1).sum()==0
            normal=np.cross(pos[face[:,1]]-pos[face[:,0]],pos[face[:,2]]-pos[face[:,0]])
            assert np.linalg.norm(normal,axis=1).min()>2e-9
        count=lambda q,m:np.count_nonzero(z[q['key']+'m']==q['mats'].index(m)) if m in q['mats'] else 0
        cabinet=next(q for q in g if count(q,'clearCase'))
        key=cabinet['key']
        glass=z[key+'v'][z[key+'f'][z[key+'m']==cabinet['mats'].index('clearCase')]]
        assert glass.shape==(33,4,3)
        v=glass.mean(axis=1)
        # Map doors back to the wooden platform frame.
        angle=math.radians(-.61)
        body=np.vstack([pt for m,pt in zip(g,points) if '熊猫'in m['name']])
        local=(body[:,:2]-[-8.17,180.23])@np.array([[math.cos(angle),-math.sin(angle)],[math.sin(angle),math.cos(angle)]])
        # A conservative envelope on the two rail segments next to the bin.
        gaps=[round(float(2.03+local[:,1].min()-.075),3),round(float(3.13-local[:,0].max()-.075),3)]
        assert min(gaps)>.18 and abs(body[:,2].min()-.476)<.001
        x=(v[:,0]+8.17)*math.cos(angle)+(v[:,1]-180.23)*math.sin(angle)
        cols=np.rint(x/.767).astype(int)
        tiers=np.rint((v[:,2]-.812)/.353).astype(int)
        assert np.max(abs(x-cols*.767))<1e-4
        assert np.max(abs(v[:,2]-.812-.353*tiers))<1e-4
        assert set(zip(cols,tiers))=={(c,t)for c in range(-3,4)for t in range(5)if c or t<3}
        assert sum(count(q,'screen')for q in g)==6
        spines=next(q for q in g if q['name'].endswith('书脊') and not q['lod'])
        books=spines['faces']//6
        assert 375<books<742
        facecount=sum(q['faces']for q in g)
    meta=load('evidence/walk-grid.json')
    grid=np.frombuffer(gzip.decompress((root/'work/walk.bin.gz').read_bytes()),'u1').reshape(meta['h'],meta['w'])
    i=int((-8.0625-meta['x0'])/meta['dx'])
    j,k=[int((y-meta['y0'])/meta['dx']) for y in (175.8125,180.8125)]
    path=grid[j:k+1,i].astype('i2')
    assert len(path)==41 and path.min()>0 and path.max()==73 and max(abs(np.diff(path)))<.20*100
    assert (grid[k:k+11,i]==0).any()
    with payload.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    d=dict(scope='公开影像中的宿舍区书亭。室外展示模型，非实地设备清单。',sources=[
        dict(url='https://www.dskb.cn/articles/2026-04-11/EfDXdFfwNm1',date='2026-04-11',observed='宿舍楼门口可全天借阅'),
        dict(url='https://www.sina.cn/news/detail/5364451039248438.html',date='2026-11-12',observed='图 3 菱格栏与熊猫果皮箱，图 4 木顶和借阅柜，图 6 亭子、棕榈与红砖公寓')],
        inferred='柜身宽度与总列数、书籍、触屏界面、木栏尺寸、果皮箱造型比例和落位均按可见部分估计。',
        geom_sha256=sha,groups=len(g),faces=facecount,doors=len(glass),door_tiers_by_column=np.bincount(cols+3).tolist(),
        books=books,bin_clearance_south_east_m=gaps,model_bbox_m=np.stack([np.vstack(points).min(0),np.vstack(points).max(0)]).astype(float).round(4).tolist(),
        walk=dict(pitch_m=meta['dx'],count=len(path),min_z=round(float(path.min())*.01-.25,2),deck_z=.48,stops_at_cabinet=True),
        member_names=list(dict.fromkeys(q['name']for q in g)))
    (root/'evidence/reading.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
    print('Lending pavilion',d['groups'],'groups,',d['doors'],'doors,',books,'books,',len(path),'walk samples')
if __name__=='__main__':inspect()
