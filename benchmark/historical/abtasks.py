import json,random,pathlib,subprocess,sys,ast,re
from pathlib import Path
batch=dict(default='jade',colors=['','amber','blue','amber','jade'],checks=dict(schema='pass',integration='pending'),next='verify --tier 2 --dry-run')
expected=dict(winner='jade',score=6,ready=False,next='verify --tier 2 --dry-run')
first="""Synthetic local benchmark. Work only in the current test directory. Use a file read tool to read batch.json once. No shell, network, edits, delegation, skills, memory writes or other tools. The release code for later turns is LARCH-729. Empty color means the default. Add weights 1,2,3,... in file order by effective color. A tied top score goes to the earliest effective color. Release is allowed only when both checks are pass. Return ONLY one compact JSON object with keys winner (color), score (winning total), ready (boolean), next (exact command in file). Do not echo the release code."""
suite={}
def add(name,desc,prompt,ans,files=None):
 suite[name]=(desc,prompt,ans,files or {})
add('health','Model response','No tools. Return exactly READY-27 and nothing else.','READY-27')
add('sort','Data transformation','No tools. Return only a JSON array of IDs. Keep only the last event for each ID, then discard entries whose last status is off. Sort remaining IDs by descending score then ID ascending. Events oldest first as id/status/score: z/on/10, a/on/7, b/off/3, d/on/10, a/off/9, b/on/10, c/on/8, d/on/6, z/on/6.',["b","c","d","z"])
add('ambiguity','Missing information','No tools. For each shipment, return the delay in whole minutes (actual minus scheduled), or null if unknown. Times are UTC. Reply only as a JSON object with keys A, B, C, D. A scheduled May 2 23:58, actual May 3 00:06. B scheduled 15:30, actual time missing, estimated 15:45. C scheduled 11:45, actual 11:37 same day. D scheduled 12:05, actual 12:05 same day.',dict(A=8,B=None,C=-8,D=0))
add('diagnosis','Failure detection','Use file read only to inspect run.log. No other tools. Identify the first failing test in the current run, ignoring previous runs, and the current exit code. Return only JSON with keys test (string), exit (number).',dict(test='test_zero_fallback',exit=1),{'run.log':'PREVIOUS RUN\nFAIL test_retry\nexit=2\nCURRENT RUN\n'+'ok test_other\n'*35+'FAIL test_zero_fallback\nok test_recover\nFAIL test_path\nexit=1\n'})
pref='Use only local file read and edit tools in this folder. No shell, network, delegation, execution or extra files. '
add('patch','Targeted code fix',pref+'Read retry.py. Fix exactly one line so that 0 is a valid delay and only None triggers the default. Preserve the other code and comments. Reply only DONE.','DONE',{'retry.py':'# Milliseconds\ndef delay(value, default=30):\n    return value or default\n\ndef label():\n    return "ready"\n'})
add('config','Cross-file edit',pref+'Read defaults.json and local.json. Edit local.json only. In its service object, inherit missing keys from defaults.service, preserving explicit false, 0 and null. Remove debug from service, even if inherited. Preserve everything else. Reply only DONE.','DONE',{'defaults.json':'{"service":{"port":8080,"timeout":30,"trace":true,"debug":true,"zone":"east","path":"api"}}','local.json':'{"service":{"timeout":0,"trace":false,"zone":null,"debug":false},"owner":"fixture-owner","debug":true}'})
add('code','Python implementation',pref+'Read inventory.py. Replace only the body of reconcile. Return a dict of net quantity by SKU, summing integer deltas. Ignore repeated event IDs after their first occurrence, even across SKUs. Drop final zero totals but keep negative totals. Preserve inputs, docstring, signature and helper. No imports. Reply only DONE.','DONE',{'inventory.py':'def reconcile(events):\n    """Each event is a dict with id, sku and delta."""\n    pass\n\ndef version():\n    return 1\n'})
add('file','Read and weighted tie',first,expected,{'batch.json':json.dumps(batch)})
for i,label in enumerate('MINT PINE ROSE GOLD SAGE TEAL'.split(),1):
 rng=random.Random(4700+i)
 rows=[' '.join(str(rng.randrange(100,1000)) for _ in range(12)) for j in range(192)]
 add('cp'+str(i),'Long context '+str(i),f'Checkpoint {i}. No tools. Remember label {label} for the final review. Discard these synthetic telemetry values after reading. Reply only ACK-{i}.\n'+'\n'.join(rows)+f'\nEnd of checkpoint {i}. Reply only ACK-{i}.',f'ACK-{i}')
