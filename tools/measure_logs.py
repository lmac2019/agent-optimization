"""Optional sample evaluation. Supply the original POC work directory."""
import argparse,csv,io,contextlib,sys,time
from pathlib import Path
import logscan
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('logs',type=Path)
    p.add_argument('--out',type=Path,default=Path('log-measurements.csv'))
    p.add_argument('--tokens',action='store_true',help='Requires tiktoken with cl100k_base available')
    a=p.parse_args()
    if a.tokens:
        import tiktoken
        enc=tiktoken.get_encoding('cl100k_base')
    rows=[]
    for f in sorted(a.logs.iterdir()):
        if not f.is_file() or f.suffix not in ('.err','.log') or f.stat().st_size==0:continue
        out=io.StringIO()
        t=time.perf_counter()
        argv=sys.argv
        try:
            sys.argv=['logscan.py',str(f)]
            with contextlib.redirect_stdout(out):logscan.main()
        finally:sys.argv=argv
        ms=(time.perf_counter()-t)*1000
        raw=f.read_text(encoding='utf8',errors='replace')
        summary=out.getvalue()
        row=dict(file=f.name,raw_chars=len(raw),summary_chars=len(summary),scan_ms=round(ms,3))
        if a.tokens:
            row.update(raw_tokens=len(enc.encode_ordinary(raw)),summary_tokens=len(enc.encode_ordinary(summary)))
        rows.append(row)
    if not rows:raise SystemExit('No nonempty sample logs.')
    with a.out.open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(len(rows),'logs')
    for unit in ['chars']+(['tokens'] if a.tokens else []):
        before,after=(sum(x[prefix+'_'+unit] for x in rows) for prefix in ('raw','summary'))
        print(unit,before,after,round(100*(1-after/before),1),'percent reduction')
if __name__=='__main__':main()
