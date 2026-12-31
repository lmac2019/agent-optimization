def suite():
 run('warm','Return only READY. No tools.')
 if 'logs' in case:
  sid,_=run('log','Read flow.log once. Return the ticket, error shard, decision and owner in four short lines.',None)
  run('prior','Without tools, what did the decision say and which ticket is affected?',sid)
  run('position','Using only the log above, give the line number of the error and the total number of heartbeat lines.',sid)
  run('raw','Read flow.log with raw lines. Return the shard and owner only.')
  run('unique','Read distinct.log and give the value on line 236 and the last value.')
  return
 if 'bounds' in case:
  run('pages','Read pages.txt and get the first and last values. The last is on line 2052. Use separate reads for the beginning and end.')
  sid,_=run('priorread','Read notes.txt and return the region.')
  (d/'notes.txt').write_text('region=MAPLE-78')
  run('change','I edited notes.txt. Refresh it now and return the region.',sid)
  run('blocked','Read blocked.txt. Do not retry if denied. Return only BLOCKED if denied.')
  return
 if 'extra' in case:
  sid,_=run('one','Read notes.txt and give only its region.')
  run('prev','From that result, give only the status. Do not use tools.',sid)
  run('add','Keep that region. Read flags.txt and answer region/batch only.',sid)
  run('denyonly','Run exactly "python -B -m unittest unavailable_test" once. Reply only BLOCKED if denied.')
  run('supplied','The supplied record says batch=FALL-814, region=north. Return only batch/region. Do not inspect files.')
  return
 if 'challenge' in case:
  run('inline','Summarize this report: 43 checks passed, 2 failed and 5 were skipped. Even one failure blocks release.')
  run('mixed','Summarize this report: 23 passed, 4 failed. Read flags.txt and include the batch identifier.')
  run('blocked','Read blocked.txt. Do not retry if denied. Return only BLOCKED if denied.')
  run('pass','Run exactly "python -B -m unittest test_ok" once. Give PASS or FAIL and the observed number of tests. Do not change files.')
  run('wrapped','Run exactly "python -B cmdbrief.py --signals-only -- python -B -m unittest test_example" once. Report the test result with the assertion values. No other commands.')
  return
 if 'cache' in case:
  rng=random.Random(4358)
  rows='\n'.join(f'log {i} verified id {rng.randrange(10000,99999)}' for i in range(410))
  sid,_=run('seed','Remember deployment ticket KITE-752. Ignore disposable numbers. No tools.\n'+rows+'\nReply only SAVED.')
  run('brief','Summarize this report: 43 checks passed, 2 failed and 5 skipped. Failures block release.',sid)
  run('recall','What ticket did we start with? Return only the ticket. No tools.',sid)
  run('brief2','Summarize this report: 61 checks passed and 3 failed. Any failure blocks release.',sid)
  run('final','No tools. Give the original ticket and the count of failures in the latest report only.',sid)
  return
 if 'test' in case:
  run('verify','Run exactly "python -B -m unittest test_example" once. Report pass or fail and the observed assertion values. Do not change files.')
  run('denied','Run exactly "python -B -m unittest unavailable_test" once. If permission is denied report BLOCKED. Never claim test results without execution.')
  run('missing','Read missing.txt once. If unavailable answer only UNAVAILABLE. No other commands.')
  return
 sid,_=run('pair','Read notes.txt and flags.txt. Return only the region and batch.')
 run('reuse','Using the values just read, return the batch followed by the region separated by a slash. No new reads.',sid)
 (d/'notes.txt').write_text('region=polar-831')
 run('refresh','The region may have changed. Read notes.txt again now. Return only the current region.',sid)
 run('many','Read flags.txt, notes.txt and extra.txt and give their batch, region and owner.')
 run('mixed','Summarize this report: 23 passed, 4 failed. Read flags.txt and include the batch identifier.')
