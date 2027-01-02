"""Publish committed gallery assets with cf CLI, serialized across local commits."""
from pathlib import Path
import base64, csv, fcntl, json, re, subprocess as sp, tempfile, time, sys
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

def blobs(paths):
 # Feed the complete request list up front so Git can stream responses without
 # a round trip per file. Only one artwork needs to be in memory at a time.
 paths=list(paths)
 with tempfile.TemporaryFile() as requests:
  for path in paths:
   requests.write(f'{rev}:{path}\n'.encode())
  requests.seek(0)
  with sp.Popen(['git','cat-file','--batch','--buffer'],stdin=requests,stdout=sp.PIPE) as proc:
   for path in paths:
    header=proc.stdout.readline().split()
    if len(header)!=3 or header[1]!=b'blob':
     raise ValueError(f'Expected a blob at {rev}:{path}')
    data=proc.stdout.read(int(header[2]))
    if proc.stdout.read(1)!=b'\n':
     raise ValueError(f'Incomplete blob at {rev}:{path}')
    yield path,data
   if proc.wait():
    raise sp.CalledProcessError(proc.returncode,proc.args)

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
for path,data in blobs(catpaths):
 categories[path.split('/')[1]]=int(data)
# The checked-in preview preserves the original order of accepted artworks.
index = git('show',rev+':material/gallery.js').decode().split('const gallery = ',1)[1]
order = json.loads(index)
present = set(names)
names = [n for n in order if n in present] + sorted(present - order.keys())
gallery = {n: [categories.get(n,0), *mapping.get(n,[])] for n in names}
tag = '<script src="material/gallery.js"></script>'
assert html.count(tag) == 1
simple_index = git('show',rev+':simple/gallery.js').decode()
simple = json.loads(simple_index.removeprefix('const simpleIcons = '))
simple_files = set(git('ls-tree','-r','--name-only',rev,'simple/icons').decode().splitlines())
simple_paths = {f'simple/icons/{name}/icon.{ext}' for name in simple for ext in ('svg','png')}
assert simple_paths == {p for p in simple_files if p.endswith(('/icon.svg','/icon.png'))}
assert all(re.fullmatch('si_[a-z0-9_]+',n) and n == 'si_'+r['slug'] for n,r in simple.items())
simple_total = len(json.loads(git('show',rev+':simple/brands.json')))
simple_tag = '<script src="simple/gallery.js"></script>'
assert html.count(simple_tag)==1
html = html.replace(simple_tag, '<script>'+simple_index.replace('<',r'\u003c')+'</script>')
# A new index can reach an edge before its exports. Keep the latest additions
# and any older artwork revised in the last few commits available in the page.
paths=simple_paths | {f'icons/{name}/icon.{ext}' for name in names for ext in ['svg','png']}
folders = (['icons/'+n for n in names[-3:]] +
           ['simple/icons/'+n for n in list(simple)[-6:]])
limit = len(folders) + 6
recent_changes = git('log','--first-parent','-6','--format=','--name-only',rev)
for path in recent_changes.decode().splitlines():
 if path in paths:
  folder = path.rsplit('/',1)[0]
  if folder not in folders:
   folders.append(folder)
   if len(folders) == limit: break
recent_types = {}
for folder in folders:
 for ext, mime in [('svg', 'image/svg+xml'), ('png', 'image/png')]:
  path = f'{folder}/icon.{ext}'
  recent_types[path] = mime
recent = {path: f'data:{recent_types[path]};base64,{base64.b64encode(data).decode("ascii")}'
          for path, data in blobs(recent_types)}
assert html.count('const recentFiles={}') == 1
html = html.replace('const recentFiles={}', 'const recentFiles='+json.dumps(recent))
html = html.replace(tag, '<script>const gallery = '+json.dumps(gallery).replace('<',r'\u003c')+'</script>')
assert 'concept.png' not in html
(assets/'index.html').write_text(html)
(assets/'version.json').write_text(json.dumps({'commit':rev,'icons':len(names),'materialNames':sum(map(len,mapping.values())),
 'simpleIcons':len(simple),'simpleTotal':simple_total}))
licenses=('NOTICE','LICENSE','refs/LICENSE','material/LICENSE','simple/LICENSE.md','simple/DISCLAIMER.md')
(assets/'LICENSE.txt').write_bytes(b'\n\n'.join(data for _,data in blobs(licenses)))
expected=paths|{'index.html','version.json','LICENSE.txt'}
for p in assets.rglob('*'):
 if p.is_file() and str(p.relative_to(assets)) not in expected:
  sp.run(['trash',str(p)],check=True)
for path,data in blobs(sorted(paths)):
 target=assets/path
 if not target.parent.exists(): target.parent.mkdir(exist_ok=True,parents=True)
 if not target.exists() or target.read_bytes()!=data: target.write_bytes(data)
attempts=3 if '--dry-run' in sys.argv else 5
for attempt in range(attempts):
 cmd=['cf','deploy','--prebuilt','--message',rev]
 if '--dry-run' in sys.argv:cmd.append('--dry-run')
 result=sp.run(cmd,cwd=base,stdin=sp.DEVNULL)
 if result.returncode==0:break
 if attempt+1==attempts:sys.exit(result.returncode)
 delay=10*(attempt+1)
 print(f'cf deploy failed for {rev}, retrying in {delay}s',flush=True)
 # Release the deployment lock promptly when a newer commit is waiting.
 for _ in range(delay//5):
  time.sleep(5)
  if git('rev-parse','HEAD').decode().strip()!=rev:
   print('Superseded',rev,flush=True)
   sys.exit()
if '--dry-run' not in sys.argv:
 state.write_text(rev)
 print('Published',rev,len(names),flush=True)
