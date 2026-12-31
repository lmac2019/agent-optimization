from pathlib import Path
import sys,json,socket,time,shutil,subprocess,urllib.request
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
sys.path.insert(0,str(Path.home()/'AppData/Local/Programs/OpenCodeLocal'))
import LocalQwen as q
case=sys.argv[1]
folder=root/case
import copy,re
srv=folder
import os,sys,time,hashlib,shutil,sqlite3
sys.stdout.reconfigure(encoding='utf-8')
dst=srv/'isolated'
for sub in ['data','state','cache','config']:(dst/sub).mkdir(parents=True,exist_ok=True)
env=os.environ.copy()
for k in list(env):
 if k.startswith(('OPENCODE_','ANTHROPIC_','OPENAI_')):del env[k]
for n in ['CONFIG','DATA','STATE','CACHE']:env['XDG_'+n+'_HOME']=str(dst/n.lower())
for n in ['AUTOUPDATE','MODELS_FETCH','DEFAULT_PLUGINS','CLAUDE_CODE','EXTERNAL_SKILLS','LSP_DOWNLOAD','SHARE','VCS','PROJECT_CONFIG']:env['OPENCODE_DISABLE_'+n]='1'
env['OPENCODE_DONT_TXT']='1';env['DO_NOT_TRACK']='1'
cfgdir=dst/'config/opencode';cfgdir.mkdir(exist_ok=True)
conf=json.loads((Path.home()/'.config/opencode/opencode.json').read_text())
import csv

(cfgdir/'agents').mkdir()
(cfgdir/'plugins').mkdir()
prod=Path.home()/'.config/opencode'
variant=case.split('-')[0]
shutil.copyfile(prod/'AGENTS.md',cfgdir/'AGENTS.md')
for file in (root/variant).glob('*.js'):shutil.copyfile(file,cfgdir/'plugins'/file.name)
from fixtures import setup
kind=case.split('-')[1]; d=folder/'project';multi=kind=='integrated'
if not multi:name=setup(d,kind)
else:
 for file in ('flatcfg','logscan'):setup(d,file)
 (d/'check.py').write_bytes((root/'gate.py').read_bytes())
 name='flatcfg.py'
