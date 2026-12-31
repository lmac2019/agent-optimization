import subprocess,sys,time,datetime
from pathlib import Path
root=Path(__file__).resolve().parent
d=root/'match44-v6'
s=subprocess.Popen([sys.executable,'-u','-B',root/'match44_server.py','v6'])
try:
 for i in range(120):
  if s.poll()!=None:raise RuntimeError('guard stopped')
  if (d/'ready').exists():break
  time.sleep(2)
 else:raise TimeoutError
 while s.poll() is None and not (d/'stop').exists() and time.time()<float((root/'compareend44').read_text())-20:
  todo=(root/'comparequeue44').read_text().split()
  if 'finish' in todo and todo[0]=='finish':break
  case=next((x for x in todo if not (d/x).exists()),None)
  if case is None:time.sleep(2);continue
  with (d/(case+'.txt')).open('wb') as f:
   r=subprocess.run([sys.executable,'-B','-u',root/'match44_run.py',case],stdout=f,stderr=subprocess.STDOUT)
  print(case,r.returncode,flush=True)
  if r.returncode:continue
  while (d/'pause').exists() and not (d/'resume').exists() and s.poll() is None:time.sleep(2)
finally:
 if d.exists():(d/'stop').touch()
 print('server exit',s.wait(20))
