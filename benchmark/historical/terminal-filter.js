/* Local OpenCode 2.6.7. Reduce only outgoing copies of repetitive shell logs.
   No filesystem access, no new requests, no changes to saved tool results. */
const marker = '[Terminal sample:'
const diagnostic = /\b(?:warn(?:ing)?s?|err(?:or)?s?\d*|fail(?:ed|ure|ures|ing)?|fatal|panic|critical|traceback|exception|denied|invalid|missing|timeout|timed out|skipped|unsupported|cannot|mismatch|unexpected|assertion|expected|actual|abort(?:ed)?|exit|truncated|omitted|retry|deprecated|not found|unavailable|broken|crash|incomplete)\b|\w+(?:Exception|Error)\b|^\s*(?:E\s|!|×|✗|✖|\+\+\+|---)/i
// Only collapse recurring positive progress records. Tables, lists, source,
// unrecognized lines, structured data and all diagnostic lines pass through.
const progress = /^\s*(?:PASS(?:ED)?|OK|SUCCESS|PROGRESS|processing|processed|downloading|downloaded|building|compiling|installing|installed|copying|copied|running|completed|finished|\[\s*\d+\s*\/\s*\d+\s*\])(?:\s|:)/i
function sample(raw) {
  if(typeof raw!=='string'||raw.length<6000||raw.length>500000||raw.includes(marker))return raw
  const lines=raw.split('\n')
  if(lines.length<80||lines.length>25000)return raw
  const counts=new Map()
  const keys=lines.map(line=>{
    if(line.length>500||!progress.test(line)||diagnostic.test(line))return null
    const key=line.replace(/\d+/g,'#').trim()
    counts.set(key,(counts.get(key)||0)+1)
    return key
  })
  const drop=keys.map((key,i)=>i>=5&&i<lines.length-7&&key!==null&&counts.get(key)>=12)
  for(let i=0;i<keys.length;i++)if(keys[i]===null){
    if(i>0)drop[i-1]=false
    if(i+1<keys.length)drop[i+1]=false
  }
  const omitted=drop.filter(Boolean).length
  if(omitted<lines.length*0.5)return raw
  const out=[marker+' '+omitted+' repetitive progress lines omitted. Partial evidence only. For exact details inspect the original tool output or request a targeted check.]']
  let gap=0
  lines.forEach((line,i)=>{
    if(drop[i]){gap++;return}
    if(gap){out.push('[... '+gap+' progress lines ...]');gap=0}
    out.push(line)
  })
  const compact=out.join('\n')
  return compact.length<=0.75*raw.length?compact:raw
}
function text(c) {
  return typeof c==='string'?c:Array.isArray(c)?c.filter(p=>p.type==='text').map(p=>p.text).join('\n'):''
}
export default {
  id:'local.terminal-filter',
  async setup(ctx) {
    await ctx.session.hook('http.request',async e=>{
      if(e.kind!=='primary'||!['build','plan','bounded-local'].includes(e.agent))return
      const req=e.request
      if(req.method!=='POST'||req.url!=='http://127.0.0.1:18764/v1/chat/completions')return
      try{
        const b=await req.clone().json()
        if(b.model!=='Qwen4-35B-A3B-Uncensored-AD-IQ4_XS'||!Array.isArray(b.messages))return
        const m=b.messages
        const user=m.findLastIndex(x=>x.role==='user')
        if(user<0)return
        const bypass=/\b(?:raw|unfiltered|verbatim|unabridged|untruncated|uncompressed|exact|full|complete|all lines|every line|no filtering|no truncation|do not filter|count|enumerate|compare|diff|audit|total)\b/i
        const current=text(m[user].content)
        if(!current||bypass.test(current))return
        let calls=new Set(),keep=true,changed=false
        for(const row of m){
          if(row.role==='user'){keep=!text(row.content)||bypass.test(text(row.content));calls.clear()}
          if(keep)continue
          if(row.role==='assistant'){
            calls.clear()
            for(const c of row.tool_calls||[])if(c.id&&c.function?.name==='shell')calls.add(c.id)
          }
          if(row.role!=='tool'||!calls.has(row.tool_call_id))continue
          const next=sample(row.content)
          if(next!==row.content){row.content=next;changed=true}
        }
        if(!changed)return
        const headers=new Headers(req.headers)
        headers.delete('content-length')
        e.request=new Request(req,{headers,body:JSON.stringify(b)})
      }catch{ /* Unknown payloads pass through intact. */ }
    },{providerID:'localqwen'})
  }
}
