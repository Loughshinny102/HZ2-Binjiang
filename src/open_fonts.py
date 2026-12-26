# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline preparation of open fonts for Blender and ReportLab.

Install fonttools==4.65.0 in the build Python, then run:
    python -B src/open_fonts.py
    python -B src/open_fonts.py --verify
Enable the profile for rebuild.py by setting HZ2_FONT_PROFILE=open.
No system fonts are installed. Only work/open-fonts contains derived data.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

from font_paths import ROOT, OPEN_MODEL, OPEN_PDF, OPEN_WEIGHTS

# Original TTFs and the accompanying SIL Open Font Licenses, byte-for-byte.
# https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl
VF = 'fonts/notosanssc/NotoSansSC[wght].ttf'
INPUTS = {
    VF: 'a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da',
    'fonts/notosanssc/OFL.txt': '1c05c68c34f9708415aada51f17e1b0092d2cea709bf4a94cd38114f9e73d7d9',
    OPEN_MODEL['kai']: '4fcc5aec11cbbf737b0cfab7b63796f7f280087a7a656b2f13342cd5e5318d95',
    'fonts/lxgwwenkaitc/OFL.txt': '4fff27d35db0e22cd81d58da6f20e09f415cf354a3338e3cf1fc0eb9222c7174',
    OPEN_MODEL['script']: '6d2546bb189c732a8ca29af9e22457b152387d158aa459e4ac2ce1e51788b7fb',
    'fonts/mashanzheng/OFL.txt': 'd7bdb1cee215b689e23c2f95672a6084c790542170648267a55114103d756a08',
}
CACHE = ROOT / 'work/open-fonts'


def digest(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()


def check_inputs():
    for filename, expected in INPUTS.items():
        path = ROOT / filename
        if not path.is_file() or digest(path) != expected:
            raise SystemExit(f'Missing or changed OFL input: {filename}. Restore the original file from the repository.')


def inspect_font(filename, weight, font_class):
    with font_class(filename, lazy=True) as font:
        if 'glyf' not in font or 'fvar' in font or 'gvar' in font:
            raise ValueError(f'Expected a static TrueType font: {filename}')
        if font['OS/2'].usWeightClass != weight:
            raise ValueError(f'Unexpected font weight: {filename}')
        chars = set(font.getBestCmap())
        if not set(map(ord, '杭州第二中学ABCxyz0123456789')) <= chars:
            raise ValueError(f'Unexpected character coverage: {filename}')
        return chars


def prepare(verify=False, force=False):
    check_inputs()
    try:
        import fontTools
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
    except ImportError as exc:
        raise SystemExit('Install in the build Python with: python -m pip install fonttools==4.65.0') from exc
    record = CACHE / 'instances.json'
    recipe = {'input': INPUTS[VF], 'fonttools': fontTools.__version__, 'weights': list(OPEN_WEIGHTS)}
    try:
        old = json.loads(record.read_bytes())
    except (OSError, ValueError):
        old = {}
    old_files = old.get('sha256', {}) if old.get('recipe') == recipe else {}
    if not verify:
        CACHE.mkdir(parents=True, exist_ok=True)
    written = {}
    coverage = {}
    for weight, filename in OPEN_WEIGHTS.items():
        path = ROOT / filename
        ready = path.is_file() and old_files.get(filename) == digest(path)
        if not ready or force:
            if verify:
                raise SystemExit(f'Missing or outdated {filename}. Run python -B src/open_fonts.py')
            print('Preparing', filename, flush=True)
            with tempfile.TemporaryDirectory(dir=CACHE, prefix='build-') as stage:
                output = Path(stage) / path.name
                with TTFont(ROOT / VF, recalcTimestamp=False) as variable:
                    font = instantiateVariableFont(variable, {'wght': weight}, inplace=True,
                                                   optimize=False, updateFontNames=True, static=True)
                    font.save(output)
                inspect_font(output, weight, TTFont)
                output.replace(path)
        coverage[filename] = inspect_font(path, weight, TTFont)
        written[filename] = digest(path)
    for filename in (OPEN_MODEL['kai'], OPEN_MODEL['script']):
        coverage[filename] = inspect_font(ROOT / filename, 400, TTFont)
    if not verify and (old_files != written or force):
        with tempfile.TemporaryDirectory(dir=CACHE, prefix='record-') as stage:
            temp = Path(stage) / record.name
            temp.write_bytes((json.dumps({'recipe': recipe, 'sha256': written}, indent=2) + '\n').encode('utf8'))
            temp.replace(record)
    # A fresh clone has no campus geometry yet. When it exists, verify every
    # model label against the selected face, including full-width spacing.
    campus = ROOT / 'work/campus.json'
    if campus.is_file():
        labels = json.loads(campus.read_bytes())['labels']
        for label in labels:
            chars = coverage[OPEN_MODEL.get(label[8], OPEN_MODEL['kai'])]
            missing = sorted(set(map(ord, label[0])) - chars)
            if missing:
                raise ValueError(f'Missing glyphs in {label[8]}: {missing}')
        print('Model labels checked:', len(labels))
    if any(name not in coverage for name in OPEN_PDF.values()):
        raise ValueError('Missing PDF font face')
    print('OFL fonts ready. Enable HZ2_FONT_PROFILE=open in your build environment.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument('--verify', action='store_true', help='check without writing files')
    flags.add_argument('--force', action='store_true', help='regenerate local instances')
    args = parser.parse_args()
    prepare(args.verify, args.force)
