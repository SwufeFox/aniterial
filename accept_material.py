"""After visual review, commit an individual new icon. Never generate geometry here."""
from pathlib import Path
import gallery_index
from svg_scope import check_inline_names
import csv,shutil,subprocess as sp,sys
from xml.etree import ElementTree as ET

def accept(name,category):
    catalog = Path('material/catalog.csv')
    original = catalog.read_bytes()
    assert original == sp.check_output(['git','show','HEAD:material/catalog.csv'])
    assert gallery_index.INDEX.read_bytes() == sp.check_output(['git','show','HEAD:'+str(gallery_index.INDEX)])
    rows = {r['name']:r for r in csv.DictReader(original.decode().splitlines())}
    assert name not in {line.split()[1] for line in Path('material/aliases.txt').read_text().splitlines()}
    assert not rows[name]['icon'] and category in '1234567' and len(category)==1
    key='mi_'+name
    stage=Path('.work/redo')
    refs=stage/'refs'/key
    icon=stage/'icons'/key
    assert all((refs/f).is_file() for f in ('jelly.txt','source.png','layers.png','official.png'))
    assert all((icon/f).is_file() for f in ('concept.png','parts.png','icon.svg','icon.png'))
    assert ET.parse(icon/'icon.svg').getroot().get('viewBox').split()==['0','0','24','24']
    assert (icon/'icon.png').stat().st_mtime_ns >= (icon/'icon.svg').stat().st_mtime_ns
    output=Path('icons')/key
    sample=Path('refs')/key
    assert not output.exists() and not sample.exists()
    check_inline_names([*Path('icons').glob('*/icon.svg'), icon/'icon.svg'])
    output.mkdir()
    for f in ('concept.png','parts.png','icon.svg','icon.png'):
        shutil.copy2(icon/f,output/f)
    shutil.copytree(refs,sample)
    (sample/'category.txt').write_text(category+'\n')
    rows[name]['icon']=key
    # Pairs checked against official glyphs and the names' meanings.
    for line in Path('material/aliases.txt').read_text().splitlines():
        canonical, alias = line.split()
        if canonical == name:
            assert not rows[alias]['icon']
            assert alias != name and not rows[name]['alias_of']
            rows[alias].update(icon=key, alias_of=canonical)
    with catalog.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[name]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows.values())
    gallery_index.rebuild(gallery_index.accepted_names() | {key})
    paths=[catalog,output,sample,gallery_index.INDEX]
    sp.run(['git','add','--',*paths],check=True)
    sp.run(['git','commit','-qm','Add animated Material '+name+' with Jelly reference artwork','--',*paths],check=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        accept(*arg.split('='))
