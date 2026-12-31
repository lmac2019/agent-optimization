from abclient import *
def sql_compact(sid):
 c=sqlite3.connect((dst/'data/opencode/opencode.db').as_uri()+'?mode=ro',uri=True)
 try:return c.execute("select count(*) from session_message where session_id=? and type='compaction'",(sid,)).fetchone()[0]
 finally:c.close()
def turn(name):
 raw,elapsed,rc,offset=run(name)
 items=[]
 for line in raw.decode('utf8',errors='replace').splitlines():
  try:items.append(json.loads(line))
  except ValueError:pass
 ids=set(x['sessionID'] for x in items if 'sessionID' in x)
 if len(ids)!=1:raise RuntimeError(('missing session',rc))
 sid=ids.pop()
 tag='file' if name.startswith('cp') or name=='recall' else name
 if name=='file':(srv/'sid').write_text(sid)
 elif tag=='file':assert (srv/'sid').read_text()==sid
 parts=[x.get('part',{}) for x in items]
 texts=[x['text'] for x in parts if x.get('type')=='text']
 tools=[x.get('tool','?') for x in parts if x.get('type')=='tool']
 ts=[x['tokens'] for x in parts if x.get('type')=='step-finish' and 'tokens' in x]
 answer=texts[0].strip() if texts else ''
 try:passed,fmt=check(name,srv/'tasks'/tag,answer)
 except Exception as err:print('check',type(err).__name__);passed=fmt=False
 if name=='health' and not passed:raise RuntimeError('health failed')
 if rc!=0 or not ts or not answer:print('Missing response for',name,flush=True)
 with (srv/'server.log').open('rb') as f:f.seek(offset);s=f.read().decode(errors='replace')
 def tok(key):return sum(map(int,re.findall(r'\| +'+key+r' time\s*=\s*[\d.]+ ms /\s*(\d+) tokens',s)))
 prompt=suite[name][1]
 result=dict(model=who,task=name,correct=passed and not rc,strict_reply=fmt,seconds=elapsed,prompt_tokens=[x['input']+x['cache']['read'] for x in ts],prefill=tok('prompt eval'),generated=tok('eval'),compactions=sql_compact(sid),tools=tools,events=len(texts),prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),returncode=rc)
 (srv/(name+'.result')).write_text(json.dumps(result))
 print(name,passed,fmt,result['prompt_tokens'],result['generated'],tools[:6],answer[:115],flush=True)
 if rc!=0 or not ts:raise RuntimeError('OpenCode failure')
if __name__=='__main__':
 for name in (sys.argv[2:] or list(suite)):
  if (srv/(name+'.result')).exists():continue
  turn(name)
