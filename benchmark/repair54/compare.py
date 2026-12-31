from pathlib import Path
import csv,json,collections,hashlib,re
p=Path.cwd()
sessions=list(csv.DictReader(open('summary.csv')))
turns=list(csv.DictReader(open('turns.csv')))
stats=collections.defaultdict(list)
for x in sessions:
 case=x['case'];v,k=case.split('-')[:2]
 stats['joint' if k=='integrated' else 'separate',v].append(x)
 cols='seconds reason generated evaluated calls tool_errors edits hints recovered accepted final gate'.split()
def aggregate(rows):
 return {k:(round(sum(float(r[k]) for r in rows),2) if k=='seconds' else sum(int(r[k]) for r in rows)) for k in cols}
print('set profile runs',*cols)
for key,group in stats.items():
 print(*key,len(group),*aggregate(group).values())
for x in sessions:
 case=x['case']
 data=json.loads((p/case/'measured.json').read_bytes())
 for r in data:
  if r['task'] in ['warm','scope','investigate','audit']:continue
  if r['task'] in ['repair','events','catalog'] and (r['exit'].count(1)!=1 or r['exit'].count(0)!=1):print('check',case,r['task'],r['exit'])
  if r['task'] in ['review','gate'] and r['exit'].count(0)!=(2 if r['task']=='gate' else 1):print('gate',case,r['exit'])
for key in stats:
 seq=[x for x in turns if x['case'] in {s['case'] for s in stats[key]}]
 print(*key,dict(collections.Counter(y for r in seq for y in r['route'].split())))
