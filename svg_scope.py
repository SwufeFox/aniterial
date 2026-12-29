"""Check IDs, keyframes and descendant selectors shared by inline SVGs."""
import re
from xml.etree import ElementTree


# An SVG style element also styles its siblings when pasted into HTML.
# For example, a rule for ".folder .paper" can match a nested group in
# another icon. A root qualified as "svg.folder" is safe in that case.
_DESCENDANT = re.compile(r'(?:^|[{},])\s*\.([\w-]+)\s+\.([\w-]+)')


def check_inline_names(paths):
    owners = {}
    selectors = {}
    nested = {}
    for path in paths:
        root = ElementTree.parse(path).getroot()
        root_classes = root.get('class', '').split()
        for element in root.iter():
            for outer in element.get('class', '').split():
                for child in element.iter():
                    if child is not element:
                        for inner in child.get('class', '').split():
                            nested.setdefault((outer, inner), set()).add(path)
            if 'id' in element.attrib:
                key = ('id', element.attrib['id'])
                if key in owners:
                    raise ValueError(f'Duplicate {key} in {path} and {owners[key]}')
                owners[key] = path
            if element.tag.split('}')[-1] == 'style':
                for outer, inner in _DESCENDANT.findall(element.text or ''):
                    if outer in root_classes:
                        selectors.setdefault((outer, inner), set()).add(path)
                for name in re.findall(r'@keyframes\s+([\w-]+)', element.text or ''):
                    key = ('keyframes', name)
                    if owners.setdefault(key, path) != path:
                        raise ValueError(f'Duplicate {key} in {path} and {owners[key]}')
    for pair, sources in selectors.items():
        for source in sources:
            for target in nested.get(pair, ()):
                if source != target:
                    raise ValueError(
                        f'Inline selector ".{pair[0]} .{pair[1]}" from {source} also matches {target}'
                    )
