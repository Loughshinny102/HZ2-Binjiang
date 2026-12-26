"""Fetch only the CC0 assets needed for this build, with local cache and integrity checks."""
from research import *
import threading
# source -> resolution
tex={'brick_wall_09':'2k','brick_wall_11':'2k','asphalt_track':'1k','concrete_pavement_02':'2k','granite_tile_03':'2k','granular_concrete':'1k','grey_roof_01':'2k','leafy_grass':'2k','bark_platanus':'1k','concrete_wall_004':'1k','concrete_floor_02':'1k','clean_asphalt':'1k','brick_wall_12':'1k'}
sky={'qwantani_late_afternoon_puresky':'4k','kloofendal_48d_partly_cloudy_puresky':'4k','kloppenheim_06_puresky':'4k','industrial_sunset_02_puresky':'4k','belfast_sunset_puresky':'4k','qwantani_sunset_puresky':'2k','rosendal_park_sunset_puresky':'4k','qwantani_dusk_2_puresky':'4k','qwantani_mid_morning_puresky':'4k','lonely_road_afternoon_puresky':'4k'}
trees={'tree_small_02':'1k','shrub_02':'1k','shrub_04':'1k','fern_02':'1k','grass_medium_01':'1k','island_tree_02':'1k','searsia_lucida':'1k'}
def acquire(names):
    pool([(W/'ph'/(k+'.json'),'https://api.polyhaven.com/files/'+k) for k in names],4)
    files={}
    for k in names:
        f=W/'ph'/(k+'.json')
        if not f.exists(): continue
        f=json.loads(f.read_text('utf8'))
        if k in tex:
            for prop in ['Diffuse','nor_gl','Rough']:
                item=f[prop][tex[k] if prop!='Rough' else '1k']['jpg']
                files['pbr/'+k+'_'+prop+'.jpg']=item
        elif k in sky:
            files['light/'+k+'.hdr']=f['hdri'][sky[k]]['hdr']
        elif k in trees:
            base='nature/'+k+'/'
            item=f['gltf'][trees[k]]['gltf']
            files[base+item['url'].split('/')[-1]]={a:v for a,v in item.items() if a!='include'}
            for path,inc in item['include'].items():files[base+path]=inc
    manifest=A/'polyhaven.json'
    db=json.loads(manifest.read_text('utf8')) if manifest.exists() else {}
    db.update(files)
    manifest.write_text(json.dumps(db,indent=1),'utf8')
    print('TOTAL',sum(v['size'] for v in files.values())/1e6)
    def one(k):
        target=A/k;item=files[k]
        def test():
            return target.exists() and target.stat().st_size==item['size'] and hashlib.md5(target.read_bytes()).hexdigest()==item['md5']
        if not target.exists():fetch(target,item['url'],3,None,160)
        if not test():print('CHECK',k,flush=True)
    with cf.ThreadPoolExecutor(4) as ex:list(ex.map(one,sorted(files,key=lambda k:files[k]['size'],reverse=True)))
if __name__=='__main__':acquire(sys.argv[1:] or [*tex,*sky,*trees])

