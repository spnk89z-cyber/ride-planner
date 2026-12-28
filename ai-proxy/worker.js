// Optional authenticated Gemini proxy. Deploy only on an unbilled/free-tier account.
const MAX_BYTES=100000;
const allowed=(req,env)=>{
  const origin=req.headers.get('Origin');
  return origin&&String(env.ALLOWED_ORIGINS||'').split(',').map(x=>x.trim()).includes(origin);
};
const json=(data,status,headers={})=>new Response(JSON.stringify(data),{status,headers:{...headers,'Content-Type':'application/json','Cache-Control':'no-store'}});
function same(a,b){
  if(typeof a!=='string'||typeof b!=='string'||a.length!==b.length)return false;
  let n=0;for(let i=0;i<a.length;i++)n|=a.charCodeAt(i)^b.charCodeAt(i);return n===0;
}
export default {
 async fetch(req,env){
  const cors=allowed(req,env)?{'Access-Control-Allow-Origin':req.headers.get('Origin'),'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'Authorization, Content-Type','Vary':'Origin'}:{};
  if(!allowed(req,env))return json({error:'origin denied'},403);
  if(req.method==='OPTIONS')return new Response(null,{status:204,headers:cors});
  if(req.method!=='POST')return json({error:'method not allowed'},405,cors);
  if(env.AI_ENABLED!=='true'||!env.GEMINI_KEY||!env.PROXY_TOKEN||env.PROXY_TOKEN.length<24)return json({error:'proxy not configured'},503,cors);
  if(!same(req.headers.get('Authorization')||'','Bearer '+env.PROXY_TOKEN))return json({error:'unauthorized'},401,cors);
  if(!/^application\/json(?:;|$)/i.test(req.headers.get('Content-Type')||''))return json({error:'content type'},415,cors);
  if(Number(req.headers.get('Content-Length'))>MAX_BYTES)return json({error:'request too large'},413,cors);
  let b;
  try{
    const reader=req.body?.getReader();if(!reader)throw Error();let n=0,parts=[];
    for(;;){const {done,value}=await reader.read();if(done)break;n+=value.length;if(n>MAX_BYTES){await reader.cancel();return json({error:'request too large'},413,cors)}parts.push(value)}
    const bytes=new Uint8Array(n);let at=0;for(const p of parts){bytes.set(p,at);at+=p.length}
    b=JSON.parse(new TextDecoder().decode(bytes));
    if(!b||!Array.isArray(b.messages)||b.messages.length===0||b.messages.length>12||b.messages.some(m=>!m||!['user','assistant'].includes(m.role)||typeof m.content!=='string'))throw Error();
  }catch{return json({error:'invalid request'},400,cors)}
  const contents=b.messages.map(m=>({role:m.role==='assistant'?'model':'user',parts:[{text:m.content.slice(0,8000)}]}));
  const body={contents,generationConfig:{maxOutputTokens:Math.max(1,Math.min(Number(b.max)||700,1200))}};
  // Maintain safety instructions on the server even when a client requests structured data.
  body.systemInstruction={parts:[{text:'Ride guidance is advisory; never claim estimated roads or charging stations are verified. '+String(b.system||'').slice(0,7000)}]};
  if(b.json===true)body.generationConfig.responseMimeType='application/json';
  for(const model of String(env.MODELS||'gemini-flash-latest,gemini-flash-lite-latest').split(',').map(x=>x.trim()).filter(x=>/^[a-zA-Z0-9._-]+$/.test(x)).slice(0,2)){
    const c=new AbortController(),t=setTimeout(()=>c.abort(),25000);
    try{
      const r=await fetch('https://generativelanguage.googleapis.com/v1beta/models/'+model+':generateContent',{method:'POST',headers:{'Content-Type':'application/json','x-goog-api-key':env.GEMINI_KEY},body:JSON.stringify(body),signal:c.signal});
      if(r.status===429)return json({error:'free quota exhausted'},429,cors);
      if(!r.ok)continue;
      const j=await r.json(),text=(j.candidates?.[0]?.content?.parts||[]).map(p=>p.text||'').join('');
      if(text)return json({text:text.slice(0,12000)},200,cors);
    }catch{}finally{clearTimeout(t)}
  }
  return json({error:'provider unavailable'},503,cors);
 }
};
