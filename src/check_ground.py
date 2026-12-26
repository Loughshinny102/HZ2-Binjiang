"""Regression checks for visible slab edges and the tree at the SE bend.

From a reconstructed directory: python -B src/check_ground.py --edges
Or use Blender's --background --factory-startup --python-exit-code 1
--python src/check_ground.py to include actual root vertices in the saved model.
These are design-space checks of specified features, not surveyed heights.
"""
from pathlib import Path
import collections, hashlib, json, sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'work'
def digest(p):
    with p.open('rb') as fp:
        return hashlib.file_digest(fp,'sha256').hexdigest()
# Highest surface and its visible vertical sides must retain their elevation.
# The lower vertices continue under the neighbouring terrain. All in mm.
tests={
    '过厅 · 石阶与铺地':[('steps',-10,181.5)],
    '400 m · 八道塑胶跑道':[('concrete',-9,148)],
    '东南角排球与小球场':[('stone',-6,63),('stoneCap',-6,70)],
    '司令台 · 北端灯岛与支路':[('road',-8,83),('stoneCap',-12,185)],
    '司令台 · 阶梯看台与石栏':[('run',-9,161)],
    '泳馆前 · 园路与树池':[('road',-7,55),('stone',-11,146)],
    '综合楼 · 门前落客区':[('bayPave',-9,72)],
    '赤子广场 · 铺地':[('steps',-8,79),('piazza',-13,82),('piazza',-11,84)],
    '赤子广场 · 书院花坛与竹篱':[('stone',-10,204)],
    '赤子广场 · 花海':[('stone',-10,172)],
    '竺可桢长廊 · 曲线柱列':[('stone',-12,238)],
    '西区 · 花坛与小球场':[('stone',-28,2422.3),('limestone',-28,156),
                          ('apron',-33,68),('courtR',-29,72),('seaWall',-31,90)]
}
def verify_edges():
    scene=json.loads((W/'campus.json').read_bytes())
    out=[]
    with np.load(W/'campus.npz') as chunks:
        for name,surfaces in tests.items():
            pieces=[t for t in scene['groups'] if t['name']==name]
            assert pieces, name
            for mat,base,top in surfaces:
                segments=[]
                for piece in pieces:
                    if mat not in piece['mats']:continue
                    key=piece['key']
                    faces=chunks[key+'f']
                    fa=faces[(chunks[key+'m']==piece['mats'].index(mat)) & (faces[:,3]>=0)]
                    vv=chunks[key+'v'][fa]
                    z=vv[:,:,2]*1000.
                    walls=vv[(abs(z.min(1)-base)<.1)&(abs(z.max(1)-top)<.1)]
                    for verts in walls:
                        ends={tuple(pt[:2]) for pt in verts if abs(pt[2]*1000-base)<.1}
                        heads={tuple(pt[:2]) for pt in verts if abs(pt[2]*1000-top)<.1}
                        assert len(ends)==2 and heads==ends,(name,mat,verts)
                        segments.append(tuple(sorted(ends)))
                assert len(segments)>=3,(name,mat,base,top)
                valence=collections.Counter(v for edge in segments for v in edge)
                assert all(n%2==0 for n in valence.values()),(name,mat,'open rim')
                soil=-17 if name.startswith('西区') else 0
                assert base<soil<top
                out.append(dict(name=name,material=mat,lower_mm=base,top_mm=top,
                                datum_mm=soil,wall_quads=len(segments),open_ends=0))
    return out

def tree_test(blend):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False)
    tree,=[ob for ob in bpy.context.scene.objects
           if ob.name.split('.')[0]=='cam2' and not ob.hide_render
           and abs(ob.location.x-216.1204)<.002 and abs(ob.location.y-43.9409)<.002]
    # cam2 in botany.canopy has five 11-sided trunk rods and three white ones,
    # followed by seven roots with two 7-sided rods apiece.
    # The render vegetation collection is disabled in the interactive layer.
    # Its evaluated world matrix can stay at identity on a headless reload.
    from mathutils import Matrix
    assert not tree.parent and not tree.constraints and not tree.animation_data
    assert tuple(tree.delta_location)==(0.,0.,0.) and tuple(tree.delta_scale)==(1.,1.,1.)
    assert tuple(tree.delta_rotation_euler)==(0.,0.,0.)
    world=Matrix.LocRotScale(tree.location,tree.rotation_euler,tree.scale)
    zs=[]
    for j in range(7):
        ring=[tree.data.vertices[8*22+28*j+2*k].co for k in range(7)]
        assert all(.059<np.hypot(v.x,v.y)<.063 for v in ring)
        heights=[(world@v).z*1000 for v in ring]
        assert max(heights)<0,heights
        zs.extend(heights)
    return dict(tree_site='东南弯道 · 计时杆东侧',xy_m=[round(v,4) for v in tree.location[:2]],
                rims=7,vertices=len(zs),lowest_mm=round(min(zs),3),highest_mm=round(max(zs),3),
                datum_mm=0)

if __name__=='__main__':
    report=dict(campus_npz_sha256=digest(W/'campus.npz'),profiles=verify_edges())
    print('Vertical edge profiles',len(report['profiles']),'closed,',
          sum(t['wall_quads'] for t in report['profiles']),'sides',flush=True)
    if '--edges' not in sys.argv:
        blend=ROOT/'model/HZ2_Binjiang.blend'
        report.update(blend_sha256=digest(blend),root_check=tree_test(blend))
        print('Roots',report['root_check'],flush=True)
        (ROOT/'evidence/ground-check.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=1)+'\n').encode('utf8'))

