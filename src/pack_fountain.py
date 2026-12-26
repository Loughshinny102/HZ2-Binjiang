"""Encode the procedural fountain for the Three.js viewer. No Blender import.

Reads the same seed and construction constants as entry.pool(). Cross-checks
jets, beads, arc radii and ring locations against the authored campus archive.
Default is read-only. --write replaces the JSON literal on the single line
starting with 'const source=' in the sibling fountain.js, preserving all other
bytes, including comments, BOM and line endings. No generated template needed.
"""
from pathlib import Path
import argparse, ast, base64, hashlib, json, math, random, re, struct
import numpy as np

cli=argparse.ArgumentParser(description=__doc__)
mode=cli.add_mutually_exclusive_group()
mode.add_argument('--check',action='store_true',help='check the embedded data only (default)')
mode.add_argument('--write',action='store_true',help='update the sibling fountain.js only if stale')
mode.add_argument('--check-file',type=Path,help='read-only check of another fountain.js')
args=cli.parse_args()
if not __debug__:cli.error('Please run without -O so geometric checks remain active.')
out=Path(__file__).resolve().parent
root=out.parent
def literal(file,name):
    tree=ast.parse((root/'src'/file).read_text(encoding='utf-8'))
    for n in ast.walk(tree):
        if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==name:
            return ast.literal_eval(n.value.args[0] if isinstance(n.value,ast.Call) else n.value)
    raise KeyError(name)
centres=literal('entry.py','spray_centres')
stones=literal('riverstones.py','design')
source=json.loads((root/'evidence/sprays.json').read_bytes())
assert centres==source['offset_in_pool_m'] and len(centres)==17
groups=json.loads((root/'work/campus.json').read_bytes())['groups']
def local(name):
    g=next(q for q in groups if name in q['name'] and '涌泉池' in q['name'])
    with np.load(root/'work/campus.npz') as f:
        p=f[g['key']+'v'].astype('f8')
    t=math.radians(.52)
    c,s=math.cos(t),math.sin(t)
    p[:,:2]=(p[:,:2]-[6.25,35.63])@[[c,-s],[s,c]]
    return p
v=local('泉眼与细沫')
rings=local('石畔涟漪')
tree=ast.parse((root/'src/entry.py').read_text(encoding='utf8'))
pool=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='pool')
spray_line=next(n.lineno for n in ast.walk(pool) if isinstance(n,ast.Assign)
                and getattr(n.targets[0],'id',None)=='spray_centres')
seed=max((n.lineno,ast.literal_eval(n.value.args[0])) for n in ast.walk(pool)
         if isinstance(n,ast.Assign) and n.lineno<spray_line and getattr(n.targets[0],'id',None)=='r'
         and isinstance(n.value,ast.Call) and getattr(n.value.func,'attr','')=='Random')[1]
r=random.Random(seed)
b=bytearray()
cursor=0
err=0
def expect(a,p):
    global err
    err=max(err,float(np.max(np.abs(a-np.asarray(p)))))
    assert err<.00002, (cursor,err,a,p)
def pop(n):
    global cursor
    cursor+=n
    return v[cursor-n:cursor]
def put(fmt,*m):
    b.extend(struct.pack('<'+fmt,*(round(q) for q in m)))
def beads(px,py,pz,radius,scale):
    drop=pop(10)
    expect(drop[0],(x+px,y+py,pz-radius*scale))
    expect(drop[-1],(x+px,y+py,pz+radius*scale))
    put('hhhB',px*50000,py*50000,(pz-.4)*50000,radius*10000)
def ring(nodes,x,y,rx,ry,a,t,theta=0):
    ps=nodes.reshape(-1,2,3).mean(axis=1)
    ph=np.deg2rad(np.linspace(a,t,len(ps)))
    ang=math.radians(theta)
    c,s=math.cos(ang),math.sin(ang)
    e=np.stack([np.cos(ph)*rx,np.sin(ph)*ry],axis=1)@[[c,s],[-s,c]]
    expect(ps[:,:2],e+[x,y])
