from pathlib import Path
import sys,json,tempfile,shutil
w=Path(__file__).resolve().parents[2]/'tools'
sys.path.insert(0,str(w))
import recall as r
p=Path('testdb').resolve()
notes=json.loads((p/'recall.json').read_bytes())
for x in notes:
 if x['id']=='opencode.compaction':x['tags']=x['tags'].replace('summarize automatic','summarize')
 if x['id']=='opencode.stop' and not x['tags'].endswith('free up'):x['tags']+=' free up'
(p/'recall.json').write_text(json.dumps(notes,indent=2))
r.build(p)
for k in ['free up gpu','free gpu memory requirements','gpu memory','gpu startup','gpu free ram','release gpu','supported cpu','terminal size','which model','what is the context window']:
 print(k,r.lookup(k).split()[0],r.lookup(k,root=p).split()[0])

