from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'staged.py').read_text()
s=s.replace("   ready=False;bad=0", """   props=urllib.request.Request('http://127.0.0.1:18764/props',headers=dict(req.header_items()))
   ready=False;bad=0""")
s=s.replace('     if ready:\n      done.set()',"""     if ready:
      with opener.open(props,timeout=5) as response:
       if json.load(response).get('modalities',{}).get('vision') is not True:
        raise RuntimeError('The local server did not enable vision. Check the mmproj file and last-start.log.')
      done.set()""")
assert s.count("get('vision')")==1
s=s.replace("projector=folder/","projector=folder/")
(p/'full.py').write_text(s)
(p/'staged.py').write_text(s.replace("'--image-max-tokens','2048'","'--image-max-tokens','1024'"))
