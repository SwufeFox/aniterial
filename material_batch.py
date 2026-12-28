"""Run from this repository with uv run --with pillow --with playwright python -u material_batch.py."""
import csv,fcntl,subprocess as sp,sys,threading,traceback,time,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from material_refs import rows,prepare
from verify import check
from PIL import Image
work=Path('.work')
work.mkdir(exist_ok=True)
lockfile=(work/'lock').open('w')
fcntl.flock(lockfile,fcntl.LOCK_EX|fcntl.LOCK_NB)
lock=threading.Lock()
stop=threading.Event()
pilot={'alarm':7,'accessibility_new':1,'airplane_ticket':7}
catalog=Path('material/catalog.csv')
def folder(n): return n if n in pilot else 'mi_'+n
def report():
 filled=[r for r in rows.values() if r['icon']]
 print(time.ctime(),'Names',len(filled),'distinct',len({r['icon'] for r in filled}),'aliases',sum(bool(r['alias_of']) for r in filled),'remaining',len(rows)-len(filled),flush=True)
def git(*args):return sp.check_output(['git',*args])
def stopped():return stop.is_set() or (work/'pause').exists()
def handle(n):
 if rows[n]['icon'] or stopped():return
 name=folder(n)
 ref=Path('refs')/name
 out=Path('icons')/name
 print('Starting',n,flush=True)
 if not (ref/'source.png').exists():prepare(n,name)
 category=ref/'category.txt'
 if n in pilot and not category.exists():category.write_text(str(pilot[n])+'\n')
 if not (out/'icon.svg').exists():
  prompt=f'User requests independent clean-context subagents. Your one official Material icon is {n}, assigned directory NAME={name}. Follow MATERIAL.md here. Handwrite SVG by eye, built-in imagegen twice required, no nested delegation. Do not read any other icon. Use your own image output paths only. Include category.txt.'
  with (work/(name+'.log')).open('a') as log:
   result=sp.run(['codex','exec','--no-read-memories','--no-subagents','--ephemeral','-s','workspace-write',prompt],stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,timeout=1800)
   if result.returncode or not (out/'icon.svg').exists():
    stop.set()
    print('Blocked',n,'see',log.name,flush=True)
    return
 for p in [ref/'source.png',ref/'layers.png',ref/'layers.svg',out/'concept.png',out/'parts.png',out/'icon.svg']:
  assert p.is_file() and not p.is_symlink() and p.stat().st_size>0,p
 assert category.read_text().strip() in list('1234567'),category
 assert ':hover' in (out/'icon.svg').read_text()
 with lock:
  check(name)
  im=Image.open(out/'icon.png').convert('RGBA')
  assert im.getextrema()[3]==(0,255) and im.resize((24,24)).getbbox()
  assert catalog.read_bytes()==git('show','HEAD:material/catalog.csv'),'catalog has uncommitted changes'
  rows[n]['icon']=name
  tmp=work/'next.csv'
  with tmp.open('w') as f:
   writer=csv.DictWriter(f,fieldnames=list(rows[n]),lineterminator='\n')
   writer.writeheader()
   writer.writerows(rows.values())
  tmp.replace(catalog)
  paths=[str(catalog),str(ref),str(out)]
  git('add','--',*paths)
  git('commit','-qm','Add animated Material icon '+n,'--',*paths)
  print('Committed',n,flush=True)
  report()
def one(n):
 try:handle(n)
 except Exception:
  stop.set()
  print('Review required:',n,flush=True)
  traceback.print_exc()
report()
priority=list(pilot)+'favorite_border account_circle add_circle remove_circle arrow_back delete done menu person face info help shopping_bag flight pets directions_car public restaurant coffee language map local_florist beach_access cake headphones phone chat school notifications_active settings_suggest visibility_off'.split()
queue=list(dict.fromkeys(priority+list(rows)))
pending=[n for n in queue if n in rows and not rows[n]['icon']]
if '--pilot' in sys.argv:pending=[n for n in pending if n in pilot]
for i in range(0,len(pending),100):
 if stopped():break
 with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(one,pending[i:i+100]))
 report()
if stopped():sys.exit(1)
