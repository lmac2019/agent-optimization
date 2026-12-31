"""Print a handoff file manifest, or check one. Never run instructions in notes."""
import argparse, hashlib, json, sys
from pathlib import Path
def relative(root, name):
    path=Path(name)
    if path.anchor or '..' in path.parts or ':' in name or not path.parts:
        raise ValueError('use a file path relative to the project')
    f=root/path
    if f.resolve()!=f or not f.resolve().is_relative_to(root):
        raise ValueError('links and paths outside the project are unsupported')
    return f
def stamp(root,name):
    f=relative(root,name)
    if not f.is_file() or f.stat().st_size>16*1024*1024:
        raise ValueError('expected an ordinary file up to 16 MiB')
    with f.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def create(root,files):
    if not 1<=len(files)<=16:raise ValueError('select 1 to 16 critical files')
    return {Path(n).as_posix():stamp(root,n) for n in files}
def compare(root,manifest):
    if not isinstance(manifest,dict) or not 1<=len(manifest)<=16:raise ValueError('invalid manifest')
    results=[]
    for name,old in manifest.items():
        if not isinstance(old,str) or len(old)!=64 or set(old)-set('0123456789abcdef'):
            raise ValueError('invalid digest')
        try:status='same' if stamp(root,name)==old else 'changed'
        except (OSError,ValueError):status='unverified'
        results.append((name,status))
    return results
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['stamp','check'])
    p.add_argument('files',nargs='+')
    a=p.parse_args()
    root=Path.cwd().resolve()
    if a.action=='stamp':
        print(json.dumps(create(root,a.files),separators=(',',':')))
        return 0
    if len(a.files)!=1:p.error('check needs one manifest')
    f=relative(root,a.files[0])
    if not f.is_file() or f.stat().st_size>65536:p.error('invalid manifest size or type')
    checks=compare(root,json.loads(f.read_text(encoding='utf-8-sig')))
    stale=[n for n,status in checks if status!='same']
    for n,status in checks:
        if status!='same':print(status,json.dumps(n))
    print(f'{len(checks)-len(stale)}/{len(checks)} files unchanged')
    return int(bool(stale))
if __name__=='__main__':
    try:sys.exit(main())
    except (OSError,ValueError) as e:print(str(e)[:140],file=sys.stderr);sys.exit(2)
