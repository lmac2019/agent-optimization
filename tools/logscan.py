"""Stream a local log and return bounded, grouped evidence with line numbers."""
import argparse, collections, json, pathlib, re, sys
ANSI = re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')
ERR = re.compile(r'(?i)(?:\b(?:error|fatal|critical|exception|panic|failure|failed|traceback|denied|unsupported|cannot)\b|\b\w+(?:Error|Exception):|^\d+(?:\.\d+)+\s+E\s+|There was a problem when|exit code[ :=]+[1-9])')
WARN = re.compile(r'(?i)(?:^\s*warn(?:ing)?\b|\bwarn(?:ing)?\s*[:\]]|(?-i:\bWARN(?:ING)?\b)|\b\w+Warning:|^\d+(?:\.\d+)+\s+W\s+|longer than the specified maximum)')
NEG = re.compile(r'(?i)\b(?:0|no)\s+(?:errors?|failures?)\b|\berrors?\s*[:=]\s*0\b')
PREFIX = re.compile(r'^\s*(?:\[?\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d[0-9.:,+Z-]*\]?|\d+(?:\.\d+){2,}\s+[A-Z])\s*')
PAIR = re.compile(r'''(?ix)((?:["']?(?:api[-_]?key|access_token|refresh_token|token|password|passwd|secret|authorization|cookie)["']?\s*[:=]\s*|--(?:api[-_]?key|token|password|secret)\s+))(?:bearer\s+|basic\s+)?(?:"[^"]*"|'[^']*'|[^\s,;]+)''')
CRED = re.compile(r'(?i)\b(?:bearer\s+\S+|sk-[a-z0-9_-]{10,}|gh[pousr]_\w{10,})')
def clean(s):
    s=ANSI.sub('',s).strip()
    s=PAIR.sub(r'\1[redacted]',s)
    s=CRED.sub('[redacted]',s)
    s=re.sub(r'(?i)(https?://)[^/\s]+@',r'\1[redacted]@',s)
    s=re.sub(r'(?i)([A-Z]:\\Users\\)[^\\\s]+',r'\1[user]',s)
    return ' '.join(s.split())

def lines(path):
    with path.open('rb') as f: bom=f.read(2)
    enc='utf-16' if bom in (b'\xff\xfe',b'\xfe\xff') else 'utf-8-sig'
    with path.open(encoding=enc,errors='replace') as f:
        for i,s in enumerate(f,1):
            yield i,clean(s)

def level(s):
    t=NEG.sub('',s)
    if ERR.search(t):return 'error'
    if WARN.search(t):return 'warning'
    return 'other'

def scan(path,find=None,at=None,context=0,top=5,width=180,errors=False):
    counts=collections.Counter()
    groups={}
    omitted=hits=n=0
    stream=lines_until(path,at+context) if at else lines(path)
    for n,s in stream:
        kind=level(s)
        counts[kind]+=1
        if at:
            if n!=at: continue
        elif find:
            if find.casefold() not in s.casefold(): continue
        elif kind=='other' or (errors and kind!='error'):continue
        hits+=1
        message=PREFIX.sub('',s)[:512]
        if message.startswith('model has unused tensor ') and not find and not at:
            message='model has unused tensor'
        sig=(kind,message)
        if sig not in groups:
            if len(groups)>=4096:
                omitted+=1
                continue
            groups[sig]=dict(level=kind,first=n,last=n,count=0,sample=s[:width])
        item=groups[sig]
        item['last']=n
        item['count']+=1
    ranked=sorted(groups.values(), key=lambda g:({'error':0,'warning':1,'other':2}[g['level']],-g['count'],g['first']))[:top]
    result=dict(file=path.name,lines_scanned=n,levels=dict(counts),matches=hits,
                groups=len(groups),ungrouped_matches=omitted,shown=ranked)
    if context and ranked:
        wanted={i for g in ranked for i in range(max(1,g['first']-context),g['first']+context+1)}
        last=max(wanted)
        result['context']={i:s[:width] for i,s in lines_until(path,last) if i in wanted}
    return result

def lines_until(path,last):
    for n,s in lines(path):
        yield n,s
        if n>=last:break

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('log',type=pathlib.Path)
    search=p.add_mutually_exclusive_group()
    search.add_argument('--find',help='case-insensitive literal search')
    search.add_argument('--at',type=int,help='one-based line number')
    search.add_argument('--errors',action='store_true')
    p.add_argument('--context',type=int,choices=range(6),default=0,metavar='0..5')
    p.add_argument('--top',type=int,choices=range(1,11),default=5,metavar='1..10')
    p.add_argument('--width',type=int,default=180)
    p.add_argument('--json',action='store_true')
    a=p.parse_args()
    if not 40<=a.width<=500 or (a.at is not None and a.at<1): p.error('Width must be 40–500 and line number positive.')
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(errors='replace')
    try: r=scan(a.log,a.find,a.at,a.context,a.top,a.width,a.errors)
    except OSError as e: p.exit(2,f'Cannot read log: {e}\n')
    if a.json:
        print(json.dumps(r,ensure_ascii=False))
        return
    print(f"{r['file']} | {r['lines_scanned']} lines scanned | {r['matches']} hits | {r['groups']} groups | {r['ungrouped_matches']} ungrouped")
    for g in r['shown']:
        print(f"{g['level']} x{g['count']} L{g['first']}..{g['last']}  {g['sample']}")
    for n,s in r.get('context',{}).items():print(f'  L{n}  {s}')
if __name__=='__main__':main()
