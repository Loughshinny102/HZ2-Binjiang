"""Derive candidate leaf fall from the exposed-surface raster and tree transforms."""
from pathlib import Path
import numpy as np,math,json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1]
def surface():
    grid=np.asarray(Image.open(R/'assets/snow_height.png'))[::-1]
    db=json.loads((R/'work/campus.json').read_text('utf8'))
    stops={'early':'tulip','earlybank':'westpond','earlyarch':'walk','earlyblue':'northstar',
           'harvest':'eastdorm','harvestgold':'natatorium','harvestyard':'xiwen'}
    sources={}
    for label,k in stops.items():
        a=next(q for q in db['cameras']if q['key']==k)
        pos=np.array(a['pos'][:2]);look=np.array(a['look'][:2])-pos;look/=np.linalg.norm(look)
        spring=label.startswith('early')
        gen=np.random.default_rng(9183+sum(ord(t)for t in label))
        leaves=[]
        for t,x,y,z,h,w,ang,seed,col in db['plants']:
            p=np.array([x,y]);v=p-pos
            if np.linalg.norm(v)>42:continue
            if spring and t not in ('cherry','blossom'):continue
            if not spring and (h<3.51 or t not in ('cam0','cam1','cam2','platanus','cherry','orange','oak','tree')):continue
            count=round(97*w if spring else (67.8 if t in ('platanus','cherry','orange')else 20.6)*w)
            for j in range(count):
                ratio=gen.uniform(.162,.35)
                off=gen.normal(0.,w*ratio+.866,2)
                u=p+off;d=np.linalg.norm(u-pos)
                if d>37 or d<.44 or np.dot(u-pos,look)/d<.11:continue
                i=math.floor((u[0]+208)*8);r=math.floor((u[1]+32)*8)
                if i<2 or i>=grid.shape[1]-2 or r<2 or r>=grid.shape[0]-2:continue
                a=grid[r-1:r+2,i-1:i+2]
                g=a[1,1]*.001
                if g<.006 or g>1.7 or int(a.max())-int(a.min())>14:continue
                # Matching nearby depth avoids leaves floating over steps and garden edges.
                if not spring and gen.random()<.12:continue
                leaves.append([*u,float(g+.003),gen.uniform(.015,.035)if spring else gen.uniform(.061,.148),
                               gen.uniform(-math.pi,math.pi),gen.uniform(-.04,.04),gen.uniform(-.061,.061),int(gen.integers(0,4))])
            for j in range(round(min(23,w*3.64)if spring else min(9,w*1.122))):
                u=p+gen.normal(0.,w*.298+.94,2)
                d=float(np.linalg.norm(u-pos))
                if d<2.25 or d>25 or np.dot(u-pos,look)/d<.114:continue
                ss=float(gen.uniform(.017,.031)if spring else gen.uniform(.073,.128))
                g=float(gen.uniform(.431,max(.68,z+.837*h)))
                leaves.append([*u,g,ss,gen.uniform(-math.pi,math.pi),gen.uniform(-2.27,2.27),gen.uniform(-2.74,2.74),int(gen.integers(0,4))])
        a=np.array(leaves,'<f4').reshape(-1,8)
        sources[label]=a
        print(label,a.shape[0])
    np.savez_compressed(R/'assets/season-seeds.npz',**sources)
if __name__=='__main__':surface()

