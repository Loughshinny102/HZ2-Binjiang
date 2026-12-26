"""Pack the Cycles equirectangulars in a standalone WebGL viewer and export GPano JPEGs."""
from pathlib import Path
import copy
import base64,sys,json,re,html,io,math,time,os
from PIL import Image
from webicons import syms,b64,down
from equirect import forward
root=Path(__file__).resolve().parents[1]
s=root/'src';a=root/'assets';w=root/'work'
trial='test' in sys.argv
interim='interim'in sys.argv
data=json.loads((a/'panorama.json').read_text('utf8'))
base='''<symbol id="plan-icon" viewBox="0 0 24 24"><path d="m3 5 6-2 6 2 6-2v16l-6 2-6-2-6 2Zm6-2v16m6 2V5"/></symbol>
<symbol id="cube" viewBox="0 0 24 24"><path d="m3 6.7 9-4.8 9 4.8v10.6l-9 4.8-9-4.8Zm0 0 9 5.1 9-5.1M12 11.8v9.9"/></symbol>
<symbol id="capture-icon" viewBox="0 0 24 24"><path d="m14.3 4 2 3H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h3.7l2-3Z"/><circle cx="12" cy="13" r="4"/></symbol>
<symbol id="eye" viewBox="0 0 24 24"><path d="M2 12Q12-3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="3.5"/></symbol>
<symbol id="forward" viewBox="0 0 24 24"><path d="m5 14 7-7 7 7m-14 5 7-7 7 7"/></symbol>'''
source=(s/'preview.html').read_text('utf8')
shapes=base+syms+re.search('<symbol id="mark".+?</symbol>',source).group()
def ready(p):
    if not p.is_file():raise FileNotFoundError(p)
    return p
def frames():
    if trial:return {p.stem:p for p in (w/'proof8').glob('*.png')}
    info=json.loads((a/'production.json').read_text('utf8'))
    return {q['key']:root/'renders'/q['file'] for q in info['stills']}
def gpano(d):
    return f"""<x:xmpmeta xmlns:x="adobe:ns:meta/">
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<rdf:Description rdf:about="" xmlns:GPano="http://ns.google.com/photos/1.0/panorama/"
 GPano:UsePanoramaViewer="True" GPano:ProjectionType="equirectangular" GPano:PoseHeadingDegrees="0"
 GPano:InitialViewHeadingDegrees="{d['yaw']%360}" GPano:InitialViewPitchDegrees="{d['pitch']}" GPano:InitialViewRollDegrees="0"
 GPano:InitialHorizontalFOVDegrees="{round(math.degrees(2*math.atan(1.59*math.tan(math.radians(d['fov']*.5)))))}"
 GPano:FullPanoWidthPixels="8192" GPano:FullPanoHeightPixels="4096"
 GPano:CroppedAreaImageWidthPixels="8192" GPano:CroppedAreaImageHeightPixels="4096"
 GPano:CroppedAreaLeftPixels="0" GPano:CroppedAreaTopPixels="0"
 GPano:StitchingSoftware="Blender Cycles -- single equirectangular render" />
</rdf:RDF></x:xmpmeta>""".encode()
def sourcepano(key,evening=False):
    proof=w/('duskproof8' if evening else 'sphereproof8')/(key+'.png')
    full=w/('final-evening' if evening else 'final-spheres')/(key+'.png')
    if trial:return ready(proof)
    if interim:
        if not full.exists():return ready(proof)
        try:
            with Image.open(full)as im:im.verify()
        except (OSError,SyntaxError,ValueError):return ready(proof)
    return ready(full)

# Match each panorama with its most specific location in the real-time model.
target={'hero':'hero','gate':'gate','tower':'place-2','lakepath':'lakepath','wisteria':'place-19',
'music':'place-7','lunch':'place-8','dorm':'place-9','bell':'place-20','corner':'corner',
'layup':'place-14','trackside':'trackside','skywalk':'skywalk','gum':'place-1','bench':'place-22',
'market':'place-23','book':'place-5','eastgate':'place-18',
'leaf':'place-24','westpond':'place-19','xiwen':'place-4','eastdorm':'place-10',
'natatorium':'place-11','faculty':'place-12','northstar':'place-13','volleyball':'place-16'}

