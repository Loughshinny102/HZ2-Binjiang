"""Build a serverless, self-contained Three.js preview with gallery and notices."""
import base64,html,json,subprocess,shutil,io,os,sys
from pathlib import Path
from PIL import Image
from osmdata import campus,ways,root
s=root/'src';work=root/'work';dev=work/'webdev'
def coords(p):return [[round(x,4),round(y,4)]for x,y in p.exterior.coords]
foot={'main':coords(campus),'west':coords(ways[392184894][0])}
from webicons import syms,b64,down
def gallery():
    from stations import target
    data=[]
    cameras=json.loads((root/'evidence/camera-projection.json').read_bytes())['cameras']
    native={a['key']:a for a in json.loads((root/'assets/cameras.json').read_bytes())['cameras']}
    db=json.loads((root/'assets/production.json').read_text('utf8'))
    draft='test' in sys.argv and 'full-images' not in sys.argv
    images=[(e['title'],(work/'proof8'/(e['key']+'.png')) if draft else root/'renders'/e['file'])for e in db['stills']]
    for name,path in images:
        with Image.open(path) as im:
            assert im.size==((832,468) if draft else (3840,2160))
            q=down(im,(1600,900))
            key=db['stills'][len(data)]['key']
            cam=native[key]
            shot=dict(cameras[key],aim=cam['look'],station=target[key],gold=len(data)>=27,
                      sun=cam['sun'],rot=cam['rot'],ev=cam['ev'])
            data.append({'key':key,'name':name,'shot':shot,'data':q,'thumb':down(im,(220,124)),'file':'../'+path.relative_to(root).as_posix()})
    return json.dumps(data,ensure_ascii=False,separators=(',',':'))
tpl=(s/'preview.html').read_text('utf8')
tpl=tpl.replace('__COMPARE_CSS__',(s/'frame_compare.css').read_text('utf8')).replace('__COMPARE_HTML__',(s/'frame_compare.html').read_text('utf8'))
tpl=tpl.replace('__RULER_CSS__',(s/'ruler.css').read_text('utf8')).replace('__RULER_HTML__',(s/'ruler.html').read_text('utf8'))
view=(s/'view.js').read_text('utf8').replace('__FOOTPRINTS__',json.dumps(foot,ensure_ascii=False))
spots=json.loads((root/'assets/places.json').read_text('utf8'))
view=view.replace('__RULER_DATA__',(work/'part-index.json').read_text('utf8'))
view=view.replace('__SPOTS__',json.dumps([[d[k]for k in ('name','x','y','z','span','pano')]for d in spots],ensure_ascii=False))
framing=json.loads((root/'assets/framing.json').read_text('utf8'))
assert len(framing)==len(spots)==24 and all(len(q)==7 for q in framing)
view=view.replace('__PLATE_PAGE__',('../preview/读图试阅.html' if 'test' in sys.argv else 'HZ2_Architecture.html'))
view=view.replace('__FRAMING__',json.dumps(framing))
from site_pose import entries
view=view.replace('__SITE_POSES__',json.dumps(entries(),ensure_ascii=False,separators=(',',':')))
probes=[]
for folder,stage in [('final-spheres','sphere2'),('final-evening','sphere-dusk')]:
    shot=work/folder/'hero.png'
    if 'test' in sys.argv or 'interim' in sys.argv:
        shot=work/('duskproof8' if stage=='sphere-dusk' else 'sphereproof8')/'hero.png'
        if not shot.is_file():shot=work/stage/'hero.png'
    if not shot.is_file():
        shot=root/'panoramas'/('dusk' if folder=='final-evening' else '')/'01_hero.jpg'
    with Image.open(shot) as im:probes.append(down(im,(1024,512)))
view=view.replace('__PROBES__',json.dumps(probes))
polished=[]
for key in ('hero','leaf'):
    for time in ('day','dusk'):
        with Image.open(work/'specular'/time/(key+'.png')) as image:
            assert image.size==(2048,1024)
            polished.append(down(image,(2048,1024)))
