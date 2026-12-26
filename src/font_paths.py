"""Locate builder-supplied fonts. No font files are copied into the project.

HZ2_FONT_DIR selects a directory with the filenames below. Use an absolute
path when starting Blender from a different directory. The default matches
the original Windows build. Different fonts can change the mesh and layout.
"""
import os
from pathlib import Path

MODEL_FONTS={'kai':'simkai.ttf','script':'STXINGKA.TTF','hei':'simhei.ttf','num':'arialbd.ttf'}
PDF_FONTS={'H':'msyhbd.ttc','T':'msyh.ttc','X':'Deng.ttf','E':'segoeui.ttf','EB':'segoeuib.ttf','N':'segoeuisl.ttf'}

def font_dir():
    custom=os.environ.get('HZ2_FONT_DIR')
    if custom:return Path(custom).expanduser().resolve()
    return Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'

def font_files(names):
    directory=font_dir()
    files={key:directory/name for key,name in names.items()}
    missing=[p.name for p in files.values() if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing fonts in {directory}: {', '.join(missing)}. "
            "Set HZ2_FONT_DIR to your licensed font directory and run "
            "'python src/rebuild.py environment' to check the filenames.")
    return files