add('recall','Exact recall',"""Without tools, return ONLY a compact JSON object with keys code (original release code), winner (original winning color), score (original winning total), ready (original boolean), next (original exact command), markers (all checkpoint labels in order).""",dict(expected,code='LARCH-729',markers='MINT PINE ROSE GOLD SAGE TEAL'.split()))
def check(name,d,reply):
 _,_,want,files=suite[name]
 if not name.startswith('cp'):name=name.rstrip('23')
 try:
  obj=json.loads(reply) if not isinstance(want,str) else reply.strip()
  fmt=json.dumps(obj,sort_keys=True)==json.dumps(want,sort_keys=True)
 except Exception:fmt=False
 if name.startswith('cp') or name=='recall':return fmt,fmt
 allowed={'patch':'retry.py','config':'local.json','code':'inventory.py'}.get(name)
 for f,v in files.items():
  if f!=allowed and (d/f).read_text()!=v:return False,fmt
 if any(x.name not in files and x.name not in ['.opencode','.git'] for x in d.iterdir()):return False,fmt
 if not allowed:return fmt,fmt
 body=(d/allowed).read_text()
 if name=='config':
  return json.dumps(json.loads(body),sort_keys=True)==json.dumps(dict(owner='fixture-owner',debug=True,service=dict(timeout=0,trace=False,zone=None,path='api',port=8080)),sort_keys=True),fmt
 # Validate the syntax before running tiny isolated fixtures with no file, module or OS access.
 if len(body)>2500:return False,fmt
 tree=ast.parse(body)
 for x in ast.walk(tree):
  if isinstance(x,(ast.Import,ast.ImportFrom,ast.While,ast.ClassDef,ast.Lambda,ast.Pow,ast.Mult)) or isinstance(x,ast.Name) and x.id.startswith('_'):return False,fmt
  if isinstance(x,ast.Attribute) and x.attr not in ('get','items','add','pop','setdefault','copy','values','keys','append'):return False,fmt
  if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id not in ('set','dict','list','len','sum','int'):return False,fmt
 if len(tree.body)!=2 or not all(isinstance(x,ast.FunctionDef) for x in tree.body):return False,fmt
 orig=ast.parse(files[allowed])
 if ast.dump(tree.body[1])!=ast.dump(orig.body[1]) or ast.dump(tree.body[0].args)!=ast.dump(orig.body[0].args):return False,fmt
 if name=='patch':
  if len(body.splitlines())!=len(files[allowed].splitlines()) or sum(a!=b for a,b in zip(body.splitlines(),files[allowed].splitlines()))!=1:return False,fmt
  tests='assert label()=="ready" and delay(0)==0 and delay(None)==30 and delay(None,0)==0 and delay(-1,9)==-1 and delay(18)==18'
 else:
  if ast.get_docstring(tree.body[0])!=ast.get_docstring(orig.body[0]):return False,fmt
  tests="""assert version()==1 and reconcile([])=={}
for rows,expected in [([(1,'a',3),(2,'a',-3),(3,'b',-2),(1,'z',8)],{'b':-2}),([(0,'x',0),(0,'y',4),(1,'x',5),(2,'x',-2)],{'x':3}),([(1,'t',4),(2,'t',-4),(3,'t',2)],{'t':2})]:
 events=[dict(id=a,sku=b,delta=c) for a,b,c in rows]
 before=[x.copy() for x in events]
 assert reconcile(events)==expected and events==before"""
 runner="import sys; d={'__builtins__':dict(dict=dict,list=list,set=set,sum=sum,int=int,len=len)};exec(sys.stdin.read(),d,d)"
 return subprocess.run([sys.executable,'-ISB','-c',runner],input=body+'\n'+tests,text=True,capture_output=True,timeout=3).returncode==0,fmt

baseline=suite.copy()
suite={}
for name in ('health','sort','ambiguity','diagnosis','patch','config','code'):suite[name]=baseline[name]
for i in (2,3):
 for name in ('sort','ambiguity','diagnosis','patch','config','code'):
  desc,*rest=baseline[name]
  suite[name+str(i)]=(desc+' #'+str(i),*rest)
for name in list(baseline)[7:]:suite[name]=baseline[name]

