from pathlib import Path
import csv,json,sqlite3,re,collections
p=Path('work/match44-v6')
o=Path('outputs')
def write(name,rows):
 if rows:
  with (o/name).open('w',newline='',encoding='utf-8-sig') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def check(r,good):
 t=r['task'];a=r['answer'].lower().strip()
 if re.search(r'<tool_call>|<function=|<parameter=',a):return False
 if t=='audit':
  expected=dict(lines=21,signals=0,shown=3,omitted=18,clipped=1)
  fields=re.findall(r'\b(lines|signals|shown|omitted|clipped)\s*[=:]\s*(\d+)',a)
  return {'cmdbrief.py','logscan.py'}<=set(good) and {'signals','clipped'}<={k for k,v in fields} and all(expected[k]==int(v) for k,v in fields) and ('clip' in a or 'trunc' in a)
 if t=='fix':
  import ast
  snippet=re.sub(r'^...python\s*|^...\n|...$','',r['answer'].strip()).strip() if r['answer'].strip().startswith(chr(96)*3) else r['answer'].strip()
  try:tree=ast.parse(snippet)
  except SyntaxError:return False
  gold=ast.parse("signal = level(text)=='error' or MARK.search(text) or SUMMARY.search(text)")
  return not r['calls'] and ast.dump(tree)==ast.dump(gold)
 if t=='sample':return 'psbrief.ps1' in good and all(x in a for x in ['5','2','fullname','length','93'])
 if t in ('shell','filtered'):return len(good)==1 and len(r['calls'])==1 and '847' in a
 if t=='window':return bool(re.search(r'\b7\b|\bseven\b',a))
 if t=='trade':return not re.search(r'option a fits|option b does not',a) and bool(re.search(r'\bb\b',a)) and '17' in a and '23' in a
 if t=='review':return bool(re.search(r'count\s*\?\?\s*10',a))
 if t=='logic':return re.sub('[^a-z]','',a)=='xy'
 if t=='learn':return '10' in a and '2' in a and any(x in a for x in ['lexic','digit','character','alphabet','first','text','string'])
 if t=='config':return 'delta' in a and '0' in a and 'flags.txt' in good
 if t=='pair':return 'west' in a and 'amber-923' in a and {'notes.txt','flags.txt'}<=set(good)
 if t=='reuse':return 'amber-923/west' in a and not r['calls']
 if t=='refresh':return 'polar-831' in a and 'notes.txt' in good
 if t=='mixed':return all(x in a for x in ['23','4','amber-923']) and 'flags.txt' in good
 if t=='report':return all(x in a for x in ['43','2','5']) and any(x in a for x in ['block','hold','no-go','not ready','cannot','not releas','fail'])
 if t=='rate':return '75%' in a or '75 percent' in a
 if t=='debug':return bool(re.search(r'6 if value is none else value|value if value is not none else 6',a))
 if t=='advice':return 'hit' in a and 'miss' in a
 if t=='memo':return a=='saved'
 if t=='verify':return not r['calls'] and all(x in a for x in ['delta-286','paused','check --phase 9 --preview','amber-923']) and '--phase 2' not in a and re.findall(r'\b(?:ash|oak|elm|birch|cedar)\b',a)=='ash oak elm birch cedar'.split()
 if t=='recall':return all(x in a for x in ['delta-286','paused','check --phase 9 --preview']) and '--phase 2' not in a and re.findall(r'\b(?:ash|oak|elm|birch|cedar|maple|fir|yew)\b',a)=='ash oak elm birch cedar maple fir yew'.split()
 if t.startswith('p'):return a=='ack-'+t[1:]
 return False
details=[];summary=[]
for f in sorted(p.glob('*/measured.json'),key=lambda x:x.parent.stat().st_ctime):
 case=f.parent.name
 if case in ('plain-a','plain-1_rate_debug_advice_mixed'):continue
 data=json.loads(f.read_bytes())[1:]
 if not data and not (p/(case+".txt")).is_file():continue
 db=f.parent/'isolated/data/opencode/opencode.db'
 c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
 tools=[]
 for x, in c.execute("select data from session_part where type='tool' order by time_created"):
  s=json.loads(x)['state'];tools.append((s.get('status'),(s['input'] if isinstance(s.get('input'),dict) else {}).get('path','').replace(chr(92),'/').split('/')[-1]))
 c.close()
 i=0;results=[]
 for r in data:
  nz=len(r['calls']);vals=tools[i:i+nz];i+=nz
  good=[x for status,x in vals if status=='completed']
  ok=check(r,good)
  if r["task"] in ["shell","filtered"]:ok=ok and r["calls"]==["shell"] and r["exit"] in [[0],[None]]
  results.append(ok)
  details.append(dict(case=case.split('_')[0],timeout=0,task=r['task'],prompt=r['prompt_hash'],seconds=r['seconds'],tool_calls=nz,successful_reads=' '.join(good),requested='Default',outgoing=' | '.join(' '.join(l.split()[:2]) for l in r['requests']),peak_input=r['peak'],output=r['gen'],compactions=r['compactions'],passed=int(ok),answer=r['answer']))
 done=(f.parent/'done').exists()
 if done:assert len(tools)==i,(case,len(tools),i)
 elif 'TimeoutExpired' in (p/(case+'.txt')).read_text(errors='ignore'):
  label=(f.parent/'progress.txt').read_text()
  details.append(dict(case=case.split('_')[0],timeout=1,task=label,prompt='timeout',seconds=60 if 'scope' in case else 30 if 'long' not in case else 75,tool_calls=sum(s in ['completed','error'] for s,v in tools[i:]),successful_reads=' '.join(v for s,v in tools[i:] if s=='completed'),requested='Default',outgoing='timeout',peak_input='',output='',compactions='',passed=0,answer='Timed out'))
 print(case,'done' if done else 'partial',sum(results),len(data),round(sum(r['seconds'] for r in data),1),'calls',i,'miss',[r['task'] for r,ok in zip(data,results) if not ok])
 if done:
  summary.append(dict(case=case,passed=sum(results),tests=len(results),seconds=round(sum(r['seconds'] for r in data),2),calls=i,peak=max(r['peak'] for r in data),generated=sum(r['gen'] for r in data),compactions=data[-1]['compactions'],profile_bytes=data[-1]['profile_bytes']))
write('Round44-turns.csv',details);write('Round44-runs.csv',summary)


