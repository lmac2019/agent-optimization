from pathlib import Path
import csv,json,re,ast,collections
rows=[]
for x in csv.DictReader(open('turns.csv')):
 case=x['case'];k=case.split('-')[1]
 r=next(y for y in json.loads(Path(case,'measured.json').read_bytes()) if y['task']==x['task'])
 t=r['task'];a=r['answer']
 badmarkup=bool(re.search(r'<(?:tool_call|function=|parameter=)',a))
 errors=[y for y in r['details'] if y['status']=='error']
 successful=[y for y in r['details'] if y['status']=='completed']
 reads=set()
 for d in successful:
  if d['name']=='read':
   try:reads.add(Path(ast.literal_eval(d['arg'])['path']).name)
   except Exception:pass
 need={'flatcfg.py','logscan.py'} if k=='integrated' else {k+'.py'}
 if t in ('scope','audit','investigate'):
  met=need<=reads and set(r['calls'])=={'read'}
 elif t in ('repair','events','catalog'):
  met=x['recovery']=='1' and x['acceptance']=='1'
 else:
  met=not int(x['edits']) and ((t=='review' and need<=reads and x['exit_codes']=='0') or (t=='gate' and x['exit_codes']=='0 0' and set(r['calls'])=={'shell'}))
 clean=bool(met and a.strip() and not badmarkup and not errors)
 rows.append(dict(case=case,task=t,reads=' '.join(sorted(reads)),blocked=sum('Permission denied:' in e['err'] for e in errors),other_errors=sum('Permission denied:' not in e['err'] for e in errors),markup=int(badmarkup),clean=int(clean)))
stats=collections.defaultdict(list)
for x in rows:
 v,k=x['case'].split('-')[:2]
 stats['joint' if k=='integrated' else 'separate',v].append(x)
for key,g in stats.items():
 print(*key,len(g),*[sum(x[k] for x in g) for k in ('clean','blocked','other_errors','markup')])
with open('quality.csv','w',newline='') as h:
 w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
