"""Render the selected cameras with their associated light, surface and exposure settings.

Each Blender process opens the packed master afresh. Nothing is saved back to the .blend file.
Examples: python src/produce.py --job still --select hero,cover
          python src/produce.py --job pano --select lakepath
          python src/produce.py --job dusk --select lakepath --tile 1536
          python src/produce.py --job matched
          python src/produce.py --job all --batch 3
"""
import argparse, subprocess, shutil, os, sys, json, re, time
from pathlib import Path
here=Path(__file__).resolve()
ROOT=here.parents[1]
W=ROOT/'work'
PROD=json.loads((ROOT/'assets/production.json').read_text('utf8'))
PANO=json.loads((ROOT/'assets/panorama.json').read_text('utf8'))
PAIRED=[r['key'] for r in json.loads((ROOT/'assets/pairs.json').read_text('utf8'))]
BLEND=ROOT/'model/HZ2_Binjiang.blend'
def locate(preferred=None):
    if preferred:return str(preferred)
    if os.getenv('BLENDER'):return os.getenv('BLENDER')
    found=shutil.which('blender')
    for p in [Path.home()/'AppData/Local/BlenderPortable/blender-5.3.1-windows-x64/blender.exe',Path('C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'),Path('/Applications/Blender.app/Contents/MacOS/Blender')]:
        if p.is_file():return str(p)
    if found:return found
    raise FileNotFoundError('指定 Blender 路径，例如 python src/produce.py --blender "D:/Blender/blender.exe"')
