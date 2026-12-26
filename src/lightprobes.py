"""Dedicated Cycles environment textures for the two polished objects in Three.js."""
from pathlib import Path
from produce import ROOT,W,BLEND,locate,valid,invoke
import json,sys,hashlib
def make(exe,cpu=False):
    d={}
    for night,folder in ((False,'day'),(True,'dusk')):
        target=W/'specular'/folder
        lamps=ROOT/'assets'/'dusk.json'
        names=('hero','leaf')
        todo=[name for name in names if not valid(target/(name+'.png'),(2048,1024)) or
              (target/(name+'.png')).stat().st_mtime<max((ROOT/'src'/'lightprobes.py').stat().st_mtime,(ROOT/'src'/'season.py').stat().st_mtime,lamps.stat().st_mtime)]
        if todo:
            args=['--open',str(BLEND),'--out',str(target),'--width','2048','--samples','84','--threshold','.0165',
                  '--sphere','--edition','interreflections','--cams',','.join(todo)]
            if night:args+=['--relight',str(lamps)]
            if cpu:args.append('--cpu')
            invoke(exe,'assemble.py',args,'probe-'+folder)
        for name in names:
            p=target/(name+'.png')
            assert valid(p,(2048,1024))
            d[folder+'-'+name]=dict(resolution=[2048,1024],sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    print('Ready:',len(d),'local reflections')
    (ROOT/'evidence/specular-probes.json').write_text(json.dumps(d,indent=1),'utf8')
if __name__=='__main__':make(locate(None),'--cpu'in sys.argv)
