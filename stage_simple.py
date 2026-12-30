"""Stage a local brand reference and the real madeofjelly layers for one artist."""
from pathlib import Path
import json
import shutil
import subprocess as sp
import sys
from accept_simple import BRANDS

STAGE = Path('.work/redo')
SOURCE = Path('.work/simple/upstream/package')


def stage(slug, example):
    brand = BRANDS[slug]
    key = 'si_' + slug
    if Path('simple/icons', key).exists():
        raise ValueError(f'{key} has already been accepted')
    if not example.isalnum() or not (Path('refs', example)/'source.png').is_file():
        raise ValueError('Choose an original madeofjelly example from refs/')
    source = Path('refs', example)
    official = SOURCE/'icons'/(slug+'.svg')
    assert official.is_file()
    refs, target = STAGE/'refs'/key, STAGE/'icons'/key
    if (refs/'jelly.txt').exists():
        assert (refs/'jelly.txt').read_text().strip() == example
    refs.mkdir(parents=True, exist_ok=True)
    target.mkdir(parents=True, exist_ok=True)
    for p in source.glob('*.png'):
        if p.stem in ('layers', 'source') or p.stem.isdigit():
            shutil.copy2(p, refs/p.name)
    (refs/'jelly.txt').write_text(example+'\n')
    (refs/'brief.txt').write_text(
        f"Assigned {key}, brand {brand['title']}. Simple Icons accent #{brand['hex']}. Real Jelly source {example}.\n")
    sp.run(['rsvg-convert', '-w','448', '-h','448', '--page-width','512', '--page-height','512',
            '--left','32', '--top','32', '--background-color','white', '-o', refs/'official.png', official], check=True)
    print(key, example, brand['title'], brand['hex'])


if __name__ == '__main__':
    if (SOURCE/'data/simple-icons.json').read_bytes() != Path('simple/brands.json').read_bytes():
        raise ValueError('Use the matching Simple Icons release in .work/simple/upstream/')
    for item in sys.argv[1:]:
        stage(*item.split('='))