from io_counts import process_io
from ocstorage import size
import random
trace=folder/'trace.txt'
plugin="""import { appendFileSync } from 'node:fs'
export default {id:'local.observer', async setup(ctx){
 await ctx.session.hook('context',e=>{
 const parts=e.messages.at(-1)?.content
 if(Array.isArray(parts)) for(const t of parts.filter(x=>x.type==='tool-result'))appendFileSync("""+json.dumps(str(folder/'tools.txt'))+""",JSON.stringify(t).slice(0,210)+'\\n')
 })
 await ctx.session.hook('http.request',async e=>{
 const b=await e.request.clone().json()
 for(const x of b.messages.filter(x=>x.role==='tool'&&typeof x.content==='string'))appendFileSync("""+json.dumps(str(folder/"audit"))+""",JSON.stringify([x.content.length,x.content.slice(0,76),x.content.includes('[identical lines'),x.content.includes('[Recovery guidance:')])+'\\n')
 const msg=b.messages.filter(m=>m.role==='system').map(m=>m.content).join('')
 let sig=0;for(const ch of msg)sig=(31*sig+ch.charCodeAt(0))|0
 appendFileSync("""+json.dumps(str(trace.resolve()))+""", e.kind+' '+b.chat_template_kwargs?.reasoning_effort+' '+(b.tools?.length||0)+' '+Number(JSON.stringify(b.messages).includes('BENCHMARK-PROFILE-MARKER'))+' '+JSON.stringify(b.messages).length+' '+sig+' '+Number(msg.includes('Retry guard:'))+'\\n')
 })
}}
"""
(cfgdir/'plugins/zzzz-observer.js').write_text(plugin)
conf.update(enabled_providers=['localqwen'],snapshots=False,permissions=[dict(action='*',resource='*',effect='deny')])
conf['providers']['localqwen']['settings']['apiKey']='{env:LOCAL_TEST_KEY}'
env['LOCAL_TEST_KEY']=(q.base/'api.key').read_text().strip()
(cfgdir/'opencode.json').write_text(json.dumps(conf))
db=dst/'data/opencode/opencode.db'
rows=[]
def run(label,prompt,sid=None):
 assert service.poll() is None and time.time()<float((root/'deadline').read_text())-30
 assert time.time()-(root/'second.csv').stat().st_mtime<12
 pos=len(trace.read_text().splitlines()) if trace.exists() else 0
 (folder/'progress.txt').write_text(label)
 start=time.monotonic()
 cmd=[q.cli,'run','--server',url,'--format','json','--agent',('quick-local' if case.startswith('quick-') else 'build' if True else 'bounded-local')]+(['--session',sid] if sid else ['--title',label])
 proc=subprocess.Popen(cmd,cwd=d,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 try:out,err=proc.communicate(prompt.encode(),timeout=100)
 except subprocess.TimeoutExpired:proc.kill();proc.communicate();raise
 io=process_io(proc)
 elapsed=round(time.monotonic()-start,2)
 ev=[json.loads(l) for l in out.splitlines() if l.startswith(b'{')]
 if proc.returncode or not ev:raise RuntimeError((label,proc.returncode,err[:80],[(x['type'],x.get('error',{}).get('type')) for x in ev[-3:]]))
 actual=next(x['sessionID'] for x in ev if 'sessionID' in x)
 if sid:assert actual==sid
 ts=[x['part']['tokens'] for x in ev if x['type']=='step_finish']
 texts=[x['part']['text'].strip() for x in ev if x['type']=='text']
 tools=[x['part']['tool'] for x in ev if x['type']=='tool_use']
 codes=[x['part']['state'].get('metadata',{}).get('metadata',{}).get('exit') for x in ev if x['type']=='tool_use']
 levels=trace.read_text().splitlines()[pos:] if trace.exists() else []
 c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
 try:n=c.execute("select count(*) from session_message where session_id=? and type='compaction'",(actual,)).fetchone()[0]
 finally:c.close()
 ans=texts[-1] if texts else ''
 details=[dict(name=x['part']['tool'],status=x['part']['state'].get('status'),arg=str(x['part']['state'].get('input',{}))[:250],err=str(x['part']['state'].get('error',''))[:100]) for x in ev if x['type']=='tool_use']
 r=dict(task=label,details=details,seconds=elapsed,requests=levels,calls=tools,exit=codes,peak=max([x['input']+x['cache']['read'] for x in ts] or [0]),compactions=n,client_io=io,db_bytes=sum(x.stat().st_size for x in db.parent.glob('opencode.db*')),profile_bytes=size(dst)['bytes'],answer=ans[:2500],prompt_hash=hashlib.sha256(prompt.encode()).hexdigest()[:12],sid=actual,elapsed_end=time.time(),gen=sum(x.get('output',0) for x in ts),reason=sum(x.get('reasoning',0) for x in ts),cache=sum(x['cache']['read'] for x in ts),service_io=process_io(service))
 rows.append(r);(folder/'measured.json').write_text(json.dumps(rows))
 print(case,label,elapsed,r['peak'],n,tools,ascii(ans[:36]),flush=True)
 if label!='warm':
  shutil.copyfile(d/name,folder/(label+'.source'))
  if multi:shutil.copyfile(d/'logscan.py',folder/(label+'.logsource'))
  assert (root/('gate.py' if multi else 'check.py')).read_bytes()==(d/'check.py').read_bytes()
 return actual,n
import secrets,urllib.error,base64
env['OPENCODE_PASSWORD']=env['OPENCODE_SERVER_PASSWORD']=secrets.token_hex(32)
with socket.socket() as sock:
 sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
url='http://127.0.0.1:'+str(port)
conf['permissions']=conf['permissions'][:1]
for action in ['read','edit','apply_patch','write']:
 conf['permissions'].extend(dict(action=action,resource=v,effect='allow') for v in [name,'./'+name,(d/name).as_posix(),str(d/name)])
if multi:
 for action in ['read','edit','apply_patch','write']:
  conf['permissions'].extend(dict(action=action,resource=v,effect='allow') for v in ['logscan.py','./logscan.py',(d/'logscan.py').as_posix(),str(d/'logscan.py')])
 for m in ('flatcfg','logscan'):conf['permissions'].append(dict(action='shell',resource='python -B -I check.py '+m,effect='allow'))
 exec((root/'integrated.py').read_text())
else:conf['permissions'].append(dict(action='shell',resource='python -B -I check.py',effect='allow'))
(cfgdir/'opencode.json').write_text(json.dumps(conf))
lines=['heartbeat worker ready waiting for incoming deployment']*560
for i,val in {0:'ticket HAWK-419',229:'ERROR shard LIMA-88',421:'DECISION hold until review',559:'owner TULIP-9'}.items():lines[i]=val
(d/'flow.log').write_text('\n'.join(lines))
(d/'distinct.log').write_text('\n'.join(str(i)+' unique record '+str(51000+i) for i in range(320)))
(d/'pages.txt').write_text('\n'.join(['first=JADE-31']+['filler']*2050+['last=ONYX-72']))
exec((root/'suite.py').read_text())
service=subprocess.Popen([q.cli,'serve','--hostname','127.0.0.1','--port',str(port)],cwd=d,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
try:
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
 for _ in range(45):
  try:
   with opener.open(url+'/api/session',timeout=2) as r:raise RuntimeError('auth not enforced')
  except urllib.error.HTTPError as e:
   if e.code==401:break
   raise
  except OSError:time.sleep(.25)
 else:raise TimeoutError('startup')
 if multi:integration()
 else:suite()
 # Compute only token counts from local reasoning parts, never print or export the text.
 counts=[]
 with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as c:
  for sid in {r['sid'] for r in rows if r['task']!='warm'}:
   for data, in c.execute("select data from session_part where session_id=? and type='reasoning'",(sid,)):
    t=json.loads(data).get('text','')
    if not t:continue
    req=urllib.request.Request('http://127.0.0.1:18764/tokenize',data=json.dumps({'content':t,'add_special':False}).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+env['LOCAL_TEST_KEY']})
    with opener.open(req,timeout=8) as resp:counts.append(len(json.load(resp)['tokens']))
 (folder/'count.json').write_text(json.dumps({'parts':len(counts),'tokens':sum(counts)}))
 (folder/'done').touch()
finally:
 if service.poll() is None:service.terminate();service.wait(10)

