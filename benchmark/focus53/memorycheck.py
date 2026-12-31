import sys,shutil,json,tempfile,sqlite3
from pathlib import Path
w=Path(__file__).resolve().parents[2]/'tools'
sys.path.insert(0,str(w))
import recall as r
p=Path('testdb').resolve()
def check(root):
 notes=r.catalog(root)[0]
 assert len(notes)==24
 for k,v in notes.items():assert v['fact'] in r.lookup(k,root=root)
 assert 'opencode.compaction-test' in r.lookup('opencode.compaction',depth=1,root=root)
 assert 'opencode.' not in r.lookup('opencode.compaction',scope='codex',root=root)
 assert 'codex.' not in r.lookup('codex.multi',scope='opencode',root=root)
 assert len(r.lookup('opencode.compaction',depth=1,budget=160,root=root))<=160
check(p)
base=r.catalog(w)[0];new=r.catalog(p)[0]
assert base.keys()==new.keys()
assert all(dict(base[k],tags=new[k]['tags'])==new[k] for k in base)
print('tags changed',sum(base[k]!=new[k] for k in base))
with tempfile.TemporaryDirectory(dir=p) as temp:
 root=Path(temp)
 for f in [*r.DOCS,'recall.json','recall.sqlite']:shutil.copyfile(p/f,root/f)
 (root/'OpenCode.md').write_text('changed')
 assert 'source changed' in r.lookup('opencode.compaction',root=root)
 (root/'recall.json').write_bytes((root/'recall.json').read_bytes()+b' ')
 try:r.lookup('opencode.model',root=root)
 except ValueError:pass
 else:raise AssertionError
if 'publish' in sys.argv:
 check(w)
 assert (w/'recall.py').read_bytes()==Path('recall_original.py').read_bytes()
 backup=Path('backup');backup.mkdir()
 for f in ['recall.json','recall.sqlite']:shutil.copyfile(w/f,backup/f)
 stage=w/'recall.round53.tmp'
 with stage.open('xb') as h:h.write((p/'recall.json').read_bytes())
 assert (w/'recall.json').read_bytes()==(backup/'recall.json').read_bytes()
 stage.replace(w/'recall.json')
 try:r.build(w);check(w)
 except Exception:
  shutil.copyfile(backup/'recall.json',w/'recall.json');r.build(w);raise
 import csv
 for x in csv.DictReader(open('memory.csv')):
  if x['version']=='new':
   hit=r.lookup(x['query'])
   assert ('-' if hit.startswith('No matching') else hit.split()[0])==x['top']
 print('live lookup parity')
