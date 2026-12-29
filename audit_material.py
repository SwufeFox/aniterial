"""Read-only checks on completed works, catalog relationships and source layers."""
import csv
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree
from PIL import Image
from svg_scope import check_inline_names

def committed_files():
    listing = subprocess.check_output(
        ['git','ls-tree','-r','HEAD','--','icons','refs']
    ).decode().splitlines()
    return {line.split('\t')[1]:line.split()[2] for line in listing}

def records(path):
    with Path(path).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

def audit():
    rows = records('material/catalog.csv')
    catalog = {r['name']:r for r in rows}
    assert len(catalog)==len(rows)==2276
    plan = records('material/plan.csv')
    assignments = {item['name']:item for item in plan}
    assert len(assignments)==len(plan)
    pairs = [s.split() for s in Path('material/aliases.txt').read_text().splitlines()]
    aliases = {alias:canonical for canonical,alias in pairs}
    assert len(aliases)==len(pairs)
    assert not aliases.keys() & assignments.keys()
    for name,canonical in aliases.items():
        assert canonical not in aliases and catalog[canonical]['icon']==catalog[name]['icon'],name
        assert catalog[name]['alias_of']==(canonical if catalog[name]['icon'] else ''),name
    accepted = [r for r in rows if r['icon']]
    primary = {r['icon']:r['name'] for r in accepted if not r['alias_of']}
    assert len(primary)==sum(not r['alias_of'] for r in accepted)
    assert all(not r['alias_of'] or (aliases.get(r['name'])==r['alias_of']==primary[r['icon']]) for r in rows)
    assert set(catalog)==set(assignments)|set(aliases)|set(primary.values())

    blobs = committed_files()
    works = {path.split('/')[1] for path in blobs if path.startswith('icons/')}
    first = set(Path('queue.txt').read_text().split())
    assert len(first)==100 and first | set(primary)==works
    examples = {item['jelly'] for item in plan}
    for sample in examples:
        assert f'refs/{sample}/source.png' in blobs and f'refs/{sample}/layers.png' in blobs,sample
    preview = Path('material/gallery.js').read_text().split('const gallery = ',1)[1]
    gallery = json.loads(preview)
    assert set(gallery)==works
    check_inline_names(Path('icons')/work/'icon.svg' for work in sorted(works))
    unique = {}
    for work in sorted(works):
        src = f'refs/{work}'
        for layer in ['concept.png','parts.png','icon.svg','icon.png']:
            filename = f'icons/{work}/{layer}'
            oid = blobs[filename]
            if layer in ['concept.png','parts.png']:
                assert oid not in unique,(filename,unique.get(oid))
                unique[oid] = filename
                with Image.open(filename) as im:
                    assert im.format=='PNG' and min(im.size)>=512,filename
                    im.verify()
            elif layer=='icon.svg':
                root = ElementTree.parse(filename).getroot()
                assert root.get('viewBox','').split()==['0','0','24','24'],filename
                assert root.get('width')==root.get('height')=='128',filename
                assert 'prefers-reduced-motion' in Path(filename).read_text(),filename
            else:
                with Image.open(filename) as im:
                    assert im.size==(512,512) and 'A' in im.getbands() and im.getbbox(),filename
                    assert im.getchannel('A').getextrema()==(0,255),filename
        assert src+'/layers.png' in blobs and src+'/source.png' in blobs,work
        assert any(Path(src).glob('[0-9]*.png')),work
        related = [r['name'] for r in accepted if r['icon']==work]
        assert sorted(related)==sorted(gallery[work][1:]),work
        if work not in primary:
            continue
        name = primary[work]
        assert gallery[work][1]==name,name
        if work in first:
            continue
        jelly = Path(src+'/jelly.txt').read_text().strip()
        category = int(Path(src+'/category.txt').read_text())
        assert src+'/official.png' in blobs and 1<=category<=7 and gallery[work][0]==category,work
        if name in assignments:
            task = assignments[name]
            assert jelly==task['jelly'] and category==int(task['category']),name
        assert jelly in examples,work
        for path in (Path('refs')/jelly).glob('*.png'):
            assert blobs[str(path)]==blobs[src+'/'+path.name],(work,path.name)
    print(f'{len(works)} works, {len(accepted)}/{len(rows)} official names, '
          f'{len(accepted)-len(primary)} aliases, {len(rows)-len(accepted)} remaining')
    print(f'{len(unique)} distinct concept and parts files, {len(examples)} Jelly sources, '
          f'{len(set(assignments)-set(primary.values()))} independent works remaining')

if __name__=='__main__':
    audit()
