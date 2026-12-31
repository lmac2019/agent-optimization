import sys,subprocess as sp,json,urllib.request as url
from pathlib import Path
p=Path(__file__).resolve().parent
key=(Path.home()/'AppData/Local/Programs/OpenCodeLocal/api.key').read_text().strip()
http=url.build_opener(url.ProxyHandler({}))
def tokenize(s):
 req=url.Request('http://127.0.0.1:18764/tokenize',json.dumps(dict(content=s.decode(),add_special=False)).encode(),{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
 with http.open(req,timeout=25) as r:return len(json.load(r)['tokens'])
totals=[]
for i in range(6):
 vals=[]
 for folder,flags in [('base44',[]),('filters44',[]),('filters44',['--signals-only'])]:
  cmd=[sys.executable,'-B',p/'noise.py',str(i)]
  proc=sp.run([sys.executable,'-B',p/folder/'cmdbrief.py',*flags,'--',*cmd],capture_output=True)
  assert proc.returncode==[1,2,7,3,0,17][i]
  vals.append(tokenize(proc.stdout))
 totals.append(vals)
print(totals,list(map(sum,zip(*totals))))
(p/'cmdtokens44.json').write_text(json.dumps(totals))
