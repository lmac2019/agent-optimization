import sys,csv,time,statistics,re,json,types
from pathlib import Path
w=Path(__file__).resolve().parents[2]/'tools'
test=Path('questions.txt').read_text().splitlines()
s=Path('../mem48/check.py').read_text()
d={}
exec(s[s.index('queries='):s.index('qual=[]')],d)
test+=[k+'|'+q for k,q in zip(d['keys'],d['queries'])]
test+=Path('holdout.txt').read_text().splitlines()
test+=Path('validation.txt').read_text().splitlines()
test+=Path('finalcheck.txt').read_text().splitlines()
out=[]
for v in ['original','new']:
 f=Path('recall_original.py')
 if not f.exists():continue
 r=types.ModuleType(v);r.__file__=str(w/'recall.py')
 exec(compile(f.read_text(encoding='utf8'),str(f),'exec'),r.__dict__)
 root=w if v=='original' else Path('testdb').resolve()
 for i,x in enumerate(test):
  k,q=x.split('|')
  if '.' not in k and k!='-':k='opencode.'+k
  a=r.lookup(q,root=root);key=a.split()[0] if not a.startswith('No matching') else '-'
  out.append(dict(version=v,group='finalcheck' if i>=85 else 'validation' if i>=67 else 'second' if i>=49 else 'legacy' if i>=32 else 'negative' if k=='-' else 'natural',query=q,expected=k,top=key,passed=int(k==key),chars=len(a)))
 for g in ['natural','negative','legacy','second','validation','finalcheck']:
  rows=[x for x in out if x['version']==v and x['group']==g]
  print(v,g,sum(x['passed'] for x in rows),len(rows),sum(x['chars'] for x in rows),[(x['expected'],x['top']) for x in rows if not x['passed']])
 for k,n in r.catalog(w)[0].items():assert n['fact'] in r.lookup(k,root=root)
with open('memory.csv','w',newline='') as h:
 writer=csv.DictWriter(h,fieldnames=out[0]);writer.writeheader();writer.writerows(out)


