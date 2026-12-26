"""Build or verify the local Binjiang publication. Python 3.11+ standard library.
Without flags, compare all files listed in 文件清单.csv against their hashes.
Builds use an allowlist. Work data, personal camera files, profiles, raw reference
photographs except the CC0 gate, and installed packages are never copied.
"""
from pathlib import Path,PurePosixPath
import sys,os,re,io,csv,hashlib,json,zipfile,argparse,shutil,time
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
MANIFEST='文件清单.csv'
TOP='HZ2_Binjiang'
ARCHIVE=ROOT/'本地交付'/'杭州二中滨江校区_完整工程.zip'
NAMES=['LICENSE','LICENSES.md','CONTRIBUTING.md','模型导览.md',*[q.relative_to(ROOT).as_posix() for q in sorted((ROOT/'LICENSES').glob('*.txt'))],*[q.relative_to(ROOT).as_posix() for q in sorted((ROOT/'docs/gallery').glob('*.jpg'))],'打开校园.html','README.md','来源与使用.md','复建说明.md','渲染我的机位.cmd','从成片还原布景.cmd','requirements.txt','THREE-LICENSE.txt']
NAMES+=['OPEN-FONTS.md','font-sources.json','preview/HZ2_Explore.html']
from open_fonts import INPUTS as FONT_INPUTS
NAMES.extend(FONT_INPUTS)
NAMES+=['docs/index.html','docs/verification.json','docs/open-fonts.json','docs/field/index.html']
from site_angles import VIEWS as ORDER
from cloud_light import frames as CLOUDS
NAMES+=['docs/field/'+sub+'/'+k+ext for sub,keys,ext in [('site',ORDER,'.webp'),('outline',ORDER,'.png'),('overcast',CLOUDS,'.webp')] for k in keys]
REFS=['gallery.json','sources.json','school_sources.json','gate2025.jpg','terrain/sources.json','terrain/skyline-sources.json']
HEAD=['任务','相对路径','字节数','SHA-256']
def check(flag,thing):
    if not flag:raise ValueError(str(thing))
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def simple(path):
    p=PurePosixPath(path)
    check(not p.is_absolute() and not set(p.parts)&{'','.','..','__pycache__','node_modules','work','.git'} and
          p.as_posix()==path and path and not re.search(r'[:<>*?|"\x00-\x1f\\]',path),path)
    check((ROOT/p).resolve().is_relative_to(ROOT),path)
    return path
def group(f):
    kind=f.split('/')[0]
    if kind=='renders':
        return dict(overcast='阴天对照',site='场地近景',visions='光影手记',renders='校园主片',seasons='四季',studies='视角研究',large='8K 精选',matched='影像对照',dusk='同机位暮景')[f.split('/')[-2]]
    if kind=='preview':return '全景细节'if '/detail/'in f else '离线交互'
    if kind=='panoramas':return '暮景全景'if '/dusk/'in f else '日间全景'
    return {'assets':'几何与资源','evidence':'复原与检查','src':'源代码','model':'三维模型','drawings':'建筑线稿',
            'references':'取材索引与 CC0 实拍','output':'导览图册'}.get(kind,'入口与说明')
def listing():
    from release_parts import hosted_files
    paths=NAMES+hosted_files(ROOT)+['references/'+f for f in REFS]+['output/pdf/滨江校区导览与图册.pdf',
        'model/HZ2_Binjiang.blend','model/HZ2_Binjiang.glb','preview/HZ2_Architecture.html',
        'preview/HZ2_Binjiang.html','preview/HZ2_Panorama.html','preview/HZ2_Site.html','evidence/复原说明.html']
    for sub in ['assets','src','evidence','preview/detail']:
        for p in (ROOT/sub).rglob('*'):
            if not p.is_file()or '__pycache__' in p.parts or 'node_modules'in p.parts or p.name.startswith('.'):continue
            if p.name in {'gate_outlines.json','atlas-samples.json','atlas-audit.json'}:continue
            if (sub=='assets'and p.suffix in {'.exr','.hdr','.jpg','.png','.bin','.gltf','.npz','.json','.osm'})or (
                sub=='src'and p.suffix in {'.css','.html','.py','.js','.mjs','.cjs','.json'})or (
                sub=='evidence' and p.suffix in {'.csv','.json','.geojson'})or (
                sub=='preview/detail' and re.fullmatch('(day|dusk)-[a-z0-9_]+[.]js',p.name)):
                paths.append(p.relative_to(ROOT).as_posix())
    publication=json.loads((ROOT/'evidence/publication.json').read_text('utf8'))
    for section,items,n in [('renders/',publication['flat']['images'],120),('panoramas/',publication['equirectangular'],52)]:
        check(len(items)==n,section)
        for q in items:
            check(q['path'].startswith(section)and q['path'].endswith(('.png','.jpg')),q['path'])
            paths.append(q['path'])
    check(len([p for p in paths if p.startswith('preview/detail/')])==52,'full WebP files')
    shots=json.loads((ROOT/'assets/production.json').read_text('utf8'))['stills']
    paths+=['drawings/'+q['file']for q in shots]
    edges=json.loads((ROOT/'evidence/site-edges.json').read_text('utf8'))['plates']
    check(len(edges)==10,'camera outlines')
    for k,r in edges.items():
        check(r['file']=='drawings/site/'+k+'.png' and digest(ROOT/r['file'])==r['sha256'],k)
        paths.append(r['file'])
    profiles=json.loads((ROOT/'evidence/elevations.json').read_text('utf8'))['plates']
    check(len(profiles)==7,'elevation prints')
    for q in profiles:
        check(q['file'].startswith('drawings/elevations/') and q['file'].endswith('.png') and digest(ROOT/q['file'])==q['sha256'],q['file'])
        paths.append(q['file'])
    check(len(shots)==36 and len(set(f.casefold()for f in paths))==len(paths),'file counts')
    for f in paths:
        p=ROOT/simple(f)
        check(p.is_file() and not p.is_symlink() and p.stat().st_size>0,f)
    return sorted(paths)
