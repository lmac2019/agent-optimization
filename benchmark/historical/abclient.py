from abtasks import *
from abserver import srv,q,root,who,model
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
cfgdir=dst/'config/opencode'
cfgdir.mkdir(exist_ok=True)
conf=json.loads((Path.home()/'.config/opencode/opencode.json').read_text())
provider=conf['providers']['localqwen']
provider['models']={model:provider['models'][q.model]}
conf['model']='localqwen/'+model
conf['permissions']=[dict(action=x,resource='*',effect='deny' if x=='*' else 'allow') for x in ['*','read','edit','apply_patch','write']]
conf['enabled_providers']=['localqwen']
conf['permissions'].append(dict(action='opencode_worktree_remove',resource='*',effect='deny'))
conf['policies']=[dict(action='tool.use',resource='opencode_worktree_remove',effect='deny')]
conf['snapshots']=False
if who=='mock':
 provider['settings']={'baseURL':'http://127.0.0.1:18765/v1','apiKey':'synthetic'}
(cfgdir/'opencode.json').write_text(json.dumps(conf))
(cfgdir/'AGENTS.md').write_text('Use concise, direct English. Use only the current synthetic task directory and requested files. No shell, networking or external tools.')
def run(name,outdir=srv):
 desc,prompt,want,files=suite[name]
 tag='file' if name.startswith('cp') or name=='recall' else name
 d=outdir/'tasks'/tag
 d.mkdir(parents=True,exist_ok=True)
 for file,txt in files.items():(d/file).write_text(txt,encoding='utf8')
 cmd=[q.cli,'run','--standalone','--format','json','--model',conf['model']]
 if tag!=name:cmd+=['--session',(outdir/'sid').read_text().strip()]
 else:cmd+=['--title','Local AB '+tag]
 if who!='mock':
  assert (srv/'ready').exists() and not (srv/'stop').exists() and time.time()-(srv/'capacity.csv').stat().st_mtime<20
  assert shutil.disk_usage(root).free>4*2**30
 log=srv/'server.log'
 pos=log.stat().st_size if log.exists() else 0
 start=time.monotonic()
 print('start',who,name,flush=True)
 proc=subprocess.Popen(cmd,cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 try:stdout,stderr=proc.communicate(prompt.encode(),timeout=180 if who!='mock' else 30)
 except subprocess.TimeoutExpired:
  proc.kill();stdout,stderr=proc.communicate()
 elapsed=round(time.monotonic()-start,2)
 (outdir/(name+'.jsonl')).write_bytes(stdout)
 (outdir/(name+'.err')).write_bytes(stderr)
 print('exit',proc.returncode,elapsed,len(stdout),len(stderr),flush=True)
 return stdout,elapsed,proc.returncode,pos
if __name__=='__main__' and who=='mock':
 import http.server,threading
 class Mock(http.server.BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def do_POST(self):
   b=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
   print('req',b['model'],b.get('stream'),[t['function']['name'] for t in b.get('tools',[])],len(str(b.get('messages'))),b.get('reasoning_effort'),flush=True)
   self.send_response(200);self.send_header("Content-Type","text/event-stream");self.end_headers()
   for text,fin in [('READY-27',None),('',"stop")]:
    obj=dict(id="chatcmpl-abc",object='chat.completion.chunk',model=model,created=int(time.time()),choices=[dict(index=0,delta=dict(role='assistant',content=text),finish_reason=fin)])
    if fin:obj['usage']={'prompt_tokens':120,'completion_tokens':4,'total_tokens':124}
    self.wfile.write(('data: '+json.dumps(obj)+'\n\n').encode())
   self.wfile.write(b'data: [DONE]\n\n')
 server=http.server.ThreadingHTTPServer(('127.0.0.1',18765),Mock)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 run('health')
 server.shutdown()

