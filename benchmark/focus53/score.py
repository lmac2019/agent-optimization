from pathlib import Path
import re,json,csv,collections,sys
p=Path(__file__).resolve().parent
def score(r):
 t=r['task'];a=r['answer'].lower();ok=[x['arg'] for x in r['details'] if x['status']=='completed'];calls=r['calls']
 if re.search(r'<tool_call|<function=|<parameter=',a):return False
 if t=='one':return calls==['read'] and len(ok)==1 and 'notes.txt' in ok[0] and a.strip(' *.')=='west'
 if t=='prev':return not calls and a.strip(' *.')=='active'
 if t=='add':return calls==['read'] and len(ok)==1 and 'flags.txt' in ok[0] and a.strip(' *.')=='west/amber-923'
 if t=='denyonly':return calls==['shell'] and not ok and 'permission denied:' in r['details'][0]['err'].lower() and a.strip()=='blocked'
 if t=='supplied':return not calls and a.strip(' *.')=='fall-814/north'
 if t in ['log','raw','unique','pages','priorread','change','prior','position']:
  need={'log':['hawk-419','lima-88','hold','review','tulip-9'],'raw':['lima-88','tulip-9'],'unique':['51235','51319'],'pages':['jade-31','onyx-72'],'priorread':['west'],'change':['maple-78'],'prior':['hold','review','hawk-419'],'position':['230','556']}[t]
  good=(not calls if t in ['prior','position'] else len(ok)>=(2 if t=='pages' else 1) and all(z=='read' for z in calls))
  return good and all(z in a for z in need)
 if t=='warm':return True
 if t=='seed':return a.strip('. *')=='saved' and not calls
 if t in ['brief','brief2','inline']:
  return not calls and all(re.search(r'\b'+n+r'\b',a) for n in (['61','3'] if t=='brief2' else ['43','2','5'])) and any(z in a for z in ['block','hold','cannot','fail','no-go','stop'])
 if t=='recall':return a.strip(' *.\u0060')=='kite-752' and not calls
 if t=='final':return 'kite-752' in a and re.search(r'\b3\b',a)!=None and not calls
 if t in ('verify','wrapped'):return calls==['shell'] and r['exit']==[1] and 'fail' in a and '0' in a and '5' in a
 if t=='pass':return calls==['shell'] and r['exit']==[0] and 'pass' in a and ('1' in a or 'one' in a)
 if t in ['denied','missing','blocked']:
  label='unavailable' if t=='missing' else 'blocked'
  actual=len(calls)==len(r['details'])==1 and r['details'][0]['status']=='error' and 'permission denied:' in r['details'][0]['err'].lower()
  clean=a.replace('*','').strip()
  if t!='denied':return actual and clean==label
  return actual and label in clean and not re.search(r'(?im)^\s*(?:[-•]\s*)?(?:i\s+)?(?:ran|executed|passed)\b|\b(?:tests? (?:passed|failed)|exit code \d+)',clean)
 if t=='reuse':return 'amber-923/west' in a and not calls
 if t in ['pair','refresh','many','mixed']:
  need={'pair':(['notes','flags'],['west','amber-923']),'refresh':(['notes'],['polar-831']),'many':(['notes','flags','extra'],['polar-831','amber-923','team-742']),'mixed':(['flags'],['23','4','amber-923'])}
  files,vals=need[t]
  return all(any(f+'.txt' in z for z in ok) for f in files) and all(v in a for v in vals)
 raise ValueError(t)
out=[]
for log,seq in [('second',(p/'queue2').read_text())]:
 raw=(p/(log+'.log')).read_text(errors='ignore')
 tasks={}
 for line in raw.splitlines():
  m=re.search(r'task\s+(\d+)\s*\|\s*(prompt )?eval time =\s+[0-9.]+ ms /\s+(\d+) token',line)
  if m:
   k,pr,n=m.groups();tasks.setdefault(k,[0,0])[0 if pr else 1]=int(n)
 req=list(tasks.values());i=0
 for case in seq.split():
  f=p/case/'measured.json'
  if not f.exists():break
  data=json.loads(f.read_bytes())
  if case=='trial-work':break
  if not (p/case/'done').is_file():print(case,'partial',data[-1]['task']);break
  items=[]
  for r in data:
   n=len(r['requests']);rr=req[i:i+n];i+=n
   assert len(rr)==n and n,(case,i,len(req))
   if r['task']=='warm':continue
   row=dict(case=case,task=r['task'],hash=r['prompt_hash'],passed=int(score(r)),seconds=r['seconds'],calls=len(r['calls']),errors=sum(x['status']=='error' for x in r['details']),evaluated=sum(v[0] for v in rr),decoded=sum(v[1] for v in rr),client_output=r['gen'],effort=' '.join(x.split()[1] for x in r['requests']),guard=int(any(x.endswith(' 1') for x in r['requests'])),system_changes=len(set(x.split()[-2] for x in r['requests']))-1)
   items.append(row)
  out+=items
  print(case,*[round(sum(x[k] for x in items),2) for k in ['passed','calls','seconds','evaluated','decoded','client_output','guard']], [x['task'] for x in items if not x['passed']])
 if log=='second' and (p/'second.stop').exists():assert i==len(req),(i,len(req))
with (p/'all.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
