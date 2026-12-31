/* OpenCode v2, local Qwen4 only. Stateless, per outgoing request. */
const target = 'Qwen4-35B-A3B-Uncensored-AD-IQ4_XS'
function text(value) {
  if(typeof value==='string') return value
  return Array.isArray(value) ? value.filter(p=>p.type==='text').map(p=>p.text).join('\n') : ''
}
function classify(raw) {
  const q=raw.split(/\x60\x60\x60/)[0].replace(/\x60[^\x60\n]*\x60/g,' ').slice(0,4000)
  const debug=/\b(debug(?:ging)?|troubleshoot(?:ing)?|diagnose|root[- ]cause|fix(?:ing)? (?:the |this |a )?(?:bug|crash|failure|regression|broken|failing|flaky)|why (?:does|did|is|are|do|won't|can't).{0,90}\b(?:crash|fail|hang|broken|slow|wrong|timeout|error)\w*)\b/i
  const study=/\b(investigat(?:e|ion|ing)|research(?:ing)?|analy[sz](?:e|ing)|analysis|audit(?:ing)?|compar(?:e|ison|ing)|evaluat(?:e|ion|ing)|trade[- ]?offs?|review(?:ing)?|reason about|design|architect(?:ure)?|trace|plan (?:a|the)|optimi[sz](?:e|ation))\b/i
  if(debug.test(q))return 'xhigh'
  if(study.test(q))return 'high'
  return 'low'
}
function verification(command,result) {
  if(!/Exit code:\s*-?[1-9]\d*\s*$/i.test(result))return false
  if(/permission denied|not recognized as|command not found|no module named|cannot find path|no tests (?:ran|collected)|access is denied/i.test(result))return false
  const check=/(?:^|[;&|]\s*)(?:(?:python(?:3(?:\.\d+)?)?|py)(?:\.exe)?\s+(?:(?:-\w+|-[0-9.]+)\s+)*(?:pytest|unittest|(?:[.\\/\w-]*[\\/])?(?:test|verify|check)[\w.-]*\.py)|(?:pytest|jest|vitest|ruff|mypy|eslint|tsc|Invoke-Pester|Test-Path)(?:\.exe)?|(?:npm|pnpm|yarn|bun)(?:\.cmd)?\s+(?:run\s+)?(?:test|typecheck|lint|build)|(?:cargo|go|dotnet)\s+(?:test|check|build)|cmake\s+--build)(?:\s|$)/i
  const c=command.trim().replace(/^python(?:\.exe)?\s+["']?[^\n]*?cmdbrief\.py["']?\s+--\s+/i,'')
  return check.test(c) && /\b(?:fail(?:ed|ure|ures|ing)?|assertionerror|assert(?:ion)? failed|error(?:s)?|mismatch|panic)\b/i.test(result)
}
function route(messages) {
  const start=messages.findLastIndex(m=>m.role==='user')
  if(start<0)return 'low'
  const prompt=text(messages[start].content)
  const goal=classify(prompt)
  const calls=new Map()
  let rounds=0,firstFail=0
  for(let i=start+1;i<messages.length;i++){
    const m=messages[i]
    if(m.role==='assistant'){
      rounds++
      for(const c of m.tool_calls||[]){
        if(c.function?.name!=='shell')continue
        try {const a=JSON.parse(c.function.arguments);if(typeof a.command==='string')calls.set(c.id,a.command)} catch {}
      }
    } else if(m.role==='tool' && !firstFail && calls.has(m.tool_call_id) && verification(calls.get(m.tool_call_id),text(m.content))){
      firstFail=rounds
    }
  }
  if(firstFail && firstFail===rounds)return 'xhigh'
  if(!rounds && /^(?:please\s+)?(?:first\s+)?(?:scan|list|search|find|locate|enumerate)\b[\s\S]{1,180}\bthen\b/i.test(prompt.trim()))return 'low'
  return goal
}
export default {
  id:'local.adaptive-effort',
  async setup(ctx){
    await ctx.session.hook('http.request',async e=>{
      if(e.kind!=='primary'||e.model?.providerID!=='localqwen'||e.model.id!==target||
         !['default',undefined,null,''].includes(e.model.variant)||
         !['build','plan','bounded-local'].includes(e.agent))return
      const req=e.request
      if(req.method!=='POST'||!req.url.startsWith('http://127.0.0.1:18764/v1/chat/completions'))return
      try{
        const b=await req.clone().json()
        if(!Array.isArray(b.messages)||b.model!==target||b.chat_template_kwargs?.enable_thinking===false)return
        if(b.messages.some(m=>m.role==='system'&&text(m.content).includes('Retry guard:')))return
        const level=route(b.messages)
        if(level==='low')return
        b.chat_template_kwargs={...b.chat_template_kwargs,reasoning_effort:level,enable_thinking:true}
        const headers=new Headers(req.headers)
        headers.delete('content-length')
        e.request=new Request(req,{headers,body:JSON.stringify(b)})
      } catch { /* Preserve the original request on unsupported body formats. */ }
    },{providerID:'localqwen'})
  }
}
