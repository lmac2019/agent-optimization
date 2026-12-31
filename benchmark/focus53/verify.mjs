import fs from "node:fs"
import assert from "node:assert/strict"
const mod=await import('data:text/javascript;base64,'+fs.readFileSync(process.argv[2]||'compact/zy-focus.js').toString('base64'))
let hook
await mod.default.setup({session:{hook:(_,f)=>hook=f}})
const id='Qwen4-35B-A3B-Uncensored-AD-IQ4_XS'
const url='http://127.0.0.1:18764/v1/chat/completions'
async function run(raw,query='read',path='flow.log',name='read',agent='build',providerID='localqwen',endpoint=url){
 const body={model:id,messages:[{role:'user',content:query},{role:'assistant',tool_calls:[{id:'1',function:{name,arguments:JSON.stringify({path})}}]},{role:'tool',tool_call_id:'1',content:raw}]}
 const event={model:{id,providerID},kind:'primary',agent,request:new Request(endpoint,{method:'POST',body:JSON.stringify(body)})}
 await hook(event)
 const r=await event.request.json(),value=r.messages[2].content
 r.messages[2].content=raw
 assert.deepEqual(r,body)
 return value
}
function expand(text){
 const out=[]
 for(const l of text.split('\n')){
  const m=/^\[identical lines (\d+)-(\d+) inclusive, (\d+) copies total\]$/.exec(l)
  if(!m){out.push(l);continue}
  assert.equal(+m[2]-m[1]+1,+m[3])
  const v=out.at(-1)
  assert(v.startsWith(m[1]+': '))
  for(let i=+m[1]+1;i<=+m[2];i++)out.push(i+v.slice(v.indexOf(':')))
 }
 return out.join('\n')
}
const real=JSON.parse(fs.readFileSync('real.json'))
for(const raw of real){
 const x=await run(raw)
 assert(x.length<raw.length*0.1)
 assert.equal(expand(x),raw)
 assert.equal(await run(x),x)
}
const raw=real[0]
for(const args of [['raw'],['full'],['verbatim'],['all lines'],['read','file.txt'],['read','flow.log','shell'],['read','flow.log','read','plan'],['read','flow.log','read','build','remote'],['read','flow.log','read','build','localqwen',url+'2']])assert.equal(await run(raw,...args),raw)
for(const text of [raw.slice(0,1000),raw.replace('2: heartbeat','3: heartbeat'),raw.replace('1-560','1-561'),raw.replace('ticket','[identical lines'),raw.replaceAll(/(\d+): heartbeat/g,'$1: $1 heartbeat')])assert.equal(await run(text),text)
for(let n=1;n<=50;n++){
 const lines=Array.from({length:400},(_,i)=>(n+i)+': '+(i%133===0?'WARN Ω '+i:'repeated status worker '+Math.floor(i/40)))
 const t='Read file x.log, lines '+n+'-'+(n+399)+'\n'+lines.join('\n')
 const x=await run(t)
 assert(x.length<t.length)
 assert.equal(expand(x),t)
}
console.log(real.length,'saved logs and 50 synthetic round trips, 14 bypass/format checks passed')
