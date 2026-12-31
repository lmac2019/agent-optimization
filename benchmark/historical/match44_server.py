from pathlib import Path
import os,sys,subprocess,ctypes,time,shutil,urllib.request,json,socket
sys.path.insert(0,str(Path.home()/'AppData/Local/Programs/OpenCodeLocal'))
import LocalQwen as q
root=Path(__file__).parent
who=sys.argv[1]
assert who in ['stock','v6','mock']
model=q.model if who=='v6' else 'Qwen4-35B-A3B-AD-IQ4_XS-v2'
weights=q.folder/(model+'-00001-of-00002.gguf')
srv=root/('match44-'+who);srv.mkdir(exist_ok=True)
flags=['-m',str(weights),'--alias',model,'--host','127.0.0.1','--port','18764','--api-key-file',str(q.base/'api.key'),'-np','1','-c','65536','-ngl','all','-ncmoe','13','--lazy-mode','on','-fa','on','-ctk','q8_0','-ctv','q8_0','-ub','512','--reasoning-effort','low','--top-k','20','--top-p','0.95','--temp','1']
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
  s=q.Memory();s.length=ctypes.sizeof(s)
  if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):raise OSError('RAM unavailable')
  return data[1]/2**30,s.free/2**30,s.available/2**30
 return sample
def start():
 assert who!='mock' and weights.is_file() and (q.folder/(model+'-00002-of-00002.gguf')).is_file()
 for marker in ['stop','ready']:
  assert not (srv/marker).exists()
 sample=gpu_monitor()
 v=q.memory();print(who,'free GPU RAM commit',v)
 assert abs(sample()[0]-v[0])<0.5
 assert min(shutil.disk_usage(x).free for x in (root,q.folder))>5*2**30 and all(x>=y for x,y in zip(v,(20,16,29)))
 with socket.socket() as sock:
  sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1);sock.bind(('127.0.0.1',18764))
 with (srv/'server.log').open('wb') as log:
  proc=subprocess.Popen([q.base/'engine/llama-server.exe',*flags],stdout=log,stderr=log,cwd=q.base,creationflags=subprocess.CREATE_NO_WINDOW)
  import threading
  def watch_ram():
   low=0;last=0
   while proc.poll() is None:
    mm=q.Memory();mm.length=ctypes.sizeof(mm)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mm)):proc.terminate();return
    free=mm.free/2**30
    action='sample'
    if free<5 and not (srv/'ready').exists() and time.time()-last>2:
     last=time.time()
     if ctypes.windll.psapi.EmptyWorkingSet(ctypes.c_void_p(int(proc._handle))):action='trim'
    with (srv/'ram.csv').open('a') as out:print(time.time(),free,mm.available/2**30,action,sep=',',file=out)
    low=low+1 if free<1.25 or mm.available/2**30<3 else 0
    if low>=5 or min(shutil.disk_usage(root).free,shutil.disk_usage(q.folder).free)<5*2**30:proc.terminate();return
    time.sleep(1 if not (srv/'ready').exists() else 2)
  threading.Thread(target=watch_ram,daemon=True).start()
  try:
   ready=False;bad=0;t=time.monotonic()
   opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
   req=urllib.request.Request('http://127.0.0.1:18764/v1/models',headers={'Authorization':'Bearer '+(q.base/'api.key').read_text().strip()})
   while proc.poll() is None and time.monotonic()-t<2300 and time.time()<float((root/'compareend44').read_text()) and not (srv/'stop').exists():
    from io_counts import process_io
    v=sample()
    with (srv/'io.csv').open('a') as out:print(time.time(),process_io(proc),shutil.disk_usage(root).free,shutil.disk_usage(q.folder).free,sep=',',file=out)
    if min(shutil.disk_usage(root).free,shutil.disk_usage(q.folder).free)<5*2**30:raise RuntimeError('disk guard')
    with (srv/'capacity.csv').open('a') as f:print(time.time(),*v,sep=',',file=f)
    bad=bad+1 if min(v)<1.25 or v[2]<3 else 0
    if bad>=3:raise RuntimeError('Memory guard')
    if not ready:
     if time.monotonic()-t>240:raise RuntimeError('Load timeout')
     if 'server_on_li:' in (srv/'server.log').read_text(errors='replace'):
      with opener.open(req,timeout=3) as r:ready=any(x['id']==model for x in json.load(r)['data'])
      if ready:
       assert ctypes.windll.psapi.EmptyWorkingSet(ctypes.c_void_p(int(proc._handle)))
       (srv/'ready').write_text(str(time.monotonic()-t));print('ready',time.monotonic()-t,sample())
    time.sleep(3)
   if proc.poll() is not None:raise RuntimeError(('server exit',proc.returncode))
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(12)
   print('Stopped',who,sample())
if __name__=='__main__':start()




