import assert from 'node:assert/strict'
import fs from 'node:fs'
const id='Qwen4-35B-A3B-Uncensored-AD-IQ4_XS'
const url='http://127.0.0.1:18764/v1/chat/completions'
for(const v of ['installed','reason','recover','both']){
 const plugin=(await import('data:text/javascript;base64,'+fs.readFileSync(v+'/adaptive-effort.js').toString('base64'))).default
 let hook
 await plugin.setup({session:{hook:(_,f)=>hook=f}})
 const hint=['recover','both'].includes(v),save=['reason','both'].includes(v)
 async function check(prompt,expected,result='',guide=false,variant='default',command='python -B -I check.py'){
  const messages=[{role:'user',content:prompt}]
  if(result)messages.push({role:'assistant',tool_calls:[{id:'t',function:{name:'shell',arguments:JSON.stringify({command})}}]},{role:'tool',tool_call_id:'t',content:result})
  const b={model:id,messages,chat_template_kwargs:{enable_thinking:true,reasoning_effort:'low'}}
  const e={kind:'primary',agent:'build',model:{id,variant,providerID:'localqwen'},request:new Request(url,{method:'POST',body:JSON.stringify(b)})}
  await hook(e)
  const r=await e.request.json()
  assert.equal(r.chat_template_kwargs.reasoning_effort,expected)
  assert.equal(JSON.stringify(r.messages).includes('[Recovery guidance:'),guide)
 }
 const failure='AssertionError: bad\nFAILED (failures=2)\nExit code: 1'
 await check('Read a.py then review the file',save?'low':'high')
 await check('Fix the regression','xhigh',failure,hint)
 await check('Fix the regression',save?'low':'xhigh','Ran 4 tests in 0.003s\n\nOK\nExit code: 0')
 await check('Report results only','xhigh',failure)
 await check('Fix the regression','xhigh','Permission denied: shell\nExit code: 1')
 await check('Fix the regression','xhigh','Ran 0 tests in 0.003s\n\nOK')
 await check('Fix the regression','low',failure,false,'low')
 await check('Fix the regression','xhigh',failure,false,'default','echo test')
 await check('Read a.py then review the file','low','',false,'low')
}
console.log('36 checks passed')
