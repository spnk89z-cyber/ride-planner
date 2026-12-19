# Ride Planner

A free ride-planning and navigation app for motorcycle and scooter riders: electric or petrol, any make. Live map, real road routes, charging or fuel stops planned from your bike's range, rest pitstops, weather, hills, turn-by-turn ride mode with voice, SOS, ride history and a free AI co-rider.

- **Android app:** https://spnk89z-cyber.github.io/ride-planner/download/ (download page with install steps)
- **Use in a browser:** https://spnk89z-cyber.github.io/ride-planner/

## How updates reach every rider

Each installed app checks `config.json` on this site when it starts. When `build` is higher than the build the rider has, the app downloads `app.html`, keeps it for offline use, and offers a one-tap restart. Nothing needs reinstalling.

**To publish an update:**

1. Edit `app.html`. Near the top, raise the number in `<meta name="rp-build" content="3">`, for example to 4.
2. In `config.json`, set `"build"` to the same number and write a short `"notes"` line riders will see.
3. Commit. GitHub Pages publishes in about a minute, and riders get it on their next app start.

If the app breaks after an update, it automatically falls back to the version built into the APK after 3 failed starts.

**Other things you control from this repo:**

- `announcement` in `config.json`: a one-time message shown to every rider.
- `community.json`: stations shown to every rider. In the app, open Chargers or Fuel → My stations → **Copy as JSON for GitHub**, then paste into this file.
- `aiProxy` in `config.json`: see `ai-proxy/README.md`.
- **New Android app version** (only needed for changes to the Android shell itself): upload a new APK to `downloads/` and raise `apk.versionCode`. Riders see a "New app version" button.

## Source

`source/` holds the editable app (`app.src.html`), the APK build tools (written in Python, no Android SDK needed) and the icon generator. The signing key is **not** in this repo; keep your copy private, because Android only installs updates signed with the same key.
