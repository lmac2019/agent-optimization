from pathlib import Path
import tempfile,shutil,subprocess,sys
root=Path(__file__).resolve().parent
code=(root/'check.py').read_text().split('class Tests')[0]+"""
if cfg:
 files=[]
 for key in ['f','b','h','c','d']:
  path=root/(key+'.cfg')
  path.write_text('mode=live' if key!='h' else 'mode=dev')
  files.append(path)
 for limit in (1,2,3,4,5):
  result=ns['resolve'](files,where=['mode=live'],limit=limit)
  assert result==dict(checked=5,total=4,matches=['b.cfg','c.cfg','d.cfg','f.cfg'][:limit],truncated=limit<4)
 assert ns['resolve'](files,keys=['mode'])['mode']==['live','d.cfg:1']
else:
 p=root/'events.log'
 p.write_text('ERROR disk\\nOK\\nWARNING io\\nERROR timeout\\nERROR disk\\nWARNING io\\nERROR disk\\nWARNING io')
 r=ns['scan'](p)
 assert r['lines_scanned']==8 and r['matches']==7
 assert [(g['first'],g['last'],g['count']) for g in r['shown']]==[(1,7,3),(4,4,1),(3,8,3)]
 assert ns['scan'](p,errors=True)['matches']==4
 assert ns['scan'](p,find='WARNING')['shown'][0]['count']==3
 assert ns['scan'](p,top=1)['shown'][0]['last']==7
 assert ns['scan'](p,at=4)['shown'][0]['first']==4
"""
def grade(src,kind):
 with tempfile.TemporaryDirectory(dir=root/'precheck') as temp:
  d=Path(temp)
  shutil.copyfile(src,d/(kind+'.py'))
  (d/'accept.py').write_text(code)
  r=subprocess.run([sys.executable,'-I','-B','accept.py'],cwd=d,capture_output=True,timeout=8)
  return r.returncode==0
if __name__=='__main__':
 for k in ('flatcfg','logscan'):
  print(k,grade(root/(k+'.py'),k))
