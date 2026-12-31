import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const src=readFileSync(new URL('./terminal-filter.js', import.meta.url),'utf8')
const plugin=(await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'))).default
let hook
await plugin.setup({session:{hook:async(name,fn,opt)=>{assert.equal(opt.providerID,'localqwen');hook=fn}}})
const raw=Array.from({length:500},(_,i)=>'PASS test-'+i+' validated').join('\n')+'\nExit code: 7'
const model='Qwen4-35B-A3B-Uncensored-AD-IQ4_XS'
const url='http://127.0.0.1:18764/v1/chat/completions'
async function run({log=raw,goal='Run tests',name='shell',agent='build',kind='primary',endpoint=url,id='a',target=model,follow=''}={}){
 const messages=[{role:'user',content:goal},{role:'assistant',tool_calls:[{id:'a',function:{name}}]},{role:'tool',tool_call_id:id,content:log}]
 if(follow)messages.push({role:'user',content:follow})
 const request=new Request(endpoint,{method:'POST',body:JSON.stringify({model:target,messages})})
 const e={agent,kind,request}
 await hook(e)
 assert.equal((await request.clone().json()).messages[2].content,log)
 return (await e.request.json()).messages[2].content
}
let n=0
for(const x of [{agent:'quick-local'},{name:'read'},{id:'b'},{kind:'compaction'},{endpoint:'http://localhost/'},{target:'other'},{goal:'raw logs'},{goal:'count failures'},{goal:'full terminal output'},{goal:'exact match'},{follow:'Show unfiltered terminal output'},{goal:'audit this'},{log:raw.slice(0,5000)},{log:raw.repeat(60)},{log:raw.replaceAll('PASS','WARN')},{log:raw.replaceAll('PASS','filename')},{log:raw.replaceAll('PASS','ERROR')},{log:raw.replaceAll('PASS','{"id":')},{log:raw.replaceAll('PASS','PASS warning')}]){
 assert.equal(await run(x),x.log??raw);n++
}
for(const agent of ['build','plan','bounded-local']){
 const log=raw.replace('PASS test-311','PASS Warning ID-311').replace('PASS test-157','ERROR buried-157').replace('PASS test-324','Unusual message-324')
 const s=await run({log,agent})
 for(const match of ['test-0 ','test-499 ','Warning ID-311','ERROR buried-157','Unusual message-324','test-156 ','test-158 ','Exit code: 7'])assert.ok(s.includes(match),match)
 assert.ok(s.length<log.length/4)
 assert.equal(await run({log:s}),s);n++
}
console.log(n,'hook scenarios passed')

