# Ride Planner

A no-subscription motorcycle and scooter ride planner, supporting electric and petrol bikes. Plan road routes, range, charging or fuel stops, rest breaks, weather and hills; record your rides with GPS and voice guidance. Road, station and energy estimates are advisory.

- **Use in browser / install web app:** https://spnk89z-cyber.github.io/ride-planner/
- **Android APK:** https://spnk89z-cyber.github.io/ride-planner/download/
- **Privacy:** https://spnk89z-cyber.github.io/ride-planner/privacy.html

## Build 24: live listening in Bluetooth diagnostics (website)

- Settings → Connected vehicle → Bluetooth diagnostics now works in the website in Chrome (Android or desktop) when the native scanner is not available. The installed APK's web view has no Web Bluetooth, so the APK keeps using the native scanner (Ride Planner+) or the existing notice, which now also points to the website.
- Requests access only to the Raptee data service (`5261a470-…-726170100000`), so the browser blocks the write-only command service (`…726170300000`). There are no Bluetooth write calls in the app; a test enforces this.
- **Live listening** (off by default): subscribes to the bike's updates and re-reads every 2 seconds for up to 3 minutes, so changing values show up. This is the deliberate exception to the native scanner's no-subscription rule, and it only runs from this screen. Off: each readable value is read once, then it disconnects. It stops when the screen closes, a ride starts, the bike disconnects, or after 3 minutes.
- Report in the same format as the native scan: counts, changes, byte lengths and refused reads. No device name or address; raw values only if the rider turns them on. Nothing is uploaded. Values are not decoded or used for range yet.
- Signed APK unchanged; web OTA update only.

## Build 23

- Ending navigation clears the route from the map, planner and saved copies; Open last route restores it. A planned route also has a Clear route button.
- Settings shows everyday choices only. Bike figures come from the bike catalog, charging prices from each station's listing or `prices` in `config.json`, and all of them can be corrected under Fine-tuning. Service key fields appear only when a rider already saved one.
- `trafficKey` in `config.json` turns on live traffic for every rider. It is public, so use only a free TomTom key restricted to this app with billing disabled.
- "Use chargers with no plug listed" is switched off once on upgrade.

## Build 22

