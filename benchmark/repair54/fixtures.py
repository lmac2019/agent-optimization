from pathlib import Path
import shutil
def setup(d,kind):
 d.mkdir(exist_ok=True)
 root=Path(__file__).resolve().parent
 name=kind+'.py'
 s=(root/name).read_text()
 if kind=='flatcfg':
  s=s.replace('sorted(hits)[:limit]','sorted(hits[:limit])').replace('truncated=len(hits)>limit','truncated=len(hits)>=limit')
  for k in 'zmda':(d/(k+'.cfg')).write_text('region='+('east' if k=='m' else 'west'))
 else:
  s=s.replace("item['last']=n","item['last']=item['first']").replace("item['count']+=1","item['count']+=2")
  (d/'sample.log').write_text('ERROR timeout\nWARNING disk\nERROR timeout\nready\nERROR timeout\n')
 (d/name).write_text(s)
 shutil.copyfile(root/'check.py',d/'check.py')
 return name
