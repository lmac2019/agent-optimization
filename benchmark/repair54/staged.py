"""On-demand local Qwen4 for OpenCode on Windows. Closing this terminal releases the local model."""
import ctypes,os,sys,subprocess,time,msvcrt,shutil,urllib.request,json,socket
from pathlib import Path
base=Path(__file__).resolve().parent
home=Path.home()
model='Qwen4-35B-A3B-Uncensored-AD-IQ4_XS'
folder=Path(os.environ["OPENCODE_MODEL_DIR"])
database=home/'.local/share/opencode/Local history'
desktop=home/'AppData/Local/Programs/ai.opencode.desktop/opencode-desktop.exe'
cli=home/'AppData/Local/Microsoft/WinGet/Packages/Anomaly.OpenCode_Microsoft.Winget.Source_8wekyb3d8bbwe/opencode.exe'
class Memory(ctypes.Structure):
 _fields_=[('length',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(x,ctypes.c_uint64) for x in 'total free limit available virt availvirt ext'.split()]
def memory():
 s=Memory();s.length=ctypes.sizeof(s)
 if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):raise OSError('Cannot verify memory')
 free=float(subprocess.check_output([str(Path(os.environ['SystemRoot'])/'System32/nvidia-smi.exe'),'--id=0','--query-gpu=memory.free','--format=csv,noheader,nounits'],timeout=8,creationflags=subprocess.CREATE_NO_WINDOW))
 return free/1024,s.free/2**30,s.available/2**30
def gpu_monitor():
 lib=ctypes.WinDLL(str(Path(os.environ['SystemRoot'])/'System32/nvml.dll'))
 handle=ctypes.c_void_p()
 def ok(rc):
  if rc:raise OSError('NVML error',rc)
 ok(lib.nvmlInit_v2())
 ok(lib.nvmlDeviceGetHandleByIndex_v2(0,ctypes.byref(handle)))
 def sample():
  data=(ctypes.c_ulonglong*3)()
  ok(lib.nvmlDeviceGetMemoryInfo(handle,ctypes.byref(data)))
  s=Memory();s.length=ctypes.sizeof(s)
  if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):raise OSError('RAM unavailable')
  return data[1]/2**30,s.free/2**30,s.available/2**30
 return sample

import threading

def physical_memory():
 s=Memory()
 s.length=ctypes.sizeof(s)
 if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):
  raise OSError('RAM unavailable')
 return s.free/2**30,s.available/2**30

def guard_loading(proc,done,free_disk,problems):
 # The GPU driver can block the main thread during initial model mapping.
 low=0
 trimmed=False
 try:
  while not done.wait(1):
   if proc.poll() is not None:return
   ram,commit=physical_memory()
   if ram<4 and not trimmed and not done.is_set():
    trimmed=True
    ctypes.windll.psapi.EmptyWorkingSet(ctypes.c_void_p(int(proc._handle)))
   low=low+1 if ram<1.25 or commit<3 else 0
   if low>=6:raise RuntimeError('RAM or commit remained low during model loading.')
   if min(free_disk())<3:raise RuntimeError('Disk space low during model loading.')
 except Exception as error:
  if done.is_set():return
  problems.append(str(error))
  if proc.poll() is None:proc.terminate()

