"""Local build commands for the Binjiang model, previews and site.
Run from a working copy. The render-only driver is src/produce.py.
No network is used except for the explicit "webdeps" install stage.
Run "python src/rebuild.py webdeps all" to install the locked packages and build.
Use "all" alone to reuse an existing installation offline. HZ2_FONT_DIR can
override the default Windows font folder. See "environment" for required files.
"""
from pathlib import Path
import subprocess,sys,os,shutil,argparse,json,tempfile
from font_paths import MODEL_FONTS,PDF_FONTS,font_dir,font_files
from produce import invoke,locate,ROOT,W,PROD,BLEND,render

def run(*cmd,wd=ROOT):
    print('>',*cmd,flush=True)
    subprocess.run(list(map(str,cmd)),cwd=wd,env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'2'},check=True)

def py(name,*args):
    run(sys.executable,'-B',ROOT/'src'/(name+'.py'),*args)

WEB_PACKAGES={'glb':('gltf-validator',),'pages':('esbuild','three'),'test':('gltf-validator','three')}

def web_issues(steps):
    required=sorted({n for s in steps for n in WEB_PACKAGES.get(s,())})
    if not required:return []
    issues=[] if shutil.which('node') else ['Node.js']
    locked=json.loads((ROOT/'src/webdev/package-lock.json').read_bytes())['packages']
    for name in required:
        key='node_modules/'+name
        version=locked[key]['version']
        try:installed=json.loads((W/'webdev'/key/'package.json').read_bytes()).get('version')
        except (OSError,ValueError):installed=None
        if installed!=version:issues.append(f'{name}@{version}')
    return issues

def check_env():
    from importlib.util import find_spec
    print('Python',sys.version.split()[0])
    for name in ('numpy','shapely','PIL','scipy','cv2','embreex','fast_simplification','playwright','reportlab','pymupdf','pypdf'):
        print(name,'OK' if find_spec(name) else 'missing')
    try:print('Blender',locate(opt.blender))
    except FileNotFoundError as exc:print('Blender missing:',exc)
    print('Node',shutil.which('node'))
    print('Space',round(shutil.disk_usage(ROOT).free/(1024**3),1),'GiB')
    issues=web_issues(WEB_PACKAGES)
    if issues:print('Missing or out of date:',', '.join(issues),'— run python src/rebuild.py webdeps')
    else:print('Web packages OK')
    fd=font_dir()
    print('Fonts (HZ2_FONT_DIR)',fd)
    for kind,names in [('Model',MODEL_FONTS),('PDF',PDF_FONTS)]:
        for n in names.values():print(kind,n,'OK' if (fd/n).is_file() else 'missing')

def webdeps():
    dev=W/'webdev';dev.mkdir(exist_ok=True)
    for f in ('package.json','package-lock.json'):shutil.copyfile(ROOT/'src/webdev'/f,dev/f)
    npm=shutil.which('npm.cmd' if os.name=='nt' else 'npm')
    if not npm:raise RuntimeError('Install Node.js with npm')
    run(npm,'ci','--no-fund','--no-audit',wd=dev)

def blender(name,*args):
    invoke(locate(opt.blender),name+'.py',list(map(str,args)),'build-'+name)

def base():
    # Reconstruct the gate in context from the CC0 photograph.
    py('lettering')
    py('build')
    d=json.loads((W/'campus.json').read_text('utf8'))
    table=[q for q in d['cameras'] if q['key'] in PROD['keep']]
    assert len(table)==len(PROD['keep'])
    (ROOT/'assets/cameras.json').write_text(json.dumps({'cameras':table},ensure_ascii=False,indent=1),'utf8',newline='\r\n')
    py('saplings')
    py('verify_geometry')
    py('check_sports')
    py('check_pool_curve')
    py('check_august')
    py('fit_timing')
    py('trackfit')
    py('fit_entry')
    py('fit_steps')
    py('flight_fit')
    py('west_fit')
    py('fit_poles')
    py('fit_pool')
    py('reverse')
    py('quarry')
    py('polish')
    py('riverstones')
    py('nozzles')
    py('fit_bell')
    py('check_points')
    py('fit_bridge')
    py('fit_gallery')
    py('fit_north')
    py('check_straight','--output',ROOT/'evidence/straight-check.json')
    py('check_macro')
    py('fit_court')
    py('extra_checks')
    py('heightfield')
    py('roof_check')
    py('season_seeds')
    py('check_cameras')
    py('site_pose')
    py('walk_grid')
    py('check_reading')
    py('check_roof_plant')
    py('check_early_baskets','--output',ROOT/'evidence/early-baskets.json')
    py('pack_fountain','--check')
    py('backdrop')

ROOMS=('room_class.exr','room_office.exr')

def write_room(path,content):
    # Replace in the same directory even when work points to another volume.
    tmp=tempfile.NamedTemporaryFile(dir=path.parent,delete=False)
    try:
        with tmp:tmp.write(content)
        Path(tmp.name).replace(path)
    finally:Path(tmp.name).unlink(missing_ok=True)

def prepare_rooms():
    assets=ROOT/'assets/rooms'
    if not opt.render_rooms:
        for name in ROOMS:shutil.copyfile(assets/name,W/name)
        return
    # Load both files with the same decoder as the WebGL exporter before
    # updating any input. The native shader reads work; the packer and
    # WebGL sampler read assets. Keep the two copies byte-identical.
    from window_field import rgb_half
    with tempfile.TemporaryDirectory(prefix='room-render-',dir=W) as folder:
        blender('interior','--out',folder,*(['--cpu'] if opt.cpu else []))
        images={}
        for name in ROOMS:
            file=Path(folder)/name
            rgb_half(file)
            images[name]=file.read_bytes()
    assets.mkdir(parents=True,exist_ok=True)
    changed={}
    try:
        for folder in (assets,W):
            for name,data in images.items():
                target=folder/name
                old=target.read_bytes() if target.exists() else None
                if old==data:continue
                write_room(target,data)
                changed[target]=old
                if target.read_bytes()!=data:raise IOError(f'Room copy failed: {target}')
    except BaseException:
        for path,old in reversed(changed.items()):
            if old is None:path.unlink(missing_ok=True)
            else:write_room(path,old)
        raise

