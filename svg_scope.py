"""Keep SVG fragment references and animation names independent when inlined."""
import re
from xml.etree import ElementTree


def check_inline_names(paths):
    owners = {}
    for path in paths:
        root = ElementTree.parse(path).getroot()
        for element in root.iter():
            if 'id' in element.attrib:
                key = ('id', element.attrib['id'])
                if key in owners:
                    raise ValueError(f'Duplicate {key} in {path} and {owners[key]}')
                owners[key] = path
            if element.tag.split('}')[-1] == 'style':
                for name in re.findall(r'@keyframes\s+([\w-]+)', element.text or ''):
                    key = ('keyframes', name)
                    if owners.setdefault(key, path) != path:
                        raise ValueError(f'Duplicate {key} in {path} and {owners[key]}')