def start():
 mode=sys.argv[1] if len(sys.argv)>1 else 'desktop'
 weights=folder/(model+'-00001-of-00002.gguf')
 projector=folder/'mmproj-Qwen4-35B-A3B-BF16.gguf'
 for f in [projector,weights,folder/(model+'-00002-of-00002.gguf'),base/'engine/llama-server.exe',base/'api.key']:
  if not f.is_file():raise FileNotFoundError(f)
 print('Checking memory and local model files...',flush=True)
 try:
  sample=gpu_monitor()
 except (OSError,AttributeError):
  sample=memory
 v=sample()
 print('Free GPU, physical RAM, commit (GiB):',*[round(x,1) for x in v])
 free_disk=lambda:[shutil.disk_usage(x).free/2**30 for x in (base,folder)]
 space=free_disk()
 print('Free disk C, D (GiB):',*[round(x,1) for x in space],flush=True)
 if any(x<y for x,y in zip(v,(20,16,29))) or min(space)<3:raise RuntimeError('Low resources. Close GPU jobs or free memory before loading Qwen4.')
 with socket.socket() as sock:
  sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
  sock.bind(('127.0.0.1',18764))
 if mode=='desktop':
  if not desktop.is_file():raise FileNotFoundError(desktop)
  print('Opening OpenCode Desktop. Wait for READY here before sending a prompt.',flush=True)
  subprocess.Popen([desktop],cwd=home)
 flags=['-m',str(weights),'--mmproj',str(projector),'--image-max-tokens','2048','--alias',model,'--host','127.0.0.1','--port','18764','--api-key-file',str(base/'api.key'),'-np','1','-c','65536','-ngl','all','-ncmoe','13','--lazy-mode','on','-fa','on','-ctk','q8_0','-ctv','q8_0','-ub','512','--reasoning-effort','low','--top-k','20','--top-p','0.95','--temp','1']
 print('Loading Qwen4 locally. Leave this window open while working.')
 with (base/'last-start.log').open('wb') as log:
  proc=subprocess.Popen([base/'engine/llama-server.exe',*flags],stdout=log,stderr=log,cwd=base)
  done=threading.Event()
  problems=[]
  try:
   threading.Thread(target=guard_loading,args=(proc,done,free_disk,problems),daemon=True).start()
   opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
   req=urllib.request.Request('http://127.0.0.1:18764/v1/models',headers={'Authorization':'Bearer '+(base/'api.key').read_text().strip()})
   props=urllib.request.Request('http://127.0.0.1:18764/props',headers=dict(req.header_items()))
   ready=False;bad=0;t=time.monotonic();notice=0
   while proc.poll() is None:
    if min(free_disk())<3:raise RuntimeError('Low disk space. The local server has been stopped.')
    v=sample()
    if problems:raise RuntimeError(problems[0])
    bad=bad+1 if min(v)<1.25 or v[2]<3 else 0
    if bad>=3:raise RuntimeError('Low memory. The local server has been stopped.')
    if not ready:
     elapsed=int(time.monotonic()-t)
     if elapsed>=notice:
      print(f'Loading Qwen4... {elapsed}s. Leave this window open. Press Q to stop.',flush=True)
      notice=elapsed+10
     if time.monotonic()-t>240:raise RuntimeError('Loading timed out.')
     try:
      with opener.open(req,timeout=2) as r:ready=any(x['id']==model for x in json.load(r)['data'])
     except OSError:pass
     if ready:
      with opener.open(props,timeout=5) as response:
       if json.load(response).get('modalities',{}).get('vision') is not True:
        raise RuntimeError('The local server did not enable vision. Check the mmproj file and last-start.log.')
      done.set()
      if problems:raise RuntimeError(problems[0])
      ctypes.windll.psapi.EmptyWorkingSet(ctypes.c_void_p(int(proc._handle)))
      print('READY - Qwen4 with vision is available in OpenCode. Leave this window open. Press Q here when finished.',flush=True)

      if mode=='cli':subprocess.Popen([cli],cwd=Path.cwd(),creationflags=subprocess.CREATE_NEW_CONSOLE)
    if msvcrt.kbhit() and msvcrt.getwch().lower()=='q':return
    time.sleep(3)
   if problems:raise RuntimeError(problems[0])
   raise RuntimeError('Model stopped. See '+str(base/'last-start.log'))
  finally:
   done.set()
   if proc.poll() is None:proc.terminate();proc.wait(10)
if __name__=='__main__':
 try:start()
 except KeyboardInterrupt:pass
 except Exception as e:print('Local server did not remain available:',e);input('Press Enter to close.')

