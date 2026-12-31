"""Bounded technical recall. No model, file scans, network, or writes on lookup."""
import argparse, hashlib, json, re, sqlite3, sys, os, tempfile
from pathlib import Path
from functools import lru_cache
from contextlib import closing
ROOT=Path(__file__).resolve().parent
HOME=Path.home()
DOCS=('OpenCode.md','OpenCode-Optimization.md','OPTIMIZATIONS.md')
FILES={'launcher':HOME/'AppData/Local/Programs/OpenCodeLocal/LocalQwen.py',
       'config':HOME/'.config/opencode/opencode.json',
       'routing':HOME/'.config/opencode/plugins/adaptive-effort.js',
       'sampling':HOME/'.config/opencode/plugins/zz-terminal-filter.js',
       'helper':ROOT/'cmdbrief.py'}
def digest(data):return hashlib.sha256(data).hexdigest()
def fingerprint(name):
    f=FILES[name]
    if name=='config':
        c=json.loads(f.read_text(encoding='utf-8-sig'))
        return digest(json.dumps([c['model'],c['compaction']],sort_keys=True).encode())
    return digest(f.read_bytes())
def catalog(root):
    raw=(root/'recall.json').read_bytes()
    return parse_catalog(raw)
@lru_cache(maxsize=2)
def parse_catalog(raw):
    notes=json.loads(raw)
    records={}
    for r in notes:
        k=r['id']
        if not re.fullmatch(r'(codex|opencode|shared)\.[a-z0-9.-]+',k) or k in records:raise ValueError('invalid or duplicate id')
        if r['source'] not in DOCS or not set(r['checks'])<=FILES.keys():raise ValueError('unknown source')
        if r['status'] not in ('active','superseded'):raise ValueError('unknown status')
        records[k]=r
    for r in records.values():
        if not set(r['links'])<=records.keys():raise ValueError('broken link')
    return records,digest(raw)
def build(root=ROOT):
    notes,stamp=catalog(root)
    fd,path=tempfile.mkstemp(dir=root,suffix='.sqlite')
    os.close(fd)
    try:
        with closing(sqlite3.connect(path)) as db:
            db.executescript('CREATE TABLE version(stamp TEXT); CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED, tags, body); CREATE TABLE edge(src TEXT,dst TEXT);')
            db.execute('INSERT INTO version VALUES(?)',(stamp,))
            for k,r in notes.items():
                if r['status']!='active':continue
                db.execute('INSERT INTO search VALUES(?,?,?)',(k,k+' '+r['tags'],r['fact']))
                db.executemany('INSERT INTO edge VALUES(?,?)',[(k,to) for to in r['links']])
            db.commit()
            if db.execute('PRAGMA quick_check').fetchone()!=('ok',):raise ValueError('bad index')
        os.replace(path,root/'recall.sqlite')
    finally:
        Path(path).unlink(missing_ok=True)
STOP=set('a for is the to how why what was it and or on of did i my we do should which where does are in our me about with from'.split())
@lru_cache(maxsize=128)
def terms(query):
    return tuple(dict.fromkeys(x for x in re.findall('[a-z0-9]+',query.lower()) if x not in STOP and len(x)>1))[:16]
def lookup(query,scope='all',depth=0,budget=None,root=ROOT):
    notes,stamp=catalog(root)
    query=query.lower().strip()
    exact=query in notes
    words=terms(query)
    cap=budget if budget is not None else (950 if depth or len(words)>5 else 310 if exact else 540)
    if not 160<=cap<=3000 or depth not in (0,1,2):raise ValueError('invalid budget or depth')
    def allowed(k):return scope=='all' or k.split('.')[0] in (scope,'shared')
    def lines(name):return (root/name).read_text(encoding='utf-8-sig').splitlines()
    check=lru_cache(None)(fingerprint)
    def valid(r):
        try:return digest(lines(r['source'])[r['line']-1].encode())==r['hash'] and all(check(k)==v for k,v in r['checks'].items())
        except (IndexError,KeyError,OSError,ValueError,TypeError):return False
    out=[];seen=set()
    with closing(sqlite3.connect((root/'recall.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        if db.execute('SELECT stamp FROM version').fetchone()!=(stamp,):raise ValueError('catalog changed, review then rebuild')
        if exact:queue=[(query,0)]
        elif re.fullmatch(r'(opencode|codex|shared)\.[\w.-]+',query) or not words:return 'No matching key.'
        else:
            expr=' OR '.join('"'+x+'"' for x in words)
            ranked=db.execute('SELECT id, tags, body FROM search WHERE search MATCH ? ORDER BY bm25(search,0,5,1),id LIMIT 30',(expr,))
            hits=[]
            for k,t,b in ranked:
                if not allowed(k):continue
                n=len(set(words)&set(re.findall('[a-z0-9]+',(t+' '+b).lower())))
                if n>=min(2,len(words)):hits.append((n,k))
            hits.sort(key=lambda row:-row[0])
            queue=[(k,0) for n,k in hits[:3] if n==hits[0][0]]
        while queue:
            k,h=queue.pop(0)
            if k in seen or not allowed(k):continue
            seen.add(k);r=notes[k]
            if r['status']!='active':line=k+' [superseded, withheld]'
            elif not valid(r):line=k+' [source changed, verify before use]'
            else:
                line=f"{k} {r['fact']} ({r['source']}:{r['line']})"
                if h<depth:
                    queue.extend((v,h+1) for v, in db.execute('SELECT dst FROM edge WHERE src=? ORDER BY rowid',(k,)))
            if len('\n'.join(out+[line]))<=cap:out.append(line)
            elif not out:return 'First record exceeds budget. Increase --chars.'
            else:break
    return '\n'.join(out) or 'No matching record.'
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('query',nargs='?');p.add_argument('--build',action='store_true')
    p.add_argument('--scope',choices=['all','codex','opencode'],default='all')
    p.add_argument('--depth',type=int,default=0);p.add_argument('--chars',type=int)
    a=p.parse_args()
    try:
        if a.build:build()
        elif a.query:print(lookup(a.query,a.scope,a.depth,a.chars))
        else:p.error('query required')
    except (ValueError,KeyError,OSError,sqlite3.Error) as e:p.error(str(e))

