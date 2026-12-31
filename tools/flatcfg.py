"""Flat UTF-8 key=value only. Merge in argument order or match all conditions."""
import argparse, json, re
from pathlib import Path

def require(ok, error):
    if not ok:
        raise ValueError(error)

def resolve(files, keys=None, where=None, limit=20):
    require(1 <= len(files) <= 500 and 1 <= limit <= 100, 'expected 1..500 files and limit 1..100')
    require(len(set(p.name.casefold() for p in files)) == len(files), 'ambiguous filenames')
    require(bool(keys) != bool(where), 'choose keys or filters')
    filters = {}
    for rule in where or []:
        k, sep, v = rule.partition('=')
        require(sep and k not in filters, 'expected distinct key=value conditions')
        filters[k] = v
    wanted = keys or list(filters)
    require(1 <= len(wanted) <= 24 and len(set(wanted)) == len(wanted), 'expected 1..24 distinct fields')
    for k in wanted:
        require(re.fullmatch(r'[a-zA-Z_][\w.-]*',k) and not re.search('secret|passw|token|credential|key$|auth|cookie|private',k,re.I), 'invalid or sensitive key')
    size, merged, hits = 0, {}, []
    for p in files:
        require(p.suffix.lower() in ('.ini','.cfg','.properties','.conf') and p.is_file() and not p.is_symlink(), 'expected regular flat config')
        n = p.stat().st_size
        size += n
        require(n <= 2**20 and size <= 32*2**20, 'limit 1 MiB per file, 32 MiB total')
        data = {}
        for i,raw in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
            line = raw.strip()
            if not line or line.startswith(('#',';')):
                continue
            m = re.fullmatch(r'([a-zA-Z_][\w.-]*)\s*=(.*)',line)
            require(m,f'{p.name}:{i}: expected flat key=value')
            key, value = m[1], m[2].strip()
            if key in wanted:
                require(key not in data and re.fullmatch(r'[\w./:+-]{0,96}', value),f'{p.name}:{i}: duplicate or unsupported field')
                data[key] = value
                merged[key] = [value,f'{p.name}:{i}']
        if where:
            require(len(data)==len(filters), f'{p.name}: missing filter field')
            if data==filters:
                hits.append(p.name)
    if keys:
        return {k:merged.get(k) for k in keys}
    return dict(checked=len(files),total=len(hits),matches=sorted(hits)[:limit],truncated=len(hits)>limit)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs='+',type=Path)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--keys',nargs='+',help='last value wins, missing is null')
    g.add_argument('--where',nargs='+',help='require all key=value conditions')
    p.add_argument('--limit',type=int,default=20)
    try:
        print(json.dumps(resolve(**vars(p.parse_args())),separators=(',',':')))
    except (OSError,ValueError) as e:
        p.error(str(e))
