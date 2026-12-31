"""Read-only storage inventory for local OpenCode. Walk filenames and metadata only."""
from pathlib import Path
import sys,os,shutil,json,datetime
home=Path.home()
roots={'models':Path(os.environ['OPENCODE_MODEL_DIR']),'server':home/'AppData/Local/Programs/OpenCodeLocal','config':home/'.config/opencode','data':home/'.local/share/opencode','cache':home/'.cache/opencode','state':home/'.local/state/opencode','desktop_local':home/'AppData/Local/ai.opencode.desktop','desktop_roaming':home/'AppData/Roaming/ai.opencode.desktop','workflow':Path(__file__).resolve().parent,'work':Path.cwd()/'work','outputs':Path.cwd()/'outputs'}
roots.update(browser_engine=home/'AppData/Local/co.anomaly.opencode',rune_local=home/'AppData/Local/rune-opencode.stable',rune_roaming=home/'AppData/Roaming/rune-opencode.stable',desktop_app=home/'AppData/Local/Programs/ai.opencode.desktop')
def size(p):
 seen=set()
 repeated=0
 total=files=skipped=0
 def err(e):
  nonlocal skipped
  skipped+=1
 if not p.exists():return None
 for base,dirs,names in os.walk(p,onerror=err):
  dirs[:]=[d for d in dirs if not os.path.isjunction(os.path.join(base,d)) and not os.path.islink(os.path.join(base,d))]
  for n in names:
   try:
    st=os.stat(os.path.join(base,n),follow_symlinks=False)
    if st.st_nlink>1:
     key=(st.st_dev,st.st_ino)
     if key in seen:
      repeated+=st.st_size
      continue
     seen.add(key)
    total+=st.st_size;files+=1
   except OSError:skipped+=1
 return dict(bytes=total,files=files,skipped=skipped,repeated_links_bytes=repeated)
def snapshot():
 return dict(time=datetime.datetime.now().isoformat(timespec='seconds'),free={v:shutil.disk_usage(v+':/').free for v in 'CD'},roots={k:size(p) for k,p in roots.items()},weights={p.name:[p.stat().st_size,p.stat().st_mtime_ns] for p in roots['models'].glob('*.gguf')},db_bytes=sum(p.stat().st_size for p in roots['data'].glob('opencode.db*')))
if __name__=='__main__':
 s=snapshot()
 if '--json' in sys.argv:print(json.dumps(s))
 else:
  print(s['time'],'free GiB', {k:round(v/2**30,2) for k,v in s['free'].items()})
  for k,v in s['roots'].items():
   if v:print(k,round(v['bytes']/2**20,2),'MiB',v['files'],'files',v['skipped'],'skipped')
  print('database incl WAL/SHM',round(s['db_bytes']/2**20,2),'MiB')

  if '--compare' in sys.argv:
   ref=Path(sys.argv[sys.argv.index('--compare')+1])
   old=json.loads(ref.read_bytes())
   print('Change since',old['time'],'(logical bytes)')
   for k,v in s['roots'].items():
    if v and old['roots'].get(k):
     delta=v['bytes']-old['roots'][k]['bytes']
     if delta:print(k,format(delta,'+,'))
    elif bool(v)!=bool(old['roots'].get(k)):print(k,'new or missing folder')
   print('DB including WAL/SHM',format(s['db_bytes']-old['db_bytes'],'+,'))
   print('GGUF names, sizes and modification times unchanged:',s['weights']==old['weights'])
