"""Shared icons and previews for the two offline views."""
import base64,io
from PIL import Image
icons={
 'sun':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.8 4.8L6.4 6.4M17.6 17.6l1.6 1.6M4.8 19.2l1.6-1.6M17.6 6.4l1.6-1.6"/>',
 'eve':'<path d="M3 15h18M6 19h12M8 15a4 4 0 0 1 8 0M12 4v3M4.7 8l1.9 1.8M19.3 8l-1.9 1.8"/>',
 'gallery':'<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8" cy="9" r="1.65"/><path d="m3.6 17 5-4 3 2 4.2-4.5 5 5.2"/>',
 'pin':'<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.7"/>',
 'stack':'<path d="m12 3 10 5-10 5L2 8Zm-10 9 10 5 10-5M2 16l10 5 10-5"/>',
 'plus':'<path d="M4 12h16M12 4v16"/>','minus':'<path d="M4 12h16"/>',
 'orbit':'<path d="M18 11l4 2 1-4m-1 4c0-3-5-5-10-5S2 10 2 13s4 5 10 5c3 0 5-1 6-2M12 3v6m0 7v5"/>',
 'reset':'<path d="M4.2 4.2V10h5.7M4.4 9.7a8.38 8.38 0 1 1-.06 5"/>',
 'expand':'<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
 'x':'<path d="m5 5 14 14M5 19 19 5"/>','open':'<path d="M14 4h6v6M20 4 9 15M10 5H5v14h14v-5"/>',
 'left':'<path d="M15 5 8 12l7 7"/>','right':'<path d="m9 5 7 7-7 7"/>',
 'info':'<circle cx="12" cy="12" r="9.4"/><path d="M12 11v5M12 7.9v.3"/>'}
syms=''.join('<symbol id="i-'+k+'" viewBox="0 0 24 24">'+v+'</symbol>'for k,v in icons.items())
def b64(data):return base64.b64encode(data).decode()
def down(im,size):
    pic=im.copy();pic.thumbnail(size,Image.Resampling.LANCZOS)
    out=io.BytesIO();pic.save(out,'WEBP',quality=88 if size[0]>300 else 79,method=4)
    return 'data:image/webp;base64,'+b64(out.getvalue())

