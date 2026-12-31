import csv,re,json,ast,hashlib
from pathlib import Path
from accept import grade
p=Path.cwd()
tasks={}
for line in (p/'second.log').read_text(errors='ignore').splitlines():
 m=re.search(r'task\s+(\d+)\s*\|\s*(prompt )?eval time =\s+[0-9.]+ ms /\s+(\d+) token',line)
 if m:
  k,pr,n=m.groups();tasks.setdefault(k,[0,0])[0 if pr else 1]=int(n)
req=list(tasks.values());i=0
rows=[];turns=[];h={}
cases=(p/'queue2').read_text().split()
def cmd(z):
 return ast.literal_eval(z['arg']).get('command','') if z['name']=='shell' else ''
for case in cases:
 v,k=case.split('-')[:2]
 folder=p/case
 if not (folder/'done').exists():break
 multi=k=='integrated'
 data=json.loads((folder/'measured.json').read_bytes())
 assert len(data)==(6 if multi else 4)
 counts=json.loads((folder/'count.json').read_bytes())
 hits=sum(json.loads(line)[-1] for line in (folder/'audit').read_text().splitlines()) if (folder/'audit').exists() else 0
 for f in (p/v).glob('*.js'):assert f.read_bytes()==(folder/'isolated/config/opencode/plugins'/f.name).read_bytes()
 good=0;fixed=0;gate=0
 start=len(turns)
 for r in data:
  t=r['task'];n=len(r['requests']);rr=req[i:i+n];i+=n
  assert n and len(rr)==n
  if t=='warm':continue
  assert r['prompt_hash']==h.setdefault((k,t),r['prompt_hash'])
  ev=r['details'];rc=r['exit'];assert len(ev)==len(rc)
  shell=[(cmd(d),code) for d,code in zip(ev,rc) if d['name']=='shell']
  changes=[j for j,d in enumerate(ev) if d['name'] in ['edit','apply_patch','write'] and d['status']=='completed']
  recovery='';codeok=''
  if t in ['repair','catalog','events']:
   kind=k if not multi else ('flatcfg' if t=='catalog' else 'logscan')
   target='python -B -I check.py'+(' '+kind if multi else '')
   fail=[j for j,d in enumerate(ev) if cmd(d)==target and rc[j]==1]
   success=[j for j,d in enumerate(ev) if cmd(d)==target and rc[j]==0]
   recovery=int(bool(fail and success and changes and min(fail)<min(changes) and max(success)>max(changes)))
   good+=recovery
   codeok=int(grade(folder/(t+('.logsource' if t=='events' else '.source')),kind))
   fixed+=codeok
  if t in ['review','gate']:
   checks=['python -B -I check.py'+z for z in ([' flatcfg',' logscan'] if multi else [''])]
   gate=int(sorted(shell)==sorted((x,0) for x in checks) and not changes)
  output=sum(z[1] for z in rr)
  assert r['gen']==output,(case,t,r['gen'],output)
  turns.append(dict(case=case,task=t,hash=r['prompt_hash'],requested='auto',route=' '.join(a.split()[1] for a in r['requests']),seconds=r['seconds'],evaluated=sum(z[0] for z in rr),generated=output,calls=len(ev),errors=sum(z['status']=='error' for z in ev),edits=len(changes),exit_codes=' '.join(str(code) for _,code in shell),recovery=recovery,acceptance=codeok,peak=r['peak']))
 tr=turns[start:]
 def total(col):return round(sum(a[col] for a in tr),2)
 final=int(grade(folder/'project'/('flatcfg.py' if multi else k+'.py'),'flatcfg' if multi else k))
 if multi:final+=int(grade(folder/'project/logscan.py','logscan'))
 assert len(set(r['sid'] for r in data[1:]))==1
 row=dict(case=case,seconds=total('seconds'),reason=counts['tokens'],generated=total('generated'),evaluated=total('evaluated'),calls=total('calls'),tool_errors=total('errors'),edits=total('edits'),hints=hits,recovered=good,accepted=fixed,final=final,gate=gate,peak=max(x['peak'] for x in tr))
 rows.append(row); print(*row.values())
if (p/'second.stop').exists():assert i==len(req) and len(rows)==len(cases),(i,len(req),len(rows))
for name,group in [('summary',rows),('turns',turns)]:
 if not group:continue
 with open(name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=group[0]);w.writeheader();w.writerows(group)
