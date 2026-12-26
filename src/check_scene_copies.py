"""Exercise scene_copy.py inside Blender. Reopen temporary projects, one at a time.
Uses the system temporary directory. No rendered images or existing models are modified.
"""
from pathlib import Path
import sys,os,hashlib,tempfile,json,collections,gc
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from shotbook import ROOT,BLEND,catalog,GROUPS,select,arguments
from scene_copy import save_copy
import bpy
def digest(p):
    with p.open('rb')as file:return hashlib.file_digest(file,'sha256').hexdigest()
def audit():
    table=catalog()
    check_paths=['renders/23_dorm.png','renders/03_ortho.png','renders/dusk/08_hero.png',
       'renders/matched/gate.png','renders/matched/sc32.png','renders/studies/westfit.png',
       'renders/matched/northline.png','renders/matched/northa.png','renders/matched/snowview.png',
       'renders/seasons/05_lily.png','renders/seasons/16_snowbridgeeve.png',
       'renders/studies/roofbay.png','renders/studies/panels.png','renders/studies/crowns.png',
       'renders/large/hero.png','renders/seasons/13_snowcourt.png','renders/seasons/01_early.png',
       'panoramas/01_hero.jpg','panoramas/dusk/01_hero.jpg']
    # Cover the individual art props, denser seasonal surfaces and bespoke lens shifts.
    check_paths.extend(p for p,q in table.items() if q['section']in ('visions','site','overcast'))
    if '--all-shots'in sys.argv:check_paths=list(table)
    before=digest(BLEND)
    assert all(p in table for p in check_paths)
    for p in (ROOT/'assets/production.json',ROOT/'model/HZ2_Binjiang.blend'):
        try:select(p,table)
        except ValueError:continue
        raise AssertionError('Accepted a non-publication path')
    reports={}
    for p in check_paths:
        q=table[p]
        with tempfile.TemporaryDirectory(prefix='hz2_single_shot_')as path:
            folder=Path(path).resolve()
            file,result=save_copy(q,folder,cpu=True)
            assert file.parent==folder and file.is_file() and file.stat().st_size>250000000
            assert result['camera_frame'][:2]==q['frame'] and result['texture_count']>=77
            if q['key'] in ('northa','northline','westfit'):
                # Detached scoreboard lettering must disappear with the new stand.
                former=[o for o in bpy.context.scene.objects if o.name.startswith('影像对照 · 旧操场 · ')]
                titles=[o for o in bpy.context.scene.objects if o.name.startswith('字 · ') and any(c.name.startswith('09  风雨球场与看台') for c in o.users_collection)]
                assert len(former)==4 and len(titles)==12 and all(o.hide_render for o in titles)
                assert all(not o.hide_render for o in former)
                old_floor=[o for o in bpy.context.scene.objects if o.name.startswith('旧时球场 · ')]
                assert len(old_floor)==3 and all(not o.hide_render for o in old_floor)
                assert all(o.hide_render for o in bpy.context.scene.objects if o.name.startswith('六片篮球场与球架'))
                result['historic_court']={'visible_period_meshes':len(former)+len(old_floor),'removed_sign_meshes':len(titles)}
            if q['section'] in ('site','overcast'):
                if q['section']=='overcast':
                    assert bpy.context.scene.world.name.startswith('层云 · '+q['key'])
                from site_pose import projection_error
                result['site_px']=projection_error(bpy.context.scene,q['key'])
                sign=bpy.context.scene.objects.get('看台屏幕 · 待机')
                assert sign and sign.hide_render==(q['key']not in ('grandstand','canopy'))
            if q['key']=='snowbridgeeve':
                assert result['dof']==[True,19.5,2.2]
            reports[p]=result
            print('STUDIO QA',len(reports),'/',len(check_paths),p,flush=True)
        gc.collect()
    after=digest(BLEND)
    assert before==after
    assert set(table[p]['section']for p in reports)==set(GROUPS)
    summary=dict(method='Opened the packed campus, applied a photographic recipe without rendering, saved, reopened and compared camera transform, lens, depth of field, resolution, exposure, object counts and hashes of the packed textures. The packed source file was unchanged.',
        supported=len(table),checked=len(reports),master_sha256=after,sections=dict(collections.Counter(table[p]['section']for p in reports)),
        details=reports)
    dest=ROOT/'evidence/scene-copy-qa.json'
    dest.write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
    print('STUDIO Scene copy QA',len(reports),'of',len(table),'with the original packed master intact',flush=True)
if __name__=='__main__':audit()
