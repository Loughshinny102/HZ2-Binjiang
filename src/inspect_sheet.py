"""Local viewing utility. Diagnostic contact sheets only, excluded from deliverables."""
import sys,glob,math
from PIL import Image,ImageDraw, ImageFont
from font_paths import ROOT, OPEN, OPEN_MODEL, font_dir
names=sorted([f for a in sys.argv[5:] for f in glob.glob(a)])
w,h,n=map(int,sys.argv[2:5]);canvas=Image.new('RGB',(w*n,(h+25)*math.ceil(len(names)/n)),'#dedede')
font_path=font_dir()/'arial.ttf'
if OPEN or not font_path.is_file():font_path=ROOT/OPEN_MODEL['kai']
font=ImageFont.truetype(str(font_path),13)
d=ImageDraw.Draw(canvas)
for i,f in enumerate(names):
    x=(i%n)*w;y=(i//n)*(h+25)
    try:
        p=Image.open(f);p.thumbnail((w-2,h),Image.Resampling.LANCZOS)
        canvas.paste(p,(x+(w-p.width)//2,y+(h-p.height)//2))
        d.text((x+3,y+h+2),str(i)+' '+f.replace(chr(92),'/').split('/')[-1].split('.')[0][:31],fill='#191919',font=font)
    except: print(f)
canvas.save(sys.argv[1],quality=90)
