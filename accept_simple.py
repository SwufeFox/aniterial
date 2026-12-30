"""Accept reviewed, handmade brand icons one at a time. Never generate geometry."""
from pathlib import Path
import colorsys
import json
import shutil
import subprocess as sp
import sys
from xml.etree import ElementTree
from svg_scope import check_inline_names

ROOT = Path('simple')
INDEX = ROOT / 'gallery.js'
BRANDS = {r['slug']: r for r in json.loads((ROOT/'brands.json').read_text())}
PREFIX = 'const simpleIcons = '


def color_group(code):
    """Group by the upstream brand color, independent of the illustration palette."""
    h, s, v = colorsys.rgb_to_hsv(*(c/255 for c in bytes.fromhex(code)))
    if s < 0.14 or v < 0.15:
        return 8
    hue = 360*h
    for group, upper in enumerate((14, 42, 68, 168, 254, 294, 342), 1):
        if hue < upper:
            return group
    return 1


def accept(slug):
    brand = BRANDS[slug]
    key = 'si_' + slug
    original = sp.check_output(['git', 'show', f'HEAD:{INDEX}'])
    assert INDEX.read_bytes() == original
    entries = json.loads(original.decode().removeprefix(PREFIX))
    assert key not in entries
    stage = Path('.work/redo')
    refs, icon = stage/'refs'/key, stage/'icons'/key
    assets = ['concept.png', 'parts.png', 'icon.svg', 'icon.png']
    assert all((refs/p).is_file() for p in ('jelly.txt', 'source.png', 'layers.png', 'official.png'))
    assert all((icon/p).is_file() for p in assets)
    assert ElementTree.parse(icon/'icon.svg').getroot().get('viewBox').split() == ['0','0','24','24']
    assert (icon/'icon.png').stat().st_mtime_ns >= (icon/'icon.svg').stat().st_mtime_ns
    assert (icon/'concept.png').read_bytes() != (icon/'parts.png').read_bytes()
    target, sample = ROOT/'icons'/key, ROOT/'refs'/key
    assert not target.exists() and not sample.exists()
    check_inline_names([*Path('icons').glob('*/icon.svg'), *(ROOT/'icons').glob('*/icon.svg'), icon/'icon.svg'])
    target.mkdir(parents=True)
    for f in assets:
        shutil.copy2(icon/f, target/f)
    # The original brand glyph is a local reference only.
    shutil.copytree(refs, sample, ignore=shutil.ignore_patterns('official.png'))
    entries[key] = dict(brand, group=color_group(brand['hex']), jelly=(refs/'jelly.txt').read_text().strip())
    lines = [json.dumps(k) + ':' + json.dumps(v, ensure_ascii=False, separators=(',',':')) for k,v in entries.items()]
    INDEX.write_text(PREFIX + '{\n' + ',\n'.join(lines).replace('<', r'\u003c') + '\n}\n')
    paths = [INDEX, sample, target]
    sp.run(['git', 'add', '--', *paths], check=True)
    sp.run(['git', 'commit', '-qm', 'Add animated '+brand['title']+' to Simple Icons', '--', *paths], check=True)


if __name__ == '__main__':
    for slug in sys.argv[1:]:
        accept(slug)
