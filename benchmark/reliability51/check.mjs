import assert from 'node:assert/strict'
import fs from 'node:fs'
const id='Qwen4-35B-A3B-Uncensored-AD-IQ4_XS'
const url='http://127.0.0.1:18764/v1/chat/completions'
const load=async path=>{
 const plugin=(await import('data:text/javascript;base64,'+fs.readFileSync(path).toString('base64'))).default
 let cb
 await plugin.setup({session:{hook:(name,f)=>{assert.equal(name,'http.request');cb=f}}})
 return async (content,opt={},patch={},target=url)=>{
 const b={model:id,messages:[{role:'system',content:'standard'},{role:'user',content}],tools:[{type:'function'}],...patch}
 const e={kind:'primary',model:{id,providerID:'localqwen'},agent:'build',request:new Request(target,{method:'POST',body:JSON.stringify(b)}),...opt}
 await cb(e)
 const r=await e.request.json()
 const sys=r.messages[0].content
 r.messages[0].content=b.messages[0].content
 assert.deepEqual(r,b)
 return sys
 }
}
const [base,live]=await Promise.all(['original/00-availability.js',process.argv[2]||'final/00-availability.js'].map(load))
const a='Summarize this report: 43 checks passed, 2 failed and 5 skipped. Failures block release.'
const b='What ticket did we start with? Return only the ticket. No tools.'
assert.notEqual(await base(a),await base(b))
assert.equal(await live(a),await live(b))
assert.match(await live(b),/Local evidence:/)
assert.equal(await live(b,{}, {tools:[]}),await base(b,{}, {tools:[]}))
for(const opt of [{agent:'plan'},{kind:'secondary'},{model:{id,providerID:'else'}},{model:{id:'other',providerID:'localqwen'}}]) assert.equal(await live(a,opt),'standard')
assert.equal(await live(a,{}, {},url+'2'),'standard')
assert.equal(await live(a,{}, {messages:[{role:'system',content:'Retry guard:'}]}),'Retry guard:')
assert.equal(await live([{type:'image_url',image_url:{url:'data:image/png;base64,AA=='}}]),await live(b))
console.log('11 checks passed')
