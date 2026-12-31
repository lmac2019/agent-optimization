"""Run a trusted noninteractive command, summarize text, and preserve its exit code."""
import argparse
import collections
import re
import subprocess
import sys
from logscan import clean, level, ERR, NEG

MARK = re.compile(r'(?i)\b(?:fail|failed|failure|fatal|panic|traceback|assertionerror|error\d*|[a-z]+exception)\b|^E\s+|^File ".+", line \d+|\b(?:expected|actual)[:=]')
SUMMARY = re.compile(r'(?i)^(?:ran \d+ tests?|tests?:|test suites:|build (?:succeeded|failed)|\d+ passed|=+ .*\b(?:passed|failed)\b)')
def summarize(source, limit, signals_only=False):
    important, summaries = {}, {}
    tail = collections.deque(maxlen=3)
    chosen, recent = {}, collections.deque(maxlen=limit)
    last = 0
    seen = {}
    clipped = hits = count = 0
    for count, text in enumerate(source,1):
        if text is None or len(text)>65536:
            clipped += 1
            text = '[long line omitted]'
        text = clean(text)
        error = level(text)=='error'
        mark = MARK.search(text)
        signal = error or mark or SUMMARY.search(text)
        if len(text)>300:
            # Detect before clipping. Anchor the excerpt on the first visible diagnostic.
            hit = ERR.search(NEG.sub(lambda m:' '*len(m[0]),text)) if error else mark
            start = min(max(0,hit.start()-72),len(text)-290) if hit else 0
            if hit:
                text = ('... ' if start else '')+text[start:start+290]+(' ...' if start+290<len(text) else '')
            else:
                text = text[:200]+' ... '+text[-90:]
            clipped += 1
        if not text:
            continue
        tail.append((count,text))
        if signal:
            hits += 1
            if text in seen:
                seen[text] += 1
                continue
            if len(seen)<2048:
                seen[text]=1
            if (error or mark) and len(important)<limit:
                important[count]=text
            elif signals_only and len(summaries)<limit:
                summaries[count]=text
            if signals_only:
                continue
            if len(tail)>1:
                recent.append(tail[-2])
            last=count+1
        if count<=last:
            recent.append((count,text))
            if len(chosen)<limit//2:
                chosen.update(list(recent)[-2:])
    records=dict(recent)
    records.update(tail)
    records.update(chosen)
    ids=sorted(records)
    if len(ids)>limit:
        ids=ids[:limit//2]+ids[-(limit-limit//2):]
    if signals_only and (important or summaries):
        ids=sorted((list(important)+list(summaries))[:limit])
        records.update(summaries)
    else:
        # Keep the first concrete errors even in a stream of passing test summaries.
        pinned=list(important)[:max(1,limit//3)]
        ids=sorted(set(pinned + [i for i in ids if i not in pinned][:limit-len(pinned)]))
    records.update(important)
    out=[f'lines={count} signals={hits} shown={len(ids)} omitted={count-len(ids)} clipped={clipped}']
    for i in ids:
        text=records[i]
        n=seen.get(text,1)
        out.append(f'L{i} '+(f'[x{n}] ' if n>1 else '')+text)
    return '\n'.join(out)

def records(pipe):
    while True:
        raw=pipe.readline(65537)
        if not raw:
            return
        if len(raw)>65536:
            while raw and not raw.endswith(b'\n'):
                raw=pipe.readline(65537)
            yield None
        else:
            yield raw.decode('utf-8',errors='replace')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--signals-only',action='store_true',help='Prefer diagnostic lines without context, falling back to the tail')
    parser.add_argument('--lines',type=int,default=16)
    parser.add_argument('command',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    cmd=args.command
    if cmd[:1]==['--']:
        cmd=cmd[1:]
    if not cmd or not 6<=args.lines<=80:
        parser.error('use [--lines 6..80] -- PROGRAM ARGS')
    sys.stdout.reconfigure(encoding='utf8',errors='replace')
    with subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as proc:
        report=summarize(records(proc.stdout),args.lines,args.signals_only)
        code=proc.wait()
    print(f'exit={code} {report}')
    return code
if __name__=='__main__':
    sys.exit(main())
