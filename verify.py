from pathlib import Path
import subprocess as sp, sys, re, xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

def check(name):
 folder=Path('icons')/name
 svg=folder/'icon.svg'
 for filename in ('concept.png','parts.png'):
  path=folder/filename
  assert path.read_bytes().startswith(b'\x89PNG')
  sp.run(['magick','identify',str(path)],check=True)
 assert (folder/'concept.png').read_bytes()!=(folder/'parts.png').read_bytes()
 root=ET.parse(svg).getroot()
 assert all(n.tag.split('}')[-1] not in ('script','image','foreignObject') and not any(a.lower().startswith('on') or a.endswith('href') and not v.startswith('#') for a,v in n.attrib.items()) for n in root.iter())
 assert 'prefers-reduced-motion' in svg.read_text()
 with sync_playwright() as p:
  browser=p.chromium.launch(channel="chrome",args=['--disable-background-networking'])
  page=browser.new_page(viewport={'width':512,'height':512})
  page.route('**/*',lambda route:route.abort() if route.request.url.startswith(('http:', 'https:')) else route.continue_())
  page.set_content('<style>body{margin:0}svg{display:block;width:512px;height:512px}</style>'+re.sub(r'<[?]xml.*?[?]>','',svg.read_text()))
  page.mouse.move(510,510)
  page.evaluate("document.querySelector('svg').style.pointerEvents='none'")
  page.evaluate("document.querySelector('svg').style.display='none';document.body.offsetWidth;document.querySelector('svg').style.display='block'")
  count=page.evaluate('document.getAnimations().map(a=>a.pause()).length')
  assert count>0, 'no autoplay'
  frames=[]
  for t in (0,240,450,1200):
   page.evaluate('t=>document.getAnimations().forEach(a=>a.currentTime=t)',t)
   frames.append(page.screenshot(omit_background=True))
  assert len(set(frames))>=3,'animation static'
  page.evaluate("document.querySelector('svg').style.pointerEvents='auto'")
  page.mouse.move(256,256)
  assert page.evaluate('document.getAnimations().some(a=>a.currentTime<500)'), 'no hover replay'
  page.mouse.move(510,510)
  page.emulate_media(reduced_motion='reduce')
  assert not page.evaluate('document.getAnimations().some(a=>a.playState==="running"&&a.effect.getTiming().duration>1)'), 'reduced motion'
  page.screenshot(path=str(folder/'icon.png'),omit_background=True)
  browser.close()
 print(name,count,'animations verified',flush=True)
if __name__=='__main__':
 for name in sys.argv[1:]:check(name)
