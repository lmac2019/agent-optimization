import csv,json,statistics
from pathlib import Path
p=Path('work/match44-v6')
o=Path('outputs')
def read(k):return list(csv.DictReader((o/f'Round44-{k}.csv').open(encoding='utf-8-sig')))
rows=read('turns')
tokens={a['case']:a for a in read('tokens')}
def stats(names):
 d=[r for r in rows if r['case'] in names]
 def val(k):return round(sum(float(r[k] or 0) for r in d),2)
 def tok(k):return sum(int(tokens[n][k]) for n in names)
 return [int(val('passed')),len(d),val('seconds'),int(val('tool_calls')),int(val('output')),tok('prompt_eval'),tok('decoded'),max(int(r['peak_input'] or 0) for r in d),max(float(r['seconds']) for r in d)]
head=['profile','suite','passed','turns','seconds','tool_calls','output_tokens','server_prompt_eval','server_decode','peak_input','slowest_s']
out=[]
for group in [['core','fresh','core2','fresh2'],['project'],['projectscope'],['long','longlate','longdyn','longverifydyn','longverify']]:
 for m in ['live','local']:
  cases=[m+'-'+g for g in group]
  if group[0]=='long':
   cases=[k for k in cases if (p/k/'done').exists()]
  elif not all((p/k/'done').exists() for k in cases):continue
  for ns in ([[n] for n in cases] if group[0]=='long' else [cases]):
   data=[m,ns[0].split('-')[1] if len(ns)==1 else 'routine',*stats(ns)]
   print(*data);out.append(data)
 if group[0]!='long':
  for g in group:
   a,b=([r['prompt'] for r in rows if r['case']==m+'-'+g] for m in ['live','local'])
   if a and b and 'timeout' not in a+b:assert a[:len(b)]==b[:len(a)]
for r in rows:
 if r['case'].endswith('scope') and r['task'] in ['shell','filtered']:print(r['case'],r['task'],r['passed'],r['seconds'],r['peak_input'],r['output'])
with (o/'Round44-summary.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(head);w.writerows(out)
