"""Render the added photo comparisons, seasonal pictures, and large plates.
These are separate non-destructive Cycles passes from the packed master.
Run with --proof to output to work/edition-proof only. Full images are PNG.
"""
from pathlib import Path
from produce import ROOT,W,BLEND,invoke,locate,valid
import json,os,sys,shutil,argparse
DATA=json.loads((ROOT/'assets/editions.json').read_text('utf8'))
def dimensions(entry,kind,draft=False):
    if kind=='visions':
        v=json.loads((ROOT/'assets/visions.json').read_text('utf8'))[entry['id']]
        assert v['cam']==entry['cam'] and v['title']==entry['title']
        w,h=v['frame']
        if draft:
            width=round(1024*w/max(w,h))
            return width,round(width*h/w)
        return w,h
    w=(1024 if draft else {'matched':4096,'studies':4096,'seasons':3840,'large':7680}[kind])
    if kind=='studies':
        v=json.loads((ROOT/'evidence'/(entry['key']+'.json')).read_text('utf8'))
        u,z=v.get('resolution',(1880,1280))
        return w,round(w*z/u)
    if kind=='matched':
        z=json.loads((ROOT/'evidence'/(entry['key']+'.json')).read_text('utf8'))
        if entry['index'] is not None:z=z['views'][entry['index']]
        u,v=z['size_px']
        return w,round(w*v/u)
    return w,round(w*9/16)
def dest(e,kind,draft=False):
    if draft:return W/'edition-proof'/kind/(e['id']+'.png')
    return ROOT/'renders'/kind/e.get('file',e['id']+'.png')
def make(kind,exe,select=None,draft=False,force=False,cpu=False,tile=1536):
    for e in DATA[kind]:
        key=e['id']
        if select and key not in select:continue
        size=dimensions(e,kind,draft);dst=dest(e,kind,draft)
        files=[BLEND,ROOT/'assets/editions.json']
        if kind=='visions':
            files.extend(ROOT/n for n in ('assets/visions.json','src/vision.py','src/photo_props.py','src/leaves.py'))
        if kind!='large':files+=[ROOT/'src/season.py']
        elif key in ('lakepath','reflect','hero','gilt'):files+=[ROOT/'src/finery.py']
        if key in ('flightfit','westfit','northa','northfield','northcourt','northline','swfront'):files+=[ROOT/'src/early_court.py',ROOT/'src/early_baskets.py',ROOT/'src/field_daylight.py']
        if key=='earlyblue':files+=[ROOT/'src/blossoms.py']
        if key=='lily':files+=[ROOT/'src/dewdrops.py',ROOT/'src/macro_placement.py']
        if kind=='matched' and e['key']=='north-fit':files+=[ROOT/'evidence/north-fit.json']
        if key.startswith('snow'):files+=[ROOT/'src/snowfield.py',ROOT/'assets/snow_height.png']
        if kind=='seasons' and not key.startswith('snow'):files+=[ROOT/'src/leaves.py']
        if not force and valid(dst,size) and dst.stat().st_mtime>max(p.stat().st_mtime for p in files):
            print('OK existing',dst,size,flush=True);continue
        folder=W/('edition-mid' if draft else 'edition-temp')/kind/key
        src=folder/(e['cam']+'.png')
        settings=['--open',str(BLEND),'--out',str(folder),'--width',str(size[0]),
            '--samples','24'if draft else ('248' if kind=='large' else '340'),
            '--threshold','.022'if draft else ('.0082'if kind=='large' else '.0074'),'--cams',e['cam']]
        if kind!='large':settings+=['--edition',('art_' if kind=='visions' else '')+key]
        elif key in ('lakepath','reflect','hero','gilt'):settings+=['--edition','close_'+key]
        if cpu:settings+=['--cpu']
        if not draft and tile:settings+=['--tile',str(tile)]
        invoke(exe,'assemble.py',settings,('rough-'if draft else 'edition-')+kind+'-'+key)
        if not valid(src,size):raise RuntimeError('Image size or freshness check failed: '+str(src))
        dst.parent.mkdir(exist_ok=True,parents=True)
        src.replace(dst)
        print('OK',kind,key,size,flush=True)
def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--job',choices=['all',*DATA],default='all')
    p.add_argument('--select')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--proof',action='store_true')
    p.add_argument('--force',action='store_true')
    p.add_argument('--blender')
    p.add_argument('--tile',type=int,default=1536)
    args=p.parse_args()
    todo=list(DATA)if args.job=='all'else[args.job]
    select=args.select.split(',')if args.select else []
    extra=set(select)-{a['id']for kind in todo for a in DATA[kind]}
    if extra:p.error('Unknown keys '+str(extra))
    for kind in todo:make(kind,locate(args.blender),select,args.proof,args.force,args.cpu,args.tile)
if __name__=='__main__':run()
