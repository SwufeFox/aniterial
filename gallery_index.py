"""Keep the file:// preview in sync with accepted icon names and categories."""
from pathlib import Path
import csv
import json
import re
import subprocess as sp

INDEX = Path('material/gallery.js')

def rebuild(names):
    entries = {}
    history = sp.check_output(['git','log','--reverse','--no-renames','--format=',
                               '--diff-filter=A','--name-only','--','icons/*/icon.svg'])
    order = dict.fromkeys(Path(f).parent.name for f in history.decode().splitlines() if f)
    for name in [n for n in order if n in names] + sorted(names - order.keys()):
        if not re.fullmatch('[a-zA-Z0-9_-]+', name):
            raise ValueError(name)
        group = Path('refs') / name / 'category.txt'
        entries[name] = [int(group.read_text()) if group.exists() else 0]
    with open('material/catalog.csv') as f:
        for row in sorted(csv.DictReader(f),key=lambda r:bool(r['alias_of'])):
            if row['icon']:
                entries[row['icon']].append(row['name'])
    lines = [f'  {json.dumps(k)}: {json.dumps(v)}' for k,v in entries.items()]
    INDEX.write_text('// Built by gallery_index.py for local preview.\nconst gallery = {\n' +
                     ',\n'.join(lines) + '\n}\n')

def accepted_names():
    tracked = sp.check_output(['git','ls-tree','-r','--name-only','HEAD','icons']).decode()
    files = set(tracked.splitlines())
    return {p.split('/')[1] for p in files
            if re.fullmatch('icons/[a-zA-Z0-9_-]+/icon[.]svg',p) and p[:-3]+'png' in files}

if __name__ == '__main__':
    rebuild(accepted_names())
