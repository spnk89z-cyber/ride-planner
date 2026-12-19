# Free AI for every rider (optional, about 10 minutes, no cost)

Riders already get free AI through Pollinations, plus the built-in assistant. Setting this up gives everyone faster, more reliable answers through your own **free** Google Gemini key.

1. Get a free key at https://aistudio.google.com/apikey. **Do not add a billing account.** On the free tier Google cannot charge you; when the daily free limit runs out, the app falls back to the free options.
2. Create a free account at https://dash.cloudflare.com, open **Workers & Pages → Create → Worker**, name it `ride-planner-ai`, and deploy.
3. Click **Edit code**, replace everything with `worker.js` from this folder, and deploy.
4. In the worker's **Settings → Variables and secrets**, add a **Secret** named `GEMINI_KEY` with your key.
5. Copy the worker address (like `https://ride-planner-ai.yourname.workers.dev`) into `"aiProxy"` in `config.json` and commit. Every rider's app picks it up on its next start.