for j,(x,y) in enumerate(centres):
    expect(pop(24)[:12].mean(axis=0),(x,y,.333))
    expect(pop(24)[12:].mean(axis=0),(x,y,.423))
    h=r.uniform(.142,.264)
    put('H',h*100000)
    dome=pop(119)
    expect(dome[-1,2],.4+h*(.97+.55*.073*math.cos(j*1.327)))
    for k in range(12):
        speed=r.uniform(.69,1.01)*math.sqrt(2*9.81*h)
        duration=2*speed/9.81
        a=r.random()*math.tau
        length=r.uniform(.061,.207)*duration
        dx,dy=length*math.cos(a),length*math.sin(a)
        peak=speed*speed/(2*9.81)
        def ray(f):
            return dx*f+.011*math.sin(6*f+j),dy*f,.405+4*peak*f*(1-f)
        mask=0
        for i,f in enumerate((.1,.24,.39,.54,.69,.82,.93,1.)):
            if i>4 and r.random()<.55:continue
            mask|=1<<i
            expect(pop(10)[1::2].mean(axis=0),np.array(ray(f))+[x,y,0])
        put('HhhB',peak*100000,dx*200000,dy*200000,mask)
        for i in range(7):
            X,Y,Z=ray(r.uniform(.4,1))
            rad=r.uniform(.0031,.012)
            beads(X+r.gauss(0,.022),Y+r.gauss(0,.022),Z+r.gauss(0,.014),rad,1.67)
        for i in range(6):
            rad=r.uniform(.005,.021)
            beads(r.gauss(0,.083),r.gauss(0,.083),.403+r.random()**4*.049,rad,1.26)
    for radius in (.114,.192,.318,.533,.873,1.26):
        a,t=r.uniform(-70,59),r.uniform(137,336)
        ring(pop(50),x,y,radius,radius*.961,a,t)
        put('hH',a*100,t*100)
assert cursor==len(v)
for k,(x,y,rx,ry,rz,z,theta) in enumerate(stones):
    for i,ratio in enumerate((1.057,1.21,1.367)):
        offset=(k*3+i)*108
        ring(rings[offset:offset+108],x,y,rx*ratio,ry*ratio,0,360,theta)
data={'jets':centres,'stones':stones,'pack':base64.b64encode(b).decode('ascii')}
js=(args.check_file or out/'fountain.js').resolve()
if not js.is_file():cli.error(f'Missing module {js}')
if args.write and js.parent!=out:cli.error('Refusing to modify a linked target outside the module directory.')
original=js.read_bytes()
pattern=rb'(?m)^[ \t]*const[ \t]+source[ \t]*=[ \t]*(\{[^\r\n]*\})[ \t]*;[ \t]*(?://[^\r\n]*)?(?=\r?$)'
matches=list(re.finditer(pattern,original))
if len(matches)!=1:cli.error(f'Expected exactly one one-line const source literal in {js.name}')
a,z=matches[0].span(1)
encoded=json.dumps(data,separators=(',',':')).encode('ascii')
digest=hashlib.sha256(encoded).hexdigest()
print(f'Geometry validated at {cursor} spray vertices and {len(rings)} ring vertices. '
      f'Largest checked error {err*1000:.6f} mm. Packed bytes {len(b)}.')
print('Source JSON SHA-256',digest)
if encoded==original[a:z]:
    print('Payload matches. No files changed.')
elif args.write:
    rebuilt=original[:a]+encoded+original[z:]
    js.write_bytes(rebuilt)
    if js.read_bytes()!=rebuilt:raise SystemExit('Re-read failed after updating the inline data.')
    print('Updated only const source in',js.name)
else:
    raise SystemExit('Fountain data differs. Run pack_fountain.py --write alongside fountain.js to rebuild.')
