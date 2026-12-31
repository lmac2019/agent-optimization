from pathlib import Path
import sys,time,ctypes,threading,os,types
p=Path(__file__).resolve().parent
b=Path.home()/'AppData/Local/Programs/OpenCodeLocal'
q=types.ModuleType('vision')
q.__file__=str(b/'LocalQwen.py')
code=(p/'staged.py').read_text() if sys.argv[1]=='stage' else Path(q.__file__).read_text()
exec(compile(code,'launcher','exec'),q.__dict__)
name=sys.argv[2]
log=p/(name+'.log')
src=q.start
start=time.time()
real=q.subprocess.Popen
def launch(*args,**kw):
 kw['creationflags']=q.subprocess.CREATE_NO_WINDOW
 return real(*args,**kw)
q.subprocess.Popen=launch
if sys.argv[1]=='stage':
 q.__dict__['__file__']=str(b/'LocalQwen.py')
 exec(compile(code[code.index('def start():'):code.index("if __name__")].replace("(base/'last-start.log')","(logfile)"),'launcher','exec'),dictproxy:=q.__dict__)
 q.logfile=log
else:log=b/'last-start.log'
q.msvcrt=types.SimpleNamespace(kbhit=lambda:(p/(name+'.stop')).exists() or time.time()-start>1300,getwch=lambda:'q')
sample=q.gpu_monitor()
def monitor():
 while True:
  with (p/(name+'.csv')).open('a') as f:print(round(time.time()-start,1),*sample(),sep=',',file=f)
  time.sleep(2)
threading.Thread(target=monitor,daemon=True).start()
assert not (p/(name+'.stop')).exists()
q.start()
print('Shutdown',sample())
