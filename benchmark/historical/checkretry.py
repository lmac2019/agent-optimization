import sys
sys.argv.insert(1,'v6')
from native_server import *
folder=root/'guardcheck';folder.mkdir(exist_ok=True)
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

import http.server,threading
(cfgdir/'agents').mkdir(exist_ok=True)

(cfgdir/'plugins').mkdir(exist_ok=True)
plugin=Path(sys.argv[2] if len(sys.argv)>2 else 'work/probe.js')
shutil.copyfile(plugin,cfgdir/'plugins/guard.js')
d=folder/'tasks';d.mkdir(exist_ok=True)
(d/'one.txt').write_text('HELLO')
cmd='Get-Content -LiteralPath one.txt'
bad='Get-Content -LiteralPath absent.txt'
shutil.copyfile(root/'bounded-local.md',cfgdir/'agents/bounded-local.md')
def read(path): return ('read',{'path':path})
for i in range(12):(d/f'item{i}.txt').write_text('same data')
listing='Get-ChildItem -File -Filter item*.txt'
import uuid
copied='copied-'+uuid.uuid4().hex+'.txt'
copycmd='Copy-Item -LiteralPath one.txt -Destination '+copied
checkcmd='Get-Content -LiteralPath '+copied
cases={'missing':[read('absent.txt')]*6,'repeat':[bad]*5,'repair':[bad,cmd],'scan':[listing]*6,'changing':[read(f'item{i}.txt') for i in range(9)],'limit':[read(f'item{i}.txt') for i in range(12)],'errors':[read(f'missing{i}.txt') for i in range(7)],'copy':[copycmd,checkcmd],'answer':[]}
expected={'missing':2,'repeat':2,'repair':2,'scan':3,'changing':9,'limit':7,'errors':4,'copy':2,'answer':0}
results=[]

case='probe'
seen=[]
class Mock(http.server.BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_POST(self):
  b=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  n=len(seen)
  names=[t['function']['name'] for t in b.get('tools',[])]
  if plugin.name=='probe.js':
   if False:print('tools',names,[t['function']['parameters'] for t in b.get('tools',[]) if t['function']['name']=='shell'])
   print('probe',str(b['messages'][0]['content']).split('PROBE')[-1][:370] if 'PROBE' in str(b['messages'][0]) else 'absent',str(b['messages'][-1]['content'])[:20])
  seen.append((names,'Retry guard:' in str(b['messages'])))
  self.send_response(200);self.send_header("Content-Type","text/event-stream");self.end_headers()
  def send(delta,finish=None):
   obj=dict(id='local'+str(n),object='chat.completion.chunk',model=model,created=int(time.time()),choices=[dict(index=0,delta=delta,finish_reason=finish)])
   if finish:obj['usage']=dict(prompt_tokens=120,completion_tokens=4,total_tokens=124)
   self.wfile.write(('data: '+json.dumps(obj)+'\n\n').encode())
  if n<len(cases[case]) and names:
   v=cases[case][n]
   tool,args=v if isinstance(v,tuple) else ('shell',dict(command=v,description='local check'))
   send(dict(role='assistant',tool_calls=[dict(index=0,id='call'+str(n),type='function',function=dict(name=tool,arguments=json.dumps(args)))]))
   send({},'tool_calls')
  else:
   send(dict(role='assistant',content='DONE'));send({},'stop')
  self.wfile.write(b'data: [DONE]\n\n')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Mock)
threading.Thread(target=server.serve_forever,daemon=True).start()
conf['providers']['localqwen']['settings']={'apiKey':'mock','baseURL':'http://127.0.0.1:'+str(server.server_port)+'/v1'}
conf.update(enabled_providers=['localqwen'],snapshots=False,permissions=[dict(action='*',resource='*',effect='deny')]+[dict(action='shell',resource=x,effect='allow') for x in [cmd,bad,listing,copycmd,checkcmd]]+[dict(action='read',resource='*',effect='allow')])
(cfgdir/'opencode.json').write_text(json.dumps(conf))
try:
 for case in (sys.argv[3:] or list(cases)):
  seen.clear()
  r=subprocess.run([q.cli,'run','--standalone','--format','json','--title',case,*(['--agent','bounded-local'] if case=='limit' else [])],cwd=d,env=env,input=b'Check the local example',capture_output=True,timeout=45)
  ev=[json.loads(l) for l in r.stdout.splitlines() if l.startswith(b'{')]
  states=[a['part']['state'] for a in ev if a.get('type')=='tool_use']
  print(case,r.returncode,len(seen),[a['status'] for a in states],r.stderr[:120],str(states[0].get('error',''))[:140] if states else '')
  guarded=any(x[1] for x in seen)
  ok=len(states)==expected[case] and guarded==(case in ['missing','repeat','scan','errors','limit']) and r.returncode==0 and any(a['type']=='text' for a in ev)
  if case=='copy':ok=ok and (d/copied).read_text()=='HELLO' and 'HELLO' in states[-1].get('output','')
  if case=='repair':ok=ok and 'HELLO' in states[-1].get('output','')
  if case=='scan':ok=ok and 'item11.txt' in states[-1].get('output','')
  if case=='repeat':ok=ok and states[-1].get('metadata',{}).get('metadata',{}).get('exit')==1
  if case=='changing':ok=ok and all(x['status']=='completed' for x in states)
  print('guard',guarded,'pass',ok)
  if guarded:ok=ok and not seen[-1][0]
  results.append(dict(case=case,calls=len(states),guard=guarded,passed=ok))
  (folder/'cases.json').write_text(json.dumps(results))
finally:server.shutdown()


