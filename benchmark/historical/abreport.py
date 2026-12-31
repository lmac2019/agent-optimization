from abtasks import *
import csv,statistics,hashlib,collections
root=Path(__file__).parent
rows=[]
for w in ('v6','stock'):
 d=root/('ab13-'+w)
 records=[json.loads((d/(n+'.result')).read_text()) for n in suite if (d/(n+'.result')).exists()]
 if not records:continue
 print(w,len(records))
 for a in records:
  name=a['task']
  assert a['prompt_sha256']==hashlib.sha256(suite[name][1].encode()).hexdigest()
  assert a['returncode']==0
  assert a['events']==1, name
  a['content_pass']=a['correct']
  if not a['correct'] and not isinstance(suite[name][2],str):
   parts=[json.loads(l)['part']['text'] for l in (d/(name+'.jsonl')).read_text(encoding='utf8').splitlines() if l.startswith('{') and json.loads(l).get('type')=='text']
   if parts:
    unwrapped=re.match(r'`{3}(?:json)?\s*(.*?)\s*`{3}',parts[0].strip(),re.S)
    if unwrapped and parts[0].strip()[unwrapped.end():].strip():print('review added explanation',name)
    if unwrapped:a['content_pass']=check(name,d/'tasks'/('file' if name=='recall' else name),unwrapped[1])[0]
  rows.append(dict(variant=w,task=suite[name][0],content_pass=a['content_pass'],strict_task_pass=a['correct'] and a['strict_reply'],seconds=a['seconds'],main_request_input=a['prompt_tokens'][0],processed_input_all_requests=a['prefill'],generated_all_requests=a['generated'],session_compactions=a['compactions'],tools=' '.join(a['tools']),text_events=a['events'],prompt_hash=a['prompt_sha256']))
 print('content misses',[a['task'] for a in records if not a['content_pass']])
 short=records[1:19]
 if short: print('routine',len(short),'median',statistics.median(a['seconds'] for a in short),'totals',[round(sum(a[k] for a in short),2) for k in ['seconds','prefill','generated']])
 if len(records)==27:
  import sqlite3
  with sqlite3.connect((d/'isolated/data/opencode/opencode.db').resolve().as_uri()+'?mode=ro',uri=True) as c:
   print('compactions',c.execute("select count(*) from session_message where session_id=? and type='compaction'",((d/'sid').read_text(),)).fetchone()[0])
  print('truncations',(d/'server.log').read_text(errors='replace').count('truncated = 1'))
  print('recall',records[-1]['seconds'],records[-1]['generated'],records[-1]['tools'])
 for group,s in [('main',[x for x in records if x['task']!='health' and not x['task'].startswith('cp')]),('edits',[x for x in records if x['task'].rstrip('23') in ('patch','config','code')]),('all scored',[x for x in records if x['task']!='health']),('checkpoints',[x for x in records if x['task'].startswith('cp')])]:
  print(group,len(s),[x['task'] for x in s if not x['correct']], 'fmt misses',[x['task'] for x in s if not x['strict_reply']],{k:round(sum(x[k] for x in s),2) for k in ['seconds','prefill','generated']})
 print('session inputs',[(x['task'],x['prompt_tokens'],x['compactions']) for x in records if x['task']=='file' or x['task']=='recall' or x['task'].startswith('cp')])
 if (d/'ready').exists(): print('load',round(float((d/'ready').read_text()),1))
 if (d/'capacity.csv').exists():
  cap=list(csv.reader((d/'capacity.csv').open()))
  print('minimum free', [round(min(float(a[i]) for a in cap),1) for i in [1,2,3]])
if len(rows)==2*len(suite):
 assert all(r['prompt_hash']==s['prompt_hash'] for r,s in zip(rows,rows[len(suite):]))
 with (root.parent/'outputs/Qwen4-comparison.csv').open('w',newline='',encoding='utf8') as f:
  writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)


