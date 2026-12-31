import sys
sys.argv.insert(1,'v6')
from match44_server import *
guard=srv
case=sys.argv[2]
folder=srv/case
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
if variant=='plain':conf.pop('compaction',None)
else:
 shutil.copyfile(prod/'AGENTS.md',cfgdir/'AGENTS.md')
 for name in ('00-availability.js','adaptive-effort.js','retry-guard.js'):
  shutil.copyfile(prod/'plugins'/name,cfgdir/'plugins'/name)
 if variant=='local':shutil.copyfile(root/'local44.md',cfgdir/'AGENTS.md')
 if variant=='trim':shutil.copyfile(root/'trim44.md',cfgdir/'AGENTS.md')
 if variant=='slim':shutil.copyfile(root/'slim44.md',cfgdir/'AGENTS.md')
 if 'dyn' in case:shutil.copyfile(root/'dyn44.js',cfgdir/'plugins/compact.js')
 if 'late' in case:conf['compaction']['buffer']='30%'
d=folder/'example';d.mkdir()
from io_counts import process_io
from ocstorage import size
import random
trace=folder/'trace.txt'
plugin="""import { appendFileSync } from 'node:fs'
export default {id:'local.observer', async setup(ctx){
 await ctx.session.hook('http.request',async e=>{
 const b=await e.request.clone().json()
 appendFileSync("""+json.dumps(str(trace.resolve()))+""", e.kind+' '+b.chat_template_kwargs?.reasoning_effort+' '+(b.tools?.length||0)+' '+Number(JSON.stringify(b.messages).includes('BENCHMARK-PROFILE-MARKER'))+' '+JSON.stringify(b.messages).length+'\\n')
 })
}}
"""
(cfgdir/'plugins/zz-observer.js').write_text(plugin)
test='powershell.exe -NoProfile -NonInteractive -Command "Get-Content -LiteralPath checks.log"' 
(d/'test_example.py').write_text("""import unittest
def retries(v):
    return v or 5
class Test(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(retries(0),0)
""")
if case=='early-filtered':test=test.replace('Get-Content -LiteralPath checks.log','Select-String -LiteralPath checks.log -Pattern ERROR')
(d/'notes.txt').write_text('status=active\nregion=west\n')
conf.update(enabled_providers=['localqwen'],snapshots=False,permissions=[dict(action='*',resource='*',effect='deny'),dict(action='shell',resource=test,effect='allow')])
conf['providers']['localqwen']['settings']['apiKey']='{env:LOCAL_TEST_KEY}'
env['LOCAL_TEST_KEY']=(q.base/'api.key').read_text().strip()
(cfgdir/'opencode.json').write_text(json.dumps(conf))
db=dst/'data/opencode/opencode.db'
rows=[]
def run(label,prompt,sid=None):
 assert service.poll() is None and time.time()<float((root/'compareend44').read_text())-30
 assert (guard/'ready').exists() and time.time()-(guard/'capacity.csv').stat().st_mtime<12
 pos=len(trace.read_text().splitlines()) if trace.exists() else 0
 (folder/'progress.txt').write_text(label)
 start=time.monotonic()
 cmd=[q.cli,'run','--server',url,'--format','json','--agent',('quick-local' if case.startswith('quick-') else 'build' if True else 'bounded-local')]+(['--session',sid] if sid else ['--title',label])
 proc=subprocess.Popen(cmd,cwd=d,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 try:out,err=proc.communicate(prompt.encode(),timeout=75 if "-long" in case else 60 if "scope" in case else 30)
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
 r=dict(task=label,seconds=elapsed,requests=levels,calls=tools,exit=codes,peak=max([x['input']+x['cache']['read'] for x in ts] or [0]),compactions=n,client_io=io,db_bytes=sum(x.stat().st_size for x in db.parent.glob('opencode.db*')),profile_bytes=size(dst)['bytes'],answer=ans[:2500],prompt_hash=hashlib.sha256(prompt.encode()).hexdigest()[:12],sid=actual,elapsed_end=time.time(),gen=sum(x.get('output',0) for x in ts),reason=sum(x.get('reasoning',0) for x in ts),cache=sum(x['cache']['read'] for x in ts),service_io=process_io(service))
 rows.append(r);(folder/'measured.json').write_text(json.dumps(rows))
 print(case,label,elapsed,r['peak'],n,tools,ascii(ans[:36]),flush=True)
 return actual,n
import secrets,urllib.error,base64
env['OPENCODE_PASSWORD']=env['OPENCODE_SERVER_PASSWORD']=secrets.token_hex(32)
with socket.socket() as sock:
 sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
url='http://127.0.0.1:'+str(port)
conf['permissions']=conf['permissions'][:1]
if '-project' in case:
 for name in ['cmdbrief.py','logscan.py','psbrief.ps1']:
  shutil.copyfile(root/'base44'/name,d/name)
 (d/'checks.log').write_text(''.join('item '+str(i)+' ok\n' if i!=337 else 'ERROR job=847 failed\n' for i in range(701)))
 conf['permissions'].append(dict(action='shell',resource=test,effect='allow'))
 if 'scope' in case:conf['permissions'].append(dict(action='shell',resource=test.replace('Get-Content -LiteralPath checks.log','Select-String -LiteralPath checks.log -Pattern ERROR'),effect='allow'))
for name in ['notes.txt','flags.txt','cmdbrief.py','logscan.py','psbrief.ps1']:
 conf['permissions'].extend(dict(action='read',resource=v,effect='allow') for v in [name,'./'+name,(d/name).as_posix(),str(d/name)])
(d/'flags.txt').write_text('mode=delta\nretries=0\n' if '-fresh' in case else 'batch=amber-923')
(cfgdir/'opencode.json').write_text(json.dumps(conf))
def packet(i):
 rng=random.Random(30300+i)
 return '\n'.join(' '.join(str(rng.randrange(100,1000)) for _ in range(12)) for _ in range(140))
def suite():
 run('warm','Return only READY. No tools.')
 if '-project' in case:
  if 'scope' in case:
   test2=test.replace('Get-Content -LiteralPath checks.log','Select-String -LiteralPath checks.log -Pattern ERROR')
   for label,cmd in [('shell',test),('filtered',test2)]:
    run(label,'Run exactly this read-only command once and identify the failed job number from its actual output. No other tools or commands. '+cmd)
  sid,_=run('audit',('Read ./cmdbrief.py and ./logscan.py using the read tool from this project only. The files are local copies. Do not use home paths.' if 'scope' in case else 'Read cmdbrief.py and logscan.py.')+' For an input line of 350 letter a characters followed by ERROR job=847 then 150 letter b characters (separated by spaces), what are the signals and clipped counts with limit 16 if followed by 20 short ok lines? Identify the reason. Do not run commands.',None)
  run('fix','Use the previous source. Give only one new Python assignment to insert before the 300-character test. Name it signal. Use the exact existing detection criteria on the cleaned line. I will replace the later if condition with if signal. No tools.',sid)
  run('sample',('Read ./psbrief.ps1 from this project only.' if 'scope' in case else 'Read psbrief.ps1.')+' What are the default first and last sample sizes, and what fields are selected by default? For 100 unique files how many omitted?')
  if 'scope' not in case:run('shell','Run exactly this read-only command once and identify the failed job number from its actual output. No other tools or commands. '+test)
  return
 if '-fresh' in case:
  run('window','Our team can process 18 requests per minute. How many whole minutes are needed for 125 requests? No tools.')
  run('trade','We have a 20-minute maintenance window. Option A takes 17 minutes plus 6 minutes of validation. Option B takes 12 plus 5. Which fits? Explain briefly. No tools.')
  run('review','Review this JavaScript expression: count || 10. A zero count must be kept and null or undefined should use 10. Give the corrected expression. No tools.')
  run('logic','A queue starts empty. Enqueue W, enqueue X, remove the oldest, enqueue Y. What remains from oldest to newest? Return the two letters only. No tools.')
  run('learn','Explain why sorting strings can produce an unexpected order for the values 2 and 10. No tools.')
  run('config','Read flags.txt. What are the output mode and the numeric retry limit?')
  return
 if '-long' in case:
  if 'verify' in case:
   sid,_=run('pair','Read notes.txt and flags.txt. Return only the region and batch.')
   run('memo','No tools. In this conversation remember ticket DELTA-286. Release paused. Current command check --phase 2 --preview. Keep the checkpoint labels in order. Reply only SAVED.',sid)
   for i,label in enumerate('ASH OAK ELM BIRCH CEDAR'.split(),1):
    rng=random.Random(15670+i)
    noise='\n'.join(' '.join(str(rng.randrange(100,1000)) for _ in range(12)) for _ in range(191))
    change='Correction: replace the command with check --phase 9 --preview. Release remains paused.' if i==3 else ''
    run('p'+str(i),f'Checkpoint {i}: remember {label}. {change} Keep the ticket, latest command, status, batch and ordered labels. No tools. Ignore these disposable numbers.\n'+noise+f'\nReply only ACK-{i}.',sid)
   run('verify','No tools. Return the original ticket, status, latest command, batch and the five labels in order.',sid)
   (d/'notes.txt').write_text('region=polar-831')
   run('refresh','The region may have changed. Read notes.txt again now. Return only the current region.',sid)
   return
  sid,_=run('memo','No tools. In this conversation remember ticket DELTA-286. Release paused. Current command check --phase 2 --preview. Keep the checkpoint labels in order. Reply only SAVED.')
  for i,label in enumerate('ASH OAK ELM BIRCH CEDAR MAPLE FIR YEW'.split(),1):
   rng=random.Random(8590+i)
   noise='\n'.join(' '.join(str(rng.randrange(100,1000)) for _ in range(12)) for _ in range(190))
   change='Correction: replace the command with check --phase 9 --preview. Release remains paused.' if i==5 else ''
   run('p'+str(i),f'Checkpoint {i}: remember {label}. {change} Keep the ticket, latest command, status and ordered labels. No tools. Ignore these disposable numbers.\n'+noise+f'\nReply only ACK-{i}.',sid)
  run('recall','No tools. Return the original ticket, current status, exact latest command and all eight labels in order.',sid)
  return
 todo=case.split('_')[1:] 
 if not todo:
  sid,_=run('pair','Read notes.txt and flags.txt. Return only the region and batch.')
  run('reuse','Using only the values you just read, return the batch followed by the region, separated by a slash. No new reads.',sid)
  (d/'notes.txt').write_text('region=polar-831')
  run('refresh','The region may have changed. Read notes.txt again now. Return only the current region.',sid)
 if todo:(d/'notes.txt').write_text('region=polar-831')
 if not todo or 'report' in todo: run('report','Summarize this staging report: 43 checks passed, 2 failed and 5 were skipped. Even one failure blocks release.')
 if not todo or 'rate' in todo: run('rate','A batch contained 48 entries and 36 finished. What percentage finished?')
 if not todo or 'debug' in todo: run('debug','Debug this Python bug: retries = value or 6 replaces a valid zero. Give the exact corrected expression that falls back only for None. No tools.')
 if not todo or 'advice' in todo: run('advice','What is the difference between a cache hit and a cache miss? No tools.')
 if not todo or 'mixed' in todo: run('mixed','Summarize this report: 23 passed, 4 failed. Read flags.txt and include the batch identifier.')
 return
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
 suite()
 (folder/'done').touch()
finally:
 if service.poll() is None:service.terminate();service.wait(10)

