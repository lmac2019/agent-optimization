"""Local OpenCode MCP adapter for a user-selected nonsecret flat config folder."""
import sys,json,argparse,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flatcfg import resolve
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('folder',type=Path)
p.add_argument('--config',action='store_true',help='Print OpenCode v2 settings without installing')
a=p.parse_args()
base=a.folder.resolve(strict=True)
if not base.is_dir() or base==Path(base.anchor) or base==Path.home():
    p.error('choose a specific directory of nonsecret configurations')
if a.config:
    cmd=[sys.executable,'-I','-B',str(Path(__file__).resolve()),str(base)]
    print(json.dumps(dict(mcp=dict(servers=dict(flatcfg=dict(type='local',command=cmd)))),indent=2))
    sys.exit()
schema={'type':'array','items':{'type':'string'}}
tool=dict(name='query',description='Filter or merge flat config files in this folder. For audits supply files ["*.ini"] and where ["key=value", ...] (all conditions). For merges supply files in precedence order and keys (last wins).',inputSchema=dict(type='object',properties=dict(files=schema,where=schema,keys=schema),required=['files'],additionalProperties=False))
def query(a):
 files=[]
 patterns=a.get('files')
 if not isinstance(patterns,list) or not 1<=len(patterns)<=100:raise ValueError('expected 1..100 filenames or patterns')
 for pattern in patterns:
  if not re.fullmatch(r'[A-Za-z0-9_*-][A-Za-z0-9_. *-]*[.](ini|cfg|conf|properties)',pattern,re.I) or '..' in pattern or '**' in pattern:
   raise ValueError('simple filename or wildcard required')
  if a.get('keys') and '*' in pattern:raise ValueError('specify exact files in precedence order')
  paths=[]
  for path in base.glob(pattern):
   if path.is_symlink() or path.resolve().parent!=base or not path.is_file():raise ValueError('only direct regular files')
   paths.append(path)
   if len(files)+len(paths)>500:raise ValueError('over 500 files')
  if not paths:raise ValueError('no match for a requested file')
  files.extend(sorted(paths))
 return resolve(files,keys=a.get('keys'),where=a.get('where'),limit=100)
for line in sys.stdin:
 m=json.loads(line)
 if 'id' not in m:continue
 r=dict(jsonrpc='2.0',id=m['id'])
 method=m['method']
 if method=='initialize':r['result']=dict(protocolVersion=m['params']['protocolVersion'],capabilities=dict(tools={}),serverInfo=dict(name='flatcfg',version='1.0'))
 elif method=='tools/list':r['result']=dict(tools=[tool])
 elif method=='tools/call':
  try:
   if m['params']['name']!='query':raise ValueError('unknown tool')
   v=json.dumps(query(m['params']['arguments']),separators=(',',':'));err=False
  except Exception as e:v=str(e)[:120];err=True
  r['result']=dict(content=[dict(type='text',text=v)],isError=err)
 elif method=='ping':r['result']={}
 else:r['error']=dict(code=-32601,message='unknown method')
 print(json.dumps(r),flush=True)
