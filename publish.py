"""Publish committed gallery assets with cf CLI, serialized across local commits."""
from pathlib import Path
import base64, csv, fcntl, json, re, subprocess as sp, time, sys
base=Path('.work/publish')
base.mkdir(parents=True,exist_ok=True)
lock=(base/'deploy.lock').open('w')
fcntl.flock(lock,fcntl.LOCK_EX)
def git(*args):
 return sp.check_output(['git',*args])
rev=git('rev-parse','HEAD').decode().strip()
if len(sys.argv)>1 and re.fullmatch('[0-9a-f]{40}',sys.argv[1]) and sys.argv[1]!=rev: sys.exit()
state=base/'deployed'
if state.exists() and state.read_text()==rev and '--force' not in sys.argv: sys.exit()
print('Preparing',rev,flush=True)
output=base/'.cloudflare/output/v0'
worker=output/'workers/default'
assets=worker/'assets'
assets.mkdir(parents=True,exist_ok=True)
(output/'config.json').write_text(json.dumps({'buildContext':{'isPreview':False}}))
(worker/'worker.config.json').write_text(json.dumps(dict(name='aniterial',compatibilityDate='2026-05-01',workersDev=False,triggers=[dict(type='fetch',pattern='aniterial.kfcv50.today/*')])))
files=set(git('ls-tree','-r','--name-only',rev,'icons').decode().splitlines())
names=sorted(p.split('/')[1] for p in files if re.fullmatch(r'icons/[A-Za-z0-9_-]+/icon.svg',p) and p[:-3]+'png' in files)
assert names
html=git('show',rev+':index.html').decode()
mapping={}
rows=csv.DictReader(git('show',rev+':material/catalog.csv').decode().splitlines())
for row in sorted(rows,key=lambda r:bool(r['alias_of'])):
 icon=row['icon']
 if icon:
  assert icon in names
  mapping.setdefault(icon,[]).append(row['name'])
categories={}
catpaths=[p for p in git('ls-tree','-r','--name-only',rev,'refs').decode().splitlines() if p.endswith('/category.txt')]
if catpaths:
 data=sp.check_output(['git','cat-file','--batch'],input=''.join(rev+':'+p+'\n' for p in catpaths).encode())
 import io
 stream=io.BytesIO(data)
 for path in catpaths:
  length=int(stream.readline().split()[-1])
  categories[path.split('/')[1]]=int(stream.read(length))
  stream.readline()
# The checked-in preview preserves the original order of accepted artworks.
index = git('show',rev+':material/gallery.js').decode().split('const gallery = ',1)[1]
order = json.loads(index)
present = set(names)
names = [n for n in order if n in present] + sorted(present - order.keys())
gallery = {n: [categories.get(n,0), *mapping.get(n,[])] for n in names}
tag = '<script src="material/gallery.js"></script>'
assert html.count(tag) == 1
# An edge can serve the new index before it has all the files in that wave.
# Include the three most recent exports, with a fixed limit independent of catalog size.
recent = {}
for name in names[-3:]:
 for ext, mime in [('svg', 'image/svg+xml'), ('png', 'image/png')]:
  path = f'icons/{name}/icon.{ext}'
  data = base64.b64encode(git('show',rev+':'+path)).decode('ascii')
  recent[path] = f'data:{mime};base64,{data}'
assert html.count('const recentFiles={}') == 1
html = html.replace('const recentFiles={}', 'const recentFiles='+json.dumps(recent))
html = html.replace(tag, '<script>const gallery = '+json.dumps(gallery).replace('<',r'\u003c')+'</script>')
assert 'concept.png' not in html
(assets/'index.html').write_text(html)
(assets/'version.json').write_text(json.dumps({'commit':rev,'icons':len(names),'materialNames':sum(map(len,mapping.values()))}))
(assets/'LICENSE.txt').write_bytes(git('show',rev+':refs/LICENSE')+b'\nMaterial Icons by Google, modified for Aniterial\n'+git('show',rev+':material/LICENSE'))
paths={f'icons/{name}/icon.{ext}' for name in names for ext in ['svg','png']}
for p in assets.rglob('*'):
 if p.is_file() and str(p.relative_to(assets)) not in paths|{'index.html','version.json','LICENSE.txt'}:
  sp.run(['trash',str(p)],check=True)
with sp.Popen(['git','cat-file','--batch'],stdin=sp.PIPE,stdout=sp.PIPE) as proc:
 for path in sorted(paths):
  proc.stdin.write(f'{rev}:{path}\n'.encode())
  proc.stdin.flush()
  _,kind,size=proc.stdout.readline().split()
  assert kind==b'blob'
  data=proc.stdout.read(int(size))
  assert proc.stdout.read(1)==b'\n'
  target=assets/path
  target.parent.mkdir(exist_ok=True,parents=True)
  if not target.exists() or target.read_bytes()!=data: target.write_bytes(data)
 proc.stdin.close()
for attempt in range(3):
 cmd=['cf','deploy','--prebuilt','--message',rev]
 if '--dry-run' in sys.argv:cmd.append('--dry-run')
 result=sp.run(cmd,cwd=base,stdin=sp.DEVNULL)
 if result.returncode==0:break
 if attempt==2:sys.exit(result.returncode)
 time.sleep(10*(attempt+1))
if '--dry-run' not in sys.argv:
 state.write_text(rev)
 print('Published',rev,len(names),flush=True)
