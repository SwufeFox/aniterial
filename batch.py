from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock, Event
import subprocess as sp,sys,time,traceback,fcntl
from verify import check
logdir=Path('.work')
logdir.mkdir(exist_ok=True)
lockfile=(logdir/'lock').open('w')
fcntl.flock(lockfile,fcntl.LOCK_EX|fcntl.LOCK_NB)
lock=Lock()
stop=Event()
names=Path('queue.txt').read_text().split()
def done(name):
 return sp.run(['git','ls-files','--error-unmatch',f'icons/{name}/icon.svg'],capture_output=True).returncode==0
def work(name):
 if done(name) or stop.is_set() or (logdir/'pause').exists():return
 folder=Path('icons')/name
 folder.mkdir(exist_ok=True)
 log=logdir/(name+'.log')
 if not (folder/'icon.svg').exists():
  prompt=f'User requests individual clean-context subagents. You are the worker assigned NAME={name}. Read WORK.md and execute for this one icon. User requires built-in imagegen twice then handwrite SVG and animation. Reuse existing generated PNGs if present. Use your own image tool output paths only, other workers are active. No nested delegation.'
  with log.open('a') as out:
   print('Starting',name,flush=True)
   sp.run(['codex','exec','--no-read-memories','--no-subagents','--ephemeral','-s','workspace-write',prompt],stdout=out,stderr=sp.STDOUT,stdin=sp.DEVNULL)
  if not (folder/'icon.svg').exists():
   print('Incomplete',name,flush=True)
   stop.set()
   return
 with lock:
  try:
   check(name)
   paths=[f'refs/{name}',f'icons/{name}']
   if not sp.check_output(['git','ls-files']): paths+=['.gitignore','WORK.md','queue.txt','prepare.py','verify.py','batch.py','refs/LICENSE','index.html','README.md']
   sp.run(['git','add','--',*paths],check=True)
   sp.run(['git','commit','-qm',f'Add animated {name} icon and design references','--',*paths],check=True)
   print('Committed',name,flush=True)
  except Exception:traceback.print_exc()
with ThreadPoolExecutor(3) as pool:
 list(pool.map(work,sys.argv[1:] or names))
