"""After visual review, commit an individual new icon. Never generate geometry here."""
from pathlib import Path
import csv,shutil,subprocess as sp,sys
from xml.etree import ElementTree as ET

def accept(name,category):
    catalog = Path('material/catalog.csv')
    original = catalog.read_bytes()
    assert original == sp.check_output(['git','show','HEAD:material/catalog.csv'])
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
            assert list(rows[alias].values())[1:6] == list(rows[name].values())[1:6]
            rows[alias].update(icon=key, alias_of=canonical)
    with catalog.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[name]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows.values())
    paths=[catalog,output,sample]
    sp.run(['git','add','--',*paths],check=True)
    sp.run(['git','commit','-qm','Add animated Material '+name+' with Jelly reference artwork','--',*paths],check=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        accept(*arg.split('='))