def jpeg(src,path,d):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    src.convert('RGB').save(tmp,'JPEG',quality=95,subsampling=0,optimize=True,xmp=gpano(d))
    tmp.replace(path)

def generate():
    images=frames()
    table=a/'cameras.json'
    locs={p['key']:p['pos']for p in json.loads(table.read_text('utf8'))['cameras']}
    pano=root/'panoramas'
    out=w if trial else root/'preview'
    cache=w/('thumbs-webp' if trial else 'spheres-webp')
    cache.mkdir(exist_ok=True)
    assets=out/'detail'
    assets.mkdir(exist_ok=True,parents=True)
    with Image.open(ready(images['ortho'])) as img:
        orth=down(img,(1516,854))
    snippets=[];payload=[];db=copy.deepcopy(data)
    for i,d in enumerate(db):
        shot=d['key']
        d['p']=locs[shot];d['target']=target[shot]
        assert all(any(n['key']==k for n in db)for k in d['links'])
        d['light']=[]
        for ev in (False,True):
            sub='dusk' if ev else 'day'
            name=sub+'-'+shot
            dest=(pano/'dusk' if ev else pano)/d['file']
            p=sourcepano(shot,ev)
            changed=max(p.stat().st_mtime,Path(__file__).stat().st_mtime,(a/'panorama.json').stat().st_mtime)
            with Image.open(p) as img:
                if img.width!=2*img.height:raise ValueError(shot)
                low=trial or (interim and img.width<8192)
                if not low:
                    assert img.size==(8192,4096)
                    if not dest.is_file() or dest.stat().st_mtime<max(changed,(root/'model/HZ2_Binjiang.blend').stat().st_mtime):jpeg(img,dest,d)
                folder=w/'thumbs-webp'if low else cache
                folder.mkdir(exist_ok=True,parents=True)
                lo,hi=folder/(name+'-mini.webp'),folder/(name+'-8k.webp')
                size=min(img.width//2 if low else 4096,img.width)
                if not lo.is_file() or lo.stat().st_mtime<changed:
                    img.resize((size,size//2),Image.Resampling.LANCZOS).save(lo,'WEBP',quality=82,method=4)
                if not hi.is_file() or hi.stat().st_mtime<changed:
                    img.save(hi,'WEBP',quality=83 if low else 91,method=4)
                detail=assets/(name+'.js')
                if interim or not detail.is_file() or detail.stat().st_mtime<hi.stat().st_mtime:
                    # A same-folder classic script is allowed under file:// in
                    # Chromium. A fetch() or a WebGL upload of an external JPEG isn't.
                    detail.write_text("window.hz2Texture('"+name+"','"+b64(hi.read_bytes())+"');\n",encoding='ascii')
                config={'id':name,'thumb':down(forward(img,d),(308,174)),
                        'file':'../'+(p if low else dest).relative_to(root).as_posix(),
                        'width':img.width,'small':size}
                d['light'].append(config)
                snippets.append('<script type="application/octet-stream" id="eq-'+name+'">'+b64(lo.read_bytes())+'</script>')
                payload.append({'name':name,'file':dest.relative_to(root).as_posix(),'embed':lo.stat().st_size,'js':detail.stat().st_size,'px':img.size,'origin':locs[shot]})
                print(name,img.width,hi.stat().st_size,flush=True)
        del d['file'],d['thumb']
    template=(s/'panorama.html').read_text('utf8')
    code=(s/'panorama.js').read_text('utf8')
    template=template.replace('__DEFS__',shapes).replace('__MAP__',orth).replace('__DB__',json.dumps(db,ensure_ascii=False,separators=(',',':'))).replace('__PANO_JS__',code).replace('__PANOS__','\n'.join(snippets))
    if trial:template=template.replace('8K 全景图','全景试片')
    path=out/'HZ2_Panorama.html'
    tmp=path.with_suffix('.html.tmp');tmp.write_text(template,'utf8');tmp.replace(path)
    manifest=out/'360size.json' if trial else w/'360-in-progress.json'if interim else root/'evidence/panorama-files.json'
    manifest.write_text(json.dumps(payload,ensure_ascii=False,indent=1),'utf8')
    print(path.name,path.stat().st_size,flush=True)
if __name__=='__main__':generate()
