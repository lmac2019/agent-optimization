import os
import time,sys,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent
import shutil
import staged
assert not (p/'second.log').exists()
assert min(shutil.disk_usage(x).free for x in [p,Path(os.environ['OPENCODE_MODEL_DIR']).anchor])>5*2**30
for f in (p/'installed').glob('*.js'):assert f.read_bytes()==(Path.home()/'.config/opencode/plugins'/f.name).read_bytes()
print('Available GPU, RAM, commit GiB',staged.gpu_monitor()(),flush=True)
(p/'deadline').write_text(str(time.time()+950))
s=subprocess.Popen([sys.executable,'-B','-u',p/'serve.py','stage','second'])
try:
 for i in range(250):
  if s.poll() is not None:raise RuntimeError('server not running')
  if (p/'second.log').exists() and 'server_on_li:' in (p/'second.log').read_text(errors='ignore'):break
  time.sleep(1)
 else:raise TimeoutError
 time.sleep(4)
 while s.poll() is None and time.time()<float((p/'deadline').read_text())-40:
  queue=(p/'queue2').read_text().split()
  if 'finish' in queue:break
  case=next((c for c in queue if not (p/(c+'.txt')).exists()),None)
  if not case:break
  with (p/(case+'.txt')).open('wb') as out:
   r=subprocess.run([sys.executable,'-B','-X','utf8','-u',p/'run.py',case],stdout=out,stderr=subprocess.STDOUT)
  print(case,r.returncode,flush=True)
  r.check_returncode()
finally:
 (p/'second.stop').touch()
 print('server exit',s.wait(20))
