"""Rectilinear projections and consistency checks for the Cycles panoramas.

The centre of the equirectangular is world +Y (north), horizontal bearing
clockwise, positive pitch up. Aspect conventions match panorama.js exactly.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import math,io,sys,json
import cv2
ROOT=Path(__file__).resolve().parents[1]
def project(im,w,h,yaw,pitch,fov):
    """Gnomonic pinhole view. Distinct top/bottom limits and wrapping longitude."""
    th=math.radians(yaw);ph=math.radians(pitch)
    sh,ch=math.sin(th),math.cos(th);sv,cv=math.sin(ph),math.cos(ph)
    scale=np.float32(2*math.tan(math.radians(fov/2))/h)
    u=(np.arange(w,dtype=np.float32)+.5-.5*w)[None,:]*scale
    v=(.5*h-np.arange(h,dtype=np.float32)-.5)[:,None]*scale
    x=sh*(cv-sv*v)+ch*u;y=ch*(cv-sv*v)-sh*u;z=sv+cv*v
    a=((np.arctan2(x,y)*np.float32(1/(2*math.pi))+.5)*im.width-.5).astype('float32')
    b=((.5-np.arctan2(z,np.hypot(x,y))*np.float32(1/math.pi))*im.height-.5).astype('float32')
    pix=cv2.remap(np.asarray(im),a,np.clip(b,0,im.height-1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    return Image.fromarray(pix)
def forward(im,d,w=640,h=360):
    return project(im,w,h,d['yaw'],d['pitch'],d['fov'])
if __name__=='__main__':
    tag=sys.argv[1] if len(sys.argv)>1 else 'sphere2'
    dst=ROOT/'work'/('foyer-'+tag);dst.mkdir(exist_ok=True)
    for d in json.loads((ROOT/'assets/panorama.json').read_text('utf8')):
        p=ROOT/'work'/tag/(d['key']+'.png')
        if not p.is_file():continue
        with Image.open(p) as src:
            forward(src,d,922,518).save(dst/(d['key']+'.jpg'),quality=94)

