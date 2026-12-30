"""Read-only integrity checks for the brand gallery, including its source studies."""
from pathlib import Path
from xml.etree import ElementTree
import json
import subprocess as sp
from PIL import Image
from accept_simple import BRANDS, INDEX, PREFIX, ROOT, color_group
from svg_scope import check_inline_names


def audit():
    records = json.loads(INDEX.read_text().removeprefix(PREFIX))
    assert len(BRANDS) == 3480
    for subdir in ('refs', 'icons'):
        assert {d.name for d in (ROOT/subdir).iterdir() if d.is_dir()} == set(records)
    git_files = {}
    for line in sp.check_output(['git', 'ls-tree', '-r', 'HEAD', 'simple']).decode().splitlines():
        fields, path = line.split('\t', 1)
        git_files[Path(path)] = fields.split()[2]
    studies = set()
    paths = list(Path('icons').glob('*/icon.svg'))
    for key, record in records.items():
        brand = BRANDS[record['slug']]
        assert key == 'si_' + brand['slug']
        art, refs = ROOT/'icons'/key, ROOT/'refs'/key
        jelly = (refs/'jelly.txt').read_text().strip()
        assert record == dict(brand, group=color_group(brand['hex']), jelly=jelly), key
        layers = [p for p in Path('refs', jelly).glob('*.png') if p.stem.isdigit() or p.stem in ('source', 'layers')]
        assert len(layers) >= 3, key
        for layer in layers:
            assert (refs/layer.name).read_bytes() == layer.read_bytes(), (key, layer)
        assert not (refs/'official.png').exists()
        for filename in ('concept.png', 'parts.png'):
            study = git_files[art/filename]
            assert study not in studies, (key, filename)
            studies.add(study)
            with Image.open(art/filename) as im:
                assert im.format == 'PNG' and min(im.size) >= 512
                im.verify()
        with Image.open(art/'icon.png') as im:
            assert im.size == (512,512) and im.format == 'PNG' and im.mode == 'RGBA'
            x0,y0,x1,y1 = im.getbbox()
            assert min(x0,y0,512-x1,512-y1) > 0, key
        svg = art/'icon.svg'
        root = ElementTree.parse(svg).getroot()
        assert root.get('viewBox').split() == ['0','0','24','24']
        markup = svg.read_text()
        assert all(token in markup for token in ('@keyframes', ':hover', 'prefers-reduced-motion')), key
        assert all(e.tag.rsplit('}',1)[-1] not in ('image','script','foreignObject') for e in root.iter())
        paths.append(svg)
    check_inline_names(paths)
    print(f'{len(records)}/{len(BRANDS)} brand icons, {len(studies)} distinct studies, {len(paths)} inline SVGs checked')


if __name__ == '__main__':
    audit()
