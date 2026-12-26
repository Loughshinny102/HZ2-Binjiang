"""Extract 10 m roof-height predictions for an independent campus check.
Optional online utility. Reads two internal GeoTIFF tiles by HTTP byte range.
Uses the original LZW data and the pixel-as-area transform from the source IFD.
The maker and terms are recorded in assets/cnbh.json. No scene geometry is edited.
"""
from pathlib import Path
import struct,json,io,hashlib,sys,re
from PIL import Image
import numpy as np
R=Path(__file__).resolve().parents[1]
D=R/'work/heights';E=R/'assets'
sys.path.insert(0,str(R/'work/geocheck'))
NAME='CNBH10m_X121Y31.tif'
URL='https://zenodo.org/api/records/7064268/files/'+NAME+'/content'
size=335234763
def get(start,count,fn):
    f=D/fn
    if f.is_file() and f.stat().st_size==count:return f.read_bytes()
    import requests
    resp=requests.get(URL,headers={'Range':'bytes=%s-%s'%(start,start+count-1)},timeout=40)
    resp.raise_for_status()
    if resp.status_code!=206 or resp.headers.get('Content-Range')!='bytes %s-%s/%s'%(start,start+count-1,size):
        raise IOError('Zenodo did not return the requested GeoTIFF byte range')
    assert len(resp.content)==count
    f.write_bytes(resp.content);return resp.content
def digest(q):return hashlib.sha256(q).hexdigest()
def read_meta(head):
    assert head[:8]==b'II*\0\x08\0\0\0'
    tags={};n=struct.unpack_from('<H',head,8)[0]
    for i in range(n):
        key,typ,count,arg=struct.unpack_from('<HHII',head,10+i*12)
        sym={2:'s',3:'H',4:'I',12:'d'}[typ]
        fmt='<'+str(count)+sym
        tags[key]=struct.unpack_from(fmt,head,arg if struct.calcsize(fmt)>4 else 18+i*12)
    assert tags[256]==(19496,)and tags[257]==(22517,)and tags[339]==(3,) and tags[258]==(32,)
    assert tags[322]==tags[323]==(256,)and tags[259]==(5,) and tags[317]==(1,)
    assert tags[33550]==(10.,10.,0.)and tags[33922]==(0.,0.,0.,210590.,3544370.,0.)
    assert b'WGS 84 / UTM zone 51N'in tags[34737][0]and 32651 in tags[34735]
    return tags

def decode(raw):
    # Give the TIFF decoder just this one original 256x256 LZW payload with
    # equivalent tags. No resampling, filtering, re-encoding or scaling.
    values={256:256,257:256,258:32,259:5,262:1,277:1,284:1,317:1,322:256,323:256,324:0,325:len(raw),339:3}
    values[324]=len(values)*12+14
    header=struct.pack('<2sHIH',b'II',42,8,len(values))
    for k,v in values.items():header+=struct.pack('<HHII',k,4 if k in (324,325) else 3,1,v)
    with Image.open(io.BytesIO(header+b'\0'*4+raw))as img:
        assert img.size==(256,256) and img.mode=='F'
        return np.asarray(img.copy(),'f4')
def build():
    D.mkdir(exist_ok=True,parents=True)
    head=get(0,65536,NAME+'.head')
    tags=read_meta(head)
    segments=[];tiles=[]
    for key in (6011,6088):
        start=tags[324][key];n=tags[325][key]
        part=get(start,n,str(key)+'.lzw')
        segments.append(dict(index=key,offset=start,size=n,sha256=digest(part)))
        tiles.append(decode(part))
    return np.vstack(tiles),head,segments
def run():
    from pyproj import Transformer
    from osmdata import xy,ll
    tile,h,segments=build()
    col0,row0,width,height=1300,20194,75,49
    iy=row0-78*256;ix=col0-5*256
    clip=tile[iy:iy+height,ix:ix+width]
    assert clip.shape==(height,width) and not np.isinf(clip).any()
    # Store the original grid as row-major values plus every grid intersection
    # in the model's ENU plane. Rendering and verification no longer need PROJ.
    project=Transformer.from_crs(32651,4326,always_xy=True)
    y,x=np.mgrid[row0:row0+height+1,col0:col0+width+1]
    lon,lat=project.transform(210590.+x*10.,3544370.-y*10.)
    east,north=xy(lon,lat)
    coords=np.round(np.stack([east,north],axis=-1),6)
    meta=dict(name='A first Chinese building height at 10 m resolution (CNBH-10 m)',
        author='Wanben Wu, Fudan University',version='V1',observation=2020,
        doi='https://doi.org/10.5281/zenodo.7064268',license='https://creativecommons.org/licenses/by/4.0/',
        source=URL,file=NAME,bytes=size,head_sha256=digest(h),segments=segments,
        crs='EPSG:32651',transform=[10,0,210590,0,-10,3544370],col0=col0,row0=row0,width=width,height=height,
        method='Spatial subset of the published 2020 prediction. No interpolation. Original float32 heights in metres. Corner coordinates transformed from the source UTM grid to the local campus ENU plane, rounded to 1 micrometre. NaN is represented by JSON null. For checking only.',
        cells=[[None if np.isnan(v)else float(v)for v in row]for row in clip],enu_corners=coords.tolist())
    (E/'cnbh.json').write_bytes(json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode('utf8'))
    print('CNBH grid',clip.shape,np.nanmin(clip),np.nanmax(clip),(clip>0).sum(),segments)
if __name__=='__main__':run()

