from pathlib import Path
p=Path(__file__).parent
f=p/'grade44.py'
s=f.read_text().replace(' if not data:continue',' if not data and not (p/(case+".txt")).is_file():continue')
s=s.replace("if t=='fix':return not r['calls'] and 'signal=level(text)==\"error\"ormark.search(text)orsummary.search(text)' in a.replace(\"'\",'\"').replace(' ','')",'''if t=='fix':
  import ast
  snippet=re.sub(r'^...python\\s*|^...\\n|...$','',r['answer'].strip()).strip() if r['answer'].strip().startswith(chr(96)*3) else r['answer'].strip()
  try:tree=ast.parse(snippet)
  except SyntaxError:return False
  gold=ast.parse("signal = level(text)=='error' or MARK.search(text) or SUMMARY.search(text)")
  return not r['calls'] and ast.dump(tree)==ast.dump(gold)''')
s=s.replace('  ok=check(r,good)','  ok=check(r,good)\n  if r["task"] in ["shell","filtered"]:ok=ok and r["calls"]==["shell"] and r["exit"] in [[0],[None]]')
f.write_text(s)
f=p/'count44.py'
s=f.read_text().replace("assert tr[0].startswith('primary low')","assert tr[0].startswith('primary low')")
f.write_text(s)
(p/'checkpoint44.py').write_text((p/'checkpoint43.py').read_text().replace('match43','match44').replace('Comparison-storage','Round44-storage'))
