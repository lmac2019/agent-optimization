import sys,subprocess,time
from pathlib import Path
root=Path(__file__).resolve().parent
for who in sys.argv[1:]:
 d=root/('ab13-'+who)
 d.mkdir(exist_ok=True)
 assert not (d/'ready').exists() and not (d/'stop').exists()
 proc=subprocess.Popen([sys.executable,'-u','-B',root/'abserver.py',who])
 try:
  for _ in range(150):
   if proc.poll()!=None:raise RuntimeError('model failed to load')
   if (d/'ready').exists():break
   time.sleep(2)
  else:raise TimeoutError
  time.sleep(3)
  rc=subprocess.call([sys.executable,'-u','-B',root/'abrun.py',who])
  if rc:raise RuntimeError('client failure')
 finally:
  (d/'stop').touch()
  print('server status',proc.wait(45),flush=True)
 time.sleep(5)

