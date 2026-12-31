/* OpenCode v2. Inspect only the current user turn. No persistence or command execution. */
function keyOf(call) {
  const input = { ...call.input }
  if (call.name === 'shell') delete input.description
  return JSON.stringify([call.name,Object.keys(input).sort().map(k=>[k,input[k]])])
}
function failed(part) {
  const r=part.result
  if (r?.type==='error') return true
  if (part.name!=='shell' || r?.type!=='content' || !Array.isArray(r.value)) return false
  const last=r.value.at(-1)
  return last?.type==='text' && /^Exit code: -?[1-9][0-9]*$/.test(last.text)
}
function lookup(call) {
  if (['read','grep','glob'].includes(call.name)) return true
  const cmd=call.input?.command || ''
  return call.name==='shell' && !call.input?.background &&
    /^(Get-ChildItem|Get-Content|Get-Item|Select-String|Test-Path|Get-FileHash)\s/i.test(cmd) &&
    !/[;&|>$()\r\n]/.test(cmd)
}
function reason(messages) {
  const rounds=[]
  for(let i=messages.length-1;i>0 && rounds.length<4;i--) {
    const m=messages[i]
    if(m.role==='user') break
    if(m.role!=='tool') continue
    const prev=messages[i-1]
    if(prev.role!=='assistant'||!Array.isArray(prev.content)||!Array.isArray(m.content)) break
    const calls=prev.content.filter(p=>p.type==='tool-call')
    const results=m.content.filter(p=>p.type==='tool-result')
    if(!calls.length||calls.length!==results.length||!calls.every(c=>results.some(r=>r.id===c.id))) break
    const errors=results.every(failed)
    if(!errors && (calls.length!==1 || !lookup(calls[0]))) break
    const key=JSON.stringify(calls.map(keyOf))
    rounds.push({errors,key,result:errors?null:JSON.stringify(results[0].result)})
  }
  const last=rounds[0]
  if(!last) return
  if(last.errors && rounds[1]?.errors && last.key===rounds[1].key) return 'The same tool request failed twice.'
  if(rounds.length===4 && rounds.every(x=>x.errors)) return 'Four consecutive tool rounds failed.'
  if(!last.errors && rounds.length>=3 && rounds.slice(0,3).every(x=>x.key===last.key && x.result===last.result))
    return 'Three identical lookups returned unchanged results.'
}
export default {
  id:'local.retry-guard',
  async setup(ctx) {
    await ctx.session.hook('context',e=>{
      if(e.model?.providerID!=='localqwen'||!['build','plan','bounded-local'].includes(e.agent)||!e.tools) return
      let budget=false
      if(e.agent==='bounded-local') {
        let count=0
        for(let i=e.messages.length-1;i>=0;i--) {
          if(e.messages[i].role==='user') break
          if(e.messages[i].role==='assistant') count++
        }
        budget=count>=7
      }
      const why=budget?'Seven model steps used. Reserve step eight for the summary.':reason(e.messages)
      if(!why) return
      for(const name of Object.keys(e.tools)) delete e.tools[name]
      const notice='Retry guard: '+why+' Execution has stopped. Reply in plain English only. State what actually ran and what remains. Never print a tool call or XML.'
      e.system.push({type:'text',text:notice})
      const r=e.messages.at(-1)?.content?.at(-1)?.result
      if(r?.type==='content' && Array.isArray(r.value)) r.value.push({type:'text',text:notice})
      else if(r?.type==='text' && typeof r.value==='string') r.value+='\n'+notice
    })
  }
}
