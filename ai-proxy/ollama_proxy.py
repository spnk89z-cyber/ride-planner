"""Optional, private, no-subscription AI adapter for an existing local Ollama server.

Bind to loopback, put behind your authenticated/private HTTPS reverse proxy.
Never expose this development HTTP server directly to the internet.
"""
import hmac
import json
import os
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ.get("RP_AI_TOKEN", "")
MODEL = os.environ.get("RP_OLLAMA_MODEL", "")
ORIGINS = set(os.environ.get("RP_AI_ORIGINS", "https://spnk89z-cyber.github.io").split(","))
MAX_BODY = 100_000
SLOTS = threading.BoundedSemaphore(1)

def normalize(data):
    if not isinstance(data, dict) or not isinstance(data.get("messages"), list) or not 1 <= len(data["messages"]) <= 12:
        raise ValueError("messages")
    messages = []
    for m in data["messages"]:
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant") or not isinstance(m.get("content"), str):
            raise ValueError("message")
        messages.append({"role":m["role"], "content":m["content"][:6000]})
    try: tokens=max(1,min(750,int(data.get("max",500))))
    except (ValueError,TypeError): tokens=500
    return {"model":MODEL,"stream":False,"messages":[{"role":"system","content":"Ride guidance is advisory; verify actual roads and stations. "+str(data.get("system",""))[:6000]}]+messages,"options":{"num_predict":tokens},"keep_alive":"2m",**({"format":"json"} if data.get("json") is True else {})}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_): pass  # Do not log prompts, tokens or coordinates.
    def reply(self,status,data):
        b=json.dumps(data).encode();self.send_response(status)
        origin=self.headers.get("Origin")
        if origin in ORIGINS:
            self.send_header("Access-Control-Allow-Origin",origin)
            self.send_header("Vary","Origin")
            self.send_header("Access-Control-Allow-Methods","POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers","Content-Type, Authorization")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.end_headers()
        self.wfile.write(b)
    def do_OPTIONS(self):
        self.reply(200 if self.headers.get("Origin") in ORIGINS else 403,{})
    def do_POST(self):
        if self.path!="/chat" or self.headers.get("Origin") not in ORIGINS:
            return self.reply(403,{"error":"denied"})
        if not hmac.compare_digest(self.headers.get("Authorization","").encode(),("Bearer "+TOKEN).encode()):
            return self.reply(401,{"error":"unauthorized"})
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=MAX_BODY:return self.reply(413,{"error":"size"})
            self.connection.settimeout(5)
            payload=normalize(json.loads(self.rfile.read(size)))
        except (ValueError, OSError, TypeError):return self.reply(400,{"error":"invalid request"})
        if not SLOTS.acquire(blocking=False):return self.reply(429,{"error":"busy"})
        try:
            # Fixed loopback destination; callers cannot choose host, model or commands.
            req=urllib.request.Request("http://127.0.0.1:11434/api/chat",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"},method="POST")
            with urllib.request.urlopen(req,timeout=40) as response:
                result=json.loads(response.read(250000))
            text=result.get("message",{}).get("content")
            if not isinstance(text,str) or not text.strip():raise ValueError("empty response")
            self.reply(200,{"text":text[:12000]})
        except Exception:self.reply(503,{"error":"local model unavailable"})
        finally:SLOTS.release()

if __name__=="__main__":
    if len(TOKEN)<24 or not MODEL:
        raise SystemExit("Set RP_AI_TOKEN (24+ characters) and RP_OLLAMA_MODEL (installed local model name).")
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