- Charging stops now come from OpenStreetMap plus the open [EV Charge India dataset](https://github.com/reclaimchennai/india-ev-charging-dataset) (ODbL 1.0, compiled 1 December 2026), including Tata Power, Shell Recharge, Jio-bp, Statiq, HPCL, BPCL and Zeon. If one source is unreachable the other is still used.
- Only the 1-degree squares a route or search touches are downloaded from `stations/`. Regenerate them with `python source/make_stations.py <charging_stations.csv> --date YYYY-MM-DD`; keep `stations/README.md` (attribution and licence) up to date.
- Layers > Charging networks hides networks from the map and the stop planner. Personal and community stations are never hidden.
- Stations with no published plug type are grey and excluded from planning unless "Use chargers with no plug listed" is on.
- This is a snapshot, not live availability. Each station has a Check in Google Maps link.

## Build 21: Ride Planner+ for Android, Bluetooth diagnostics, and backups

- The original signing key is lost, so Android cannot update the old app. The new app is **Ride Planner+** (`com.t30.rideplanner.app`, native version 6), signed with a new owner-held key. It installs beside the old app (`com.t30.rideplanner`, version 5), so rides can be moved before anything is uninstalled.
- **Not offered to riders yet.** The signed app is `downloads/RidePlanner-v6.apk`. After the owner has tried it on a real phone, copy it over `downloads/RidePlanner.apk`, set `apk.versionCode` to 6 in `config.json`, and add the move steps to `download/index.html`. Until then `RidePlanner.apk` stays the old app.
- To move once it is offered: in the old app, open Settings → App → Move to the new app, install Ride Planner+, then tap Send my rides and choose Ride Planner+. Review and tap Restore. Builds 17 to 20 can send the same way with Settings → Export ride data. Uninstall the old app only after the rides show in Ride Planner+.
- Settings → Privacy and data → Backup and restore saves a backup file and restores one. Restoring adds to existing data and does not duplicate rides. API keys, the emergency contact, assistant chat and offline maps are not included.
- Settings → Connected vehicle → Bluetooth diagnostics. The optional native Android scanner discovers nearby BLE devices and shows device name, RSSI and connectability. Riders select their own parked motorcycle dashboard, inspect available GATT services and characteristic access flags, and explicitly read a selected readable characteristic.
- Standard generic BLE battery values are identified only by the Battery Service and Battery Level UUIDs. They are **not** used as traction-battery SOC or speed data: the manufacturer's mapping and real-bike comparison must be verified first. Proprietary values remain unidentified.
- The scanner runs only in the foreground, stops scanning after 10 seconds, and disconnects if the native screen is left. It performs no vehicle control, bond management, writes, notifications/descriptor subscriptions, firmware operations, key cloning or cloud requests. The remote key may be visible as a BLE advertisement if it uses BLE; do not connect to or read keyfobs or locks. Other RF technologies cannot be scanned by the phone's BLE radio.
- The report contains selected service and characteristic UUIDs and properties, excluding device addresses, credentials and raw values. No data is uploaded automatically.
- Compile with an Android SDK (platform 35, build-tools 35.0.0), JDK and Python:

```sh
bash source/build/compile_ble.sh /tmp/ble-native
python source/build/build.py --version-code 6 --version-name 6.0 --ble-dex /tmp/ble-native/classes.dex --output /tmp/RidePlanner-Bluetooth-unsigned.apk
python tests/ble_package.py /tmp/RidePlanner-Bluetooth-unsigned.apk
```

The wrapper targets SDK 29 and uses legacy Bluetooth permissions and foreground location permission. Bluetooth itself still needs testing on a physical phone and bike.

## Build 20

- Close the route/details sheet completely with the X or swipe down; use Route details to reopen. The speed and energy HUD remains visible during rides.
- Valid native GPS speed (including zero) takes precedence over coordinate jitter. Stationary fixes do not accumulate travel, spend estimated traction energy, reroute or repeat approaching-signal guidance. Optional dashboard comparison offset in Settings gives a separate approximate bike reading; GPS, speed alerts and energy calculations are not biased.
- Match mapped signals against OSRM route node IDs and detailed road geometry, including bends and endpoints. Cluster nearby heads at intersections, distinguish missing/partial data and refresh on reroute. Signal locations and assumed delays are estimates, not live signal phases.
- Optional TomTom live congestion overlay renders above the route. In Layers, use Set up free traffic and enter your personal Freemium key (get it at https://developer.tomtom.com/). Do not activate paid services; no key is bundled, no charge is required, and free quotas/coverage apply. The display reports unavailable data rather than guessing.
- Experimental impact check resets to off on upgrade. Opt in while parked if desired. A strong impact, recent credible moving GPS and a sustained sudden stop are all required before a prompt. No calls/SMS are sent automatically; this is not certified crash detection.
- Signed APK version stays unchanged; web OTA update only.

## Build 19

- Route weather at up to 24 evenly spaced road checkpoints, matched to estimated arrival time, with a compact expandable summary and upcoming weather advisories during navigation. Hourly forecast, not live radar; no alerts without reliable on-route GPS. Refresh every 30 minutes while riding; retry after 10 minutes, mark stale forecasts after 90 minutes. Free Open-Meteo API for non-commercial use, quota limited; no paid services.
- More reliable native web OTA checks on startup, resume, connectivity recovery and every five minutes in the foreground; a cache-independent raw GitHub fallback, SHA-256 verification and automatic application only while idle, with no ride active. Existing Android installation package/version and signing key remain unchanged. Older builds must receive the first update through their existing updater.

## Build 18

- Removed the oversized speed/range table and battery/elevation graph from route results. Arrival energy remains in the summary; speed, elevation, wind and learned consumption still affect range. Range learning status and reset are available in Settings.

## Build 17

- Route confidence: distinguishes offline distance estimates, previously saved routes, unverified connectors and missing stations; warns when arrival and energy estimates are conditional.
- Charger/fuel stop selection checks downstream reachability, avoids recently marked non-working stations, matches community/personal connector types, caps charging power to bike/station capability and keeps the configured reserve.
- The map now has a fixed-position large GPS speed display and estimated battery/fuel and remaining range, including free ride without a route. GPS speed is the second input to distance-based live energy use; unsupported, weak or stale readings display a dash. Enter dashboard readings when safely stopped to calibrate.
- Pre-ride checklist, quick start guide, app sharing and estimated energy consumption in ride summaries.
- GPS mode no longer assumes the rider recharged simply by passing a planned stop. Enter the actual dashboard reading after charging or refuelling. Saved road geometry is used as a fallback if the road service is temporarily unavailable; straight-line estimates are not turn-by-turn navigation.
- Private built-in trip assessment, optional ready desktop browser on-device LLM, optional self-hosted Ollama adapter and optional Gemini free-tier access. See [AI setup](ai-proxy/README.md). No cloud AI requests by default.
- Installable web app and offline shell; export GPX and personal ride data. Groups require a sharing acknowledgement and validate incoming messages.
- SHA-256 OTA integrity and matching build checks; portable unsigned Android wrapper build and automated tests.

## Development

Python 3.12 and Node.js 22+ are sufficient for the core checks. The web app is static, so no server infrastructure or package subscription is required.

```sh
python source/make_web.py
python source/make_web.py --check
node tests/core.mjs
node tests/proxy.mjs
python -m http.server 8000
```

Open http://localhost:8000/. The browser test suite mocks external services to avoid using API quotas:

```sh
pip install playwright==1.55.0
python -m playwright install chromium
python tests/smoke.py
```

The checked-in app is generated from `source/app.src.html` and `source/cities.js`. Keep the generated `index.html` and `app.html` identical. The build script reads `config.json` and computes the OTA checksum.

## Publishing web and Android OTA updates

1. Edit **source/app.src.html** (not generated HTML).
2. Increase `build` in `config.json`, and update `notes`.
3. Run `python source/make_web.py` and the tests above.
4. Commit the source, config and both generated pages together. Open a PR and wait for quality checks.
5. Merge after verifying current Android OTA behavior and the web application. GitHub Pages publishes from the configured branch. Check that the deployed config matches the deployed `app.html` byte for byte.

The already-installed Android shell checks the update on startup. Build 19+ also periodically checks while visible and applies a verified web update when idle; older builds may require force-stop and reopen or tapping Check for updates. Build 17+ verifies content SHA-256 and the build number before staging future updates. Older shells/builds use their existing update mechanism for the first upgrade; SHA-256 integrity is **not** cryptographic publisher authentication independent of the repository. Never publish unsigned or unreviewed files. The browser/PWA refreshes the hosted page and caches its shell for offline startup.

**Do not increment** `apk.versionCode` unless a new signed and device-tested APK has actually been uploaded. Android always controls whether an installation is allowed.

### Native Android wrapper

The legacy wrapper uses a small Python DEX/resource builder. Produce an unsigned test artifact without any signing credentials or Android SDK:

```sh
python source/build/build.py --version-code 6 --version-name 6.0 --output /tmp/RidePlanner-unsigned.apk
```

This is a development artifact, not an installable release. To release Ride Planner+, build with `--ble-dex` as above, raise the version code, then sign with the owner's keystore:

```sh
apksigner sign --ks ride-planner-release.p12 --ks-key-alias rideplanner --out downloads/RidePlanner-v6.apk /tmp/RidePlanner-Bluetooth-unsigned.apk
apksigner verify --print-certs downloads/RidePlanner-v6.apk
```

The certificate SHA-256 must be `103a41478dedab5f53d05d32d2a06eab00074ca59c2d5caa9e2233bee0f37368`. Every later version needs this same key, so keep more than one private copy. Never commit the keystore or its password. `downloads/RidePlanner-v5.apk` is the final build of the old app, kept for its icons and the update tests. The legacy WebView still needs a full security review, including file-origin and JS bridge permissions.

## Free service limitations

The app doesn't require a paid plan. Existing maps, routing, weather and station datasets are separate public services with quotas, uptime and usage policies; no SLA is promised. The road profile is generic driving, not a verified motorcycle-specific model. Live traffic is optional and requires the user's restricted TomTom key; do not put a billing-enabled or unrestricted key in public config. A shared public API key in a GitHub Pages app is visible to everyone.

Use the built-in assistant for deterministic offline trip assessment. Browser foundation model availability depends on platform/hardware; the Android WebView falls back to the built-in assistant or owner-configured private Ollama server. Cloud Gemini is opt-in and can fail when free quotas run out. Use free-tier-only accounts with billing disabled; this repo cannot enforce any provider's billing arrangement.

## Community and feedback

- Edit `community.json` to add moderated shared stations. Validate coordinates, connector types, station source and status. No personal home addresses.
- Review `reviews.json` contributions before publication. No secrets or identifying location data beyond the reviewed public station.
- feedback from Settings opens a GitHub Issue; diagnostics are opt-in.
- Announcements may be set in `config.json`.

## Release acceptance checklist

- [ ] Core and browser regression checks green
- [ ] Verify local and deployed checksum, HTTPS, web startup and PWA install/offline launch
- [ ] Sample real EV and petrol routes, waypoint order, unknown/missing/closed station warnings and GPS tracking
- [ ] On Android: existing signed install accepts OTA and rolls back safely after failure
- [ ] No billed APIs, signing secrets, rider data or public AI proxy token in repository
- [ ] Confirm navigation prompts are usable without interacting while moving
