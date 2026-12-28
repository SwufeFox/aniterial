from pathlib import Path
from copy import deepcopy
import xml.etree.ElementTree as ET
import subprocess as sp
ET.register_namespace('',"http://www.w3.org/2000/svg")
files=sorted(Path('../madeofjelly/svg').glob('Jelly*.svg'))[:100]
Path('queue.txt').write_text(''.join(f.stem[5:]+'\n' for f in files))
for f in files:
 name=f.stem[5:]
 folder=Path('refs')/name
 folder.mkdir(exist_ok=True)
 (Path('icons')/name).mkdir(exist_ok=True)
 def render(svg,target,w):
  sp.run(['rsvg-convert','-w',str(w),'-o',str(folder/target)],input=ET.tostring(svg),check=True)
 svg=ET.parse(f).getroot()
 render(svg,'source.png',512)
 layers=[]
 for i,n in enumerate(svg[0]):
  if n.tag.split('}')[-1] in ('defs','mask','clipPath','style'): continue
  s=deepcopy(svg)
  for j,child in enumerate(list(s[0])):
   if j!=i and child.tag.split('}')[-1] not in ('defs','mask','clipPath','style'): s[0].remove(child)
  for node in s.iter():
   if node.get('opacity')=='0':node.set('opacity','1')
  layer=f'{i:02}.png'
  render(s,layer,180)
  layers.append(folder/layer)
 sp.run(['magick','montage',*layers,'-background','#c1c7d0','-geometry','180x180+4+4','-tile',f'{min(len(layers),4)}x',folder/'layers.png'],check=True)
