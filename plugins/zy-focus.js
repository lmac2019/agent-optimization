function transform(raw,path){
 if(typeof raw!=='string'||typeof path!=='string'||raw.length>300000)return raw
 const lines=raw.split('\n')
 const m=/^Read file (.+), lines (\d+)-(\d+)$/.exec(lines[0])
 if(!m||+m[2]<1||+m[3]-m[2]!==lines.length-2||lines[0].includes('\r'))return raw
 const body=lines.slice(1).map((l,i)=>l.startsWith((+m[2]+i)+': ')?l.slice(l.indexOf(': ')+2):null)
 if(body.includes(null))return raw
  if(!/\.log$/i.test(path)||raw.length<6000||body.length<80||raw.includes('[identical lines'))return raw
 const out=[lines[0]]
 for(let i=0;i<body.length;){
  let j=i+1
  while(j<body.length&&body[j]===body[i])j++
  if(j-i>=12&&body[i].length<=500){
   out.push(lines[i+1],'[identical lines '+(+m[2]+i)+'-'+(+m[2]+j-1)+' inclusive, '+(j-i)+' copies total]')
  }else out.push(...lines.slice(i+1,j+1))
  i=j
 }
 const next=out.join('\n')
 return next.length<raw.length*0.7?next:raw

}
export default {id:'local.read-focus',async setup(ctx){
 await ctx.session.hook('http.request',async e=>{
  if(e.kind!=='primary'||e.agent!=='build'||e.model?.providerID!=='localqwen'||e.model.id!=='Qwen4-35B-A3B-Uncensored-AD-IQ4_XS')return
  const req=e.request
  if(req.method!=='POST'||req.url!=='http://127.0.0.1:18764/v1/chat/completions')return
  try{
   const b=await req.clone().json()
   if(b.model!==e.model.id||!Array.isArray(b.messages))return
   let change=false,allow=false
   const paths=new Map()
   for(const r of b.messages){
    if(r.role==='user'){
     paths.clear()
     const t=typeof r.content==='string'?r.content:Array.isArray(r.content)&&r.content.every(x=>x.type==='text')?r.content.map(x=>x.text).join(' '):''
     allow=!!t&&!/\b(raw|verbatim|unfiltered|full|unabridged|exact copy|every line|all lines|uncompressed)\b/i.test(t)
    }
    if(!allow)continue
    if(r.role==='assistant'){
     paths.clear()
     for(const t of r.tool_calls||[])if(t.id&&t.function?.name==='read'){
      const a=JSON.parse(t.function.arguments)
      if(typeof a.path==='string')paths.set(t.id,a.path)
     }
    }
    if(r.role==='tool'&&paths.has(r.tool_call_id)){
     const next=transform(r.content,paths.get(r.tool_call_id))
     if(next!==r.content){r.content=next;change=true}
    }
   }
   if(change){
    const headers=new Headers(req.headers);headers.delete('content-length')
    e.request=new Request(req,{headers,body:JSON.stringify(b)})
   }
  }catch{}
 },{providerID:'localqwen'})
}}

