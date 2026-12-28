"""Stage a single official target with a first-batch Jelly example. No drawing or publishing."""
from pathlib import Path
import shutil
import sys
from material_refs import render, rows

stage = Path('.work/redo')
def prepare(name, jelly):
    if name not in rows or rows[name]['icon']:
        raise ValueError('Expected an unmapped official name')
    if not jelly.isalnum():
        raise ValueError('Expected a Jelly icon name')
    sample = Path('refs') / jelly
    if not sample.exists():
        sample = stage / 'refs' / jelly
    if not (sample/'layers.png').exists():
        raise FileNotFoundError('Missing Jelly source: ' + jelly)
    dest = stage/'refs'/('mi_'+name)
    dest.mkdir(parents=True, exist_ok=True)
    marker = dest/'jelly.txt'
    if marker.exists() and marker.read_text().strip()!=jelly:
        raise ValueError('Existing staged reference differs')
    (stage/'icons'/('mi_'+name)).mkdir(parents=True, exist_ok=True)
    for p in sample.glob('*.png'):
        if p.name in ('source.png','layers.png') or p.stem.isdigit():
            shutil.copy2(p, dest / p.name)
    marker.write_text(jelly+'\n')
    render(name).save(dest/'official.png')
if __name__=='__main__':
    for item in sys.argv[1:]:
        prepare(*item.split('='))