view=view.replace('__LOCAL_PROBES__',json.dumps(polished))
view=view.replace('__GRID__','data:image/png;base64,'+b64((work/'irradiance.png').read_bytes()))
view=view.replace('__BULBS__',(work/'fixtures.json').read_text('utf8'))
tpl=tpl.replace('__CAMERA_CSS__',(s/'capture.css').read_text('utf8')).replace('__CAMERA_HTML__',(s/'capture.html').read_text('utf8'))
tpl=tpl.replace('__WALK_CSS__',(s/'stroll.css').read_text('utf8'))
tpl=tpl.replace('__WALK_BIN__',b64((work/'walk.bin.gz').read_bytes()))
tpl=tpl.replace('__CANOPY_BIN__',b64((work/'canopy.gz').read_bytes()))
tpl=tpl.replace('__CITY_BIN__',b64((work/'city.bin.gz').read_bytes()))
tpl=tpl.replace('__GLASS_BIN__',b64((work/'window-field.gz').read_bytes()))
view=view.replace('__ROOM_ATLAS__','data:image/webp;base64,'+b64((work/'interiors.webp').read_bytes()))
view=view.replace('__WALK_META__',(root/'evidence/walk-grid.json').read_text('utf8'))
view=view.replace('__SKIES__',json.dumps(['data:image/jpeg;base64,'+b64((work/('hemi'+str(k)+'.jpg')).read_bytes())for k in range(4)]))
# Orthographic north-up, centred on x=27.1 and y=117, 563 metres wide.
plate=(work/'proof8/ortho.png')if ('test'in sys.argv)else root/'renders/03_ortho.png'
with Image.open(plate) as im:
    ux=lambda x:round(im.width*(.5+(x-27.1)/563))
    vy=lambda y:round(im.height*.5+im.width*(117-y)/563)
    shot=im.crop((ux(-138),vy(240),ux(284),vy(-16)))
    tpl=tpl.replace('__OVERVIEW__',down(shot,(1596,969)))
view=view.replace('__FRAME_BRIDGE__',(s/'frame_bridge.js').read_text('utf8'))
skies=json.loads((root/'evidence/sky-lights.json').read_bytes())
for key,spec in skies.items():
    spec['url']='data:image/jpeg;base64,'+b64((root/'assets/sky'/(key+'.jpg')).read_bytes())
tpl=tpl.replace('__ORIGINAL_SKY__',json.dumps(skies,ensure_ascii=False,separators=(',',':')))
for name in ('camera_keys.js','frame_compare.js','ruler.js','daylight.js','stroll.js','context.js','mirror.js','photo_balance.js','canopy.js','glints.js','window_lights.js','capture.js'):shutil.copyfile(s/name,dev/name)
shutil.copyfile(s/'orbit_decode.mjs',dev/'orbit_decode.mjs')
shutil.copyfile(s/'fountain.js',dev/'fountain.js')
(dev/'view.js').write_text(view,'utf8')
binpath=next((dev/'node_modules/@esbuild').glob('*/esbuild.exe'),None) or dev/'node_modules/.bin/esbuild'
subprocess.run([str(binpath),'view.js','--bundle','--minify','--target=es2021','--legal-comments=inline','--outfile=app.js'],cwd=dev,check=True)
code=(dev/'app.js').read_text('utf8')
notice=(dev/'node_modules/three/LICENSE').read_text('utf8')
tpl=tpl.replace('__ICONS__',syms).replace('__PICS__',gallery()).replace('__CODE__','/*! Three.js\n'+notice+'*/\n'+code).replace('__DATA__',b64((work/'browser.payload.gz').read_bytes()))
path=(work/'tour.html') if 'test' in sys.argv else root/'preview/HZ2_Binjiang.html'
path.parent.mkdir(exist_ok=True)
tmp=path.with_suffix('.html.tmp')
tmp.write_text(tpl,'utf8');tmp.replace(path)
print('Bundled',path,path.stat().st_size)
