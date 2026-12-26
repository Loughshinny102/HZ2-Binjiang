"""Fast contact sheets for checking the selected camera set before the full-size renders.
Run after geometry and native. All outputs go to work. Never modifies the packed scene.
"""
from pathlib import Path
from produce import invoke,locate,BLEND,PROD,PANO,ROOT,W,PAIRED,valid
import argparse,json,sys,subprocess,os
from PIL import Image,ImageStat

def proofs(group,opts):
    spec={
        'views':(PROD['keep'],832,23,[],10,'proof8'),
        'pair':(PAIRED,816,20,['--relight','assets/dusk.json'],5,'pairproof8'),
        'tour':([q['key'] for q in PANO],1792,17,['--sphere'],6,'sphereproof8'),
        'dusk':([q['key'] for q in PANO],1792,17,['--sphere','--relight','assets/dusk.json'],6,'duskproof8')
    }
    names,w,s,args,batch,output=spec[group]
    dest=W/output
    dest.mkdir(exist_ok=True,parents=True)
    if opts.keys:names=[k for k in names if k in opts.keys.split(',')]
    dim=w,w//2 if '--sphere'in args else round(w*.5625)
    def check(key):
        path=dest/(key+'.png')
        assert valid(path,dim),key
        with Image.open(path) as im:
            v=ImageStat.Stat(im.convert('L'))
            print('proof',key,round(v.mean[0],2),round(v.stddev[0],2),flush=True)
            if v.mean[0]<6. or v.stddev[0]<6.:raise IOError('Check for occlusion '+key)
    left=[n for n in names if opts.force or not valid(dest/(n+'.png'),dim)]
    for i in range(0,len(left),batch):
        cams=','.join(left[i:i+batch])
        flags=['--open',str(BLEND),'--out',str(dest),'--width',str(w),'--samples',str(s),'--cams',cams,*args]
        if opts.cpu:flags.append('--cpu')
        invoke(locate(opts.blender),'assemble.py',flags,'proof-'+group+'-'+left[i],check)
    for k in names:assert valid(dest/(k+'.png'),dim)
    print(group,len(names),'views checked',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('group',nargs='+',choices=['views','pair','tour','dusk'])
    p.add_argument('--blender')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--force',action='store_true')
    p.add_argument('--keys')
    o=p.parse_args()
    for q in o.group:proofs(q,o)

