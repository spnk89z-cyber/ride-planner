# Optional AI providers — no subscription required

Ride Planner's built-in trip assessment works without any LLM or account. It calculates range warnings, stops, timing, costs and weather from the route data. It is deterministic, not a general-purpose generative model.

## 1. Browser on-device model

In Settings enable **Use a ready on-device browser model**. The app feature-detects the browser Prompt API (`LanguageModel`), requests an English text session only if its model is already available, and destroys the session after use. This release does not initiate a model download. If unsupported, busy or unavailable, it falls back gracefully. Foundation language models currently run on compatible desktop browsers, not Android WebView; hardware and browser requirements vary. [Chrome documentation](https://developer.chrome.com/docs/ai/get-started).

## 2. Your own private Ollama server (recommended for Android with an existing homelab)

The supplied Python adapter has no commercial cloud dependencies. Run it **on the same machine as Ollama** (assuming Ollama listens at 127.0.0.1:11434). It uses one concurrent request and an operator-selected locally installed model. Model choice and performance depend on hardware.

```sh
ollama list
# Set these in a private environment or systemd EnvironmentFile (mode 600).
# Generate your own long random token; never put it in GitHub config or source.
export RP_AI_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export RP_OLLAMA_MODEL="YOUR_INSTALLED_MODEL"
export RP_AI_ORIGINS="https://spnk89z-cyber.github.io,null"
python ai-proxy/ollama_proxy.py
```

The adapter listens on **127.0.0.1:8765/chat**. Put it behind a private HTTPS reverse proxy, such as Caddy with an HTTPS hostname accessible via your own Tailscale network. Never expose the plain HTTP adapter directly to the internet. Use firewall/Tailscale access controls and retain the long unique bearer token. Only include `null` in allowed origins if Android file-origin WebView access is required; those origins are not independently trusted and still require the token.

On the rider device enter **Private AI proxy URL** (e.g. https://your-private-host.example/chat) and **Private AI proxy access token**. No changes to the app's public `config.json` are required. Keep cloud AI disabled. The private proxy receives the prompt and selected ride context, not your API keys. It does not execute commands or select models from client input. Clear the settings to disable it.

## 3. Optional Google Gemini free-tier key

Create a key in a free-tier-only project with billing disabled. Enter it in Settings, and enable the cloud AI toggle. Quotas and data handling are determined by Google; a billing-enabled account can incur costs. No key is supplied by this project. Safest no-charge default is to leave cloud AI disabled.

## 4. Optional authenticated Gemini Worker

The old unauthenticated shared relay is replaced with an authenticated, bounded request proxy. Use this only with a free/unbilled account and available free-tier quotas. It is disabled unless configured:

- Deploy `worker.js` in your own Cloudflare Worker.
- Configure secrets `GEMINI_KEY` and a random **24+ character** `PROXY_TOKEN`.
- Set `AI_ENABLED=true`, `ALLOWED_ORIGINS=https://spnk89z-cyber.github.io,null` (omit null if not needed), and optionally `MODELS`.
- Set `aiProxy` to the HTTPS worker URL in `config.json`. Riders must opt in and enter the proxy token; do not publish the token. Use the provider's rate/quota restrictions and monitor usage.
- Disable the worker or remove `AI_ENABLED` to stop requests. Responses are not cached.

No cloud service is automatically provisioned. Provider exhaustion or unavailability falls back to local assessment. The app never uses AI to autonomously override range estimates, locate imaginary chargers, or control the rider's vehicle.
