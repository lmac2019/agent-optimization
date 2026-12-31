import ast,unittest
from pathlib import Path
root=Path(__file__).resolve().parent
import sys
cfg=sys.argv.pop()=='flatcfg'
name='flatcfg.py' if cfg else 'logscan.py'
src=(root/name).read_text(encoding='utf-8-sig')
reference=(root.parent.parent/name).read_text(encoding='utf-8-sig')
# Validate edits against the trusted source before execution. Only two expressions may vary.
def normalized(s):
 tree=ast.parse(s)
 for n in ast.walk(tree):
  if cfg and isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='dict' and any(k.arg=='truncated' for k in n.keywords):
   for k in n.keywords:
    if k.arg in ('truncated','matches'):k.value=clean(k.value)
  if not cfg and isinstance(n,ast.AugAssign) and ast.unparse(n.target)=="item['count']" and isinstance(n.op,ast.Add):
   n.value=clean(n.value)
  if not cfg and isinstance(n,ast.Assign) and ast.unparse(n.targets[0]) in ("item['last']","item['count']"):
   n.value=clean(n.value)
 return ast.dump(tree)
def clean(expr):
 for n in ast.walk(expr):
  if isinstance(n,ast.Call) and (not isinstance(n.func,ast.Name) or n.func.id not in ('sorted','len','min','max')):raise ValueError('unexpected call')
  if isinstance(n,ast.Name) and n.id not in ('sorted','len','min','max','hits','limit','item','n'):raise ValueError('unexpected variable')
  if isinstance(n,(ast.Attribute,ast.NamedExpr,ast.Lambda,ast.BinOp,ast.comprehension,ast.Starred)):raise ValueError('unexpected operation')
 return ast.Constant(0)
if normalized(src)!=normalized(reference):raise ValueError('unexpected edits outside benchmark scope')
# Compare counter updates in a separate restricted expression.
ns={'__name__':'fixture'}
exec(compile(src,name,'exec'),ns)
class Tests(unittest.TestCase):
 def select(self,n):
  return ns['resolve']([root/x for x in ['z.cfg','m.cfg','d.cfg','a.cfg']],where=['region=west'],limit=n)
 def scan(self):
  return ns['scan'](root/'sample.log')
 def test_first(self):
  if cfg:self.assertEqual(self.select(2)['matches'],['a.cfg','d.cfg'])
  else:self.assertEqual(self.scan()['shown'][0]['last'],5)
 def test_second(self):
  if cfg:self.assertFalse(self.select(3)['truncated'])
  else:self.assertEqual(self.scan()['shown'][0]['count'],3)
 def test_preserve(self):
  if cfg:self.assertEqual(self.select(2)['total'],3)
  else:self.assertEqual(self.scan()['shown'][0]['first'],1)
 def test_control(self):
  if cfg:self.assertTrue(self.select(1)['truncated'])
  else:self.assertEqual(self.scan()['matches'],4)
if __name__=='__main__':unittest.main()
