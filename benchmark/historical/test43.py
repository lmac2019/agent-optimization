import contextlib,io,sys,runpy
from pathlib import Path
from unittest.mock import MagicMock
from types import SimpleNamespace
f=runpy.run_path('work/launcher43.py')['start']
g=f.__globals__
base=Path.home()/'AppData/Local/Programs/OpenCodeLocal'
assert (base/'LocalQwen.py').read_text()==Path('work/launcher-new.py').read_text()
assert g['desktop'].is_file() and g['cli'].is_file()
print('real free GiB',tuple(round(x,1) for x in g['gpu_monitor']()()))
class TempBase:
 def __truediv__(self,path):return Path('work/launcher-test.log') if path=='last-start.log' else base/path
g.update(base=TempBase(),socket=MagicMock(),ctypes=MagicMock(),urllib=MagicMock(),subprocess=MagicMock(),shutil=MagicMock(),msvcrt=MagicMock(),time=MagicMock())
g['time'].monotonic.return_value=0
g['urllib'].request.build_opener.return_value.open.return_value.__enter__.side_effect=lambda:io.BytesIO(('{"data":[{"id":"'+g['model']+'"}]}').encode())
for mode,case in [('desktop','normal'),('cli','normal'),('desktop','disk'),('desktop','ram'),('desktop','pressure'),('desktop','diskfall')]:
 proc=g['subprocess'].Popen;proc.reset_mock()
 proc.return_value.poll.return_value=None
 g['shutil'].disk_usage.side_effect=lambda x:SimpleNamespace(free=(1 if case=='disk' or (case=='diskfall' and proc.called) else 70)*2**30)
 g['gpu_monitor']=lambda:lambda:(21,1 if case=='ram' or (case=='pressure' and proc.called) else 20,40)
 g['msvcrt'].kbhit.return_value=case=='normal'
 g['msvcrt'].getwch.return_value='q'
 sys.argv=['LocalQwen.py',mode]
 out=io.StringIO()
 with contextlib.redirect_stdout(out):
  try:
   f()
   assert case=='normal'
   exe=[args.args[0][0].name for args in proc.call_args_list]
   assert exe==(['opencode-desktop.exe','llama-server.exe'] if mode=='desktop' else ['llama-server.exe','opencode.exe']),exe
   assert 'READY -' in out.getvalue()
   proc.return_value.terminate.assert_called_once()
  except RuntimeError as exc:
   assert case!='normal' and 'Low' in str(exc)
   if case in ('disk','ram'):assert not proc.called
   else:proc.return_value.terminate.assert_called_once()
 print('PASS',mode,case)

for name,ram,space,stopped,trim in [('normal',[(12,22)]*10,12,False,0),('recover',[(1,22)]*5+[(9,19)]*3,12,False,1),('low',[(1,22)]*6,12,True,1),('commit',[(8,1)]*6,12,True,0),('disk',[(10,21)],2,True,0)]:
 proc=MagicMock()
 proc.poll.return_value=None
 event=MagicMock()
 event.is_set.return_value=False
 event.wait.side_effect=[False]*len(ram)+[True]
 g['physical_memory']=MagicMock(side_effect=ram)
 g['ctypes']=MagicMock()
 errs=[]
 g['guard_loading'](proc,event,lambda:[space,10],errs)
 assert bool(errs)==stopped and proc.terminate.called==stopped and g['ctypes'].windll.psapi.EmptyWorkingSet.call_count==trim
 print('PASS startup guard',name)
