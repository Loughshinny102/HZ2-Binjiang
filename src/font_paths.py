"""Resolve the local typesetting profile. No fontTools or network access here.

By default the Windows production fonts and HZ2_FONT_DIR behave as before.
With HZ2_FONT_PROFILE=open, use only OFL originals and local static instances.
Run python -B src/open_fonts.py once in each new open build directory.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPEN = os.environ.get('HZ2_FONT_PROFILE', '').strip().lower() == 'open'
OPEN_WEIGHTS = {300: 'work/open-fonts/NotoSansSC-Light.ttf',
                400: 'work/open-fonts/NotoSansSC-Regular.ttf',
                700: 'work/open-fonts/NotoSansSC-Bold.ttf'}
OPEN_MODEL = {'kai': 'fonts/lxgwwenkaitc/LXGWWenKaiTC-Regular.ttf',
              'script': 'fonts/mashanzheng/MaShanZheng-Regular.ttf',
              'hei': OPEN_WEIGHTS[700], 'num': OPEN_WEIGHTS[700]}
OPEN_PDF = {'H': OPEN_WEIGHTS[700], 'T': OPEN_WEIGHTS[400],
            'X': OPEN_WEIGHTS[400], 'E': OPEN_WEIGHTS[400],
            'EB': OPEN_WEIGHTS[700], 'N': OPEN_WEIGHTS[300]}

if OPEN:
    MODEL_FONTS, PDF_FONTS = OPEN_MODEL, OPEN_PDF
else:
    MODEL_FONTS={'kai':'simkai.ttf','script':'STXINGKA.TTF','hei':'simhei.ttf','num':'arialbd.ttf'}
    PDF_FONTS={'H':'msyhbd.ttc','T':'msyh.ttc','X':'Deng.ttf','E':'segoeui.ttf','EB':'segoeuib.ttf','N':'segoeuisl.ttf'}

def font_dir():
    if OPEN:return ROOT
    custom=os.environ.get('HZ2_FONT_DIR')
    if custom:return Path(custom).expanduser().resolve()
    return Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'

def font_files(names):
    directory=font_dir()
    files={key:directory/name for key,name in names.items()}
    missing=list(dict.fromkeys(p.name for p in files.values() if not p.is_file()))
    if missing:
        advice = ("Keep the fonts/ directory and run 'python -B src/open_fonts.py'." if OPEN else
                  "Set HZ2_FONT_DIR to your licensed font directory or prepare the OFL "
                  "fonts with 'python -B src/open_fonts.py' and set HZ2_FONT_PROFILE=open.")
        raise FileNotFoundError(
            f"Missing fonts in {directory}: {', '.join(missing)}. "
            f"{advice} Run 'python src/rebuild.py environment' to check the filenames.")
    return files
