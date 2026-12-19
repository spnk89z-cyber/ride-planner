// Ride Planner free AI proxy for Cloudflare Workers (free plan).
// Holds your free Google Gemini API key so riders never need one.
// Keep the Gemini key on the free tier: do NOT link a billing account, then it can never cost money.
export default {
  async fetch(req, env) {
    const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type' };
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
    if (req.method !== 'POST') return new Response('Ride Planner AI proxy is running', { headers: cors });
    let b;
    try { b = await req.json(); } catch { return new Response('bad request', { status: 400, headers: cors }); }
    const contents = (b.messages || []).slice(-12).map(m => ({ role: m.role === 'assistant' ? 'model' : 'user', parts: [{ text: String(m.content || '').slice(0, 8000) }] }));
    const body = { contents, generationConfig: { maxOutputTokens: Math.min(Number(b.max) || 700, 1200) } };
    if (b.system) body.systemInstruction = { parts: [{ text: String(b.system).slice(0, 12000) }] };
    if (b.json) body.generationConfig.responseMimeType = 'application/json';
    for (const model of (env.MODELS || 'gemini-flash-latest,gemini-flash-lite-latest').split(',')) {
      const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model.trim()}:generateContent`, {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'x-goog-api-key': env.GEMINI_KEY }, body: JSON.stringify(body)
      });
      if (r.ok) {
        const j = await r.json();
        const text = ((j.candidates && j.candidates[0] && j.candidates[0].content && j.candidates[0].content.parts) || []).map(p => p.text || '').join('');
        if (text) return new Response(JSON.stringify({ text }), { headers: { ...cors, 'Content-Type': 'application/json' } });
      }
    }
    return new Response(JSON.stringify({ error: 'busy' }), { status: 503, headers: { ...cors, 'Content-Type': 'application/json' } });
  }
};