def write_manifest():
    rows=[]
    for f in listing():
        p=ROOT/f
        rows.append([group(f),f,p.stat().st_size,digest(p)])
    buf=io.StringIO(newline='')
    out=csv.writer(buf);out.writerow(HEAD);out.writerows(rows)
    raw=buf.getvalue().encode('utf-8-sig')
    tmp=ROOT/'work'/'inventory.csv'
    tmp.parent.mkdir(exist_ok=True,parents=True);tmp.write_bytes(raw);tmp.replace(ROOT/MANIFEST)
    print('Manifest',len(rows),sum(q[2]for q in rows),'bytes',flush=True)
    return read_manifest(raw)
def read_manifest(raw):
    rows=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''))
    check(next(rows)==HEAD,'Manifest columns')
    sums={}
    for cat,f,num,h in rows:
        check(cat==group(f)and f!=MANIFEST and f not in sums and re.fullmatch('[a-f0-9]{64}',h)and int(num)>0,f)
        sums[simple(f)]=(int(num),h)
    check(len(sums)==len(set(v.casefold()for v in sums)) and len(sums)>350,'Duplicate or incomplete index')
    return sums
def verify_folder(sums):
    for f,(n,h)in sums.items():
        p=ROOT/f
        check(p.stat().st_size==n and digest(p)==h,'Different local file '+f)
    print('Folder verified',len(sums),sum(v[0]for v in sums.values()),flush=True)
def verify_zip(path,sums=None):
    with zipfile.ZipFile(path,'r',allowZip64=True)as z:
        index=z.read(TOP+'/'+MANIFEST)
        entries=read_manifest(index)
        if sums is not None:check(entries==sums and (ROOT/MANIFEST).read_bytes()==index,'ZIP index')
        check(sorted(z.namelist())==sorted(TOP+'/'+p for p in [*entries,MANIFEST]),'ZIP files')
        for f,(n,h)in entries.items():
            key=TOP+'/'+f
            info=z.getinfo(key)
            check(info.file_size==n and not info.flag_bits&1,key)
            sh=hashlib.sha256()
            with z.open(info,'r')as fp:
                for chunk in iter(lambda:fp.read(1024*1024),b''):sh.update(chunk)
            # zipfile also checks CRC-32 when reaching the end of each member.
            check(sh.hexdigest()==h,'Different ZIP member '+f)
    print('ZIP verified',len(entries)+1,path.stat().st_size,flush=True)
    return entries
def build_zip(sums,replace=False,folder=None):
    target=ARCHIVE if folder is None else folder.expanduser().resolve()/ARCHIVE.name
    target.parent.mkdir(exist_ok=True,parents=True)
    if target.exists()and not replace:raise FileExistsError('Pass --replace to update the existing archive.')
    check(shutil.disk_usage(target.parent).free>sum(q[0]for q in sums.values())+1024**3,'Allow extra SSD space for the local ZIP')
    part=target.with_suffix('.part')
    with zipfile.ZipFile(part,'w',allowZip64=True)as z:
        for f in [MANIFEST,*sums]:
            ext=Path(f).suffix.lower()
            packed=ext in {'.webp','.jpg','.png','.blend','.exr','.npz','.pdf'}
            z.write(ROOT/f,TOP+'/'+f,compress_type=zipfile.ZIP_STORED if packed else zipfile.ZIP_DEFLATED,compresslevel=None if packed else 4)
    verify_zip(part,sums)
    part.replace(target)
    stamp=digest(target)
    record=target.with_suffix('.sha256')
    record.write_bytes((stamp+'  '+target.name+'\n').encode('utf8'))
    print('Archive',target.name,stamp,flush=True)
def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--replace',action='store_true')
    p.add_argument('--inventory',action='store_true')
    p.add_argument('--verify-zip',type=Path)
    p.add_argument('--folder',type=Path,help='本地压缩包存放目录，默认写到本地交付')
    opts=p.parse_args()
    if opts.folder and not opts.build:p.error('--folder 需和 --build 一起使用')
    if opts.verify_zip:
        verify_zip(opts.verify_zip.resolve());return
    if opts.build or opts.inventory:
        sums=write_manifest()
        if opts.build:build_zip(sums,opts.replace,opts.folder)
    else:
        sums=read_manifest((ROOT/MANIFEST).read_bytes())
    verify_folder(sums)
if __name__=='__main__':run()

