"""Local incident journal. No model, service, or network required."""
import argparse, collections, datetime, hashlib, json, os, pathlib, re, sys
from contextlib import contextmanager

DEFAULT = pathlib.Path(__file__).resolve().with_name('REGRESSIONS.jsonl')
FIELDS = ('pattern','event','impact','fix','source')

def entries(file):
    file.seek(0)
    for n, line in enumerate(file, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not all(isinstance(row[k], str) and row[k] for k in ('id','date',*FIELDS)):
                raise ValueError
            datetime.date.fromisoformat(row['date'])
        except (ValueError, KeyError, TypeError):
            raise ValueError(f'Invalid incident at line {n}. Inspect that line before appending.') from None
        yield row

@contextmanager
def journal(path):
    # Serialize duplicate detection and appends across concurrent Codex sessions.
    with path.open('a+', encoding='utf-8') as f:
        f.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        yield f  # close releases the OS lock

def add(path, day, fields):
    fields = [' '.join(s.split()) for s in fields]
    if not re.fullmatch('[a-z][a-z0-9-]{0,39}',fields[0]):
        raise ValueError('Use a short lowercase pattern name.')
    if any(not s or len(s)>240 for s in fields):
        raise ValueError('Each field must contain 1–240 characters.')
    if re.search(r'(?i)(bearer\s+\S+|(?:password|secret|api[_-]?key|token)\s*[=:]\s*\S+|sk-[\w-]{12,})',' '.join(fields)):
        raise ValueError('Remove possible credentials from the incident.')
    uid = hashlib.sha256(json.dumps([day,*fields],ensure_ascii=False).encode()).hexdigest()[:12]
    with journal(path) as f:
        if any(row['id']==uid for row in entries(f)):
            return 'Already recorded '+uid
        row = dict(id=uid,date=day,**dict(zip(FIELDS,fields)))
        f.seek(0)
        last = None
        for last in f:
            pass
        f.write(('\n' if last and not last.endswith('\n') else '')+json.dumps(row,ensure_ascii=False)+'\n')
        f.flush()
        os.fsync(f.fileno())
    return 'Recorded '+uid

def review(path, pattern=None, since=None, limit=5):
    counts = collections.Counter()
    recent = collections.deque(maxlen=limit)
    if path.exists():
        with path.open(encoding='utf8') as f:
            for row in entries(f):
                if since and row['date'] < since: continue
                if pattern and row['pattern'] != pattern: continue
                counts[row['pattern']] += 1
                recent.append(row)
    print(f'{sum(counts.values())} incidents, {len(counts)} patterns')
    for name,n in counts.most_common(limit):
        print(f'{n:>4}  {name}')
    if pattern:
        for r in reversed(recent):
            print(f"{r['date']} {r['id']} | {r['event']} | {r['impact']} | {r['fix']} | {r['source']}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--file',type=pathlib.Path,default=DEFAULT)
    cmds=p.add_subparsers(required=True,dest='action')
    a=cmds.add_parser('add',help='Append one sanitized incident')
    a.add_argument('--date',type=datetime.date.fromisoformat,default=datetime.date.today())
    for name in FIELDS: a.add_argument(name)
    q=cmds.add_parser('review',help='Counts only unless a pattern is specified')
    q.add_argument('--pattern')
    q.add_argument('--since',type=datetime.date.fromisoformat)
    q.add_argument('--limit',type=int,choices=range(1,21),default=5,metavar='1..20')
    a=p.parse_args()
    try:
        if a.action=='add':
            print(add(a.file,a.date.isoformat(),[getattr(a,k) for k in FIELDS]))
        else:
            review(a.file,a.pattern,a.since.isoformat() if a.since else None,a.limit)
    except (ValueError,OSError) as e:
        p.exit(2,str(e)+'\n')
if __name__=='__main__': main()
