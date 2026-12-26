"""Reconstruct the scene and both model formats from only inputs in a fresh local copy.
Run in a built project containing the work intermediates. The output is a comparison
report in evidence/rebuild.json. Existing models are never overwritten.
"""
from pathlib import Path
import os,sys,argparse,shutil,subprocess,json,hashlib,re
ROOT=Path(__file__).resolve().parents[1]
def inventory(folder):
    files={}
    for pattern in ('src/**/*','assets/**/*','requirements.txt','references/gate2025.jpg','fonts/**/*','font-sources.json'):
        for f in sorted(folder.glob(pattern)):
            if not f.is_file() or f.suffix=='.pyc' or '__pycache__' in f.parts:continue
            with f.open('rb')as fp:
                files[f.relative_to(folder).as_posix()]=hashlib.file_digest(fp,'sha256').hexdigest()
    return files
def prepare(dst):
    dst.mkdir(parents=True,exist_ok=False)
    (dst/'work').mkdir()
    if shutil.disk_usage(dst).free<3*1024**3:raise OSError('Allow 3 GiB for the second local copy')
    shutil.copytree(ROOT/'src',dst/'src',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    shutil.copytree(ROOT/'assets',dst/'assets')
    shutil.copytree(ROOT/'fonts',dst/'fonts')
    shutil.copy2(ROOT/'font-sources.json',dst/'font-sources.json')
    (dst/'references').mkdir()
    shutil.copy2(ROOT/'references/gate2025.jpg',dst/'references/gate2025.jpg')
    shutil.copy2(ROOT/'requirements.txt',dst/'requirements.txt')
    # The only existing work items carried over are installed packages.
    if (ROOT/'work/geo_deps').is_dir():shutil.copytree(ROOT/'work/geo_deps',dst/'work/geo_deps',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    p=ROOT/'work/webdev/node_modules/gltf-validator'
    if not (p/'package.json').is_file():raise FileNotFoundError('Install web dependencies with "python src/rebuild.py webdeps" first.')
    shutil.copytree(p,dst/'work/webdev/node_modules/gltf-validator')
    assert inventory(ROOT)==inventory(dst)
    print('Independent inputs',len(inventory(dst)),'source and asset files',flush=True)
def execute(other):
    assert other.is_dir() and not (other/'model').exists()
    assert inventory(ROOT)==inventory(other),'Source changed. Prepare a new copy.'
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    if (other/'work/geo_deps').is_dir():
        env['PYTHONPATH']=str(other/'work/geo_deps')
    if env.get('HZ2_FONT_PROFILE','').strip().lower()=='open':
        subprocess.run([sys.executable,'-B','src/open_fonts.py'],cwd=other,env=env,check=True)
    subprocess.run([sys.executable,'-B','src/rebuild.py','geometry','native','glb'],cwd=other,env=env,check=True)
    subprocess.run([sys.executable,'-B','src/compare_builds.py',str(other)],cwd=ROOT,env=env,check=True)
    checks=json.loads((ROOT/'evidence/rebuild.json').read_text('utf8'))
    print('Reproduced',len(checks['matched']),'files and both inspection reports.',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',default='replication')
    parser.add_argument('--stage',choices=['both','prepare','run'],default='both')
    opt=parser.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]{2,44}',opt.name):parser.error('Select a short, new subdirectory inside work.')
    dst=ROOT/'work'/opt.name
    if opt.stage!='run':prepare(dst)
    if opt.stage!='prepare':execute(dst)

