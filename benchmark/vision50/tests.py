import contextlib,io,sys,runpy
from pathlib import Path
from unittest.mock import MagicMock
from types import SimpleNamespace
from tempfile import TemporaryDirectory
temp = TemporaryDirectory()
root = Path(temp.name)
import os
os.environ['OPENCODE_MODEL_DIR'] = str(root)
f=runpy.run_path(str(Path(__file__).resolve().parents[2]/'launcher/LocalQwen.py'))['start']
g=f.__globals__
base=root
g['base']=base
for name in ('desktop','cli'):
 if isinstance(g.get(name),Path):
  g[name]=root/g[name].name
  g[name].touch()
(root/'api.key').write_text('synthetic-fixture')
(root/'engine').mkdir()
(root/'engine/llama-server.exe').touch()
for name in ('mmproj-Qwen4-35B-A3B-BF16.gguf', g['model']+'-00001-of-00002.gguf', g['model']+'-00002-of-00002.gguf'):
 (root/name).touch()
class TempBase:
 def __truediv__(self,path):return root/'guard.log' if path=='last-start.log' else base/path
g.update(base=TempBase(),socket=MagicMock(),ctypes=MagicMock(),urllib=MagicMock(),subprocess=MagicMock(),shutil=MagicMock(),msvcrt=MagicMock(),time=MagicMock(),threading=MagicMock())
g['time'].monotonic.return_value=0
g['urllib'].request.build_opener.return_value.open.return_value.__enter__.side_effect=lambda:io.BytesIO(('{"modalities":{"vision":true},"data":[{"id":"'+g['model']+'"}]}').encode())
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
   assert 'READY - Qwen4 with vision' in out.getvalue()
   args=next(call.args[0] for call in proc.call_args_list if call.args[0][0].name=='llama-server.exe')
   assert args[args.index('--image-max-tokens')+1]=='2048' and Path(args[args.index('--mmproj')+1]).is_file()
   proc.return_value.terminate.assert_called_once()
  except RuntimeError as exc:
   assert case!='normal' and 'Low' in str(exc)
   if case in ('disk','ram'):assert not proc.called
   else:proc.return_value.terminate.assert_called_once()
 print('PASS',mode,case)

g['urllib'].request.build_opener.return_value.open.return_value.__enter__.side_effect=lambda:io.BytesIO(('{"modalities":{"vision":false},"data":[{"id":"'+g['model']+'"}]}').encode())
proc.reset_mock()
g['shutil'].disk_usage.side_effect=lambda x:SimpleNamespace(free=70*2**30)
with contextlib.redirect_stdout(io.StringIO()):
 try:f()
 except RuntimeError as e:assert 'did not enable vision' in str(e)
 else:raise AssertionError
proc.return_value.terminate.assert_called_once()
print('PASS refusing false vision readiness')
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
