"""Read-only test of every native vegetation pair saved to disk."""
from pathlib import Path
import bpy, collections, json, math, re
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'model/HZ2_Binjiang.blend'),load_ui=False)
def inventory(proxy):
    result=collections.defaultdict(list)
    for col in bpy.data.collections:
        if ('视口树冠' if proxy else ' · 植栽') not in col.name:continue
        assert col.hide_render==proxy and col.hide_viewport!=proxy
        for ob in col.objects:
            assert ob.hide_render==proxy and ob.type=='MESH' and len(ob.data.polygons)>0
            name=re.sub(r'\.\d+$','',ob.name.removeprefix('预览 · '))
            x,y,z=ob.location
            assert not ob.parent and min(ob.scale)>0
            result[(col.name[:2],name,x,y)].append((z,tuple(ob.rotation_euler),ob.scale.z))
    return result
lo=inventory(True)
hi=inventory(False)
assert set(lo)==set(hi), (list(set(lo)-set(hi))[:2],list(set(hi)-set(lo))[:2])
n=collections.Counter()
zerr=tilterr=dz=0
for k in lo:
    assert len(lo[k])==len(hi[k])
    for (z,ang,h),(zz,rotation,s) in zip(sorted(lo[k]),sorted(hi[k])):
        n[k[1]]+=1
        zerr=max(zerr,abs(z-h*.001-zz))
        dz=max(dz,abs(z-zz))
        tilterr=max(tilterr,math.dist(ang,rotation))
report={'checked_pairs':sum(n.values()),'pairs_by_type':dict(sorted(n.items())),'xy_max_m':0,'rotation_max_rad':tilterr,
        'proxy_minus_render_base_m':'0.001 × nominal height, intentional difference in soil penetration',
        'max_unadjusted_z_m':dz,'max_adjusted_z_m':zerr,
        'method':'Compare object transforms and mesh presence by collection prefix, type, x and y in the re-opened file. Appearance and canopy geometry differ by design.'}
print('PAIRS',report,flush=True)
assert report['checked_pairs']==json.loads((root/'evidence/geometry.json').read_text('utf8'))['vegetation']
assert zerr<1e-5 and tilterr<1e-5
(root/'evidence/plant-pairs.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')

