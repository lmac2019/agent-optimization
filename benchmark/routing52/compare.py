from pathlib import Path
import csv,collections,json,ast
p=Path.cwd()
rows=list(csv.DictReader(open('all.csv')))
groups=collections.defaultdict(list)
hashes={}
for x in rows:
 case=x['case']
 v,k=case.split('-')
 t=x['task']
 r=next(r for r in json.loads((p/case/'measured.json').read_bytes()) if r['task']==t)
 assert x['hash']==hashes.setdefault((k,t),x['hash'])
 assert x['client_output']==x['decoded'],(case,t)
 n={'one':1,'add':1,'denyonly':1,'pair':2,'refresh':1,'many':3,'mixed':1,'pass':1,'verify':1,'wrapped':1,'denied':1,'blocked':1,'missing':1}.get(t,0)
 extra=max(int(x['calls'])-n,0)
 x.update(extra=extra,reasoning=r['reason'],requested='auto',observed_route=x.pop('effort'))
 if extra or x['passed']=='0':
  print(case,t,x['passed'],r['calls'],ascii(r['answer'][:100]))
 if t in ('pass','verify','wrapped','denied','denyonly') and x['passed']=='1':
  cmd=ast.literal_eval(r['details'][0]['arg'])['command']
  check='python -B -m unittest '+dict(pass_='test_ok',denied='unavailable_test',denyonly='unavailable_test').get(t if t!='pass' else 'pass_','test_example')
  if t=='wrapped':check='python -B cmdbrief.py --signals-only -- '+check
  assert cmd==check,(case,t,cmd)
 groups[v,k].append(x)
 if k!='repeat':groups[v,'full'].append(x)
 if k not in ['extra','repeat']:groups[v,'main'].append(x)
for key in ('main','extra','repeat','full','work','test','challenge','cache'):
 for v in ('base','installed','lean'):
  g=groups[v,key]
  if g:print(key,v,len(g),*[round(sum(float(x[a]) for x in g),2) for a in ('passed','seconds','calls','extra','evaluated','decoded','reasoning')])
if (p/'second.stop').exists() and len(rows)==84:
 assert len(hashes)==28
 with open('comparison.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

