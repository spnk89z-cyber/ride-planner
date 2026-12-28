import fs from 'node:fs';
import assert from 'node:assert/strict';
const src=fs.readFileSync(new URL('../ai-proxy/worker.js',import.meta.url),'utf8');
const {default:worker}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const env={AI_ENABLED:'true',GEMINI_KEY:'testing-not-an-api-key',PROXY_TOKEN:'123456789012345678901234567890',ALLOWED_ORIGINS:'https://example.test'};
const req=(body,token=env.PROXY_TOKEN,origin='https://example.test')=>new Request('https://example.test/ai',{method:'POST',headers:{Origin:origin,'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify(body)});
assert.equal((await worker.fetch(req({messages:[]},'wrong'),env)).status,401);
assert.equal((await worker.fetch(req({messages:[]},env.PROXY_TOKEN,'https://bad.test'),env)).status,403);
assert.equal((await worker.fetch(req({messages:[]}),env)).status,400);
assert.equal((await worker.fetch(req({messages:[{role:'user',content:'a'.repeat(100000)}]}),env)).status,413);
assert.equal((await worker.fetch(req({messages:[{role:'user',content:'test'}]}),{})).status,403);
const originalFetch=globalThis.fetch;
try{
 globalThis.fetch=async(url,options)=>{assert(url.startsWith('https://generativelanguage.googleapis.com/'));assert.equal(options.headers['x-goog-api-key'],env.GEMINI_KEY);return new Response(JSON.stringify({candidates:[{content:{parts:[{text:'Test response'}]}}]}),{status:200})};
 const r=await worker.fetch(req({messages:[{role:'user',content:'test'}]}),env);assert.equal(r.status,200);assert.equal((await r.json()).text,'Test response');
 globalThis.fetch=async()=>new Response('',{status:429});
 assert.equal((await worker.fetch(req({messages:[{role:'user',content:'test'}]}),env)).status,429);
}finally{globalThis.fetch=originalFetch}
console.log('AI proxy authorization, request validation and provider fallback passed.');
