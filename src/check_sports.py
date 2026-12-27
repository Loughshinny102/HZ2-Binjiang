"""Independent checks on the exported sport meshes. No photos or GPU needed.

The empty volume covers the central part of the former temporary shelter.
The test checks the absence of modeled faces in this volume. It cannot
certify ground truth or exclude surface changes outside the selected area.
"""
from pathlib import Path
import json,hashlib,argparse
import numpy as np
from check_clearance import check as clearance

def verify(root):
    root=Path(root)
    src=root/'work/campus.npz'
    db=json.loads((root/'work/campus.json').read_bytes())
    groups=db['groups']
    assert not any('教师公寓 · 转角连廊' in g['name'] for g in groups)
    cuts=[]
    with np.load(src) as z:
        def faces(g):
            f=z[g['key']+'f']
            f[f[:,3]<0,3]=f[f[:,3]<0,0]
            return f
        def field(name,materials):
            out=[]
            for g in groups:
                if g['name']!=name:continue
                k=g['key']
                mask=np.isin(z[k+'m'],[i for i,m in enumerate(g['mats']) if m in materials])
                if mask.any():out.append(z[k+'v'][faces(g)[mask]])
            return np.vstack(out)
        lo,hi=[98.60,170.50,3.00],[105.,177.8,4.25]
        for g in groups:
            v=z[g['key']+'v']
            if (v.max(0)<lo).any()or(v.min(0)>hi).any():continue
            a=v[faces(g)]
            if ((a.max(1)>lo).all(1)&(a.min(1)<hi).all(1)).any():cuts.append(g['name'])
        assert not cuts,cuts
        roof='游泳馆 · 筒拱和条形天窗'
        ys=np.sort(field(roof,('glassSky','glass2')).mean(1)[:,1])
        bars=np.split(ys,np.where(np.diff(ys)>2)[0]+1)
        assert [len(b)for b in bars]==[16]*8
        assert len(field(roof,('vaultPanel',)))==112
        marks=field('400 m · 八道塑胶跑道',('trackPaint',))
        surface=field('400 m · 八道塑胶跑道',('run',))[:,:,2].max()
        lift=marks[:,:,2]-surface
        assert .0001<lift.min() and lift.max()<.0041
        boards=field('六片篮球场与球架',('clearblue',)).mean(1)
        assert len(boards)==18 and len(field('六片篮球场与球架',('court',)))==6
        hubs=[]
        for label,n in [('司令台 · 田径计时屏与门架',5),('东南弯道 · 计时与球场东侧挡网',3)]:
            fronts=field(label,('ledInk',))
            assert len(fronts)==1 and len(field(label,('glass3',)))==32*n
            hubs.append(dict(name=label,screen_centre_m=[round(float(q),3) for q in fronts[0].mean(0)],hoods=n))
        lines=[r for r in db['labels'] if r[-1].startswith('08 ') and r[10]]
        assert sorted(r[0]for r in lines)==sorted('12345678'*2)
        assert max(abs(r[3]-float(surface))for r in lines)<.002
        names=''.join(r[0]for r in db['labels']if r[-1].startswith(('10 ','11 ')))
        assert names.count('君复体育馆')==2 and '鹤琴书院'in names
    clear=clearance(root)
    assert clear['supports']==dict(arch=28,practice=6,regular=12,fence_foot=92,fence_post=92)
    with src.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    return dict(model_sha256=sha,method='Post-build mesh checks. Distances describe the model and are not measured site clearances.',
                forecourt_no_faces_m=[lo,hi],skylight_strips_y_m=[round(float(b.mean()),3)for b in bars],
                track_surface_m=round(float(surface),4),paint_offset_mm=[round(float(q)*1000,3)for q in [lift.min(),lift.max()]],
                lane_numbers=len(lines),timing=hubs,current_backboards=len(boards),clearance=clear)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',default='evidence/sports-check.json')
    p.add_argument('--verify',action='store_true')
    root=Path(__file__).resolve().parents[1];args=p.parse_args()
    report=verify(root)
    target=root/args.output
    if args.verify:assert json.loads(target.read_bytes())==report,'Check evidence is stale'
    else:target.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n','utf8',newline='\r\n')
    print('OK',report['current_backboards'],'boards /',len(report['skylight_strips_y_m']),'skylights / roof gaps',report['clearance']['roof_lower_bound_m'])
