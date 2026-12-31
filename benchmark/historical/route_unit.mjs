import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const {default:plugin}=await import('data:text/javascript;base64,'+readFileSync(new URL('./adaptive-effort.js', import.meta.url)).toString('base64'))
let hook
await plugin.setup({session:{hook:async(_,fn)=>{hook=fn}}})
const user=content=>({role:'user',content})
const call=(cmd,result)=>[{role:'assistant',tool_calls:[{id:'1',function:{name:'shell',arguments:JSON.stringify({command:cmd})}}]},{role:'tool',tool_call_id:'1',content:result}]
const failure='FAILED test_zero\nExit code: 1'
const id='Qwen4-35B-A3B-Uncensored-AD-IQ4_XS'
const rows=[]
async function check(category,expected,messages,variant='default',agent='build',kind='primary'){
 const original=variant==='default'?'low':variant
 const e={agent,kind,model:{providerID:'localqwen',id,variant},request:new Request('http://127.0.0.1:18764/v1/chat/completions',{method:'POST',body:JSON.stringify({model:id,messages,chat_template_kwargs:{reasoning_effort:original}})})}
 await hook(e)
 const out=(await e.request.json()).chat_template_kwargs.reasoning_effort
 rows.push({category,expected,out})
 if(out!==expected)console.log(category,expected,out)
}
for(const [type,template] of [['scan','List all files in this folder'],['scan','Scan for error logs'],['research','Research better approaches'],['research','Investigate the time costs'],['debug','Debug the error'],['debug','Find the root cause of a crash'],['debug','Fix a failing test']]){
 await check(template,({scan:'low',research:'high',debug:'xhigh'})[type],[user(template)])
}
for(const cmd of ['python -B -m unittest test_example','npm test','go test ./...','pytest -q','Invoke-Pester','dotnet test','python "./tools/cmdbrief.py" -- python -m unittest']){
 await check(cmd,'xhigh',[user('run tests'),...call(cmd,failure)])
}
for(const [cmd,result] of [['Get-Content missing.txt',failure],['pytest','command not found\nExit code: 1'],['npm test','PASS'],['python -m unittest','Permission denied\nExit code: 1'],['pytest','text mentions failures, exit=0']]){
 await check(cmd+result,'low',[user('run tests'),...call(cmd,result)])
}
await check('reset','low',[user('debug'),...call('pytest',failure),user('list files')])
await check('single retry','low',[user('run tests'),...call('pytest',failure),...call('go test',failure)])
await check('manual','low',[user('debug')],'low')
await check('tools disabled','low',[user('debug')],'default','quick-local')
await check('compaction','low',[user('debug')],'default','build','compaction')
console.log(rows.length,rows.filter(x=>x.expected===x.out).length)
assert(rows.every(x=>x.expected===x.out))