def invoke(exe,script,args=(),log='cycles',onfinish=None):
    folder=W/'logs'
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/(log+'.log')).open('w',encoding='utf8') as fp:
        cmd=[exe,'--background','--factory-startup','--python-exit-code','1','--python',str(here.parent/script),'--',*args]
        # Optional local scratch drive for this child process only.
        env={**os.environ,'PYTHONUTF8':'1'}
        scratch=W/'cycles-scratch'
        if scratch.is_dir() and os.access(scratch,os.W_OK):
            env.update(dict.fromkeys(('TMPDIR','TEMP','TMP'),str(scratch.resolve())))
        p=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=False,creationflags=(subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' else 0))
        for line in p.stdout:
            line=line.decode('utf8','replace')
            fp.write(line);fp.flush()
            if 'STUDIO' in line or 'error' in line.lower() or 'PANEL_OK' in line:print(line.strip(),flush=True)
            q=re.search(r'STUDIO [\d.]+ Completed ([\w]+)',line)
            if q and onfinish:onfinish(q.group(1))
        p.wait()
        if p.returncode:raise RuntimeError(f'Blender 退出代码 {p.returncode}，见 work/logs/{log}.log')
def valid(p,size):
    if not p.is_file() or p.stat().st_mtime<BLEND.stat().st_mtime:return False
    from PIL import Image
    try:
        with Image.open(p) as im:
            if im.size!=size:return False
            im.verify()
        return True
    except Exception:return False
def render(job,exe,select=None,cpu=False,force=False,batch=6,copyonly=False,tile=None):
    if job=='matched':
        data=json.loads((ROOT/'evidence/entry-fit.json').read_text('utf8'))
        data['views'].extend(json.loads((ROOT/'evidence/pool-fit.json').read_text('utf8'))['views'])
        data['views'].extend(json.loads((ROOT/'evidence/bell-fit.json').read_text('utf8'))['views'])
        names=['gate','sc34','south','sc33','sc35','sc39','sc12','sc31','sc36']
        refs=['gate','gate','gate','tower','hero','mirror','mirror','bell','bell']
        width=4096
        todo=select.split(',') if select else names
        for key in todo:
            i=names.index(key)
            w,h=data['views'][i]['size_px']
            dim=width,round(width*h/w)
            dst=ROOT/'renders/matched'/(key+'.png')
            if not force and valid(dst,dim):
                print('已存在',dst.name,flush=True);continue
            src=W/('matched-'+key)/(refs[i]+'.png')
            if not copyonly and (force or not valid(src,dim)):
                settings=['--open',str(BLEND),'--out',str(src.parent),'--width',str(width),
                     '--samples','320','--threshold','0.0075','--cams',refs[i],'--photo-index',str(i)]
                if cpu:settings.append('--cpu')
                if tile:settings+=['--tile',str(tile)]
                invoke(exe,'assemble.py',settings,'matched-'+key)
            if not valid(src,dim):
                if copyonly:continue
                raise IOError(src)
            dst.parent.mkdir(exist_ok=True,parents=True)
            t=dst.with_suffix('.tmp');shutil.copy2(src,t);t.replace(dst)
            print('OK',key,dim,flush=True)
        return
    pano=job in ('pano','dusk')
    relight=job in ('paired','dusk')
    cfg=PROD['pano' if pano else 'render']
    files={it['key']:ROOT/('panoramas' if pano else 'renders')/it['file'] for it in (PANO if pano else PROD['stills'])}
    if job=='paired':files={k:ROOT/'renders/dusk'/files[k].name for k in PAIRED}
    if job=='dusk':files={k:ROOT/'panoramas/dusk'/p.name for k,p in files.items()}
    keys=list(files) if not select else select.split(',')
    if set(keys)-files.keys():raise KeyError('未知镜位 '+str(set(keys)-files.keys()))
    width=cfg['width']; size=(width,width//2 if pano else round(width*9/16))
    folder=W/{'pano':'final-spheres','dusk':'final-evening','still':'final-render','paired':'final-pairs'}[job]
    folder.mkdir(exist_ok=True,parents=True)
    def complete(key):
        p=folder/(key+'.png')
        if not valid(p,size):raise IOError(p)
        if not pano:
            q=files[key];q.parent.mkdir(exist_ok=True)
            if force or not q.exists() or p.stat().st_mtime>q.stat().st_mtime or not valid(q,size):
                tmp=q.with_suffix('.tmp')
                shutil.copy2(p,tmp);tmp.replace(q)
        print('OK',key,size,flush=True)
    queue=[]
    for key in keys:
        if not force and valid(folder/(key+'.png'),size):complete(key)
        elif not force and not pano and valid(files[key],size):print('已存在',files[key].name,flush=True)
        else:queue.append(key)
    print(job,'queued',len(queue),'of',len(keys),flush=True)
    if copyonly:return
    for start in range(0,len(queue),batch):
        keys=queue[start:start+batch]
        args=['--open',str(BLEND),'--out',str(folder),'--width',str(width),'--samples',str(cfg['samples']),'--threshold',str(cfg['threshold']),'--cams',','.join(keys)]
        if pano:args+=['--sphere']
        if relight:args+=['--relight','assets/dusk.json']
        if tile:args+=['--tile',str(tile)]
        elif pano:args+=['--tile','1536']
        if cpu:args+=['--cpu']
        invoke(exe,'assemble.py',args,job+'-'+keys[0],complete)
        for k in keys:assert valid(folder/(k+'.png'),size)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--blender')
    p.add_argument('--job',choices=['still','pano','paired','dusk','matched','all'],default='still')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--copy-only',action='store_true')
    p.add_argument('--force',action='store_true')
    p.add_argument('--tile',type=int)
    p.add_argument('--select',help='Comma-separated camera keys from assets/production.json or panorama.json')
    p.add_argument('--batch',type=int,default=6)
    a=p.parse_args()
    if a.job=='all' and a.select:p.error('使用 --select 时请指定单个作业名称')
    if a.batch<=0:p.error('batch 必须为正')
    for job in (['matched','still','paired','pano','dusk'] if a.job=='all' else [a.job]):
        render(job,locate(a.blender),a.select,a.cpu,a.force,a.batch,a.copy_only,a.tile)
