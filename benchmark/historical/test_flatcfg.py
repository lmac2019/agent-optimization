import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from flatcfg import resolve
with tempfile.TemporaryDirectory() as folder:
 a,b=[Path(folder)/f for f in ('a.ini','b.cfg')]
 a.write_text('x=5\ny=3\n')
 b.write_text('x=0\nz=\n')
 assert resolve([a,b],keys=['y','x','z','missing'])=={'y':['3','a.ini:2'],'x':['0','b.cfg:1'],'z':['','b.cfg:2'],'missing':None}
 assert resolve([a,b],where=['x=0'])['matches']==['b.cfg']
 assert resolve([b,a],keys=['x'])['x'][0]=='5'
 b.write_text('x=5\n')
 assert resolve([a,b],where=['x=5'],limit=1)==dict(checked=2,total=2,matches=['a.ini'],truncated=True)
 for txt,arg in [('x=1\nx=2',dict(keys=['x'])),('[x]\nx=1',dict(keys=['x'])),('z=8',dict(where=['x=1'])),('token=test',dict(keys=['token'])),('x=a # comment',dict(keys=['x']))]:
  b.write_text(txt)
  try:resolve([b],**arg)
  except ValueError:continue
  raise AssertionError(txt)
print('9 edge checks passed')