def native():
    py('botany')
    py('trees_detail')
    blender('nursery')
    prepare_rooms()
    # Assemble a fresh packed project, check it, then promote it.
    tmp=BLEND.parent/'candidate.blend'
    cfg=PROD['render']
    args=['--tag','campus','--width',cfg['width'],'--samples',cfg['samples'],'--threshold',cfg['threshold'],'--save',tmp,'--selection','--primary',PROD['primary']]
    if opt.cpu:args.append('--cpu')
    blender('assemble',*args)
    blender('check_native',tmp)
    tmp.replace(BLEND)
    blender('check_native',BLEND)
    blender('pack_paths',BLEND)
    blender('check_plants')
    blender('extract_lights')
    blender('skybox')

def glb():
    blender('webletters')
    py('web_model','final')
    py('bake_lamps')
    blender('check_glb_import')
    run('node','src/validate_glb.cjs')
    py('encode_orbit')
    py('part_index')
    py('window_field')
    run('node','src/verify_orbit.mjs')

def visuals():
    from lightprobes import make as render_probes
    render_probes(locate(opt.blender),opt.cpu)
    py('site_angles',*(['--cpu']if opt.cpu else []),'--blender',locate(opt.blender))
    py('cloud_light',*(['--cpu']if opt.cpu else []),'--blender',locate(opt.blender))
    for stage in ['matched','still','paired','pano','dusk']:
        render(stage,locate(opt.blender),cpu=opt.cpu,batch=3,tile=1536)

def editions():
    from editions import DATA,make
    for stage in DATA:make(stage,locate(opt.blender),cpu=opt.cpu)

def drawings():
    blender('read_projections')
    py('ink')
    py('plate_depth')
    py('check_drawing')
    py('elevations')
    py('site_edges')

def pages():
    py('publish_images')
    for n in ('pack_tour','guide','bundle','plates','sources','site_compare','home'):py(n)
    py('quickview')

def tests():
    blender('check_native',BLEND)
    blender('check_scene_copies')
    blender('pack_paths',BLEND)
    blender('check_glb_import')
    run('node','src/validate_glb.cjs')
    run('node','src/verify_orbit.mjs')
    blender('check_plants')
    blender('check_ground')
    for n in ('check_tour','check_frames','check_ruler','check_360','check_drawing','check_plates','check_home','check_site','check_site_pins','check_site_orbit','check_sources','check_roofs','check_north_story','check_sun','check_windows','check_capture','check_walk'):py(n)
    for shape in ([],['phone'],['dusk'],['phone','dusk']):py('check_locations',*shape)
    py('check_pdf')
    py('check_straight')
    py('check_sports','--verify')
    py('check_pool_curve','--verify')
    py('check_august','--verify')
    py('fit_timing','--verify')
    py('check_early_baskets')
    py('pack_fountain','--check')
    run('node','--max-old-space-size=96','src/verify_fountain.mjs')
    py('check_macro')
    py('check_roof_plant')
    py('check_outputs')

def main():
    global opt
    stages={'environment':check_env,'webdeps':webdeps,'geometry':base,'native':native,'glb':glb,
            'images':visuals,'editions':editions,'drawings':drawings,'pages':pages,'test':tests}
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('steps',nargs='+',choices=[*stages,'all'])
    p.add_argument('--blender',help='Path to Blender 5.3.1')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--render-rooms',action='store_true',help='During native, re-render and replace both EXR inputs in assets/rooms and work')
    p.add_argument('--replace',action='store_true',help='Allow rebuilding existing masters inside this copy')
    opt=p.parse_args()
    if opt.blender:
        opt.blender=str(Path(shutil.which(opt.blender) or opt.blender).resolve())
        if not Path(opt.blender).is_file():p.error('Blender executable not found: '+opt.blender)
        os.environ['BLENDER']=opt.blender
    for q in [W,ROOT/'model',ROOT/'evidence',ROOT/'preview',ROOT/'renders']:q.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(W/'geo_deps'))
    if 'all' in opt.steps:
        opt.steps=[k for k in stages if k!='webdeps' or 'webdeps' in opt.steps]
    for kind,dst in [('native',BLEND),('glb',ROOT/'model/HZ2_Binjiang.glb')]:
        if kind in opt.steps and dst.is_file() and not opt.replace:
            p.error('Existing model '+str(dst)+' — rebuild in a copy or opt in with --replace.')
    # Fail before launching a long build. Never install dependencies
    # automatically when an offline build was requested.
    offline=opt.steps[:opt.steps.index('webdeps')] if 'webdeps' in opt.steps else opt.steps
    issues=web_issues(offline)
    if issues:
        p.error('Missing or out of date: '+', '.join(issues)+
                '. Install Node.js with npm and run python src/rebuild.py webdeps first.')
    names={}
    if 'native' in opt.steps or 'glb' in opt.steps:names.update(MODEL_FONTS)
    if 'pages' in opt.steps:names.update(PDF_FONTS)
    try:font_files(names)
    except FileNotFoundError as exc:p.error(str(exc))
    for key in opt.steps:
        print('\n==',key,flush=True)
        stages[key]()
    print('\nCompleted:',', '.join(opt.steps))
if __name__=='__main__':main()
