import csv,json,collections
from pathlib import Path
rows=list(csv.DictReader(open('all.csv')))
assert len(rows)==48
buckets=collections.defaultdict(list)
for x in rows:
 case=x['case'];v,k=case.split('-');t=x['task']
 a=next(y for y in json.loads(Path(case,'measured.json').read_bytes()) if y['task']==t)
 assert x['client_output']==x['decoded']
 x.update(requested='auto',context=a['peak'],native_compactions=a['compactions'])
 for kind in (['all logs']+(['initial'] if t=='log' else [])+(['follow'] if t in ['log','prior','position'] else []) if k.startswith('logs') else ['reads']):
  buckets[kind,v].append(x)
for (kind,v),g in buckets.items():
 assert sorted(r['hash'] for r in g)==sorted(r['hash'] for r in buckets[kind,'installed'])
 print(kind,v,len(g),*[round(sum(float(r[k]) for r in g),2) for k in ('passed','seconds','calls','evaluated','decoded','native_compactions')],max(int(r['context']) for r in g))
for case in ['compact-logs','compact-logs2']:
 audit=[json.loads(x) for x in Path(case,'audit').read_text().splitlines()]
 print(case,[(x[0],x[2]) for x in audit])
 assert all('flow.log' in a[1] for a in audit if a[2])
 assert sum(a[2] for a in audit)==3 and any(a[0]>33000 and not a[2] for a in audit)
with open('checks.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for v in ['original','new']:
 g=[r for r in csv.DictReader(open('memory.csv')) if r['version']==v]
 print(v,len(g),sum(int(r['passed']) for r in g),sum(int(r['chars']) for r in g))
print('min',*[round(min(float(x[i]) for x in csv.reader(open('second.csv'))),2) for i in (1,2,3)])
print('retained MiB',round(sum(x.stat().st_size for x in Path('.').rglob('*') if x.is_file())/2**20,2))
